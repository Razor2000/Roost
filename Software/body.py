"""A robot's body, drawn: its body.json (proposal 0049, Decision 0039).

The body diagram is the one place a robot's body is described: each part on a drawing of the
robot (its kind's outline, as the probe draws it, or a photo of the robot), with what it is,
what it hangs from, how it turns and how far. The wiring, the joint map, the URDF and ROS's
frames are made from it, so they can't disagree. A robot names its drawing in robot.json's
"paths": "body"; each demo robot ("example": true) has one, the template a new robot of its kind
starts from (proposal 0002's script, the Add a robot page).

    import body, robots
    rb = robots.robot("Humanoid/Example-Humanoid")
    b = body.load(rb)                   # its body.json, or None if it has none
    body.wiring(b)                      # {"servos": {name: channel}, "sensors": {name: port}}
    body.children(b)["torso"]           # the parts hanging from one part, in drawing order
    body.problems(b, rb.name, rb.data.get("kind"))   # what's wrong with it ([] if nothing)

body.json (saved by the Control Room later, so no // comments: its "about" says what it is):

    {"about": "...",
     "views": {"main": {"outline": "humanoid", "from": "front"},    # the kind's outline (outlines.js),
               "second": {"photo": "side.jpg", "from": "side"}},     # or a photo (relative to its folder)
     "parts": {
       "torso":     {"type": "body", "at": {"main": [200, 120]}},
       "left knee": {"type": "servo", "channel": 2, "parent": "left hip pitch",
                     "axis": "pitch", "range_deg": [-45, 45], "length_mm": 70,
                     "model": "HSR-8498HB", "at": {"main": [235, 292]}},
       "chest sensor": {"type": "sensor", "port": 3, "parent": "torso", "points": "forward",
                        "at": {"main": [200, 150]}}}}

At the top, beside "parts", the whole robot's weight as this variant is, if it has been weighed or
the maker gives it: "mass_g", with "measured" or "documented" {"mass_g": where it came from} (the
Measure dialog writes them, proposal 0059). The URDF's masses are scaled to it when it's made again
(Software/Simulation/urdf/generate_urdf.py --total-mass).

Also at the top (proposal 0061), each with its "measured" or "documented" entry saying where it
came from:

    size_mm     [height, width, depth] of the whole robot, three numbers above 0 (mm)
    power       {"hold_a", "max_a", "max_step", "volts_at_max"}: the draw at hold and the most it
                drew in the power ramp, the step it was at (a whole number, 1 or more) and the
                voltage then; numbers above 0. An optional "steps" list holds the ramp's readings.
    measured    {"channels": "probe, 2026-11-27"}: the sign-off. Every joint and sensor answered
                (the probe), or was ticked on film (the show-me probe, naming the film). A string
                with a date (YYYY-MM-DD). Only under "measured".

The views: "main", the outline's own (a humanoid from the front, an arm from the side, a car,
quadcopter or hexapod from above), then "second" and "third" for its other sides, so every joint is seen
turning in one of them: each kind's drawing has a view from the side and one from above (a humanoid's:
front, side, above; an arm's: side, above; the others': above, side; outlines.js has "<kind>-side" and
"<kind>-above" for them). Each says where it's seen "from" (front, side,
above) and is the kind's "outline" or a "photo" of the robot.

Each part:

    type        body (the frame: the one part with no parent, the tree's root), servo, stepper,
                motor (a DC motor on an ESC), wheel, sensor, controller, battery, other
    channel     a servo's, stepper's or motor's channel on the controller; null: not known yet
                (the probe finds it). Never on any other type.
    port        a sensor's AD port; null: not known yet. Never on any other type.
    parent      the part it hangs from (every part but the body)
    axis        how it moves: pitch, roll or yaw (a joint, servo or stepper), grips (a gripper's
                claw), drives (a motor or a wheel: turns round and round). Needed on servos,
                steppers, motors and wheels; on nothing else. A joint's may start with "-" ("-pitch"):
                it turns the other way about that axis (the right-hand rule in the robot's frame,
                x to its right, y forward, z up: pitch about x, roll and grips about y, yaw about z), as a
                model or a joint map has it; without one it's + (proposal 0049, 2026-11-29). axis_of().
                On a drawing seen from above (a hexapod's level legs), pitch lifts the part: about the
                level axis across its own direction, + lifting its far end (the maintainer, 2026-11-29).
    range_deg   [min, max], degrees either side of the joint's zero (min <= 0 <= max), + the way
                the drawing's arrow points. Needed on every servo and stepper. A guess until the
                robot's limits are found (Finds its limits), so it starts NARROW: half the
                servo's travel (a 180 degree servo: [-45, 45]). The probe jogs only inside it.
    centre      the controller's value for the joint's zero (optional: the servo model's centre)
    zero        the servo value that puts the joint at its zero, found at the Zero stage (optional;
                inside the servo model's values, robot.json's servo.values, when problems() is
                given them)
    length_mm   how far it is from its parent's joint (optional: scaled from the demo robot)
    offset_mm   [x, y, z]: exactly where a part on the body (its parent the root) is from the
                body's point, in the robot's frame (x to its right, y forward, z up), mm (optional;
                proposal 0049, 2026-11-29). Without it the direction is the drawing's, from where
                the part is drawn; with it, the drawing is only a picture. Its length_mm, if given,
                must agree with it to 1 mm.
    mass_g      its mass (optional)
    model       its part model: a servo, motor or sensor by name (optional)
    points      a sensor's direction: forward, back, left, right, up, down (needed on sensors:
                its frame for ROS, proposal 0050)
    at          where it's drawn, in each view: {"main": [x, y]} on the 400 x 420 drawing;
                every part is on the main view, and on the second if there is one
    joint_map   {joint, model_deg_at_100, direction, confidence, source}: the part's row of the
                robot's joint_map.csv, its columns as that file has them (optional; body.joint_map)
    addon       the add-on it comes with (its id): a grip, a sensor, a head (Decision 0045). Every
                part a variant's drawing adds to the robot's must have one (variant_problems); in
                the robot's own drawing (stock's), only a part of an add-on stock has (the example
                arm's gripper). A body channel is one the robot's own drawing gives a part without one.
    mount       the place on the body the part fills (optional): one of its kind's list in
                Addons/mounts.json, or a place the robot's own robot.json "mounts" adds (proposal 0087)
    measured    {field: where it came from} for each value measured on the robot (arriving through
                the Accept step, proposal 0042)
    documented  {field: where it came from} for each value taken from a document: the maker's
                manual or drawing, a datasheet (the RoboNova's lengths: manual p.10). Measuring it
                on the robot still checks it. A value in neither is a guess.

Standard library only.
"""

