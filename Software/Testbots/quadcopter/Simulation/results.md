# Physics results: every flight on each variant

Written by `matrix.py` (MuJoCo, `flight.py`), each variant on the weights its add-ons give (`weights.py`). **flies**: stayed in its box (120 x 60 x 60 cm), never tipped past 30.0 degrees, landed within 3.0 cm of where it was sent, thrust 2.0 times its weight or more; **can't lift off**: less thrust than weight; otherwise what went wrong (LEAVES THE BOX, TIPS, LANDS OFF, NO HEADROOM). Evidence, not proof: every number is a guess until measured.

| Variant | Stock | OK | Good |
|---|---|---|---|
| *its id* | `stock` | `ok` | `good` |
| `desk_hop` | flies | **NO HEADROOM** | **can't lift off** |

**Hover sheet:**

| | Stock | OK | Good |
|---|---|---|---|
| weight | 35 g | 100 g | 325 g |
| thrust to weight | 3.66 | 1.28 | 0.39 |
| hover throttle | 49 % | 86 % | - |
| amps hovering | 4.42 A | 13.66 A | - |
| minutes hovering | 3.3 | 1.1 | - |
