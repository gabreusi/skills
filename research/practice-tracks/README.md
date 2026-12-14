# Viabilidade: skill de faixas de treino, cifras e tablaturas

Pesquisa de 14/12/2026. Pergunta: dá para fazer uma skill pública, com foco em guitarra mas útil para
qualquer instrumento, que separe instrumentos e voz para gerar áudios de treino, ache tom, acordes e
notas, e escreva cifras, partituras e tablaturas?

**Resposta curta: sim. Separar faixas, montar áudios de treino, achar tom, BPM e acordes e exportar
arquivos já funciona bem hoje. A tablatura nota a nota a partir de uma gravação completa ainda sai
como rascunho, não como tab pronta.** O que falta é empacotamento e honestidade sobre o que cada
parte acerta, não ciência nova.

Tudo abaixo foi testado neste container (Linux, 4 CPUs, sem GPU), não só lido. Os scripts do teste
estão em [`prototype/`](prototype/) e as amostras de áudio em [`samples/`](samples/).

## O que foi testado e o resultado

Dois áudios de teste:

1. **Música sintética** com resposta conhecida: Am–F–C–G duas vezes, 100 BPM, violão (Karplus-Strong),
   baixo, "voz" senoidal e bateria (`prototype/synth.py`).
2. **Música real:** *Let's Go Fishin'*, de Karissa Hobbs (CC BY 3.0, do acervo de exemplos do librosa),
   2 min 13 s, voz e violão com banda.

| Função | Ferramenta testada | Resultado | Confiança |
|---|---|---|---|
| Separar em 6 faixas (voz, bateria, baixo, **guitarra**, piano, resto) | `audio-separator` + Demucs `htdemucs_6s` | Música real de 2 min 13 s separada em ~3 min só na CPU. Os modelos baixaram sozinhos do GitHub. | Alta para voz/bateria/baixo; média para guitarra |
| Separar voz × instrumental | `audio-separator` + BS-RoFormer (Viperx 1297) | Interrompi após **20 min sem terminar** a música de 2 min 13 s (4 CPUs, ~3 GB de RAM) | Alta em qualidade (é o estado da arte), mas **inviável sem GPU** |
| Áudio de treino sem a guitarra | ffmpeg `amix` dos outros stems | Funciona (`samples/4-backing-without-guitar.mp3`) | Alta |
| Mudar velocidade sem mudar o tom / transpor | ffmpeg `rubberband` | 75% de velocidade e +1 semitom funcionaram (`samples/5-...75pct-speed.mp3`) | Alta |
| BPM | madmom (RNN + DBN), Essentia | Sintética: 100,0 (certo). Real: 88,2 e 88,4 (as duas concordam) | Alta |
| Tom | madmom CNN; Essentia (4 perfis) | Sintética: madmom **Lá menor** (certo); Essentia **Dó maior** (relativa). Real: todos **Si♭ maior** | Alta, com a ambiguidade relativa maior/menor |
| Acordes | madmom CNN+CRF e Deep Chroma | Sintética: **8 de 8 acordes certos**, com os tempos certos. Real: Si♭–Mi♭–Fá (I–IV–V), coerente | Alta para maior/menor; não detecta 7ª, sus, dim, baixo invertido |
| Notas (áudio → MIDI) | Spotify Basic Pitch (ONNX) | 133 notas no violão limpo, ~19 s | Média |
| Notas → tablatura | atribuição corda/casa própria (`prototype/transcribe.py`) | Violão limpo: os desenhos saem reconhecíveis (Am x02210, C x32010, G 320003). Guitarra separada da música real: notas no tom certo, mas não é a parte que foi tocada | **Baixa a média: rascunho** |
| Exportar | music21 (MusicXML), PyGuitarPro (.gp5), MIDI, texto de cifra | Os três formatos foram gravados; o .gp5 abre de novo no PyGuitarPro | Alta |
| Mostrar tab no navegador | alphaTab (npm `@coderline/alphatab` 1.9.0, MPL-2.0) | O .gp5 exportado abriu numa página HTML com partitura + tab, sem erros (`samples/alphatab-render.png`) | Alta |

