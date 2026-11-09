# Verification Record

# ALANNAH'S WRITING

Codex adding stuff to this already, but I wanted to add my own writing to ensure that I cover all the bases for the assignment.

Section 2: Verify and Explain

There were a ton of bugs and miscommunication during this process. One example in particular, I noticed the chat allowed me to use negative temperatures and go up to any positive numbers indefinitely. I investigated it by clicking the up and down arrows the option has. After fixing it I tried it again and it gave appropriate answers (not negatives and up to 1 in 0.1 increments)!

Section 4: Verify and Explain

Action: Converation and reset
Expected Result: Detail, related follow up response, new chat removes old messages
Actual Result: related follow up response debatable, but responds to a detail and new chat removes old message from current chat
Supporting Evidence: In chats section, can see previous chatlog. Screen "resetting" back to the mode it looks like before chat.

Action: Models and Instructions
Expected Result: Probably two different responses, albiet probably similar in content, when using same question for two different models
Actual Result: I asked it "briefly tell me about statins"
Supporting Evidence: 2 different chats go as following

Model: GPT-6 Luna · Reasoning effort: none · Maximum output tokens: 1,024
Statins are medicines that lower LDL (“bad”) cholesterol by reducing its production in the liver. Examples include atorvastatin and rosuvastatin. They help prevent heart attacks and strokes. Report unexplained muscle pain or weakness to a healthcare professional.

Model: Gemini 3.5 Flash-Lite · Reasoning effort: medium · Maximum output tokens: 1,024
Statins (like atorvastatin and rosuvastatin) lower LDL "bad" cholesterol to prevent heart attacks and strokes.
Quick Nursing Review:
Action: Blocks liver enzymes that make cholesterol.
Watch for: Unexplained muscle pain or weakness (risk of myopathy) and liver function changes.
Note: Avoid grapefruit juice with certain statins, and they are contraindicated in pregnancy!

Action: Generation Settings
Expected Result: Controls adapt to reasoning level and selected models. Incompatible settings isnt accepted. settings cant change while message pending
Actual Result: Couldnt edit while message pending, incompatible settings not allowed, made it so the generation settings depend on model.
Supporting Evidence: Could not select different model while message pending. I added a feature the settings used for the message near the message.

Action: Attatchments
Expected Result: accept txt and pdf
Actual Result: Ditto
Supporting Evidence: accepts PDF and txt

