# 0016. Modern tooling, not a new language

**Date:** 2026-11-14 · **Status:** Accepted

## Context
Should the project move to Rust (or anything else) to stay modern? It's Python (the mapping
core, also run in the browser by Pyodide), plain JavaScript (the Control Room and its pages)
and roboBASIC (the RoboNova, which can't change without reflashing, Decision 0004).

## Options
- Rewrite in Rust (WebAssembly for the browser).
- **Keep the languages and modernise the tools around them.**

## Decision
Keep Python and plain JavaScript, and modernise:
- **uv** with `pyproject.toml` and `uv.lock`: exact, fast environments (`uv sync --all-groups`).
- **ruff** for lint, **mypy** for types (the mapping core first), **TypeScript checking plain
  JavaScript** (`// @ts-check`, JSDoc, `jsconfig.json`; no build step): all in `check_all.py`
  and CI.

Rust only where it would earn its place: a heavy maths core for the browser (WebAssembly) if
mapping grows into real SLAM, or the ESP32 head's firmware.

## Consequences
- The code stays readable for learners, the browser runs the same Python, and ROS 2 (rclpy),
  MuJoCo and the other Python tools stay first-class.
