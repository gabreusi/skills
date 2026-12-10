# Playbook: see and manage my rules

The user's own rules live in the user scope (`PIXEL_ART_HOME`, by default the plugin's data folder,
kept across plugin updates) or the project scope (`.pixel-art/` at the project root, committed with
the project). `L` as in `critique-a-piece.md`; `PY S/mode.py where` prints both folders.

| the user wants | command |
|---|---|
| list my rules | `L list` (user and project); `--origin user`, `project`, `plugin` or `all`; `--topic <t>` |
| read one rule | `L show <id>` (a disabled id says where and why it was disabled) |
| switch a plugin rule off | `L disable <id> --scope user|project --reason "<why>"` |
| switch it back on | `L enable <id> --scope <scope>` |
| delete one of my rules | `L remove local/<topic>/<slug> --scope <scope>` (plugin rules are disabled, not removed) |
| replace a plugin rule with mine | `L add <file> --scope <scope> --override <id>` (`study-a-piece.md` writes the file) |
| check my rules | `L check` (schema, vocabulary, duplicates over the merged library) |
| rules my runs keep rejecting | `L mine <work folders>`: rules behind fixes the pair judge rejected; proposals only |
| offer my rules upstream | `L export --origin user --out <folder>`: plugin-schema files with piece paths, file names and hashes removed, for a maintainer to review; it opens no pull request |

Show the user what a command will change before a `disable`, `remove` or `add --override`, and run it
only after they agree. A project-scope change affects everyone who works on the project.
