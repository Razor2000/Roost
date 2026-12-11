# Decisions

Why the project is the way it is: one short record per real decision, so nobody (person or
AI assistant) re-argues a settled question, or undoes it without knowing why. Each says
what is true now.

**When to write one:** a choice between real alternatives that would be costly to reverse,
or that someone is likely to question later. Number them in order; never renumber.
**Changing a decision:** write a new record that supersedes the old one, and mark the old
one "Superseded by NNNN". Don't edit history.

| # | Decision | Date | Status |
|---|---|---|---|
| [0001](0001-mission.md) | The project is a filmed mission: one set of software for every home robot, RoboNova first | 2026-11-11 | Accepted |
| [0002](0002-move-library.md) | Every robot move comes from one balance-checked library; programs are generated | 2026-11-11 | Accepted |
| [0003](0003-robot-agnostic-stdlib-core.md) | A standard-library Python core, with robots described by profiles | 2026-11-12 | Accepted |
| [0004](0004-no-firmware-reflash.md) | Keep the RoboNova controller's firmware 2.7; never reflash | 2026-11-09 | Accepted |
| [0005](0005-owner-safe-start-switch.md) | Owner-Safe-Start calls the library only where nothing is lost | 2026-11-12 | Accepted |
| [0006](0006-explorer-stages-7-9.md) | The explorer stays simple without a scanning sensor (stages 7-9); look-around optional | 2026-11-12 | Accepted |
| [0007](0007-control-room.md) | The Control Room is a browser app, not an Android app | 2026-11-14 | Accepted |
| [0008](0008-ros2-at-stage-13.md) | ROS 2 joins at stage 13, through a bridge | 2026-11-13 | Accepted |
| [0009](0009-capacitor-in-lead.md) | The RoboNova's power capacitor is soldered into the robot lead | 2026-11-13 | Accepted |
| [0010](0010-overview-video.md) | The overview video: real footage first, simulation from step 2; Piper voice, CC BY music | 2026-11-14 | Accepted |
| [0011](0011-development-standards.md) | Written standards, minimum testing and one check script | 2026-11-14 | Accepted |
| [0012](0012-dart-moves-and-naming.md) | The dart launcher's own moves, and one name for it | 2026-11-14 | Accepted |
| [0013](0013-route-mode.md) | Route and find mode: reach the arena's points, then explore | 2026-11-14 | Accepted |
| [0014](0014-robot-builds.md) | Robot builds: which moves suit which add-ons | 2026-11-14 | Accepted; partly replaced by 0033 |
| [0015](0015-physics-simulation.md) | A physics simulation, calibrated on moves known to work | 2026-11-14 | Accepted |
| [0016](0016-tooling-not-rust.md) | Modern tooling, not a new language | 2026-11-14 | Accepted |
| [0017](0017-heights.md) | Heights in the simulator ("2.5D"), and what the robot can't see | 2026-11-14 | Accepted |
| [0018](0018-low-sensors.md) | Low sensors as stage variants: 10low and 12low | 2026-11-14 | Accepted; partly replaced by 0033 |
| [0019](0019-experiments-scheduler.md) | Simulation experiments, scheduled by anyone, started by the maintainer | 2026-11-15 | Accepted |
| [0020](0020-timeline.md) | A timeline built from the project, with the maintainer's word final | 2026-11-15 | Accepted |
| [0021](0021-robots-folder.md) | One repository for every home robot: shared engines, a folder per robot | 2026-11-15 | Accepted |
| [0022](0022-web-pages-served-not-one-file.md) | Web pages are served static files, locally or from a host, not one file from disk | 2026-11-17 | Accepted |
| [0023](0023-done-per-mode.md) | "Done" means a run did its mode's task, judged on where it really went | 2026-11-17 | Accepted |
| [0024](0024-one-move-limit.md) | Every experiment uses 800 moves, so the Everything run covers them all | 2026-11-17 | Accepted |
| [0025](0025-stages-and-simulator-keys.md) | Stages 1-14 in four groups; the simulator keeps its own keys | 2026-11-19 | Accepted; amended by 0030; keys replaced by 0046 |
| [0026](0026-kind-folders-third-party-private.md) | One robot layout: Kind/Name folders, with Third-Party/ and Private/ | 2026-11-19 | Accepted |
| [0027](0027-own-moves-and-licensed-files.md) | Publish licensed third-party work with credit; design the moves as the project's own | 2026-11-19 | Accepted |
| [0028](0028-control-room-name-and-folder.md) | The Control Room: one name, its pages in its folder; three modes; a folder for every kind | 2026-11-19 | Accepted |
| [0029](0029-teaching-comments-and-json-comments.md) | Code that teaches: plenty of comments, and `//` comments in hand-edited JSON | 2026-11-19 | Accepted |
| [0030](0030-phases-and-stages.md) | Phases shared by every robot, named; stages each robot's own, numbered; amends 0025 | 2026-11-19 | Accepted (with proposal 0037); partly reversed by 0032 |
| [0031](0031-freshness-by-section.md) | Saved results fingerprint only the `robot.json` sections they read | 2026-11-19 | Accepted (with proposal 0001) |
| [0032](0032-shared-stages-in-phases.md) | 21 stages shared by every robot, in four phases; each robot keeps only its notes; partly reverses 0030 | 2026-11-20 | Accepted (with proposal 0043); partly reversed by 0033 |
| [0033](0033-variants-from-add-ons.md) | Variants built from configurable add-ons; 15 stages in four phases; partly reverses 0032, replaces 0014's builds and 0018's stage-letter variants | 2026-11-21 | Accepted (with proposal 0048) |
| [0034](0034-the-roost-and-a-page-per-robot.md) | The Control Room opens on the Roost, then a page per robot; no robot, stage or arena picker in the top bar | 2026-11-21 | Accepted (with proposal 0047) |
| [0035](0035-demo-robots-marked-robot-tested.md) | The demo robots are marked robot-tested, so they're ready to use straight away | 2026-11-21 | Accepted |
| [0036](0036-few-variants-per-robot.md) | Few variants per robot: the RoboNova's four, every other robot's stock, simple, middle and good | 2026-11-24 | Superseded by 0043 |
| [0037](0037-ros2-in-two-stages.md) | ROS 2 in two stages: Described in ROS 2 (15) and Runs in ROS 2 (16) | 2026-11-24 | Accepted |
| [0038](0038-roost-json-over-the-folders.md) | What the Roost shows is `roost.json` over the folders: a robot or variant taken out is listed there, nothing deleted | 2026-11-24 | Accepted (with proposal 0052) |
| [0039](0039-one-body-drawing-one-growing-urdf.md) | A robot's body is one drawing (`body.json`), and its one URDF grows from it, blocks swapped for meshes | 2026-11-24 | Accepted (with proposals 0049 and 0002) |
| [0040](0040-a-new-robot-starts-with-stock.md) | A new robot starts with its stock variant only; partly replaces 0036 | 2026-11-24 | Accepted (with proposal 0049) |
| [0041](0041-the-model-tab-shows-what-the-link-says.md) | The Model tab shows what the link says, told and read; stage 7's test says when a simulation is good | 2026-11-24 | Accepted (with proposal 0054) |
| [0042](0042-a-stage-passes-when-its-sim-readiness-does.md) | A Get it working stage passes only when its Sim readiness does; Talks back changes how | 2026-11-26 | Accepted (with proposal 0061); replaced by 0056 |
| [0043](0043-three-variants-for-a-demo-robot-stock-for-a-real-one.md) | Three variants for a demo robot (stock, ok, good), stock for a real one, and the RoboNova's stock, current and gyros-head; replaces 0036 | 2026-11-27 | Accepted |

