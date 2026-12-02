# 0099: Tests on test robots only; each robot's checks in the Control Room

| | |
|---|---|
| **Status** | Done 2026-12-01 (accepted by the maintainer the same day; before the first commit; every step done and proved on copies of the project) |
| **Opened** | 2026-12-01 |
| **Robots** | Any (every robot, and the demo robots) |
| **Area** | The project (`../Testing.md`, `../check_all.py`) and the Control Room (a robot's checks, the Roost) |
| **Issue** | (none yet) |

## The problem

`check_all.py` tests the engines on the robots themselves: the RoboNova, the Thor, the Moveo, the
Baja King, the Spider and the demo robots. Those robots change through the Control Room (a
variant, an add-on, a measurement, a stage note), so a change made in the app, which is how the
software is meant to be used, makes the developers' check fail although no code is wrong. Today,
for example, `test_robots.py` pins the RoboNova's Current as talking back through its Bluetooth
module and `test_weights.py` pins each of its variants' weights with the dart launcher, both
true when written and both a click away from being false; and the check fails on 2026-12-01
because the robots' saved results are stale (*Saved simulation results up to date*), which is
news about the robots, not about the code. The other way round is worse: what a robot's checks
find (a move the balance check flags, a variant whose channels don't fit its controller, results
gone stale, a generated program out of date) shows only as a line in a terminal, to a developer,
when it's the robot's owner who needs it, in the app, with what it stops.

## The idea

Two kinds of test, kept apart:

1. **Tests of the software, on test robots.** Everything `check_all.py` runs uses **test robots**:
   frozen robots kept with the tests, one or more for each kind (humanoid, arm, car, quadcopter,
   hexapod), never listed on the Roost and never changed by the Control Room, registered for a
   test only, as the test RoboNova and the test robot already are (`Software/Mapping/test_nova/`,
   `test_robot/`, `robots.TEST_ROBOTS`, proposal 0089). A change in the app can then never make the
   check fail, and a failing check always means the code (or a test robot) is wrong.
   `check_all.py` enforces it: a test that opens a robot in a `<Kind>/<Name>/` folder fails.
2. **Each robot's checks, in the Control Room.** What's tested on a particular robot today becomes
   that robot's **checks**, run by the Control Room and shown on its project page (a **Checks**
   section, or a tab under the robot: open question 3), for each variant:

   - each check: **passed**, **failed** (and why, in words), or **not run yet**; the fast ones
     run when the page opens and after each save, the slow ones (a simulator run, the move check)
     go on the Experiments queue, never run straight away (Decision 0019);
   - **when it started failing**: the date, and the save or change since its last pass (an
     add-on fitted, a measurement accepted, a file changed), kept in a record out of git;
   - **what it stops**: each check says what depends on it, and the page shows it: which stages
     can't pass (their Sim readiness, Decision 0042), which moves mapping leaves out (the physics
     check's refused moves, Decision 0047), which arena tables and physics results are stale,
     which programs can't be made; and the other way, what each stage or arena run is waiting on;
   - **a summary on the Roost**: a mark on the robot's box when a check fails, opening its checks.

   Which checks a robot has follows from its kind and what it has (a robot with a move library
   gets the library checks; one with roboBASIC programs gets theirs), plus any of its own, in its
   folder, reached through its `robot.json`.

Where today's tests go, by what they test:

