# Low ToF: a low 8-zone time-of-flight sensor

**Status (2026-11-29): simulated only; nothing bought or fitted.** No variant of the robot fits it yet.

A VL53L5CX mounted low on the front (about 6 cm up), its row of 8 zones looking ahead across 45°,
for the low obstacles the head's sensors look over (Decision 0018, its 12low; once the simulator's
key `7low`). It talks I2C, so it rides with the ESP32 head (`../Controller-Upgrade-ESP32/`), which
reads both, the head's and this one; the MR-C3024 can't run it.

**Setting:** `max_m`, the farthest it maps (default 1.5 m: low down, it sees the floor beyond that;
the part reads to 4 m).

Parts, mounting and the cheaper choice (two low Sharp IRs, no new controller):
[`../Low-Sensors/README.md`](../Low-Sensors/README.md).
