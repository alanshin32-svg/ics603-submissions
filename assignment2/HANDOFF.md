# Pharmaphriend Chat App Handoff

**Status: Step 6 error-message polish and a fixed study-scope instruction are implemented; manual review and assignment checks remain.** The user clarified that the full product should be built up through the earlier scope, while preserving the step-by-step review cycle. Step 1 is the reviewed interface prototype; Step 2 added FastAPI routes, Pydantic request validation, and server-side provider configuration; Step 3 connected real model calls and tab-local conversation history with waiting and retry behavior; Step 4 supports validated `.txt` and `.pdf` attachments. The user then requested Enter-to-send, safe Markdown rendering, bottom scrolling, nursing-focused default instructions, an educational-use disclaimer, and per-reply model settings. Step 5 returns provider usage and estimated cost with public rates and source links. Step 6 now handles unreadable and incomplete chat responses more clearly and avoids repeating the draft-preserved message. The backend also adds a fixed medication/pharmacology/nursing study-scope instruction alongside the editable prompt; it guides the model and is not a guaranteed filter. Keep the review cycle: wait for the user's feedback before additional implementation or optional extra credit.

## Goal

Build a small local web app called **Pharmaphriend** for studying medication classes and pharmacology through an LLM chat. The app must satisfy ICS 603 Assignment 2. Keep the work incremental: first make a working interface prototype with sample messages and no backend, then add behavior in reviewable steps. After each step, show what changed, tell the user how to run and inspect it, and wait for the user's approval before starting the next step.

Do not add user accounts, login, deployment, or persistent chat storage. Use `uv` to manage the Python environment and dependencies. The assignment calls for `uv init`; inspect the existing project first because this workspace already contains a `pyproject.toml` and a `src/pharmaphriend` package. Preserve or complete that uv project rather than initializing over it.

## Agreed product direction

### Layout and tone

- Use the supplied sketch as the visual starting point: a left sidebar for model and generation controls, New Chat, and session chat list; the main area contains the conversation and composer.
- The initial view is a blank conversation with the heading **“What would you like to study today?”** and a friendly invitation along the lines of **“If you need help, I can suggest a random medication class or give you a short quiz!”** This is an invitation in text, not a pair of action buttons.
- The statins text in the sketch is an example user message. The notes about indications, contraindications, side effects, and similar topics are suggestions for useful answer content, not a fixed response template.
- Default assistant style is friendly and concise. Follow a user's requested format or style when they specify one.
- The backend adds a fixed medication, pharmacology, and nursing study-scope instruction alongside the editable study prompt. The model should redirect unrelated requests briefly; this guidance cannot guarantee that every off-topic request will be refused.
- Show user and assistant messages clearly. Keep the message box and pending attachment visible in the composer area.

### Chat and session history

- Include a **New Chat** control in the sidebar. Starting a new chat clears the active conversation and its pending attachment.
- Show chats created during the current browser-tab session in the sidebar and let the user return to one. Keep this list and all chat messages in memory only. They are not saved to a database, local storage, or a server, and disappear on refresh, tab close, or app restart.
- Keep each browser tab's conversations separate. Do not synchronize history between tabs.
- Include earlier turns from the active conversation in follow-up requests. Keep attached file context with the conversation so follow-up questions can refer to it.

### Proposed defaults for the user's review

These are sensible starting values, not final decisions. Ask the user to review them before implementing the prototype:

- Initial model: GPT-6 Luna (`gpt-6-luna`).
- Initial reasoning effort: `medium`.
- Initial output-token limit: `1024`, a positive whole number. Validate that the value is an integer greater than zero and does not exceed the selected model's supported maximum. Confirm the practical app-level maximum with the API Gateway before implementation.
- Initial temperature: unset, allowing the model default. Do not include temperature in requests unless its control is enabled and the user has set a value.
- Suggested system prompt: “You are Pharmaphriend, a friendly and concise study companion. Help the user learn about medication classes and pharmacology. Follow the format and level of detail the user requests.” The user can edit it, and the current value must be included in each model request.

## Models and compatible controls

