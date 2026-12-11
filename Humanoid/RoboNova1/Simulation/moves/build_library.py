#!/usr/bin/env python3
"""Build the move library: the project's designed moves, plus the owner's own from a program.

    python build_library.py                  # -> library/moves.json + library/README.md

The moves that came from Hitec's template and Matt Bauer's demo (no licence to share) are
rebuilt by design_moves.py under the same names (Decision 0027); the program below still
supplies the owner's own 2009 moves (pushup, jump, wave, ...).

Run it once to create the library. After that the library is the source: edit
library/moves.json (or add moves to it), then run gen_bas.py to produce the roboBASIC
subroutines. Running this again OVERWRITES moves.json, but keeps each move's
"status", "robot_tested" and "notes" from the existing file.

What counts as a move: a routine that a remote key, the main loop or the fall recovery
calls (GOSUB), or a routine with motion that nothing calls. Its sub-steps (left_shift1 ...)
are folded into it. Routines whose motion is identical become one move with aliases.

Servo values are stored exactly as the program had them (roboBASIC numbers), and ONLY for
the servos each MOVE set: a regenerated MOVE leaves the others alone, which matters for
the dart trigger (ch 16). Joint angles for the simulator come from joint_map.csv.
"""

import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "..", "..", "Software"))   # the shared engines: jsonc.py
import jsonc   # noqa: E402  (JSON files with // comments)
import robots  # noqa: E402  (the robot's variants and add-ons: Software/robots.py)
import addons  # noqa: E402  (its add-ons' files, and their channels by name: Software/addons.py)
sys.path.insert(0, os.path.join(REPO, "..", "..", "Software", "Simulation", "physics"))
import weights  # noqa: E402  (what a variant weighs and can do, from its add-ons: proposal 0091)
from bas_moves import Program, STANDARD_POSE   # noqa: E402
import check_moves as cm                                       # noqa: E402
import design_moves as dm                                      # noqa: E402

# Frozen copy: Owner-Safe-Start.bas now calls the library itself (switch_program.py)
DEFAULT_BAS = os.path.join(HERE, "library", "source", "Owner-Safe-Start-2026-11-12.bas")
HITEC = os.path.join(REPO, "Software", "roboBasic", "Overall-Template-v272-fixed.bas")
BAUER = os.path.join(REPO, "Third-Party", "Software", "roboBasic", "Previous-Owner", "Exercise.bas")   # out of git: optional
LIB_DIR = os.path.join(HERE, "library")

# Program logic, not moves: they read sensors or keys and then call moves.
LOGIC = {"self_test", "check_ad", "test_failed", "failed_wait", "test_passed", "dart_status",
         "batt_read", "batt_pct", "batt_show", "key_note", "show_sensor", "sonar_step",
         "sonar_walk", "sonar_fault", "sonar_read", "robot_voltage", "fall_check",
         "robot_tilt", "tilt_low", "tilt_high", "cant_get_up", "cant_wait"}
ADDONS = addons.in_folder(os.path.join(REPO, "Addons"))   # its own add-ons, by id: their channels come from there
TRIGGER_CH = addons.channel_named(ADDONS["dart-launcher"], "trigger")   # the dart launcher's trigger (hazard G1)
BODY = {0, 1, 2, 3, 4, 6, 7, 8, 12, 13, 14, 18, 19, 20, 21, 22}   # the 16 stock servos
_SIT = dm.raw(dm.sit().angles())
SIT_POSE = [100 if v is None else v for v in _SIT[0:6]]   # sit_down_pose's legs (design_moves.py)
END_IGNORE = {5, 9, 10, 11, 15, 16, 17, 23}        # spare, grip, dart launcher: not part of a "pose"


def move_status(prev, check_result):
    """A move's status, worked out again on every variant from its balance check: "needs review"
    if the check flags it, else "simulated". Only a robot test is kept (status and the date in
    robot_tested are set by hand after testing on the robot)."""
    if prev.get("robot_tested"):
        return prev.get("status") or "robot-tested"
    return "needs review" if check_result in ("TIPS", "check") else "simulated"


def labels_in(path):
    if not os.path.isfile(path):
        return set()
    with open(path, encoding="latin-1") as f:
        return {m.group(1).lower() for m in re.finditer(r"^([A-Za-z_]\w*):", f.read(), re.M)}


from check import call_graph   # noqa: E402,F401  (the shared roboBASIC check's: who calls each label)


def key_names(prog, raw_lines):
    """k11 -> '^ 1' from the comment on the label line."""
    out = {}
    for name, i in prog.labels.items():
        if re.match(r"^k\d+$", name):
            c = raw_lines[i].split("'", 1)
            out[name] = c[1].strip() if len(c) > 1 else ""
    return out


def end_pose(raw):
    keep = [c for c in range(24) if c not in END_IGNORE]
    if all(raw[c] == STANDARD_POSE[c] for c in keep):
        return "standard"
    if raw[0:6] == SIT_POSE and raw[18:24] == SIT_POSE:
        return "sit"
    return "own pose"


def signature(frames):
    return json.dumps([(f["set"], [f["raw"][c] for c in f["set"]], f["speed"], f["highspeed"],
                        f["hold_s"]) for f in frames])


