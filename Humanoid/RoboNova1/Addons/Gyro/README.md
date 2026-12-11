# Gyro (balance)

**Hitec part:** HG-R01 robot gyro, single axis, PWM in/out (about US$89 back then; it still
turns up "unused" on eBay). The manual and Hitec support also list these as working:
- **GWS PG-03** (shown in the photos here)
- **Kondo KRG-1**: set it to *Normal* mode, not Robot mode
- **Multiplex PK-3**

**Status (2026-11-27): two GWS PG-03s here, not fitted yet.** Its add-on file is
[`addon.json`](addon.json): two gyros in the gyros-head variant (`../../Variants/Gyros-Head/variant.json`): gyro 1
(AD0 + AD4) where the tilt sensor was (it moves to AD5), gyro 3 (AD2 + AD6) in place of the light sensor. The
10 g a gyro is an estimate until they're weighed.

**AD6 clash, still to settle:** gyro 3's second port is AD6, which is also where the
[voltage monitor](../Voltage-Monitor/) goes and where every program reads the battery (and the
power ramp of proposal 0077 needs it). The four gyro pairs are fixed, and the other free pairs
take the LED-pair distance sensor (gyro 2: AD1 + AD5) or the sonar and IR remote (gyro 4:
AD3 + AD7). So fitting gyro 3 means choosing one of these: no voltage monitor in gyros-head,
moving the battery reading to another port, or giving up the AD1 sensor and using gyro 2.

## Wiring (CD2 manual p.90-93)

- Up to 4 gyros. Gyro *n* uses one AD port for the signal to the gyro and one for the signal
  back: gyro 1 = **AD0 + AD4**, gyro 2 = AD1 + AD5, gyro 3 = AD2 + AD6, gyro 4 = AD3 + AD7.
  The AD ports are the top-right header bank on the MR-C3024.
- You need a servo extension lead with a male 3-pin end for the second connection.
- Mount it flat on a shoulder (on foam tape). Rotate it 90° to switch between forward/back
  and left/right sensing.
- Setup: with the robot standing still in its default pose, turn the setup screw until the red
  and green LEDs are both on, then start with the gain at about 50%.

## What the two PG-03s look like fitted

A drawing of the two-gyro fit (not to scale, not yet built). The wire colours are the PG-03's
own lead (brown, red, orange) and a black/red/white servo extension, as in the photos here.

![Two GWS PG-03 gyros wired to AD0 + AD4 and AD2 + AD6](wiring.svg)

Which way each one faces, seen from above (as theoddrobot's guide mounts them: the front-back
gyro facing forward, the left-right one turned 90° clockwise):

![Gyro 1 facing forward on the left shoulder, gyro 3 turned 90° on the right](mounting.svg)

To fit them, with the battery unplugged:
1. **Unplug the tilt sensor from AD0 and the light sensor from AD2** (label them; they're the
   current variant's).
2. **Each gyro on a foam pad**, flat and level, label up: gyro 1 on the left shoulder facing
   forward (lead end to the back), gyro 3 on the right shoulder turned 90° clockwise (lead end
   toward the head), as in the drawing above.
3. **Gyro 1:** its own lead onto **AD0**. A servo extension's male end into its socket, the
   other end onto **AD4**.
4. **Gyro 3:** its own lead onto **AD2**, an extension from its socket onto **AD6** (see the
   clash above).
5. **Each plug ground toward the board's G mark** (brown on the gyro lead, black on the
   extension), the same way round as a servo. Check the extension's ground runs to the
   gyro socket's "−" end.
6. **Switch on, robot standing still:** turn each setup screw until its red and green LEDs are
   both on, and set each gain screw to about halfway.
7. **The program:** add `GYROSET`, `GYRODIR` and `GYROSENSE` (below). Gyro 3's servos (the hip
   and ankle rolls) take `3` in `GYROSET`. Hold the robot and tilt it gently: a servo that
   pushes the same way as the tilt needs its `GYRODIR` bit flipped.

## roboBASIC

Commands: `GYROSET` (which gyro drives each servo), `GYRODIR` (direction, 0/1),
`GYROSENSE` (0-255). Forward/back example from VJ DeLeon (theoddrobot.com). Paste it above
`MAIN:` in the template program:

```basic
GYROSET   G6A, 0, 1, 1, 0, 0, 0     ' legs: gyro 1 on ankle + knee
GYROSET   G6D, 0, 1, 1, 0, 0, 0
GYROSET   G6B, 1, 0, 0, 0, 0, 0     ' arms: gyro 1 on shoulder
GYROSET   G6C, 1, 0, 0, 0, 0, 0
GYRODIR   G6A, 0, 0, 1, 0, 0, 0
GYRODIR   G6D, 0, 0, 1, 0, 0, 0
GYRODIR   G6B, 0, 0, 0, 0, 0, 0
GYRODIR   G6C, 0, 0, 0, 0, 0, 0
GYROSENSE G6A, 0, 200, 200, 0, 0, 0
GYROSENSE G6D, 0, 200, 200, 0, 0, 0
GYROSENSE G6B, 255, 0, 0, 0, 0, 0
GYROSENSE G6C, 255, 0, 0, 0, 0, 0
```

Hitec support's own example (Multiplex PK-3):

```basic
GYRODIR   G6A,0,1,1,0,1,1
GYRODIR   G6D,1,0,0,1,0,1
GYROSENSE G6A,100,100,100,100,100,100
GYROSENSE G6D,100,100,100,100,100,100
GYROSET   G6A,5,4,0,0,0,0
GYROSET   G6D,5,4,0,0,0,0
```

## Files here

- `wiring.svg`: the wiring drawing above (two PG-03s on AD0 + AD4 and AD2 + AD6)
- `mounting.svg`: which way each gyro faces on the shoulders, seen from above

- `../../Third-Party/Addons/Gyro/theoddrobot-gyro_gws_01.jpg`: GWS PG-03 close-up (setup screw, gain screw, LEDs)
- `../../Third-Party/Addons/Gyro/theoddrobot-gyro_gws_02.jpg`, `../../Third-Party/Addons/Gyro/theoddrobot-gyro_gws_03.jpg`: the AD-port wiring and
  shoulder mounting photos from the article

## Sources

- [How to add gyros to your Robonova, theoddrobot.com (archived)](https://web.archive.org/web/2009/http://www.theoddrobot.com/2006/06/project-how-to-add-gyros-to-your.html):
  also has left/right and two-gyro code
- [Hitec support: Using Gyro (archived)](https://web.archive.org/web/2009/http://www.robonova.de/store/support/index.php?_m=knowledgebase&_a=viewarticle&kbarticleid=2)
- CD2 `manuals\robonova_robobasic\ROBONOVA-Manual-ENG.pdf`, p.90-93
- [Parallax forum: HG-R01](https://forums.parallax.com/discussion/comment/833621),
  [RobotShop forum: GWS PG-03](https://community.robotshop.com/forum/t/ssc-32-gyro-gws-pg-03-subject/17101)

## More files

- `../../Third-Party/Addons/Gyro/GWS-PG-03-Gyro-Sheet.pdf`: GWS PG-03 data sheet (4.8-6 V, 10 mA, 26 × 27 × 11 mm, setup/gain
  screws, LED)
- `../../Third-Party/Addons/Gyro/theoddrobot-how-to-add-gyros-to-robonova.pdf`: a saved copy of the full theoddrobot guide,
  with photos (from the previous owner's files)
