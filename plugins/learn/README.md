# learn

A stateful teaching skill: the current directory becomes a learning workspace with short HTML lessons, reference documents, quizzes whose results are saved automatically, and records of what you have learned. Run the `learn` skill with a topic (Claude Code: `/learn:learn <topic>`). It works in any agent that loads skill folders; `skills/learn/agents/openai.yaml` keeps Codex from invoking it on its own.

## Requirements

Python 3, used by the local server that saves quiz results (`127.0.0.1:8765`).

## Attribution

Modified version of the `teach` skill from [mattpocock/skills](https://github.com/mattpocock/skills), MIT License, Copyright (c) 2026 Matt Pocock. See `LICENSE`. Third-party code is listed in `THIRD_PARTY_NOTICES.md`.
