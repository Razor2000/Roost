# The test robots

The robots the developers' check (`Development/check_all.py`) tests the software on, and only these
(proposal 0099). Each is **frozen**: copied once and never changed by the Control Room, never
listed on the Roost, and registered for a test only (`robots.TEST_ROBOTS`, `Software/Mapping/testbots.py`).
A change made to a real or demo robot in the app can then never make the check fail; a failing
check means the code, or a test robot, is wrong.

| Folder | What it is |
|---|---|
| `humanoid/` | The example humanoid, frozen 2026-12-01 |
| `arm/` | The example arm, frozen 2026-12-01 |
| `car/` | The example car, frozen 2026-12-01 |
| `quadcopter/` | The example quadcopter, frozen 2026-12-01 |
| `hexapod/` | The example spider, frozen 2026-12-01 |
| `test_nova/` | The test RoboNova (proposal 0089): the RoboNova's variants, profile, URDF (without its meshes), move library, joint map and add-ons as they were on 2026-12-01, a few of its programs (`Software/roboBasic/`, `Software/Robot-Probe/`: Mapping-Robot with its template, Calibration, Routines, Safe-Idle, Probe, for the Program tab's tests), its filming sessions' timelines (`Mission/sessions-built.json`, for the camera page's `test_breakdown.js`), with physics results of its own (`measured.json`) in which every mapper move passes, so the arena tests go through the real physics check |
| `test_robot/` | A small humanoid with a block URDF, for the physics-ready tests (`test_physics_ready.py`) |

What a test robot doesn't cover goes untested by `check_all.py` (the maintainer, 2026-12-01): each
real robot's own checks run in the Control Room instead (proposal 0099, [`../checks.py`](../checks.py)), like the
Thor's G-code against Asgard's (`Arm/Thor/test_thor_gcode.py`) and the RoboNova's dart rules
(`Humanoid/RoboNova1/Software/robot_checks.py`). To change a test robot,
change it here on purpose, with the tests that use it; never copy a robot over it to "update" it.
