#!/usr/bin/env python3
"""Test the flight physics (flight.py, proposal 0083 steps 1 and 2) on the example quadcopter: its thrust
(a quad of known weight hovers at the throttle the sum gives; one motor cut, it falls) and its flight
controller (it holds 30 cm for 10 s within 2 cm, level within 5 degrees; it comes back level from a knock;
it turns to a heading).

    python test_flight.py

Needs MuJoCo (`uv sync --group sim`); without it, says so and passes.
"""

import math
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 3, "Software", "Mapping"))
import testbots   # noqa: E402  (the test robots: never a robot the app can change, proposal 0099)
import jsonc      # noqa: E402  (Software/jsonc.py, on the path through testbots)
testbots.register()
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    import mujoco
    import flight   # noqa: E402
    flight.DEFAULT = testbots.KINDS["quadcopter"]   # its test robot, never the demo one (proposal 0099)
except ImportError:
    print("SKIP  MuJoCo isn't installed (uv sync --group sim)\n\n0 / 0 passed (skipped)")
    sys.exit(0)


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def _run(q, thrusts, seconds):
    q.set_thrusts(thrusts, now=True)
    for _ in range(int(seconds / flight.DT)):
        mujoco.mj_step(q.model, q.data)
    return q.pose()


def thrust_tests():
    """Step 1: thrust in the physics."""
    r = []
    q = flight.Quad(variant="stock")
    h = q.hover()
    each = q.thrust_of(q.throttle_for(q.mass * flight.G / 4))
    r.append(check("the hover sheet: four motors at its hover throttle push exactly its weight",
                   abs(4 * each - q.mass * flight.G) < 1e-6 and 0 < h["throttle"] < 1 and h["ratio"] > 2, str(h)))
    q.start(z=0.3)
    q.set_thrusts([each] * 4, now=True)
    up = float(sum(q.data.actuator_force)) / (q.mass * flight.G)
    r.append(check("at that throttle on all four, in the air, the physics pushes it up with its weight (within 0.1 %)",
                   abs(up - 1) < 0.001, f"{up:.5f} of its weight"))
    q.start(z=0.3)
    balanced = q.mix @ [q.mass * flight.G, 0, 0, 0]       # the same total, shared so it doesn't turn
    (_, _, z), tilt, _ = _run(q, balanced, 1.0)
    r.append(check("its weight shared so it doesn't turn (its centre of mass is 3 mm forward): it hovers 1 s on its own, "
                   "within 1 cm and 2 degrees", abs(z - 0.3) < 0.01 and tilt < 2, f"z {z:.4f} m, tilt {tilt:.2f}"))
    q.start(z=0.3)
    (_, _, z), tilt, _ = _run(q, [0.0] + [each] * 3, 0.5)
    r.append(check("one motor cut: it falls (more than 5 cm in half a second) and tips", 0.3 - z > 0.05 and tilt > 30,
                   f"z {z:.3f} m, tilt {tilt:.0f} degrees"))
    q.start(z=0.3)
    cw = q.mix @ [q.mass * flight.G, 0, 0, 0.0002]     # its weight, and a twist: clockwise propellers harder
    _, tilt, heading = _run(q, cw, 0.3)
    r.append(check("the propellers turning clockwise pushing harder: the frame turns anticlockwise (its yaw)", heading > 2 and tilt < 2
                   and all(f > m for f, m, s in zip(cw, q.mix @ [q.mass * flight.G, 0, 0, 0], q.spins) if s > 0),
                   f"{heading:.1f} degrees, tilt {tilt:.2f}"))
    good = flight.Quad(variant="good").hover()
    r.append(check("Good, with its LiDAR, can't lift off (its hover throttle None)", good["throttle"] is None and good["ratio"] < 1,
                   str(good)))
    return r


