# Plano do projeto: plugin `practice-tracks`

Faixas de treino, cifras e tablaturas a partir de um arquivo de áudio. Foco em guitarra, útil para
qualquer instrumento. A pesquisa de viabilidade está em [`README.md`](README.md).

**Como usar este arquivo:** toda sessão de trabalho começa lendo "Estado atual" e termina
atualizando "Estado atual", as caixas das fases e o "Diário". É a fonte da verdade sobre onde o
desenvolvimento está; o código e o histórico do git mostram o como.

---

## Estado atual

| | |
|---|---|
| **Fase** | F0 — Fundação |
| **Versão publicada** | nenhuma |
| **Branch** | `claude/pensive-noether-6mxvly` (ainda não mesclado em `main`) |
| **Próximo passo** | ver a primeira caixa vazia de F0 |
| **Bloqueios** | nenhum. Falta testar no computador do usuário (sistema operacional a confirmar) |

---

## Objetivo e limites

O usuário entrega um arquivo de áudio local e pede, em linguagem natural, o que precisa para estudar:

- **Áudios de treino:** a música sem o instrumento dele (ou só com ele), mais lenta, transposta,
  um trecho em loop, com contagem.
- **Análise:** BPM, compasso, tom (e a relativa), acordes com grafia correta, seções.
- **Escrita:** cifra (formato brasileiro, acordes sobre a letra quando o usuário fornece a letra),
  tab de desenhos de acordes, tab rascunho de riffs e solos, MIDI, MusicXML, Guitar Pro, e uma
  página HTML com tab e player.

**Fora do escopo:** baixar músicas (YouTube etc.), redistribuir stems, uso comercial dos modelos
com licença não comercial, transcrição de bateria (fica para depois).

## Princípios (valem para todas as fases)

1. **Só arquivo local.** Nada de downloader embutido. Aviso curto de uso pessoal.
2. **Confiança explícita.** Todo resultado sai com um rótulo de confiança, e tab nota a nota é
   sempre chamada de rascunho, acompanhada de arquivo editável (.gp5 / MusicXML).
3. **O Claude pensa, os scripts medem.** Os scripts devolvem JSON com dados brutos; a skill decide
   grafia, tom ambíguo, capotraste e explicação. Nenhuma "inteligência musical" escondida em
   heurística de script quando o modelo de linguagem faz melhor e de forma visível.
4. **Avisar antes de gastar.** Estimar tempo antes de separar; guardar cache por hash do áudio para
   nunca separar a mesma música duas vezes.
5. **Testável sem música protegida.** Os testes usam a música sintética de resposta conhecida
   (gerada no próprio teste) e, para teste manual, a música CC-BY da pesquisa.
6. **Convenções do repositório:** documentação do plugin em inglês, a skill fala com o usuário na
   língua dele, scripts rodam com `uv`, dados do usuário em `${CLAUDE_PLUGIN_DATA}`, saídas na pasta
   em que a sessão começou.

## Decisões tomadas

| # | Decisão | Por quê |
|---|---|---|
| D1 | Plugin deste marketplace, alvo Claude Code local | Pesquisa: claude.ai e API não aguentam separação |
| D2 | **Um único ambiente Python travado** (`env/pyproject.toml` + `uv.lock`), Python 3.11–3.13 | Testado em 16/12: `audio-separator`, madmom (git), Basic Pitch (ONNX), music21 e PyGuitarPro convivem no 3.13 se o TensorFlow for removido por `override-dependencies` e o madmom ganhar `extra-build-dependencies` |
| D3 | Ambiente em `${CLAUDE_PLUGIN_DATA}/env`, modelos em `${CLAUDE_PLUGIN_DATA}/models` | Não sujar a pasta do plugin; sobrevive a atualizações |
| D4 | Separação: Demucs `htdemucs_6s` como padrão; BS-RoFormer só com GPU/MPS | Pesquisa: Demucs ≈1,3× a duração na CPU; RoFormer >9× |
| D5 | Acordes, tom e batidas: madmom; Essentia fora | madmom acertou 8/8; Essentia é AGPL e errou para a relativa |
| D6 | Notas: Basic Pitch via ONNX, sem TensorFlow | Único caminho que instala em Python ≥3.12 |
| D7 | Uma CLI só (`scripts/pt.py` com subcomandos) que devolve JSON | O SKILL.md fica curto e cada passo é testável |
| D8 | Saídas em `./practice-tracks/<nome-da-musica>/` com um `song.json` que acumula tudo | Retomar trabalho e reaproveitar stems |

## Decisões em aberto

| # | Pergunta | Quando decidir |
|---|---|---|
| A1 | Nome final do plugin (`practice-tracks` é provisório) | Antes do primeiro release (F3) |
| A2 | Sistema operacional do usuário para o teste real (macOS? Windows?) — o madmom compila na instalação e precisa de compilador C | Antes de fechar F0 |
| A3 | Formato exato da cifra brasileira (acordes sobre a sílaba, cabeçalho "Tom:", afinação, capo) | F2 |

---

## Fases

Cada fase termina com testes passando, este arquivo atualizado e um commit. As versões seguem o
`plugin.json`.

### F0 — Fundação

Objetivo: instalar e diagnosticar com um comando, e ter testes de regressão.

