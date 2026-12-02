# E+: 2 x 2 m, a dividing wall (dead end) and five boxes (`arena_e_plus`)

Every combination run in this arena at 30 seeds or more, a row each (its latest full run). Written by `batch.py` on 2026-12-02 14:07: 54 rows, 1620 runs. A row is a robot's variant (what it's fitted with: its add-ons, `variants.json`), by name; a *what if* is add-ons tried that no variant has. Averages over the seeds. A count like 18/30 (42-75 %) shows the range it really supports: **two rows differ only if their ranges don't overlap.** **Done** = how many runs did what their mode is for, judged on where the robot really went: map: mapped 95% and got home; route: reached every route point in order and got home; find: reached the finish and got home (reached = came within 30 cm, home = stopped within 30 cm of the start); **End** = how many came within 30 cm of the course's finish (or its route's last point), – if it has neither; **thought done** = how many the robot believed it had finished (explored, then headed home, before running out of moves), wherever it really was; **bumps** = the average (and where the middle 80 % of runs fell); **home** = how far from the start it ended; **walls** = how far the mapped walls are from the real ones, **phantom** = how far its mapped walls that aren't real are from any real one (blur).

**Physics** (proposal 0089): only the moves the physics check passed, moved by what it measured. car-example: its move check of 2026-12-02 13:55, every move used. hexapod-example: its move check of 2026-12-02 14:03, left out: `crab_left` (Good, OK, Stock); `crab_right` (Good, OK, Stock). humanoid-example: its move check of 2026-12-02 14:04, left out: `jump_forward` (OK, Stock); `left_turn` (Good, OK); `backward_walk` (Good); `right_turn` (Good). humanoid-example-18: its move check of 2026-12-02 14:05, left out: `yaw_left` (Good, OK, Stock); `yaw_right` (Good, OK, Stock); `jump_forward` (OK, Stock); `backward_walk` (Good). quadcopter-example: its move check of 2026-12-02 13:55, left out: `takeoff` (Good); `fly_forward` (Good); `fly_back` (Good); `yaw_left` (Good); `yaw_right` (Good); `slide_left` (Good); `slide_right` (Good); `hover` (Good); `land` (Good). robonova1: its move check of 2026-12-02 14:01, every move used.

| Robot | Variant | Mode | Done | End | Thought done | Mapped | Walls | Phantom | Bumps | Home | Blocks found | Minutes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| car-example | Stock | map | 0/30 (0-11%) | – | 29/30 (83-99%) | 6% | 45 cm | 8 cm | 18 (3-62) | 31 cm | 0.2/5 | 1.5 |
| car-example | Stock | route | arena_e_plus has no route | | | | | | | | | |
| car-example | Stock | find | arena_e_plus has no finish | | | | | | | | | |
| car-example | OK | map | 9/30 (17-48%) | – | 30/30 (89-100%) | 89% | 10 cm | 7 cm | 12 (3-18) | 17 cm | 4.2/5 | 7.3 |
| car-example | OK | route | arena_e_plus has no route | | | | | | | | | |
| car-example | OK | find | arena_e_plus has no finish | | | | | | | | | |
| car-example | Good | map | 12/30 (25-58%) | – | 30/30 (89-100%) | 95% | 13 cm | 9 cm | 4 (0-9) | 28 cm | 3.3/5 | 1.0 |
| car-example | Good | route | arena_e_plus has no route | | | | | | | | | |
| car-example | Good | find | arena_e_plus has no finish | | | | | | | | | |
| hexapod-example | Stock | map | 0/30 (0-11%) | – | 0/30 (0-11%) | 36% | 34 cm | 12 cm | 24 (15-29) | 158 cm | 1.3/5 | 15.1 |
| hexapod-example | Stock | route | arena_e_plus has no route | | | | | | | | | |
| hexapod-example | Stock | find | arena_e_plus has no finish | | | | | | | | | |
| hexapod-example | OK | map | 1/30 (1-17%) | – | 28/30 (79-98%) | 88% | 10 cm | 6 cm | 6 (1-14) | 18 cm | 4.6/5 | 22.6 |
| hexapod-example | OK | route | arena_e_plus has no route | | | | | | | | | |
| hexapod-example | OK | find | arena_e_plus has no finish | | | | | | | | | |
| hexapod-example | Good | map | 11/30 (22-55%) | – | 30/30 (89-100%) | 96% | 20 cm | 9 cm | 9 (1-18) | 47 cm | 2.8/5 | 4.2 |
| hexapod-example | Good | route | arena_e_plus has no route | | | | | | | | | |
| hexapod-example | Good | find | arena_e_plus has no finish | | | | | | | | | |
| humanoid-example | Stock | map | 0/30 (0-11%) | – | 18/30 (42-75%) | 16% | 39 cm | 11 cm | 154 (59-258) | 128 cm | 0.8/5 | 34.8 |
| humanoid-example | Stock | route | arena_e_plus has no route | | | | | | | | | |
| humanoid-example | Stock | find | arena_e_plus has no finish | | | | | | | | | |
| humanoid-example | OK | map | refused: what's left can't drive it: no turn left move | | | | | | | | | |
| humanoid-example | OK | route | refused: what's left can't drive it: no turn left move | | | | | | | | | |
| humanoid-example | OK | find | refused: what's left can't drive it: no turn left move | | | | | | | | | |
| humanoid-example | Good | map | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| humanoid-example | Good | route | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| humanoid-example | Good | find | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| humanoid-example-18 | Stock | map | refused: what's left can't drive it: no turn left, no turn right move | | | | | | | | | |
| humanoid-example-18 | Stock | route | refused: what's left can't drive it: no turn left, no turn right move | | | | | | | | | |
| humanoid-example-18 | Stock | find | refused: what's left can't drive it: no turn left, no turn right move | | | | | | | | | |
| humanoid-example-18 | OK | map | refused: what's left can't drive it: no turn left, no turn right move | | | | | | | | | |
| humanoid-example-18 | OK | route | refused: what's left can't drive it: no turn left, no turn right move | | | | | | | | | |
| humanoid-example-18 | OK | find | refused: what's left can't drive it: no turn left, no turn right move | | | | | | | | | |
| humanoid-example-18 | Good | map | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| humanoid-example-18 | Good | route | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| humanoid-example-18 | Good | find | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| quadcopter-example | Stock | map | 0/30 (0-11%) | – | 20/30 (49-81%) | 2% | 47 cm | 8 cm | 6 (2-6) | 97 cm | 0.0/5 | 7.2 |
| quadcopter-example | Stock | route | arena_e_plus has no route | | | | | | | | | |
| quadcopter-example | Stock | find | arena_e_plus has no finish | | | | | | | | | |
| quadcopter-example | OK | map | 2/30 (2-21%) | – | 29/30 (83-99%) | 69% | 20 cm | 7 cm | 6 (1-11) | 23 cm | 3.0/5 | 10.8 |
| quadcopter-example | OK | route | arena_e_plus has no route | | | | | | | | | |
| quadcopter-example | OK | find | arena_e_plus has no finish | | | | | | | | | |
| quadcopter-example | Good | map | refused: what's left can't drive it: no takeoff, no land, no forward, no turn left, no turn right move | | | | | | | | | |
| quadcopter-example | Good | route | refused: what's left can't drive it: no takeoff, no land, no forward, no turn left, no turn right move | | | | | | | | | |
| quadcopter-example | Good | find | refused: what's left can't drive it: no takeoff, no land, no forward, no turn left, no turn right move | | | | | | | | | |
| robonova1 | Stock | map | 0/30 (0-11%) | – | 8/30 (14-44%) | 31% | 37 cm | 12 cm | 55 (36-72) | 126 cm | 1.0/5 | 53.3 |
| robonova1 | Stock | route | arena_e_plus has no route | | | | | | | | | |
| robonova1 | Stock | find | arena_e_plus has no finish | | | | | | | | | |
| robonova1 | Current | map | 0/30 (0-11%) | – | 16/30 (36-70%) | 76% | 24 cm | 11 cm | 47 (26-70) | 123 cm | 2.5/5 | 49.6 |
| robonova1 | Current | route | arena_e_plus has no route | | | | | | | | | |
| robonova1 | Current | find | arena_e_plus has no finish | | | | | | | | | |
| robonova1 | Gyros, compass, turning head | map | refused: its get-up get_up fails in the physics (6 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| robonova1 | Gyros, compass, turning head | route | refused: its get-up get_up fails in the physics (6 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| robonova1 | Gyros, compass, turning head | find | refused: its get-up get_up fails in the physics (6 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
