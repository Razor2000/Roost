# The previous owner's programs (2009)

The "previous owner" is this project's maintainer: these are their own 2009 programs. They're
built on Hitec's RoboNova template program, and `Full - with remote.bas` includes Matt Bauer's
exercise routines. `../../../Third-Party/Software/roboBasic/Previous-Owner/Exercise.bas` is Matt Bauer's demo itself, so it's kept out of the public
repository (see `..\..\..\THIRD-PARTY.md`).

| File | What it is |
|---|---|
| **`Full - with remote.bas`** | The owner's main program (3,551 lines, last compiled 2009-11-20), **probably what's loaded on the robot now**. It drives their LCD, tilt sensor, two distance sensors, light sensor, a voltage check on AD6 (switched off, and nothing is plugged in there) and the "dart launcher" arm, from the IR remote. Details and the remote key map are in `..\..\..\Docs\Previous-Owner-Robot.md`. |
| `../../../Third-Party/Software/roboBasic/Previous-Owner/Exercise.bas` | Matt Bauer's exercise demo (push-ups, crunches, leg lifts…). Remote key 2 runs the sequence. Includes gyro on/off routines. |
| `new.bas` | Factory template plus a battery-voltage check (AD6) and tilt routines (AD5) |
| `20_Punch (owner-modified).bas`, `24_Right Hand Attack (owner-modified).bas` | Factory templates the owner edited |
| `Servo Group List.txt` | The owner's note naming each servo group: A = left leg, B = left arm (shoulder, elbow, wrist), C = right arm, D = right leg |

**Reloading** `Full - with remote.bas` puts the robot back how the owner had it. It needs the
LCD firmware described in `..\..\..\Addons\LCD-Display\`. The factory programs are in `CD1\` and
`..\..\..\Third-Party\Software\roboBasic\Movement-Templates\`.
