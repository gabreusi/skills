# Skills in a prompt: whether to name one, and how

A skill is packaged knowledge the model would not apply by default: a design system, a file-format toolchain, a house style, a review checklist. Naming the right skill in a prompt can replace paragraphs of instructions. Naming the wrong one costs its whole body in the reader's context on every turn and can bring rules that conflict with the prompt. So treat a skill like any other line in the prompt: include it only if removing it would cause a mistake.

## See what is available

- **Names and descriptions:** the available-skills list in your own context, when you are Claude Code. Built-in skills (code-review, simplify, loop...) appear only there. Another host lists its own skills, not the reader's: rely on the catalog below.
- **Cost, scope and reference files:** `python3 <skill-dir>/scripts/skill_catalog.py` (`<skill-dir>` is the folder holding SKILL.md) lists every Claude Code skill installed on this machine with its body tokens, on-demand reference tokens and source (`project`, `user`, `plugin`, `synced`). Pass names (`skill_catalog.py impeccable pdf`) for the full description and each reference file with its size. Pass `--project-dir PATH` when the prompt is for another repo. Run it only once a candidate exists, not on every prompt.
- Skills marked `*` are user-only (`disable-model-invocation`). A model reader cannot invoke them.

## When a skill earns its place

All three must hold:
1. The prompt's outcome falls squarely inside the skill's description. Overlap on a keyword or topic is not enough: a UI audit gets the audit-focused skill, not every design skill installed.
2. The skill carries knowledge the prompt cannot cheaply carry itself. If the task needs only one or two of its rules, paste those rules instead.
3. The reader can use it (table below).

Never hand these to a reader that cannot talk to the user: interactive skills that interview or wait for approval (they will invent the answers), planning or orchestration skills (the reader re-plans and may fan out), and session modes that change tone or persona. Run them yourself first and put the decisions in the prompt. Two overlapping skills in one prompt double the cost and give conflicting rules; pick one.

## By reader

| Artifact | Name a skill? | How |
|---|---|---|
| Task prompt in a session | Yes, when one fits | "Use the `X` skill." A user-only skill works only as `/X` typed by the user. |
| Subagent brief | Yes, explicitly | Workers do not inherit skills you loaded. Put it at the end of `<context>`: "Before anything else, invoke the Skill tool with `X`." For a skill whose weight is in references, name the one file: "then read only `reference/audit.md`." |
| Custom agent definition | When every run needs it | `skills: [X]` in frontmatter preloads it. Otherwise name it in the body as for a brief. |
| CLAUDE.md | Point, don't inline | "For UI work, use the `X` skill" instead of copying its rules. |
| SKILL.md | Point to siblings | Name a sibling skill for the part it owns instead of duplicating its rules; say when to hand off. |
| API system prompt, or a prompt for another tool or model | Never | There is no Skill tool. Paste the few rules that matter. |

## Scope of durable files

The catalog shows only this machine. A checked-in CLAUDE.md, project skill or agent definition is read by teammates and CI too, so name only `project`-source skills there, or mark the skill optional ("if the `X` skill is installed"). Naming a `user` or `synced` skill in a shared file breaks it for everyone else. Plugin and synced skills use their prefixed names (`ponytail:ponytail-review`, `anthropic-skills:pdf`).

## Cost

There are two costs.
- **Listing, on every session and agent, even unused:** each model-invocable skill's description. The catalog's `desc` column and total show it.
- **Load:** body + the reference files the reader opens, re-read on every later turn. A 4k skill with a 160k reference folder costs 4k only if the prompt names the one reference to read.

For a brief, add the load to the budget. For N parallel readers that need the same few rules, pasting the rules once is cheaper than N loads. A skill the user always runs by name should be `disable-model-invocation: true`: its listing cost drops to zero and `/name` still works.
