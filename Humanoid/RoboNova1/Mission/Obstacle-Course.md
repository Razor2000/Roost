# The obstacle course and the unknown space

**This is the hard course.** Easy and medium courses, and the arm courses, are in
[`Courses.md`](../../../Mission/Courses.md).

![Course layout](../../../Mission/course-layout.svg)

Built from masking tape, cardboard boxes and a tape measure, on a **flat, hard, matte floor**
(not polished: the feet slip, and turns are already the weakest part). Sizes are set by the
robot:

| Robot (model) | Course rule |
|---|---|
| About 170 mm across the shoulders | Lanes 300 mm wide; gates 300 → 250 → 200 mm |
| About 105 mm front to back (foot length) | A 200 mm gate is passable **sideways** with side-steps |
| About 10 cm per `forward_walk`, 8 cm per side-step | 1 m lane ≈ 10 walks |
| Chest sensors about 230 mm above the floor, head about 300 mm | Obstacles and walls **at least 300 mm tall**, or tilt the sensor down |
| Foot lift a few cm | No steps or thresholds above 5 mm at first |

## Elements

Build them one at a time; each tests one or more of the stages in `README.md` ("The stages").

| | Element | Build | Tests | Stage |
|---|---|---|---|---|
| **A** | Straight lane, 1 m × 300 mm, start box at one end | Two tape lines, a 120 mm start square | Distance per walk, drift, stopping on the line | 5 (Calibrate), 10 (Route) |
| **A+** | 90° turn at the end of the lane | Tape | Turn accuracy: the robot must leave the turn inside the lane | 5 (Calibrate), 10 (Route) |
| **B** | Three gates, 300 / 250 / 200 mm, 600 mm apart | Pairs of boxes | Walking straight through; the last one sideways (side-steps) | 10 (Route) |
| **C** | One box (≥ 300 mm tall) somewhere in a lane, position **known** to the program | Box | Stage 10 (Route): walk round it by script. Stage 11 (Map, by touch): stop when an arm touches it | 10, 11 |
| **D** | Same, position **unknown** (someone else places it) | Box | Detect it with a sensor and get round it | 11 (Map), on a variant with a distance sensor |
| **E** | **The unknown space**: 1.5 × 1.5 m walled area, one 400 mm doorway (narrower later), 2-3 boxes inside placed by someone else | Cardboard walls ≥ 300 mm (opened-out boxes), weighted | Explore and map it, then return to the door | 11 (Map), 12 (Find: the door) |
| E+ | Bigger or cluttered: 2 × 2 m, more boxes, a narrow passage, a dead end | | Exploring strategy, recovering from dead ends | 11 (Map), 18 (Runs in ROS 2) |
| Optional | Surface change (carpet tile), a 5 mm threshold (card strip), a gentle ramp (1:10) | | Robustness: falls and get-ups, slip | 6 (Its moves), 13 (Finds its limits) |
| Optional | Printed markers (AprilTags) on the walls of E, at camera height | A4 printouts | Position fixes | 11, 12, on a variant with a camera |

**Keep a "truth" drawing** of every layout (box positions to the nearest centimetre). It's
what the robot's map is scored against.

## Scoring

**Course (A-D):** time from leaving the start box to crossing the finish line, then:

| Event | Score |
|---|---|
| Finish | +100 |
| Each gate passed cleanly | +20 |
| Each touch of an obstacle or gate | −10 (mapping by touch: a deliberate, detected touch is free) |
| A foot outside the lane | −5 each time |
| A fall it recovers from by itself | −20 |
| A fall that ends the run, or a hand touch by a person | Run over |

**Mapping (E):** the robot's map is drawn on a grid of 5 cm squares and compared with the
truth drawing:

| Measure | How |
|---|---|
| **Coverage** | Share of the arena's floor the map marks as seen (free or obstacle) |
| **Wall error** | Average distance from each true wall to the nearest mapped wall cell |
| **Obstacles found** | Boxes in the map within 10 cm of where they really are, out of the total |
| **Return error** | Distance from where it stops to the door, after it says it's back |
| Time and falls | As for the course |

A first good result for a variant with a scanning head (gyros-head): 60 % coverage, wall error
under 15 cm, every box found, back within 30 cm of the door.

## Running a trial

1. Fresh battery (or the bench supply: `../Addons/Battery-LiFePO4/`). Note the voltage.
2. Robot in the start box, facing along the lane, standard pose.
3. Start the run (remote key, or the PC over Bluetooth). Film it from above if you can: the
   video gives the true path to compare with the robot's own idea of where it went.
4. Record: time, score, voltage at the end, anything odd. Keep the robot's log (any variant with the Bluetooth link): `../../../Software/Mapping/map_log.py` turns it into a map.
5. Three runs per test; report the average and the worst.
