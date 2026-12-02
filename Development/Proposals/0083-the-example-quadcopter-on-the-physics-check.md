# 0083: The example quadcopter on the physics check, as a desktop micro quad

| | |
|---|---|
| **Status** | Done (2026-12-01; accepted by the maintainer 2026-11-29; PC-tested, its move check scheduled) |
| **Opened** | 2026-11-28 |
| **Robots** | The example quadcopter ([`Flying/Example-Quadcopter/`](../../Flying/Example-Quadcopter/README.md)) |
| **Area** | Simulation (the physics check); the example quadcopter's folder |
| **Issue** | (none yet) |

One of four, one for each demo robot other than the humanoid:
[0082](0082-the-example-spider-on-the-physics-check.md) (the spider), this one (the quadcopter),
[0084](0084-the-example-car-on-the-physics-check.md) (the car) and
[0085](0085-the-example-arm-on-the-physics-check.md) (the arm). Each assumes a **simple desktop
setup**: a small, cheap build of its kind, run on a desk top.

## The problem

The physics check models servos holding a pose on a floor and asks whether the robot stays up. A
quadcopter has no servos and no pose: it stays up by its four thrusts and its flight controller. So
the example quadcopter can't be checked at all, and there's nowhere to see a take-off, a hover or a
landing before a real one is bought, where a mistake is a crash or a propeller cut (Q1, Q4).

## The idea

**The desktop setup it assumes:** a micro quad of the "ducted" kind, about 75 mm across, 30-40 g,
four brushed or small brushless motors in guards, a 1S pack, taking off from and landing on a desk
top, flying no higher than 50 cm in a desk-sized box (about 120 × 60 × 60 cm). Light and guarded
because a desk is at face height.

- **A model:** the block URDF from its `body.json` (0049): the frame and four motors as masses,
  and a **thrust** at each motor (MuJoCo's motor actuator on a site, pushing up, with a turning
  torque for yaw) instead of a servo.
- **Its numbers in `robot.json`:** each motor's thrust and current against throttle (a typical
  micro motor's curve, marked a guess), the pack's voltage and capacity (`electrics`).
- **A simple flight controller** in the simulation: holds a height and level, turns to a heading:
  the same job the real one's firmware does, simply (a PID on height and on each tilt).
- **Moves** for a flying robot: take off to 30 cm, hover 10 s, turn 90°, move 20 cm each way, land.
- **What counts as passing:** it stays inside the box, never tilts past a limit, lands upright
  within a few cm of where it should, and the hover throttle leaves headroom (thrust at least twice
  its weight).
- **Its variants' weights:** each variant (stock, OK, Good) weighed from its add-ons (`weights.py`, 0091); the heaviest shows how
  much the extra sensors cost in headroom and hover time.

Then the Experiments tab's *+ Move check* schedules it, a column per variant.

## Why it's worth it

**The point of filling the examples out** (the maintainer, 2026-11-28): a new robot is made from its
kind's example and inherits everything from it (`Software/addrobot.py`, 0049), so the more an example
has, the less a real robot builds from scratch. The stages from Get it working on then replace each
inherited guess with the robot's exact numbers, until its simulation and ROS 2 files are its own
([0054](0054-a-model-page-for-every-robot.md) lists which stage measures which fact).

It's the first robot on the check that isn't held up by its joints, so it proves the physics really is
for any robot. It answers the first question anyone building one asks (will it lift what I put on it,
and for how long), and shows a flying robot's stages without one in the room.

## What it would change

- **Shared or a robot's?** Shared: thrust as a kind of actuator in `physics.py`, the simple flight
  controller and the "stays in the box" verdict (`Software/Simulation/`). The quadcopter's: its
  numbers, `mounts_at` and flight moves, in its folder.
- It's the simplest part of [0071](0071-flying-thrust-hover-and-wind.md) (thrust, hover and wind):
  no wind and no route here; 0071 adds them.
