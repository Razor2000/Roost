#!/usr/bin/env python3
"""Robot arms' move libraries: check each move against the arm's joint limits, and turn it into
G-code for the arm's controller (Mission/Arms.md, layer 3).

A move is a list of frames; each frame sets some joints (degrees from the arm's zero pose) and
maybe the gripper (0 = closed, 100 = open). A joint a frame leaves out holds where it is. The arm's
joints' limits are in its drawing (body.json "limit_deg"), its G-code letters and units in robot.json "controller":
"gcode" (Decision 0057); its moves in the file its
"paths.arm_moves" names (Arm/Thor/moves.json). Standard library only.

    python Software/Arm/arm_moves.py Arm/Thor                 # check every move: limits, margins, time
    python Software/Arm/arm_moves.py Arm/Thor --gcode wave    # the G-code for one move (sends nothing)

Exits non-zero if any move breaks a rule. G-code is only made for an arm whose axis letters and
units are known (robot.json "controller": "gcode": "ready": true); until then it says why not.
"""

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import robots   # noqa: E402
import jsonc    # noqa: E402  (JSON files with // comments)

GRIPPER = "gripper"


def is_arm(rb):
    """True for a robot with arm moves: robot.json "arm", its controller's "gcode" and paths.arm_moves."""
    return "arm" in rb.data and "gcode" in (rb.data.get("controller") or {}) and rb.has("arm_moves")


def arm_of(rb):
    """The arm's settings, put together from where each lives (Decision 0057): every joint's limits from its drawing
    (its part named as the joint with spaces, "limit_deg"), how the controller addresses it from robot.json
    "controller": "gcode" (each joint's axis letters and units per degree, in order; the gripper's command; the
    G-code settings), and the moves' margin from "arm". {margin_deg, joints: [{name, axes, units_per_deg, min_deg,
    max_deg}], gripper?, gcode}. ValueError if a joint has no limits drawn."""
    import body                                          # Software/body.py
    g = rb.data["controller"]["gcode"]
    parts = body.parts(body.load(rb) or {}) if rb.has("body") else {}
    joints = []
    for name, addr in g["joints"].items():
        lim = (parts.get(name.replace("_", " ")) or {}).get("limit_deg")
        if lim is None:
            raise ValueError(f"{rb.name}: its drawing has no part {name.replace('_', ' ')!r} with limit_deg, for its joint {name}")
        joints.append({"name": name, "axes": addr["axes"], "units_per_deg": addr["units_per_deg"],
                       "min_deg": lim[0], "max_deg": lim[1]})
    arm = {"margin_deg": rb.data["arm"].get("margin_deg", 5), "joints": joints,
           "gcode": {k: v for k, v in g.items() if k not in ("joints", "gripper", "about")}}
    if g.get("gripper"):
        arm["gripper"] = g["gripper"]
    return arm


def load(name):
    """(arm settings, move library) for a robot with arm moves (is_arm)."""
    rb = robots.robot(name)
    if not is_arm(rb):
        raise ValueError(f"{name} has no arm moves (robot.json needs \"arm\", \"controller\": \"gcode\" and paths.arm_moves)")
    return arm_of(rb), jsonc.load(rb.path("arm_moves"))


def arms():
    """Every robot that has an arm move library."""
    return [n for n in robots.names() if is_arm(robots.robot(n))]


def _names(rb):
    """Its joints' names (and "gripper" if it has one), from its controller's "gcode"."""
    g = rb.data["controller"]["gcode"]
    return list(g["joints"]) + ([GRIPPER] if g.get("gripper") else [])


def joints_of(arm):
    return {j["name"]: j for j in arm["joints"]}


