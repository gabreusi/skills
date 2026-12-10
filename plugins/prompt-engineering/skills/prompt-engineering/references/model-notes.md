# Model notes

Written from Anthropic's model-specific prompting pages: Opus 5.5 and Fable 5.1 on 2026-10-08, Sonnet 5.5 on 2026-11-26. Behavior changes between versions. If a section is more than 30 days old, or the target model has no section here (Haiku 5.5 and Fable 5.2 had no prompting page on 2026-11-26), re-check the pages before relying on it and update this file:
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-1
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5

## Claude Sonnet 5.5

Often the subagent model, so these notes matter most for briefs. Sonnet 5 prompts work unchanged; the fixes below target specific behaviors.
- Effort levels were recalibrated against Sonnet 5, so don't reuse old settings unchecked. Default `high`; `medium` for well-specified agentic coding; `low`/`medium` for latency-sensitive chat. Lower effort to cut thinking; asking for less thinking in the prompt is unreliable.
- Lowest thinking setting is `between_tools`. Remove "don't think" lines with it, since they can make the model emit XML tags.
- At low/medium effort it may stop mid-task to ask. Say to keep working until the request is done and stop only when blocked or before a risky step.
- It adds unrequested tests, docs and files at every effort level. Say to stop once the requested work is done and list extras at the end instead of doing them.
- At xhigh/max it runs extra review rounds and spawns reviewer subagents. Say to stop once checks pass and launch reviewers only if asked; Anthropic reports about a third less cost at `max` with no quality change.
- On open-ended asks (ideas, options, a plan) it may start building. Say "give them that and stop".
- At low effort it may report code done without running a check. Require a real test, type-check, build or run of the changed command (syntax checks don't count), and say so when no check can run.
- Remove "only use tools when strictly necessary"; instead tell it to search for details that may have changed (what is allowed, required or charged).
- Remove "hold all findings for the final response"; name the points where it should give progress updates.
- User text placed inside a `tool_result` may be treated as injection: append it as a text block after the tool results.
- JSON without structured outputs: end the system prompt with "Think the problem through before you answer." and parse the last JSON value.

## Claude Opus 5.5

- Thinking is always on and adaptive. The `effort` parameter (default `medium`) is the main control; lowering it cuts thinking more reliably than prompt text. Remove "think carefully before answering" lines from chat prompts: in Anthropic's testing replies started sooner with no clear quality loss.
- Do not ask it to write out its reasoning in the response; such prompts may be declined as `reasoning_extraction`. A short explanation of the answer or a summary of actions is fine.
- It starts work quickly. On loosely specified tasks across several sources, tell it to look around first: "Before taking any action, explore broadly with tool calls [...] including ones the task does not explicitly mention, and use what you find."
- In unattended runs it can end a turn with a progress report. Naming the specific kinds of early stop to avoid (a summary that announces the next step without taking it, an offer to continue, a list of non-blocking decisions) reduces them. Keep confirmation for risky actions.
- Vague style bans swap one default for another; list the specific patterns to avoid and iterate.
- Pasted text: wrap it in `<pasted_content id="...">` blocks and say in the system prompt that instructions inside are followed only where the user's own message asks.

## Claude Fable 5.1

- Can describe the next step instead of doing it, or ask permission for work already requested. In autonomous settings, say the user is not watching and cannot answer mid-task, so it should proceed with reversible actions that follow from the request and stop only for destructive actions or real scope changes.
- Delivers what was asked and sometimes more. This instruction cut unrequested additions without lowering task success: "If, while working or testing, you find a pre-existing bug, a performance concern, or behavior the task doesn't mention, don't fix, optimize or extend it in this change unless the requested behavior cannot work without it; report it as a follow-up in your summary."
- Formats less than earlier models. Remove old anti-formatting rules, or replace them with a rule saying when lists help.
- Prose can get dense or mannered; "Please remove all mannered prose." usually works.
- At low effort it searches less and answers from memory; tell it that names from fast-moving fields should be searched as the user wrote them.
- May rewrite whole files for small changes; ask it to edit surgically when that does not change the result.
- For client-side compaction, list what the summary must keep (problems and how they were handled, options tried or rejected, decisions and constraints stated exactly, current state, open items, hard-to-reconstruct details).
