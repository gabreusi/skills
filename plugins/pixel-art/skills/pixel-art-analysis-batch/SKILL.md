---
name: pixel-art-analysis-batch
description: Runs the pixel-art-analyst agent over a collection of pixel-art references, one agent per file, skipping finished sheets, then builds the collection index.
disable-model-invocation: true
argument-hint: "<files or folders...> [--out <analysis folder>] [--parallel N] [--max N]"
---

# Pixel-art analysis, batch

Analyze every media file in the given files and folders with one `pixel-art-analyst` agent per file, then build `INDEX.md` for the collection.

Options: `--parallel N` is how many analyses run at the same time (default 1, at most 3); `--max N` caps how many analyses this run starts (default: the whole queue), which leaves room in the user's usage window for other work.

Why one at a time by default: usage limits are per time window, so running analyses in parallel does not fit more work in a window, it only spends it faster, and when the limit hits every analysis in flight stops halfway. With one at a time, at most one analysis is left unfinished.

`T` stands for `uv run --quiet ${CLAUDE_SKILL_DIR}/../pixel-art-analysis/scripts/measure_art.py`; write the full command in every shell call (variables do not persist, and zsh does not split them into words). `${CLAUDE_SKILL_DIR}` is this skill's folder: Claude Code fills it in; any other agent writes this folder's real path (`realpath`) in its place.

**Other agents.** The steps name Claude Code's tools (the Agent tool, SendMessage, completion notifications). Elsewhere use the host's subagent feature: each analyst is a subagent whose instructions are the text of `../../agents/pixel-art-analyst.md` after its front matter, then the prompt of step 6; keep the same limits on how many run at once. A host that cannot resume a stopped subagent reruns the batch instead (step 7, "In a new session"). A host with no subagents: stop after step 2 and tell the user to analyze each queued file with the `pixel-art-analysis` skill, one fresh agent session per file (a sheet costs too much context to run several in one session), then to run this skill again for the index.

## Steps

1. **Inputs and analysis folder.** The inputs are the files and folders in the command's arguments; folders are searched recursively. The analysis folder (the root that will hold one subfolder per input folder, each with one folder per file) is the value after `--out`. When the arguments name no input, ask the user which files or folders to analyze; never assume a location. When they name no `--out`, propose `<nearest common parent of the inputs>/pixel-art-analysis` and ask the user to confirm it or give another. Use that root, as an absolute path, in every `plan` and `index` call and in every agent prompt.
2. **Plan.** Run `T plan <inputs> --root <root>`. Each line is `state<TAB>output folder<TAB>input`; the last line counts the states. The queue is every `new` and `partial` file. `complete` files are skipped. `stale-tool` files were analyzed with another version of the tool: list them and redo them only if the user asks. `not-media` files are skipped and listed in the final report.
3. **Check the agent exists.** If the Agent tool offers no `pixel-art-analyst` type, stop and tell the user to restart Claude Code (agent files are read at session start) or to install the agent (`agents/pixel-art-analyst.md` of the pixel-art plugin).
4. **Confirm the cost.** The agent runs on Claude Opus 5.5 at medium effort, fixed in its definition so that every sheet comes from the same model: do not pass `model` or `effort` when spawning it. Measured on 2026-12-01 with 5 varied files: 20 to 35 tool calls per file, context ending near 70k to 85k tokens, about USD 1.20 per file at API list prices (Sonnet 5.5 cost about half and lost on tutorials and comparisons). Tell the user how many files are queued, how many this run will start (`--max`), how many run at once (`--parallel`) and that estimate, and wait for a yes before starting more than 5 analyses.
5. **Pilot first.** When no `complete` sheet exists under the root yet, run a pilot of up to 5 queued files (started as in step 6, one at a time unless `--parallel` says otherwise) that differ in kind: a clean PNG sprite, a lossy JPEG, a video or GIF loop, a tutorial sheet, and a collection or comparison (pick from the file names and extensions). After the pilot, show each agent's report, point the user to the sheets, and wait for a yes before the rest. The pilot exists because a wrong instruction would otherwise repeat across the whole collection.
6. **Run with a fixed number in flight.** Spawn each agent with the Agent tool, `subagent_type: pixel-art-analyst`, prompt `Analyze this file: <absolute input path>` followed by a line `Analysis root: <root>`.
   - Never have more than `--parallel` analyses running. The Agent tool usually returns at once while the agent works in the background, and a notification arrives when it finishes: start the first `--parallel` agents, then start the next one only after a completion notification, one for one. While agents run and there is nothing else to do, end your turn; the notification wakes you. Do not poll their output files.
   - Keep only each agent's short report; do not open the sheets here, since each costs thousands of tokens and the reports carry what this session needs.
   - An agent that fails for a reason other than a usage limit: record the file and the reason, do not retry it in this run, and go on with the next.
   - Stop starting agents when the queue is empty or `--max` analyses have been started.
7. **Usage limit.** A failure notification that says a usage limit was hit (for example "You've hit your 5-hour limit · resets <time>") means every agent in flight stops too. Start nothing new. Wait for the notifications of the agents still in flight, then tell the user: how many sheets finished in this run, which files stopped halfway (with their agent IDs), the reset time, and that their work is saved. End your turn.
   - When the user says to continue in this same session, first resume each stopped agent with SendMessage (`The usage limit has reset. Continue the analysis from where you stopped, through check and your final report.`), respecting `--parallel`, since resuming keeps the work it already did. Then continue the queue from step 6.
   - In a new session the stopped agents cannot be reached: rerun this command with the same inputs and `--out`. Finished sheets are skipped, and the stopped files show as `partial` and are redone in place.
8. **Keep the tool fixed.** Do not edit `measure_art.py` or the analysis skill while a batch is running: sheets from different versions are not comparable. Collect tool problems the agents report, give them to the user at the end, and append each new one to `TOOL-ISSUES.md` in the analysis root (never inside the plugin folder: updates replace it) (add the sheet to an existing entry's "Hit in" list when it is the same defect).
9. **Index.** When this run ends (queue empty or `--max` reached), run `T plan <inputs> --root <root>` again to confirm the states, then `T index <root>`, so the index reflects every finished sheet even when the queue is not empty yet.

## Report

A table of counts (complete, partial, failed, skipped, not-media); how many files are still queued and that rerunning the command continues with them; each partial or failed file with the reason its agent gave; tool problems the agents reported; the analysis root and the path of its `INDEX.md`.
