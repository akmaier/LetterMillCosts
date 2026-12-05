"""Open-access full texts for the target papers, stored in the private store (licensed text never enters git).

Routes: the Unpaywall PDF link, then the Elsevier full-text API (local TDM key) for Elsevier/Cell Press
papers. Text is extracted with `pdftotext` in reading order (poppler); zero-width characters are removed.
"""

from __future__ import annotations

import re
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

from . import config
from .metadata import Polite

CODE_URL = re.compile(r"https?://(?:www\.)?(?:github\.com|gitlab\.com|zenodo\.org|huggingface\.co|codeocean\.com|figshare\.com)/[^\s)\]>,;\"']+",
                      re.IGNORECASE)


def paper_dir(pid: str) -> Path:
    d = config.private_dir() / "papers" / pid
    d.mkdir(parents=True, exist_ok=True)
    return d


def fetch(pid: str, doi: str, api: Polite | None = None, arxiv: str = "") -> Path:
    """Return the path of `<private>/papers/<pid>/paper.txt`, fetching it if missing.

    `arxiv` (an arXiv ID) is used when the publisher PDF cannot be fetched; the preprint may differ from the
    version of record, which is noted in the pilot paper list.
    """

    out = paper_dir(pid) / "paper.txt"
    if out.exists() and out.stat().st_size > 5000:
        return out
    api = api or Polite()
    loc = api.unpaywall(doi).get("best_oa_location") or {}
    urls = [u for u in (loc.get("url_for_pdf"), f"https://arxiv.org/pdf/{arxiv}" if arxiv else None) if u]
    for url in urls:
        pdf = paper_dir(pid) / "paper.pdf"
        try:
            pdf.write_bytes(api.download(url))
        except Exception:  # noqa: BLE001 - try the next route
            continue
        if pdf.read_bytes()[:5] == b"%PDF-":
            subprocess.run(["pdftotext", str(pdf), str(out)], check=True)
            out.write_text(_clean(out.read_text(errors="replace")))
            (paper_dir(pid) / "source.txt").write_text(url + "\n")
            return out
        pdf.unlink()
    if doi.lower().startswith("10.1016/"):
        key = config.tdm_key("elsevier", "api_key")
        url = f"https://api.elsevier.com/content/article/doi/{urllib.parse.quote(doi)}?httpAccept=text/plain"
        req = urllib.request.Request(url, headers={"X-ELS-APIKey": key, "User-Agent": "LetterMillCosts/0.1"})
        with urllib.request.urlopen(req, timeout=120) as r:
            out.write_bytes(r.read())
        return out
    raise RuntimeError(f"{pid}: no open full-text route for {doi}")


def _clean(text: str) -> str:
    return re.sub("[\u200b\u200c\u200d\u2060\ufeff]", "", text)


def code_urls(text: str) -> list[str]:
    seen: list[str] = []
    flat = re.sub(r"(https?://\S*)\n(\S)", r"\1\2", _clean(text))  # URLs broken across lines
    for m in CODE_URL.finditer(flat):
        url = m.group(0).rstrip(".")
        if url not in seen:
            seen.append(url)
    return seen
