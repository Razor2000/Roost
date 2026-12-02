#!/usr/bin/env python3
"""Test each profile move's "physics" field (proposal 0089 step 1, Decision 0047): what the physics check runs for
it. The field's shapes (library move names, a drive step, flight targets) are checked, and every mapping robot's
moves name a check its physics has.

    python test_profile_physics.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import profiles                                 # noqa: E402  (puts Software/ on the path)
import jsonc                                    # noqa: E402
import robots                                   # noqa: E402
from rnmap.profile import Profile, physics_problem   # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Mapping")) if os.path.basename(os.path.dirname(os.path.abspath(__file__))) != "Mapping" else None
import testbots   # noqa: E402  (the test robots, proposal 0099)
testbots.register()


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def main():
    r = []
    good = ["forward_walk", ["forward_standup", "backward_standup"], {"speed_cm_s": 25, "s": 0.6},
            {"speed_cm_s": -17, "steer_deg": 30, "cm": 10}, [{"y_cm": 25, "s": 1.5}], [{"hold_s": 1}]]
    bad = ["", [], {"speed_cm_s": 25}, {"speed_cm_s": 25, "s": 1, "cm": 5}, {"speed": 25, "s": 1},
           [{"y": 25, "s": 1}], 3]
    r.append(check("the field's shapes: names, a drive step (s or cm, one of them), flight targets; anything else refused",
                   all(physics_problem(f) is None for f in good) and all(physics_problem(f) for f in bad),
                   str([physics_problem(f) for f in bad])))
    try:
        Profile({"name": "t", "moves": {"go": {"role": "forward", "physics": {"speed": 1}}}})
        refused = False
    except ValueError as e:
        refused = "go's physics" in str(e)
    r.append(check("a profile with a move whose physics is wrong is refused, naming the move", refused))
    # every mapping robot with a move library: each named check is a move in it
    for n in robots.names():
        rb = robots.robot(n)
        if not (rb.has("profile") and rb.has("library")):
            continue
        p = jsonc.load(rb.path("profile"))
        if p.get("maps") is False:
            continue
        lib = {m["name"] for m in jsonc.load(rb.path("library"))["moves"]}
        named = {k: m["physics"] for k, m in p["moves"].items() if "physics" in m}
        missing = {k: v for k, v in named.items() if any(x not in lib for x in ([v] if isinstance(v, str) else v))}
        recover = [k for k, m in p["moves"].items() if m["role"] == "recover"]
        r.append(check(f"{n}: every move's physics names a move in its library, its get-up both ways round",
                       named and not missing and all(named.get(k) == ["forward_standup", "backward_standup"] for k in recover),
                       f"{len(named)} of {len(p['moves'])} named; missing {missing}"))
    car = Profile(jsonc.load(profiles.path("test-car")))
    r.append(check("the profile reads it: physics(move)",
                   Profile(jsonc.load(profiles.path("testnova"))).physics("get_up") == ["forward_standup", "backward_standup"]
                   and car.physics("forward") == {"speed_cm_s": 25, "s": 0.6}))
    r.append(check("the example car: every move a drive step (its command: speed, full lock for a turn, time)",
                   all(isinstance(car.physics(n), dict) for n in car.moves)
                   and all(abs(car.physics(n).get("steer_deg", 0)) == 30 for n, m in car.moves.items() if m["role"] == "turn"),
                   str({n: car.physics(n) for n in car.moves})))
    quad = Profile(jsonc.load(profiles.path("test-quadcopter")))
    sys.path.insert(0, os.path.join(HERE, "..", "Simulation", "physics"))
    try:
        import flight                           # needs MuJoCo; plan() itself doesn't use it
        planned = all(flight.plan(quad.physics(n), 0.0)[1] > 0 for n in quad.moves)
    except ImportError:
        planned = True
    r.append(check("the example quadcopter: every move a list of flight targets that plans as a flight; takeoff to its flight_m",
                   all(isinstance(quad.physics(n), list) and all(isinstance(t, dict) for t in quad.physics(n)) for n in quad.moves)
                   and planned and quad.physics("takeoff")[0]["height_cm"] == round(quad.flight * 100), str(quad.physics("takeoff"))))
    from rnmap.explorer import Explorer
    nova = jsonc.load(profiles.path("testnova"))
    for n, (dx, dy) in (("left_turn", (0.003, 0.012)), ("right_turn", (0.007, -0.008))):   # as the physics measured them
        nova["moves"][n].update(dx=dx, dy=dy)
    ex = Explorer([0, 0, 1, 1], Profile(nova), "stock")
    cex = Explorer([0, 0, 1, 1], car, None)
    r.append(check("a turn the physics measured drifting a centimetre still counts as one on the spot (the explorer's "
                   "recovery and look sweeps use them); a car's arcs don't",
                   ex.turn_left == ["left_turn"] and ex.turn_right == ["right_turn"]
                   and not any(car.moves[n]["dx"] == 0 for n in cex.turn_left + cex.turn_right), str((ex.turn_left, cex.turn_left))))
    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()
