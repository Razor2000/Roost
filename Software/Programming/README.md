# Programming: a robot's own programs, in its native language

**Status: PC-tested (2026-11-16).** Not yet used alongside a compile or download on the robot.

The engine behind the Control Room's **Program** tab (`../Control-Room/`, through `serve.py`). For each
robot it lists the programs written in the robot's own language, each with **what it's for** (its
opening comment, up to the first `'====` divider; its first sentence in the list), and lets you:

- change a generated program's **settings** (the `CONST` lines in its template), then regenerate
- **regenerate** every program (only the files whose text changes are rewritten)
- **check** a program for what its compiler is likely to refuse
- **open** it in the native tool
- **record** what was compiled and what's on the robot now. A fingerprint of the program's
  text is saved with each record, so the tab can show when a program has changed since.

Compiling and downloading stay in the native tool. For the RoboNova that's roboBASIC v2.72:
its download protocol isn't published, and the controller's firmware is never to be reflashed.

| File | What it is |
|---|---|
| [`programs.py`](programs.py) | The engine; also on the command line: `programs.py` (every program and its state), `programs.py --check Mapping-Robot` |
| [`test_programs.py`](test_programs.py) | Its tests: the checks, the settings editor and the record. Writes go to a temporary copy |
| [`maker_files.py`](maker_files.py) | Makes `../Control-Room/maker-files.json`: the files the program maker reads, which the hosted copy loads into the page's Python to make programs there (proposal 0096, Decision 0052); `--check`, and `--sandbox` (every program made from only those files) for `check_all.py` |
| [`robobasic/`](robobasic/README.md) | roboBASIC programs made for a variant (proposal 0080, group E): the maker and the shared say_, hear_ and read_ routines, from the variant's ports, add-ons and the robot's `commands.json` |
| [`firmware.py`](firmware.py) | Checks each robot's **firmware record** (`firmware.json`, robot.json's `paths.firmware`): its controllers, what's on the robot as recorded, the builds, which add-ons need which. On the command line it prints each robot's summary. Information only: nothing flashes |
| [`test_firmware.py`](test_firmware.py) | Its tests: every robot's record is sound, the RoboNova's matches what's decided (never reflash, the compass needs no change, every ESP32 sketch listed), and the checker catches mistakes |

## What a robot needs

A `"programming"` section in its `robot.json` (the RoboNova's: `../../Humanoid/RoboNova1/robot.json`):

| Key | Means |
|---|---|
| `language` | Which driver: `robobasic` (the Hitec MR-C3024 family) is the only one so far |
| `programs` | Its `Programs` folder: one folder in it for each variant (`Programs/<variant>/`, proposal 0060), each `<Name>.bas` a program as downloaded |
| `sources` | Where what makes them is: a `<Name>.template.bas` is a generated one's source |
| `for_variants` | Which programs each variant gets: `{"every": [names], "talks_back": [names]}` (the second only for a variant that talks back); read by its regenerate script |
| `not_programs` | `.bas` files that aren't programs to download (the RoboNova's `MoveLibrary`) |
| `regenerate` | A script with `regenerate(out_dir)` that returns `[(generated file, where it lives)]` |
| `record` | The record of what was compiled and what's on the robot (written by the tab) |
| `tool` | The native tool, for *Open in roboBASIC*. The tab works without it |
| `how` | One line on compiling and downloading, shown in the tab |

## The checks before compiling (roboBASIC)

- **Error:** a variable, constant or label named with one of roboBASIC's keywords. The list is
  roboBASIC v2.72's own (`mrc3000e.cmd` in its install folder). `Tilt` and `Pos` both failed
  this way.
- **Notes,** to look at first if a compile fails: the longest label (19 characters have
  compiled), and where `MOD` and `MUSIC` are used; and a `' Speaks:` line naming a dialect that
  isn't in `Software/Links/dialects/`.

## The dialect each program speaks

A program that talks on its link says what its bytes mean in a comment line at its top,
`' Speaks: letters` (one of `Software/Links/dialects/`; proposal 0080, step A2e): `Mapping-Robot.bas`
speaks letters, `Get-It-Working.bas` the probe's. One with no such line speaks none (it may still beep,
show the LCD or send status lines). A firmware build says the same in `firmware.json`'s
`"speaks"` (the arms' G-code). The Program tab tags each, and Control's Identify
says which one answered.

## Next

- **Downloading from the browser** (Web Serial, perhaps over the robot's Bluetooth). It needs
  roboBASIC's download recorded with a serial port monitor first, at the robot. That's a
  trade-off for a decision record and a Hazard Log entry: the robot moves as soon as a
  program starts.
- **The arms:** a driver for Marlin or GRBL firmware and G-code, beside `robobasic`.
