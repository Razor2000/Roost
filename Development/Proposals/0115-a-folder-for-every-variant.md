# 0115: A folder for every variant, and a second robot of the same kind

| | |
|---|---|
| **Status** | Accepted (the maintainer, 2026-12-11: "Yes, build them", with 0117); built 2026-12-11, PC-tested; the second RoboNova through stage 1 as Stock is the maintainer's |
| **Opened** | 2026-12-07 |
| **Robots** | Any (the RoboNova first: a second one, built from spare parts) |
| **Area** | The project (`Software/robots.py`), the Control Room's Variants and Stages pages, each robot's folder |
| **Issue** | |

## The problem

The maintainer has built a second RoboNova from spare parts and wants to take it through the stages
as the stock RoboNova, without touching what the first one has recorded. Today that isn't safe:

- **A variant is a few lines in one file** (`variants.json`): its name, what it's made `from`, its
  add-ons and its notes on the stages. Everything else about a variant is somewhere else, or nowhere:
  its body drawing is a file beside the robot's (`body-current.json`); what was compiled and is on its
  controller is one record for the robot (`Software/roboBasic/compiled.json`, keyed by variant); the
  zeros read off its controller are in `robot.json` (`programming.zero_test.now`), so they're the
  robot's, not the variant's.
- **A variant keeps the notes of the one it was made from** on every stage its add-ons don't make it
  redo (`Robot.notes()`, Decision 0033). `current` is made from `stock` and has no note of its own on
  Zero, Calibrate, its moves and the stages after. So a result recorded on Stock by the second
  RoboNova would show on Current, the first one, as its own.
- **Stock's notes are the first robot's history** (Calibration.bas ran on it on 2026-11-12, as stock),
  so the second robot would start with them.

## The idea

**Every variant is a folder, Stock included, and a variant is the robot as it's fitted, including
which robot it is.** Inheritance stays: a variant has what the one it was made from has, unless its
own folder says otherwise.

```
Humanoid/RoboNova1/
  robot.json, body.json, ...          the robot: its body, moves, model, settings (as now)
  Variants/
    Stock/variant.json                as Hitec sold it (now: the second RoboNova)
    Current/variant.json              made from stock: the first RoboNova as it is now
    Current/body.json                 its drawing (today's body-current.json)
    Current/zeros.json                the zeros read off its controller
    Current/compiled.json             what was compiled for it and is on its controller
    Gyros-Head/variant.json           made from current: the next build
    RoboNova-1B/variant.json          made from stock: the second RoboNova, from its first sensor
```

- **`variant.json`** is today's entry in `variants.json` (name, about, `from`, add-ons, notes), moved
  as it is. The variant's id stays the same (`stock`, `current`, `gyros-head`), so the results
  tables, the simulator and the Control Room's links don't change; the folder's name is the id with
  capitals.
- **A variant's other files sit beside it:** its body drawing, its zeros, its compiled record, its
  measured values. **A file it hasn't got is the one it was made from's**, up the `from` line to
  Stock, then the robot's own (`robot.json`, `body.json`). Engines ask for a file by name and variant
  (`rb.path("body", variant)`) and get the nearest; none types a variant's path.
- **What's the robot's stays the robot's:** its body, its moves (one library for every variant, each
  move valid or not on each one, as now: proposal 0091), its model and its settings. A change to the
  joints the moves drive is still a new robot (Decision 0045); a variant still only adds parts.
- **`variants.json` keeps only what's about all of them** (the robot's weight, the move channels,
  which variant is the main one), or those move into `robot.json` and the file goes (open question 4).

**A second robot of the same kind** is then just a variant:

1. **While it's stock, it's Stock.** The second RoboNova goes through the stages as Stock, recording on
   Stock. The first RoboNova is Current; it was made from Stock, and nothing it has recorded is
   Stock's (see the first step below).
2. **Its first sensor makes it its own variant:** `RoboNova-1B`, made from Stock, its add-ons the
   sensor. It keeps Stock's notes on every stage the sensor doesn't make it redo, as Current does.
   Stock goes back to being the RoboNova as sold, ready for a third.
3. **A link isn't a sensor** (the maintainer, 2026-12-07): Stock may carry the Bluetooth module, so
   the second robot talks to the Control Room from stage 2 (proposals 0107 and 0109) and is still
   Stock. Open question 1.