Nota sobre o BS-RoFormer: na CPU ele é pelo menos 9× mais lento que a duração da música, contra
~1,3× do Demucs. Na skill ele deve ser um preset opcional para quem tem GPU (CUDA) ou Apple
Silicon, com o Demucs como padrão.

### O que os números dizem

- **Acordes e tom são o ponto forte.** O madmom acertou tudo na música com resposta conhecida e deu
  resultado coerente na real. Duas limitações conhecidas: o vocabulário é só maior/menor (25 classes)
  e a grafia sai com sustenidos (`A#:maj` em vez de `B♭`). As duas o Claude resolve bem depois: ele
  conhece o tom, escreve a cifra com a grafia certa e pode checar baixo e croma para sugerir
  `F7`, `Bb/D` etc.
- **Tom maior × relativa menor** é a dúvida clássica (Am–F–C–G é "Lá menor" ou "Dó maior"?). Uma
  ferramenta disse um, outra disse outro. A skill deve mostrar os dois e decidir pela progressão,
  que é justamente onde um modelo de linguagem ajuda.
- **Guitarra isolada é o elo fraco da separação.** O `htdemucs_6s` é o único modelo com faixa de
  guitarra na lista do `audio-separator` (173 modelos), e a literatura mostra guitarra bem abaixo de
  voz, baixo e bateria. Para treinar *com a música sem a guitarra* serve bem; para *ouvir só a
  guitarra* depende da mixagem.
- **Tablatura nota a nota é o problema aberto.** O Basic Pitch acha as notas, mas transformar notas
  em tab exige escolher corda e casa, quantizar ritmo e reconhecer técnicas (bend, slide, hammer-on).
  Os trabalhos de 2025–2026 que fazem isso (TART, Fretwork, modelos de difusão) são pesquisa e não
  vi pacote instalável. Resultado prático hoje: **tab de acordes (desenhos) é confiável; tab de
  solos e riffs é rascunho**, melhor em linha monofônica (solo, riff) do que em base dedilhada.

## Problemas de engenharia encontrados

Nenhum é bloqueante, mas todos apareceram no teste e a skill precisa tratar:

1. **Dependências brigam entre si.**
   - `basic-pitch` não instala no Python 3.13 (fixa um numpy antigo). Com TensorFlow quebra com numpy 2.
     Funcionou em Python 3.11 com `basic-pitch[onnx]` e `numpy<2`.
   - `madmom` do PyPI (0.16.1) não roda no Python ≥ 3.10. A versão do GitHub (0.17.dev) funciona.
   - `resampy` (usado pelo basic-pitch) e `madmom` pedem `setuptools<81` por causa do `pkg_resources`.
   - `audio-separator` 0.49 precisou de `audioread` instalado à mão (o librosa 1.0 deixou de trazer).
   - **Solução:** um script de instalação com `uv` que cria ambientes separados (um para separação,
     Essentia e music21; outro em Python 3.11 para madmom e Basic Pitch) e um "doctor" que testa tudo.
2. **Pesos dos modelos** baixam do GitHub (Releases do `audio-separator`) na primeira execução: algumas
   centenas de MB. O Demucs original baixa de `dl.fbaipublicfiles.com`; usar via `audio-separator`
   evita isso.
3. **Tempo de CPU.** Demucs 6 stems ≈ 1,3× a duração da música em 4 núcleos. O BS-RoFormer passou de
   20 min para 2 min 13 s de música. Com GPU ou Apple Silicon (MPS) cai muito. A skill deve avisar antes de rodar e
   guardar cache dos stems.
4. **O repositório original do Demucs foi arquivado** pela Meta (jan/2025). O fork do autor
   (`adefossez/demucs`) é o "oficial", mas sem desenvolvimento ativo. O `audio-separator` (MIT,
   ativo) embute o Demucs e os RoFormers, então é a dependência certa.

## Onde a skill pode rodar

| Superfície | Funciona? | Por quê |
|---|---|---|
| **Claude Code no computador do usuário** | **Sim: o alvo certo** | Rede livre, arquivos locais, CPU/GPU do usuário, cache entre sessões |
| Claude Code na nuvem (como esta sessão) | Sim, com CPU | Foi onde testei. Rede restrita, mas PyPI e GitHub bastam |
| claude.ai (execução de código) | Só partes leves | Sandbox com pouca CPU, rede restrita e limite de upload; separação de 3 min por música fica inviável |
| API (Agent Skills) | Não | Sem rede e sem instalar pacotes em tempo de execução |