import json
import os
import re

TYPES = ("body", "servo", "stepper", "motor", "wheel", "sensor", "controller", "battery", "other")
JOINTS = ("servo", "stepper")              # turn to an angle: need an axis and a range
SPINNERS = ("motor", "wheel")              # turn round and round: axis "drives"
ON_CHANNEL = ("servo", "stepper", "motor")
AXES = ("pitch", "roll", "yaw", "grips", "drives")
POINTS = ("forward", "back", "left", "right", "up", "down")
VIEWS = ("main", "second", "third")
FROM = ("front", "side", "above")
PART_KEYS = ("type", "channel", "port", "parent", "axis", "range_deg", "centre", "length_mm", "offset_mm",
             "mass_g", "model", "points", "at", "measured", "documented", "joint_map", "zero", "addon", "mount",
             *("radius_mm", "width_mm", "top_speed_m_s", "torque_nm", "speed_deg_s", "steer_kp", "spin", "motor_type"),
             "limit_deg",   # a joint's limits (Decision 0057): the most it can turn, its range_deg within them
             "sole_long", "sole_wide", "tip_mm")   # a foot's sole, a gripper's tip (proposal 0119 part E)
# A part's own numbers for the physics (proposal 0119 part G, Decision 0057): which part types may carry each, and
# what it is. A motor's thrust is its type's (the file's "motor_types"), said once and named by each motor.
PART_NUMBERS = {"radius_mm": (("wheel",), "a wheel's radius"), "width_mm": (("wheel",), "a wheel's width"),
                "top_speed_m_s": (("motor",), "the speed it drives its wheels to, flat out (m/s)"),
                "torque_nm": (("motor",), "the torque it drives its wheels with (N m)"),
                "speed_deg_s": (("servo", "stepper"), "how fast it turns (degrees a second)"),
                "steer_kp": (("servo",), "a steering servo's gain in the physics (how hard it chases its angle)"),
                "sole_long": (("servo",), "a foot's sole length, as a share of its leg's length (on the leg's lowest joint)"),
                "sole_wide": (("servo",), "a foot's sole width, as a share of its leg's length (on the leg's lowest joint)"),
                "tip_mm": (("servo",), "how far up a gripper from its joint a payload sits (between the jaws)")}
SPINS = ("cw", "ccw")                      # a propeller's turn, seen from above
MOTOR_TYPE_KEYS = ("about", "curve", "yaw_mm", "lag_s")   # a motor type's: its curve [[throttle 0-1, grams, amps], ...]
MOUNTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Addons", "mounts.json")   # the kinds' mount lists (proposal 0087)
JOINT_MAP_KEYS = ("joint", "model_deg_at_100", "direction", "confidence", "source")   # joint_map.csv's columns after the channel
FILE_KEYS = ("about", "views", "mass_g", "size_mm", "power", "measured", "documented", "motor_types", "parts")
POWER_KEYS = ("hold_a", "max_a", "max_step", "volts_at_max")   # power's numbers (proposal 0061)
WHOLE = ("mass_g", "size_mm", "power")     # the whole-robot values a top-level "measured"/"documented" can name
DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")   # the sign-off names a date
SOURCED = ("measured", "documented")       # {field: where it came from}, on a part or (for "mass_g") the whole drawing
SIZE = (400, 420)                          # the drawing (Software/Control-Room/Robot-Probe/outlines.js)


def axis_of(p):
    """A part's axis and its sign: "-pitch" -> ("pitch", -1), "roll" -> ("roll", 1), none -> (None, 1)."""
    a = p.get("axis") if isinstance(p, dict) else None
    if isinstance(a, str) and a.startswith("-"):
        return a[1:], -1
    return a, 1


def _a(t):
    """A part type with its article: "a servo", "an other"."""
    return ("an " if str(t)[:1] in "aeiou" else "a ") + str(t)


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _pos(x):
    return _num(x) and x > 0


