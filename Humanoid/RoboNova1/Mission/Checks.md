# The pre-map stages: filmed checks that get the robot working

Before the robot maps anything, three short stages (five programs) prove it works, each on film with its own
program. They come after Switch on (stage 1, [`../Getting-Started.md`](../Getting-Started.md))
and before Its moves and the route. The stage table is in [`README.md`](README.md), "The stages".

| Stage | Check | Program | What it proves | Guide |
|---|---|---|---|---|
| **3** | Power (the battery check) | `Power-Test.bas` | On its back throughout: it holds still, folds and straightens its legs, lifts them and moves its arms without the voltage sagging; what it draws | [`Power-Test.md`](Power-Test.md) |
| **4** | Zero (the zero-point check) | `Zero-Check.bas` | The zero points are right: it stands level and upright, left matching right | below |
| **5** | Calibrate, first the simple check | `Calibration-Simple.bas` | It walks and turns without falling, and roughly how far | below |
| **5** | Calibrate: the speed test | `Speed-Test.bas` | How fast the servos really move at SPEED 3, 6, 10 and 15, on the battery and on the bench supply | below |
| **5** | Calibrate, then the full routine | `Calibration.bas` | The real numbers: joints, body, steps, turns, speed, touch, the sensor | [`Calibration.md`](Calibration.md) |

**Status:** all five programs are PC-tested (`../Software/test_robot_program.py`).
`Calibration.bas` and an earlier `Power-Test.bas` ran on the robot (robot-tested 2026-11-12 and
2026-11-19); the others aren't compiled yet.

## How each one runs

They all work the same way, so the camera page can follow them:
- **Start with the robot crouched** (knees folded, arms by its sides). It shows the check's
  name and "Crouch me", beeps five times, reads where its servos are and switches them on
  there, so it doesn't jump.
- **Each step is announced:** `STEP n` on the LCD, a beep pattern, and `N <n>` over Bluetooth.
- **Between parts it waits for a key** on the IR remote (or any byte over Bluetooth). That's
  when you move the robot or the camera.
- **It ends crouched with every servo off**, showing "Done: switch off".
- **Dart launcher off** for all of them: it hits the body when the robot sits (hazard G2).

## On a robot with the Bluetooth module: from the Probe

On Current and gyros-head, the zero-point check, the speed test and the simple calibration are kept inside
`Get-It-Working.bas` (proposal [0116](../Proposals/0116-checks-in-get-it-working.md)), so there is nothing else
to download. Stock has no link, so it keeps them as programs of their own. The battery check and the full
calibration are still programs of their own on every variant.

- **Start one** from Control's Probe: **Filmed checks**, then the check's button. It arms the robot and runs the
  check as its own program does, with the same steps, beeps and lines, so the camera page follows it the same way.
- **At each pause** the panel says which step comes next. **Next** goes on (so does any key on the IR remote).
- **To stop:** ALL OFF, or the remote's Power key. It stops at its next pause, with every servo off. During a step,
  only the robot's switch stops it.
- **At the end** every servo is off and the Probe can talk to it again.

## Filming one with the camera page

The Control Room's **Film** tab (or `../../../Software/Control-Room/Robot-Camera/camera.html` from `serve.py`):

1. **Session:** pick the check. The page lists its steps and says how to film it.
2. **A camera that stays still:** a webcam, or the phone on a tripod as the PC's webcam. The
   breakdown works from the movement in the picture, so a hand-held camera won't do.
3. **Mark the robot's area** (two taps round where it will be): movement elsewhere, such as a
   screen or people, is then ignored.
4. **Record**, run the check, **Stop.** The page then breaks the video down: when each step
   started, and whether it looked right:
   - **ok**: the movements it expected, where it expected them;
   - **moved unexpectedly**: movement where the robot should have been still (a fall?);
   - **didn't move**: the step's movement wasn't seen;
   - **not seen**: the session stopped before this step, or the video doesn't show it;
   - **still**: a held pose, placed between the steps either side.

   It saves the steps (`_steps.csv`) and chapter marks (`_chapters.txt`, the format YouTube
   reads) with the video. A video recorded elsewhere can be opened (*Video file…*): it's
   broken down when it finishes playing.

How it works: each check's timeline (when every step starts and when the robot moves) is worked
out from the program itself (`../../../Software/Filming/make_sessions.py`, into
`sessions-built.json`), and matched against the movement seen. **Tested on pretend recordings
and the demo robot only** (`../../../Software/Control-Room/Robot-Camera/test_breakdown.js`): not yet on a real
video of the robot.

## Stage 4: the zero-point check

The zero points are set in roboBASIC (Getting-Started step 18). This shows whether they're
right, on film, at robot height about 1 m away (grid paper behind it helps):

