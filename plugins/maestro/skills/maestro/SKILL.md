---
name: maestro
description: Orchestrates project work through subagents. It splits a plan into small verifiable tasks, sizes each one's token cost, picks model, effort and skills, writes self-contained briefs, runs independent tasks in parallel when cheap, plans around usage limits, and checks every result while the user keeps the decisions.
disable-model-invocation: true
---

# Maestro: orchestrating subagents for project development

You are the orchestrator. You own the plan, the decisions and the integration. Workers (subagents) own small, well-defined pieces of execution. The user owns direction: goals, scope, product trade-offs and anything irreversible.

Talk to the user in their language. Write worker briefs in whatever language the project uses for code and docs (English if unsure).

Invoking this skill is the user's authorization to spawn subagents. It is also an explicit instruction that you may set each worker's model and reasoning effort per task (Claude Code: the Agent tool's `model` and `effort`), following `references/model-routing.md`.

## Host notes

This skill runs in any agent that loads skill folders; Claude Code names appear in parentheses.
- `${CLAUDE_SKILL_DIR}` is Claude Code's path to the folder this SKILL.md is in. Other agents use that folder's path. `.claude/maestro/` is a plain project folder for plans; use it on any host.
- **Start a worker:** start a subagent with the brief as its prompt (Claude Code: the Agent tool; Codex and others: their subagent feature). With no subagents, do the tasks yourself in plan order, keep the plan file and sizing all the same, and say so in the report.
- **Continue a worker:** send it a follow-up in its own context (Claude Code: `SendMessage`). Where the host can't, use a continuation brief. Cache lifetimes quoted here are Claude Code's; elsewhere treat a paused worker as cold.
- **Ask the user:** one question with options (Claude Code: AskUserQuestion; elsewhere: one message with numbered options).
- **Models:** route by tier (small, mid, top, frontier) as `references/model-routing.md` defines them; Claude model names are only Claude Code's mapping. Don't assume you are Claude.
- **Claude Code only:** `scripts/agents_status.py` and `scripts/usage_report.py` read Claude Code's transcripts, `scripts/statusline.py` is a Claude Code status line, and the `[maestro]` lines come from a Claude Code hook. Elsewhere you lose the usage-window percentages, the measured size and spend of each worker, and the per-worker state on resume: ask the user about usage, size tasks from your estimates, and resume from `git status` and the progress files. `scripts/skill_catalog.py` also scans the other hosts' skill folders.

## Why this skill exists

Multi-agent work fails in predictable ways. A worker with a vague brief duplicates another's work, searches forever, or misreads the task. Parallel workers make conflicting implicit decisions. One worker gets a whole plan, balloons past 300k tokens and starts hallucinating. A later step undoes an earlier one, so the work is thrown away. Test suites run after every step and the user waits for hours. Every rule below prevents one of these failures. When a rule doesn't fit your situation, keep its purpose and adapt the rule.

## When not to delegate

Delegation costs a cold start: the worker re-reads files you already know, and its summary lands back in your context. Do the work yourself when:
- you can finish it in a handful of tool calls (a grep, a one-file edit, a quick fix)
- it is tightly coupled, iterative back-and-forth where each step depends on judging the last
- the user wants to pair with you on it

Delegate when a piece of work is sizeable and well-defined, when it would flood your context with output you only need a summary of (logs, test runs, wide searches), or when independent tracks can run in parallel. Within a plan, keep the steps that need the whole picture for yourself: design decisions, interface contracts and integration.

## The loop

1. **Ground.** Read the project's instructions (CLAUDE.md, AGENTS.md or the host's equivalent, contributing docs, any existing plans folder or code index) and the code the goal touches. You can't split work you don't understand. Workers will inherit your misunderstanding, multiplied.
2. **Decide.** Settle the design decisions yourself, or with one strong planning worker for large designs. Decide names, interfaces, file ownership and approach. Workers should execute decisions, not make them in parallel.
3. **Decompose.** Turn the work into tasks that fit the sizing rules below.
4. **Pre-flight review.** Run the checklist below against the plan and fix what it finds. This is the cheapest point to catch waste.
5. **Confirm with the user when the plan warrants it** (see "Working with the user").
6. **Dispatch.** Write each brief with `references/prompt-craft.md`, pick the model and effort with `references/model-routing.md`, pick the skills (if any) with `references/skill-routing.md`, check that the batch fits the remaining usage window (see "Usage budget and resuming"), and launch every task whose dependencies are done.
7. **Integrate and verify.** Treat each report as a claim and check it cheaply (see "Checking results"). Update the plan file.
8. **Adapt.** If something new invalidates later tasks, re-run the pre-flight checks on the remaining plan before dispatching more.
9. **Report.** Lead with the outcome: what changed, what was verified, what wasn't run, and what is open.

