# 0071: Flying: thrust, hover time and wind for a quadcopter

| | |
|---|---|
| **Status** | Parked (2026-12-02) |
| **Opened** | 2026-11-26 |
| **Robots** | Quadcopters (the example quadcopter; a real one when there is one) |
| **Area** | Simulation; mapping (the 3D fly-through) |
| **Issue** | (none yet) |

**Parked** (the maintainer, 2026-12-02: the real robot first). What would bring it back: a step on a
real robot meeting the problem this simulates.

One of a set of simulations to help with building robots (0062 to 0074), written 2026-11-26.

## The problem

The mapper's example quadcopter ([`Example-Quadcopter/`](../../Flying/Example-Quadcopter/README.md))
takes off, scans and lands, but it flies like a cursor: no weight, no thrust, no battery. Someone
building a quadcopter needs to know before buying parts: **will it lift itself and what it carries**
(a sensor, a camera), **for how long** on this battery, and **how it copes with a draught** indoors
(a fan, an open window) or wind outside. Getting it wrong means a drone that can't take off, or one
that flies for two minutes, or one that drifts into a wall.

## The idea

- **A build sheet:** frame weight, motors (their thrust and current against throttle, from the
  datasheet), propellers, battery (cells, mAh) and what it carries. It gives the **thrust-to-weight**
  (suggested at least 2 to 1), the **hover throttle**, and the **hover time** and flight time with a
  margin, from the current at hover against the battery (with 0063's run-time sum).
- **A simple flight model:** the quadcopter as a body with four thrusts, its controller holding a
  height and a heading, flown through the arena in the fly-through, with gusts of wind of a chosen
  strength. It shows how far it drifts and whether it stays in the room.
- **Checks on a flight plan:** the mapper's route checked against the flight time (it must land with
  a reserve) and the room (distance to walls in a gust).

## Why it's worth it

It sizes the parts before money is spent, and keeps a flying robot's first flights inside what it can
do. A quadcopter indoors is the project's highest hazard ([`Hazard-Log.md`](../Hazard-Log.md)): its
limits should be known first.

## What it would change

- **Shared or a robot's?** The build sheet and the flight model shared (`Software/Simulation/`); each
  quadcopter's parts in its folder under [`Flying/`](../../Flying/README.md).
- The fly-through gains wind and a battery gauge.
- **Safety:** none new on the PC; the hazard log's flying entries gain the margins it uses.

## How we'd know it works

A test: a made-up quadcopter's hover throttle and time match a sum by hand. The example quadcopter's
mapping runs with wind as scheduled experiments. Simulated only; a real one is robot-tested when there
is one (tethered first: the maintainer's).

## Other ways

- **An online calculator** (eCalc and similar): good for the build sheet; not part of the project and
  not open.
- **A flight-controller's own simulator** (Betaflight's or PX4's software-in-the-loop): much more
  faithful, worth it once there's a real quadcopter; a big download (ask first).

## Open questions

- Whether the example quadcopter's numbers should be made up, or taken from a typical small indoor
  build (with a source).
- Whether it's worth doing before there's a real quadcopter in the plan.

## Discussion

- 2026-11-26, Claude: written at the maintainer's request.
- 2026-12-02: parked by the maintainer with the rest of the set (0062 to 0074): the real robot first.
