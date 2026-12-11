# 0118: Two RoboNovas in one folder

| | |
|---|---|
| **Status** | Accepted (the maintainer, 2026-12-11, with 0115); built 2026-12-11, PC-tested. Left: the second RoboNova through stage 1 as Stock, the maintainer's |
| **Opened** | 2026-12-11 |
| **Robots** | The RoboNova: Current and gyros-head (RoboNova-1, the first), Stock (RoboNova-1B, the second) |
| **Area** | Its variants' folders (`Variants/`), its drawing and compile record (now in `Variants/Current/`) |
| **Issue** | (none yet) |

## The problem

There are two RoboNovas now: the maintainer's original, fitted as Current, and a second built from spare parts,
which goes through the stages as Stock. Stock's notes held the first robot's history (Calibration.bas ran on it on
2026-11-12, marked PC-tested), so the second robot would have started with a status it never earned.

## The idea

The RoboNova's part of proposal [0115](../../../Development/Proposals/0115-a-folder-for-every-variant.md) (its open
question 5, answered yes):

- **Units:** Current is `"unit": "RoboNova-1"` (gyros-head inherits it); Stock is `"unit": "RoboNova-1B"`. Current is
  made from Stock, so it keeps Stock's design only (how a stage is done, its program, PC-tested or simulated), never
  robot-tested or a record: Stock had none, so Current's and gyros-head's statuses are as they were.
- **Stock's history onto Current:** the only one was Calibrate's PC-tested, from Calibration.bas run on the first
  robot. Current has its own Calibrate note now (how, its program, and that history in its words), not started,
  since its add-ons make it do the stage again, as before. Stock keeps how Calibrate is done and its program, not
  started. Stock's other statuses are the design's and stay: Power, Zero and the route PC-tested (programs),
  the moves and Map simulated.
- **Its own files in Current's folder:** the drawing (`Variants/Current/body.json`, was `body-current.json`) and the
  compile record (`Variants/Current/compiled.json`, was `Software/roboBasic/compiled.json`, keyed by variant).
- **The zeros stay in robot.json** (`"programming": "zero_test"`): they're Current's, read off the first robot's
  controller, but only the zero write test (proposal 0110) uses them, made into `Get-It-Working.bas` for every
  variant that talks back; they move to `Variants/Current/zeros.json` with the full write of a robot's zeros.

## The work

- [x] **The units, the Calibrate note moved, the drawing and the record in Current's folder.** Done 2026-12-11.
- [ ] **The second RoboNova through stage 1 as Stock.** *The maintainer's.*

## Discussion

- 2026-12-07, the maintainer: the second RoboNova is Stock now, and becomes RoboNova-1B when it gets its first
  sensor (proposal 0115's discussion).
- 2026-12-11, the maintainer: proposal 0115 accepted with its open questions answered as recommended; question 5
  (Stock's notes that are the first RoboNova's history move onto Current) yes.