| Today | What it tests | Goes to |
|---|---|---|
| Engine tests reading a robot as sample data (`test_serve.py`, `test_robots.py`, `test_weights.py`, `test_batch.py`, `test_ports.py`, `test_body.py`, `test_freshness.py`, `test_block_urdf.py`, `test_arm_moves.py`, `test_app.py`, `test_programs.py`, `test_firmware.py`, the physics tests, the links' tests) | The engines | `check_all.py`, on the test robots |
| `check_all.py`'s checks of the RoboNova's files: its generated programs up to date, its programs strict (only library moves), no dart in an automatic program, the trigger only in dart moves, each variant's moves, Owner-Safe-Start unchanged, the library's statuses, the simulator run on gyros-head | That robot as it is now | The RoboNova's checks, in the Control Room |
| *Saved simulation results up to date*, *Not simulated* | Every robot's results as they are now | Each robot's checks (stale results, with Rerun) |
| A robot's own tests of its own code (`test_robot_program.py`, `test_probe.py`, `test_routines.py`, `test_builds.py`, `test_car_driver.py`) | Code in the robot's folder | Open question 2 |

## Why it's worth it

- The check means one thing again: the code is right. Nobody (a person or an AI assistant) has to
  change a test because the maintainer fitted a grip, or decide whether a failure is a bug or news.
- The robot's owner sees, in the app, what works and what doesn't on their robot, since when, and
  what it holds back, at every stage (`../../Mission/`): stages 1 to 16 already wait on Sim
  readiness, and this says why a stage, a move or a map is held.
- A new robot, made from its kind's example (Decision 0043, proposal 0049), gets its checks with
  no test written for it, which no hand-written test in `check_all.py` could give it.

## What it would change

- **Shared or a robot's?** The test robots, the checks engine, every check that applies to more
  than one robot, and the page are in `Software/`. A check particular to one robot (the RoboNova's
  Owner-Safe-Start, its dart rules) is in its folder, named in its `robot.json`.
- **New:** the test robots (`Software/Testbots/<kind>/`, with `test_nova/` and `test_robot/` moved
  in, or left where they are: open question 1); a checks engine (`Software/checks.py`: each
  check's name, which robots and variants it applies to, fast or slow, what depends on it, and its
  run); a record of each robot's checks, out of git (`out/checks/`); the Checks section or tab and
  the Roost's mark (`Software/Control-Room/js/`), a `serve.py` route to run the fast ones.
- **Changed:** `check_all.py` (the robot checks moved out; a check that no test opens a real or
  demo robot), every test listed above, `../Testing.md` (two kinds of test; the table of what
  `check_all.py` checks), `CLAUDE.md` (before saying a change is done: the check, and the robot's
  checks if the change was to a robot), `../../Product/Features.md` and `../../Product/Site-Map.md`.
- **Decisions it touches:** 0019 (experiments scheduled: the slow checks go on the queue), 0035
  (the demo robots are robot-tested: they're changeable too, so they leave the tests like the
  rest), 0042 (a stage passes when its Sim readiness does: checks feed it), 0044 (results go stale
  with their variants' add-ons), 0047 (physics before the arena). Possibly a new decision: the
  developers' check never reads a robot the app can change.
- **Safety:** none. No hardware or movement; the checks only read files and run the simulator.
- **Licences:** nothing from anyone else.

## How we'd know it works

- PC-tested: with every robot folder renamed away for the length of a run, `check_all.py` passes
  (it needs only the test robots); the guard check fails a test that opens `Humanoid/RoboNova1`.
- PC-tested: the checks engine on a test robot made to fail (a move flagged, a channel the
  controller hasn't got): the check fails, the record has the date and the change, and the
  impact lists the stage, the moves and the tables it stops.
- In the Control Room: changing the RoboNova's Current in the app leaves `check_all.py` passing and
  shows any of its checks that now fail, on its page and the Roost, with what they hold back.

## Other ways

- **Leave the tests on the robots, update them as the robots change:** the cost of today, paid at
  every change in the app, and the robot's owner still sees nothing.
- **Freeze the real robots** (or snapshot them for the tests): they're the user's, and the app's
  whole point is changing them.
- **Run the robot checks from `check_all.py` as warnings, not failures:** keeps a developer
  informed, but the owner still doesn't see them in the app. It could be added as well (open
  question 4).
- **pytest** ([0035](0035-pytest-if-it-pays.md)) is about how the tests are written, not which
  robot they run on; if it's ever adopted, its results could feed the same page.

## Open questions

All answered by the maintainer, 2026-12-01:

1. **Test robots:** one per kind, copied once from the kind's demo robot and frozen, no more;
   `test_nova/` and `test_robot/` move into one folder with them. What they don't cover goes
   untested by `check_all.py` for now.
2. **A robot's own code** (its roboBASIC programs' logic, its probe, the car's driver) becomes
   that robot's checks, so `check_all.py` reads nothing in a real robot's folder.
3. **Where the checks show:** both, a summary on the project page beside the stages (what fails
   and what it holds back) and the detail on a Checks tab under the robot (in the Site Map).
4. **`check_all.py` doesn't list the robots' checks** (no `--robots`): they show in the Control
   Room only.
5. **When the fast checks run:** on opening the page, after each save in the app, and when a file
   in the robot's folder changes outside the app (by hand or by git).

## The work

Written 2026-12-01 from the maintainer's answers; marks as in the proposals' README. Each step leaves
`check_all.py` passing. Back up the project's files before each step (phase 0: no commit yet).

1. [x] **The test robots:** `Software/Testbots/<kind>/` for humanoid, arm, car, quadcopter and hexapod,
   each copied once from its kind's demo robot and frozen (never on the Roost, never changed by the
   Control Room); `Software/Mapping/test_nova/` and `test_robot/` moved in beside them; `robots.TEST_ROBOTS`
   and `testbots.py` reading the new folder. *Needs judgement* (what a frozen copy keeps).
   Done 2026-12-01: `Software/Testbots/` (humanoid, arm, car, quadcopter, hexapod: the example robots frozen, their generated files made again; `test_nova` with its own frozen robot.json, profile, variants, URDF and meshes, library, joint map, body drawings, wiring, firmware, gamepad file and add-ons; `test_robot` moved in), `testbots.register()`, `KINDS`, `nomodel()` (a robot with no physics model, made in `out/` when a test needs one); the old `test_nova` to the Recycle Bin.
2. [x] **The engine tests onto them**, a few files at a time (the table above: `test_serve.py`,
   `test_robots.py`, `test_weights.py`, `test_batch.py`, `test_ports.py`, `test_body.py`, `test_freshness.py`,
   `test_block_urdf.py`, `test_arm_moves.py`, `test_app.py`, `test_programs.py`, `test_firmware.py`, the physics
   and links tests): each reads a test robot, never a `<Kind>/<Name>/` folder. What a test robot can't
   cover goes untested by `check_all.py` (answer 1). *Needs judgement.*
   Done 2026-12-01 for every engine test but seven (step 5): each registers the test robots and opens them by name; the engines' default robots looked up when called (`flight.py`, `drive.py`, `arm_physics.py`), `serve.py`'s profile lookups take test robots (`profile_entries`), `profiles.entries()` offers only theirs under the guard, `test_app.py` builds the test robots' fits (`make_fits.build()`), `test_addrobot.py` puts test robots at the demo places. What the test robots don't cover went untested (answer 1): the 18-servo humanoid's own checks, the RoboNova's move-check table comparisons. `fits.json`'s check moved into `check_all.py`'s generated-file checks.
3. [x] **The guard:** while `check_all.py` runs its tests (only then: its generated-file checks keep reading the robots, the maintainer 2026-12-01), `Software/robots.py` refuses a real or demo
   robot's folder (an environment setting it sets), so a test that opens one fails, saying which.
   *Settled once step 2 is in.* Touches: `Software/robots.py`, `Development/check_all.py`. Done when:
   `check_all.py` passes, and a test made to open `Humanoid/RoboNova1` fails.
   Done 2026-12-01: `robots.GUARD` (`ROOST_TESTS_ONLY`): the real repository's robots aren't listed while it's set (a test's own copy of the repository is its own); `check_all.py` sets it for every test (`GUARDED_ENV`) but the timeline's (a generated file) and a robot's own tests, and, until step 5, seven that check robots no test robot stands for (`UNGUARDED`: programs, firmware, arm moves, robots, body, links, ports).
