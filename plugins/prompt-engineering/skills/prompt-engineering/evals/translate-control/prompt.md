---
tags: [prompt-engineering, translate]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, AskUserQuestion]
---

Escreva um prompt para o agente adicionar paginação por cursor (keyset) ao endpoint GET /orders em app.py: parâmetros de query `after_id` e `limit` (padrão 50, máximo 200), ordenação por id crescente, resposta com `items` e `next_after_id` (null na última página). Incluir testes em test_orders.py para primeira página, página do meio, última página e limit acima do máximo.
