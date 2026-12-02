# 0049: A new robot drawn from its kind: the body diagram

| | |
|---|---|
| **Status** | In progress, step 1 done (with 0002; Decision [0039](../Decisions/0039-one-body-drawing-one-growing-urdf.md)) |
| **Opened** | 2026-11-24 |
| **Robots** | Any new robot; first a second humanoid or the spider, then the plane of [0002](0002-add-a-robot-step-by-step.md) |
| **Area** | Control Room (the Roost's empty box, a new **Add a robot** page, the robot ✎, Probe) |
| **Issue** | (none yet) |

The page [0002](0002-add-a-robot-step-by-step.md) asks for, worked out: what a new robot must
say about itself, what it takes from its kind's demo robot, and a drawing to say it on.

## The problem

The Roost's **Add a robot** box opens a proposal, not a page (`Software/Control-Room/home.js`).
A new robot today means writing a `robot.json`, a profile, a wiring file, a joint map, variants
and a model by hand, knowing which engine reads which. 0002 agreed the shape (a guided page with
a script beneath, starting from the kind's example) but not **how much the person has to
define**, or **how they'd describe the body** without writing JSON.

The best description of a robot's body the project has is a picture: the RoboNova manual's servo
numbering page (`Humanoid/RoboNova1/Third-Party/Docs/Images/servo_numbering.jpg`, Hitec's), a photo
of the robot with each servo's channel written on it. The probe already draws something like it
(`Software/Control-Room/Robot-Probe/outlines.js`: one outline per kind, each part on a spot, with
its channel), but only to wire it: it doesn't know how a joint turns, how far, or what it's
fixed to.

## The idea

**Add a robot** becomes a page of five steps, after a first question: **what is it?** Each step
shows what was inherited from the kind in grey, and what the person changed in colour; anything
left grey is still the demo robot's guess, marked so on the project page.

```
0 What is it     1 Kind        2 Body diagram          3 Controller     4 Size & weight    5 Check & create
product ▸        humanoid ▸    [drawing, parts on it]  MR-C3024 ▸       height, mass ▸     what's yours,
kit              car           + servo  + motor        serial 9600      (or "weigh later") what's a guess,
project          arm           + wheel  + sensor       24 channels                         its add-ons,
my own design    hexapod       + controller                                                ▸ Create
maker, model,    quadcopter    each part: ▸ panel
link             other (free)
```

### 0. What is it: a product, a kit, a project, or the person's own

*(Added 2026-11-28 at the maintainer's request; Discussing within this Accepted proposal until the
maintainer agrees it: see **The work**.)*

Before the kind, the page asks where the robot comes from, because a robot that's a known
product or project already has a world of parts made for it:

| Answer | Examples in the Roost | Asked next |
|---|---|---|
| **A product** (bought built) | The RoboNova (Hitec), the Baja King (Tamiya) | Maker, model, version or year |
| **A kit** (bought in parts, built at home) | | Maker, kit name, version |
| **A project** (an open design, printed or built from its files) | Thor, Moveo (the arms) | Project name, its home page or repository, the version built |
| **My own design** | | Nothing more: it has no maker's add-ons to look for |

All of it is optional (*don't know* is an answer), and it's kept in `robot.json` as `"origin"`:
`{"type": "product", "maker": "Hitec", "model": "RoboNova-1", "version": "", "link": "..."}`.
It also helps the next step: a product or project the project knows names its kind and nearest
example, so step 1 starts already picked.

**Its add-ons, drafted by an AI agent.** For a product, a kit or a project, an agent (a skill in
`.claude/skills/`, the shortcut of [0051](0051-the-hard-parts-made-simple.md)) drafts the robot's
**add-ons**: the parts made for it, each as an `Addons/<Folder>/addon.json` in the robot's folder,
as the RoboNova's are (`Humanoid/RoboNova1/Addons/`):

- **What's available:** the maker's own options and spares (for the RoboNova: its gyro, the
  Bluetooth module, the bus servos of the MkII), the project's published options (Thor's
  grippers), and well-known community parts and mods, each with its **source** (a link to the
  maker's page, the project's files, a forum post).
- **Its impact, as far as it's known:** weight, the ports and channels it takes, the power it
  draws, what it gives (distance, heading, grip, ...), each number marked **drafted (AI)** with
  where it was read, or left out; the generic add-on it's nearest to (`Software/Addons/`) fills the
  gaps, marked as the generic's guess.
- **Search for more:** the same skill run again later (from the robot's Add-ons list: **Search for
  more add-ons**) looks for parts not yet listed, newer ones, and parts made for the nearest similar
  robots that would fit (the same servo size, the same controller), and offers them.

The person sees the draft as a list on the page (step 5, and the robot's Add-ons list after):
each one **Keep** or **Not for this robot**; nothing joins the robot's folder until kept. A kept
add-on is a part the robot *can* take, not one it has: it's fitted only in a variant the person
makes (0048). The page works the same without the agent: the person adds add-ons by hand, as now.

The rules are 0051's, and these too:

- **What's searched is the product's name, nothing else:** no personal details, the robot's
  folder name or the person's notes go to an outside service.
- **Nothing is downloaded or bought:** the agent reads public pages and writes links; a manual or
  file worth keeping is the person's to download (asked first, with its size), into `Third-Party/`.
- **Licences:** a maker's photo or text isn't copied into the add-on, only its link and the facts
  (a weight, a port); anything reused goes in `../../THIRD-PARTY.md`.
- **A draft is never a measurement:** its numbers stay drafted until the stages measure them
  (weighed at Power, ports found by the probe).

### 1. Kind: a basic breakdown to start from

The person picks the nearest kind, then **which of its examples** (`"example": true`, Decision 0035)
and **which of that example's variants** to build it as (usually stock): that one variant of that one
example is the template, and the new robot inherits everything it has, as its stock and only
variant (Decision 0040; the demo's other variants aren't copied). A kind with one example skips the
choice; the humanoid has two (16 servos, and 18 with hip yaw). The script takes both already
(`Software/addrobot.py` `"from"` and `"variant"`). Each kind's breakdown is what its examples have:

| Kind | Starts with (from its demo robot) | Usually changed |
|---|---|---|
| Humanoid | 16 servos: 2 legs × 5 joints, 2 arms × 3, a chest sensor (`Example-Humanoid`); or 18, each leg with hip yaw too (`Example-Humanoid-18`) | Joints per limb, grip or none, servo model |
| Arm | Base yaw, shoulder, elbow, wrist pitch and roll, gripper | Number of joints, steppers or servos, reach |
| Car | Steering servo, drive motor (ESC), 4 wheels, distance sensors | Wheelbase, track, steering lock, top speed |
| Hexapod | 6 legs × 3 servos (hip, knee, ankle), a foot on each | Joints per leg (2 or 3), body size |
| Quadcopter | 4 motors (ESCs), flight controller, distance and flow sensors | Frame size, props, which sensors |
| Other | An empty drawing | Everything: the route to the plane of 0002 |

A new kind (the plane) starts from **Other**, or from the nearest kind and changes it; a kind
used twice gets an outline and a demo robot of its own (0001, 0002).

### 2. The body diagram

The kind's outline, as the probe draws it, with every part on its spot, **or a photo of the
robot** traced over (like the manual's page): drop the photo in, and the outline's parts are
dragged onto it. The drawing is a **front view**, each joint's axis an arrow; a **side view** can
be added (a second photo or outline, the same parts on it) where pitch matters, such as a
humanoid's legs or an arm, so a pitch joint's arc is drawn the way it turns. Each part is a
marker; clicking one opens its panel:

| Field | For | Inherited? | Example (RoboNova, left knee) |
|---|---|---|---|
| **Name** | Everything (the probe, the joint map, the moves) | From the outline, renamed if wanted | `left knee` |
| **Type** | servo, motor (ESC), stepper, wheel, sensor, controller, battery, other | From the outline | servo |
| **Channel or port** | What the controller calls it | No: typed, or found by the probe | 2 |
| **Attached to** | The part it hangs from (its parent), so the drawing becomes a tree | From the outline | `left hip pitch` |
| **Turns about** | The joint's axis: pitch, roll or yaw (the drawing's arrows), or drives (a wheel) | From the outline | pitch |
| **Range** | How far it turns, in degrees either side of centre, and which way is + | Half the servo model's travel, centred (narrow, as **Safety** below says): a guess until **Finds its limits** (stage 12) | −45 … +45 (then measured −5 … +130) |
| **Centre** | The controller's value for the joint's zero | The servo model's centre | 100 |
| **Length from its parent** | The model's link lengths (from the joint it hangs from: a part with two children has one length to each) | Scaled from the demo robot by the height in step 4 | 62 mm |
| **Part model** | Servo or motor model, for speed, torque and current | The demo robot's | HSR-8498HB |

On the drawing, each joint shows its **arc** (how far it turns, and which way is +), so the
picture says what the manual's page says and more: where each servo is, its number, and how it
moves. Sensors get a direction arrow (where they point) as well as a spot: that becomes their
frame for ROS ([0050](0050-ros2-hand-over-from-the-stages.md)).

**Mirror** copies a limb to the other side (left ↔ right, channels offset by a number the person
gives: the RoboNova's are +18 for the legs). **+ Add** drops a new part from a palette (servo,
motor, wheel, sensor, controller); **Delete** removes one and the parts hanging from it are asked
about.

### 3. Controller

Picked from the controllers the project knows (an add-on of type controller, 0048: MR-C3024,
ESP32, an Arduino with a servo shield, a flight controller, a G-code board), or **Other**: then
its channel count, its language (0041's dialect), and how it's talked to (0041's transport:
serial and its speed, Bluetooth, Wi-Fi). An unknown controller makes a robot that's drawn and
simulated, not yet connected: its Bring-up stage says so.

### 4. Size and weight

Height (or length, or span), and its mass, weighed or "weigh later". The demo robot's masses and
link lengths are scaled to these; each stays marked **a guess** until weighed or measured, and
measured values arrive through 0042's **Accept**, never typed over a measurement.

### 5. Check and create

A summary: the drawing, with what's the person's own and what's still the demo's guess, and what
each guess affects ("masses are guesses: the balance check and the physics are only
indicative"). **Create** calls the script beneath (0002), which writes the robot's folder:

| Written | From |
|---|---|
| `<Kind>/<Name>/robot.json` | Steps 1, 3, 4; its paths |
| `body.json` (new: the drawing, its parts, tree, axes, ranges, lengths, photo) | Step 2 |
| `wiring.json` (the probe's) | Step 2's names and channels |
| `joint_map.csv` | Step 2's joints and channels |
| The robot's URDF, as blocks (boxes and cylinders, the link lengths, the masses) | Steps 2 and 4: enough for the simulator, the balance check and ROS to start with. It's the one URDF the robot has, and it grows: each link's block is swapped for its real shape (a mesh) as CAD arrives, part by part, while the tree, axes and ranges always come from the drawing |
| The profile (the mapper's) | The demo robot's, scaled |
| `variants.json`, stock only, its stage notes on the shared stages | The demo robot's notes, statuses reset to none (0002: the stages come first) |
| `README.md` and `Proposals/README.md` | Templates |

Then the robot has a box in the Roost and a project page at stage 1 (Bring-up), whose Probe
action starts from the drawing.

### The page, designed (a draft for the maintainer, 2026-11-29)

**Agreed by the maintainer, 2026-11-29**, with the five suggested answers (the questions at the end). Step 0 stays out of the first version (it's still Discussing
on its own); the page works without it, and adds it in front later.

**Where it is.** A page of its own, `Software/Control-Room/addrobot.html` (with `js/addrobot.js`),
like Experiments: the drawing needs the room, and an address (`addrobot.html#humanoid`) can be
linked from anywhere. It's opened from the Roost's **＋ Add a robot** box: its panel (what's not in
the Roost yet, proposal 0052) gains **Start a new robot** at the top, and each kind's row a **Start
from this kind** beside *Its demo robot*. A robot's project page gains **＋ New robot from this
one** (a body change, Decision 0045: the script's `"made_from"`), which opens the page with step 1
already that robot and variant.

**How it looks.** A row of the steps across the top (*1 Kind · 2 Body · 3 Controller · 4 Size and
weight · 5 Check and create*), each ticked once visited, any of them clickable; **Back** and
**Next** under each. On a phone, the steps' row scrolls and each step is one column. Every value
is shown **grey while it's still the example's** and in colour once the person has changed it,
with a small *the example's* or *yours* beside it; **Reset** on a value puts the example's back.
What's been chosen is kept in the browser as an unsent draft (per viewer, so a reload doesn't lose
it; **Start again** clears it), never in the project until **Create**.

**What it says while it's filled in.** Each change is checked by the script itself, through
`serve.py` (`POST /api/addrobot` with `"check": true`: `addrobot.answers_problems` and the files
it would write, nothing written). Problems show under the step they belong to, in words ("the
folder `Humanoid/My-Biped/` already has a robot.json"), and the steps' row marks a step with one.
Next always works; only Create waits for none.

**Each step:**

| Step | What the person sees | What it sets (`addrobot.py`'s answers) |
|---|---|---|
| 1 Kind | The five kinds as tiles with their logos (*Other*, for the plane, shown greyed: *later, proposal 0002*). Then that kind's examples as cards, each with its variants: what it has (its servos, its add-ons, a thumbnail of its drawing), stock ticked. Then its **name** (the folder shown under it, `Humanoid/My-Biped/`, changeable) and a line about it | `kind`, `from`, `variant`, `name`, `folder`, `summary` (or `made_from`) |
| 2 Body | The drawing (`outlines.js`'s `drawBody`, as the Model tab draws it) beside a table of its parts, one row each: name, type, **channel** (a number, or *the probe finds it*), attached to, turns about (and *the other way*, the sign), range, length. Clicking a part in either selects it in both; a part's marker can be dragged on the drawing (its `at`). **+ Add** a part from a palette (servo, motor, wheel, sensor, controller, other) and **Delete** one (what hangs from it is asked about) | `body` (the whole drawing, sent only if changed) and `channels` |
| 3 Controller | The controllers the project knows (the controller add-ons and their ports), the example's chosen; or **Other** (its channel count and how the PC reaches it: serial and its speed); or **Unknown yet** (drawn and simulated, not yet connected) | `controller` |
| 4 Size and weight | Its height (a car's length, a hexapod's or quadcopter's span, an arm's reach), the example's beside it and what it scales by (×1.25); its weight, or **Weigh it later** (the example's scaled, shown) | `size_m`, `mass_g` |
| 5 Check and create | The drawing as it will be, each part grey or coloured; the files it will write (the script's own list); **what's still a guess** and what each affects (as the table above, by tier); then **Create** | (sends them all) |

**Create** sends the answers (`POST /api/addrobot`), which runs `addrobot.create` and answers with
the files written; the page then opens the new robot's project page, at stage 1. If it's refused
(a folder taken between the check and Create), nothing is written and the problem shows at step 5.

**On the hosted copy** (no `serve.py`, nothing can be written): the page works through step 4 the
same, checking in the page's own Python where it can (as the Model tab runs the simulator); step 5
offers **Download answers.json** with the line to run on a PC
(`.venv/Scripts/python.exe Software/addrobot.py answers.json`), in place of Create.

**What's built when** (each its own step under **The work**, settled once this is agreed):

1. **The route:** `addrobot.plan(answers, root)` (the files it would write and the problems,
   nothing written: `_plan` made public), `POST /api/addrobot` (`check`, or create), its
   `openapi.json` entry, tests in `test_addrobot.py` and `test_serve.py` (a temporary root).
2. **The page, steps 1, 3, 4 and 5,** with the example's drawing as it is (step 2 shows it and its
   channels only): already enough to add a second humanoid from an example. The Roost's buttons,
   the project page's ＋ New robot from this one, the hosted copy's download. `Product/Site-Map.md`
   (a new page), `Features.md`, the Glossary (**Add a robot**), the Control Room README.
3. **Step 2's editor:** the parts table, selecting, dragging, + Add and Delete, the sign; checked
   by `body.problems` on each change. Tests on its pure parts (`test_addrobot_page.mjs`: the
   answers from what's on the page, grey or yours, a deleted part's children).
4. **Mirror and a photo:** a limb copied to the other side (channels offset by a number given), a
   photo of the robot dropped in and the parts dragged onto it (into the robot's folder at Create);
   the same editor in the robot's ✎ dialog, for a robot already here (writing its drawing whole
   through `/api/body`, after a review and Accept, as the Measure dialog does).
5. **Step 0** (What is it), once its own section is agreed.

Nothing on the page moves a robot, so there's no Hazard Log line (the probe's use of the drawing,
which does, is its own step below).

**Questions for the maintainer** (each with a suggested answer; all five taken as suggested, 2026-11-29):

1. **A page of its own, or a dialog over the Roost?** Suggested: a page (the drawing needs the
   room; it can be linked to).
2. **Step 2 in the first version: show the example's drawing only, or edit it?** Suggested: show
   only (build step 2 above), so a second humanoid can be added soon; the editor next (step 3).
3. **The hosted copy: the download of answers.json, or no page at all there?** Suggested: the
   download (the page explains itself to someone trying it online).
4. **＋ New robot from this one on a project page** (a body change through the same page)?
   Suggested: yes, in the first version (the script already takes `made_from`).
5. **The draft kept in the browser** until Create or Start again? Suggested: yes, per viewer only.

### The side view, and a drawing for every variant (a draft for the maintainer, 2026-11-29)

**Agreed by the maintainer, 2026-11-29**, with the five suggested answers (the questions at the end), and built
the same day (**The work**).

**Where things stand.** No robot has a second view yet, and the Control Room has no outline of a humanoid
from the side to draw one on. Of the 11 variants with add-ons, 2 have a drawing of their own (the
RoboNova's Current, the example car's OK); the other 9 (the RoboNova's Gyros-head among them) fall back
to stock's, which hasn't got their add-ons' parts, so Sim readiness, the probe and the sign-off see the
wrong parts for them. And nothing checks that a variant's own drawing still says what its parent's does
for the parts they share.

**1. What a side view adds.** A drawing from the front says where each part is across and up; how far
forward or back it is, it can't (a knee ahead of the hip, a foot's toe, a sensor on the back). The side
view (`views.second`, `"from": "side"`, the front to the right: body.py already allows it) gives that:

- **The model in 3D:** `block_urdf.layout` takes a part's forward step from the side view (its across
  step still from the front, its height from the front), where now every forward step is 0; the match
  test then compares the forward places too. A part on the body with an `offset_mm` keeps it (it's
  exact).
- **The figure swings pitch:** in the Model tab's side view a pitch joint swings what hangs from it
  (`IN_PLANE`: side is pitch), where from the front it's only a dial.
- **One check, kept loose:** a part is above, below or level with its parent the same way in both views
  (a slip of a dragged marker shows up; exact heights would need the two drawings' scales to agree, which
  a drag can't promise).

It stays **optional** (the maintainer, 2026-11-24: front, with a side view optional): `check_all.py`
never asks for one. The demo humanoids get one, as the template a new humanoid starts with, on a new
outline (`humanoid-side` in `outlines.js`, its slots for each joint as the side shows it); the RoboNova's
when its photo from the side is taken (*the maintainer's*). The editor (part 3) gets a **Front / Side**
switch above the drawing; a part added appears on both, as now.

**2. A drawing for every variant.** Two ways:

- **(A) Composed when read** (suggested): a variant with no drawing of its own is its parent's drawing
  plus a part for each of its add-ons that brings one, placed at that add-on's mount (where the
  outline's slot for the mount is; `robot.json`'s `mounts_at` for its height), worked out by
  `body.load(rb, variant)`, never a file. A variant gets a file of its own only when its body says more
  than its add-ons (the RoboNova's Current, which carries the joint map's rows for its grip and dart
  launcher). So Gyros-head and the demo robots' OK and Good have drawings with no new files, and they
  follow their parent when it's measured.
- **(B) A full copy each, written:** a generator writes each variant's file from its parent and its
  add-ons, as **(A)** works it out, and `check_all.py` says when one is out of date. The same drawings,
  but 9 more files, each a generated file never edited by hand, and the Measure dialog writing into the
  parent then making them again.

The maintainer answered on 2026-11-24 *a drawing per variant, each a full copy*; **(A)** keeps that for
any variant whose body is its own and composes the rest, which is why it's a question here. Either
way an add-on says which parts it brings: `"parts"` in `addon.json`, each a part as `body.json` has
one, without `parent` or `at` (its mount gives both): a sonar `{"front sonar": {"type": "sensor",
"port": null, "points": "forward"}}`, a head `{"head pan": {"type": "servo", "channel": null, "axis":
"yaw", "range_deg": [-45, 45]}}`; checked by `addons.py`. Then `check_all.py` asks every variant for a
drawing (its own, or composed), and Sim readiness, the probe and the sign-off read the variant's.

**3. A copy that's drifted.** A variant's own drawing (a full copy) is checked against its parent's:
each part they share is the same, field for field, but a field this variant measured itself (its
`"measured"` names it, the Measure dialog writes it); otherwise `check_all.py` names the part and the
field: *"current's left knee: length_mm 56 here, 58 in stock's: measure it for both, or say it was
measured on this variant"*. Composed drawings can't drift.

**What's built when** (each its own step under **The work**, settled once this is agreed):

1. Add-ons' `"parts"`, checked by `addons.py`; every add-on that brings a part given them (the RoboNova's
   and the generic ones).
2. Every variant's drawing (**(A)** or **(B)**), `check_all.py` asking for one; the drift check.
3. The side outline and the demo humanoids' side views; `block_urdf` and the match test taking the
   forward step; the loose check; the editor's Front / Side switch.

**Questions for the maintainer** (each with a suggested answer; all five taken as suggested, 2026-11-29):

1. **What a side view adds:** the forward places in the model and the match test, pitch swinging in the
   Model tab, and the loose above-or-below check? Suggested: those three, and no more.
2. **Still optional,** the demo humanoids having one as the template? Suggested: yes.
3. **Variants' drawings: composed when read (A), or a generated full copy each (B)?** Suggested: (A).
4. **Add-ons say the parts they bring** (`"parts"` in `addon.json`, placed at their mount)? Suggested: yes.
5. **Drift:** a shared part the same as its parent's but a field this variant measured itself?
   Suggested: yes, as a failing check.

### What must be defined, and what's inherited

| Must be given (no robot without it) | Inherited, a guess until measured | Measured later, never typed |
|---|---|---|
| Name and kind | The outline and its parts | Each joint's real range (stage 12) |
| Each moving part's channel (or "find with the probe") | Axes, parents, link lengths (scaled) | Zero offsets (stage 4, Zero) |
| The controller, or "unknown yet" | Servo or motor model, so speed, torque, current | Step lengths and turns (stage 5, Calibrate) |
| Size, roughly | Masses (scaled) | What it draws (stage 3, Power) |
| | The profile, the moves, the stage notes | Masses (weighed) |

So the least a person must do is **pick a kind, name it, and say the channels**, and even the
channels can be left to the probe. Everything else starts as the demo robot's guess and is
replaced as the stages measure it.

### The probe uses the drawing

The probe's outline and the body diagram become the same thing: the probe reads `body.json`
when a robot has one (else the kind's outline, as today). A part found by the probe that isn't on
the drawing is offered to it; a part on the drawing that doesn't answer is marked. The probe's
jogs stay inside each joint's drawn range.

### How much is collected, typed, or harder: an estimate

Four tiers, by who does the work:

- **Collected:** inherited from the demo robot, or found by the probe or a later stage's Accept.
  Nothing to do but run the stage.
- **Easy to enter:** a pick, a number, a drag on the drawing, a ruler or a kitchen scale.
- **Guided:** the person does it on a small page, a step at a time: point, pick, try, compare
  ([0051](0051-the-hard-parts-made-simple.md)).
- **Still hard:** real skill or hours that no page removes (a CAD model).

An AI agent can fill in any guided page as a draft for the person to step through (0051). It's a
shortcut, never needed.

| What's needed | Known kind, known controller (a second humanoid) | New kind or new controller (the plane) |
|---|---|---|
| Name, kind, size | Easy | Easy |
| Parts on the drawing, their parents and axes | Collected (the outline) | Guided: **Jog and point** (the probe moves each channel, the person clicks where and which way) |
| Channels | Collected (the probe) or easy | Collected (the probe) or easy |
| Ranges, zero, step lengths | Collected (stages 4, 5, 12) | Collected (stages 4, 5, 12) |
| Link lengths, masses | Easy (ruler, scale), or scaled guesses | Easy |
| Servo or motor model: speed, torque, current | Collected (a model the project knows) | Easy: a **part card** of four or five numbers from its datasheet |
| The controller's link and dialect (0041) | Collected (a known controller) | Guided: the **command tester** (the nearest dialect, its commands filled in and tried) |
| Block URDF, profile, wiring, joint map, stage notes | Collected (generated) | Collected (generated) |
| A real 3D model | Still hard (CAD), optional | Still hard (CAD), optional |
| Its first moves (a walk, a turn, a pose) | Collected (the demo's, scaled), then tuned | Guided: the **pose maker and gait wizard**, tried in the physics; tuned at stage 6 |

**Roughly, by the number of things a robot needs:**

| | Collected | Easy to enter | Guided | Still hard |
|---|---|---|---|---|
| Known kind, known controller | ~70% | ~20% | ~10% (first moves tuned) | ~0% (a CAD model, if wanted) |
| New kind or new controller | ~40% | ~20% | ~35% (the drawing, the dialect, first moves) | ~5% (CAD; a truly odd controller) |

These are estimates, not measurements. By the **hours** spent, the guided tier counts for much
more than its share: in a new kind, the dialect and the first moves are most of the work. But it's
time spent trying the robot, not writing files. The page should show which tier each grey item is
in, so the person sees what's left before they start.

## The work

- [x] **The format:** `body.json` and its reader (`Software/body.py`), named in `robot.json`'s
  `"paths": "body"`; a `body.json` for each demo robot, checked by `check_all.py`.
- [ ] **The RoboNova's drawing,** in three parts:
  - [x] **What it holds** (settled with the maintainer, 2026-11-24): **channel 15 is the dart
    launcher's aim** (the right grip's servo, which swings the launcher), as `joint_map.csv` has it:
    `wiring.json` is fixed to match, and is the **current** variant's (the grip on the left hand, the
    launcher on the right; its trigger, channel 16, left out so the probe never jogs it). **A
    drawing per variant, each a full copy:** the stock variant's is the file in `robot.json`'s
    `"paths": "body"`; each other variant names its own in `variants.json` (`"body":
    "body-current.json"`). **The joint map's columns are held as the CSV has them:** a part's
    `"joint_map": {"joint", "model_deg_at_100", "direction", "confidence", "source"}`.
  - [x] **Write it:** the RoboNova's drawings for its **stock** and **current** variants, on the
    humanoid outline (each part at the outline's spot for it; the dart launcher's aim at the right
    grip's), with `body.py` taking the two additions above: a variant's `"body"` (read by a new
    `body.load(rb, variant)`, and allowed in `variants.json` by `robots.py`'s `VARIANT_KEYS`) and the
    part field `"joint_map"` (with `body.joint_map(b)`: its rows, in channel order, as
    `joint_map.csv` has them). Stock is the 16 servos (channels 0-4, 6-8, 12-14, 18-22) and no
    sensors; current adds the left grip (9), the dart launcher's aim (15) and the chest sensor (AD3),
    each part with its `joint_map` from the CSV. Ranges narrow (±45, as every drawing). The other
    variant (`gyros-head`, since 2026-11-27) gets its own in the last step.
    *Settled.* Touches: `Humanoid/RoboNova1/body.json`, `Humanoid/RoboNova1/body-current.json`,
    `Humanoid/RoboNova1/robot.json` (`"paths": "body"`), `Humanoid/RoboNova1/variants.json`
    (`"body"` on current only), `Humanoid/RoboNova1/README.md`, `Software/body.py`,
    `Software/robots.py` (`VARIANT_KEYS` only), `Software/test_body.py`,
    `Development/check_all.py` (`check_bodies`: each variant's drawing checked as stock's is, and
    the current variant's against the robot's `wiring.json` and `joint_map.csv`).
    Done when: `check_all.py` passes, and a test in `test_body.py` shows the current variant's
    drawing gives `Humanoid/RoboNova1/Software/Robot-Probe/wiring.json` exactly and
    `body.joint_map()` gives every row of `joint_map.csv` exactly (its columns compared as text).
    Done 2026-11-24 by the settled-step agent, checked: its own test passes (32 of 32). `check_all.py`
    fails on two things this step didn't cause: the saved simulation results (stale before it), and
    `test_robots.py`'s check that `js/stages.js` agrees with `robots.py` (a stage the main variant
    redoes keeps its parent's title in Python, not in the browser; seen now because the RoboNova's
    main variant is `current`, a big change).
  - [ ] **A photo of the robot** for its main view (the manual's page is Hitec's: not in the
    project's files). *The maintainer's.*
- [ ] **The script** (0002's), in two parts:
  - [x] **What it takes and what it writes** (settled 2026-11-24, with the maintainer: a new robot
    starts with its **stock variant only**, Decision 0040):
    - **The answers** (a dict, or a JSON file on the command line), one per step of the page:
      `{"kind": "humanoid", "name": "My Biped", "folder": "My-Biped", "summary": "...",
      "channels": {"left knee": 2, "head pan": null}, "body": {...}, "controller": {"name":
      "MR-C3024", "channels": 24, "link": "serial 9600"}, "size_m": 0.40, "mass_g": 2000}`.
      Only `kind` and `name` are needed. `folder` defaults to the name with each run of
      characters that aren't letters or digits made a dash (`My-Biped`). `body` is a whole
      `body.json` (the page's drawing), else the demo robot's, scaled. `channels` sets parts'
      channels or ports on that drawing (null: find with the probe). `controller` left out is
      "unknown yet". `size_m` left out is the demo's; `mass_g` left out is the demo's, scaled.
    - **Where:** the kind's folder (`humanoid` Humanoid/, `arm` Arm/, `car` Car/, `hexapod`
      Hexapod/, `quadcopter` Flying/), then `folder`. Refused if it holds a `robot.json`; a folder
      without one (`Hexapod/Spider/`) is filled, but **no file that's there is overwritten**: a
      clash refuses the whole robot, naming the files, and nothing is written.
    - **Its demo robot:** the robot with `"example": true` and that kind.
    - **Scaled:** `s = size_m / the demo's size`: a humanoid's height (`height_m`), a car's length,
      a hexapod's or quadcopter's span (each twice `radius_m`), an arm's reach (0.35 m, its robot.json's
      "about"). Refused outside 0.2-5 (a slip of the units). Times `s`: the profile's `radius_m`,
      `height_m`, `step_m`, `flight_m`, every `sensor_height_m`, and each move's `dx`, `dy`, `sx`; the
      drawing's `length_mm` (rounded to whole mm). Not scaled: turns (`dth`, `sth`), times, ranges.
      The mass, if not given: the demo's `mass_g` times `s` cubed, rounded to 10 g.
    - **Written** (each file's `"about"` saying where it came from and that its numbers are guesses
      until measured):
      | File | What |
      |---|---|
      | `robot.json` | `name`, `kind`, `summary` (given, else "a <kind>, made from the demo robot"), `about`, `controller` (one line: name, channels, link; or "unknown yet: drawn and simulated, not yet connected"), `paths` (`variants`, `profile`, `wiring`, `body`; an arm's `arm_moves` too), an arm's `"arm"` section copied. No `"example"` |
      | `<folder in lower case>.json` | The demo's profile, scaled, its `name` the robot's. Refused if another robot or `Software/Mapping/robots/` has a profile of that file name |
      | `body.json` | The drawing, scaled and with the channels set; checked with `body.problems` before anything is written |
      | `wiring.json` | `body.wiring()` of it, with an `"about"` |
      | `variants.json` | `about`, `mass_g`, `main: "stock"`, and stock only: the demo's stock with its add-ons, each note keeping `how`, `program`, `move`, `script` and nothing else (no status, date or note: every stage not started). Laid out by `robots.dumps` |
      | `moves.json` | An arm's: the demo's copied |
      | `README.md` | What it is, the table of its files (as the demo's), its status: every stage not started |
      | `Proposals/README.md` | Its proposals, none yet: the heading, the paragraph and the empty **Next** table, as the Baja King's |
    - **Then:** `Software/Mapping/robots/index.json` written again (`profiles.write_index(root)`),
      and, when `root` is the repository, `README.md`'s robot table (`make_robot_table.py`).
    - **Not written:** a `joint_map.csv` (only the RoboNova has one; a new robot's comes with its
      URDF, the next step) and anything in `Third-Party/` or `Private/`.
  - [x] **Write it:** `Software/addrobot.py`: `answers_problems(answers, root)` (what's wrong, before
    anything is written), `create(answers, root=ROOT)` (writes the folder as above, returns the
    files written), and a command line: `python Software/addrobot.py answers.json` (or `--kind`,
    `--name`, `--size`, `--mass`), printing what it wrote. Standard library only, paths from `root`.
    *Settled.* Touches: `Software/addrobot.py`, `Software/test_addrobot.py`,
    `Development/check_all.py` (`TESTS` only), `Software/README.md` (its row).
    Done when: `check_all.py` passes, and `test_addrobot.py` (working in a temporary folder: a
    copy of `Software/stages.json`, `Software/Addons/` and the five demo robot folders, never the
    repository) shows: from each demo robot with nothing changed (only `kind` and `name`), a robot
    whose variants pass `robots.problems`, whose drawing passes `body.problems` and gives its
    `wiring.json` exactly, and whose profile loads (`rnmap.profile.Profile`); every note not
    started; at `size_m` twice the demo's, the profile's sizes and the drawing's lengths doubled,
    turns and times unchanged, the mass eight times; a `channels` change in the drawing and the
    wiring; and refused, writing nothing: a folder with a `robot.json`, a file already there, a
    profile name taken, an unknown kind, a size outside 0.2-5, a drawing with a problem. (A
    `robots.Robot` for the temporary folder is made with `Robot.__new__`, setting `name`, `dir` and
    `data`, as `with_file` does.)
    Done 2026-11-24 by the settled-step agent, checked: `test_addrobot.py` 45 of 45, `check_all.py`
    failing only on the saved simulation results, as before it. PC-tested; never run on the
    repository itself yet. Its size limit is on the scale (`s`), as above.
- [ ] **The URDF from the drawing:** blocks at first (**the blocks built 2026-11-28** for a robot drawn from
  the front, `Software/Simulation/urdf/block_urdf.py`, proposal 0086), each link's block swapped for a mesh when one
  exists; the RoboNova's OpenSCAD model (`generate_urdf.py`) supplies its meshes this way. Settled 2026-11-29 with
  the maintainer: **a mesh finds its link by servo channel** (the body by being the root), never by name (the
  model's `L_thigh` is the drawing's `left hip pitch`); **the RoboNova switches only after a match test**: its
  URDF comes from its drawing once the drawing's joints agree with the model's to within a few mm and turn the
  same way; **a part on the body may say exactly where it is** (`offset_mm`, winning over the sketch's
  direction); **an axis may be signed** (`-pitch`); the elbows (pitch in the drawing, roll in the model) **checked at
  stage 2's sign-off**, on the robot. In parts:
  - [x] **The format, the meshes and the match test.** Done 2026-11-29 (PC-tested): `body.py` takes
    `offset_mm` ([x, y, z] mm in the robot's frame, only on a part on the body, agreeing with its `length_mm`
    to 1 mm) and a signed axis (`axis_of()`: `-pitch`, `-roll`, `-yaw`, `-grips`); `block_urdf.py` places a
    part by its offset, turns a signed joint the other way, puts a model's meshes on the drawing's links by
    channel (`model_meshes()`, `make(..., meshes=, out_dir=)`; the weights stay the drawing's), and
    `match(drawing, model_urdf)` compares each joint's place (the two lined up by their joints' average) and
    axis. The RoboNova's two drawings gained the hips' and shoulders' offsets (the manual p.10 numbers their
    notes already gave: the sketch had put the shoulders 70 mm too far out) and the model's signs on seven
    joints (the knees, the right hip and ankle rolls, the right shoulder roll, the left grip, the dart
    launcher's aim). Now every joint is within 0.5 mm of the model, and all but the elbows turn its way. The
    Control Room's figure swings a signed joint the other way (`outlines.js`), and the sign-off names it. Every
    robot's drawing (front, side and above) makes a URDF MuJoCo loads. `test_block_urdf.py` 14, `test_body.py` 86.
  - [ ] **The RoboNova from its drawing:** once stage 2's sign-off settles the elbows (pitch or roll, on the
    robot: *the maintainer's*), its URDF made by `block_urdf.py` with the model's meshes, the match test in
    `check_all.py` holding it there; its physics results stale once (Start).
  - The kinds' own parts (a car's wheels turning round, a quadcopter's free body and rotors, a spider's
    feet, the arm's fixed base) are their proposals', 0082 to 0085: the drawings seen from above and the
    side already give URDFs that load.
- [ ] **The Add a robot page** (`addrobot.html`), opened from the Roost's ＋ box; the drawing in the
  robot ✎ dialog; `../../Product/Site-Map.md` and `Features.md`. Its first step asks the kind, then
  **which example and which of its variants** (stock chosen; each shown with what it has: its servos,
  its add-ons), and passes them as the script's `"from"` and `"variant"`. *Needs judgement* (the page's design).
  Designed 2026-11-29 (**The page, designed**, above), agreed the same day with the suggested answers, in five
  parts:
  - [x] **1. The route:** `addrobot.plan()`, `POST /api/addrobot` (check or create), its `openapi.json` entry, tests. Done
    2026-11-29 (PC-tested): `plan()` also gives the size it starts from, the scale and the weight (step 4 shows them);
    `test_serve.py`'s Add a robot checks (a temporary copy: a check writes nothing, Create writes what it listed, the same name
    again refused).
  - [x] **2. The page, steps 1, 3, 4 and 5** with the example's drawing shown as it is; the Roost's and the
    project page's buttons; the hosted copy's answers.json; the Site map, Features, the Glossary, the README. Done
    2026-11-29 (PC-tested, browser-checked: a humanoid from its example, every step drawn, the check's folder and files;
    a robot made from the RoboNova's Current; the Roost's six links; a phone's width). Not done: on the hosted copy the page
    checks only the name, kind and size itself (not the script in the page's Python, as the design said); its download
    wasn't tried in the browser. Create wasn't pressed in the browser (it would write into the project): `test_serve.py`
    covers it. `test_addrobot_page.mjs` 11 (which step a problem is under; the answers sent).
  - [x] **3. Step 2's editor.** Done 2026-11-29 (PC-tested, browser-checked): `js/bodyedit.js` (the pure parts:
    whose each part is, rename, take off with or keeping what hangs from it, add, move, the drawing sent scaled;
    `test_bodyedit.mjs` 17) and step 2 on the page: a part picked on the drawing or in the list, dragged on the main view,
    its fields changed in a panel, + Add and Take off, *Back to the drawing it started with*; a different kind, example or
    variant asks before starting the drawing again. The drawing is kept unscaled and sent with each length not typed scaled
    to its size (the script takes a given drawing as it is); `addrobot.scale_body` now scales an `offset_mm` too (a robot
    made from the RoboNova at another size failed its drawing's check before). On the hosted copy a changed drawing with a
    size is refused (its lengths can only be scaled on the PC). `test_serve.py`: a robot created with its drawing changed.
  - [x] **4. Mirror and a photo;** the same editor in the robot's ✎ dialog. Done 2026-11-29 (PC-tested, browser-checked):
    **Mirror** (`bodyedit.mirror`: a limb and what hangs from it, named for the other side, drawn across the body, an offset's
    x and a roll or yaw turned round, channels moved by a number given or left for the probe; refused when a name says no side
    or the other side is drawn); **a photo** (made smaller in the page to 1200 pixels, written at Create as `photo-front.jpg`
    and named on the main view: `addrobot.py`'s `photo` answer, a JPEG or PNG of 3 MB at most, its name and kind checked; the
    page says it's published with the project); **a robot's own drawing** changed with the same editor (`addrobot.html?edit=`,
    from the ✎ dialog's *Change its drawing…*), reviewed (`POST /api/body?whole=1&dry=1`: the parts added, changed and taken
    off) and saved whole, checked with all its drawings, its wiring and joint map (`body.robot_problems`, which `check_all.py`
    now uses too). On the way: `body.dumps` writes a drawing one part to a line (every drawing here round-trips exactly), and
    `addrobot.py` now writes a new robot's that way (it was indented over many lines, which the Measure dialog couldn't
    rewrite); a robot made from another with no variant named starts from that robot's main variant's drawing (the page
    passed the words "its main one" as the variant). Browser-checked: the RoboNova's Current changed and reviewed (not
    saved: its file untouched), a channel its wiring hasn't got refused, the example humanoid's arm taken off and mirrored
    back (channels 6 to 8 again), a 2400 × 1800 photo made 1200 × 900 and listed among the files. Tests:
    `test_bodyedit.mjs` 23, `test_addrobot.py` 67 (the photo), `test_serve.py` 93 (a drawing saved: unchanged, changed, refused).
  - [ ] **5. Step 0,** once its section is agreed.
- [ ] **The probe reads the drawing:** parts offered and marked, jogs inside each drawn range;
  the line in `../Hazard-Log.md` first. *Needs judgement*, never settled: it moves the robot. Its
  hazard line is reviewed by *the maintainer*.
- [x] **The side view,** and a drawing for every variant (the demo robots' ok and good;
  the RoboNova's gyros-head), then `check_all.py` asking for one. *Needs judgement:*
  what a second view adds to the checks, and how a copy that's drifted from its parent is caught.
  Designed 2026-11-29 (**The side view, and a drawing for every variant**, above), agreed the same day with the
  suggested answers, and built in three parts (PC-tested, browser-checked):
  - [x] **Add-ons' parts:** `"parts"` in the add-on format (`addons.parts()`: once or per item, a name taking an item's
    setting, joints on the add-on's channels in order, sensors pointing their way, `"on"` and `"when"`; `parts_problems`),
    given to the generic distance, touch, scanner and grip and the RoboNova's grip, dart launcher's aim, scanning head and
    as-found electronics (only its MaxSonar: the chest sensor on port 3). Not the gyro (the robot's balance, not a sensor
    the probe reads), nor the add-ons on I2C, serial or power. `mounts.json`'s `"drawn"`: each kind's mounts, the part each
    hangs from and its spot, front and side. `test_robots.py` 144.
  - [x] **Every variant's drawing, and drift:** `body.drawing(rb, variant)` (its own file, else composed from the drawing
    it was made from: less the parts of add-ons it hasn't got, with those of add-ons it has; a composed part names no mount,
    its add-on fills it); `robot_problems` checks every variant's, and a full copy against its parent (`drift_problems`: the
    same but a field measured on that variant; a part re-hung on an add-on's part, as the example car's front sensor on its
    scanner, is a change); the readers (`robots.py`'s channels and mounts, `addrobot.py`'s starting drawing) and the pages
    (`GET /api/body`, `variantDrawing()` in `js/util.js`: the Model tab, the project page, the Add a robot page; without
    `serve.py` the files as before). The RoboNova's Gyros-head now has its parts (the head pan on 10, the left grip on 9,
    the chest sensor), the demo robots' Ok and Good theirs. Changing a Current-only field of a part stock has is now refused as
    drift (`test_serve.py` 94, `test_body.py` 93).
  - [x] **The side view:** the `humanoid-side` outline (`outlines.js`), allowed as a humanoid's view; the demo humanoids'
    drawings given one (every joint straight above the next, as their zero pose; the chest sensor ahead), their block URDFs made
    again (the torso's centre of mass 0.4 mm forward, nothing else); `block_urdf.layout` takes a forward step from a side view;
    `updown_problems` (a part above, below or level with its parent the same way on a front and a side view); the editor's
    **Front / Side** switch, dragging on the view shown. `test_block_urdf.py` 16. The RoboNova's side view waits for its photo
    from the side (*the maintainer's*).
- [ ] **What it is, and its add-ons** (section 0, added 2026-11-28): *Discussing* within this
  proposal, not to be built until the maintainer agrees it (its open questions answered
  2026-11-28). Then, in order: `"origin"` in `robot.json` (allowed by `robots.py`, taken by
  `addrobot.py` as an answer, written to the robot's README); the page's step 0; the skill that
  drafts the add-ons and, when asked, searches for more (into `Addons/drafts.json`, never an
  `Addons/<Folder>/` until kept); the **Keep** list on step 5 and the robot's Add-ons list; a kept
  add-on's drafted numbers flagged on any variant that uses it (Sim only). Tried first on
  robots already here: the RoboNova's drafted list compared with its own `Addons/`, which says how
  much the agent finds and how much it gets wrong. *Needs judgement.*
- Later: importing a URDF; then 0002's plane, from scratch.

**Marked 2026-11-24** (proposal 0053): one part settled after the first step, once the question
before it was answered. Most of this proposal is design still to do while building; the
steps become settled as each is worked out.

## Why it's worth it

It's the mission's promise, *any robot, in the same software* (`../../Mission/README.md`), made a
page anyone can use. It answers 0002's open question (which facts are typed). The drawing is the
one place a robot's body is described, so the wiring, the joint map, the model and ROS's frames
stop being four files that can disagree. It films well: the series 3 spider being drawn on its
own photo.

## What it would change

- **Shared or a robot's?** Shared: the page (`Software/Control-Room/addrobot.html` and its js),
  the drawing (grown from `outlines.js`, which the probe and the ✎ dialog share), the
  `body.json` format and its reader (`Software/body.py`), the block URDF maker, and 0002's script.
  A robot's: its `body.json`, photo and the files written from them, in its folder, named in
  `robot.json` `"paths": "body"`.
- The Roost's empty box opens the page, not the proposal. New page: `../../Product/Site-Map.md`.
  The robot ✎ dialog gets the same drawing, to change a robot later.
- **The demo robots** each get a `body.json` (they're the templates), checked by `check_all.py`:
  every part named in `wiring.json` is on the drawing, every joint has an axis, a parent and a range.
- **The RoboNova** gets a `body.json` too, as the test of the format: drawn on its own photo, it
  must give the same wiring and joint map it has now. Its OpenSCAD model (`generate_urdf.py`)
  then supplies the meshes into the tree from its drawing, rather than making a URDF of its own.
- **Every variant gets its own drawing**, a full copy: stock's is the file `robot.json` names, each
  other variant names its own in `variants.json` (`"body"`).
- Decisions to read first: 0026 (kinds as folders), 0033 (stages and variants), 0035 (demo
  robots marked robot-tested), 0025 (keys kept as they were).
- **Safety:** a drawn range is a guess, and the probe jogs within it. Ranges start **narrow**
  (half the servo's travel), are widened only by Finds its limits, and a new robot's first jogs are
  small steps with the robot held or on a stand. A motor or ESC is never jogged from the drawing
  with wheels or props on (as the probe's quadcopter outline already warns). A new line in
  `../Hazard-Log.md` for jogging a robot from a guessed range.
- A user's photo of their robot is their own; a photo traced in the project's docs needs its
  licence in `../../THIRD-PARTY.md` (the manual's page is Hitec's: shown from `Third-Party/` only).

## How we'd know it works

- PC-tested: the script makes a robot from each demo robot's `body.json` with nothing changed,
  and the result passes `check_all.py`; the RoboNova's drawing gives its current `wiring.json` and
  `joint_map.csv` exactly; a drawn hexapod with 2-joint legs gives a URDF that loads and a profile
  the simulator runs.
- Simulated: a robot made on the page walks in the simulator on its first day, with its guesses.
- Robot-tested: the spider (series 3) is added with the page alone, and its probe run starts
  from the drawing.

## Other ways

- **A form of questions with no drawing** (0002's first idea): fine for the controller and the
  size, poor for a body. People think of a robot as a picture with numbers on it.
- **Draw it in 3D** (place joints in a 3D view): truer, but much harder to use and to build; the
  2D drawing with axes and lengths gives enough for a block URDF, and the real 3D model comes from
  CAD when there is one.
- **Import a URDF** (a robot that already has one, from its maker or from ROS): worth adding as a
  way in, beside the drawing, since a URDF has the tree, the axes and the limits. Not instead of
  it: most home robots don't come with one. **Later**, not in the first version: once `body.json`
  has settled, since an import maps a URDF onto it.
- **Doing nothing:** every new robot is copied by hand, by someone who knows the project.

## Open questions

None left. Section 0's answered 2026-11-28, the rest 2026-11-24:

- ~~Where does the drafted list wait before it's kept?~~ In a file in the robot's folder,
  `Addons/drafts.json`, in git: it survives between sessions, a review shows in a diff, and
  **Search for more** adds to it.
- ~~Does Search for more run only when asked, or offer itself?~~ Only when the person asks; the
  list shows when it last ran. No outside search the person didn't start.
- ~~Can a kept add-on with drafted numbers go in a variant?~~ Yes, marked: Sim only, its drafted
  numbers flagged on the variant and on its results, as a generic *part not chosen* is today.

- ~~One view or two?~~ Front, with a side view optional.
- ~~A body change: a variant's own drawing, or add-ons on stock?~~ Its own drawing, for every
  variant (a full copy each).
- ~~Does the block URDF stay once a real model exists?~~ It *becomes* the real model: one URDF,
  its blocks swapped for meshes as CAD arrives.
- ~~Import a URDF in the first version?~~ Later.

## Discussion

- 2026-11-24, the maintainer: asked for a way to add a robot through the Control Room: how much is
  defined and how much inherited from a generic example, with a basic breakdown of robot types the
  person takes and draws on (servos, motors, controllers, wheels), like the probe's drawing and the
  RoboNova manual's page of servo locations and how far they move.
- 2026-11-24, Claude: written as above, as the page for [0002](0002-add-a-robot-step-by-step.md);
  its frames are what [0050](0050-ros2-hand-over-from-the-stages.md) needs for ROS.
- 2026-11-24, the maintainer: asked for estimates of how much is collected or easily entered, against
  what needs more from the person or an AI agent plugin. Added above, as estimates.
- 2026-11-24, the maintainer: the AI agent's tier gets a proposal of its own, shared with
  0050: [0051](0051-the-hard-parts-made-simple.md).
- 2026-11-24, the maintainer, on the open questions: a front view with a side view optional; a
  variant whose body changes gets its own drawing; the block URDF isn't a second model but the
  start of the real one, its blocks swapped for meshes (the RoboNova's OpenSCAD model included);
  URDF import later. This proposal overrules 0002 where they differ (the page opens from the
  Roost's ＋ box). Still Discussing.
- 2026-11-24, the maintainer: **Accepted**, with 0002, in the order under **The work**. Decision
  [0039](../Decisions/0039-one-body-drawing-one-growing-urdf.md) records the drawing as the one
  description of a robot's body, and its one URDF.
- 2026-11-24, Claude: step 1 built (`Software/body.py`, `test_body.py`, a `body.json` for each demo
  robot, the *Body diagrams* check). Settled while building, for the maintainer to look at: the
  views are **main** (the outline's own: a humanoid from the front, an arm from the side, a car,
  quadcopter or hexapod from above) and an optional **second**, each saying where it's seen
  **from**, since "front" was wrong for the outlines drawn from above; a gripper's axis is
  **grips**; a range starts at **half** the servo's travel (±45 for 180°, as **Safety** says: the
  table's example said ±90, now fixed); the length is **from the part's parent** (well defined in a
  tree, where "to the next joint" isn't for a part with two children); the body itself is a part
  (type **body**, the tree's root).
- 2026-11-24, the maintainer, settling the RoboNova's drawing: channel 15 is the dart launcher's aim
  (`wiring.json` fixed); **a drawing per variant, each a full copy** (which drops the exception
  Claude had added, a small add-on on the stock drawing: the maintainer's answer had been a
  variant's own drawing); the joint map's columns kept as the CSV has them. Writing the drawing is
  now settled.
- 2026-11-24, the maintainer: a new robot starts with its **stock variant only** (as above), which
  partly changes Decision 0036 (every robot but the RoboNova with stock, simple, middle and good):
  Decision [0040](../Decisions/0040-a-new-robot-starts-with-stock.md). Claude then settled what the
  script takes and writes (**The work**), so writing it is a settled step.
- 2026-11-28, the maintainer: a type different enough is **an example of its own**, not a variant (the
  18-servo humanoid, `Humanoid/Example-Humanoid-18/`), and a real robot is built from **a specific
  variant of a specific example** (usually stock), inheriting everything it has; the stages from Get
  it working on then give the exact numbers its simulation and ROS 2 files need (0054). Claude added
  `"from"` and `"variant"` to the script (tested); the page asking for them is in **The work** (the
  Add a robot page step). Section 1 changed to match.
- 2026-11-28, the maintainer: the page should ask **what the robot is**, and whether it's from a
  project or a product, so an AI agent can fill in the add-ons available for it and search for more.
- 2026-11-28, Claude: written as section 0 (product, kit, project or own design; `"origin"` in
  `robot.json`; the agent's draft list, kept one by one; **Search for more**), with its step in
  **The work** marked Discussing and three open questions. The agent is 0051's shortcut: the page
  works without it.
- 2026-11-29, Claude: the URDF step's first part built with the maintainer's answers (meshes by channel, the
  RoboNova switching only after the match test, `offset_mm`, signed axes, the elbows to stage 2); then the Add a
  robot page designed, at the maintainer's request (**The page, designed**), with five questions.
- 2026-11-29, the maintainer: the page's design agreed, all five questions as suggested (a page of its own;
  the example's drawing shown only, the editor next; the hosted copy's download; ＋ New robot from this one in
  the first version; the draft kept in the browser).
- 2026-11-29, Claude: parts 1 to 4 of the page built; then the side view designed at the maintainer's request
  (**The side view, and a drawing for every variant**), with five questions. Found while drafting it: 9 of the
  11 variants with add-ons have no drawing of their own and fall back to stock's, which hasn't got their parts.
- 2026-11-29, the maintainer: the side view's design agreed, all five questions as suggested (forward places, pitch swinging and
  a loose check; optional, the demo humanoids having one; variants' drawings composed; add-ons saying their parts; drift a
  failing check). Built the same day.
- 2026-11-28, the maintainer, on section 0's questions: drafts wait in `Addons/drafts.json`, in
  git; **Search for more** runs only when asked; a kept add-on with drafted numbers may go in a
  variant, Sim only and flagged. Still Discussing until agreed.