def frame_entry(fr):
    servos = [fr["raw"][c] if c in fr["set"] else None for c in range(24)]
    e = {"speed": None if fr.get("speed_inherited") else fr["speed"], "servos": servos}
    if fr["highspeed"]:
        e["highspeed"] = True
    if fr["hold_s"]:
        e["hold_ms"] = int(round(fr["hold_s"] * 1000))
    e["line"] = fr["line"]
    return e


def write_json(path, lib):
    """moves.json with one frame per line, so it reads like the MOVE lines."""
    out = ["{", f'  "about": {json.dumps(lib["about"])},', f'  "source": {json.dumps(lib["source"])},',
           '  "moves": [']
    for n, mv in enumerate(lib["moves"]):
        out.append("    {")
        items = [(k, v) for k, v in mv.items() if k != "frames"]
        for k, v in items:
            out.append(f'      {json.dumps(k)}: {json.dumps(v)},')
        out.append('      "frames": [')
        for i, fr in enumerate(mv["frames"]):
            out.append("        " + json.dumps(fr, separators=(", ", ": ")) + ("," if i < len(mv["frames"]) - 1 else ""))
        out.append("      ]")
        out.append("    }" + ("," if n < len(lib["moves"]) - 1 else ""))
    out += ["  ]", "}"]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bas", default=DEFAULT_BAS)
    a = ap.parse_args()

    prog = Program(a.bas)
    with open(a.bas, encoding="latin-1") as f:
        raw_lines = f.read().replace("\r", "").split("\n")
    callers, owner = call_graph(prog)
    keys = key_names(prog, raw_lines)
    hitec, bauer = labels_in(HITEC), labels_in(BAUER)
    robot = cm.Robot(cm.URDF, os.path.join(HERE, "joint_map.csv"))

    old = {}
    lib_path = os.path.join(LIB_DIR, "moves.json")
    if os.path.isfile(lib_path):
        for mv in json.load(open(lib_path, encoding="utf-8"))["moves"]:
            old[mv["name"]] = mv

    runs = {}
    for name in prog.labels:
        if re.match(r"^k\d+$", name) or name in LOGIC or name in {"main", "main1", "ir_check",
                                                                    "action_proc", "main_exit"}:
            continue
        frames, notes = prog.run(name)
        # The dart trigger (ch 16) is a dart action, not a body move: the program does it
        # (MOVE G6C,,,,,n, depending on whether the dart is loaded), so library moves never
        # touch it and can't fire a loaded dart.
        trig = False
        kept = []
        for f in frames:
            if TRIGGER_CH in f["set"]:
                trig = True
                f = dict(f, set=[c for c in f["set"] if c != TRIGGER_CH])
                if not f["set"] and not f["hold_s"]:
                    continue                       # it only moved the trigger
            kept.append(f)
        frames = kept
        if trig:
            notes = list(notes) + ["trigger frames left to the program"]
        if frames:
            runs[name] = (frames, notes, list(prog.last_branches))

    # labels with no statements of their own (placeholders that fall into the next label)
    has_body = {o for o, t in zip(owner, prog.lines) if t and not re.match(r"^[A-Za-z_]\w*:\s*$", t)}
    empty = [n for n in runs if n not in has_body]

    def is_top(name):
        if name in empty:
            return False
        cs = {(c, kw) for c, kw in callers.get(name, set()) if not (kw == "falls into" and c in empty)}
        if not cs:
            return True                                    # nothing calls it: a move of its own
        return any(c not in runs for c, kw in cs if kw != "falls into")

    top = [n for n in sorted(runs, key=prog.labels.get) if is_top(n)]
    groups = {}
    for n in top:
        groups.setdefault(signature(runs[n][0]), []).append(n)

    moves = []
    for names in groups.values():
        # the name to keep: the one keys call, else the last in a fall-through chain
        called = [n for n in names if any(re.match(r"^k\d+$", c or "") for c, _ in callers.get(n, ()))]
        name = sorted(called, key=len)[0] if called else names[-1]   # plain name over sit_down_pose16
        frames, notes, branches = runs[name]
        fr2, _, results = cm.analyse(robot, prog, name)
        status, worst, first = cm.routine_status(name, results, fr2)
        used = []
        for n in names:
            for c, kw in sorted(callers.get(n, ()), key=lambda x: (x[0] or "")):
                if c and re.match(r"^k\d+$", c):
                    used.append(f"{c} ({keys.get(c, '')})".replace(" ()", ""))
                elif c and c not in runs and kw != "falls into":
                    used.append(c)
        origin = ("Hitec template" if name in hitec else
                  "Matt Bauer exercises" if name in bauer else "owner")
        where = first["line"] if status in ("TIPS", "floor") else worst["line"]
        prev = old.get(name, {})
        mv = {
            "name": name,
            "aliases": [n for n in names if n != name],
            "origin": origin,
            "source": f"{os.path.basename(a.bas)} line {prog.labels[name] + 1}",
            "used_by": sorted(set(used)) or ["nothing (not called)"],
            # a move whose first frame sets every body servo doesn't depend on the pose before it
            "start": "any" if set(frames[0]["set"]) >= BODY else "standard",
            "end": end_pose(frames[-1]["raw"]),
            "floor": status == "floor",
            "sets_trigger": any(TRIGGER_CH in f["set"] for f in frames),
            "check": {"result": status, "worst_margin_mm": worst["margin_mm"], "at_line": where},
            "status": move_status(prev, status),
            "robot_tested": prev.get("robot_tested"),
            "notes": prev.get("notes", ""),
            "time_s": round(sum(f["move_s"] + f["hold_s"] for f in frames), 1),
            "frames": [frame_entry(f) for f in frames],
        }
        auto = []
        if any(n.startswith("stopped") for n in notes):
            auto.append("Loops until a key or sensor: stored up to the loop.")
        if "trigger frames left to the program" in notes:
            auto.append("The program's routine also moves the dart trigger (ch 16); that part stays "
                        "in the program, the library move doesn't touch it.")
        own_ifs = sorted({b for b in branches if owner[b - 1] not in LOGIC        # not sensor logic
                          and not re.match(r"^IF\s+Fallen\b", prog.lines[b - 1], re.I)})  # nor the fall guard
        if own_ifs:
            auto.append("The program's routine has IF logic (line " + ", ".join(map(str, own_ifs[:6]))
                        + "): this is the path taken with the program's settings and no sensor input.")
        mv["auto_notes"] = " ".join(auto)     # rebuilt every time; "notes" is yours and is kept
        if any(f.get("speed_inherited") for f in frames):
            mv["speed_from_caller"] = True
        moves.append(mv)

    moves.sort(key=lambda m: prog.labels[m["name"]])
    copied = [m["name"] for m in moves if m["origin"] in ("Hitec template", "Matt Bauer exercises")]
    designed = designed_moves(robot, old)
    missing = [n for n in copied if n not in {m["name"] for m in designed}]
    if missing:
        sys.exit(f"no designed replacement for {', '.join(missing)}: add them to design_moves.py")
    moves = designed + [m for m in moves if m["name"] not in copied]
    moves += dart_moves(robot, old)
    moves += calibration_moves(robot, old)
    moves += yaw_moves(robot, old)
    moves += jump_moves(robot, old)
    walk = next(m for m in moves if m["name"] == "forward_walk")
    moves += walk_style_moves(robot, old, walk)
    hold_yaw_centre(moves)                                # before dances copy library frames
    moves += dance_moves(robot, old, {m["name"]: m for m in moves})
    hold_yaw_centre(moves)
    keep_trigger_out(moves)                               # hazard G1, whatever a move copied
    add_variants(robot, moves, robots.robot("Humanoid/RoboNova1"))
    lib = {"about": "RoboNova-1 move library. Servo values are roboBASIC numbers (100 = centre) "
                    "for channels 0-23; null = this MOVE leaves that servo alone. Made by "
                    "build_library.py (design_moves.py for most moves); then run gen_bas.py. "
                    "See README.md.",
           "source": "design_moves.py, and the owner's moves from "
                     + os.path.relpath(a.bas, REPO).replace("\\", "/"),
           "moves": moves}
    os.makedirs(LIB_DIR, exist_ok=True)
    write_json(lib_path, lib)
    sub = len(runs) - len(top)
    print(f"{len(moves)} moves ({sum(len(m['aliases']) for m in moves)} aliases merged, "
          f"{sub - len(empty)} sub-steps folded in, {len(empty)} empty labels skipped: "
          f"{', '.join(empty)}) -> {os.path.relpath(lib_path, REPO)}")
    write_index(lib, os.path.join(LIB_DIR, "README.md"))


