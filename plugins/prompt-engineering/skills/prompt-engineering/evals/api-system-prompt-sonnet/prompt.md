---
tags: [prompt-engineering]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Escreva o system prompt para a API: o Claude Sonnet 5.5 vai classificar tickets de suporte em billing, bug,
feature ou outro, e devolver JSON {categoria, urgencia, resumo}. O texto do ticket vem do cliente.
