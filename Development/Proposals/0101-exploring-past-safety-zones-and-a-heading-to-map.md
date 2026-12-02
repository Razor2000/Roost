# 0101: Exploring past safety zones, and a heading to Map and Find

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-12-01 |
| **Robots** | Any that maps (found on the RoboNova's Current) |
| **Area** | The explorer (`Software/Mapping/rnmap/explorer.py`) and the stages' needs (`Software/stages.json`, `Software/robots.py`) |
| **Issue** | (none yet) |

## The problem

The RoboNova's Current (a MaxSonar and an LED pair, both looking straight ahead, no compass, no
position fix) finishes none of its map runs in arena E ([the table](../../Software/Mapping/results/arenas/arena_e.md)):
it decides it's done and heads home with much of the floor still unknown, and when it does get
home it often isn't where it started. The same happened on the profile's guessed moves before
proposal 0089, and the explorer's `look` sweep didn't help.

### Why it heads home early

Traced in scratch runs (12 seeds, the arena-E map job with the physics' moves, 2026-12-01), at the
move where the explorer switches to going home:

- **It isn't out of frontiers.** Every run still has 13 to 52 frontier squares (free squares with
  unknown ones beside them), and it has blacklisted few or none of them (0 to 7 squares): the
  40-move limit on a target isn't what stops it.
- **It can't plan a path to any of them.** While exploring, `plan()` never enters an obstacle's
  safety zone (its radius, 9 cm, plus 3 cm clearance, round every occupied square), on purpose, so
  it doesn't bump along walls. Most of the frontiers left (8 to 19 of them) lie *inside* a safety
  zone, and the rest lie behind one. With no path, `_next_move()` goes home.
- **Why the frontiers end up there:** a sensor that only looks ahead, with a 15° cone and no
  heading to hold its map straight, leaves the unknown at the sides of what it has seen, right
  beside the walls and boxes it saw (smeared as its heading drifts), so the edge of the unknown is
  in their safety zones. A scanning robot sees round itself, so its frontiers are out in the open.
- **A path is there if it may go close:** in every one of those runs a path that squeezes through
  a safety zone (`_plan(..., soft=True)`, as it already does going in and home through the door)
  reaches a frontier 5 to 14 squares (25 to 70 cm) away.

### Why it misses home

With no compass its heading drifts with every move. It gets home within 30 cm in 8 of 30 runs as
things are, after about 440 moves; any fix that explores longer (600 or more moves) makes that
worse (3 of 30). So mapping more of the floor can't make Current *done* on its own: it needs a
heading.

## The idea

Two changes, both needed for the RoboNova (the numbers below).

1. **The explorer squeezes to a frontier before giving up, while much is still unknown.** When no
   path keeping out of the safety zones reaches a frontier, and the robot knows less than 90 % of
   the explore area (its own map: known squares over all of them), it plans one that squeezes
   through the zones, as it does at the door, under the same 40-move limit per target. At 90 % or
   more it goes home as now, so a robot that has nearly finished doesn't spend its moves bumping
   along walls for a few squares.
2. **Map and Find need a heading, as they need Talks back.** A heading is a compass (a heading
   sensor, `Software/sensors.json`'s headings), a lidar, a scanning head or a gyro; an IMU alone
   isn't (the maintainer, 2026-12-01). The simulator gives the gyro add-on no heading today
   (Current with a gyro, a what if, runs exactly as Current: 0 and 1 of 30 done), so counting it
   needs a gyro heading model (its drift) in `sensors.json`, guessed until measured. A variant with none of them has Map and Find greyed, with why, as one that doesn't
   talk back has today (Decision 0042, `"needs"` in `stages.json`). The maintainer's idea
   (2026-12-01).

## The numbers

Simulated in scratch (the explorer patched outside the repository, never in it), arena E, map
mode, up to 800 moves, 30 runs each (seeds 1 to 30). *Done*: mapped 95 % and stopped within
30 cm of the start. *Home*: stopped within 30 cm. The RoboNova's moves are its last move check's
(that check now reads as out of date because `measure.py` changed since; the numbers are the ones
the tables use). Current with a compass, or with a scanning head, is a what if (Current's add-ons plus
`cmps-compass`, or plus `scanning-head`) on Current's measured moves (the add-on's weight not
measured). The scanning head without a compass maps well but misses home after the longer runs
the squeeze makes (9 of 30 home): it counts as a heading, as the maintainer decided, but a
compass does twice as well on this robot.

| Robot | Variant | As now: done | Squeeze below 90 %: done | As now: mapped | Squeeze: mapped | As now: home | Squeeze: home | Bumps (as now, squeeze) |
|---|---|---|---|---|---|---|---|---|
| robonova1 | Current | 0/30 | 1/30 | 70 % | 91 % | 8/30 | 3/30 | 42, 57 |
| robonova1 | Current + compass (what if) | 0/30 | **18/30** | 74 % | 97 % | 24/30 | 19/30 | 15, 51 |
| robonova1 | Current + scanning head, no compass (what if) | 0/30 | 9/30 | 86 % | 96 % | 22/30 | 9/30 | 7, 23 |
| car-example | OK | 19/30 | **29/30** | 93 % | 97 % | 30/30 | 30/30 | 23, 23 |
| car-example | Good | 25/30 | 26/30 | 97 % | 98 % | 29/30 | 28/30 | 1, 2 |
| hexapod-example | OK | 8/30 | **21/30** | 91 % | 96 % | 30/30 | 29/30 | 3, 7 |
| hexapod-example | Good | 22/30 | 27/30 | 97 % | 98 % | 28/30 | 28/30 | 3, 4 |

