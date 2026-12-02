# Physics results: every move on each variant

Written by `matrix.py` (MuJoCo, `physics.py`), each variant on the weights its add-ons give (`weights.py`). **up** stays up; **FALLS** tips over; **stands** / **fails**: a get-up; **floor**: how a floor move ends; **-**: not valid for that variant (what the move needs, or what is in the way: the library's `variants`). Evidence, not proof: check on the robot, held.

| Variant | Stock | OK | Good |
|---|---|---|---|
| *its id* | `stock` | `ok` | `good` |
| `backward_standup` | stands | stands | **fails** |
| `backward_walk` | up | up | **FALLS** |
| `forward_standup` | stands | stands | **fails** |
| `forward_walk` | up | up | up |
| `left_shift` | up | up | up |
| `left_turn` | up | up | **FALLS** |
| `right_shift` | up | up | up |
| `right_turn` | up | up | **FALLS** |
| `standard_pose` | up | up | up |
| `yaw_left` | up | **FALLS** | **FALLS** |
| `yaw_right` | up | **FALLS** | **FALLS** |

**Falls or failed get-ups per variant:** Stock 0, OK 2, Good 7
