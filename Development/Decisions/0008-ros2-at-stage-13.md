# 0008. ROS 2 joins at stage 13, through a bridge

**Date:** 2026-11-13 · **Status:** Accepted

## Context
ROS 2 is the standard robot software, with better mapping (slam_toolbox), navigation (Nav2)
and arm planning (MoveIt). The question is whether to build on it from the start.

## Options
- ROS 2 for everything now.
- **The project's own small software until the robot's sensors suit ROS 2, then a bridge.**

## Decision
The second. Until stage 12 the RoboNova moves in fixed 2-3 s library moves with a few sensor
readings each: nothing ROS 2's mapping can use, and no MR-C3024 driver exists. Once it carries
the ESP32 sensor head (stage 12: IMU and ToF, or LiDAR), stage 13 adds a bridge that turns its
report lines into ROS 2 messages (`Humanoid/RoboNova1/Mission/Mapping.md`).

## Consequences
- Stages 1-12 stay simple, readable and run anywhere.
- The URDF model is kept ready for Gazebo and MoveIt.