| [0044](0044-results-go-stale-with-their-variants-add-ons.md) | Saved results also go out of date when the add-ons of the variants they stand for change; adds to 0031 | 2026-11-28 | Accepted |
| [0045](0045-a-body-change-makes-a-new-robot.md) | A body change makes a new robot; a variant only adds parts; every command only for the channels a variant has; partly reverses 0033 | 2026-11-28 | Accepted |
| [0046](0046-the-simulation-runs-a-variants-fit.md) | The simulation runs a variant's fit, worked out from its add-ons; the simulator's keys go; replaces 0025's keys | 2026-11-29 | Accepted |
| [0047](0047-physics-before-the-arena.md) | Physics before the arena: an arena simulation runs only on moves the physics check passed (each profile move naming its check), moved by the numbers it measured | 2026-12-01 | Accepted |
| [0048](0048-a-state-module-of-our-own.md) | The Control Room's shared choices in a small module of its own (`js/state.js`), not a store library or a framework | 2026-12-01 | Accepted |
| [0049](0049-a-robots-makers-moves-imported-kept-local.md) | A robot's maker's moves may be imported, kept on the PC, never published: the RoboZak's starting library, the RoboNova's reference for its model; narrows 0027 | 2026-12-01 | Proposed (with proposal 0103) |
| [0050](0050-the-developers-check-never-reads-a-robot-the-app-can-change.md) | The developers' check never reads a robot the app can change: tests on frozen test robots, each robot's checks in the Control Room | 2026-12-01 | Accepted (2026-12-01, with proposal 0099) |
| [0051](0051-programs-at-the-top-what-makes-them-below.md) | A robot's programs at the top of its folder, one folder per variant (`Programs/<variant>/`); what makes them stays in `Software/` | 2026-12-02 | Accepted (2026-12-02, with proposal 0060) |
| [0052](0052-one-python-maker-run-in-the-page.md) | One program maker, in Python, run in the page by Pyodide on the hosted copy: no JavaScript port | 2026-12-02 | Accepted (2026-12-02, with proposal 0096) |
| [0053](0053-proposals-only-for-features.md) | Proposals only for features, big changes and the maintainer's choices; a small change goes straight to a pull request with a changelog line | 2026-12-02 | Accepted (2026-12-02) |
| [0054](0054-get-it-working-over-the-link.md) | A robot that talks back gets working over its link (stage 2 the probe, stage 3 a ramp lying down, stage 4 the zero pose held), and those stages mark themselves once every row is recorded on the robot | 2026-12-02 | Accepted (2026-12-02) |
| [0055](0055-no-macos-in-ci.md) | No macOS in CI: Windows and Linux only, Linux standing in for macOS (GitHub's macOS machines stalled until the time limit) | 2026-12-07 | Accepted (2026-12-07) |
| [0056](0056-statuses-from-information-and-a-folder-for-every-variant.md) | A stage's status is worked out from the information it collects, never signed off or inherited; every variant a folder that says which robot it is, inheriting information (another robot's as documented) | 2026-12-11 | Accepted (2026-12-11) |
| [0057](0057-every-kind-draws-its-joints-in-body-json.md) | Every kind keeps its joints, wheels and motors in `body.json`; how a controller addresses them goes with the controller | 2026-12-11 | Accepted (2026-12-11) |
| [0058](0058-a-link-from-stage-2.md) | Every robot has a link from stage 2: one list a stage, a variant with no link held at stage 2, the no-link work parked, stage 8 the driving test | 2026-12-11 | Accepted |

## Template

```markdown
# NNNN. Title

**Date:** YYYY-MM-DD · **Status:** Proposed / Accepted / Superseded by NNNN

## Context
What forced a decision, and the constraints.

## Options
The real alternatives, briefly, with their trade-offs.

## Decision
What was chosen.

## Consequences
What follows: good, bad, and what to watch.
```
