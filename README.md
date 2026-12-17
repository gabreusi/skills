# gabreusi-skills

Four plugins of skills: a Claude Code plugin marketplace, and skill folders (a `SKILL.md` each) that any
agent reading the open Agent Skills format can load: Codex, Gemini CLI, Cursor, OpenCode and others.

| Plugin | What it does |
|---|---|
| [`pixel-art`](plugins/pixel-art/README.md) | Makes, refines and critiques pixel art by drawing it with code, from construction sheets and a scoped craft library that keeps your own rules. PixelLab is an optional generator. |
| [`prompt-engineering`](plugins/prompt-engineering/README.md) | Turns rough requests into complete prompts for Claude Code and Claude models, and tracks the prompts it saves. |
| [`maestro`](plugins/maestro/skills/maestro/SKILL.md) | Orchestrates project work through subagents, with token sizing and result checks. |
| [`learn`](plugins/learn/README.md) | Teaches a skill or concept over several sessions, with HTML lessons, quizzes and saved progress. |

## Install

```
/plugin marketplace add gabreusi/skills
/plugin install pixel-art@gabreusi-skills
```

Replace `pixel-art` with the plugin you want. Each plugin's README lists what it needs.

### Other agents
```
git clone https://github.com/gabreusi/skills && cd skills
python3 install.py                              # links every skill into ~/.agents/skills (Codex reads it)
python3 install.py --target <your agent's skills folder> --plugins pixel-art
```
The script links each skill under its own name; keep the checkout where it is (`git pull` updates
every agent) and `python3 install.py --uninstall` removes the links. Start a new agent session to load
them, and call a skill the agent's way (Codex: `$pixel-art-setup`; Claude Code: `/pixel-art:pixel-art-setup`).
What works only in Claude Code: plugin hooks, status lines and anything read from Claude Code's
transcripts, and the subagent definitions run as typed agents; on other agents the skills hand a role
file to the agent's own subagent feature, or do the work themselves and say so. Each plugin's README
says what that changes for it.

## Licence

MIT (`LICENSE`), except where a plugin says otherwise: `plugins/pixel-art/THIRD_PARTY_NOTICES.md` and
`plugins/learn/THIRD_PARTY_NOTICES.md` list the bundled data and code that keep their own terms.
