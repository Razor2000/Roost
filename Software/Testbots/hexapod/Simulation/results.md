# Physics results: every move on each variant

Written by `matrix.py` (MuJoCo, `physics.py`), each variant on the weights its add-ons give (`weights.py`). **up** stays up; **FALLS** tips over; **stands** / **fails**: a get-up; **floor**: how a floor move ends; **-**: not valid for that variant (what the move needs, or what is in the way: the library's `variants`). Evidence, not proof: check on the robot, held.

| Variant | Stock | OK | Good |
|---|---|---|---|
| *its id* | `stock` | `ok` | `good` |
| `backward_walk` | up | up | up |
| `forward_walk` | up | up | up |
| `left_turn` | up | up | up |
| `right_turn` | up | up | up |
| `sit` | up | up | up |
| `standard_pose` | up | up | up |
| `wave_walk` | up | up | up |

**Falls or failed get-ups per variant:** Stock 0, OK 0, Good 0
