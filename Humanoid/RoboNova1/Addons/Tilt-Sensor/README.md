# Tilt sensor (automatic stand-up)

**Hitec "Robonova Tilt Sensor"** (a robonova.de bestseller), on AD port 0. Hitec support's
stand-up logic:

```basic
robot_tilt:
  A = AD(0)
  IF A > 250 THEN RETURN
  IF A < 30  THEN GOTO tilt_low     ' lying one way
  IF A > 200 THEN GOTO tilt_high    ' lying the other way
  RETURN
tilt_low:
  A = AD(0)
  IF A < 30 THEN GOTO backward_standup
  RETURN
tilt_high:
  A = AD(0)
  IF A > 200 THEN GOTO forward_standup
  RETURN
```

For the stand-up motions, use the CD1 templates `30_Forward Get Up` and `31_Backward Get Up`.

## DIY version (David Buckley)

Two mercury tilt switches on one AD input:

```
5V --4.7k--+-- AD input
           +--10k--- S-Bk (back switch) --- 0V
           +--2.7k-- S-Fd (front switch) -- 0V
```

| Robot | Switches | AD voltage |
|---|---|---|
| Upright | both open | 1.56 V |
| Face down | front closed | 1.93 V |
| Face up | back closed | 3.4 V |
| Upside down | both closed | 0 V |

A modern analogue accelerometer breakout on one AD port does the same job without mercury.

## Files here

- `../../Third-Party/Addons/Tilt-Sensor/DavidBuckley-RN-TiltSensor2.jpg`, `3.jpg`, `4.jpg`: his build, fitted beside the MR-C3024.
  Photo 2 also shows the controller's serial jack, top-left.

## Sources

- [Hitec support: Using Tilt Sensor (archived)](https://web.archive.org/web/2009/http://www.robonova.de/store/support/index.php?_m=knowledgebase&_a=viewarticle&kbarticleid=4)
- [David Buckley: RoboNova tilt sensor](https://davidbuckley.net/DB/RoboNova/RoboNova_files/TiltSensor.htm)

## Found: Hitec's official tilt sensor spec

`../../Third-Party/Addons/Tilt-Sensor/Hitec-Tilt-Sensor-Manual.pdf`: a capacitive liquid-based sensor,
**±60°** range, under 0.1° resolution, **5 V** regulated (3-6 V), under 1 mA, 15 × 19 mm, 5 g.
The previous owner's program reads it on **AD0**.

**The paper copy** (Tilt Sensor SA-1, #925917, dated 06-05-09), photographed 2026-12-01:
`../../Third-Party/Addons/Tilt-Sensor/Hitec-Robonova-Tilt-Sensor-SA-1-925917-paper.jpg`. It adds:
- **One axis, one AD port** (any of them; `AD(0)` for AD0). So the RoboNova's needs AD0 only
  (proposal 0094's first question, answered the same way by the maintainer).
- Wires: **yellow** signal, **red** +5 V, **brown** −.
- Its reading runs from about **213** (`BYTE`) / **855** (`INTEGER`) tipped one way to **0** tipped
  the other, so level is near the middle. The example stand-up code treats under 30 as one fall
  direction and over 200 as the other, and anything over 250 (as a `BYTE`) as no sensor.
- Fitted inside the torso, upright, beside the controller (its photos).
- Weight about 5 g and under 1 mA, as the PDF says. The add-on's `addon.json` takes those numbers
  (it had 6 g and 5 mA, on two AD ports) and one AD port (2026-12-01).

Related: the **Robonova 2-axis accelerometer #136064** manual (in `..\Accelerometer\`).
It uses 2 AD ports (X and Y; brown = GND, red = 5 V, pink = signal). It reads about **100**
(`BYTE` variable) / **400** (`INTEGER`) when level, and about **180 / 700** when tilted 90°.
