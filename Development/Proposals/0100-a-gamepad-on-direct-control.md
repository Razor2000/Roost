# 0100: A gamepad on Direct control

| | |
|---|---|
| **Status** | In progress (accepted by the maintainer 2026-12-01; steps 1 to 6 done the same day, PC-tested; the Picade's button names and step 7, the real pad and the robot, are the maintainer's) |
| **Opened** | 2026-12-01 |
| **Robots** | Any (first the RoboNova and the demo robots) |
| **Area** | Control Room: Control's Drive part under a robot ([0055](0055-one-page-to-connect-probe-and-drive.md), built 2026-12-01; it was the Direct control page) |
| **Issue** | (none yet) |

## The problem

Direct control drives a robot one move at a time with the page's buttons or the keyboard
(`js/link.js`: each move's one-letter `code` is also its key; Esc is ALL OFF). That's fine for
trying a move, but awkward for driving a robot round a room or filming it: eyes on the robot,
hands on a laptop keyboard, and a walk held by pressing a key again and again. A USB gamepad
(the maintainer has a Picade Player X: an arcade stick and buttons, a plain HID game controller,
USB `16D0:0EC4`) is the natural thing to hold, and browsers can already read one with no driver
and no download (the Gamepad API, in Chrome, Edge, Firefox and Safari).

The RoboNova's `Owner-Safe-Start.bas` already takes the Hitec Bluetooth gamepad's codes on the
robot (`Software/Control-Room/README.md`, *The robot side*); this is the other way round: a pad on
the PC, through the Control Room's link, for any robot and any program the link talks to.

## The idea

On Direct control, while connected, **a gamepad plugged into the PC drives the robot**, as the
move buttons do:

1. **Found when pressed.** Browsers only show a pad after one of its buttons is pressed with the
   page open; the page then shows it in the card's header (its name, a dot lit while a button is
   held) and a **Gamepad…** button.
2. **Its stick (or d-pad) walks and turns, its buttons are moves.** The defaults come from the
   robot's moves: up and down are the moves with the forward and back directions, left and right
   the turns (or side steps: open question 3), and the buttons the rest of the move pad in order.
   One button is always **ALL OFF**, as Esc is, and can't be given anything else.
