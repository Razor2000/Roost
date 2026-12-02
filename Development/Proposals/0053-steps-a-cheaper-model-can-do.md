# 0053: Steps written so a cheaper AI model can do them

| | |
|---|---|
| **Status** | In progress (steps 1 and 2 of 4 done) |
| **Opened** | 2026-11-24 |
| **Robots** | Any (it's how the project's work is written down) |
| **Area** | The project: the proposal template, `Development/README.md`, an AI assistant's agent definition in `.claude/agents/` |
| **Issue** | (none yet) |

## The problem

Every step of every proposal is done by the strongest (and dearest) AI model, even when the
thinking was finished at Accepted and what's left is carrying it out: write a format the proposal
already describes, make the RoboNova's drawing give the files it has now, add a row to a table.
A cheaper model would do these well, but only if the step says everything it needs; today a step
is a line in a checklist that leans on the whole proposal, and the conversation around it.

## The idea

Each step under **The work** says whether it's **settled** or **needs judgement**, and a settled
step is written so that anyone (a person, or a cheaper model with no history) can do it alone:

```markdown
- [ ] **The format:** `body.json` and its reader (`Software/body.py`) ...
  *Settled.* Touches: `Software/body.py`, `Software/test_body.py`, each demo robot's `body.json`.
  Done when: `check_all.py` passes, and its new check finds every part in each `wiring.json`
  on the drawing.
```

**Done when** always includes `check_all.py` passing, and a step can name its own test as well
(a file it must give exactly, a command's output), which catches work that passes the checks but
does the wrong thing.

| Mark | Means | Who does it |
|---|---|---|
| **Settled** | The design is in the proposal; the step names its files and its done-test | A cheaper model (through the agent below), or anyone |
| **Needs judgement** | Something is still to be worked out while doing it: a page's design, a format's first draft, anything that changes the steps after it | The stronger model, with the maintainer |
| **The maintainer's** | On the robot, or a choice that's theirs | The maintainer |

**How it's used:** the stronger model reads an Accepted proposal and hands each settled step,
one at a time, to an agent defined in `.claude/agents/settled-step.md` (its own model, set there).
The agent is told the step, the proposal, `CLAUDE.md` and the standards; it touches only the
step's named files, runs `check_all.py`, and reports. The stronger model checks the result against
the done-test before ticking the step; a step that fails twice comes back to it. Steps go **one
at a time** at first, in this checkout; running settled steps side by side (each in its own
worktree) is for later, once 0049 shows how often steps come back.

**Models aren't named in proposals:** they change every few months. Which model does settled
steps is said once, in the agent's definition, and `Development/README.md` says so.

**First tried on 0049:** its first step (the format) needs judgement, since it shapes the rest;
once it's built, the steps after it are rewritten as settled where they can be, and handed out.

## The work

- [x] **The template and the rules:** **The work** in `0000-template.md`, with the three marks,
  *Touches:* and *Done when:*; a paragraph in `README.md` here. *Settled.* Touches:
  `0000-template.md`, `README.md` (this folder). Done when: `check_all.py --docs` passes.
- [x] **The agent:** `.claude/agents/settled-step.md`, its model and its instructions;
  `Development/README.md` names the model, the one place that does; a line in `../../CLAUDE.md`.
  *Needs judgement* (the agent's instructions).
- [ ] **Tried on 0049:** once 0049's first step (the format) is built, its other steps are
  rewritten as settled where they can be and handed to the agent one at a time; how many came back
  is recorded here. *Needs judgement.*
  - [x] Marked (2026-11-24): of 0049's six steps left, **none is settled yet**. One part (writing
    the RoboNova's `body.json`) becomes settled once a question before it is answered; the rest
    are design still to do. A first lesson: a proposal's steps are settled only as its design
    gets built, not at Accepted.
  - [ ] Handed out, and how many came back. So far, one: the RoboNova's drawings (2026-11-24),
    done at the first try and right when checked (its own test, the files it touched). Its first
    report wrongly said two failing checks weren't caused by it, without having tested that; asked,
    it corrected itself. They weren't, but the assistant had to find out: a report's claims are
    checked, never taken as they are. A second: 0049's script (`Software/addrobot.py`), its design
    settled first as a step of its own so the whole script went over in one piece: done at the
    first try and right when checked (45 tests, the files it touched, nothing written to the
    repository), its report accurate, its guesses listed. The check took a few runs, the brief
    a paragraph: this one saved more than it cost. Two of two right first time so far.
  - [x] **Sizing settled steps** (2026-11-24, the maintainer agreed): a rule in `README.md` here,
    from the first hand-over costing about as much to brief and check as it saved: split the
    judgement off first, one bigger settled step over several small ones (up to about one new file
    and its test), a proposal's settled steps handed over together, never settled just to hand it
    over. A working guess, to be changed as the count grows.
- [ ] **Keep it or drop it,** from that count: *the maintainer's*.

## Why it's worth it

Planned work gets done for less, and faster, because settled steps with separate files can run
side by side. Writing the done-test down helps every contributor, not just a model: it's what
*done* means, in the step, before anyone starts. It fits how the project already works: the
thinking happens in Discussing, and `check_all.py` is the judge of whether it's right.

## What it would change

- `0000-template.md`: **The work** section added, with the three marks, *Touches:* and
  *Done when:*. `README.md` here: a paragraph on the marks.
- `.claude/agents/settled-step.md` (new): the agent, its model and its instructions; `.claude/` is
  already in `.gitignore`'s allow-list, so it's public.
- `Development/README.md`: which model does settled steps, and that it's the only place that says so.
- `../../CLAUDE.md`: a line that settled steps go to the agent.
- Existing Accepted proposals are marked **as each is next worked on**, not all at once; an
  unmarked step is done the usual way.
- **Safety:** a step touching the hazard log, power, movement or a status word (robot-tested) is
  never settled: it needs judgement, however clear it looks.

## How we'd know it works

- PC-tested: 0049's settled steps done by the agent pass `check_all.py` and the stronger model's
  check at the first or second try; record how many came back.
- It's worth keeping if those steps took less (time and cost) than doing them the usual way, and
  no more fixing afterwards. If most come back, the steps weren't really settled, or the model is
  too weak for this project: change the agent's model, or drop it.

## Other ways

- **Doing nothing:** simplest; every step costs the strongest model's rate.
- **Name a model per step:** clearer at a glance, but out of date within months.
- **Let the stronger model decide each time, with nothing written down:** works, but the step's
  done-test stays in someone's head, and nobody else can pick the step up.
- **A cheaper model for everything:** fine for small edits, but this project's exact words and
  safety rules need judgement more often than it looks.

## Open questions

None left (answered 2026-11-24, below).

- ~~Is the done-test always `check_all.py`?~~ Always that, and a step's own test as well.
- ~~Side by side, or one at a time?~~ One at a time first.
- ~~Mark the existing Accepted proposals now?~~ As each is worked on.

## Discussion

- 2026-11-24, the maintainer: asked whether it's worth building into proposals for different AI
  models to do some of the work: a cheaper model for work that's planned.
- 2026-11-24, Claude: written as above. The point is the step written so it can be done alone; the
  model is a setting in one place.
- 2026-11-24, the maintainer, on the open questions: `check_all.py` and a step's own test; one
  step at a time first; existing proposals marked as each is worked on. Still Discussing.
- 2026-11-24, the maintainer: **Accepted**, in the order under **The work**. No decision record:
  dropping it is the last step's choice, and costs only the agent's file and the marks.