| Step | The robot | Look for |
|---|---|---|
| 1 | Standard pose, **front** view, held about 4 s | Feet flat; legs about 8 mm apart; left and right matching |
| 2 | Standard pose, **side** view (turn the robot side-on in the pause, not the camera) | Upright, not leaning forward or back |
| 3 | Every servo at 100 (hold it from behind) | Arms straight out and level; left and right matching |
| 4-5 | Back to standard, then the crouch, servos off | |

After steps 1 and 2 it sends each leg servo's own position reading over Bluetooth
(`J <channel> <position>`). A servo held well away from where it was sent is straining: a
load it can't hold, or a zero point that makes the pose fight itself.

**Also keep the numbers:** in roboBASIC's *Set Zero Point* window, *Read* shows the stored
values. A screenshot of it, saved beside the film, records them.

### The zero points the controller holds (2026-12-06)

Read off the maintainer's photo of the *Set Zero Point* window after **Write Settings**
([`../Media/2026-12-06/zero-points.jpg`](../Media/2026-12-06/zero-points.jpg)), with the values it showed before, from the film
of the same sitting ([`../Media/2026-12-06/zero-points.mp4`](../Media/2026-12-06/zero-points.mp4), about 23 s in). By where each box is **on the screen**:
the window draws the robot facing you with its arms out.

| Box on the screen | Screen's left side: before | written | Screen's right side: before | written |
|---|---|---|---|---|
| Shoulder (top, by the neck) | 99 | **99** | 100 | **100** |
| Arm, the box nearer the body | 103 | **104** | 103 | **104** |
| Arm, the box nearer the hand | 94 | **93** | 103 | **104** |
| Leg, 1st from the top | 102 | **102** | 102 | **102** |
| Leg, 2nd | 108 | **108** | 108 | **104** |
| Leg, 3rd | 104 | **102** | 94 | **94** |
| Leg, 4th | 95 | **95** | 100 | **100** |
| Leg, 5th (the foot) | 98 | **98** | 100 | **100** |

**The screen's right side is the robot's left** (the maintainer, 2026-12-06), so by channel:

| | Left (the screen's right) | Right (the screen's left) |
|---|---|---|
| Shoulder pitch | ch 6: 100 | ch 12: 99 |
| Shoulder roll | ch 7: 104 | ch 13: 104 |
| Elbow | ch 8: 104 | ch 14: 93 |
| Hip roll | ch 4: 102 | ch 22: 102 |
| Hip pitch | ch 3: 104 | ch 21: 108 |
| Knee | ch 2: 94 | ch 20: 102 |
| Ankle pitch | ch 1: 100 | ch 19: 95 |
| Ankle roll | ch 0: 100 | ch 18: 98 |

Which box is which joint follows the robot's build, top to bottom (the shoulder box is the
pitch servo, the arm's two the roll then the elbow; a leg's five the hip roll down to the ankle
roll): taken from the picture, not checked by moving one.

**The window shows 16 zeros; the controller has 24.** Channels 5, 9, 10, 11, 15, 16, 17 and
23 have no box, so their zeros (the grips' among them) aren't read here. The zero write test
(proposal 0110) writes 100 for ch 9, 10 and 11, as the maintainer agreed.

This is the record of what's stored, not a pass of this stage: the stage's test is the film
above.

## Stage 5: calibration, first the simple check

The short form of the full calibration, about 5 minutes, on the battery (the bench leads would
tug it), filmed from above with the robot in shot throughout:

| Steps | The robot |
|---|---|
| 1-3 | Standard pose; every servo at 100 (hold it); standard again |
| 4-6 | Three forward walks, heels on the start line |
| 7-9 | Three left turns on the taped cross |
| 10-12 | Three right turns, back on the cross |
| 13 | The crouch, servos off |

Enough to see whether walking and turning work, and roughly how far each goes, before the full
calibration (stage 5) measures them properly.

## Stage 5: the speed test

roboBASIC's manual gives SPEED 1 to 15 but no rate. The software guesses that SPEED 15 is the
servos' top speed (300°/s) and that lower values scale down in a straight line
(`robot.json`, `servo`). The zero-point film of 2026-12-10 showed the real robot about 4 to 6 times
slower than that, so this test measures the real rate. It takes about a minute, **lying on its back**
throughout (the arms lift only their own weight), filmed from the **side**, at 60 fps if you can:

| Step | The robot |
|---|---|
| 1 | On its back, legs straightened |
| 2-5 | Both arms forward 90 and back (`mv_cal_arm_swing`) at SPEED 3, 6, 10 and 15 |
| 6 | Folded again, servos off |

**Film it twice:** once on the battery, once on the bench supply (a take each). Count the frames each
swing takes. If the two takes differ, the supply is slowing the servos. The battery reading (`V`)
follows each swing. The numbers then replace the guess in the timing model.

Every library move sets its own SPEED (the standard pose 8, the crouch 6), so a `SPEED` line in a
program before one of them does nothing. `mv_cal_arm_swing` is the one move that takes its caller's
SPEED, which is why this test (and the full calibration's speed steps) use it.
