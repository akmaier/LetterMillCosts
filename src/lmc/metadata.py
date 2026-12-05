"""Polite, rate-limited access to Crossref, OpenAlex and Unpaywall (no key, contact address required).

Used to select open papers with public code and data for the study and to fetch open-access full
texts. Adapted from the `amlr` HttpClient of ActiveMatterLivingReview.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from . import config


class Polite:
    def __init__(self, requests_per_sec: float = 3.0, retries: int = 4, timeout: float = 60.0) -> None:
        self.mailto = config.mailto()
        self.interval = 1.0 / requests_per_sec
        self.retries = retries
        self.timeout = timeout
        self._last = 0.0

    def _get(self, url: str) -> bytes:
        for attempt in range(self.retries + 1):
            wait = self.interval - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()
            req = urllib.request.Request(url, headers={"User-Agent": f"LetterMillCosts/0.1 (mailto:{self.mailto})"})
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    return r.read()
            except urllib.error.HTTPError as e:
                if e.code not in (429, 500, 502, 503, 504) or attempt == self.retries:
                    raise
                ra = e.headers.get("Retry-After", "")
                time.sleep(int(ra) if ra.isdigit() else 2 ** (attempt + 1))
            except (urllib.error.URLError, TimeoutError):
                if attempt == self.retries:
                    raise
                time.sleep(2 ** (attempt + 1))
        raise AssertionError("unreachable")

    def json(self, url: str, params: dict[str, Any] | None = None) -> Any:
        if params:
            url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
        return json.loads(self._get(url))

    def openalex(self, path: str, **params: Any) -> Any:
        return self.json(f"https://api.openalex.org/{path.lstrip('/')}", {**params, "mailto": self.mailto})

    def crossref(self, path: str, **params: Any) -> Any:
        return self.json(f"https://api.crossref.org/{path.lstrip('/')}", {**params, "mailto": self.mailto})

    def unpaywall(self, doi: str) -> Any:
        return self.json(f"https://api.unpaywall.org/v2/{urllib.parse.quote(doi)}", {"email": self.mailto})

    def download(self, url: str) -> bytes:
        return self._get(url)
