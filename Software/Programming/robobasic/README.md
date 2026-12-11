# roboBASIC programs made for a variant

Shared by every robot programmed in roboBASIC (the MR-C3024 family: the RoboNova, the RoboZak).
A robot's templates say **what** they mean (a step, a reading, the next command); the maker writes
**how**, for the variant's ports and add-ons (proposal 0080, group E; Decision 0051 for where the
made programs go).

| File | What it is |
|---|---|
| `reader.py` | Reads a roboBASIC program's moves as servo keyframes: a small interpreter, set up with the robot by `setup(robot.json's data)` (its standing pose, its servos' top speed; its `"robobasic"` section's end labels and file encoding, Shift-JIS for a Japanese maker's files). Proposal 0104 |
| `writer.py` | Writes a robot's move library as `mv_` subroutines (a listing, or into a template's `'@LIBRARY_MOVES@`) and proves they read back as the library |
| `check.py` | Checks a program uses only its library's moves (its body channels, its logic routines and a channel that may move alone come in); `call_graph` |
| `switch.py` | Switches an old program onto its library (told which robot by `use()`) |
| `keywords.py` | roboBASIC v2.72's keywords (a name that is one doesn't compile) |
| `probe.py` | Makes `Get-It-Working.bas` (stages 2 to 4 over the Bluetooth link, proposal 0107) for any MR-C3024 robot, told its servo directions (`dirs_of`: its `robot.json` `"programming"` `"dirs"`) and the channels never moved together (its add-ons' `never_grouped`); from the RoboNova's `make_probe.py`, moved here 2026-12-03 when the RoboZak needed it |
| `regenerate.py` | The shared part of every roboBASIC robot's program maker (proposal 0119 F1): which programs each variant's folder holds (`for_variants`), the plain `Get-It-Working.bas` from a robot's own files (`probe_program`), writing them (CRLF, latin-1) in place or into a folder for the checks (`regenerate`), the command line (`main`). A robot's `regenerate_all.py` keeps only its own templates and rules |
| `test_robobasic.py` | Their test, on a made-up robot: none of them reads a robot's folder |
| `maker.py` | Makes a template into a variant's program: `plan()` (what the variant answers by, hears and reads), `make()`, `missing()` (what a program needs that a variant hasn't), the commands list's check. Called by a robot's regenerate script (the RoboNova's `regenerate_all.py`, with `regenerate.py`) and by the Program tab (`../programs.py`) |
| `routines/say-uart.bas` | Answering over a live link: `N <step>`, `<letter> <reading>` (the letters dialect), its baud from the port |
| `routines/say-buzzer.bas` | Answering by beeps: a step counted only where the template marks it; readings left out. Its pitches are **provisional** until they're picked at the robot (step F1) |
| `routines/say-display.bas` | Answering on the LCD |
| `routines/say-none.bas` | A variant with no way to answer: the routines say nothing |
| `routines/hear-uart.bas`, `routines/hear-ir.bas` | Commands from the link, and from the IR remote (its keys from the robot's `commands.json`) |
| `test_maker.py` | Its test, on the test RoboNova (`../../Testbots/test_nova/`), each made program run in the roboBASIC interpreter |

**A template** (in the robot's own folder) uses these, and never names a port, a sensor or a
threshold:

```basic
' Needs: live, distance          ' what it needs: live, answers, commands, distance, tilt, light
'@DECLARE@                       ' the variant's header and the routines' DIMs go here
SayStep = 3 : SayCount = 1 : GOSUB say_step
GOSUB read_distance               ' Dist, Blocked
GOSUB hear_command                ' Cmd (0 for none)
GOSUB do_command                  ' the command's move, or the program's own cmd_<name> routine
'@ROUTINES@                      ' the routines go here (before '@LIBRARY_MOVES@)
```

**What it reads, and how:** each sensing add-on fitted to the variant, on the pin its place gives,
by its sensor model's `"robobasic"` section (`../../sensors.json`) or its own `"program"` section
(`../../addons.py`); a threshold measured on the robot is kept with the sensor's part in the
variant's body drawing (`"blocked"`) and wins over the model's. What it can't read yet (the compass,
a scan whose sensor's pin isn't placed) is left out, and the made program's header says what and why.

**Status:** PC-tested (`test_maker.py`). No robot's templates use it yet: the RoboNova's are
rewritten to (its proposal 0081, phase 6, and 0096). The roboBASIC tools themselves (the reader,
the move writer) are here since proposal 0104 (2026-12-02): a robot keeps only its own library, templates and designs, and
its scripts (the RoboNova's `bas_moves.py`, `gen_bas.py`, `check_program.py`, `switch_program.py`) are thin, set up with it.
