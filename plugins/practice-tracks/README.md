# practice-tracks

**In development (0.0.x): `/practice-tracks:setup` works; separation and practice tracks work from the
command line (`scripts/pt.py`) but the skill that drives them is not written yet.** Plan and status:
[`research/practice-tracks/PLAN.md`](../../research/practice-tracks/PLAN.md).

A Claude Code plugin that turns a song file on your computer into what you need to practise it:
the song without your instrument (or only your instrument), slowed down or transposed, a looped
section with a count-in; its tempo, key and chords; and a chord chart, tab and Guitar Pro / MusicXML
files. Guitar comes first; other instruments follow.

## Requirements

- [uv](https://docs.astral.sh/uv/) and [ffmpeg](https://ffmpeg.org/download.html) (an ffmpeg built with
  `librubberband` gives better slow-down and transpose).
- A C compiler the first time (to build `madmom`): `xcode-select --install` on macOS, Build Tools for
  Visual Studio on Windows, `build-essential` on Linux.
- Disk: the Python environment takes up to 6 GB on Linux (PyTorch with its GPU libraries; measured) and
  less on macOS and Windows (not measured yet); the default separation model 53 MB.
- No GPU needed. On a CPU, separating a song takes a bit less than the song's length (87 s for a
  2 min 13 s song on 4 cores); the second time it is instant, the stems are kept.

## Setup

```
/plugin marketplace add gabreusi/skills
/plugin install practice-tracks@gabreusi-skills
/practice-tracks:setup
```

## Your music and the law

The plugin works only on files you already have; it does not download music. Separating a song to
practise it yourself is the lowest-risk use. Sharing the separated tracks, or any commercial use, needs
the rights holder's permission.

## Licence

MIT (`LICENSE`) for the plugin's own code. The libraries and models it installs keep their own terms,
listed in `THIRD_PARTY_NOTICES.md`. Note in particular that **madmom's model files are CC BY-NC-SA 4.0:
no commercial use**.
