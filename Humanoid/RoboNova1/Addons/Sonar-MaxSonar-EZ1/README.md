# Sonar: Robonova MaxSonar EZ1

Hitec Europe sold a **"Robonova MaxSonar EZ1"** (order #136065). It's the MaxBotix
LV-MaxSonar-EZ1. Its analogue output goes into an AD port, so you read it with `AD(n)`.

- Forum users found it handles close obstacles but sometimes returns erratic values. Average a
  few readings.
- MaxBotix still sells the LV-MaxSonar-EZ1, so it's the easiest add-on to buy new.

**Hitec's sheet for it (#136065, dated 11-09-06)**, a paper copy that came with the robot, photographed
2026-12-01: `../../Third-Party/Addons/Sonar-MaxSonar-EZ1/Hitec-Robonova-MaxSonar-EZ1-136065-paper.jpg`.
- **Any AD port, AD0 to AD7.** Wires: **brown** GND, **red** 5 V, **orange** signal. Read with
  `A = AD(n)` into an `INTEGER`.
- **Mounting:** two screws through the board's holes into the chest plate, a **washer between each
  nut and the sensor**; the sensor faces out through the chest plate's hole, just above the
  ROBONOVA-1 lettering.
- For its technical specification it points to the MaxBotix data sheet (below; a paper copy is
  beside it, `MaxSonar-EZ1-Datasheet-paper.jpg`).

## Sources

- robonova.de shop listing, product 16182 (archived 2012)
- [RoboSavvy: Robonova Sonar Sensor](https://robosavvy.com/forum/viewtopic.php?t=3651)

## Datasheet

`../../Third-Party/Addons/Sonar-MaxSonar-EZ1/MaxSonar-EZ1-Datasheet.pdf` (from the previous owner's files):
- Range 0-254 in (6.45 m), 1 in resolution. Anything closer than 6 in reads as 6 in.
- Outputs: pulse width, **analogue voltage** (the one the RoboNova's AD port reads) and serial.

The previous owner's program reads a "long" distance sensor on **AD3**, probably this one.