CAL_NOTES = {
    "cal_zero": "Every servo to 100, the zero-point pose: arms straight out sideways, knees "
                "bent (about 85 deg if the mapping is right). Hold the robot from behind: it "
                "may lean back.",
    "cal_arms_forward": "Both arms straight out in front at shoulder height, for the touch test.",
    "cal_wiggle_arms": "Each arm servo in turn +20 and back (ch 6, 7, 8, 9, 12, 13, 14, 15): "
                       "shows which way each one turns.",
    "cal_wiggle_legs": "Each leg servo in turn +20 and back (ch 0-4, then 18-22). "
                       "HOLD THE ROBOT UP BY THE CHEST, legs hanging: standing, it would tip "
                       "(the balance check says so).",
    "cal_arm_swing": "Both arms forward 90 and back, at the caller's SPEED (it has no SPEED line of its own): "
                     "the speed test films it at SPEED 3, 6, 10 and 15.",
}


YAW_CH = tuple(addons.channel_named(ADDONS["swivelhips"], s) for s in ("left", "right"))   # SwivelHips' hip-yaw servos
YAW_CENTRE = 100          # feet pointing straight ahead (check with the probe once fitted)
YAW_STEP = 20             # raw units per turn; about 1 degree each on an HSR-8498HB: a GUESS
YAW_OUT = {YAW_CH[0]: +1, YAW_CH[1]: +1}   # +1 = a higher number turns that foot's toes OUTWARD: ASSUMED, check
                          # with the probe (Hold the left one, jog +) and flip here if it's the other way
# Lean onto the right leg, then lift the left foot (design_moves.py, balance-checked there)
def _legs(pose):
    r = dm.raw(pose.angles())
    return {"L": r[0:5], "R": r[18:23]}


_ST = dm.stance()
STAND = _legs(_ST)
LEAN_R = _legs(dm.weight_on(_ST, "R"))
LIFT_L = _legs(dm.lifted(dm.weight_on(_ST, "R"), "L"))


def hold_yaw_centre(moves):
    """Channels 5 and 23 have no servo on a stock robot, but the factory moves still send them
    60 or 70. With SwivelHips fitted that would twist both feet 30-40 degrees, so the library
    holds them at centre instead (no change on a stock robot: nothing is plugged in there)."""
    for mv in moves:
        if mv["name"].startswith("yaw_"):
            continue
        for fr in mv["frames"]:
            for c in YAW_CH:
                if fr["servos"][c] is not None:
                    fr["servos"][c] = YAW_CENTRE


