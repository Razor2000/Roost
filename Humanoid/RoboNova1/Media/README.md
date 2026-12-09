# Media: the RoboNova's photos

`Previous-Owner-Videos\`: two phone videos the previous owner (the maintainer) recorded on 2009-10-08,
probably showing the robot. They're `.3GP` files, so open them with VLC (or the Windows Media
Player app).

## Photos of your robot (2026-11-09)

| Photo | Shows |
|---|---|
| `3919.jpg` | Dart launcher on the front of the right grip, side view, with tape measure |
| `3920.jpg` | Dart launcher from above: grip-horn mount, barrel, Sharp IR sensor, trigger servo |
| `3921.jpg` | Dart launcher from the front: barrel, Sharp IR sensor, Futaba S3115 trigger servo |
| `3922.jpg` | Dart launcher from behind: Sharp sensor circuit board, trigger servo, cross-hair pivot cap |
| `3923.jpg` | Front of the chest: MaxSonar EZ1 in the chest plate; head; the LED-pair distance sensor |
| `3924.jpg` | Head and shoulder: probable IR receiver on the head; light sensor and the LED-pair distance sensor on the shoulder; a loose 3-pin lead |
| `3925.jpg` | Back cover open: MR-C3024 board (chip label "V2.5 08.04"), Multiplex tilt sensor #136062, wiring |

| `002.jpg` | Chest cover off, from above the shoulders: the **Hitec Bluetooth module's submodule** (green board with mini-USB socket and white serial connector, in clear heat-shrink on red Velcro) inside the chest just under the head; a hip servo below |

## Clips from 2026-11-19: the first power test

In `2026-11-19/`, **kept out of git** (`.gitignore`): phone clips, 1080p, no narration.

| Video | Length | Shows |
|---|---|---|
| `001.mp4` | 55 s | `Power-Test.bas` compiled and uploaded in roboBASIC; the LCD showing "Power test" and "Meter, then key"; the watt meter on the bench supply |
| `002.mp4` | 1 min 49 s | The power test running: the robot stands and walks beside the watt meter, then **falls during the walk** (about 1:34) and is laid down for the get-ups. The meter is too small and blurred in shot to read |

| `003.mp4` | 3 min 4 s | The power test without walks: steps 1-8 done (crouch, stand, sit/stand, bow, shoulder rolls), then the robot **falls backwards in step 9** (arms up, the dart launcher's arm raised). The meter, close up, held **5.97-5.98 V** with 3.2-5.8 W (about 0.5-1.0 A) at the pauses; its current and peak lines are lost in the glare. **Sound removed** 2026-11-19 (the original is in the Recycle Bin) |

The fall in `002.mp4` is why the power test no longer walks (`../Mission/Power-Test.md`).

## Clips and photos from 2026-12-02 to 2026-12-06: power, zero points, the Sharps

The maintainer's, in git: each video made smaller by the project's one setting (720p, H.264, no sound:
[`../../../Media/README.md`](../../../Media/README.md), "Videos"); the phone's originals, with their sound, stay
on the maintainer's PC (`Media/Private/2026-12/`).

| File | Shows |
|---|---|
| [`2026-12-02/power-test-meter.mp4`](2026-12-02/power-test-meter.mp4) | 53 s: the watt meter close up through the power test without walks ([`../Mission/Power-Test.md`](../Mission/Power-Test.md)) |
| [`2026-12-04/power-test-lying-down.mp4`](2026-12-04/power-test-lying-down.mp4) | 26 s: the robot on the bench supply, lying down, beside the supply |
| [`2026-12-06/zero-points.mp4`](2026-12-06/zero-points.mp4) | 45 s: roboBASIC's *Set Zero Point* window, the zero points it held (about 23 s in); the window is **Hitec's** (roboBASIC v2.72), filmed by the maintainer |
| [`2026-12-06/zero-points.jpg`](2026-12-06/zero-points.jpg) | The same window after **Write Settings**: the values recorded in [`../Mission/Checks.md`](../Mission/Checks.md) (Hitec's window, as above) |
| [`2026-12-06/sharp-sensors-1.jpg`](2026-12-06/sharp-sensors-1.jpg), [`-2.jpg`](2026-12-06/sharp-sensors-2.jpg) | The four Sharp IR sensors from the parts box: the long-range one ([`../Addons/IR-Distance-Long-Range/`](../Addons/IR-Distance-Long-Range/README.md)) and three 10-80 cm ones, one on the dart launcher |

## The course clips and videos

The maintainer's clips (`001.mp4`-`005.mp4`: the manual, the case, the darts, the workbench,
the course) and the project's videos moved to the root `Media/` on 2026-11-15: [`../../../Media/`](../../../Media/README.md).

What they show is written up in `Docs\Previous-Owner-Robot.md`, `Addons\Dart-Launcher\README.md`
and `Addons\Bluetooth\README.md`.

**Location data removed (2026-11-10):** the phone stored GPS coordinates in each photo. They
were blanked so the photos can be published; the image data is untouched, and no copies
with the location were kept. The photos' Google "Content Credentials" now show them as
edited, because of this change.

`Previous-Owner-Videos\`: two phone videos from 2009 of the robot running the original
program (the "previous owner" is the maintainer; see `..\Docs\Previous-Owner-Robot.md`).
