# 0097: The Bluetooth module's CONNECT message, read by the robot's programs

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-11-30 |
| **Robots** | Humanoid/RoboNova1 (Current and any variant with the Bluetooth module) |
| **Area** | The roboBASIC programs that read ERX: their templates (`Software/roboBasic/*.template.bas`) and `Software/roboBasic/make_probe.py`; the module's notes (`Addons/Bluetooth/README.md`) |
| **Issue** | (none yet) |

## The problem

When a PC, phone or the gamepad connects, the Bluetooth module (a Promi-ESD) sends a line to the
robot on ERX: `CONNECT` followed by that device's 12-digit address. When the link closes, it sends
`DISCONNECT`. (These are its "SD responses", register S10 = 1, its setting before and after the
2026-11-30 factory reset. The maintainer chose to leave the module as it is, so the programs deal
with them.) Seen on the PC on 2026-11-30: `CONNECT …` on connecting and `DISCONNECT` on closing,
on the wired side.

The programs read ERX **one character at a time as commands**, so today those letters are taken
as commands:
- **`Owner-Safe-Start.bas`:** `C` is Right and `E` is Up (the gamepad's letters), so connecting
  could start moves nobody sent.
- **`Calibration.bas` and `Calibration-Simple.bas`:** before each part they wait for "any byte over
  Bluetooth", so connecting would start the next part, which moves the robot.
- **`Probe.bas`:** `O` (switch a servo off) takes the `N` after it as a channel, which is over 31,
  so nothing happens. It's harmless, but the probe answers `D` to a command nobody sent.
- **`Mapping-Robot.bas`, `Power-Test.bas`, `Zero-Check.bas`:** each reads ERX, so the same check
  applies to each.

The message is also useful: it's the robot's only sure sign that a device has just connected, and
`DISCONNECT` is its only sign that the link has dropped.

## The idea

**Each program recognises the module's lines and acts on them, instead of taking them as commands.**

- **Telling the message from a command:** at 4800 baud the module's line arrives all at once (about
  2 ms a character). A key from the gamepad or the PC arrives alone. So when a `C` or a `D` arrives
  and more characters follow straight away, it's the module talking: the program reads up to the
  end of the line (CR LF) and checks for `CONNECT` or `DISCONNECT`. A lone `C` or `D` is still a
  command. The exact wait (a few ms with `ERX`'s no-byte label) is settled when it's written.
- **On `CONNECT`:** confirm the link at start-up. The program beeps, shows `BT ON` on the LCD where
  it has one, and sends its hello line back (the probe's `I PROBE MR-C3024 1`, `Ready` for the
  others). The PC then knows the robot heard it, not just the module.
- **On `DISCONNECT`:** the robot does what it does when it loses its controller. It stops at the end
  of the move it's in, goes to its standing pose and waits; it doesn't carry on with the last
  command. A program that's waiting already just carries on waiting.
- **Programs that wait for "any byte"** don't count the module's lines as a byte.
- **One routine, written once:** a shared block in the templates (and in `make_probe.py`'s output),
  so every program reads the lines the same way. The PC side doesn't change: the Control Room and
  the probe page already open the port and wait for the hello line.

## Why it's worth it

Connecting can't make the robot move. The robot itself confirms that the link is up at start-up
(the beep and the hello line), which is the confirmation a stage needs. And a dropped link stops
the robot instead of leaving it on the last command.

## What it would change

- `Software/roboBasic/*.template.bas` that read ERX, and `Software/roboBasic/make_probe.py`; the
  `.bas` files regenerated (`Software/roboBasic/regenerate_all.py`), never edited by hand.
- `Simulation/moves/bas_moves.py` and `switch_program.py`, if they parse the ERX dispatch.
- `Addons/Bluetooth/README.md` (what the programs do with the lines), `Software/roboBasic/README.md`.
- **Safety:** this is movement code. On `DISCONNECT` the robot stops and stands; on `CONNECT`
  nothing moves. Review the hazard log (`Development/Hazard-Log.md`, M6: the robot
  moving on its own over Bluetooth after the link fails) before it's built; the module's lines
  taken as commands are a new cause for it. Every program first runs lying down, with the servos off
  where it can.

## How we'd know it works

PC-tested: the programs compile in roboBASIC v2.72 and `check_all.py` passes. A test feeds each
program's ERX reader the module's lines (taken from the 2026-11-30 capture) and a lone `C` and
`D`, and checks the lines aren't taken as commands and a lone key still is. Robot-tested (with a
date): connecting from the PC beeps and sends the hello line; connecting moves nothing; closing the
port mid-move stops the robot standing.

## Open questions

- **What `DISCONNECT` does:** stop and stand (as above), or crouch and switch the servos off?
- **The hello line:** one line for every program (its name), or the probe's form for all of them,
  so the Control Room can tell which program is running?
- **The gamepad:** does it connect with the same `CONNECT` line? It should (the module sends the
  line for any device), but it's not been seen yet.

## Discussion

- 2026-11-30: written at the maintainer's request. The module stays as it is (S10 = 1); the
  programs look for its message to confirm start-up over Bluetooth.
- 2026-12-02: the shared proposal [0107](../../../Development/Proposals/0107-get-it-working-over-the-link.md) (Discussing) touches this: stages 2 and 3 over the link for a variant that talks back, one program for both. Nothing here changes until it's accepted.
