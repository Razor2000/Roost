# 0009. The RoboNova's power capacitor is soldered into the robot lead

**Date:** 2026-11-13 · **Status:** Accepted

## Context
A capacitor stops brown-out resets when many servos start at once. The one bought (Futaba
receiver capacitor, 1,800 µF) has a 3-wire servo plug, so it could plug into a spare servo
socket.

## Options
- Plug it into a spare servo socket (no soldering).
- **Cut the plug off and solder it into the robot lead.**

## Decision
Solder it into the lead. Spare channels are scarce: after the grip, dart launcher, head pan
servo and SwivelHips, only 11 and 17 are free, and other add-ons will want them.

## Consequences
- One more soldered joint, and polarity matters (a reversed capacitor can burst): checked with
  a meter before first power-up.
- The harness diagrams show this version (`Humanoid/RoboNova1/Addons/Battery-LiFePO4/`).
