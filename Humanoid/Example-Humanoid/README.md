# Example humanoid (a small biped)

**An example, not a real robot:** a small biped with **16 servos**, built like the stock
RoboNova-1 (5 in each leg: hip roll, hip pitch, knee, ankle pitch, ankle roll; 3 in each arm:
shoulder pitch, shoulder roll, elbow; on the RoboNova's channels). The **18-servo** humanoid, with a hip
yaw servo at the top of each leg so it turns on the spot, is an example of its own:
[`../Example-Humanoid-18/`](../Example-Humanoid-18/README.md). It has a profile for the shared mapper and simulator
([`humanoid-example.json`](humanoid-example.json)), with the RoboNova-1's numbers
([`../RoboNova1/`](../RoboNova1/README.md)), and the wiring the Control Room's probe uses for its demo
robot ([`wiring.json`](wiring.json)). It stands in for a new humanoid until one has a folder of its own.

Every kind of robot has an example folder like this one (proposal
[0001](../../Development/Proposals/0001-one-robot-configuration.md)): to add a real humanoid, copy it
to `Humanoid/<Name>/`, take out `"example": true`, and measure the guesses
(`../../Software/Mapping/README.md`, "Adding a robot").

| File | Its job | Written by |
|---|---|---|
| [`robot.json`](robot.json) | The front door: what it is, and where its files are (`"paths"`; [`../../Software/robots.py`](../../Software/robots.py)) | typed |
| [`humanoid-example.json`](humanoid-example.json) | Its profile: size, moves and command letters, for the mapper (`../../Software/Mapping/rnmap/profile.py`) | typed, or saved (✎ Robot) |
| [`wiring.json`](wiring.json) | Which channel and AD port each part is on, for the probe and its demo robot | made from its drawing by Software/body.py --wiring (✎ Robot and the probe save into the drawing) |
| [`body.json`](body.json) | **Its body diagram** (`../../Software/body.py`, proposal 0049): each part on the humanoid outline, what it hangs from, how it turns and how far (narrow ranges, every value a guess); the template a new humanoid starts from. Gives `wiring.json` exactly (`check_all.py`) | typed (later saved: the Add a robot page) |
| [`variants.json`](variants.json) | Its variants (made from the generic add-ons, `../../Software/Addons/`) and their notes on the shared stages | typed, or saved (✎ Robot, Stages) |
| [`Simulation/example-humanoid.urdf`](Simulation/example-humanoid.urdf) | **Its block model** for the physics and the balance check: boxes made from `body.json` | **generated** (`../../Software/Simulation/urdf/block_urdf.py`) |
| [`Simulation/joint_map.csv`](Simulation/joint_map.csv) | Servo value to joint angle, each joint's row from `body.json` (the leg servos mounted off-centre, like the RoboNova's, so a leg can fold to get up) | from the drawing |
| [`Simulation/moves.json`](Simulation/moves.json) | **Its basic move library**, all new: stand, walk (the smallest step that walks), side-step, turn, get up from its back and its front | **generated** (`../../Software/Simulation/moves/basic_moves.py`) |

**On the physics check** (proposal [0086](../../Development/Proposals/0086-the-example-humanoids-on-the-physics-check.md)): its `robot.json` names the model, joint map, the places its add-ons' weights sit (`mounts_at`), moves, the shared balance check (`../../Software/Simulation/moves/balance.py`) and the physics' numbers (the RoboNova's, guesses); its move check results will be in `Simulation/results.md`. A humanoid made from it inherits them, made again for its size.

Status: every stage marked robot-tested, as a demo robot that's ready to use straight away
([Decision 0035](../../Development/Decisions/0035-demo-robots-marked-robot-tested.md)); it has never run on a real robot.
