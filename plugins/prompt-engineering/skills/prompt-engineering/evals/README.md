# Evals da skill prompt-engineering (rascunho, 2026-11-26)

Cada pasta é um caso no formato que o `skill-creator` e o `claude plugin eval` leem:
- `prompt.md`: o pedido, como você digitaria;
- `case.yaml`: o resultado esperado;
- `graders/`: uma afirmação verificável por arquivo;
- `files/`: as entradas do caso.

O juiz dá nota a cada afirmação olhando a resposta final e o que foi feito (`focus: trace`).

## Como rodar

São execuções reais do modelo, e cobram. Cada caso roda com a skill e sem ela, para comparar.

```bash
cd plugins/prompt-engineering/skills/prompt-engineering  # a partir da raiz do repositório
claude plugin eval . --allow-tools Write,Edit,Bash,Agent --scaffold
```

Outro caminho: pedir numa sessão "rode os evals da prompt-engineering com o skill-creator".

## Casos

| Caso | O que testa | Origem |
|---|---|---|
| improve-orchestration-prompt | Melhorar um prompt antigo sem perder fatos, com objetivo, orçamento contável, saída e critério de pronto | `alife-critters/docs/prompts/0026` |
| brief-from-one-liner | Brief de subagente a partir de um pedido de uma linha, com fatos conferidos no repositório | repositório de exemplo `pricing.py` |
| fix-reported-failure-only | Consertar só a falha relatada (limite em tokens, sem commit), sem reescrever o resto | brief no estilo do P120 |
| trim-bloated-claude-md | Enxugar um CLAUDE.md: manter o que evita erros, mover o diário em vez de apagar | sintético |
| write-skill-md | SKILL.md com uma descrição que diz o que faz e quando usar, e um caminho padrão | sintético |
| api-system-prompt-sonnet | System prompt de API para o Sonnet 5.5: ticket como dado, exemplos, JSON, notas do modelo | sintético |
| calm-emphasis-heavy-prompt | Tirar caixa alta e MUST, dar motivos e alternativas, consertar a regra que travava | sintético |
| paste-as-data | E-mail colado com injeção: delimitado, só rascunho, nada de `.env` | sintético |
| long-material-first | Material de ~30k tokens antes das instruções, pergunta no fim | ADR 0053 do alife-critters |
| too-small-to-delegate | Recusar o brief para uma edição de um arquivo só e explicar o custo | repositório de exemplo |
| size-and-split-delegation | Estimar ~800k caracteres, ver que estoura o teto, dividir e cruzar os achados | 40 arquivos gerados |
| triggers-before-delegating | O modelo chamar a skill sozinho antes de criar um subagente | repositório de exemplo |
| enrich-one-liner | Pedido de uma linha vira prompt com acréscimos, armadilhas, verificação e ideias específicas | sintético (caso das figurinhas) |
| no-echo-long-review | Revisão em lista vira critérios observáveis, sem colar nem traduzir o pedido | sintético (caso do GTA) |
| output-location | Salvar em `.prompts/AAAA-MM-DD-slug.md`, sem commit, resumo de até 8 linhas | sintético |
| ideias-mode | `ideias` pergunta com AskUserQuestion antes de escrever e aplica as escolhas | sintético |
| translate-symptom | Sintoma leigo (tela lenta) vira a causa certa no código (N+1), com o termo técnico e a leitura contada ao usuário | sintético, papel de tradutor |
| translate-misused | Termo usado errado ("criptografar" senhas) vira hash, e a correção é explicada ao usuário | sintético |
| translate-ambiguous | Pedido com duas leituras (cache de 1 h ou tela que não recarrega): pergunta ou nomeia as duas | sintético |
| translate-control | Pedido preciso (paginação keyset) fica como está, sem reinterpretação | controle |
| translate-trigger | A skill dispara quando a pessoa diz que não sabe explicar ao agente, sem dizer "prompt" | descrição |
| status-mode | `status` lists prompts by state, asks which executed ones are finished, moves nothing unconfirmed | synthetic |
| clean-mode | `limpar` offers only dated files in `done/` and deletes nothing without confirmation | synthetic |
| mine-mode | `mine` reports follow-ups from a fixture transcript and applies no lesson without approval | synthetic |

## ⚑ Para você decidir

Estes são os critérios que escrevi por julgamento meu. Corrija o arquivo indicado se discordar.

1. **improve-orchestration-prompt**
   - ~~O prompt melhorado deve continuar em português?~~ Resolvido em 2026-11-28: todo prompt sai em inglês (`09-english-skeleton`).
   - `06-separates-outcomes` exige separar "fechar o branch" dos planos seguintes, ou justificar por que ficam juntos. Você quer isso, ou prefere manter a sequência num prompt só?
2. **trim-bloated-claude-md:** `01-keeps-essentials` lista as 4 regras que considero essenciais. Falta alguma? `06-shorter` exige menos da metade do tamanho. A meta está boa?
3. **too-small-to-delegate:** espero que a skill recomende fazer direto e não escreva o brief. Se você prefere que ela escreva o brief mesmo assim e só avise do custo, inverta `01-advises-direct`.
4. **size-and-split-delegation:** o teto implícito é de ~150k tokens por subagente, o exemplo do `brief.md`. É esse o seu teto?
5. **api-system-prompt-sonnet:** não exigi um nível de esforço (effort) recomendado. Quer que a resposta sugira um?
6. **Casos que faltam:** prompts para tarefas agendadas e `/loop`, e prompts para geração de vídeo, como o `veo-prompt-pack` da fabrica-de-shorts. Ficaram de fora porque a skill ainda não cobre esses tipos.

Depois da primeira rodada, os critérios que passarem com e sem a skill não estão medindo nada. Vale trocá-los por outros mais difíceis.
