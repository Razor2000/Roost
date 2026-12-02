# 0001: One good robot configuration, built from what's measured

| | |
|---|---|
| **Status** | Done |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "To decide") |
| **Robots** | Any |
| **Area** | A robot's folder; the engines that read it (`Software/robots.py`, `Software/Mapping/profiles.py`); the Control Room's robot ✎ and Probe |
| **Issue** | (none yet) |

## The problem

A robot is described in several files: its profile, its `robot.json`, its
`Software/Mapping/robots/index.json` entry, its wiring (`Software/Mapping/robots/wiring/`, the
RoboNova's in `Humanoid/RoboNova1/Software/Robot-Probe/wiring.json`, kept out of the profile and
`robot.json` only because a change there marks every saved simulation out of date),
`joint_map.csv`, `builds.json`, `firmware.json`, and the probe's findings (kept only in the
browser and downloads). Facts are typed in by hand that have already been measured elsewhere.

## The idea

One good configuration (one file, or a few with clear jobs), so a new robot is described once,
and **built automatically** where the facts are measured: the probe's findings into the wiring
and joint map, the sensors read into its sensor kit, the calibration film's steps and turns into
its moves.

### What was agreed (2026-11-19)

- **A few files, one job each.** **`robot.json` is the front door:** who the robot is, its
  settings, and the path to every other file it has. The paths now in its
  `Software/Mapping/robots/index.json` entry (profile, wiring, probe, sessions) move into
  `robot.json`'s `"paths"`, so a robot is found and described from its folder alone. Every
  other file has **one job and one writer**: typed by the maintainer (the profile's guesses,
  builds), measured (the probe's findings, calibration), or generated (from a script, never
  hand-edited). Each file's job and writer is written down in the robot folder's `README.md`
  and in `Software/robots.py`.
- **Freshness tracks only what a result reads.** Each saved result (the experiments, the
  physics, the player data) records the `robot.json` **sections** it reads (`servo`, `physics`,
  `electrics`, `standard_pose`, ...) and fingerprints only those, as well as its other files.
  Editing `warnings`, `programming`, a `"note"` or anything else no result reads marks nothing
  out of date.
- **Stages and sessions stay in their own files** (proposal 0037), named in `robot.json`'s
  `"paths"`: they're long and change often, and one file per job fits the rest. They no longer
  *have* to be kept out of `robot.json` for freshness.
- **The probe's findings are a file in the robot's folder.** `serve.py` saves each probe run as a
  dated findings file (what answered on each channel and port, and what moved); its photos and
  video stay in `Media/Probe/`. The wiring and the joint map are built from the latest findings.
- **Measured values reach the configuration as a change you accept.** The tool that measured
  them (the probe, the calibration film, the watt meter's readings) shows the old and new
  values side by side, and writes them only when the maintainer presses **Accept**. Each value
  written records where it came from (`"source"`: measured, with the date and the findings or
  session it came from), as the profile's moves already do in words.
- **The simulated examples become robot folders** like the real robots: one per kind
  (for example `Car/Example-Car/`, `Hexapod/Example-Spider/`, `Flying/Example-Quadcopter/`),
  each with a `robot.json` marked `"example": true`, its profile, wiring and stages file. Every
  robot is then found and checked the same way, and `Software/Mapping/robots/` holds only the
  index the mapper reads, generated from the robot folders (or no index at all, if
  `Software/robots.py` can give the list). **A generated list** (the maintainer, 2026-11-20): the
  browser can't list folders, so `profiles.py` writes `robots/index.json` from them.

## Why it's worth it

- A new robot (proposal 0002) is described once, from its folder, and copied from its kind's
  example.
- Nothing measured is typed in twice, and every measured value says where it came from.
- Editing a setting no simulation uses stops marking every result out of date, so the queue of
  experiments only grows when something that matters has changed.

## What it would change

- **Shared or a robot's?** The rules (each file's job, freshness by section, the findings
  format, the Accept step) are shared, in `Software/`. Each robot's files stay in its folder.
- `Software/robots.py`: reads every path from `robot.json`; lists the examples with the real
  robots; checks each robot has the files its kind needs.
- `Software/Mapping/robots/index.json` and `Software/Mapping/profiles.py`: profiles found
  through the robot folders; the examples' files move to their own folders.
