# 0074: Timing on the controller: whether a program runs fast enough on the robot's own board

| | |
|---|---|
| **Status** | Parked (2026-12-02) |
| **Opened** | 2026-11-26 |
| **Robots** | Any with a program on board (the RoboNova's roboBASIC first; the ESP32 head; the arms' boards) |
| **Area** | Programming (`Software/Programming/`); simulation |
| **Issue** | (none yet) |

**Parked** (the maintainer, 2026-12-02: the real robot first). What would bring it back: a step on a
real robot meeting the problem this simulates.

One of a set of simulations to help with building robots (0062 to 0074), written 2026-11-26.

## The problem

The simulations run the robot's moves at the speed they're written, as if the controller had all the
time it needed. Real boards don't: roboBASIC on the MR-C3024 is slow (reading a sensor, printing over
the link and working out a number each take milliseconds), and a sonar-and-turn loop that looks
instant may read the sonar only a few times a second. On an ESP32 a control loop that misses its time
makes a walk or a balance shaky. The person only finds out on the robot, when it reacts late, and
can't tell whether the program or the robot is at fault.

## The idea

- **A cost per instruction:** how long each roboBASIC command takes on the MR-C3024 (a table, timed
  once on the robot with a test program, the Its language stage), and the same for other boards' loops.
- **Timing a program:** a program walked through with those costs gives how long each loop takes and
  so how often it reads each sensor and how late it reacts; slow lines are listed.
- **In the simulation:** the simulated robot runs the program at the board's real speed, so a late
  reaction shows (it gets nearer the wall before it turns).
- **For the ESP32:** its control loop's time measured on the board and shown against its target (a
  line in Sim readiness).

## Why it's worth it

It explains a whole class of "it works in the simulator but not on the robot" (stage 7, Matches its
simulation), shows where a program needs to be faster, and is the case for moving work to the ESP32
head.

## What it would change

- **Shared or a robot's?** The timing walk shared (`Software/Programming/`); each board's table of costs
  in its robot's folder (or its controller's, if shared by several robots).
- A timing test program for the RoboNova, to measure the table (its own proposal in its folder).
- **Safety:** none new.

## How we'd know it works

A test: a made-up program of known commands times to the sum of their costs. The RoboNova's mapping
program timed, and the real robot's loop measured (a pin toggled each loop, or a count over the link:
the maintainer's) to check it.

## Other ways

- **Measure each program on the robot:** exact, and has to be done again for every change.
- **An emulator of the board:** far more work, and none exists for the MR-C3024.

## Open questions

- How to time roboBASIC commands without an oscilloscope (a loop of a thousand, timed on the PC over
  the link).
- Whether the costs depend on the firmware version.

## Discussion

- 2026-11-26, Claude: written at the maintainer's request.
- 2026-12-02: parked by the maintainer with the rest of the set (0062 to 0074): the real robot first.
