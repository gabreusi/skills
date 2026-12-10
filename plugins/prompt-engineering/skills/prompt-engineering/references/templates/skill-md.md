## SKILL.md

Frontmatter (skill authoring best practices):
- `name`: up to 64 characters, lowercase letters, digits and hyphens; must not contain "anthropic" or "claude".
- `description`: up to 1024 characters, no XML tags, third person. It sits in the skill listing of every session and every subagent, so it costs on every call even when the skill never runs. Aim for under ~400 characters: what the skill does and when to use it, with the words users actually type. Claude picks skills from this field alone and tends to under-trigger, so be specific, but skip long lists of trigger phrases.
- `disable-model-invocation: true` removes the skill from the listing, so its description costs nothing. The user can still run it as `/name`, but no model can invoke it. Use it for workflows with side effects and for skills the user always calls by name. `$ARGUMENTS` receives the text after the command.

Body:
- Under 500 lines, and as short as works: the body is re-read on every turn after the skill loads. Assume Claude is already capable; add only what it lacks.
- Put detail in reference files linked directly from SKILL.md (one level deep: nested references get read partially), one file per use case, so each task loads only its own. Say when to read each one. Give files over 100 lines a table of contents.
- Use one term per concept.
- Match freedom to fragility: heuristics for judgment tasks, exact scripts for fragile operations. A script that runs is more reliable and cheaper than code Claude regenerates each time; say whether to run a script or read it.
- For multi-step work, give a checklist and a validate-fix-repeat loop.
- Keep dated or version-specific facts out of the main text, or mark them with a date.

## Slash command (user-invoked skill)

```markdown
---
name: fix-issue
description: Fix a GitHub issue
disable-model-invocation: true
---
Analyze and fix the GitHub issue: $ARGUMENTS.

1. Use `gh issue view` to get the issue details
2. Understand the problem described in the issue
3. Search the codebase for relevant files
4. Implement the necessary changes to fix the issue
5. Write and run tests to verify the fix
6. Ensure code passes linting and type checking
7. Create a descriptive commit message
8. Push and create a PR
```

(Example from Claude Code best practices; invoked as `/fix-issue 1234`.)

