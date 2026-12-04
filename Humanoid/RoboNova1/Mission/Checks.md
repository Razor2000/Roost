# The pre-map stages: filmed checks that get the robot working

Before the robot maps anything, three short stages (four programs) prove it works, each on film with its own
program. They come after bring-up (stage 1, [`../Getting-Started.md`](../Getting-Started.md))
and before Its moves and the route. The stage table is in [`README.md`](README.md), "The stages".

| Stage | Check | Program | What it proves | Guide |
|---|---|---|---|---|
| **3** | Power (the battery check) | `Power-Test.bas` | On its back throughout: it holds still, folds and straightens its legs, lifts them and moves its arms without the voltage sagging; what it draws | [`Power-Test.md`](Power-Test.md) |
| **4** | Zero (the zero-point check) | `Zero-Check.bas` | The zero points are right: it stands level and upright, left matching right | below |
| **5** | Calibrate, first the simple check | `Calibration-Simple.bas` | It walks and turns without falling, and roughly how far | below |
| **5** | Calibrate, then the full routine | `Calibration.bas` | The real numbers: joints, body, steps, turns, speed, touch, the sensor | [`Calibration.md`](Calibration.md) |

**Status:** all four programs are PC-tested (`../Software/test_robot_program.py`).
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
| 1 | Standard pose, **front** view, held 10 s | Feet flat; legs about 8 mm apart; left and right matching |
| 2 | Standard pose, **side** view (turn the robot side-on in the pause, not the camera) | Upright, not leaning forward or back |
| 3 | Every servo at 100 (hold it from behind) | Arms straight out and level; left and right matching |
| 4-5 | Back to standard, then the crouch, servos off | |

After steps 1 and 2 it sends each leg servo's own position reading over Bluetooth
(`J <channel> <position>`). A servo held well away from where it was sent is straining: a
load it can't hold, or a zero point that makes the pose fight itself.

**Also keep the numbers:** in roboBASIC's *Set Zero Point* window, *Read* shows the stored
values. A screenshot of it, saved beside the film, records them.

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
