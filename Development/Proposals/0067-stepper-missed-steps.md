# 0067: Stepper missed steps: whether a move asks a stepper for more than it has

| | |
|---|---|
| **Status** | Parked (2026-12-02) |
| **Opened** | 2026-11-26 |
| **Robots** | Any with stepper motors (the Moveo and Thor arms) |
| **Area** | Simulation; the arms' G-code driver (`Software/Arm/`) |
| **Issue** | (none yet) |

**Parked** (the maintainer, 2026-12-02: the real robot first). What would bring it back: a step on a
real robot meeting the problem this simulates.

One of a set of simulations to help with building robots (0062 to 0074), written 2026-11-26.

## The problem

A stepper motor has no idea where it is: it counts the steps it's sent. If a move asks for more torque
than it has **at that speed** (a stepper gets weaker as it spins faster), or a faster start than it can
follow, it **misses steps**, and the arm is then somewhere else than the software thinks, with nothing
to say so. Every later move is off by that much, and an arm that thinks it's clear of the bench may
not be. The G-code driver ([0025](0025-arms-g-code-driver.md)) will send moves with speeds and
accelerations, but nothing checks them against the motors.

## The idea

- **Each stepper's torque curve** (its torque against speed, from its datasheet: a few points), its
  driver's current setting, and its gearing, in the arm's `robot.json`.
- **For each G-code move:** the torque each joint needs (to hold the arm and its load against gravity,
  and to speed it up), from the physics or the arm's model, against what the motor gives at that speed.
  Any moment it falls short is flagged with the G-code line, the joint and by how much.
- **A suggestion:** the slowest change that makes it pass (a lower top speed, a gentler acceleration
  on that line), which the person can accept into the program.
- **Margin:** a share kept in hand (suggested 30%), as steppers lose torque when warm.

## Why it's worth it

It catches the one fault a stepper arm can't report itself, before it happens, and helps pick motors
and gearing for a build. It goes with the reach and payload check (0066).

## What it would change

- **Shared or a robot's?** Shared (`Software/Arm/`); each arm's motors and gearing in its folder.
- The G-code driver gains a check before send (0025).
- **Safety:** an arm that has lost steps can move into something; the hazard log's arm entries should
  say a program is checked before it runs. Homing after a suspect move stays the person's.

## How we'd know it works

A test move made too fast on purpose is flagged, and slowed down passes. Simulated; robot-tested when
a move the check passed runs on the Moveo and comes back to home without a gap (the maintainer's).

## Other ways

- **Encoders on the joints,** which see missed steps: better, and new hardware (an add-on and a
  variant); this check is still useful with them.
- **Run everything slowly:** safe, and slow.

## Open questions

- The Moveo's and Thor's motors and drivers: which datasheets.
- Whether the check runs in the browser (Control Room) or the Python driver, or both.

## Discussion

- 2026-11-26, Claude: written at the maintainer's request.
- 2026-12-02: parked by the maintainer with the rest of the set (0062 to 0074): the real robot first.
