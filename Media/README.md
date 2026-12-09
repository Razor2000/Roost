# Media: the whole project's clips and videos

Each robot's own photos are in its folder (the RoboNova's: [`../Humanoid/RoboNova1/Media/`](../Humanoid/RoboNova1/Media/README.md)).

## The logo

[`roost-logo.svg`](roost-logo.svg): a robot bird on a perch (a roost is where birds settle; this
is where the robots live), in dark, gold and blue. The project's own work, under its licence. Shown
at the top of the root README, and the Control Room's icon (browser tab, home screen; `Start.html`
loads it to see whether `serve.py` is up; the top bar's logo), so moving or renaming it means
changing those too.

**Each kind folder has a logo in the same style** (the dark tile, gold robot, blue details, the
perch), as `logo.svg` beside its README and shown in its title:
[humanoid](../Humanoid/logo.svg), [arm](../Arm/logo.svg), [car](../Car/logo.svg),
[hexapod](../Hexapod/logo.svg), [flying](../Flying/logo.svg). A new kind folder gets one too.

[`roost-social-preview.png`](roost-social-preview.png), 1280×640: the picture GitHub shows when
the repository's link is shared (upload it in the repository's Settings, General, Social
preview). Made from [`roost-social-preview.svg`](roost-social-preview.svg); after changing the
SVG, make the PNG again with Edge or Chrome from this folder (the browser's own path on macOS or
Linux):

```bash
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=1280,640 --screenshot="$PWD/roost-social-preview.png" "file:///$PWD/roost-social-preview.svg"
```

## Videos: one setting for all

Every video that goes into git is made smaller first, the same way (the maintainer, 2026-12-07): **720p,
H.264, no sound**. H.264 plays in every browser (the phone's HEVC doesn't in Chrome), 720p keeps a meter's or
a window's numbers readable, and no sound keeps the room and voices out of anything published. A 1-minute
phone clip of about 150 MB becomes about 10 MB. With [ffmpeg](https://ffmpeg.org/):

```bash
ffmpeg -i original.mp4 -map 0:v:0 -vf "scale=-2:720" -c:v libx264 -preset slow -crf 28 -pix_fmt yuv420p -an -map_metadata -1 -movflags +faststart small.mp4
```

(`-an`: no sound; `-map_metadata -1`: no phone details such as where it was taken; `+faststart`: it starts
playing before it's all downloaded.) The original, with its sound, stays in a `Private/` folder.

## Videos from the maintainer (2026-11-14)

Phone clips, 1080p HEVC with sound, for the mission's real footage ([`../Mission/Filming.md`](../Mission/Filming.md)).
**Kept out of git** (`.gitignore`): only on the maintainer's PC.

| Video | Length | Shows |
|---|---|---|
| `Private/001.mp4` | 10 s | The RoboNova-1 manual, leafed through |
| `Private/002.mp4` | 23 s | The robot in its aluminium case |
| `Private/003.mp4` | 21 s | In the case close up: chest, LCD, grips, servos, and two blue darts for the dart launcher (rigid printed darts: a shaft with a flat round head; seen best at the end of the clip) |
| `Private/004.mp4` | 25 s | The workbench: bench power supply, soldering station, XT30 leads, the watt meter |
| `Private/005.mp4` | 51 s | **The course:** a walk round the real space, explained out loud. Turned into an arena file (`Software/Mapping/arenas/arena_a.json`) |

**Their sound is for understanding only.** The narration in `Private/005.mp4` describes the course;
it's used to build the virtual copy, and **none of these clips' audio goes into the overview
video** (or anything published). Their pictures may be used.

## Videos from the maintainer (2026-11-18): getting started done

In `Private/18-11-2026/`, **kept out of git** like those above. Phone clips, 1080p, 30 fps.

| Video | Length | Shows |
|---|---|---|
| `003.mp4` | 7 s | The robot on the workbench, held by the chest |
| `004.mp4` | 5 min 48 s | The robot on the bench supply: its joints moved by hand through the poses, then the leads changed over, and the robot standing on its own |
| `005.mp4` | 20 s | The bench supply and the watt meter's readings while the robot stands (the numbers: `../Humanoid/RoboNova1/Addons/Battery-LiFePO4/README.md`, "Measured 2026-11-18") |

No narration in them.

## Video/

Out of git (large): `Video/Overview/` holds the overview video's working files (real clips cut
from the ones above with their sound removed, voice-over, music, the falling-model renders:
`Mission/Overview-Video/README.md`, kept on the PC, not published yet), and
`Video/Simulation/` the simulation player's recordings.
