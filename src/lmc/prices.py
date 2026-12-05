"""OpenRouter list prices for the study models, frozen as dated snapshots.

The NHR@FAU gateway and NVIDIA NIM cost us nothing. To state what a letter mill would pay, each
call in the ledger is priced with OpenRouter's public per-token price for the same model
(https://openrouter.ai/api/v1/models, no key needed). `lmc prices` writes
`data/prices/openrouter-<date>.json`; the paper reports the snapshot date it used.
"""

from __future__ import annotations

import datetime as dt
import json
import urllib.request
from pathlib import Path

from . import config, models

URL = "https://openrouter.ai/api/v1/models"
PRICE_DIR = config.REPO / "data" / "prices"


def fetch() -> dict[str, dict]:
    req = urllib.request.Request(URL, headers={"User-Agent": "LetterMillCosts/0.1 (research script)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return {m["id"]: m for m in json.load(r)["data"]}


def snapshot(out_dir: Path = PRICE_DIR) -> Path:
    """Save the prices of all study models (USD per million tokens) and return the file."""

    catalog = fetch()
    today = dt.date.today().isoformat()
    rows = {}
    for m in models.MODELS.values():
        entry = catalog.get(m.openrouter_id)
        if entry is None:
            rows[m.alias] = {"openrouter_id": m.openrouter_id, "missing": True}
            continue
        p = entry["pricing"]
        rows[m.alias] = {"openrouter_id": m.openrouter_id,
                         "usd_per_mtok_prompt": float(p.get("prompt") or 0) * 1e6,
                         "usd_per_mtok_completion": float(p.get("completion") or 0) * 1e6,
                         "price_note": m.price_note}
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"openrouter-{today}.json"
    path.write_text(json.dumps({"source": URL, "date": today, "models": rows}, indent=2) + "\n")
    return path


def latest(price_dir: Path = PRICE_DIR) -> dict:
    files = sorted(price_dir.glob("openrouter-*.json"))
    if not files:
        raise FileNotFoundError(f"no price snapshot in {price_dir}; run `lmc prices`")
    return json.loads(files[-1].read_text())


def cost_usd(row: dict, prices: dict) -> float:
    """Money cost of one ledger row. Reasoning tokens are billed as completion tokens."""

    p = prices["models"][row["alias"]]
    return (row["prompt_tokens"] * p["usd_per_mtok_prompt"]
            + row["completion_tokens"] * p["usd_per_mtok_completion"]) / 1e6