![PDF attachment and the assistant's response about its contents](evidence/step4-pdf-attachment-response.png)

Action: Validation
Expected Result: Does not accept blank message. Cannot send unsupported file. Does not support unsupported model
Actual Result: Ditto
Supporting Evidence: It states "Enter a nonblank message before sending.". Cannot send unsupported file. I don't have an oversized file. Gives a 422 Error: Unprocessable Content with request "model": "not-a-supported-model"

Action: Waiting and Retry
Expected Result: blocked duplicate sends, controlled API failure, successful retry without duplicated history.
Actual Result: Honeslty didnt know how to test this, asked codex and he told me to use DevTools on Chrome to switch from No throttling to Offline and trying so thats what I did.
Supporting Evidence: It said "Failed to fetch Your draft is saved so you can retry." when I tried to send a message online. When I switched it back on it still had my history and it allowed me to send messages again.

Action: Usage and Cost
Expected Result: Input output usage across two turns and show a cost estimate
Actual Result: I have it so that you can look at the details under "see message information"
Supporting Evidence: Two different messages tell me the following

Model: Gemini 3.5 Flash-Lite · Reasoning effort: medium · Maximum output tokens: 1,024
Usage: 454 input · 762 output tokens
Estimated cost: $0.002041
Rates: $0.30 input / $2.50 output per 1M tokens · official pricing
Public standard rates checked 2026-10-14; cache discounts and Gateway charges may differ.

Model: Gemini 3.5 Flash-Lite · Reasoning effort: minimal · Maximum output tokens: 100
Usage: 683 input · 96 output tokens
Estimated cost: $0.000445
Rates: $0.30 input / $2.50 output per 1M tokens · official pricing
Public standard rates checked 2026-10-14; cache discounts and Gateway charges may differ.

• Trace a message from the browser through the backend to the model and back, including how history is supplied.
When a user sends a message, the browser sends a request to the POST with all the information it needs like the model, generation settings, message, earlier messages, etc. and it goes to the back of the restaurant. FastAPI then looks at that request and uses Pydantic to make sure everything looks good and makes sense. Then Pydantic AI and the Gateway configuration send all that information to the model the user chose. The restaurant make the reply in HTML and gives it to the browser and adds the messages to the chat.
• Explain what Pydantic validates and what validation cannot establish about answer quality.
Pydantic validates if the message fits everything needed in a request for a model call, like making sure the messsage isn't blank and the model requested is supported. Validation does not tell you if your answer, especially in this case, is of great quality or precise clinical accuracy.
• Describe your debugging example, one app limitation, and how you could reuse this API pattern in another application.
Originally I actually wanted this to be Pokemon themed, but with all of the information pokemon have and the amount of pokemon there is, it became quite complex. My app limitation is that past conversations arent saevd when the page is refreshed. If you had a great learning convo and your computer died, theres no hope. And as stated, would reuse this to make a Pokemon themed one in the future given more pondering time.

# CODEX WRITING

## Current status: Step 6 error-message polish implemented; review in progress

The current app includes the interface, FastAPI/Pydantic validation, PydanticAI model calls, tab-local conversation history, `.txt` and `.pdf` attachments, and per-reply usage and estimated-cost details. Step 6 adds clearer handling for unreadable or incomplete chat responses and prevents duplicate draft-preserved notices. A fixed medication/pharmacology/nursing study-scope instruction is also added by the backend alongside the editable prompt; its behavior has not yet been manually checked. The earlier Step 2 table below is a historical record from the backend-skeleton stage; it does not describe the current app.

Alannah's checks above record:

- Successful conversations with GPT-6 Luna and Gemini 3.5 Flash-Lite.
- Two Gemini usage/cost examples.
- A network failure followed by another send.
- A PDF response, attachment acceptance, and validation observations.

Remaining assignment checks:

- Make a successful Claude request and compare the same input under two system prompts.
- Ask a question about a `.txt` attachment and follow up; follow up on the PDF and inspect the attachment-bearing requests.
- Check an oversized file and manually verify costs for GPT-6 Luna and Claude.
- Demonstrate that a second send is blocked while a request is pending and confirm a successful retry creates only one user/assistant pair.

The duplicate-send and retry behavior is implemented, but those specific outcomes are not all demonstrated in the evidence above.

The syntax check below passed for the updated browser script. Error responses and the remaining assignment checks still need manual review. Do not treat the historical Step 2 results below as current verification.

### Step 5: Luna pricing-threshold mutation check

| Status | Action | Expected result | Actual result | Supporting evidence |
|---|---|---|---|---|
| Pass; mutation detected and restored | Temporarily change the Luna long-context condition in `src/pharmaphriend/rules.py` from `input_tokens > threshold` to `input_tokens >= threshold`, then run `uv run --directory assignment3 pytest tests/test_costs.py -q`. | The boundary tests reject applying long-context rates exactly at the threshold. | **2 failed, 8 passed.** `test_cost_matches_recorded_oracle[luna-threshold-zero-output]`: `AssertionError: assert Decimal('0.0544') == Decimal('0.0272')`. `test_luna_tier_applies_both_recorded_rates[at-tier]`: `AssertionError: assert Decimal('0.20') == Decimal('0.10')`. | Local pytest output, November 8, 2026. Restored the strict `>` condition; the same command then reported **10 passed in 0.18s**. `git diff --exit-code -- assignment3/src/pharmaphriend/rules.py` exited 0, confirming the source file matches HEAD. |

### Step 6: chat response error handling

| Status | Action | Expected result | Actual result | Supporting evidence |
|---|---|---|---|---|
| Pass | Run `node --check src/pharmaphriend/static/app.js`. | Updated browser script parses. | Completed with exit status 0. | Local command result, October 14, 2026. |
| Implemented; not manually checked | Handle a non-JSON response or an incomplete successful chat response. | Show a useful message, preserve the draft and attachment, and avoid saving a partial turn. | The browser checks JSON parsing and required response fields before adding messages to history. | Code review of `src/pharmaphriend/static/app.js`; no malformed-response scenario was induced. |
| Implemented; not manually checked | Handle a backend error message that already says the draft is preserved. | Show the draft-preserved notice only once. | The browser detects an existing notice before appending its retry guidance. | Code review of `src/pharmaphriend/static/app.js`; live error-message review is still needed. |

### Step 6: fake-mode browser acceptance

| Status | Action | Expected result | Actual result | Supporting evidence |
|---|---|---|---|---|
| Pass | From `assignment3/`, start the server with `$env:PHARMA_FAKE_MODE = "1"; uv run pharmaphriend`; then run `uv run pytest --base-url http://127.0.0.1:8000 tests/e2e -q` in another terminal. | The browser sends a chat message through the app and displays the fixed fake reply plus token usage. No real provider or credentials are used. | **1 passed in 1.58s**. The browser displayed `This is a fixed fake reply for browser testing.` and `Usage: 123 input · 45 output tokens`. The pytest run emitted a non-failing pytest-playwright deprecation warning about the session-scoped `base_url` fixture. | Local browser-test result, November 8, 2026. A separate run without `--base-url` produced **1 skipped**, per the test design; it is not the acceptance pass. Full pytest: **114 passed, 1 skipped**; Ruff: all checks passed; mypy: no issues in 9 source files. |

### Fixed study-scope instruction

| Status | Action | Expected result | Actual result | Supporting evidence |
|---|---|---|---|---|
| Failed (user check) | Ask unrelated questions about Python and penguins. | Briefly redirect the unrelated requests to medication/pharmacology study. | The model answered the penguin question with a general description of penguins instead of redirecting. The user also reported that it answered a Python question. The fixed instruction did not enforce the scope. | User's manual browser check, October 14, 2026. Prompt: `tell me about penguins`. Response excerpt: `Penguins are flightless birds that are excellent swimmers. Their wings work like flippers, and waterproof feathers help keep them warm. They eat seafood such as fish, squid, and krill.` |

## Historical Step 2 verification: backend skeleton and validation

Manual local checks performed October 14, 2026. No gateway credentials are used or needed for these checks. No model request is made by the Step 2 endpoint.

| Status | Action | Expected result | Actual result | Supporting evidence |
|---|---|---|---|---|
| Pass | Import the app and request `GET /`. | Page loads with the existing PharmaPhriend interface. | HTTP 200; page includes `/app.js`. | Local FastAPI test-client response. |
| Pass | Request `GET /app.js` and `/api/docs`. | Client script and API documentation load. | JavaScript returned HTTP 200 with `text/javascript`; docs returned HTTP 200. | Local response excerpt: `javascript 200`, `docs 200`. |
| Pass | Request `GET /api/models`. | List all required assignment model IDs. | HTTP 200 with GPT-6 Luna, Claude Haiku 4.5, and Gemini 3.5 Flash-Lite IDs. | `{"models":[{"id":"gpt-6-luna"},{"id":"claude-haiku-4.5"},{"id":"gemini-3.5-flash-lite"}]}` (names are included in the actual response). |
| Pass | Submit a valid Luna request with medium effort and a 1,024 output limit to `POST /api/chat`. | Validate the request and clearly indicate no model call was made. | HTTP 200 with `status: "validated"` and `No model request has been made yet.` | Local API response excerpt. |
| Pass | Set placeholder gateway values in the process environment, import the API, then submit a valid request. | Prepare the server-side PydanticAI provider; do not make a network call or return the token. | Provider initialized as `OpenAIProvider`; response stayed validation-only and contained no sentinel token. | Local response excerpt: `provider initialized OpenAIProvider`; response HTTP 200 with no token field. |
| Pass | Submit blank user text, unsupported model ID, invalid message role, incompatible Luna temperature, incompatible Claude reasoning, Gemini temperature, and output limit 64,001. | Reject invalid bodies with HTTP 422 before any model call. | Each invalid request returned HTTP 422 with field/message errors. | Local API response excerpts; no gateway integration is present in this step. |
| Pass | Inspect invalid-request responses and browser script for credential/input exposure. | Do not echo rejected request bodies or contain gateway token references in client code. | Validation handler returns location/message/type only; browser script has no token/gateway values. | Error payload omitted raw input; search of `src/pharmaphriend/static` for `LLM_API_TOKEN` and `LLM_API_GATEWAY` returned no matches. |
| Pass | Run `node --check src/pharmaphriend/static/app.js`. | Prototype client JavaScript parses. | Completed with no syntax errors. | Command exit status 0. |
| Pass | Start using `uv run pharmaphriend`. | App runs on the documented local URL. | Uvicorn started at `http://127.0.0.1:8000`; Chrome showed the PharmaPhriend tab. | Server output and browser tab title/URL. |

## Debugging example

- **What went wrong:** The first local asset check returned 404 for `/static/app.js`; FastHTML's built-in static route handled the URL before the separately mounted asset route.
- **How it was investigated:** Requested the page, asset, API docs, and models independently. The page and API worked but the script did not. Inspected FastHTML's static route configuration.
- **Fix made:** Set FastHTML's `static_path` to the package's `static` directory and served the script at `/app.js`.
- **How the fix was checked again:** `/app.js` then returned HTTP 200 with a JavaScript content type; the HTML referenced the asset, and the app opened in Chrome.
- **Evidence:** Local response excerpts: `page 200`, `javascript 200 text/javascript`, `models 200`, and `docs 200`.

## Known limitations recorded during Step 2 (historical)

These limitations describe the project at Step 2 only; they are historical and do not describe the current implementation.

- **Not implemented yet — model calls:** `POST /api/chat` validated requests but did not call a model; the interface showed sample responses. No real answers or provider usage were available. Follow-up: Step 3.
- **Not implemented yet — attachments:** Files appeared by filename only; the browser did not read file contents and the backend did not accept attachments. `.txt` and `.pdf` content could not be used. Follow-up: later attachment work.
- **Not implemented yet — waiting, retry, usage, and cost:** These features were unavailable in the prototype. Follow-up: later implementation steps.
- **Not run — visual review:** Model controls, responsive layout, sample chat behavior, and attachment preview had not yet received a complete visual review. Follow-up: inspect the running app.

## Step 2 validation scope

Pydantic validates supported model IDs, request structure, message roles, nonblank latest user message and study instructions, token limit from 1 to 64,000, and model-specific generation setting compatibility. Validation cannot determine whether a future model answer is accurate or useful.