Então o formato natural é um **plugin deste marketplace**, como os outros quatro, voltado para o
Claude Code.

## Licenças (importa porque a skill é pública)

| Componente | Licença | Consequência |
|---|---|---|
| audio-separator | MIT | Livre |
| Demucs (código e pesos) | MIT | Livre |
| Pesos comunitários de RoFormer | variam, muitos sem licença clara | Documentar a origem de cada modelo sugerido |
| **madmom: pesos dos modelos** | **CC BY-NC-SA 4.0** | Ok para uso pessoal; **proíbe uso comercial**. Avisar no README |
| **Essentia** | **AGPL-3.0** | A skill só chama a biblioteca instalada pelo usuário, sem embutir. Mesmo assim, preferir madmom/librosa e deixar Essentia opcional |
| Basic Pitch | Apache-2.0 | Livre |
| librosa / music21 | ISC / BSD-3 | Livres |
| PyGuitarPro | LGPL-3.0 | Ok como dependência |
| alphaTab | MPL-2.0 | Ok para página HTML de visualização |

**Direitos autorais das músicas:** separar faixas de uma música para estudo pessoal é o uso de
menor risco; redistribuir os stems ou usar comercialmente precisa de permissão. Baixar do YouTube
fere os termos do serviço. Recomendo que a skill **aceite só arquivos locais** e não traga
downloader embutido, com um aviso curto de uso pessoal no README.

## O que já existe (concorrência)

- **Apps comerciais:** Moises (separação + acordes), Klangio Guitar2Tabs (tab paga), Chordify,
  Songsterr. Bons, mas fechados e pagos, sem explicação de teoria.
- **Skills de Claude parecidas:** `audio-to-midi` (maystudios, pequena), plugin do PyTheory
  (Kenneth Reitz, MIT, transcrição e exportação para tab/MusicXML), skills soltas de Demucs.
  Nenhuma que eu tenha achado junta separação → treino → análise → cifra/tab com foco em guitarra.

**Diferencial possível:** o que o Claude acrescenta por cima das ferramentas. Escolher grafia e
inversões a partir do tom, sugerir capotraste (Si♭ maior → capo 1 com desenhos de Lá, ou capo 3 com
desenhos de Sol), explicar a função harmônica dos acordes, marcar seções (intro, verso, refrão),
montar um plano de estudo com loops por trecho e velocidades progressivas, e escrever **cifra no
formato brasileiro** (acordes acima da letra, quando o usuário fornece a letra).

## Arquitetura proposta

Plugin `practice-tracks` (nome provisório), uma skill principal com scripts:

```
plugins/practice-tracks/
  skills/practice-tracks/
    SKILL.md            fluxo, quando usar cada script, como apresentar a confiança de cada resultado
    instruments.json    afinações: guitarra 6/7 cordas, drop D, baixo 4/5, violão, ukulele, cavaquinho, bandolim
    scripts/
      setup.py          cria os ambientes com uv, checa ffmpeg, baixa modelos, "doctor"
      separate.py       stems: 6 stems com Demucs (padrão); voz×instrumental com RoFormer se houver GPU; cache por hash
      analyze.py        BPM, batidas, compassos, tom (+ relativa), acordes, seções → JSON
      practice.py       tirar/abaixar um instrumento, velocidade, transposição, loop de trecho, click com contagem
      transcribe.py     notas (Basic Pitch) → corda/casa conforme instruments.json → tab
      export.py         cifra .txt, MIDI, MusicXML, .gp5, página HTML com alphaTab (tab + player)
```

"Qualquer instrumento" funciona assim: instrumentos de corda com trastes usam a mesma atribuição
corda/casa trocando a afinação. Teclado, sopros e voz saem em partitura (MusicXML) em vez de tab.
Bateria precisa de outro tipo de transcrição e ficaria para depois.

### Roteiro sugerido

