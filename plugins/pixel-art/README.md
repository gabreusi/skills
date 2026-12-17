# pixel-art

A plugin of skills that makes, refines, critiques and learns from pixel art: icons, items, props,
characters, animations, tiles and scenes. It runs in Claude Code and in any agent that loads skill
folders (Codex, Gemini CLI, Cursor, OpenCode...).

## How it draws
- **By hand** (the default): the skill draws every pixel with code. No account, no setup. The only network
  use is research: for a subject it has no construction sheet for, it reads a few public pages on how that
  subject is drawn (below).
- **PixelLab** (an option, needs an account): [PixelLab](https://www.pixellab.ai) generates; the skill writes
  the brief, keeps to a call budget, keeps a set consistent and refines the result. Its calls cost credits.
  In the maintainers' first tests a PixelLab sheet of 32 px characters was judged far better than the
  ones the skill drew alone (`DESIGN.md` 1); the way the skill draws has changed since (`DESIGN.md` 16).

The skill draws by hand unless you ask for PixelLab in the request ("with PixelLab") or save it as your mode
in `pixel-art-setup`. A connected PixelLab is never used unasked, the skill never switches silently, and
every report ends with a line that says which pipeline made the piece.

## Setup
1. Install: `/plugin marketplace add gabreusi/skills`, then `/plugin install pixel-art@gabreusi-skills`.
   Needs [uv](https://docs.astral.sh/uv/); `rsvg-convert` only for SVG layers. That is all drawing by hand needs.
2. Optional: `pixel-art-setup` checks that your machine can draw, shows where files go and saves your
   choices (where finished pieces and work files go, extra formats, the pipeline) for you or for one project.
   `pixel-art-config` shows and changes any single setting later.
3. Optional, for PixelLab: add your token **in your own terminal, never in the chat**:
   `claude mcp add pixellab https://api.pixellab.ai/mcp -t http -H "Authorization: Bearer <your token>"`
   Restart Claude Code and run `/pixel-art:pixel-art-setup check` to see your balance (other agents:
   `pixel-art-setup` gives the line for yours). One request makes at most 20
   PixelLab calls (configurable); above that it asks.

### Other agents
`python3 install.py --plugins pixel-art` from the repository root links the six skills into
`~/.agents/skills` (`--target` for another agent's folder); needs [uv](https://docs.astral.sh/uv/), as
above. Skills are called the agent's way: `$pixel-art-setup` in Codex, `/pixel-art:pixel-art-setup` in
Claude Code. What changes outside Claude Code:
- **Your data** (settings, rules, exemplars, researched sheets) is shared: with `PIXEL_ART_HOME` unset,
  another agent uses Claude Code's data folder of this plugin when one exists, else
  `~/.local/share/pixel-art/`. Set `PIXEL_ART_HOME` to choose one yourself.
- **Agents** (`agents/*.md`: judge, fixer, maker, researcher, analyst) are role files. Claude Code runs
  them as typed agents; another agent starts them with its own subagent feature, or does the role itself
  when it has none, and then a critique is not blind: the report says so.
- **PixelLab**: add its MCP server to your agent (`pixel-art-setup` prints the line for Claude Code
  and Codex).
- The look of the art was tuned with Claude models; other models have not been evaluated.

## What to ask
"Make a 16 px potion icon" · "A 48 px blacksmith's anvil" · "A side-view walk cycle for this knight" · "A 16 px
grass tileset" · "Refine this sprite" · "Critique this" · "Study this piece" · "Show my rules" · and, with
PixelLab connected, "Make a knight that walks in 8 directions with PixelLab".
Every recipe and when to use it: [playbooks index](skills/pixel-art/playbooks/INDEX.md).
First time: [getting started](skills/pixel-art/playbooks/getting-started.md).

## Where your files go
You asked for a piece, so you get the piece: `./pixel-art/potion.png` (the asset, at its real size) and
`potion-32x.png` (a zoomed copy to look at and share). An animation gives its sprite sheet, the sheet's
JSON and a GIF. Everything else (sources, renders at several zooms, rounds, patches) is the work folder,
`./pixel-art-work/<date>-<name>/`: it is what lets the skill change the piece later, and it keeps itself
out of git. Another piece's file is never overwritten.

| setting (`pixel-art-config`) | default | other values |
|---|---|---|
| `output.export_dir`: finished pieces | `pixel-art` (a folder where you work) | any path, `.` (the folder you are in), `none` (leave it in the work folder) |
| `output.work_dir`: work folders | `pixel-art-work` | any path, `user` (your data folder, out of the project) |
| `output.formats` | `png, gif` | `aseprite` (layers, frames, palette), `jpg`, `webp`, `frames` (numbered PNGs) |
| `output.scales` | `1, preview` (the zoomed copy reaches 512 px) | whole numbers, e.g. `1, 4, 8` |
| `output.background` | `#ffffff` | the colour behind transparent pixels in a JPG |

One piece in another format or place: say so in the request ("as an Aseprite file", "save it in
assets/ui"), or `pixel-art-config export potion aseprite` for a piece made before.

## Construction sheets
Before drawing, the skill looks up how each subject is built: a construction sheet with the steps in drawing
order, the landmarks parts are placed from, what tells the subject from its look-alikes, and its variants (a
heavy body, a child, a pine). The plugin ships a first set (bodies, a walk, garments, trees, a boulder,
isometric solids): `skills/pixel-art/scripts/construction.py list`. For a subject with no sheet it researches
one from several drawing tutorials and keeps it in your data folder for next time; a piece drawn without one
says "unresearched" in its report. To stop research: `research: {allowed: false}` in `config.yaml`
(`research.max_pages`, default 8, limits the pages read per subject). Most sizes in a sheet are the
researcher's choices and are marked as such: tutorials state steps far more often than numbers.

## Your own rules
The plugin ships about 450 written craft rules. "Study this piece" measures a piece you like and proposes a few
more; only the ones you accept are saved. You can also switch plugin rules off.

| what | where | after a plugin update |
|---|---|---|
| your settings, rules and researched sheets | the plugin's data folder, `~/.claude/plugins/data/` (other agents: the same, else `~/.local/share/pixel-art/`) | kept |
| a project's settings and rules | `.pixel-art/` in the project (commit it) | kept |
| the pieces you make | finished: `./pixel-art/`; work folders: `./pixel-art-work/` (both configurable, above) | kept |

## Privacy
- By hand, nothing is sent to PixelLab. When you ask for PixelLab, your prompts and any images you use as
  input are sent to it, under its terms.
- Research searches the web for the subject's general kind ("how to draw a pine tree"), never for your project,
  your files or your words. The addresses of the pages read stay in your data folder; a sheet holds none.
- The plugin never reads, stores or prints your PixelLab token. It has no telemetry.
- Claude sees the images it works on, as in any Claude Code session. Reference images are fetched from the web
  only if your brief allows it, after asking you.

## Licence
Code and text: MIT (`LICENSE`). Bundled palettes keep their own terms, one of them GPL-2.0 and some with no
confirmed licence: see `THIRD_PARTY_NOTICES.md`. The rule library and the construction sheets are written
knowledge; the plugin ships no image. How the plugin is built: `DESIGN.md`.
