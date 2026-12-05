import json

from lmc import llm, prices



def fake_transport(url, headers, body, timeout):
    assert url.endswith("/chat/completions")
    req = json.loads(body)
    return {"model": req["model"], "choices": [{"message": {"content": '{"verdict": "ok"}'}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 40,
                      "completion_tokens_details": {"reasoning_tokens": 30}}}


def test_chat_logs_usage(tmp_path):
    ledger = tmp_path / "calls.jsonl"
    client = llm.client_for("deepseek-v4-flash", transport=fake_transport)
    r = llm.chat("deepseek-v4-flash", "s", "u", tag="test:1", client=client, ledger=ledger)
    assert llm.parse_json_object(r.content, "verdict") == {"verdict": "ok"}
    row = json.loads(ledger.read_text())
    assert (row["prompt_tokens"], row["completion_tokens"], row["reasoning_tokens"]) == (100, 40, 30)
    assert row["endpoint"] == "nhr" and "content" not in row


def test_cost():
    p = {"models": {"m": {"usd_per_mtok_prompt": 1.0, "usd_per_mtok_completion": 4.0}}}
    assert abs(prices.cost_usd({"alias": "m", "prompt_tokens": 1_000_000, "completion_tokens": 500_000}, p) - 3.0) < 1e-9


def test_endpoint_repr_hides_key():
    from lmc.config import Endpoint
    assert "secret" not in repr(Endpoint(name="x", base_url="http://x", api_key="secret"))


def test_parse_json_with_think():
    assert llm.parse_json_object('<think>{"verdict": 1}</think> ```json\n{"verdict": 2}\n```', "verdict") == {"verdict": 2}


def test_browser_route(tmp_path):
    import pytest
    with pytest.raises(ValueError):
        llm.client_for("mistral-large-4-openmath")
    ledger = tmp_path / "b.jsonl"
    row = llm.log_browser("mistral-large-4-openmath", "x" * 400, "y" * 80, 42.0, tag="pilot:1", ledger=ledger)
    assert (row["prompt_tokens"], row["completion_tokens"], row["tokens_estimated"]) == (100, 20, True)
    assert json.loads(ledger.read_text())["endpoint"] == "openmath"