def yaw_moves(robot, old):
    """SwivelHips turns on the spot (the power-hips variant). Turning left, for example:
    lean right, lift the left foot, turn its toes out, put it down; lean left, lift the right
    foot, and bring the left hip back to centre: the body turns over the planted left foot.
    The balance check can't see yaw (the model has no hip-yaw joint), so it checks only the
    leaning and lifting, which come from foot_up."""
    def frame(prev, changes, speed, hold_ms=0):
        raw = list(prev)
        for ch, v in changes.items():
            raw[ch] = max(10, min(190, v))
        delta = max(abs(a - b) for a, b in zip(raw, prev))
        return {"raw": raw, "set": sorted(changes), "speed": speed, "highspeed": False,
                "move_s": round(delta / (300.0 * speed / 15), 3), "hold_s": hold_ms / 1000,
                "line": 0, "speed_inherited": False}

    def legs(pose, mirror):
        a, b = (pose["R"], pose["L"]) if mirror else (pose["L"], pose["R"])
        d = dict(zip(range(0, 5), a))
        d.update(dict(zip(range(18, 23), b)))
        return d

    out = []
    for name, mirror in (("yaw_left", False), ("yaw_right", True)):
        first, second = YAW_CH if not mirror else YAW_CH[::-1]   # the foot that turns out first
        out_v = YAW_CENTRE + YAW_OUT[first] * YAW_STEP
        steps = [
            ({**legs(STAND, mirror), YAW_CH[0]: YAW_CENTRE, YAW_CH[1]: YAW_CENTRE}, 5, 0),
            (legs(LEAN_R, mirror), 5, 0),                       # weight onto the other leg
            (legs(LIFT_L, mirror), 5, 0),                       # lift the turning foot
            ({first: out_v}, 4, 200),                           # toes out
            (legs(LEAN_R, mirror), 5, 0),                       # put it down
            (legs(STAND, mirror), 5, 0),
            (legs(LEAN_R, not mirror), 5, 0),                   # weight onto the turned foot
            (legs(LIFT_L, not mirror), 5, 0),                   # lift the other one
            ({first: YAW_CENTRE}, 4, 200),                      # hip back to centre: body turns
            (legs(LEAN_R, not mirror), 5, 0),                   # put it down
            (legs(STAND, not mirror), 5, 0),
        ]
        frames, prev = [], list(STANDARD_POSE)
        for changes, speed, hold in steps:
            f = frame(prev, changes, speed, hold)
            frames.append(f)
            prev = f["raw"]
        frames, results = cm.analyse_frames(robot, frames)
        status, worst, _ = cm.routine_status(name, results, frames)
        prev = old.get(name, {})
        side = "left" if not mirror else "right"
        out.append({
            "name": name, "aliases": [], "origin": "SwivelHips",
            "source": "build_library.py (yaw moves)", "used_by": ["Mapping-Robot.bas (HAS_YAW = 1)"],
            "start": "standard", "end": end_pose(frames[-1]["raw"]), "floor": False,
            "sets_trigger": False,
            "check": {"result": status, "worst_margin_mm": worst["margin_mm"], "at_line": 0},
            "status": move_status(prev, status),
            "robot_tested": prev.get("robot_tested"), "notes": prev.get("notes", ""),
            "time_s": round(sum(f["move_s"] + f["hold_s"] for f in frames), 1),
            "frames": [frame_entry(f) for f in frames],
            "auto_notes": (f"NEEDS SWIVELHIPS (hip-yaw servos on ch {YAW_CH[0]} and {YAW_CH[1]}). Turns {side} about "
                           f"{YAW_STEP} degrees on the spot (a guess: measure it). The {side} foot "
                           f"turns out (ch {first} to {out_v}) while lifted, then its hip comes back "
                           "to centre with that foot planted, turning the body. The balance check "
                           "can't model yaw; it checks the leaning and lifting only. On a stock "
                           "robot it just shifts its weight and lifts each foot."),
        })
    return out


WALK_GROUPS = {"stride": (1, 3, 19, 21), "lift": (2, 20), "sway": (0, 4, 18, 22), "swing": (6, 12)}


