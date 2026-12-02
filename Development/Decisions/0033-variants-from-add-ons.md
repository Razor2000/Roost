# 0033. Variants built from configurable add-ons; 15 stages in four phases; partly reverses 0032, replaces 0014's builds and 0018's stage-letter variants

**Date:** 2026-11-21 · **Status:** Accepted (with proposal 0048)

## Context
Decision 0032 gave every robot 21 shared stages. About half of them were really hardware: Better
power (a pack), Better body (SwivelHips), Knows its heading (a compass), Sees ahead, Scans around,
Knows where it is (sensors), Thinks on board (an ESP32 head). So the track was mostly one robot's
shopping list, and fitting something new, which changes the robot so that most stages need doing
again, couldn't be shown: a stage is done once. The same hardware had three names (an add-on, a
build in `builds.json` (0014), a variant letter such as 14s or 19L (0018)), and every arrangement
of a sensor was its own entry.

## Options
1. **Keep the 21 stages** and add variants beside them: the sensor stages and the variants say the
   same thing twice.
2. **One add-on per arrangement** (front sonar, two sonars, ...): what was there; the list grows
   with every arrangement and can't be explored.
3. **Stages for what the robot does, variants for what it's fitted with:** fewer stages; a robot
   has variants, each made of configurable add-ons in one format, each with its own status on
   every stage.

## Decision
Option 3 (the maintainer's, proposal 0048).

- **Four phases, 15 stages:** Get it working (Bring-up, Its language, Power, Zero, Calibrate, Its
  moves, Matches its simulation); Use it (Dance, Route, Map, Find); Use it advanced (Finds its
  limits, Advanced moves, Handles things, last); Hand over (ROS 2). Better power, Feels its way,
  Better body, the four sensor stages, Thinks on board and Beyond stop being stages.
- **A variant** is a robot with one or more **add-ons**, each with its settings. Every robot's
  first variant is **stock**; a variant records what it was made from. Each variant has its own
  status on each stage.
- **An add-on** is one file in one format: what it is, the real part (or "generic"), what it fits,
  its settings (a sonar's list of sensors, each with its direction), and its **impact** (weight and
  where, power, ports and channels, contacts blocked, what it gives, how it's simulated). Generic
  add-ons (for demo robots) are in `Software/addons/`; a real robot's are real parts it can take,
  in its `Addons/`. A real robot may plan with a generic add-on, marked *part not chosen*, Sim only.
- **What a new variant redoes** is worked out from the impact (ports: Bring-up; power: Power;
  weight or blocked contacts: Its moves and Matches its simulation; what it gives: the uses that
  need it; a new program: Its language; a link the Control Room drives over: Route, Map, Find). An
  add-on file may override it.
- **A big change redoes every stage:** a controller, body or power add-on, one taking a channel a
  move uses, or more than **5% of the robot's weight** (alone or with the variant's others).
- **The simulator's and the builds' keys stay** inside the code and saved results (0025), each
  variant mapping to one, so no result goes stale from this alone.

**Partly reverses 0032:** its 21 stages and their numbers. Its other parts stand: the stages are
shared and numbered in order, grouped in phases, and a robot keeps only its notes (now per
variant). **Replaces 0014's builds** (they become variants; its add-on fields move into the add-on
files; its build library's validity per build becomes validity per variant) and **0018's
variants as stage letters** (14low becomes a named variant with the low-sensor add-on). 0018's
choice of sensors stands.

## Consequences
- One shorter track for every robot; hardware choices live on the robot as variants anyone can make
  and compare, and an arrangement is a setting to try.
- A changed robot is pushed through the stages again, as it should be.
- Every stage number shown changes, and every robot's stage notes are rewritten per variant (a
  one-off script, checked), along with the Glossary, the mission, `Product/Features.md`, README.md's
  robot table and each robot's `Mission/`.
- `check_all.py` gains the add-on format, each real add-on fitting its robot's controller, and
  variants' add-ons and settings being in range.
- 0032's status becomes "Accepted; partly reversed by 0033"; 0014's and 0018's, "Accepted; partly
  replaced by 0033".
- **Partly reversed by [0045](0045-a-body-change-makes-a-new-robot.md)** (2026-11-28): a body change (new joints) makes a
  new robot made from the old one, not a variant.
- **2026-12-01, proposals 0093 and 0095:** 18 stages, renumbered once: Talks to the Control Room added as stage 8,
  and Handles things split in two (Launches things after it). A stage a variant hasn't what it needs for (its
  `"needs"`: a link, a grip, a launcher) is greyed for it, left out of its count, and never holds up the next one;
  a link added or removed redoes stage 8 alone.
