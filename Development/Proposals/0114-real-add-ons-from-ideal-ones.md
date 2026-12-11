# 0114: Real add-ons made from ideal ones

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-12-07 (written at the maintainer's request) |
| **Robots** | Any: the demo robots move to ideal add-ons; each real robot's add-ons are made from them |
| **Area** | Add-ons (`Software/addons.py`, `Software/sensors.json`, `Software/Addons/`); the Add an add-on page (proposal [0112](0112-the-hosted-copy-does-everything.md), step A1) |
| **Issue** | (none yet) |

## The problem

An add-on today is a whole file on its own. A real robot's add-on (the RoboNova's GP2D12, one of about 50 across
the real robots) copies everything it needs (its settings, what it gives, how it's simulated) and shares nothing
with the generic add-on it is a case of, so a change to the generic one never reaches it, and nothing says it *is*
a distance sensor rather than something that happens to give `distance`.

The generic add-ons, which the demo robots fit, aren't ideal either: `Software/Addons/distance.json`'s `kind`
borrows real parts' numbers (sonar is the MaxSonar-EZ1, IR the Sharp GP2Y0A02, 0.2 to 1.5 m). So a demo robot's
results are neither the best case nor any one real robot's.

And a sensor's range has no place on the Add an add-on page (proposal 0112, A1): starting from the GP2D12 and
renaming it keeps `"simulate": {"sensor": "sharp-gp2d12"}` without a word, so a new part with a different range
would be simulated with the old one's (the maintainer, 2026-12-07).

## The idea

Three layers, the same for every kind of add-on. Distance is the worked example, because it has the most kinds
of part.

1. **The category: an ideal add-on** (`Software/Addons/<id>.json`, as now). One per category: `distance`,
   `scanner`, `compass`, `grip`, ... Its settings pick the **family**, the thing that changes the physics:

   | `kind` | The family | Simulated as |
   |---|---|---|
   | `sonar` | a wide cone that sees the nearest thing in it | `ideal-sonar` |
   | `ir` | a thin ray; its readings rise as things come closer | `ideal-ir` |
   | `tof` | a ray, or a row of zones | `ideal-tof` |
   | `laser` | a thin ray, far | `ideal-laser` |

   Each family's **ideal model** is a new entry in `Software/sensors.json` (`"ideal": true`): a large range,
   little noise, a quick read, so it's the best case of its family, not any part. The demo robots' variants fit
   these: their results say what the robot could do with a perfect sensor of that kind.

2. **The part: its entry in `Software/sensors.json`** (as now: `sharp-gp2d12`, `maxsonar-ez1`, ...), keyed by the
   part, so every robot with that part shares it: its range (`min`, `max`), beam, noise, read time, and how a
   program reads it. Its numbers are the datasheet's first, then measured, with a `note` saying which. A part
   entry names its family (`"family": "ir"`), so a part can only stand in for an ideal model of the same family.

3. **The robot's add-on: made from a category** (`<Kind>/<Name>/Addons/<Folder>/addon.json`), saying only what's
   real about it on this robot:

   ```jsonc
   {
     "from": "distance",                       // the category it's made from (Software/Addons/distance.json)
     "id": "sharp-gp2d12",
     "name": "Sharp GP2D12 IR distance sensor",
     "part": "Sharp GP2D12 (the Hitec/Multiplex sensor)",
     "settings": {"sensors": {"max": 4, "each": {"kind": {"default": "ir", "choices": ["ir"]}}}},
     "impact": {"mass_g": 4, "power_ma": 35, "once": {"mounts": {"chest": 1}}},
     "simulate": {"sensor": "sharp-gp2d12"}  // its part: in place of the family's ideal model
   }
   ```

   Everything it doesn't say comes from its category: the settings it leaves alone, what it gives, the ports it
   takes, `per`. **The rule for what wins:** the add-on's own value, else its category's; objects merged key by
   key (so `settings.sensors.max` changes one thing), lists and plain values replaced whole. `addons.py` reads a
   made-from add-on as the one whole add-on the rest of the software sees today, so nothing that uses add-ons
   (fit, impact, what a variant redoes, the program maker, the simulator) changes.

**One level only:** an add-on is made from a category, never from another robot's add-on. Two robots with the
same part share its `sensors.json` entry, not a chain of add-ons; a robot made from another still shares its
add-ons as now (Decision 0045).

**Why no Sharp parent:** what makes distance sensors behave differently in the simulator is the family (cone or
ray, which way the readings go). Between Sharp parts, and between Sharp's IR parts and other makers', only the
numbers differ, and the part's entry holds those. A Sharp layer would repeat the IR family, and a third level
would mean following two parents to read one file.

**What the checks say:**
- A real robot's add-on still simulated by an ideal model: a warning on its Checks tab (*simulated as a perfect
  IR sensor: name its part*), since its results would be better than the robot can do.
