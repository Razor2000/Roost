# Moves: the shared balance check and the basic move designer

**Shared engines** for any humanoid (proposal
0086, 2026-11-28).
A robot's own moves live in its folder, named in its `robot.json` (`"paths": "library"`); the
RoboNova's library and its tools are its own (`../../../Humanoid/RoboNova1/Simulation/moves/`).

| File | What |
|---|---|
| `balance.py` | **The static balance check:** is the centre of mass over the feet, in each pose and a few poses between? The RoboNova's check made general: it reads any humanoid's URDF and joint map, its feet the links named `...foot`, each sole the bottom of its mesh or, for a block model, its box. A robot uses it by naming it in `robot.json` `"paths": "balance_check"`; the physics draws its figure beside a run (`../physics/physics.py`, `static_check`). `balance.py --robot <folder>` prints every move's verdict (OK, marginal, check, TIPS, floor) and worst margin |
| `basic_moves.py` | **The basic move designer:** writes a humanoid's first moves from its block model's leg lengths, into its library: `standard_pose`, `forward_walk` and `backward_walk` (one step each foot), `left_shift` and `right_shift`, `left_turn` and `right_turn` (scuff turns), `yaw_left` and `yaw_right` (with hip yaw), `backward_standup` and `forward_standup`. All new, the project's own. Its library is **generated**: make it again, never edit it. `--find-step` tries the walk in the physics for the smallest step that walks (the maintainer's choice); `--check` prints the balance check's and the physics' word on each move |
| `hexapod_moves.py` | **The hexapod gait maker** (proposal 0082): a hexapod's first moves (stand, sit, the tripod walk and turn, the wave walk) from its block model and joint map, each foot placed by solving its leg against the model, each frame's margin checked; `--check` runs each once in the physics |
| `support.py` | **The support polygon** (proposal 0082): the feet down, their hull, the centre of mass's margin inside it, for any legged robot |
| `test_hexapod_moves.py`, `test_support.py` | Their tests (in `check_all.py`) |
| `test_basic_moves.py` | Tests of the block URDF maker, the balance check and the designer on both example humanoids (part of `Development/check_all.py`; the physics parts need MuJoCo) |

**How the moves are made:** each leg is placed by its foot (how far ahead of its hip, how far to the
side, how high), and the joints worked out from the thigh and shin lengths; every step is static,
the hips moved over one foot (to its middle) before the other lifts. The two get-ups are frames of
joint angles (a robot's `robot.json` `"get_up"`, with its `"gait"`: proposal 0119 part E; the designer's
`GETUP_FRONT` and `ROLL_OVER` where it says none) found by a search in the physics and refined on both
example humanoids, all their variants, on three floors: the front one a push-up, the knees tucked under
and a fast swing of the arms back that rocks the weight over the feet; the back one a roll backwards
onto its front, then the front one. They stand on the stock and OK variants; the Good variant's LiDAR,
high on the head, stops them. Every number is a guess the robot's stages
replace: a robot made from an example inherits its moves, made again for its own size
(`../../addrobot.py`).

**Status:** PC-tested (the tests); the moves simulated on each example's stock variant while they were
designed (`basic_moves.py --check`); the move check across the variants is scheduled for the
maintainer's Start (`../physics/matrix.py`, Decision 0019). Never run on a robot.
