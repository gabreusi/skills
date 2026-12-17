# Parallelism: when it pays off and how to do it cheaply

Running workers in parallel shortens wall-clock time. It doesn't make the work smaller. Whether it pays off comes down to one question: does going parallel add tokens or risk, or does it only reorder work that would happen anyway?

## The economics

**Free parallelism.** This means tasks that would be delegated anyway, are ready at the same moment, write disjoint files and rely only on decisions already made. Running them together costs about the same tokens as running them one after another. The time saved is roughly the sum of their durations minus the longest one. Take it without asking.

Also free:
- **Your own parallel tool calls.** Read several files or run several greps in one message.
- **Working while workers run.** Ground and brief the next task, or review a finished report, instead of idling. This is pipelining.
- **Cheap read-only fan-out.** Several read-only workers on the small tier (Claude Code: `Explore` on `haiku`), each answering one well-defined question.

**Paid parallelism.** This adds tokens or risk, so offer it to the user as an option, with an estimate.
- **Splitting finer to create width.** Each extra worker pays a cold start of about 15–20k tokens, plus the files it re-reads that another worker also reads. The extra cost is roughly (N − 1) × (cold start + shared reads).
- **Speculative work.** Competing hypotheses on an unknown bug, or N attempts at a hard design where the best one wins. The cost multiplies by N.
- **Worktree branches.** Each worktree may do a cold full build, and its branch must be merged back afterwards.
- **Contract-first restructuring.** Defining interfaces or stubs up front only to unlock parallel implementation. It is one extra step, usually cheap, and often worth it.

When paid parallelism is available, present it in one line with numbers, and take the economical path unless the user picks speed. For example: "Parallel: about 25 min instead of 60, about +60k tokens (2 extra cold starts). Sequential: cheapest." If the user has already said to favor speed, or to favor economy, apply that without asking again.

**Speedup is capped.**
- **The critical path.** The longest chain of dependent tasks, plus your review time per batch, is the floor. Adding workers beyond the plan's width at a stage gives nothing.
- **Coordination overhead.** Returns diminish past about 3–5 concurrent workers. Every report lands in your context and must be reviewed, so you become the bottleneck.
- **Lost learning.** Sequential runs let task A's lessons fix task B's brief. Parallel runs repeat the same mistake N times, which is why "pilot, then fan out" exists.
- **Usage limits.** Parallel work doesn't add tokens, but it concentrates them. If the user's usage window is tight, a limit hit mid-batch leaves several half-done tasks instead of one. Run fewer at once.

## Spotting opportunities

After building the dependency order, look at each stage's set of ready tasks. A set is a parallel batch when every one of these holds:
1. **No dependencies on each other**, including hidden ones such as a shared config file, a generated file or a migration order.
2. **Disjoint write sets.** List the files each task will write, and check that no two sets intersect.
3. **No open shared decisions.** Every name, signature, format and style the workers must agree on is already written into both briefs.
4. **Each task is worth a worker:** about 10 or more tool calls. Smaller ones you do yourself, or merge.
5. **No heavy-job collision.** At most one of them needs a full build, test suite or benchmark. Defer the rest of those checks to after the batch.

Patterns that usually contain free width:
- independent modules, files, services or pages, each with its own owner
- N similar items (endpoints, migrations, components, failing tests with different causes): run a pilot, then fan out
- read-only research on separate questions (libraries, call sites, docs, logs)
- review lenses on a risky change (security, performance, test coverage), each read-only
- docs and changelog for finished step A, written while step B is implemented
- tests written against a fixed interface while the implementation is written

Patterns that look parallel but aren't:
- **One big failing thing**, such as a single build or bug. Every worker hits the same first error, fixes it and overwrites the others. That is what happened with 16 agents on one Linux-kernel build. First split the problem so each worker gets a different failure, for example by bisecting or isolating per file, or keep it to one worker.
- **Several edits in the same file or tightly coupled area.**
- **Steps where the second needs the judgment of the first**, not only its output.
- **Design and implementation of the same thing.**

## Unlocking width cheaply

- **Pilot, then fan out.** For N similar tasks, run one first, usually on the mid tier (`sonnet`). Fix the brief based on what went wrong, then launch the rest, possibly on a cheaper model or effort. This turns N repeated mistakes into one.
- **Contract first.** When parts are coupled through an interface, write the interface yourself or with one worker: types, signatures, stubs and a short spec. Then implementation and tests can run in parallel against it.
- **Partition by ownership.** Give each worker a directory or module that it alone writes. This beats worktrees, which cost merges and cold builds.
- **Read-only before write.** Fan out cheap small-tier research, synthesize it yourself, then run the editing workers with exact pointers.

## Shared-checkout hazards

Disjoint files aren't enough when parallel workers share one working tree:
- **Builds and tests see half-finished work.** A worker that builds or tests the whole tree compiles another worker's half-written files, fails, and may "fix" code it doesn't own. Parallel workers in one checkout run only checks scoped to their own files (a typecheck of one file, a single test file). They report failures outside their write set instead of touching them. You build and test once after the batch.
- **The build directory is locked.** Compiled toolchains (cargo, gradle, and others) serialize on a shared build directory, and worktrees each do a cold full build. Either way the machine gets overloaded. Keep compilation for the end of the batch.
- **Git collides.** Parallel commits hit `index.lock` errors, and `git add -A` sweeps another worker's changes into the wrong commit. Workers don't commit. You commit per task after reviewing, staging the task's files explicitly.
- **Permission prompts bunch up.** Background workers' prompts all surface in the main session at once. Tell the user before a batch, or suggest pre-approving the commands the workers will run.

## Forks and caches

Cache figures here are Claude Code's; on other hosts assume no cache sharing unless they document it.

- **Fresh subagents of the same type and model** share an identical system prompt and project-instructions prefix, which may be served from cache. Don't count on more sharing than that.
- **Subagent caches live about 5 minutes,** even on a subscription. Continuing a worker (Claude Code: `SendMessage`) is cheap within that window. After it, the worker's whole context is re-read at full input price, and a fresh worker with a tight brief may be cheaper.
- **A fork** (Claude Code) starts cheap because it reads your cache, but it runs on your model and every turn carries your full context. Use one for a short side task that needs the whole conversation. A long fork task costs more than a fresh, cheaper worker with a good brief.

## Agent teams

Prefer subagents. Claude Code's agent teams are experimental and off by default (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`). They cost roughly 7× a single session in plan mode, and once enabled they turn named subagents into teammates. Consider them only when the user has enabled them and the workers truly need to talk to each other, for example adversarial debugging where each challenges the others' hypotheses.

## Batch checklist

Before launching a batch:
- the write sets are disjoint and listed in the plan file
- the decisions the workers share are written into each brief
- the scoped checks are named; the whole-tree build or suite is reserved for after the batch
- workers don't commit
- each report has a short format, since N reports land at once
- 3 workers by default; more only with clear width and usage headroom
- for speculative workers: at most 3, and stop the rest once one succeeds (Claude Code: `TaskStop`)

After the batch:
- review each diff
- build and test once
- commit per task
- update the plan file
