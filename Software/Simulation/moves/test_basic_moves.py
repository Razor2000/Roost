#!/usr/bin/env python3
"""Tests of the block URDF maker, the shared balance check and the basic move designer (proposal 0086):

    .venv/Scripts/python.exe -I Software/Simulation/moves/test_basic_moves.py

Part of Development/check_all.py. The physics parts need MuJoCo (`uv sync --group sim`) and are
skipped without it. What the moves do on each variant is a result, not a test: the move check
(matrix.py), scheduled for the maintainer's Start.
"""

import json
import os
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
SOFTWARE = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, SOFTWARE)
sys.path.insert(0, os.path.join(SOFTWARE, "Simulation", "urdf"))
sys.path.insert(0, os.path.join(SOFTWARE, "Simulation", "physics"))
import balance        # noqa: E402
import basic_moves    # noqa: E402
import block_urdf     # noqa: E402
import body           # noqa: E402
import robots         # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 3, "Software", "Mapping"))
import testbots   # noqa: E402  (the test robots: never a robot the app can change, proposal 0099)
testbots.register()

EXAMPLES = [testbots.KINDS["humanoid"], testbots.KINDS["humanoid"]]
TABLE = ["standard_pose", "forward_walk", "backward_walk", "left_shift", "right_shift", "left_turn", "right_turn",
         "backward_standup", "forward_standup"]


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""))
    return ok


def main():
    r = []
    for n in EXAMPLES:
        rb = robots.robot(n)
        b = body.load(rb)
        servos = [p for p in body.parts(b).values() if p.get("type") == "servo"]
        root = ET.parse(rb.path("urdf")).getroot()
        joints = root.findall("joint")
        mass = sum(float(link.find("inertial/mass").get("value")) for link in root.findall("link"))
        want = rb.file()["mass_g"] / 1000
        r.append(check(f"{n}: its block URDF has a revolute joint for each of its {len(servos)} servos, each with its channel",
                       len(joints) == len(servos) and all(j.get("type") == "revolute" for j in joints)
                       and len(balance.Robot(rb.path("urdf"), rb.path("joint_map")).channel) == len(servos)))
        r.append(check(f"{n}: its block URDF weighs what its robot.json's variants say ({want:g} kg)", abs(mass - want) < 0.002, f"{mass:.3f} kg"))
        r.append(check(f"{n}: its block URDF is what its drawing makes now", open(rb.path("urdf"), encoding="utf-8").read() == block_urdf.make(rb)))
        robot = balance.Robot(rb.path("urdf"), rb.path("joint_map"))
        std = robot.check(rb.data["standard_pose"])
        r.append(check(f"{n}: two feet with box soles, and the standing pose well inside them",
                       robot.feet == ["left_foot", "right_foot"] and std["stance"] == "both" and std["margin_mm"] > 20,
                       f"{robot.feet}, {std['stance']}, {std['margin_mm']} mm"))
        lean = list(rb.data["standard_pose"])
        h = basic_moves.Humanoid(rb)
        for s in basic_moves.SIDES:                     # every ankle tipped 30 degrees: the weight over the toes and past
            ch, v = h.value(f"{s} ankle pitch", h.leg(s)["ankle pitch"] - 30)
            lean[ch] = v
        r.append(check(f"{n}: the balance check sees a lean past the toes", robot.check(lean)["margin_mm"] < std["margin_mm"]))
        lib = json.load(open(rb.path("library"), encoding="utf-8"))
        names = [m["name"] for m in lib["moves"]]
        yaw = ["yaw_left", "yaw_right"] if h.has_yaw else []
        r.append(check(f"{n}: its library is the basic table ({'with' if yaw else 'no'} hip yaw turns)",
                       sorted(names) == sorted(TABLE + yaw), ", ".join(names)))
        r.append(check(f"{n}: its library is what the designer makes now (step {lib.get('step_mm')} mm)",
                       h.library(lib.get("step_mm")) == lib))
        rep = balance.moves_report(robot, [m for m in lib["moves"] if not m["floor"]], rb.data["standard_pose"])
        bad = {k: v for k, v in rep.items() if v[0] not in ("OK", "marginal")}
        r.append(check(f"{n}: every standing move passes the balance check on the stock variant", not bad, str(bad)))
        r.append(check(f"{n}: each move's frames are 24 servo values inside the servo's range",
                       all(len(f["servos"]) == 24 and all(10 <= v <= 190 for v in f["servos"] if v is not None)
                           for m in lib["moves"] for f in m["frames"])))
    # proposal 0119 part E: the gait and get-ups are robot.json's, the sole the drawing's
    rb = robots.robot(EXAMPLES[0])
    h = basic_moves.Humanoid(rb)
    r.append(check("its gait and get-ups are its robot.json's, every key the designer has (robots.GAIT_KEYS holds them)",
                   h.g == rb.data["gait"] and set(basic_moves.GAIT) <= set(robots.GAIT_KEYS)
                   and set(rb.data["gait"]) == set(basic_moves.GAIT) and h.get_up["front"] == rb.data["get_up"]["front"]
                   and robots.motion_problems(rb) == []))
    wider = robots.robot(EXAMPLES[0])
    wider.data = {**wider.data, "gait": {**wider.data["gait"], "side_mm": 30.0}}
    hw = basic_moves.Humanoid(wider)
    r.append(check("...so a robot's own side step changes its side-step move, and only that",
                   hw.frames(hw.side_step(hw.g["side_mm"], "left")) != h.frames(h.side_step(h.g["side_mm"], "left"))
                   and hw.frames(hw.walk(20)) == h.frames(h.walk(20))))
    bad = {**rb.data, "gait": {"speed": 20, "lift": 1}, "get_up": {"front": [[{"knee": "bent"}, 5, 0]]}}
    rb2 = robots.robot(EXAMPLES[0])
    rb2.data = bad
    got = robots.motion_problems(rb2)
    r.append(check("a speed past 15, a key no designer has, a get-up joint that isn't a number: each caught",
                   len(got) == 3, "; ".join(got)))
    short = body.load(rb)
    short = {**short, "parts": {k: ({**p, "sole_long": 0.3} if k.endswith("ankle roll") else p) for k, p in short["parts"].items()}}
    r.append(check("a foot's sole is its drawing's (sole_long, sole_wide on the leg's lowest joint)",
                   block_urdf.make(rb, short) != block_urdf.make(rb, body.load(rb))))
    try:
        import physics as P
    except ImportError:
        print("SKIP  the physics (needs MuJoCo: uv sync --group sim)")
        P = None
    if P is not None:
        for n in EXAMPLES:
            P.use_robot(n)
            e = P.run("standard_pose", after=1.0)["end"]
            r.append(check(f"{n}: stands in the physics in its standing pose", e["standing"] and abs(e["dx_mm"]) < 10, str(e)))
            e = P.run("forward_walk", after=1.0)["end"]
            r.append(check(f"{n}: its forward walk stays up and goes forward in the physics", e["standing"] and e["dx_mm"] > 0, str(e)))
    print(f"\n{sum(r)} of {len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())
