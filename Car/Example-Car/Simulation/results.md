# Physics results: every drive on each variant

Written by `matrix.py` (MuJoCo, `drive.py`), each variant on the weights its add-ons give (`weights.py`). **drives**: stayed on its wheels (its up axis above 0.7) and its mapper's profile agrees; **TIPS**: off its wheels; **PROFILE OFF**: its full-lock circle more than 25 % from the profile's turns, or its stop longer than the profile's stop_m. Evidence, not proof: every number is a guess until measured.

| Variant | Stock | OK | Good |
|---|---|---|---|
| *its id* | `stock` | `ok` | `good` |
| `forward_back` | drives | drives | drives |
| `full_lock_left` | drives | drives | drives |
| `full_lock_right` | drives | drives | drives |
| `stop_from_top` | drives | drives | **PROFILE OFF** |

**What each measured:**

- `forward_back` on Stock: stops in 2.4 cm (the profile's stop_m: 17.0 cm); stops in 1.9 cm (the profile's stop_m: 17.0 cm)
- `forward_back` on OK: stops in 2.5 cm (the profile's stop_m: 17.0 cm); stops in 1.9 cm (the profile's stop_m: 17.0 cm)
- `forward_back` on Good: stops in 2.8 cm (the profile's stop_m: 17.0 cm); stops in 2.0 cm (the profile's stop_m: 17.0 cm)
- `full_lock_left` on Stock: a circle of 26.3 cm (the profile's turns: 23.7 cm)
- `full_lock_left` on OK: a circle of 26.3 cm (the profile's turns: 23.7 cm)
- `full_lock_left` on Good: a circle of 26.5 cm (the profile's turns: 23.7 cm)
- `full_lock_right` on Stock: a circle of 26.3 cm (the profile's turns: 23.7 cm)
- `full_lock_right` on OK: a circle of 26.3 cm (the profile's turns: 23.7 cm)
- `full_lock_right` on Good: a circle of 26.4 cm (the profile's turns: 23.7 cm)
- `stop_from_top` on Stock: stops in 16.4 cm (the profile's stop_m: 17.0 cm)
- `stop_from_top` on OK: stops in 16.6 cm (the profile's stop_m: 17.0 cm)
- `stop_from_top` on Good: stops in 19.2 cm (the profile's stop_m: 17.0 cm)
