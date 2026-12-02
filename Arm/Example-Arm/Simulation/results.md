# Physics results: every move on each variant, clamped to a desk

Written by `matrix.py` (MuJoCo, `arm_physics.py`), each variant on the weights its add-ons give (`weights.py`), its base clamped to a desk. **holds**: every servo under 80 % of its torque, only the gripper touching the desk; **carries** *g* **g**: a carrying move with the heaviest of its payloads (0, 50, 100 g) it does that with, holding it; otherwise what went wrong (OVER TORQUE, HITS THE DESK, DROPS IT). Evidence, not proof: every number is a guess until measured.

| Variant | Stock | OK | Good |
|---|---|---|---|
| *its id* | `stock` | `ok` | `good` |
| `gripper_close` | holds | holds | holds |
| `gripper_open` | holds | holds | holds |
| `pick_place` | carries 100 g | carries 100 g | carries 100 g |
| `reach_forward` | holds | holds | holds |
| `ready` | holds | holds | holds |
| `turn_left` | holds | holds | holds |
| `turn_right` | holds | holds | holds |
| `wave` | holds | holds | holds |
| `zero` | holds | holds | holds |

**What each measured:**

