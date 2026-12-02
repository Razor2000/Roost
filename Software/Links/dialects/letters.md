# The letters dialect, version 1

How the PC drives a robot whose program takes **one letter per command** and answers with **report
lines**, ending each command with `D`. `Humanoid/RoboNova1/Programs/current/Mapping-Robot.bas`
speaks it over Bluetooth; the simulator (`Software/Mapping/rnmap/sim.py`) and the Control Room's demo
robot speak it too; any firmware can, in any language, from this page alone. You can type the letters
into any Bluetooth serial terminal.

**Version:** a robot whose `?` answer says no version speaks version 1, this page (the maintainer,
2026-11-28). A later version will say itself in that answer.

## PC to robot: one letter per command

Each robot's letters are in its profile (`Software/Mapping/rnmap/profile.py`; the RoboNova's
`Humanoid/RoboNova1/robonova1.json`), never assumed. The RoboNova's:

| Letter | Command |
|---|---|
| `W` / `S` | forward / back |
| `A` / `D` | turn left / right |
| `Q` / `E` | side-step left / right |
| `P` | stand |
| `U` | get up |
| `R` | scan only (no move) |
| `X` | servos off |
| `?` | send the header again: the `S` line (and `S2`) |

Send the next letter only after `D`.

## Robot to PC: one line each

| Line | Means |
|---|---|
| `S <sensor model>` | which distance sensor it has (the models: `rnmap/protocol.py` `SENSORS`) |
| `S2 <sensor model>` | a second sensor, low down (the head-low variant): sent just before `S` |
| `K <angle> <raw>` | the low sensor's raw AD reading (the simulator: `Q <angle> <cm>`) |
| `M <letter>` | a move finished (or was refused: then `B` follows) |
| `B` | blocked: something closer than about 15 cm ahead, so it didn't walk |
| `A <angle> <raw>` | a raw AD reading with the sensor pointed `<angle>` degrees from the front (the pan servo's position less 100; 0 with no pan servo) |
| `H <degrees>` | heading, if a heading sensor is fitted |
| `L <x cm> <y cm> [deg]` | a position fix from outside (UWB, beacons, an overhead camera), maybe with heading (`Mission/Positioning.md`) |
| `N <step>` | a calibration routine's step number (`Calibration.bas`) |
| `P <ch6> <ch12>` | a calibration routine's shoulder servo readings (the touch test) |
| `T <raw>` | the tilt sensor's reading |
| `F` | it has fallen: only `U` is obeyed then |
| `V <raw>` | the battery (AD6; volts = 10 x raw / 256) |
| `D` | done: ready for the next letter |

The simulator speaks the same lines, and `R <angle> <cm>` for readings already in centimetres.
Turning a raw reading into centimetres is the sensor's own curve (`rnmap/protocol.py`), not the dialect's.
