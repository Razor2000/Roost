# 0052. One program maker, in Python, run in the page on the hosted copy

**Date:** 2026-12-02 · **Status:** Accepted (by the maintainer 2026-12-02; with proposal [0096](../Proposals/0096-native-programs-made-by-the-control-room.md), changed at the maintainer's word 2026-12-02); touches [0022](0022-web-pages-served-not-one-file.md)

## Context
Proposal 0096 has the Control Room make a variant's native programs, and the hosted copy (no
`serve.py`) make them too. As accepted, the maker was to be ported to JavaScript for that. But making
a program uses much more than the new routines (proposal 0080, group E: `Software/Programming/robobasic/maker.py`):
the move writer (`gen_bas.py`), the add-ons, the body drawing and the robot's settings, all Python. A
port means two makers doing one job, kept in step by tests, or a pipeline half in each language.

## Options
- **Port the maker to JavaScript:** fast in the page; everything it uses ported too, and two copies kept
  in step.
- **JavaScript only:** one maker, but the PC's checks and the robot's regenerate script would run it
  through Node, and every Python tool it uses would be rewritten.
- **One Python maker, run in the page by Pyodide** on the hosted copy, as the mapper already is
  (`js/python.js`).

## Decision
One Python maker (the maintainer, 2026-12-02). `serve.py` runs it on the PC, `check_all.py` and each
robot's regenerate script call it, and the hosted copy loads the same `.py` files into Pyodide, with the
robot's files fetched into its file system first. The maker and everything it imports stay
standard-library Python, and its steps are function calls, not separate processes.

## Consequences
- One maker: a change to it reaches the PC, the checks and the hosted copy at once.
- On the hosted copy, the first program made in a session waits a few seconds for Pyodide to start (longer
  on the first visit, while it downloads; it's cached after). Running locally is unaffected.
- A test keeps the maker's imports to the standard library and the project's own modules.
- Reversing it: port the maker to JavaScript and have the hosted copy call that instead of Pyodide.
