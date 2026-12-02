# IR receiver (the Remocon's IR sensor)

Hitec's **Remocon** is a TV-style IR remote that came with some RoboNova-1 kits. Its **IR sensor**
sits on top of the head and plugs into **AD7**, and roboBASIC reads the key pressed with
`REMOCON(1)`. It lets the person tell a running program what to do (walk, turn, a routine) by
hand, with no PC and no link. It can't send anything back.

**On your robot: fitted**, as sold (the maintainer, 2026-11-28). In `../../variants.json` it's on
**Stock** and **Current**. **Gyros, compass, turning head** takes it off, since that variant needs
AD7 for the dart launcher's Sharp IR and has no AD port left, so it can't be driven by the remote.
How a variant talks, and the remote's place in it, is proposal
[0081](../../Proposals/0081-the-robonovas-ports.md) (still Discussing).

## Wiring

From the manual's section 12, *Installing the Remocon and IR Sensor* (pp. 52-53 of
`ROBONOVA-Manual-ENG`, on CD2; the page image is `p027.png` in its `.pages/` folder):

![The IR sensor taped on top of the head, its lead down the back to AD7](wiring.svg)

1. Open the back cover.
2. Cut away part of the MR-C3024's **pin cover**, so the plug can sit under it.
3. Plug the sensor's lead into **AD7**, the right-most column of the top-right AD header.
   **The dark grey wire goes at the bottom** (ground), the same way round as the other AD sensors
   (signal, 5 V, ground from top to bottom).
4. Put the pin cover back.
5. Put a piece of 15 x 8 mm double-sided tape on the back of the sensor, and stick it **on top of
   the head**, its window facing up and forward.

## In a program

```basic
A = REMOCON(1)          ' the key pressed on remote 1 (0: none)
ON A GOTO MAIN, K1, K2, K3, ...
```

- **The remote's ID** (1 to 4) lets up to four robots each answer their own remote. Press **P1**
  (top left of the Remocon), pointed at the sensor, to pair it, and use the same number in
  `REMOCON(n)`. The add-on's `remote_id` setting holds it (1 if left out). The manual's template
  `action_auto.bas` is written for `REMOCON(0)`; change it to `REMOCON(1)`, as the manual says.
- **Which key does what** is the manual's REMOCON table (p. 57). Our templates
  (`Software/roboBasic/*.template.bas`) read it for their keymaps. Proposal 0080 brings these into
  one commands list per robot.
- **It isn't a stop.** A program only hears the remote while it's checking `REMOCON`, so the
  Power key stops a program that listens for it, nothing else. The switch is the stop
  (`../../../../Development/Hazard-Log.md`).

## What it takes

- **AD7.** No other sensor can use AD7 while it's fitted: not **gyro 4** (its pair is AD3 + AD7),
  and not the dart launcher's Sharp IR, which the gyros-head variant puts on AD7 (that variant's
  note says to check AD7 first). Proposal 0087 (what a variant has room for) catches this once a
  port can be named by its pin.
- **A place on the head.** A scanning head or the ESP32 sensor head would sit where it's taped
  (0087's `head` mount).
- **About 4 g and 5 mA** (estimates, not weighed or measured).

## Sources

- The manual's pp. 52-53, *Installing the Remocon and IR Sensor*, and p. 57, the REMOCON table
  (CD2, `../../Third-Party/Install/CD2/manuals/robonova_robobasic/ROBONOVA-Manual-ENG.pdf`; it
  says the Remocon and IR sensor "are not included in all kit versions").
