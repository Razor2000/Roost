# 0090: Rules the tools enforce, and more agents with one job each

| | |
|---|---|
| **Status** | Done 2026-12-01, the hooks (Accepted by the maintainer 2026-11-28, **the hooks only**: the agents and the skills are left for later, Discussing) |
| **Opened** | 2026-11-28 |
| **Robots** | Any (it's how the project's work is done) |
| **Area** | The project: `.claude/` (hooks, agents, skills), `CLAUDE.md`, `Development/README.md` |
| **Issue** | (none yet) |

## The problem

0053 gave settled steps to an agent of their own, and it has paid (two of two right first time).
But almost every other rule an AI assistant follows here is a sentence in `CLAUDE.md` that it has
to remember: never `batch.py run` or `start` (Decision 0019), never `sed -i` without `-b` (it broke
59 images and videos on 2026-11-19), never hand-edit a generated file, run `check_all.py` before
saying a change is done. A rule that's only remembered is broken the day it's forgotten, and each
new agent has to be told all of them again. Meanwhile the jobs that come round every week (getting
a Discussing proposal ready for the maintainer, finding docs that copy a count or have gone stale,
a second look at anything that moves) are done ad hoc, by whichever session is open.

## The idea

Three things, smallest first.

**1. Hooks: the rules the computer can check, checked.** Claude Code runs a script before or after
a tool call and can refuse it (`.claude/settings.json`, public, beside the agents). One small
Python script, `Development/ai_guard.py`, holds the rules; each refuses with the reason and the
rule's source, so the assistant learns why:

