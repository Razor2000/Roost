# The RoboNova's own software

What's particular to the RoboNova, and what makes its programs. The shared engines are in
[`../../../Software/`](../../../Software/README.md); [`../robot.json`](../robot.json) tells them where
each of these is. Since proposal 0060 (2026-12-02) the programs you download are in
[`../Programs/`](../Programs/), one folder for each variant; its simulation is in
[`../Simulation/`](../Simulation/moves/README.md), its mapping profile is `../robonova1.json` and its wiring
`../wiring.json`.

| Here | What's in it | Status |
|---|---|---|
| [`roboBasic/`](roboBasic/README.md) | What makes the programs for the MR-C3024 (roboBASIC): the templates and their move lists, `regenerate_all.py` (writes each variant's folder in `../Programs/`), `make_probe.py` (makes `Get-It-Working.bas`) and its test, `MoveLibrary.bas` (the move library as a listing), the hand-written `Safe-Idle.bas` and the fixed factory template (copied into each variant's folder), the compile record (`compiled.json`), the roboBASIC Windows fix (`Windows-fix/`), and the previous owner's programs | `Calibration.bas` ran on the robot (2026-11-12); the rest compiled or PC-tested |
| `robot_checks.py` | Its own checks, shown on its Checks tab (the dart rules: hazard G1) | PC-tested |
| `test_robot_program.py` | The test of `Mapping-Robot.bas`, `Calibration.bas` and `Power-Test.bas` against the shared mapper | PC-tested |

Reading the HSR-8498HB servos' positions without the MR-C3024 is with the ESP32 upgrade, in
[`../Addons/Controller-Upgrade-ESP32/Servo-Position-Decoding/`](../Addons/Controller-Upgrade-ESP32/Servo-Position-Decoding/README.md).

**Not to be confused with** `../Third-Party/Install/Software/`, which holds **installers** (roboBASIC
v2.72, SimROBOT).