The *as now* column differs a little from the generated table (car OK 19 here, 17 there; spider
Good 22 and 26): the table was made before the latest move checks and the explorer's turn fix of
the same day. These are scratch numbers for deciding; the generated tables stay the record once
this is built.

Other ways tried (12 runs each; done out of 12):

| Tried | Current | Current + compass | car OK | car Good | spider OK | spider Good |
|---|---|---|---|---|---|---|
| As now | 0 (67 % mapped) | 0 (79 %) | 6 | 11 | 4 | 11 |
| Squeeze whenever no path (no 90 % limit) | 0 (95 %) | | 10 | **7** (bumps 1 to 51) | 10 | **9** |
| Squeeze below 80 % | 0 (91 %) | | 7 | 10 | 4 | 11 |
| Squeeze below 85 % | 0 (93 %) | 1 | 7 | 11 | 6 | 11 |
| Squeeze below 90 % | 1 (95 %) | **8** | **11** | 10 | **9** | 11 |
| Face frontiers within 50 cm first (turn to them before giving up) | 0 (77 %) | 1 | 6 | 11 | 4 | 11 |
| Face, then squeeze below 90 % | 0 (85 %) | | 10 | 10 | 9 | 10 |
| One full turn on the spot before going home | 1 (78 %) | | 7 | **9** | 5 | **9** |
| The `doorways` option (Decision 0013) | 0 (68 %) | | | | | |

- **Squeezing with no limit** maps the most but costs the Good robots (car Good 11 to 7, its bumps
  1 to 51): with the map nearly done it chases a few squares by the walls.
- **Facing nearby frontiers** (looking from where it stands) helps Current a little (67 to 77 %)
  and nothing else; the frontiers it faces are mostly beside walls, so turning to them shows
  little. Not worth its code on its own.
- **A full turn before going home** helps Current's coverage but costs the Good robots.
- **`doorways`** only squeezes towards 8 or more frontier squares in a row; a forward-only
  sensor's frontiers come in short pieces, so it hardly ever applies.
- **The 40-move limit** wasn't tried longer: at the moment it goes home almost nothing is
  blacklisted.

## Why it's worth it

- The RoboNova's Map stage can't pass without both: with a compass and the squeeze, 18 of 30.
- The squeeze alone takes the OK robots from 19 to 29 (car) and 8 to 21 (spider) of 30, and never
  makes a robot worse over 30 runs.
- The heading rule says early, on the project page, what the simulator would show only after 30
  failed runs: a robot that can't keep its heading can't map and get home.

## What it would change

- `explorer.py`: when no safe path reaches a frontier and the known share is under a set limit
  (`SQUEEZE_BELOW = 0.90`), plan a squeezing path to one; its docstring. A test in
  `Software/Mapping/` (a small arena whose last frontier lies in a safety zone: before, it goes
  home; after, it reaches it).
- `Software/stages.json`: Map and Find need a heading as well as Talks back (`"needs"` a list);
  `Software/robots.py`: a variant's heading (a compass, a lidar, a scanning head or a gyro; not an IMU alone), with why not; the
  Control Room greys Map and Find with that why, as it does for Talks back.
- Every arena table made again (scheduled, Decision 0019); the RoboNova's notes on Map and Find
  (Current: needs a compass; gyros-head has one).
- `Software/Mapping/README.md`, `Product/Features.md`, and a decision record for the heading rule
  (a trade-off someone may want to reverse, as for 0042).

## How we'd know it works

- The scheduled arena-E runs with the squeeze: no robot's *done* lower than now beyond its range,
  the OK robots higher.
- The test above passes; `check_all.py` passes.
- On the project page, Current's Map and Find greyed with "no heading: a compass, a lidar, a
  scanning head or a gyro", gyros-head's not.

## Open questions

1. **The 90 % limit**: a share of the explore area, so it depends on the arena (box insides count
   as never known). Keep it a share, or count only squares that could be floor (not enclosed by
   occupied ones)?
2. **What else counts as a heading:** a compass, a lidar, a scanning head and a gyro do, an IMU
   alone doesn't (the maintainer, 2026-12-01). A position fix (a beacon or a camera on the
   ceiling)? And how much does the gyro drift, for its heading model?
3. **Squeezing costs bumps** (Current with a compass: 15 to 51 a run). Acceptable for a robot that
   falls when it bumps, or squeeze only for robots that don't fall (a car, the spider)?
4. **Is a heading enough for the RoboNova?** 18 of 30, with its homing error the rest of the
   failures; a better finish may need a position fix (out of this proposal).

## Discussion

- 2026-12-01, the maintainer: "we currently have a rule that we dont try and do map or find
  without communication - maybe we need to say a compass (or something similar) is also a
  requirement?" (the second change above).
- 2026-12-01, the maintainer: count a lidar or a scanning head as a heading too.
- 2026-12-01, the maintainer: count a gyro, but not an IMU alone.
