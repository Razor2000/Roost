#!/usr/bin/env python3
"""Test the wheeled physics (drive.py, proposal 0084 step 1) on the example car: its model (wheels on their own
joints, the steering, the drive through a differential), that it drives straight at the speed asked, and that on
level ground it turns in the circle the bicycle-model sum gives.

    python test_drive.py

Needs MuJoCo (`uv sync --group sim`); without it, says so and passes.
"""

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
    import drive   # noqa: E402
    drive.DEFAULT = testbots.KINDS["car"]   # its test robot, never the demo one (proposal 0099)
except ImportError:
    print("SKIP  MuJoCo isn't installed (uv sync --group sim)\n\n0 / 0 passed (skipped)")
    sys.exit(0)


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def main():
    r = []
    c = drive.Car()
    n = c.numbers()
    hows = sorted(how for _, _, how in c.wheels.values())
    r.append(check("from the drawing: two driven wheels, two steered, a 140 mm wheelbase, a 130 mm track, 30 degrees of lock, 400 g",
                   hows == ["driven", "driven", "steered", "steered"] and n["wheelbase_mm"] == 140 and n["track_mm"] == 130
                   and n["lock_deg"] == 30 and abs(n["mass_g"] - 400) < 0.5, str(n)))
    log = c.run(lambda t: (0.3, 0), 2.0)
    end = log[-1]
    r.append(check("straight ahead at 0.3 m/s: at that speed within 2 %, upright, less than 5 mm off its line in 50 cm",
                   abs(end["speed"] - 0.3) < 0.006 and end["upright"] > 0.99 and abs(end["x"]) < 0.005 and end["y"] > 0.45,
                   f"{end['speed']:.3f} m/s, {end['x'] * 1000:.1f} mm off, {end['y'] * 1000:.0f} mm on"))
    log = c.run(lambda t: (-0.2, 0), 1.0)
    r.append(check("backwards when asked", log[-1]["y"] < -0.1 and log[-1]["speed"] < -0.19, f"{log[-1]['y']:.3f} m"))
    want = n["circle_mm"]
    for side in (1, -1):
        log = c.run(lambda t, s=side: (0.15, 30 * s), 10.0)
        cx, _, got = drive.circle([(row["ax"], row["ay"]) for row in log if row["t"] >= 2.0])
        got *= 1000
        r.append(check(f"full lock to its {'left' if side > 0 else 'right'} at 0.15 m/s: its back axle's middle on the circle the "
                       "bicycle-model sum gives (wheelbase / tan(lock)), within 5 % (its wheels touch at both edges of their tread, "
                       "which scrubs: a few % wide)", abs(got - want) < 0.05 * want and (cx < 0) == (side > 0),
                       f"{got:.0f} mm against {want:.0f}, the centre on its {'left' if cx < 0 else 'right'}"))
    import mujoco
    c.start()
    for _ in range(int(3.0 / drive.DT)):
        c.command(0.2, 30)
        mujoco.mj_step(c.model, c.data)
    w = {link: float(c.data.qvel[c.model.joint(link).dofadr[0]]) for link, _, how in c.wheels.values() if how == "driven"}
    r.append(check("turning left, the differential lets the outer (right) back wheel turn faster than the inner",
                   w["back_right_wheel"] > w["back_left_wheel"] * 1.2, str({k: round(v, 2) for k, v in w.items()})))
    ok = drive.Car(variant="ok")
    r.append(check("a variant weighs its add-ons (OK: a scanner and a compass on the roof and inside)", ok.mass > c.mass + 0.05,
                   f"{ok.mass * 1000:.0f} g"))
    b = json.loads(json.dumps(jsonc.load(c.rb.path("body"))))
    del b["parts"]["drive motor"]["torque_nm"]
    try:
        drive.drive_numbers(c.rb, b)
        said = ""
    except ValueError as e:
        said = str(e)
    r.append(check("its drive's numbers are its drawing's (Decision 0057): 32 mm wheels, 0.8 m/s, 0.1 N m; one missing is an error",
                   c.radius == 0.032 and c.top == 0.8 and c.torque == 0.1 and "torque_nm" in said, said))
    r += drive_tests() + move_check_tests()
    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


