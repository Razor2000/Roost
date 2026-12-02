# 0029. Code that teaches: plenty of comments, and comments in hand-edited JSON

**Date:** 2026-11-19 · **Status:** Accepted

## Context
The project is meant to teach: someone should be able to open any file and learn how it works,
not only use it. Short code with few comments is quick to write but hard to learn from. JSON,
which holds most of the robots' facts (profiles, arenas, stages, moves, settings), allows no
comments at all, so until now a file could only explain itself in its `"about"` field.

## Options
- **Comments:** a few, only where something is surprising (the usual advice), or **plenty, written
  for a learner**: every file and function says what it does and why, and each clever part
  (a protocol, a parser, an algorithm, a browser API) explains itself and links to where to read more.
- **Explaining JSON files:** keep `"about"` fields only (standard JSON; every tool reads it);
  `"//"` keys (still standard JSON, but code that walks an object's keys meets them as data);
  rename to `.jsonc` or switch to JSON5 or YAML (every path and reader changes; JSON5 and YAML
  need a library); or **`//` comments in the `.json` files**, removed by a small reader of our own
  before the standard parser sees them (the way VS Code's own settings and `jsconfig.json` work).

## Decision
- **Plenty of comments, written for a learner** (`Development/Coding-Standards.md`, section 1
  and "Comments that teach").
- **`//` and `/* */` comments are allowed in the JSON files people edit by hand**, read with
  `Software/jsonc.py` (Python) and `Software/Control-Room/js/jsonc.js` (the browser), both
  standard library only and tested against each other (`Software/test_jsonc.py`). Nothing else
  beyond JSON: no trailing commas, no single quotes.
- **Never in a file a program writes** (results, `moves.json`, the `index.json` files, wiring,
  `compiled.json`, an experiment the Control Room defines): writing it again would drop them.
  Those keep explaining themselves in their `"about"` field. `check_all.py` enforces this.

## Consequences
- Every reader of a hand-edited JSON file goes through `jsonc` (Python `jsonc.load`, browser
  `fetchJsonc` / `parseJsonc`); a plain `json.load` there would fail on the first comment.
- Other tools that expect strict JSON (`jq`, GitHub's syntax colouring) may complain about those
  files. VS Code opens them as "JSON with comments" (`.vscode/settings.json`).
- The Control Room keeps comments when an edited profile or arena is saved or downloaded (saved
  as typed); with no comments it still tidies the file to 2-space JSON.
- **To reverse:** strip the comments (`jsonc.strip_comments`) from the hand-edited files, move what they
  said into `"about"` fields, and go back to `json.load`.
