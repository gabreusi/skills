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
| **Fase** | F2 — Análise e cifra (F0 e F1 concluídas em 16/12) |
| **Versão publicada** | nenhuma (`plugin.json` em 0.0.1; fora do marketplace até a v0.1.0) |
| **Branch** | `claude/pensive-noether-6mxvly` (ainda não mesclado em `main`) |
| **Próximo passo** | `pt.py analyze`: BPM, batidas, tom e acordes no `song.json` (primeira caixa de F2) |
| **Bloqueios** | nenhum. Falta rodar `/practice-tracks:setup` no Linux do usuário e depois no Windows (D11) |
| **Onde está o código** | `plugins/practice-tracks/` — CLI em `skills/practice-tracks/scripts/pt.py`, testes em `skills/practice-tracks/tests/` |
| **Como testar** | `cd plugins/practice-tracks/skills/practice-tracks && uv run --frozen --project env pytest -q` (26 testes; os 2 lentos rodam o Demucs e o pipeline do doctor — `-m "not slow"` pula) |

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
| D9 | Entrada no `marketplace.json` e no README da raiz só no release v0.1.0 | Não oferecer para instalar um plugin que ainda só tem o setup |
| D10 | Música de teste gerada por código (`scripts/testsong.py`), usada pelos testes e pelo doctor | Gabarito conhecido, sem arquivo de áudio no repositório |
| D12 | Stems em FLAC dentro da pasta da música; áudio do usuário decodificado uma vez para `source.wav` | Qualquer formato que o ffmpeg lê entra; o cache é a própria pasta, achada pelo SHA-256 |
| D13 | Áudio de treino feito por um único grafo do ffmpeg (corte, volume por stem, mixagem, loop, rubberband, contagem) | Rápido (3,6 s para 80 s de áudio) e sem perda acumulada |
| D11 | **Linux é a plataforma principal; Windows é a segunda**; macOS só documentado | O usuário roda o Claude principalmente em Linux, com dual boot Windows (16/12). O Linux da nuvem já cobre a mesma família; no Windows o madmom pede o Build Tools do Visual Studio |

## Decisões em aberto

| # | Pergunta | Quando decidir |
|---|---|---|
| A1 | Nome final do plugin (`practice-tracks` é provisório) | Antes do primeiro release (F3) |
| A4 | No Linux o ambiente ocupa 6 GB porque o PyTorch do PyPI traz CUDA. Usar o índice CPU do PyTorch (`download.pytorch.org`) para quem não tem NVIDIA? Esse host é bloqueado no ambiente de nuvem usado até aqui, então não deu para travar | F3 |
| A3 | Formato exato da cifra brasileira (acordes sobre a sílaba, cabeçalho "Tom:", afinação, capo) | F2 |

---

## Fases

Cada fase termina com testes passando, este arquivo atualizado e um commit. As versões seguem o
`plugin.json`.

### F0 — Fundação

Objetivo: instalar e diagnosticar com um comando, e ter testes de regressão.

- [x] Esqueleto do plugin: `.claude-plugin/plugin.json`, `README.md`, `LICENSE`,
      `THIRD_PARTY_NOTICES.md` (entrada no marketplace adiada para F3, D9). `claude plugin validate` passa
- [x] Ambiente travado: `env/pyproject.toml` + `uv.lock` (D2), 117 pacotes, madmom fixado num commit
- [x] `pt.py doctor`: Python, cada biblioteca, ffmpeg (com `rubberband`), CPU/GPU/MPS, pasta de
      dados, modelos, e a música de teste passando por acordes e notas; linhas `ok` / `warn` / `FAIL`
- [x] `pt.py setup-models [--preset six|vocals|all] [--list]`: baixa os pesos para a pasta de dados
- [x] Gerador da música de teste (`scripts/testsong.py`, D10) com gabarito em `truth.json`
- [x] `pytest`: 8 testes (gabarito, stems somam a mistura, doctor, CLI)
- [x] Skill `setup` (como a do pixel-art): avisa o tamanho, roda o doctor, explica e baixa o modelo

Pronto quando: num ambiente limpo, `setup` instala tudo e `pytest` passa. **Feito no Linux da nuvem;
falta o Linux e o Windows do usuário (D11).**

### F1 — Separação e áudios de treino

- [x] `pt.py separate <audio> [--preset six|vocals] [--estimate] [--force]`: estimativa de tempo
      antes, cache por SHA-256, stems em FLAC, `song.json` atualizado (`scripts/song.py`, `separate.py`)
- [x] `pt.py practice <song> --without|--only STEM --gain STEM=dB --speed --semitones --start --end
      --loop --count-in --bpm --format`: um comando monta o áudio de treino (`scripts/practice.py`)
- [x] Fallback sem rubberband (atempo/asetrate), testado
- [x] Testes: stems somados ≈ mistura; sem/só/mais baixo um stem; velocidade, trecho, loop e contagem
      pela duração; transposição de uma oitava pela frequência (com e sem rubberband); erros explicados
- [ ] Metrônomo durante a música inteira (não só a contagem): precisa da grade de batidas → F2

Pronto quando: a música CC-BY gera "sem guitarra a 75%" num comando e os testes passam. **Feito:**
separação em 87 s (0,65× a duração, 4 núcleos), cache em 0,1 s, "sem guitarra, 75%, 0:20–0:50, 2×,
1 compasso de contagem" em 3,6 s.

### F2 — Análise e cifra

- [ ] `pt.py analyze <song>`: BPM, batidas, tempos fortes, compasso, tom + relativa + confiança,
      acordes com início/fim, tudo no `song.json` (a contagem do `practice` passa a usar esse BPM)
- [ ] `practice --click`: metrônomo na música inteira, a partir das batidas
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
- [ ] Teste no Linux do usuário; depois no Windows (D11)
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
| madmom não compila no Windows (precisa do Build Tools do Visual Studio, vários GB) | Média | Testar no Windows do usuário em F3; plano B: madmom opcional no Windows, com acordes por croma + templates em librosa, pior mas sem compilação |
| Versões novas quebram o ambiente | Média | `uv.lock` versionado; doctor; testes |
| Tab errada frustra | Alta | Rótulo de rascunho; preferir desenhos de acordes; sempre exportar editável |
| CPU fraca deixa a separação lenta | Média | Estimativa antes; cache; preset leve |
| Licença não comercial do madmom | Certa | Aviso no README e em `THIRD_PARTY_NOTICES.md` |

---

## Diário

Uma linha por sessão: data, o que foi feito, onde parou.

- **14/12/2026** — Pesquisa de viabilidade com testes reais (`README.md`, `prototype/`, `samples/`).
- **16/12/2026** — Plano criado. Ambiente único validado (Python 3.13, `audio-separator` 0.49.1, madmom
  0.17.dev0 do git, Basic Pitch 0.4.0 em ONNX sem TensorFlow, numpy 2.5). F0 concluída: esqueleto do
  plugin, ambiente travado, doctor, setup-models, música de teste, 8 testes passando, skill `setup`.
  Medido: ambiente de 6 GB no Linux (A4), modelo padrão 53 MB, doctor completo em ~13 s. Próximo: F1.
- **16/12/2026** (cont.) — Usuário: Linux principal, Windows em dual boot (D11). F1 concluída: `separate`
  (cache por hash, estimativa corrigida para 10 s + 0,7× a duração em 4 núcleos), `practice` (um grafo
  do ffmpeg), 26 testes. Próximo: F2.
