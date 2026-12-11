# Thor: a 3D-printed 6-axis robot arm (series 2)

**New here?** This is one of [Roost](../../README.md)'s robots. [Open it on the hosted copy](https://razor2000.github.io/Roost/Software/Control-Room/#robot/Arm/Thor) (nothing to install) to see its variants, stages and moves and drive its simulation; where it has got to is in the [robot table](../../README.md#the-robots); how robots, variants, add-ons and stages fit together, and how to work on it with the real robot, is in [the guide](../../Product/Guide.md).

**Status: not started.** This folder holds everything about the Thor for the shared
software (`../../Software/`): its profile, model, moves and notes, as `../../Humanoid/RoboNova1/` does for
the RoboNova. The plan for the arms is [`../../Mission/Arms.md`](../../Mission/Arms.md).

| What | Where | In the repository? |
|---|---|---|
| This README, `robot.json` (the front door: where each of its files is, `"paths"`; each one's job and writer: [`../../Software/robots.py`](../../Software/robots.py)), `firmware.json` (its controller's firmware and where the builds are) | here | Yes |
| What's next for it, in order (onto the shared G-code driver) | [`Proposals/`](Proposals/README.md) | Yes |
| Its basic moves (zero, ready, reach, turn, wave, gripper), checked against its joint limits and made into G-code by [`../../Software/Arm/`](../../Software/Arm/README.md): PC-tested 2026-11-17, never run on the arm | `moves.json`; each joint's limits in its drawing (`body.json` `"limit_deg"`), its G-code letters and units in `robot.json` `"controller"` `"gcode"` (Decision 0057) | Yes |
| The GRBL firmware fork with local edits (a "Hello!" start-up banner; generic defaults in `config.h`; a voltage example sketch) | [`Firmware/grbl-thor/`](Firmware/grbl-thor/) | **Yes**: GRBL is GPL-3.0 (its `COPYING`); AngelLM's fork, edited here |
| The project archive: AngelLM's design (V2.0 developer branch, V2.1), STL releases, extras, the latest upstream downloads | `Third-Party/Thor-developer/` (its own README compares them) | **No, linked instead**: it's all licensed (CC BY-SA 4.0 design, GPL-3.0 GRBL, MIT StepDriver, Apache-2.0 board config) but 2 GB, and it's on GitHub: [AngelLM/Thor](https://github.com/AngelLM/Thor), [AngelLM/grbl](https://github.com/AngelLM/grbl), [AngelLM/Asgard](https://github.com/AngelLM/Asgard), [AngelLM/Thor-ROS](https://github.com/AngelLM/Thor-ROS) |

Upstream: [github.com/AngelLM/Thor](https://github.com/AngelLM/Thor), documentation at
[thor.angel-lm.com](http://thor.angel-lm.com/). Stepper motors driven by a GRBL fork (G-code),
so the shared software will need a G-code driver beside the RoboNova's servo one.
