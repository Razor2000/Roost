# Courses: easy, medium and hard, for robots that move and for arms

Written 2026-11-14. One set of courses per kind of robot, each in three levels, so every
robot in the series (the RoboNova, the two arms, a spider) has something to pass, film and
score.

| Level | Robots that move (RoboNova, spider, car…) | Arms (fixed base) |
|---|---|---|
| **Easy** | **Wake up and show off:** stand up from sitting, then moves on the spot | **Reach:** touch marked points in order |
| **Medium** | **Gymnastics mat:** walk styles, kicks, rolls, a handstand, push-ups, on a table-top-sized mat | **Pick and place:** move and stack small blocks |
| **Hard** | **The obstacle course and mapping** ([`Obstacle-Course.md`](../Humanoid/RoboNova1/Mission/Obstacle-Course.md)) | **Draw and map:** trace a shape, then find objects blind and touch them |

Every course is filmed with the camera page (`../Software/Control-Room/Robot-Camera/`). Its tracking gives
the measurements: a sticker on the robot's head, or on the arm's wrist.

## Robots that move

### Easy: Wake up and show off

**Space:** about 60 × 60 cm of floor, ideally a soft mat. The robot doesn't travel.

**The run** (RoboNova, routine `easy` in `../Humanoid/RoboNova1/Simulation/moves/routines.json`):
1. starts **sitting**; stands up
2. bows; hands up; waves
3. a punch; a shoulder shrug; hip circles
4. sits down, and stands up again.

Every move here passes the balance check, so it's the right first course for a newly built
or newly stripped robot.

**Score:** 10 points per move done cleanly; −10 if a hand steadies it; the run ends at a fall.
Bonus 10 for finishing within a minute. **Measure:** whether it drifts or turns on the spot
during the moves (the tracking shows it).

**Any robot:** the same idea in its own moves. A spider: get up from resting, wave a front
leg, tilt its body each way, a little dance, settle and stand again.

### Medium: Gymnastics mat

**Space:** a soft mat about **60 × 90 cm** (a camping mat or a folded duvet), **on the floor**.
"Table-top size" is about the area: don't use a raised table, because a robot that rolls off
the edge falls a long way.

**The run** (routine `medium`):

| Element | Moves | Notes |
|---|---|---|
| **Mood walks** | Three walk styles across the mat, for example `walk_confident`, `walk_goose`, `walk_hesitant` | Fun to film: can viewers guess the mood? All 8 styles pass the balance check (below) |
| **Kicks** | `right_attack`, `left_attack` | Flagged by the balance check (a quick kick may carry through): **test held first** |
| **Rolls and flips** | `forward_tumbling`, `left_tumbling` (side roll) | Floor moves: soft mat only |
| **Handstand** | `handstanding` | The hardest: hold-test it first |
| **Strength** | `pushup` | |
| **Get up** | `forward_standup` / `backward_standup` after each floor move | |

The routines program (`../Humanoid/RoboNova1/Programs/current/Routines.bas`, IR key 2) **waits for key 1 before each medium move** (key 3 skips it), so
you can steady or catch the robot.

**Score:** 10 per element landed and recovered without help, 5 if a hand steadied it, 0 if it
fell, plus 5 for each recovery it makes by itself (get up). **Measure:** how far each walk
style goes per step, and how much each roll moves it.

**Any robot:** a spider: walk styles (its own gaits: tripod, ripple, wave), a "push-up" on
all legs, rearing on its back legs, turning in place.

### Hard: the obstacle course and mapping

As before: [`Obstacle-Course.md`](../Humanoid/RoboNova1/Mission/Obstacle-Course.md) (courses A-E, then arena E and E+ for
mapping). **Course 1** is the real course (`Media/Private/005.mp4`;
`../Software/Mapping/arenas/arena_a.json`): wood, three blocks, the cables, the rug and
the case, under the bench (the bridge), a hard left and right, an unknown end. It's run three
ways, from easiest to hardest:

| Version | The robot knows | It must | RoboNova, head variant | Quadcopter, head variant |
|---|---|---|---|---|
| **Map it** | the space's size | see everything, then come home | maps nearly all of it, but rarely ends back at the start | maps it; gets home in about half its runs |
| **Waypoints** | the route: each section's middle, in order | reach each point in turn, then map the rest and come home | reaches the end in about half its runs, with many bumps, but almost never does the whole route and gets home | reaches the end nearly always; the whole route and home in about half |
| **Find your way** | only where the finish is | find its own way there through the unknown | almost never | most runs |

Simulated, 30 runs each, counted as **Done**: the run did what its version asks, where the robot really went (Decision 0023).
**Not yet re-run:** the simulations by stage this came from were removed on 2026-11-27 (proposal 0079); they're redone by
variant (each robot's own, in arena A's table, `Software/Mapping/results/arenas/`), the RoboNova's low sensors once it has a
variant with them.

