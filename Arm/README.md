# <img src="logo.svg" width="40" alt="" align="top"> Arms

The kind folder for robot arms: each one has its own folder in here, `Arm/<Name>/`, with a
`robot.json` (Decision 0026; `../Software/robots.py` finds it, named by its path, e.g.
`Arm/Thor`). The shared arm engine is [`../Software/Arm/`](../Software/Arm/README.md); the plan
is [`../Mission/Arms.md`](../Mission/Arms.md).

| Folder | Arm | Status |
|---|---|---|
| [`Moveo/`](Moveo/README.md) | BCN3D Moveo, a 5-axis printed arm (steppers, Marlin) | Not started: build pack downloaded |
| [`Thor/`](Thor/README.md) | Thor, a 6-axis printed arm (steppers, GRBL) | Not started: project archive here |
| [`Example-Arm/`](Example-Arm/README.md) | Example arm: a 5-joint desktop arm with a gripper, to copy for a new arm | A demo robot: marked robot-tested (Decision 0035) |

Each arm's downloaded build files are in its `Third-Party/` folder, kept out of git.
