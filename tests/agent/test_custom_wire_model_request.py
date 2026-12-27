"""Request kwargs send ``models.<key>.model`` while the agent keeps the key."""

from pathlib import Path
from types import SimpleNamespace

from agent.chat_completion_helpers import _apply_custom_wire_model
from agent.reasoning_effort import declared_reasoning_efforts


KEY = "Mistral 5 Nano"
WIRE = "nemochonk-ultra"
BASE = "http://127.0.0.1:8080/v1"


def _write_config(home: Path) -> None:
    home.mkdir(parents=True, exist_ok=True)
    (home / "config.yaml").write_text(
        "providers:\n"
        "  strata:\n"
        f"    api: {BASE}\n"
        "    transport: chat_completions\n"
        "    models:\n"
        f'      "{KEY}":\n'
        f"        model: {WIRE}\n"
        "        context_length: 262144\n"
        "        reasoning_efforts: [none, high]\n",
        encoding="utf-8",
    )


def test_apply_custom_wire_model_sends_nested_model(tmp_path, monkeypatch):
    home = tmp_path / "hermes"
    _write_config(home)
    monkeypatch.setenv("HERMES_HOME", str(home))
    kwargs = {"model": KEY, "messages": []}
    _apply_custom_wire_model(SimpleNamespace(model=KEY, base_url=BASE), kwargs)
    assert kwargs["model"] == WIRE


def test_apply_custom_wire_model_leaves_transport_rewrite_alone(tmp_path, monkeypatch):
    home = tmp_path / "hermes"
    _write_config(home)
    monkeypatch.setenv("HERMES_HOME", str(home))
    kwargs = {"model": "already-rewritten", "messages": []}
    _apply_custom_wire_model(SimpleNamespace(model=KEY, base_url=BASE), kwargs)
    assert kwargs["model"] == "already-rewritten"


def test_declared_efforts_follow_the_in_app_key(tmp_path, monkeypatch):
    home = tmp_path / "hermes"
    _write_config(home)
    monkeypatch.setenv("HERMES_HOME", str(home))
    assert declared_reasoning_efforts(base_url=BASE, model=KEY) == ("none", "high")
    assert declared_reasoning_efforts(base_url=BASE, model=WIRE) == ("none", "high")
