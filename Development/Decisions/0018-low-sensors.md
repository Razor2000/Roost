# 0018. Low sensors as stage variants: 10low and 12low

**Date:** 2026-11-14 · **Status:** Accepted; partly replaced by [0033](0033-variants-from-add-ons.md)

## Context
With heights (Decision 0017) the RoboNova's sensors, 17-32 cm up, look over Course 1's low
blocks and it walks into them.

## Options (simulated on Course 1)
- One low Sharp straight ahead: reaches the end more often, but the bumps don't drop.
- Two low Sharps angled ±25°: more runs get home; still many bumps.
- A low 8-zone ToF: the fewest bumps and the closest homecoming.

## Decision
Two variants. **10low:** two Sharp GP2Y0A41 (4-30 cm, analog: the MR-C3024 reads them with no new
firmware) on AD4 and AD5, angled ±25°, about 6 cm up (`Mapping-Robot.bas` `HAS_LOW = 1`).
**12low:** a low VL53L5CX row of 8 zones with the ESP32 head (I2C). The protocol has a second
sensor (`S2`, and `K` readings; `Q` from the simulator), mapped with its own range; what the
low sensor finds, the higher one can't erase by looking over it.

## Consequences
- The robot program and the mappers handle a second sensor; the demo robot speaks it.
- The move library's builds have the add-on (`low_sensors`) and the 10low build.
- 10low is cheap and works with the controller as it is; 12low is the real fix.
- The numbers, 30 runs each with ranges: not yet re-run: the simulations by stage it came from were removed on 2026-11-27 (proposal 0079); they're redone by variant, so this needs a RoboNova variant with the low sensors. (2026-11-27: what was decided doesn't change.)
- Both are simulated only: the GP2Y0A41's conversion is a typical fit, calibrate it.
