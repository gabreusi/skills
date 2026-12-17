# Skills for workers: which, how, and what they cost

A skill is packaged expertise: conventions, taste, tooling and checklists the model wouldn't apply by default. A worker with the right skill does the task right the first time. A worker with the wrong skill, or a skill it didn't need, pays for every token of it on every turn. Treat a skill like a model tier: attach it when it changes the outcome, and count it in the cost.

## Know what's available

- **Names and descriptions** are already in your context: the available-skills list in your system prompt. Workers see the same list (in Claude Code; on other hosts check that a worker sees skills at all, and otherwise give it the SKILL.md path to read).
- **Costs and reference files** come from `python3 <skill-dir>/scripts/skill_catalog.py` (`<skill-dir>` is the base directory shown when maestro loaded). Run it once per session before planning. Pass skill names (`skill_catalog.py impeccable rust-best-practices`) to see one skill's full description and each reference file with its size.
  - `body` is what invoking the skill adds to the worker's context.
  - `refs` is the most the skill can pull in on demand.
  - Skills marked `*` are user-only (`disable-model-invocation`, or `allow_implicit_invocation: false` in Codex's `agents/openai.yaml`). Workers can't load them, so never assign them.
  - Built-in skills (Claude Code's code-review, simplify, loop…) have no files and don't appear. They're cheap prompts, but most are interactive or session-level, so they rarely belong in a worker.

## When a skill earns its place

Attach a skill when both of these are true:
- the task falls squarely inside the skill's description. A keyword overlap isn't enough.
- the skill carries knowledge the brief can't cheaply carry: a design system, a file-format toolchain, a house style, a review checklist, a project's graph tooling.

Skip it when the worker is doing generic coding the model already does well, or when the skill touches only one detail of the task. In that case, put that detail in the brief.

Keep these skills with the orchestrator, never with a worker:
- **Interactive skills** that interview the user or wait for approval (brainstorming, writing-style setup, anything that "grills" or asks questions). Workers can't talk to the user, so they will invent the answers. Run these yourself, then put the decisions in the briefs.
- **Planning and orchestration skills** (writing-plans, maestro itself). Planning is your job. A worker that plans re-does your decomposition and may fan out on its own.
- **Session modes** (style or persona skills that change how you talk). They're meant for the conversation, not for a one-shot task.

When several skills match, pick the one whose description fits the task's outcome, not its topic. For example, a UI audit gets the audit-focused skill, not every design skill installed. Two overlapping skills in one worker double the cost and give it conflicting rules.

## How to load a skill into a worker

1. **Default: tell the worker to invoke it.** Put it first in the brief's Skills section: "Before anything else, load the `impeccable` skill" (Claude Code: "invoke the Skill tool with `impeccable`"; elsewhere: the host's way to use a skill, such as Codex's `$impeccable`). In Claude Code, general-purpose workers have the Skill tool and the skill list (verified). Explore and Plan should too, since they keep every tool except the editing ones. If one can't load a skill, give it the SKILL.md path to read instead.
2. **Big skills: name the one reference it needs.** Some skills keep most of their weight in reference files. In this setup, impeccable has ~160k, rust-best-practices ~40k and google-workspace ~57k. Check `skill_catalog.py <name>` and write: "Invoke `impeccable`, then read only `reference/audit.md`; don't open other reference files." That turns a possible 160k into about 8k.
3. **Distill instead of loading** when the task needs only a few rules from a large skill, or the worker is on the small tier (Claude Code: Haiku). Read the skill yourself (you pay once) and paste the 3–10 rules that matter into the brief. A long skill body in a small-tier worker is the drift risk `prompt-craft.md` warns about. Distilling also pays off when N parallel workers need the same few rules: you pay once instead of N times.
4. **Preload through a custom agent** (Claude Code only: `skills:` in `.claude/agents/<name>.md` frontmatter) only when the same skill and worker shape repeat across many tasks. Built-in agents never preload. A custom agent file is persistent user configuration, so ask the user before creating one.

In Claude Code, plugin and synced skills use their prefixed names (`ponytail:ponytail-review`, `anthropic-skills:pdf`), exactly as the list shows them.

## What a skill costs

Count a skill in two separate ways. Don't mix them in one number.

- **Context (goes in `est`):** `body + refs it will read`. This is what the skill adds to the worker's context, and it's what the task notification measures afterwards. Add it to the task estimate: overhead + reading + writing + tool output + skill tokens (see "Sizing tasks" in SKILL.md). Record it in the plan table's `skills` column, for example `impeccable+audit.md (~8k)`.
- **Usage (for budget decisions only):** the body is re-read on every later turn, at about 0.1× price while cached, or 1× if the worker sits idle past the cache TTL and is then resumed. So a 35k skill in a 20-turn worker spends roughly 35k + 20 × 3.5k ≈ 105k-equivalent of the usage window. Use this when weighing a big skill against distilling it, or when several parallel workers would load the same skill. Keep it out of `est`.

One more consequence:
- **It eats the size ceiling.** A 35k skill takes most of a task's 30–60k task-specific load before any work starts. If the skill pushes the estimate past the ceiling, distill it, name a single reference, or split the task. Don't drop the skill silently if the task needs it.

Parallel workers each pay separately: 4 workers × a 15k skill = 60k. That's the main case where distilling into the briefs beats loading.

## Calibrate from what actually happened

The catalog numbers are estimates. In Claude Code, every task notification reports the worker's final context size; elsewhere use whatever token count the host reports, if any. Log estimated vs. actual per task in the plan file's Log line, for example `T3 est 90k (skill 12k) / actual 105k`. When a skill's workers keep running over, the skill is pulling in more references than you expected. Name the reference explicitly next time, or distill.
