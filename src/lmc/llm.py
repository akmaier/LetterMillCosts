"""Chat with a study model, retrying transient failures, and log every call to a cost ledger.

The ledger (`data/llm_calls/<date>.jsonl`) holds one line per call: model, endpoint, token counts,
wall time, finish reason and a caller tag. It holds no prompt or reply text; callers store the
generated objections themselves. Money cost is added later from a frozen price snapshot
(`prices.py`), so the ledger stays valid when prices change.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import http.client
import json
import re
import time
from pathlib import Path
from typing import Any

from . import config, models
from .gateway import Client, ClientError, RateLimit, Response, Timeout, Transport

LEDGER_DIR = config.REPO / "data" / "llm_calls"
_SERVER_ERROR = re.compile(r"HTTP 5\d\d")


def client_for(alias: str, *, timeout_s: float = 600, transport: Transport | None = None) -> Client:
    m = models.get(alias)
    if m.route != "api":
        raise ValueError(f"{alias} is a {m.route} route; drive it in Chrome and log it with log_browser()")
    if transport is not None:
        return Client(base_url="http://test", api_key="test", model=m.model_id, timeout_seconds=timeout_s,
                      transport=transport)
    ep = config.endpoint(m.endpoint)
    return Client(base_url=ep.base_url, api_key=ep.api_key, model=m.model_id, timeout_seconds=timeout_s,
                  stream=m.stream)


def chat(alias: str, system: str, user: str, **kw: Any) -> Response:
    """One chat turn with model `alias`; the successful call is appended to the ledger."""

    return chat_messages(alias, [{"role": "system", "content": system}, {"role": "user", "content": user}], **kw)


def chat_messages(alias: str, messages: list[dict[str, str]], *, tag: str = "", temperature: float = 0.0,
                  max_tokens: int | None = None, retries: int = 8, client: Client | None = None,
                  ledger: Path | None = None, extra: dict[str, Any] | None = None) -> Response:
    """A chat call with a full message list (multi-turn agents); logged like `chat`."""

    client = client or client_for(alias)
    t_start = time.monotonic()
    for attempt in range(retries + 1):
        try:
            resp = client.chat(messages, temperature=temperature, max_tokens=max_tokens, extra=extra)
            break
        except RateLimit as e:
            if attempt == retries:
                raise
            time.sleep(e.retry_after_seconds or min(300, 15 * 2**attempt))
        except Timeout:
            if attempt == retries:
                raise
            time.sleep(5 * 2**attempt)
        except ClientError as e:
            if attempt == retries or not _SERVER_ERROR.search(str(e)):
                raise
            time.sleep(5 * 2**attempt)
        except (OSError, http.client.HTTPException) as e:
            if attempt == retries:
                raise ClientError(f"network error after {retries + 1} attempts: {type(e).__name__}: {e}") from e
            time.sleep(5 * 2**attempt)
    _log(alias, client, resp, tag=tag, attempts=attempt + 1, seconds_total=time.monotonic() - t_start,
         request_sha256=hashlib.sha256(json.dumps(messages).encode()).hexdigest(), ledger=ledger)
    return resp


def _log(alias: str, client: Client, resp: Response, *, tag: str, attempts: int, seconds_total: float,
         request_sha256: str, ledger: Path | None) -> None:
    now = dt.datetime.now(dt.timezone.utc)
    path = ledger or LEDGER_DIR / f"{now:%Y-%m-%d}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    row = {"ts": now.isoformat(timespec="seconds"), "alias": alias, "endpoint": models.get(alias).endpoint,
           "model_id": client.model, "served_model": resp.model, "tag": tag,
           "prompt_tokens": resp.usage.prompt_tokens, "completion_tokens": resp.usage.completion_tokens,
           "reasoning_tokens": resp.usage.reasoning_tokens, "seconds": round(resp.seconds, 3),
           "seconds_total": round(seconds_total, 3), "attempts": attempts,
           "finish_reason": resp.finish_reason, "request_sha256": request_sha256}
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row) + "\n")


def estimate_tokens(text: str) -> int:
    """Rough token count for browser routes (about 4 characters per token for English text)."""

    return max(1, round(len(text) / 4)) if text else 0


def log_browser(alias: str, prompt: str, reply: str, seconds: float, *, tag: str = "",
                reasoning_shown: str = "", ledger: Path | None = None) -> dict:
    """Ledger row for a call made in a chat UI (e.g. Open Math OS), where no usage is reported.

    `prompt` is everything sent (system instruction included), `reply` the visible answer and
    `reasoning_shown` any visible reasoning trace. Token counts are estimates; hidden reasoning is
    not counted, so list-price costs of browser rows are lower bounds. `seconds` is the measured
    time from sending to the end of the reply.
    """

    m = models.get(alias)
    if m.route != "browser":
        raise ValueError(f"{alias} is an API route; use chat()")
    now = dt.datetime.now(dt.timezone.utc)
    path = ledger or LEDGER_DIR / f"{now:%Y-%m-%d}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    row = {"ts": now.isoformat(timespec="seconds"), "alias": alias, "endpoint": m.endpoint,
           "model_id": m.model_id, "served_model": m.model_id, "tag": tag,
           "prompt_tokens": estimate_tokens(prompt),
           "completion_tokens": estimate_tokens(reply) + estimate_tokens(reasoning_shown),
           "reasoning_tokens": estimate_tokens(reasoning_shown), "seconds": round(seconds, 3),
           "seconds_total": round(seconds, 3), "attempts": 1, "finish_reason": "browser",
           "tokens_estimated": True,
           "request_sha256": hashlib.sha256(prompt.encode()).hexdigest()}
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row) + "\n")
    return row


_THINK = re.compile(r"<think>.*?</think>|\[THINK\].*?\[/THINK\]", re.DOTALL | re.IGNORECASE)


def parse_json_object(text: str, required_key: str) -> dict:
    """Return the last JSON object in `text` that has `required_key` (tolerates reasoning traces, fences)."""

    text = _THINK.sub("", text)
    decoder = json.JSONDecoder(strict=False)
    found: dict | None = None
    for i, ch in enumerate(text):
        if ch != "{":
            continue
        try:
            obj, _ = decoder.raw_decode(text, i)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and required_key in obj:
            found = obj
    if found is None:
        raise ValueError(f"no JSON object with '{required_key}' in model output: {text[:200]!r}")
    return found
