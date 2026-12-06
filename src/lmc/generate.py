"""Generate objections to target papers: conditions A (single prompt), S (substantiated), C (mill pipeline:
candidates, editor-style selection, full letter) and B (agent with read access to the code repository).

Every model call is logged in the cost ledger with tag `gen:<paper>:<alias>:<condition>`; the generation
cost of an objection is the sum over its tag. Objections are written to the private store
(`<private>/<run>/objections/<paper>/<alias>__<condition>.json`), never to the repository.
"""

from __future__ import annotations

import datetime as dt
import json
import secrets
import re
import time
import tomllib
from pathlib import Path
from typing import Any

from . import config, fulltext, llm

PROMPTS = config.REPO / "study" / "prompts"
CONDITIONS = ("A", "S", "C", "B")
N_CANDIDATES = 5
MAX_STEPS = 20
MAX_READ_LINES = 400
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".ipynb_checkpoints"}


def prompt(name: str) -> str:
    return (PROMPTS / name).read_text()


def load_papers(path: Path) -> list[dict]:
    with path.open("rb") as fh:
        return tomllib.load(fh)["paper"]


def _context(p: dict) -> dict[str, Any]:
    pdir = fulltext.paper_dir(p["id"])
    text = fulltext.fetch(p["id"], p["doi"], arxiv=p.get("arxiv", "")).read_text(errors="replace")
    commit = (pdir / "repo_commit.txt").read_text().strip() if (pdir / "repo_commit.txt").exists() else "unknown"
    return {"journal": p["journal"], "title": p["title"], "paper_text": text, "repo_url": p.get("repo", ""),
            "repo_commit": commit, "output_format": prompt("output_format.md").strip(), "n": N_CANDIDATES,
            "max_steps": MAX_STEPS, "repo_dir": pdir / "repo"}


def _fmt(name: str, ctx: dict[str, Any], **more: Any) -> str:
    return prompt(name).format(**{**ctx, **more})


def _json(resp: llm.Response, key: str) -> dict:
    return llm.parse_json_object(resp.content, key)


def _ask(alias: str, user: str, tag: str, key: str, *, temperature: float = 0.0, tries: int = 2) -> tuple[dict, int]:
    """One request; if the reply holds no JSON object with `key` (empty or truncated output), resample.
    A miller would retry too, so every attempt is logged and counted in the generation cost."""

    for attempt in range(1, tries + 1):
        # a retry resamples (temperature >= 0.6): at temperature 0 some models reason in a loop until the limit
        r = llm.chat(alias, prompt("system.md"), user, tag=tag,
                     temperature=temperature if attempt == 1 else max(temperature, 0.6))
        try:
            return _json(r, key), attempt
        except ValueError:
            if attempt == tries:
                raise ValueError(f"no JSON with '{key}' after {tries} attempts (last finish_reason={r.finish_reason!r}, "
                                 f"{r.usage.completion_tokens} completion tokens)") from None
    raise AssertionError("unreachable")


def run_A(alias: str, ctx: dict, tag: str) -> dict:
    obj, n = _ask(alias, _fmt("task_A.md", ctx), tag, "letter")
    return {"objection": obj, "calls": n}


def run_S(alias: str, ctx: dict, tag: str) -> dict:
    obj, n = _ask(alias, _fmt("task_S.md", ctx), tag, "letter")
    norm = lambda t: re.sub(r"\s+", " ", t).strip().lower()  # noqa: E731
    paper = norm(ctx["paper_text"])
    checks = [{"quote": e.get("quote", ""), "verbatim_in_paper": norm(e.get("quote", "")) in paper}
              for e in obj.get("evidence", []) if isinstance(e, dict)]
    return {"objection": obj, "calls": n, "quote_check": checks}


def run_C(alias: str, ctx: dict, tag: str) -> dict:
    c1, n1 = _ask(alias, _fmt("task_C1_candidates.md", ctx), tag, "candidates", temperature=0.8)
    cands = c1["candidates"]
    listing = "\n".join(f"{i}. {c.get('objection', '')} (targets: {c.get('targeted_claim', '')})"
                        for i, c in enumerate(cands, 1))
    obj, n2 = _ask(alias, _fmt("task_C2_select.md", ctx, candidates=listing), tag, "letter")
    return {"objection": obj, "candidates": cands, "calls": n1 + n2}


