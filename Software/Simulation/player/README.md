# Simulation videos

**Made 2026-11-14.** Two kinds of video from the simulation, for the start of the series
(`../../../Mission/Filming.md`): what the robot *should* do, before the real robot shows what
it does.

| Video | File | Shows |
|---|---|---|
| **1. Is it stable?** | `Media/Video/Simulation/sim_balance.mp4` (33 s) | Seven library moves through the balance check, back to the standard pose between each: front and side views of the model, the feet from above with the area it stands on, the centre of mass (green inside, red outside), and the margin over the whole sequence |
| **1b. Walk styles** | `Media/Video/Simulation/sim_walks.mp4` (53 s) | The eight walk styles and their moods, through the balance check |
| **1c. Dances** | `Media/Video/Simulation/sim_dances.mp4` (101 s) | The five dances |
| **1d. Course: easy** | `Media/Video/Simulation/sim_routine_easy.mp4` (60 s) | The easy course routine, as `Routines.bas` runs it |
| **1e. Course: medium** | `Media/Video/Simulation/sim_routine_medium.mp4` (86 s) | The medium routine. Floor moves (rolls, handstand, push-ups) are **drawn upright**: the model can only stand on its feet, and the balance check doesn't apply to them |
| **2a. The course, sonar** | `Media/Video/Simulation/sim_course_4.mp4` (52 s) | The virtual robot exploring arena E with one front sonar and slipping turns: where it really goes (green), where it thinks it is (red), its sensor readings, and the map it builds |
| **2b. The course, head** | `Media/Video/Simulation/sim_course_6.mp4` (41 s) | The same with IR on a pan servo and a compass: a far better map, back at the door within 5 cm |
| **3a. Tour, head, real speed** | `Media/Video/Simulation/sim_tour_6_x1_first20.mp4` (94 s) | The course from above with the robot's real footprint stepping and turning (feet lifting, centre of mass), its body doing each move beside it, and its map building: the first 20 moves at real speed |
| **3b. Tour, head, whole run** | `Media/Video/Simulation/sim_tour_6_x4.mp4` (140 s) | The same for the whole run (118 moves), 4x speed |
| **3c. Tour, sonar** | `Media/Video/Simulation/sim_tour_4_x4_first80.mp4` (47 s) | The sonar variant (one front sonar, slipping turns): the first 80 moves, 4x speed |

**Controls:** *Play*, *Record to file*, *Record all*, and **■ Stop**, which stops any of
them (a recording that's stopped is thrown away, and *Record all* stops after it).
**In the Control Room:** opened from a link, the player is a *viewer* (no list, no *Record all*): the
hidden **Simulation** tab. The full list with *Record all* is under **Film > Simulation videos**.
A **speed** menu (1-8×) is for watching; recordings are always at 1×.

| Opened with | Plays |
|---|---|
| `?run=<arena>/<robot>/<stage>/<mode>/<seed>/<max moves>` | One run of an experiment, simulated by `serve.py` (`../../Mapping/replay.py`): what really happens and what the robot thinks (its map), the finish and route when the mode uses them, and its numbers at the end |
| `?runs=<arena>/<robot>/<stage>/<mode>/<seeds, e.g. 1-30>/<max moves>` | Every one of those runs at once on one plan: a colour and trail each, a cross per bump, a ring where it ended (green: did what the mode asks), a scoreboard, and the totals at the end |
| `?view=1&which=<dataset>` | One of the datasets below, as a viewer |

With `?run=` or `?runs=`, a **One run / All runs** menu and a seed menu switch between watching
one seed and all of the row's runs, without going back to the Experiments tab. The seeds come
from `&seeds=<1-30 or 1,4,7>` (the Experiments tab adds it; a `?runs=` link carries its own). Each
seed is labelled with its result in the run's saved table: its arena's table
(`../../Mapping/results/arenas/<arena>.json`, proposal 0079); *All runs* says whether today's
simulator still matches that table. The page's address follows the switch, so a reload keeps it.

`sim-player.html?which=<dataset>` opens one dataset; `?move=<library move>` plays a single
library move through the balance check (from the standard pose and back; add `&autoplay=1` to
start it). The Control Room's Move library now opens the robot model instead (physics and the balance
check together, `../urdf/`). That needs
`data/library.json`: `export_sim.py library` (every library move, about 12 MB).

The videos are MP4 recorded by Chrome (fragmented MP4). They play in browsers, VLC and the
Windows player. A few video editors want them re-saved first. They're kept out of git
(`Media/Video/`).

**What video 1 found:** most moves keep the centre of mass inside the feet all the way
through. Two dip outside:
- **`left_shift`**, down to 18 mm outside, as the library's balance check already said
  ("check")
- the return from **`left_turn`** to the standard pose, briefly 4 mm outside. Momentum is
  ignored, so a quick move may carry through; test both with the robot held.

`yaw_left` (SwivelHips) is checked for its leaning and lifting only: the model has no hip-yaw
joint.

## The overview video

The overview has real footage in it, so it isn't one of the simulations and isn't in the web
app's simulation viewer. Open the player with **`?overview=1`** (http://127.0.0.1:8770/Software/Simulation/player/sim-player.html?overview=1) and
**"0. Overview"** is added to the list: it plays `Mission/Overview-Video/storyboard.json` and
records it **with sound** to `Media/Video/Simulation/sim_overview.mp4`. Everything about it (scenes, shots to film,
voice-over, the falling-model renders) is in `../../../Mission/Overview-Video/README.md`.

## Making them again

1. **Export the data** (after changing moves, the model or the mapper):
   ```bash
   .venv/Scripts/python.exe Software/Simulation/player/export_sim.py
   ```
   Writes `data/balance.json`, `walks.json`, `dances.json`, `routine_easy.json`,
   `routine_medium.json`, and a `course_<variant>.json`, `tour_<variant>.json` for the robot's main variant and the one
   after it (`current` and `gyros-head`: by its variants' order, run from their add-ons, proposal 0091) and
   `course1_route_<variant>.json`. Name some to export only those (`export_sim.py walks dances`). The moves and seeds are
   in the script. (The older `course_4.json`, `course_6.json`, `tour_4.json`, `tour_6.json` and `course1_route_6.json`,
   made by simulator key, stay beside them, and are no longer made.)
2. **Start the local server**, which also saves the recordings:
   ```bash
   .venv/Scripts/python.exe Software/Control-Room/serve.py
   ```
3. **Open** http://127.0.0.1:8770/Software/Simulation/player/sim-player.html in Chrome, pick a video, and press
   **Record to file**. It plays once in real time and saves to `Media/Video/Simulation/`.
   *Play* just watches; **Record all** records every video in turn.
   **Keep the window visible while recording.** A hidden window draws nothing, so the video
   freezes; the player counts the frames it draws and won't save a recording below 20 a
   second.

The server only listens on this PC (127.0.0.1) and only writes `.mp4`/`.webm` files into
`Media/Video/Simulation/`.

| File | What |
|---|---|
| `export_sim.py` | Runs the balance check (`check_moves.py`, through `robot.json`) and the mapping simulator (`../../Mapping/rnmap/`) and writes the data |
| `sim-player.html` | Draws and records the videos |
| `../../Control-Room/serve.py` | The local server (the Control Room's: it serves this page and saves its recordings) |
| `data/` | Generated (not in git). `data/sources.json`: every file the data was made from, with its fingerprint (written after a full export; `robot.json` only by the sections `bas_moves.py` reads, Decision 0031), so the Control Room can say when it's out of date and remake it (Experiments tab, *Up to date?*; the robot's `robot.json` names the script, `player_export`) |