def controller_tests():
    """Step 2: the flight controller."""
    r = []
    q = flight.Quad(variant="stock")
    log = q.fly(lambda t: (0, 0, min(0.3, 0.016 + 0.284 * t / 1.5), 0), 12.5)
    held = [row for row in log if row["t"] >= 2.5]
    off, tilt = max(abs(row["z"] - 0.3) for row in held), max(row["tilt"] for row in held)
    r.append(check("from the desk, it holds 30 cm for 10 s within 2 cm, level within 5 degrees",
                   len(held) >= 100 and off < 0.02 and tilt < 5, f"within {off * 100:.2f} cm, {tilt:.2f} degrees"))
    q.start(z=0.3)
    a = math.radians(15)
    q.data.qpos[3:7] = [math.cos(a / 2), math.sin(a / 2), 0, 0]   # knocked 15 degrees about its x axis
    mujoco.mj_forward(q.model, q.data)
    log = q.fly(lambda t: (0, 0, 0.3, 0), 3.0, start=False)
    late = [row for row in log if row["t"] >= 1.0]
    r.append(check("hovering, knocked 15 degrees: level again (under 5 degrees) within 1 s, and its height kept within 5 cm",
                   max(row["tilt"] for row in late) < 5 and max(abs(row["z"] - 0.3) for row in log) < 0.05,
                   f"{max(row['tilt'] for row in late):.2f} degrees after 1 s"))
    q.start(z=0.3)
    log = q.fly(lambda t: (0, 0, 0.3, 90), 4.0, start=False)
    r.append(check("asked for a heading of 90 degrees: within 5 of it after 4 s, level and at its height",
                   abs(log[-1]["heading"] - 90) < 5 and log[-1]["tilt"] < 5 and abs(log[-1]["z"] - 0.3) < 0.02,
                   f"{log[-1]['heading']:.1f} degrees"))
    return r


def flight_tests():
    """Step 3: flights; step 4: the verdict."""
    r = []
    target, seconds = flight.plan([{"height_cm": 30, "s": 2}, {"hold_s": 1}, {"heading": 90, "x_cm": 20, "s": 2},
                                   {"height_cm": 0, "s": 1}], rest=0.01)
    r.append(check("a flight's plan: each target moves only what it names, in a straight line over its s, then holds",
                   seconds == 6 and target(1.0) == (0, 0, 0.16, 0) and target(2.5) == (0, 0, 0.31, 0)
                   and target(4.0) == (0.1, 0, 0.31, 45) and target(9.0) == (0.2, 0, 0.01, 90),
                   str([target(t) for t in (1.0, 2.5, 4.0, 9.0)])))
    try:
        flight.plan([{"height": 30}])
        refused = False
    except ValueError:
        refused = True
    r.append(check("a target with a field the format doesn't have is refused", refused))
    q = flight.Quad(variant="stock")
    hop = flight.flights(q.rb)["desk_hop"]
    run = q.fly_flight(hop)
    log, tr = run["log"], run["track"]

    def at(t):
        return min(log, key=lambda row: abs(row["t"] - t))
    turned = at(14.5)
    along_x = [row["x"] for row in log if 14 <= row["t"] <= 21]
    right, left = max(along_x), min(along_x)
    r.append(check("the example's desk_hop on Stock: turned to 90 degrees, then 20 cm each way along the desk's x "
                   "(reaching each end within 2 cm, past it by under 3 cm where it turns back), whatever way it faces",
                   abs(turned["heading"] - 90) < 5 and 0.18 < right < 0.23 and -0.23 < left < -0.18,
                   f"{turned['heading']:.1f} degrees, x {right:.3f} and {left:.3f} m"))
    v = flight.verdict(q.hover(), tr)
    r.append(check("it lands where it took off, its motors stopped, and the verdict is flies",
                   tr["stopped"] and v["word"] == "flies", f"{v}, ended {tr['end']}"))
    ok = flight.check(variant="ok", flight=hop)
    r.append(check("OK (a scanner and a compass: 100 g) flies it but has no headroom (1.28 times its weight)",
                   ok["verdict"]["word"] == "NO HEADROOM", str(ok["verdict"])))
    good = flight.check(variant="good", flight="desk_hop")
    r.append(check("Good (its LiDAR) gets the word can't lift off, flying nothing", good["verdict"]["word"] == "can't lift off"
                   and good["track"] is None, str(good["verdict"])))
    bad = dict(tr, low=[-0.7, 0, 0], most_tilt=40, end=dict(tr["end"], x=0.05))
    r.append(check("the verdict's other words: out of the box, tipped past 30 degrees, landed 5 cm off",
                   flight.verdict(q.hover(), bad)["word"] == "LEAVES THE BOX, TIPS, LANDS OFF",
                   flight.verdict(q.hover(), bad)["word"]))
    return r


