"""Framework-independent conversation, setting, attachment, and pricing rules."""

import base64
import binascii
import io
from collections.abc import Iterable, Sequence
from decimal import Decimal
from pathlib import PurePath

from pypdf import PdfReader

from . import catalog as c


def validate_conversation(
    prompt: str, messages: Sequence[tuple[str, str, bool]]
) -> None:
    if not prompt.strip():
        raise ValueError("Study instructions cannot be blank.")
    if messages[-1][0] != "user" or not messages[-1][1].strip():
        raise ValueError("The latest message must be a nonblank user message.")
    for index, (role, text, has_files) in enumerate(messages):
        if not text.strip():
            raise ValueError("Conversation messages cannot be blank.")
        if role != ("user" if index % 2 == 0 else "assistant"):
            raise ValueError(
                "Conversation messages must alternate user, assistant, and user."
            )
        if role != "user" and has_files:
            raise ValueError("Files can only be attached to user messages.")


def validate_settings(
    model: str, effort: str | None, temperature: float | None
) -> None:
    spec = c.MODELS[model]
    if spec.reasoning and effort not in spec.reasoning:
        raise ValueError(f"{spec.name} {spec.reasoning_error}")
    if not spec.reasoning and effort is not None:
        raise ValueError(f"{spec.name} does not accept a reasoning-effort setting.")
    if temperature is not None:
        validate_temperature(spec, effort, temperature)


def validate_temperature(
    spec: c.ModelSpec, effort: str | None, temperature: float
) -> None:
    if spec.temperature_max is None:
        raise ValueError(f"{spec.name} does not accept temperature.")
    if spec.temperature_reasoning is not None and effort != spec.temperature_reasoning:
        raise ValueError(
            f"{spec.name} temperature is available only when reasoning is {spec.temperature_reasoning}."
        )
    if temperature > spec.temperature_max:
        raise ValueError(
            f"{spec.name} temperature cannot exceed {spec.temperature_max:g}."
        )


def decode_attachment(filename: str, media_type: str, data: str) -> tuple[str, bytes]:
    if filename != PurePath(filename).name or any(
        char in filename for char in ("/", "\\", "\x00")
    ):
        raise ValueError("Attachment filename is invalid.")
    extension = PurePath(filename).suffix.lower()
    if extension == ".txt" and media_type != c.ATTACHMENT_TYPES[extension]:
        raise ValueError("Text files must use the text/plain media type.")
    if extension == ".pdf" and media_type != c.ATTACHMENT_TYPES[extension]:
        raise ValueError("PDF files must use the application/pdf media type.")
    if extension not in c.ATTACHMENT_TYPES:
        raise ValueError("Unsupported file type. Attach a .txt or .pdf file.")
    try:
        contents = base64.b64decode(data, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(
            f"{filename} could not be read. Please remove it and attach it again."
        ) from exc
    if not contents:
        raise ValueError(f"{filename} is empty.")
    return extension, contents


def validate_text(filename: str, contents: bytes) -> None:
    if len(contents) > c.MAX_TEXT_FILE_BYTES:
        raise ValueError(
            f"{filename} exceeds the {c.size_label(c.MAX_TEXT_FILE_BYTES, 'KiB')} text-file limit."
        )
    try:
        text = contents.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{filename} is not readable UTF-8 text.") from exc
    if not text.strip() or "\x00" in text:
        raise ValueError(f"{filename} is empty or does not contain readable text.")


def validate_pdf(filename: str, contents: bytes) -> int:
    if len(contents) > c.MAX_PDF_FILE_BYTES:
        raise ValueError(
            f"{filename} exceeds the {c.size_label(c.MAX_PDF_FILE_BYTES)} PDF limit."
        )
    if b"%PDF-" not in contents[: c.PDF_HEADER_WINDOW]:
        raise ValueError(f"{filename} is not a valid PDF file.")
    try:
        pdf = PdfReader(io.BytesIO(contents), strict=False)
        if pdf.is_encrypted:
            raise ValueError(
                f"{filename} is password-protected. Remove the password and attach it again."
            )
        count = len(pdf.pages)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"{filename} could not be read as a PDF.") from exc
    if count < c.MIN_PDF_PAGES:
        raise ValueError(f"{filename} has no readable pages.")
    return count


def validate_attachments(attachments: Iterable[tuple[str, str, str]]) -> None:
    total_bytes = 0
    total_pages = 0
    for count, (filename, media_type, data) in enumerate(attachments, start=1):
        if count > c.MAX_ATTACHMENTS_PER_CHAT:
            raise ValueError(c.attachment_count_error())
        extension, contents = decode_attachment(filename, media_type, data)
        total_bytes += len(contents)
        if total_bytes > c.MAX_TOTAL_ATTACHMENT_BYTES:
            raise ValueError(c.attachment_total_error())
        if extension == ".txt":
            validate_text(filename, contents)
        else:
            total_pages += validate_pdf(filename, contents)
            if total_pages > c.MAX_TOTAL_PDF_PAGES:
                raise ValueError(
                    f"PDF attachments in a chat cannot exceed {c.MAX_TOTAL_PDF_PAGES} pages total. Start a new chat or remove a PDF."
                )


def estimate_standard_cost(
    model_id: c.ModelId, input_tokens: int, output_tokens: int
) -> tuple[Decimal, Decimal, Decimal, str]:
    pricing = c.MODEL_PRICING[model_id]
    input_rate, output_rate = pricing["input"], pricing["output"]
    if model_id == c.LUNA and input_tokens > c.GPT_LUNA_LONG_CONTEXT_THRESHOLD:
        input_rate *= c.LONG_INPUT_MULTIPLIER
        output_rate *= c.LONG_OUTPUT_MULTIPLIER
    cost = (
        Decimal(input_tokens) * input_rate + Decimal(output_tokens) * output_rate
    ) / c.TOKENS_PER_MILLION
    return cost, input_rate, output_rate, pricing["source"]