- Builds on [0049](0049-a-new-robot-drawn-from-its-kind.md) (the block URDF).
- Decisions to read first: [0015](../Decisions/0015-physics-simulation.md), 0035.
- **Safety:** simulated only. When a real one is built, Q1 (propellers off on the bench), Q2 (stop
  means land) and Q4 (a cleared room) apply; a desk-top flight is a face-height flight, so it adds a
  line to Q4 (`../Hazard-Log.md`) when the quad is real.

## How we'd know it works

PC-tested: a quad of known weight hovers at the throttle the sum gives; with one motor cut it falls
(the check sees it). Simulated: the move check scheduled for its three variants.

## Other ways

- **A flight simulator** (Gazebo with PX4 or Betaflight's SITL): the real firmware in the loop, much
  closer to flying, but Linux, a large download and a lot to set up; worth it at 0071 or later.
- **Only the build sheet** (thrust-to-weight and hover time, no flight): 0071's first part, cheaper,
  but nothing to watch.

## The work

Built in phase 4, after 0049, in this order: 0082, 0083, 0084, 0085, then 0089 (`NEXT-STEPS.md`). Each step is PC-tested; the move check's results are scheduled, never run (Decision 0019).

- [x] **1. Thrust in the physics:** a body with no joints flies free (a free joint), each motor part a thrust site pushing up
  with a yaw torque (MuJoCo's motor actuator), its curve (thrust and current against throttle) from `robot.json` `"thrust"`
  (a typical micro motor, a guess), and `electrics` (a 1S pack). Done when: a quad of known weight hovers at the
  throttle the sum gives, and with one motor cut it falls (a test).
  **Done 2026-12-01, PC-tested:** `Software/Simulation/physics/flight.py` (`Quad`: the frame on a free joint, each
  drawn motor a site with a filtered motor actuator, its twist by `thrust.spin`; `hover()`, the hover sheet). The
  example is now the micro quad: its drawing 75 mm across its motors, 35 g with each part's weight (`body.json`,
  `variants.json`); `robot.json` `"thrust"` (an 0802 on a 40 mm propeller, 32 g flat out, a guess), `"electrics"`
  (1S, 300 mAh), `"physics"` (a desk's friction), `"mounts_at"` and `paths.urdf`, its block URDF made by
  `block_urdf.py` (new rule: a body with nothing turning is one link, its box round every part). Stock: 3.7 times
  its weight, hovers at 49 %, about 3.3 minutes; OK 1.3 times; Good 0.39 (can't lift off). `test_flight.py`.
- [x] **2. The flight controller:** a simple one in the simulation (a PID on height, on each tilt and on heading).
  Done when: it holds 30 cm for 10 s within 2 cm, level within 5° (a test).
  **Done 2026-12-01, PC-tested:** `Quad.fly(target, seconds)`: a PID on height (with the target's own speed, the
  integral only near it), on place by tilting (at most 25°), a geometric PD on each tilt and the heading, gains from
  its own weight and inertia; a mixer by each motor's place from the centre of mass. From the desk it holds 30 cm
  within 1.1 cm, level; back level within 1 s of a 15° knock; turns to 90° (`test_flight.py`, 9 checks).
- [x] **3. Flight moves:** their own format (`paths.flights`: each a list of targets, height, heading, x, y, seconds),
  and the example's: take off to 30 cm, hover 10 s, turn 90°, move 20 cm each way, land. *Needs judgement* (the format's
  fields, written out first).

  **The format** (written out 2026-12-01, agreed by the maintainer the same day; built, PC-tested: `flight.py` `plan()` and `fly_flight()`, the example's `Simulation/flights.json`): `robot.json` `paths.flights`
  names `Simulation/flights.json`:

  ```jsonc
  {"about": "...", "flights": [
    {"name": "desk_hop", "about": "take off to 30 cm, hover 10 s, turn 90°, 20 cm each way, land",
     "targets": [
       {"height_cm": 30, "s": 2},                 // climb to 30 cm in 2 s
       {"hold_s": 10},                             // hover where it is
       {"heading": 90, "s": 2},
       {"x_cm": 20, "s": 2}, {"x_cm": -20, "s": 3}, {"x_cm": 0, "s": 2},
       {"y_cm": 20, "s": 2}, {"y_cm": -20, "s": 3}, {"y_cm": 0, "s": 2},
       {"height_cm": 0, "s": 3}                    // land: on the desk, its motors stop
     ]}]}
  ```

  - **A target** changes only what it names (`x_cm`, `y_cm`, `height_cm`, `heading` in degrees, + anticlockwise),
    the rest kept; `s` the seconds to get there (the target moving in a straight line, the controller following),
    `hold_s` the seconds it then stays. A flight starts on the desk where it is, facing 0.
  - **Its places are the desk's**, not its own: x to the right and y forward as it took off, the height above the
    desk (the box's axes, which the verdict uses), so "20 cm each way" after a 90° turn is still the desk's x and y.
  - **Landing** is a height of 0: it comes down at the speed `s` gives and stops its motors once it's been on the
    desk for half a second.
  - Centimetres and degrees, as the drawing and the moves are written; `flight.py` turns them into metres.
- [x] **4. The verdict:** inside the box (120 × 60 × 60 cm), never tilted past 30°, landed upright within 3 cm, the hover
  throttle leaving headroom (thrust twice the weight); "can't lift off" its own word (Good, with its LiDAR).
  **Done 2026-12-01, PC-tested:** `flight.py` `verdict()` and `check()`: *flies*, *can't lift off*, or LEAVES THE BOX,
  TIPS, LANDS OFF, NO HEADROOM (each with why). The desk hop on Stock flies (lands within 2 mm; 20 cm each way reached,
  past it by 2.4 cm at most where it turns back); OK: NO HEADROOM (1.28 times its weight); Good: can't lift off.
- [x] **5. On the Experiments tab:** scheduled for its three variants, never run; its README, Features, the changelog.
  **Done 2026-12-01:** a flying robot's flights are its moves in the move check: `matrix.py` (each flight on each variant,
  the hover sheets in `results.json`, its own `results.md`), `cells.py` (fingerprinted by `flight.py`, the model, the
  drawing, robot.json's thrust, physics and electrics), `batch.py` (+ Move check lists it), `freshness.py`, the
  Experiments table's colours; `test_flight.py` (20 checks). Scheduled for Stock, OK and Good: the maintainer's Start.
  Not built: watching a flight in the model viewer (clicking a cell says so).

## Open questions

None left (the maintainer, 2026-11-29):

- ~~The Good variant's LiDAR?~~ **Kept: the check shows the micro not lifting it**, a result in itself.
- ~~Its own move format?~~ **Yes:** a flight move is a list of targets (height, heading, position, how long) that the
  simulated flight controller follows, not joint poses.

## Discussion

- 2026-11-28, Claude: written at the maintainer's request, assuming a simple desktop setup.
- 2026-11-28, the maintainer: the micro quad (75 mm ducted).
- 2026-11-29, Claude: brought up to date with what's built since: the list of builds (`builds.json`) is gone ([0091](0091-the-simulation-built-from-the-add-ons.md) step 4, Decision 0046), so the check runs each variant, its weights from its add-ons (`Software/Simulation/physics/weights.py`); the block URDF loads for a drawing from above or from the side too, and every variant has a drawing, composed from its parent and its add-ons' parts where it has none of its own (0049). Still Discussing.
- 2026-11-29, the maintainer: Good keeps its LiDAR, the check showing it can't lift it; flight moves their own format. **Accepted**, with 0082, 0084 and 0085; steps under **The work**.
- 2026-12-01, Claude: steps 1 and 2 built (the thrust, the hover sheet, the flight controller); step 3's format written out under it for the maintainer. Found: OK (a scanner, a compass) weighs 100 g against 128 g of thrust, so it hovers at 86 % with little headroom; the mapper's profile (`quadcopter-example.json`) still describes a 20 cm quad.
- 2026-12-01, the maintainer: the flight format agreed. Claude: steps 3 to 5 built; Done.
