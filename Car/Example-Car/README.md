# Example car (front-wheel steering)

**An example, not a real robot:** a profile for the shared mapper and simulator
([`car-example.json`](car-example.json)), and the wiring the Control Room's probe uses for its demo robot
([`wiring.json`](wiring.json)). It stands in for series 2's cars, until a real one maps (the Baja King: ../Tamiya-Baja-King/).

Every kind of robot has an example folder like this one (proposal
[0001](../../Development/Proposals/0001-one-robot-configuration.md)): to add a real car, copy it
to `Car/<Name>/`, take out `"example": true`, and measure the guesses
(`../../Software/Mapping/README.md`, "Adding a robot").

| File | Its job | Written by |
|---|---|---|
| [`robot.json`](robot.json) | The front door: what it is, and where its files are (`"paths"`; [`../../Software/robots.py`](../../Software/robots.py)) | typed |
| [`car-example.json`](car-example.json) | Its profile: size, moves and command letters, for the mapper (`../../Software/Mapping/rnmap/profile.py`); its `stop_m` (17 cm, from its move check's `stop_from_top`) keeps it that far from an arena's drops | typed, or saved (✎ Robot) |
| [`wiring.json`](wiring.json) | Which channel and AD port each part is on, for the probe and its demo robot | made from its drawing by Software/body.py --wiring (✎ Robot and the probe save into the drawing) |
| [`body.json`](body.json) | **Its body diagram** (`../../Software/body.py`, proposal 0049): each part on the car outline, what it hangs from, how it turns and how far (narrow ranges, every value a guess); the template a new car starts from. Gives `wiring.json` exactly (`check_all.py`) | typed (later saved: the Add a robot page) |
| [`Simulation/example-car.urdf`](Simulation/example-car.urdf) | Its block model for the physics: the chassis, the steering, four wheels on their own joints, 400 g, made from `body.json` (`../../Software/Simulation/urdf/block_urdf.py`). How it drives (wheel size, top speed, torque, the steering servo) is `robot.json` `"drive"`; it drives in `../../Software/Simulation/physics/drive.py` (proposal 0084) | generated: never edit |
| [`Simulation/drives.json`](Simulation/drives.json) | **Its drives** for the move check: 30 cm forward and back, full lock each way, a stop from top speed (proposal 0084) | typed |
| `Simulation/results.md`, `results.json` | Its move check: each drive on each variant, with what each measured beside its profile's (`../../Software/Simulation/physics/matrix.py`; the Experiments tab's + Move check; scheduled, not run yet) | generated |
| [`body-ok.json`](body-ok.json) | The Ok variant's drawing: the stock car with its scanner's pan servo (ch 2, the scanner add-on's: Decision 0045), the front distance sensor on it. Stock's front sensor is fixed | typed |

Status: every stage marked robot-tested, as a demo robot that's ready to use straight away
([Decision 0035](../../Development/Decisions/0035-demo-robots-marked-robot-tested.md)); it has never run on a real robot.
