## Task prompt for a Claude Code session

The standard skeleton (SKILL.md, Standard 2). Include a tag only when it has content; keep the order.

```text
<context>
[The project in one or two sentences, why this task exists, who the result is for. What is already known or decided, and why. Pointers: path:lines, the existing pattern to follow, the source that holds the answer.]
</context>

<objective>
[The outcome in one or two sentences, and what done looks like.]
</objective>

<requirements>
- [What to do, enriched: each item with an observable criterion and, where it matters, its reason.]
</requirements>

<constraints>
- [In scope / out of scope; act or advise; actions that need confirmation; each constraint with its reason.]
</constraints>

<pitfalls>
- [Task-specific traps and agent failure modes, each with what to do instead (enrich.md).]
</pitfalls>

<ideas>
- [3 to 7 optional ideas, one line each: idea, why, rough cost.]
Adopt an idea only if it serves the objective without widening the scope set in `<constraints>`; otherwise list it in your final report as a follow-up.
</ideas>

<verification>
- [Command or inspection, expected result; report its output.]
</verification>

<output>
[What to deliver and where: files changed, report structure and length, follow-ups, assumptions made.]
</output>
```

From request to prompt: the left column is what users type, the right is what the enriched prompt adds (not a rewording).

| Request | What the prompt adds |
|---|---|
| fix the login bug | the symptom (login fails after session timeout), where to look (`src/auth/`, token refresh), reproduce with a failing test first, check other token consumers with the same cause, the test command and its output as evidence |
| make the animations smoother | an observable target (holds 60 fps, no frame jump over N px), the profiler or frame dump to check it, the pitfall of lowering quality instead of fixing timing, an idea (interpolate on the render clock, not the logic tick) |
| start a sticker app project | stack and why, platform limits from the official spec (re-checked at the source), the smallest end-to-end slice first, run and build from a clean checkout, ideas for the differentiating feature |

Planning is worth it when the approach is uncertain, the change spans several files, or the code is unfamiliar. If the diff fits in one sentence, ask for it directly.

## Spec interview for large features

From Claude Code best practices. Run it, then execute the spec in a fresh session so implementation starts with clean context.

```text
I want to build [brief description]. Interview me in detail using the AskUserQuestion tool.

Ask about technical implementation, UI/UX, edge cases, concerns, and tradeoffs. Don't ask obvious questions, dig into the hard parts I might not have considered.

Keep interviewing until we've covered everything, then write a complete spec to SPEC.md.
```

A good spec names the files and interfaces involved, states what is out of scope, and ends with an end-to-end verification step.
