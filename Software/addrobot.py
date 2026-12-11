#!/usr/bin/env python3
"""Add a robot: a new robot's folder, drawn from its kind's demo robot (proposal 0049, 0002).

    .venv/Scripts/python.exe Software/addrobot.py answers.json
    .venv/Scripts/python.exe Software/addrobot.py --kind humanoid --name "My Biped" --size 0.40 --mass 2000

    import addrobot
    addrobot.answers_problems(answers, root)   # what's wrong, before anything is written ([] if nothing)
    addrobot.plan(answers, root)               # that, the folder and the files it would write (the Add a robot page's check)
    addrobot.create(answers, root)             # writes the folder, returns the files written

The answers (a dict, or a JSON file on the command line), one per step of the Add a robot page:

    {"kind": "humanoid", "name": "My Biped", "from": "Humanoid/Example-Humanoid", "variant": "stock", "folder": "My-Biped", "summary": "...",
     "channels": {"left knee": 2, "head pan": null}, "body": {...},
     "controller": {"name": "MR-C3024", "channels": 24, "link": "serial 9600"},
     "size_m": 0.40, "mass_g": 2000}

Only "kind" and "name" are needed. "from" is the demo robot it starts from and inherits everything
from ("Humanoid/Example-Humanoid-18"), one of the kind's (demos(kind)); left out, the kind's first
(the 16-servo humanoid for a humanoid). "variant" is which of that demo's variants it is built
as (usually "stock", the default): it becomes the new robot's stock, its one variant (Decision 0040),
with that variant's add-ons, drawing (its own if it has one), and its notes'
"how". The demo's other variants aren't copied. "folder" is the name with each run of characters that aren't
letters or digits made a dash. "body" is a whole body.json (the page's drawing), else the demo
robot's, scaled. "channels" sets parts' channels or ports on the drawing (null: find with the probe).
"controller" changes the demo's controller section (robot.json "controller" and "power", which every
new robot gets from its demo, or from the robot it's made from): "name" replaces its name, "channels" (a
count n) makes its channels [0, n-1], and "link" ("<pc> <baud>", e.g. "serial 9600": a pc from
ports.PCS) sets how the PC reaches the first of its ports that carries commands. "size_m" left out is the demo's; "mass_g" left out is the
demo's, scaled.

"photo" is a photo of the robot for its drawing's main view (the Add a robot page's, proposal 0049):
{"file": "photo-front.jpg" (lower-case letters, digits and dashes, .jpg or .png), "data": the image in base64}, at
most 3 MB, written into its folder (so it's published with the project) and named in its drawing's main view.
"made_from" makes it from another robot by a body change (Decision 0045): "Kind/Name", or {"robot":
"Kind/Name", "variant": "<id>"} (that robot's main variant if left out; "kind" its kind if left out).
Its robot.json then names that robot; its drawing is that variant's (its own, else the robot's), its
size and weight that robot's (scaled if "size_m" differs), its stock that variant's add-ons with no note
on stages 1 and 2 (they carry over: robots.Robot.notes); its profile, moves and model still come from
the kind's demo robot. Nothing of that robot's own is copied: its add-ons and documents are shared.

It goes in the kind's folder (humanoid Humanoid/, arm Arm/, car Car/, hexapod Hexapod/, quadcopter
Flying/), then "folder". A folder that already has a robot.json is refused; a folder without one
is filled, but no file that is there is overwritten: a clash refuses the whole robot, naming the
files, and nothing is written. Its demo robot is "from", else the kind's first with "example": true. Its
numbers are scaled by s = size_m / the demo's size (a humanoid's height, a car's length, a hexapod's
or quadcopter's span: twice radius_m; an arm's reach, 0.35 m), which must be 0.2 to 5 (a slip of the
units): the profile's radius_m, height_m, step_m, flight_m, sensor_height_m and each move's dx, dy
and sx, and the drawing's length_mm. Not scaled: turns, times, ranges. The mass, if not given, is
the demo's times s cubed, rounded to 10 g. Every number stays a guess until measured.

Written: robot.json, the profile (<folder in lower case>.json), body.json, wiring.json (from the
drawing), Variants/Stock/variant.json (stock only, every stage not started; robot.json "variants" says what's about all its variants), moves.json (an arm's), README.md,
Proposals/README.md and Programs/stock/README.md (its programs' folder: proposal 0060); then Software/Mapping/robots/index.json again, and, in the repository,
README.md's robot table. A humanoid made from a demo with a block model (proposal 0086) also gets its
simulation, made again from its own scaled drawing: its block URDF (block_urdf.py), joint map, where its add-ons' weights sit,
basic move library (basic_moves.py, the demo's step scaled) and the robot.json sections the physics
reads (its standing pose from the designer, its mounts the demo's scaled), at the demo's paths. Not written: a joint_map.csv for any
other robot, anything in Third-Party/ or Private/.

Standard library only; every path comes from root.
"""

