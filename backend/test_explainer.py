from types import SimpleNamespace

import httpx
import pytest
from google.genai import errors

from explainer import (
    FALLBACK_MODELS,
    REQUEST_TIMEOUT_MS,
    SYSTEM_INSTRUCTION,
    GeminiConfigurationError,
    GeminiGenerationError,
    generate_explanation,
)


def test_gemini_explainer_uses_system_instructions_and_does_not_send_key_in_prompt(
    monkeypatch,
):
    captured = {}

    class FakeModels:
        def generate_content(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(text="Costs are high. Review the requested access.")

    class FakeClient:
        models = FakeModels()

        def __init__(self, api_key):
            captured["api_key"] = api_key

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

    monkeypatch.setattr("explainer.genai.Client", FakeClient)
    evidence = {
        "licence_result": {
            "match_status": "not_found",
            "not_found_message": "Not found in the CBK digital credit provider directory.",
        }
    }

    result = generate_explanation(
        evidence,
        language="sw",
        api_key="test-key-not-for-prompt",
        model="gemini-test-model",
    )

    assert result == "Costs are high. Review the requested access."
    assert captured["api_key"] == "test-key-not-for-prompt"
    assert captured["model"] == "gemini-test-model"
    assert "Kiswahili" in captured["contents"]
    assert "test-key-not-for-prompt" not in captured["contents"]
    assert captured["config"].system_instruction == SYSTEM_INSTRUCTION
    assert "never call the lender illegal" in " ".join(SYSTEM_INSTRUCTION.split())


def test_gemini_explainer_requires_an_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    with pytest.raises(GeminiConfigurationError, match="GEMINI_API_KEY"):
        generate_explanation({}, language="en", api_key="")


def fake_gemini(monkeypatch, outcomes):
    """Replace the client; each call returns or raises the next outcome."""
    calls = []
    remaining = iter(outcomes)

    class FakeModels:
        def generate_content(self, **kwargs):
            calls.append(kwargs)
            outcome = next(remaining)
            if isinstance(outcome, Exception):
                raise outcome
            return SimpleNamespace(text=outcome)

    class FakeClient:
        models = FakeModels()

        def __init__(self, api_key):
            pass

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

    monkeypatch.setattr("explainer.genai.Client", FakeClient)
    return calls


def api_error(code):
    return errors.APIError(code, {"error": {"code": code, "message": "test"}})


@pytest.mark.parametrize(
    "failure",
    [api_error(503), api_error(429), api_error(404), httpx.ReadTimeout("slow"), ""],
    ids=["overloaded", "quota", "retired", "timeout", "empty"],
)
def test_explainer_falls_back_when_the_configured_model_is_unavailable(
    monkeypatch, failure
):
    calls = fake_gemini(monkeypatch, [failure, "A clear verdict."])

    result = generate_explanation({}, "en", api_key="key", model="primary")

    assert result == "A clear verdict."
    assert [call["model"] for call in calls] == ["primary", FALLBACK_MODELS[0]]
    assert calls[0]["config"].http_options.timeout == REQUEST_TIMEOUT_MS


def test_explainer_does_not_try_other_models_when_the_key_is_rejected(monkeypatch):
    calls = fake_gemini(monkeypatch, [api_error(403)])

    with pytest.raises(GeminiGenerationError):
        generate_explanation({}, "en", api_key="key", model="primary")

    assert len(calls) == 1


def test_explainer_reports_an_error_when_every_model_times_out(monkeypatch):
    calls = fake_gemini(
        monkeypatch, [httpx.ReadTimeout("slow")] * (1 + len(FALLBACK_MODELS))
    )

    with pytest.raises(GeminiGenerationError):
        generate_explanation({}, "en", api_key="key", model="primary")

    assert len(calls) == 1 + len(FALLBACK_MODELS)
