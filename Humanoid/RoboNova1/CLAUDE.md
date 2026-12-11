# The RoboNova-1: instructions for Claude Code

The project-wide instructions are in `../../CLAUDE.md`; these add the RoboNova's own.

This folder is series 1: getting a Hitec RoboNova-1 (an MR-C3024 humanoid) working in the
shared software (`../../Software/`), on film, from stock to mapping an unknown space and a
hand-over to ROS 2 (`Mission/README.md`). `robot.json` is where the shared engines find its
profile, model, URDF, moves, standing pose and servo settings: change a setting there, not in
an engine.

- **Never reflash the MR-C3024's firmware.**
- **Generated files are never hand-edited.** roboBASIC programs come from templates, move
  lists, `moves.json`, `routines.json` or `make_probe.py`; regenerate with
  `Software/roboBasic/regenerate_all.py`, which writes each variant's folder in `Programs/` (proposal
  0060: what's downloaded is there; what makes it stays in `Software/roboBasic/`). The Control Room makes one for a
  variant too (its Program tab, a stage's Upload step, a saved variant: proposal 0096), by the same functions
  (`regenerate_all.make_program`). The move library comes from `build_library.py`; the
  URDF and meshes from `../../Software/Simulation/urdf/generate_urdf.py` (OpenSCAD). The
  `Addons/Spare-Bracket-Joints/*-exploded.svg` drawings from `make_exploded.py` beside them. `wiring.json`
  from its drawing (`../../Software/body.py --wiring`: the main variant's, `Variants/Current/body.json`; the ✎ Robot
  dialog and the probe save into the drawing).
- **Two robots, one folder** (proposal 0118): each variant names its physical robot (`"unit"`): Current and
  gyros-head are RoboNova-1, Stock is RoboNova-1B. Robot-tested and a stage's records belong to the robot they were
  measured on: never move them to the other's variants.
- **The dart launcher** (hazard G1, `../../Development/Hazard-Log.md`): only `dart_load` and
  `dart_fire` move its trigger (ch 16), never in an automatic program; its checks check
  (`Software/robot_checks.py`, the Control Room's Checks tab: `Software/checks.py Humanoid/RoboNova1`).
- **The manuals are scans** (no text in the PDFs). Search their OCR text first, then open the
  one page image you need: `Third-Party/Install/CD2/manuals/robonova_robobasic/ROBONOVA-Manual-ENG.pages/`,
  and the CD1 user and roboBASIC command manuals' `.pages/` folders beside their English PDFs
  (`all.txt` to search, `pNNN.png` and `pNNN.txt` per PDF page; from `../../Development/manual_pages.py`).
  Check a number against the image: OCR makes mistakes. The two 48-page manuals have two printed
  pages on each PDF page (in `ROBONOVA-Manual-ENG`, printed pages 10 and 11 are `p006`): search
  `all.txt` for "Page N" to find a printed page the docs cite.
- roboBASIC v2.72: `C:\Program Files (x86)\roboBASIC v2.72\` (its keyword list:
  `mrc3000e.cmd`). Check new variable names against it: a reserved word fails to compile.
