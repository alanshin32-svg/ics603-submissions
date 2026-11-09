# Step 3 integration results

Run on November 8, 2026 (Pacific/Honolulu). Scope: only the four required Step 3 integration rows in TESTING.md. No real model requests were made. No application code was changed during this task: the existing get_model function was used for substitution.

- `uv run pytest -q`: **10 passed in 1.25s**; no skipped tests.
- `uv run ruff check tests`: **passed**.
- Full `uv run ruff check`: existing application findings in `src/pharmaphriend/__init__.py` and `api.py` (import order, complexity, Decimal expression, duplicated branches). The two initial new-test findings were corrected and the test-only check passed. Application findings were left unchanged under AGENTS.md.
- `uv run mypy`: **19 errors in 2 application files**, including cost-table typing, Agent.run settings typing, and untyped FastHTML imports/names. Left unchanged under AGENTS.md.

## Covered rows

| TESTING.md row | Test | Result |
|---|---|---|
| 1. Invalid input before a model call | test_invalid_input_rejected_before_model_call | 7 cases: empty/whitespace message, empty/whitespace instructions, unsupported model, invalid role, incompatible Luna temperature; 422 and zero FunctionModel calls |
| 2. Successful request | test_success_returns_reply_usage_and_cost | 200, Study reply, 1000 input / 2000 output, literal expected cost 0.0011 |
| 3. Follow-up context | test_follow_up_includes_current_instructions_and_ordered_history | Two requests; captured messages and AgentInfo verify current instructions, fixed scope, ordered history, and latest message once |
| 4. Model failure | test_model_failure_returns_useful_error | FunctionModel raises controlled RuntimeError; 502 with gateway/retry guidance and no reply |

## Every row not covered in this step

All remaining rows are listed below. Some overlap with the four covered behaviors, but no claim of full coverage is made for these rows. Optional, tentative, structural, unit, browser, and later-step fake-mode work remains out of scope as requested.

| Situation | Level | Table status |
|---|---|---|
| Code organization: rules files are independent of API and model frameworks. | unit | Required (Step 4 structure) |
| Code organization: PydanticAI is confined to the model adapter. | unit | Required (Step 4 structure) |
| **5. Valid and invalid settings are supplied for each model.** | integration | Optional |
| Fake mode is enabled without credentials or internet access. | integration | Required (Step 6) |
| Fake-mode opt-in is absent or disabled. | integration | Required (Step 6) |
| Invalid input is submitted in fake mode. | integration | Optional |
| Selected browser test: given the app is open in fake mode, when a message is sent, the fake reply and token counts appear. | end-to-end | Required (Step 6) |
| Required models are listed and selected. | integration | Optional |
| A model request is routed through the required backend stack. | integration | Optional |
| Required fields are missing, JSON is malformed, or extra fields are supplied. | integration | Optional |
| History is empty, starts with assistant, has repeated roles, ends with assistant, or includes a blank earlier message. | integration | Optional |
| Message, instruction, and history lengths reach their boundaries. | integration | Optional |
| Output-token limit is at or outside the app boundaries. | integration | Optional |
| Luna reasoning and temperature combinations vary. | integration | Optional |
| Claude reasoning and temperature combinations vary. | integration | Optional |
| Gemini reasoning and temperature combinations vary. | integration | Optional |
| Unit validation: Luna allows and rejects model-specific settings. | unit | Required (Step 5 unit tests) |
| Unit validation: Claude allows and rejects model-specific settings. | unit | Required (Step 5 unit tests) |
| Unit validation: Gemini allows and rejects model-specific settings. | unit | Required (Step 5 unit tests) |
| User switches models or changes reasoning in the browser. | end-to-end | Optional |
| User selects a nondefault reasoning effort and sends without changing models. | end-to-end | Optional |
| Compatible settings are converted into a model request. | integration | Optional |
| Cost is calculated for all three models using fixed usage. | unit | Required (Step 5 unit tests) |
| Reproduce Alannah's two recorded Gemini costs. | unit | Required (Step 5 unit tests) |
| Luna usage crosses the long-context pricing threshold. | unit | Required (Step 5 unit tests) |
| Usage is zero or reasoning tokens are present. | integration | Optional |
| Two successful turns report different usage. | end-to-end | Optional |
| Provider returns a useful reply without token counts. | end-to-end | Tentative - proposed change, not baseline |
| Provider usage is negative or nonfinite. | integration | Tentative - proposed change, not baseline |
| The provider returns an empty or whitespace-only reply without raising an exception. | integration | Tentative - proposed change, not baseline |
| Browser displays a successful reply's information. | end-to-end | Optional |
| A positive estimated cost is smaller than the display precision. | unit | Optional |
| Gateway configuration is missing. | integration | Optional |
| Gateway rejects authentication/access, rejects the request, times out, or is unavailable/rate-limited. | integration | Optional |
| Browser is offline, or server returns non-JSON/incomplete success data. | end-to-end | Optional |
| User retries after failure. | end-to-end | Optional |
| A request with a draft and pending attachment succeeds. | end-to-end | Optional |
| A request remains pending and user attempts conflicting actions. | end-to-end | Optional |
| New Chat, switching chats, refreshing, and separate tabs. | end-to-end | Optional |
| Same prompt is sent under different editable study instructions. | integration | Optional |
| Valid `.txt` or `.pdf` is sent and referred to in a follow-up. | end-to-end | Optional |
| Attachment count and per-file sizes reach boundaries. | integration | Optional |
| Unit validation: attachment count reaches the allowed limit and exceeds it. | unit | Required (Step 5 unit tests) |
| Unit validation: text-file size reaches the allowed limit and exceeds it. | unit | Required (Step 5 unit tests) |
| Unit validation: PDF-file size reaches the allowed limit and exceeds it. | unit | Required (Step 5 unit tests) |
| Unit validation: total attachment bytes reach the allowed limit and exceed it. | unit | Required (Step 5 unit tests) |
| Unit validation: total PDF pages reach the allowed limit and exceed it. | unit | Required (Step 5 unit tests) |
| Unit validation: an attached file is empty or its type is unsupported. | unit | Required (Step 5 unit tests) |
| Combined attachment bytes or PDF pages reach boundaries. | integration | Optional |
| Attachment content, metadata, or location is invalid. | integration | Optional |
| Attachment filenames reach their length boundary or use uppercase extensions. | integration | Optional |
| Browser cannot read a selected file before submitting the request. | end-to-end | Optional |
| File is sent without nonblank message, or an image is uploaded. | integration | Optional |
| Chat HTTP body is oversized. | integration | Optional |
| User/model text contains HTML or script payloads. | end-to-end | Optional |
| Invalid requests or upstream errors contain private sentinel data. | integration | Optional |
| User presses Enter or Shift+Enter and completes a conversation. | end-to-end | Optional |
| An unrelated study question reaches the model boundary. | integration | Optional |

## Tests outside the table

None. All 10 collected cases map to required rows 1-4. The shared autouse blocker is requested test infrastructure, not an extra behavior test. It patches pydantic_ai.models.ALLOW_MODEL_REQUESTS to False and restores the prior value with monkeypatch. Client setup prevents dotenv from loading gateway credentials. The fixture does not protect a separately started server; no browser or separate server was used here.

Initial execution found a test setup import error: the package exports api as a FastAPI instance, so the module must be loaded with import_module. This was corrected in test code. No expected value was changed and no failing test was skipped.
