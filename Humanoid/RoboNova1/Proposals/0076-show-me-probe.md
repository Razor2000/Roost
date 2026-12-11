# 0076: The show-me probe: stage 2 for a RoboNova that doesn't talk back

| | |
|---|---|
| **Status** | Parked (2026-12-11: proposal [0109](../../../Development/Proposals/0109-the-link-from-stage-2-and-how-a-robot-is-driven.md), accepted, assumes a link from stage 2, and the Stock variant is held there until it has one; it comes back with a real robot that can't be given a link) |
| **Opened** | 2026-11-26 |
| **Robots** | Humanoid/RoboNova1 (Stock first) |
| **Area** | Its programs (`Software/roboBasic/make_probe.py`), stage 2 (Native program control); the shared side is proposal 0061 |
| **Issue** | (none yet) |

## The problem

Stage 2 (Native program control, proposal 0061) signs off the body drawing: every joint and
sensor is shown to be on the channel the drawing says, and turning the way it says. On Current,
`Probe.bas` does this over the Bluetooth module. **Stock doesn't talk back:** it has no Bluetooth
module, and roboBASIC's download cable is only for downloading. `Probe.bas` answers only on
ERX/ETX, so on Stock it can't answer at all. Stock's stage 2 note says it needs the show-me probe,
and that program doesn't exist yet.

## The idea

**`Show-Me.bas`: the robot shows each joint, one at a time, and the film proves it.** It's made by
the same generator as `Probe.bas` (`make_probe.py --show-me`), from the variant's body drawing,
so its list of channels can't disagree with the drawing it signs off. For each joint, in the
drawing's order:

1. **Beep its channel number:** low C for each ten, then a higher G for each unit (channel 12 is
   one C and two Gs). This is the same counting `Calibration-Simple.bas` and `Power-Test.bas`
   already use, so the film's sound says which channel is moving.
2. **Wait a second, then switch that servo on where it is.** `GETMOTORSET` reads its position
   first, so nothing jumps (hazard M1).
3. **Move it slowly a small step the + way and back:** about 15 servo units (roughly 15°), at
   `SPEED 2`. The drawing's axis says which way + should turn it, so the person can see whether
   it does.
4. **Switch it off (limp)** before the next one. Only one servo is ever on.

At the end it plays three rising notes and switches every servo off. The IR remote's power key
switches everything off at any time, as in `Probe.bas`.

**Done lying on its back on a mat** (0061's safe position for the probe): a wrong channel or
direction moves a limb in the air, and can't make it fall.

**Filmed with sound.** Then, on the project page's stage 2, the person goes through the drawing's
joints against the film and ticks each one: *it moved*, *it's the joint the drawing says*, *it
went the way the drawing says*. A joint that fails is a fix to the drawing (its channel or axis),
and the show-me probe is made and run again. When every joint is ticked, the drawing is signed
off (`"measured": {"channels": "show-me, <the film>, <date>"}`).

**Sensors:** Stock has none, so it has nothing more to show. A variant with sensors that doesn't
talk back (not one the RoboNova has today) would beep when each sensor is triggered. That's left
for when one exists.

**The dart launcher's trigger (channel 16) is never moved** (hazard G1). The generator leaves it
out of every show-me program, and `check_all.py`'s dart check covers the generated file as it does
the others. The trigger is checked by hand, as the dart launcher's README says.

## Why it's worth it

- Stock can pass stage 2 as it was bought, with nothing fitted, which is the first thing to film.
- The same program serves any RoboNova variant whose link isn't connected today (Talks back
  turned off for now on the project page).
- The film is the record: each joint's beeps and movement, in order, kept with the stage.

## What it would change

- **`Software/roboBasic/make_probe.py`:** a `--show-me` mode writing `Show-Me.bas` (CRLF, like
  the others), from the variant's drawing (`--variant`, Stock by default). It shares the channel
  list and the beep routine with `Probe.bas`'s generation. The generated file is never
  hand-edited, and `regenerate_all.py` makes it with the rest.
- **`test_probe.py`:** the show-me program has every joint of the drawing once, never channel 16,
  `GETMOTORSET` before any `MOTOR`, one servo on at a time, and `SPEED 2` or slower.
- **`variants.json`:** Stock's stage 2 note names `Show-Me.bas` as its `program` once it exists.
- **The shared side:** the project page's sign-off checklist (ticking each joint against the film,
  then writing the sign-off). That's a step of proposal 0061, which the probe's sign-off needs
  too.
- **Hazard Log:** M1 (servos jumping at power-up: `GETMOTORSET`), M9's lesson for a humanoid
  (directions unproven: a small, slow move, lying down) and G1 (never channel 16). Nothing new, as
  far as this draft sees: reviewed again when it's built.

## How we'd know it works

PC-tested: `test_probe.py` passes, and `Show-Me.bas` compiles in roboBASIC (Compile only). On the
robot (the maintainer's): Stock, lying on its back, runs it start to finish, filmed with sound.
Every joint is ticked on the project page, and stage 2 is robot-tested with the film named.

## Other ways

- **Fit the Bluetooth module to Stock for stage 2:** then it isn't Stock any more. Its film
  wouldn't show the robot as bought.
- **Every joint at once, a pose at a time** (the arms up, then the legs): faster, but one beep
  can't name several channels, and a wrong channel hides among the others.
- **The LCD to show the channel:** Stock has no LCD (it came in 2009, with the as-found
  electronics). The beeps work on every variant.

## Open questions

- **The step's size:** 15 servo units each way, or smaller for joints near their stop (the
  drawing's `range_deg` could cap it)?
- **The + way only, or + then −?** + only is half the movement and says the direction just as well.
- **How long between joints:** about 3 s gives time to read the film. All 16 joints would take
  about two minutes.

## Discussion

- 2026-11-26, the maintainer (proposal 0061): Stock has no active communication, so its probe
  program plays moves after beeps, and needs filming to confirm.
- 2026-11-26, Claude: drafted, reusing the calibration's beep counting and `Probe.bas`'s
  generator.
- 2026-11-27, Claude: [0080](../../../Development/Proposals/0080-the-controller-and-how-it-talks.md)
  and [0081](0081-the-robonovas-ports.md) (Discussing) would make this the probe made for Stock's
  ports (its status said by beeps) rather than a second program; if they're accepted, this text changes to match.

## The work

Not marked yet: it moves the robot, so no step will be settled.

- [ ] `make_probe.py --show-me` and its tests; `Show-Me.bas` generated.
- [ ] Compiled in roboBASIC (the maintainer's).
- [ ] Run on Stock, lying down, filmed; each joint ticked on the project page (the maintainer's).
- [ ] Stock's stage 2 note names it; the changelog; this proposal.
- 2026-12-02: the shared proposal [0107](../../../Development/Proposals/0107-get-it-working-over-the-link.md) (Discussing) touches this: stages 2 and 3 over the link for a variant that talks back, one program for both. Nothing here changes until it's accepted.
- 2026-12-03: the shared proposal [0109](../../../Development/Proposals/0109-the-link-from-stage-2-and-how-a-robot-is-driven.md) (Discussing) touches this: a link assumed from stage 2 for every robot, so this program for a variant with no link would be parked. Nothing here changes until it's accepted.
