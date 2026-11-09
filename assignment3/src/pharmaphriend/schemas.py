"""Validated application request and response data."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from . import catalog as c
from . import rules


class ChatAttachment(BaseModel):
    model_config = ConfigDict(extra="forbid")
    filename: str = Field(
        min_length=c.MIN_TEXT_LENGTH, max_length=c.MAX_FILENAME_LENGTH
    )
    media_type: Literal["text/plain", "application/pdf"]
    data: str = Field(max_length=c.MAX_BASE64_FILE_LENGTH)


class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["user", "assistant"]
    text: str = Field(max_length=c.MAX_MESSAGE_LENGTH)
    attachments: list[ChatAttachment] = Field(
        default_factory=list, max_length=c.MAX_ATTACHMENTS_PER_CHAT
    )


class GenerationSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reasoning_effort: c.ReasoningEffort | None = None
    temperature: float | None = Field(
        default=None, ge=c.MIN_TEMPERATURE, le=c.MAX_TEMPERATURE
    )
    max_output_tokens: int = Field(ge=c.MIN_OUTPUT_TOKENS, le=c.MAX_OUTPUT_TOKENS)


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    model: c.ModelId
    system_prompt: str = Field(
        min_length=c.MIN_TEXT_LENGTH, max_length=c.MAX_INSTRUCTION_LENGTH
    )
    settings: GenerationSettings
    messages: list[ChatMessage] = Field(
        min_length=c.MIN_HISTORY_LENGTH, max_length=c.MAX_HISTORY_LENGTH
    )

    @model_validator(mode="after")
    def validate_request(self) -> "ChatRequest":
        rules.validate_conversation(
            self.system_prompt,
            [
                (message.role, message.text, bool(message.attachments))
                for message in self.messages
            ],
        )
        rules.validate_attachments(
            (attachment.filename, attachment.media_type, attachment.data)
            for message in self.messages
            for attachment in message.attachments
        )
        rules.validate_settings(
            self.model, self.settings.reasoning_effort, self.settings.temperature
        )
        return self


class ChatResponse(BaseModel):
    model: c.ModelId
    reply: str
    reply_html: str
    input_tokens: int
    output_tokens: int
    estimated_cost_usd: float
    input_price_per_million_tokens: float
    output_price_per_million_tokens: float
    pricing_source_url: str
    pricing_as_of: str


class ModelReply(BaseModel):
    reply: str
    input_tokens: int
    output_tokens: int
