# 0052: Managing a robot's variants: change, take out, and a Variants page

| | |
|---|---|
| **Status** | Done (Decision [0038](../Decisions/0038-roost-json-over-the-folders.md); `CHANGELOG.md` 2026-11-24; PC-tested) |
| **Opened** | 2026-11-24 |
| **Robots** | Any (every robot and demo robot) |
| **Area** | Control Room: a robot's project page, a new **Variants** page under it, the Roost's ＋ box; `serve.py`'s `/api/variant` and `/api/roost`; `Software/roost.py`, `roost.json` |
| **Issue** | (none yet) |

Builds on [0047](0047-the-roost-and-a-page-per-robot.md) (the project page) and
[0048](0048-variants-from-add-ons.md) (variants made from add-ons, and **＋ New variant from this
one**).

## The problem

A variant can be made from the project page, but never changed or removed there: a wrong name, an
add-on set up wrongly or a variant tried and dropped means editing `variants.json` by hand, and
knowing that the variants made from it keep its notes, that the main one can't go, and so on.
Nothing shows a robot's variants together either: the project page has a picker, one variant at a
time, so the family tree (stock → sonar → sonar + compass) that 0048 promised isn't drawn anywhere.
And a robot can't be taken out of the Roost at all.

## The idea

**Nothing is deleted** (Decision 0038). What the Roost shows is `roost.json`, at the top of the
repository, over what's in the folders: a robot or a variant **taken out** is listed there with the
date, its files kept as they are, and **put back** by taking it off the list.

### On the project page, beside the variant picker

```
Variant [Sonar ▾]  ✎  ＋ New variant from this one  Take out   All variants ›
```

- **✎ Change this variant:** the same dialog as ＋ New variant, filled in: its name, what it's about,
  its add-ons ticked with their settings. **Check** says what it would redo now; **Save** writes it.
  Its id doesn't change (links and the simulator's names use it). **Stock** keeps its add-ons (it's
  the robot as bought or first built), and so does a variant the move library or the simulator
  stands for (`build`, `sim`); their name and about can change. *(Changed 2026-12-01 by 0087, built as 0080's D3: Stock and these can change their add-ons too, with a warning naming what goes out of date, which is queued again on Save.)*
- **Take out** (of the Roost): out of the picker; its notes stay in the variants file. **Refused**,
  the button saying why, for: stock; the main variant (make another main first); one a variant still
  in the Roost was made from (take that one out first).
- **All variants ›** opens the Variants page.
- **Take it out of the Roost** (the robot, under its links): its folder is kept; the page then says
  it's out, with **Put it back in the Roost**.

### The Variants page (`#robot/<Kind>/<Name>/variants`)

A page under the robot like its others (the robot bar's **Variants**), with the breadcrumb ⌂ ›
RoboNova-1 › Variants. Its variants as a **family tree**, each indented under the one it was made from:

```
Stock ★          nothing added                     every stage is its own    now: 1. Bring-up   Open ✎ ★ ＋ Take out
└ As found       + Bluetooth, + speech, ...        every stage (big change)  now: 1. Bring-up   Open ✎ ★ ＋ Take out
  └ Sonar        + MaxSonar-EZ1                    Bring-up, Power, ...      now: 1. Bring-up   Open ✎ ★ ＋ Take out
```

- Each row: its name and id, **★** on the main one, what it adds to its parent (dropped ones struck
  through), what it redoes, where it is **now**, and how many stages it's robot-tested on itself.
- Each row's buttons: **Open** (its project page on that variant), **✎**, **★ Make main** (the variant
  the Roost shows), **＋** (a new variant from it), **Take out**.
- Below, **Out of the Roost**: the variants taken out, greyed, each with **Put back** (refused while
  the one it was made from is out).

### The Roost's ＋ box

Instead of a link to proposal 0002, the empty box opens a panel of **what's here and not in the
Roost**: robots taken out (each with **Put it back**), folders under a kind with no `robot.json` yet
(`Hexapod/Spider`, `Flying/Weather-Balloon`), and every kind with how many robots it has and its demo
robot to start from; then how a robot is added (0002).

### Underneath

- `Software/roost.py`: `roost.json`'s two lists (`robots_removed`, `variants_removed`), taking out and
  putting back with the rules above, `not_added`, and `problems` for `check_all.py`.
- `serve.py`: `POST /api/variant?robot=…&edit=<id>` (change one; `dry=1` checks it),
  `POST /api/variant/main?robot=…&id=…`, `GET /api/roost` (what's not in the Roost) and
  `POST /api/roost` ({robot, variant, removed}); `/api/robot` adds each variant's `now`, `removed` and
  `cant` (why it can't be taken out). In `openapi.json`.
- The hosted copy reads `roost.json` too (the Roost and the picker leave out what's out) but can't
  write: no buttons, the Variants page shows the tree only.

## Why it's worth it

Variants are meant to be tried (two sonars or four?), so dropping one, renaming it or changing its
settings should be as easy as making it, and safe: nothing a click does loses a robot-tested note. The
tree shows a robot's hardware history at a glance.

## What it would change

- **Shared or a robot's?** All shared (`Software/roost.py`, `Software/Control-Room/`); each robot's
  `variants.json` is what a change or a new main writes, reached through its `robot.json`; taking out
  writes only `roost.json`.
- **Pages:** a new page under a robot (Variants), buttons on the project page, the Roost's ＋ panel:
  `Product/Site-Map.md`, `Product/Features.md`, the Control Room README, `openapi.json`.
- **Decisions read first:** 0033 (variants from add-ons), 0034 (the Roost and a page per robot),
  0036 (few variants per robot), 0035 (demo robots robot-tested). New: 0038.
- **Safety:** no new hardware.

## How we'd know it works

- `Software/test_roost.py`: taking out and putting back write only `roost.json`; stock, the main one
  and a parent can't go; a child of one that's out can't come back first; `not_added`; the check.
- `test_serve.py`: a change keeps the variant's id, from and notes; stock's add-ons can't change;
  make main; out of the Roost and back through `roost_post`.
- PC-tested in the browser pane: change, make main, take out and put back on a demo robot's variant
  (put back after), the tree for the RoboNova, the ＋ panel, at phone width too.

## Other ways

- **Delete, the old file to the Recycle Bin** (the first draft): the maintainer chose not to delete
  any files (Decision 0038).
- **Take out a parent and re-parent its children:** they'd silently start keeping different notes
  (their grandparent's); refusing is clearer.
- **Rename a variant's id too:** it's used by the simulator's names, sessions and links; a new
  variant from it and taking the old one out does the same, visibly.

## Open questions

- None left (2026-11-24).

## Discussion

- 2026-11-24, the maintainer: more robot management on the robot's page (edit or delete the
  current variant), and a variant management page under the robot's page.
- 2026-11-24, the maintainer: Accepted. Don't delete any files: have a Roost config file that
  overrides what's in the folders; and when adding a new robot, say which folders and kinds exist
  and haven't been added yet. Decision 0038.
- 2026-11-24: built (PC-tested in the browser pane).
- 2026-11-28: [0087](0087-what-a-variant-has-room-for.md) (Discussing) would let Stock, and a variant
  the move library or the simulator stands for, change their add-ons with a warning of what goes stale,
  in place of keeping them fixed. This page's rule stands until 0087 is accepted.