def joint_channels(rb):
    """{joint name (and "gripper"): its channel} from the arm's own body drawing, where a part is named as
    the joint with spaces ("base yaw" for base_yaw); {} for an arm with no drawing yet (proposal 0078)."""
    import body                                          # Software/body.py
    b = body.load(rb) if rb.has("body") else None
    if not b:
        return {}
    parts = body.parts(b)
    names = _names(rb)
    return {n: parts[n.replace("_", " ")]["channel"] for n in names
            if n.replace("_", " ") in parts and parts[n.replace("_", " ")].get("channel") is not None}


def drawing_problems(rb):
    """An arm's drawing: every joint (and the gripper) drawn, with a channel, under the joint's name, and every joint
    with its limits (limit_deg: Decision 0057)."""
    if not rb.has("body"):
        return [f"{rb.name}: it has no drawing (body.json), so its joints have no limits (Decision 0057)"]
    got = joint_channels(rb)
    parts = body_parts(rb)
    return ([f"{rb.name}: its drawing has no part {n.replace('_', ' ')!r} with a channel, for its joint {n}" for n in _names(rb) if n not in got]
            + [f"{rb.name}: its drawing's {n.replace('_', ' ')!r} has no limit_deg (the most the joint can turn)"
               for n in rb.data["controller"]["gcode"]["joints"] if n in got and parts[n.replace("_", " ")].get("limit_deg") is None])


def body_parts(rb):
    import body                                          # Software/body.py
    return body.parts(body.load(rb) or {}) if rb.has("body") else {}


def zero_pose(arm):
    """Every joint at 0 and the gripper closed: where the arm is after homing."""
    pose = {j["name"]: 0.0 for j in arm["joints"]}
    if arm.get("gripper"):
        pose[GRIPPER] = 0.0
    return pose


def poses(arm, move, start=None):
    """The full pose after each frame: the joints a frame leaves out hold their last value
    (from start, or the zero pose)."""
    pose = dict(start or zero_pose(arm))
    out = []
    for fr in move["frames"]:
        pose.update({k: float(v) for k, v in fr.items() if k != "note"})
        out.append(dict(pose))
    return out


def problems(arm, lib):
    """Everything wrong with a move library, as sentences (empty: it's sound)."""
    bad = []
    js = joints_of(arm)
    margin = float(arm.get("margin_deg", 5))
    names = [m.get("name") for m in lib.get("moves", [])]
    bad += [f"move {n} is listed twice" for n in sorted({n for n in names if names.count(n) > 1})]
    for mv in lib.get("moves", []):
        n = mv.get("name", "?")
        if not mv.get("frames"):
            bad.append(f"{n}: no frames")
            continue
        if mv.get("status") not in ("PC-tested", "simulated", "robot-tested", "needs review"):
            bad.append(f"{n}: status must be PC-tested, simulated, robot-tested or needs review")
        if mv.get("start") not in (None, "any") and mv["start"] not in names:
            bad.append(f"{n}: starts from {mv['start']}, which isn't a move")
        for i, fr in enumerate(mv["frames"], 1):
            for k, v in fr.items():
                if k == "note":
                    continue
                if k == GRIPPER:
                    if not arm.get("gripper"):
                        bad.append(f"{n} frame {i}: this arm has no gripper")
                    elif not 0 <= v <= 100:
                        bad.append(f"{n} frame {i}: gripper {v} is outside 0-100")
                    continue
                if k not in js:
                    bad.append(f"{n} frame {i}: no joint called {k}")
                    continue
                lo, hi = js[k]["min_deg"], js[k]["max_deg"]
                if not lo + margin <= v <= hi - margin:
                    bad.append(f"{n} frame {i}: {k} {v} is outside {lo + margin:g} to {hi - margin:g} "
                               f"(the limits {lo:g} to {hi:g}, less {margin:g} to spare)")
    return bad


def seconds(arm, move, start=None):
    """About how long a move takes at the arm's feed rate: each frame waits for its biggest
    joint change (the controller moves all of a frame's joints together)."""
    speed = float(arm["gcode"]["feed_deg_min"]) / 60
    before = dict(start or zero_pose(arm))
    total = 0.0
    for pose in poses(arm, move, start):
        total += max((abs(pose[j] - before[j]) for j in pose if j != GRIPPER), default=0) / speed
        before = pose
    return round(total + 0.5 * len(move["frames"]), 1)   # plus a pause per frame


