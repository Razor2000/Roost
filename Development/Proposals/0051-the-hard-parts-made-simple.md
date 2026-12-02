# 0051: The hard parts, made simple: guided pages first, an AI agent as a shortcut

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-11-24 |
| **Robots** | Any; first tried on what the RoboNova already has (so the answers are known), then the spider and the plane |
| **Area** | Control Room (small guided pages, opened from the Add a robot page (0049) and the ROS 2 page (0050)); the project (`.claude/skills/`) |
| **Issue** | (none yet) |

The hard tier of [0049](0049-a-new-robot-drawn-from-its-kind.md) and
[0050](0050-ros2-hand-over-from-the-stages.md), as one shared piece of work: guided pages, with the
person doing the work.

## The problem

0049 and 0050 estimate that most of what a robot needs is collected by the stages or easy to
enter. What's left is a small share of the items and most of the hours:

- **Adding a robot:** drawing a new kind's body, writing a controller's dialect, the part numbers
  from a datasheet, and its first moves.
- **ROS 2:** setting up the ROS computer, a driver for a sensor the project doesn't know, tuning
  slam_toolbox and Nav2, and MoveIt's set-up.

Each one today means writing files in a format only the project knows. Handing them all to an AI
agent would make them easier, but it takes the person out of the part of the project where they
learn the most about their robot, and it makes the software depend on an agent. Most of these jobs
are really a few questions and some trying, which a simple page can ask.

## The idea

**For each hard job, a small guided page in the Control Room** that breaks it into steps the person
does: point, pick, try, compare. Each page writes the same file an expert would. **An AI agent is
an optional shortcut**: it fills in the same page as a draft, and the person goes through it as if
they'd filled it in themselves. Nothing needs the agent.

### Adding a robot (0049)

| Job | The guided page | What the person does | Reuses |
|---|---|---|---|
| **Drawing a new kind's body** | **Jog and point** | The probe moves one channel a little; the person clicks where on the photo (or the drawing) it moved, then which way: up, down, in, out. Repeat for each channel. Each click places a part, sets its channel, its parent (the last part above it) and its + direction | The probe, 0049's drawing |
| **A new controller's dialect** | **Command tester** | Picks the nearest known dialect (letters as on the RoboNova, G-code, SSC-32, Maestro, plain servo PWM over serial). Fills in the few commands that matter: *move channel N to V*, *read position*, *stop*, with N and V as blanks. **Send** tries each one with the robot held, and the reply is shown. In a reply, the person highlights the part that's the number and names it | The Connect page's raw terminal, the probe's drivers |
| **A part's numbers from its datasheet** | **Part card** | Picks the part from a list of parts the project knows, or fills in a short card: four or five numbers (speed in s per 60°, torque in kg·cm, stall current, voltage, travel), with the units converted. A saved card joins the list for the next robot | `robot.json`'s `servo` and `electrics` |
| **Its first moves** | **Pose maker and gait wizard** | Poses the robot with one slider per joint on the 3D model (stand, crouch, arms down), with the balance shown as they go. Then a gait wizard for the kind: for a biped the step length, lift and lean; for a hexapod a tripod or wave gait and its stride; for an arm, points to move between. **Try in the physics** shows whether it stays up | The 3D model's sliders, the balance check, the physics |

### Handing over to ROS 2 (0050)

| Job | The guided page | What the person does | Reuses |
|---|---|---|---|
| **The ROS computer** | **Set-up checklist** | Steps in order (WSL2 or Ubuntu, Jazzy, the workspace), each with a copy button for its command and a box to paste what came back. The page reads the output (a version number, `ros2 doctor`'s summary) and turns the step green, or says what usually went wrong | 0050's set-up steps |
| **A sensor the project doesn't know** | **Reading to topic** | Most sensors don't need a ROS driver: their readings already come from the robot in its report lines. The person picks the line, the standard message (a distance is `sensor_msgs/Range`, a heading `sensor_msgs/Imu`), the units and scale, and the frame from the drawing. Only a sensor plugged into the ROS computer itself needs a driver; for those, a list of known ROS packages to pick from | 0050's topic map |
| **Tuning slam_toolbox and Nav2** | **Tune and compare** | The six to eight settings that matter, as sliders, each with a line on what too high and too low look like (a blurry map, a robot that hugs walls). Run, then compare runs side by side: the maps over each other, the time, the bumps | The results tables, the map viewer |
| **MoveIt (arms)** | **Arm set-up** | On the drawing, ticks the joints in the arm, clicks the gripper, and clicks *ignore collisions between neighbours*. The SRDF is written from that | 0049's drawing |

### Where the AI agent fits

Skills in the repository (`.claude/skills/`, slash commands in Claude Code) can fill any of these
pages as a **draft**. For example, a first set of clicks for Jog and point taken from the manual's
servo page, a command tester filled in from a controller's manual, a part card read from a
datasheet, or tuning suggestions read from a rosbag. Each page has a small **Fill from an AI agent**
link, which copies the command to paste into Claude Code. The draft opens on the same page with
each value marked *drafted*, and the person steps through it, trying each one, exactly as before.

The agent is most useful where there's a long document to read (a manual, a datasheet) or a lot of
data to look through (a rosbag). The page is still where the person decides. Build the pages
first; the skills come after, one per page.

### The rules every page and skill keeps

- **A draft is never a measurement.** Values come in through 0042's **Accept**, with their source:
  `entered`, `datasheet` or `drafted (AI)`. Stages 4, 5 and 12 measure them later.
- **Status words stay honest.** A guided page or an agent's draft is at most PC-tested or simulated.
  Only the person marks anything robot-tested, after running it.
- **Anything that moves the robot is the person's click**, robot held or on a stand, in small steps
  (Jog and point, the command tester, a first move). An agent never connects to a robot, uploads a
  program or flashes firmware (Decision 0004 for the RoboNova).
- **Experiments are scheduled, never run** (Decision 0019). A page may run the checks the Move
  library page already runs on one move.
- **Anything installed is the person's to approve**, with its size (the set-up checklist only
  shows commands; it runs nothing).