- A part whose family isn't the category's (a sonar part in an IR-only add-on): a problem.
- A sensing category without an ideal model for each of its families: a problem (`check_all.py`).

**On the Add an add-on page** (0112's A1, changed): you start from a **category** (the ideal add-ons), not by
copying another robot's file. For a sensing one it then asks **which part**: the parts in `sensors.json` of that
family, each with its range, beam and noise; or **a new part**, with its range, beam, noise and read time, marked
as guesses until measured. **Create** writes the add-on (only what differs from its category) and, for a new part,
its entry in `sensors.json`.

## Why it's worth it

- The demo robots show the best case of each kind of sensor, and a real robot's results show its own parts:
  the gap between the two is what a better part would buy.
- A new add-on is a few lines (what's real about it), and a fix to a category reaches every add-on made from it.
- A part's range is always visible and always its own, on the page and in the file.

## What it would change

- **Shared:** `Software/addons.py` (`"from"`, read and merged in `load()`; its problems and the new checks),
  `Software/sensors.json` (the ideal models, `"family"` on each part), `Software/Addons/*.json` (each sensing
  category's families pointing at the ideal models), `Software/addaddon.py` and the Add an add-on page.
- **Each real robot's `Addons/`:** every add-on rewritten as made from its category, saying only what differs (a
  script does it, checked to give exactly the same whole add-on as before). The RoboNova's, the RoboZak's, the
  Moveo's, the Thor's and the Tamiya's.
- **The demo robots' results** change (ideal models in place of borrowed parts): those experiments are scheduled
  (`batch.py schedule`), for the maintainer to start.
- **Decisions it touches:** 0033 (variants from add-ons), 0045 (a robot made from another shares its add-ons).
  A new decision: *a real add-on is made from an ideal one; the part's numbers are the part's*.
- **Safety:** none (files and the simulator only).

## How we'd know it works

- Every real robot's add-ons, rewritten as made from their categories, read back exactly as before (a test
  comparing each whole add-on), and `Software/checks.py` for each robot gives the same results.
- `test_addaddon.py`: an add-on made from `distance` with a new part writes the two files and the part's entry,
  and simulates with the part's range.
- The demo robots' results tables, regenerated, show the ideal models (simulated, 30 runs).

## Other ways

- **A Sharp (maker) parent between the category and the part:** see *Why no Sharp parent* above.
- **The range in the add-on itself:** simpler to find, but two robots with the same part would each keep its
  numbers, and drift apart.
- **Keep borrowing real parts for the demos:** their results would stay between the best case and any real robot.
- **Do nothing but show the range on the page:** fixes the hidden range, not the copying.

## Open questions

*From proposal 0119's question 2 (answered 2026-12-11):* the families stay a list of their own, with the sensor
models in `Software/sensors.json`, each naming the add-on type it belongs to in `Software/Addons/types.json`.

1. **How ideal?** A perfect sensor (no noise, a very long range), or the best of its family on the market (sonar
   to 10 m, IR to 1.5 m, ToF to 4 m, laser to 40 m, a little noise)? The second keeps the demos believable.
2. **Do the demo robots move to the ideal models now** (their results change), or keep the borrowed parts until
   a real robot of their kind is compared with them?
3. **The other categories:** do grip, compass, touch and the rest get the same three layers now, or only the
   sensing ones (distance, scanner, compass, position) first?
4. **Before or after the rest of proposal 0112?** It changes the Add an add-on page that 0112 makes work on the
   hosted copy (its A5).

## The work

Written once it's Accepted.

## Discussion

- 2026-12-07, the maintainer: the example robots' variants use idealised add-ons (a generalised distance sensor
  with a large range); real add-ons inherit from an idealised type and add their real configuration. Distance is
  the example to base the rule on.
