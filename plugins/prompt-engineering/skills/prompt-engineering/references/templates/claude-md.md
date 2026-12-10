## CLAUDE.md

Loaded into every session and every subagent, and re-read on every turn. Its cost is `wc -c` / 2.3 tokens × every call of every agent. For each line ask: would removing it cause Claude to make mistakes? Move status logs, histories and rarely needed detail to files the reader opens on demand, and leave a one-line pointer.

| Include | Exclude |
|---|---|
| Bash commands Claude can't guess | Anything Claude can figure out by reading code |
| Code style rules that differ from defaults | Standard language conventions Claude already knows |
| Testing instructions and preferred test runners | Detailed API documentation (link to docs instead) |
| Repository etiquette (branch naming, PR conventions) | Information that changes frequently |
| Architectural decisions specific to your project | Long explanations or tutorials |
| Developer environment quirks (required env vars) | File-by-file descriptions of the codebase |
| Common gotchas or behaviors that aren't self-evident | Self-evident practices like "write clean code" |

(Table from Claude Code best practices.)

- If Claude keeps breaking a rule that is in the file, the file is probably too long and the rule is lost; prune before adding emphasis.
- If Claude asks questions the file answers, the wording is ambiguous.
- Knowledge needed only sometimes goes in a skill; actions that must always happen go in a hook.
- Import other files with `@path/to/file` instead of pasting them.
- A line such as "When compacting, always preserve the full list of modified files and any test commands" controls what survives compaction.

