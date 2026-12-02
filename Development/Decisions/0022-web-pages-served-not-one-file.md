# 0022. Web pages are served static files, locally or from a host, not one file from disk

**Date:** 2026-11-17 · **Status:** Accepted

## Context
A web page that is one HTML file with no external libraries, opened straight from disk, can't
be the Control Room. It is an HTML page with ES modules (`js/`), a shared stylesheet and a
service worker, split up so TypeScript can check it (Decision 0016). It reads the project's own
files (profiles, arenas, the mapping code), which browsers block from disk, and loads Pyodide
from a CDN. It runs in two places: on the PC from `serve.py`, and as static files from a host
(GitHub Pages or a CDN) for a phone, which also needs `https` for Web Serial and the camera.

## Options
- **One file per page:** bundle each page. That needs a build step, which Decision 0016 rules
  out, and it still couldn't read the project's files from disk.
- **Served static files, no build:** the files run as written, from `serve.py` or any static host.
  Opening from disk is given up.

## Decision
Served static files, with no build:
- Every page is plain HTML, CSS and JavaScript modules, run as written.
- It runs from `serve.py` on the PC, or from any static `https` host.
- On a hosted copy, a feature that needs `serve.py` says so.
- After the first visit it works offline, from its service worker's cache.

Third-party code stays rare. Each piece is pinned to an exact version, comes from one named
source (vendored, or an official CDN), is recorded in `THIRD-PARTY.md` and is cached for offline use.
Adding one is noted in the changelog. Pyodide from jsDelivr is the only one so far; MuJoCo's
WebAssembly build (`NEXT-STEPS.md`) will follow this rule. Nothing else is loaded from outside: no
fonts, analytics or trackers.

## Consequences
- Pages are split into checked modules, and the same files work on the PC and on a phone.
- A page can't be opened from disk: `Start-Control-Room.bat` is the way in on the PC.
- The first visit to a hosted copy needs the internet, for Pyodide (about 10 MB).
- To watch: a CDN going down, or changing a pinned file. Pinned versions and the offline cache
  limit both; vendor a library if that ever bites.
