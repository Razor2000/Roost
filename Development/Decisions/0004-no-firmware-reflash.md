# 0004. Keep the RoboNova controller's firmware 2.7; never reflash

**Date:** 2026-11-09 · **Status:** Accepted

## Context
The MR-C3024 reports firmware 2.7 (factory label "V2.5"). It may be i-Bot's custom LCD
firmware or Hitec's 2.72 upgrade; the files to reflash either exist.

## Options
- Reflash to a known version.
- **Leave it, and use roboBASIC v2.72**, which works with it.

## Decision
Leave it. Programs compile and run on it (`Calibration.bas`, robot-tested 2026-11-12).

## Consequences
- No risk of bricking the only controller.
- Some uncertainty about which firmware it is; the LCD's behaviour may depend on it.
- Revisit only if a needed feature is missing, and then with a spare controller or a tested
  recovery path.
