# PharmaPhriend

A chatbot that helps students study pharmacology, built from a nursing perspective specifically.

## Layout

Application code is in `src/pharmaphriend/`:

- `__init__.py`: package description, without initialization.
- `app.py`: `create_app()` assembly and `main()` startup.
- `frontend.py`: HTML/CSS and embedded public browser configuration.
- `static/app.js`: browser interactions, session history, and display formatting.
- `routes.py`: HTTP validation responses, application-error mapping, and safe reply rendering.
- `schemas.py`: Pydantic request/response types that call rules for validation.
- `rules.py`: conversation, settings, attachment, and cost rules over plain values.
- `catalog.py`: authoritative model names/capabilities, accepted ranges, limits, defaults,
  instructions, prices, pricing date/sources, and tier thresholds/multipliers.
- `model_adapter.py`: lazy gateway configuration and PydanticAI execution/conversion.
- `errors.py`: application failure types independent of HTTP/provider libraries.

`tests/test_chat_integration.py` preserves the Step 3 API baseline.
`tests/test_architecture.py` enforces the approved import boundaries.
`tests/test_costs.py`, `tests/test_settings.py`, and `tests/test_attachments.py`
cover the required Step 5 domain cases directly without HTTP or model calls.
`tests/conftest.py` supplies shared fake-model fixtures and the real-request blocker.

## Commands

- Install: `uv sync`
- Lint: `uv run ruff check`
- Type-check: `uv run mypy`
- Test: `uv run pytest`
- Run the app: uv run pharmaphriend
- Start fake mode (PowerShell): `$env:PHARMA_FAKE_MODE = "1"; uv run pharmaphriend`
- Install Chromium for browser tests (once): `uv run playwright install chromium`
- Run the browser test in another terminal: `uv run pytest --base-url http://127.0.0.1:8000 tests/e2e`

## Rules

- Tests never call a real model; use `TestModel` or `FunctionModel`.
- Set `PHARMA_FAKE_MODE=1` to run the app with a fixed `FunctionModel` reply and token counts; this mode needs no API key and is off by default.
- No real-model calls anywhere in Assignment 3, including manual checks. Fake mode is
  safe for browser checks and makes no network requests.
- Browser tests are skipped unless pytest receives `--base-url`.
- `rules.py` imports only catalog within the project and must not depend on schemas,
  web frameworks, provider SDKs, routes, or frontend code, including indirectly.
  Catalog has standard-library dependencies only. PDF parsing stays in rules.
- `schemas.py` may import Pydantic, rules, and catalog; never FastAPI or PydanticAI.
- Only `model_adapter.py` may import PydanticAI in application source. Tests and their
  fixtures are exempt. `errors.py` has standard-library dependencies only.
- Schemas call rules; rules never import schemas. Keep the dependency graph acyclic.
- Keep accepted ranges, limits, defaults, instructions, and prices in catalog. Generate
  numeric limit messages and embedded browser configuration from it; do not copy those
  values into error messages or frontend code. Frontend owns display choices.
- Provider-specific types stay in the adapter; routes receive application data/errors.
- Preserve existing behavior during restructuring, including missing token counts as zero.
  Record discovered bugs separately; do not silently change integration expectations.
- Never skip a failing test, change an expected value, or add `# noqa` or
  `# type: ignore` to make a check pass. If a check seems wrong, stop and
  explain why.
- Pytest, Ruff, and mypy must pass. Do not add suppression comments to bypass checks.
