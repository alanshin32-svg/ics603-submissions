"""Shared protection against real-provider requests in the pytest process."""

from importlib import import_module

import pytest
from pydantic_ai import models


@pytest.fixture(autouse=True)
def block_real_model_requests(monkeypatch):
    monkeypatch.setattr(models, "ALLOW_MODEL_REQUESTS", False)


@pytest.fixture
def client(monkeypatch):
    # Do not load local .env credentials while importing the application.
    # Nonempty whitespace prevents dotenv from replacing these empty values.
    monkeypatch.setenv("LLM_API_GATEWAY", " ")
    monkeypatch.setenv("LLM_API_TOKEN", " ")
    from fastapi.testclient import TestClient

    from pharmaphriend.routes import api

    with TestClient(api) as test_client:
        yield test_client


@pytest.fixture
def chat_payload():
    return {
        "model": "gpt-6-luna",
        "system_prompt": "Explain medication concepts concisely.",
        "settings": {"reasoning_effort": "medium", "max_output_tokens": 1024},
        "messages": [{"role": "user", "text": "What are statins?"}],
    }


@pytest.fixture
def controlled_model(monkeypatch, client):
    api_module = import_module("pharmaphriend.model_adapter")
    from pydantic_ai.messages import ModelResponse, TextPart
    from pydantic_ai.models.function import FunctionModel
    from pydantic_ai.usage import RequestUsage

    calls = []

    def respond(messages, info):
        calls.append((messages, info))
        return ModelResponse(
            parts=[TextPart(content="Study reply")],
            usage=RequestUsage(input_tokens=1000, output_tokens=2000),
        )

    model = FunctionModel(respond)
    monkeypatch.setattr(api_module, "get_model", lambda model_id: model)
    return calls
