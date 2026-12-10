## Custom agent definition

`.claude/agents/<name>.md`. The `description` decides when Claude delegates to it, so write it as a trigger. The body is the agent's system prompt.

```markdown
---
name: security-reviewer
description: Reviews code for security vulnerabilities
tools: Read, Grep, Glob, Bash
model: opus
---
You are a senior security engineer. Review code for:
- Injection vulnerabilities (SQL, XSS, command injection)
- Authentication and authorization flaws
- Secrets or credentials in code
- Insecure data handling

Provide specific line references and suggested fixes.
```

(Example from Claude Code best practices.) Restrict `tools` to what the job needs, since every tool schema also costs context on every call. Add `skills: [name]` only for a skill the agent needs on every run (see skills.md). A preloaded skill's body is part of the agent's floor.