- **Licences:** manuals and datasheets stay in `Third-Party/`; adapted code goes in
  `../../THIRD-PARTY.md`.

## Why it's worth it

It closes the gap 0049 and 0050 found without taking the person out of it. Someone who isn't a
programmer adds a robot and hands it over by pointing, trying and comparing, and learns their
robot doing it. That's the mission's "any robot, in the same software" (`../../Mission/README.md`),
and it's what series 3 should show on film: the spider's legs found one jog at a time. The agent
makes the long reading faster for those who have one, and nobody needs one.

### The estimates again

With the guided pages, most of 0049's and 0050's hard tier becomes **guided**: done by the person,
a step at a time, on a page.

| | Collected | Easy to enter | Guided page | Still hard | AI shortcut (optional) |
|---|---|---|---|---|---|
| A new robot of a known kind and controller | ~70% | ~20% | ~10% (first moves) | ~0% (a CAD model, if wanted) | Little to gain |
| A new robot of a new kind or controller | ~40% | ~20% | ~35% | ~5% (CAD; a truly odd controller) | Drafts for the drawing, the dialect, the part cards |
| ROS 2, after recorded stages | ~70% | ~15% | ~13% | ~2% (a sensor with no ROS package) | Set-up help, tuning suggestions |

These are estimates, not measurements. By the hours, the guided pages are still where the time goes
(a tuning session, a new gait), but it's time spent trying the robot rather than writing files.

## What it would change

- **Shared or a robot's?** Shared: the guided pages (Control Room), the parts list (part cards),
  the skills (`.claude/skills/`). A robot's: what the pages write, in its folder.
- New pages or dialogs, each opened from the step that needs it on 0049's or 0050's page:
  `../../Product/Site-Map.md`.
- 0042's Accept gets three sources: `entered`, `datasheet`, `drafted (AI)`.
- `.gitignore` (an allow-list) already lets `/.claude/` into git, so the skills need no change
  there (its local settings and lock file stay out).
- `../../CONTRIBUTING.md`: a paragraph on the skills, and that a draft is checked like anyone's work.
- Decisions to read first: 0004 (never reflash the RoboNova's firmware), 0019 (experiments are
  scheduled), 0035 (status words for the demo robots).
- **Safety:** Jog and point and the command tester move a robot whose channels and directions
  aren't known yet. Small steps, one channel at a time, ALL OFF always enabled, the robot held or
  on a stand, and never a motor with wheels or props on. A line in `../Hazard-Log.md`: moving an
  unknown robot from a guided page, or from an AI agent's draft.
- **Later, when the project is published** (0030): the skills packaged as a Claude Code plugin,
  for robot folders outside this repository.

## How we'd know it works

Each page is tried first on something the project already has, so the right answer is known:

- **Jog and point** on the RoboNova: the clicks give the `wiring.json` and `joint_map.csv` it has
  now (robot-tested, once you've done it on the robot).
- **Command tester** on the MR-C3024: the dialect it writes replays a probe session the way the
  probe's own driver does (PC-tested on the demo robot first).
- **Part card** for the HSR-8498HB: the same numbers as `robot.json`.
- **Pose maker and gait wizard** on the example humanoid and spider: a walk that passes the balance
  and physics checks (simulated).
- **Set-up checklist** on this PC, in WSL2: 0050's launch test passes (stage 15 for a demo robot).
- Each AI skill the same way, run a few times; an answer that changes between runs means its
  instructions need tightening.

## Other ways

- **AI agent skills only** (this proposal's first draft): fast, but the person only checks, the
  software depends on an agent, and someone without one is stuck.
- **Write the files by hand, with good docs:** what experts do now. The pages write the same
  files, so this stays possible.
- **The Control Room calls an AI model itself** (an API key in the page): one click, but it costs
  per use, sends the person's photos and files out, and puts a model inside the software.
- **An MCP server exposing the engines** to any assistant: worth it later, beside the skills.

## Open questions

- Which page first? **Jog and point** (it serves 0049 and the spider, and can be tried on the
  RoboNova now), or the **set-up checklist** (where people give up on ROS)?
- Is the gait wizard one page with a section per kind, or one per kind?
- Where does the parts list live: `Software/Parts/`, beside the generic add-ons?
- Should an AI draft write into the robot's folder (marked as drafts), or a `drafts/` folder that
  Accept moves from?

## Discussion

- 2026-11-24, the maintainer: asked for the AI agent plugin in 0049's and 0050's estimates to be a
  proposal of its own.
- 2026-11-24, Claude: written as AI agent skills in the repository, each ending in a draft.
- 2026-11-24, the maintainer: that read as if people would need an agent for everything; asked for
  simple pages that keep the person involved. Rewritten: a guided page for each hard job, done by
  the person, with the agent as an optional shortcut that fills a page in as a draft. The estimates
  are redone with a guided tier.
- 2026-11-28, Claude: the **pose maker and gait wizard** is written out as its own proposal,
  [0088](0088-new-moves-designed-in-the-control-room.md), on 0086's engines (poses set by where the feet
  go, the shared balance check, a try and a search in the physics); the rest of this proposal stands.