With heights (Decision 0017) the RoboNova's sensors (17-32 cm up) look straight over Course 1's
low blocks and it walks into them; it needs a low sensor for this course. The quadcopter flies
over them. (Before heights, with everything tall, the RoboNova's waypoints run reached the end
10/10.)

`run_sim.py --mode route` or `--mode find` (and `run_robot.py`, and the Control Room's Map tab's
*Mode*). Why route mode differs from mapping: `../Development/Decisions/0013-route-mode.md`.

## Walk styles and moods

The library has 8 walk styles, each the normal `forward_walk` reshaped
(`../Humanoid/RoboNova1/Simulation/moves/walk_styles.json`), and each passes the balance check:

| Style | Mood | How it differs | Margin (balance check) |
|---|---|---|---|
| `walk_slow` | careful | half speed, smaller arm swing | +12 mm |
| `walk_fast` | in a hurry | 1.5 × speed, bigger arm swing | +6 mm (least margin; momentum isn't in the check: test held) |
| `walk_confident` | confident | longer stride, big arm swing | +11 mm |
| `walk_cool` | cool mover | more hip sway, big arm swing, elbows bent, short pauses | +14 mm |
| `walk_goose` | proud | stiff straight leg, big arm swing | +12 mm |
| `walk_hesitant` | nervous | short steps, arms tucked, long pauses | +9 mm |
| `walk_tired` | tired | shorter, lower steps, slow, pauses, arms hanging | +12 mm |
| `walk_sneaky` | sneaky | short high steps, arms forward, slow, pauses | +16 mm |

**What the balance check taught:** the side-to-side **sway** is what carries the weight over
the standing foot. The first versions of "tired" and "sneaky" had less sway, and tipped; a
goose step with a longer stride tipped too. Changing a style is safe in one direction: more
sway, a normal or shorter stride.

**Make your own:** add a style to `walk_styles.json`, run `build_library.py` (it reports the
check), then `gen_bas.py`. Step lengths are estimates until filmed (stride × the normal walk's
10 cm).

## Dances

Five dances in the library, each one move (`dance_<name>`) made from beats in
`../Humanoid/RoboNova1/Simulation/moves/dances.json`: library moves, or simple poses (arms up, out,
forward; leaning onto one foot). Each passes the balance check as a whole:

| Dance | Style | Margin | Length |
|---|---|---|---|
| `dance_robot` | the robot: stiff, snappy, pops and freezes | +31 mm | 8 s |
| `dance_disco` | point up, point down, hips side to side | +26 mm | 10 s |
| `dance_sway` | slow sway with arms in the air | +23 mm | 5 s |
| `dance_party` | a medley of library moves: wave, hip circles, shrugs, `rapid_cong` | +14 mm | 43 s |
| `dance_victory` | hands up, fist pumps, a bow | +49 mm | 5 s |

The easy routine ends with the victory dance; the medium one has the robot dance after the
mood walks. **Make your own:** add beats to `dances.json`, then `build_library.py` and
`gen_bas.py`; to use it in a routine, add it to `routines.json` and run `make_routines.py`.

## Arms (a fixed base)

**The board:** a sheet of card about **40 × 30 cm**, fixed in front of the arm, with a 5 cm grid
drawn on it and the arm's base position marked. A coloured sticker on the arm's wrist (or
gripper) lets the camera page track it.

### Easy: Reach

Touch **five coins** placed on grid points, in order, then return to rest. The PC works out
the joint angles for each point (`Arms.md`: forward and inverse kinematics), checks them, and
runs them as moves.
- **Score:** 10 per coin touched; minus the miss distance in cm (from the tracking).
- **The RoboNova can do this too**, with its left arm, standing (`Arms.md`, first test).

### Medium: Pick and place

Three light blocks (2-3 cm foam or folded card) on start squares: move each to its target
square, then **stack two**.
- **Score:** 10 per block placed inside its square, 5 if touching the line, 10 for a stack
  that stands.
- **Two arms:** pass a block from one arm to the other in the middle of the board.

### Hard: Draw and map

1. **Draw:** hold a pen and trace a square, a circle, and a letter. Score: how far the line
   strays from the template (measured from a photo).
2. **Map blind:** with a distance sensor on the wrist (the Sharp IR from the dart launcher would
   do), sweep the board, find where 3 hidden objects are, and touch each one. This is the
   mapping mission in miniature: the same mapper, with the sensor's position known exactly
   from the joint angles.

## Filming and scoring

Use the same camera spot and the same mat or board each time, so runs compare. The camera
page names the files by robot, stage and take, and its track gives the measurements. Record
scores in a table next to each episode in `Filming.md`.
