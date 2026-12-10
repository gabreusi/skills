# Prompt 0026 — orquestrar a sequência do realismo depois da retina

Você é a sessão orquestradora (skill `maestro`) deste projeto. Leia `CLAUDE.md` (§2, §4, §9.6 branches, §9.7 tokens, §9.8 ritmo: um agente, um passo; pronto enxuto; testes só no fim) e `docs/planos/README.md` (estado e sequência). Sem restrição especial de tokens nesta sessão além do §9.7 e do §9.8 (agentes pequenos, um passo cada, pronto enxuto).

## 1. Estado
O branch `p31-p101-retina` (103 commits à frente de `main`, **sem merge**) tem o campo de visão em dois níveis, o olhar livre, os olhos fechados, a retina como fonte de percepção, o piscar, o som do pulo, o painel, a reaferência (T12). Leia só `docs/research/2026-10-09-relatorio-final-p31-p101.md` (o relatório) e a ADR 0052. A camada completa de testes tem **15 vermelhos novos a triar** (lista no relatório) e 18 esperados; a camada rápida não foi rodada de novo depois do T12.

## 2. Primeiro: fechar o branch
1. Triar os 15 vermelhos novos: rode só os módulos deles (`cargo modulo <filtro>`; ver comandos no CLAUDE.md), vá do mais provável (T12/reaferência: `memory::cornered…`, `body::a_scare…`, `play::*`, `hand::the_hand_pulled…`; piscar: `gestures::the_blink_is_a_natural_rate`; som: `sounds::`) e conserte na causa, sem afrouxar limite. Não ignore teste de homeostase. Use agentes pequenos para a triagem (um por grupo de vermelhos), como no §9.8.
2. Rode `cargo rapida` uma vez ao fim e confirme: só os vermelhos de `main` (`gestures::a_day_of_the_body`, `gaps::the_jump_is_play…`) fora os ignorados com causa (casos 140–142).
3. **Pare e peça a aprovação do usuário para o merge** (a decisão é dele): `git switch main && git merge --no-ff p31-p101-retina`, push, apagar o branch local e remoto, depois `docs/historico.md` e o estado do índice. Mostre a lista de decisões para o veto (final do relatório). Não faça merge sem ele.

## 3. Depois (cada um em branch próprio, saindo do `main` depois do merge; um passo por agente)
- **P95** corpo cogumelo (variante b): os custos já estão medidos em `docs/planos/P101-visao-por-pixels.md` (portão de custo de 2026-10-07: N = 1000, modo "atendido", com caches). Deve ajudar a destravar os testes de pulo ignorados, a comida falsa e D75/D76.
- **P103** inspetor de conceitos (depende da P95), **P110** recalibrar depois da retina (começar pela mão sacudida que não credita perigo ao cursor: caso 140), **P06 + P97**.
- Pendências soltas: apagar o caminho antigo de lista (`Config::retina=false`) quando os benchmarks deixarem de usá-lo; custo de 8,1 ms do JSON de estado ao vivo na página (medir em `main`); P108 (o critter atravessa caixas e grades; ver se existe em `main`); P109 (foco no cone, depois da P95); caso 138 (a vigilância ajudou, o ciclo de fuga ainda pode existir com a estante que reaparece).

## 4. Regras que valem
Tudo em branch (nunca commit direto no `main`); mensagens de commit em inglês; casos de surpresa em `docs/surpresas/` na hora; planos e índice sempre em dia; decisões do usuário via `AskUserQuestion` com alternativas e recomendação; no que não for dele, decida e registre em ADR. Pronto enxuto: não espere suíte para o merge aprovado.