def walk_style_moves(robot, old, walk):
    """Walk styles (walk_styles.json): forward_walk with its keyframes reshaped per joint
    group, then balance-checked like any other move."""
    path = os.path.join(HERE, "walk_styles.json")
    if not os.path.isfile(path):
        return []
    styles = jsonc.load(path)["styles"]
    base = walk["frames"]
    ready = list(base[0]["servos"])
    out = []
    for name, st in styles.items():
        frames, prev, speed = [], list(STANDARD_POSE), 5
        for k, fr in enumerate(base):
            inner = 0 < k < len(base) - 1                   # first and last: the ready pose, unchanged
            raw = list(prev)
            for c, v in enumerate(fr["servos"]):
                if v is None:
                    continue
                if inner and ready[c] is not None:
                    g = next((gname for gname, chans in WALK_GROUPS.items() if c in chans), None)
                    v = ready[c] + (v - ready[c]) * (st.get(g, 1.0) if g else 1.0)
                    v += st.get("arms", {}).get(str(c), 0)
                raw[c] = max(10, min(190, int(round(v))))
            if fr["speed"] is not None:
                speed = max(1, min(15, int(round(fr["speed"] * st.get("speed", 1.0)))))
            hold = st.get("pause_ms", 0) if inner and fr["speed"] in (10, None) else 0
            changes = {c: raw[c] for c, v in enumerate(fr["servos"]) if v is not None}
            if inner:
                changes.update({int(c): raw[int(c)] for c in st.get("arms", {})})
            delta = max(abs(a - b) for a, b in zip(raw, prev)) or 1
            frames.append({"raw": raw, "set": sorted(changes), "speed": speed, "highspeed": False,
                           "move_s": round(delta / (300.0 * speed / 15), 3), "hold_s": hold / 1000,
                           "line": 0, "speed_inherited": False})
            prev = raw
        frames, results = cm.analyse_frames(robot, frames)
        status, worst, _ = cm.routine_status("walk_" + name, results, frames)
        mv_name = "walk_" + name
        prevm = old.get(mv_name, {})
        out.append({
            "name": mv_name, "aliases": [], "origin": "walk style",
            "source": "walk_styles.json + forward_walk", "used_by": ["walk styles"],
            "start": "standard", "end": end_pose(frames[-1]["raw"]), "floor": False,
            "sets_trigger": False,
            "check": {"result": status, "worst_margin_mm": worst["margin_mm"], "at_line": 0},
            "status": move_status(prevm, status),
            "robot_tested": prevm.get("robot_tested"), "notes": prevm.get("notes", ""),
            "time_s": round(sum(f["move_s"] + f["hold_s"] for f in frames), 1),
            "frames": [frame_entry(f) for f in frames],
            "mood": st.get("mood", ""), "stride": st.get("stride", 1.0),
            "auto_notes": (f"Walk style '{name}' (mood: {st.get('mood', '')}): forward_walk with stride "
                           f"x{st.get('stride', 1)}, knee lift x{st.get('lift', 1)}, sway x{st.get('sway', 1)}, "
                           f"arm swing x{st.get('swing', 1)}, speed x{st.get('speed', 1)}"
                           + (f", {st['pause_ms']} ms pauses" if st.get("pause_ms") else "")
                           + ". Step length about stride x the normal walk's (a guess until filmed)."),
        })
    return out


DANCE_LEGS = {"centre": STAND, "lean_right": LEAN_R, "lean_left": _legs(dm.weight_on(_ST, "L"))}


def dance_moves(robot, old, by_name):
    """Dances (dances.json): beats of library moves and poses, made into one move each and
    balance-checked as a whole."""
    path = os.path.join(HERE, "dances.json")
    if not os.path.isfile(path):
        return []
    dances = jsonc.load(path)["dances"]

    def flat(beats):
        for b in beats:
            if "repeat" in b:
                for _ in range(b["repeat"]):
                    yield from flat(b["beats"])
            else:
                yield b

    out = []
    for name, d in dances.items():
        frames, prev, speed = [], list(STANDARD_POSE), 5

        def add(raw, changes, sp, hold_ms, line=0):
            nonlocal prev
            delta = max(abs(a - b) for a, b in zip(raw, prev)) or 1
            frames.append({"raw": raw, "set": sorted(changes), "speed": sp, "highspeed": False,   # noqa: B023 (only called in this loop pass)
                           "move_s": round(delta / (300.0 * sp / 15), 3), "hold_s": hold_ms / 1000,
                           "line": line, "speed_inherited": False})
            prev = raw

        for b in flat(d["beats"]):
            if "move" in b:
                mv = by_name[b["move"]]
                if mv["start"] == "standard" and prev[:24] != list(STANDARD_POSE)[:24]:
                    add(list(STANDARD_POSE), range(24), 5, 0)        # moves that need it start standing
                for fr in mv["frames"]:
                    if fr["speed"] is not None:
                        speed = fr["speed"]
                    raw = [prev[c] if v is None else v for c, v in enumerate(fr["servos"])]
                    add(raw, [c for c, v in enumerate(fr["servos"]) if v is not None], speed,
                        fr.get("hold_ms", 0))
                continue
            raw, changes = list(prev), set()
            if "legs" in b:
                legs = DANCE_LEGS[b["legs"]]
                for c, v in zip(range(0, 5), legs["L"]):
                    raw[c] = v
                    changes.add(c)
                for c, v in zip(range(18, 23), legs["R"]):
                    raw[c] = v
                    changes.add(c)
            for side, chans in (("L", (6, 7, 8)), ("R", (12, 13, 14))):
                for c, v in zip(chans, b.get(side) or []):
                    if v is not None:
                        raw[c] = max(10, min(190, v))
                        changes.add(c)
            speed = max(1, min(15, b.get("speed", speed)))
            add(raw, changes, speed, b.get("hold_ms", 0))
        if prev != list(STANDARD_POSE):
            add(list(STANDARD_POSE), range(24), 5, 0)                # end standing
        frames, results = cm.analyse_frames(robot, frames)
        status, worst, _ = cm.routine_status("dance_" + name, results, frames)
        mv_name = "dance_" + name
        prevm = old.get(mv_name, {})
        out.append({
            "name": mv_name, "aliases": [], "origin": "dance",
            "source": "dances.json", "used_by": ["dances"],
            "start": "standard", "end": end_pose(frames[-1]["raw"]), "floor": False,
            "sets_trigger": False,
            "check": {"result": status, "worst_margin_mm": worst["margin_mm"], "at_line": 0},
            "status": move_status(prevm, status),
            "robot_tested": prevm.get("robot_tested"), "notes": prevm.get("notes", ""),
            "time_s": round(sum(f["move_s"] + f["hold_s"] for f in frames), 1),
            "frames": [frame_entry(f) for f in frames],
            "mood": d.get("mood", ""),
            "auto_notes": f"Dance '{name}': {d.get('mood', '')}. Starts and ends in the standard pose.",
        })
    return out


