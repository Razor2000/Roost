# 0057. Every kind keeps its joints in body.json

**Date:** 2026-12-11 · **Status:** Accepted (the maintainer, answering proposal
[0119](../Proposals/0119-rules-in-config-not-code.md)'s open question 1)

## Context
Humanoids and hexapods describe their joints in a body drawing (`body.json`: each part, what it hangs from, how
it turns and how far). Arms, cars and quadcopters kept theirs in their own blocks in `robot.json` (`"arm"`,
`"drive"`, `"thrust"`), and the real Moveo, Thor and Tamiya Baja King have no `body.json` at all, so the pages
that read the drawing (readiness, wiring, measure, sign-off) have nothing to show for them
([`../Config-vs-Code-Report.md`](../Config-vs-Code-Report.md), section 7).

## Options
- Keep two models: the kind blocks for arms, cars and quadcopters, `body.json` for walkers (each page knowing
  which it reads).
- **One model: every kind's joints, wheels and motors in `body.json`, every page working for every kind
  (chosen, the maintainer: "every kind uses body.json for its joints").**

## Decision
Every robot of every kind has a `body.json`, and its joints, wheels and motors, with their numbers, are parts
in it. What isn't a part of the body stays out of it: how a controller addresses a joint (an arm's G-code axis
letters and units, its gripper command and G-code settings) goes with the controller (proposal 0119 part D).
The kind blocks go once their numbers have moved.

## Consequences
- The real Moveo, Thor and Baja King each get a body drawing (made from their kind's example, their own numbers
  in it, guesses marked as guesses until measured).
- `body.py` takes the numbers the engines need (a wheel's size, a motor's thrust); `drive.py`, `flight.py`,
  `arm_moves.py` and `arm_physics.py` read them from the drawing.
- Every result those engines saved goes out of date once (their code changes): the maintainer presses Start.
