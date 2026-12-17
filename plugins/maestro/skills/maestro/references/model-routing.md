# Model and effort routing

Pick the cheapest model that will do the task right the first time. A failed cheap run plus a retry costs more than one correct run on a stronger model. So route by how much judgment the task needs, not by how big it is.

## Tiers and models

This skill routes by tier. The `model` column is the Claude Code mapping (the Agent tool's `model` values); prices are per million tokens (input / output) from Anthropic's models overview, checked 2026-10, and all four have a 1M-token context window. On another host, map each tier to its own models: small = its cheapest model that still follows a precise brief, mid = its everyday coding model, top = its strongest general model, frontier = a still stronger and pricier one if it has one (otherwise use top). Write the mapping in the plan file. If the host can't set a model per worker, every worker runs on the session's model: say so in the plan, and lean on effort and small briefs instead.

| Tier | `model` | Model | Price | Speed | Default effort | Use for |
|---|---|---|---|---|---|---|
| small | `haiku` | Haiku 5.5 | from $0.10 / $0.50 | fastest | medium | Read-only lookups, locating code, extracting facts from logs or docs, classifying, summarizing test output. Also exactly-specified mechanical edits (rename across files, apply a given diff). |
| mid | `sonnet` | Sonnet 5.5 | $2 / $10 | fast | high | Well-specified implementation, writing tests from a spec, fixing breakages with a known cause, doc updates, running already-designed measurements, routine reviews, migrations that follow a pattern. This is the workhorse for executing decided plans. |
| top | `opus` | Opus 5.5 | $4 / $20 | moderate | medium | Design, diagnosing bugs with unknown cause, cross-cutting refactors, ambiguous specs, correctness and security review, planning workers. |
| frontier | `fable` | Fable 5.1 | $10 / $50 | slower | high | Hardest reasoning: high-blast-radius architecture, subtle concurrency or numerical bugs that the top tier already failed, long-horizon autonomous work. Use sparingly. |

If you omit `model`, the worker inherits the session's model (in Claude Code, or `CLAUDE_CODE_SUBAGENT_MODEL` if set). Pass `model` explicitly whenever the task is cheaper than your own tier. Claude Code's `fork` ignores `model`.

## Effort (Claude Code: the Agent tool's `effort`: low, medium, high, xhigh, max)

Effort controls how much the model thinks, not how long its answer is. This skill authorizes you to set it per task. On other hosts, use their reasoning-effort setting where a worker can have its own (Codex: `model_reasoning_effort`); otherwise skip this section.

| Task shape | Effort |
|---|---|
| Mechanical, fully specified, lookup or extraction | `low` |
| Normal implementation following a decided design | omit (model default) |
| Design, diagnosis, tricky logic, review where misses are costly | `high` |
| Hard multi-step debugging or architecture where the top tier at `high` struggled | `xhigh` |
| `max` | Rarely. Only when quality matters far more than cost and lower levels failed. |

Per Anthropic's guidance, `low` and `medium` keep strong quality at a fraction of the tokens on current models. Use them freely where quality holds.

## Quick routing by task

Tier first, Claude Code `model` in parentheses.

- Find where X is defined or used, or list callers → small (`haiku`), read-only worker (Claude Code: `Explore`), effort `low`
- Summarize a 5k-line log or test output → small (`haiku`)
- Implement a function or module to a written spec → mid (`sonnet`)
- Fix the tests a known change broke → mid (`sonnet`), effort `low` or default
- Update docs or a changelog for finished work → mid (`sonnet`), effort `low`
- Bug where you can't name the cause yet → top (`opus`), effort `high`
- Design an interface or data model, or plan a large feature → top (`opus`) with effort `high` (or do it yourself)
- Security, auth or migration review → top (`opus`), effort `high`, fresh context
- The top tier failed twice on a hard reasoning problem → frontier (`fable`), with the failure notes

## Escalating and de-escalating

- **Failure from capability** (it understood the task but got it wrong): move one tier up and include what the failed run learned.
- **Failure from the brief** (it misunderstood): fix the brief and keep the model.
- **A cheaper tier keeps succeeding** on a class of task: route that class down from now on, and note it in the plan file.
- **Bulk repetitive work** (the same transform over many files): prove the brief on one file with mid (`sonnet`), then fan out with small or mid (`haiku`, `sonnet`) at `low` effort.
