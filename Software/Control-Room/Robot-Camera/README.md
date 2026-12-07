# Robot Camera: film the robot, with a tracking overlay

**Status (2026-11-14):** works with its built-in demo robot. It's tested in Chrome: tracking,
the overlay, MP4 recording, and saving the track and fixes. Not yet used with a real camera on
the real robot.

One page, `camera.html`, for filming the mission (`../../../Mission/Filming.md`). No install, no
internet, no libraries.

| It does | How |
|---|---|
| **Records video** (MP4 in current Chrome, otherwise WebM) | The camera, with the overlay burned in, or the camera alone. With sound from the microphone unless it's switched off (the robot announces its steps by beeps), taken as it is, without the browser's noise clean-up; REC says *+ sound* or *NO SOUND* while it records |
| **Finds the robot** | Two coloured stickers on its head: a **front** colour and a **back** colour. Their middle is the robot's position; the line from back to front is its heading |
| **Positions in cm** | Tap the arena's 4 corners and enter its size. The page works out the floor's perspective and shows a 25 cm grid |
| **Overlay** | Robot name, stage, take, a caption, the clock or recording time, the path walked, a ring and heading arrow on the robot, its position |
| **Saves** | With each recording: `<robot>_stage<n>_take<n>_<date>-<time>.mp4`, `..._track.csv` (time, pixels, x/y cm, heading), and `..._fixes.log` (one `L` line per second, the format the mapper reads) |
| **Replays** | Open a saved video file to track and overlay it afterwards |
| **Demo robot** | A pretend arena and robot, to try everything without a camera |

**Demo accuracy** (over 5,000 frames): position within 0.9 cm, heading within 0.7° median
(2.2° for 95% of frames). Real accuracy will be lower; see "Getting good positions".

## Using it

1. **Open `camera.html` in Chrome** (or Edge).
   - **On a PC:** open the file directly. A webcam, or the phone as a webcam (Windows Phone
     Link, or a webcam app), works as the camera.
   - **On an Android phone:** the camera only works on a secure (https) page. Options:
     - once the repository is public, GitHub Pages serves it over https
     - or copy the page onto the phone and open it in Chrome; whether the camera is allowed
       from a local file varies by phone
     - it becomes a section of the Control Room (`../README.md`).
2. **Try the demo:** choose *Demo robot*, then *Start*, then *Record* and *Stop*. Three
   files arrive in Downloads.
3. **The real robot:**
   - **Stickers:** two round stickers about 2 cm across on top of the head, front and back,
     in two strong colours that aren't anywhere else in the picture (green and magenta work
     well).
   - **Camera:** as high as possible, looking down at the arena, and in the same spot every
     time (mark the tripod's feet).
   - **Colours:** *Pick FRONT colour*, tap the front sticker; the same for the back.
     *Show matches* highlights what it's finding; adjust *Tolerance* until only the stickers
     light up.
   - **Floor:** tape the arena's 4 corners. *Mark 4 corners*: tap corner 1 (the start corner:
     the origin), 2 along the width, 3 opposite, 4 along the depth. Enter the width and depth
     in cm.
   - **Labels:** robot, stage, take and caption go on the video and into the file names. The
     take number goes up by itself after each recording.

Settings (colours, corners, size, labels) are remembered by the browser.

## Sessions: filming a stage and breaking it down

**Status (2026-11-19):** PC-tested with pretend recordings (`test_breakdown.js`, run by
`check_all.py`) and the demo robot in Chrome. Not yet used on a real recording of the robot.

The **Session** panel lists each robot's filmed stages (its pre-map checks:
`../../../Humanoid/RoboNova1/Mission/Checks.md`), from the robot's `sessions-built.json`. It needs the page
served (`../serve.py`), not opened as a file.
- **Pick the session** you're about to film (one filmed run of one stage's program): the page
  shows its steps and how to film it, and sets the stage and caption.
- **Opened from a step** (*Film this step* on a robot's project page, `?robot=&name=&variant=&stage=&step=`):
  the top says which robot, variant and stage it's filming, the labels on the video say so too, and
  the stage's session is picked; a stage with none (Switch on) is free filming, never the last session.
- **Mark the robot's area** (two taps): movement is measured only there.
- **Record and stop:** `breakdown.js` matches the movement it saw, ten samples a second,
  against the session's expected timeline. It gives each step its start time and a result:
  - ok
  - moved unexpectedly (a fall?)
  - didn't move
  - not seen
  - still (a held pose)

  It saves `_steps.csv` and `_chapters.txt` with the video; *Break down* runs it again by hand.
- **A video file** is broken down when it finishes playing; click a step to play from there.
- **The demo robot** acts the chosen session out (with *Demo: fall in step n* to stage a fall),
  to try it all without the robot.

**It needs a camera that stays still.** On pretend recordings with longer pauses, 1-6 of 279
steps across the four sessions came out wrong per run, and a fall was always flagged at its
step.

**It doesn't need to know the robot's speed.** It tries a few (the model's, and 1.15 and 1.3
times slower) and keeps the one that fits the video best; on pretend recordings that finds
every step from 1x to 1.6x the model's, within 2 s. A movement just after a key press (a hand pressing the remote) isn't taken for a
part's first move when it comes sooner than the part's beeps allow.
A held pose at the very end (nothing moving, like the advanced calibration's last step) is
placed the usual pause after the part before it (`keyPause`, 4 s, a guess), as the video can't
show when its key was pressed.

## Getting good positions

- **Height:** the stickers are on the head, about 30 cm above the floor, but the corners are
  on the floor. A camera that isn't straight overhead sees the head offset from the feet, by
  up to the head height times the camera's tilt. Straight down is best; a high, steep angle
  is next best. The offset stays the same along a run, so step lengths and turn angles are
  still good even when absolute positions are a few cm out.
- **Lighting:** even and steady. Sunlight moving across the floor changes the colours.
- **Speed:** tracking looks near where the robot was last, so it keeps up with a walking
  robot easily; after losing it, it searches the whole picture.

## How it fits

- **Calibration** (`../../../Humanoid/RoboNova1/Mission/Calibration.md`): the track gives real step lengths and
  turn angles from the video, instead of measuring by hand.
- **Mapping** (`../../Mapping/`): `_fixes.log` lines are position and heading fixes, the same
  as the simulator's overhead-camera stage (15o). The floor frame has its origin at corner 1:
  put corner 1 at a known point of the arena so it lines up with the map.
- **Learning the robot** (`../Robot-Probe/`): the probe page has its own camera and
  snapshots, for close-ups of single joints.
- **Any robot:** nothing here is RoboNova-specific: change the robot name and put the
  stickers on whatever you're filming (an arm's wrist, a spider's back).

## Recognising the robot itself, later

The stickers are the dependable way for now. Recognising the robot from its shape (no
stickers), or its joints, needs a trained model. The videos recorded here, with their tracks,
are exactly the labelled examples such a model would be trained on. A browser model (for
example TensorFlow.js) could then run in this same page.
