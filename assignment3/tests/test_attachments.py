"""Attachment limit boundaries from TESTING.md using real in-memory files."""

import base64
import io
from functools import lru_cache

import pytest
from pydantic import ValidationError
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject

from pharmaphriend.schemas import ChatRequest


def attachment(filename, media_type, contents):
    return {
        "filename": filename,
        "media_type": media_type,
        "data": base64.b64encode(contents).decode("ascii"),
    }


@lru_cache(maxsize=12)
def pdf_bytes(pages=1, size=None):
    """Pad an uncompressed content stream, keeping the PDF/xref structurally valid."""

    def render(padding):
        writer = PdfWriter()
        for _ in range(pages):
            writer.add_blank_page(width=72, height=72)
        stream = DecodedStreamObject()
        stream.set_data(b" " * padding)
        writer.pages[0].replace_contents(stream)
        result = io.BytesIO()
        writer.write(result)
        return result.getvalue()

    contents = render(0)
    if size is not None:
        padding = size - len(contents)
        # Length digits and xref offsets contribute to the total serialized size.
        for _ in range(8):
            contents = render(padding)
            if len(contents) == size:
                break
            padding += size - len(contents)
        assert len(contents) == size, "Test PDF fixture did not reach its exact size"
    parsed = PdfReader(io.BytesIO(contents), strict=True)
    assert len(parsed.pages) == pages
    assert not parsed.is_encrypted
    return contents


def put_files(payload, files, across_turns=False):
    if across_turns:
        payload["messages"] = []
        for index, file in enumerate(files):
            if index:
                payload["messages"].append({"role": "assistant", "text": "Study reply"})
            payload["messages"].append(
                {"role": "user", "text": "Use this file.", "attachments": [file]}
            )
    else:
        payload["messages"][0]["attachments"] = files


def check_request(payload, error):
    if error:
        with pytest.raises(ValidationError, match=error):
            ChatRequest.model_validate(payload)
    else:
        request = ChatRequest.model_validate(payload)
        assert sum(len(message.attachments) for message in request.messages) > 0


@pytest.mark.parametrize(
    "across_turns", [False, True], ids=["one-turn", "across-turns"]
)
@pytest.mark.parametrize(
    ("count", "error"),
    [(2, None), (3, "at most 2|at most 2 items")],
    ids=["at-limit", "just-over"],
)
def test_attachment_count(chat_payload, across_turns, count, error):
    files = [
        attachment(f"notes-{index}.txt", "text/plain", b"Study notes")
        for index in range(count)
    ]
    put_files(chat_payload, files, across_turns)
    check_request(chat_payload, error)


@pytest.mark.parametrize(
    ("filename", "media_type", "size", "error"),
    [
        ("notes.txt", "text/plain", 262144, None),
        ("notes.txt", "text/plain", 262145, "256 KiB text-file limit"),
        ("notes.pdf", "application/pdf", 5242880, None),
        ("notes.pdf", "application/pdf", 5242881, "5 MiB PDF limit"),
    ],
    ids=["text-at", "text-over", "pdf-at", "pdf-over"],
)
def test_per_file_byte_limit(chat_payload, filename, media_type, size, error):
    contents = b"a" * size if media_type == "text/plain" else pdf_bytes(size=size)
    assert len(contents) == size
    put_files(chat_payload, [attachment(filename, media_type, contents)])
    check_request(chat_payload, error)


@pytest.mark.parametrize(
    "across_turns", [False, True], ids=["one-turn", "across-turns"]
)
@pytest.mark.parametrize(
    ("second_size", "error"),
    [(4194304, None), (4194305, "8 MiB total")],
    ids=["at-limit", "just-over"],
)
def test_combined_attachment_bytes(chat_payload, across_turns, second_size, error):
    first, second = pdf_bytes(size=4194304), pdf_bytes(size=second_size)
    assert len(first) == 4194304
    assert len(second) == second_size
    put_files(
        chat_payload,
        [
            attachment("first.pdf", "application/pdf", first),
            attachment("second.pdf", "application/pdf", second),
        ],
        across_turns,
    )
    check_request(chat_payload, error)


@pytest.mark.parametrize(
    ("page_counts", "across_turns"),
    [
        ((20,), False),
        ((21,), False),
        ((10, 10), False),
        ((10, 11), False),
        ((10, 10), True),
        ((10, 11), True),
    ],
    ids=["single-at", "single-over", "pair-at", "pair-over", "turns-at", "turns-over"],
)
def test_pdf_page_limit(chat_payload, page_counts, across_turns):
    files = [
        attachment(f"notes-{index}.pdf", "application/pdf", pdf_bytes(pages=pages))
        for index, pages in enumerate(page_counts)
    ]
    put_files(chat_payload, files, across_turns)
    check_request(chat_payload, None if sum(page_counts) == 20 else "20 pages total")


@pytest.mark.parametrize(
    ("filename", "media_type", "contents", "error"),
    [
        ("empty.txt", "text/plain", b"", "is empty"),
        ("empty.pdf", "application/pdf", b"", "is empty"),
        (
            "blank.txt",
            "text/plain",
            b" \t\n",
            "empty or does not contain readable text",
        ),
        ("image.png", "text/plain", b"nonempty", "Unsupported file type"),
        ("image.jpg", "text/plain", b"nonempty", "Unsupported file type"),
        ("data.csv", "text/plain", b"a,b", "Unsupported file type"),
        ("program.exe", "text/plain", b"nonempty", "Unsupported file type"),
        ("image.png", "image/png", b"nonempty", "media_type"),
        ("notes.txt", "text/plain", b"Study notes", None),
        ("notes.pdf", "application/pdf", None, None),
    ],
    ids=[
        "empty-text",
        "empty-pdf",
        "blank-text",
        "png-extension",
        "jpg-extension",
        "csv-extension",
        "exe-extension",
        "unsupported-media",
        "valid-text",
        "valid-pdf",
    ],
)
def test_empty_unsupported_and_valid_files(
    chat_payload, filename, media_type, contents, error
):
    if contents is None:
        contents = pdf_bytes()
    put_files(chat_payload, [attachment(filename, media_type, contents)])
    check_request(chat_payload, error)
