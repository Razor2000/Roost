# The bench power test

A short session, about 10 minutes in a 50 × 50 cm space, that measures what the robot draws, **with the
robot lying on its back throughout** (the maintainer, 2026-12-02): it never stands, so it can't fall. It covers holding
still, the legs folded and straightened, the legs lifted, the shoulders and the arms: the moves a standing robot makes,
done in the air. So it measures what the servos draw holding and moving, **not** carrying the robot's weight; that is
measured once the zero check (stage 4) shows it standing upright. The robot runs `Humanoid/RoboNova1/Programs/current/Power-Test.bas`; you film the watt meter.
The results go into `../Addons/Battery-LiFePO4/README.md` ("Measured"), and from there into
`../robot.json`'s `electrics`, the physics model's current figures.

**Status:** PC-tested (`Humanoid/RoboNova1/Software/test_robot_program.py` runs the real program
text). The first version, with walks, compiled and ran on the robot on 2026-11-19 (robot-tested)
and **fell during the walk** (`../Media/README.md`). The version without walks ran on the robot on 2026-12-02:
it stood leaning back, folded into its bow until its body was level, stayed there
about 20 s and fell forward; its get-ups never ran. So this version lies down, and has no get-ups.
It's not yet compiled or run on the robot.

**Film the meter close up**, filling the frame: in the first run it was too small to read.

**Why not during the calibration:** the supply leads would tug the robot as it walks and turns,
and spoil the step and turn numbers the calibration is for. Calibrate on the battery instead,
and measure power here, where the leads don't matter.

## Before you start

- **Dart launcher off.**
- **Its switch is on its back, so under it and out of reach:** the stop is the **bench supply's output**. Run it
  from the bench supply only, never the battery, with a hand on the supply's switch. (For this reason the stages
  done over the link have it lying on its front: proposal 0107. This program's moves aren't safe face down.)
- **Power:** the bench supply at 6.0 V, with the current limit at **3 A or more**, through the
  watt meter into the battery socket (the harness in `../Addons/Battery-LiFePO4/`). If a get-up
  reaches the limit, the supply's voltage sags: the meter's lowest-voltage reading shows it.
- **Space: 50 × 50 cm, the robot on its back** on a mat or a towel, along a diagonal or the middle
  of the square: it lies about 45 cm long with its legs straight, and its arms swing out to the sides.
  On a desk, keep it at least 30 cm from the edge: its legs pushing on the mat can slide it.
- **The leads long and slack**, coming from above its head and kept clear of the legs and arms.
- **Upload** `Power-Test.bas` with roboBASIC (Run All).
- **Camera:** a phone pointed at the **watt meter**, with the robot in shot too if it fits.
  A Bluetooth serial terminal's log is optional: each test also sends `N <n>` and `V <raw>`.

## How it runs

- **At power-on, lay the robot on its back**, knees folded, arms by its sides. It shows "Lay me on
  back" and gives five beeps, then reads where its servos are and
  switches them on there, so it doesn't jump.
- **Before each part it waits, for as long as it takes:** it shows "Meter, then key" and plays three
  rising notes once. Nothing moves until a key is pressed. Read the meter's **peak current** and
  **lowest voltage** (say them out loud for the film), **reset them**, then press any IR remote
  key (or send any byte over Bluetooth).
- **Each test is announced** like the calibration's steps: `STEP n` on the LCD and a beep
  pattern (low beeps = tens, higher beeps = units). It holds still for 3 s before and after
  each move, so the meter shows the steady current between the peaks.
- **After each test** the LCD's second line shows `Batt <raw>`: the robot's own battery
  reading. Volts = 10 × raw ÷ 256 (6.0 V reads about 154). Comparing it with the meter checks
  the robot's low-battery warning.

## The tests

| Steps | Before it, you | What happens | What it measures |
|---|---|---|---|
| 1 | Reset the meter | Legs folded, held 10 s | The current holding still, folded |
| 2 | | Straightens its legs (the standing pose, in the air), held 10 s | The current holding still, straight (standing, it drew 0.76–0.84 A on 2026-11-18) |
| 3-5 | Read, reset | Folds its legs and straightens them, three times | Peak of the legs moving |
| 6 | Read, reset | Lifts its legs, then lowers them (`bow_pose`: the hips fold, as in the bow) | Peak of the hips lifting the legs |
| 7 | | Rolls its shoulders forward (`shoulder_shrug_fwd`) | The arms forward |
| 8 | | Rolls its shoulders back (`shoulder_shrug_bck`) | The arms back |
| 9 | Read, reset | Arms up, then down | The arm servos' share |
| 10 | Read, reset | Legs folded again, then **every servo off** | The current with the servos off: the controller alone |

It finishes with "Done: switch off". Read the meter once more, then switch off.

**Switch off at once** if a servo buzzes or strains, anything smells hot, or the robot rolls off
its back.

**What this version doesn't measure:** standing, sitting and standing, and the get-ups, which are
the biggest loads. They come back, standing, once the zero check shows the robot upright and its
moves have been tried held (proposal 0004).

## Getting it back here

Copy the video to a dated folder in `../../../Media/` (kept out of git), or write the readings
down: for each part, the peak current, the lowest voltage and the `Batt` number. In a session,
ask for the power test to be read. The numbers go into the battery README's "Measured" table,
then `robot.json`'s `electrics` (the per-servo currents), and the physics test ladder is run again.
