# 0056: A ROS 2 page under every robot: every file it needs, and how many exist

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-11-24 |
| **Robots** | Any (shared); the RoboNova first, then the demo robots (stage 15 needs no robot) |
| **Area** | The Control Room (a robot's pages), the stages (`../../Software/stages.json`), `Software/ROS2/` |
| **Issue** | (none yet) |

A **ROS 2** tab in the robot menu, beside Model, whose first job is a list: **every file the robot
needs for ROS 2, how many of them exist, and each one's status**. It's the page
[0050](0050-ros2-hand-over-from-the-stages.md) asks for, brought down to the files and given a tab
of its own; 0050 still says where each file's facts come from, and [0032](0032-ros2-jazzy.md) what
the outputs are.

## The problem

0032 lists what stage 15 and 16 make, and 0050 says which stage gives each, but both are lists of
*outputs* ("a description package", "its use configs"), not of files. Nobody can tell, for one robot,
how far it is from ROS 2: which files exist today, which are stale, which could be made now, and
which wait on a stage or on the person. The stages' ROS 2 steps on the project page say *No page
yet*, and a ROS workspace is many small files in ROS's own formats (package.xml, launch files,
YAML, URDF, SRDF, RViz), which is where someone new to ROS gets lost before starting.

## The idea

**ROS 2** (`#robot/<Kind>/<Name>/ros2`), under every robot, after Model; for the variant open on
the project page. At the top, the count; below, the files grouped by package, one row each.

```
ROS 2 — RoboNova1, gyros-head                      (a sketch: the counts are made up)
 9 of 27 files exist · 2 out of date · 6 can be made now · 8 wait on a stage · 2 are yours
 [Make what can be made]   [Download the workspace (.zip)]   [How to set up the ROS computer]

 Described in ROS 2 (stage 15)                                        6 of 14
   robonova1_description/
   ● package.xml                       generated  2026-11-25
   ◐ urdf/robonova1.urdf               generated  out of date: joint_map.csv changed   [Make]
   ○ meshes/ (31 of 31 .stl)           generated  can be made now                       [Make]
   ✗ (sensor frames in the URDF)       waits on   1 Bring-up: sensors not on the drawing [Go]
   ...
 Runs in ROS 2 (stage 16)                                             3 of 13
   robonova1_bringup/
   ● config/topics.yaml                generated  2026-11-25
   ◆ config/topics.yaml: "G", "H"      yours      2 report lines with no topic           [Name them]
   ✗ config/nav2.yaml                  waits on   12 Finds its limits (top speed)        [Go]
   ...
 Shared by every robot (Software/ROS2/)                               0 of 2
   ○ roost_bridge/                     typed      not built yet (proposal 0032)
   ○ roost_interfaces/                 typed      not built yet (proposal 0032)
```

### Each row

| Column | Says |
|---|---|
| **The file** | Its path in the workspace (a folder of many files, such as `meshes/`, is one row with its own count) |
| **Its writer** | The project's four ([`Software/robots.py`](../../Software/robots.py)): **generated** (by `Software/ROS2/`, never hand-edited), **typed** (by the person, or shared code), **measured**, **saved** (by a page) |
| **Its status** | One of the six below, with the reason and the date |
| **Its check** | What's been shown about it, in the project's status words: PC-tested (it parses, its test passes), simulated (the launch test under ROS with a recorded run), robot-tested (with a date) |
| **A button** | What gets it to the next status: *Make*, *Go* (to the stage or page that records what's missing), *Name them*, *Open* |

**The six statuses:**

| Mark | Status | Means |
|---|---|---|
| ● | **Exists** | There, and made from the records as they are now |
| ◐ | **Out of date** | There, but something it's made from changed since (the same idea as the results tables' *Up to date?*) |
| ○ | **Can be made now** | Everything it's made from is recorded: one press of *Make* |
| ✗ | **Waits on a stage** | A record it needs isn't there yet: the stage named, and what it records |
| ◆ | **Yours** | Only the person can make it (a driver for a sensor the project doesn't know, the tuning, the rosbag); the page says how, or which guided page helps ([0051](0051-the-hard-parts-made-simple.md)) |
| — | **Not needed** | Not for this robot's kind or variant (MoveIt for a car, Nav2 for an arm, slam_toolbox without a range sensor); shown greyed, not counted |

Only **Exists** counts toward "N of M exist". A generated file that's made from a guessed value (a
datasheet range, a mass scaled from the demo robot) exists, but its row says *guessed* and which
stage would measure it, as Sim readiness does on the Model tab (0054).

### The one list of files

What files a ROS 2 robot needs is written **once**, in `Software/ROS2/files.json` (shared), not in
the page: each file's path (with `<name>` for the robot's ROS name), which package and stage it
belongs to, which kinds need it, its writer, what it's made from (records in the robot's files:
`robot.json`'s paths and settings, the variant's stage notes), and its generator. A first draft:

| Package | Files | Stage | Kinds |
|---|---|---|---|
| `<name>_description` | `package.xml`, `CMakeLists.txt`, `urdf/<name>.urdf` (with `base_link` and sensor frames), `meshes/`, `rviz/view.rviz`, `launch/display.launch.py` | 15 | all |
| `<name>_bringup` | `package.xml`, `setup.py`, `config/bridge.yaml` (port, baud, watchdog), `config/topics.yaml` (the topic map), `launch/robot.launch.py`, `test/test_launch.py` | 15 (the launch test with a recorded run), 16 | all |
| `<name>_bringup` | `config/slam_toolbox.yaml`, `config/nav2.yaml`, `config/explore.yaml`, `launch/mapping.launch.py`, `launch/navigation.launch.py` | 16 | those that move about, with a range sensor |
| `<name>_moveit_config` | `config/<name>.srdf`, `kinematics.yaml`, `joint_limits.yaml`, `moveit_controllers.yaml`, `launch/moveit.launch.py` | 16 | arms |
| `<name>_gazebo` (optional) | `worlds/<arena>.sdf` (one per arena), `launch/sim.launch.py` | 15 | all |
| Evidence | `bags/<date>-<what>/` (the rosbag), the film | 16 | all |
| Shared (`Software/ROS2/`) | `roost_bridge/` (the bridge node, 0032), `roost_interfaces/` (the *play a move* action, the zero, stop and battery services) | 15, 16 | all, counted once |

The counts on the page, the project page's ROS 2 steps and the Roost's box all come from this list
and the robot's files, so they never disagree.

### Where it shows

- The **ROS 2 tab**, under every robot, never hidden (a demo robot can pass stage 15).
- The project page's two ROS 2 steps (stages 15 and 16): their action becomes *Open the ROS 2 page*
  in place of *No page yet*, with that stage's count beside it ("6 of 14 files").
- 0054's Sim readiness, whose two greyed ROS 2 lines become those counts and open this tab.

## Why it's worth it

It makes the Hand over phase something you can see progress on: a number that goes up as the
earlier stages are passed, and a reason beside every file that isn't there. It shows a ROS user
exactly what Roost will give them before they install anything, and it's the page 0050's records
are for: each stage's records visibly turning rows green.

## What it would change

- **Shared or a robot's?** Shared: `Software/ROS2/files.json` (the list), `Software/ROS2/inventory.py`
  (each file's status for a robot and variant, standard library, no ROS needed), its test, the
  generators (0050), the tab (`Software/Control-Room/js/ros2.js`), a `serve.py` route
  (`/api/ros2/<Kind>/<Name>?variant=`, in `openapi.json`). A robot's: its workspace, where
  `robot.json`'s new `"paths": "ros2"` says (`ROS2/` in its folder by default), and its own typed
  files there (a driver, a hand-tuned YAML).
- **Generated files are never hand-edited** (as everywhere): a file the person tunes is *typed*, and
  the list says so; a generated one they want to change is changed through its record.
- `Software/stages.json`: the two ROS 2 steps' actions open the tab.
- **0050's page becomes this tab:** 0050's sketch lists outputs; this lists files, with the same
  marks for where each comes from. 0050 gets a dated line pointing here. Its *Download the
  workspace* and *How to set up the ROS computer* buttons move here unchanged.
- **0054's Sim readiness:** its ROS 2 lines show this page's counts.
- New tab: `../../Product/Site-Map.md`, `../../Software/Control-Room/README.md`, the Glossary
  (*the ROS 2 page*, *the workspace*).
- **Safety:** none from the page itself: it reads files and makes files, and sends nothing to a
  robot. The bridge's safety stays with 0032 and 0050.

## How we'd know it works

- PC-tested: `test_inventory.py` builds a robot in a temporary folder with some files present, one
  made from a record changed since, one record missing, and checks each status, the counts and that
  kinds drop what they don't need (an arm has no Nav2 rows, a car no MoveIt); every robot in the
  repository gets an inventory without an error (a check in `check_all.py`).
- PC-tested: the tab draws for the RoboNova and every demo robot, with the counts the route gives.
- Simulated and robot-tested are the files' own checks (stages 15 and 16), shown on the page, not
  this page's.

## Other ways

- **0050's page as sketched** (outputs, not files): simpler, but "the description package: ready"
  hides which of its six files is missing, and it can't be counted.
- **Only a count on the project page:** no room for the reasons and buttons, which are what makes
  the number useful.
- **Look in the workspace folder itself** (list what's there): says what exists, but not what's
  missing, out of date, or not needed, which needs the list.

## Open questions

- Is the workspace kept in the robot's folder and committed (so the files and their history are in
  git), or made on demand into a build folder kept out of git, with only the typed files kept?
- One workspace per variant, or one per robot with the variant as a launch argument?
- Is a folder of many files (`meshes/`, `worlds/`) one row with its own count, as sketched, or a
  row per file?
- Should the Roost's box show the count too, or only the project page?

## The work

Added when it's Accepted. A first guess at the steps and their marks:

- [ ] **The list's format and first draft:** `Software/ROS2/files.json` and what each field means,
  from 0032 and 0050. *Needs judgement* (it fixes the steps after it).
- [ ] **The inventory:** `Software/ROS2/inventory.py` and `test_inventory.py`, the statuses above.
  *Settled once the list is* (Touches: those two files, `check_all.py`. Done when: `check_all.py`
  passes, and its test).
- [ ] **The route:** `serve.py`, `openapi.json`. *Settled* (Done when: `check_all.py` passes, the
  route returns the inventory for every robot).
- [ ] **The tab:** `js/ros2.js`, `index.html`, the stages' actions, Sim readiness's ROS 2 lines.
  *Needs judgement* (the page's design).
- [ ] **The docs:** Site map, Features, Control Room README, Glossary, How does this work.
  *Settled.*

## Discussion

- 2026-11-24, the maintainer: asked for a ROS 2 page in the robot menu that lists all of the files
  needed and how many currently exist, with their status.
- 2026-11-24, Claude: written as above, as 0050's page brought down to the files; the list of files
  is a draft.
