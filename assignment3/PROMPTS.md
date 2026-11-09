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
