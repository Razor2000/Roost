# Third-party material and credits

This is an educational, non-commercial project. Being educational and free doesn't make
other people's work free to re-share, though: **"publicly available" isn't the same as
"licensed to redistribute"**, and almost none of the RoboNova material online has a licence.
Even the main community archive on GitHub has none. So the repository follows three rules:

| Tier | What | In the repository? |
|---|---|---|
| **1. Own work** | Everything made for this project, and the maintainer's own 2009 programs, photos and videos | **Yes**, under `LICENSE` (code) and `LICENSE-DOCS.md` (docs, models, images) |
| **2. Own work built on shared example code** | Programs that modify Hitec's RoboNova template (supplied for owners to adapt, and widely shared in the community) or include Matt Bauer's freely distributed demo routines | **Yes, with credit** (below). The credited parts remain their authors'. |
| **2b. Other people's work under an open licence** | Code, models or files whose licence allows sharing with credit (MIT, GPL, CC BY-SA, Apache) | **Yes**, with its licence file and credit below, when the project uses it. Large downloads that are on GitHub anyway (the arms' build packs) are **linked**, not copied |
| **3. Other people's work with no licence to share** | Manuals, datasheets, installers, firmware, unchanged example programs, CAD models, photos | **No.** Kept on the maintainer's PC in each robot's **`Third-Party/`** folder (which `.gitignore` keeps out), with **links to public copies** below. Linking is always fine. |

## Tier 2: credited code in the repository

