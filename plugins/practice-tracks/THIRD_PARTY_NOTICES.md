# Third-party notices

The MIT License in `LICENSE` covers only this plugin's own code. The plugin bundles no third-party code
or model files: `/practice-tracks:setup` installs the packages below from PyPI and GitHub into the
plugin's data folder, and downloads the separation models on first use. Each keeps its own terms.

## Packages (pinned in `skills/practice-tracks/env/uv.lock`)

| Package | Used for | License |
|---|---|---|
| [audio-separator](https://github.com/nomadkaraoke/python-audio-separator) | running the separation models | MIT |
| [madmom](https://github.com/CPJKU/madmom) | beats, key, chords | code BSD-2-Clause; **model files CC BY-NC-SA 4.0 (non-commercial)** |
| [Basic Pitch](https://github.com/spotify/basic-pitch) | audio to notes (its bundled ONNX model) | Apache-2.0 |
| [librosa](https://github.com/librosa/librosa) | audio loading and features | ISC |
| [music21](https://github.com/cuthbertLab/music21) | MusicXML | BSD-3-Clause |
| [PyGuitarPro](https://github.com/Perlence/PyGuitarPro) | Guitar Pro files | LGPL-3.0 |
| [PyTorch](https://pytorch.org) | running the separation models | BSD-3-Clause |

## Models downloaded at run time

| Preset | Model | License |
|---|---|---|
| `six` (default) | Demucs v4 `htdemucs_6s`, Alexandre Défossez / Meta AI | MIT |
| `vocals` | BS-RoFormer `model_bs_roformer_ep_317_sdr_12.9755`, trained by viperx, distributed by audio-separator | not stated by its author; treat as personal use only |

## Tools the user installs

ffmpeg (LGPL-2.1 or GPL, depending on the build) and uv (MIT or Apache-2.0).