Use exactly the assignment's three required model IDs. For Claude, the app's required model ID is `claude-haiku-4.5`; if the Gateway requires Anthropic's provider alias `claude-haiku-4-5`, map it at the backend boundary and keep the assignment-facing model ID stable in the interface and app validation. A control that does not apply to the selected model must be hidden or disabled, and its value must be omitted from the request. The backend must reject incompatible settings. The assignment's menu values below take precedence over any additional values found in general model documentation.

| Display name | Model ID | Reasoning control | Temperature control | Reference limits |
|---|---|---|---|---|
| GPT-6 Luna | `gpt-6-luna` | `none`, `low`, `medium`, `high`, `xhigh` | Available only when reasoning is `none` | 1,050,000-token context; 128,000 maximum output tokens |
| Claude Haiku 4.5 | `claude-haiku-4.5` | Extended thinking stays off. Show a disabled, low-opacity control labeled `Off`. | Available | 200,000-token context; 64,000 maximum output tokens |
| Gemini 3.5 Flash-Lite | `gemini-3.5-flash-lite` | `minimal`, `medium`, `high` | Do not offer or send temperature | 1,048,576-token context; 65,536 maximum output tokens |

Use model-specific settings as listed above. In particular, do not offer Gemini `low` or GPT-6 Luna `max`, even though general model references may mention them. Do not enable Claude extended thinking for this assignment. Verify the selected API Gateway's exact accepted aliases and constraints before wiring requests.

## Attachments

- Required: `.txt` and `.pdf` files attached to a nonblank message. Show each filename, allow removal before sending, and give useful errors for unsupported, empty, unreadable, or oversized files.
- Send `.txt` content as clearly labeled text. Send PDFs as native PDF attachments in the user turn. Keep attachment context available for follow-up questions.
- User-approved Step 4 app caps (October 14, 2026): at most 2 attachments across one chat; `.txt` up to 256 KiB each; PDFs up to 5 MiB each; 8 MiB total attachment bytes; and 20 PDF pages total. A new chat resets the caps. Enforce these limits on the backend and mirror applicable size/count checks in the interface.
- The user would also like image uploads if practical. Official model references show image input for all three selected models. Treat image support as an additional step after required text/PDF behavior works; include it if the API Gateway accepts the formats and the implementation remains practical. Verify each supported model/format combination, send images in its accepted format, and reject incompatible combinations. If the Gateway prevents a reliable implementation, explain that and ask the user whether to omit image uploads.
- Before choosing limits, verify the selected Gateway's limits and the models' input/context constraints. Choose and document conservative app limits for file size, PDF page count, attachment count, and image size. Enforce them on the backend and show actionable errors.

## Backend, request flow, and validation

Use FastAPI, Pydantic, and PydanticAI. Use the Chat Completions endpoint at `POST /v1/chat/completions` through the assignment's LLM API Gateway, and configure PydanticAI to use that endpoint. Provide a `GET` endpoint listing available models and a `POST` chat endpoint. Use the server-side environment variables `LLM_API_GATEWAY` and `LLM_API_TOKEN`; never put the token in browser code or return it in responses. Keep `.env` out of version control and provide placeholders in `.env.example` as a later submission step.

Request flow:

1. The browser collects the current conversation, the editable system prompt, selected model, only that model's applicable generation settings, the positive integer output-token limit, and any pending attachment.
2. The browser sends the request to the local FastAPI chat endpoint. It does not call the model Gateway directly.
3. FastAPI/Pydantic validates the request before a model call: required fields, supported model, message roles and order, nonblank latest user input, whole-number output-token limit and its bounds, compatible generation settings, attachment types/count/size/page limits, and attachment readability.
4. PydanticAI sends the validated conversation, the editable study prompt, and the backend's fixed study-scope instruction to the configured Chat Completions Gateway, using the selected model and only supported parameters.
5. The backend returns the completed assistant reply plus provider usage information. Return a useful, non-secret error response when validation, Gateway, or provider requests fail.
6. On success, the browser commits the completed user/assistant turn to that tab's in-memory chat, updates usage and cost, and clears the message draft and pending attachment. On failure, preserve the draft and attachment and do not add a partial or duplicate turn.

During a pending request, show a waiting state and prevent duplicate sends, New Chat/reset actions, and settings changes. Avoid saving an incomplete turn. A successful retry should add exactly one completed turn.

