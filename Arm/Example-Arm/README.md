# Example arm (a small desktop arm)

**An example, not a real robot:** a desktop arm with five joints and a gripper on hobby servos (the gripper is the grip add-on, which every variant carries: Decision 0045).
It has a move library the shared arm engine checks and shows the G-code for
([`moves.json`](moves.json), [`../../Software/Arm/`](../../Software/Arm/README.md)), a profile so
the Control Room lists it ([`arm-example.json`](arm-example.json)), and the wiring the Control
Room's probe uses for its demo robot ([`wiring.json`](wiring.json)). It stands in for a new arm
until one has a folder of its own. The Moveo and Thor are real arms with their own folders
([`../Moveo/`](../Moveo/README.md), [`../Thor/`](../Thor/README.md)).

Every kind of robot has an example folder like this one (proposal
0001). To add a real arm, copy this
folder to `Arm/<Name>/`, take out `"example": true`, set its joints, G-code letters and units in
its drawing (`body.json` `"limit_deg"`) and `robot.json` (`"controller"` `"gcode"`), and measure the guesses.

| File | Its job | Written by |
|---|---|---|
| [`robot.json`](robot.json) | The front door: what it is, where its files are (`"paths"`; [`../../Software/robots.py`](../../Software/robots.py)), its controller's G-code letters, units, gripper command and feed (`"controller"` `"gcode"`) and its moves' margin (`"arm"`); each joint's limits are in its drawing, [`body.json`](body.json) (`"limit_deg"`, Decision 0057) | typed |
| [`moves.json`](moves.json) | Its basic moves (and `pick_place`, which carries a block: proposal 0085) (the same as the Moveo's and Thor's), for the arm engine | typed |
| [`arm-example.json`](arm-example.json) | Its profile for the Control Room (`"maps": false`: an arm is never mapped) | typed, or saved (✎ Robot) |
| [`wiring.json`](wiring.json) | Which channel each joint is on, for the probe and its demo robot | made from its drawing by Software/body.py --wiring (✎ Robot and the probe save into the drawing) |
| [`body.json`](body.json) | **Its body diagram** (`../../Software/body.py`, proposal 0049): each part on the arm outline, what it hangs from, how it turns and how far (narrow ranges, every value a guess); the template a new arm starts from. Gives `wiring.json` exactly (`check_all.py`) | typed (later saved: the Add a robot page) |
| [`Simulation/example-arm.urdf`](Simulation/example-arm.urdf) | Its block model for the physics, upright at zero, made from `body.json` (`../../Software/Simulation/urdf/block_urdf.py`). Its servos, desk and payloads are `robot.json` `"physics"`; it moves in `../../Software/Simulation/physics/arm_physics.py`, clamped to a desk (proposal 0085) | generated: never edit |
| `Simulation/results.md`, `results.json` | Its move check: each move on each variant, `pick_place` at 0, 50 and 100 g (`../../Software/Simulation/physics/matrix.py`; the Experiments tab's + Move check; scheduled, not run yet) | generated |
| [`Variants/`](Variants/) | Its variants, a folder each (`variant.json`; robot.json's `"variants"` says what's about all of them) (made from the generic add-ons, `../../Software/Addons/`) and their notes on the shared stages | typed, or saved (✎ Robot, Stages) |

```bash
.venv/Scripts/python.exe Software/Arm/arm_moves.py Arm/Example-Arm               # check its moves
.venv/Scripts/python.exe Software/Arm/arm_moves.py Arm/Example-Arm --gcode wave  # one move's G-code
```

Status: every stage marked robot-tested, as a demo robot that's ready to use straight away
([Decision 0035](../../Development/Decisions/0035-demo-robots-marked-robot-tested.md)); it has never run on a real robot.
