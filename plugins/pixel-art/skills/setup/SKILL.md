---
name: setup
description: Optional first-time setup of the pixel-art plugin - checks that this machine can draw, shows where files go, lets the user choose where finished pieces and work files go and in which formats (png, gif, aseprite, jpg, webp), saves a default pipeline, and connects and checks PixelLab for those who want that option.
disable-model-invocation: true
argument-hint: "[check]"
---

# pixel-art setup

Optional: with no setup the pixel-art skill draws by hand, keeps its work files in `./pixel-art-work/`
and copies the finished piece to `./pixel-art/`. Setup checks the machine, shows those places, saves
other choices and checks PixelLab access. One setting at a time, later: `/pixel-art:config`.

Never ask for, read, store or print a PixelLab token, and never open `~/.claude.json` or `.mcp.json`
(they hold it): the user adds the token in their own terminal.

Commands (`S` = `${CLAUDE_PLUGIN_ROOT}/skills/pixel-art/scripts`):
- `MODE` = `PIXEL_ART_HOME=${CLAUDE_PLUGIN_DATA} uv run --with pyyaml python S/mode.py`
- `DOCTOR` = `PIXEL_ART_HOME=${CLAUDE_PLUGIN_DATA} uv run --with numpy --with pillow --with pyyaml python S/doctor.py`

Run both from the folder the session started in: relative folders are resolved from there. PixelLab
tools are present when your tool list has tools named `mcp__pixellab__*`.

## With the argument `check`
No questions. Run `DOCTOR --tools <yes|no>` and `MODE resolve --tools <yes|no>`. If PixelLab tools are
present, call the PixelLab balance tool (`mcp__pixellab__get_balance`, or the tool whose name says
balance) and report the balance. Give the user the doctor's `FAIL` and `warn` lines as they are, its
last line, where work folders and finished pieces go, and the resolver's mode, reason and report line.
Stop.

## Otherwise
1. **Can this machine draw?** `DOCTOR --tools <yes|no>`. It draws a test piece in a temporary folder and
   exports it in every format.
   - `uv: command not found`: the plugin runs its scripts with [uv](https://docs.astral.sh/uv/). Give the
     user the install line from that page for their system, to run in their own terminal, and stop here.
   - A `FAIL` line: say what failed, in the doctor's words, and what fixes it. Do not go on to the
     questions with a `FAIL` on python, numpy, pillow, pyyaml or "draw and render".
   - `warn` lines: one sentence each, after the summary (no `rsvg-convert`: only SVG layers need it).
2. **Where things stand.** `MODE where` and `MODE keys`. Tell the user in a few lines, not as a dump:
   the pipeline, where work folders go, where finished pieces go, the formats and scales, and which of
   those are defaults and which they saved before (`MODE keys` names the scope of each value).
3. **Ask**, in one AskUserQuestion call with these four questions. Mark the option in force now by
   ending its label with "(current)".
   - **Pipeline**: "By hand (Recommended)" (the skill draws by code; no account; PixelLab still runs on
     a request that says "with PixelLab", if it is connected) · "PixelLab" (it generates on every
     request, the skill directs and refines; needs a PixelLab account and uses its credits) · "Ask me
     each time".
   - **Finished pieces** (where the art you asked for is put, alone, under a clean name):
     "pixel-art/ here (Recommended)" (a folder in the folder you work in; only finished pieces go in it)
     · "The folder I am in" (`potion.png` right there) · "One folder for everything" (your pictures
     folder: `<pictures>/pixel-art`, every project's pieces together) · "Leave it in the work folder"
     (no copy; the piece is in the work folder's `final/`).
   - **Work files** (sources, renders at several zooms, rounds: needed to change a piece later):
     "pixel-art-work/ here (Recommended)" (visible, next to the art, kept out of git by its own
     `.gitignore`) · "Hidden: .pixel-art-work/" (the same, out of sight in file listings) · "Out of the
     project" (your data folder; only the finished piece appears in the project, and Claude Code may ask
     before writing files there).
   - **Extra formats**, multi-select, besides PNG and a GIF for an animation: "None: PNG and GIF are
     enough (Recommended)" · "Aseprite (.aseprite)" (layers, frames and palette, to keep editing in
     Aseprite or LibreSprite) · "JPG" (for places that refuse PNG: zoomed, on a background colour, no
     transparency) · "WebP" (lossless and smaller; animated for an animation).
   An "Other" answer on a folder question is a path: use it as typed (`~` is the home folder).
4. **Ask the scope**, only when an answer differs from the value in force: "Me, every project" (user
   scope, kept across plugin updates) or "This project only" (`.pixel-art/config.yaml` at the project
   root; commit it so the team shares the choices, the local rules and the locked palettes; it never
   holds images). A relative folder saved for a project starts at the project root; one saved for the
   user starts at whatever folder they work in.
5. **Write** only the answers that differ from the value in force, so an untouched default is not
   pinned in a file: `MODE set --scope <user|project> <key> <value>`.

   | answer | key and value |
   |---|---|
   | By hand · PixelLab · Ask me each time | `mode` `manual` · `pixellab` · `ask` |
   | pixel-art/ here · The folder I am in · Leave it in the work folder | `output.export_dir` `pixel-art` · `.` · `none` |
   | One folder for everything | `output.export_dir` `"<pictures>/pixel-art"`, `<pictures>` from `xdg-user-dir PICTURES` when that command exists, else `~/Pictures` |
   | pixel-art-work/ here · Hidden · Out of the project | `output.work_dir` `pixel-art-work` · `.pixel-art-work` · `user` |
   | the formats chosen | `output.formats` `png,gif` plus the chosen ones, e.g. `png,gif,aseprite` |

   `MODE set` refuses a value it cannot use and says why: give the user that line and ask again.
   Work folders made before are not moved; they keep working where they are.
6. **PixelLab**, only if they chose "PixelLab" above or ask for it now (one question: "Connect PixelLab
   as an option?"; skip the question if they chose "PixelLab": then it is needed).
   - Tools present: call the balance tool and report the balance; say the call cap per request (default
     20; `MODE set --scope ... pixellab.max_calls_per_request N`).
   - Tools absent: tell the user to get their token from their PixelLab account page and run, in
     their own terminal (not in this chat):
     `claude mcp add pixellab https://api.pixellab.ai/mcp -t http -H "Authorization: Bearer <their token>"`
     (add `-s user` to use it in every project). Then restart Claude Code (or reconnect with
     `/mcp`) and run `/pixel-art:setup check`. With "PixelLab" as the default, do not continue until
     they have.
7. **End** with `MODE where` and `MODE resolve --tools <yes|no>`: tell the user where the next piece's
   files will go, in which formats, and the resolver's report line (which pipeline the next request
   uses). Then two lines: a first request to try ("Make a 16 px potion icon"), and that
   `/pixel-art:config` changes any single setting later (scales, the JPG background, numbered frames,
   default size and palette, research).
