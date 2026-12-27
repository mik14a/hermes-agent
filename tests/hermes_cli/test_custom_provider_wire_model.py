"""``models.<key>.model`` is the OpenAI-compat wire name; the dict key stays in-app."""

from hermes_cli.config_providers import (
    get_custom_provider_context_length,
    get_custom_provider_wire_model,
    resolve_configured_model_key,
    resolve_configured_wire_model,
)
from hermes_cli.model_switch import _declared_model_ids


KEY = "Mistral 5 Nano"
WIRE = "nemochonk-ultra"
BASE = "http://127.0.0.1:8080/v1"
MODELS = {
    KEY: {
        "model": WIRE,
        "context_length": 262144,
        "reasoning_efforts": ["none", "high"],
    }
}
CUSTOM = [{"base_url": BASE, "models": MODELS}]


def test_absent_nested_model_keeps_the_key_on_the_wire():
    models = {"qwen3.5:27b:q4_k_m": {"context_length": 64000}}
    assert resolve_configured_wire_model(models, "qwen3.5:27b:q4_k_m") == "qwen3.5:27b:q4_k_m"
    assert resolve_configured_model_key(models, "qwen3.5:27b:q4_k_m") == "qwen3.5:27b:q4_k_m"


def test_nested_model_is_the_wire_name_and_the_key_stays_in_app():
    assert resolve_configured_wire_model(MODELS, KEY) == WIRE
    assert resolve_configured_model_key(MODELS, KEY) == KEY
    assert resolve_configured_model_key(MODELS, WIRE) == KEY
    assert resolve_configured_wire_model(MODELS, WIRE) == WIRE
    assert _declared_model_ids(MODELS) == [KEY]


def test_route_lookup_sends_nested_model_and_keeps_context_length_on_the_key():
    assert get_custom_provider_wire_model(KEY, BASE, CUSTOM) == WIRE
    assert get_custom_provider_wire_model(WIRE, BASE, CUSTOM) == WIRE
    assert get_custom_provider_context_length(KEY, BASE, CUSTOM) == 262144
    assert get_custom_provider_context_length(WIRE, BASE, CUSTOM) == 262144


def test_undeclared_live_id_is_unchanged():
    assert get_custom_provider_wire_model("other-model", BASE, CUSTOM) == "other-model"
