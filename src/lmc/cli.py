"""Command line: `lmc check | models | prices | ping <alias> | ledger`."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict

from . import config, llm, models, prices
from .gateway import Client


def cmd_check(_: argparse.Namespace) -> int:
    print(f"config: {config.config_path()}")
    ok = True
    for name in config.endpoint_names():
        try:
            ep = config.endpoint(name)
            print(f"  {name:5s} {ep.base_url}  key: set")
        except config.ConfigError as e:
            ok = False
            print(f"  {name:5s} ERROR {e}")
    try:
        config.mailto()
        print("  mailto: set")
    except config.ConfigError as e:
        print(f"  mailto: {e}")
    return 0 if ok else 1


def cmd_models(_: argparse.Namespace) -> int:
    for name in config.endpoint_names():
        ep = config.endpoint(name)
        served = Client(base_url=ep.base_url, api_key=ep.api_key, model="").list_models()
        print(f"[{name}] {len(served)} models")
        for m in models.MODELS.values():
            if m.endpoint == name and m.route == "api":
                print(f"  {'OK     ' if m.model_id in served else 'MISSING'} {m.alias:20s} {m.model_id}")
    for m in models.MODELS.values():
        if m.route == "browser":
            print(f"[{m.endpoint}] browser route (not checkable by API): {m.alias} = {m.model_id}")
    return 0


def cmd_prices(_: argparse.Namespace) -> int:
    path = prices.snapshot()
    data = json.loads(path.read_text())
    print(f"wrote {path.relative_to(config.REPO)}")
    for alias, p in data["models"].items():
        if p.get("missing"):
            print(f"  {alias:20s} not on OpenRouter as {p['openrouter_id']}")
        else:
            print(f"  {alias:20s} in ${p['usd_per_mtok_prompt']:.3f}/M  out ${p['usd_per_mtok_completion']:.3f}/M")
    return 0


def cmd_ping(a: argparse.Namespace) -> int:
    r = llm.chat(a.alias, "You are a test endpoint.", "Reply with the single word: pong", tag="ping",
                 max_tokens=2048)
    print(f"{a.alias}: {r.content.strip()[:80]!r}  prompt={r.usage.prompt_tokens} "
          f"completion={r.usage.completion_tokens} ({r.usage.reasoning_tokens} reasoning)  {r.seconds:.1f}s")
    return 0


def cmd_ledger(a: argparse.Namespace) -> int:
    p = prices.latest()
    agg: dict[tuple, list[float]] = defaultdict(lambda: [0, 0, 0, 0.0, 0.0])
    for f in sorted(llm.LEDGER_DIR.glob("*.jsonl")):
        for line in f.read_text().splitlines():
            row = json.loads(line)
            if a.tag and not row["tag"].startswith(a.tag):
                continue
            s = agg[(row["alias"], row["tag"].split(":")[0])]
            s[0] += 1; s[1] += row["prompt_tokens"]; s[2] += row["completion_tokens"]
            s[3] += row["seconds"]; s[4] += prices.cost_usd(row, p)
    print(f"prices: OpenRouter snapshot {p['date']}")
    for (alias, tag), (n, pt, ct, sec, usd) in sorted(agg.items()):
        print(f"  {alias:20s} {tag:15s} calls={n:5d} in={pt:9d} out={ct:9d} time={sec/60:7.1f} min  ${usd:.4f}")
    return 0


def cmd_generate(a: argparse.Namespace) -> int:
    import concurrent.futures as cf
    from pathlib import Path
    from . import generate as g

    papers = [p for p in g.load_papers(Path(a.papers)) if not a.only or p["id"] in a.only.split(",")]
    jobs = [(p, m, c) for p in papers for m in a.models.split(",") for c in a.conditions.split(",")]
    print(f"{len(jobs)} objections to generate ({a.run})")

    def one(job):
        p, m, c = job
        try:
            g.generate(p, m, c, a.run, force=a.force)
            return f"ok    {p['id']} {m} {c}"
        except Exception as e:  # noqa: BLE001 - report and continue
            return f"FAIL  {p['id']} {m} {c}: {type(e).__name__}: {str(e)[:200]}"

    # parallel across models (different endpoints), sequential within a model to respect rate limits
    by_model: dict[str, list] = {}
    for j in jobs:
        by_model.setdefault(j[1], []).append(j)
    with cf.ThreadPoolExecutor(max_workers=len(by_model)) as ex:
        futs = [ex.submit(lambda js: [print(one(j), flush=True) for j in js], js) for js in by_model.values()]
        for f in futs:
            f.result()
    return 0


def cmd_bundle(a: argparse.Namespace) -> int:
    from pathlib import Path
    from . import generate as g, verify
    for p in g.load_papers(Path(a.papers)):
        if not a.only or p["id"] in a.only.split(","):
            print(verify.make_bundle(p, a.run, time_cap_minutes=a.cap))
    return 0


def cmd_import(a: argparse.Namespace) -> int:
    from pathlib import Path
    from . import verify
    for f in a.files:
        print(verify.import_results(Path(f)))
    return 0


def cmd_judge(a: argparse.Namespace) -> int:
    import concurrent.futures as cf
    from pathlib import Path
    from . import generate as g, judge as jd
    papers = [p for p in g.load_papers(Path(a.papers)) if not a.only or p["id"] in a.only.split(",")]
    judges = a.judges.split(",")
    jobs = {j: [] for j in judges}
    for p in papers:
        for f in sorted((config.private_dir() / a.run / "objections" / p["id"]).glob("*.json")):
            for j in judges:
                jobs[j].append((p, f, j))

    def worker(js):
        for p, f, j in js:
            try:
                r = jd.judge_one(p, f, j, a.run)
                print(f"ok    {p['id']} {f.stem} {j}: {r['verdict']}", flush=True)
            except Exception as e:  # noqa: BLE001
                print(f"FAIL  {p['id']} {f.stem} {j}: {type(e).__name__}: {str(e)[:200]}", flush=True)

    with cf.ThreadPoolExecutor(max_workers=len(judges)) as ex:
        list(ex.map(worker, jobs.values()))
    return 0


def cmd_report(a: argparse.Namespace) -> int:
    from . import report
    path = report.generation(a.run)
    print(f"wrote {path.relative_to(config.REPO)}")
    report.print_generation(path)
    print()
    print(f"wrote {report.judges(a.run).relative_to(config.REPO)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="lmc")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="show which endpoints and keys are configured (never prints keys)")
    sub.add_parser("models", help="check that the study models are served on their endpoints")
    sub.add_parser("prices", help="save an OpenRouter price snapshot for the study models")
    ping = sub.add_parser("ping", help="one short call to a model, logged to the ledger")
    ping.add_argument("alias", choices=sorted(a for a, m in models.MODELS.items() if m.route == "api"))
    led = sub.add_parser("ledger", help="sum tokens, time and list-price cost from the ledger")
    led.add_argument("--tag", default="")
    gen = sub.add_parser("generate", help="generate objections (written to the private store)")
    gen.add_argument("--papers", default="study/pilot/papers.toml")
    gen.add_argument("--run", default="pilot")
    gen.add_argument("--models", default="deepseek-v4-flash,nemotron-3-ultra,mistral-large-4")
    gen.add_argument("--conditions", default="A,S,C,B")
    gen.add_argument("--only", default="", help="comma-separated paper IDs")
    gen.add_argument("--force", action="store_true")
    bun = sub.add_parser("bundle", help="make verification bundles (private store)")
    bun.add_argument("--papers", default="study/pilot/papers.toml")
    bun.add_argument("--run", default="pilot")
    bun.add_argument("--only", default="")
    bun.add_argument("--cap", type=int, default=60, help="time cap per objection in minutes")
    imp = sub.add_parser("import-results", help="import results files returned by verifiers")
    imp.add_argument("files", nargs="+")
    jdg = sub.add_parser("judge", help="LLM judge panel on generated objections (private store)")
    jdg.add_argument("--papers", default="study/pilot/papers.toml")
    jdg.add_argument("--run", default="pilot")
    jdg.add_argument("--only", default="")
    jdg.add_argument("--judges", default="gpt-oss-120b,qwen3.6-35b,kimi-k3.1-pro")
    rep = sub.add_parser("report", help="aggregate, text-free summaries of a run (data/<run>/)")
    rep.add_argument("--run", default="pilot")
    a = ap.parse_args(argv)
    return {"check": cmd_check, "models": cmd_models, "prices": cmd_prices, "ping": cmd_ping,
            "ledger": cmd_ledger, "generate": cmd_generate,
            "bundle": cmd_bundle, "import-results": cmd_import, "judge": cmd_judge, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
