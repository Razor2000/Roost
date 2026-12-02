# 0042: The probe's findings as a file, and measured values you Accept

| | |
|---|---|
| **Status** | Accepted |
| **Opened** | 2026-11-19 (split from [0001](0001-one-robot-configuration.md), accepted with it) |
| **Robots** | Any |
| **Where** | On the PC |
| **Area** | A robot's folder; the Control Room's Probe tab; `serve.py` |
| **Issue** | (none yet) |

The last part of [0001](0001-one-robot-configuration.md), split off because the findings file's
format is settled with the probe's first real run (RoboNova proposal
[0008](../../Humanoid/RoboNova1/Proposals/0008-try-the-probe.md)). What was agreed is in 0001
("What was agreed"); this proposal holds only the work.

## The work

- [ ] **The findings file:** `serve.py` saves each probe run as a dated findings file in the
  robot's folder, named in `robot.json`'s `"paths"` (what answered on each channel and port, and
  what moved); photos and video stay in `Media/Probe/`. Its format is settled after the first real
  probe run (0008).
- [ ] **Build the wiring and joint map from the latest findings.**
- [ ] **The Accept step:** the tool that measured a value (the probe first; then the calibration,
  RoboNova proposal 0010, and the watt meter) shows old and new side by side and writes only on
  **Accept**, each value with its `"source"` (measured, the date, the findings or session). Cancel
  writes nothing.
- [ ] `Development/Glossary.md` (**findings**), `Product/Features.md` and `Product/Site-Map.md`
  (the Accept dialog).

## How we'd know it works

- PC-tested: a findings file builds the same wiring as today's hand-typed one; Accept writes the
  values with their source, and Cancel writes nothing.
- Robot-tested: the first real probe run (0008) saves a findings file the wiring is built from.

## Discussion

- 2026-11-19, the maintainer: split from 0001 when 0001 was accepted, to be done after the
  probe's first real run.