PROGRAMS = os.path.join(REPO, "Software", "roboBasic")   # where the programs are made: their templates' move lists


def callers_of():
    """Which generated programs call each move (their template's move list, and the routines)."""
    out = {}
    for f in sorted(os.listdir(PROGRAMS)):
        if f.endswith(".template.moves.txt") and not f.startswith("Owner-Safe-Start"):
            prog = f.replace(".template.moves.txt", ".bas")
            for n in open(os.path.join(PROGRAMS, f), encoding="utf-8").read().replace("\n", ",").split(","):
                if n.strip():
                    out.setdefault(n.strip(), []).append(prog)
    routines = jsonc.load(os.path.join(HERE, "routines.json"))["routines"]
    for r in routines.values():
        for st in r["steps"]:
            if st.get("move"):
                out.setdefault(st["move"], []).append("Routines.bas")
    return {k: sorted(set(v)) for k, v in out.items()}


def designed_moves(robot, old):
    """The moves design_moves.py makes, balance-checked like any other."""
    used = callers_of()
    out = []
    for name, d in dm.design().items():
        frames, prev = [], list(STANDARD_POSE)
        for r, speed, hold in d.steps:
            raw = [p if v is None else v for p, v in zip(prev, r)]
            delta = max(abs(a - b) for a, b in zip(raw, prev)) or 1
            frames.append({"raw": raw, "set": [c for c, v in enumerate(r) if v is not None], "speed": speed,
                           "highspeed": False, "move_s": round(delta / (300.0 * speed / 15), 3),
                           "hold_s": hold / 1000, "line": 0, "speed_inherited": False})
            prev = raw
        frames, results = cm.analyse_frames(robot, frames)
        status, worst, _ = cm.routine_status(name, results, frames)
        prevm = old.get(name, {})
        mine = prevm.get("source", "").startswith("design_moves")    # keep notes only on the rebuilt move
        mv = {
            "name": name, "aliases": [], "origin": "project",
            "source": "design_moves.py (rebuilt 2026-11-19, Decision 0027)",
            "used_by": used.get(name, ["nothing (not called)"]),
            "start": d.start, "end": end_pose(frames[-1]["raw"]), "floor": status == "floor",
            "sets_trigger": False,
            "check": {"result": status, "worst_margin_mm": worst["margin_mm"], "at_line": 0},
            "status": move_status(prevm if mine else {}, status),
            "robot_tested": prevm.get("robot_tested") if mine else None,
            "notes": prevm.get("notes", "") if mine else "",
            "time_s": round(sum(f["move_s"] + f["hold_s"] for f in frames), 1),
            "frames": [frame_entry(f) for f in frames],
            "auto_notes": d.notes,
        }
        if d.review and not mv["robot_tested"]:
            mv["status"], mv["review_reason"] = "needs review", d.review
        out.append(mv)
    return out


def keep_trigger_out(moves):
    """Hazard G1: only dart_load and dart_fire may set the dart trigger (ch 16). Moves that copy
    full poses (the dances took the standard pose's 24 values) would otherwise set it to 100,
    which releases a loaded dart."""
    for mv in moves:
        if mv["name"] in ("dart_load", "dart_fire"):
            continue
        for fr in mv["frames"]:
            fr["servos"][DART_CH] = None
        mv["sets_trigger"] = False
        mv["frames"] = [f for f in mv["frames"] if any(v is not None for v in f["servos"]) or f.get("hold_ms")]


# What a move needs, by what an add-on gives (Software/addons.py GIVES), and the floor contacts it uses
# (back, front, hands, roll): with the move (proposal 0091, step 4b).
NEEDS = {
    "dart_load": ["launches"], "dart_fire": ["launches"], "dart_aim": ["launches"],
    "yaw_left": ["hip_yaw"], "yaw_right": ["hip_yaw"],
    "grab": [{"gives": "grip", "mount": "hand_l"}],
}
CONTACTS = {
    "backward_standup": ["back", "front", "hands"], "lay_leglift": ["back"], "bridge_leglift": ["back"],
    "crunches": ["back"], "back_tumbling": ["back", "roll", "front", "hands"],
    "forward_tumbling": ["roll", "front", "hands"], "left_tumbling": ["back", "roll", "front", "hands"],
    "righ_tumbling": ["back", "roll", "front", "hands"], "forward_standup": ["front", "hands"],
    "pushup": ["front", "hands"], "begin_pushup": ["front", "hands"], "handstanding": ["hands", "front"],
    "kneelingleglift": ["hands"],
}