3. **Held means again, not faster.** A held direction sends its move again only when the robot
   says the last one is done (the reply the pad's buttons already wait for), never on a timer, so
   a held stick can't queue moves faster than the robot makes them. Letting go sends nothing more;
   the move in progress finishes (only ALL OFF stops one part-way).
4. **The Gamepad… dialog** shows the pad live (the stick's direction, each button lit as it's
   pressed: the test page's view, below) beside the robot's moves: press a button, pick its move.
   Kept per robot (open question 1) and per pad (by the name the browser gives it), with **Reset**
   to the defaults.
5. **Safe when it goes.** A pad unplugged, or the page hidden (browsers stop reading pads in a
   background tab), while a direction is held: nothing more is sent, and the page says so. Whether
   it should also send ALL OFF is open question 2.

**A gamepad test page in the app, for any pad and no robot.** Before a pad drives anything, the
user checks it works: **Gamepad test** (`gamepad-test.html`, in the Control Room since 2026-12-01,
not linked yet) shows every pad the browser finds, its stick in eight directions (each marked once
seen), each button by number with a count of presses, each axis, and a log; it reads a d-pad, the
first two axes, or a POV hat reported as one axis (as some pads report on Windows). It needs no
robot, no link and no server, and sends nothing. This proposal puts it in the app:

- **Where it opens:** a page of its own with this PC's other hardware (beside Machine: open
  question 6), and from Direct control: the pad's dot and the Gamepad… dialog's *Test the pad…*.
- **Before the first drive:** the first time a pad is found on Direct control, the page offers the
  test first. The pad doesn't drive the robot until the test (or the dialog) has seen its four
  directions and the button set as ALL OFF, so a pad whose stop button doesn't reach the computer
  is never the one in the user's hand. Seen once per pad, kept in the browser.
- **The same view twice:** the dialog's live view is the test page's drawing, one file
  (`js/gamepad.js`), not a copy.

## Why it's worth it

- Driving a robot round a room, and filming it (the mission's videos, `../../Mission/`), with
  eyes on the robot and a thing made to be held.
- The stages that drive a robot by hand (Use it: dance, route; first runs before mapping) get a
  better way to do it, for every robot the Control Room can talk to, with no change on the robot.
- A held stick is how people expect to drive anything; it also makes a long walk one action, not
  twenty key presses.

## What it would change

- **Shared or a robot's?** The pad reading, the defaults and the dialog are in `Software/`
  (`Software/Control-Room/js/gamepad.js`, new). A robot's own button choices, if kept in its folder,
  are a file its `robot.json` names (open question 1), so a robot made from an example inherits
  them, as it does the rest of the example.
- `index.html` (the Direct control card's header, the dialog), `js/link.js` (sending a move is
  already `command(code)`; the pad calls the same function, and ALL OFF the same `allOff()`),
  `README.md`, `Product/Features.md` (Direct control's row), `Product/Site-Map.md` (the new dialog),
  `Development/Glossary.md` (gamepad, if it's a new word there).
- **0055** turns Direct control into Control; the pad goes with the move pad into its work area.
  **0080**'s *What it can do* card lists the moves; the pad's defaults come from the same list.
- **Safety:** no new hardware on the robot, but a new way to make it move, and one that can be held.
  `../Hazard-Log.md` M5 (*No way to stop it*) gains the pad's ALL OFF button, and a new row for a
  held stick (the risk: a move sent again while nobody is watching the screen; the answer: only
  after the robot's reply, nothing when the pad goes or the page is hidden). A flying robot's stop
  stays LAND (Q2).

## How we'd know it works

- **PC-tested:** a test (`test_gamepad.mjs`) with a made-up pad (`navigator.getGamepads` replaced):
  the defaults from a robot's moves, a held direction sending again only after a reply, the ALL OFF
  button, nothing sent after the pad goes; with the demo robot, the pad driving it on the map.
- **With the real pad on the PC:** the Picade's stick and every button seen on the test page,
  then by the dialog (the maintainer).
- **The test page:** `test_gamepad.mjs` also feeds it made-up pads (a d-pad, two axes, a hat
  axis) and checks the direction it draws for each.
- **Robot-tested:** the RoboNova walked and turned with the pad, and stopped by its ALL OFF button
  (the maintainer).

## Other ways

- **The pad as a keyboard** (a tool that turns buttons into key presses, or a pad set to send keys):
  works today with no change, but needs a download, can't hold a direction safely (key repeat is
  a timer) and can't put ALL OFF on a button that can't be changed.
- **The pad read by Python** (`serve.py`, a library such as pygame): another dependency and a path
  the hosted copy can't use; the browser already reads pads.
- **A gamepad on the robot** (the Hitec pad, `Owner-Safe-Start.bas`): one robot, one program, no
  Control Room readings; it stays for the RoboNova on its own.
- **Doing nothing:** the keyboard works, but driving by it is what makes filming awkward.

## Open questions

All six answered by the maintainer, 2026-12-01 (Discussion); kept here with the answers.

1. *(Answered: in the robot's folder, a file its `robot.json` names, inherited by robots made from it; the browser only on the hosted copy.)* **Where the button choices are kept:** in the browser only (simple, but lost on another PC), or
   in the robot's folder (shared, inherited by robots made from it, a file to commit).
2. *(Answered: stop sending only; ALL OFF would drop a humanoid.)* **Unplugged or hidden while held:** stop sending only (proposed), or also send ALL OFF?
3. *(Answered: the stick turns; two shoulder buttons step sideways by default.)* **Left and right:** turn, or step sideways (the RoboNova has both)? Perhaps turn on the stick
   and side steps on two shoulder buttons.
4. *(Answered: humanoids and the demo robots first; the other kinds later, a quadcopter never by default.)* **Other kinds:** an arm (jog a joint, open and close the grip), a car (speed and steering:
   analog sticks, which the Picade doesn't have), a quadcopter (never by default: LAND only on a
   button?). The first version could be humanoids and the demo robots only.
5. *(Answered: a small shared file of known pads' button names, the Picade Player X first.)* **A known pad's layout:** a small shared file naming a known pad's buttons (the Picade's, by the
   labels on its panel) so the dialog and the test page say *top-left red*, not *button 3*; or
   numbers only.
6. *(Answered: in the top bar beside Machine, and linked from the Drive part and the dialog.)* **Where the test page lives in the app:** a tab beside Machine (this PC's hardware), a Project
   tab, or only from Direct control; and whether it shows a known pad's drawing (question 5).

## The work

Written 2026-12-01 with the maintainer's answers; marks as in the proposals' README. A new way to
make a robot move: the Hazard Log rows (M5's pad button, the held stick's new row) are written
before step 3, and nothing drives a robot until the test has seen the four directions and the ALL
OFF button.

1. [x] **`js/gamepad.js`: reading a pad and drawing it**, one file for the test page and the dialog:
   the pads found, the stick or d-pad or POV hat as eight directions, each button, each axis; the
   test page (`gamepad-test.html`) moved onto it, unchanged to look at. `test_gamepad.mjs` (made-up
   pads: a d-pad, two axes, a hat axis). *Needs judgement* (taking the test page apart).
   Done 2026-12-01, PC-tested: `js/gamepad.js` (direction, read, the card), the test page a module on it (served by the Control Room now, not opened from disk: Decision 0022), `test_gamepad.mjs` (23). Tried in the browser pane with a made-up Picade.
2. [x] **Known pads' button names:** a small shared file (`Software/Control-Room/gamepads.json`,
   say), each pad by the name the browser gives it, its buttons' names; any other pad by number. The
   Picade Player X's names are the maintainer's to give, from the test page and the labels on its
   panel. *Needs judgement* (the format); the names *the maintainer's*.
   The file done 2026-12-01: `Software/Control-Room/gamepads.json` (name, match: its USB ids, buttons by number), read by the test page; the Picade's button names are still empty: *the maintainer's* to give.
3. [x] **The pad on Control's Drive part:** found when pressed, shown in the card's header; the
   defaults from the robot's moves (up and down the forward and back moves, the stick's left and
   right the turns, two shoulder buttons the side steps, the rest the move pad's in order), one
   button always ALL OFF; a held direction sent again only after the robot's reply; nothing more
   when the pad goes or the page is hidden (the page says so). Humanoids and the demo robots only;
   another kind is told it's not yet. Nothing drives until the test (or the dialog) has seen the
   four directions and the ALL OFF button, kept per pad in the browser. `test_gamepad.mjs` (a made-up
   pad: the defaults, again only after a reply, ALL OFF, nothing after it goes). *Needs judgement.*
   *Touches movement:* stops for the maintainer's OK first.
   Done 2026-12-01, PC-tested, after the maintainer's OK: `js/paddrive.js` (the rules), read in `js/control.js`; Hazard Log M5 and the new M11 written first; `test_gamepad.mjs` (a made-up pad and robot). Tried in the browser pane under Sim: nothing sent before it was armed, then held forward for 10 s sent 10 walks, each after the demo robot's answer; its ALL OFF button sent the stop; unplugged while held, nothing more and the page said so.
4. [x] **The Gamepad… dialog:** the pad live beside the robot's moves, press a button and pick its
   move, Reset to the defaults; saved in the robot's folder (a file its `robot.json` names, read
   through `Software/robots.py`, written by `serve.py`), in the browser on the hosted copy. *Needs
   judgement.*
   Done 2026-12-01, PC-tested: `js/paddialog.js`; `GET`/`POST /api/gamepad` in `serve.py` (checked: ALL OFF's button never also a move) and `openapi.json`, `test_serve.py`; each humanoid's and demo robot's `gamepad.json` (empty: the defaults), named in its `robot.json` (not the quadcopter's). Tried in the browser pane: a button's move and a new ALL OFF button saved to the RoboNova's file (then emptied again), the new button asked for before it drives.
5. [x] **The test page in the app:** in the top bar beside Machine, and linked from the Drive part
   and the dialog. *Settled once step 1 is in.* Touches: `index.html`, `js/tabs.js`,
   `Product/Site-Map.md`, `test_sitemap.mjs`. Done when: `check_all.py` passes and the site map lists it.
   Done 2026-12-01, PC-tested (the settled-step agent): a Gamepad tab beside Machine and API, *Test a gamepad ›* on Control's Drive part; Site map and `test_home.mjs`.
6. [x] **Tried in the browser pane** with a made-up pad (the demo robot driven on the map, ALL OFF
   from the pad, the pad lost while held), and the docs: Features, Site map (the dialog), Glossary
   (gamepad), the Control Room's README, the changelog. *Needs judgement.*
   Done 2026-12-01: the browser pane as above; Features, the Site map's Control row, the Glossary (gamepad), the Control Room's README, the changelog.
7. [ ] **With the real pad, then the robot:** the Picade's stick and every button on the test page
   and in the dialog; then the RoboNova walked and turned with it, and stopped by its ALL OFF button.
   *The maintainer's.*

## Discussion

- 2026-12-01, the maintainer: asked for a test of the Picade Player X (direction and buttons) and
  a proposal for using a gamepad like it on Direct control. Claude: wrote the test page and this
  proposal.
- 2026-12-01, the maintainer: keep the test page in the project, and the proposal to say there
  should be a generic gamepad test page in the app, so the user can check a pad works before using
  it with the robot. Claude: the page is `Software/Control-Room/gamepad-test.html` (not linked
  yet); **The idea** now has the test page in the app, and the pad driving only once the test has
  seen its directions and its ALL OFF button.
- 2026-12-01, the maintainer, on the open questions: the button choices **in the robot's folder**
  (the browser on the hosted copy); a pad lost while held **stops sending only**; the stick
  **turns**, shoulder buttons **step sideways**; **humanoids and the demo robots** first; a **known
  pads file** for button names; the test page **beside Machine**. Claude brought the text up to date
  with 0055 (Direct control is now Control's Drive part) and wrote **The work**.