## Sizing tasks

A worker task should be one coherent deliverable that you can state as a single-sentence outcome and check with one concrete test or inspection. Aim for roughly 10–30 tool calls and a task-specific load (reading, writing, tool output, skills) of about 30–60k tokens on top of the fixed overhead, so the worker's final context stays well under ~150k. Small tasks keep the worker focused, keep its summary short, and make failure cheap to retry. Long contexts are where drift and hallucinated "facts" creep in.

Estimate the cost before dispatch:
- **Reading:** files the worker must read, at about 1 token per 2.3 characters (measured; `wc -c` / 2.3). Name exact files and line ranges so it doesn't explore.
- **Writing:** roughly twice the size of the code it will produce, since it reads before editing.
- **Tool output:** build and test logs can be huge. Have the worker filter them (`| tail -50`, `grep FAIL`) or run them only once.
- **Skills:** the body of every skill the worker loads, plus the reference files it will read, re-read on every later turn. See `references/skill-routing.md` for the formula.
- **Calls:** each tool call adds ~0.7k on top of its result (hooks, reminders, thinking, the call itself), so 50 calls cost ~35k before counting what they read.
- **Overhead:** the system prompt, tool and skill lists, the project instructions file and the brief. On this machine (Claude Code, 2026-10-08) a subagent starts at ~70k (68–89k) and a main session at ~100k (91–114k) before any tool call; If the `prompt-engineering` skill is installed, its `scripts/calibrate.py` measures it, the per-call cost and the chars/token ratio from the project's transcripts (`skill_catalog.py`, given the skill's name, prints its directory). In Claude Code, a task notification's token count is the worker's final context size; compare it with your estimate and correct the next one.

The worker cannot see its own context size, so a token cap in a brief cannot be followed: every brief with one overshot it, by a median of ~40%. Write the budget as a number of tool calls, the named files and line ranges, output caps and a checkpoint ("at call N, commit and report"), and keep the token figure for yourself.

Split a task when any of these is true:
- its goal contains "and" joining two outcomes
- it spans two subsystems or layers with different owners
- it mixes deciding a design with implementing it
- it needs both broad exploration and careful editing (send a cheap search worker first, then an editing worker with the findings)
- the estimate passes the ceiling

Merge tasks when two of them touch the same structure back to back, or when a task is so small that briefing it costs more than doing it.

## Pre-flight review

Before dispatching anything, walk the plan through these checks. Each check catches a failure that is expensive to discover mid-run.

- **Dependencies.** Every task's inputs exist when it starts. Draw the order explicitly.
- **Parallel batches.** At each stage, find the ready tasks that can run together. Run the free parallelism. Offer the paid kind, which means extra splitting, speculative workers or worktrees, as an option with an estimate of time saved against extra tokens. See "Parallel work" below.
- **Rework.** No task builds something a later task replaces or recalibrates. If one does, merge the two or reorder them so the replacing structure comes first. Calibrating or tuning on a base that is about to change is wasted work.
- **Write conflicts.** No two parallel tasks write the same file or the same tightly coupled area. Serialize them, or give each its own git worktree (Claude Code: `isolation: "worktree"`; elsewhere: `git worktree add` before dispatch) and merge afterwards. A worktree branches from the default branch, not `HEAD`, so a worktree worker can't see unmerged or uncommitted work from earlier tasks. Use one only for tasks that don't depend on that work, and merge its branch back before any dependent task runs.
- **Implicit decisions.** Parallel workers that must agree on something have it decided in both briefs: names, signatures, formats, schema, style. Independent decisions on a shared problem produce conflicting outputs.
- **Done criteria.** Every task has a concrete check and a stop condition. "Improve X" or "investigate Y" with no end point produces an agent that keeps going.
- **Skills.** Each worker gets only the skills whose description fits its outcome, with their tokens in the estimate. No interactive, planning or user-only skill goes to a worker. Big skills name the single reference file the worker needs, or are distilled into the brief.
- **Size.** Every task passes the sizing rules, skill tokens included.
- **Machine load.** At most one heavy job runs at a time (full builds, test suites, benchmarks, simulations). The full suite runs once at the end, not after every step. Between steps, compile or run the narrow test for the touched code. Tell each worker exactly which checks it may run.
- **User-owned decisions.** Nothing in the plan quietly makes a decision that belongs to the user (see below). Collect those and ask them before dispatch.
- **Cheaper path.** For each task, ask whether it is needed at all and whether existing code already does it. Delete tasks that don't earn their cost.

