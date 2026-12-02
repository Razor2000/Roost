# 0036. Few variants per robot: the RoboNova's four, every other robot's stock, simple, middle and good

**Date:** 2026-11-24 · **Status:** Superseded by [0043](0043-three-variants-for-a-demo-robot-stock-for-a-real-one.md) (2026-11-27); before that accepted (the maintainer's, in a working session), and partly replaced by [0040](0040-a-new-robot-starts-with-stock.md) (a robot added later starts with stock only)

## Context
Decision 0033 made each robot's hardware into variants built from add-ons. The robots then had 7 to
12 variants each, many one add-on apart (the RoboNova's grip, lcd, sensors, power-hips, head, uwb,
low-sensors, esp32, esp32-lidar, dart, as-found). With the RoboNova's real fit now checked port by
port (its as-found electronics, AD6 empty, the Bluetooth lead), most of those were steps nobody was
going to build in that order.

## Options
1. **Keep them all:** every arrangement can be compared, but the list is long and mostly plans.
2. **A few per robot:** what the robot is, what it is now, and a couple of steps up.

## Decision
Option 2.

- **The RoboNova:** stock; **current** (as it is now: grip, dart launcher, the 2009 LCD and sensors,
  Bluetooth); **hips-gyros** (current with SwivelHips, two balance gyros and the compass; the gyros
  take AD0 + AD4 and AD2 + AD6, so the tilt and light sensors come off); **esp32-lidar** (that with
  the ESP32 head and a LiDAR, no Bluetooth module).
- **Every other robot:** stock, then **simple**, **middle** and **good**, each a combination of its
  add-ons, each made from the one before.
- Notes moved to the kept variant holding the add-ons they were about; those no kept variant holds
  were dropped (`CHANGELOG.md`, 2026-11-24). The demo robots keep every stage robot-tested (0035).
- The add-ons stay: a dropped arrangement is one ✎ away (a new variant in the Control Room).
- An add-on may list what's fitted and count part of its impact once (`Software/addons.py`
  "once"), so a variant can leave sensors out of a bundle (the as-found electronics).

## Consequences
- Short lists on every project page; the RoboNova's track follows what will really be built.
- The simulator's fits (`sim-stages.json`) and the move library's builds (`builds.json`) are
  unchanged: the experiments still compare head, head-low, uwb and the rest. Only the robot's own
  variants are fewer, so a doc naming "the head variant" means the simulator's fit.
- The LiFePO4 pack, the scanning head, the low sensors and UWB are in no RoboNova variant now.
- Reversing it: add the variants back from git history; the add-ons and results are all still there.
