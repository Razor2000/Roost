# BCN3D Moveo: a 3D-printed 5-axis robot arm (series 2)

**Status: not started.** This folder will hold everything about the Moveo for the shared
software (`../../Software/`): its profile, model, moves and notes, as `../../Humanoid/RoboNova1/` does for
the RoboNova. The plan for the arms is [`../../Mission/Arms.md`](../../Mission/Arms.md).

| What | Where | In the repository? |
|---|---|---|
| This README, `robot.json` (the front door: where each of its files is, `"paths"`; each one's job and writer: [`../../Software/robots.py`](../../Software/robots.py)), `firmware.json` (its controller's firmware and where the builds are) | here | Yes |
| What's next for it, in order (onto the shared G-code driver) | [`Proposals/`](Proposals/README.md) | Yes |
| Its basic moves (zero, ready, reach, turn, wave, gripper), checked against its joint limits by [`../../Software/Arm/`](../../Software/Arm/README.md): PC-tested 2026-11-17, never run on the arm. No G-code yet: its axis letters and units aren't known | `moves.json`; joints and limits in `robot.json` `"arm"` | Yes |
| The build pack: BCN3D's official files (manual, BOM, STL, SolidWorks, Marlin firmware) and community projects | `Third-Party/BCN3D-Moveo-master/` (its own README) | **No, linked instead**: BCN3D's files are MIT (the community projects too: moveo_ros, Movens), but it's 1.2 GB and on GitHub: [BCN3D/BCN3D-Moveo](https://github.com/BCN3D/BCN3D-Moveo) |

Upstream: [github.com/BCN3D/BCN3D-Moveo](https://github.com/BCN3D/BCN3D-Moveo). Arduino Mega +
RAMPS 1.4 with stepper motors, so the shared software will need a stepper driver beside the
RoboNova's servo one.
