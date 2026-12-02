# Instructions for Claude Code (and other AI assistants)

This repository (`D:\Robots`) is **one set of software meant to control all of the maintainer's
home robots** (`Mission/README.md`). The shared engines are in `Software/`; each robot has a
folder `<Kind>/<Name>/` (`Humanoid/RoboNova1/`, `Arm/Moveo/`, `Arm/Thor/`, `Car/Tamiya-Baja-King/`;
`Flying/` for what flies, `Hexapod/` for the spider to come) holding everything about it, with
a `robot.json` that tells the engines where its specifics are (`Software/robots.py`). The
RoboNova comes first: getting that kind of robot working in this software, on film, from stock
to mapping and ROS 2 (`Humanoid/RoboNova1/`, which has its own `CLAUDE.md`). Follow the project's
standards like any contributor:

- **[Development/Coding-Standards.md](Development/Coding-Standards.md)** and
  **[Development/Testing.md](Development/Testing.md)**.
- **Shared or the robot's?** An engine that works for any robot goes in `Software/`; anything
  particular to one robot (profile, model, moves, programs, settings) goes in its folder,
  reached through its `robot.json`, never by hard-coding its path in an engine.
- **Before saying a change is done:** run `.venv/Scripts/python.exe Development/check_all.py --quiet`
  (only failures and the summary are printed) and report its result. It tests the software on the test robots
  only; after a change to a robot's own files, also run its checks (`.venv/Scripts/python.exe Software/checks.py
  <Kind>/<Name>`, or its Checks tab) and report what fails (proposal 0099). If something fails, say so with the output. When the change is only
  Markdown (proposals, decisions, the changelog, other docs), run it with `--docs` instead (the
  links and file names); run the full check once code, data or a generated file changes.
- **Generated files are never hand-edited** (each robot's `CLAUDE.md` says how its are made).
- **Words are exact too:** use the project's names for things ([Development/Glossary.md](Development/Glossary.md)): an arena, not an environment; stages (the 18 every robot goes through, numbered: `Software/stages.json`) in four phases (Get it working, Use it, Use it advanced, Hand over), with each robot's notes on them; builds by their stage.
- **Status words are exact:** PC-tested, simulated, robot-tested (with a date). The one exception: the demo
  robots (`"example": true`) are marked robot-tested so they're ready to use (Decision 0035). Never describe
  something as working on a robot unless the user has run it there.
- **Update the README** of anything changed, the proposal (the software's in `Development/Proposals/`, its place in `NEXT-STEPS.md`; a robot's
  in its folder's `Proposals/`, its place in that folder's `Proposals/README.md`) when what's next changes, and
  add a line to `CHANGELOG.md`. **Say each fact once:** simulated numbers live in the generated
  tables (`Software/Mapping/results/`, from `batch.py`, 30 runs with ranges); docs link to
  them and never copy counts.
- **A feature starts as a proposal** (`Development/Proposals/`, or the robot's `Proposals/` for its own work): write one, never mark it
  Accepted, and don't build one that's still Discussing. When a feature is built, add it to
  `Product/Features.md` (and `Product/Site-Map.md` for a new tab, page or dialog).
  **Only a feature or a big change** (days of work, a new page or engine, or a choice that's the
  maintainer's): a small change (a fix, a wrong doc, a setting, an afternoon's work the maintainer
  asked for) needs no proposal and no `NEXT-STEPS.md` line, just its pull request and a changelog
  line (Decision 0053).
- **The real robot first** (the maintainer, 2026-12-02): shared work comes before a robot's next
  step on it only when that step needs it; see `NEXT-STEPS.md`, "Now". **Generalise later:** what a
  real robot needs is built in its folder first, and moves into `Software/` when a second real robot
  needs it. `NEXT-STEPS.md` lists open work only: take a line out when it's done.
- **A decision record** (`Development/Decisions/`) only for a trade-off someone might want to
  reverse later, not for each feature (the changelog covers those). Read the existing ones
  before reversing anything. Review `Development/Hazard-Log.md` for new hardware or moving parts.

**What's public:** `.gitignore` is an **allow-list**: `D:\Robots` also holds other people's
downloads, tools and private folders, which stay out of git unless named there; everything at
the top that isn't the project is in `_Not-In-Repo/`. **Other people's files go in the robot's
`Third-Party/` folder, the maintainer's unpublished ones in `Private/`** (any depth: `.gitignore`
keeps both out, except their README.md); never put such a file anywhere else, and never add
anything from `_Not-In-Repo/`, `Third-Party/` or `Private/`.

**Work in batches, not single steps:** when asked to go on with a proposal (or "the next step"),
do every step that's ready, in order, in that one turn: stop only at a step that's the
maintainer's, one needing their decision, one touching power, movement, the hazard log or a status
word, a failure that a second try doesn't fix, or the guard's context warning. Run the check once
at the end of the batch (and again after a fix), not after each step. Tick the steps and update
the README, proposal, `NEXT-STEPS.md`, the changelog (one line for the batch) and the memory note
once, at the end. Say what's in the batch at the start, in one line.

**Settled steps go to the settled-step agent, together:** the ready steps of an Accepted proposal
marked *Settled* (files and done-test written) go to `.claude/agents/settled-step.md` in one
hand-off, as long as they don't share files (steps that do go in order within it); check each
against its done-test before ticking it ([Development/README.md](Development/README.md),
"AI assistants"). Steps that need judgement stay with you.

**Working with the user:**
- **Ask first** before anything outward-facing or hard to undo: publishing, sending,
  committing or pushing (only when asked), downloading or installing software (say what and
  how big), changing system settings.
- **When downloading software would help, ask:** if a tool, library or program would do the
  job better or faster than working around its absence, say what it is, where it comes from,
  how big it is and what it would help with, and ask whether to get it. Don't quietly do
  without it, and don't download it without a yes.
- **Delete to the Recycle Bin**, not permanently.
- **Simulation experiments are scheduled, never run directly** (Decision 0019): add them to the
  queue with `Software/Mapping/batch.py schedule <name> --note "why"` and tell the maintainer;
  they press Start (the Control Room's Experiments tab, or `batch.py start`), which runs the queue in
  the background. Never use `batch.py run` or `start` yourself, even after a change makes the
  tables stale. Tests (`test_batch.py` and others) may run their own small experiments.
- **Large downloads and video work** may need Wi-Fi: ask when the size matters.
- **Keep personal details** (names, emails, home details) out of files, commits and requests
  to outside services.
- **Check licences** before using third-party media or models in anything public, and record
  them in `THIRD-PARTY.md`.

**Environment:**
- Windows 11, with Git Bash and PowerShell. The software must also run on macOS and Linux
  ([Development/Platforms.md](Development/Platforms.md)): paths from `REPO`, never typed.
- **Replacing across files:** never `sed -i` over a list that may hold images or videos: Git
  Bash's sed rewrites in text mode and strips every CR (it broke 59 of them on 2026-11-19).
  Narrow the list with `grep -lI` (text files that match) or use `sed -b -i`.
- Python: `.venv/Scripts/python.exe` here at the top (3.13), kept exact by uv:
  `uv sync --all-groups` (`pyproject.toml`, `uv.lock`). Add a dependency with `uv add`, never
  `pip install`.
- Start new Claude sessions in `D:\Robots` (not a robot's folder): the browser pane's server
  settings (`.claude/launch.json`) and Claude's memory are kept per folder.
- Node.js LTS (for TypeScript's check of the JavaScript): `npm ci`, `npm run typecheck`.
- OpenSCAD: `D:\Robots\_Not-In-Repo\Tools\openscad-2021.01\openscad.com` (on this PC; scripts
  take `OPENSCAD` or the `PATH`).