def own_file(rb, variant=None):
    """Where a variant's own drawing is, or None (rb.variant_file("body", ...), proposal 0115): another variant's is
    the body.json in its folder (Variants/Current/body.json), a full copy, and None if it has none (not drawn yet);
    stock's (no variant named) is its folder's if it has one, else the robot's own (robot.json "paths": "body")."""
    v = variant or "stock"
    f = rb.variant_file("body", v)
    if not f or (v != "stock" and f["from"] != v) or (v == "stock" and f["from"] not in (None, "stock")):
        return None
    return f["path"]


def file_name(rb, variant=None):
    """A variant's own drawing's file, relative to the robot's folder with forward slashes ("body.json",
    "Variants/Current/body.json"), or None: what wiring.json says it's made from."""
    path = own_file(rb, variant)
    return os.path.relpath(path, rb.dir).replace(os.sep, "/") if path else None


def load(rb, variant=None):
    """A robot's body.json (rb: a robots.Robot), or None if it has none: a variant's own drawing (own_file:
    stock's without a variant), never one up its "from" line (drawing() composes that)."""
    path = own_file(rb, variant)
    if not path:
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def parts(b):
    """Its parts, {name: part}, in drawing order."""
    return b.get("parts", {})


def root(b):
    """The body: the one part with no parent (None if there isn't exactly one)."""
    r = [n for n, p in parts(b).items() if not p.get("parent")]
    return r[0] if len(r) == 1 else None


def children(b):
    """{part: [the parts hanging from it, in drawing order]}, every part listed."""
    out = {n: [] for n in parts(b)}
    for n, p in parts(b).items():
        if p.get("parent") in out:
            out[p["parent"]].append(n)
    return out


def wiring(b):
    """The wiring the drawing gives, as the probe's wiring.json has it: every part with a known
    channel under "servos" (servos, steppers and motors), every part with a known port under
    "sensors"."""
    ps = parts(b)
    return {"servos": {n: p["channel"] for n, p in ps.items() if p.get("channel") is not None},
            "sensors": {n: p["port"] for n, p in ps.items() if p.get("port") is not None}}


def body_channels(b):
    """The body's channels (Decision 0045): every channel the drawing gives a part that doesn't come
    with an add-on, sorted. On a robot's own drawing, the joints its moves drive."""
    return sorted({p["channel"] for p in parts(b).values() if p.get("channel") is not None and not p.get("addon")})


def addon_channels(b):
    """{add-on id: [its parts' channels, sorted]} for the parts a drawing marks as an add-on's."""
    out = {}
    for p in parts(b).values():
        if p.get("addon") and p.get("channel") is not None:
            out.setdefault(p["addon"], set()).add(p["channel"])
    return {a: sorted(c) for a, c in out.items()}


def variant_problems(base, drawing, addon_ids, name="the variant's drawing"):
    """What's wrong with a variant's drawing against the robot's own (Decision 0045: a variant only
    adds parts): every part it adds names one of the variant's add-ons ("addon"), and none takes a
    body channel. The robot's own drawing is stock's, checked with base=None and stock's add-ons: a
    part of it may name only an add-on stock has (the example arm's gripper)."""
    if base is None:
        return [f"{name}: {n} comes with {p['addon']}, which stock hasn't got (the robot's own drawing is its body "
                "and stock's add-ons)" for n, p in parts(drawing).items() if p.get("addon") and p["addon"] not in addon_ids]
    bad, mine, body = [], parts(base), set(body_channels(base))
    for n, p in parts(drawing).items():
        if n in mine:
            continue
        if not p.get("addon"):
            bad.append(f"{name}: {n} isn't in the robot's own drawing, so it comes with an add-on: say which (\"addon\")")
        elif p["addon"] not in addon_ids:
            bad.append(f"{name}: {n} comes with {p['addon']}, which this variant hasn't got")
        if p.get("channel") in body:
            bad.append(f"{name}: {n} takes channel {p['channel']}, one of the body's (a new joint makes a new robot, Decision 0045)")
    return bad


def joint_map(b):
    """The joint map the drawing gives: a row for each part with a "joint_map", in channel order, as
    joint_map.csv has its rows: {"channel", "joint", "model_deg_at_100", "direction", "confidence",
    "source"}, every value as text."""
    rows = [{"channel": str(p["channel"]), **{k: str(p["joint_map"].get(k, "")) for k in JOINT_MAP_KEYS}}
            for p in parts(b).values() if isinstance(p.get("joint_map"), dict) and p.get("channel") is not None]
    return sorted(rows, key=lambda r: int(r["channel"]))


def mounts(kind, own=None):
    """The mounts a robot of this kind has, {mount: count}: the kind's list in Addons/mounts.json
    ({} if it has none), with own (robot.json's "mounts": {mount: count}) laid over it, replacing a
    count or adding a place."""
    with open(MOUNTS, encoding="utf-8") as f:
        out = dict(json.load(f).get("kinds", {}).get(kind, {}))
    out.update(own or {})
    return out


_kind_mounts = mounts     # problems() has a parameter of the same name


