#!/usr/bin/env python3
"""Test physics before the arena (physics_ready.py, proposal 0089 step 3, Decision 0047) on a small test robot with
a physics model and saved physics results (test_robot/), so the tests go through the real check, with no way round
it; and on the real robots as they are.

    python test_physics_ready.py
"""

import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import physics_ready                            # noqa: E402  (puts Software/ on the path)
import cells                                    # noqa: E402
import jsonc                                    # noqa: E402
import robots                                   # noqa: E402
import testbots   # noqa: E402  (the test robots, proposal 0099)
testbots.register()   # only the test robots (proposal 0099)
testbots.nomodel()    # and one with no physics model


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def test_robot(root, change=None, results=True, fresh=True, data_change=None):
    """The test robot copied into root: its robot.json changed by data_change(data), its saved results by
    change(measured), stamped as made from the robot as it is (fresh) or left as saved; a robots.Robot for it."""
    d = os.path.join(root, "Test", "Robot")
    if os.path.isdir(d):
        shutil.rmtree(d)
    shutil.copytree(os.path.join(HERE, "..", "Testbots", "test_robot"), d)   # the test robots (proposal 0099)
    data = jsonc.load(os.path.join(d, "robot.json"))
    if data_change:
        data_change(data)
    rb = robots.Robot.__new__(robots.Robot)
    rb.name, rb.dir, rb.data = "Test/Robot", d, data
    path = os.path.join(d, "results.json")
    if not results:
        os.remove(path)
        return rb
    with open(path, encoding="utf-8") as f:
        res = json.load(f)
    if change:
        change(res["measured"])
    if fresh:
        res["made_from"] = cells.made_from(rb)
        prof = jsonc.load(rb.path("profile"))
        for m, row in res["measured"].items():          # measured on the library moves as they are now
            for x in row.values():
                x.setdefault("checks_hash", cells.checks_hash(rb, prof["moves"][m]["physics"]))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(res, f)
    return rb


def main():
    r = []
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)    # beside the repository (its fingerprints are relative to it)
    root = tempfile.mkdtemp(prefix="physics-ready-", dir=os.path.join(HERE, "out"))
    try:
        ok = physics_ready.check(test_robot(root), "stock")
        r.append(check("its moves all pass but the jump: ready, the jump left out and named, side_step (no physics field) left out",
                       ok["ready"] and ok["refused"] is None and sorted(ok["moves"]) == ["forward_walk", "get_up", "left_turn", "right_turn"]
                       and "jump_forward" in ok["left_out"] and "2 of 10" in ok["left_out"]["jump_forward"]
                       and "no physics check" in ok["left_out"]["side_step"], str(ok)))
        r.append(check("the run gets the measured numbers, not the profile's (forward_walk 6.4 cm, not 7)",
                       ok["numbers"]["forward_walk"]["dx"] == 0.064 and ok["numbers"]["left_turn"]["dth"] == 8.6, str(ok["numbers"])))
        r.append(check("a move passing in 9 of 10 runs passes (right_turn)", "right_turn" in ok["moves"]))
        bare = physics_ready.check(test_robot(root, fresh=False, data_change=lambda d: d["paths"].pop("urdf")), "stock")
        r.append(check("no physics model: refused, saying so", not bare["ready"] and "no physics model" in (bare["refused"] or ""),
                       str(bare["refused"])))

        def fall_up(ms):
            ms["get_up"]["stock"].update(passes=False, passed=3)
        up = physics_ready.check(test_robot(root, fall_up), "stock")
        r.append(check("its get-up fails: refused (a fall could never be recovered)",
                       not up["ready"] and "get-up get_up" in (up["refused"] or ""), str(up["refused"])))

        def no_left(ms):
            ms["left_turn"]["stock"].update(passes=False, passed=1)
        turn = physics_ready.check(test_robot(root, no_left), "stock")
        r.append(check("left with no turn to its left: refused, naming what's missing",
                       not turn["ready"] and "no turn left move" in (turn["refused"] or ""), str(turn["refused"])))
        stale = physics_ready.check(test_robot(root, fresh=False), "stock")
        r.append(check("its saved results out of date: not refused, its move check needed first (every move with a check)",
                       not stale["ready"] and stale["refused"] is None and len(stale["needs_check"]) == 5, str(stale)))
        none = physics_ready.check(test_robot(root, results=False), "stock")
        r.append(check("no results yet: its move check needed first", none["needs_check"] and none["refused"] is None))

        def drop_walk(ms):
            ms["forward_walk"].pop("stock")
        part = physics_ready.check(test_robot(root, drop_walk), "stock")
        r.append(check("a move with no verdict for this variant: its move check needed first, naming it",
                       part["needs_check"] == ["forward_walk"], str(part["needs_check"])))
        only = physics_ready.check(test_robot(root), "stock", moves=["forward_walk", "left_turn", "right_turn", "side_step"])
        r.append(check("a run's own move set (no get-up in it): ready on what it has", only["ready"] and "get_up" not in only["moves"]))
        mapless = physics_ready.check(test_robot(root, fresh=False, data_change=lambda d: d["paths"].update(
            profile=os.path.join(HERE, "..", "Testbots", "arm", "arm-example.json"))),
                                      "stock")
        r.append(check("a robot that doesn't map: refused, saying so", "doesn't map" in (mapless["refused"] or ""), str(mapless["refused"])))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    # the real robots, as they are
    spider = physics_ready.check(robots.robot(testbots.NOMODEL), "stock")
    r.append(check("Hexapod/Spider (no model yet): refused, no physics model", "no physics model" in (spider["refused"] or ""),
                   str(spider["refused"])))
    for n in (testbots.KINDS["car"], testbots.FOLDER):
        rb = robots.robot(n)
        got = physics_ready.check(rb, rb.file()["main"])
        states = [bool(got["ready"]), bool(got["refused"]), bool(got["needs_check"])]
        r.append(check(f"{n}: in exactly one state, as its results say now: ready, refused with why, or its move check needed first",
                       states.count(True) == 1, str({k: got[k] for k in ("ready", "refused", "needs_check")})))
    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()