4. [x] **The checks engine:** `Software/checks.py`, each check's name, which robots and variants it
   applies to (by kind and what they have, plus a robot's own, named in its `robot.json`), fast or
   slow, what depends on it, and its run; the record out of git (`out/checks/`: passed, failed and
   why, since when, the change since its last pass). *Needs judgement.*
   Done 2026-12-01: `Software/checks.py` (`Check`: key, name, run, applies, slow, per_variant, stops, about; the shared
   checks by what a robot has, its own module, robot.json `paths.checks`, and its own code's tests, `"tests"`; the record in
   `out/checks/<Kind>--<Name>.json` with a snapshot of its folder at each pass, so a new failure names the files changed
   and what was saved; `impact()`, what the failing ones hold back; `queue_slow()` puts the slow ones on the queue, a new
   `"check"` kind that `batch.py start` runs, `batch.schedule_check`); `Software/test_checks.py` on a test robot made to fail.
5. [x] **The robots' checks moved out of `check_all.py`:** the RoboNova's (its programs up to date
   and strict, the dart rules, each variant's moves, Owner-Safe-Start unchanged, the library's
   statuses, the simulator on gyros-head), every robot's results up to date (with Rerun, on the
   queue), not simulated; a robot's own code's tests (answer 2: its programs' logic, its probe, the
   car's driver). *Needs judgement.*
   Done 2026-12-01: the RoboNova's own in `Humanoid/RoboNova1/Software/robot_checks.py` (programs strict, the two dart
   rules, every ESP32 sketch in its firmware record, Owner-Safe-Start and the simulator on gyros-head, both slow); its
   tests and the car's in their robot.json `"tests"` (`test_robot_program.py` slow); results up to date, sensors simulated,
   the library's variants and statuses, firmware, programs, arm moves and the moves mapping may use (per variant) shared in
   `checks.py`. The seven parked tests split: `test_ports.py`, `test_firmware.py`, `test_programs.py` (the test RoboNova got a
   few of the RoboNova's programs), `test_arm_moves.py`, `test_body.py`, `test_links.py`, `test_robots.py` run on the test robots;
   the Thor's G-code against Asgard's is its own test (`Arm/Thor/test_thor_gcode.py`); what only a real robot showed (the
   Moveo's and Spider's and Baja King's channels, the arms' dialects) went untested (answer 1) or is in its checks.
   `UNGUARDED` holds only the timeline's test; `check_all.py` lost nine checks to the robots'.
6. [x] **In the Control Room:** a `serve.py` route running the fast checks; a summary on the project
   page beside the stages (what fails and what it holds back) and the detail on a **Checks** tab
   under the robot (answer 3); a mark on the Roost's box; the fast checks run on opening the page,
   after each save, and when a file in the robot's folder changes (answer 5); the slow ones
   queued, never run straight away (Decision 0019). *Needs judgement.*
   Done 2026-12-01: `GET /api/checks` (runs the fast ones first when a file in its folder changed since they last ran,
   or `run=1`), `GET /api/checks/all` (the records only), `POST /api/checks/queue`; a save in the app is noted against its
   robot (`note_save`) as the change; `js/checks.js` (the Checks tab, the summary under the stages on the project page,
   asking again every 15 s while either is open), the ✗ mark on the Roost's box opening the tab (`home.js`).
7. [x] **Tried in the browser pane, then the docs:** `Development/Testing.md` (two kinds of test),
   `CLAUDE.md` (the robot's checks after a change to a robot), Features, the Site map (the Checks
   tab), and a decision record (the developers' check never reads a robot the app can change).
   *Needs judgement.*
   Done 2026-12-01: tried on port 8771 (the RoboNova's tab: 16 pass, 2 fail, 3 slow queued with Queue; the summary on its
   project page; the Roost's ✗ 2 opening its checks; 375 px wide); `../Testing.md` (two kinds of test), `CLAUDE.md`,
   Features, the Site map (the Checks tab), the Control Room's and `Software/`'s READMEs, and
   [Decision 0050](../Decisions/0050-the-developers-check-never-reads-a-robot-the-app-can-change.md) (Accepted by the maintainer 2026-12-01).
8. [x] **Proved:** every robot folder renamed away for one run, `check_all.py` still passes; then
   changing the RoboNova's Current in the app leaves it passing and shows the robot's failing checks
   and what they hold back. *Needs judgement* (renaming folders: done on a copy, never the real ones).
   Tried 2026-12-01 on copies of the project's files (never the real folders), half proved, stopped for the maintainer:
   - **Changing the RoboNova's Current in the app** (the grips taken off through serve.py's own save): its checks went from
     1 failing to 6 (its drawings, its library's variants, the moves mapping may use on each variant, saved results), each
     with "saved in the app: a variant (current); changed in its folder: variants.json" and the stages it holds back;
     `check_all.py` on that copy then failed only on what a copy hasn't got (the out-of-git player data, Third-Party pictures).
     That run found two more of `check_all.py`'s checks reading the robots, *Stages, variants and add-ons* and *Body
     diagrams*: each robot's part moved to its checks (`variants`, `body`; a demo robot still needs a drawing),
     `check_all.py` keeps the shared add-ons, the stages' actions and roost.json; and a RoboNova-code part of
     `test_freshness.py` moved to its own test (`test_bas_moves_sections.py`).
   - **Every robot folder renamed away:** every guarded Python test passes but `test_ai_guard.py` (it checks its
     generated-file patterns against the robots' folders); **8 JavaScript tests still read the robots' files from disk**
     (`test_breakdown.js`, `test_home.mjs`, `test_bodyview.mjs`, `test_told.mjs`, `test_readiness.mjs`, `test_measure.mjs`,
     `test_leaves.mjs`, `test_signoff.mjs`: the guard is Python's only); the generated-file checks fail, as decided, and
     the timeline's test with them. **For the maintainer:** whether the JavaScript tests move onto the test robots (a
     step 9, like step 2) and `test_ai_guard.py`'s pattern check counts as a generated-file check.
     The maintainer, 2026-12-01: yes, step 9; and `test_ai_guard.py`'s pattern check stays, a generated-file check (it
     reads the robots' folders only to see the guard's list still names real files), with its player-data pattern fixed:
     marked `"local": true` in `Development/generated.json` (kept out of git, so a fresh clone or CI has none yet), and
     the test checks a local pattern's files really are out of git. Proved on a fresh copy (no player data): 28 of 28.
9. [x] **The JavaScript tests onto the test robots**, as step 2 did for the Python ones (the maintainer, 2026-12-01):
   `test_breakdown.js`, `test_home.mjs`, `test_bodyview.mjs`, `test_told.mjs`, `test_readiness.mjs`, `test_measure.mjs`,
   `test_leaves.mjs` and `test_signoff.mjs` each read a test robot (`Software/Testbots/`), never a `<Kind>/<Name>/` folder;
   what only a real robot has goes untested by `check_all.py` (answer 1) or into its checks. Then step 8's run again on a
   copy with every robot folder renamed away. *Needs judgement.*
   Done 2026-12-01: each reads `Software/Testbots/` (the test RoboNova got its filming sessions' timelines,
   `Mission/sessions-built.json`, for `test_breakdown.js`); `test_home.mjs` reads a made-up proposals list and made-up
   fits, `test_readiness.mjs` a made-up "drawing only" robot from the test hexapod in the Spider's place and each fit
   given; `test_leaves.mjs`'s gate runs on the test robots only (a real robot's stages are held by its done button).
   Run again on a copy with every robot folder renamed away: every JavaScript test passes, and every Python test but the
   timeline's and `test_ai_guard.py`'s pattern check, both generated-file checks (the maintainer, 2026-12-01). Step 8 proved.

## Discussion

- 2026-12-01, the maintainer: no test in `check_all.py` should use a robot that can be changed
  through the Control Room; they should all run on a generic robot (or more than one). The tests
  now run on each robot should run, as fits each, in the Control Room, so the user sees what
  passes and what fails, and when it fails what that does to mapping and the rest. No existing
  proposal was about this (0035 is only whether to use pytest), so it's a new one.
- 2026-12-01, the maintainer: accepted, to be done before the first commit so the check passes
  however the robots stand; the five open questions answered (above). **The work** is written
  next, before anything is built.
- 2026-12-01, the maintainer: `check_all.py`'s generated-file checks stay in it (the README's robot table, the
  robot and arena indexes, `fits.json`, the block URDFs and basic move libraries, the RoboNova's generated
  programs): they read the robots only to compare those files with what they're made from, never to test the
  software, so the guard applies to the tests alone. Step 1 done the same day: `Software/Testbots/`.