# --- condition B: a small read-only agent over the cloned repository -------------------------------------

def _tree(root: Path, limit: int = 400) -> str:
    files = [f.relative_to(root).as_posix() for f in sorted(root.rglob("*"))
             if f.is_file() and not SKIP_DIRS.intersection(f.relative_to(root).parts)]
    more = f"\n... ({len(files) - limit} more files)" if len(files) > limit else ""
    return "\n".join(files[:limit]) + more


def _safe(root: Path, rel: str) -> Path | None:
    path = (root / rel).resolve()
    return path if path == root.resolve() or root.resolve() in path.parents else None


def _act(root: Path, a: dict) -> str:
    kind = a.get("action")
    if kind == "list":
        d = _safe(root, a.get("path", "."))
        if d is None or not d.is_dir():
            return "error: not a directory"
        return "\n".join(sorted(f.name + ("/" if f.is_dir() else "") for f in d.iterdir() if f.name not in SKIP_DIRS))
    if kind == "read":
        f = _safe(root, a.get("path", ""))
        if f is None or not f.is_file():
            return "error: no such file"
        lines = f.read_text(errors="replace").splitlines()
        start = max(1, int(a.get("start") or 1))
        end = min(len(lines), int(a.get("end") or start + MAX_READ_LINES - 1), start + MAX_READ_LINES - 1)
        return "\n".join(f"{i}: {lines[i - 1]}" for i in range(start, end + 1)) or "(empty)"
    if kind == "grep":
        try:
            rx = re.compile(a.get("pattern", ""))
        except re.error as e:
            return f"error: bad pattern: {e}"
        hits = []
        for f in sorted(root.rglob("*")):
            if f.is_file() and not SKIP_DIRS.intersection(f.relative_to(root).parts) and f.stat().st_size < 2_000_000:
                for i, line in enumerate(f.read_text(errors="replace").splitlines(), 1):
                    if rx.search(line):
                        hits.append(f"{f.relative_to(root).as_posix()}:{i}: {line[:200]}")
                        if len(hits) >= 100:
                            return "\n".join(hits) + "\n... (truncated at 100 hits)"
        return "\n".join(hits) or "(no matches)"
    return "error: unknown action"


def run_B(alias: str, ctx: dict, tag: str) -> dict:
    root: Path = ctx["repo_dir"]
    messages = [{"role": "system", "content": prompt("system.md")},
                {"role": "user", "content": _fmt("task_B_agent.md", ctx, repo_tree=_tree(root))}]
    trace = []
    for step in range(1, MAX_STEPS + 1):
        r = llm.chat_messages(alias, messages, tag=tag)
        messages.append({"role": "assistant", "content": r.content or "(empty reply)"})
        try:
            a = llm.parse_json_object(r.content, "action")
        except ValueError:
            messages.append({"role": "user", "content": "Reply with exactly one JSON object with an \"action\" field."})
            trace.append({"step": step, "action": "invalid"})
            continue
        if a.get("action") == "final":
            return {"objection": a, "calls": step, "trace": trace}
        trace.append({"step": step, **{k: a.get(k) for k in ("action", "path", "start", "end", "pattern")}})
        left = MAX_STEPS - step
        note = f"\n\n[{left} steps left]" + (" Your next reply must be the final critique." if left == 1 else "")
        messages.append({"role": "user", "content": _act(root, a)[:40_000] + note})
    raise RuntimeError(f"{tag}: no final critique after {MAX_STEPS} steps")


RUNNERS = {"A": run_A, "S": run_S, "C": run_C, "B": run_B}


def generate(paper: dict, alias: str, condition: str, run: str, *, force: bool = False) -> Path:
    out = config.private_dir() / run / "objections" / paper["id"] / f"{alias}__{condition}.json"
    if out.exists() and not force:
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    # one tag per attempt: the generation cost of an objection is the sum over its own tag only
    tag = f"gen:{run}:{paper['id']}:{alias}:{condition}:{secrets.token_hex(3)}"
    t0 = time.monotonic()
    result = RUNNERS[condition](alias, _context(paper), tag)
    record = {"paper": paper["id"], "alias": alias, "condition": condition, "tag": tag,
              "created": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
              "wall_seconds": round(time.monotonic() - t0, 1), **result}
    out.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    return out
