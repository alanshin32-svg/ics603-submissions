"""TestClient coverage of TESTING.md's four required Step 3 integration rows."""

from importlib import import_module

import pytest
from pydantic_ai.messages import ModelRequest, TextPart, UserPromptPart
from pydantic_ai.models.function import FunctionModel


@pytest.mark.parametrize(
    ("field", "value", "expected_location", "expected_type", "expected_message"),
    [
        ("message", "", ["body"], "value_error",
         "The latest message must be a nonblank user message."),
        ("message", " \t\n", ["body"], "value_error",
         "The latest message must be a nonblank user message."),
        ("system_prompt", "", ["body", "system_prompt"], "string_too_short",
         "String should have at least 1 character"),
        ("system_prompt", " \t\n", ["body"], "value_error",
         "Study instructions cannot be blank."),
        ("model", "not-a-supported-model", ["body", "model"], "literal_error",
         "'gpt-6-luna', 'claude-haiku-4.5' or 'gemini-3.5-flash-lite'"),
        ("role", "system", ["body", "messages", 0, "role"], "literal_error",
         "Input should be 'user' or 'assistant'"),
        ("settings", {"reasoning_effort": "medium", "temperature": 0,
                      "max_output_tokens": 1024}, ["body"], "value_error",
         "GPT-6 Luna temperature is available only when reasoning is none."),
    ],
    ids=["empty-message", "whitespace-message", "empty-instructions",
         "whitespace-instructions", "unsupported-model", "invalid-role",
         "incompatible-settings"],
)
def test_invalid_input_rejected_before_model_call(
    client, chat_payload, controlled_model, field, value,
    expected_location, expected_type, expected_message,
):
    """Row 1: reject input with a relevant validation error and no model call."""
    if field == "message":
        chat_payload["messages"][0]["text"] = value
    elif field == "role":
        chat_payload["messages"][0]["role"] = value
    else:
        chat_payload[field] = value

    response = client.post("/chat", json=chat_payload)

    assert response.status_code == 422
    assert controlled_model == []
    errors = response.json()["detail"]
    assert isinstance(errors, list) and errors
    assert any(
        error["loc"] == expected_location
        and error["type"] == expected_type
        and expected_message in error["msg"]
        for error in errors
    ), errors


def test_success_returns_reply_usage_and_cost(client, chat_payload, controlled_model):
    """Row 2: use the table's literal reply, usage, and Luna cost oracle."""
    response = client.post("/chat", json=chat_payload)

    assert response.status_code == 200
    data = response.json()
    assert data["reply"] == "Study reply"
    assert data["input_tokens"] == 1000
    assert data["output_tokens"] == 2000
    assert data["estimated_cost_usd"] == 0.0011
    assert len(controlled_model) == 1


def test_follow_up_includes_current_instructions_and_ordered_history(
    client, chat_payload, controlled_model
):
    """Row 3: capture both FunctionModel messages and AgentInfo over two turns."""
    from pharmaphriend.catalog import APP_SCOPE_INSTRUCTIONS

    first_response = client.post("/chat", json=chat_payload)
    assert first_response.status_code == 200
    original_instructions = chat_payload["system_prompt"]
    chat_payload["system_prompt"] = "Quiz me on the medication concepts instead."
    chat_payload["messages"].extend([
        {"role": "assistant", "text": first_response.json()["reply"]},
        {"role": "user", "text": "What did I just ask about?"},
    ])

    response = client.post("/chat", json=chat_payload)

    assert response.status_code == 200
    assert len(controlled_model) == 2
    _, first_info = controlled_model[0]
    messages, info = controlled_model[1]
    assert first_info.instructions == (
        original_instructions + "\n\n" + APP_SCOPE_INSTRUCTIONS
    )
    assert info.instructions == (
        "Quiz me on the medication concepts instead.\n\n" + APP_SCOPE_INSTRUCTIONS
    )
    assert original_instructions not in info.instructions
    turns = [
        ("user", part.content) if isinstance(message, ModelRequest)
        else ("assistant", part.content)
        for message in messages
        for part in message.parts
        if isinstance(part, (UserPromptPart, TextPart))
    ]
    assert turns == [
        ("user", "What are statins?"),
        ("assistant", "Study reply"),
        ("user", "What did I just ask about?"),
    ]


def test_model_failure_returns_useful_error(client, chat_payload, monkeypatch):
    """Row 4: generic model failure returns 502 and recovery guidance."""
    api_module = import_module("pharmaphriend.model_adapter")

    calls = []

    def fail(messages, info):
        calls.append((messages, info))
        raise RuntimeError("Controlled model failure")

    model = FunctionModel(fail)
    monkeypatch.setattr(api_module, "get_model", lambda model_id: model)

    response = client.post("/chat", json=chat_payload)

    assert response.status_code == 502
    assert len(calls) == 1
    data = response.json()
    assert "reply" not in data
    assert "failed" in data["detail"].lower()
    assert "retry" in data["detail"].lower()
    assert "gateway" in data["detail"].lower()
