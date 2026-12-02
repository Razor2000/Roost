# Example quadcopter (indoor, prop guards)

**An example, not a real robot:** a profile for the shared mapper and simulator
([`quadcopter-example.json`](quadcopter-example.json)), and the wiring the Control Room's probe uses for its demo robot
([`wiring.json`](wiring.json)). It stands in for a flying robot, until there is one (propellers off for every bench test: Development/Hazard-Log.md, Q1). Since proposal [0083](../../Development/Proposals/0083-the-example-quadcopter-on-the-physics-check.md) it's a **desktop micro quad**: 75 mm across its motors, in ducts, about 35 g on a 1S pack, flying in a desk-sized box.

Every kind of robot has an example folder like this one (proposal
[0001](../../Development/Proposals/0001-one-robot-configuration.md)): to add a real quadcopter, copy it
to `Flying/<Name>/`, take out `"example": true`, and measure the guesses
(`../../Software/Mapping/README.md`, "Adding a robot").

| File | Its job | Written by |
|---|---|---|
| [`robot.json`](robot.json) | The front door: what it is, and where its files are (`"paths"`; [`../../Software/robots.py`](../../Software/robots.py)) | typed |
| [`quadcopter-example.json`](quadcopter-example.json) | Its profile: size, moves and command letters, for the mapper (`../../Software/Mapping/rnmap/profile.py`) | typed, or saved (✎ Robot) |
| [`wiring.json`](wiring.json) | Which channel and AD port each part is on, for the probe and its demo robot | made from its drawing by Software/body.py --wiring (✎ Robot and the probe save into the drawing) |
| [`body.json`](body.json) | **Its body diagram** (`../../Software/body.py`, proposal 0049): each part on the quadcopter outline, what it hangs from, how it turns and how far (narrow ranges, every value a guess); the template a new quadcopter starts from. Gives `wiring.json` exactly (`check_all.py`) | typed (later saved: the Add a robot page) |
| [`Simulation/example-quadcopter.urdf`](Simulation/example-quadcopter.urdf) | Its block model for the physics: one frame, 84 mm across and 35 g, made from `body.json` (`../../Software/Simulation/urdf/block_urdf.py`). Its motors' thrust, its 1S battery and its mounts are in `robot.json` (`"thrust"`, `"electrics"`, `"mounts_at"`); it flies in `../../Software/Simulation/physics/flight.py` (proposal 0083) | generated: never edit |
| [`Simulation/flights.json`](Simulation/flights.json) | **Its flights** for the move check: `desk_hop` (take off to 30 cm, hover 10 s, turn 90°, 20 cm each way, land), as targets the simulated flight controller follows (proposal 0083) | typed |
| `Simulation/results.md`, `results.json` | Its move check: each flight on each variant, and their hover sheets (`../../Software/Simulation/physics/matrix.py`; the Experiments tab's + Move check; scheduled, not run yet) | generated |

Status: every stage marked robot-tested, as a demo robot that's ready to use straight away
([Decision 0035](../../Development/Decisions/0035-demo-robots-marked-robot-tested.md)); it has never run on a real robot.
