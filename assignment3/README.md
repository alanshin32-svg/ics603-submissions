# PharmaPhriend

PharmaPhriend is the local medication and pharmacology study chat app from ICS 603 Assignment 2, restructured for Assignment 3. The interface connects to a FastAPI backend through a dedicated PydanticAI model adapter. Chat history is held in browser memory for the current tab.

The module layout and dependency rules are in [AGENTS.md](AGENTS.md); the before/after maps and verification evidence are in [TESTING.md](TESTING.md). `uv run pharmaphriend` still starts the app through `pharmaphriend.app:main`; `create_app()` assembles it without starting a server or initializing a provider. Catalog configuration is embedded in the page; gateway configuration is read only when model access is requested.

Assignment 3 verification uses FunctionModel and blocks real-provider requests. The app also supports a keyless fake mode for browser checks: set `PHARMA_FAKE_MODE=1` before starting the server. It returns a fixed reply and token counts without making network requests. See [AGENTS.md](AGENTS.md) for the commands to start fake mode and run the browser test.

## Keep gateway credentials private

Copy `.env.example` to `.env` and enter the course-provided gateway URL and token in `.env`:

```sh
cp .env.example .env
```

The backend reads those values on the server. The token is never included in frontend code or responses. `.env` is ignored by Git. Do not paste the token into chat, commit it, or put it in browser code. Restart the app after changing `.env`.

If the course gateway expects a different model alias for Claude Haiku 4.5, set `CLAUDE_MODEL_ALIAS` in `.env`; otherwise the app sends the assignment ID `claude-haiku-4.5`.

## Run locally

Install [uv](https://docs.astral.sh/uv/) if needed, then run from this directory:

```sh
uv sync
uv run pharmaphriend
```

Open [http://localhost:8000](http://localhost:8000). The server binds to `127.0.0.1`, so the credential-backed API is reachable only from your computer. API docs are at [http://localhost:8000/api/docs](http://localhost:8000/api/docs); available models are listed at [http://localhost:8000/api/models](http://localhost:8000/api/models).

## Current behavior

- Supports GPT-6 Luna, Claude Haiku 4.5, and Gemini 3.5 Flash-Lite through `POST /api/chat`.
- Sends the current editable study instructions and earlier user/assistant turns with each request.
- The backend adds a fixed medication, pharmacology, and nursing study scope alongside the editable instructions. This is model guidance, not a guaranteed filter; in a manual check, the model answered unrelated Python and penguin questions instead of redirecting.
- Enter sends a message; Shift+Enter inserts a line break. Completed turns scroll into view at the bottom of the conversation.
- Assistant replies render Markdown headings, emphasis, lists, code, and tables as formatted content. The backend escapes raw HTML and sanitizes the rendered output before returning it.
- The default study instructions focus on nursing. Each assistant reply shows the model, reasoning effort (or “not applicable”), maximum output tokens, and temperature when one was sent.
- Each assistant reply has a collapsed “See message information” disclosure with provider-reported input/output tokens, estimated USD cost, per-million rates, and the official pricing link. Rates were checked October 14, 2026; GPT-6 Luna's long-context rate is applied above 272,000 input tokens.
- The estimate is `input_tokens × input_rate + output_tokens × output_rate`, with rates divided by one million. It uses provider-reported usage totals (including reasoning tokens when included in output usage) and does not apply cache discounts; actual Gateway billing can differ.
- The composer displays an educational-use notice: AI responses are not medical advice; users should talk with their doctor about personal medical questions.
- Validates model IDs, message roles/order and nonblank text, system prompt, output limit (1–64,000), and model-compatible settings before calling the gateway.
- GPT-6 Luna supports reasoning `none`, `low`, `medium`, `high`, or `xhigh`; temperature is sent only when reasoning is `none`. Claude exposes temperature from 0 to 1 and sends no reasoning setting. Gemini supports `minimal`, `medium`, or `high` reasoning and receives no temperature.
- A pending request shows a waiting state and blocks duplicate sends, New Chat, chat switching, and settings edits. Successful replies are added to the active tab's history. On failure, the draft stays available for retry and no partial turn is saved.
- `.txt` and `.pdf` files can be attached to a nonblank message. Text files are sent as labeled text; PDFs are sent as native PDF file parts. Filenames appear in the user message, and attachment data stays with that conversation in the current browser tab so follow-ups can use it.
- Attachment limits apply across the active chat: at most 2 files, each `.txt` up to 256 KiB, each PDF up to 5 MiB, 8 MiB total, and at most 20 PDF pages total. The backend validates extensions, media types, base64 data, UTF-8 text, PDF readability/encryption, file sizes, count, and page count before a model request. A new chat resets the attachment allowance.
- Image uploads are not implemented; they are optional for the assignment.

See [VERIFICATION.md](VERIFICATION.md) for checks and limitations. Text-only live model access was previously confirmed with the configured course Gateway; live attachment handling still needs review.
