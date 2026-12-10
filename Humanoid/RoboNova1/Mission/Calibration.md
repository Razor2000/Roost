# The filmed calibration routine

One session, about 25 minutes, that answers the project's open questions from a video:
- how the servo numbers map to joint angles
- the body sizes
- how far each step goes and how far each turn turns
- how fast SPEED really is
- whether touch sensing works
- what the distance sensor reads.

The robot runs `Humanoid/RoboNova1/Programs/current/Calibration.bas`; you film it.

**Status:** tested on the PC (`Humanoid/RoboNova1/Software/test_robot_program.py` runs the real
program text), compiled and run on the robot (robot-tested 2026-11-12); nothing measured from
it yet.

**Power:** run it on the battery, not the bench supply: the leads would tug the robot and spoil
the step and turn numbers. The current is measured separately, in [`Power-Test.md`](Power-Test.md).

## Before you start

- **Dart launcher off.** A freshly charged battery (not the bench supply: see above). A towel or soft floor, a hand near the switch.
- **Upload** `Humanoid/RoboNova1/Programs/current/Calibration.bas` with roboBASIC (Run All).
- **The set:**
  - a flat, matte floor with a **taped lane**: 1 m long, 30 cm wide, with a tape measure
    along one side
  - a **taped cross** (or a printed protractor) for the turns
  - **1 cm grid paper** on a board behind the robot, for the side and front shots
  - a **kitchen scale** and a **flat board** (A4 card) for sections 7 and 8.
- **Camera:** a phone on a tripod, 1080p, **60 fps** if it can. Two positions:
  - at robot height, about 1 m away, for the side and front shots
  - overhead, looking straight down, for the walks and turns.
- **Optional:** connect a Bluetooth serial terminal and save its log. Every step also sends
  `N <step>`, plus the readings in sections 7 and 8.

## How it runs

- **Each step is announced:**
  - `STEP n` on the LCD
  - a beep pattern: low beeps = tens, higher beeps = units (step 23 = 2 low, 3 high)
  - then it holds still for 3 s.
- **Between sections** it shows `Key: next part` and waits for any IR remote key while you
  move the camera or the robot.

## The steps

| Steps | Camera | What happens | What it answers | Where the answer goes |
|---|---|---|---|---|
| 1 | Side, robot height | Standard pose, held 6 s | Knee bent about **40°**? Hip and ankle shafts in a vertical line? | `Humanoid/RoboNova1/Simulation/moves/joint_map.csv` |
| 2 | Side | **Every servo at 100**: arms straight out, knees bent. **Hold it from behind**, it may lean back | Knee about **85°**? Arms straight out sideways? | `joint_map.csv` |
| 3 | Side | Back to standard | | |
| 4 | Front | Each arm servo +20 and back: ch 6, 7, 8, 9, 12, 13, 14, 15 | Which way each turns, including the grip (9) and dart launcher aim (15), which are guesses so far | `joint_map.csv` directions |
| 5 | Front | **Lift it by the chest, legs hanging.** Each leg servo +20 and back: ch 0-4, then 18-22 | Which way each leg servo turns | `joint_map.csv` |
| 6-8 | Side, then front, against the grid | Arms up, sitting, standard | Height, shoulder width, foot size, leg depth, shaft positions | `Humanoid/RoboNova1/3D-Models/RoboNova-Block-Model/MEASURING.md` → `RoboNova.scad` |
| 9-18 | Overhead, heels on the lane's start line | 10 × `forward_walk` | Distance per walk, sideways drift, spread | `Humanoid/RoboNova1/robonova1.json` (the robot profile), `Humanoid/RoboNova1/Mission/Stock-Robot.md` |
| 19-28 | Overhead | 10 × `backward_walk` | Same | Same |
| 29-38 | Overhead | 5 × `left_shift`, 5 × `right_shift` (both flagged by the balance check: watch) | Side-step distance | Same |
| 39-48 | Overhead, robot on the cross | 10 × `left_turn` | **Degrees per turn** and its spread: the number that matters most | Same |
| 49-58 | Overhead, on the cross | 10 × `right_turn` (flagged: catcher ready) | Same | Same |
| 59-61 | Side, 60 fps | Both arms forward and back at SPEED 3, 8 and 15 (`mv_cal_arm_swing`, which takes the SPEED; the bow used until 2026-12-10 set its own, so all three ran at 8) | How fast SPEED really moves the servos (it's estimated now) | `Humanoid/RoboNova1/Simulation/moves/bas_moves.py` (speed model) |
| 62 | Side, LCD in view | Arms straight forward, 30 s. **Press each hand back with the kitchen scale**, gently, rising to about 500 g | How hard a push must be before the servo reading (on the LCD) changes: does touch sensing work? | `Humanoid/RoboNova1/Mission/Stock-Robot.md` (stage 11, Map, by touch) |
| 63 | Side, LCD in view | 40 s of distance readings. **Hold the board in front of the sensor at 20, 40, 60, 80, 100 cm**, about 5 s each, with the tape measure in shot | The sensor's real curve: reading vs distance | `Software/Mapping/rnmap/protocol.py` (sensor curves) |

It finishes with `Calibration done`, standing.

## Getting it back here

1. Copy the video (and the terminal log, if any) to `Humanoid/RoboNova1/Private/Media/Calibration/` (out of git: its sound is private). **Use
   Wi-Fi or a cable, not mobile data:** it's large.
2. In a session, ask for the calibration to be read. Frames are taken at each step's LCD
   and beep marker (with ffmpeg, a one-off download of about 100 MB) and measured. The
   numbers go into the files in the table.
3. Then the balance check (`check_moves.py`) and the mapping simulator
   (`run_sim.py --compare`) are run again, with real numbers instead of estimates.

**Tip:** a few clear photos per step (taken during the 3 s holds) work too, and are much
smaller than a video.
