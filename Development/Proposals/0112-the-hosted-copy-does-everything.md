# 0112: The hosted copy does everything for the robots and add-ons it has

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-12-07 (written at the maintainer's request) |
| **Robots** | Any |
| **Area** | The Control Room; the hosted copy (`../../Product/Features.md`, "The hosted copy") |
| **Issue** | (none yet) |

## The problem

The aim (the maintainer, 2026-12-07): **someone with a robot and add-ons already in the Roost uses the hosted copy
(<https://razor2000.github.io/Roost/>) for everything**, and runs Roost on their own PC only to add a new robot or
add-on and send it back as a pull request ([`../../Product/Guide.md`](../../Product/Guide.md)). Today the hosted
copy falls short of that in five places:

1. **It can't reach a real robot.** Sim or Real is held at Sim with *"the hosted copy can't reach a robot: download
   Roost and run it on your PC"* (`Software/Control-Room/js/main.js`, `simReal()`). Yet the link itself is Web
   Serial, which runs in the page (`js/link.js`), not in `serve.py`: what's missing is somewhere to keep what a
   stage records on Real (`POST /api/stage-record`), not the link.
2. **It can't save anything.** A variant (✎, ＋ New variant), a stage's status, a stage's record, a measured value
   (Measure what's guessed): each needs `serve.py`. The editors already keep their work in the browser
   (`js/store.js`) and offer a download; nothing else does.
3. **No checks and no fit.** The Checks tab says there's nothing to show, and the Variants page's Budget column and
   the variant dialog's budget bar are blank, because `Software/checks.py` and `/api/variant/fit` run in `serve.py`.
4. **Add a robot stops at step 4**, giving an `answers.json` to run on a PC.
5. **There's no page for making an add-on**, hosted or local: an add-on is an `addon.json` written by hand
   (`Software/addons.py` says the format).

## The idea

The hosted copy keeps your own work **in your browser**, and gives it back **as files to drop into your copy of the
repository** (or to attach to a pull request), the way the editors already do:

- **Real on the hosted copy** (gap 1): allowed when the browser has Web Serial and the variant has a live serial
  link, exactly as on the PC. What a stage records goes into the browser's store, shown on the project page as
  *kept in this browser*, with **Download** (a file per variant: its `variants.json` notes, to put in its folder).
  ALL OFF, the stops and the link are the page's own already, so nothing about safety changes.
- **Your changes, kept in the browser** (gap 2): variants made or changed, stage statuses and records, measured
  values. A **Your changes** panel in the top bar lists them, with *Download all* (a zip laid out as the repository
  is: `Humanoid/RoboNova1/variants.json`, ...) and *Forget*. The page reads your copy over the published one, so
  it looks saved.
- **Checks and fit in the page** (gap 3): `Software/checks.py` and the fit (`Software/ports.py`,
  `Software/body.py`) run by Pyodide, as the program maker already does (Decision 0052; `js/python.js`,
  `maker-files.json`).
- **Add a robot to the end** (gap 4): step 5 runs `Software/addrobot.py`'s `create()` in Pyodide into the page's
  file system and gives the new folder as a zip.
- **An Add an add-on page** (gap 5), hosted and local: start from a generic add-on or another robot's, fill in its
  part, weight, power, ports, what it gives and where it mounts, checked by `Software/addons.py` as it's typed;
  **Create** writes `Addons/<Folder>/addon.json` and a README on the PC, or downloads them on the hosted copy. It's
  then offered in the variant dialog.

**Not in it:** running experiments (many simulations at once: hours of the PC's cores) and the arena results tables
stay on the PC.

## Why it's worth it

A friend with a robot that's already in the Roost needs nothing installed: they open the site, plug the robot in
and work through its stages. Only a new robot or add-on needs a copy on their PC, and the add-on page makes that a
form instead of a file format to learn. Everyone's changes come back as files in the repository's own layout, so a
pull request is copying a zip in.

## What it would change

- **Shared:** all of it is the Control Room's (`Software/Control-Room/`) and the engines it runs in the page; no
  robot's folder changes.
- `js/main.js` (Real allowed without `serve.py`); `js/store.js` grows into the browser's copy of saved files, read
  over the published ones; `js/project.js`, `js/variants.js`, the variant dialog and Measure what's guessed save
  there when there's no `serve.py`; `js/checks.js` and the fit through `js/python.js`; `addrobot.js` step 5;
  a new `addaddon.html` (and `../../Product/Site-Map.md`, `../../Product/Features.md`).
- `maker-files.json` (`Software/Programming/maker_files.py`) lists what Pyodide needs for checks, fit and
  `addrobot`, and `check_all.py` keeps it complete, as it does now for the maker.
- **Decisions it touches:** 0022 (served static files: a hosted copy says what needs `serve.py`), 0052 (Python run
  in the page), 0038 (`roost.json` over the folders). Possibly a new one: *the browser keeps the person's changes*.
- **Safety:** Real from a public web page reaches a moving robot. The stops are the page's own on the PC too, but the
  Hazard Log ([`../Hazard-Log.md`](../Hazard-Log.md)) needs a line on it: who has the site open is not who set the
  robot up, so the stage's *Try ALL OFF* row stays first.

## How we'd know it works

- PC-tested under the site's `/Roost/` prefix with `serve.py` stopped (as proposal 0030 did): a demo robot's
  variant made, a stage marked, a record kept, downloaded as a zip that unpacks onto the repository and passes
  `check_all.py`; the Checks tab and the budget bar showing the same as with `serve.py` (a test comparing the two).
- Add a robot's zip and the Add an add-on page's files passing `Software/checks.py` for the new robot.
- Real on the hosted copy: the maintainer's, on the RoboNova (robot-tested, with a date).

## Other ways

- **Save straight to GitHub** (sign in, then a pull request made from the page): the smoothest, but needs an OAuth
  app or a token pasted in, and a server or GitHub App for the sign-in. Later, on top of the zip.
- **A small local helper** the hosted page talks to: that's `serve.py` again.
- **Do nothing:** the guide already says "run it on your PC". It works, but it's not the aim.

## Open questions

1. Real from the public site: allowed for anyone, or behind a *"I've read the hazard log"* tick the first time?
2. The browser's changes: per robot, or one set for the whole Roost? And how long kept (until downloaded,
   or until *Forget*)?
3. The Add an add-on page: built for the PC first (it writes files), then hosted?
4. Pyodide's start-up for the checks (a few seconds, Decision 0052): acceptable on every project page, or only on
   the Checks tab?

## The work

Written once it's Accepted.

## Discussion

- 2026-12-07, the maintainer: the hosted copy should let a person do everything for the robots and add-ons it
  includes; running it locally is for adding new robots and add-ons and merging them into the repository.
