# Long-range IR distance sensor (Sharp GP2Y0A02YK0F)

The long-range Sharp: one of four Sharp IR sensors in the maintainer's parts box ([photo 1](../../Media/2026-12-06/sharp-sensors-1.jpg),
[photo 2](../../Media/2026-12-06/sharp-sensors-2.jpg), 2026-12-06), the one on a blue bracket with the **large square lens tubes**. The
other three (two on blue brackets, one on the dart launcher) are the 10-80 cm kind, in
[`../IR-Distance-Sensor/`](../IR-Distance-Sensor/). Identified from the photos; read the part code on
the sticker on its back to confirm it.

- **Range 20-150 cm.** Closer than about 20 cm, its reading falls again, so something very close looks
  far away. Mount it set back, or pair it with a short-range sensor.
- **Supply 4.5-5.5 V, about 33 mA.** Analogue output, about 0.4 V at 150 cm and 2.5 V at 20 cm.
  Its readings **rise as things come closer**.
- **Port:** one AD port, default **AD6** (free on the as-found robot; AD0, AD1, AD2, AD3 and AD7 are
  taken, and the low sensors use AD4 and AD5). The `pin` setting takes any of AD0 to AD7, and the fit
  check catches two sensors on one port. Run the probe to see what's free on the robot.
- **Weight:** about 5 g (the datasheet's 4.8 g), an **estimate until weighed**.
- **In the simulator:** a 20-150 cm ray (`../../../../Software/sensors.json`, `sharp-gp2y0a02`, the same
  model the scanning head uses). Its raw-to-centimetres curve is `gp2y0a02_cm` in
  `../../../../Software/Mapping/rnmap/protocol.py`, a typical part's: calibrate yours with a tape measure.
- **Status:** PC-tested only (the add-on file and the simulator). Nothing here has been tried on the robot.

## Wiring

![The long-range Sharp's three-wire lead on AD6](wiring.svg)

| Sensor's JST pin | Wire | MR-C3024 AD port |
|---|---|---|
| 1: Vo (signal) | white | **top** (S) |
| 2: GND | black | **bottom** (G) |
| 3: Vcc | red | **middle** (+5 V) |

Seen from the front (the lenses' side), the sensor's plug reads red, black, white from left to
right, as on the maintainer's leads. **Black is in the middle at the sensor, but red is in the middle at the board.** A lead crimped
straight through puts 5 V on the sensor's ground and can destroy it. The board's plug must read
black, red, white from the G edge, like a servo's.

**Before plugging it in:** with the robot on and nothing on the port, meter the port's G pin to
its middle pin: about +5 V. With the sensor fitted and looking at the ceiling, the signal reads
about 0.4 V; a hand 30 cm away, about 1.6 V.

**Optional:** a 10 µF capacitor across red and black at the sensor, as Sharp suggests, keeps the IR
LED's pulses off the 5 V line.

## roboBASIC

```basic
DIM d AS BYTE
d = AD(6)            ' 0-255, higher is closer
IF d > 100 THEN GOSUB too_close   ' about 25 cm on a typical part: measure yours
```

## Sources

- [GP2Y0A02YK0F datasheet (Sharp)](https://global.sharp/products/device/lineup/data/pdf/datasheet/gp2y0a02yk_e.pdf)
