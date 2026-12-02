# 0050. The developers' check never reads a robot the app can change

**Date:** 2026-12-01 · **Status:** Accepted (by the maintainer 2026-12-01, as written; with proposal [0099](../Proposals/0099-tests-on-test-robots-checks-in-the-control-room.md), which the maintainer accepted 2026-12-01); touches [0019](0019-experiments-scheduler.md), [0035](0035-demo-robots-marked-robot-tested.md), [0042](0042-a-stage-passes-when-its-sim-readiness-does.md)

## Context
`check_all.py` tested the engines on the robots themselves (the RoboNova, the arms, the car, the demo robots). Those
robots change through the Control Room, which is how the software is meant to be used, so a click in the app
(fitting a grip, changing a variant) made the developers' check fail with no code wrong; and what a robot's checks
found (a refused move, stale results) showed only as a terminal line to a developer, never to the robot's owner.

## Options
- **Keep testing on the robots, updating the tests as they change:** the cost paid at every change in the app, and
  the owner still sees nothing.
- **Freeze or snapshot the real robots for the tests:** they're the user's, and changing them is the app's point.
- **The robots' checks as warnings in `check_all.py`:** keeps a developer informed; the owner still sees nothing.
- **Two kinds of test:** the software tested on frozen test robots only; each robot's checks in the Control Room.

## Decision
Two kinds of test (proposal 0099, the maintainer 2026-12-01):

- `check_all.py`'s tests run on the test robots only (`Software/Testbots/`: one frozen copy per kind, and the test
  RoboNova). It sets `ROOST_TESTS_ONLY` for them, and `Software/robots.py` then lists only the test robots, so a test
  that opens a real or demo robot fails. What a test robot doesn't cover goes untested there. Its generated-file
  checks still read the robots, only to compare those files with what they're made from.
- What's true of one robot as it is now is its checks (`Software/checks.py`, and its own module and tests named in its
  robot.json), run by the Control Room: the fast ones on opening its page, after a save and when a file in its folder
  changes; the slow ones only queued (Decision 0019). Each shows passed or failed, since when, what changed, and what
  it holds back. `check_all.py` neither runs nor lists them.

## Consequences
- A failing `check_all.py` means the code (or a test robot) is wrong, never that a robot was changed in the app.
- The owner sees, on the robot's page and the Roost, what fails and what that stops; a new robot gets its checks
  from what it has, with no test written for it.
- A test robot is changed only on purpose, with the tests that use it; never by copying a robot over it.
- Something only a real robot has (the Thor's G-code against Asgard's, the RoboNova's dart rules) is tested only by
  that robot's checks: it can be broken without `check_all.py` noticing until someone opens the robot's page.
- Reversing it means pointing the tests back at the robots and taking `ROOST_TESTS_ONLY` out of `check_all.py`.
