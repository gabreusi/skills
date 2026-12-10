## Subagent brief

The subagent starts cold. Each one needs an objective, an output format, the tools and sources to use, and clear task boundaries. One-line delegation causes duplicated, misdirected work. Agents misjudge effort, so the brief states a budget in units the agent can count.

```text
<context>
[What the work is for and what is already known, so it is not re-derived. Relevant decisions and why. Pointers (path:lines), not pasted files.
Only if a skill fits (see skills.md): "Before anything else, invoke the Skill tool with `<name>`. Then read only `<reference file>`."]
</context>

<objective>
[One sentence: what to find or produce, and the concrete criterion for done, e.g. "the failing test passes".]
</objective>

<requirements>
- [What to do, enriched with criteria. Exact files and line ranges to read; commands to run; what to search first.]
</requirements>

<constraints>
- [Read-only or may edit? Files not to touch. Out of scope, with reasons.]
</constraints>

<pitfalls>
- [The failure modes this task invites, each with its countermeasure (enrich.md).]
</pitfalls>

<verification>
- [The check that proves the result, and its output to include.]
</verification>

<budget>
At most N tool calls. Send long output to a file and read it with grep or tail (`cmd > out.txt; tail -40 out.txt`). At call N, commit what works and report what is left.
</budget>

<output>
[Exact structure and length, e.g. "under 300 words: findings as file:line plus one sentence each; then open questions". Separate verified facts from inferences.]
</output>
```

A brief you send to your own subagent has no `<ideas>` section: you already decided the scope. A brief the user will run later may carry one.

For a reviewer, say what counts as a finding. A reviewer asked to find gaps reports some even in sound work, so ask only for gaps in correctness or the stated requirements.

Delegate when work can run in parallel, needs an isolated context, or reads many files. Do a single grep or a single-file edit directly: a brief plus the agent's floor costs more than the work.

## Budget

The agent cannot see its own context size. "Stay under 150k tokens" cannot be followed, and every agent that got a token cap overshot it, by a median of ~40% (evidence M1). So size the task in tokens yourself, then write the budget in the brief as a count of tool calls.

1. **Measure the constants once per session:** `python3 <skill-dir>/scripts/calibrate.py` (`<skill-dir>` is the base directory shown when this skill loaded), run from the repo root. It prints the floor, the cost per call and the chars/token ratio from this project's transcripts. Add `--record` to append them to `calibration-log.jsonl`; when a project has no transcripts, use the log's figures for a similar project. Defaults if both are empty: subagent floor ~80k, main session ~100k, ~0.9k per call, 2.3 chars/token.
2. **Estimate the final context:** floor + calls × 0.7k + (bytes it reads + bytes of command output) / 2.3 + about twice the code it writes. Skills add body + the reference files it reads.
3. **Check it against the ceiling.** The ceiling is final context, floor included, so a 150k ceiling leaves ~80k for work, or ~40 calls of normal reading. If the estimate passes the ceiling, split the task. Split also when the goal joins two outcomes with "and", spans two subsystems, or mixes deciding a design with building it.
4. **Write the budget the agent can count:** a number of tool calls, the named files and line ranges, output caps, and a checkpoint ("at call N, commit and report"). Keep the token figure for the planner and the user.
5. **Estimate usage too, when limits matter:** each call re-reads the whole context, so usage ≈ calls × (floor + growth / 2). For example, 50 calls from a 100k floor to 190k come to ~7M input tokens. Cache reads are cheaper, but they still count toward subscription windows.

After the agent returns, compare its final token count with the estimate. Use the difference to correct the next estimate, instead of re-guessing.