def problems(b, name="body.json", kind=None, servo_values=None, mounts=None):
    """What's wrong with a drawing (check_all.py; [] if nothing): known keys and types; one body,
    every other part hanging from one that's there, no loops; channels and ports only where they
    belong, none used twice; an axis on everything that moves, a range on every joint, holding its
    zero; a direction on every sensor; every part drawn on each view, inside the drawing. The whole robot's size_mm and power, the sign-off and each joint's zero are
    checked too (proposal 0061); servo_values, the servo model's [min, max] (robot.json's
    servo.values), bounds each zero. A part's mount, if given, is text naming one of its kind's mounts
    (Addons/mounts.json) with the robot's own (mounts: robot.json's "mounts") laid over them; any
    text if the kind has no list (proposal 0087)."""
    if not isinstance(b, dict) or not isinstance(b.get("parts"), dict):
        return [f'{name}: should be {{"about", "views", "parts": {{name: part}}}}']
    bad = [f"{name}: {k!r} isn't one of {', '.join(FILE_KEYS)}" for k in b if k not in FILE_KEYS]
    if "mass_g" in b and (not isinstance(b["mass_g"], (int, float)) or isinstance(b["mass_g"], bool) or b["mass_g"] <= 0):
        bad.append(f"{name}: its mass_g (the whole robot) should be a number above 0")
    if "size_mm" in b:
        sz = b["size_mm"]
        if not (isinstance(sz, list) and len(sz) == 3 and all(_pos(x) for x in sz)):
            bad.append(f"{name}: its size_mm should be [height, width, depth], three numbers above 0 (mm)")
    if "power" in b:
        pw = b["power"]
        if not isinstance(pw, dict) or not set(POWER_KEYS) <= set(pw) <= set(POWER_KEYS) | {"steps"}:
            bad.append(f"{name}: its power should be {{{', '.join(POWER_KEYS)}}} (and optionally steps)")
        else:
            bad += [f"{name}: its power's {k} should be a number above 0" for k in POWER_KEYS if k != "max_step" and not _pos(pw[k])]
            if not (isinstance(pw["max_step"], int) and not isinstance(pw["max_step"], bool) and pw["max_step"] >= 1):
                bad.append(f"{name}: its power's max_step should be a whole number, 1 or more")
            if "steps" in pw and not isinstance(pw["steps"], list):
                bad.append(f"{name}: its power's steps should be a list")
    if "motor_types" in b and not isinstance(b["motor_types"], dict):
        bad.append(f"{name}: its motor_types should be {{name: {{{', '.join(MOTOR_TYPE_KEYS)}}}}}")
    for tn, mt in (b.get("motor_types") if isinstance(b.get("motor_types"), dict) else {}).items():
        at = f"{name}: motor type {tn!r}"
        c = mt.get("curve") if isinstance(mt, dict) else None
        if not isinstance(mt, dict) or not set(mt) <= set(MOTOR_TYPE_KEYS):
            bad.append(f"{at} should be {{{', '.join(MOTOR_TYPE_KEYS)}}}")
        elif not (isinstance(c, list) and len(c) >= 2 and all(isinstance(r, list) and len(r) == 3 and all(_num(x) for x in r) for r in c)
                  and c[0][0] == 0 and c[-1][0] == 1 and all(c[i][0] < c[i + 1][0] for i in range(len(c) - 1))):
            bad.append(f"{at}: its curve should be [[throttle, grams, amps], ...], throttle 0 to 1 in order")
        else:
            bad += [f"{at}: its {k} should be a number above 0" for k in ("yaw_mm", "lag_s") if k in mt and not _pos(mt[k])]
    for k in SOURCED:
        if k not in b:
            continue
        if not isinstance(b[k], dict):
            bad.append(f"{name}: its {k} should be {{field: where it came from}}")
            continue
        for f, s in b[k].items():
            if f == "channels" and k == "measured":
                if not (isinstance(s, str) and DATE.search(s)):
                    bad.append(f"{name}: its measured channels (the sign-off) should be a string with a date, like \"probe, 2026-11-27\"")
            elif f not in WHOLE or f not in b or not (isinstance(s, str) and s):
                bad.append(f"{name}: its {k} {f!r} should be one of {', '.join(WHOLE)} (the drawing has it), with where it came from"
                           + (", or channels (the sign-off)" if k == "measured" else ""))
    views = b.get("views") or {}
    if "main" not in views:
        bad.append(f"{name}: needs a main view (views.main: an outline or a photo)")
    for v, how in views.items():
        if v not in VIEWS:
            bad.append(f"{name}: view {v!r} isn't one of {', '.join(VIEWS)}")
        elif not isinstance(how, dict) or not (how.get("outline") or how.get("photo")):
            bad.append(f"{name}: view {v} needs an outline or a photo")
        elif how.get("from") not in FROM:
            bad.append(f"{name}: view {v} needs where it's seen from: {', '.join(FROM)}")
        elif kind and how.get("outline") not in (None, kind, f"{kind}-side", f"{kind}-above", "free"):
            bad.append(f"{name}: view {v}'s outline is {how['outline']!r}, not a {kind}'s")
    ps = parts(b)
    bad += updown_problems(b, name) if all(isinstance(p, dict) for p in ps.values()) else []
    roots = [n for n, p in ps.items() if isinstance(p, dict) and not p.get("parent")]
    if len(roots) != 1:
        bad.append(f"{name}: needs exactly one part with no parent (the body), not {len(roots)}: {', '.join(roots) or 'none'}")
    used = {"channel": {}, "port": {}}
    for n, p in ps.items():
        where = f"{name} {n!r}"
        if not isinstance(p, dict):
            bad.append(f"{where}: should be {{type, parent, ...}}")
            continue
        bad += [f"{where}: {k!r} isn't one of {', '.join(PART_KEYS)}" for k in p if k not in PART_KEYS]
        t = p.get("type")
        if t not in TYPES:
            bad.append(f"{where}: type {t!r} isn't one of {', '.join(TYPES)}")
        if t == "body" and p.get("parent"):
            bad.append(f"{where}: the body hangs from nothing")
        if "addon" in p and (not isinstance(p["addon"], str) or not p["addon"] or t == "body"):
            bad.append(f"{where}: its addon should be an add-on's id (and the body itself comes with none)")
        if "mount" in p:
            places = _kind_mounts(kind, mounts) if kind else {}
            if not isinstance(p["mount"], str) or not p["mount"]:
                bad.append(f"{where}: its mount should be text, the place on the body it fills")
            elif places and p["mount"] not in places:
                bad.append(f"{where}: its mount {p['mount']!r} isn't one of the {kind}'s: {', '.join(places)}")
        if p.get("parent") and p["parent"] not in ps:
            bad.append(f"{where}: hangs from {p['parent']!r}, which isn't on the drawing")
        seen, at = {n}, p
        while isinstance(at, dict) and at.get("parent") in ps:   # no loops
            if at["parent"] in seen:
                bad.append(f"{where}: its parents go round in a loop")
                break
            seen.add(at["parent"])
            at = ps[at["parent"]]
        for key, types in (("channel", ON_CHANNEL), ("port", ("sensor",))):
            if key not in p:
                if t in types:
                    bad.append(f"{where}: {_a(t)} needs a {key} (null if not known yet: the probe finds it)")
                continue
            if t not in types:
                bad.append(f"{where}: {_a(t)} has no {key} (only a {' or '.join(types)})")
            elif p[key] is not None:
                if not isinstance(p[key], int) or isinstance(p[key], bool) or p[key] < 0:
                    bad.append(f"{where}: its {key} should be a whole number, 0 or more (or null)")
                elif p[key] in used[key]:
                    bad.append(f"{where}: {key} {p[key]} is used twice (by {used[key][p[key]]!r} too)")
                else:
                    used[key][p[key]] = n
        axis = axis_of(p)[0]
        if t in JOINTS and axis not in ("pitch", "roll", "yaw", "grips"):
            bad.append(f"{where}: {_a(t)} needs an axis: pitch, roll, yaw or grips (each may start with -: the other way)")
        elif t in SPINNERS and p.get("axis") != "drives":
            bad.append(f"{where}: {_a(t)} turns round and round: its axis is drives")
        elif t not in JOINTS + SPINNERS and p.get("axis") is not None:
            bad.append(f"{where}: {_a(t)} doesn't move, so has no axis")
        if "offset_mm" in p:
            o = p["offset_mm"]
            if not (isinstance(o, list) and len(o) == 3 and all(_num(x) for x in o)):
                bad.append(f"{where}: its offset_mm should be [x, y, z] in mm (x to the robot's right, y forward, z up)")
            elif not p.get("parent") or (ps.get(p["parent"]) or {}).get("parent"):
                bad.append(f"{where}: only a part on the body (its parent the root) has an offset_mm")
            elif _num(p.get("length_mm")) and abs(sum(x * x for x in o) ** 0.5 - p["length_mm"]) > 1:
                bad.append(f"{where}: its length_mm {p['length_mm']} doesn't agree with its offset_mm "
                           f"({sum(x * x for x in o) ** 0.5:.1f} mm away)")
        r = p.get("range_deg")
        if t in JOINTS or r is not None:
            if t not in JOINTS:
                bad.append(f"{where}: only a servo or a stepper has a range")
            elif (not isinstance(r, list) or len(r) != 2 or not all(isinstance(x, (int, float)) for x in r)
                  or not r[0] <= 0 <= r[1] or r[0] == r[1]):
                bad.append(f"{where}: range_deg should be [min, max] holding its zero (min <= 0 <= max), "
                           "narrow until its limits are found")
        lim = p.get("limit_deg")
        if lim is not None:
            if t not in JOINTS:
                bad.append(f"{where}: only a servo or a stepper has limits")
            elif (not isinstance(lim, list) or len(lim) != 2 or not all(_num(x) for x in lim) or not lim[0] <= 0 <= lim[1]
                  or lim[0] == lim[1]):
                bad.append(f"{where}: limit_deg should be [min, max] holding its zero: the most the joint can turn")
            elif isinstance(r, list) and len(r) == 2 and all(_num(x) for x in r) and not lim[0] <= r[0] <= r[1] <= lim[1]:
                bad.append(f"{where}: its range_deg {r} should be within its limit_deg {lim}")
        if t == "sensor" and p.get("points") not in POINTS:
            bad.append(f"{where}: a sensor needs the way it points: {', '.join(POINTS)}")
        elif t != "sensor" and "points" in p:
            bad.append(f"{where}: only a sensor points")
        if "zero" in p:
            z = p["zero"]
            if t not in JOINTS:
                bad.append(f"{where}: only a servo or a stepper has a zero")
            elif not _num(z):
                bad.append(f"{where}: its zero should be a number (the servo value at the joint's zero)")
            elif servo_values and not servo_values[0] <= z <= servo_values[1]:
                bad.append(f"{where}: its zero {z} is outside the servo's values ({servo_values[0]} to {servo_values[1]})")
        for k in ("length_mm", "mass_g", "centre"):
            if k in p and (not isinstance(p[k], (int, float)) or isinstance(p[k], bool) or p[k] < 0):
                bad.append(f"{where}: its {k} should be a number, 0 or more")
        for k, (types, what) in PART_NUMBERS.items():
            if k in p and t not in types:
                bad.append(f"{where}: only {' or '.join(_a(x) for x in types)} has a {k} ({what})")
            elif k in p and not _pos(p[k]):
                bad.append(f"{where}: its {k} ({what}) should be a number above 0")
        for k in ("spin", "motor_type"):
            if k in p and t != "motor":
                bad.append(f"{where}: only a motor has a {k}")
        if t == "motor" and "spin" in p and p["spin"] not in SPINS:
            bad.append(f"{where}: its spin should be cw or ccw (its propeller's turn, seen from above)")
        if t == "motor" and "motor_type" in p and p["motor_type"] not in (b.get("motor_types") or {}):
            bad.append(f"{where}: its motor_type {p['motor_type']!r} isn't one of the drawing's motor_types")
        for k in SOURCED:
            if k in p and not (isinstance(p[k], dict) and all(f in PART_KEYS and f in p and isinstance(s, str) and s
                                                               for f, s in p[k].items())):
                bad.append(f"{where}: {k} should be {{field: where it came from}}, each a field the part has")
        if "joint_map" in p:
            jm = p["joint_map"]
            if p.get("channel") is None:
                bad.append(f"{where}: a joint_map needs a channel")
            if not (isinstance(jm, dict) and set(jm) == set(JOINT_MAP_KEYS)):
                bad.append(f"{where}: joint_map should be {{{', '.join(JOINT_MAP_KEYS)}}}")
        spots = p.get("at") or {}
        for v in views:
            xy = spots.get(v)
            if not (isinstance(xy, list) and len(xy) == 2 and all(isinstance(c, (int, float)) for c in xy)):
                bad.append(f"{where}: needs a spot on the {v} view (at.{v}: [x, y])")
            elif not (0 <= xy[0] <= SIZE[0] and 0 <= xy[1] <= SIZE[1]):
                bad.append(f"{where}: its spot on the {v} view is off the {SIZE[0]} x {SIZE[1]} drawing")
        bad += [f"{where}: drawn on a {v} view the drawing hasn't got" for v in spots if v not in views]
    return bad


