# 0026. One robot layout: Kind/Name folders, with Third-Party/ and Private/

**Date:** 2026-11-19 · **Status:** Accepted

## Context
Every robot needs one predictable place, so `robots.py` never has to guess where a robot is.
And other people's files (manuals, CDs, downloads, example programs, photos) live beside the
project's own on this PC; the tree should show what isn't published, without a `.gitignore`
line per file.

## Options
- Robot folders at the top (`RoboNova1/`), or with the kind in the name (`Arm-Thor/`): short
  paths, but no one rule.
- **Kind folders at the top, each robot two levels down, `<Kind>/<Name>/`**: one rule, the
  robots near the top.
- The same under a `Robots/` folder: a tidier top, but `D:\Robots\Robots\...` and longer paths.
- For what isn't published: a `.gitignore` line per file, or **two named folders in any robot's
  folder, `Third-Party/` (other people's work) and `Private/` (the maintainer's own,
  unpublished), each mirroring the robot's own folders**.

## Decision
Every robot is `<Kind>/<Name>/` with its `robot.json`; its name is that path
(`Humanoid/RoboNova1`, `Arm/Thor`, `Car/Tamiya-Baja-King`), and `robots.py` finds every
`*/*/robot.json`. The kinds are `Humanoid/`, `Arm/`, `Car/`, `Hexapod/` and `Flying/`
(Decision 0028); `Flying/` also holds the weather-balloon project, which isn't a robot and has
no `robot.json`. In any folder, `Third-Party/` and `Private/` stay out of git except their
README.md, which says what goes in them; a third-party file keeps the path it would have beside
its notes (`Addons/Bluetooth/bluetooth.bas` is `Third-Party/Addons/Bluetooth/bluetooth.bas`).
The project's raw clips are in `Media/Private/`. Everything at the top that isn't the project is
in `_Not-In-Repo/`.

## Consequences
- A saved URL or `ROBOT=` setting uses the robot's path (`Humanoid/RoboNova1`); the profiles' own
  ids (`robonova1`) are separate.
- A third-party file's notes and the file are in different folders, linked by relative paths
  (`../../Third-Party/...`).
- `*.pdf`, `*.zip` and the like are ignored everywhere as a safety net.
