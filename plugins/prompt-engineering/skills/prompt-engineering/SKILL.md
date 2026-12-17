---
name: prompt-engineering
description: Turns an idea or rough request into a complete, robust prompt for Claude Code or Claude models (task prompts, subagent briefs, CLAUDE.md, SKILL.md, agent definitions, API system prompts), adding the details, caveats, checks and ideas the user and the agent would miss. Audits existing prompts and sizes delegated work. Mode `ideias` runs a deeper idea pass first; modes `status`, `clean` and `mine` track, clean up and learn from saved prompts.
---

# Prompt engineering for Claude Code

The goal is a complete, robust prompt that a capable model with none of this conversation's context executes correctly on the first try. The user's request is raw material: an idea, often short, vague or partly wrong. Your job is to understand what they want and build the prompt they would have written with more time and expertise, adding what they forgot or never thought of. Always improve; never reduce the request or hand it back reworded.

Tokens still matter, but only filler gets cut (generic advice, repetition, text the reader can fetch). Substance stays: task-specific caveats, decisions, acceptance criteria, verification. Sources: [references/evidence.md](references/evidence.md); read it only when the user asks why.

## Host

The prompts target Claude Code and Claude models, but any agent that loads Agent Skills can run this skill. A prompt for another agent (e.g. Codex's AGENTS.md) follows the same structure; the model notes are Claude's.

- `${CLAUDE_SKILL_DIR}` and `<skill-dir>`: the folder this SKILL.md is in. Claude Code fills the variable; elsewhere use that path. Scripts need only `python3`.
- Arguments: the text after the command (Claude Code: `/prompt-engineering:prompt-engineering <request>`, or `/prompt-engineering` when installed as a skill folder); elsewhere, the user's request.
- Ask the user in one question (Claude Code: AskUserQuestion, multiSelect where stated; elsewhere: one message with numbered options, answered with the numbers).
- Scratchpad: Claude Code's session scratchpad; elsewhere a temporary folder outside the repository.
- Run evidence for `status` and `mine` comes from Claude Code transcripts (`~/.claude/projects/`) and the ledger its SessionEnd hook writes. Other hosts produce neither, so their runs are not recorded and their prompts stay "pending (no evidence)"; `move`, `clean` and the rest of the skill work unchanged.

## Standards (every run, no exceptions)

1. **Language: English.** The whole prompt is in English: tags, instructions, ideas. Add no line about which language the reader should answer in. Only quoted data keeps its own language (UI copy, captions, an email to answer, dialogue), inside a data tag.
2. **Format, fixed by artifact type.**
   - Task prompt, subagent brief, API system prompt: XML sections with these names, in this order, each included only when it has content:
     `<materials>` (only for long material, >~20k tokens) → `<context>` → `<objective>` → `<requirements>` → `<constraints>` → `<pitfalls>` → `<ideas>` → `<verification>` → `<budget>` (delegated work only) → `<output>`.
     In task prompts and briefs, `<output>` asks the reader to report which verifications passed.
     An optional one-line role sentence may precede the tags. Inside tags write prose and `-` lists: no `#` headings, no bold. Data gets its own descriptive tag (`<customer_email>`, `<error_log>`), placed in `<context>` or `<materials>`. Invent no other section tags.
   - CLAUDE.md, SKILL.md, agent definition, slash command: Markdown, their native format. Use XML inside them only for data and examples.
3. **The request is not content.** Never quote, translate or paraphrase the request sentence by sentence, and never put it in a tag (`<user_request>`, `<original_prompt>`, `<review>`...). Copy literally only true data the user supplied: numbers, exact strings, file names, an email or log to process. Everything else is rebuilt from the intent.
4. **Location: the repository.** Write to `<git root of cwd>/.prompts/YYYY-MM-DD-<slug>.md` (create the folder; if the name exists there or in its `done/`, append `-2`). Outside a git repo, use `~/.prompts/YYYY-MM-DD-<slug>.md`. Never `/tmp` or the scratchpad. Don't commit it or touch `.gitignore`. Exceptions: the user asks for no file (deliver in chat only), or you loaded this skill yourself to brief your own subagent (send the brief to the subagent; Claude Code: the Agent tool; other hosts: their subagent feature; no file, no `<ideas>`). When improving an existing prompt file, write the new version in place unless the user asks for a copy.
5. **Delivery: path and summary, at most 8 lines,** in the conversation's language: the path; how to run it (`claude "$(cat .prompts/<file>)"` or "Execute `.prompts/<file>`"); size (`wc -c` / 2.3 tokens) and estimated run cost if delegated; the 3 to 5 most important things you added that the user did not ask for; assumptions to confirm. Show the full prompt only when asked.

## Modes

- **Default** (the skill run with a request): full workflow with automatic enrichment. A request that names an existing prompt file means: improve that file under the same standards.
- **`ideias`** (first word of the arguments is `ideias` or `ideas`): before drafting, run the deep idea pass in [references/enrich.md](references/enrich.md) ("Ideas mode"), let the user pick in one question (see Host), then continue the default workflow with their picks as requirements.
- **`status`**, **`clean`** (or `limpar`), **`mine`** (or `minerar`): list saved prompts and move confirmed ones to `done/`; delete confirmed finished ones; draw lessons from past runs. A word counts as a mode only when it is the whole argument or is followed only by options (`--all`, `--root <path>`); "clean up the project code" or "status page for my app" are ordinary requests. In these modes read only [references/manage.md](references/manage.md) and skip the workflow.

## Workflow

1. **Artifact and reader.** Identify them and read only that template (table below). Ask the user only when the answer changes the prompt materially; otherwise decide and list it as an assumption.
2. **Intent.** Write down for yourself, not in the prompt: the outcome, why the user wants it, who it serves, what done looks like, and what they would be disappointed by.
3. **Facts.** First run `python3 ${CLAUDE_SKILL_DIR}/scripts/collect_facts.py <root>`, and read the profile it reports ("Project profile"), re-checking every path and command the profile names. Then collect the real paths, commands, names, conventions and known gotchas from the repo (CLAUDE.md or AGENTS.md, the files involved, recent commits) and the conversation (failures already seen). An invented path becomes a confident mistake.
4. **Enrich.** Read [references/enrich.md](references/enrich.md) and apply every lens. Safe additions become requirements, pitfalls and checks. Scope-widening additions go to `<ideas>` (3 to 7).
5. **Skills.** If the reader has the Skill tool and an installed skill might fit, run `python3 ${CLAUDE_SKILL_DIR}/scripts/skill_catalog.py <name>` and apply [references/skills.md](references/skills.md). Most prompts need none.
6. **Size** delegated work ([templates/brief.md](references/templates/brief.md), "Budget") and split it if it passes the ceiling.
7. **Draft** in the standard format, following the principles below.
8. **Trace** (not in the prompt). For each point of the request, name what the prompt added: a reason, an observable criterion, an edge case, a repo pointer or a check. A point with nothing added is an echo: rewrite it. Then confirm every enrichment lens produced something or was judged irrelevant.
9. **Lint and audit.** Save the request to a file in the scratchpad (see Host) and run `python3 ${CLAUDE_SKILL_DIR}/scripts/lint_prompt.py <prompt> --kind <task|brief|api|md> --source <request file> --root <repo>`. Fix every WARN that is not a path the prompt itself creates, audit against the checklist, then fix and lint again.
10. **Save and deliver** following Standards 4 and 5. If the run surfaced a durable project fact, propose it as a profile line.

| Artifact | Reader | Read only |
|---|---|---|
| Task prompt in a session | Claude mid-session, with repo access | `references/templates/task.md` |
| Subagent brief | A fresh model that sees nothing of this conversation | `references/templates/brief.md` |
| CLAUDE.md | Every session and subagent | `references/templates/claude-md.md` |
| SKILL.md or slash command | Description always listed; body on trigger | `references/templates/skill-md.md` |
| Agent definition | Description decides delegation; body is its system prompt | `references/templates/agent.md` |
| API system prompt | A model with no harness context | `references/templates/api.md`, and `references/model-notes.md` |

For a prompt to a named model (often Sonnet 5.5), also read that model's section of `references/model-notes.md`. `references/templates/blocks.md` holds quoted instruction blocks (act or advise by default, reversibility, parallel tools); open it only when you need one.

When improving an existing prompt, read all of it first, and keep its facts (paths, commands, gates). If the user reports a failure, fix that failure first, then enrich the rest.

## Project profile

`<git root>/.prompts/profile.md` (outside git: `~/.prompts/profile.md`) holds durable facts the repo does not make obvious: commands that matter, recurring pitfalls, the owner's standing decisions. Each line is `- YYYY-MM-DD <fact> (source: <session, commit, file or owner>)`. Keep it under 60 lines, never duplicate CLAUDE.md, never store secrets. After a run, propose new or stale lines and write them only when the owner agrees.

## Token economy

A prompt is paid for on every turn of every reader that has it in context. Delegation adds a fixed floor: on this machine (2026-11-26, evidence M1) ~80k tokens for a subagent and ~100k for a main session, plus ~0.9k per tool call, and text costs ~1 token per 2.3 characters. Run `python3 ${CLAUDE_SKILL_DIR}/scripts/calibrate.py` (add `--record`) to measure instead; it reads Claude Code transcripts, and without them these figures stand.

- Point, don't paste: `path:lines`, an existing pattern, a command. Paste only what the reader can't fetch.
- Cap what the reader pulls in: name files and line ranges; send long command output to a file read with grep or tail.
- Give budgets in units the reader can count (tool calls, files, a checkpoint), never a token cap.
- Always-loaded text (CLAUDE.md, skill descriptions, agent bodies) costs in every session: keep it to what prevents a mistake and move the rest to files opened on demand.

## Principles

1. State the outcome, not the topic, in the imperative. A colleague with no context should know what to produce and when they are done.
2. Give the reason behind each constraint. Claude generalizes from a reason; it applies a bare rule literally.
3. Give the context the model lacks, and add what the user did not think of: decisions, edge cases, failure modes. Irrelevant material lowers accuracy, so every addition must be specific to this task.
4. Rewrite vague words into observable criteria: "natural", "better", "clean", "no hacks" become something a reader can check.
5. Make success checkable: name the test, build, script or inspection that proves it, and ask for its output as evidence.
6. Delimit pasted data in its own tag and mark it as data. The user's request is not data (Standard 3).
7. With long material, put it first and the ask last. Order rules by priority, since earlier ones win in dense lists.
8. For format or style, give 3 to 5 varied examples in `<example>` tags. Identical examples get copied, incidental features included.
9. Say what to do rather than only what to avoid, and pair each concrete prohibition with the alternative.
10. Use calm wording. Emphasize at most the one rule that is observed to be skipped.
11. A role line frames; it does not add accuracy. Spend tokens on context, not personas or appeals.
12. Don't ask for reasoning in the response ("think step by step"). Depth comes from the effort setting.
13. Cut filler, never substance. Anything that must always happen belongs in a hook.
14. Match specificity to fragility: heuristics where many approaches work, exact commands and order where one mistake is costly.
15. Draw the scope: in and out, act or advise, which actions need confirmation, and what to do with findings outside the task (usually: report, don't fix).
16. Give the whole spec in one message; a spec spread over turns makes the model commit early to wrong assumptions.

## Audit checklist

- [ ] English throughout, except quoted data; no line about the answer language.
- [ ] Standard format for the artifact; canonical tags in order; no other section tags, no `#` headings inside a task, brief or API prompt.
- [ ] No tag or passage reproduces the request; every point of the request gained something (Workflow step 8).
- [ ] A colleague with no context would know what to produce and when it is done.
- [ ] `<pitfalls>` and `<verification>` are specific to this task, not generic advice.
- [ ] `<ideas>` has 3 to 7 non-obvious items and the decision rule from enrich.md; absent in self-briefs.
- [ ] Every path, command and name was checked against the repo or the user, or marked as created by the prompt.
- [ ] Constraints carry reasons; no two rules contradict, or the priority is stated.
- [ ] Emphasis appears at most once or twice; nothing asks for step-by-step reasoning.
- [ ] Long material sits above the instructions; `<output>` comes last.
- [ ] Examples are tagged, varied and consistent with the rules.
- [ ] Untrusted text is delimited and marked as data.
- [ ] Delegated: budget in tool calls, files and output caps, with a checkpoint; floor + load fits the ceiling.
- [ ] Each named skill passes skills.md.
- [ ] Saved under `.prompts/` (or the stated exception); the delivery is at most 8 lines.