- [ ] Esqueleto do plugin: `.claude-plugin/plugin.json`, `README.md`, `LICENSE`,
      `THIRD_PARTY_NOTICES.md`, entrada em `.claude-plugin/marketplace.json` e no README da raiz
- [ ] Ambiente travado: `env/pyproject.toml` + `uv.lock` (D2)
- [ ] `pt.py doctor`: checa uv, Python, ffmpeg (com `rubberband`), importa cada biblioteca, mede
      CPU/GPU/MPS e diz o que falta, em linhas `ok` / `warn` / `FAIL`
- [ ] `pt.py setup-models`: baixa os pesos para `${CLAUDE_PLUGIN_DATA}/models`
- [ ] Gerador da música de teste (`tests/fixtures.py`, vindo de `prototype/synth.py`) com gabarito
- [ ] `pytest` rodando: doctor, gabarito da música de teste
- [ ] Skill `setup` (como a do pixel-art): roda o doctor e explica o resultado

Pronto quando: num ambiente limpo, `setup` instala tudo e `pytest` passa.

### F1 — Separação e áudios de treino

- [ ] `pt.py separate <audio> [--preset six|vocals]`: estimativa de tempo antes, cache por hash,
      grava stems e atualiza `song.json`
- [ ] `pt.py practice <song> --without guitar|--only guitar --speed 0.75 --semitones -2
      --loop 1:20-1:45 --count-in 2`: um comando monta o áudio de treino
- [ ] Testes: stems somados ≈ mistura; velocidade e transposição conferidas por análise do arquivo

Pronto quando: a música CC-BY gera "sem guitarra a 75%" num comando e os testes passam.

### F2 — Análise e cifra

- [ ] `pt.py analyze <song>`: BPM, batidas, tempos fortes, compasso, tom + relativa + confiança,
      acordes com início/fim, tudo no `song.json`
- [ ] Grafia dos acordes a partir do tom (A#→B♭ em Si♭ maior) — feita pela skill, com uma tabela de
      referência em `references/`
- [ ] Acordes alinhados aos compassos (quantização pelas batidas)
- [ ] `pt.py export chart`: cifra em texto (com e sem letra) e capotraste sugerido
- [ ] Testes: gabarito da música sintética (8/8 acordes, 100 BPM, Lá menor)

Pronto quando: a cifra da música sintética sai idêntica ao gabarito.

### F3 — Skill completa v0.1.0 (primeiro release)

- [ ] `SKILL.md` com o fluxo: entender o pedido → doctor se preciso → separar → analisar →
      entregar, com regras de confiança e de direitos autorais
- [ ] `references/`: grafia de acordes, formato de cifra, capotraste, rótulos de confiança
- [ ] Evals no formato do repositório (`evals/<caso>/case.yaml` + graders), como no
      prompt-engineering
- [ ] Teste no computador do usuário (A2)
- [ ] `plugin.json` 0.1.0, README com instalação e aviso de licenças

### F4 — Tablatura e exportações (v0.2.0)

- [ ] `instruments.json`: afinações (guitarra 6/7 cordas, drop D, baixo 4/5, violão, ukulele,
      cavaquinho, bandolim)
- [ ] Tab de desenhos de acordes a partir dos acordes detectados (dicionário de desenhos + escolha
      por região do braço)
- [ ] `pt.py transcribe <stem>`: notas (Basic Pitch) → quantização pelas batidas → corda/casa
      (programação dinâmica com custo de deslocamento) → tab rascunho
- [ ] Exportar MIDI, MusicXML e .gp5 (PyGuitarPro, já validado no protótipo)
- [ ] Página HTML com alphaTab (tab + partitura + player sincronizado ao áudio de treino)

### F5 — Mais instrumentos e estudo (v0.3.0)

- [ ] Tab/partitura para os outros instrumentos de `instruments.json`; teclado, sopros e voz em
      partitura
- [ ] Detecção de seções (intro, verso, refrão) e loops por seção
- [ ] Plano de estudo: trechos, velocidades progressivas, exercícios a partir dos acordes

### Depois (sem data)

- Trocar a etapa de tab por um modelo de pesquisa (TART ou similar) quando houver pacote
- Transcrição de bateria
- Preset RoFormer com GPU testado de verdade

---

## Riscos

| Risco | Probabilidade | Mitigação |
|---|---|---|
| madmom não compila no Windows/macOS do usuário (precisa de compilador C) | Média | Testar cedo (A2); plano B: acordes por croma + templates em librosa, pior mas sem compilação |
| Versões novas quebram o ambiente | Média | `uv.lock` versionado; doctor; testes |
| Tab errada frustra | Alta | Rótulo de rascunho; preferir desenhos de acordes; sempre exportar editável |
| CPU fraca deixa a separação lenta | Média | Estimativa antes; cache; preset leve |
| Licença não comercial do madmom | Certa | Aviso no README e em `THIRD_PARTY_NOTICES.md` |

---

## Diário

Uma linha por sessão: data, o que foi feito, onde parou.

- **14/12/2026** — Pesquisa de viabilidade com testes reais (`README.md`, `prototype/`, `samples/`).
- **16/12/2026** — Plano criado. Ambiente único validado: Python 3.13, `audio-separator` 0.49.1,
  madmom 0.17.dev0 (git), Basic Pitch 0.4.0 em ONNX sem TensorFlow, numpy 2.5; acordes 8/8 e tom
  Lá menor na música de teste.
