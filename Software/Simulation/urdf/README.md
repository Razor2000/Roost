# RoboNova-1 URDF

**Watching a physics run:** `urdf-viewer.html?physics=<move>&variant=<variant>` (from the Control Room's
Move library, *Simulate this move*, or the Experiments tab, a cell of the physics results) plays that move on that robot variant as the
physics simulation recorded it (`../physics/physics.py --record`, run by `serve.py`): the whole
robot moving over the floor, with play, speed, a time slider, *loop* (on by default: it plays again after a second on how it ended) and *follow it*. Its **HUD** (two panels under the model; the
centre of mass marker and the area the feet stand on are drawn on it): the
centre of mass and the area the feet stand on (green when it's over them, red when it's
tipping), the body's tilt, the floor's push on each part touching it, the hardest-working
servos (share of their strength, and amps), and **power, estimated**: the battery's volts under
load, amps, watts, servos moving and working hard, the peak and mAh used so far, and amps over
the whole run (`../physics/physics.py`, `electrics`, from `robot.json` "electrics"). Beside it,
the move library's **balance check** for that variant (its verdict and worst margin), the check's
margin at this moment in the readings, and a **Balance** panel: the check's own view of the pose
now (front, side and from above, as the simulation player draws it: the stick figure on its
sole, the centre of mass, the soles and the area they stand on), and a graph of both margins over
the run: the check's (the pose the servos are told to be in, standing still, on the variant's weight)
and the physics' (where the weight really is over where the feet touch). A *Variant* list switches
variant. Without a physics run (no MuJoCo, not opened from `serve.py`, or a variant the move isn't
for) it says why and shows the move's poses, frame by frame. *Colour by
servo effort* turns each part redder as its servo works harder.

**Posed by the Control Room:** in the Model tab (`?robot=<folder>&live=1`), the model takes what the
robot is told as a message, `{pose: {channel: value}}` in roboBASIC values (proposal 0054,
`Software/Control-Room/js/model.js`), and shows it as it arrives.

**Colours:** *Colours* under the model picks a colour for each group (gold: every bracket and
the head; black: the servos; dark: the armour and hands) or for any one piece (a part's body or
its brackets), kept in this browser; *Reset all* goes back to `robot.json`'s.

**Status: first build, 2026-11-11.** Generated from the OpenSCAD block model. The sizes come
from the Hitec manual's scale drawing, with front-to-back sizes and all the masses still
**estimates**. Not yet loaded in a simulator.

