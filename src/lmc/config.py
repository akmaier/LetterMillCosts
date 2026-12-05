"""Endpoint configuration. Tokens are read at runtime from key files outside the repository.

Lookup order for `config/endpoints.toml`: $LMC_CONFIG, then `<repo>/config/endpoints.toml`, then the
template `<repo>/config/endpoints.example.toml` (whose paths match the authors' machine).
"""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


class ConfigError(RuntimeError):
    pass


@dataclass(frozen=True)
class Endpoint:
    name: str
    base_url: str
    api_key: str

    def __repr__(self) -> str:  # never show the key
        return f"Endpoint(name={self.name!r}, base_url={self.base_url!r}, api_key=<hidden>)"


def config_path() -> Path:
    if os.environ.get("LMC_CONFIG"):
        return Path(os.environ["LMC_CONFIG"]).expanduser()
    local = REPO / "config" / "endpoints.toml"
    return local if local.exists() else REPO / "config" / "endpoints.example.toml"


def _load() -> dict:
    path = config_path()
    if not path.exists():
        raise ConfigError(f"no endpoint config at {path}")
    with path.open("rb") as fh:
        return tomllib.load(fh)


def endpoint_names() -> list[str]:
    return sorted(_load().get("endpoints", {}))


def endpoint(name: str) -> Endpoint:
    table = _load().get("endpoints", {}).get(name)
    if table is None:
        raise ConfigError(f"endpoint {name!r} not in {config_path()}")
    base_url = table.get("base_url", "")
    key = os.environ.get(table.get("key_env", ""), "").strip() if table.get("key_env") else ""
    if not key and table.get("key_file"):
        kf = Path(table["key_file"]).expanduser()
        if not kf.exists():
            raise ConfigError(f"endpoint {name!r}: key file {kf} does not exist")
        with kf.open("rb") as fh:
            llm = tomllib.load(fh).get("llm", {})
        key = str(llm.get("api_key", "")).strip()
        base_url = base_url or llm.get("base_url", "")
    if not key or key.startswith("<") or key.endswith("..."):
        raise ConfigError(f"endpoint {name!r}: no API key (set {table.get('key_env')} or the key file)")
    if not base_url:
        raise ConfigError(f"endpoint {name!r}: no base_url")
    return Endpoint(name=name, base_url=base_url.rstrip("/"), api_key=key)


def mailto() -> str:
    for var in ("LMC_MAILTO", "AMLR_MAILTO"):
        if os.environ.get(var, "").strip():
            return os.environ[var].strip()
    value = str(_load().get("metadata", {}).get("mailto", "")).strip()
    if not value:
        raise ConfigError("no contact address: set LMC_MAILTO or [metadata].mailto in config/endpoints.toml")
    return value


def private_dir() -> Path:
    """Private store for personal data, objection texts and full texts (outside any git repository)."""

    path = Path(os.environ.get("LMC_PRIVATE", Path.home() / "LetterMillCosts-private")).expanduser()
    if (REPO in path.resolve().parents) or path.resolve() == REPO:
        raise ConfigError(f"private store {path} must lie outside the repository")
    path.mkdir(parents=True, exist_ok=True)
    return path


def tdm_key(section: str, field: str) -> str:
    """Publisher TDM key from the local TDM file ($LMC_TDM_CONFIG, default ~/.config/amlr/tdm_api.toml)."""

    path = Path(os.environ.get("LMC_TDM_CONFIG", Path.home() / ".config" / "amlr" / "tdm_api.toml")).expanduser()
    if not path.exists():
        raise ConfigError(f"no TDM key file at {path}")
    with path.open("rb") as fh:
        value = str(tomllib.load(fh).get(section, {}).get(field, "")).strip()
    if not value:
        raise ConfigError(f"{path} has no [{section}].{field}")
    return value
