# Protótipo do teste de viabilidade

Scripts descartáveis usados na pesquisa (`../README.md`). Não são a skill: servem para repetir os
testes e como ponto de partida.

## Ambientes (como foram montados no teste)

Dois ambientes, porque as dependências brigam (ver "Problemas de engenharia" no relatório):

```bash
# A: Python 3.13 — separação, Essentia, music21, PyGuitarPro
python3 -m venv venv && . venv/bin/activate
pip install "audio-separator[cpu]" audioread librosa essentia music21 pyguitarpro soundfile
deactivate

# B: Python 3.11 — madmom (do GitHub) e Basic Pitch (ONNX, numpy<2), em ambientes próprios
uv venv -p 3.11 venv311
VIRTUAL_ENV=$PWD/venv311 uv pip install cython numpy "setuptools<81"
VIRTUAL_ENV=$PWD/venv311 uv pip install --no-build-isolation "madmom @ git+https://github.com/CPJKU/madmom"
uv venv -p 3.11 venv_bp
VIRTUAL_ENV=$PWD/venv_bp uv pip install "basic-pitch[onnx]" "numpy<2" "setuptools<81"
```

Também precisa de `ffmpeg` com o filtro `rubberband`.

## Scripts

| Script | Ambiente | O que faz |
|---|---|---|
| `synth.py <pasta>` | A | Gera a música de teste (Am–F–C–G, 100 BPM) e os stems verdadeiros |
| `analyze.py <audio>` | A (Essentia) ou B (madmom) | Tom, BPM, acordes; usa o que estiver instalado |
| `transcribe.py <audio> <saida>` | venv_bp | Basic Pitch → notas → tab ASCII ingênua + MIDI |
| `export.py <saida>` | A | Cifra .txt, MusicXML e .gp5 de exemplo |

Separação: `audio-separator musica.wav -m htdemucs_6s.yaml` (6 stems) ou
`-m model_bs_roformer_ep_317_sdr_12.9755.ckpt` (voz × instrumental).

Áudios de treino com ffmpeg:

```bash
ffmpeg -i voz.flac -i baixo.flac -i bateria.flac -i outros.flac -filter_complex "amix=inputs=4:normalize=0" sem_guitarra.wav
ffmpeg -i sem_guitarra.wav -af "rubberband=tempo=0.75" sem_guitarra_75.wav
ffmpeg -i sem_guitarra.wav -af "rubberband=pitch=1.0594630943592953" sem_guitarra_+1st.wav
```