| File | Built on | Credit |
|---|---|---|
| `Humanoid/RoboNova1/Programs/current/Owner-Safe-Start.bas` | The maintainer's 2009 program, itself built on Hitec's template | Motion routines: **Hitec RCD**, RoboNova-1 template program (CD1, 2005). Exercise routines (push-ups, crunches, leg lifts…): **Matt Bauer**, "Motion Routines - DEMO 1", Bauer Independents for Hitec/Multiplex Europe. Credited in the file's header. |
| `Humanoid/RoboNova1/Software/roboBasic/Previous-Owner/` (the maintainer's 2009 programs) | Hitec's template; `Full - with remote.bas` also includes Matt Bauer's routines | As above |
| `Humanoid/RoboNova1/Software/roboBasic/Overall-Template-v272-fixed.bas` | **Hitec RCD**'s Overall Template (CD1, 2005), with one `ENDIF` added for roboBASIC v2.72 | Credited in the file's header |
| `Arm/Thor/Firmware/grbl-thor/` | **AngelLM**'s Thor fork of GRBL 0.9j (Sungeun K. Jeon, Simen Svale Skogsrud and contributors), with the maintainer's local edits | GPL-3.0: its `COPYING` file; upstream [AngelLM/grbl](https://github.com/AngelLM/grbl) |

| `Humanoid/RoboNova1/Simulation/moves/library/moves.json`, `MoveLibrary.bas` and the generated programs (`Mapping-Robot.bas`, `Calibration.bas`, `Routines.bas`, `Owner-Safe-Start.bas`), `Humanoid/RoboNova1/Simulation/moves/library/source/` | Since 2026-11-19 (Decision 0027) the library's moves are **the project's own**, designed on the robot model (`design_moves.py`), plus the maintainer's own 2009 moves; none is copied from Hitec's template or Matt Bauer's demo. `Owner-Safe-Start.bas` and `library/source/` keep the 2009 program's original routines | `Owner-Safe-Start.bas`: as above (credited in its header). Each move records its origin |

If a copyright holder objects to any of these, they'll be replaced by a list of the changes
to apply to your own copy.

## Media, tools and packages used (not in the repository)

**In the overview video** (`Mission/Overview-Video/`); the files live in `Media/Video/`, out
of git, and the video's credits name them:

| What | By | Licence | Credit used |
|---|---|---|---|
| Music: "Local Forecast – Elevator" | Kevin MacLeod ([incompetech.com](https://incompetech.com/wordpress/2013/02/local-forecast/)) | [Creative Commons Attribution 4.0](http://creativecommons.org/licenses/by/4.0/) | "Local Forecast – Elevator" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0 |
| Voice model `en_GB-northern_english_male-medium` | Piper voices ([model card](https://huggingface.co/rhasspy/piper-voices/raw/main/en/en_GB/northern_english_male/medium/MODEL_CARD); recordings from [OpenSLR 83](http://www.openslr.org/83/)) | CC BY-SA 4.0 | Named in the credits |
| Not used: voice `en_GB-alan` | Mycroft AI | All Rights Reserved | — |

**Software installed into the project's environment** (`pyproject.toml`, `uv.lock`), not copied into
the repository:

| Package | Licence | Used by |
|---|---|---|
| pyserial 3.5 | BSD | `Software/Mapping/run_robot.py` (optional) |
| piper-tts 1.8.0 ([piper1-gpl](http://github.com/OHF-voice/piper1-gpl)) | GPL-3.0-or-later | `Mission/Overview-Video/make_voice.py` only. The licence covers the program, not the speech it makes; the project doesn't redistribute Piper |
| onnxruntime, numpy, protobuf, flatbuffers, packaging, pathvalidate (Piper's dependencies) | MIT / BSD / Apache-2.0 | Piper |
| MuJoCo 4.0.1 (and its viewer, mujoco-studio; glfw, PyOpenGL, websockets) | Apache-2.0 / zlib / BSD | `Software/Simulation/physics/`: the physics simulation (`pyproject.toml`'s `sim` group) |
| Pyodide 314.0.8 (Python 3.14 in the browser; CPython under its own PSF licence) | MPL-2.0 | `Software/Control-Room/`: loaded at that pinned version from jsDelivr (`js/util.js` `PYODIDE_URL`) and cached by the service worker; not in the repository (Decision 0022) |
| faster-whisper 1.2.1, CTranslate2 4.9.0 | MIT | `Mission/Overview-Video/transcribe.py`: speech to text on this PC, to understand filmed clips |
| OpenAI Whisper model `base.en` (CTranslate2 conversion, from Hugging Face `Systran/faster-whisper-base.en`) | MIT | The same; downloaded to `D:/Robots/_Not-In-Repo/Tools/whisper-models`, not in the repository |
| PyAV, tokenizers, huggingface_hub, hf-xet, filelock, fsspec, PyYAML, tqdm, typing_extensions, idna (its dependencies) | BSD / Apache-2.0 / MIT | faster-whisper |
| PyMuPDF 2.1 (MuPDF 1.28.6) | AGPL-3.0 (Artifex; commercial licences too) | `Development/manual_pages.py` only (`pyproject.toml`'s `manuals` group): renders scanned manuals' pages on this PC; not shipped, and nothing it makes is published |

**Tools:** uv (Apache-2.0 / MIT; environments), ruff (MIT; lint), mypy (MIT; types), TypeScript
(Apache-2.0; checks the JavaScript), Node.js (MIT; runs TypeScript): development only, none
shipped. Python (PSF licence); OpenSCAD 2021.01 (GPL-2.0; renders and models); roboBASIC
v2.72 (Hitec, with the robot); Chrome/Edge (the web pages); Windows' built-in speech
(the fallback voice in `make_voice.ps1`); FFmpeg 9.0.1 (GPL-3.0, the gyan.dev "essentials"
Windows build, installed with winget on 2026-11-14; for looking at and cutting the filmed
clips; not redistributed); Tesseract OCR 5.4.0 (Apache-2.0, the UB Mannheim Windows build,
installed with winget on 2026-11-25; reads the scanned manuals' text for `manual_pages.py`).

## Tier 3: not in the repository, and where to find public copies

**Hitec / Multiplex manuals, software and firmware**

| Local path | What | Public copies (checked 2026-11-10) |
|---|---|---|
| `Humanoid/RoboNova1/Third-Party/Install/CD1/`, `Humanoid/RoboNova1/Third-Party/Install/CD2/` | The RoboNova-1 CDs: roboBASIC, roboScript, roboRemocon, manuals, templates | The CDs that come with the robot. CD1's English half (user manual V1.00, roboBASIC v2.10 command manual, roboBASIC v2.5, all the roboBASIC and roboScript templates): [cassinis.it's Robonova folder](https://www.cassinis.it/Siti%20ex%20Uni/ARL/docs/documentation/index.php?dir=Robonova%2F) (checked 2026-12-01; not the Japanese or Korean manuals, nor CD2's other-language manuals, quick-starts and posters). English manual: [adrirobot.it (V1.50)](https://win.adrirobot.it/robozak/manuali/ROBONOVA-%20ManualE-Eng-V1_50.pdf). David Buckley's [RoboNova pages](https://davidbuckley.net/DB/RoboNova/RoboNova.htm), including a rewritten [roboBASIC command manual](https://davidbuckley.net/DB/RoboNova/RoboBasic-v2.10.htm) |
| `Humanoid/RoboZak/Third-Party/RoboZak_F-001.pdf` | The RoboZak partwork's first issue (Italian, 2007): what the robot is, its servos and pincers | The partwork's printed issues; [adrirobot.it's RoboZak pages](https://win.adrirobot.it/robozak/) |
| `Humanoid/RoboZak/Third-Party/RoboZak/` | The RoboZak's 15 CDs (Japanese partwork, De Agostini Japan): roboBASIC v2.5 and v2.72, the RZ-1 software, 5 Program CDs (roboBASIC programs), 7 Motion CDs (61 roboScript motions); indexed in its `Third-Party/README.md`; their moves to be imported on the PC only, never published (proposal 0103, Decision 0049) | The CDs that come with the partwork; not found online yet |
| `Humanoid/RoboNova1/Third-Party/Install/Software/` | roboBASIC v2.72 installer, SimROBOT | Hitec's old robonova.com downloads (now offline: try the [Wayback Machine](https://web.archive.org/web/2008/http://www.robonova.com/)). **No public copy of v2.72 found** (checked 2026-12-01): RoboSavvy's [2011 thread](https://forum.robosavvy.com/viewtopic.php@f=4&t=7629.html) found none either, only v2.8 on a Korean site. A second copy is on the RoboZak's CD (`Humanoid/RoboZak/Third-Party/RoboZak/Blue5/rb27/`) |
| `Humanoid/RoboNova1/Third-Party/Install/RoboBASIC-Windows-fix/original-fixes/` | Older OCX-registration scripts | RoboSavvy forum, robonova.de archive |
| `Humanoid/RoboNova1/Third-Party/Docs/*.pdf`, `Humanoid/RoboNova1/Third-Party/Docs/Images/` | HSR-8498HB and MR-C3024 specs, brochure, pinouts, key chart | [robonova.de support (archived)](https://web.archive.org/web/2009/http://www.robonova.de/store/support/index.php); [MR-C3024 internals (adrirobot.it)](https://win.adrirobot.it/robozak/scheda_controllo/C3024%20Internals.pdf) |
| `Humanoid/RoboNova1/Third-Party/Addons/**/*.pdf` | Accessory manuals (grip, tilt sensor, IR sensor, accelerometer, Bluetooth module and gamepad, 2.4 GHz controller, RC notes) | robonova.de archive; Bluetooth gamepad manual: [krause-robotik.de](http://www.krause-robotik.de/service/download/doku/bt_controller.pdf). Each add-on README lists its sources. |
| `Humanoid/RoboNova1/Third-Party/Addons/**/*-paper.jpg` | The maintainer's photos (2026-12-01) of the paper manuals that came with the robot: grip, tilt sensor, MaxSonar EZ1 (Hitec's sheet and MaxBotix's data sheet), Bluetooth module and gamepad. The pages are Hitec's, Multiplex's and MaxBotix's work | The PDFs beside them (above); the robonova.de archive |
| `Humanoid/RoboNova1/Third-Party/Addons/Battery-LiFePO4/Futaba-RX-Capacitor-leaflet-paper.jpg` | The maintainer's photo (2026-12-01) of the leaflet with the Futaba RX capacitor. The leaflet is Futaba's | Comes with the part |
| `Humanoid/RoboNova1/Third-Party/Addons/LCD-Display/firmware/`, `I2CC-examples.zip`, `i-Bot-firmware-instructions.txt` | i-Bot's custom LCD firmware, RoboFlash, stock firmware image | RoboSavvy: [i-Bot v2.72 notes](https://robosavvy.co.uk/Builders/i-Bot/v272.pdf) and the RoboSavvy forum |

**Other makers' datasheets and software**

| Local path | What | Owner | Public copy |
|---|---|---|---|
| `Humanoid/RoboNova1/Third-Party/Addons/Gyro/GWS-PG-03-Gyro-Sheet.pdf` | Gyro data sheet | GWS | GWS / hobby shop listings |
| `Humanoid/RoboNova1/Third-Party/Addons/Sonar-MaxSonar-EZ1/*.pdf` | MaxSonar EZ1 data sheet | MaxBotix | [maxbotix.com](https://www.maxbotix.com/) |
| `Humanoid/RoboNova1/Third-Party/Addons/Bluetooth/Promi-ESD*` | Bluetooth module manual and PromiWIN tool | Initium | Robot CD2 |
| `Humanoid/RoboNova1/Third-Party/Addons/Voice-Recognition-VRbot/*.pdf` | VRbot quick-start | Veear / RoboSavvy | [RoboSavvy](https://robosavvy.co.uk/RoboSavvyPages/VRbot/VRbot_QuickStart1.1_for_ROBONOVA.pdf) |
| `Humanoid/RoboNova1/Third-Party/Addons/Bluetooth/BTRobonova101-Palm-app.zip` | Palm OS controller app | Joerg Pohl (roboter-teile.de) | (2008, from the maintainer's own files) |
| `Humanoid/RoboNova1/Third-Party/Docs/HSR-8498HB-Servo-iBot.pdf` | "Hitec HSR-8498HB Digital Servo Operation and Interface" | Richard Ibbotson (i-Bot) | [RoboSavvy](https://robosavvy.co.uk/Builders/i-Bot/HSR8498HB%20Servo.pdf) |
| `Humanoid/RoboNova1/Third-Party/Docs/mech-puppeteer/` | MECH Puppeteer notes | Bauer Independents | Archived bauerindependents.com |

**Programs, models and photos by others**

| Local path | What | Owner | Public copy |
|---|---|---|---|
| `Humanoid/RoboNova1/Third-Party/Software/roboBasic/Movement-Templates/` | 57 movement templates | Hitec and community authors | [sherckuith/sc-robonova-archive](https://github.com/sherckuith/sc-robonova-archive) `15_movement_templates` (no licence) |
| `Humanoid/RoboNova1/Third-Party/Software/roboBasic/Previous-Owner/Exercise.bas` | "Motion Routines - DEMO 1" | Matt Bauer, Bauer Independents | RoboNova community archives |
| `Humanoid/RoboNova1/Third-Party/Addons/*/` example `.bas` files (Bluetooth, compass, IR distance, RC, VRbot, 2.4 GHz controller), `Humanoid/RoboNova1/Third-Party/Addons/Speech-Module/SP03/` | Add-on example programs | Hitec, Multiplex, Devantech, RoboSavvy, community | sc-robonova-archive, and each add-on README |
| `Humanoid/RoboNova1/Third-Party/3D-Models/Robonova-Evolution-GrabCAD/` | "Robonova Evolution" CAD model | Its GrabCAD author | GrabCAD. GrabCAD's terms allow **personal use only**; reposting needs the author's permission. |
| `Humanoid/RoboNova1/Third-Party/Addons/SwivelHips/*.STL` | SwivelHips kit | Walt Perko ("SolidWorksMagi") | [CGTrader](https://www.cgtrader.com/free-3d-print-models/hobby-diy/robotics/swivelhips-kit-for-the-hitecrcd-robonova-1-bipedal-robot) (free, under its own licence) |
| `Humanoid/RoboNova1/Third-Party/Addons/Gyro/*.jpg`, `theoddrobot-*.pdf` | Gyro how-to | VJ DeLeon (theoddrobot.com) | [Wayback Machine](https://web.archive.org/web/2009/http://www.theoddrobot.com/2006/06/project-how-to-add-gyros-to-your.html) |
| `Humanoid/RoboNova1/Third-Party/Addons/Tilt-Sensor/DavidBuckley-*.jpg` | DIY tilt-sensor photos | David Buckley | [davidbuckley.net](https://davidbuckley.net/DB/RoboNova/RoboNova.htm) |
| `Humanoid/RoboNova1/Third-Party/Addons/Bluetooth/images/` | Photos and diagram from Hitec's Bluetooth module guide | Hitec / Multiplex | `Hitec-Robonova-Bluetooth-Module.pdf` on robot CD2 |

**The arms' build files**

| Local path | What | Owner | Public copy |
|---|---|---|---|
| `Arm/Moveo/Third-Party/BCN3D-Moveo-master/` | The Moveo build pack (manual, BOM, STL, SolidWorks, Marlin) and community projects | BCN3D (MIT); moveo_ros (MIT, Jesse Weisberg); Movens (MIT, rookidroid) | [BCN3D/BCN3D-Moveo](https://github.com/BCN3D/BCN3D-Moveo) |
| `Arm/Moveo/Third-Party/Bertram-Robot-Arm/` | Another printed arm's download, kept for comparison | Its author | (the maintainer's download) |
| `Arm/Thor/Third-Party/Thor-developer/` | The Thor design, STL releases and extras, the latest upstream downloads | AngelLM and contributors: CC BY-SA 4.0 (design, Asgard, Thor-ROS), GPL-3.0 (GRBL), MIT (StepDriver), Apache-2.0 (Fly Super8 Pro config) | [AngelLM/Thor](https://github.com/AngelLM/Thor) and its sibling repos (licensed, but 2 GB: linked, not copied) |

## Notes

- **Trademarks:** RoboNova, roboBASIC, Hitec and Multiplex are trademarks of their owners.
  This project isn't affiliated with or endorsed by them; the names only identify the robot
  and parts it's about.
- **Renders of others' parts:** `Humanoid/RoboNova1/Addons/SwivelHips/renders/` are this project's own images
  of the free kit, kept as illustrations with credit to the designer.
- **A few links inside the READMEs point to tier-3 files**, so they won't open on GitHub
  (most visibly the Bluetooth module photos). Use the public copies above instead.
