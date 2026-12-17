# prompt-engineering

Turns rough requests into complete prompts for Claude Code and Claude models, saves them under `.prompts/`, and tracks, cleans up and learns from them (`status`, `clean` and `mine` modes).

## Requirements

Python 3, standard library only. Linux or macOS.

## Session-end hook

`record_run.py` runs when a session ends and records which saved prompts it ran in `~/.claude/prompt-runs.jsonl` (paths, dates and transcript paths, no message text), so a run stays known after its transcript is deleted.

- Plugin install: nothing to do, `hooks/hooks.json` registers it. Disabling the plugin disables the hook.
- Skill folder copied or symlinked into `~/.claude/skills/`: run `python3 ~/.claude/skills/prompt-engineering/scripts/install_hook.py` (`--dry-run` to preview, `--uninstall` to remove).

Use one of the two. With both, the hook runs twice and the second run records nothing new.

## Other agents

The skill folder (`skills/prompt-engineering/`) runs in any agent that loads Agent Skills (Codex CLI, Gemini CLI, Cursor, OpenCode...): copy or symlink it where that agent looks for skills. The prompts it writes still target Claude Code and Claude models. Without Claude Code you lose:

- Run tracking: the hook and the transcripts it reads are Claude Code's, so runs in other agents are not recorded and `status` and `mine` show their prompts as pending (no evidence). `record_run.py` can be run by hand only for a Claude Code transcript: `echo '{"transcript_path": "<file>.jsonl"}' | python3 scripts/record_run.py`.
- Calibration: `calibrate.py` measures from Claude Code transcripts; elsewhere it falls back to `calibration-log.jsonl` and its defaults.
- `install_hook.py` edits Claude Code's settings and refuses to run without `~/.claude/`.
