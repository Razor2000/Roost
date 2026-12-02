# 0048. The Control Room's shared choices live in a small module of its own, not a store library or a framework

**Date:** 2026-12-01 · **Status:** Accepted (the maintainer's, with proposal [0075](../Proposals/0075-one-place-for-the-control-rooms-choices.md)); keeps [0016](0016-tooling-not-rust.md) and [0022](0022-web-pages-served-not-one-file.md)

## Context
The Control Room's tabs share a few choices: the robot and its variant, Sim or Real, whether the link is
open, the Map page's arena and stage, the open tab. By 2026-12-01 those lived in hidden `<select>`s read on
83 lines, a mutable `chosen` object, thirteen fake `change` events and seven hand-made events, and the next
proposals (0055, 0056, 0050, 0051) each add a tab that needs the robot and its link.

## Options
- **Do nothing:** it works, but every tab adds wiring that fails quietly.
- **A framework** (React, Preact with `htm`, Lit): solves rendering too, but React needs a build step and
  the no-build ones add a library and a way of writing pages the whole app would follow.
- **A store library** (nanostores, Zustand, Redux): small, but a dependency for about a hundred lines.
- **A module of our own:** `js/state.js` with `get`, `set` and `on`, plain type-checked JavaScript.

## Decision
A module of our own (proposal 0075, the maintainer 2026-12-01): `js/state.js` holds every choice more than
one tab uses, and the robot's summary from `/api/robot`; only `set` changes one, listeners hear after the
whole change and never when nothing changed, and what's remembered after a reload is listed once. Files
changed on disk stay events, not state. The pages in iframes get their choices through one bridge in it,
and still read their URL first so they work opened on their own. ALL OFF and the stop buttons never go
through it.

## Consequences
- A new tab reads and listens to choices one way; `test_state.mjs` fails if the old wiring comes back.
- No dependency and no build step; the module is small enough to read and teaches (0021).
- Reversing it (a store library or a framework later) changes only the module and the tabs that call it;
  a rendering layer could sit on top of it instead.