def add_variants(robot, moves, rb):
    """For every move: what it needs and its contacts (NEEDS, CONTACTS above); and for every variant of
    the robot rb: valid or not, why and warn (weights.validity, from its add-ons), and the balance check
    again with its weight (weights.weights). Adds needs, contacts and variants to each move."""
    for mv in moves:
        mv["needs"] = NEEDS.get(mv["name"], [])
        mv["contacts"] = CONTACTS.get(mv["name"], [])
        mv["variants"] = {}
    for key in rb.variants():
        robot.set_extra(weights.weights(rb, key))
        for mv in moves:
            can = weights.validity(rb, key, mv)
            why, warn = can["why"], can["warn"]
            raw, frames = list(STANDARD_POSE), []
            for f in mv["frames"]:
                raw = [r if v is None else v for r, v in zip(raw, f["servos"])]
                frames.append({"raw": list(raw), "line": f["line"], "set": [], "move_s": 0, "hold_s": 0})
            frames, results = cm.analyse_frames(robot, frames)
            status, worst, _ = cm.routine_status(mv["name"], results, frames)
            mv["variants"][key] = {"valid": not why, "why": why, "warn": warn, "check": status,
                                   "worst_margin_mm": worst["margin_mm"]}
    robot.set_extra([])


DART_CH = TRIGGER_CH      # the dart launcher's trigger servo (Addons/Dart-Launcher): 160 cocked, 100 released
DART_NOTES = {
    "dart_load": "DART LAUNCHER ONLY. Cocks the catch (ch 16 to 160) so a dart can be pushed in and held. "
                 "Ch 16 must be switched on first (MOTOR 16), as Owner-Safe-Start's dart_load does. "
                 "The body doesn't move.",
    "dart_fire": "DART LAUNCHER ONLY. Releases the catch (ch 16 to 100): FIRES a loaded dart. Only on a "
                 "deliberate key, aimed away from people (Development/Hazard-Log.md G1); never in a "
                 "routine, a course or a mapping run (check_all.py refuses that). The body doesn't move.",
}


def dart_moves(robot, old):
    """The dart launcher's two moves: only the trigger servo (ch 16) moves, the body stays put.
    The aim is dart_aim. Hazard-Log.md G1 says where they may be used."""
    std = list(STANDARD_POSE)
    out = []
    for name, value in (("dart_load", 160), ("dart_fire", 100)):
        raw = list(std)
        raw[DART_CH] = value
        frames = [{"raw": raw, "set": [DART_CH], "speed": 10, "highspeed": False, "move_s": 0.3,
                   "hold_s": 0.3, "line": 0, "speed_inherited": False}]
        frames, results = cm.analyse_frames(robot, frames)
        status, worst, first = cm.routine_status(name, results, frames)
        prev = old.get(name, {})
        out.append({
            "name": name, "aliases": [], "origin": "dart launcher",
            "source": "build_library.py (dart moves), from the program's dart_load",
            "used_by": ["Owner-Safe-Start.bas keys 1 and 3 (its own dart_load routine)"],
            "start": "any", "end": "own pose", "floor": False, "sets_trigger": True,
            "check": {"result": status, "worst_margin_mm": worst["margin_mm"], "at_line": 0},
            "status": move_status(prev, status),
            "robot_tested": prev.get("robot_tested"), "notes": prev.get("notes", ""),
            "time_s": round(sum(f["move_s"] + f["hold_s"] for f in frames), 1),
            "frames": [frame_entry(f) for f in frames],
            "auto_notes": DART_NOTES[name],
        })
    return out


JUMP_NOTES = (
    "A FORWARD JUMP, IMPRACTICAL FOR NOW: a deep crouch (design_moves.py's squat), the arms "
    "swung forward, then the legs snap straight. Rebuilt on the project's own poses (Decision "
    "0027); the earlier version, from Hitec's jump, fell in every physics run "
    "(Simulation/physics/search_jump.py). Not used by any program on its own: "
    "Mapping-Robot.bas's J only. Try it on a soft mat, held.")


def jump_moves(robot, old):
    """jump_forward: see JUMP_NOTES (and physics/search_jump.py's jump_frames)."""
    def frame(prev, changes, speed, hold_ms, highspeed=False):
        raw = list(prev)
        for ch, v in changes.items():
            raw[ch] = max(10, min(190, v))
        delta = max(abs(a - b) for a, b in zip(raw, prev))
        return {"raw": raw, "set": sorted(changes), "speed": speed, "highspeed": highspeed,
                "move_s": round(delta / (300.0 * speed / 15), 3), "hold_s": hold_ms / 1000,
                "line": 0, "speed_inherited": False}

    def legs(pose):
        r = dm.raw(pose.angles())
        return {c: r[c] for c in (1, 2, 3, 19, 20, 21)}
    crouch = legs(dm.balanced(dm.Pose(dm.KNEE_SIT), "both"))
    push = legs(dm.Pose(5.0))                      # legs nearly straight
    std = list(STANDARD_POSE)
    arms_fwd = {6: 150, 7: std[7], 8: std[8], 12: 150, 13: std[13], 14: std[14]}
    arms_std = {c: std[c] for c in (6, 7, 8, 12, 13, 14)}
    land = {c: std[c] for c in (1, 2, 3, 19, 20, 21)}
    frames, raw = [], list(STANDARD_POSE)
    for changes, speed, hold, hs in ((crouch, 10, 500, False),                  # a deep crouch
                                     ({**crouch, **arms_fwd}, 6, 200, False),    # arms forward, lean
                                     (push, 15, 300, True),                      # push, as fast as it goes
                                     ({**land, **arms_std}, 10, 300, False)):    # land standing
        f = frame(raw, changes, speed, hold, hs)
        frames.append(f)
        raw = f["raw"]
    frames, results = cm.analyse_frames(robot, frames)
    status, worst, _ = cm.routine_status("jump_forward", results, frames)
    prev = old.get("jump_forward", {})
    return [{
        "name": "jump_forward", "aliases": [], "origin": "project",
        "source": "build_library.py (jump_moves), on design_moves.py's poses",
        "used_by": ["Mapping-Robot.bas (J)"],
        "start": "standard", "end": end_pose(frames[-1]["raw"]), "floor": False, "sets_trigger": False,
        "check": {"result": status, "worst_margin_mm": worst["margin_mm"], "at_line": 0},
        "status": "needs review" if not prev.get("robot_tested") else move_status(prev, status),
        "review_reason": "physics simulation: every real jump falls (search_jump.py)",
        "robot_tested": prev.get("robot_tested"), "notes": prev.get("notes", ""),
        "time_s": round(sum(f["move_s"] + f["hold_s"] for f in frames), 1),
        "frames": [frame_entry(f) for f in frames],
        "auto_notes": JUMP_NOTES,
    }]


