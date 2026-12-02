# Testing: the minimum for every change

Written 2026-11-14. These are minimums: do more where the risk is higher.

## The one command

```bash
.venv/Scripts/python.exe Development/check_all.py
```

It runs every automatic check (below) in about a minute, and must pass before a change is
called done. `--quick` skips the slower ones while you work. `--quiet` prints only the failures and the summary (what AI assistants use, to keep their output short). `--docs` runs only the checks a
change to Markdown files alone can break (the links, and file names on every system): enough
when the change is only proposals, decisions or other docs.

## Two kinds of test

Proposal [0099](Proposals/0099-tests-on-test-robots-checks-in-the-control-room.md), [Decision 0050](Decisions/0050-the-developers-check-never-reads-a-robot-the-app-can-change.md):

1. **Tests of the software, on test robots.** `check_all.py`'s tests run on the frozen test robots only
   ([`Software/Testbots/`](../Software/Testbots/README.md): one per kind, and the test RoboNova), never on a robot
   the Control Room can change. It sets `ROOST_TESTS_ONLY` while they run, and `Software/robots.py` then lists only
   the test robots, so a Python test that opens `Humanoid/RoboNova1` fails, saying which. The JavaScript tests read files
   straight from disk, so they name the test robots' folders themselves (`Software/Testbots/...`). A change made in the app can't
   make the check fail; a failing check means the code (or a test robot) is wrong. What a test robot doesn't
   cover goes untested here. The generated-file checks (the README's robot table, the indexes, `fits.json`,
   the block URDFs and basic move libraries, the RoboNova's generated programs) still read the robots: they
   compare those files with what they're made from (the maintainer, 2026-12-01).
2. **Each robot's checks, in the Control Room.** What's true of one robot as it is now (its variants sound,
   its moves and programs, its results up to date, its own code's tests) is its **checks**
   ([`Software/checks.py`](../Software/checks.py)), shown on its Checks tab, summed up on its project page and
   marked on the Roost: passed, failed and why, since when and what changed, and what it holds back. The fast
   ones run when its page opens, after a save and when a file in its folder changes; the slow ones only go on the
   Experiments queue. `check_all.py` doesn't run or list them. After changing a robot's files, open its Checks
   tab (or run `.venv/Scripts/python.exe Software/checks.py <Kind>/<Name>`).

## The three levels of "tested"

Every status line in the docs uses these words, with a date:

| Level | Means | Example |
|---|---|---|
| **PC-tested** | Automatic tests pass on the PC (Windows, unless another system is named: `Platforms.md`): the code does what it should with pretend hardware | `test_robot_program.py`: 20 checks |
| `test_ai_guard.py` | The AI assistant's guard (proposal 0090): each rule refuses what it should and lets the rest through; every generated-files pattern matches a file and names a maker that exists |
| `Links/test_commands.py`, `Links/test_links.py`, `Links/test_links.mjs` | Every command's bytes (proposal 0078): each controller's as its driver sends them, a channel the variant hasn't got refused, a move cut to the variant's channels; the links folder (proposal 0041): every controller dialect sound, the G-code dialect on a fake arm, every transport against the contract (a loopback, a timeout, closing twice, a lost link reported), `links.json` up to date |
| `test_ports.py` | The port format (proposal 0080): 0080's RoboNova sketch is sound, and an unknown kind, field or carry, a port with no way, names not as many as the count, a baud not among its bauds and a `pc` not in the list are each caught |
| **Simulated** | The simulator or balance check says it should work on the real robot | A move passes the balance check; a mapping stage scores 90 % |
| **Robot-tested** | Run on the real robot, with the date, and ideally filmed | `Calibration.bas`, 2026-11-12 |

Something is only described as working on the robot when it's robot-tested. (The demo robots are marked
robot-tested so they're ready to use: [Decision 0035](Decisions/0035-demo-robots-marked-robot-tested.md).)

## What each kind of change needs

| Change | Minimum before it's done |
|---|---|
| **Any change** | `check_all.py` passes. Docs updated in the same change |
| **Python core** (`rnmap`, the move tools) | A test that would have failed without the change, in the area's `test_*.py` (or a new one) |
| **A roboBASIC program or template** | `regenerate_all.py`; a PC test that runs the program's real text in the interpreter (`bas_moves.py`, with `io`) for each new command or behaviour; `check_program.py --strict` passes (only library moves). **Then compiled in roboBASIC v2.72**, and noted |
| **A new or changed move** | The balance check's result recorded in the library. If it's flagged: status `needs review`, and test it on the robot held up, before any program uses it unattended |
| **The simulator or explorer** | Re-run the comparison (`run_sim.py --compare --seeds 10`) and update the results tables if the numbers change. Compare with before: a change that helps one stage and hurts another is reported, not hidden |
| **A web page** | The demo mode works; no errors in the browser console; checked at phone width (375 px); hardware controls have an all-off; every drawing on it has a key (Coding-Standards.md, principle 7) |
| **A video or other media** | Every frame present (the player checks the frame rate); sound where it should be; licences and credits in place |
| **Hardware (wiring, a new part)** | Polarity and continuity checked with a multimeter **before** power; first power-up on the bench supply with the current limit low; documented with a diagram |

## Before running something on the robot for the first time

1. PC-tested and compiled.
2. **Robot safe:** lying on a towel or held for leg moves; arms clear; the dart launcher off.
3. **Power:** the bench supply (current-limited) or a charged pack. The watt meter in line
   if you're measuring.
4. **The all-off ready:** the IR remote in hand (Power key).
5. **Film it** if it's a first (the camera page).
6. **Write down the result:** what happened, the date, and update the status (move library
   `robot_tested`, README status lines, `NEXT-STEPS.md`).

## What `check_all.py` checks

| Check | Catches |
|---|---|
| Python files compile | Syntax errors anywhere |
| JSON files parse | A broken data file |
| `test_app.py`, `test_serve.py`, `test_batch.py`, `test_replay.py`, `test_checks.py`, `test_timeline.py` and the rest (the list in `check_all.py`) | The Control Room's Python side and its server's writes, the experiments runner and its queue, watched runs matching their table rows, the robots' checks engine (on a test robot made to fail), the timeline's hand-edited file, run on the PC on the test robots |
| Generated programs are up to date (regenerated into a temporary folder and compared) | A hand edit to a generated file, or a source changed without regenerating |
| No test opens a real or demo robot (`ROOST_TESTS_ONLY`) | A test that reads a robot the app can change |
| Block URDFs, basic move libraries, `fits.json`, the robot and arena indexes, README's robot table up to date | A generated file out of step with what it's made from |
| Relative links in every README and doc | Broken links (links to files kept out of git, like manuals, count as local-only) |
| Images, videos and CRLF files intact (PNG, JPEG, GIF, PDF, MP4/3GP and binary STL by their structure; `.bas`, `.bat`, `.cmd`, `.ps1` all CRLF) | A text-mode rewrite such as Git Bash's `sed -i` over every file, which drops each CR before LF and breaks binaries |

## Long simulations: schedule them

Comparing stages or robots means many simulator runs. Put them in an experiment
(`Software/Mapping/experiments/`), schedule it (`batch.py schedule <name> --note "why"`), and the
maintainer starts it from the Control Room's Experiments tab; the table lands in
`Software/Mapping/results/`. Quote numbers from those tables, so every doc uses the same rule.

## Adding a test

- Put it beside the code: `test_<thing>.py`, runnable on its own, printing `PASS`/`FAIL`
  lines and a total, exiting non-zero on failure (like `test_probe.py`).
- Add it to the list in `Development/check_all.py`. It runs on the test robots only (`testbots.register()`,
  then open one by its folder: `testbots.KINDS["arm"]`, `testbots.FOLDER`); it fails if it opens a real or demo robot.
- A test of one robot's own code (its programs' logic, its probe, its driver) goes in its folder and in its
  robot.json's `"tests"` (`{"file": ..., "slow": true}` for one taking seconds): it runs as one of its checks, in the
  Control Room, never in `check_all.py`. A check of what's true of the robot itself goes in its checks module
  (robot.json `paths.checks`), or, for any robot that has something, in `Software/checks.py`.
- Test behaviour, not lines: what the robot is sent, what it replies, which moves run.
