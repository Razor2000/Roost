#!/usr/bin/env python3
"""Test the script that adds a robot (addrobot.py, proposal 0049): from each kind's demo robot, with
nothing changed, a robot whose variants, drawing and profile are sound and whose notes are every one
not started; scaled to twice the size (sizes and lengths doubled, turns and times not, the mass eight
times); a channel changed in the drawing and the wiring; and the refusals, each writing nothing.

    .venv/Scripts/python.exe Software/test_addrobot.py

Works in a temporary folder (a copy of stages.json, Addons/ and the five demo robots), never the
repository. Standard library only.
"""

import base64
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "Mapping"))
import addrobot   # noqa: E402  (puts Software/Simulation/urdf and moves on the path)
import basic_moves  # noqa: E402
import block_urdf   # noqa: E402
import body       # noqa: E402
import jsonc      # noqa: E402
import robots     # noqa: E402
from rnmap.profile import Profile   # noqa: E402

REPO = os.path.normpath(os.path.join(HERE, ".."))
DEMOS = {"humanoid": "Humanoid/Example-Humanoid", "arm": "Arm/Example-Arm", "car": "Car/Example-Car",
         "hexapod": "Hexapod/Example-Spider", "quadcopter": "Flying/Example-Quadcopter"}
MORE_DEMOS = ["Humanoid/Example-Humanoid-18"]       # a kind's other demo robots, started from by "from"
TESTBOTS = {"humanoid": "Software/Testbots/humanoid", "arm": "Software/Testbots/arm", "car": "Software/Testbots/car",
            "hexapod": "Software/Testbots/hexapod", "quadcopter": "Software/Testbots/quadcopter"}   # the test robots (proposal 0099)


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def make_root():
    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, "Software"))
    shutil.copy(os.path.join(REPO, "Software", "stages.json"), os.path.join(root, "Software", "stages.json"))
    shutil.copytree(os.path.join(REPO, "Software", "Addons"), os.path.join(root, "Software", "Addons"))
    # each kind's demo place holds its frozen test robot (proposal 0099: never a robot the app can change); the
    # humanoid's second demo is a second copy of it (there's no 18-servo test robot: what it covered goes untested)
    sources = {**{d: TESTBOTS[k] for k, d in DEMOS.items()}, **dict.fromkeys(MORE_DEMOS, TESTBOTS["humanoid"])}
    for d, src in sources.items():
        shutil.copytree(os.path.join(REPO, *src.split("/")), os.path.join(root, *d.split("/")))
    for d in MORE_DEMOS:                                 # its profile under a name of its own (profiles are named once)
        rbj_path = os.path.join(root, *d.split("/"), "robot.json")
        rbj = jsonc.load(rbj_path)
        old = rbj["paths"]["profile"]
        new = old.rsplit(".", 1)[0] + "-" + d.rsplit("-", 1)[-1].lower() + ".json"
        os.rename(os.path.join(root, *d.split("/"), old), os.path.join(root, *d.split("/"), new))
        rbj["paths"]["profile"] = new
        with open(rbj_path, "w", encoding="utf-8") as f:
            json.dump(rbj, f, indent=2)
    return root


def tree(root):
    return sorted(os.path.join(dp, f) for dp, _, fs in os.walk(root) for f in fs)


def robot_in(root, rel):
    return addrobot._rb(root, rel, jsonc.load(os.path.join(root, *rel.split("/"), "robot.json")))


def refuses(root, answers):
    """Does it refuse, writing nothing? (the files in root the same before and after)"""
    before, snap = tree(root), {}
    for p in before:
        with open(p, "rb") as f:
            snap[p] = f.read()
    bad = addrobot.answers_problems(answers, root)
    try:
        addrobot.create(answers, root)
        raised = False
    except ValueError:
        raised = True
    same = tree(root) == before and all(open(p, "rb").read() == snap[p] for p in before)
    return bool(bad) and raised and same