| Rule | When | What it does | Its source |
|---|---|---|---|
| No experiments run directly | Before a command | Refuses `batch.py run` and `batch.py start`; `schedule` is fine | Decision 0019 |
| No text-mode `sed -i` | Before a command | Refuses `sed -i` without `-b` | `CLAUDE.md`, 2026-11-19 |
| Generated files aren't edited | Before an edit or write | Refuses a file whose header says it's generated, and the generated folders (`Software/Mapping/results/`, `out/`, the player's `data/`) | Coding Standards, principle 3 |
| Nothing outside the project goes in | Before an edit or write | Refuses writing into `_Not-In-Repo/`, `Third-Party/` or `Private/` unless the maintainer asked (warns, doesn't refuse) | `CLAUDE.md`, "What's public" |
| The check runs before "done" | At the end of a turn that changed files | Runs `check_all.py --docs` (Markdown only) or the full check, and shows the result | `CLAUDE.md`, "Before saying a change is done" |

`check_all.py` stays the judge for everyone (people, other AI tools, CI); the hooks are a seatbelt
for Claude sessions and agents, so a slip is caught when it's made, not at the check.

**2. More agents, each with one job and a fixed report** (`.claude/agents/`, like `settled-step.md`):

| Agent | Its job | It may change | Its model |
|---|---|---|---|
| **Proposal reviewer** | Reads a Discussing proposal against the Coding Standards, the Glossary, the Hazard Log and the existing Decisions; lists open questions, clashes with earlier decisions and proposals, words not the project's, and which steps could be marked settled | Nothing (reports) | The cheaper one |
| **Docs checker** | Finds what `check_all.py --docs` can't: counts copied from the results tables ("say each fact once"), a folder's README out of date with its contents, a change with no changelog line, a feature built but missing from `Product/Features.md` | Nothing (reports) | The cheaper one |
| **Hazard second look** | For a step touching power, movement or the hazard log: reads it against `Hazard-Log.md` and says what's not covered. It never makes the step settled, and never edits the log | Nothing (reports) | The stronger one |

The lead assistant still decides what to do with each report; the maintainer still decides
Accepted. Which model each runs on is said in its file and `Development/README.md`, as 0053 does.

**3. Skills for the parts of a task that never change** (`.claude/skills/`, run in the session
itself, so cheaper than an agent):

- `/new-proposal`: the next free number across every proposals folder, the template, the row in
  the right README, a changelog line.
- `/finish-step`: tick the step, the changelog line, `Features.md` and `Site-Map.md` if it's a
  feature, the proposal's status line.

**Later, not in this proposal:** settled steps side by side, each in its own worktree (0053 said
"once it shows how often steps come back"; it needs the first commit, 0003), and a weekly
scheduled run of the docs checker. Each gets its own proposal when the time comes.

## Why it's worth it

Every rule a hook checks is one fewer for every agent's brief, so briefs get shorter and the
settled-step agent gets safer without getting longer. The reviewer and docs checker move routine
reading to the cheaper model, as 0053 did for routine building. None of it touches a robot.

## What it would change

- **Shared or a robot's?** All of it is the project's. A robot's own generated files are found the
  same way (their header says so), so no robot path is typed into the hook.
- New: `.claude/settings.json` (the hooks), `Development/ai_guard.py` and its test,
  `.claude/agents/proposal-reviewer.md`, `docs-checker.md`, `hazard-second-look.md`,
  `.claude/skills/new-proposal/`, `.claude/skills/finish-step/`. `.claude/` is already public in
  `.gitignore`; `settings.local.json` stays out.
- Changed: `CLAUDE.md` (a line that the hooks enforce some rules, and the new agents), and
  `Development/README.md` ("AI assistants": the agents, their models).
- Decisions: reinforces 0019 (experiments are scheduled); reverses none.
- **Platforms:** the hook script must run on macOS and Linux too (`Platforms.md`): paths from the
  repository's root, and the venv's Python found the way `check_all.py` is.
- **Safety:** no new hardware. The hazard agent only reads; the rule that a step touching power or
  movement is never settled is unchanged.

## How we'd know it works

- PC-tested: `Development/test_ai_guard.py` feeds the script each refused and allowed case
  (`batch.py schedule` allowed, `run` refused; `sed -b -i` allowed; a generated file refused, its
  generator allowed), run by `check_all.py`.
- In use: each new agent tried on three real cases (three Discussing proposals; the docs as they
  are), and recorded here: what it found that was right, what it got wrong, whether it was worth
  its cost. Kept or dropped on that count, as 0053.

## Other ways

- **Doing nothing:** the rules stay in `CLAUDE.md` and mostly hold; the cost is the slip that gets
  through, and longer briefs for every agent.
- **Put the hook rules in `check_all.py` only:** it already catches some, but after the damage
  (the `sed` accident wasn't undoable from the check).
- **One big "reviewer" agent for everything:** simpler to list, but a long brief with several jobs
  is what makes a cheaper model miss things.
- **A git pre-commit hook instead:** useful later, but there are no commits yet, and it wouldn't
  stop an experiment being started.

## Open questions

- Which of the three parts first, and is any not wanted? (Hooks first is the suggestion.)
- The end-of-turn check: run it every time files changed (a few seconds for `--docs`, longer for
  the full check), or only remind?
- Writing into `Third-Party/` or `Private/`: refuse, or only warn (the maintainer sometimes asks)?
- How a generated file is recognised: its header's wording (and is it the same in every kind of
  file), or a list of generated folders kept in one place that `check_all.py` uses too?
- Should the proposal reviewer also add its findings under **Discussion** (dated, as "Claude's
  review"), or only report to the session?

## The work

The hooks only (the maintainer, 2026-11-28). The agents (part 2) and the skills (part 3) are left
for later, each its own proposal when it's wanted.

- [x] **One list of generated files:** `Development/generated.json` (path patterns, exceptions, and
  the program that makes each), checked by `test_ai_guard.py` (every pattern matches a file, every
  maker exists). Done 2026-11-28, PC-tested.
- [x] **The guard:** `Development/ai_guard.py`, standard library only: refuses `batch.py run` and
  `start`, a text-mode `sed -i`, and an edit to a generated file (naming its maker); warns about
  writing into `Third-Party/`, `Private/` or `_Not-In-Repo/` (their README.md excepted); at the end
  of a turn that changed files, runs `check_all.py --docs` itself if only Markdown changed, or asks
  once for the full check if anything else did and it hasn't run since. It never blocks a tool by
  failing. `Development/test_ai_guard.py`, in `check_all.py`'s tests. Done 2026-11-28, PC-tested.
- [x] **The hooks:** `.claude/settings.json` (public): before a command or an edit, after a command
  (it notes when the check ran), when a message is sent (the turn's start), and at the end of a turn.
  Each runs the project's Python, the Windows or the macOS/Linux layout. Done 2026-11-28, PC-tested by
  piping each kind of input through the command the hooks run.
- [x] **The docs:** `Development/README.md` (AI assistants), `Development/Testing.md`, the changelog.
- [x] **Tried in a session:** Claude Code reads a new settings file only when a session starts, so
  the hooks are live from the next one: a `sed -i`, an edit to a generated file and a finished turn
  tried there. *Needs judgement*, in the next session. Done 2026-11-28: they went live in the same
  session after all, and the end-of-turn check stopped a turn that had changed `test_serve.py` after
  the last full check, asking for it to be run again (it was: only the queued results failed). The
  refusals were tried by piping each kind of input through the hook's command.
- [x] **A large context warned about** (the maintainer asked, 2026-11-29): at a message and at the
  end of a turn, `ai_guard.py` reads the context's size from the transcript (the last reply's token
  counts) and the first time it passes 400k, 600k or 800k tokens (`ROOST_CONTEXT_WARN` changes them)
  tells the maintainer and the assistant, so a long session is wrapped up and a new one started; again
  after a compaction. Done 2026-11-29, PC-tested (`test_ai_guard.py`, and a real transcript piped
  through the hook).
- [x] **Done:** `Product/Features.md` if it's listed there (it's for the project, not the Control
  Room), the changelog, this proposal. Done 2026-12-01: Features lists the AI guard and the context
  warning.

## Discussion

- 2026-11-28, the maintainer: likes the proposals and the agents doing the work; asked what else
  could be done down this road.
- 2026-11-28, Claude: written as above, from six ideas (hooks, more agents, skills, side-by-side
  steps, a scheduled check, measuring the hand-overs). The last is already 0053's count; side by
  side and scheduled runs are left for later.
- 2026-11-28, the maintainer: the hooks only for now (not the agents or the skills); the end-of-turn
  check runs `--docs` itself and asks for the full check; `Third-Party/` and `Private/` warned about,
  not refused; generated files from one shared list. Accepted; build the hooks. Built the same day
  (The work).
