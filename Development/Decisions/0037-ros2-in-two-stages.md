# 0037. ROS 2 in two stages: Described in ROS 2 (15) and Runs in ROS 2 (16)

**Date:** 2026-11-24 · **Status:** Accepted (the maintainer's, answering proposal 0050's open question)

## Context
Decision 0033 left Hand over as one stage, ROS 2, tested by "It runs as a ROS 2 robot". Proposal
0050 found that about half of what that stage makes (the URDF and its frames, the description
package, launch files, the RViz layout) can be generated from what the earlier stages record, and
checked without the robot. The other half (the bridge driving it, the e-stop, a map made through
slam_toolbox, a rosbag) needs the robot. As one stage, a robot showed nothing for ROS until all of
it was done.

## Options
1. **One stage, with two parts in its notes:** fewer stages, but its status can't show half done.
2. **Two stages:** 15 **Described in ROS 2** (generated; loads in RViz, joints move from a recorded
   run, the launch test passes), 16 **Runs in ROS 2** (driven through ROS on the robot).

## Decision
Option 2. `Software/stages.json`: stage 15 `ros2model` "Described in ROS 2", stage 16 `ros2`
"Runs in ROS 2" (the key kept, so every robot's existing ROS 2 notes are now on stage 16). Hand
over is stages 15-16.

## Consequences
- Every robot, a demo robot included, can pass stage 15 on the PC and the ROS computer, before it
  can be driven. The demo robots are marked robot-tested on it, as on every stage (0035).
- Stage counts in the docs and tests are 16. Older docs and decisions that say 15 stages, or "stage
  15" for ROS 2, are history; the RoboNova's notes give `"was": "13"` for both halves.
- Reversing it: merge `ros2model` back into `ros2` in `stages.json` and drop the `ros2model` notes.
- **2026-12-01, proposals 0093 and 0095:** 18 stages now. Talks to the Control Room is stage 8 and Launches things
  stage 16, so the ROS 2 halves are stages 17 and 18 (Described in ROS 2, Runs in ROS 2). Docs and decisions
  that say 16, or stages 15 and 16 for ROS 2, are history.
