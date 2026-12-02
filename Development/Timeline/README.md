# Timeline

The project's story on two tracks: **the robot** (its variants, stage by stage, and what happened
to the real thing) and **the software** (how big it is, and what got harder and was built
because of it, like simulations taking too long leading to the experiments queue).

Read it in [Timeline.md](Timeline.md) or the Control Room's **Timeline** tab.

## Override anything

Everything is in **`timeline.json`**, which you edit by hand. What's there always wins:

| In `timeline.json` | Does |
|---|---|
| `entries` | Your own events: `id`, `date` (`YYYY`, `YYYY-MM` or `YYYY-MM-DD`), `track` (`robot` or `software`), `title`, and optionally `why` (what got harder), `what`, `kind` (`pressure` for a problem that led to something), `link` |
| `variants` | Each of the RoboNova's variants' `status` (`planned`, `next`, `simulated`, `robot-tested` with its `date`) and a `note`; `{"hide": true}` hides one |
| `overrides` | By an entry's id (every entry shows its id): change any field, or `{"hide": true}` |
| `metrics` | Any day's numbers (`python_lines`, `web_lines`, `test_files`, `checks`), over what was measured; `"estimated": true` draws it hatched |

Then run:

```bash
.venv/Scripts/python.exe Development/Timeline/make_timeline.py
```

## Where the rest comes from

- **Decisions** (`../Decisions/NNNN-*.md`): each one's date and title, on the software track
  unless overridden.
- **The robot's variants** (`Humanoid/RoboNova1/variants.json`): each one not yet robot-tested, as a planned item on the robot track (they were the build ladder until proposal 0091).
- **The code's size**, measured each time `make_timeline.py` runs and kept by day in
  `metrics-measured.json`. Days before 2026-11-15 are estimates in `timeline.json` (today's size
  of each file, counted from the day it was created).

`Timeline.md`, `timeline-built.json` and `metrics-measured.json` are generated: don't edit them.
`test_timeline.py` checks `timeline.json` and that what's written by hand wins (part of
`check_all.py`).
