# 0056. A stage's status is worked out from information; a variant inherits information, never statuses

**Date:** 2026-12-11 · **Status:** Accepted (the maintainer, with proposals 0115 and 0117); replaces
[0042](0042-a-stage-passes-when-its-sim-readiness-does.md)'s done button, and changes
[0043](0043-three-variants-for-a-demo-robot-stock-for-a-real-one.md)'s "a real robot's stock is as sold"

## Context
The maintainer has built a second RoboNova from spare parts and wants to take it through the stages without
touching the first one's records. A variant was a few lines in one `variants.json`, it inherited the stage
statuses of the one it was made from, and its stages were marked done by a person (Decision 0042: the done
button, once the stage's Sim readiness rows were met). So a result recorded on Stock by the second robot would
have shown on Current, the first one, as its own.

## Options
- **What a variant inherits:** the stage statuses of the one it was made from (as before), some stages marked as
  each robot's own (0115's first draft), or **the information about the robot, never statuses (chosen, the
  maintainer: "it's not the steps that are inherited, it's the information")**.
- **Information from another physical robot:** inherited as measured, not at all, or **as documented: a good
  first guess, never more until this robot measures it (chosen)**.
- **How a stage gets its status:** a person's done button once its rows are met (0042), or **worked out each time
  from the information it collects and the records its checks leave, with no button (chosen, the maintainer:
  "defined by the robot information available, and not need signing off each stage")**.
- **Where a variant's things live:** in one shared file, or **a folder each, Stock included (chosen)**.
- **A link on Stock:** Stock strictly as sold (0043), or **a link isn't a sensor: Stock may carry the Bluetooth
  module and still be Stock (chosen, the maintainer)**.

## Decision
Every variant is a folder (`Variants/<Folder>/variant.json`, with its own files beside it) and says which
physical robot it is (`"unit"`). It has the information (move library, servo setup, sensors, power, zeros,
calibration...) of the nearest variant up its `from` line that has it: the design's as it is; a robot's own as
it is from the same robot, as documented from another. A stage's status is never stored or inherited: it's worked
out from the items it collects (proposal 0117's list) and its records, robot-tested with the date of the latest
measured on this robot. The status words stay exact (PC-tested, simulated, robot-tested with a date).

## Consequences
- The second RoboNova can go through the stages as Stock without changing a single status of the first.
- Every item of information has one stage that collects it and one place it lives; what's missing is plain.
- The done buttons go; the statuses typed by hand until now become records, once, with their dates.
- Every saved simulation result is out of date once (its fingerprint names the variant's new file).
- To reverse: give `variant.json` a status again and bring back the done button (0042); the folders can stay.
