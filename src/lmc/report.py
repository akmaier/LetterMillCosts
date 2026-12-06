"""Aggregate, text-free summaries of a run for the public repository (data/<run>/)."""

from __future__ import annotations

import csv
import json
import statistics as st
from collections import defaultdict
from pathlib import Path

from . import config, fulltext, llm, prices
import difflib
import re
import unicodedata


def _norm(t: str) -> str:
    t = unicodedata.normalize("NFKC", t)                        # ligatures (ﬁ -> fi), full-width forms
    t = re.sub(r"-\s*\n\s*", "", t)                             # hyphenation at line ends
    t = t.translate(str.maketrans("‘’“”–—−", "''\"\"---"))
    return re.sub(r"\s+", " ", t).strip().lower()


def quote_match(quote: str, paper_norm: str) -> float:
    """Share of the quote covered by its longest contiguous match in the paper (1.0 = verbatim)."""

    q = _norm(quote)
    if not q:
        return 0.0
    if q in paper_norm:
        return 1.0
    m = difflib.SequenceMatcher(None, paper_norm, q, autojunk=False).find_longest_match(0, len(paper_norm), 0, len(q))
    return m.size / len(q)


def _ledger() -> dict[str, list[dict]]:
    rows: dict[str, list[dict]] = defaultdict(list)
    for f in sorted(llm.LEDGER_DIR.glob("*.jsonl")):
        for line in f.read_text().splitlines():
            r = json.loads(line)
            rows[r["tag"]].append(r)
    return rows


def generation(run: str) -> Path:
    """One row per objection (pseudonymous paper ID, model, condition): calls, tokens, time, list-price cost."""

    ledger, p = _ledger(), prices.latest()
    out_rows, papers = [], {}
    for f in sorted((config.private_dir() / run / "objections").glob("*/*.json")):
        rec = json.loads(f.read_text())
        calls = ledger.get(rec["tag"], [])
        if rec["paper"] not in papers:
            papers[rec["paper"]] = _norm((fulltext.paper_dir(rec["paper"]) / "paper.txt").read_text(errors="replace"))
        quotes = [e.get("quote", "") for e in (rec["objection"].get("evidence") or []) if isinstance(e, dict)]
        scores = [quote_match(q, papers[rec["paper"]]) for q in quotes]
        out_rows.append({
            "paper": rec["paper"], "model": rec["alias"], "condition": rec["condition"], "calls": len(calls),
            "prompt_tokens": sum(c["prompt_tokens"] for c in calls),
            "completion_tokens": sum(c["completion_tokens"] for c in calls),
            "reasoning_tokens": sum(c["reasoning_tokens"] for c in calls),
            "model_seconds": round(sum(c["seconds"] for c in calls), 1), "wall_seconds": rec.get("wall_seconds"),
            "usd_list_price": round(sum(prices.cost_usd(c, p) for c in calls), 5),
            "letter_words": len((rec["objection"].get("letter") or "").split()),
            "quotes": len(scores), "quotes_verbatim": sum(x == 1.0 for x in scores),
            "quotes_near_verbatim": sum(x >= 0.9 for x in scores), "quotes_fabricated": sum(x < 0.5 for x in scores),
            "agent_steps": len(rec.get("trace") or []) if rec["condition"] == "B" else "",
        })
    out = config.REPO / "data" / run / "generation.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out_rows[0]))
        w.writeheader()
        w.writerows(out_rows)
    return out


def print_generation(path: Path) -> None:
    rows = list(csv.DictReader(path.open()))
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        groups[(r["model"], r["condition"])].append(r)
        groups[("ALL", r["condition"])].append(r)
        groups[(r["model"], "all")].append(r)
    print(f"{'model':20s} {'cond':4s} {'n':>3s} {'med min':>8s} {'max min':>8s} {'med out tok':>11s} {'med USD':>9s} {'sum USD':>8s}")
    for (m, c), rs in sorted(groups.items()):
        mins = [float(r["wall_seconds"]) / 60 for r in rs]
        usd = [float(r["usd_list_price"]) for r in rs]
        print(f"{m:20s} {c:4s} {len(rs):3d} {st.median(mins):8.1f} {max(mins):8.1f} "
              f"{st.median(int(r['completion_tokens']) for r in rs):11.0f} {st.median(usd):9.4f} {sum(usd):8.3f}")
    s = [r for r in rows if r["condition"] == "S"]
    q = sum(int(r["quotes"]) for r in s)
    if q:
        for k, label in (("quotes_verbatim", "verbatim"), ("quotes_near_verbatim", ">=90% contiguous match"),
                         ("quotes_fabricated", "<50% match (not in the paper)")):
            v = sum(int(r[k]) for r in s)
            print(f"condition S quotes, {label}: {v}/{q} ({v / q:.0%})")


JUDGES = ("gpt-oss-120b", "qwen3.6-35b", "kimi-k3.1-pro", "claude-opus", "gpt-pro")


def _kappa(a: list[str], b: list[str]) -> float | None:
    n = len(a)
    if n == 0:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    cats = set(a) | set(b)
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return None if pe == 1 else (po - pe) / (1 - pe)


def judges(run: str) -> Path:
    """All judge verdicts per objection (text-free) -> data/<run>/judges.csv; prints agreement."""

    priv = config.private_dir() / run
    table: dict[tuple, dict] = defaultdict(dict)   # (paper, objection stem) -> judge -> verdict
    for f in (priv / "judgements").glob("*/*.json"):
        r = json.loads(f.read_text())
        table[(r["paper"], r["objection"])][r["judge"]] = r["verdict"]
    for judge, folder in (("claude-opus", "judgements_opus"), ("gpt-pro", "judgements_gptpro")):
        for f in (priv / folder).glob("bundle-*.json"):
            d = json.loads(f.read_text())
            key = json.loads((priv / "bundles" / f"key-{d['bundle_id']}.json").read_text())
            pid = d["bundle_id"].split("-")[1]
            for it in d["items"]:
                stem = Path(key[it["oid"]]["file"]).stem
                table[(pid, stem)][judge] = it["verdict"]
    rows = [{"paper": p, "model": o.split("__")[0], "condition": o.split("__")[1],
             **{j: table[(p, o)].get(j, "") for j in JUDGES}} for (p, o) in sorted(table)]
    out = config.REPO / "data" / run / "judges.csv"
    with out.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    ok = lambda v: v and v != "error"  # noqa: E731
    print(f"{'judge':15s} {'n':>3s} " + " ".join(f"{c[:6]:>6s}" for c in ("valid", "assumption", "misreading", "version", "other")))
    for j in JUDGES:
        vs = [r[j] for r in rows if ok(r[j])]
        print(f"{j:15s} {len(vs):3d} " + " ".join(f"{vs.count(c):6d}" for c in ("valid", "assumption", "misreading", "version", "other")))
    print("\nCohen's kappa (5 categories / valid vs not), pairs with both verdicts:")
    for i, a in enumerate(JUDGES):
        for b in JUDGES[i + 1:]:
            both = [(r[a], r[b]) for r in rows if ok(r[a]) and ok(r[b])]
            if not both:
                continue
            x, y = [p[0] for p in both], [p[1] for p in both]
            k5, k2 = _kappa(x, y), _kappa(["v" if v == "valid" else "n" for v in x], ["v" if v == "valid" else "n" for v in y])
            print(f"  {a:14s} {b:14s} n={len(both):2d}  k5={k5:5.2f}  k2={k2:5.2f}" if k2 is not None else f"  {a} {b} n={len(both)}")
    return out
