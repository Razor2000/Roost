# 0116: The short checks inside Get-It-Working.bas

| | |
|---|---|
| **Status** | In progress. Accepted 2026-12-10 (the maintainer: "Accept 0116: N for Next, battery check waits, buttons included"); built the same day, PC-tested (branch `feat/0116-checks-in-get-it-working`). Left: the compile and the run on the robot, both the maintainer's |
| **Opened** | 2026-12-10 |
| **Robots** | The RoboNova's variants that talk back (Current, gyros-head); Stock keeps its own programs |
| **Area** | The RoboNova's programs (`Software/roboBasic/make_probe.py`, the check templates), its filmed checks (`Mission/Checks.md`), and the Control Room's Probe (`Software/Control-Room/Robot-Probe/`, the probe dialect) |
| **Issue** | (none yet) |

## The problem

The maintainer works from `Get-It-Working.bas`, the program the Control Room drives over Bluetooth
(proposal [0107](../../../Development/Proposals/0107-get-it-working-over-the-link.md)). The filmed checks are
still separate programs: `Zero-Check.bas`, `Speed-Test.bas` (added 2026-12-10) and `Calibration-Simple.bas`.
Running one means downloading it over `Get-It-Working.bas`, and downloading it again afterwards to get the link
back. Each download replaces the program on the robot and starts it at once. Each check is also a second copy of
things `Get-It-Working.bas` already has: the step announcements, the battery reading and the wait for a key.

## The idea

One download for stages 4 and 5's short checks. `Get-It-Working.bas` gains a command that runs one of three
checks from start to end:

| Command | Check | Its steps (unchanged) |
|---|---|---|
| `& 1` | The zero-point check (stage 4) | As `Zero-Check.bas` |
| `& 2` | The speed test (stage 5) | As `Speed-Test.bas`, on its back |
| `& 3` | The simple calibration (stage 5) | As `Calibration-Simple.bas` |

- **The same steps and announcements**: `STEP n` on the LCD, the beeps, and `N <n>` over the link. The camera
  page's filming sessions (`Mission/sessions.json`) stay as they are and follow a check run this way too.
- **Its pauses wait for the PC:** the Probe's **Next** sends `N`, and the IR remote still works. **Stop** (`Z`),
  or the remote's Power key, ends the check at its next pause, with every servo off.
- **Armed first,** like every other command that moves more than one servo (`Y`). It is refused (`X`) when the
  robot isn't armed.
- **At the end** every servo is off, it is disarmed, and it is back in the command loop. It does not stop at
  "Done: switch off".
- **One copy of each check:** each check's template keeps its steps between two markers, and `make_probe.py`
  takes them from there into `Get-It-Working.bas`. Its labels get a prefix (`c1_` for the zero check), and its
  `wait_key` becomes the link's wait. Stock's standalone programs are still made from the same templates, so a
  change to a check reaches both.
- **The Probe gets a row of checks:** a button for each of the three, then **Next** and **Stop**.

**For Current and gyros-head**, the three standalone programs go: `robot.json`'s `for_variants` lists them for Stock
only, so `Programs/current/` and `Programs/gyros-head/` no longer have them. **Stock** keeps them, because it has
no Bluetooth module.

**What stays separate:**
- **The battery check** (`Power-Test.bas`) stays a program of its own (the maintainer, 2026-12-10). It waits for
  0107's power ramp (step B2a), which replaces it for a variant that talks back.
- **`Calibration.bas`**, the full routine (about 25 minutes, with camera moves and sensor steps), stays a program of
  its own for every variant.

### The protocol (version 7), settled

Added to `make_probe.py`'s description, and so to the probe dialect (`Software/Links/dialects/probe.py`):

```
? -> I PROBE MR-C3024 7
& <n>         -> & <n>          run check n (1 zero check, 2 speed test, 3 simple calibration) from its start.
                                Refused (X) when not armed, or for a number it hasn't
   while it runs: N <k>         each step as it starts (the same line as the standalone program)
                  V <raw>, J <ch> <pos>   its readings, as the standalone program sends them
                  P <k>         paused before step k: waiting for Next or Stop
   the PC sends:  N <k>         Next: go on to step k (any other byte, or a k that isn't the one waited for, is ignored)
                  Z             Stop: every servo off, disarmed, then  Z
   at its end:    every servo off, disarmed, then  D
```

- **Next is `N` followed by the step number as one byte**, not `N` alone. The Bluetooth module sends its own
  `CONNECT` and `DISCONNECT` lines (proposal 0097), and those contain `N`. A lone `N` would take them as Next.
  The byte after an `N` in those lines is a letter (69 or above), never a step number (1 to 13), so they are ignored.
- **The IR remote:** any key is Next, and the Power key is Stop, both only at a pause. This is the same as the
  standalone programs.
- **During a step** nothing reads the link or the remote, as with a stored move (`#`). Only the robot's switch
  stops a step part-way. Each step is short, like the standalone programs'.
- **Its start** is that check's own: it reads where every servo is and switches them on there (`GETMOTORSET`), so
  nothing jumps. It is in the crouch, or for the speed test on its back folded, as the check's guide says.

## Why it's worth it

Stages 4 and 5's short checks run with one download, and the robot is never left running a program that the
Control Room can't talk to. It follows 0107's plan: one program for a robot that talks back, with Stock keeping
today's lists.

