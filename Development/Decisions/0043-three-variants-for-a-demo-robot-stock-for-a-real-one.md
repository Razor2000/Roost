# 0043. Three variants for a demo robot, stock for a real one, and the RoboNova's next step

**Date:** 2026-11-27 · **Status:** Accepted (the maintainer's, in a working session); replaces [0036](0036-few-variants-per-robot.md), and [0040](0040-a-new-robot-starts-with-stock.md)'s "the demo robots keep their four"

## Context
Decision 0036 gave every robot but the RoboNova stock, simple, middle and good, and the RoboNova
stock, current, hips-gyros and esp32-lidar. For the real arms and the Baja King those three were
plans of generic-sounding steps nobody had chosen parts for; on the demo robots simple and middle
were one or two add-ons apart; and the RoboNova's next build is now settled as two gyros, the
compass, a turning head and a grip on each hand, with the dart launcher off and no SwivelHips.

## Options
1. **Keep 0036's lists:** every step shown, most of them plans.
2. **Fewer, to what's meant:** a demo robot shows a start, a middle and a top; a real robot shows
   what it is; the RoboNova shows what it is, what it is now and what it will be next.

## Decision
Option 2 (the maintainer).

- **The demo robots** (`"example": true`): **stock**, **ok** and **good**. Ok is the old middle
  (its add-ons and notes), made from stock; good is made from ok. Simple is gone. Each kept
  variant's notes on every stage were checked to come out the same as before (`Software/robots.py`
  notes()). They stay robot-tested (Decision 0035).
- **The real robots** (the Moveo, the Thor, the Baja King, the Spider): **stock** only, as a robot
  added later starts (0040). A variant comes back when a real part is chosen.
- **The RoboNova:** **stock**, **current** (as it is now), and **gyros-head**: current with two
  balance gyros (gyro 1 on AD0 + AD4, gyro 3 on AD2 + AD6), the CMPS compass on I2C, the scanning
  head (a pan servo on ch 10, carrying the dart launcher's Sharp IR, on AD7) and a Hitec grip on each
  hand (ch 9 and 15), with the dart launcher off. Of the 2009 sensors it keeps the LED pair (AD1),
  the MaxSonar (AD3) and the tilt sensor (moved to AD5); the light sensor comes off, as all eight AD
  ports are then used. Its simulator key is 6x (IR on a pan servo + compass, stock body). Bluetooth
  stays on ERX/ETX.
- The removed variants were hand edits (Decision 0038: a true removal is deliberate), not
  `roost.json` entries. Their notes no kept variant held are dropped; the add-ons all stay.

## Consequences
- Each project page lists only variants someone means: three on a demo robot and on the RoboNova,
  one on every other real robot.
- With ch 10 taken by the head, gyros-head redoes every stage, its own notes only on Handles and
  Map (simulated, key 6x).
- AD7 is where the 2009 program read its IR remote (`Docs/Previous-Owner-Robot.md`): check what's
  on it before fitting the head's Sharp there. Gyro 3's AD6 still clashes with the voltage monitor
  (`Humanoid/RoboNova1/Addons/Gyro/README.md`).
- SwivelHips, the ESP32 head and the LiDAR are in no RoboNova variant now; the simulator's fits
  (`sim-stages.json`, esp32-lidar, head and the rest) are unchanged, so a doc naming "the esp32-lidar
  variant" means the simulator's fit.
- Reversing it: the add-ons are all still there, and 0036 says what each old variant held; the
  old notes weren't in git (nothing was committed yet), so they'd be written again.
