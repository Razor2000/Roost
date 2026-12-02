#!/usr/bin/env python3
"""Test the physics simulation's own code: which parts each variant has, and that it reads only what
its results are fingerprinted by.

    python test_physics.py

What the moves do (stands, stays up, gets up from its front or back) is a result, not a test of
the software: the Experiments tab's + Move check works it out for each variant, and the physics
results show it (proposal 0079); it was here until 2026-11-27.
Needs MuJoCo (`uv sync --group sim`); without it, says so and passes (the rest of the project
doesn't need it).
"""

import json
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 3, "Software", "Mapping"))
import testbots   # noqa: E402  (the test robots: never a robot the app can change, proposal 0099)
testbots.register()

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    import physics as P   # noqa: E402
except ImportError:
    print("SKIP  MuJoCo isn't installed (uv sync --group sim)\n\n0 / 0 passed (skipped)")
    sys.exit(0)


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def main():
    r = []
    extra, pack, absent = P.build_extra("stock")
    r.append(check("a variant without the dart launcher has no launcher to land on", absent == ("R_dart",), str(absent)))
    _, pack_cur, absent = P.build_extra("current")
    r.append(check("...nor Current, since it came off (2026-11-29)", absent == ("R_dart",), str(absent)))
    r.append(check("the LCD backpack's box is drawn only for a variant that fits it (none of the RoboNova's does yet)",
                   not pack and not pack_cur))
    r.append(check("Current weighs its model less the launcher, with a grip on the right hand",
                   sorted((l, round(kg * 1000)) for l, kg, _ in P.build_extra("current")[0])
                   == [("R_dart", -106), ("R_forearm", 65)], str(P.build_extra("current")[0])))
    first = P.run("bow_pose", variant="current", after=P.MATRIX_AFTER)
    r.append(check("bow_pose on Current stays up (as the as_found build, the model itself, did)",
                   P.verdict(P_move("bow_pose"), first) == "up", P.verdict(P_move("bow_pose"), first)))
    r.append(_reads_only_its_sections())
    r += _spider()
    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


def _spider():
    """The example spider on the physics (proposal 0082, step 1 and 3): its root its body, its floor a desk's,
    and it stands in its standard pose for 2 s, upright, its belly 3-5 cm up (its body's box 15 mm under its centre)."""
    P.use_robot(testbots.KINDS["hexapod"])
    try:
        end = P.run([{"servos": list(P.STANDARD_POSE), "speed": 5}], settle=1.0, after=2.0)["end"]
        r = [check("the spider: its root link its body, a desk's friction, by kind (robot.json physics)",
                   P.ROOT == "body" and P.FRICTION == 0.5),
             check("the spider stands in its standard pose for 2 s, upright, its belly 3-5 cm up",
                   end["standing"] and end["upright"] > 0.95 and 45 <= end["height_mm"] <= 65, str(end))]
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "moves"))
        import cells
        import hexapod_moves
        lib = {m["name"]: m for m in json.load(open(P.LIB, encoding="utf-8"))["moves"]}
        walk = P.run("forward_walk", after=P.MATRIX_AFTER, record=10)
        turn = P.run("left_turn", after=P.MATRIX_AFTER, record=10)
        r.append(check("its tripod walk (step 4): stays up and goes forward (40 mm or more of its 60)",
                       P.verdict(lib["forward_walk"], walk) == "up" and walk["end"]["dx_mm"] >= 40, str(walk["end"])))
        r.append(check("its tripod turn: stays up and turns to its left (15 degrees or more of its 24)",
                       P.verdict(lib["left_turn"], turn) == "up" and (hexapod_moves.turned_deg(turn) or 0) >= 15,
                       str(hexapod_moves.turned_deg(turn))))
        common, rb = cells.common_hash(P.ROBOT), P.ROBOT
        each = {v: (cells.valid(rb, lib["forward_walk"], v), P.run("forward_walk", variant=v, after=P.MATRIX_AFTER)) for v in ("ok", "good")}
        r.append(check("the move check's cells for it work (matrix.py's steps, nothing written): Ok and Good each walk, weighed with "
                       "their add-ons", bool(common) and all(ok and P.verdict(lib["forward_walk"], run) == "up" for ok, run in each.values())
                       and bool(cells.cell(common, lib["forward_walk"], "ok", cells.stands(rb, "ok"), True)),
                       str({v: (ok, run["end"]) for v, (ok, run) in each.items()})))
        return r
    finally:
        P.use_robot()                                    # back to the RoboNova for anything after


def P_move(name):
    """A library move of the robot being simulated."""
    import json
    return {m["name"]: m for m in json.load(open(P.LIB, encoding="utf-8"))["moves"]}[name]


def _reads_only_its_sections():
    """use_robot() reads only the robot.json sections the physics results are fingerprinted by
    (cells.ROBOT_SECTIONS, Decision 0031), besides "paths" (whose files are fingerprinted themselves)."""
    import cells
    import robots

    class Recorder(dict):
        """A robot.json that writes down which of its top-level sections were read."""
        def __init__(self, data):
            super().__init__(data)
            self.seen = set()

        def __getitem__(self, key):
            self.seen.add(key)
            return super().__getitem__(key)

        def get(self, key, default=None):
            self.seen.add(key)
            return super().get(key, default)
    rb = robots.robot(testbots.FOLDER)
    rb.data = rec = Recorder(rb.data)
    was, real_robot = P.ROBOT, robots.robot
    P.ROBOT, robots.robot = None, (lambda name=None: rb)
    try:
        P.use_robot()
    finally:
        robots.robot, P.ROBOT = real_robot, None
        P.use_robot(was.name if was else None)        # back to the robot as it was
    extra = rec.seen - set(cells.ROBOT_SECTIONS) - {"paths"}
    return check("the physics reads only the robot.json sections its results are fingerprinted by",
                 not extra, ", ".join(sorted(extra)) or ", ".join(sorted(rec.seen)))


if __name__ == "__main__":
    main()