UPRIGHT = ("front", "side")                # views that show up and down


def updown_problems(b, name="body.json"):
    """Two views that both show up and down (a front and a side) agree on it, loosely (proposal 0049): a part
    is above, below or level with its parent the same way in both (within LEVEL drawing units), so a marker
    dragged wrong on one view shows. Exact heights aren't compared: two drawings' scales needn't agree."""
    views = [v for v, how in (b.get("views") or {}).items() if isinstance(how, dict) and how.get("from") in UPRIGHT]
    if len(views) < 2:
        return []
    ps, bad = parts(b), []

    def way(n, q, v):
        a, c = (ps[n].get("at") or {}).get(v), (ps[q].get("at") or {}).get(v)
        if not a or not c:
            return None
        d = a[1] - c[1]
        return "level with" if abs(d) <= LEVEL else "below" if d > 0 else "above"
    for n, p in ps.items():
        q = p.get("parent")
        if q not in ps:
            continue
        ways = {v: way(n, q, v) for v in views}
        if None not in ways.values() and len(set(ways.values())) > 1:
            bad.append(f"{name} {n!r}: " + ", ".join(f"{w} {q} on the {(b['views'][v] or {}).get('from')} view" for v, w in ways.items()))
    return bad


LEVEL = 6                                  # drawing units: closer than this is level


