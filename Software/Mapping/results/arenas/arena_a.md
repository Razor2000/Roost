# A: 4 x 2 m, Course 1 (draft from Media/Private/005.mp4) (`arena_a`)

Every combination run in this arena at 30 seeds or more, a row each (its latest full run). Written by `batch.py` on 2026-12-10 12:47: 54 rows, 1620 runs. A row is a robot's variant (what it's fitted with: its add-ons, `variants.json`), by name; a *what if* is add-ons tried that no variant has. Averages over the seeds. A count like 18/30 (42-75 %) shows the range it really supports: **two rows differ only if their ranges don't overlap.** **Done** = how many runs did what their mode is for, judged on where the robot really went: map: mapped 95% and got home; route: reached every route point in order and got home; find: reached the finish and got home (reached = came within 30 cm, home = stopped within 30 cm of the start); **End** = how many came within 30 cm of the course's finish (or its route's last point), – if it has neither; **thought done** = how many the robot believed it had finished (explored, then headed home, before running out of moves), wherever it really was; **bumps** = the average (and where the middle 80 % of runs fell); **home** = how far from the start it ended; **walls** = how far the mapped walls are from the real ones, **phantom** = how far its mapped walls that aren't real are from any real one (blur).

**Physics** (proposal 0089): only the moves the physics check passed, moved by what it measured. car-example: its move check of 2026-12-10 12:44, every move used. hexapod-example: its move check of 2026-12-02 14:03, left out: `crab_left` (Good, OK, Stock); `crab_right` (Good, OK, Stock). humanoid-example: its move check of 2026-12-02 18:30, left out: `jump_forward` (OK, Stock); `left_turn` (Good, OK); `backward_walk` (Good); `right_turn` (Good). humanoid-example-18: its move check of 2026-12-02 18:31, left out: `yaw_left` (Good, OK, Stock); `yaw_right` (Good, OK, Stock); `jump_forward` (OK, Stock); `backward_walk` (Good). quadcopter-example: its move check of 2026-12-10 12:44, left out: `takeoff` (Good); `fly_forward` (Good); `fly_back` (Good); `yaw_left` (Good); `yaw_right` (Good); `slide_left` (Good); `slide_right` (Good); `hover` (Good); `land` (Good). robonova1: its move check of 2026-12-10 12:47, left out: `right_turn` (Gyros, compass, turning head).

| Robot | Variant | Mode | Done | End | Thought done | Mapped | Walls | Phantom | Bumps | Home | Blocks found | Minutes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| car-example | Stock | map | 0/30 (0-11%) | 0/30 (0-11%) | 4/30 (5-30%) | 27% | 40 cm | 14 cm | 62 (21-94) | 69 cm | 0.6/7 | 7.8 |
| car-example | Stock | route | 0/30 (0-11%) | 0/30 (0-11%) | 3/30 (4-26%) | 26% | 39 cm | 16 cm | 153 (99-190) | 99 cm | 2.9/7 | 7.6 |
| car-example | Stock | find | 0/30 (0-11%) | 0/30 (0-11%) | 9/30 (17-48%) | 26% | 40 cm | 15 cm | 84 (42-141) | 69 cm | 1.9/7 | 7.3 |
| car-example | OK | map | 0/30 (0-11%) | 0/30 (0-11%) | 30/30 (89-100%) | 77% | 24 cm | 8 cm | 70 (30-106) | 23 cm | 3.0/7 | 19.3 |
| car-example | OK | route | 0/30 (0-11%) | 0/30 (0-11%) | 1/30 (1-17%) | 80% | 23 cm | 10 cm | 152 (126-190) | 115 cm | 2.7/7 | 35.9 |
| car-example | OK | find | 0/30 (0-11%) | 0/30 (0-11%) | 30/30 (89-100%) | 76% | 24 cm | 8 cm | 55 (26-95) | 22 cm | 3.1/7 | 17.1 |
| car-example | Good | map | 0/30 (0-11%) | 0/30 (0-11%) | 29/30 (83-99%) | 91% | 18 cm | 8 cm | 39 (1-46) | 33 cm | 2.9/7 | 1.6 |
| car-example | Good | route | 0/30 (0-11%) | 0/30 (0-11%) | 1/30 (1-17%) | 94% | 14 cm | 13 cm | 150 (112-248) | 110 cm | 4.9/7 | 10.6 |
| car-example | Good | find | 0/30 (0-11%) | 0/30 (0-11%) | 29/30 (83-99%) | 94% | 16 cm | 11 cm | 70 (25-114) | 61 cm | 3.7/7 | 4.1 |
| hexapod-example | Stock | map | 0/30 (0-11%) | 0/30 (0-11%) | 1/30 (1-17%) | 24% | 42 cm | 14 cm | 18 (12-23) | 117 cm | 0.5/7 | 15.1 |
| hexapod-example | Stock | route | 0/30 (0-11%) | 0/30 (0-11%) | 0/30 (0-11%) | 16% | 45 cm | 14 cm | 12 (7-23) | 179 cm | 0.2/7 | 15.0 |
| hexapod-example | Stock | find | 0/30 (0-11%) | 0/30 (0-11%) | 0/30 (0-11%) | 23% | 42 cm | 15 cm | 19 (15-23) | 148 cm | 0.6/7 | 15.1 |
| hexapod-example | OK | map | 1/30 (1-17%) | 0/30 (0-11%) | 24/30 (63-90%) | 85% | 18 cm | 6 cm | 7 (2-14) | 39 cm | 3.6/7 | 30.0 |
| hexapod-example | OK | route | 0/30 (0-11%) | 15/30 (33-67%) | 7/30 (12-41%) | 87% | 14 cm | 7 cm | 26 (10-42) | 165 cm | 5.5/7 | 41.4 |
| hexapod-example | OK | find | 0/30 (0-11%) | 1/30 (1-17%) | 19/30 (46-78%) | 88% | 16 cm | 7 cm | 10 (4-19) | 61 cm | 4.2/7 | 34.2 |
| hexapod-example | Good | map | 2/30 (2-21%) | 0/30 (0-11%) | 30/30 (89-100%) | 88% | 21 cm | 11 cm | 7 (0-23) | 76 cm | 2.7/7 | 4.3 |
| hexapod-example | Good | route | 0/30 (0-11%) | 4/30 (5-30%) | 12/30 (25-58%) | 95% | 19 cm | 12 cm | 38 (18-58) | 179 cm | 3.4/7 | 15.9 |
| hexapod-example | Good | find | 0/30 (0-11%) | 0/30 (0-11%) | 25/30 (66-93%) | 94% | 18 cm | 12 cm | 32 (11-61) | 162 cm | 3.4/7 | 10.7 |
| humanoid-example | Stock | map | 0/30 (0-11%) | 0/30 (0-11%) | 20/30 (49-81%) | 13% | 45 cm | 16 cm | 112 (40-182) | 59 cm | 0.2/7 | 32.3 |
| humanoid-example | Stock | route | 0/30 (0-11%) | 1/30 (1-17%) | 0/30 (0-11%) | 15% | 39 cm | 14 cm | 207 (160-233) | 220 cm | 1.4/7 | 48.5 |
| humanoid-example | Stock | find | 0/30 (0-11%) | 0/30 (0-11%) | 8/30 (14-44%) | 16% | 39 cm | 15 cm | 182 (126-229) | 185 cm | 1.4/7 | 44.5 |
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
| quadcopter-example | Stock | map | 0/30 (0-11%) | 0/30 (0-11%) | 16/30 (36-70%) | 3% | 48 cm | 18 cm | 7 (2-13) | 88 cm | 0.0/7 | 13.1 |
| quadcopter-example | Stock | route | 0/30 (0-11%) | 3/30 (4-26%) | 8/30 (14-44%) | 8% | 46 cm | 17 cm | 11 (4-20) | 178 cm | 0.1/7 | 14.4 |
| quadcopter-example | Stock | find | 0/30 (0-11%) | 0/30 (0-11%) | 12/30 (25-58%) | 5% | 47 cm | 13 cm | 7 (1-19) | 91 cm | 0.1/7 | 15.5 |
| quadcopter-example | OK | map | 6/30 (10-37%) | 11/30 (22-55%) | 30/30 (89-100%) | 87% | 21 cm | 9 cm | 7 (2-12) | 38 cm | 2.6/7 | 18.3 |
| quadcopter-example | OK | route | 4/30 (5-30%) | 19/30 (46-78%) | 27/30 (74-96%) | 95% | 20 cm | 9 cm | 11 (2-23) | 38 cm | 2.8/7 | 31.6 |
| quadcopter-example | OK | find | 14/30 (30-64%) | 25/30 (66-93%) | 30/30 (89-100%) | 94% | 19 cm | 8 cm | 4 (0-8) | 29 cm | 2.8/7 | 18.3 |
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
