# Development: how we build this project

The rules and tools for changing the project, for everyone working on it (people and AI
assistants alike). Written 2026-11-14.

| File | What |
|---|---|
| [`Glossary.md`](Glossary.md) | **What we call things:** robot, kind, profile, build, stage, arena, course, mode, run, experiment, move, program, and the status words |
| [`Coding-Standards.md`](Coding-Standards.md) | How code, roboBASIC, data, web pages and docs are written, and why |
| [`Testing.md`](Testing.md) | The minimum testing for each kind of change, the three levels of "tested", and the first-run-on-the-robot checklist |
| `check_all.py` | **Runs every automatic check.** Must pass before a change is done |
| `make_robot_table.py` | Writes `../README.md`'s robot table from each robot's `robot.json` (`"name"`, `"summary"`, `"series"`) and its `Variants/` folders (its main variant's notes, and how many variants): change those, then run it (`check_all.py` fails until it's up to date) |
| `manual_pages.py` | Turns a scanned manual (a PDF with no text) into one image and one OCR text file per page, plus `all.txt` to search, in `<name>.pages/` beside it in the robot's `Third-Party/` (needs the `manuals` group and Tesseract OCR: its `--help`) |
| `split_variants.py` | Split every robot's `variants.json` into a folder a variant (proposal 0115): run once, on 2026-12-11, and kept for the record (run again, it does nothing) |
| [`Platforms.md`](Platforms.md) | **Windows, macOS and Linux:** the standard for code that runs on all three, setting up and running on each, what runs where. `Setup.bat` and `setup.sh` set up a clone |
| [`VS-Code.md`](VS-Code.md) | Working in VS Code: the recommended extensions, running and debugging (the Python, the Control Room's server and its pages), the checks as tasks |
| [`Proposals/`](Proposals/README.md) | **Features talked about before the work starts:** one file per proposal, Discussing to Done (the software's; each robot's are in its folder's `Proposals/`); and where bugs, ideas and safety worries go (the GitHub issue forms, `../.github/ISSUE_TEMPLATE/`) |
| [`Decisions/`](Decisions/README.md) | Why the project is the way it is: one record per decision |
| [`Hazard-Log.md`](Hazard-Log.md) | What could go wrong (power, movement, the dart launcher, the project) and what prevents it |
| `hooks/pre-commit` | Runs the quick checks before every commit |
| `../CHANGELOG.md` | What changed, newest first |

## The short version

1. **Change the source, never a generated file.** Then run
   `.venv/Scripts/python.exe Humanoid/RoboNova1/Software/roboBasic/regenerate_all.py` if roboBASIC programs or
   moves were involved.
2. **Run the checks:** `.venv/Scripts/python.exe Development/check_all.py` (about 20 s).
3. **Update the README** of what you changed, with what's tested and how (PC-tested,
   simulated, robot-tested), the proposal and `NEXT-STEPS.md` (or the robot's `Proposals/README.md`) if it changes what's next, and add a line to
   `CHANGELOG.md`. A real choice between alternatives gets a decision record.
4. **On the robot:** follow the first-run checklist in `Testing.md`, and record the result.

## Definition of done

A change is done when:
- `check_all.py` passes
- new behaviour has a test (`Testing.md` says which kind)
- generated files are regenerated, in the same change as their source
- `CHANGELOG.md` has a line for it; a real decision has a record in `Decisions/`
- a new feature started as an accepted proposal (`Proposals/`), now marked Done, and is in
  `../Product/Features.md` (and `../Product/Site-Map.md` for a new tab, page or dialog)
- new hardware, power or moving parts: `Hazard-Log.md` reviewed
- docs say what changed and how it was tested, with the date
- nothing claims to work on the robot that hasn't been run on it
- third-party material is noted with its licence (`THIRD-PARTY.md`)
- nothing personal or secret is in the files.

## AI assistants: which model does which step

A proposal's steps are marked **settled**, **needs judgement** or **the maintainer's**
([`Proposals/README.md`](Proposals/README.md), proposal 0053). The AI assistant leading the work
does the steps that need judgement, and hands the ready settled steps together, in one hand-off,
to the **settled-step agent** (`../.claude/agents/settled-step.md`), which does them in order
and runs the check once at the end; it then checks each against its done-test before ticking it,
and a step that fails twice comes back to it. **Work goes in batches** (`../CLAUDE.md`): asked to
go on, an assistant does every ready step in one turn and stops only where the maintainer is needed,
so the reading, the check and the bookkeeping are paid once per batch, not once per step.

**The settled-step agent runs on Claude Sonnet** (`model: sonnet` in its file). This is the only
place that says which model: proposals never name one, since models change every few months.
To change it, change the agent's file and this line together.

**The guard** (proposal 0090): `../.claude/settings.json` runs `ai_guard.py` around every command and
edit an AI assistant makes in Claude Code. It refuses running experiments directly (`batch.py run`
or `start`), a text-mode `sed -i`, and an edit to a generated file (the list: `generated.json`,
naming each file's maker); it warns about writing into `Third-Party/`, `Private/` or
`_Not-In-Repo/`; and at the end of a turn that changed files it runs `check_all.py --docs` (Markdown
only) or asks for the full check. It also warns, to both the maintainer and the assistant, the first
time a session's context passes 400k, 600k or 800k tokens (`ROOST_CONTEXT_WARN` changes the marks),
so a long session can be wrapped up and a new one started. `check_all.py` stays the judge for everyone else.

## Setting up

- **The quick way:** install uv (and optionally Node.js), then double-click `Setup.bat`
  (Windows) or run `sh Development/setup.sh` (macOS, Linux): it does the Python, the JavaScript
  type checker and the pre-commit hook below. Each system's details: [`Platforms.md`](Platforms.md).
- **Python:** the project's `.venv` (Python 3.13). To make it: install Python 3.8 or later,
  then **`uv sync --all-groups`** (uv: https://docs.astral.sh/uv/), which makes `.venv` match
  `uv.lock` exactly: the core (pyserial), the video tools, the physics (MuJoCo) and the dev
  tools (ruff, mypy). Without uv: `python -m venv .venv` and `pip install -r requirements.txt`
  (and `-video`, `-sim`): those files are exported from the lock (`uv export`).
  For the JavaScript type check: Node.js LTS and `npm ci` (TypeScript, `package.json`).
  `pyproject.toml` holds the dependencies and the ruff and mypy settings (Decision 0016).
- **The pre-commit hook** (quick checks before each commit), once per clone:
  `git config core.hooksPath Development/hooks`. CI runs the full checks on GitHub
  (`.github/workflows/checks.yml`); each push to `main` also publishes the hosted copy on GitHub Pages
  (`.github/workflows/pages.yml`, proposal 0030).
- **roboBASIC v2.72** (`Humanoid/RoboNova1/Third-Party/Install/Software/`) to compile and upload programs
  (Windows only: `Platforms.md`).
- **OpenSCAD 2021.01** for the 3D model and renders.
- **Chrome or Edge** for the web pages (Web Serial, the camera, recording).
- An editor that reads `.editorconfig` (most do) keeps indents and line endings right.
  **VS Code:** the project's settings, run and debug configurations and tasks are in
  `.vscode/`; [`VS-Code.md`](VS-Code.md) says how to use them.