def drawn_places(kind):
    """Where an add-on's part goes on a composed drawing, by mount: {mount: {"parent", "at", "side"?, "above"?}}
    (Addons/mounts.json "drawn"): "at" on the kind's main view, "side" and "above" on a view from there."""
    import jsonc
    return (jsonc.load(MOUNTS).get("drawn") or {}).get(kind, {})


def own_drawing(rb, variant):
    """Does the variant have a drawing file of its own (stock: the robot's; another: its folder's body.json)?"""
    return own_file(rb, variant) is not None


def drawing(rb, variant=None):
    """A variant's drawing (proposal 0049, the maintainer 2026-11-29): its own file if it has one (load()),
    else **composed**: the drawing of the variant it was made from (its own, else composed the same way,
    up to stock's, the robot's), less the parts of add-ons it hasn't got (and what hangs from them), and
    with the parts of each add-on it has that the drawing hasn't drawn (addons.parts: its "parts", each at
    its mount's place, Addons/mounts.json "drawn"). A composed part names its add-on but not its mount (the
    add-on already fills it). None for a robot with no drawing at all. Composed drawings are never files:
    they follow their parent when it's measured or changed."""
    v = variant or "stock"
    if own_drawing(rb, v):
        return load(rb, v)
    if not rb.has("body"):
        return None
    vs = rb.variants()
    base = drawing(rb, vs[v]["from"]) if v != "stock" and vs.get(v, {}).get("from") else load(rb)
    if base is None:
        return None
    import addons
    b = json.loads(json.dumps(base))
    fitted = rb.fitted(v) if v in vs else []
    have = {a["id"] for a, _ in fitted}
    ps = b["parts"]
    gone = [n for n, p in ps.items() if p.get("addon") and p["addon"] not in have]
    for n in list(gone):
        gone += _below(ps, n)
    for n in set(gone):
        ps.pop(n, None)
    drawn = {p["addon"] for p in ps.values() if p.get("addon")}
    kind, rootn = rb.data.get("kind"), root(b)
    places, views = drawn_places(kind), list((b.get("views") or {"main": {}}).keys())
    used = {}
    for a, st in fitted:
        if a["id"] in drawn:
            continue
        for name, mount, p in addons.parts(a, st, kind):
            if name in ps:
                continue
            place = places.get(mount) or {}
            on = p.pop("_on", None)
            parent = on if on in ps else place.get("parent") if place.get("parent") in ps else rootn
            at = {}
            for view in views:
                seen = (b["views"][view] or {}).get("from")
                spot = place.get(seen) if seen in place else place.get("at") if view == "main" or seen == (b["views"].get("main") or {}).get("from") else None
                if not spot:
                    spot = (ps[parent].get("at") or {}).get(view, [200, 200])
                k = (view, tuple(spot))
                nth = used.get(k, 0)
                used[k] = nth + 1
                at[view] = [min(400, spot[0] + 10 * nth), min(420, spot[1] + 8 * nth)]
            ps[name] = {"type": p.pop("type"), "addon": p.pop("addon"), **p, "parent": parent, "at": at}
    return b


