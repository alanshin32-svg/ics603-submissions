# PharmaPhriend

A chatbot that helps students study pharmacology, built from a nursing perspective specifically.

## Layout

(Fill in during step 4, after the restructuring.)

## Commands

- Install: `uv sync`
- Lint: `uv run ruff check`
- Type-check: `uv run mypy`
- Test: `uv run pytest`
- Run the app: uv run pharmaphriend

## Rules

- Tests never call a real model; use `TestModel` or `FunctionModel`.
- Never skip a failing test, change an expected value, or add `# noqa` or
  `# type: ignore` to make a check pass. If a check seems wrong, stop and
  explain why.
- Until the restructuring, Ruff and mypy may fail on the existing code; do not
  fix them unless asked.