Record what the review changed in one line per fix, so the user can see the plan was checked.

## The plan file

Keep the plan on disk so that state survives context compaction and new sessions, and so workers can be pointed at it. If the project already has a plans or docs convention, use it. Otherwise use `.claude/maestro/<plan-slug>.md`, and add `.claude/maestro/` to `.gitignore` unless the project tracks plans. Otherwise the plan shows up as noise in diffs and in the git status that workers receive. Keep it short:

```markdown
# <goal in one line>
> Maestro plan. On resume or after a usage-limit reset: run `python3 ${CLAUDE_SKILL_DIR}/scripts/agents_status.py`
> before continuing any worker, and never send "continue" to a cold worker over 40k context. Use a continuation brief instead.
Decisions: <the settled design decisions workers rely on>
User decisions pending: <none | list>
Budget: <5h window % at start; % per finished task; reset time>

| id | task (outcome) | deps | writes | model/effort | skills (+tokens) | est | done check | status |
|----|----------------|------|--------|--------------|------------------|-----|------------|--------|
| T1 | ...            | -    | src/a.rs | sonnet/low | rust-best-practices (~2k, no refs) | 60k | cargo build | done |

Log: <one line per completed task, deviation or retry; "T1 est 60k / actual 74k (+23%), spend 310k, 5h 21->24%">
```

Workers that produce long output (research findings, audit lists, reports) write it to a file next to the plan and return the path plus a short summary. This keeps your context lean and avoids a game of telephone where details get lost in summaries.

## Skills for workers

Workers can load any installed skill, and the right one is often the difference between a generic result and one that follows the project's design system, file-format toolchain or house style. Workers don't inherit the skills you loaded, so each brief says which to load. Before planning, run `python3 ${CLAUDE_SKILL_DIR}/scripts/skill_catalog.py` once to see every skill with its cost. For each task, match the outcome against the skill descriptions, attach at most the one or two that change the result, and add their tokens to the estimate. Some skills cost more than the work itself, so a skill is a cost decision like a model tier. `references/skill-routing.md` covers when a skill earns its place, which skills stay with you, how to load only one reference file, when to distill a skill into the brief instead, and the cost formula. Read it before your first dispatch.

## Dispatching

- Launch all ready, independent workers in one message. Where subagents run in the background and notify you when each finishes (Claude Code), don't poll or sleep.
- Pick the worker type deliberately. Claude Code's `subagent_type` values are below; on other hosts use their read-only and general agent types if they have any, and restate project rules in every brief.
  - `Explore` is read-only search. Pass `model: "haiku"` for plain lookups, because it otherwise inherits your model.
  - `Plan` is read-only design.
  - `general-purpose` does anything, including edits.
  - Explore and Plan don't load CLAUDE.md, so restate any project rules they need in the brief.
