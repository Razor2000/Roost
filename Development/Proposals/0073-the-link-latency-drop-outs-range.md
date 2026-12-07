# 0073: The link in simulation: latency, drop-outs and range

| | |
|---|---|
| **Status** | Parked (2026-12-02) |
| **Opened** | 2026-11-26 |
| **Robots** | Any (the RoboNova's serial and Bluetooth links first) |
| **Area** | Control Room (the simulated link); mapping |
| **Issue** | (none yet) |

**Parked** (the maintainer, 2026-12-02: the real robot first). What would bring it back: a step on a
real robot meeting the problem this simulates.

One of a set of simulations to help with building robots (0062 to 0074), written 2026-11-26.

## The problem

The demo robot talks to the Control Room over a **simulated link** that never fails: every message
arrives at once, in order. Real links don't: Bluetooth adds a delay and stutters, Wi-Fi drops out at
the far end of the house, a serial lead comes loose. With Bluetooth LE or Wi-Fi coming
([0027](0027-ble-or-wifi-link.md)) and moves sent live ([0028](0028-send-any-move-live.md)), a late
or lost message means a move started twice, a stop that doesn't arrive, or a mapper deciding on old
readings. None of that can be seen or tested today.

## The idea

- **Link settings on the simulated link:** delay (and how much it varies), a share of messages lost,
  a drop-out every so often for so long, and a range (the link fades with distance from a spot in the
  arena, the PC's place). Presets for serial, Bluetooth classic, BLE and Wi-Fi.
- **Shown in the Control Room:** a link light that goes amber and red, the delay now, and messages
  lost, on the Control page (0055's side column).
- **Drills:** the stop button pressed during a drop-out (does the robot stop when the link comes back,
  or on its own when it's lost?), a mapping run at the edge of range.

## Why it's worth it

It tests the links (0027, [0041](0041-links-as-plug-ins.md)) and the stop's safety before the robot
relies on them, and shows whether a robot needs to stop itself when it hears nothing (a heartbeat).

## What it would change

- **Shared or a robot's?** Shared: the simulated link in the Control Room (and the mapper's simulator);
  a link's presets with its transport (0041's plug-ins).
- The Control page shows the link's state.
- Decisions to read first: [0005](../Decisions/0005-owner-safe-start-switch.md) (the owner's safe-start
  switch), [0007](../Decisions/0007-control-room.md).
- **Safety:** none new on the PC; it tests the stop path, which the hazard log covers. A finding that
  the robot needs to stop on a lost link would be a change to its program (a proposal of its own).

## How we'd know it works

A JavaScript test: with 50% loss, about half the messages arrive; a drop-out holds messages for its
length. The drills, run by hand in the Control Room. PC-tested; robot-tested when the same drill is
done on the real Bluetooth link (the maintainer's).

## Other ways

- **Test only on the real link:** needed too, but drop-outs can't be made to order.
- **An operating-system network simulator:** works for Wi-Fi only, and outside the project.

## Open questions

- Whether the demo robot should stop itself on a lost link (a heartbeat), and the real ones copy it.
- Typical delays for the RoboNova's Bluetooth module: measured, or a typical value.

## Discussion

- 2026-11-26, Claude: written at the maintainer's request.
- 2026-12-02: parked by the maintainer with the rest of the set (0062 to 0074): the real robot first.