- `Software/Mapping/freshness.py`, `Software/Simulation/physics/cells.py`, `batch.py` and the
  player's export: fingerprint the `robot.json` sections each reads, not the whole file. The
  first change re-fingerprints, so every saved result shows "untracked" once and is scheduled
  again (Decision 0019), not run by an assistant.
- `serve.py` and the Probe tab: save findings to the robot's folder; an **Accept** step to build
  the wiring and joint map from them. The calibration (RoboNova proposal 0010) uses the same
  Accept step for its step lengths and turns.
- `Development/Glossary.md`: **findings**; `Product/Features.md` and `Product/Site-Map.md` for
  the Accept dialog.
- Decisions to read first: 0003 (profiles), 0021 and 0026 (the robot folders), 0019 (scheduled
  experiments). A decision record for **freshness by section** (a trade-off someone might
  reverse: finer tracking against a simpler whole-file rule).

## How we'd know it works

- PC-tested: every robot and example is found from its folder; editing a `robot.json` section
  no result reads leaves `freshness.py` saying "current", and editing one that is read says
  "stale" naming the section; a probe findings file builds the same wiring as today's
  hand-typed one; Accept writes the values with their source, and Cancel writes nothing.
- `check_all.py`: every path in every `robot.json` exists; no robot path is left in an engine.

## Other ways

- **One big `robot.json`.** One place to look, but it grows long, and different writers (the
  maintainer, the probe, the calibration) would all edit the same file.
- **As today, tidied.** Least work, but measured facts would still be typed by hand.
- **Whole-file fingerprints, and split anything that changes often out of `robot.json`.**
  Simpler freshness, but more files kept apart only for freshness's sake.
- **Write measured values automatically.** Faster, but a bad measurement would silently change
  the robot's description; git would show it only after the fact.

## The work

In this order, agreed by the maintainer (2026-11-19). Proposal 0037 is built straight after,
on the robot folders this one makes.

- [x] **Freshness by section** (PC-tested 2026-11-19: `test_freshness.py`, `test_physics.py`) ([Decision 0031](../Decisions/0031-freshness-by-section.md)):
  each saved result records the `robot.json` sections it reads and fingerprints only those.
  It goes in **before the queue is started for the first commit** (0003), so every result is
  queued again only once.
- [x] **Every path in `robot.json`** (PC-tested 2026-11-19: `test_serve.py`, `check_all.py`; the Control Room reads them through `js/robotlist.js`): the paths in `Software/Mapping/robots/index.json` move into
  each robot's `"paths"`; each file's job and writer written in the robot folder's `README.md`
  and in `Software/robots.py`.
- [x] **The simulated examples become robot folders** (PC-tested 2026-11-20: `test_serve.py`, `check_all.py`) (`Car/Example-Car/`,
  `Hexapod/Example-Spider/`, `Flying/Example-Quadcopter/`), `"example": true`.
  `Software/Mapping/robots/index.json` stays, **generated** from the robot folders by
  `Software/Mapping/profiles.py` (`check_all.py` fails if it's out of date): a web page can't list
  folders, so the Control Room and the hosted copy (0030) read it.
- The probe's findings file and the **Accept** step moved to their own proposal,
  [0042](0042-probe-findings-and-accept.md), since the findings file's format waits on the
  probe's first real run (RoboNova proposal 0008).

## Discussion

- 2026-11-19: opened from `NEXT-STEPS.md`. Goes with [0002](0002-add-a-robot-step-by-step.md),
  which would write this configuration.
- 2026-11-19, the maintainer, answering the open questions: **a few files, one job each**, with
  `robot.json` as the front door; **freshness tracks only the sections a result reads**; the
  probe's findings are **a file in the robot's folder**; measured values arrive as **a change
  you accept**. Then: stages and sessions **stay in their own files**; the simulated examples
  become **robot folders like the real ones**.
- 2026-11-19, the maintainer: **Accepted**, with 0037, in the order under **The work**; the
  findings file and the Accept step split off into [0042](0042-probe-findings-and-accept.md);
  `Software/Mapping/robots/index.json` goes rather than being generated.
- 2026-11-20, the maintainer: the robot list is **generated** from the robot folders, not dropped
  (a web page, and the hosted copy, can't list folders; "no index" was suggested before that was
  noticed). Steps 1-3 built.
- 2026-11-20: all three steps built and PC-tested: **Done** (the CHANGELOG's 2026-11-19 entry); the
  probe's findings and the Accept step go on as [0042](0042-probe-findings-and-accept.md).
