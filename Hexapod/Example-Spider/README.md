# Example hexapod (spider)

**An example, not a real robot:** a hexapod with **18 servos** (a hip, a knee and an ankle on
each leg, the usual kit hexapod), with a profile for the shared mapper and simulator
([`hexapod-example.json`](hexapod-example.json)), and the wiring the Control Room's probe uses for its demo robot
([`wiring.json`](wiring.json)). It stands in for series 3's spider, until it's built (../Spider/).

Every kind of robot has an example folder like this one (proposal
[0001](../../Development/Proposals/0001-one-robot-configuration.md)): to add a real hexapod, copy it
to `Hexapod/<Name>/`, take out `"example": true`, and measure the guesses
(`../../Software/Mapping/README.md`, "Adding a robot").

| File | Its job | Written by |
|---|---|---|
| [`robot.json`](robot.json) | The front door: what it is, and where its files are (`"paths"`; [`../../Software/robots.py`](../../Software/robots.py)) | typed |
| [`hexapod-example.json`](hexapod-example.json) | Its profile: size, moves and command letters, for the mapper (`../../Software/Mapping/rnmap/profile.py`) | typed, or saved (✎ Robot) |
| [`wiring.json`](wiring.json) | Which channel and AD port each part is on, for the probe and its demo robot | made from its drawing by Software/body.py --wiring (✎ Robot and the probe save into the drawing) |
| [`Simulation/example-spider.urdf`](Simulation/example-spider.urdf) | Its model for the physics: a block URDF made from its drawing (`../../Software/Simulation/urdf/block_urdf.py`; never edited by hand), a ball under each foot (proposal 0082) | generated |
| [`Simulation/moves.json`](Simulation/moves.json) | Its moves: stand, sit, the tripod walk and turn each way, the wave walk, each frame's centre of mass checked inside its feet (`../../Software/Simulation/moves/hexapod_moves.py`; never edited by hand) | generated |
| [`Simulation/joint_map.csv`](Simulation/joint_map.csv) | Each servo's channel, joint and where 100 puts it, from its drawing's `joint_map`s (knees level, ankles hanging straight down) | generated from `body.json` |
| [`body.json`](body.json) | **Its body diagram** (`../../Software/body.py`, proposal 0049): each part on the hexapod outline, what it hangs from, how it turns and how far (narrow ranges, every value a guess); the template a new hexapod starts from. Gives `wiring.json` exactly (`check_all.py`) | typed (later saved: the Add a robot page) |

Status: every stage marked robot-tested, as a demo robot that's ready to use straight away
([Decision 0035](../../Development/Decisions/0035-demo-robots-marked-robot-tested.md)); it has never run on a real robot.
