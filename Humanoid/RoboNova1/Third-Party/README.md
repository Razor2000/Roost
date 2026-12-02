# The RoboNova's third-party files (out of git)

Everything in this folder is other people's work that the project uses: Hitec and Multiplex's
CDs, manuals and firmware, add-on makers' guides and example programs, community photos and
models. It stays on the maintainer's PC: almost none of it has a licence to re-share
(`../../../THIRD-PARTY.md` lists each item and where to find a public copy). Only this README
is in git (`../../../.gitignore`).

It **mirrors the robot's own folders**, so a file sits at the same path it would have beside
the notes about it: the Bluetooth module's guide is `Addons/Bluetooth/` here, and its notes are
`../Addons/Bluetooth/README.md`.

| Folder | What |
|---|---|
| `Install/CD1/`, `Install/CD2/` | The robot's two CDs: roboBASIC v2.5, roboScript, roboRemocon, manuals, templates |
| `Install/CD*/.../*.pages/` | The scanned manuals as page images and OCR text (`all.txt` to search), made by `../../../Development/manual_pages.py` |
| `Install/Software/` | The **roboBASIC v2.72** installer (2008) and SimROBOT. Use v2.72 if the controller shows firmware 2.7x. **On first upload it offers to update the controller's firmware: say no** (Decision 0004) |
| `Install/RoboBASIC-Windows-fix/original-fixes/` | Older OCX-registration scripts (the project's own fix is `../Install/RoboBASIC-Windows-fix/`) |
| `Docs/` | Servo and controller specifications, the brochure, roboBASIC v2.72 notes, pinout images, MECH Puppeteer notes |
| `Addons/` | Each add-on's manuals, data sheets, example programs, photos and STL files |
| `3D-Models/Robonova-Evolution-GrabCAD/` | A community CAD model (GrabCAD: personal use only) |
| `Software/roboBasic/` | Movement templates, and Matt Bauer's unchanged `Exercise.bas` demo |
