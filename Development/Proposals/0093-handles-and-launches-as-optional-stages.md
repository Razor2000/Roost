# 0093: Handles things and Launches things, two stages a variant does only if it can

| | |
|---|---|
| **Status** | Accepted (by the maintainer 2026-12-01; lands with 0095 before the first commit, the stage numbers changed once; Done 2026-12-02: built 2026-12-01, PC-tested; the Hazard Log's lines written with the maintainer's OK) |
| **Opened** | 2026-11-29 |
| **Robots** | Any (every robot and demo robot) |
| **Where** | On the PC |
| **Area** | The stages (`Software/stages.json`, `Software/robots.py`, `Software/addons.py`'s `stages_for`), the Control Room's project page and Home tab, each robot's `variants.json` notes |
| **Issue** | (none yet) |

## The problem

*Use it advanced* ends with one stage, **Handles things**: "It grips, carries, places or launches
something light, on a variant with a grip add-on". That one stage covers two different jobs:
- picking something up and putting it down (a grip);
- sending something at a target (the RoboNova's old dart launcher: hazard G1).

A robot can have one without the other. The RoboNova's Current had both until 2026-11-29, and now
has a grip on each hand and no launcher. The stage also shows for every variant, as if every robot
had to do it. Map and Find already work differently: they're greyed, with *needs Talks back*, for
a robot that can't talk back (proposal 0061).

## The idea

**Two stages in place of one, each greyed for a variant without the add-on it needs.** Both stay
at the end of *Use it advanced*:

| Stage | Test | Needs |
|---|---|---|
| **Handles things** (`handles`, as now) | It grips, carries and places something light, without a fall or a drop | an add-on that gives `grip` |
| **Launches things** (`launches`, new) | It aims and launches something light at a target, and hits it, set up as its hazard entry says, filmed (a dart, a ball; a quadcopter's drop or a car's catapult) | an add-on that gives `launches` (the dart launcher's `dart` becomes `launches`) |

- **`"needs"` takes what an add-on gives,** not only `talks_back`: `"needs": "grip"` greys the
  stage, with *needs a grip* on it, for a variant whose add-ons don't give a grip, as *needs Talks
  back* does for Map and Find. `talks_back` stays as it is.
- **A stage that can't be done doesn't count** (the maintainer, 2026-11-29): a greyed stage is left
  out of the variant's count altogether, out of both the stages done and the stages there are, so
  every stage it can do, done, is complete. It never holds up the next stage, and Hand over
  (*Described in ROS 2*, *Runs in ROS 2*) never needs it. Only `talks_back` matters to *Runs in
  ROS 2*, as now. This is the rule for every greyed stage, Map and Find included.
- **With a link, or without:** both stages have a to-do list for each case, as Power and Zero do.
  With a link, the Control Room sends the moves (*Connect*, then the move). Without one, a native
  program does it, started from the robot's remote and filmed (`actions_without`). So neither
  needs Talks back.
- **What redoes them:** an add-on that gives `grip` redoes Handles things (as now); one that gives
  `launches` redoes Launches things (`addons.stages_for`).
- **The count goes up by one:** Hand over moves back a place; stages 1 to 14 keep their numbers.
  With proposal 0095's stage too (after stage 7), there are 18, and every stage from 8 on moves one
  place (Map becomes 11), so the two land together and the numbers change once.
  The places that give the count change: `stages.json`'s comment, `CLAUDE.md`,
  `Development/Glossary.md` and the Home tab's text, with a dated line in the Decision 0033 and 0037
  records (not a rewrite).

## Why it's worth it

Each robot shows only the stages it can do, and finishing those is finishing. Gripping and
launching are each tested on their own terms. Launching gets a stage with its own test and its
hazard entry in view, instead of being a line inside another stage.

## What it would change

- `Software/stages.json`: Handles things' test reworded, Launches things added after it, both with
  `"needs"` and an `actions_without`.
- `Software/robots.py`: `NEEDS` accepts a gives word as well as `talks_back`; a variant's
  `can(need)` (its add-ons' gives); the done count leaves greyed stages out.
- `Software/addons.py`: `stages_for` and `GIVES` gain `launches`. The dart launcher's add-on gives
  `launches`, and the move library's `dart` needs become `launches` (`build_library.py`'s `NEEDS`,
  and the library's `needs` fields changed by a script on its text, not a rebuild: the library is
  kept as it is, see its README).
- The Control Room: `js/project.js`'s `needsTalk` becomes a general *needs*, worded for each need;
  `js/stages.js` and the Home tab count only the stages a variant can do.
- Each robot's `variants.json`: the dart launcher's half of any `handles` note moves to `launches`.
  The RoboNova's Current has no launcher now, so its Launches things is greyed.
- `Software/test_robots.py`: a grip redoes Handles things only, a launcher Launches things only, a
  stage needing `grip` is greyed for a variant without one, and a greyed stage isn't counted. The
  Control Room's page tests do the same for the greyed step and the count.
- `Product/Features.md` (the stages), `Development/Glossary.md` (the stage count).
- **Safety:** Launches things is hazard G1's (`Development/Hazard-Log.md`). The stage adds a line
  saying where it may be run (`dart_load` and `dart_fire` by hand only, never in an automatic
  program), and the hazard entry names the stage.

## How we'd know it works

PC-tested: `check_all.py` passes. On the RoboNova's page, Current shows Handles things as a step
and Launches things greyed (*needs a launcher*). Stock shows both greyed. Neither holds up Hand
over, and neither is in the count of what's left.

## Open questions

- None left: the name (*Launches things*) and how a greyed stage counts were answered on
  2026-11-29, and whether they need Talks back is answered by giving each a to-do list without a
  link (above), unless the maintainer would rather they need one.

## The work

Written 2026-12-01, for 0093 and [0095](0095-talks-to-the-control-room.md) together (one renumbering);
marks as in the proposals' README. Each step *Needs judgement*; none moves a robot. The Hazard Log's
lines (G1 naming Launches things, stage 8's first moves from the Control Room) are shown to the
maintainer before they're written.

1. [x] **`Software/stages.json`, 18 stages:** Talks to the Control Room (`talks`, `"needs":
   "talks_back"`) after Matches its simulation; Launches things (`launches`, `"needs": "launches"`)
   after Handles things (`"needs": "grip"`), each with a list with a link and one without; stages 2 to
   5's native lists the only ones; Matches its simulation's joint read-back moved to stage 8; the
   comments' numbers.
   Done 2026-12-01: Its moves and Matches its simulation native too (no Connect; the compare from the film).
2. [x] **The engines:** `robots.py`'s `NEEDS` takes a gives word; `Robot.can(need, variant)`; each
   stage row says why it can't be done (`"cant"`), `now()` passes it by; `addons.py`'s `GIVES` has
   `launches` for `dart`, and `stages_for` redoes `launches` for it and `talks` alone for a link (one
   that talks back or that the Control Room drives); the move library's `dart` needs made `launches`
   by a script on its text (`build_library.py`'s `NEEDS` too), the test RoboNova's copy with it.
   Done 2026-12-01: `Robot.can`, `Robot.counted`, `need_words`; a grip is also the body's own (a joint that grips, an
   arm's `"gripper"`: the Moveo's and the Thor's); the library's `"needs: dart"` reasons renamed with it.
3. [x] **The Control Room:** the project page greys any stage it can't do, saying what it needs, and
   leaves it out of where it is now; the Home tab's boxes and the README's robot table count only the
   stages a robot's main variant can do (`serve.py` says which, for the Home tab).
   Done 2026-12-01: `GET /api/greyed` (in `openapi.json`), `js/stages.js` `counted`; the hosted copy greys only by Talks back.
4. [x] **Each robot's notes:** the RoboNova's Current takes Probe.bas from Native program control
   to Talks to the Control Room (Native program control kept from Stock: the show-me probe); the
   demo robots marked on stage 8 as on the rest (Decision 0035).
   Done 2026-12-01; the RoboNova's stage table (`Mission/README.md`) renumbered with it.
5. [x] **Tests:** `test_robots.py` (the needs, what redoes each, the count, `now`), the Control Room's
   page tests (18 stages, the greyed step).
   Done 2026-12-01, with `test_serve.py`'s check of `/api/greyed`.
6. [x] **The words:** `CLAUDE.md`, `Development/Glossary.md`, `Product/Features.md`, the Home tab, the
   docs that give a stage's number; dated lines in Decisions 0033 and 0037; the Hazard Log's lines
   (the maintainer's OK first).
   The words done 2026-12-01 (proposals, decisions, the changelog and the timeline kept as history); the Hazard
   Log's lines (G1, M5, M6) written 2026-12-02 with the maintainer's OK.

## Discussion

- 2026-11-29: written at the maintainer's request, after the dart launcher and the Bluetooth module
  came off the RoboNova's Current. The maintainer: two stages, Handles things and the other one,
  optional at the end of *Use it advanced*, each needing what its add-on gives (like Map and Find
  needing Talks back). Neither affects *Runs in ROS 2*.
- 2026-11-29, the maintainer: **Launches things**, not Shoots things. A stage that isn't possible for
  a variant doesn't count towards its completion (the text above says so, for every greyed stage).
  Asked what "a live link" meant: the stages' *Connect* step, where the Control Room drives the robot
  over a link. The answer above (a to-do list with a link and one without) is the suggestion,
  pending the maintainer's word. Proposal 0095's stage for the link itself was written the same day.
- 2026-12-01, the maintainer: accepted as written, the to-do lists with and without a link
  included; built with 0095 before the first commit.
