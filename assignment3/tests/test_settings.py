"""Model-specific acceptance/rejection from TESTING.md, without an Agent."""

import pytest
from pydantic import ValidationError

from pharmaphriend.schemas import ChatRequest

ACCEPTED = (
    [
        pytest.param(
            "gpt-6-luna", {"reasoning_effort": effort}, id=f"luna-{effort}-unset-temp"
        )
        for effort in ("none", "low", "medium", "high", "xhigh")
    ]
    + [
        pytest.param(
            "gpt-6-luna",
            {"reasoning_effort": "none", "temperature": temp},
            id=f"luna-none-temp-{temp}",
        )
        for temp in (0, 1, 2)
    ]
    + [
        pytest.param("claude-haiku-4.5", settings, id=f"claude-{index}")
        for index, settings in enumerate(
            [
                {},
                {"reasoning_effort": None},
                {"temperature": 0},
                {"temperature": 0.5},
                {"temperature": 1},
                {"reasoning_effort": None, "temperature": 0},
                {"reasoning_effort": None, "temperature": 0.5},
                {"reasoning_effort": None, "temperature": 1},
            ]
        )
    ]
    + [
        pytest.param(
            "gemini-3.5-flash-lite",
            {"reasoning_effort": effort, **temp},
            id=f"gemini-{effort}-{index}",
        )
        for effort in ("minimal", "medium", "high")
        for index, temp in enumerate(({}, {"temperature": None}))
    ]
)

REJECTED = (
    [
        pytest.param(
            "gpt-6-luna",
            {"reasoning_effort": effort, "temperature": temp},
            "temperature",
            id=f"luna-{effort}-temp-{temp}",
        )
        for effort in ("low", "medium", "high", "xhigh")
        for temp in (0, 1, 2)
    ]
    + [
        pytest.param(
            "gpt-6-luna", settings, "reasoning", id=f"luna-invalid-effort-{index}"
        )
        for index, settings in enumerate(
            (
                {"reasoning_effort": "max"},
                {"reasoning_effort": "minimal"},
                {},
                {"reasoning_effort": None},
            )
        )
    ]
    + [
        pytest.param(
            "gpt-6-luna",
            {"reasoning_effort": "none", "temperature": temp},
            "temperature",
            id=f"luna-outside-temp-{temp}",
        )
        for temp in (-0.1, 2.1)
    ]
    + [
        pytest.param(
            "claude-haiku-4.5",
            {"reasoning_effort": effort},
            "reasoning",
            id=f"claude-effort-{effort}",
        )
        for effort in ("none", "low", "medium", "high", "xhigh", "minimal", "Off")
    ]
    + [
        pytest.param(
            "claude-haiku-4.5",
            {"temperature": temp},
            "temperature",
            id=f"claude-outside-temp-{temp}",
        )
        for temp in (-0.1, 1.1)
    ]
    + [
        pytest.param(
            "gemini-3.5-flash-lite",
            settings,
            "reasoning",
            id=f"gemini-invalid-effort-{index}",
        )
        for index, settings in enumerate(
            (
                {"reasoning_effort": "none"},
                {"reasoning_effort": "low"},
                {"reasoning_effort": "xhigh"},
                {"reasoning_effort": "max"},
                {},
                {"reasoning_effort": None},
            )
        )
    ]
    + [
        pytest.param(
            "gemini-3.5-flash-lite",
            {"reasoning_effort": effort, "temperature": temp},
            "temperature",
            id=f"gemini-{effort}-temp-{temp}",
        )
        for effort in ("minimal", "medium", "high")
        for temp in (0, 1, 2)
    ]
)


@pytest.mark.parametrize(("model", "settings"), ACCEPTED)
def test_model_accepts_compatible_settings(chat_payload, model, settings):
    chat_payload["model"] = model
    chat_payload["settings"] = {"max_output_tokens": 1024, **settings}
    request = ChatRequest.model_validate(chat_payload)
    assert request.model == model
    assert request.settings.model_dump(exclude_unset=True) == chat_payload["settings"]


@pytest.mark.parametrize(("model", "settings", "error"), REJECTED)
def test_model_rejects_incompatible_settings(chat_payload, model, settings, error):
    chat_payload["model"] = model
    chat_payload["settings"] = {"max_output_tokens": 1024, **settings}
    with pytest.raises(ValidationError, match=error):
        ChatRequest.model_validate(chat_payload)