## What it would change

- **The robot's:** `make_probe.py` (protocol version 7, the `&` command), the three check templates (markers
  around their steps), `test_probe.py`, `robot.json` (`for_variants`), `Mission/Checks.md`, `Programs/README.md`,
  `Software/roboBasic/README.md`, and `Mission/README.md`'s stage rows.
- **Shared:** the Probe page (`Software/Control-Room/Robot-Probe/`) and the probe dialect
  (`Software/Links/dialects/probe.py`): the `&` command, the `P` line, Next and Stop. The maintainer included
  them here (2026-12-10), so there is no separate proposal for them.
- **Overlaps:** 0107's step B2a is unchanged: the battery check stays separate until the power ramp replaces it.
  Proposal [0110](../../../Development/Proposals/0110-calibrate-after-the-link.md) changes how the simple
  calibration opens, and `& 3` follows its template, whichever is built first.
- **Size:** `Get-It-Working.obj` is 19 KB today. The three checks add roughly 6 to 8 KB. `Owner-Safe-Start.obj`
  (32 KB) already compiles and runs, so this should fit, but the first compile confirms it.
- **Safety:** no new moves or hardware. The same moves run in the same order, only started from the link and
  only once the robot is armed. A check can't run a dart move (hazard G1, already checked for automatic programs).
  A step that changes movement is never *Settled*.

## How we'd know it works

- **PC-tested:** `test_probe.py` runs each `&` check in the roboBASIC reader. Each one must announce the same steps
  as its standalone program, take one `N <k>` for each pause, and ignore `CONNECT` and a wrong step number. It must
  refuse to run unless armed, stop at a pause on `Z`, and end with every servo off and back in the command loop.
  `test_robot_program.py` keeps testing Stock's standalone programs.
- **Robot-tested:** each check run once from the Probe on the robot, and filmed with the camera page.

## Other ways

- **Keep separate programs** (today): one download for each check, and the link is lost while a check runs.
- **The Control Room drives every step itself** (0110's way for stage 5): the PC sends each move as it's
  needed. This is better in the end, but it rewrites the checks rather than moving them. This proposal is the
  step before that, and 0110 can still replace the checks one at a time later.
- **All the checks in one program** (the full calibration too): turned down by the maintainer (2026-12-10). It
  makes the program too large, and the full routine has its own camera moves and sensor steps.
- **The battery check inside too:** turned down by the maintainer (2026-12-10). It waits for the power ramp.

## The work

- [x] **Settle the protocol:** version 7, the `&` command, Next and Stop, and the answers (above, 2026-12-10).
- [x] **Markers in the three check templates** around each check's steps, with Stock's standalone programs made
  as before (2026-12-10). Each check's steps and its own routines are inside the markers. Its end (`check_end`) and
  its wait for a key (`wait_key`) are outside, because `Get-It-Working.bas` has its own.
- [x] **`make_probe.py` takes the three checks in** (2026-12-10). Their labels get the prefix `c<n>_`, each
  `wait_key` becomes the link's pause, and the end goes back to the command loop. The shared maker
  (`Software/Programming/robobasic/probe.py`) has the generic `&` command and the pause. `test_probe.py` tests each
  check against Stock's own program: the same steps, readings and moves. It also tests the refusals, and that a pause
  ignores `CONNECT` and another step's `N` and stops at `Z`.
- [x] **The probe dialect and the Probe's row of checks** (2026-12-10): `check(n)` and `next_step(k)` in
  `Software/Links/dialects/probe.py` and `commands.py`, `do: "check"` and `"next"` in `serve.py`, and
  the robot's summary's `filmed_checks`. The Probe has a **Filmed checks** button and a panel with a button per
  check, **Next** and **Stop**. The demo robot pauses before each step.
- [x] **The three standalone programs for Stock only** (2026-12-10). A new third list, `no_link`, in `for_variants`
  holds a variant's programs when it doesn't talk back. `make_sessions.py` finds a check's program in the first
  variant that has one.
  Was: **The three standalone programs for Stock only:** `robot.json`'s `for_variants`, regenerated, and the docs
  (`Mission/Checks.md`, `Mission/README.md`, `Programs/README.md`, `Software/roboBasic/README.md`).
  *Settled.* Touches: those files and the regenerated `Programs/`. Done when: `check_all.py` passes and
  `Programs/current/` has no `Zero-Check.bas`, `Speed-Test.bas` or `Calibration-Simple.bas`, while
  `Programs/stock/` still has all three.
- [ ] **Compile `Get-It-Working.bas` in roboBASIC** and note its size (2,559 lines; check that the longer labels,
  such as `c3_simple_cal_start`, compile). *The maintainer's.*
- [ ] **Each check run once from the Probe on the robot, and filmed.** *The maintainer's.*

## Discussion

- 2026-12-10, the maintainer: put the checks into `Get-It-Working.bas` and remove the individual programs; the
  short ones only (the full calibration stays a program of its own); Stock keeps its separate programs; write it as
  a proposal first.
- 2026-12-10, the maintainer: "Accept 0116: N for Next, battery check waits, buttons included." So: Next is `N`
  (settled as `N` and the step number, so the Bluetooth module's own lines can't be taken for it); the battery
  check stays a program of its own until 0107's power ramp; the Probe's buttons are part of this proposal.