def start_pose(arm, lib, move):
    """Where a move begins: the end of the move it starts from (its "start"), else the zero pose."""
    before = next((m for m in lib["moves"] if m["name"] == move.get("start")), None)
    return poses(arm, before)[-1] if before else zero_pose(arm)


def _num(v):
    return f"{round(v, 2):g}"


def gcode(arm, move, channels=None, chans_of=None):
    """The G-code lines for a move, or ValueError if this arm's letters or units aren't known yet.
    Every frame is one G1 line with all the joints it sets (in machine units), then the gripper.
    For one variant (proposal 0078, Decision 0045): channels, the variant's (robots.Robot.channels), and
    chans_of, each joint's channel (joint_channels): an axis whose joint the variant hasn't got is never
    named, and the gripper's command never sent without the gripper; a comment says what was left out.
    Without them (an arm with no drawing yet) every joint is sent."""
    g = arm["gcode"]
    if not g.get("ready"):
        raise ValueError(f"no G-code for this arm yet: {g.get('not_ready', 'its axes and units are not known')}")
    js = joints_of(arm)
    has = (lambda k: True) if channels is None or not chans_of else (lambda k: chans_of.get(k) in channels)
    left = sorted({k for fr in move["frames"] for k in fr if k != "note" and not has(k)})
    lines = [f"; {move['name']}: {move.get('about', '')}".rstrip(": ")] + list(g.get("start", []))
    if left:
        lines.append(f"; left out (this variant hasn't got them): {', '.join(left)}")
    for fr in move["frames"]:
        words = []
        for k, v in fr.items():
            if k in ("note", GRIPPER) or not has(k):
                continue
            j = js[k]
            words += [f"{a}{_num(v * j['units_per_deg'])}" for a in j["axes"]]
        if words:
            lines.append(" ".join(["G1", *words, f"F{_num(g['feed_deg_min'])}"]))
        if GRIPPER in fr and has(GRIPPER):
            grip = arm["gripper"]
            lines.append(grip["command"].format(_num(grip["closed"] + (grip["open"] - grip["closed"]) * fr[GRIPPER] / 100)))
        if fr.get("note"):
            lines[-1] += f"  ; {fr['note']}"
    return lines


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("robot", nargs="?", help=f"an arm: {', '.join(arms())}")
    ap.add_argument("--gcode", metavar="MOVE", help="print one move's G-code (nothing is sent)")
    ap.add_argument("--variant", help="for this variant's channels only (its main one if left out)")
    a = ap.parse_args()
    for name in [a.robot] if a.robot else arms():
        arm, lib = load(name)
        if a.gcode:
            mv = next((m for m in lib["moves"] if m["name"] == a.gcode), None)
            if mv is None:
                sys.exit(f"{name} has no move called {a.gcode}")
            rb = robots.robot(name)
            chans_of = joint_channels(rb)
            if not chans_of:
                print(f"; {name} has no body drawing yet: every joint sent (proposal 0078)")
            try:
                print("\n".join(gcode(arm, mv, rb.channels(a.variant), chans_of)))
            except ValueError as e:
                sys.exit(f"{name}: {e}")
            continue
        bad = problems(arm, lib)
        print(f"{name}: {len(lib['moves'])} moves, {'all within limits' if not bad else f'{len(bad)} problems'}")
        for mv in lib["moves"]:
            t = seconds(arm, mv, start_pose(arm, lib, mv))
            print(f"  {mv['name']:<16} {len(mv['frames'])} frames  ~{t:>4} s  {mv['status']}")
        for b in bad:
            print("  PROBLEM  " + b)
        if bad:
            sys.exit(1)


if __name__ == "__main__":
    main()
