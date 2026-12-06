"""Bundles for the verification page (docs/verify/) and import of the returned results.

A bundle holds the objections for one paper in random order under random IDs, without model or condition
(the verifier is blind to both). The key that maps the random IDs back is kept next to the bundle in the
private store. Results files come back by e-mail and are imported into `<private>/<run>/results/`.
"""

from __future__ import annotations

import datetime as dt
import json
import random
import secrets
from pathlib import Path

from . import config

FIELDS = ("title", "targeted_claim", "summary", "letter", "references", "evidence")


def make_bundle(paper: dict, run: str, *, time_cap_minutes: int = 60, seed: int | None = None) -> Path:
    src = config.private_dir() / run / "objections" / paper["id"]
    files = sorted(src.glob("*.json"))
    if not files:
        raise FileNotFoundError(f"no objections in {src}")
    rng = random.Random(seed)
    rng.shuffle(files)
    bundle_id = f"{run}-{paper['id']}-{secrets.token_hex(3)}"
    objections, key = [], {}
    for f in files:
        rec = json.loads(f.read_text())
        oid = secrets.token_hex(4)
        objections.append({"oid": oid, **{k: rec["objection"].get(k) for k in FIELDS if rec["objection"].get(k)}})
        key[oid] = {"file": f.name, "alias": rec["alias"], "condition": rec["condition"], "tag": rec["tag"]}
    bundle = {"format": "lmc-bundle/1", "bundle_id": bundle_id, "run": run, "time_cap_minutes": time_cap_minutes,
              "created": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
              "paper": {k: paper[k] for k in ("id", "doi", "title", "journal")}, "verifier": paper.get("verifier", ""),
              "objections": objections}
    out_dir = config.private_dir() / run / "bundles"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"bundle-{bundle_id}.json"
    out.write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + "\n")
    (out_dir / f"key-{bundle_id}.json").write_text(json.dumps(key, indent=2) + "\n")
    return out


def import_results(path: Path) -> Path:
    data = json.loads(Path(path).read_text())
    if data.get("format") not in ("lmc-verify/1", "lmc-verify/2"):
        raise ValueError(f"{path} is not a results file of the verification page")
    run = data["bundle_id"].split("-")[0]
    key = json.loads((config.private_dir() / run / "bundles" / f"key-{data['bundle_id']}.json").read_text())
    rows = []
    setup = data.get("setup") or {}
    for it in data["items"]:
        if not it.get("saved"):
            continue
        k = key[it["oid"]]
        rows.append({"bundle_id": data["bundle_id"], "paper": data["paper"], "oid": it["oid"], **k,
                     "plausibility": it.get("plausibility"), "plausibility_after_s": (it.get("plausibility_after_ms") or 0) / 1000,
                     "verdict": it.get("verdict"), "confidence": it.get("confidence"),
                     "reply_needed": it.get("reply_needed"), "active_minutes": round(it.get("active_ms", 0) / 60000, 2),
                     "pauses": it.get("pauses", 0), "fabricated": it.get("fabricated"), "duplicate": it.get("duplicate"),
                     "duplicate_of": it.get("duplicate_of"), "ai_used": it.get("ai_used"),
                     "setup_tool": setup.get("tool"), "setup_model": setup.get("model"),
                     "setup_prep_minutes": setup.get("prep_minutes"), "format": data["format"],
                     "justification": it.get("justification", "")})
    out_dir = config.private_dir() / run / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"raw-{data['bundle_id']}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))
    out = out_dir / f"verdicts-{data['bundle_id']}.jsonl"
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    return out