import base64
import copy
import csv
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "Mapping"))
sys.path.insert(0, os.path.join(HERE, "Simulation", "urdf"))
sys.path.insert(0, os.path.join(HERE, "Simulation", "moves"))
import basic_moves  # noqa: E402  (Software/Simulation/moves/basic_moves.py: a humanoid's basic moves)
import block_urdf   # noqa: E402  (Software/Simulation/urdf/block_urdf.py: the model from the drawing)
import body       # noqa: E402  (Software/body.py: the drawing)
import jsonc      # noqa: E402  (Software/jsonc.py)
import kinds      # noqa: E402  (Software/kinds.py: each kind's folder, size and simulation, proposal 0119)
import ports as portlib  # noqa: E402  (Software/ports.py: the port format)
import profiles   # noqa: E402  (Software/Mapping/profiles.py: robots/index.json)
import robots     # noqa: E402  (Software/robots.py: variants, their checks, dumps)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
FOLDERS = kinds.folders()          # each kind's top-level folder (Software/kinds.json)
ANSWER_KEYS = ("kind", "name", "from", "variant", "folder", "summary", "channels", "body", "controller", "size_m", "mass_g",
               "made_from", "photo")
PHOTO_MAX = 3_000_000               # a photo's bytes at most (the page makes it smaller first)
PHOTO_MAGIC = {".jpg": b"\xff\xd8\xff", ".png": b"\x89PNG\r\n\x1a\n"}


def _photo(answer):
    """(file name, its bytes) of a "photo" answer, or raises ValueError saying what's wrong."""
    if not isinstance(answer, dict) or not isinstance(answer.get("file"), str) or not isinstance(answer.get("data"), str):
        raise ValueError('photo should be {"file": "photo-front.jpg", "data": the image in base64}')
    name = answer["file"]
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*\.(jpg|png)", name):
        raise ValueError(f"photo: its file {name!r} should be lower-case letters, digits and dashes, .jpg or .png")
    try:
        data = base64.b64decode(answer["data"], validate=True)
    except ValueError:
        raise ValueError("photo: its data isn't base64") from None
    if len(data) > PHOTO_MAX:
        raise ValueError(f"photo: {len(data) // 1000} kB, more than {PHOTO_MAX // 1_000_000} MB: make it smaller")
    if not data.startswith(PHOTO_MAGIC[name[-4:]]):
        raise ValueError(f"photo: its data isn't a {name[-3:].upper()} image")
    return name, data
CONTROLLER_KEYS = ("name", "channels", "link")
SCALE = (0.2, 5)                    # s, the scale from the demo's size: outside it is a slip of the units
NOTE_KEEPS = ("how", "program", "move", "script")
GUESSES = "every number in it a guess until measured (the stages measure them)"


# ---------------------------------------------------------------- reading the demo robot
def demos(kind, root=ROOT):
    """The kind's demo robots ("Kind/Name" folders with "example": true), in name order: the examples
    a new robot of that kind can start from (a humanoid has two, 16 and 18 servos)."""
    return [n for n in robots.names(root)
            if (d := jsonc.load(os.path.join(root, *n.split("/"), "robot.json"))).get("example") and d.get("kind") == kind]


def _demo(kind, root, start=None):
    """(its folder name "Kind/Name", its robot.json) of the demo robot it starts from: start (one of the
    kind's demos) if given, else the kind's first; (None, None) if there's none."""
    found = demos(kind, root)
    n = start if start is not None else (found[0] if found else None)
    if n not in found:
        return None, None
    return n, jsonc.load(os.path.join(root, *n.split("/"), "robot.json"))


