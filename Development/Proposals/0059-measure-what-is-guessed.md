# 0059: Measure what's guessed: a page that shows what to measure and takes the numbers

| | |
|---|---|
| **Status** | In progress (accepted by the maintainer, 2026-11-26, as drafted) |
| **Opened** | 2026-11-26 |
| **Robots** | Any (the RoboNova first: four lengths to measure) |
| **Area** | Control Room: a dialog from the Model tab's Sim readiness; `serve.py`; `Software/body.py` |
| **Issue** | (none yet) |

## The problem

Sim readiness (proposal 0054) says which values are still a guess: on the RoboNova today, *Its
size: 14 of 18 from manual p.10 drawing; still a guess: right shoulder roll, dart launcher aim, left
shoulder roll, left grip*. But nothing says **what exactly to measure** (from where to where), and
there's **nowhere to type the answer**: the body drawing (`body.json`) is typed by hand, and the
Accept step that would save measured values (0042) isn't built. So the person has to ask an AI
assistant, or edit JSON.

## The idea

**A Measure dialog**, opened from a Sim readiness step that isn't ready (a **Measure…** button
under its why). It lists every value of that step that's still a guess, one row each, and for the
row in hand:

- **the simple robot view** (`drawBody`, 0054) with the two points to measure between ringed and a
  line drawn between them: for a length, the centre of the parent joint's shaft to the centre of
  this joint's shaft;
- **what to measure, in words**, made from the drawing: *From the left shoulder-pitch shaft
  (channel 6) to the left shoulder-roll shaft (channel 7), centre to centre (the screw in the
  middle of each horn)*;
- **the value now** and where it came from (*7 mm, an estimate*);
- **a box for the new value** in its unit, and **how it was got**: *ruler*, *calipers*, *scale*,
  or *from a document* with a box for which (*manual p.10*). The first three write `"measured"`,
  the last `"documented"` (`Software/body.py`);
- **the same part on other variants:** where another variant's drawing has the same part with the
  same value (the stock and current drawings are full copies, Decision 0039), a tick, on by
  default, to change it there too.

**Save** shows old and new side by side and writes only on **Accept** (0042's rule); **Skip**
moves to the next row. The server (`serve.py`) checks the drawing with `body.problems()` before
writing, as it does a variant's save, and writes the drawing as it was typed (only the changed
fields). Sim readiness redraws: a step whose values are all measured or documented turns ◐.

```text
+-- Measure: Its size (RoboNova-1, Current) ---------------------------------+
|  1 of 4   right shoulder roll                                [Skip] [Next] |
|                                                                            |
|   (the simple robot view,          From the right shoulder-pitch shaft     |
|    both shafts ringed,             (ch 12) to the right shoulder-roll      |
|    a line between them)            shaft (ch 13), centre to centre.        |
|                                                                            |
|                                    Now: 7 mm (an estimate: the manual's    |
|                                    drawing hides the pitch servo)          |
|                                    New: [____] mm                          |
|                                    How: (o) ruler ( ) calipers             |
|                                         ( ) from a document: [_______]     |
|                                    [x] Also the Stock drawing (same 7 mm)  |
|                                                                            |
|                                          [Cancel]  [Review and Accept...]  |
+----------------------------------------------------------------------------+
```

### What it covers, first and later

| Value | First version | Later |
|---|---|---|
| **Lengths** (`length_mm`) | Yes: shaft to shaft, as above | |
| **Weight** (`mass_g`) | The whole robot on a kitchen scale, written once to the robot's total (`generate_urdf.py --total-mass` scales the parts) | A part weighed on its own |
| **Ranges** (`range_deg`) | No: found by jogging at stage 12 (Finds its limits), not by a ruler | The probe's jog writing them, through the same Accept |
| **Sensors' place** | No | Where it sits, measured from the nearest joint |

## Who it's for

Anyone adding or calibrating a robot, with no JSON: Sim readiness says what's missing, this says
how to fill it in.

## How it fits

- **Proposal 0042, the Accept step:** this is its first user, for values typed in by hand. The
  probe's and the calibration's values use the same Accept later. 0042's `"source"` per value is
  `"measured"` / `"documented"` on the part, as built on 2026-11-26.