def calibration_moves(robot, old):
    """Moves for Calibration.bas (the filmed calibration routine), built from the standard pose."""
    def frame(prev, changes, speed, hold_ms):
        raw = list(prev)
        for ch, v in changes.items():
            raw[ch] = max(10, min(190, v))
        delta = max(abs(a - b) for a, b in zip(raw, prev))
        return {"raw": raw, "set": sorted(changes), "speed": speed, "highspeed": False,
                "move_s": round(delta / (300.0 * speed / 15), 3), "hold_s": hold_ms / 1000,
                "line": 0, "speed_inherited": False}

    std = list(STANDARD_POSE)
    defs = {}
    zero = dict.fromkeys(BODY | {9, 15}, 100)
    # SPEED 6, held 1 s: the programs hold it after (the zero-point film of 2026-12-10 showed SPEED 3 and a 6 s
    # hold here, plus the program's own, made the check mostly waiting).
    defs["cal_zero"] = [frame(std, zero, 6, 1000)]
    defs["cal_arms_forward"] = [frame(std, {6: 190, 7: 30, 8: 100, 12: 190, 13: 30, 14: 100}, 3, 0)]
    # The speed test's swing: both shoulders (ch 6, 12) forward 90 and back, at the CALLER's SPEED (no SPEED
    # line of its own, unlike every other move), so filming it at SPEED 3, 6, 10 and 15 measures each one.
    up = frame(std, {6: 190, 12: 190}, 8, 1000)
    down = frame(up["raw"], {6: std[6], 12: std[12]}, 8, 1000)
    defs["cal_arm_swing"] = [dict(f, speed_inherited=True) for f in (up, down)]
    for name, chans in (("cal_wiggle_arms", [6, 7, 8, 9, 12, 13, 14, 15]),
                        ("cal_wiggle_legs", [0, 1, 2, 3, 4, 18, 19, 20, 21, 22])):
        fr, prev = [], std
        for ch in chans:
            a = frame(prev, {ch: std[ch] + 20}, 3, 1000)
            b = frame(a["raw"], {ch: std[ch]}, 3, 500)
            fr += [a, b]
            prev = b["raw"]
        defs[name] = fr
    out = []
    for name, frames in defs.items():
        frames, results = cm.analyse_frames(robot, frames)
        status, worst, first = cm.routine_status(name, results, frames)
        prev = old.get(name, {})
        out.append({
            "name": name, "aliases": [], "origin": "calibration",
            "source": "build_library.py (calibration moves)",
            "used_by": ["Speed-Test.bas", "Calibration.bas"] if name == "cal_arm_swing" else ["Calibration.bas"],
            "start": "standard", "end": end_pose(frames[-1]["raw"]), "floor": False,
            "sets_trigger": False,
            "check": {"result": status, "worst_margin_mm": worst["margin_mm"], "at_line": 0},
            "status": move_status(prev, status),
            "robot_tested": prev.get("robot_tested"), "notes": prev.get("notes", ""),
            "time_s": round(sum(f["move_s"] + f["hold_s"] for f in frames), 1),
            "frames": [frame_entry(f) for f in frames],
            "auto_notes": CAL_NOTES[name],
        })
    return out


def write_index(lib, path):
    rows = ["# Move library", "",
            f"Built from `{lib['source']}` by `build_library.py`; edit `moves.json`, then run "
            "`gen_bas.py`. How it works: `../../README.md`.", "",
            "**Status:** *simulated* = passes the balance check; *needs review* = the check "
            "flagged it (see `../report.md`); *robot-tested* = run on the real robot (set it by "
            "hand in `moves.json`, with the date in `robot_tested`).", "",
            "| Move | Keys / callers | From | Ends in | Floor | Dart trigger | Check | Status | Time |",
            "|---|---|---|---|---|---|---|---|---|"]
    for m in lib["moves"]:
        alias = f" (= {', '.join('`' + x + '`' for x in m['aliases'])})" if m["aliases"] else ""
        c = m["check"]
        rows.append(f"| `{m['name']}`{alias} | {', '.join(m['used_by'])} | {m['origin']} | {m['end']} | "
                    f"{'yes' if m['floor'] else ''} | {'moves it' if m['sets_trigger'] else ''} | "
                    f"{c['result']} {c['worst_margin_mm']:+.0f} mm | {m['status']} | {m['time_s']} s |")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