**What's inherited is information, not stages** (the maintainer, 2026-12-10; proposal
[0117](0117-what-each-stage-collects.md) lists it). A variant's **stage statuses are its own**, never carried from
the one it was made from. Its **information** (the move library, the servo setup, the sensors it has, what it
draws, its zeros, its calibration) is the nearest variant's up the `from` line that has it, until its own stages
replace it. How far it's trusted depends on whose it is and **which robot** the variant is (`"unit"` in
`variant.json`): the design's information (the body drawing, the moves, the add-ons) is inherited as it is; a
robot's own (zeros, power, calibration, weight) is inherited as it is by a variant of the **same robot** (Current
from Stock), and as **documented**, "from RoboNova-1, not yet measured on this one", by a variant of **another**
(RoboNova-1B). The Model tab's Sim readiness says which.

## Why it's worth it

- The maintainer can take the second RoboNova through the stages now, as Stock, without changing a
  single status of the first.
- A variant's files are in one place: a person (or the Control Room) sees everything about the robot
  as fitted by opening its folder, and a new variant is a new folder, made from another.
- Two robots of one kind share everything that's the kind's (body, moves, model, add-ons, programs'
  sources) and keep apart what's each one's (zeros, records, what's on its controller).
- The moves are already shared across variants; this keeps them so: both RoboNovas run the same
  library, and each one's differences are its zeros on its own controller, not other moves.

## What it would change

- **Shared:** `Software/robots.py` reads the variants from `Variants/*/variant.json` and gives
  `path(name, variant)` the nearest file up the `from` line; stage statuses are each variant's own;
  each item of information found up the `from` line with its state, by proposal 0117's list. Whatever reads `variants.json` today (the list in
  `Software/`: `addons.py`, `addrobot.py`, `body.py`, `roost.py`, `Mapping/batch.py` and
  `run_sim.py`, `Simulation/physics/cells.py`, `Simulation/urdf/block_urdf.py`, the Control Room's
  `serve.py`, `home.js`, `experiments.js`, `js/model.js`, `js/robotvariants.js`, `js/stages.js`,
  `js/stagesedit.js`; `Development/check_all.py`, `make_robot_table.py`, `Timeline/make_timeline.py`)
  goes through `robots.py` instead. Saving a variant in the Control Room writes its folder; a new
  variant makes one. `addrobot.py` makes `Variants/Stock/` for a new robot.
- **Every robot's folder:** its `variants.json` split into `Variants/<Id>/variant.json` (a script, once,
  checked to give every variant the same notes and stages as before, as Decision 0043 checked).
- **The RoboNova's own part** (a proposal in its folder once this is accepted): `body-current.json`
  to `Variants/Current/body.json`; the zeros and the compiled record into each variant's folder; Stock's
  notes that are the first robot's history moved onto Current; RoboNova-1B made when its sensor goes on.
- **Generated files stay where they are for now** (`Programs/<variant>/`, the physics results): they're
  made per variant already, and moving them touches every program's path (open question 3).
- **Decisions:** 0033 (variants from add-ons) and 0045 (a body change is a new robot) stand. 0043 says
  a real robot's stock is what it is as sold; a link on Stock changes that, so a decision record if
  it's accepted. The Glossary's **Variant** gains "the robot as fitted, which robot included".
- **Pages:** the Variants page shows each variant's folder and which files are its own and which it
  has from another; `Product/Features.md` once built. No new page.
- **Safety:** none in the software. The second RoboNova is new hardware with spare-parts servos and
  pack: its own entry in the hazard log's review is the maintainer's, before it's switched on.

## How we'd know it works

