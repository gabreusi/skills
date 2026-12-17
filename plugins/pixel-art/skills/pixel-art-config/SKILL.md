---
name: pixel-art-config
description: See and change the pixel-art plugin's settings, for the user or for one project - where work folders and finished pieces go, the exported formats (png, jpg, webp, gif, aseprite, numbered frames) and scales, the default pipeline and PixelLab call cap, drawing defaults (size, palette, colours, display scale) and research.
disable-model-invocation: true
argument-hint: "[show | <key> [<value>] | reset [<key>] | export <piece> [formats]] [project]"
---

# pixel-art config

Settings live in `config.yaml`, in two scopes: the user's (every project, kept across plugin updates)
and a project's (`.pixel-art/config.yaml` at the project root, committed so a team shares it). The
project's value wins over the user's, and the user's over the default. Nothing here is a credential:
never ask for, read or store a PixelLab token (`pixel-art-setup` explains how the user adds it).

Commands (`S` = the pixel-art skill's scripts: `${CLAUDE_PLUGIN_ROOT}/skills/pixel-art/scripts` in
Claude Code; in any other agent `<this folder's real path>/../pixel-art/scripts`):
- `MODE` = `PIXEL_ART_HOME=${CLAUDE_PLUGIN_DATA} uv run --with pyyaml python S/mode.py`
- `EXPORT` = `PIXEL_ART_HOME=${CLAUDE_PLUGIN_DATA} uv run --with numpy --with pillow --with pyyaml python S/export.py`
- `FOLDERS` = `PIXEL_ART_HOME=${CLAUDE_PLUGIN_DATA} uv run --with pyyaml python S/work.py`

`${CLAUDE_PLUGIN_DATA}` is filled in by Claude Code only; elsewhere it expands to nothing and the
scripts find the data folder themselves. Questions are asked with the host's question tool (Claude
Code: AskUserQuestion); with none, in one message, questions numbered and options lettered.
Run them from the folder the session started in: relative folders are resolved from there.
`MODE keys` prints every key with the value in force, the scope it comes from and what it means: it is
the reference. Read it before answering; do not describe a key from memory.

**Scope of a change**: the project when the arguments end with `project` or the user says "for this
project" or "for the team"; the user when they say "for me" or "everywhere"; otherwise ask once
("Me, every project" / "This project only"). When the other scope also sets the key, `MODE set` says
which value wins: pass that on.

## By argument
- none: go to "With no argument".
- `show`: `MODE where` and `MODE keys`, as a short table for the user (key, value, from). Say in one
  line where the next piece's work folder and finished files will go. Change nothing.
- `<key>`: its value, where it comes from, what it means and the values it takes (`MODE keys`).
- `<key> <value>`: `MODE set --scope <scope> <key> <value>`. A list takes commas (`png,gif,aseprite`);
  a path is used as typed. Then `MODE get <key>`.
- `reset <key>`: `MODE unset --scope <scope> <key>`: the scope below, or the default, is in force again.
- `reset` alone: list what that scope sets (`MODE keys`: every value not from `default`), ask once to
  confirm, then `MODE unset` each key. Never delete the config file or anything else in the scope
  folder: it also holds the user's rules, palettes and researched sheets.
- `export <piece> [formats]`: export a piece made before, again or in another format, without changing
  any setting: `FOLDERS find <piece>` gives its work folder (several: ask which), then
  `EXPORT <work folder> [--formats aseprite] [--scales 1,8] [--to <folder>] [--name <file name>]`.
  Give the user the lines it prints.
- Anything else is a request in words ("put my finished art on the Desktop", "I want Aseprite files
  too", "stop making that work folder in my repo"): find the key in `MODE keys`, say what you will set,
  set it.

A value `MODE set` refuses comes back with the reason: give the user that line and what would be
accepted. Do not edit `config.yaml` by hand to get around it.

## With no argument
1. `MODE where` and `MODE keys`. Show a short table of the values in force and where each comes from.
2. Ask what to change (one question): "Where files go" · "Formats and scales" ·
   "Pipeline and PixelLab" · "Drawing defaults and research".
3. Ask that group's questions in one call (or one message), the option in force marked "(current)":
   - **Where files go.** Finished pieces (`output.export_dir`): "pixel-art/ here" · "The folder I am
     in" (`.`) · "One folder for everything" (`<pictures>/pixel-art`; `<pictures>` from
     `xdg-user-dir PICTURES` when that command exists, else `~/Pictures`) · "Leave it in the work folder"
     (`none`). Work files (`output.work_dir`): "pixel-art-work/ here" · "Hidden: .pixel-art-work/" ·
     "Out of the project" (`user`: the data folder; the agent may ask before writing files there).
     "Other" is a path.
   - **Formats and scales.** Formats (`output.formats`, multi-select): PNG · GIF (animations) ·
     Aseprite · more (then a second question: JPG · WebP · numbered frames). Scales (`output.scales`):
     "The asset and a zoomed copy" (`1,preview`) · "Only the asset" (`1`) · "The asset and 4x" (`1,4`) ·
     "The asset and 8x" (`1,8`). With JPG chosen, also the colour behind transparent pixels
     (`output.background`): white `#ffffff` · black `#000000` · mid grey `#808080`.
   - **Pipeline and PixelLab.** `mode`: by hand · PixelLab · ask each time. The call cap
     (`pixellab.max_calls_per_request`): 20 · 10 · 40 · 0 (never call).
   - **Drawing defaults and research.** One question per key the user wants to change, with options
     from the key's meaning in `MODE keys` (`defaults.size`, `defaults.palette`, `defaults.max_colors`,
     `defaults.display_scale`, `library.study_scope`, `research.allowed`, `research.max_pages`,
     `research.store`). Bundled palette names: the files in `S/../palettes/`.
4. The scope (above), then `MODE set` for each answer that differs from the value in force.
5. Show the result: the changed keys with `MODE get`, and for a folder change `MODE where`.

## What the user should know after a change
- **Folders.** A relative path saved for the user starts at whatever folder they work in; saved for a
  project, at the project root. `~` is the home folder. Nothing is moved: work folders and exported
  files made before stay where they are and keep working, and the new place is used from the next
  piece on. `FOLDERS list` shows the work folders of the place now in force.
- **Formats**, for a still and for an animation:

  | format | a still | an animation |
  |---|---|---|
  | `png` | `<name>.png`, and `<name>-<k>x.png` per other scale | `<name>-sheet.png` (one row of frames, 1x) and `<name>-sheet.json` (frame boxes and times) |
  | `gif` | nothing | `<name>.gif` at the largest scale, transparent |
  | `aseprite` | `<name>.aseprite`: layers, palette | the same, with every frame, its time and a tag |
  | `jpg` | `<name>.jpg` per scale, on the background colour | nothing |
  | `webp` | `<name>.webp` per scale, lossless | `<name>.webp`, animated, lossless, at the largest scale |
  | `frames` | nothing | `<name>-frames/<name>-00.png` ..., 1x |

  JPG loses exact colours and transparency: say so when the user picks it, and suggest a scale of 4 or
  more. The layers of an Aseprite file are the pixels each layer shows in the finished piece (what one
  layer hides of another is not in the file); an imported image is one layer.
- **Scales** are whole numbers, enlarged with hard pixel edges. `preview` is the smallest one whose
  long side reaches 512 px: 32x for a 16 px icon, 8x for 64 px, none for a large scene.
- **A piece already made** takes the new formats or folder only when it is exported again:
  `export <piece>` above, or the next time it is shipped.
- A request can still say otherwise once ("save this one in assets/ui", "as JPG this time"): the
  setting is the default, not a lock.