def _origin(made_from, root):
    """((its Robot, the variant), None) for a "made_from" answer: "Kind/Name", or {"robot": "Kind/Name",
    "variant": "<id>"} (the variant left out: that robot's main one); (None, None) for none; (None, why)
    if it names no robot or variant here."""
    if made_from is None:
        return None, None
    m = {"robot": made_from} if isinstance(made_from, str) else made_from
    if not isinstance(m, dict) or set(m) - {"robot", "variant"} or not isinstance(m.get("robot"), str):
        return None, 'made_from should be "<Kind>/<Name>" or {"robot": "<Kind>/<Name>", "variant": "<id>"}'
    if m["robot"] not in robots.names(root):
        return None, f"made_from: {m['robot']} isn't a robot here"
    orb = _rb(root, m["robot"], jsonc.load(os.path.join(root, *m["robot"].split("/"), "robot.json")))
    v = m.get("variant") or orb.main()
    if v not in orb.variants():
        return None, f"made_from: {m['robot']} has no variant {v!r} (it has {', '.join(orb.variants())})"
    return (orb, v), None


def _rb(root, name, data):
    """A robots.Robot for a folder in root (the class reads the repository's: made as test_roost's are)."""
    rb = robots.Robot.__new__(robots.Robot)
    rb.name, rb.dir, rb.data = name, os.path.join(root, *name.split("/")), data
    return rb


def _demo_size(kind, prof):
    """The demo's size in metres, as its kind measures it (Software/kinds.json "size": a humanoid's height, an
    arm's reach, a car's length, else its span)."""
    return kinds.size_m(kind, prof)


def default_folder(name):
    """The name with each run of characters that aren't letters or digits made a dash."""
    return re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-")


def _scaled(x, s):
    return round(x * s, 6)


def scale_profile(prof, s):
    """The profile with its sizes times s: radius_m, height_m, step_m, flight_m, sensor_height_m (a
    number or a table of them) and each move's dx, dy and sx. Turns, times and the rest unchanged."""
    p = copy.deepcopy(prof)
    for k in ("radius_m", "height_m", "step_m", "flight_m"):
        if isinstance(p.get(k), (int, float)):
            p[k] = _scaled(p[k], s)
    h = p.get("sensor_height_m")
    if isinstance(h, dict):
        p["sensor_height_m"] = {k: _scaled(v, s) for k, v in h.items()}
    elif isinstance(h, (int, float)):
        p["sensor_height_m"] = _scaled(h, s)
    for m in p.get("moves", {}).values():
        for k in ("dx", "dy", "sx"):
            if isinstance(m.get(k), (int, float)):
                m[k] = _scaled(m[k], s)
    return p


def scale_body(b, s):
    """The drawing with each part's length_mm times s, in whole mm, and its offset_mm (a part on the
    body, proposal 0049) times s to a tenth of a mm, its length_mm then the offset's own (so the two agree); a
    wheel's radius_mm and width_mm times s to a tenth of a mm (its speeds, torques and thrust are left as they are)."""
    b = copy.deepcopy(b)
    for p in b["parts"].values():
        if isinstance(p.get("offset_mm"), list):
            p["offset_mm"] = [round(x * s, 1) for x in p["offset_mm"]]
            if isinstance(p.get("length_mm"), (int, float)):
                p["length_mm"] = round(sum(x * x for x in p["offset_mm"]) ** 0.5)
        elif isinstance(p.get("length_mm"), (int, float)):
            p["length_mm"] = round(p["length_mm"] * s)
        for k in ("radius_mm", "width_mm"):
            if isinstance(p.get(k), (int, float)):
                p[k] = round(p[k] * s, 1)
    return b


