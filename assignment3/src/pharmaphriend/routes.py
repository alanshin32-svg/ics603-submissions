"""HTTP routes with application-error translation and safe reply rendering."""

import nh3
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from markdown_it import MarkdownIt

from . import catalog as c
from . import model_adapter
from .errors import FailureKind, ModelFailure
from .rules import estimate_standard_cost
from .schemas import ChatRequest, ChatResponse

api = FastAPI(title="PharmaPhriend API", version="0.2.0")


@api.middleware("http")
async def limit_chat_request_body(request: Request, call_next):
    if request.method == "POST" and request.url.path.endswith("/chat"):
        content_length = request.headers.get("content-length")
        if (
            content_length
            and content_length.isdecimal()
            and int(content_length) > c.MAX_REQUEST_BODY_BYTES
        ):
            return JSONResponse(
                status_code=413,
                content={
                    "detail": f"The chat request exceeds {c.size_label(c.MAX_REQUEST_BODY_BYTES)}. Start a new chat or reduce its attachments."
                },
            )
    return await call_next(request)


@api.exception_handler(RequestValidationError)
async def validation_error_handler(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    # Do not echo prompts or rejected request content back to the browser.
    errors = [
        {
            "loc": error.get("loc", ()),
            "msg": error.get("msg", "Invalid request."),
            "type": error.get("type", "value_error"),
        }
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": errors})


@api.get("/models")
def list_models() -> dict[str, list[dict[str, str]]]:
    return {
        "models": [{"id": key, "name": spec.name} for key, spec in c.MODELS.items()]
    }


@api.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    try:
        result = await model_adapter.generate_reply(request)
    except ModelFailure as exc:
        statuses = {
            FailureKind.CONFIGURATION: 503,
            FailureKind.GATEWAY: 502,
            FailureKind.TIMEOUT: 504,
        }
        raise HTTPException(status_code=statuses[exc.kind], detail=exc.detail) from exc
    input_tokens, output_tokens = result.input_tokens, result.output_tokens
    estimated_cost, input_rate, output_rate, pricing_source = estimate_standard_cost(
        request.model, input_tokens, output_tokens
    )
    return ChatResponse(
        model=request.model,
        reply=result.reply,
        reply_html=nh3.clean(
            MarkdownIt("commonmark", {"html": False, "breaks": True})
            .enable("table")
            .render(result.reply)
        ),
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        estimated_cost_usd=float(estimated_cost),
        input_price_per_million_tokens=float(input_rate),
        output_price_per_million_tokens=float(output_rate),
        pricing_source_url=pricing_source,
        pricing_as_of=c.PRICING_AS_OF,
    )