def move_check_tests():
    """Step 5: the move check (matrix.py, the Experiments tab) flies a flying robot's flights; nothing written here."""
    import cells
    sys.path.insert(0, os.path.join(HERE, "..", "..", "Mapping"))
    import batch
    import freshness
    import matrix   # noqa: F401  (ROBOT unset: the RoboNova's; only that it imports)
    rb = flight.robots.robot(flight.DEFAULT)
    r = []
    names = [f["name"] for f in cells.moves(rb)]
    made = cells.made_from(rb)
    r.append(check("its flights are its moves, fingerprinted by flight.py, its model, its drawing (its thrust, Decision 0057) and the "
                   "robot.json sections flight.py reads", cells.flying(rb) and names == ["desk_hop"]
                   and {"Software/Simulation/physics/flight.py", flight.DEFAULT + "/body.json"} <= set(made)
                   and any(k.endswith("#electrics") for k in made) and not any(k.endswith(("#thrust", "#servo")) for k in made), str(sorted(made))))
    common, hop = cells.common_hash(rb), cells.moves(rb)[0]
    a = cells.cell(common, hop, "stock", cells.stands(rb, "stock"), cells.valid(rb, hop, "stock"))
    b = cells.cell(common, dict(hop, targets=hop["targets"][:-1]), "stock", cells.stands(rb, "stock"), True)
    r.append(check("a flight's cell changes when its targets do", a != b and cells.valid(rb, hop, "good")))
    opts = next((x for x in batch.move_options()["robots"] if x["robot"] == flight.DEFAULT), None)
    r.append(check("the Experiments tab's + Move check offers it: its flights, its three variants",
                   bool(opts) and opts["moves"] == ["desk_hop"] and [v["key"] for v in opts["variants"]] == ["stock", "ok", "good"],
                   str(opts)))
    fr = freshness.physics(flight.DEFAULT)
    r.append(check("freshness reads its flights: 3 runs (one flight, three variants)", fr["runs"] == 3, str(fr.get("reasons"))))
    return r


def drawing_tests():
    """Its thrust is its drawing's (Decision 0057): each motor's spin, their one motor type's curve."""
    q = flight.Quad()
    b = json.loads(json.dumps(jsonc.load(q.rb.path("body"))))
    b["motor_types"]["other"] = b["motor_types"]["0802 on a 40 mm propeller"]
    b["parts"]["front left motor"]["motor_type"] = "other"
    try:
        flight.motor_type(q.rb, b)
        said = ""
    except ValueError as e:
        said = str(e)
    return [check("its thrust from the drawing: 32 g flat out, spins cw ccw ccw cw by channel; two motor types an error",
                  abs(q.max_n - 0.032 * flight.G) < 1e-9 and q.spins == [1.0, -1.0, -1.0, 1.0] and "one motor_type" in said, said)]


def limit_tests():
    """Its flight limits are its robot.json's (proposal 0119 part E)."""
    rb = flight.robots.robot(flight.DEFAULT)
    q = flight.Quad(rb)
    tight = flight.robots.robot(flight.DEFAULT)
    tight.data = {**tight.data, "flight_limits": {**tight.data["flight_limits"], "headroom": 99}}
    h = q.hover()
    return [check("its limits are its robot.json's flight_limits, every key the engine has",
                  q.lim == rb.data["flight_limits"] and set(flight.LIMITS) == set(rb.data["flight_limits"])
                  and flight.robots.motion_problems(rb) == []),
            check("...so a robot asking for more headroom gets NO HEADROOM", "NO HEADROOM" in flight.verdict(
                h, None if h["throttle"] is None else {"low": [0, 0, 0], "high": [0, 0, 0], "most_tilt": 0, "stopped": True,
                                                       "end": {"x": 0, "y": 0, "tilt": 0, "height": 0}, "sent": {"x": 0, "y": 0}},
                flight.Quad(tight).lim)["word"])]


def main():
    r = limit_tests() + drawing_tests() + thrust_tests() + controller_tests() + flight_tests() + move_check_tests()
    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()
