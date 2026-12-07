# 0054. A robot that talks back gets working over its link; those stages mark themselves

**Date:** 2026-12-02 · **Status:** Accepted (by the maintainer 2026-12-02; with proposal [0107](../Proposals/0107-get-it-working-over-the-link.md)); changes part of [0042](0042-a-stage-passes-when-its-sim-readiness-does.md)

## Context
On 2026-12-02 the maintainer took the RoboNova through the stages on film. The probe found its
servos and sensors over Bluetooth, and that completed nothing: stage 2 wanted a show-me film and
three ticks a joint by hand, and the probe over a link counted only at stage 8. The power test
(stage 3) stood the robot up before its zeros were checked (stage 4), and it fell.

## Options
- **As it was** (proposal 0095, Decision 0042): stages 1 to 7 by native programs on film, the
  link at stage 8, every stage marked robot-tested by the person's done button.
- **Over the link where there is one (chosen):** stage 2 is the probe (the stop, find, a nudge
  with one key press a joint, the sensors, the guessed lengths), stage 3 a power ramp lying down,
  stage 4 the zero pose held and read back, one program for all three. A stage whose every row is
  recorded on the real robot marks itself robot-tested.
- **Swap Power and Zero:** fixes the order, renumbers the stages again, and still stands a robot
  up to test its power.

## Decision
Over the link where there is one (the maintainer, 2026-12-02). A variant that doesn't talk back
keeps the film-and-tick lists. The sign-off of the drawing is the probe's answers and one key
press a joint (*that's the one*), not three ticks. The stage marks itself, on Real only, once every
row is recorded and its Sim readiness gate is met; the done button and the status editor stay.

## Consequences
- The robot's own answers are the evidence, saved as each row is done; nothing in stages 2 to 4
  lets it fall (stage 4 stands only while held).
- The Control Room moves the real robot at stage 2, not stage 8: ALL OFF is proved first.
- *Answered and moved* doesn't show which way a joint turns: that is left to Zero and Calibrate.
- A sensor *returning a value* (not 0 or 255) doesn't prove which sensor it is.
- A status word is now written by the software, from what was recorded on the robot, with its date.
- Reversing it: stage 2's and 3's lists back to the film-and-tick ones (`Software/stages.json`),
  and the marking taken out of Control (`js/control.js`).
