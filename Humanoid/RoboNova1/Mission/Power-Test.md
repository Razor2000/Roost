# The bench power test

A short session, about 10 minutes in a 50 × 50 cm space, that measures what the robot draws. It covers holding
still, sitting and standing, leaning forward and back without a step, the arms, and the two get-ups, which are the biggest
load. The robot runs `Humanoid/RoboNova1/Programs/current/Power-Test.bas`; you film the watt meter.
The results go into `../Addons/Battery-LiFePO4/README.md` ("Measured"), and from there into
`../robot.json`'s `electrics`, the physics model's current figures.

**Status:** PC-tested (`Humanoid/RoboNova1/Software/test_robot_program.py` runs the real program
text). The first version, with walks, compiled and ran on the robot on 2026-11-19 (robot-tested)
and **fell during the walk** (`../Media/README.md`). So this version doesn't walk: tests 6-8
move forward and back with the feet still. It's not yet compiled.

**Film the meter close up**, filling the frame: in the first run it was too small to read.

**Why not during the calibration:** the supply leads would tug the robot as it walks and turns,
and spoil the step and turn numbers the calibration is for. Calibrate on the battery instead,
and measure power here, where the leads don't matter.

## Before you start

- **Dart launcher off.** A hand near the switch.
- **Power:** the bench supply at 6.0 V, with the current limit at **3 A or more**, through the
  watt meter into the battery socket (the harness in `../Addons/Battery-LiFePO4/`). If a get-up
  reaches the limit, the supply's voltage sags: the meter's lowest-voltage reading shows it.
- **Space: 50 × 50 cm.** No walking: every move is on the spot, its feet never leaving the
  floor, and the robot lies about 45 cm long for the get-ups, so lay it along a diagonal or the
  middle of the square. Walking is the calibration's job.
  - **A fall can still reach about 30 cm** (its height) beyond where it stands. On a desk, put
    the square at least 30 cm from the edge, or keep a hand ready; the floor is safest.
  - **Surface:** flat and firm for steps 1-9; slide a towel under it for the get-ups (steps 10-11).
- **The leads long and slack**, coming from behind it and kept clear of the legs: the get-ups
  roll the robot over.
- **Upload** `Power-Test.bas` with roboBASIC (Run All).
- **Camera:** a phone pointed at the **watt meter**, with the robot in shot too if it fits.
  A Bluetooth serial terminal's log is optional: each test also sends `N <n>` and `V <raw>`.

## How it runs

- **At power-on, crouch the robot**: on its feet, knees folded, arms by its sides (the factory
  sit pose). It shows "Crouch me" and gives five beeps, then reads where its servos are and
  switches them on there, so it doesn't jump.
- **Before each part** it shows "Meter, then key". Read the meter's **peak current** and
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
| 1 | Reset the meter | Crouched, held 10 s | The current holding the crouch |
| 2 | | Stands up, held 10 s | The current standing still (0.76–0.84 A on 2026-11-18) |
| 3-5 | Read, reset | Sit down and stand up, three times | Peak of a sit/stand |
| 6 | Read, reset | Bows forward, then stands back up (`bow_pose`): the feet stay put | Peak of a lean forward and back |
| 7 | | Rolls its shoulders forward (`shoulder_shrug_fwd`) | The arms forward |
| 8 | | Rolls its shoulders back (`shoulder_shrug_bck`) | The arms back |
| 9 | Read, reset | Arms up, then down | The arm servos' share |
| 10 | Read, reset, **lay it face down**, arms by its sides | Gets up from face down (`forward_standup`) | Peak of a get-up: the biggest load |
| 11 | Read, reset, **lay it on its back** | Gets up from its back (`backward_standup`) | Same |
| 12 | Read, reset | Back to the crouch, then **every servo off** | The current with the servos off: the controller alone |

It finishes with "Done: switch off". Read the meter once more, then switch off.

**Switch off at once** if a servo buzzes or strains, anything smells hot, or the robot falls off
the towel. A get-up that doesn't work just leaves the robot lying down: switch off, stand it in
the crouch and start again.

## Getting it back here

Copy the video to a dated folder in `../../../Media/` (kept out of git), or write the readings
down: for each part, the peak current, the lowest voltage and the `Batt` number. In a session,
ask for the power test to be read. The numbers go into the battery README's "Measured" table,
then `robot.json`'s `electrics` (the per-servo currents), and the physics test ladder is run again.
