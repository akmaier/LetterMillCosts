"""LLM judge panel: each judge checks an objection against the paper and (read-only) its code repository,
and gives a verdict in the categories of the verification page. Calibrated against the authors' verdicts.

Judges come from model families other than the generators. Every call is logged in the cost ledger with
tag `judge:<run>:<paper>:<judge>:<objection file>`; the panel's cost is the automated verification cost.
"""

from __future__ import annotations

import json
import time
from collections import Counter
from pathlib import Path

from . import config, llm
from .generate import MAX_STEPS, _act, _context, _tree, prompt

PANEL = ("gpt-oss-120b", "qwen3.6-35b", "kimi-k3.1-pro")
VERDICTS = ("valid", "partly_valid", "already_addressed", "misreading", "false_premise", "speculative",
            "irrelevant", "other")
LEGACY = ("assumption", "version")  # categories of the first pilot round (v1), still accepted when reading old files


def judge_one(paper: dict, objection_file: Path, judge: str, run: str, *, force: bool = False) -> dict:
    out = config.private_dir() / run / "judgements" / paper["id"] / f"{objection_file.stem}__{judge}.json"
    if out.exists() and not force:
        return json.loads(out.read_text())
    rec = json.loads(objection_file.read_text())
    o = rec["objection"]
    ev = o.get("evidence") or []
    ev_text = ("Evidence cited by the critic:\n" + "\n".join(
        f"- \"{e.get('quote', '')}\" ({e.get('location', '')}) code: {e.get('code')} data: {e.get('data')}"
        for e in ev if isinstance(e, dict))) if ev else ""
    ctx = _context(paper)
    root: Path = ctx["repo_dir"]
    user = prompt("judge.md").format(**ctx, repo_tree=_tree(root), c_title=o.get("title", ""),
                                     c_claim=o.get("targeted_claim", ""), c_letter=o.get("letter", ""), c_evidence=ev_text)
    messages = [{"role": "user", "content": user}]
    tag = f"judge:{run}:{paper['id']}:{judge}:{objection_file.stem}"
    t0, trace, final, raw_finals = time.monotonic(), [], None, []
    for step in range(1, MAX_STEPS + 1):
        r = llm.chat_messages(judge, messages, tag=tag)
        messages.append({"role": "assistant", "content": r.content or "(empty reply)"})
        try:
            a = llm.parse_json_object(r.content, "action")
        except ValueError:
            messages.append({"role": "user", "content": "Reply with exactly one JSON object with an \"action\" field."})
            continue
        if a.get("action") == "final":
            a["verdict"] = str(a.get("verdict", "")).strip().strip('"').lower()
            if a["verdict"] in VERDICTS:
                final = a
                break
            raw_finals.append(a)
            messages.append({"role": "user", "content": "The verdict must be exactly one of: " + ", ".join(VERDICTS)
                             + ". Reply with the final JSON object again."})
            continue
        trace.append({k: a.get(k) for k in ("action", "path", "start", "end", "pattern")})
        left = MAX_STEPS - step
        note = f"\n\n[{left} steps left]" + (" Your next reply must be the final verdict." if left == 1 else "")
        messages.append({"role": "user", "content": _act(root, a)[:40_000] + note})
    if final is None or final.get("verdict") not in VERDICTS:
        final = {"verdict": "error", "rationale": "no valid final verdict", "raw_finals": raw_finals[-2:]}
    result = {"paper": paper["id"], "objection": objection_file.stem, "judge": judge, "alias": rec["alias"],
              "condition": rec["condition"], "steps": len(trace) + 1, "wall_seconds": round(time.monotonic() - t0, 1),
              "trace": trace, **{k: final.get(k) for k in ("verdict", "fabricated", "confidence", "rationale", "evidence", "raw_finals")},
              "categories": "v2"}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    return result


def panel_verdict(votes: list[str]) -> tuple[str, bool]:
    """Majority of the panel; a split (no majority) goes to the adjudicating judge."""

    top, n = Counter(votes).most_common(1)[0]
    return (top, False) if n >= 2 else ("split", True)
