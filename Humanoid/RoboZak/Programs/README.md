# The RoboZak's programs

What you download onto the robot, in roboBASIC, one folder for each of its variants
(`../variants.json`): open the program in roboBASIC from the folder of the variant the robot is
now, compile it, download it. Nothing here is edited by hand:
`../Software/roboBasic/regenerate_all.py` makes every one (proposal 0060). roboBASIC writes each
program's `.obj` beside it when it compiles (kept out of git).

| Folder | The variant | Its programs |
|---|---|---|
| `stock/` | Stock: as it is now, with the RoboNova's Bluetooth module | `Get-It-Working.bas`: the controller's side of stages 2 to 4 over the Bluetooth link (4800 baud), lying down: the probe, the power ramp, the zero pose (proposal 0107) |

Which programs a variant gets is in `../robot.json` (`"programming"`, `"for_variants"`): Get-It-Working
only for a variant that talks back. Its servo directions (`DIR`) are the RoboZak's, from its CDs'
programs; they differ from the RoboNova's on the hip rolls (ch 4, 22). Status: made and checked on
the PC (roboBASIC's keyword check, 0 errors); not yet compiled or run on the robot.
