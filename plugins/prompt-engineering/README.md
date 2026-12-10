# prompt-engineering

Turns rough requests into complete prompts for Claude Code and Claude models, saves them under `.prompts/`, and tracks, cleans up and learns from them (`status`, `clean` and `mine` modes).

## Requirements

Python 3, standard library only. Linux or macOS.

## Session-end hook

`record_run.py` runs when a session ends and records which saved prompts it ran in `~/.claude/prompt-runs.jsonl` (paths, dates and transcript paths, no message text), so a run stays known after its transcript is deleted.

- Plugin install: nothing to do, `hooks/hooks.json` registers it. Disabling the plugin disables the hook.
- Skill folder copied or symlinked into `~/.claude/skills/`: run `python3 ~/.claude/skills/prompt-engineering/scripts/install_hook.py` (`--dry-run` to preview, `--uninstall` to remove).

Use one of the two. With both, the hook runs twice and the second run records nothing new.
