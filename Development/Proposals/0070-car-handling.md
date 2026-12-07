# 0070: Car handling: grip, turning, slopes and rough ground for wheeled robots

| | |
|---|---|
| **Status** | Parked (2026-12-02) |
| **Opened** | 2026-11-26 |
| **Robots** | Cars (the Tamiya Baja King, the example car) |
| **Area** | Simulation; mapping (the simulator's car) |
| **Issue** | (none yet) |

**Parked** (the maintainer, 2026-12-02: the real robot first). What would bring it back: a step on a
real robot meeting the problem this simulates.

One of a set of simulations to help with building robots (0062 to 0074), written 2026-11-26.

## The problem

The mapping simulator moves the example car ([`Example-Car/`](../../Car/Example-Car/README.md)) by its
nominal odometry, the way it moves the walkers. A real car, the Baja King above all, doesn't go where
it's pointed: its tyres **slip** when it speeds up, brakes or turns hard, its **turning circle** grows
with speed, it can **roll over** on a fast turn (a tall off-road car), and on a slope or grass it slows,
slides or stalls. A route that works in the simulator can then overshoot, spin out or tip, and the
mapper's position drifts from what its wheels count.

## The idea

- **A car model in the physics:** the chassis, four wheels with suspension and steering, and tyres
  with grip that falls off as they slip (a simple tyre curve), from numbers in the car's `robot.json`:
  weight, wheelbase, track, height of its centre of gravity, motor and gearing.
- **What it shows:** the real turning circle at each speed, the fastest safe turn before it slides or
  tips, the stopping distance, and how it does on a slope, grass or carpet (a ground type in the arena).
- **In the mapper:** the simulated car's real path against what its wheels counted, so the mapper
  learns how much to trust its odometry, and a route's speeds are checked for slides and roll-overs.

## Why it's worth it

It gets the Baja King ready for the Route, Map and Find stages before it's on the floor, and gives
Finds its limits real limits (speed in a turn, steepest slope). A fast, heavy car is a real hazard if it
goes where it wasn't meant to.

## What it would change

- **Shared or a robot's?** The car model shared (`Software/Simulation/`, a kind of physics model for
  any car); each car's numbers in its folder ([`Car/`](../../Car/README.md)).
- Arenas gain ground types and slopes (shared with 0064's surface types).
- Decisions to read first: [0015](../Decisions/0015-physics-simulation.md), 0019 (experiments are
  scheduled).
- **Safety:** none new on the PC; its limits go in the hazard log's Baja King entry.

## How we'd know it works

A test car on flat ground at low speed turns on its geometric circle (no slip), and slides above the
speed worked out by hand. The example car's mapping runs as scheduled experiments, in the tables.
Simulated; robot-tested when the Baja King's turning circle is measured on the floor (the maintainer's).

## Other ways

- **A ready-made vehicle model** (MuJoCo's examples, or a simulator like Gazebo's): possible, check the
  licence; the numbers still need to be ours.
- **Leave the car on odometry:** fine for a slow indoor car, wrong for the Baja King.

## Open questions

- Indoors only (carpet, wood) first, or outdoors too.
- The Baja King's numbers: weighed and measured once it's built.

## Discussion

- 2026-11-26, Claude: written at the maintainer's request.
- 2026-12-02: parked by the maintainer with the rest of the set (0062 to 0074): the real robot first.
