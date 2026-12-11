#!/usr/bin/env python3
"""Test the arm physics (arm_physics.py, proposal 0085) on the example arm: its model (upright at zero, clamped to a
desk), that held straight out with a known weight its shoulder gives the torque the lever sum says, its moves as
they are with their verdicts, and the move check's pieces for an arm.

    python test_arm_physics.py

Needs MuJoCo (`uv sync --group sim`); without it, says so and passes.
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 3, "Software", "Mapping"))
import testbots   # noqa: E402  (the test robots: never a robot the app can change, proposal 0099)
testbots.register()

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    import mujoco
    import arm_physics   # noqa: E402
    arm_physics.DEFAULT = testbots.KINDS["arm"]   # its test robot, never the demo one (proposal 0099)
except ImportError:
    print("SKIP  MuJoCo isn't installed (uv sync --group sim)\n\n0 / 0 passed (skipped)")
    sys.exit(0)


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def model_tests():
    """Step 1: a fixed base on a desk."""
    r = []
    a = arm_physics.Arm()
    a.set_pose({})
    tip = a.data.site_xpos[a.tip]
    r.append(check("upright at zero: the gripper's tip straight above the base, 50 cm up (the drawing's lengths); the desk under the base",
                   abs(tip[0]) < 1e-6 and abs(tip[1]) < 1e-6 and abs(tip[2] - 0.5) < 0.005 and a.desk_z < 0, f"tip {tip}, desk {a.desk_z}"))
    a.set_pose({"shoulder": 45})
    r.append(check("+ shoulder leans it forward (y), as the arm engine's moves mean", a.data.site_xpos[a.tip][1] > 0.2,
                   str(a.data.site_xpos[a.tip])))
    for g in (0, 100):
        a.set_pose({"shoulder": 85})
        a.hold(g / 1000)
        for _ in range(int(1.5 / arm_physics.DT)):
            mujoco.mj_step(a.model, a.data)
        m, d = a.model, a.data
        sh = m.joint("shoulder")
        axis_y = float(d.xanchor[sh.id][1])
        first = m.body("shoulder").id
        lever = 0.0
        for b in range(first, m.nbody):                  # the shoulder's link and everything beyond it
            lever += float(m.body_mass[b]) * 9.81 * (float(d.xipos[b][1]) - axis_y)
        got = abs(float(d.actuator_force[m.actuator("shoulder").id]))
        r.append(check(f"held out (shoulder 85 degrees) with {g} g in the gripper: the shoulder gives the torque the lever sum says "
                       "(each part's weight times how far out it is), within 2 %", abs(got - lever) < 0.02 * lever,
                       f"{got:.4f} N.m against {lever:.4f}"))
        a.hold(0)
    return r


def move_tests():
    """Steps 2 and 3: its moves as they are, and the verdict."""
    r = []
    a = arm_physics.Arm()
    names = [m["name"] for m in a.lib["moves"]]
    r.append(check("its moves are the arm engine's (moves.json), pick_place among them, carrying",
                   "pick_place" in names and next(m for m in a.lib["moves"] if m["name"] == "pick_place").get("carries")))
    words = {n: arm_physics.check(move=n)["verdict"]["word"] for n in names}
    r.append(check("on Stock every move holds (under 80 % of each servo, only the gripper near the desk), and pick_place carries 100 g",
                   all(w == "holds" for n, w in words.items() if n != "pick_place") and words["pick_place"] == "carries 100 g",
                   str(words)))
    pp = arm_physics.check(move="pick_place")["runs"]
    r.append(check("a heavier payload takes more of the shoulder's torque, and the grip it needs grows with it",
                   pp[0]["load"]["shoulder"] < pp[50]["load"]["shoulder"] < pp[100]["load"]["shoulder"]
                   and 0 == pp[0]["need_n"] < pp[50]["need_n"] < pp[100]["need_n"] < pp[100]["grip_n"],
                   str({g: (x["load"]["shoulder"], x["need_n"]) for g, x in pp.items()})))
    low = arm_physics.check(move={"name": "into_desk", "start": "ready", "frames": [{"shoulder": 75, "elbow": 60, "wrist_pitch": 60}]})
    r.append(check("a move reaching into the desk: HITS THE DESK (the gripper may touch, nothing else) or OVER TORQUE as it pushes",
                   low["verdict"]["word"].startswith(("HITS THE DESK", "OVER TORQUE")), str(low["verdict"])))
    v = arm_physics.verdict({0: {"load": {"shoulder": 0.3}, "touched": [], "held": True, "need_n": 0, "grip_n": 5},
                             50: {"load": {"shoulder": 0.9}, "touched": [], "held": False, "need_n": 6, "grip_n": 5}}, 0.8)
    r.append(check("the verdict's words: at the lightest payload it fails at, with the heaviest it carries",
                   v["word"] == "OVER TORQUE, DROPS IT at 50 g (carries 0 g)", v["word"]))
    return r


def move_check_tests():
    """Step 4: the move check (matrix.py, the Experiments tab) plays an arm's moves; nothing simulated or written."""
    import cells
    sys.path.insert(0, os.path.join(HERE, "..", "..", "Mapping"))
    import batch
    import freshness
    rb = arm_physics.robots.robot(arm_physics.DEFAULT)
    made = cells.made_from(rb)
    r = [check("its moves are the move check's, fingerprinted by arm_physics.py, the arm engine, its model and drawing, robot.json's arm and physics",
               cells.arming(rb) and "pick_place" in [m["name"] for m in cells.moves(rb)]
               and {"Software/Simulation/physics/arm_physics.py", "Software/Arm/arm_moves.py", arm_physics.DEFAULT + "/body.json"} <= set(made)
               and any(k.endswith("#arm") for k in made), str(sorted(made)))]
    opts = next((x for x in batch.move_options()["robots"] if x["robot"] == arm_physics.DEFAULT), None)
    r.append(check("the Experiments tab's + Move check offers it, with its three variants (the Moveo and Thor, with no model, aren't)",
                   bool(opts) and [v["key"] for v in opts["variants"]] == ["stock", "ok", "good"]
                   and not any(x["robot"] in ("Arm/Moveo", "Arm/Thor") for x in batch.move_options()["robots"]), str(opts)))
    fr = freshness.physics(arm_physics.DEFAULT)
    r.append(check("freshness reads its moves: a run for each move on each variant", fr["runs"] == 3 * len(cells.moves(rb)), str(fr["runs"])))
    return r


def main():
    r = model_tests() + move_tests() + move_check_tests()
    a = arm_physics.Arm()                                 # proposal 0119 part E: the payload's place is the drawing's
    grip = next(p for p in arm_physics.body.parts(arm_physics.body.load(a.rb)).values() if p.get("axis") == "grips")
    r.append(check("the payload sits at its drawing's gripper tip (tip_mm)", abs(a.tip_m - grip["tip_mm"] / 1000) < 1e-9))
    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()
