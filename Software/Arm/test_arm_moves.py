#!/usr/bin/env python3
"""Test the arm move engine (arm_moves.py) on the test arm (Software/Testbots/arm/, proposal 0099): its basic moves
are within their limits, its G-code is each frame's joints on their axes, and the checker catches mistakes. Each real
arm's library is one of its checks, in the Control Room (Software/checks.py); the Thor's G-code against Asgard's is
its own test (Arm/Thor/test_thor_gcode.py).

    python test_arm_moves.py
"""

import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import arm_moves as am   # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "Mapping"))
import testbots   # noqa: E402  (the test robots: Software/Testbots/)

ARM = testbots.KINDS["arm"]

BASIC = {"zero", "ready", "reach_forward", "turn_left", "turn_right", "wave", "gripper_open", "gripper_close"}


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return bool(ok)


def main():
    r = []
    testbots.register()
    found = am.arms()
    r.append(check("the test arm has a move library", ARM in found, ", ".join(found)))
    arm, lib = am.load(ARM)
    bad = am.problems(arm, lib)
    r.append(check("every move is within its joint limits", not bad, "; ".join(bad[:3])))
    have = {m["name"] for m in lib["moves"]}
    r.append(check("it has the basic moves", have >= BASIC, ", ".join(sorted(BASIC - have))))
    r.append(check("none is called robot-tested before it's run",
                   all(m["robot_tested"] is None and m["status"] != "robot-tested" for m in lib["moves"])))
    mv = {m["name"]: m for m in lib["moves"]}
    r.append(check("zero sets every joint and the gripper", set(mv["zero"]["frames"][0]) == set(am.zero_pose(arm))))

    g = am.gcode(arm, mv["zero"])
    r.append(check("zero: the start lines, every joint's axes on one G1 line, then the gripper",
                   g[1:] == ["G90", "G1 X0 Y0 Z0 A0 B0 F1800", "M280 P0 S10"], " | ".join(g)))
    g = am.gcode(arm, mv["ready"])
    r.append(check("a frame sends only the joints it sets", g[-1] == "G1 Y30 Z60 A45 F1800", g[-1]))
    r.append(check("gripper_open: the gripper's command at its open value", am.gcode(arm, mv["gripper_open"])[-1] == "M280 P0 S80"))
    ends = am.poses(arm, mv["wave"], am.start_pose(arm, lib, mv["wave"]))
    r.append(check("joints a frame leaves out hold (wave ends at ready, the base still at 0)",
                   ends[-1] == am.poses(arm, mv["ready"])[-1] and ends[2]["base_yaw"] == 0))
    t = am.seconds(arm, mv["turn_left"], am.start_pose(arm, lib, mv["turn_left"]))
    r.append(check("time: 45 degrees at the arm's speed, plus a pause", t == 2.0, f"{t} s"))

    unknown = copy.deepcopy(arm)
    unknown["gcode"] = {"ready": False, "not_ready": "its axes and units are not known"}
    try:
        am.gcode(unknown, mv["zero"])
        refused = False
    except ValueError:
        refused = True
    r.append(check("no G-code for an arm until its axes and units are known", refused))

    broken = copy.deepcopy(lib)
    broken["moves"][1]["frames"][0]["shoulder"] = 88                # inside the limit, not the margin
    broken["moves"][2]["frames"][0]["knee"] = 10                    # no such joint
    broken["moves"][3]["frames"][0]["gripper"] = 150
    broken["moves"][4]["status"] = "works"
    broken["moves"].append(copy.deepcopy(broken["moves"][0]))       # a name twice
    bad = " | ".join(am.problems(arm, broken))
    for what, words in (("a joint inside its limit but not its margin", "shoulder 88"), ("an unknown joint", "knee"),
                        ("a gripper outside 0-100", "gripper 150"), ("a wrong status word", "status must be"),
                        ("a move listed twice", "listed twice")):
        r.append(check(f"the checker catches {what}", words in bad, bad if words not in bad else ""))

    # G-code only for the channels a variant has (proposal 0078, Decision 0045)
    ex = am.robots.robot(ARM)
    earm, elib = am.load(ARM)
    chans_of = am.joint_channels(ex)
    r.append(check("the example arm's joints and gripper, each on its drawing's channel",
                   chans_of == {"base_yaw": 0, "shoulder": 1, "elbow": 2, "wrist_pitch": 3, "wrist_roll": 4, "gripper": 5}
                   and am.drawing_problems(ex) == []))
    grip_move = next(m for m in elib["moves"] if any(am.GRIPPER in f for f in m["frames"]))
    whole, cut = am.gcode(earm, grip_move), am.gcode(earm, grip_move, [0, 1, 2, 3, 4], chans_of)
    gripper_cmd = earm["gripper"]["command"].split()[0]
    r.append(check("a variant without the gripper: its command never sent, and a comment says so",
                   any(gripper_cmd in ln for ln in whole) and not any(gripper_cmd in ln for ln in cut)
                   and any("left out" in ln and "gripper" in ln for ln in cut)))
    no_elbow = am.gcode(earm, grip_move, [0, 1, 3, 4, 5], chans_of)
    r.append(check("...nor an axis whose joint it hasn't got (the elbow's Z)",
                   all(" Z" not in ln for ln in no_elbow if ln.startswith("G1"))
                   and any(" Z" in ln for ln in whole if ln.startswith("G1"))))
    r.append(check("a variant with everything gets the G-code as before",
                   am.gcode(earm, grip_move, ex.channels("stock"), chans_of) == whole))
    nodraw = am.robots.robot(ARM)
    nodraw.data = {**nodraw.data, "paths": {k: v for k, v in nodraw.data["paths"].items() if k != "body"}}
    r.append(check("an arm with no drawing yet has no joint channels: nothing filtered", am.joint_channels(nodraw) == {}))

    # Decision 0057: each joint's limits from its drawing, how it's addressed from its controller's "gcode"
    import body                                                          # Software/body.py
    trb = am.robots.robot(ARM)
    parts = body.parts(body.load(trb))
    r.append(check("its limits are its drawing's limit_deg, its letters its controller's",
                   all([j["min_deg"], j["max_deg"]] == parts[j["name"].replace("_", " ")]["limit_deg"]
                       and j["axes"] == trb.data["controller"]["gcode"]["joints"][j["name"]]["axes"] for j in arm["joints"])))
    real_load = body.load
    try:
        def no_limit(rb, *a, **k):
            b = copy.deepcopy(real_load(rb, *a, **k))
            b["parts"]["elbow"].pop("limit_deg")
            return b
        body.load = no_limit
        try:
            am.arm_of(trb)
            refused = False
        except ValueError as e:
            refused = "elbow" in str(e) and "limit_deg" in str(e)
    finally:
        body.load = real_load
    r.append(check("a joint with no limits drawn: refused, naming it", refused))
    r.append(check("a limit_deg must hold its range_deg",
                   any("within its limit_deg" in x for x in body.problems(
                       {**body.load(trb), "parts": {**parts, "elbow": {**parts["elbow"], "limit_deg": [-10, 10]}}}))))
    g = trb.data["controller"]["gcode"]
    r.append(check("the controller's gcode checked: a joint with no axes, a gripper with no {} in its command",
                   am.robots.gcode_problems(g, "t") == []
                   and am.robots.gcode_problems({**g, "joints": {**g["joints"], "elbow": {"units_per_deg": 1}}}, "t")
                   and am.robots.gcode_problems({**g, "gripper": {"command": "M280 P0", "closed": 0, "open": 1}}, "t")))

    print(f"{sum(r)}/{len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())
