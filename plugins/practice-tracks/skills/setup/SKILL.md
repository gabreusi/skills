---
name: setup
description: First-time setup and health check of the practice-tracks plugin - builds its Python environment, checks ffmpeg and the hardware, runs a test song through chord detection and note transcription, and downloads the separation model. Run it once after installing, or with `check` when something stops working.
disable-model-invocation: true
argument-hint: "[check]"
---

# practice-tracks setup

Talk to the user in their language. Keep the report short: what works, what does not and what fixes it.

`PT` below is this one command (copy it exactly; it builds the environment on first use):

```
PRACTICE_TRACKS_HOME="${CLAUDE_PLUGIN_DATA}" UV_PROJECT_ENVIRONMENT="${CLAUDE_PLUGIN_DATA}/env" uv run -q --frozen --no-dev --project "${CLAUDE_PLUGIN_ROOT}/skills/practice-tracks/env" python "${CLAUDE_PLUGIN_ROOT}/skills/practice-tracks/scripts/pt.py"
```

## With the argument `check`
No questions, no downloads. Run `PT doctor`. Give the user its `FAIL` and `warn` lines as they are and its
last line. Stop.

## Otherwise
1. **Tell the user before the first run**: it installs a Python environment of up to 6 GB on Linux
   (PyTorch with its GPU libraries) and less on macOS and Windows, once, into the plugin's data folder.
   It takes a few minutes. Then run `PT doctor` with a Bash timeout of 20 minutes.
   - `uv: command not found`: the plugin runs with [uv](https://docs.astral.sh/uv/). Give the user the
     install line from that page for their system, to run in their own terminal, and stop.
   - The environment fails to build while compiling `madmom`: it needs a C compiler. macOS:
     `xcode-select --install`. Windows: "Build Tools for Visual Studio" with the C++ workload. Linux: the
     `build-essential` package (or the distribution's equivalent). Ask the user to install it and run setup
     again. Do not try other ways to install.
   - A `FAIL` line: say what failed, in the doctor's words, and what fixes it. Stop there.
   - `warn` lines: one sentence each. `accelerator: CPU only` is normal; it means separating a song takes
     a bit less than the song's length, once per song.
2. **Separation model**: if the doctor says model `six` is not downloaded, say it weighs 53 MB and run
   `PT setup-models --preset six`. Offer `--preset vocals` (610 MB, the best vocals/instrumental split)
   only when the doctor's `accelerator` line is `ok` (CUDA or Apple MPS).
3. **Report** in a few lines: ready or not, the hardware line, which models are present, where the data
   folder is (the doctor's `data folder` line), and that finished files go to `./practice-tracks/` in the
   folder the session started in.
