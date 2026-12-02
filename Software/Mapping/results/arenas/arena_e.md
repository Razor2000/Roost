# E: 1.5 x 1.5 m, three boxes (`arena_e`)

Every combination run in this arena at 30 seeds or more, a row each (its latest full run). Written by `batch.py` on 2026-12-02 14:07: 54 rows, 1620 runs. A row is a robot's variant (what it's fitted with: its add-ons, `variants.json`), by name; a *what if* is add-ons tried that no variant has. Averages over the seeds. A count like 18/30 (42-75 %) shows the range it really supports: **two rows differ only if their ranges don't overlap.** **Done** = how many runs did what their mode is for, judged on where the robot really went: map: mapped 95% and got home; route: reached every route point in order and got home; find: reached the finish and got home (reached = came within 30 cm, home = stopped within 30 cm of the start); **End** = how many came within 30 cm of the course's finish (or its route's last point), – if it has neither; **thought done** = how many the robot believed it had finished (explored, then headed home, before running out of moves), wherever it really was; **bumps** = the average (and where the middle 80 % of runs fell); **home** = how far from the start it ended; **walls** = how far the mapped walls are from the real ones, **phantom** = how far its mapped walls that aren't real are from any real one (blur).

**Physics** (proposal 0089): only the moves the physics check passed, moved by what it measured. car-example: its move check of 2026-12-02 13:55, every move used. hexapod-example: its move check of 2026-12-02 14:03, left out: `crab_left` (Good, OK, Stock); `crab_right` (Good, OK, Stock). humanoid-example: its move check of 2026-12-02 14:04, left out: `jump_forward` (OK, Stock); `left_turn` (Good, OK); `backward_walk` (Good); `right_turn` (Good). humanoid-example-18: its move check of 2026-12-02 14:05, left out: `yaw_left` (Good, OK, Stock); `yaw_right` (Good, OK, Stock); `jump_forward` (OK, Stock); `backward_walk` (Good). quadcopter-example: its move check of 2026-12-02 13:55, left out: `takeoff` (Good); `fly_forward` (Good); `fly_back` (Good); `yaw_left` (Good); `yaw_right` (Good); `slide_left` (Good); `slide_right` (Good); `hover` (Good); `land` (Good). robonova1: its move check of 2026-12-02 14:01, every move used.

| Robot | Variant | Mode | Done | End | Thought done | Mapped | Walls | Phantom | Bumps | Home | Blocks found | Minutes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| car-example | Stock | map | 0/30 (0-11%) | – | 29/30 (83-99%) | 8% | 42 cm | 9 cm | 20 (3-68) | 30 cm | 0.2/3 | 1.6 |
| car-example | Stock | route | arena_e has no route | | | | | | | | | |
| car-example | Stock | find | arena_e has no finish | | | | | | | | | |
| car-example | OK | map | 13/30 (27-61%) | – | 30/30 (89-100%) | 93% | 7 cm | 6 cm | 3 (0-7) | 12 cm | 2.7/3 | 3.5 |
| car-example | OK | route | arena_e has no route | | | | | | | | | |
| car-example | OK | find | arena_e has no finish | | | | | | | | | |
| car-example | Good | map | 23/30 (59-88%) | – | 30/30 (89-100%) | 97% | 10 cm | 7 cm | 6 (0-4) | 16 cm | 2.0/3 | 0.7 |
| car-example | Good | route | arena_e has no route | | | | | | | | | |
| car-example | Good | find | arena_e has no finish | | | | | | | | | |
| hexapod-example | Stock | map | 0/30 (0-11%) | – | 2/30 (2-21%) | 47% | 28 cm | 11 cm | 32 (12-56) | 92 cm | 1.4/3 | 14.6 |
| hexapod-example | Stock | route | arena_e has no route | | | | | | | | | |
| hexapod-example | Stock | find | arena_e has no finish | | | | | | | | | |
| hexapod-example | OK | map | 9/30 (17-48%) | – | 30/30 (89-100%) | 89% | 8 cm | 6 cm | 3 (0-8) | 12 cm | 2.8/3 | 11.2 |
| hexapod-example | OK | route | arena_e has no route | | | | | | | | | |
| hexapod-example | OK | find | arena_e has no finish | | | | | | | | | |
| hexapod-example | Good | map | 22/30 (56-86%) | – | 29/30 (83-99%) | 98% | 13 cm | 7 cm | 3 (0-10) | 16 cm | 2.2/3 | 2.3 |
| hexapod-example | Good | route | arena_e has no route | | | | | | | | | |
| hexapod-example | Good | find | arena_e has no finish | | | | | | | | | |
| humanoid-example | Stock | map | 0/30 (0-11%) | – | 22/30 (56-86%) | 24% | 34 cm | 11 cm | 129 (55-211) | 79 cm | 0.8/3 | 31.6 |
| humanoid-example | Stock | route | arena_e has no route | | | | | | | | | |
| humanoid-example | Stock | find | arena_e has no finish | | | | | | | | | |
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
| quadcopter-example | Stock | map | 0/30 (0-11%) | – | 21/30 (52-83%) | 4% | 45 cm | 8 cm | 5 (2-9) | 98 cm | 0.0/3 | 7.0 |
| quadcopter-example | Stock | route | arena_e has no route | | | | | | | | | |
| quadcopter-example | Stock | find | arena_e has no finish | | | | | | | | | |
| quadcopter-example | OK | map | 8/30 (14-44%) | – | 29/30 (83-99%) | 82% | 12 cm | 7 cm | 4 (1-9) | 22 cm | 2.4/3 | 7.7 |
| quadcopter-example | OK | route | arena_e has no route | | | | | | | | | |
| quadcopter-example | OK | find | arena_e has no finish | | | | | | | | | |
| quadcopter-example | Good | map | refused: what's left can't drive it: no takeoff, no land, no forward, no turn left, no turn right move | | | | | | | | | |
| quadcopter-example | Good | route | refused: what's left can't drive it: no takeoff, no land, no forward, no turn left, no turn right move | | | | | | | | | |
| quadcopter-example | Good | find | refused: what's left can't drive it: no takeoff, no land, no forward, no turn left, no turn right move | | | | | | | | | |
| robonova1 | Stock | map | 0/30 (0-11%) | – | 6/30 (10-37%) | 56% | 27 cm | 12 cm | 65 (41-98) | 123 cm | 1.3/3 | 57.0 |
| robonova1 | Stock | route | arena_e has no route | | | | | | | | | |
| robonova1 | Stock | find | arena_e has no finish | | | | | | | | | |
| robonova1 | Current | map | 0/30 (0-11%) | – | 29/30 (83-99%) | 69% | 25 cm | 11 cm | 27 (3-47) | 59 cm | 1.9/3 | 25.7 |
| robonova1 | Current | route | arena_e has no route | | | | | | | | | |
| robonova1 | Current | find | arena_e has no finish | | | | | | | | | |
| robonova1 | Gyros, compass, turning head | map | refused: its get-up get_up fails in the physics (6 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| robonova1 | Gyros, compass, turning head | route | refused: its get-up get_up fails in the physics (6 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| robonova1 | Gyros, compass, turning head | find | refused: its get-up get_up fails in the physics (6 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