- **Proposal 0051's Part card** is the same idea for a part's datasheet numbers (a servo's speed);
  this is for the robot's own body.
- **Proposal 0049's Add a robot page** draws the body; this fills in its numbers afterwards.
- No new tab: a dialog, added to `Product/Site-Map.md`.

## The work

- [x] **The dialog's design** checked by the maintainer (the sketch above), 2026-11-26.
- [x] **Saving a drawing:** `serve.py`'s `save_body` (`POST /api/body`, in `openapi.json`) takes
  the changes (one or more variants' drawings), checks each drawing with `body.problems()`, and
  rewrites only the part's own line (the typed file is one part to a line) or the weight line, its
  line endings kept; `?dry=1` gives each old value for the review. Tests in `test_serve.py`. Done
  2026-11-26, PC-tested.
- [x] **The dialog:** `js/measure.js` (`measureRows`, `measureWords`, `sameElsewhere`,
  `openMeasure`), opened from Sim readiness's **Measure…** (`js/model.js`) under Its size and Its
  weight while a value is a guess; the two ends ringed by `drawBody`'s new `ring` option
  (`Robot-Probe/outlines.js`); the review and Accept. Tests: `test_measure.mjs`. Done 2026-11-26,
  PC-tested (not yet tried in the browser).
- [x] **Weight:** the whole robot's weight is the drawing's own `"mass_g"` with its `"measured"` or
  `"documented"` (`Software/body.py`); Sim readiness's Its weight reads it. The URDF's masses are
  scaled to it only when the URDF is made again (`generate_urdf.py --total-mass`), not by the dialog.
  Done 2026-11-26.
- [x] Docs (2026-11-26): `Product/Features.md`, `Product/Site-Map.md`, the Glossary if a new word, the Control
  Room README, `CHANGELOG.md`.
- [x] **One page, mirrors assumed** (the maintainer, 2026-11-26): every length and the weight on one
  page, coloured by where each came from; a left and right pair as one row unless **Sides differ**
  (`measureTable`, `mirrorOf`, `measureChanges`). Done 2026-11-26, PC-tested, tried in the browser
  (up to the review; nothing saved).

## How we'd know it works

- The RoboNova's four guessed lengths entered in the dialog end up in `body-current.json` (and the
  shoulder rolls in `body.json`) as `"measured"`, nothing else in the files changed, and Its size
  shows ◐.
- A value that would break the drawing (negative, not a number) is refused before anything is
  written.

## Other ways

- **Type into `body.json` by hand:** works today, but means knowing the format and the part names.
- **Tell an AI assistant the numbers:** works today; the page still has to say what to measure.
- **Wait for 0042's full Accept with the probe:** the probe measures channels and directions, not
  lengths, so lengths would still have nowhere to go.

## Open questions

- ~~A dialog or its own page?~~ A dialog from Sim readiness, as drafted (the maintainer, 2026-11-26).
- ~~Ask *are you sure?* past 10 %?~~ Not in the draft, so not built: the review before Accept
  shows old and new side by side, which is the check. Can be added later.

## Discussion

- 2026-11-26, the maintainer: rather than being told which measurements to take and where to type
  them, a basic page that explains which measurements are wanted, exactly, and takes them.
- 2026-11-26, the maintainer: "Accepted as drafted".
- 2026-11-26: built. A value measured by hand counts as ◐ in Sim readiness, like a documented one,
  until its stage is robot-tested (0054's rule); the legend says *measured by hand or from a
  document*. The dialog asks for one variant's weight at a time: variants weigh differently.
- 2026-11-26, the maintainer: the drawing needs a key: what are the circles, and aren't there too
  many in the legs? Each circle is one servo (five a leg on the RoboNova: hip roll, hip pitch, knee,
  ankle pitch, ankle roll); an arc over one marks a servo turning toward or away from you. A key
  under the drawing now says so (`measureKey`), and the two ends to measure between are green, not
  the sensor's yellow.
- 2026-11-26, the maintainer: the key on the Model tab too, and every diagram gets a key from now on.
  The key moved beside `drawBody` (`bodyKey`, `keyHTML` in `Robot-Probe/outlines.js`) for both;
  `Development/Coding-Standards.md` principle 7.
- 2026-11-26, the maintainer, after entering the RoboNova's lengths and weight: show them all on one
  page, to double-check everything, in colours for what needs entering and what came from the manual;
  and assume the two sides mirror unless told otherwise (both shoulder rolls had to be entered, the
  same 20 mm; the hands differ, the right still set up for the dart). Built: one table, a stripe per
  row (guess, measured, documented) with a key; a pair is one row (*⇋ both sides*) unless **Sides
  differ**, or their values already differ; a value typed on a pair is written to both, its source
  saying the other side is taken as its mirror. This replaces the sketch's one row at a time.
