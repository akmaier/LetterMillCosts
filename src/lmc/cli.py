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
    a = ap.parse_args(argv)
    return {"check": cmd_check, "models": cmd_models, "prices": cmd_prices, "ping": cmd_ping,
            "ledger": cmd_ledger}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
