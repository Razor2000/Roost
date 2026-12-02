# 0102: A robot's own standing pose: its basic moves built on the pose it really stands in

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-12-01 |
| **Robots** | Any humanoid with a basic move library (made from an example humanoid: the RoboZak first) |
| **Area** | Simulation: `Software/Simulation/moves/basic_moves.py`, `Development/check_all.py`, `Software/addrobot.py`; a robot's `robot.json` |
| **Issue** | (none yet) |

## The problem

A humanoid made from an example (proposal [0086](0086-the-example-humanoids-on-the-physics-check.md))
gets its standing pose from `basic_moves.py`, which designs it from the drawing and the joint map:
knees bent `BEND_DEG`, feet flat, every other joint straight. `check_all.py` then requires
`robot.json`'s `standard_pose` to be exactly that pose, because the physics starts every move from
it and the library's moves start and end on it.

So a robot can't have the pose it **really** stands in, even when that's known. The RoboZak's CDs
give its 20-joint standing pose (`Humanoid/RoboZak/Third-Party/README.md`):
`100,76,145,93,100,100,100,30,80,77,100,100,100,30,80,77,100,100,100,76,145,93,100,94`. Its
`robot.json` has to carry the designed one instead, which is the same to within a degree or two,
except the elbows (100, not 80, hands in to the hips), the pincers (100, not 77) and the right
hip yaw (100, not 94). The real pose is only written in its README. A pose measured with the probe
at Calibrate would hit the same wall. And a designed pose sent to the real robot holds it in a
stance it was never set up for: a wrong offset in the guessed joint map (as the RoboZak's
shoulder rolls had until 2026-12-01: arms straight out sideways) goes unseen until it moves.

## The idea

**A robot can give its own standing pose, and its basic moves are built on it.** In `robot.json`:

```json
"standard_pose": [100, 76, 145, 93, ...],
"standard_pose_from": {"source": "the CDs' 20-joint program (Third-Party/README.md)", "confidence": "documented"}
```

With no `standard_pose_from`, nothing changes: the pose is the designed one, as now, and the check
still holds them equal. With it, the given pose is the truth, and `basic_moves.py`:

1. **Stands in it:** the library's `standard_pose` move is the given pose, value for value.
2. **Fits the legs to it:** each leg joint's offset (`model_deg_at_100`) is worked out so the
   designed stance (knees bent `BEND_DEG`, feet flat) lands on the given values, the way a person
   calibrates a servo to a known pose. Moves that walk, turn or get up are then built as now, on the
   fitted offsets, so they start and end exactly on the given pose.
3. **Holds the rest as given:** a joint a move doesn't use (elbows, pincers, the head) stays at the
   given value through it, not at the designed straight 100.
4. **Says where the fit is far out:** an offset fitted more than, say, 20 degrees from the drawing's
   guess is reported (a sign the pose, the drawing or the channel is wrong), not used silently.

The fitted offsets are written into the joint map (`body.json`'s rows, so `joint_map.csv` follows)
with `confidence` "from the standing pose" and the source named, so Calibrate later replaces them
with measured ones (0042, 0059).

## Why it's worth it

The basic moves run on the real robot from the pose it actually stands in, so stage 1 (Switch on)
and stage 4 (Zero) start from numbers someone has seen work. A documented pose (a manual, a CD) is
used the day the robot is added, and a measured one at Calibrate, without anyone editing the
generator. The project's rule that a robot starts from its example's guesses and the stages swap
them for exact numbers ([0049](0049-a-new-robot-drawn-from-its-kind.md)) reaches the standing pose too.

## What it would change

- **Shared or a robot's?** The fitting goes in the shared `basic_moves.py`; the pose and where it
  came from stay in each robot's `robot.json`.
- `basic_moves.py`: read `standard_pose_from`; fit the leg offsets; hold unused joints at the pose.
- `check_all.py`'s "Block models and basic moves up to date": with `standard_pose_from`, the
  library's stand must equal the given pose (as now, the other way round), and the joint map's
  fitted rows must match the fit.
- `addrobot.py`: unchanged (a new robot has no `standard_pose_from`: designed, as now); the Add a
  robot page could later take a pose from a manual.
- `fingerprint.py`: `standard_pose_from` is read by the physics through the library, so a change
  marks the move check out of date (already so for `standard_pose`).
- `Humanoid/RoboZak/robot.json`: the CDs' pose with its `standard_pose_from`; its library and model
  made again; its move check scheduled.
- Decisions: none reversed. Proposal 0086's "the standing pose is designed" becomes "designed,
  unless the robot gives its own"; 0086 gets a dated line pointing here.
- **Safety:** no new hardware. It changes the servo values the basic moves send, so the moves are
  checked in the physics (scheduled, never run directly: Decision 0019) before any is tried on the
  robot, and the first real try is on a mat on the floor (Hazard Log M3). No status word changes.

## How we'd know it works

- `test_basic_moves.py`: a robot with no `standard_pose_from` gets exactly today's library (the
  examples' libraries unchanged byte for byte); one with a given pose stands in it value for
  value, every move starts and ends on it, unused joints never leave it, and a pose far from the
  drawing is reported.
- `check_all.py` passes with the RoboZak on the CDs' pose.
- Simulated: the RoboZak's move check, scheduled, stands and walks from the CDs' pose. Robot-tested
  only when the maintainer runs it on the robot.

## Other ways

- **Leave it (today):** the designed pose in `robot.json`, the real one in the README. Simple,
  but the real robot is sent a pose it doesn't stand in, and every measured pose waits for this.
- **Drop the check:** let `robot.json` differ from the library. Then the physics would start from
  a pose the moves don't, and a move's first frame would jump.
- **Correct the joint map by hand** until the designed pose comes out as the CDs': that is this
  proposal done by hand, once, for one robot, with no record of where the offsets came from; and
  the elbows (80, bent) can't come out of a design that keeps them straight.

## Open questions

- Should the fit move only the leg offsets, or the arms' too (the RoboZak's shoulder rolls were
  corrected by hand from the RoboNova's joint map on 2026-12-01)?
- How far out is too far for a fitted offset: 20 degrees, or less?
- `standard_pose_from`, or a `"standing"` section holding the pose and its source together (a
  bigger change: every reader of `standard_pose` would move)?
- Does the RoboNova's own library (its makers, not `basic_moves.py`) want the same later, or is
  its pose already its real one? (It is today: from its manual.)

## The work

Added when it's Accepted.

## Discussion

- 2026-12-01, Claude (asked by the maintainer): opened after putting the RoboZak's CD findings in;
  its pincer channels and shoulder-roll offsets went in, its standing pose could not.
