#!/usr/bin/env python3
"""Work out each filming session's timeline from its program, for the camera page's breakdown.

    .venv/Scripts/python.exe Software/Filming/make_sessions.py                  # the default robot
    .venv/Scripts/python.exe Software/Filming/make_sessions.py --robot Humanoid/RoboNova1 --out FILE

A robot's filming sessions (its "sessions" file, named in its robot.json "paths": the checks
filmed in its pre-map stages) each name a program. This runs that program's real text in the robot's interpreter (for the
RoboNova, the roboBASIC one: Software/Programming/robobasic/reader.py, the same one the program
tests use), pressing a key at every pause, and notes when each step is announced (the program's
"N <n>" line) and when the robot is moving. The camera page matches those times against the
movement it sees in a video (Software/Control-Room/Robot-Camera/breakdown.js).

Writes its "sessions_built" file: the sessions as written, plus for each one
  "steps":    [{"n", "what"}] (ranges like "4-6" written out)
  "timeline": a list of events; times are seconds since the last key press:
      {"key": true}            the program waits for a key (a pause of any length; you may
                               move the robot or the camera then)
      {"t": 1.2, "step": 3}    step 3 announced
      {"t": 2.0, "move": 1.4}  the robot moves for 1.4 s (servos moving at least VISIBLE units)
Times come from the move timing model (servo speed per SPEED); MUSIC and LCD time aren't counted,
so real steps run a little longer: the breakdown allows for it. Generated: don't edit.
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import robots  # noqa: E402
import jsonc   # noqa: E402  (JSON files with // comments)

VISIBLE = 3          # servo units: a move smaller than this isn't seen on camera
MERGE_S = 0.3        # moves closer together than this are one movement


def interpreter(rb):
    """The robot's program interpreter: its language's shared reader (proposal 0104: Software/Programming/robobasic/),
    set up with the robot (its standing pose, servo speed), as a class taking a program's path."""
    lang = rb.data.get("programming", {}).get("language")
    if lang != "robobasic":
        raise SystemExit(f"{rb.name}: no program interpreter for {lang!r}")
    sys.path.insert(0, os.path.join(robots.ROOT, "Software", "Programming", "robobasic"))
    import reader
    setup = reader.setup(rb.data)

    class Program(reader.Program):
        def __init__(self, path, settings=None, max_steps=200000):
            super().__init__(path, settings, max_steps, robot=setup)
    return Program


def expand(steps):
    out = {}
    for k, what in steps.items():
        a, _, b = k.partition("-")
        for n in range(int(a), int(b or a) + 1):
            out[n] = what
    return [{"n": n, "what": out[n]} for n in sorted(out)]


def timeline(Program, program_path, start):
    """Run the program, a key at every pause; return (events, steps announced)."""
    prog = Program(program_path)
    io = {"rx": [ord("k")] * 200, "tx": [], "ad": {3: 40, 6: 160}, "remocon": 0,
          "motorin": {}, "events": []}
    frames, _ = prog.run(start, io=io)
    starts = [0.0]                                  # each frame's start time
    for f in frames:
        starts.append(starts[-1] + f["move_s"] + f["hold_s"])
    marks, line, t_key = [], [], 0.0                # (seconds, "key" or "step", step number)
    for _, kind, val, when in io["events"]:
        if kind == "key":
            marks.append((when, "key", None))
        elif val == 10:                             # end of a line: "N <n>"?
            text = bytes(line).decode("ascii", "replace").strip()
            line = []
            if text.startswith("N "):
                marks.append((when, "step", int(text[2:])))
        elif val != 13:
            line.append(val)
    events = []
    prev_raw = frames[0]["raw"] if frames else None
    moving = []                                     # (start, end) of visible movement
    for i, f in enumerate(frames):
        before = prev_raw if i else f["raw"]
        delta = max(abs(a - b) for a, b in zip(f["raw"], before)) if i else 0
        if f["move_s"] > 0 and delta >= VISIBLE:
            s, e = starts[i], starts[i] + f["move_s"]
            if moving and s - moving[-1][1] < MERGE_S:
                moving[-1] = (moving[-1][0], e)
            else:
                moving.append((s, e))
        prev_raw = f["raw"]
    # Interleave key presses, step marks and movements in time order, times since the last key.
    items = [(when, 0, kind, val) for when, kind, val in marks]
    items += [(s, 1, "move", round(e - s, 2)) for s, e in moving]
    items.sort(key=lambda x: (x[0], x[1]))
    announced = []
    for t, _, kind, val in items:
        if kind == "key":
            events.append({"key": True})
            t_key = t
        elif kind == "step":
            events.append({"t": round(t - t_key, 2), "step": val})
            announced.append(val)
        else:
            events.append({"t": round(t - t_key, 2), "move": val})
    return events, announced


def session_paths(rb):
    """(sessions.json, sessions-built.json) for a robot, from its robot.json ("paths": "sessions"
    and "sessions_built")."""
    if not (rb.has("sessions") and rb.has("sessions_built")):
        raise SystemExit(f'{rb.name} has no filming sessions (no "sessions" and "sessions_built" in its robot.json "paths")')
    return rb.path("sessions"), rb.path("sessions_built")


def build(robot_name=None):
    rb = robots.robot(robot_name) if robot_name else robots.robot()
    src, _ = session_paths(rb)
    spec = jsonc.load(src)                     # sessions.json may carry // comments
    Program = interpreter(rb)
    out = {"about": "GENERATED by Software/Filming/make_sessions.py from " +
                    os.path.relpath(src, robots.ROOT).replace("\\", "/") + " and the programs: don't edit. "
                    "Each session's timeline: times in seconds since the last key press (see make_sessions.py).",
           "robot": rb.name, "sessions": []}
    for s in spec["sessions"]:
        # its main variant's (proposal 0060); else the first variant that has it as a program of its own (a check kept
        # inside a variant's link program is one only for a variant without the link: RoboNova proposal 0116)
        path = next((p for p in [os.path.join(rb.programs_dir(v), s["program"] + ".bas") for v in [rb.main(), *rb.variants()]]
                     if os.path.isfile(p)), os.path.join(rb.programs_dir(), s["program"] + ".bas"))
        events, announced = timeline(Program, path, s["start"])
        steps = expand(s["steps"])
        if [st["n"] for st in steps] != announced:
            raise SystemExit(f"{s['id']}: the steps written ({[st['n'] for st in steps]}) aren't the "
                             f"ones {s['program']}.bas announces ({announced})")
        out["sessions"].append({**{k: v for k, v in s.items() if k != "steps"},
                                "steps": steps, "timeline": events})
    return rb, out


def write(rb, out, path=None):
    path = path or session_paths(rb)[1]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--robot")
    ap.add_argument("--out")
    a = ap.parse_args()
    rb, out = build(a.robot)
    p = write(rb, out, a.out)
    for s in out["sessions"]:
        moves = sum(e.get("move", 0) for e in s["timeline"])
        keys = sum(1 for e in s["timeline"] if e.get("key"))
        print(f"{s['id']}: {len(s['steps'])} steps, {keys} pauses, {moves:.0f} s of movement")
    print("wrote", p)
