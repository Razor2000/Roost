# E+: 2 x 2 m, a dividing wall (dead end) and five boxes (`arena_e_plus`)

Every combination run in this arena at 30 seeds or more, a row each (its latest full run). Written by `batch.py` on 2026-12-10 12:47: 54 rows, 1620 runs. A row is a robot's variant (what it's fitted with: its add-ons, `variants.json`), by name; a *what if* is add-ons tried that no variant has. Averages over the seeds. A count like 18/30 (42-75 %) shows the range it really supports: **two rows differ only if their ranges don't overlap.** **Done** = how many runs did what their mode is for, judged on where the robot really went: map: mapped 95% and got home; route: reached every route point in order and got home; find: reached the finish and got home (reached = came within 30 cm, home = stopped within 30 cm of the start); **End** = how many came within 30 cm of the course's finish (or its route's last point), – if it has neither; **thought done** = how many the robot believed it had finished (explored, then headed home, before running out of moves), wherever it really was; **bumps** = the average (and where the middle 80 % of runs fell); **home** = how far from the start it ended; **walls** = how far the mapped walls are from the real ones, **phantom** = how far its mapped walls that aren't real are from any real one (blur).

**Physics** (proposal 0089): only the moves the physics check passed, moved by what it measured. car-example: its move check of 2026-12-10 12:44, every move used. hexapod-example: its move check of 2026-12-02 14:03, left out: `crab_left` (Good, OK, Stock); `crab_right` (Good, OK, Stock). humanoid-example: its move check of 2026-12-02 18:30, left out: `jump_forward` (OK, Stock); `left_turn` (Good, OK); `backward_walk` (Good); `right_turn` (Good). humanoid-example-18: its move check of 2026-12-02 18:31, left out: `yaw_left` (Good, OK, Stock); `yaw_right` (Good, OK, Stock); `jump_forward` (OK, Stock); `backward_walk` (Good). quadcopter-example: its move check of 2026-12-10 12:44, left out: `takeoff` (Good); `fly_forward` (Good); `fly_back` (Good); `yaw_left` (Good); `yaw_right` (Good); `slide_left` (Good); `slide_right` (Good); `hover` (Good); `land` (Good). robonova1: its move check of 2026-12-10 12:47, left out: `right_turn` (Gyros, compass, turning head).

| Robot | Variant | Mode | Done | End | Thought done | Mapped | Walls | Phantom | Bumps | Home | Blocks found | Minutes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| car-example | Stock | map | 0/30 (0-11%) | – | 25/30 (66-93%) | 11% | 44 cm | 9 cm | 38 (3-84) | 45 cm | 0.3/5 | 2.2 |
| car-example | Stock | route | arena_e_plus has no route | | | | | | | | | |
| car-example | Stock | find | arena_e_plus has no finish | | | | | | | | | |
| car-example | OK | map | 8/30 (14-44%) | – | 30/30 (89-100%) | 86% | 12 cm | 7 cm | 14 (3-25) | 17 cm | 4.0/5 | 7.9 |
| car-example | OK | route | arena_e_plus has no route | | | | | | | | | |
| car-example | OK | find | arena_e_plus has no finish | | | | | | | | | |
| car-example | Good | map | 7/30 (12-41%) | – | 30/30 (89-100%) | 96% | 13 cm | 8 cm | 3 (0-6) | 42 cm | 3.5/5 | 0.9 |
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
| humanoid-example | Stock | map | 0/30 (0-11%) | – | 22/30 (56-86%) | 16% | 40 cm | 12 cm | 143 (64-214) | 113 cm | 0.7/5 | 33.4 |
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
| quadcopter-example | Stock | map | 0/30 (0-11%) | – | 18/30 (42-75%) | 2% | 48 cm | 8 cm | 4 (3-5) | 100 cm | 0.0/5 | 8.6 |
| quadcopter-example | Stock | route | arena_e_plus has no route | | | | | | | | | |
| quadcopter-example | Stock | find | arena_e_plus has no finish | | | | | | | | | |
| quadcopter-example | OK | map | 4/30 (5-30%) | – | 30/30 (89-100%) | 77% | 18 cm | 7 cm | 5 (1-11) | 24 cm | 3.1/5 | 12.2 |
| quadcopter-example | OK | route | arena_e_plus has no route | | | | | | | | | |
| quadcopter-example | OK | find | arena_e_plus has no finish | | | | | | | | | |
| quadcopter-example | Good | map | refused: what's left can't drive it: no takeoff, no land, no forward, no turn left, no turn right move | | | | | | | | | |
| quadcopter-example | Good | route | refused: what's left can't drive it: no takeoff, no land, no forward, no turn left, no turn right move | | | | | | | | | |
| quadcopter-example | Good | find | refused: what's left can't drive it: no takeoff, no land, no forward, no turn left, no turn right move | | | | | | | | | |
| robonova1 | Stock | map | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| robonova1 | Stock | route | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| robonova1 | Stock | find | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| robonova1 | Current | map | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| robonova1 | Current | route | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| robonova1 | Current | find | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| robonova1 | Gyros, compass, turning head | map | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| robonova1 | Gyros, compass, turning head | route | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| robonova1 | Gyros, compass, turning head | find | refused: its get-up get_up fails in the physics (0 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
