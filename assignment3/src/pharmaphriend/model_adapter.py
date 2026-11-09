"""PydanticAI boundary for gateway configuration, conversation conversion, and execution."""

import base64
import os
from typing import cast

from dotenv import load_dotenv
from openai.types.shared import ReasoningEffort as ProviderReasoningEffort
from pydantic_ai import Agent, BinaryContent
from pydantic_ai.messages import ModelRequest, ModelResponse, TextPart, UserPromptPart
from pydantic_ai.models import Model
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.models.openai import OpenAIChatModel, OpenAIChatModelSettings
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.usage import RequestUsage

from . import catalog as c
from .errors import FailureKind, ModelFailure
from .schemas import ChatMessage, ChatRequest, ModelReply

FAKE_REPLY = "This is a fixed fake reply for browser testing."


def _fake_response(_messages, _info) -> ModelResponse:
    return ModelResponse(
        parts=[TextPart(content=FAKE_REPLY)],
        usage=RequestUsage(input_tokens=123, output_tokens=45),
    )


def gateway_provider_from_environment() -> OpenAIProvider | None:
    """Prepare the provider from server-only environment values."""
    load_dotenv()
    gateway = os.getenv("LLM_API_GATEWAY", "").strip()
    token = os.getenv("LLM_API_TOKEN", "").strip()
    if not gateway or not token:
        return None
    return OpenAIProvider(base_url=gateway, api_key=token)


def get_model(model_id: c.ModelId) -> Model:
    """Create the gateway model in one place so tests can substitute a fake."""
    if os.getenv("PHARMA_FAKE_MODE") == "1":
        return FunctionModel(_fake_response)

    gateway_provider = gateway_provider_from_environment()
    if gateway_provider is None:
        raise ModelFailure(
            FailureKind.CONFIGURATION,
            detail="The model gateway is not configured. Set LLM_API_GATEWAY and LLM_API_TOKEN in the server environment or local .env file, then restart the app.",
        )

    model_name = (
        os.getenv("CLAUDE_MODEL_ALIAS", c.CLAUDE).strip()
        if model_id == c.CLAUDE
        else model_id
    )
    return OpenAIChatModel(model_name, provider=gateway_provider)


def user_prompt_content(message: ChatMessage) -> str | list[str | BinaryContent]:
    """Keep file data in its original user turn for later conversation follow-ups."""
    if not message.attachments:
        return message.text

    content: list[str | BinaryContent] = []
    for attachment in message.attachments:
        file_bytes = base64.b64decode(attachment.data, validate=True)
        if attachment.media_type == "text/plain":
            text_contents = file_bytes.decode("utf-8-sig")
            content.append(
                f"[Attached text file: {attachment.filename}]\n{text_contents}"
            )
        else:
            content.append(
                BinaryContent(
                    data=file_bytes,
                    media_type="application/pdf",
                    identifier=attachment.filename,
                )
            )
            content.append(f"[Attached PDF: {attachment.filename}]")
    content.append(f"User message: {message.text}")
    return content


async def generate_reply(request: ChatRequest) -> ModelReply:
    model = get_model(request.model)
    instructions = f"{request.system_prompt.rstrip()}\n\n{c.APP_SCOPE_INSTRUCTIONS}"
    agent = Agent(model, instructions=instructions)

    model_settings: OpenAIChatModelSettings = {
        "max_tokens": request.settings.max_output_tokens
    }
    if request.settings.temperature is not None:
        model_settings["temperature"] = request.settings.temperature
    if request.model in (c.LUNA, c.GEMINI):
        model_settings["openai_reasoning_effort"] = cast(
            ProviderReasoningEffort, request.settings.reasoning_effort
        )

    history: list[ModelRequest | ModelResponse] = []
    for message in request.messages[:-1]:
        if message.role == "user":
            history.append(
                ModelRequest(
                    parts=[UserPromptPart(content=user_prompt_content(message))]
                )
            )
        else:
            history.append(ModelResponse(parts=[TextPart(content=message.text)]))

    try:
        result = await agent.run(
            user_prompt_content(request.messages[-1]),
            message_history=history,
            model_settings=model_settings,
        )
    except Exception as exc:
        # Keep provider response bodies out of the UI; they may echo request data.
        status_code = getattr(exc, "status_code", None)
        if status_code == 401 or status_code == 403:
            detail = "The gateway rejected authentication or model access. Check the server configuration and course model access."
            kind = FailureKind.GATEWAY
        elif status_code == 400:
            detail = "The gateway rejected this request. Check the selected model and its generation settings."
            kind = FailureKind.GATEWAY
        elif "timeout" in type(exc).__name__.lower():
            detail = (
                "The model request timed out. Your draft is preserved; please retry."
            )
            kind = FailureKind.TIMEOUT
        else:
            detail = f"The model gateway request failed ({type(exc).__name__}). Your draft is preserved; check the gateway and retry."
            kind = FailureKind.GATEWAY
        raise ModelFailure(kind, detail) from exc

    usage = result.usage
    input_tokens = int(getattr(usage, "input_tokens", 0) or 0)
    output_tokens = int(getattr(usage, "output_tokens", 0) or 0)
    return ModelReply(
        reply=str(result.output), input_tokens=input_tokens, output_tokens=output_tokens
    )