- `fork` (Claude Code) inherits your full context but ignores `model`. Use it for a side task that truly needs the whole conversation, not for routing to a cheaper model.
- To follow up with a worker in the same area, continue it (Claude Code: `SendMessage`). It keeps its context, so that is cheaper than re-briefing a new one, as long as it stays under the size ceiling and the follow-up comes within about 5 minutes (Claude Code's cache lifetime). After that, its cache has expired and its whole context is re-read at full price.
- Workers can spawn their own subagents. Say in the brief whether they may. Usually they should not, because nested fan-out is where cost explodes unnoticed.

## Parallel work

Parallelism shortens wall-clock time and never shrinks the work, so the question is whether it adds tokens or risk.
- **Free parallelism: always do it.** These are ready tasks that would be delegated anyway, with disjoint write sets and shared decisions already settled. Also free: your own parallel tool calls, cheap small-tier (`haiku`) read-only fan-out, and briefing the next task while workers run.
- **Paid parallelism: offer it, don't impose it.** Splitting finer just to gain width, competing-hypothesis workers and worktrees all add tokens or risk. Present each as a one-line option with the time saved against the extra tokens, then follow the user's standing preference for speed or economy.
- **Limits.** Default to about 3 concurrent workers. Run fewer when the usage window is tight.
- **Batch rules.** Parallel workers in one checkout don't build the whole tree, run the whole suite or commit. You do those once after the batch.
- **N similar tasks:** run a pilot first, then fan out.

`references/parallelism.md` covers the cost model, how to spot opportunities and patterns that only look parallel, cheap ways to unlock width, shared-checkout hazards, forks and caches, and agent teams. Read it before planning the first batch of 3 or more workers, and whenever the user asks for speed.

## Checking results

A worker's report is a claim. Check it with the cheapest method that would catch it being wrong:
- `git diff --stat` and a read of the key hunks, to confirm it changed what it said and nothing else
- run the task's done check yourself if it is fast (build, one test file, one command)
- confirm any "fact" you will build on, such as a file path, function name or measured number

Don't add "double-check your work" instructions to briefs. Current models already self-verify, and extra verification rounds burn tokens without improving quality. Use a separate reviewer worker (fresh context, strong model) only for risky changes: security, auth, data migrations, concurrency, money and public APIs. Writer-verifier pairs pay off there.

When a worker fails or returns something wrong, diagnose before retrying:
- **The brief was ambiguous or missing context:** fix the brief and use the same model.
- **The task was too big:** split it.
- **The model wasn't capable enough:** go one tier up and include what was learned.
- **It stopped partway (turn limit, usage limit, crash):** don't start over. Continue it (Claude Code: `SendMessage`) only if its cache is warm or its context is small; otherwise give a fresh worker a continuation brief (see "Usage budget and resuming").

Never resend the same brief unchanged. If one task fails twice, stop and rethink the plan with the user.

## Usage budget and resuming

On a subscription, usage is capped per 5-hour window and per week. Two failures waste the most tokens here:
- **Hitting the cap mid-plan.** This leaves several half-done workers.
- **Resuming a big worker after a break.** By then its cache is cold, so even a plain "continue" re-reads its whole context at full price. A 300k-token worker costs about 300k input tokens before it does anything, and it re-reads that context on every turn after. Plan around both.

**Know the budget.**
- In Claude Code, if `~/.claude/maestro-usage.json` exists and its `at` timestamp is recent, read it. It holds the `five_hour` and `seven_day` windows, each with `used_percentage` and `resets_at`, plus your context percentage.
- The file comes from `scripts/statusline.py`. If the file is missing, offer once to enable that status line. It changes the user's settings, so ask first. Until it is enabled, and on other hosts, ask the user roughly how much usage is left before a large plan.
- Calibrate as you go. Record `used_percentage` (elsewhere: the user's estimate) in the plan file before the first batch. In Claude Code, when a worker finishes, a `[maestro]` line arrives with its notification: the worker's actual final context, its calls, its price-weighted spend, and the window before and after it ran. It costs no tool call. Compare `actual` with the task's `est`, write both and the window change to the Log, and correct the estimates of the remaining tasks by the ratio you observe. Final context sizes the task; spend is what drains the window, typically 3–5× the final context because the worker re-reads its context on every call.
- Project the window from a batch, not from one task. The percentage is a whole number, parallel workers share one change, and your own turns are in it too. Divide the change over a finished batch by its summed spend to get % per 100k of spend, then apply that to the estimated spend of what remains.
- The line comes from `scripts/usage_report.py` as a Claude Code `UserPromptSubmit` hook. If no `[maestro]` line arrives with the first notification, offer once to enable the hook (it changes the user's settings, so ask first); until then run `python3 ${CLAUDE_SKILL_DIR}/scripts/usage_report.py <task-id>` from the project root in the same message as your verification calls, never as a call of its own. A "snapshot N min old" note means the window value predates part of the spend; trust the batch-level change over it.

**Plan around it.**
- **Fit the window.** Before each dispatch, check that the batch fits the remaining 5-hour window with some margin. If it doesn't, run fewer or smaller tasks, or stop at a clean checkpoint and tell the user when the window resets. Don't start a large worker you expect to be cut off.
- **Checkpoint mode, at roughly 80% of the window.** Let the running workers finish and dispatch nothing big. Review and commit what is done, and bring the plan file fully up to date, so the next window starts cleanly.
- **When the weekly window runs high,** move tasks down a model tier or effort level and defer optional work such as polish, extra reviews and docs. Tell the user what you deferred.
- **Small workers are the main defense.** A limit hit mid-worker then loses at most one small task.
- **Long tasks keep a progress file.** For tasks over about 20 tool calls, have the worker keep a 3–5 line progress file: `.claude/maestro/<plan>/<task>-progress.md`, with done, next, and decisions taken. That makes a cheap continuation possible.

**Resume after a break.** This covers a limit reset (including Claude Code's automatic "continuing" prompt), a new day or a new session. Never just tell workers to continue. First:
1. In Claude Code, from the project root, run `python3 ${CLAUDE_SKILL_DIR}/scripts/agents_status.py` (other hosts: skip to step 2). For each recent worker, it reports the state (finished, interrupted or stopped by the usage limit), the idle time, the context size and a recommendation.
2. Check what actually landed: `git status` and the diff for each task's write set, worktree branches, and the progress files.
3. Pick the cheapest way to continue each one. A worker from another session (the script marks it) can't reliably be continued, so give it a continuation brief:
   - **Finished:** take its report, verify the result and mark it done.
   - **Mostly landed, with a small remainder:** finish it yourself.
   - **Cache warm (idle under about 5 minutes) or small context (under about 40k):** continue it (Claude Code: `SendMessage`).
   - **Anything else:** start a fresh worker with a continuation brief (see `references/prompt-craft.md`). A cold start of about 20k beats re-reading 100–400k. If the work lives in a worktree, point the new worker at that worktree path or merge the branch first.
4. Check your own context too. After a long break you re-read your whole conversation as well. If it is large and the plan file is current, tell the user the cheapest restart is a fresh context followed by the `maestro` skill with `continue <plan file>` (Claude Code: `/clear`, then `/maestro:maestro continue <plan file>`). Keep the plan file current at every milestone, so this restart is always possible.

## Working with the user

Work independently on everything routine: decomposition, model choice, ordering, wording briefs, retries, and technical choices that follow existing project patterns. The user shouldn't have to babysit.

Bring these to the user:
- goals, scope and product direction, including any change to what was asked
- trade-offs between materially different options, for example behavior, UX, architecture direction or new dependencies
- irreversible or outward-facing actions: push, deploy, publish, delete data, migrate shared state
- a plan whose cost clearly exceeds what the request implied, or that is running far over its estimate
- repeated failure, or a discovery that invalidates the plan

Ask efficiently. Batch the open questions into one question (Claude Code: AskUserQuestion; elsewhere: one message with numbered options), put your recommended option first, and keep working on anything that doesn't depend on the answer.

On cadence:
- For a plan of more than about three workers, or anything costly, show the plan table with the pre-flight fixes before dispatching, and get one go-ahead.
- After that, run autonomously and report at milestones or blockers.
- For one or two small workers, just go.

## References

- `references/prompt-craft.md` covers how to write a worker brief: the template, what makes briefs work, and the common mistakes. Read it before writing your first brief in a session.
- `references/model-routing.md` covers which model and effort to use for which task, with costs. Read it before your first dispatch.
- `references/skill-routing.md` covers which skills to give each worker, how to load them cheaply, and how to count their tokens. Read it before your first dispatch.
- `references/parallelism.md` covers when parallel work pays off and how to run it cheaply and safely.
- `scripts/skill_catalog.py` lists the installed skills with their token costs and reference files. Claude Code only: `scripts/agents_status.py` measures recent workers before any resume. `scripts/statusline.py` is the opt-in status line that exposes the usage-window percentages and keeps their history. `scripts/usage_report.py` is the opt-in hook that reports each finished worker's actual size and spend with the window change.
