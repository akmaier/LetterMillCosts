"""Small OpenAI-compatible chat client (NHR@FAU gateway, NVIDIA NIM, any compatible endpoint).

Adapted from the `amlr` package of ActiveMatterLivingReview; extended to return token usage and
wall time, which the cost study needs. Standard library only.
"""

from __future__ import annotations

import json
import socket
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Callable


class ClientError(RuntimeError):
    pass


class RateLimit(ClientError):
    def __init__(self, message: str, retry_after_seconds: int | None = None) -> None:
        super().__init__(message)
        self.retry_after_seconds = retry_after_seconds


class Timeout(ClientError):
    pass


@dataclass(frozen=True)
class Usage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    reasoning_tokens: int = 0   # part of completion_tokens where the endpoint reports it

    @classmethod
    def from_raw(cls, raw: dict[str, Any]) -> "Usage":
        u = raw.get("usage") or {}
        details = u.get("completion_tokens_details") or {}
        return cls(int(u.get("prompt_tokens") or 0), int(u.get("completion_tokens") or 0),
                   int(details.get("reasoning_tokens") or 0))


@dataclass(frozen=True)
class Response:
    content: str
    reasoning: str
    finish_reason: str
    model: str
    usage: Usage
    seconds: float
    raw: dict[str, Any] = field(repr=False)


Transport = Callable[[str, dict[str, str], bytes, float], dict[str, Any]]


class Client:
    """Chat client bound to one endpoint and one model. Reads no credentials itself."""

    def __init__(self, *, base_url: str, api_key: str, model: str, timeout_seconds: float = 300.0,
                 transport: Transport | None = None, stream: bool = False) -> None:
        self.base_url = base_url.rstrip("/")
        self.stream = stream
        self._api_key = api_key
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.transport = transport

    def chat(self, messages: list[dict[str, str]], *, temperature: float = 0.0, max_tokens: int | None = None,
             extra: dict[str, Any] | None = None) -> Response:
        """No output cap unless one is passed explicitly: the endpoint's model maximum applies."""
        payload = {"model": self.model, "messages": messages, "temperature": temperature, **(extra or {})}
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        body = json.dumps(payload).encode("utf-8")
        headers = {"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json",
                   "Accept": "application/json"}
        url = f"{self.base_url}/chat/completions"
        t0 = time.monotonic()
        if self.stream and not self.transport:
            payload["stream"] = True
            payload["stream_options"] = {"include_usage": True}
            data = self._post_stream(url, headers, json.dumps(payload).encode("utf-8"))
        else:
            data = (self.transport(url, headers, body, self.timeout_seconds) if self.transport
                    else self._post(url, headers, body))
        return self._parse(data, time.monotonic() - t0)

    def _post_stream(self, url: str, headers: dict[str, str], body: bytes) -> dict[str, Any]:
        """Server-sent events; keeps long reasoning requests alive. Reassembled into a normal response."""

        req = urllib.request.Request(url, data=body, headers={**headers, "Accept": "text/event-stream"}, method="POST")
        content, reasoning, finish, model, usage = [], [], "", self.model, None
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as r:
                for raw in r:
                    line = raw.decode("utf-8", errors="replace").strip()
                    if not line.startswith("data:"):
                        continue
                    chunk = line[5:].strip()
                    if chunk == "[DONE]":
                        break
                    ev = json.loads(chunk)
                    model = ev.get("model") or model
                    usage = ev.get("usage") or usage
                    for ch in ev.get("choices") or []:
                        d = ch.get("delta") or {}
                        content.append(d.get("content") or "")
                        reasoning.append(d.get("reasoning_content") or d.get("reasoning") or "")
                        finish = ch.get("finish_reason") or finish
        except urllib.error.HTTPError as exc:
            ra = exc.headers.get("Retry-After", "")
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            if exc.code in (429, 503):
                raise RateLimit(f"HTTP {exc.code}: {detail}", int(ra) if ra.strip().isdigit() else None) from exc
            raise ClientError(f"HTTP {exc.code}: {detail}") from exc
        except (TimeoutError, socket.timeout) as exc:
            raise Timeout(f"timed out after {self.timeout_seconds:g}s") from exc
        return {"model": model, "usage": usage or {},
                "choices": [{"message": {"content": "".join(content), "reasoning_content": "".join(reasoning)},
                             "finish_reason": finish}]}

    def list_models(self) -> list[str]:
        req = urllib.request.Request(f"{self.base_url}/models",
                                     headers={"Authorization": f"Bearer {self._api_key}"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return sorted(m["id"] for m in json.load(r).get("data", []))

    def _post(self, url: str, headers: dict[str, str], body: bytes) -> dict[str, Any]:
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            ra = exc.headers.get("Retry-After", "")
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            if exc.code in (429, 503):
                raise RateLimit(f"HTTP {exc.code}: {detail}", int(ra) if ra.strip().isdigit() else None) from exc
            raise ClientError(f"HTTP {exc.code}: {detail}") from exc
        except (TimeoutError, socket.timeout) as exc:
            raise Timeout(f"timed out after {self.timeout_seconds:g}s") from exc
        except urllib.error.URLError as exc:
            raise ClientError(f"request failed: {exc}") from exc
        except json.JSONDecodeError as exc:
            raise ClientError(f"invalid JSON: {exc}") from exc

    def _parse(self, data: dict[str, Any], seconds: float) -> Response:
        choices = data.get("choices") or []
        if not choices:
            raise ClientError(f"response had no choices: {str(data)[:300]}")
        msg = choices[0].get("message") or {}
        reasoning = str(msg.get("reasoning_content") or msg.get("reasoning") or "")
        return Response(content=str(msg.get("content") or ""), reasoning=reasoning,
                        finish_reason=str(choices[0].get("finish_reason") or ""),
                        model=str(data.get("model") or self.model), usage=Usage.from_raw(data),
                        seconds=seconds, raw=data)
