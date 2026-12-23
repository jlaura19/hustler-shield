from types import SimpleNamespace

import pytest

from explainer import (
    SYSTEM_INSTRUCTION,
    GeminiConfigurationError,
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
