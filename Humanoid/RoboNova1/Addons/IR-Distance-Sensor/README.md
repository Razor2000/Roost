# IR distance sensor (PSD)

**Hitec/Multiplex "IR Distance Measuring Sensor"**, built on the **Sharp GP2D12**.

- Range 10-80 cm. Below 10 cm it returns junk values. Allow about ±10% error.
- Supply 4.5-5.5 V, about 50 mA average, analogue output, no extra circuit needed.
- 3 wires: **Signal / 5V / GND**, into any AD port.

Read it with `AD(n)`. Example from the forums:

```basic
a = AD(0)
IF a > 100 THEN GOSUB back_up     ' something closer than ~20 cm
```

**Modern equivalent:** Sharp GP2Y0A21YK0F, with the same range and the same 3 wires.

The maintainer has three of this kind (two on blue brackets, one on the dart launcher: [the photo](../../Media/2026-12-06/sharp-sensors-1.jpg))
and a long-range one, [`../IR-Distance-Long-Range/`](../IR-Distance-Long-Range/), whose README has the wiring
for all of them: at the sensor black is the middle wire, at the AD port red is.

## Files here

- `../../Third-Party/Addons/IR-Distance-Sensor/Hitec-IR-Distance-Sensor-ir_sensor.pdf`: the official one-page sheet (features, specs,
  connection and mounting photos), from the 2007 robonova.de archive

## Sources

- [ir_sensor.pdf (archived)](https://web.archive.org/web/2007/http://www.robonova.de/store/down/download/files/ir_sensor.pdf)
- [Robonova-1 with Sharp GP2D12 (video)](https://www.youtube.com/watch?v=4gPgBwCm82g)
- [GP2D12 datasheet](https://dtsheet.com/doc/314662/sharp-gp2d12)

## Programs (in `programs\`)

From [sc-robonova-archive](https://github.com/sherckuith/sc-robonova-archive), untested by the
archive author:
- `walking_with_distance_sensor.bas`: walks on its own, using a "head" made from a Sharp
  distance sensor on a servo to scan for obstacles (see `..\Extra-Servos\` for the head servo
  channel).
- `Walker.bas`: another sensor-guided walker. The archive author thinks it's probably the better
  of the two.