1. **v0.1 (mais valor, menos risco):** separação, áudios de treino (sem guitarra, mais lento,
   transposto, loop), BPM, tom e cifra com acordes. Tudo aqui teve resultado alto no teste.
2. **v0.2:** tab de desenhos de acordes; tab rascunho de solos e riffs monofônicos; exportar .gp5,
   MusicXML e a página alphaTab para o usuário corrigir e ouvir.
3. **v0.3:** outros instrumentos via `instruments.json`, seções da música, plano de estudo.
4. **Depois:** trocar a etapa de tab por um modelo de pesquisa (TART ou similar) se sair um pacote
   instalável; transcrição de bateria.

## Riscos

| Risco | Mitigação |
|---|---|
| Tab errada frustra quem confia nela | Rotular como rascunho, sempre exportar .gp5/MusicXML editável, preferir tab de desenhos de acordes |
| Instalação quebrar com novas versões | Fixar versões, ambientes isolados com uv, comando "doctor", testes com a música sintética de resposta conhecida |
| Lento em CPU fraca | Avisar a estimativa antes, cache dos stems, preset leve (só voz×instrumental) |
| Uso comercial com madmom | Aviso no README; deixar trocar o motor de acordes |

## Fontes

- Separação: [comparativo HTDemucs × BS-RoFormer (DEV, 2026)](https://dev.to/codesugar_lin_037a57b06a4/htdemucs-vs-bs-roformer-vs-spleeter-a-2026-audio-source-separation-benchmark-2ll8),
  [difusão para separação, números de guitarra (arXiv 2412.06965)](https://arxiv.org/pdf/2412.06965),
  [Demucs arquivado](https://github.com/facebookresearch/demucs), [fork do autor](https://github.com/adefossez/demucs),
  [audio-separator no PyPI](https://pypi.org/project/audio-separator/0.24.0)
- Tablatura: [TART (arXiv 2510.02597)](https://arxiv.org/html/2510.02597v1),
  [Fretwork, UC Berkeley 2026](https://www.ischool.berkeley.edu/programs/mids/capstone/2026b-summer/fretwork-open-source-music-intelligence-platform-guitarists),
  [SynthTab](https://arxiv.org/pdf/2309.09085), [tab com difusão (arXiv 2608.30854)](https://arxiv.org/pdf/2608.30854)
- Acordes e tom: [lv-chordia](https://pypi.org/project/lv-chordia/), [autochord](https://pypi.org/project/autochord),
  [Essentia KeyExtractor](https://essentia.upf.edu/reference/std_KeyExtractor.html),
  [mir_eval (métrica MIREX de tom)](https://mir-eval.readthedocs.io/latest/api/key.html),
  [S-KEY (arXiv 2501.12907)](https://web3.arxiv.org/pdf/2501.12907)
- Notas: [Basic Pitch](https://github.com/spotify/basic-pitch)
- Onde skills rodam: [Agent Skills, documentação oficial](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview),
  [Skills em 3 superfícies (ecorpit, 2026)](https://ecorpit.com/claude-agent-skills-ga-cross-surface-portability-sandbox-limits-2026/)
- Concorrência: [MusicRadar sobre Klangio](https://www.musicradar.com/music-tech/klang-io-promises-to-turn-audio-into-notated-transcriptions-lead-sheets-and-guitar-tabs-but-does-it-actually-work-klang-io-transcription-studio-review),
  [Moises chord finder](https://moises.ai/features/chord-finder),
  [skill audio-to-midi](https://skills.sh/maystudios/claude-skills/audio-to-midi),
  [plugin PyTheory](https://git.kennethreitz.org/kennethreitz/pytheory/src/branch/master/docs/guide/claude.rst)
- Direitos autorais: [Northwestern JTIP sobre extração de stems](https://jtip.law.northwestern.edu/2022/05/03/ai-stem-extraction-a-creative-tool-or-facilitator-of-mass-infringement/),
  [stream ripping (Wikipedia)](https://Www.wikipedia.org/wiki/Stream_ripping)

Música de teste: *Let's Go Fishin'*, Karissa Hobbs, CC BY 3.0
(<https://creativecommons.org/licenses/by/3.0/>). As amostras em `samples/` são trechos dela,
processados.