| File | What it is |
|---|---|
| `robonova.urdf` | The robot: 19 links, 18 revolute joints (one per servo channel) |
| `meshes/*.stl` | One mesh per link, in millimetres (the URDF scales them by 0.001): its collision shape and mass. For a model with `bracket_part`, `<link>_brackets.stl` and `<link>_body.stl` too: its two visuals, the brackets in `bracket_colour` (robot.json) and the rest in its link colour; a link that's all bracket (hip, ankle, shoulder) or has none keeps one visual |
| `generate_urdf.py` | Rebuilds both from `Humanoid/RoboNova1/3D-Models/RoboNova-Block-Model/RoboNova.scad` |
| `block_urdf.py` | **A block URDF from a robot's body drawing** (proposals 0049 and 0086), for a robot with no 3D model of its own: a box for each link, a revolute joint for each servo (its channel in a comment), a front view's limbs hanging straight down, a foot a sole box, each part's weight in its link and the rest in the body. Its URDF is **generated** (robot.json `"paths": "urdf"`; never edit it: change the drawing and `block_urdf.py --robot <folder>`); `--check` says which are out of date (`check_all.py`). The example humanoids' are its first (`Humanoid/Example-Humanoid*/Simulation/`). A part on the body goes exactly where its `offset_mm` says; an axis drawn `-pitch` turns the other way. **Meshes by channel** (`model_meshes()`, `make(..., meshes=)`): a 3D model's URDF (this folder's `generate_urdf.py`'s) gives each link's meshes, put on the drawing's link with the same servo channel (the body on the body), never matched by name. **The match test** (`match(drawing, model_urdf)`): each joint's place and axis against the model's, by channel; a robot's URDF comes from its drawing only once it passes (the maintainer, 2026-11-29). The RoboNova's doesn't yet: within 0.5 mm, but its elbows turn differently. `test_block_urdf.py` (in `check_all.py`) |
| (from above) | On a drawing seen from above (a hexapod), **pitch lifts the part**: about the level axis across its own direction, so angled legs lift; a leaf foot is a ball (proposal 0082) |
| (nothing turns) | A body with no servo or stepper on it (a quadcopter: its motors spin, they turn no link) is one link, its box reaching round every part, what lands on the desk (proposal 0083) |
| (wheels) | A `wheel` part is its own link, a cylinder (its `radius_mm` and `width_mm` on the drawing, Decision 0057) on a continuous joint about its axle, + rolling the robot forward (proposal 0084) |
| (an arm) | On a drawing seen from the side (an arm), every part stands straight up from its parent: the model is upright at zero, as the arm's moves count from; + pitch leans a part forward, a roll turns it about its own length (proposal 0085) |
| `test_block_urdf.py` | Tests the above: offsets, signed axes, every robot's drawing loading in MuJoCo, the RoboNova's meshes by channel and its match |
| `urdf-viewer.html` | **See it in a browser** (the Control Room's *Probe > Robot model*): turn and zoom; a slider per joint with its servo channel and servo value; any library move as a pose, frame by frame or played; click a joint to light up what it moves. `?move=<name>` and `?ch=<channel>` open on a move or a joint. Plain JavaScript, no 3D library |

## What's in it

- **Links:** `torso` (root); per side `hip`, `thigh`, `shin`, `ankle`, `foot`, `shoulder`,
  `upper_arm`, `forearm`; plus `L_thumb` and `R_thumb` (a grip on each hand, since 2026-12-04; until then
  `R_dart`, the dart launcher it was found with).
- **Joints:** named like `R_knee` or `L_hip_roll`; each has a `<!-- servo channel N -->`
  comment. Limits are ±90° (the HSR-8498HB's 180°, manual p.11), effort 0.98 N·m (10 kg·cm),
  velocity 5.24 rad/s (0.20 s per 60°). Damping and friction are guesses (0.05 / 0.02).
- **Zero pose** = the model's straight standing pose, arms hanging. This is **not**
  roboBASIC's 100 on every servo. Directions are the model's (see
  `Humanoid/RoboNova1/3D-Models/RoboNova-Block-Model/README.md`).
- **Masses:** estimates in `generate_urdf.py` (`MASS_G`): 55 g per servo (manual p.11) plus
  brackets, board, battery and armour. Total **1,715 g**. Each link's centre of mass and
  inertia come from its mesh, with the mass spread evenly through it. The torso is drawn as
  solid boxes, so its centre of mass is only roughly right.
- **Collision shapes:** the same meshes as the visuals. Simulators like MuJoCo use each
  mesh's convex hull; that's fine for feet and limbs, rough for the hollow torso.

Centre of mass at zero pose: 164 mm above the soles, 4 mm forward, on the centre line (a grip on each
hand), inside the feet.

## How it was checked

- **Inertia maths:** a 10 × 20 × 30 mm test box gives the textbook volume, centre and
  inertia exactly.
- **Frames and joint directions:** the robot was rebuilt from the URDF alone (meshes placed
  by the joint origins and axes) in a mixed pose: lifted thigh, bent knee, hip roll with a
  counter-rolled ankle, shoulder rolls and dart launcher aim. It matched the OpenSCAD model in the
  same pose.
- **Structure:** one tree from `torso`, every mesh present, unit axes, every inertia
  positive definite (the generator checks these each run).

## Rebuilding (after measuring or weighing)

1. Put your ruler measurements in `RoboNova.scad` (see `MEASURING.md` beside it).
2. Weigh the robot. Either edit `MASS_G` in `generate_urdf.py`, or pass the total:

   ```bash
   python generate_urdf.py --total-mass 1650
   ```

   That runs OpenSCAD (about 30 s), exports all 19 meshes, rewrites `robonova.urdf` and
   prints the checks. Use `--skip-export` to reuse the meshes, and `--openscad <path>` if
   OpenSCAD isn't at `D:\Robots\_Not-In-Repo\Tools\openscad-2021.01\openscad.com`.

**Python:** the script uses only the standard library; any Python 3.8+ works. On this PC,
the project's environment: `.venv\Scripts\python.exe generate_urdf.py`.

## Next steps

1. **Load it in a simulator.** Webots imports URDF (File → Import); MuJoCo loads it
   directly. Expect to tune contact and friction on the feet.
2. **Measure and weigh** the robot, then rebuild.
3. **Done (2026-11-11):** the joint mapping and the `.bas` move converter, with a static
   tip-over check of every routine: [`../moves/`](../../../Humanoid/RoboNova1/Simulation/moves/). Next is replaying those moves
   here with physics.
