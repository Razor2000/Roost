#!/usr/bin/env python3
"""Test the block URDF maker (block_urdf.py, proposal 0049): a part on the body goes exactly where its
offset_mm says; an axis drawn "-pitch" turns the other way; every robot's drawing (the ones seen from
above and from the side too) makes a URDF MuJoCo loads; the RoboNova's model's meshes go on the
drawing's links by servo channel; and the match test, which says how far a drawing is from its
robot's 3D model, finds the RoboNova's drawings within half a millimetre of its model, joint by joint,
with only the elbows turning differently (to be checked at stage 2's sign-off: the maintainer,
2026-11-29), so its URDF still comes from its model.

    .venv/Scripts/python.exe Software/Simulation/urdf/test_block_urdf.py
"""

import copy
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.normpath(os.path.join(HERE, "..", "..")), os.path.normpath(os.path.join(HERE, "..", "physics"))]
import block_urdf  # noqa: E402
import body        # noqa: E402
import robots      # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 3, "Software", "Mapping"))
import testbots   # noqa: E402  (the test robots: never a robot the app can change, proposal 0099)
testbots.register()

try:
    import mujoco  # noqa: E402
except ImportError:      # the check says so, rather than failing on a PC without it
    mujoco = None


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""))
    return ok


DRAWING = {"about": "a made-up bot", "views": {"main": {"outline": "humanoid", "from": "front"}},
           "parts": {"torso": {"type": "body", "at": {"main": [200, 120]}},
                     "left hip": {"type": "servo", "channel": 0, "parent": "torso", "axis": "roll", "range_deg": [-45, 45],
                                  "length_mm": 50, "at": {"main": [240, 220]}},
                     "left knee": {"type": "servo", "channel": 1, "parent": "left hip", "axis": "pitch", "range_deg": [-45, 45],
                                   "length_mm": 60, "at": {"main": [240, 300]}}}}


def main():
    r = []
    b = copy.deepcopy(DRAWING)
    pos = block_urdf.layout(b)
    r.append(check("without an offset, a part on the body goes the way it's drawn", pos["left hip"][2] < 0 and pos["left hip"][0] < 0))
    b["parts"]["left hip"]["offset_mm"] = [-30, 0, 40]
    pos = block_urdf.layout(b)
    r.append(check("with an offset_mm, exactly there (and what hangs from it follows)",
                   [round(x * 1000, 3) for x in pos["left hip"]] == [-30, 0, 40]
                   and [round(x * 1000, 3) for x in pos["left knee"]] == [-30, 0, -20], str(pos)))
    b["parts"]["left knee"]["axis"] = "-pitch"
    joints = {j["name"]: j["axis"] for j in block_urdf.model(b)["joints"]}
    r.append(check('an axis drawn "-pitch" turns about -x; "roll" about +y', joints == {"left_hip": (0, 1, 0), "left_knee": (-1, 0, 0)}, str(joints)))

    sided = copy.deepcopy(DRAWING)
    sided["views"]["second"] = {"outline": "humanoid-side", "from": "side"}
    sided["parts"]["torso"]["at"]["second"] = [200, 120]
    sided["parts"]["left hip"]["at"]["second"] = [200, 220]
    sided["parts"]["left knee"]["at"]["second"] = [230, 300]       # the knee ahead of the hip
    pos = block_urdf.layout(sided)
    r.append(check("a side view: a forward step from it (the knee ahead), none without one",
                   pos["left knee"][1] > 0.01 and block_urdf.layout(DRAWING)["left knee"][1] == 0, str(pos["left knee"])))
    ex = robots.robot(testbots.KINDS["humanoid"])
    pos = block_urdf.layout(body.load(ex))
    r.append(check("the example humanoid's side view: its chest sensor ahead of the body, every leg joint straight below the last",
                   pos["chest sensor"][1] > 0 and all(abs(pos[n][1]) < 1e-9 for n in pos if "hip" in n or "knee" in n or "ankle" in n)))

    rb = robots.robot(testbots.FOLDER)
    model_urdf = rb.path("urdf")
    r.append(check("the RoboNova's URDF is still its model's (it switches only once the match test passes)",
                   not block_urdf.is_block(rb)))
    # the model is the robot as found, with the dart launcher on ch 15 (robot.json model_includes): Current's
    # right grip (on since 2026-11-29) sits 20 mm nearer its elbow than the launcher's aim, so it's left out here
    for variant, extra, leave in (("stock", [9, 15], ()), ("current", [15], ("right grip",))):
        drawn = body.load(rb, variant)
        drawn["parts"] = {n: p for n, p in drawn["parts"].items() if n not in leave}
        m = block_urdf.match(drawn, model_urdf)
        far = [(x["channel"], x["off_mm"]) for x in m["rows"] if x["off_mm"] > 0.5]
        other = sorted(x["part"] for x in m["rows"] if x["axis"] != "same")
        r.append(check(f"the RoboNova's {variant} drawing: every joint within 0.5 mm of its model", not far, str(far)))
        r.append(check("... every joint turning the model's way but the elbows (stage 2's sign-off checks them)",
                       other == ["left elbow", "right elbow"], str(other)))
        r.append(check(f"... the channels only the model has: {extra or 'none'} (the model is the robot as found, with the launcher)",
                       m["only_model"] == extra and m["only_drawing"] == [] and not m["ok"], str(m["only_model"])))

    meshes = block_urdf.model_meshes(model_urdf)
    cur = body.load(rb, "current")
    keys = set(block_urdf._link_keys(cur).values())
    r.append(check("the model's meshes by channel: one for each of Current's links (the body as \"body\")", keys <= set(meshes),
                   str(sorted(keys - set(meshes), key=str))))
    r.append(check("... every mesh file there", all(os.path.isfile(f) for v in meshes.values()
                                                    for f in [v["collision"]] + [f for f, _ in v["visual"]])))

    if mujoco is None:
        r.append(check("MuJoCo is installed (uv sync --all-groups)", False))
    else:
        bad = []
        for n in robots.names():
            one = robots.robot(n)
            if one.has("body"):
                try:
                    mujoco.MjModel.from_xml_string(block_urdf.make(one))
                except Exception as e:   # noqa: BLE001  (named in the failure)
                    bad.append(f"{n}: {str(e)[:120]}")
        r.append(check("every robot's drawing (front, side and above) makes a URDF MuJoCo loads", not bad, "; ".join(bad)))
        from physics import binary_stl   # MuJoCo reads binary STL; OpenSCAD's are ASCII
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "meshes"))
            here = {}
            for k, v in meshes.items():
                for f in [v["collision"]] + [f for f, _ in v["visual"]]:
                    to = os.path.join(d, "meshes", os.path.basename(f))
                    if not os.path.isfile(to):
                        binary_stl(f, to)
                here[k] = {"visual": [(os.path.join(d, "meshes", os.path.basename(f)), c) for f, c in v["visual"]],
                           "collision": os.path.join(d, "meshes", os.path.basename(v["collision"]))}
            text = block_urdf.make(rb, cur, meshes=here, out_dir=d)
            with open(os.path.join(d, "t.urdf"), "w", encoding="utf-8") as f:
                f.write(text)
            try:
                m = mujoco.MjModel.from_xml_path(os.path.join(d, "t.urdf"))
                ok, why = m.njnt == 18 and "<box" not in text, f"{m.njnt} joints"
            except Exception as e:   # noqa: BLE001
                ok, why = False, str(e)[:200]
            r.append(check("the RoboNova's Current from its drawing with its model's meshes: loads, 18 joints, no block left", ok, why))
    print(f"\n{sum(r)} of {len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())
