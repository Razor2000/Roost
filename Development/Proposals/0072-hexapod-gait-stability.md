# 0072: Hexapod gait stability: how far each gait is from tipping, and with a leg lost

| | |
|---|---|
| **Status** | Parked (2026-12-02) |
| **Opened** | 2026-11-26 |
| **Robots** | Hexapods (the example spider; the spider build); any legged robot |
| **Area** | Simulation; the hexapod's moves |
| **Issue** | (none yet) |

**Parked** (the maintainer, 2026-12-02: the real robot first). What would bring it back: a step on a
real robot meeting the problem this simulates.

One of a set of simulations to help with building robots (0062 to 0074), written 2026-11-26.

## The problem

A six-legged robot can walk with three legs down (the tripod gait, fast), four (the ripple) or five
(the wave, slow and steady). Which one to use depends on how close each comes to tipping on the
ground it's on, and that's hard to see by eye. The spider ([`Hexapod/`](../../Hexapod/README.md)) is
a robot learnt from scratch, so its gaits will be new and untried, and a real leg can fail (a servo
dies, a foot slips off a step). The RoboNova's static balance check (its moves' report) does this for
one robot's poses; nothing does it for a gait, or for any legged robot.

## The idea

- **The stability margin through a gait:** at each moment, the shortest distance from the centre of
  gravity's shadow to the edge of the feet on the ground (the support polygon), drawn under the spider
  in the simulation player; red when it's near zero.
- **Gaits compared:** tripod, ripple and wave at a few speeds, on flat ground and a slope, with their
  smallest margin and how fast they go.
- **A leg lost:** the same gaits with one leg lifted (or limp), to show which still walk and which tip,
  so the spider's program can switch gait when a leg fails.
- **Shared with the RoboNova:** the same margin drawn for its walks (its static check, generalised).

## Why it's worth it

It gets the spider's gaits right in simulation before the spider is built, helps choose the leg
servos (with 0062), and tests what happens when a leg goes wrong (Finds its limits).

## What it would change

- **Shared or a robot's?** Shared (`Software/Simulation/`): the margin works for any legged robot from
  its model; the gaits in each robot's moves.
- Needs the spider's model in the physics (a URDF from its body drawing, 0049).
- Decisions to read first: [0015](../Decisions/0015-physics-simulation.md).
- **Safety:** none new.

## How we'd know it works

A test: a square of four feet with the centre in the middle has a margin of half the side. The example
spider's gaits as a scheduled experiment. Simulated; robot-tested when the spider walks.

## Other ways

- **Static margin only** (no speed): simple, right for slow gaits; a fast tripod needs the dynamic
  version (the zero-moment point), which could come second.

## Passed on from 0082

- 2026-11-29: **the support polygon drawn in a recording's figure** (the viewer's picture beside a run, a
  `robot.json` `paths.balance_check` module giving each pose's feet, centre of mass and margin), from
  [0082](0082-the-example-spider-on-the-physics-check.md): the spider's moves are made against the margin
  (`Software/Simulation/moves/support.py`, `hexapod_moves.py`), only the picture is missing.

## Open questions

- The example spider's model: from 0049's block URDF for its kind.
- Static first and dynamic later, or both at once.

## Discussion

- 2026-11-26, Claude: written at the maintainer's request.
- 2026-12-02: parked by the maintainer with the rest of the set (0062 to 0074): the real robot first.