def _below(ps, name):
    out = []
    for n, p in ps.items():
        if p.get("parent") == name:
            out += [n] + _below(ps, n)
    return out


def dumps(b):
    """A drawing as its file is laid out: its "about" and "views" a line each, the whole robot's values
    (WHOLE, then "measured" and "documented") on one line, and one part to a line, so a diff shows what
    changed and the Measure dialog can rewrite one part's line (serve.py). Any other key keeps a line of
    its own. Ends with a newline."""
    def one(k):
        return f"  {json.dumps(k)}: {json.dumps(b[k], ensure_ascii=False)},"
    whole = [k for k in WHOLE if k in b] + [k for k in SOURCED if b.get(k)]
    lines, done = ["{"], False
    for k in b:                                   # in the drawing's own order
        if k in WHOLE or k in SOURCED:
            if whole and not done:
                lines.append("  " + ", ".join(f"{json.dumps(w)}: {json.dumps(b[w], ensure_ascii=False)}" for w in whole) + ",")
                done = True
        elif k == "parts":
            ps = list((b.get("parts") or {}).items())
            lines.append('  "parts": {')
            lines += [f"    {json.dumps(n, ensure_ascii=False)}: {json.dumps(q, ensure_ascii=False)}{',' if i < len(ps) - 1 else ''}"
                      for i, (n, q) in enumerate(ps)]
            lines.append("  },")
        else:
            lines.append(one(k))
    lines[-1] = lines[-1][:-1]                     # no comma after the last
    lines.append("}")
    return "\n".join(lines) + "\n"


def robot_problems(rb, override=None, wiring_too=True):
    """Every drawing a robot has, checked together as check_all.py does (and the Control Room before it saves
    one): each sound; stock's with only its own and stock's add-ons' parts, each other variant's only adding its
    add-ons' (Decision 0045); the main variant's (stock's if it has none of its own) giving exactly its
    wiring.json, and its joint_map.csv's rows where parts carry them. override: {variant: a drawing} in place
    of what's on disk (a drawing about to be saved). wiring_too: False when wiring.json is about to be made
    again from it (proposal 0105). Returns ([problems], how many drawings)."""
    import csv
    override = override or {}
    name, kind = rb.name, rb.data.get("kind")
    sv, mounts = (rb.data.get("servo") or {}).get("values"), rb.data.get("mounts")
    b = override["stock"] if "stock" in override else load(rb)
    bad = problems(b, f"{name} body.json", kind, servo_values=sv, mounts=mounts)
    variants = rb.variants()
    bad += variant_problems(None, b, [f["addon"] for f in variants.get("stock", {}).get("addons", [])], f"{name} body.json")
    drawings = {"stock": b}
    for vid, v in variants.items():
        if vid == "stock":
            continue
        own = own_drawing(rb, vid) or vid in override
        drawings[vid] = override[vid] if vid in override else drawing(rb, vid)
        label = f"{name} {vid} {file_name(rb, vid) or 'drawing (composed)'}"
        bad += problems(drawings[vid], label, kind, servo_values=sv, mounts=mounts)
        bad += variant_problems(b, drawings[vid], [f["addon"] for f in v.get("addons", [])], label)
        if own and v.get("from"):                 # a full copy: has it drifted from the drawing it was made from?
            parent = override[v["from"]] if v["from"] in override else drawing(rb, v["from"])
            bad += drift_problems(parent, drawings[vid], label, v["from"])
    main = rb.main() if own_drawing(rb, rb.main()) or rb.main() in override else "stock"
    mine, label = drawings[main], f"{name} {main} drawing"
    if rb.has("wiring") and wiring_too:
        with open(rb.path("wiring"), encoding="utf-8") as f:
            text = f.read()
        bad += wiring_problems(mine, json.loads("\n".join(l for l in text.split("\n") if not l.strip().startswith("//"))), label)
        if not override and not bad and rb.has("body") and text != wiring_text(rb):     # made from the drawing (proposal 0105)
            bad.append(f"{name} wiring.json: not as made from its drawing: run .venv/Scripts/python.exe Software/body.py --wiring {name}")
    if rb.has("joint_map") and joint_map(mine):
        with open(rb.path("joint_map"), encoding="utf-8", newline="") as f:
            bad += joint_map_problems(mine, list(csv.DictReader(f)), label)
    return bad, len(drawings)


