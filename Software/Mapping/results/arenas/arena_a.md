# A: 4 x 2 m, Course 1 (draft from Media/Private/005.mp4) (`arena_a`)

Every combination run in this arena at 30 seeds or more, a row each (its latest full run). Written by `batch.py` on 2026-12-02 14:07: 54 rows, 1620 runs. A row is a robot's variant (what it's fitted with: its add-ons, `variants.json`), by name; a *what if* is add-ons tried that no variant has. Averages over the seeds. A count like 18/30 (42-75 %) shows the range it really supports: **two rows differ only if their ranges don't overlap.** **Done** = how many runs did what their mode is for, judged on where the robot really went: map: mapped 95% and got home; route: reached every route point in order and got home; find: reached the finish and got home (reached = came within 30 cm, home = stopped within 30 cm of the start); **End** = how many came within 30 cm of the course's finish (or its route's last point), – if it has neither; **thought done** = how many the robot believed it had finished (explored, then headed home, before running out of moves), wherever it really was; **bumps** = the average (and where the middle 80 % of runs fell); **home** = how far from the start it ended; **walls** = how far the mapped walls are from the real ones, **phantom** = how far its mapped walls that aren't real are from any real one (blur).

**Physics** (proposal 0089): only the moves the physics check passed, moved by what it measured. car-example: its move check of 2026-12-02 13:55, every move used. hexapod-example: its move check of 2026-12-02 14:03, left out: `crab_left` (Good, OK, Stock); `crab_right` (Good, OK, Stock). humanoid-example: its move check of 2026-12-02 14:04, left out: `jump_forward` (OK, Stock); `left_turn` (Good, OK); `backward_walk` (Good); `right_turn` (Good). humanoid-example-18: its move check of 2026-12-02 14:05, left out: `yaw_left` (Good, OK, Stock); `yaw_right` (Good, OK, Stock); `jump_forward` (OK, Stock); `backward_walk` (Good). quadcopter-example: its move check of 2026-12-02 13:55, left out: `takeoff` (Good); `fly_forward` (Good); `fly_back` (Good); `yaw_left` (Good); `yaw_right` (Good); `slide_left` (Good); `slide_right` (Good); `hover` (Good); `land` (Good). robonova1: its move check of 2026-12-02 14:01, every move used.

| Robot | Variant | Mode | Done | End | Thought done | Mapped | Walls | Phantom | Bumps | Home | Blocks found | Minutes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| car-example | Stock | map | 0/30 (0-11%) | 0/30 (0-11%) | 7/30 (12-41%) | 26% | 41 cm | 15 cm | 103 (35-192) | 67 cm | 0.9/7 | 7.3 |
| car-example | Stock | route | 0/30 (0-11%) | 0/30 (0-11%) | 1/30 (1-17%) | 25% | 40 cm | 18 cm | 199 (109-417) | 110 cm | 2.5/7 | 7.8 |
| car-example | Stock | find | 0/30 (0-11%) | 0/30 (0-11%) | 10/30 (19-51%) | 24% | 41 cm | 14 cm | 106 (32-132) | 63 cm | 1.9/7 | 6.9 |
| car-example | OK | map | 0/30 (0-11%) | 0/30 (0-11%) | 29/30 (83-99%) | 76% | 24 cm | 8 cm | 64 (37-101) | 24 cm | 2.8/7 | 20.2 |
| car-example | OK | route | 0/30 (0-11%) | 0/30 (0-11%) | 0/30 (0-11%) | 79% | 23 cm | 10 cm | 165 (110-197) | 108 cm | 3.2/7 | 36.0 |
| car-example | OK | find | 0/30 (0-11%) | 0/30 (0-11%) | 29/30 (83-99%) | 76% | 24 cm | 9 cm | 51 (25-81) | 23 cm | 3.1/7 | 16.9 |
| car-example | Good | map | 0/30 (0-11%) | 0/30 (0-11%) | 30/30 (89-100%) | 91% | 18 cm | 8 cm | 16 (1-41) | 35 cm | 3.3/7 | 1.4 |
| car-example | Good | route | 0/30 (0-11%) | 0/30 (0-11%) | 4/30 (5-30%) | 94% | 15 cm | 13 cm | 155 (106-208) | 106 cm | 4.9/7 | 10.3 |
| car-example | Good | find | 0/30 (0-11%) | 0/30 (0-11%) | 30/30 (89-100%) | 94% | 16 cm | 10 cm | 52 (22-79) | 52 cm | 3.7/7 | 3.2 |
| hexapod-example | Stock | map | 0/30 (0-11%) | 0/30 (0-11%) | 1/30 (1-17%) | 24% | 42 cm | 14 cm | 18 (12-23) | 117 cm | 0.5/7 | 15.1 |
| hexapod-example | Stock | route | 0/30 (0-11%) | 0/30 (0-11%) | 0/30 (0-11%) | 16% | 45 cm | 14 cm | 12 (7-23) | 179 cm | 0.2/7 | 15.0 |
| hexapod-example | Stock | find | 0/30 (0-11%) | 0/30 (0-11%) | 0/30 (0-11%) | 23% | 42 cm | 15 cm | 19 (15-23) | 148 cm | 0.6/7 | 15.1 |
| hexapod-example | OK | map | 1/30 (1-17%) | 0/30 (0-11%) | 24/30 (63-90%) | 85% | 18 cm | 6 cm | 7 (2-14) | 39 cm | 3.6/7 | 30.0 |
| hexapod-example | OK | route | 0/30 (0-11%) | 15/30 (33-67%) | 7/30 (12-41%) | 87% | 14 cm | 7 cm | 26 (10-42) | 165 cm | 5.5/7 | 41.4 |
| hexapod-example | OK | find | 0/30 (0-11%) | 1/30 (1-17%) | 19/30 (46-78%) | 88% | 16 cm | 7 cm | 10 (4-19) | 61 cm | 4.2/7 | 34.2 |
| hexapod-example | Good | map | 2/30 (2-21%) | 0/30 (0-11%) | 30/30 (89-100%) | 88% | 21 cm | 11 cm | 7 (0-23) | 76 cm | 2.7/7 | 4.3 |
| hexapod-example | Good | route | 0/30 (0-11%) | 4/30 (5-30%) | 12/30 (25-58%) | 95% | 19 cm | 12 cm | 38 (18-58) | 179 cm | 3.4/7 | 15.9 |
| hexapod-example | Good | find | 0/30 (0-11%) | 0/30 (0-11%) | 25/30 (66-93%) | 94% | 18 cm | 12 cm | 32 (11-61) | 162 cm | 3.4/7 | 10.7 |
| humanoid-example | Stock | map | 0/30 (0-11%) | 0/30 (0-11%) | 19/30 (46-78%) | 13% | 45 cm | 16 cm | 119 (84-188) | 72 cm | 0.2/7 | 33.7 |
| humanoid-example | Stock | route | 0/30 (0-11%) | 2/30 (2-21%) | 4/30 (5-30%) | 14% | 40 cm | 15 cm | 195 (143-237) | 199 cm | 1.3/7 | 46.3 |
| humanoid-example | Stock | find | 0/30 (0-11%) | 0/30 (0-11%) | 6/30 (10-37%) | 15% | 40 cm | 15 cm | 193 (148-230) | 174 cm | 1.4/7 | 46.1 |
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
| quadcopter-example | Stock | map | 0/30 (0-11%) | 0/30 (0-11%) | 18/30 (42-75%) | 3% | 48 cm | 18 cm | 8 (2-15) | 87 cm | 0.0/7 | 12.4 |
| quadcopter-example | Stock | route | 0/30 (0-11%) | 0/30 (0-11%) | 5/30 (7-34%) | 8% | 46 cm | 18 cm | 10 (3-18) | 182 cm | 0.1/7 | 14.6 |
| quadcopter-example | Stock | find | 0/30 (0-11%) | 0/30 (0-11%) | 9/30 (17-48%) | 5% | 48 cm | 28 cm | 5 (1-9) | 103 cm | 0.0/7 | 17.5 |
| quadcopter-example | OK | map | 7/30 (12-41%) | 9/30 (17-48%) | 29/30 (83-99%) | 87% | 22 cm | 9 cm | 8 (2-16) | 41 cm | 2.3/7 | 19.6 |
| quadcopter-example | OK | route | 7/30 (12-41%) | 22/30 (56-86%) | 20/30 (49-81%) | 95% | 20 cm | 10 cm | 11 (2-20) | 54 cm | 2.7/7 | 34.5 |
| quadcopter-example | OK | find | 16/30 (36-70%) | 22/30 (56-86%) | 28/30 (79-98%) | 94% | 20 cm | 9 cm | 6 (1-11) | 26 cm | 2.3/7 | 20.1 |
| quadcopter-example | Good | map | refused: what's left can't drive it: no takeoff, no land, no forward, no turn left, no turn right move | | | | | | | | | |
| quadcopter-example | Good | route | refused: what's left can't drive it: no takeoff, no land, no forward, no turn left, no turn right move | | | | | | | | | |
| quadcopter-example | Good | find | refused: what's left can't drive it: no takeoff, no land, no forward, no turn left, no turn right move | | | | | | | | | |
| robonova1 | Stock | map | 0/30 (0-11%) | 0/30 (0-11%) | 8/30 (14-44%) | 20% | 44 cm | 16 cm | 47 (28-68) | 85 cm | 0.4/7 | 52.2 |
| robonova1 | Stock | route | 0/30 (0-11%) | 7/30 (12-41%) | 3/30 (4-26%) | 19% | 39 cm | 13 cm | 78 (54-105) | 229 cm | 1.0/7 | 57.2 |
| robonova1 | Stock | find | 0/30 (0-11%) | 3/30 (4-26%) | 3/30 (4-26%) | 20% | 39 cm | 14 cm | 83 (47-108) | 193 cm | 1.2/7 | 58.5 |
| robonova1 | Current | map | 0/30 (0-11%) | 0/30 (0-11%) | 17/30 (39-73%) | 56% | 35 cm | 15 cm | 39 (17-61) | 127 cm | 1.5/7 | 46.6 |
| robonova1 | Current | route | 0/30 (0-11%) | 5/30 (7-34%) | 1/30 (1-17%) | 51% | 30 cm | 13 cm | 65 (50-80) | 174 cm | 2.0/7 | 61.5 |
| robonova1 | Current | find | 0/30 (0-11%) | 7/30 (12-41%) | 6/30 (10-37%) | 51% | 31 cm | 14 cm | 64 (40-80) | 230 cm | 2.3/7 | 59.2 |
| robonova1 | Gyros, compass, turning head | map | refused: its get-up get_up fails in the physics (6 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| robonova1 | Gyros, compass, turning head | route | refused: its get-up get_up fails in the physics (6 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
| robonova1 | Gyros, compass, turning head | find | refused: its get-up get_up fails in the physics (6 of 10 runs pass): a fall could never be recovered | | | | | | | | | |
