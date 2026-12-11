# BCN3D Moveo: a 3D-printed 5-axis robot arm (series 2)

**New here?** This is one of [Roost](../../README.md)'s robots. [Open it on the hosted copy](https://razor2000.github.io/Roost/Software/Control-Room/#robot/Arm/Moveo) (nothing to install) to see its variants, stages and moves and drive its simulation; where it has got to is in the [robot table](../../README.md#the-robots); how robots, variants, add-ons and stages fit together, and how to work on it with the real robot, is in [the guide](../../Product/Guide.md).

**Status: not started.** This folder holds everything about the Moveo for the shared
software (`../../Software/`): its profile, model, moves and notes, as `../../Humanoid/RoboNova1/` does for
the RoboNova. The plan for the arms is [`../../Mission/Arms.md`](../../Mission/Arms.md).

| What | Where | In the repository? |
|---|---|---|
| This README, `robot.json` (the front door: where each of its files is, `"paths"`; each one's job and writer: [`../../Software/robots.py`](../../Software/robots.py)), `firmware.json` (its controller's firmware and where the builds are) | here | Yes |
| What's next for it, in order (onto the shared G-code driver) | [`Proposals/`](Proposals/README.md) | Yes |
| Its basic moves (zero, ready, reach, turn, wave, gripper), checked against its joint limits by [`../../Software/Arm/`](../../Software/Arm/README.md): PC-tested 2026-11-17, never run on the arm. No G-code yet: its axis letters and units aren't known | `moves.json`; each joint's limits in its drawing (`body.json` `"limit_deg"`), its G-code letters and units in `robot.json` `"controller"` `"gcode"` (Decision 0057) | Yes |
| The build pack: BCN3D's official files (manual, BOM, STL, SolidWorks, Marlin firmware) and community projects | `Third-Party/BCN3D-Moveo-master/` (its own README) | **No, linked instead**: BCN3D's files are MIT (the community projects too: moveo_ros, Movens), but it's 1.2 GB and on GitHub: [BCN3D/BCN3D-Moveo](https://github.com/BCN3D/BCN3D-Moveo) |

Upstream: [github.com/BCN3D/BCN3D-Moveo](https://github.com/BCN3D/BCN3D-Moveo). Arduino Mega +
RAMPS 1.4 with stepper motors, so the shared software will need a stepper driver beside the
RoboNova's servo one.