def drive_tests():
    """Steps 2 and 3: drives (drives.json) and their verdict."""
    r = []
    c = drive.Car()
    ds = drive.drives(c.rb)
    r.append(check("the example's drives: forward_back, full_lock_left and _right, stop_from_top",
                   sorted(ds) == ["forward_back", "full_lock_left", "full_lock_right", "stop_from_top"]))
    try:
        c.run_drive({"steps": [{"speed_cm_s": 10}]})
        refused = False
    except ValueError:
        refused = True
    r.append(check("a step with neither s nor cm is refused", refused))
    fb = c.run_drive(ds["forward_back"])["steps"]
    r.append(check("forward_back: 30 cm each way (the cm steps), braking to a stop within 5 cm at 30 cm/s",
                   abs(fb[0]["cm"] - 30) < 0.5 and abs(fb[2]["cm"] - 30) < 0.5 and 0 < fb[1]["stop_cm"] < 5
                   and 0 < fb[3]["stop_cm"] < 5, str(fb)))
    left = c.run_drive(ds["full_lock_left"])["steps"][0]
    r.append(check("full_lock_left: turned more than once round to its left (the turn added up as it goes), its circle measured",
                   left["turned"] > 360 and 20 < left.get("circle_cm", 0) < 30, str(left)))
    prof = drive.profile_numbers(c.rb)
    r.append(check("the profile's numbers: the circle its turning moves imply, its stop_m", 20 < prof["circle_cm"] < 30
                   and prof["stop_cm"] == 17, str(prof)))
    words = {n: drive.check(drive_=n)["verdict"] for n in ds}
    r.append(check("on Stock every drive's verdict is drives (on its wheels; its circle and stop agree with the profile)",
                   all(v["word"] == "drives" for v in words.values()), str({n: v["word"] for n, v in words.items()})))
    stop = words["stop_from_top"]["measures"][1]["stop_cm"]
    r.append(check("from its top speed it stops within the profile's stop_m (17 cm)", 10 < stop <= 17, f"{stop} cm"))
    tipped = drive.verdict({"upright": 0.2, "steps": [{"stop_cm": 30.0}]}, prof)
    r.append(check("the verdict's other words: off its wheels, a stop longer than the profile's",
                   tipped["word"] == "TIPS, PROFILE OFF", tipped["word"]))
    return r


def move_check_tests():
    """Step 5: the move check (matrix.py, the Experiments tab) drives a wheeled robot's drives; nothing written here."""
    import cells
    sys.path.insert(0, os.path.join(HERE, "..", "..", "Mapping"))
    import batch
    import freshness
    rb = drive.robots.robot(drive.DEFAULT)
    made = cells.made_from(rb)
    r = [check("its drives are its moves, fingerprinted by drive.py, its model, drawing (its drive's numbers, Decision 0057) and profile, and robot.json's physics",
               cells.driving(rb) and [d["name"] for d in cells.moves(rb)][0] == "forward_back"
               and {"Software/Simulation/physics/drive.py", drive.DEFAULT + "/body.json", drive.DEFAULT + "/car-example.json"} <= set(made)
               and any(k.endswith("#physics") for k in made) and not any(k.endswith(("#drive", "#servo")) for k in made), str(sorted(made)))]
    opts = next((x for x in batch.move_options()["robots"] if x["robot"] == drive.DEFAULT), None)
    r.append(check("the Experiments tab's + Move check offers it: its four drives, its three variants",
                   bool(opts) and len(opts["moves"]) == 4 and [v["key"] for v in opts["variants"]] == ["stock", "ok", "good"], str(opts)))
    fr = freshness.physics(drive.DEFAULT)
    r.append(check("freshness reads its drives: 12 runs (four drives, three variants)", fr["runs"] == 12, str(fr.get("reasons"))))
    return r


if __name__ == "__main__":
    main()
