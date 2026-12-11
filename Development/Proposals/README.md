# Proposals: talk about a feature before the work starts

A **proposal** is a new feature or a big change, written down and discussed **before anyone
builds it**: what problem it solves, what it would look like, what it costs, and what's still
open. It saves building the wrong thing, and it's where a person or an AI assistant picks up a
piece of work knowing what was agreed. Written 2026-11-19.

**Every feature, big change or planned task is a proposal**, from a feature still being argued
over to a task already agreed (compile a program, measure a part): its steps are a checklist in
it, ticked as they're done. `NEXT-STEPS.md` only puts them in order. **A small change is not**
(a fix, a wrong doc, a setting, an afternoon's work the maintainer asked for): it goes straight
to a pull request with its changelog line ([Decision 0053](../Decisions/0053-proposals-only-for-features.md)).

**This folder is the software's:** the shared engines, the Control Room, the project. **A robot's
own work** (on that robot, or in its folder: its programs, add-ons, measurements, filming) is a
proposal in its folder's `Proposals/`, like everything else about it; its `Proposals/README.md`
lists them in order. The rules on this page are the same for both. A piece of work with a shared
part and a robot's part is split into two proposals that link to each other (0023 and 0038).

## Where each kind of thing goes

| You have… | It goes in | Example |
|---|---|---|
| **Something broken** (a bug, a wrong doc, a failing check) | An **issue**: the *Bug* form on GitHub (`.github/ISSUE_TEMPLATE/`) | "The Map tab freezes after ■ Stop" |
| **A safety worry** (power, movement, the dart launcher) | An issue (the *Safety* form), then [`../Hazard-Log.md`](../Hazard-Log.md) | "The Baja King can drive off the table" |
| **A small idea** (a button, a setting, an afternoon's work) | An issue (the *Idea* form), or, once the maintainer says go, straight to a pull request | "Remember the last baud rate" |
| **A feature or a big change** (new pages, a new engine, a new robot kind, anything that takes days or changes how others work) | **A proposal here** | "Add a new robot, step by step" |
| **A planned task for the software** (on the PC) | A proposal here, its steps as a checklist under **The work** | "Run on macOS and Linux" |
| **A planned task for one robot** (on it, or its own files) | A proposal in the robot's `Proposals/` (`Humanoid/RoboNova1/Proposals/`) | "Measure the table top" |
| **A trade-off someone might reverse later** | A decision record, [`../Decisions/`](../Decisions/README.md), written when the proposal is accepted | "The Control Room is a browser app" |
| **What's next, in order** | For the software, [`../../NEXT-STEPS.md`](../../NEXT-STEPS.md); for a robot, its `Proposals/README.md` | |

An idea that grows while it's being talked about moves from an issue to a proposal: write the
proposal and link the issue from it.

## How a proposal goes

```
Idea ──> Discussing ──> Accepted ──> In progress ──> Done
                  │                                 
                  └──> Declined, or Parked (not now)
```

| Status | Means | Who changes it |
|---|---|---|
| **Discussing** | Written, open for comments. Nobody builds it yet | Anyone writes one |
| **Accepted** | The maintainer has agreed what to build; open questions are answered | The maintainer |
| **In progress** | Being built; the proposal says where (the branch, the NEXT-STEPS line) | Whoever builds it |
| **Done** | Built and released; links to the changelog entry, and the feature is in [`../../Product/Features.md`](../../Product/Features.md) | Whoever finishes it |
| **Parked** | A good idea, not now; says what would bring it back | The maintainer |
| **Declined** | Not doing it; says why, so it isn't re-argued | The maintainer |

**The maintainer's word is final** on Accepted, Parked and Declined. An AI assistant may write
a proposal and add to its discussion, but never marks one Accepted, and never starts building
one that's still Discussing.

**Each step under The work is marked** ([0053](0053-steps-a-cheaper-model-can-do.md)):

| Mark | Means | Who does it |
|---|---|---|
| **Settled** | The design is in the proposal; the step names the files it touches (*Touches:*) and how to tell it's done (*Done when:* `check_all.py` passes, and the step's own test if it has one) | Anyone, a person or an AI model with no history of the work: an AI assistant hands the ready ones to the settled-step agent together, in one hand-off |
| **Needs judgement** | Something is still to be worked out while doing it (a page's design, a format's first draft, anything that changes the steps after it) | The AI assistant leading the work, with the maintainer |
| **The maintainer's** | On the robot, or a choice that's theirs | The maintainer |

**Sizing settled steps** (a working guess, from 0053's first hand-overs): a hand-over costs about
the same to brief and check whatever its size, so make each one worth it:

- **Split the judgement off first:** settle a step's design as a step of its own (needs judgement),
  so what's left is mechanical and goes over in one piece, not as several small steps.
- **One bigger settled step over several small ones,** as long as it has one clear done-test; one
  needing several unrelated tests is really several steps. A ceiling: about one new file and its
  test, or a few small files sharing one done-test, since a bigger step is a bigger review.
- **A proposal's settled steps go over together** when they touch different files: done one at a
  time, briefed once and checked once.
- **Steps are sized for a turn, not a sitting:** an assistant does every ready step in one go
  (`../../CLAUDE.md`, "Work in batches"), so write the steps up to the next point where the
  maintainer is needed as one run; split a step only where its done-test splits.
- **Never settled just to hand it over:** a step still needing a decision comes back as questions,
  which costs more than doing it in the first place.

A step touching the hazard log, power, movement or a status word (robot-tested) is never settled,
however clear it looks. Steps are marked as each proposal is next worked on; an unmarked step is
done the usual way.

**A newer proposal overrules an older one** where they disagree: the newer one is the later
thinking. It says what it changes in the older one (by number), and the older one gets a dated
line under **Discussion** pointing to it, with its text changed to match, so neither reads as
current when it isn't. Something the older one had **Accepted** stays agreed until the maintainer
accepts the newer one.

## Writing one

1. Copy [`0000-template.md`](0000-template.md) to the next free number and a short name:
   `0003-arm-control-tab.md`, here or in the robot's `Proposals/`. **The numbers are shared by
   every proposals folder** (so "proposal 0011" means one thing): look in all of them for the
   highest. Number them in order; never renumber, even when one moves.
2. Fill in at least **The problem**, **The idea** and **Open questions**. Short is fine; the
   discussion fills it in.
3. Add a row to the table below (or the robot's `Proposals/README.md`), with status **Discussing**.
4. Talk about it: comments under **Discussion** (dated, with who said it), or on its pull
   request or GitHub issue once there is one. Change the proposal's text as things are agreed,
   so the top of it always says what's agreed now.
5. When it's agreed, the maintainer marks it **Accepted**. Then: its line in `NEXT-STEPS.md` (or the
   robot's `Proposals/README.md`), where it belongs in the order,
   and a decision record if it settles a trade-off.
6. When it's built: **Done**, a line in `CHANGELOG.md`, and the feature in `Product/Features.md`
   (and `Product/Site-Map.md` if it adds a page or tab).

Use the project's words ([`../Glossary.md`](../Glossary.md)) and its status words (PC-tested,
simulated, robot-tested), and keep personal details out.

## The proposals

The software's open ones (each robot's are listed below). **Finished, parked and declined proposals
are taken out** (2026-12-07: the 26 done, 0062 to 0074 parked, 0045 declined): what they built is in
[`../../Product/Features.md`](../../Product/Features.md) and `CHANGELOG.md`, why in [`../Decisions/`](../Decisions/README.md),
and the files themselves in git's history (`git log --all -- Development/Proposals/<file>`). Their numbers
aren't used again.

| # | Proposal | Where | Opened | Status |
|---|---|---|---|---|
| [0002](0002-add-a-robot-step-by-step.md) | Adding a new robot, step by step | Any robot | 2026-11-19 | Accepted |
| [0021](0021-comments-that-teach.md) | Comments that teach, everywhere | On the PC | 2026-11-19 | Accepted |
| [0022](0022-macos-and-linux.md) | Run on macOS and Linux | On the PC | 2026-11-19 | Accepted |
| [0023](0023-self-collision-check.md) | A self-collision check | On the PC | 2026-11-19 | Accepted |
| [0024](0024-urdf-joint-limits.md) | Fix the URDF's joint limits | On the PC | 2026-11-19 | Accepted |
| [0025](0025-arms-g-code-driver.md) | The arms: a G-code driver and their moves (each arm's part is in its folder) | On the PC | 2026-11-19 | Accepted |
| [0027](0027-ble-or-wifi-link.md) | A Bluetooth LE or Wi-Fi link in the Control Room | On the PC | 2026-11-19 | Accepted |
| [0028](0028-send-any-move-live.md) | Send any library move live | On the PC | 2026-11-19 | Accepted |
| [0029](0029-offline-cache.md) | Check the Control Room's offline cache | On the PC | 2026-11-19 | Accepted |
| [0031](0031-mujoco-in-the-browser.md) | Physics in the browser (MuJoCo's WebAssembly build) | On the PC | 2026-11-19 | Accepted |
| [0032](0032-ros2-jazzy.md) | ROS 2 Jazzy at stages 15 and 16 | On the PC | 2026-11-19 | Accepted |
| [0034](0034-faster-path-search.md) | A faster path search | On the PC | 2026-11-19 | Accepted |
| [0035](0035-pytest-if-it-pays.md) | pytest only if it pays | On the PC | 2026-11-19 | Accepted |
| [0041](0041-links-as-plug-ins.md) | Links as plug-ins: a transport and a dialect, one file each | On the PC | 2026-11-19 | In progress |
| [0042](0042-probe-findings-and-accept.md) | The probe's findings as a file, and measured values you Accept (split from 0001) | On the PC | 2026-11-19 | Accepted |
| [0046](0046-a-simulation-for-every-stage.md) | A simulation for every stage, so anyone can see what working looks like | On the PC | 2026-11-20 | Discussing |
| [0049](0049-a-new-robot-drawn-from-its-kind.md) | A new robot drawn from its kind: the body diagram (the page for 0002); first asked what it is (a product, kit or project), so an AI agent can draft its add-ons (that step Discussing) | Any robot | 2026-11-24 | In progress (PC side done 2026-12-01; the robot check is the maintainer's) |
| [0050](0050-ros2-hand-over-from-the-stages.md) | The ROS 2 hand-over, built from what the stages collected, and a ROS 2 page | Any robot | 2026-11-24 | Discussing |
| [0051](0051-the-hard-parts-made-simple.md) | The hard parts made simple: a guided page for each (jog and point, command tester, pose maker, ROS set-up checklist, tune and compare), an AI agent as an optional shortcut | Any robot | 2026-11-24 | Discussing |
| [0053](0053-steps-a-cheaper-model-can-do.md) | Steps written so a cheaper AI model can do them: each marked settled or needs judgement, with its files and done-test | Any robot | 2026-11-24 | In progress |
| [0054](0054-a-model-page-for-every-robot.md) | A Model page under every robot (its simulation, in the Simulation tab's place): the simple robot view until there's a URDF, the robot moved as it's told, and its Sim readiness, the steps to good simulations (then ROS 2) | Any robot | 2026-11-24 | In progress (PC side done 2026-12-01; the robot check is the maintainer's) |
| [0055](0055-one-page-to-connect-probe-and-drive.md) | One page, Control, in place of Connect, Probe and Direct control: one link (the probe uses the app's), the work area showing what the robot's program can do, one terminal; three layouts drawn, C chosen (a side column with the link and readings) | Any robot | 2026-11-24 | In progress |
| [0056](0056-a-ros2-page-for-every-robot.md) | A ROS 2 page under every robot: every file it needs for ROS 2 (one shared list), how many exist, and each one's status (exists, out of date, can be made now, waits on a stage, yours); 0050's page, brought down to the files | Any robot | 2026-11-24 | Discussing |
| [0059](0059-measure-what-is-guessed.md) | Measure what's guessed: a dialog from Sim readiness that shows what to measure (shaft to shaft, on the robot view) and takes the numbers, saved through an Accept | Any robot | 2026-11-26 | In progress |
| [0078](0078-a-robot-is-its-moves.md) | A robot is its body and its moves: a change to the joints the moves drive makes a new robot, made from the old one (SwivelHips, 8 legs, 2 wheels); a variant only adds parts; every command only for the channels the variant has (no `MOTOR G6B`, ch 10 out of the RoboNova's moves) | Any robot | 2026-11-27 | In progress |
| [0080](0080-the-controller-and-how-it-talks.md) | The controller and how it talks: its ports (the RoboNova's beeps, LCD, IR remote, ERX/ETX for the Bluetooth module or a USB-TTL lead, the programming jack), what each carries, and the programs and Control Room pages made from them (the RoboNova's part is 0081) | Any robot | 2026-11-27 | In progress |
| [0087](0087-what-a-variant-has-room-for.md) | What a variant has room for: ports, servo channels, places on the body and current counted against what the robot has (no list of what can't go together), a budget bar while choosing, and its add-ons easy to change (a settings form, not JSON; the same add-on twice; swap) | Any robot | 2026-11-28 | In progress |
| [0088](0088-new-moves-designed-in-the-control-room.md) | New moves designed in the Control Room, the way the basic moves are: a template or poses set by where the feet go, the balance check live, try it in the physics, a search scheduled to find one, saved as a design the library is made from, inherited | Any humanoid | 2026-11-28 | Discussing |
| [0090](0090-rules-the-tools-enforce-and-more-agents.md) | Rules the tools enforce, and more agents with one job each: hooks that refuse what `CLAUDE.md` forbids (`batch.py run`, text-mode `sed -i`, editing a generated file) and run the check; a proposal reviewer, a docs checker and a hazard second look; skills for a new proposal and a finished step | The project | 2026-11-28 | Done 2026-12-01 (the hooks; the agents and skills Discussing) |
| [0100](0100-a-gamepad-on-direct-control.md) | A gamepad on Direct control: a USB pad's stick walks and turns, its buttons are the robot's moves, one button always ALL OFF; a held direction sends again only after the robot's reply; a dialog to see the pad live and choose each button's move; a gamepad test page in the app (any pad, no robot), passed before a pad drives | Any robot | 2026-12-01 | In progress |
| [0101](0101-exploring-past-safety-zones-and-a-heading-to-map.md) | Exploring past safety zones, and a heading to Map and Find: the explorer squeezes through obstacles' safety zones to a frontier while it knows under 90 % of the area, and Map and Find need a heading (a compass, a lidar, a scanning head or a gyro; not an IMU alone) as they need Talks back | Any robot that maps | 2026-12-01 | Discussing |
| [0102](0102-a-robots-own-standing-pose.md) | A robot's own standing pose: `robot.json` may give the pose it really stands in (from a manual, its CDs or the probe) with where it came from; its basic moves stand in it, the legs' joint-map offsets fitted to it, joints a move doesn't use held at it; the RoboZak's CD pose first | Humanoids with a basic library | 2026-12-01 | Discussing |
| [0103](0103-importing-a-robots-makers-moves.md) | Importing a robot's maker's moves: a shared tool reads roboBASIC and roboScript files in the robot's `Third-Party/` into a local library kept out of git, each move balance- and physics-checked, marked with its origin; the RoboZak's CD moves (the 20-joint program, 66 motions) as its starting library, the RoboNova's maker's moves as a reference for its model; with Decision 0049 | The RoboZak, the RoboNova; robots with roboBASIC moves | 2026-12-01 | Discussing |
| [0107](0107-get-it-working-over-the-link.md) | Get it working over the link: for a robot that talks back, the probe is stage 2 (the stop, find, a nudge with one key press a joint, the sensors, the guessed lengths; each saved as it's done, the stage marking itself), a power ramp lying down is stage 3, Zero held and read back is stage 4, and one program, `Get-It-Working.bas`, serves all three | Any robot that talks back | 2026-12-02 | In progress (part A built 2026-12-02; the robot is the maintainer's) |
| [0108](0108-the-camera-at-zero-and-the-joints-measured-from-photos.md) | The camera at Zero, and the joints' places measured from photos: the drawing's skeleton laid over the Probe's camera view in the zero pose, to trim each joint against; a ruler in shot for scale; each joint's real place written to the drawing from a photo (or typed), a measured skeleton without a URDF | Any robot with a body drawing | 2026-12-03 | Discussing |
| [0109](0109-the-link-from-stage-2-and-how-a-robot-is-driven.md) | The link from stage 2 for every robot, and how a robot is driven: a link assumed (a variant with none held at stage 2; the second to-do lists and the no-link programs parked), the link test in stage 2 before anything moves; each dialect says how its robot is driven (stored moves, targets, streamed), the move what every engine speaks; stage 8 the driving test, the stop timed in mid-move | Any robot | 2026-12-03 | Discussing |
| [0111](0111-the-live-view-from-the-drawing-and-where-an-add-on-sits.md) | The live view from the drawing, and where an add-on sits: the Probe's live view drawn from the variant's body drawing, so any robot shows its own joints and parts (built, for every kind); an add-on's place set in its fitting details, Off the robot the default, later required | Any | 2026-12-04 | Part A built 2026-12-04 (every kind, with a side view and one from above in every drawing), PC-tested; part B Discussing |
| [0110](0110-calibrate-after-the-link.md) | Calibrate, after the link: stage 5 for a robot that talks back in three parts: held, its zeros checked still true and its joint map (scale, direction) corrected from the position checks; on its feet, its walks and turns filmed, never standing by itself before it has stood true in the hands; its sensor curve and touch test over the link. The routine's opening steps, which repeat stages 2 and 4, go | Any that talks back | 2026-12-04 | Accepted 2026-12-04 (question 1, where part B's moves run, open) |
| [0112](0112-the-hosted-copy-does-everything.md) | The hosted copy does everything for the robots and add-ons it has: Real over Web Serial, your changes kept in the browser and downloaded as files, checks and fit in the page, Add a robot to the end, and an Add an add-on page | Any robot | 2026-12-07 | Accepted (A1 done) |
| [0113](0113-the-robots-documents-brought-up-to-date.md) | The robots' documents brought up to date: each robot's finished proposals out, its `Mission/` to the 18 stages and variants, the old words and frozen status lines gone, each README opening for a new person | Every robot | 2026-12-07 | Done 2026-12-07 |
| [0114](0114-real-add-ons-from-ideal-ones.md) | Real add-ons made from ideal ones: a category (ideal models of each family, for the demo robots), the part's numbers in `sensors.json`, and a robot's add-on made from its category, saying only what's real | Any robot | 2026-12-07 | Discussing |
| [0115](0115-a-folder-for-every-variant.md) | A folder for every variant, and a second robot of the same kind: each variant (Stock too) a folder with its own files, a file it hasn't got the one it was made from's; the second RoboNova is Stock until its first sensor makes it RoboNova-1B; information inherited, never stage statuses (0117) | Any robot | 2026-12-07 | Accepted 2026-12-11; built, PC-tested (the second robot through stage 1 is the maintainer's) |
| [0117](0117-what-each-stage-collects.md) | What each stage collects, and whose it is: the 18 stages, each one's check and the information it collects (Sim readiness); a variant inherits information, the design's as it is and another robot's own as documented; every stage's status worked out from its information, no done buttons | Any robot | 2026-12-10 | Accepted 2026-12-11; built but its new checks (step 3), PC-tested |
| [0119](0119-rules-in-config-not-code.md) | Rules in config, not code: a file of kinds, the stage rules in `stages.json`, one list of add-on words, a file for each controller, the examples' gait in their `robot.json`, one shared roboBASIC maker; each served to the page, never copied into its JavaScript (from `Development/Config-vs-Code-Report.md`) | Any robot | 2026-12-11 | Accepted (part A built) |

## Each robot's proposals

| Robot | Its proposals, in order |
|---|---|
| The RoboNova (`Humanoid/RoboNova1/`) | [`Humanoid/RoboNova1/Proposals/`](../../Humanoid/RoboNova1/Proposals/README.md) |
| The Moveo arm (`Arm/Moveo/`) | [`Arm/Moveo/Proposals/`](../../Arm/Moveo/Proposals/README.md) |
| The Thor arm (`Arm/Thor/`) | [`Arm/Thor/Proposals/`](../../Arm/Thor/Proposals/README.md) |
| The RoboZak (`Humanoid/RoboZak/`) | [`Humanoid/RoboZak/Proposals/`](../../Humanoid/RoboZak/Proposals/README.md) |
| The Tamiya Baja King (`Car/Tamiya-Baja-King/`) | [`Car/Tamiya-Baja-King/Proposals/`](../../Car/Tamiya-Baja-King/Proposals/README.md) |

A robot with no proposals yet (the spider, the weather balloon) gets the folder with its first.
