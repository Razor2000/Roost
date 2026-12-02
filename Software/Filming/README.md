# Filming: each robot's filmed sessions

A robot's **pre-map stages** are short checks filmed with their own programs (the RoboNova's:
`../../Humanoid/RoboNova1/Mission/Checks.md`). The camera page (`../Control-Room/Robot-Camera/camera.html`) lets you
pick one, records it, and breaks the video down into its steps (`../Control-Room/Robot-Camera/breakdown.js`).

**`make_sessions.py`** works out each session's timeline from its program, so the page knows
what the video should show:
- **In:** the robot's `sessions` file (hand-written: each session's stage, title, program, how
  to film it, and what every step should show). It's named in the robot's
  `robot.json` (`"paths"`: `"sessions"`, and `"sessions_built"` for what this writes).
- **What it does:** runs each program's real text in the robot's own interpreter (for the
  RoboNova, the roboBASIC one the program tests use), pressing a key at every pause. It notes
  when each step is announced and when the robot moves.
- **Out:** its `sessions_built` file, generated: never edit it. The RoboNova's
  `Humanoid/RoboNova1/Software/roboBasic/regenerate_all.py` runs it with the programs, so `check_all.py` notices
  when it's out of date.

```bash
.venv/Scripts/python.exe Software/Filming/make_sessions.py --robot Humanoid/RoboNova1
```

**Status:** PC-tested. The timelines come from the move timing model, and haven't been compared
with a real recording yet.

**Another robot** needs a `sessions` file, programs that announce their steps, and an
interpreter `make_sessions.py` can run (only roboBASIC so far).
