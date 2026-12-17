# Writing worker briefs

A worker starts with an empty context. It sees its system prompt, the project instructions file (CLAUDE.md in Claude Code, except its Explore and Plan workers; AGENTS.md or the host's equivalent elsewhere), possibly a git status snapshot, and your brief. It does not see your conversation, the files you read, the skills you loaded, or the plan unless you point it there. The brief is the whole world for that worker.

The test from Anthropic's prompting guide: hand the brief to a skilled colleague who has never seen this project or conversation. If they would need to ask a question before starting, the worker will guess instead. Put the answer in the brief.

## Template

Use these sections and drop any that would be empty. Headings or XML tags help the model separate context from instructions.

```markdown
## Goal
<One sentence: the outcome, not the activity. Add why it matters or what it unblocks.>

## Skills
<Only if the task needs one (see skill-routing.md): "Before anything else, load the
`<name>` skill (Claude Code: invoke the Skill tool with `<name>`). Then read only `<reference file>`; don't open its other
references." Omit this section when no skill is attached.>

## Context
<What already exists and what was decided. Give exact paths and line ranges, plus what
the worker will find there. Name the conventions to follow, with one example
file. Restate any project rule that matters for this task, because some workers
(Claude Code's Explore and Plan) don't load the project instructions file.>

## Task
<What to do. Use numbered steps only when order matters. Use action verbs
("change", "add", "write"); "suggest" or "look into" gets suggestions, not edits.>

## Already decided (don't revisit)
<Names, signatures, formats and approach that other workers or the user rely on.>

## Boundaries
<What is out of scope and who owns it ("T3 handles the UI; don't touch src/ui/").
Name files the worker must not modify. Say whether it may add dependencies or spawn
subagents (usually no). List any actions that need asking first.>

## Done when
<Concrete, checkable criteria. Say exactly which check to run and when: "run
`npm test -- auth` once at the end" or "only compile; don't run the suite, another
job is using the machine". Add a stop condition for open-ended work: "stop after the
first root cause you can demonstrate".>

## If blocked
<What to do when reality contradicts the brief: "If X turns out not to exist or the
approach can't work, stop and report what you found instead of working around it.">

## Report back
<The format and length: "at most 10 lines: files changed, check result, anything you
assumed or left open". Long output goes to a file: "write the full list to
.claude/maestro/<plan>/T2-findings.md and return the path plus the top 5".>
```

## Continuation brief

Use one when a worker stopped (usage limit, crash, turn limit) and its context is too big to resume cold. Write it as a fresh brief:
- the original Goal, Context, Boundaries and Done-when sections, unchanged
- **Already done:** list the files changed, with a one-line summary each, taken from `git diff --stat` and the progress file. Say that this is verified state, so the worker doesn't re-audit it.
- **Remaining:** only the steps left, plus any decision the old worker took that the new one must keep.
- **Where:** the branch or worktree path holding the work in progress.

Keep it short. The point is that the new worker reads only what the remaining steps need.

## What makes a brief work, and why

- **The goal is an outcome with a reason.** "Make login survive token expiry so the dashboard stops logging users out" lets the worker make sensible local calls. "Fix auth" doesn't. Models generalize from the reason you give. Without one they follow the literal words.
- **Context comes as pointers.** Give `src/auth/session.ts:40-95 (refresh logic)` rather than pasting files, and rather than "the session code". Exact pointers save the worker's exploration tokens and stop it from fixing the wrong copy of something.
- **Decisions are made before dispatch.** Every choice left open in a brief gets made by the worker, independently of other workers and of you. For anything shared, decide it and write it down.
- **Scope is fenced.** Name what not to touch and who owns it. Without fences, capable models expand scope: they refactor neighbours, add "improvements" and clean up code that belongs to another task.
- **The finish line is visible.** Done criteria plus a stop condition prevent the two classic agent failures: stopping early with a stub, and continuing long after the answer was found.
- **The return format is specified.** It fixes the length and shape you get back. Otherwise you'll receive either a novel that bloats your context or a one-liner that hides problems.
- **Instructions are positive and explained.** "Write plain sentences, because the output is read aloud by TTS" beats "NEVER use markdown". The model applies the reason to cases you didn't list.
- **Format examples cover variety.** When the output format matters, one or two short examples beat a paragraph describing them. Vary them so the worker doesn't copy surface details.

## Common mistakes

| Mistake | What happens | Instead |
|---|---|---|
| One-line brief ("research the chip shortage") | Workers misread scope and duplicate each other. This was the top failure in Anthropic's multi-agent research system. | Goal, boundaries, and which other worker covers what |
| Referring to unseen context ("as discussed", "the plan", "that bug") | The worker guesses, often confidently and wrongly | Restate it or give the file path |
| Dumping everything (whole files, the full conversation, all of CLAUDE.md or AGENTS.md) | Costs tokens and buries the instruction | Give only what this task needs, plus pointers to the rest |
| Several goals in one brief | Context balloons, a half-finished second goal gets reported as done, hallucination risk rises | One outcome per worker. Split. |
| Leaving shared decisions open in parallel briefs | Conflicting implementations, as in Cognition's mismatched Flappy Bird example | Decide in the orchestrator and paste into each brief |
| "Suggest changes" when you want edits | Current models follow literally and return suggestions | "Change…", "Implement…" |
| ALL-CAPS, "CRITICAL", "you MUST" | Current models over-apply it and trigger the behavior everywhere | Plain instruction plus the reason |
| "Double-check / re-verify / use a subagent to verify" | Over-verification: more tokens, no quality gain on Opus 5.x | Give a concrete done check. The orchestrator verifies. |
| "Only report high-severity issues" in reviews | Followed literally, so real bugs go unreported | Ask for every finding with a severity tag, then filter yourself |
| No stop condition on research or debugging | Endless searching, or continuing after enough was found | "Stop when…" plus a cap ("at most ~15 searches") |
| "Show your full reasoning step by step" in the report | Can be refused (`reasoning_extraction`) and bloats output | Ask for a short explanation of the answer or of the actions taken |
| "Make the tests pass" | Hard-coded or special-cased solutions | "Implement the general logic; tests verify it. If a test looks wrong, report it, don't work around it." |
| Contradictions ("be thorough" + "be quick", or rule X vs the project instructions file) | Unpredictable trade-offs | Pick one. Say which wins on conflict. |
| Micromanaging how for a strong model | Wasted tokens, and it overrides better judgment | For the top and frontier tiers, specify what and the constraints. Spell out how only for the small tier or for fragile steps. |
| Under-specifying for the small tier | It stops early or guesses | Use short, concrete, step-by-step briefs with exact paths |
| Letting the worker run the full suite "to be safe" | The machine gets overloaded and the user waits | Name the exact checks allowed |

## Model-specific notes

These are Claude Code's models. On another host, start from the note for the same tier and correct it from what its workers actually do.

- **Opus 5.x** verifies its own work and tends to widen scope. Keep briefs free of verification nags. For narrow tasks, add: "Deliver what was asked at the scope intended. If the request seems mistaken, say so in a sentence and continue as asked."
- **Fable 5.1** writes few progress updates. That doesn't matter for workers, since only the final report returns. Give it the full spec up front and let it run.
- **Sonnet 5.5** follows instructions literally and well. Spell out the done criteria and scope.
- **Haiku 5.5** can stop early when a long agent prompt drifts. Keep the brief short, the steps explicit and the output format strict.

## Example

Weak:

> Add rate limiting to the API, look at how the other middleware works. Make sure everything still passes.

Strong:

> ## Goal
> Add per-IP rate limiting to the public API so a single client can't exhaust the DB pool (incident 2026-09-30).
>
> ## Context
> - Middleware lives in `src/middleware/`. Follow the pattern of `src/middleware/requestId.ts`: an exported factory registered in `src/server.ts:22-40`.
> - Redis is already a dependency: client in `src/lib/redis.ts`.
>
> ## Already decided
> Fixed window, 100 requests per 60s per IP, keyed `rl:<ip>:<window>`. On exceeding the limit: 429 with a `Retry-After` header. Limits come from `config.rateLimit` (add `{ max: 100, windowSec: 60 }` to `src/config.ts`).
>
> ## Boundaries
> Don't change existing middleware or the Redis client, and add no new dependencies. Health checks (`/healthz`) are exempt.
>
> ## Done when
> `src/middleware/rateLimit.ts` and `src/middleware/rateLimit.test.ts` exist. The test covers under-limit, over-limit with Retry-After, and `/healthz` exempt. Run `npm test -- rateLimit` once at the end. Don't run the full suite.
>
> ## Report back
> At most 8 lines: files changed, test result, and anything you had to assume.