- PC-tested: the split gives every robot's every variant the same notes, stages and add-ons as before
  (a test comparing `robots.py`'s answers before and after); a file a variant hasn't got comes from the
  one it was made from; a robot's own information from another robot shows as documented; no stage status is
  carried; `check_all.py` passes.
- The Control Room's Variants and Stages pages show the same as before, tried in the browser pane.
- Robot-tested is the maintainer's: the second RoboNova through stage 1 as Stock, and Current's
  stages unchanged afterwards.

## Other ways

- **A second robot folder** (`Humanoid/RoboNova1-B/`, made from the RoboNova): its own stages and
  files, but `made_from` is for a body change (Decision 0045), it carries only stages 1 and 2, and it
  would need its own move library or a way to borrow one. The maintainer chose variants.
- **A "unit" field on each variant**, everything else as now: smaller, but a variant's files stay spread
  over the robot's folder and Stock still can't hold two robots' records.
- **Do nothing and record the second robot nowhere:** its stages unrecorded, or recorded over the first's.

## Open questions

1. **The Bluetooth module on Stock:** fitted on Stock, so Stock talks back and stages 2 to 4 go by
   `Get-It-Working.bas` over the link? Then Stock is no longer as Hitec sold it (Decision 0043) and the
   rule is "a link isn't a sensor". Or Stock stays as sold and the second robot is RoboNova-1B from the
   Bluetooth module on. Recommended: on Stock, as the maintainer said.
2. **Settled by the maintainer, 2026-12-10:** no stage status is inherited, only information, by proposal
   0117's list (which is still to agree: its open questions).
3. **The generated programs:** stay in `Programs/<variant>/`, or into each variant's folder
   (`Variants/Current/Programs/`)? Recommended: stay, for now.
4. **`variants.json`:** keep it for what's about every variant (weight, move channels, main), or move
   those into `robot.json`? Recommended: into `robot.json`, so a robot has one settings file and one
   folder per variant.
5. **Stock's history:** the notes on Stock that are the first RoboNova's (Calibrate, 2026-11-12) move
   onto Current before the second robot starts? Recommended: yes, so Stock starts clean.
6. **Two robots on at once:** the Control Room talks to one variant at a time today; is that enough, or
   should two Control pages each hold their own link? Recommended: one at a time for now.

## The format (settled 2026-12-11)

The open questions answered as recommended (the maintainer accepted the proposal with them): 1, the Bluetooth
module may be on Stock; 2, settled by 0117; 3, the generated programs stay in `Programs/<variant>/`; 4, what's
about every variant moves into `robot.json`; 5, Stock's notes that are the first RoboNova's history move onto
Current; 6, one variant connected at a time.

- **`<robot>/Variants/<Folder>/variant.json`**, one a variant: `{"name", "about", "from", "unit", "addons",
  "notes", ...}`, the fields of its old entry in `variants.json` as they were. Its id is the folder's name in
  small letters (`Stock` is `stock`, `Gyros-Head` is `gyros-head`, `RoboNova-1B` is `robonova-1b`); a new
  variant's folder is its id with a capital after each `-` and at the start.
- **`robot.json` `"variants"`:** what's about all of them, `{"about", "mass_g", "move_channels", "main",
  "order"}` (`"order"`: the ids, Stock first, as `variants.json` listed them); `"paths": {"variants": "Variants"}`.
  `variants.json` goes.
- **`"unit"`:** which physical robot the variant is, a name (`"RoboNova-1"`, `"RoboNova-1B"`). Left out, it's the
  unit of the variant it's made from; a variant made from none, with none, is the robot's only one. Two variants
  with the same unit are one robot as fitted at two times; with different units, two robots.
- **A variant's own files** sit in its folder: `body.json` (its drawing: the old `"body"` field's file),
  `zeros.json`, `compiled.json`, and any other item of information proposal 0117 lists. An engine asks
  `rb.variant_file(item, variant)` and gets the nearest up the `from` line, then the robot's own, with where it
  came from and whether that's the same unit.
- **Saved results' fingerprints** name `<robot>/Variants/<Folder>/variant.json#addons` (were
  `variants.json#variants.<id>.addons`): every saved result is out of date once, until the queue is run.
- **In memory nothing changes for a reader:** `robots.py`'s `file()` still gives `{"about", "mass_g",
  "move_channels", "main", "variants": {id: {...}}}`, made from the folders, and `save_file()` writes it back to
  them; nothing else reads or writes a variant's files.

## The work

Accepted 2026-12-11. In order:

- [x] **The format:** `variant.json`'s fields (`unit` among them), the files a variant may hold and how each
  is found up the `from` line, by proposal 0117's list (agreed first). *Needs judgement.*
- [x] **`robots.py` reads the folders**, with a test that every robot's variants give the same notes,
  stages and add-ons as before. *Needs judgement.*
- [x] **Every reader through `robots.py`;** the Control Room saving a variant to its folder;
  `addrobot.py` making `Variants/Stock/`. *Needs judgement.*
- [x] **Every robot's `variants.json` split** by a script, run once, and the check. *Needs judgement.*
- [x] **The RoboNova's part:** its proposal, in its folder (RoboNova proposal 0118, built 2026-12-11). *Needs judgement.*
- [ ] **The second RoboNova through stage 1 as Stock.** *The maintainer's.*

## Discussion

- 2026-12-07, the maintainer: each variant gets its own folder and config files, Stock included, with
  inheritance kept, so a stock RoboNova can be tested and becomes its own variant at its first sensor.
  The second RoboNova is Stock now (especially with the Bluetooth module on Stock), and becomes
  RoboNova-1B when it gets its first sensor.
- 2026-12-10, the maintainer: build the variant folders now; it's not the steps that are inherited, it's the
  information (move library, servo setup, sensors available, power usage), so first agree the full list of
  stages, what checks each has and what Sim readiness each collects and signs off: proposal 0117. The `per_robot`
  marks are dropped for that.
