# Robonova 2-axis accelerometer #136064

Hitec/Multiplex's accelerometer for the RoboNova. The manual (`../../Third-Party/Addons/Accelerometer/Hitec-2-axis-Accelerometer-136064.pdf`,
2006) is kept with the RoboNova's other people's files.

- **Uses 2 AD ports**, one for X and one for Y; any of AD0-AD7.
- **Wiring:** brown = GND, red = 5 V, pink = signal.
- **Readings:** about **100** with a `BYTE` variable (**400** with `INTEGER`) when level, and about
  **180 / 700** when tilted 90°.
- Features: 2 mg resolution at 60 Hz, low power, axes aligned within 0.1°.

```basic
DIM A AS INTEGER
DIM B AS INTEGER
A = AD(0)   ' X axis (whichever port you used)
B = AD(1)   ' Y axis
```

It does the same job as the tilt sensor (detecting a fall, see `..\Tilt-Sensor\`) but covers
both directions, and can also detect smaller leans.