def main():
    r = []
    root = make_root()
    try:
        for kind, demo in DEMOS.items():
            rel = f"{addrobot.FOLDERS[kind]}/Made-{kind}"
            written = addrobot.create({"kind": kind, "name": f"Made {kind}"}, root)
            rb = robot_in(root, rel)
            prob = robots.problems(rb)
            r.append(check(f"{kind}: from its demo robot, nothing changed: variants pass robots.problems", prob == [], "; ".join(prob)))
            b = body.load(rb)
            dwire = json.load(open(os.path.join(root, *demo.split("/"), "wiring.json")))
            wire = json.load(open(os.path.join(rb.dir, "wiring.json")))
            bprob = body.problems(b, "body.json", kind)
            r.append(check(f"{kind}: its drawing passes body.problems and gives its wiring.json exactly",
                           bprob == [] and body.wiring_problems(b, wire) == [] and wire["servos"] == dwire["servos"]
                           and wire["sensors"] == dwire["sensors"], "; ".join(bprob + body.wiring_problems(b, wire))))
            p = jsonc.load(os.path.join(rb.dir, rb.data["paths"]["profile"]))
            r.append(check(f"{kind}: its profile loads (rnmap.profile.Profile), under the robot's name",
                           Profile(p).name == f"Made {kind}" and rb.data["paths"]["profile"] == f"made-{kind}.json"))
            st = rb.stages()
            r.append(check(f"{kind}: every stage not started (and none robot-tested, no date)",
                           all(s["status"] in ("not started", "not for this robot") for s in st)
                           and not any("date" in s for s in st) and rb.data.get("example") is None))
            r.append(check(f"{kind}: its variants a folder each: Variants/Stock/variant.json, robot.json's \"variants\" naming stock alone (proposal 0115)",
                           os.path.isfile(os.path.join(rb.dir, "Variants", "Stock", "variant.json"))
                           and rb.data["paths"]["variants"] == "Variants" and rb.data["variants"]["order"] == ["stock"]
                           and rb.data["variants"]["main"] == "stock" and list(rb.variants()) == ["stock"]))
            r.append(check(f"{kind}: its stock variant is described as itself, not as the demo robot",
                           "demo" not in rb.variants()["stock"].get("about", "").lower(), rb.variants()["stock"].get("about", "")))
            r.append(check(f"{kind}: robots.names has it; the index lists it; it wrote what it said",
                           rel in robots.names(root)
                           and any(e.get("robot") == rel for e in jsonc.load(os.path.join(
                               root, "Software", "Mapping", "robots", "index.json"))["files"])
                           and all(os.path.isfile(w) for w in written)
                           and os.path.isfile(os.path.join(rb.dir, "README.md"))
                           and os.path.isfile(os.path.join(rb.dir, "Proposals", "README.md"))
                           and (rb.has("joint_map") == (kind == "humanoid"))
                           and os.path.isfile(os.path.join(rb.dir, "moves.json")) == (kind == "arm")))

        # twice the size
        for kind, demo in DEMOS.items():
            ddir = os.path.join(root, *demo.split("/"))
            dprof = jsonc.load(os.path.join(ddir, jsonc.load(os.path.join(ddir, "robot.json"))["paths"]["profile"]))
            dsize = addrobot._demo_size(kind, dprof)
            rel = f"{addrobot.FOLDERS[kind]}/Big-{kind}"
            addrobot.create({"kind": kind, "name": f"Big {kind}", "size_m": 2 * dsize}, root)
            rb = robot_in(root, rel)
            prob = robots.problems(rb) + body.problems(body.load(rb), "body.json", kind)
            p = jsonc.load(os.path.join(rb.dir, f"big-{kind}.json"))
            db, bb = json.load(open(os.path.join(ddir, "body.json"))), body.load(rb)
            ok = prob == []
            for k in ("radius_m", "height_m", "step_m", "flight_m"):
                if k in dprof:
                    ok = ok and abs(p[k] - 2 * dprof[k]) < 1e-9
            if "sensor_height_m" in dprof:
                h, dh = p["sensor_height_m"], dprof["sensor_height_m"]
                ok = ok and (all(abs(h[k] - 2 * dh[k]) < 1e-9 for k in dh) if isinstance(dh, dict) else abs(h - 2 * dh) < 1e-9)
            for n, m in dprof.get("moves", {}).items():
                for k in ("dx", "dy", "sx"):
                    if k in m:
                        ok = ok and abs(p["moves"][n][k] - 2 * m[k]) < 1e-9
                for k in ("dth", "sth", "time_s"):
                    ok = ok and p["moves"][n].get(k) == m.get(k)
            lengths = [(n, q["length_mm"]) for n, q in db["parts"].items() if "length_mm" in q]
            ok = ok and all(bb["parts"][n]["length_mm"] == 2 * x for n, x in lengths)
            ok = ok and all(bb["parts"][n].get("range_deg") == q.get("range_deg") for n, q in db["parts"].items())
            dmass = robot_in(root, demo).file()["mass_g"]
            ok = ok and rb.file()["mass_g"] == 8 * dmass
            r.append(check(f"{kind}: at twice the size, sizes and lengths doubled, turns, times, ranges unchanged, mass eight times",
                           ok, "; ".join(prob)))

        # a mass given, a channel changed
        parts = body.parts(json.load(open(os.path.join(root, *DEMOS["humanoid"].split("/"), "body.json"))))
        servo = next(n for n, q in parts.items() if q["type"] == "servo")
        sensor = next(n for n, q in parts.items() if q["type"] == "sensor")
        addrobot.create({"kind": "humanoid", "name": "Chan Bot", "mass_g": 1234,
                         "channels": {servo: 77, sensor: None}, "controller": {"name": "My board", "channels": 18, "link": "serial 115200"},
                         "summary": "a test"}, root)
        rb = robot_in(root, "Humanoid/Chan-Bot")
        b = body.load(rb)
        wire = json.load(open(os.path.join(rb.dir, "wiring.json")))
        r.append(check("a channels change is in the drawing and the wiring (null: left out), the mass and controller as given",
                       b["parts"][servo]["channel"] == 77 and wire["servos"][servo] == 77 and b["parts"][sensor]["port"] is None
                       and sensor not in wire["sensors"] and body.wiring_problems(b, wire) == [] and rb.file()["mass_g"] == 1234
                       and rb.data["summary"] == "a test"))
        demo_rb = robot_in(root, DEMOS["humanoid"])
        c, uart = rb.data["controller"], rb.data["controller"]["ports"]["uart"]
        r.append(check("the answers' controller: its name, channels 18 ([0, 17]) and link serial 115200 applied to the demo's section; power the demo's",
                       c["name"] == "My board" and c["channels"] == [0, 17] and uart["pc"] == "serial" and uart["baud"] == 115200
                       and {k: v for k, v in c["ports"].items() if k != "uart"} == {k: v for k, v in demo_rb.data["controller"]["ports"].items() if k != "uart"}
                       and rb.data["power"] == demo_rb.data["power"] and "Controller: My board." in open(os.path.join(rb.dir, "README.md")).read()))
        same = robot_in(root, "Humanoid/Made-humanoid")
        r.append(check("no controller answer: a new humanoid gets the demo's section and power as they are",
                       same.data["controller"] == demo_rb.data["controller"] and same.data["power"] == demo_rb.data["power"]
                       and same.controller_channels() == list(range(24)) and robots.problems(same) == []))

        # a folder without a robot.json is filled
        os.makedirs(os.path.join(root, "Hexapod", "Spider"))
        r.append(check("a folder without a robot.json is filled",
                       addrobot.answers_problems({"kind": "hexapod", "name": "Spider"}, root) == []
                       and addrobot.create({"kind": "hexapod", "name": "Spider"}, root) != []
                       and os.path.isfile(os.path.join(root, "Hexapod", "Spider", "robot.json"))))

        # a drawing given whole
        good = json.load(open(os.path.join(root, *DEMOS["car"].split("/"), "body.json")))
        r.append(check("a drawing given whole is used as it is", addrobot.answers_problems({"kind": "car", "name": "Own", "body": good}, root) == []))

        # the refusals
        def clash(kind, name, folder_files):
            d = os.path.join(root, addrobot.FOLDERS[kind], addrobot.default_folder(name))
            os.makedirs(d, exist_ok=True)
            for f in folder_files:
                open(os.path.join(d, f), "w").write("mine")
        clash("car", "Has File", ["wiring.json"])
        broken = json.loads(json.dumps(good))
        next(q for q in broken["parts"].values() if q["type"] == "servo")["axis"] = "sideways"
        os.makedirs(os.path.join(root, "Software", "Mapping", "robots"), exist_ok=True)
        open(os.path.join(root, "Software", "Mapping", "robots", "taken.json"), "w").write("{}")
        for what, answers in [
                ("a folder with a robot.json", {"kind": "humanoid", "name": "Chan Bot"}),
                ("a file already there", {"kind": "car", "name": "Has File"}),
                ("a profile name taken (another robot's)", {"kind": "car", "name": "x", "folder": "Made-car"}),
                ("a profile name taken (Software/Mapping/robots/)", {"kind": "car", "name": "Taken"}),
                ("a controller link with a pc that isn't one of ports.PCS", {"kind": "humanoid", "name": "Pigeon", "controller": {"name": "x", "link": "pigeon 9600"}}),
                ("an unknown kind", {"kind": "plane", "name": "Plane"}),
                ("a size outside 0.2-5 times the demo's (units: mm)", {"kind": "humanoid", "name": "Huge", "size_m": 400}),
                ("a size outside 0.2-5 times the demo's (too small)", {"kind": "car", "name": "Tiny", "size_m": 0.01}),
                ("a drawing with a problem", {"kind": "car", "name": "Broken", "body": broken}),
                ("a channel on a part that isn't there", {"kind": "car", "name": "Nowhere", "channels": {"nothing": 1}}),
                ("a channel used twice", {"kind": "humanoid", "name": "Twice", "channels": {servo: 0, sensor: 0, "nothing": 3}})]:
            r.append(check(f"refused, writing nothing: {what}", refuses(root, answers)))
        rb = robot_in(root, "Humanoid/Made-humanoid")
        r.append(check("a humanoid starts from the kind's first demo (16 servos) when \"from\" is left out",
                       "Humanoid/Example-Humanoid" in rb.data["about"] and len(json.load(open(os.path.join(rb.dir, "wiring.json")))["servos"]) == 16))
        addrobot.create({"kind": "humanoid", "name": "Yaw Bot", "from": "Humanoid/Example-Humanoid-18"}, root)
        rb = robot_in(root, "Humanoid/Yaw-Bot")
        wire = json.load(open(os.path.join(rb.dir, "wiring.json")))
        r.append(check("\"from\": a humanoid made from the kind's second demo inherits its drawing and wiring",
                       robots.problems(rb) == [] and len(wire["servos"]) == 16 and "Humanoid/Example-Humanoid-18" in rb.data["about"]))
        r.append(check("\"from\" must be one of the kind's demo robots",
                       refuses(root, {"kind": "humanoid", "name": "Wrong", "from": "Car/Example-Car"})
                       and refuses(root, {"kind": "humanoid", "name": "Nothing", "from": "Humanoid/Nope"})))
        addrobot.create({"kind": "humanoid", "name": "Good Bot", "variant": "good"}, root)
        rb = robot_in(root, "Humanoid/Good-Bot")
        demo_good = robot_in(root, "Humanoid/Example-Humanoid").variants()["good"]
        mine = rb.variants()
        r.append(check("\"variant\": built as the demo's Good, its one variant is stock with Good's add-ons",
                       robots.problems(rb) == [] and list(mine) == ["stock"] and mine["stock"]["addons"] == demo_good["addons"]
                       and not mine["stock"].get("from"),
                       "; ".join(robots.problems(rb))))
        for start in ("Humanoid/Example-Humanoid", "Humanoid/Example-Humanoid-18"):
            nm = "Sim " + start.split("-")[-1]
            addrobot.create({"kind": "humanoid", "name": nm, "from": start, "size_m": 0.40}, root)
            rb = robot_in(root, f"Humanoid/{addrobot.default_folder(nm)}")
            lib = json.load(open(rb.path("library"), encoding="utf-8"))
            wanted = block_urdf.make(rb) == open(rb.path("urdf"), encoding="utf-8").read()
            h = basic_moves.Humanoid(rb)
            r.append(check(f"a humanoid from {start}, bigger, inherits a block model, joint map, mounts and basic moves made from its own drawing",
                           wanted and os.path.isfile(rb.path("joint_map")) and bool(rb.data.get("mounts_at"))
                           and lib == h.library(lib["step_mm"], rb)
                           and rb.data["standard_pose"] == h.std and rb.data["physics"]["feet"] == ["left_foot", "right_foot"]
                           and robots.problems(rb) == []))
        r.append(check("\"variant\" must be one of the demo's variants",
                       refuses(root, {"kind": "humanoid", "name": "No Such", "variant": "best"})))
        r.append(check("demos(kind): both humanoid demos, in name order",
                       addrobot.demos("humanoid", root) == ["Humanoid/Example-Humanoid", "Humanoid/Example-Humanoid-18"]))
        r.append(check("the default folder: each run of other characters a dash", addrobot.default_folder("My Biped (v2)!") == "My-Biped-v2"))

        # a robot made from another by a body change (Decision 0045): here, from the 16-servo example's Good
        src = robot_in(root, "Humanoid/Example-Humanoid")
        addrobot.create({"name": "Good Hips", "made_from": {"robot": "Humanoid/Example-Humanoid", "variant": "good"}}, root)
        rb = robot_in(root, "Humanoid/Good-Hips")
        st = rb.variants()["stock"]
        r.append(check("made_from: robot.json names the robot and variant, its kind taken from there",
                       rb.data.get("made_from") == {"robot": "Humanoid/Example-Humanoid", "variant": "good"}
                       and rb.data["kind"] == "humanoid"))
        r.append(check("...its stock: that variant's add-ons, no note of its own on stages 1 and 2 (carried over)",
                       st["addons"] == src.variants()["good"]["addons"]
                       and not {"bringup", "language"} & set(st.get("notes", {}))))
        r.append(check("...its drawing that robot's, unscaled, and its weight that robot's",
                       body.parts(body.load(rb)).keys() == body.parts(body.drawing(src, "good")).keys()
                       and all(p.get("length_mm") == (body.drawing(src, "good"))["parts"][n].get("length_mm")
                               for n, p in body.parts(body.load(rb)).items())
                       and rb.file()["mass_g"] == src.file()["mass_g"]))
        r.append(check("...refused: a robot that isn't there, a variant it hasn't got, another kind",
                       refuses(root, {"name": "Nope", "made_from": "Humanoid/Nobody"})
                       and refuses(root, {"name": "Nope", "made_from": {"robot": "Humanoid/Example-Humanoid", "variant": "best"}})
                       and refuses(root, {"name": "Nope", "kind": "car", "made_from": "Humanoid/Example-Humanoid"})))
        png = base64.b64encode(b"\x89PNG\r\n\x1a\n" + b"\0" * 40).decode()
        addrobot.create({"kind": "humanoid", "name": "Pictured", "photo": {"file": "photo-front.png", "data": png}}, root)
        made = os.path.join(root, "Humanoid", "Pictured")
        r.append(check("a photo: written into its folder as it was sent, and named on its drawing's main view",
                       open(os.path.join(made, "photo-front.png"), "rb").read() == base64.b64decode(png)
                       and jsonc.load(os.path.join(made, "body.json"))["views"]["main"]["photo"] == "photo-front.png"))
        r.append(check("...refused, writing nothing: a file name with a path or capitals, data that isn't base64, a JPEG named .png",
                       refuses(root, {"kind": "humanoid", "name": "Nope", "photo": {"file": "../x.png", "data": png}})
                       and refuses(root, {"kind": "humanoid", "name": "Nope", "photo": {"file": "Photo.png", "data": png}})
                       and refuses(root, {"kind": "humanoid", "name": "Nope", "photo": {"file": "p.png", "data": "not base64!"}})
                       and refuses(root, {"kind": "humanoid", "name": "Nope",
                                          "photo": {"file": "p.png", "data": base64.b64encode(b"\xff\xd8\xff" + b"\0" * 9).decode()}})))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    drawn = {"parts": {"torso": {"type": "body"}, "hip": {"type": "servo", "parent": "torso", "length_mm": 48, "offset_mm": [-27.2, 0, 39.7]},
                       "knee": {"type": "servo", "parent": "hip", "length_mm": 56}}}
    big = addrobot.scale_body(drawn, 2)["parts"]
    r.append(check("scaled twice: an offset_mm doubled to a tenth of a mm, its length_mm its own; other lengths doubled",
                   big["hip"]["offset_mm"] == [-54.4, 0, 79.4] and big["hip"]["length_mm"] == 96 and big["knee"]["length_mm"] == 112, str(big)))
    car = addrobot.scale_body({"parts": {"chassis": {"type": "body"}, "motor": {"type": "motor", "parent": "chassis", "torque_nm": 0.1},
                                         "wheel": {"type": "wheel", "parent": "motor", "radius_mm": 32, "width_mm": 22}}}, 1.5)["parts"]
    r.append(check("a wheel's size scales with the car (Decision 0057), its motor's torque doesn't",
                   car["wheel"]["radius_mm"] == 48 and car["wheel"]["width_mm"] == 33 and car["motor"]["torque_nm"] == 0.1, str(car)))
    print(f"\n{sum(r)} of {len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())