def _dump(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


# ---------------------------------------------------------------- the plan: every file's text, and what's wrong
def _plan(answers, root, info=None):
    """(problems, files): files is {path relative to root: text}, in writing order, the folder's robot
    and the demo's. Nothing is written. info, a dict if given, gets what the page shows beside its
    answers: "size_m" (the size it starts from: the demo's, or the robot's it's made from), "scale"
    and "mass_g" (what it will weigh, given or scaled)."""
    info = {} if info is None else info
    if not isinstance(answers, dict):
        return ["the answers should be {kind, name, ...}: a dict (or a JSON object)"], {}
    bad = [f"{k!r} isn't one of the answers: {', '.join(ANSWER_KEYS)}" for k in answers if k not in ANSWER_KEYS]
    origin, bad_origin = _origin(answers.get("made_from"), root)
    if bad_origin:
        return bad + [bad_origin], {}
    if origin and answers.get("kind") is None:
        answers = {**answers, "kind": origin[0].data.get("kind")}       # made from a robot: its kind
    kind, name = answers.get("kind"), answers.get("name")
    if origin and kind != origin[0].data.get("kind"):
        bad.append(f"made_from: {origin[0].name} is a {origin[0].data.get('kind')}, not a {kind}")
    if kind not in FOLDERS:
        bad.append(f"kind {kind!r} isn't one of {', '.join(FOLDERS)}")
    if not isinstance(name, str) or not name.strip():
        bad.append("a robot needs a name")
    if bad:
        return bad, {}
    name = name.strip()
    folder = answers.get("folder") or default_folder(name)
    if not isinstance(folder, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", folder):
        return [f"its folder {folder!r} should be letters, digits and dashes (the name {name!r} gives none)"], {}
    if "summary" in answers and not isinstance(answers["summary"], str):
        bad.append("summary should be text")
    size, mass = answers.get("size_m"), answers.get("mass_g")
    for k, v in (("size_m", size), ("mass_g", mass)):
        if v is not None and (not isinstance(v, (int, float)) or isinstance(v, bool) or v <= 0):
            bad.append(f"{k} should be a number above 0")
    ctl = answers.get("controller")
    if ctl is not None and not (isinstance(ctl, dict) and ctl.get("name") and all(k in CONTROLLER_KEYS for k in ctl)):
        bad.append("controller should be {name, channels, link} (or left out: the demo's)")
    elif ctl and "channels" in ctl and not (isinstance(ctl["channels"], int) and not isinstance(ctl["channels"], bool) and ctl["channels"] >= 1):
        bad.append("controller.channels should be a count: a whole number, 1 or more")
    elif ctl and "link" in ctl and not (isinstance(ctl["link"], str) and 1 <= len(ctl["link"].split()) <= 2):
        bad.append('controller.link should be "<pc> <baud>" (e.g. "serial 9600")')
    chans = answers.get("channels")
    if chans is not None and not (isinstance(chans, dict) and all(
            v is None or (isinstance(v, int) and not isinstance(v, bool) and v >= 0) for v in chans.values())):
        bad.append("channels should be {part name: channel or port (a whole number) or null}")
    if answers.get("body") is not None and not isinstance(answers["body"], dict):
        bad.append("body should be a whole body.json (a dict)")
    photo = None
    if answers.get("photo") is not None:
        try:
            photo = _photo(answers["photo"])
        except ValueError as e:
            bad.append(str(e))
    start = answers.get("from")
    demo_name, demo = _demo(kind, root, start)
    if demo is None:
        bad.append(f"{start!r} isn't a demo robot for a {kind} (one of: {', '.join(demos(kind, root)) or 'none'})"
                   if start is not None else f"there is no demo robot for a {kind} (a robot.json with \"example\": true)")
    if bad:
        return bad, {}
    ddir = os.path.join(root, *demo_name.split("/"))
    drb = _rb(root, demo_name, demo)
    # --- its controller and power: the demo's (or the robot's it's made from, when it has them), then the answers
    section = origin[0].data if origin and "controller" in origin[0].data else demo
    controller = copy.deepcopy(section.get("controller")) if isinstance(section.get("controller"), dict) else None
    power = copy.deepcopy(section.get("power")) if isinstance(section.get("power"), dict) else None
    if ctl:
        controller = controller if controller is not None else {}
        controller["name"] = ctl["name"]
        if ctl.get("channels"):
            controller["channels"] = [0, ctl["channels"] - 1]
        if ctl.get("link"):
            pc, *rest = ctl["link"].split()
            first = next((e for e in controller.get("ports", {}).values()
                          if isinstance(e, dict) and "commands" in e.get("carries", [])), None)
            if pc not in portlib.PCS:
                bad.append(f"controller.link: {pc!r} isn't one of {', '.join(portlib.PCS)}")
            elif rest and not (rest[0].isdigit() and int(rest[0]) > 0):
                bad.append(f"controller.link: the baud {rest[0]!r} should be a whole number above 0")
            elif first is None:
                bad.append("controller.link: its controller has no port that carries commands")
            else:
                first["pc"] = pc
                if rest:
                    first["baud"] = int(rest[0])
                bad += portlib.problems(controller["ports"], "controller.link: ports")
    if bad:
        return bad, {}
    built_as = answers.get("variant") or "stock"
    if built_as not in drb.variants():
        return [f"variant {built_as!r} isn't one of {demo_name}'s: {', '.join(drb.variants())}"], {}

    # --- where
    rel = f"{FOLDERS[kind]}/{folder}"
    here = os.path.join(root, *rel.split("/"))
    if os.path.isfile(os.path.join(here, "robot.json")):
        return [f"{rel}/ is already a robot (it has a robot.json)"], {}
    dpaths = demo["paths"]
    prof = jsonc.load(os.path.join(ddir, dpaths["profile"]))
    profile_file = folder.lower() + ".json"
    taken = [n for n in robots.names(root)
             if os.path.basename(jsonc.load(os.path.join(root, *n.split("/"), "robot.json")).get("paths", {}).get("profile", "")) == profile_file]
    mapping = os.path.join(root, "Software", "Mapping", "robots")
    if taken:
        bad.append(f"the profile name {profile_file} is taken by {taken[0]}")
    elif os.path.isfile(os.path.join(mapping, profile_file)):
        bad.append(f"the profile name {profile_file} is taken by Software/Mapping/robots/{profile_file}")

    # --- size: the demo's, or the robot's it's made from (its drawing then scaled from that one's)
    o_size = None
    if origin:
        orb, ovar = origin
        if not orb.has("profile"):
            return [f"made_from: {orb.name} has no profile, so its size isn't known"], {}
        o_size = _demo_size(kind, jsonc.load(orb.path("profile")))
        size = o_size if size is None else size
    s = round(1.0 if size is None else size / _demo_size(kind, prof), 9)
    info.update(size_m=o_size if o_size is not None else _demo_size(kind, prof), scale=s)
    if not SCALE[0] <= s <= SCALE[1]:
        bad.append(f"size_m {size} is {s:g} times the demo's {_demo_size(kind, prof):g} m: outside {SCALE[0]} to {SCALE[1]} "
                   "(a slip of the units? it is in metres)")
        return bad, {}

    # --- the drawing
    if answers.get("body") is not None:
        b = copy.deepcopy(answers["body"])
    elif origin:                                                    # the robot's it's made from (Decision 0045)
        ob = body.drawing(orb, ovar)      # its own, else composed from its parent and its add-ons
        if ob is None:
            return [f"made_from: {orb.name} has no body drawing to start from: draw one (\"body\")"], {}
        b = scale_body(ob, round(size / o_size, 9))
    else:
        b = scale_body(body.drawing(drb, built_as), s)   # the variant's drawing: its own, else composed
    b["about"] = (f"The body diagram of {name} (Software/body.py, proposal 0049), "
                  + ("drawn on the Add a robot page" if answers.get("body") is not None
                     else f"made from {orb.name}'s ({ovar}), the robot it's made from by a body change (Decision 0045): "
                          "change its joints here" if origin
                     else f"made from the {kind} demo robot's ({demo_name}), its lengths scaled to this robot's size")
                  + f": {GUESSES}, ranges narrow until its limits are found. Its channels and ports are its wiring.json's.")
    if photo:                                                       # its own photo under the main view
        b.setdefault("views", {}).setdefault("main", {})["photo"] = photo[0]
    for part, ch in (chans or {}).items():
        p = body.parts(b).get(part)
        if p is None:
            bad.append(f"channels: {part!r} isn't a part on the drawing")
        elif p.get("type") == "sensor":
            p["port"] = ch
        elif p.get("type") in body.ON_CHANNEL:
            p["channel"] = ch
        else:
            bad.append(f"channels: {part!r} is {body._a(p.get('type'))}: it has no channel or port")
    if not bad:
        bad += body.problems(b, "the drawing", kind)
    if bad:
        return bad, {}

    # --- the files
    out = {}
    d_summary = answers.get("summary") or f"a {kind}, made from the demo robot"
    line = (controller or {}).get("name") or "unknown yet"
    paths = {"variants": "Variants", "profile": profile_file, "wiring": "wiring.json", "body": "body.json",
             "programs": "Programs"}                                  # Programs/<variant>/ (proposal 0060)
    if "arm_moves" in dpaths:
        paths["arm_moves"] = "moves.json"
    dv = drb.file()
    if origin and mass is None:                                      # the robot's it's made from, scaled
        mass_g = round(orb.file().get("mass_g", 0) * (size / o_size) ** 3, -1)
    else:
        mass_g = mass if mass is not None else round(dv.get("mass_g", 0) * s ** 3, -1)
    mass_g = int(mass_g) if float(mass_g).is_integer() else mass_g
    info["mass_g"] = mass_g
    robot = {"name": name, "kind": kind, "summary": d_summary,
             "about": (f"{name}: a {kind}, made by Software/addrobot.py from the {kind} demo robot ({demo_name}), "
                       f"scaled to its size where given: {GUESSES}."),
             **({"controller": controller} if controller is not None else {}),
             **({"power": power} if power is not None else {}), "paths": paths}
    if origin:
        robot["made_from"] = {"robot": orb.name, "variant": ovar}
        robot["about"] = (f"{name}: a {kind} made from {orb.name}'s {ovar} variant by a body change (Decision 0045): "
                          f"its drawing, add-ons and weight from there, sharing that robot's add-ons and its notes on "
                          f"stages 1 and 2; its profile, moves and model from the {kind} demo robot ({demo_name}) "
                          f"by Software/addrobot.py: {GUESSES}.")
    if "arm" in demo:
        robot["arm"] = copy.deepcopy(demo["arm"])
    # --- its simulation (proposal 0086): a demo humanoid with a block model gives its own the same, made
    # again from the new robot's (scaled) drawing: the block URDF, joint map, mounts and basic moves
    sim = {}
    if kinds.get(kind)["block_sim"] and block_urdf.is_block(drb):
        for k in SIM_PATHS:
            if k in dpaths:
                paths[k] = dpaths[k]
        for k in SIM_SECTIONS:
            if k in demo:
                robot[k] = copy.deepcopy(demo[k])
        nrb = _rb(root, rel, robot)
        sim[paths["urdf"]] = block_urdf.make(nrb, b, total_g=mass_g)
        sim[paths["joint_map"]] = _joint_map_csv(body.joint_map(b))
        mounts = copy.deepcopy(demo.get("mounts_at", {}))      # where its add-ons' weights sit, scaled with the model
        for m in mounts.values():
            if m.get("point"):
                m["point"] = [round(p * s, 6) for p in m["point"]]
        robot["mounts_at"] = mounts
        with open(drb.path("library"), encoding="utf-8") as f:
            step = json.load(f).get("step_mm") or basic_moves.gait(drb)["step_mm"]
        h = basic_moves.Humanoid(nrb, b)
        robot["standard_pose"] = list(h.std)
        library_step = round(step * s * 2) / 2                # its library is made below, once its variants are
    for path, text in sim.items():
        out[f"{rel}/{path}"] = text

    p = scale_profile(prof, s)
    p = {"name": name, "kind": p.get("kind", kind),
         "about": (f"The profile of {name}, made from the {kind} demo robot's ({demo_name}), its sizes times {s:g}: "
                   f"{GUESSES}. Turns and times are the demo's, not scaled."),
         **{k: v for k, v in p.items() if k not in ("name", "kind", "about")}}
    out[f"{rel}/{profile_file}"] = _dump(p)
    out[f"{rel}/body.json"] = body.dumps(b)       # one part to a line, as the Measure dialog rewrites it
    if photo:
        out[f"{rel}/{photo[0]}"] = photo[1]                         # bytes: written as they are
    out[f"{rel}/wiring.json"] = _dump(body.wiring_doc(b, "body.json"))   # made from the drawing (proposal 0105)

    src = dv["variants"][built_as]
    stock = {k: copy.deepcopy(v) for k, v in src.items() if k not in ("notes", "body", "from")}
    stock["notes"] = {k: {f: n[f] for f in NOTE_KEEPS if f in n} for k, n in drb.notes(built_as).items()}
    if origin:                       # the robot it's made from: its add-ons; its stages 1 and 2 carried over (no note here)
        ov = orb.variants()[ovar]
        stock["name"] = "Stock"
        stock["addons"] = copy.deepcopy(ov.get("addons", []))
        stock["notes"] = {k: n for k, n in stock["notes"].items()
                          if not any(st["key"] == k and st["n"] in ("1", "2") for st in robots.stages())}
        stock["about"] = f"{name} as it is: made from {orb.data.get('name', orb.name)}'s {ov.get('name', ovar)} by a body change"
    elif built_as == "stock":
        stock["about"] = f"{name} as it is: nothing added yet"     # the demo's says "the demo robot", wrong for a real one
    else:
        stock["name"] = "Stock"
        stock["about"] = f"{name} as it is: built as {demo_name}'s {src.get('name', built_as)} ({src.get('about', '')})"
    vfile = {"about": (f"{name}: its stock variant only (Decision 0040), built as the {kind} demo robot's "
                       f"{built_as} variant, its notes on the shared stages made from it, every stage not started."),
             "mass_g": mass_g, "main": "stock", "variants": {"stock": stock}}
    head = [f"// {name}'s stock variant, its only one as a new robot starts (Decision 0040), made by Software/addrobot.py",
            f"// from the {kind} demo robot's ({demo_name}). Every stage is not started: its notes keep only how it is done.",
            "// Its id is this folder's name in small letters; what's about all its variants is robot.json's \"variants\"."]
    robot["variants"] = {k: vfile[k] for k in ("about", "mass_g", "main")} | {"order": ["stock"]}
    out[f"{rel}/robot.json"] = _dump(robot)
    out[f"{rel}/Variants/{robots.folder_name('stock')}/{robots.VARIANT_FILE}"] = robots.dumps_variant(stock, head)
    if sim:
        lib = h.library(library_step, nrb.with_file(vfile))   # what each of its variants can do with each move
        sim[paths["library"]] = json.dumps(lib, indent=1) + chr(10)
        out[f"{rel}/{paths['library']}"] = sim[paths["library"]]

    if "arm_moves" in dpaths:
        with open(os.path.join(ddir, dpaths["arm_moves"]), encoding="utf-8") as f:
            out[f"{rel}/moves.json"] = f.read()

    out[f"{rel}/README.md"] = _readme(name, kind, rel, profile_file, line, "arm_moves" in dpaths, demo_name)
    out[f"{rel}/Proposals/README.md"] = _proposals(name, rel)
    out[f"{rel}/Programs/stock/README.md"] = (                      # proposal 0060: its programs, one folder per variant
        f"# {name}'s programs: Stock\n\nWhat you download onto {name} as it is (its stock variant), in its own language,\n"
        "ready to download: none yet. Each variant has a folder like this one in `Programs/` (proposal 0060); what\n"
        "makes the programs (templates, scripts) goes in `Software/`, never here.\n")

    clash = [r for r in out if os.path.exists(os.path.join(root, *r.split("/")))]
    if clash:
        return [f"{r} is already there (nothing is overwritten)" for r in clash], {}
    return [], out


SIM_PATHS = ("urdf", "joint_map", "library", "balance_check", "physics_results")   # a demo humanoid's simulation files
SIM_SECTIONS = ("standard_pose", "servo", "physics", "electrics", "gait", "get_up")                           # and the robot.json sections the physics reads


def _joint_map_csv(rows):
    """joint_map.csv's text, from the drawing's rows (body.joint_map), its columns as the file has them."""
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=["channel", *body.JOINT_MAP_KEYS], lineterminator=chr(10))
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def _readme(name, kind, rel, profile_file, controller, arm, demo_name):
    up = "../../"
    rows = [("robot.json", "The front door: what it is, and where its files are (`\"paths\"`; "
                           f"[`{up}Software/robots.py`]({up}Software/robots.py))", "typed"),
            (profile_file, f"Its profile: size, moves and command letters, for the mapper (`{up}Software/Mapping/rnmap/profile.py`); "
                           "scaled from the demo robot's, guesses", "typed, or saved (✎ Robot)"),
            ("wiring.json", "Which channel and AD port each part is on, for the probe: the drawing's", "made from its drawing by Software/body.py --wiring (✎ Robot and the probe save into the drawing)"),
            ("body.json", f"Its body diagram (`{up}Software/body.py`, proposal 0049): each part, what it hangs from, how it turns "
                          "and how far; narrow ranges, every value a guess", "typed (later saved: the Add a robot page)"),
            ("Variants/Stock/variant.json", "Its variants, a folder each (stock only to start, Decision 0040; proposal 0115), and their notes on the shared stages; "
                                            "what's about all of them is robot.json's `\"variants\"`", "typed, or saved (✎ Robot, Stages)")]
    if arm:
        rows.append(("moves.json", "Its basic moves, as the demo arm's", "typed"))
    table = "\n".join(f"| [`{f}`]({f}) | {job} | {who} |" for f, job, who in rows)
    return (f"# {name}\n\n"
            f"A {kind}, made by [`Software/addrobot.py`]({up}Software/addrobot.py) from the {kind} demo robot "
            f"([`{up}{demo_name}/`]({up}{demo_name}/README.md)), proposal "
            f"[0049]({up}Development/Proposals/0049-a-new-robot-drawn-from-its-kind.md). Its numbers are the demo robot's, "
            "scaled to its size: guesses until the stages measure them.\n\n"
            f"Controller: {controller}.\n\n"
            "| File | Its job | Written by |\n|---|---|---|\n" + table + "\n"
            "| [`Proposals/`](Proposals/README.md) | Its own planned work | typed |\n\n"
            "Status: every stage not started (the project page lists them); nothing here is robot-tested.\n")


def _proposals(name, rel):
    return (f"# {name}'s proposals\n\n"
            f"The planned work for {name}: tasks on it and changes to its own files\n"
            f"(`{rel}/`). **The order of this list is the order they're done in:** this page is\n"
            "the robot's part of what's next, as [`NEXT-STEPS.md`](../../../NEXT-STEPS.md) is the shared\n"
            "software's. Work on the shared engines or the Control Room is a proposal in\n"
            "[`Development/Proposals/`](../../../Development/Proposals/README.md), which also has the rules (how\n"
            "a proposal goes, the template, and the numbers, which every proposals folder shares).\n\n"
            f"**Changing what's next for {name}:** write or edit the proposal, then put its row here where\n"
            "it belongs.\n\n"
            "## Next\n\n"
            "| # | Proposal | Where | Status |\n|---|---|---|---|\n")


# ---------------------------------------------------------------- the two entry points
def plan(answers, root=ROOT):
    """What creating would do, nothing written (the Add a robot page's check, serve.py POST /api/addrobot):
    {"problems": [...], "folder": "Kind/Name" (or "" when the answers don't give one yet), "files":
    [paths relative to root, in writing order], "size_m" (the size it starts from), "scale", "mass_g"
    (each once the answers get that far)}."""
    info = {}
    bad, files = _plan(answers, root, info)
    folder = ""
    if isinstance(answers, dict) and isinstance(answers.get("name"), str) and answers["name"].strip():
        kind = answers.get("kind")
        if kind is None and answers.get("made_from"):
            o, _ = _origin(answers["made_from"], root)
            kind = o[0].data.get("kind") if o else None
        if kind in FOLDERS:
            folder = f"{FOLDERS[kind]}/{answers.get('folder') or default_folder(answers['name'].strip())}"
    return {"problems": bad, "folder": folder, "files": list(files), **info}


def answers_problems(answers, root=ROOT):
    """What's wrong with the answers, and with writing them into root ([] if nothing): before anything is written."""
    return _plan(answers, root)[0]


def create(answers, root=ROOT):
    """Write the new robot's folder (see the top of this file) and return the files written (absolute
    paths). Refused (ValueError naming every problem) before anything is written."""
    bad, files = _plan(answers, root)
    if bad:
        raise ValueError("; ".join(bad))
    written = []
    for rel, text in files.items():
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if isinstance(text, bytes):                                 # a photo
            with open(path, "xb") as f:
                f.write(text)
        else:
            with open(path, "x", encoding="utf-8", newline="\n") as f:
                f.write(text)
        written.append(path)
    os.makedirs(os.path.join(root, "Software", "Mapping", "robots"), exist_ok=True)
    written.append(profiles.write_index(root))
    if os.path.realpath(root) == os.path.realpath(ROOT):
        written.append(_robot_table())
    return written


def _robot_table():
    """README.md's robot table, again (Development/make_robot_table.py): the repository's own only."""
    sys.path.insert(0, os.path.join(ROOT, "Development"))
    import make_robot_table
    with open(make_robot_table.README, encoding="utf-8") as f:
        text = f.read()
    with open(make_robot_table.README, "w", encoding="utf-8", newline="\n") as f:
        f.write(make_robot_table.updated(text))
    return make_robot_table.README


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    answers, i = {}, 0
    flags = {"--kind": ("kind", str), "--name": ("name", str), "--size": ("size_m", float), "--mass": ("mass_g", float)}
    while i < len(argv):
        a = argv[i]
        if a in flags and i + 1 < len(argv):
            key, conv = flags[a]
            try:
                answers[key] = conv(argv[i + 1])
            except ValueError:
                print(f"{a} should be a {'number' if conv is float else 'text'}, not {argv[i + 1]!r}")
                return 2
            i += 2
        elif not a.startswith("--") and not answers.get("_file"):
            with open(a, encoding="utf-8") as f:
                answers.update(jsonc.loads(f.read()))
            answers["_file"] = a
            i += 1
        else:
            print(__doc__)
            return 2
    answers.pop("_file", None)
    bad = answers_problems(answers)
    if bad:
        print("Nothing written:")
        for b in bad:
            print("  " + b)
        return 1
    for path in create(answers):
        print("wrote", os.path.relpath(path, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
