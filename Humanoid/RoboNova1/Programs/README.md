# The RoboNova's programs

What you download onto the robot, in roboBASIC, one folder for each of its variants
(`../Variants/`): open the program in roboBASIC from the folder of the variant the robot is
now, compile it, download it. Nothing here is a template or a script, and nothing is edited by
hand: `../Software/roboBasic/regenerate_all.py` makes every one (proposal 0060). roboBASIC writes
each program's `.obj` beside it when it compiles (kept out of git).

| Folder | The variant | Its programs |
|---|---|---|
| `stock/` | Stock: as Hitec made it | `Zero-Check.bas`, `Speed-Test.bas`, `Power-Test.bas`, `Calibration-Simple.bas`, `Calibration.bas`, `Routines.bas`, `Safe-Idle.bas`, `Owner-Safe-Start.bas`, `Overall-Template-v272-fixed.bas` (the factory program) |
| `current/` | Current: as it is now, with the Bluetooth module | Stock's, but for `Zero-Check.bas`, `Speed-Test.bas` and `Calibration-Simple.bas` (kept inside `Get-It-Working.bas`, proposal 0116); and `Get-It-Working.bas` and `Mapping-Robot.bas` (they answer over the Bluetooth module) |
| `gyros-head/` | Gyros, compass, turning head | as Current |

Which programs a variant gets is in `../robot.json` (`"programming"`, `"for_variants"`). Until
proposal 0096, each variant's copy is the same text; then each is made for its own channels.

Which program is for which stage: the stage's step on the robot's project page in the Control Room
says, and its *Open the program* button opens the Program tab on it. What was compiled and what's on
the robot is recorded there, in each variant's own folder (`../Variants/<Folder>/compiled.json`, proposal 0115).