## Usage and estimated cost

Show input and output token usage and an estimated cost for every completed reply. Preserve usage reported by PydanticAI/provider instead of estimating token counts from visible text. Calculate a simple standard-rate estimate from the reported input and output usage:

`estimated cost = input tokens × input price per token + output tokens × output price per token`

For the draft's reference calculation, public standard API rates checked on **October 14, 2026** are:

| Model | Input per 1M tokens | Output per 1M tokens | Official source |
|---|---:|---:|---|
| GPT-6 Luna | $0.10 | $0.50 | [OpenAI model page](https://developers.openai.com/api/docs/models/gpt-6-luna) and [OpenAI pricing](https://developers.openai.com/api/docs/pricing) |
| Claude Haiku 4.5 | $1.00 | $5.00 | [Claude Haiku 4.5 overview](https://platform.claude.com/docs/en/models/haiku-4-5/overview) and [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing) |
| Gemini 3.5 Flash-Lite | $0.30 | $2.50 | [Gemini Developer API pricing](https://ai.google.dev/gemini-api/docs/pricing) |

Label the value as an estimate, cite/link the rate source in the interface or its accompanying help text, and recheck rates before final verification because prices can change. Gateway billing, cached-token rates, image tokenization, and other provider-specific charges may differ from these public standard rates. Document the estimate's assumptions and use the correct provider usage fields, including any reasoning tokens counted as output usage.

GPT-6 Luna public pricing increases above 272,000 input tokens: the entire request uses 2x input and 1.5x output pricing. The implementation applies this long-context tier when provider-reported input usage exceeds that threshold.

## Original incremental build and approval plan

Continue the staged plan. The user clarified that all intended functionality should be completed in sequence, one HANDOFF step at a time. Step 6 error-message polish is implemented; manual review and the remaining assignment checks are pending. Wait for user feedback before further implementation.

Do only one step at a time. At the end of each step, show the user the result, explain how to run and inspect it, provide the step's review/check list, and stop for explicit approval before continuing. If a requirement or change would alter the agreed design, ask the user first. Manual checks are acceptable; do not require an automated test suite for this assignment.

### Step 1: Interface prototype, no backend

Use FastHTML to build and serve the interface in Python, as recommended by the assignment. If another frontend is proposed, explain the tradeoff and get the user's approval before switching. Build the screen using sample messages only. No model calls or API credentials. Use the agreed layout, blank-chat welcome, session-only chat list, New Chat, composer, model controls, and visual pending-attachment state. Confirm the proposed defaults with the user before fixing them in the prototype.

**User review:** check the blank state and copy, sidebar organization, model-specific disabled/enabled controls, chat list/New Chat behavior, message readability, composer, attachment display/removal, and layout at the intended window size. User approves or requests revisions before Step 2.

### Step 2: Backend skeleton and validation

Add the FastAPI model-list and chat routes, Pydantic request/response schemas, and validation without exposing credentials. Configure the Gateway from environment variables. Start with controlled/mock behavior if needed; do not yet treat the interface as model-connected.

**User review/check:** start the local app and inspect `/docs`; confirm the model list; submit valid and invalid request examples and verify invalid bodies and incompatible settings are rejected before a model call. Inspect that no token appears in frontend assets or responses. User approves before Step 3.

### Step 3: Real model calls and conversation behavior

Connect PydanticAI to the configured Chat Completions Gateway. Send the current system prompt, conversation history, selected model, output-token limit, and compatible settings. Implement waiting state, duplicate-send prevention, successful-turn history commits, and failure/retry behavior.

**User review/check:** make successful requests with each required model; ask a follow-up that depends on a previous turn; inspect request settings and context; compare two system prompts; exercise a controlled failure and retry; verify there are no duplicate or partial turns; confirm settings/reset/send are blocked while a request is pending. User approves before Step 4.

### Step 4: Required text and PDF attachments; optional images

Implement `.txt` and `.pdf` selection, preview/removal, backend checks, provider-compatible sending, and attachment context in follow-ups. The user approved the app caps recorded above. Image uploads remain optional and are not included in this Step 4 implementation.

**User review/check:** ask a question requiring information from a `.txt` file and from a PDF, then ask a follow-up for each; inspect the attachment representation sent; try empty, unsupported, unreadable, and oversized files; if images are implemented, verify an image request with supported models and reject an incompatible combination. User approves before Step 5.

### Step 5: Usage and cost display

Preserve provider input/output usage and show it next to each reply. Add the rate table/calculation and source links, marking the cost as an estimate. Confirm current pricing and how provider usage fields represent reasoning and image/PDF tokens.

**User review/check:** The user has recorded two live Gemini usage/cost examples, which meets the assignment's two-turn usage check. Manual cost checks for GPT-6 Luna and Claude are not recorded. The user has separately authorized starting Step 6 error-message polish; these additional model checks remain useful before final submission.

### Step 6: Error polish and assignment handoff checks

Review useful handling for expected local-app failures: missing/invalid environment variables, Gateway unavailable, provider rejection, unsupported model/settings, unreadable attachments, request timeout, and malformed response. Keep errors understandable and preserve the retryable draft and attachment where appropriate. Avoid adding optional extra-credit features unless the user separately asks.

**User review/check:** walk through the assignment's manual verification checklist and record action, expected result, actual result, and evidence in `VERIFICATION.md`. Record a debugging example, one limitation, and known failures honestly. User approves before any additional work.

## Assignment verification checklist

The eventual `VERIFICATION.md` should record evidence for:

- Follow-up context, separation between tabs, and New Chat clearing the active conversation and attachment.
- Successful use of each required model and a comparison of two system prompts.
- Model-specific control visibility, values sent, incompatible settings rejected on the backend, and locked settings while pending.
- `.txt` and `.pdf` questions and follow-ups, attachment request content, and errors for blank input, unsupported files, and oversized files.
- Direct invalid backend request rejection before a model call.
- Waiting state, duplicate-send blocking, a controlled API failure, retry without duplicated history, and one additional error case.
- Input/output usage across two turns and a checked cost estimate.
- If image uploads are implemented, a successful supported-model image request and rejection of an incompatible model/file combination.

The final explanation should:

- Trace a message through browser, backend, Pydantic validation, PydanticAI/Gateway, and response, including how history is supplied.
- Explain what Pydantic validates and that validation cannot establish whether a model answer is accurate or high quality.
- Describe a debugging example: what went wrong, how it was investigated, and how the fix was verified. If no issues are found, state that honestly and describe the checks performed.
- Describe one app limitation and how the API pattern could be reused in another application.

## Submission expectations from the assignment

For the eventual assignment submission, place the project files in the repository's `assignment2/` directory. Include source, `pyproject.toml`, `uv.lock`, `README.md`, `.env.example`, the sketch photo, `HANDOFF.md`, and `VERIFICATION.md` with evidence. README setup should cover environment variables, startup, local URL, app limits, and known issues. Exclude credentials, private data, `.venv`, and dependency folders. Verify setup in a fresh environment. The assignment asks the user to share a picture of the app (or optionally a short video) with the class on Slack; prepare the artifact and leave the posting action to the user unless they explicitly ask for help with it.

## References checked for this draft

Assignment source: `ics603-hw2-assignment.pdf` in the project workspace. Sketch source: `Untitled_Artwork 4.jpg` in the project workspace.

Official model capability and price sources:

- [GPT-6 Luna model and capabilities](https://developers.openai.com/api/docs/models/gpt-6-luna)
- [OpenAI API pricing](https://developers.openai.com/api/docs/pricing)
- [OpenAI Chat Completions reference](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create)
- [Claude Haiku 4.5 model overview](https://platform.claude.com/docs/en/models/haiku-4-5/overview)
- [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- [Claude API message creation reference](https://platform.claude.com/docs/en/api/messages/create)
- [Gemini 3.5 Flash-Lite model reference](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/3-5-flash-lite)
- [Gemini thinking levels](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/thinking)
- [Gemini Developer API pricing](https://ai.google.dev/gemini-api/docs/pricing)

Recheck model aliases, Gateway availability, model capabilities, file/image constraints, parameter compatibility, and prices when implementation begins. This handoff is a planning document, not a claim that any feature has been built or verified.
