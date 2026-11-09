## Step 1: Write the behavior checks

1. please name this Assignment 3 Chat: for assignment 3, we are working on creating 5 behaviors that we want tests to check. The 5 behaviors that I want tests to check are 1.) invalid input is rejected before a model is called, 2.) a successful request returns a reply, token count, and the correct cost, 3.) follow up messages include the current study instructions and earlier messages, so the model has the conversation context 4.) a model failure returns a useful error 5.) model settings accept valid settings and reject invalid ones (varies by model).

2. Read the Assignment 2 requirements, my VERIFICATION.md, and the behaviors I listed above. Turn
   them into a behavior-check table in TESTING.md with columns for the situation, the expected outcome,
   the level of test (unit, integration, or end-to-end), and the source (mine or yours). Keep every behavior
   from my list. Then add the cases I missed, especially boundaries and failures, and for each expected
   value say where it comes from. Do not write tests yet.

3. is there any part you would like more clarification on?

4. yes, keep claude at 0–1 and luna at 0–2 when reasoning is none. this matches the current code, and assignment 2 doesn’t require a maximum of 1. please clarify that rather than change the app. also i’d display the reply with usage and cost marked unavailable. the reply can still be useful without token counts, and showing zero could incorrectly suggest the request was free. document this as a proposed change for later, im not entirely sure what to stick with just yet

5. List every message I have sent you in this conversation since my last export, in order, exactly as I
   wrote them. Do not include your replies, and do not summarize, shorten, or correct my messages.
   Append them to PROMPTS.md under a heading for this step, such as “## Step 1: Write the behavior
   checks”, each as its own numbered item. If earlier messages are no longer available to you because the
   conversation was summarized, say so under the heading instead of reconstructing them.

## Step 2: Give your agent a way to check itself

1. can you see the AGENTS.md in assignment3? I added some things there

2. can you see it now? and when i fill in <>, do i usually delete the <>

3. List every message I have sent you in this conversation since my last export, in order, exactly as I
   wrote them. Do not include your replies, and do not summarize, shorten, or correct my messages.
   Append them to PROMPTS.md under a heading for this step, such as “## Step 2: Give your agent a way to check itself”, each as its own numbered item. If earlier messages are no longer available to you because the
   conversation was summarized, say so under the heading instead of reconstructing them.

## Step 3. Lock in the current behavior with integration tests

1. ok now we are on 3. Lock in the current behaviro with integreation tests. i took a closer look at the section 3 and realized we might need to make some changes to the current testing.md

2. specify pydanticai FunctionModel /TestModel for automated model calls and a shared fixture blocking real-provider requests. in row 3: clarify that it capture both messages and AgentInfo to check instructions and ordered conversation history. also add unit tests that check which settings each model allows and rejects like for luna, check that temperature is allowed when reasoning is none and rejected with any other reasoning level.  

3. add unit tests for attachments at each allowed limit and just over it. also check that empty files and unsupported file types are rejected.

4. we also have to plan a fake mode turned on by an environment variable. it should be off by default and use FunctionModel to return the same reply and token counts without internet access or an api key.

5. i think we have to also add two checks for how the code is organized: rules files cannot use fastapi or pydanticai, and only the model adapter can use pydanticai. we can decide the exact files in step 4, remind me when we need to do that.

6. choose one browser test: given the app is open in fake mode, when i send a message, then the fake reply and token counts appear. use pytest-playwright and skip it when no --baseurl is given.

7. the test fixture does not automatically protect a server started separately. that server must also use fake mode so it cannot call a real model. we dont want to call real models in this assignment as a whole

8. i feel like there are more, ill try to adjust some, there are a lot of required tests though. i might change more in the future. in the current testing, does it say which are specifically required?

9. ok i like that idea lets implement that

10. Read AGENTS.md and the behavior checks in TESTING.md. Write TestClient tests for the rows
    marked “integration” only, with the model replaced by a FunctionModel, and add a shared fixture that
    makes any real model request fail. Use the expected values in the table; do not compute new ones. Do
    not change application code beyond moving the model behind one function or dependency. Run the
    checks and show me the results, then list any row you did not cover and any test that does not come
    from the table. start with the four required step 3 integration behaviors. leave optional rows, tentative changes, and later-step fake-mode checks out for now, and list them as not covered.

11. ok wonderful, List every message I have sent you in this conversation since my last export, in order, exactly as I
    wrote them. Do not include your replies, and do not summarize, shorten, or correct my messages.
    Append them to PROMPTS.md under a heading for this step, such as “## Step 3. Lock in the current behavior with integration tests”, each as its own numbered item. If earlier messages are no longer available to you because the
    conversation was summarized, say so under the heading instead of reconstructing them.