def drift_problems(parent, mine, name, parent_name):
    """A variant's own drawing (a full copy) against the drawing it was made from (proposal 0049): each part
    they share the same, field for field, but a field this variant measured itself (its part's "measured"
    names it). Where a value came from ("measured", "documented") and a part's add-on aren't compared. A part
    hung on one of the variant's add-on parts (the example car's front sensor on its scanner, proposal 0078)
    may say so: its parent, and its length (from that parent), and where it's drawn, are its own."""
    bad, ps, mp = [], parts(parent or {}), parts(mine)
    for n, p in mp.items():
        q = ps.get(n)
        if q is None:
            continue
        own = set((p.get("measured") or {}).keys())
        if p.get("parent") != q.get("parent") and (mp.get(p.get("parent")) or {}).get("addon") and p.get("parent") not in ps:
            own |= {"parent", "length_mm", "at"}      # re-hung on an add-on's part: a change, not a drift
        for k in sorted(set(p) | set(q)):
            if k in ("measured", "documented") or k in own or p.get(k) == q.get(k):
                continue
            bad.append(f"{name}: {n}'s {k} is {json.dumps(p.get(k))} here, {json.dumps(q.get(k))} in {parent_name}'s: "
                       "change both, or measure it on this variant")
    return bad


def wiring_problems(b, wire, name="body.json"):
    """Where a robot's wiring.json and its drawing disagree (check_all.py): the drawing must give
    exactly the wiring the robot has, part for part."""
    bad, mine = [], wiring(b)
    for key, what in (("servos", "channel"), ("sensors", "port")):
        theirs = wire.get(key) or {}
        for n, v in theirs.items():
            if n not in parts(b):
                bad.append(f"{name}: {n!r} is wired ({what} {v}) but isn't on the drawing")
            elif mine[key].get(n) != v:
                bad.append(f"{name} {n!r}: the drawing says {what} {mine[key].get(n)}, the wiring {v}")
        bad += [f"{name} {n!r}: on {what} {v} in the drawing, not in the wiring" for n, v in mine[key].items() if n not in theirs]
    return bad


def joint_map_problems(b, rows, name="body.json"):
    """Where joint_map.csv's rows (csv.DictReader's, text) and the drawing's disagree (check_all.py):
    every row of the file is the drawing's, column for column, and the drawing has no other."""
    bad, mine = [], {r["channel"]: r for r in joint_map(b)}
    theirs = {r["channel"]: r for r in rows}
    for ch, r in theirs.items():
        if ch not in mine:
            bad.append(f"{name}: channel {ch} ({r['joint']}) is in the joint map but has none on the drawing")
            continue
        bad += [f"{name} channel {ch}: the drawing's {k} is {mine[ch][k]!r}, the joint map's {r[k]!r}"
                for k in JOINT_MAP_KEYS if mine[ch][k] != r[k]]
    bad += [f"{name}: channel {ch} has a joint_map on the drawing, not in the joint map" for ch in mine if ch not in theirs]
    return bad


def path_in(rb, rel):
    """A photo's path (relative to the robot's folder), absolute."""
    return os.path.normpath(os.path.join(rb.dir, rel))

# ---------------------------------------------------------------- wiring.json, made from the drawing (proposal 0105)
def wiring_doc(b, source):
    """A wiring file's content from a drawing: its "about" (where it was made from) and wiring(b)."""
    return {"about": (f"Made from {source} by Software/body.py (proposal 0105): which channel and AD port each part is on, "
                      "for the probe. Never typed: change the drawing (the ✎ Robot dialog and the probe save into it), "
                      "then run .venv/Scripts/python.exe Software/body.py --wiring."), **wiring(b)}


def wiring_source(rb):
    """The variant a robot's wiring.json is made from: its main one if it has a drawing of its own, else stock."""
    return rb.main() if own_drawing(rb, rb.main()) else "stock"


def wiring_text(rb, b=None):
    """A robot's wiring.json as it should be: made from its wiring_source() drawing (b: that drawing, if given)."""
    v = wiring_source(rb)
    b = b if b is not None else load(rb, v) if v != "stock" else load(rb)
    rel = file_name(rb, v) or rb.data.get("paths", {}).get("body", "body.json")
    return json.dumps(wiring_doc(b or {}, rel), indent=2, ensure_ascii=False) + "\n"


def write_wiring(rb, b=None):
    """Write a robot's wiring.json from its drawing (if robot.json names one). Returns its path, or None."""
    if not rb.has("wiring") or not (rb.has("body") or b is not None):
        return None
    text, path = wiring_text(rb, b), rb.path("wiring")
    if not os.path.exists(path) or open(path, encoding="utf-8").read() != text:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    return path


if __name__ == "__main__":
    import sys
    import robots
    if "--wiring" not in sys.argv:
        sys.exit("usage: body.py --wiring [robot ...]   (every robot's wiring.json from its drawing, or the ones named)")
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or robots.names()
    for n in names:
        print(n, "->", write_wiring(robots.robot(n)) or "no wiring file or drawing")
