# Enrichment playbook

Read this on every run (Workflow step 4). It turns a request into the prompt the user would have written with more time and expertise. Each addition must be specific to this task and this repo; a generic line ("write clean code", "handle errors") is filler and gets cut.

## Contents
- Where each addition goes
- Lenses (apply all)
- Checklists by task type
- Agent failure modes and their countermeasures
- Word choice
- The `<ideas>` section
- Ideas mode

## Where each addition goes

| Kind of addition | Section | Test |
|---|---|---|
| Follows from the request; the user would say "obviously" | `<requirements>` | Leaving it out would give a result the user rejects |
| A decision the request left open, with one sensible answer | `<requirements>` or `<constraints>`, and listed in the chat summary as an assumption | Changes the result, but asking would waste the user's time |
| A decision with several sensible answers that change the result a lot | Ask the user before drafting (Claude Code: AskUserQuestion; elsewhere: one message with numbered options) | The prompt would be wrong half the time if you guess |
| A trap, gotcha or way the agent is likely to fail | `<pitfalls>` | Specific to this task, repo or model |
| A way to prove it worked | `<verification>` | Runnable or inspectable, with the evidence to report |
| Widens scope: a feature, an extra deliverable, an alternative approach | `<ideas>` | The task succeeds without it |

## Lenses (apply all)

Run every lens; most produce one to three lines. Skip a lens only after deciding it is irrelevant here.

1. **Real intent.** Why does the user want this, and what would make them say "that's exactly it"? Name the end user or consumer of the result. Put the why in `<context>` so the reader can make the judgment calls the prompt cannot foresee.
2. **Unstated decisions.** What must the reader decide that the request is silent on? Inputs, outputs, formats, scale, platform and versions, persistence, naming, where files go, what happens on failure, defaults. Settle each (lens table above).
3. **Edge cases.** Empty, huge, malformed, concurrent, offline, first run, repeated run, unicode, time zones, permissions, the case the user's example does not cover.
4. **Agent failure modes.** Pick the ones this task invites from the list below and write the countermeasure into `<pitfalls>` or `<constraints>`.
5. **Repo caveats.** Gotchas from CLAUDE.md, recent commits, earlier failures in this conversation, shared build dirs, slow commands, generated files that must not be hand-edited, conventions (branching, merge, commit style). These are the highest-value additions because no generic prompt contains them.
6. **Verification.** How will anyone know it worked? Prefer a command with an expected result; for visual or behavioral work, a screenshot, a recording, a sample run or a metric. Ask for the evidence in the report.
7. **Word choice.** Replace vague words with observable criteria (section below). Use the domain's precise vocabulary. Resolve contradictions in the request, stating the priority.
8. **Ideas.** What would a senior specialist in this domain suggest that the user did not mention? (Section below.)

## Checklists by task type

Use the one or two that match; they prompt thinking, not lines to copy.

- **New project or app:** stack choice and why; project layout; how to run, test and build from a clean checkout; config and secrets handling; the smallest end-to-end slice first; platform limits (store rules, file size, API quotas); licensing of assets and dependencies; README with run steps.
- **Bug or investigation:** reproduce first and record the reproduction; find the root cause before changing code; a test that fails before and passes after; check siblings with the same cause; bisect when it used to work; instrument instead of guessing; when to stop and report.
- **Feature:** acceptance criteria per behavior; interaction with existing features; migration of existing data; defaults and settings; empty, loading and error states; performance budget; what is explicitly out of this change.
- **Refactor:** behavior must not change, and the proof (tests, golden output, snapshot); scope boundary; incremental steps that each keep the build green; public interfaces to keep.
- **Research or report:** the decision the report feeds; sources to prefer and to distrust; separate verified facts from inferences; how deep and how long; what a useful conclusion looks like (a recommendation, a ranked list, a testable proposal); where to save it.
- **Media or creative (video, pixel art, UI, audio):** the look and feel as concrete references or constraints; resolution, frame rate, duration, palette; how to inspect the result (frames, contact sheet, screenshot at real size); originality and asset licensing; the house style and its checker scripts.
- **Data or conversation analysis:** input format and noise to drop; privacy of the people in the data; sampling versus reading everything; quantitative and qualitative findings separated; examples quoted with locations.
- **Review or audit:** what counts as a finding (correctness and stated requirements, not taste); severity scale; evidence per finding (file:line); no fixes unless asked.

## Agent failure modes and their countermeasures

| Failure | Countermeasure to write into the prompt |
|---|---|
| Patches the symptom (special case, magic constant, per-instance tweak) | Define what counts as a patch here; require the fix to remove the defect in other cases with the same cause |
| Fits the tests (hard-coded expected values, weakened assertions) | Tests verify, they don't define; if a test is wrong, report it instead of editing it to pass |
| Stops early with a progress report or an offer to continue | Say the user is not watching; keep going until done or blocked by a destructive step or a real scope change |
| Claims done without running anything | Name the check, require its output; syntax checks don't count |
| Inflates scope (extra files, docs, refactors) | Stop when the requested work is done; list extras as follow-ups |
| Overwrites the user's work | Check `git status` first; stop if there are changes it did not make |
| Assumes silently | List assumptions in the report; ask before any irreversible choice |
| Reads too much, runs out of context | Name files and line ranges; send long output to a file; budget in tool calls with a checkpoint |
| Loops on the same hypothesis | After two failed attempts on one line of attack, change method (bisect, minimal case, ablation, instrument) |
| Trusts stale facts (APIs, limits, versions) | Re-check fast-moving facts at the source and cite where they came from |

## Word choice

Turn each vague word into something a reader can check. Examples:

| Vague | Observable |
|---|---|
| "more natural" conversation | replies vary in length; no restating of the user's message; references to elapsed time when hours passed |
| "smooth" animation | holds the target frame rate; no frame shows a jump larger than N px |
| "no hacks" | the fix lives in the shared code path; no condition reachable by only one named case |
| "clean" design | one type scale, one spacing scale, at most N colors |
| "fast" | the named operation under N ms on the named machine |

Keep the user's own domain names (project terms, character names, file names) exactly as they are.

## The `<ideas>` section

- 3 to 7 items, each one line: the idea, why it helps this objective, and its rough cost.
- Non-obvious and specific: something the user would not have listed. "Add tests" is not an idea; "record a golden frame per scene so later palette changes show up as a diff" is.
- Mix kinds when possible: a product or design idea, a robustness idea, a cheaper or faster approach, a future-proofing seam.
- End the section with this rule, verbatim: "Adopt an idea only if it serves the objective without widening the scope set in `<constraints>`; otherwise list it in your final report as a follow-up."
- Omit `<ideas>` in a brief you send to your own subagent.

## Ideas mode

Triggered when the arguments start with `ideias` or `ideas` (Claude Code: `/prompt-engineering:prompt-engineering ideias <request>`).

1. Do Workflow steps 1 to 3 (artifact, intent, facts).
2. Generate 8 to 15 ideas grouped by kind (product, robustness, approach, future). To avoid the obvious, use the Verbalized Sampling method of the `creativity` skill, if installed: sample candidates across the probability range and keep the low-probability ones that still serve the intent.
3. Ask the user to pick (Claude Code: AskUserQuestion, multiSelect; at most 4 questions of up to 4 options, so group or keep the strongest; elsewhere: one message listing the ideas by number, answered with the numbers). Each option's description says what it adds and costs.
4. Chosen ideas become requirements; strong unchosen ones may stay in `<ideas>`; rejected ones are dropped. Continue the default workflow from step 4.
