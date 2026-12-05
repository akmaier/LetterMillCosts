"""Models used in the study: where they are served for free, and their OpenRouter price ID.

The NHR@FAU gateway and NVIDIA NIM serve these models to us at no charge. Money cost is therefore
computed from OpenRouter list prices of the same model (`prices.py`), so that the cost of a
letter mill paying for compute can be stated. Served IDs were checked with `lmc models` on
2026-12-05; the catalogs change, so re-check before a run and record the date.

`price_note` marks mappings where the OpenRouter ID is not obviously the identical checkpoint.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Model:
    alias: str
    endpoint: str          # key in config/endpoints.toml
    model_id: str          # ID on that endpoint
    openrouter_id: str     # ID on https://openrouter.ai/api/v1/models for pricing
    price_note: str = ""
    route: str = "api"     # "api": called by lmc.llm.chat; "browser": chat UI driven in Chrome
    stream: bool = False   # stream the response (long reasoning requests otherwise drop idle connections)


MODELS: dict[str, Model] = {m.alias: m for m in [
    # NHR@FAU LLM gateway
    Model("deepseek-v4-flash", "nhr", "deepseek-ai/DeepSeek-V4-Flash-0731", "deepseek/deepseek-v4-flash-0731"),
    Model("gpt-oss-120b", "nhr", "gpt-oss-120b", "openai/gpt-oss-120b"),
    Model("qwen3.6-35b", "nhr", "Qwen/Qwen3.6-35B-A3B-FP8", "qwen/qwen3.6-35b-a3b",
          price_note="NHR serves an FP8 quantisation"),
    # NVIDIA NIM (build.nvidia.com)
    Model("nemotron-3-ultra", "nim", "nvidia/nemotron-3-ultra-550b-a55b", "nvidia/nemotron-3-ultra-550b-a55b"),
    Model("kimi-k3.1-pro", "nim", "moonshotai/kimi-k3.1-pro", "moonshotai/kimi-k3.1-pro"),
    Model("mistral-large-4", "nim", "mistralai/mistral-large-4-1t-a52b", "mistralai/mistral-large-4-0",
          price_note="check that OpenRouter's mistral-large-4-0 is the same 1T-A52B checkpoint", stream=True),
    # Open Math OS (os.openmathmodel.org): chat UI only, no API key; driven by Claude in Chrome
    # (docs/OPENMATH.md) and logged with lmc.llm.log_browser. Tokens are estimated from text.
    Model("mistral-large-4-openmath", "openmath", "Mistral Large 4.0", "mistralai/mistral-large-4-0",
          price_note="browser route; tokens estimated, hidden reasoning not counted", route="browser"),
]}


def get(alias: str) -> Model:
    try:
        return MODELS[alias]
    except KeyError:
        raise KeyError(f"unknown model alias {alias!r}; known: {', '.join(MODELS)}") from None
