#!/usr/bin/env python3
"""Make a robot's block URDF from its body drawing (body.json): the shared engine, for any robot
drawn from the front (proposals 0049 and 0086).

    .venv/Scripts/python.exe -I Software/Simulation/urdf/block_urdf.py --robot Humanoid/Example-Humanoid
    .venv/Scripts/python.exe -I Software/Simulation/urdf/block_urdf.py --all          # every robot whose model is a block URDF
    .venv/Scripts/python.exe -I Software/Simulation/urdf/block_urdf.py --check        # are they up to date? (check_all.py)

    import block_urdf
    text = block_urdf.make(rb)        # rb: a robots.Robot with a body.json; the URDF as text

A robot with no 3D model of its own still needs one for the physics and the balance check, and
the drawing already says what it's made of: each part, what it hangs from, how it turns and how
far it is from its parent. This turns that into a URDF of boxes ("blocks"), the robot's model
until a real one replaces it link by link (Decision 0039). Its file is robot.json's
"paths": "urdf", and it is GENERATED: never edited by hand (change the drawing and make it again).

The rules (each a guess the stages replace with the robot's own numbers):

- **Links:** the body (the drawing's root part) and one for each servo or stepper, named after the
  part ("left knee" -> left_knee). A part that doesn't turn (a foot, a hand, a sensor) is folded into
  the link it hangs from: its weight there, and a leaf one (nothing hangs from it) also names that
  link ("left foot" -> the ankle roll's link is left_foot) and gives its far end.
- **Where each joint is** (the zero pose), in the body's frame: x to the robot's right, y forward,
  z up. A joint is its "length_mm" from its parent's joint: for one on the body, in the direction
  the drawing has it from the body (a front view: across and up or down); for one further out, a
  front view's limbs hang straight down from where they join the body.
- **Where a joint on the body is:** its "offset_mm" ([x, y, z] from the body's point) when the
  drawing gives one, exactly; else as above (proposal 0049, 2026-11-29).
- **Forward and back, from a side view:** a front drawing with a second view from the side (the front
  to the right) takes each part's forward step from the side view (its across step and its height from
  the front, a limb's height from the side); without one every forward step is 0.
- **Joints:** revolute, about x (pitch), y (roll) or z (yaw), the other way for an axis drawn
  "-pitch" (body.axis_of); each named after its part, its channel in a comment (the balance check
  reads it). On a drawing seen from above, where a leg lies level, **pitch lifts the part**: a turn
  about the level axis across its own direction (from its parent's joint), + lifting its far end, so
  a spider's angled legs lift as they should (the maintainer, 2026-11-29).
- **Wheels** (proposal 0084): a "wheel" part is its own link, a cylinder (its radius_mm and width_mm on the
  drawing, Decision 0057; else WHEEL_MM) on a continuous joint (round and round, no limits) about its axle: the line
  from its parent's joint out to it, pointing to the robot's left, so + rolls the robot forward.
- **An arm, drawn from the side** (proposal 0085): every part stands straight up from its parent, the arm
  upright at zero (as its moves count from: robot.json "arm"); + pitch leans a part forward (about -x), a
  roll turns it about its own length (z); an end part's block reaches on up.
- **A body with nothing turning** (a quadcopter's frame: its motors spin, they don't turn a link): the
  one link, its box reaching round every part on it (proposal 0083), what lands on the desk.
- **Feet seen from above:** a leaf part named "... foot" on a drawing from above is a sphere
  (FOOT_BALL_MM across) at the end of its leg, what a hexapod stands on (proposal 0082). Limits are the servo's whole travel: the physics sets
  each joint's real range from the joint map and the servo's values.
- **Shapes:** each link a box from its joint to its far end, BLOCK_MM thick; the body a box round
  every joint on it; a foot a sole box under its ankle, its drawing's "sole_long" and "sole_wide" of the leg's length.
- **Meshes** (meshes=, from model_meshes(): a URDF of the robot's own 3D model, made by
  generate_urdf.py): a link whose servo channel the model has (the body: the model's root) shows the
  model's meshes in place of its block, matched **by channel**, never by name (the maintainer,
  2026-11-29); its weight stays the drawing's. match() says how far the drawing's joints are from
  the model's (each joint's place, its axis), before a robot's URDF comes from its drawing.
- **Weights:** each part's "mass_g" (else DEFAULT_G for its type) in its own link, and the rest of the
  robot's weight (the drawing's "mass_g", else robot.json "variants" "mass_g") in the body.

Standard library only.
"""

import argparse
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
SOFTWARE = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, SOFTWARE)
import body     # noqa: E402  (Software/body.py: the drawing)
import robots   # noqa: E402  (Software/robots.py)

MARK = "Generated by Software/Simulation/urdf/block_urdf.py"     # how a block URDF is known
BLOCK_MM = 30.0                 # a link's box: this thick each way (a hobby servo's size)
BODY_PAD_MM = 15.0              # the body's box reaches this far past the joints on it
FOOT_LONG, FOOT_WIDE = 0.47, 0.29   # a foot's sole, as shares of its leg's length (the RoboNova's), where its drawing's
#                                     leg's lowest joint has no "sole_long"/"sole_wide" (proposal 0119 part E)
FOOT_AHEAD = 0.12               # the sole's centre this share of its length ahead of the ankle
SOLE_MM = 8.0                   # a sole's thickness
FOOT_BALL_MM = 16.0             # a foot seen from above: a ball this wide
DEFAULT_G = {"servo": 55, "stepper": 280, "motor": 40, "wheel": 30, "sensor": 10, "controller": 30,
             "battery": 150, "other": 20}
BODY_MIN_SHARE = 0.1            # the body keeps at least this share of the weight
AXIS = {"pitch": (1, 0, 0), "roll": (0, 1, 0), "yaw": (0, 0, 1), "grips": (0, 1, 0), "drives": (1, 0, 0)}
TURNS = ("servo", "stepper", "wheel")      # each its own link (a wheel turning round and round)
WHEEL_MM = (30.0, 20.0)                    # a wheel's radius and width, where its part on the drawing doesn't say


def _name(part):
    return part.strip().replace(" ", "_").replace("-", "_")


def _unit(v):
    n = math.sqrt(sum(x * x for x in v))
    return [x / n for x in v] if n > 1e-12 else [0.0, 0.0, -1.0]


def _drawn(view, d):
    """A drawing's (dx, dy) as a direction in the robot's frame (x right, y forward, z up)."""
    dx, dy = d
    if view == "front":          # its right is on the drawing's left; the drawing's y is down
        return _unit([-dx, 0.0, -dy])
    if view == "above":          # front at the top
        return _unit([dx, -dy, 0.0])
    return _unit([0.0, dx, -dy])   # side: front to the right


def layout(b):
    """{part: its joint's place in the body's frame, metres, zero pose}, the root at the origin."""
    ps, root = body.parts(b), body.root(b)
    view = b.get("views", {}).get("main", {}).get("from", "front")
    at = {n: p.get("at", {}).get("main", [0, 0]) for n, p in ps.items()}
    side = view == "front" and (b.get("views", {}).get("second") or {}).get("from") == "side"
    sat = {n: p.get("at", {}).get("second", at[n]) for n, p in ps.items()} if side else {}
    pos = {root: [0.0, 0.0, 0.0]}
    todo = [n for n in ps if n != root]
    while todo:
        for n in list(todo):
            q = ps[n].get("parent")
            if q not in pos:
                continue
            off = ps[n].get("offset_mm") if q == root else None
            if off:                                  # exactly where it is on the body
                pos[n] = [x / 1000 for x in off]
                todo.remove(n)
                continue
            if side:                                 # across from the front, forward from the side
                fwd = sat[n][0] - sat[q][0]
                if q == root:
                    d = _unit([-(at[n][0] - at[q][0]), fwd, -(at[n][1] - at[q][1])])
                else:                                # a limb: straight down across, as the side view has it
                    d = _unit([0.0, fwd, -(sat[n][1] - sat[q][1])]) if fwd or sat[n][1] != sat[q][1] else [0.0, 0.0, -1.0]
            elif view == "side":                     # an arm seen from the side: zero is upright
                d = [0.0, 0.0, 1.0]
            elif q == root or view != "front":
                d = _drawn(view, (at[n][0] - at[q][0], at[n][1] - at[q][1]))
            else:
                d = [0.0, 0.0, -1.0]             # a front view's limbs hang straight down
            dist = ps[n].get("length_mm")
            if dist is None:
                dist = math.hypot(at[n][0] - at[q][0], at[n][1] - at[q][1])   # a drawing unit as a mm
            pos[n] = [pos[q][i] + d[i] * dist / 1000 for i in range(3)]
            todo.remove(n)
    return pos


def _axis(p):
    """A part's joint axis as a unit vector, its sign included ("-pitch": -x)."""
    a, sign = body.axis_of(p)
    return tuple(sign * x + 0 for x in AXIS.get(a, (1, 0, 0)))


def _lift(p, n, pos, ps, kids):
    """A joint's axis on a drawing seen from above: pitch lifts the part (about the level axis across its
    own direction from its parent's joint, or to its first child's where the two are drawn at one spot),
    + lifting its far end; any other axis as _axis()."""
    a, sign = body.axis_of(p)
    if a != "pitch":
        return _axis(p)
    q = p.get("parent")
    d = [pos[n][0] - pos[q][0], pos[n][1] - pos[q][1]] if q in pos else [0.0, 0.0]
    if math.hypot(*d) < 1e-6 and kids.get(n):
        c = kids[n][0]
        d = [pos[c][0] - pos[n][0], pos[c][1] - pos[n][1]]
    if math.hypot(*d) < 1e-6:
        return _axis(p)
    u = _unit([d[1], -d[0], 0.0])                  # d x up: + lifts the far end
    return tuple(round(sign * x, 9) + 0 for x in u)


def _upright(p):
    """A joint's axis on an arm drawn from the side, standing upright at zero: + pitch leans it forward (about -x),
    a roll turns it about its own length (z), any other axis as _axis()."""
    a, sign = body.axis_of(p)
    if a == "pitch":
        return (-sign + 0, 0, 0)
    if a == "roll":
        return (0, 0, sign + 0)
    return _axis(p)


def _owner(ps, n):
    """The part whose link n is in: itself if it turns (or is the root), else its parent's."""
    while ps[n].get("parent") and ps[n].get("type") not in TURNS:
        n = ps[n]["parent"]
    return n


def _rpy_z_to(d):
    """Roll, pitch, yaw (URDF's fixed-axis x-y-z) turning the z axis onto unit vector d."""
    x, y, z = d
    pitch = math.atan2(math.hypot(x, y), z)
    yaw = math.atan2(y, x)
    # R = Rz(yaw) Ry(pitch) Rz(-yaw) turns z onto d; as fixed-axis rpy:
    c, s = math.cos, math.sin
    a, p = yaw, pitch
    R = [[c(a) ** 2 * c(p) + s(a) ** 2, c(a) * s(a) * (c(p) - 1), c(a) * s(p)],
         [c(a) * s(a) * (c(p) - 1), s(a) ** 2 * c(p) + c(a) ** 2, s(a) * s(p)],
         [-s(p) * c(a), -s(p) * s(a), c(p)]]
    r_pitch = math.asin(max(-1.0, min(1.0, -R[2][0])))
    r_roll = math.atan2(R[2][1], R[2][2])
    r_yaw = math.atan2(R[1][0], R[0][0])
    return [r_roll, r_pitch, r_yaw]


def _box_inertia(m, size):
    x, y, z = size
    return (m * (y * y + z * z) / 12, m * (x * x + z * z) / 12, m * (x * x + y * y) / 12)


def total_mass_g(rb, b):
    if b.get("mass_g"):
        return float(b["mass_g"])
    if rb is not None and rb.has("variants"):
        return float(rb.file().get("mass_g", 0)) or None
    return None


def model(b, total_g=None, wheel=None):
    """The block model: {"links": {name: {...}}, "joints": [...]} (metres, kg), from a drawing. wheel: the
    (radius, width) in metres of a wheel whose part doesn't say (its radius_mm, width_mm), else WHEEL_MM."""
    wheel = wheel or (WHEEL_MM[0] / 1000, WHEEL_MM[1] / 1000)
    ps, root = body.parts(b), body.root(b)
    if root is None:
        raise ValueError("the drawing has no single body (root part)")
    pos = layout(b)
    kids = body.children(b)
    owners = {n: _owner(ps, n) for n in ps}
    above = b.get("views", {}).get("main", {}).get("from") == "above"
    side_main = b.get("views", {}).get("main", {}).get("from") == "side"
    links = {}
    for n in ps:
        if owners[n] == n:
            links[n] = {"name": _name(n), "origin": pos[n], "mass_g": 0.0, "points": [], "ends": [], "foot": None}
    for n, p in ps.items():                       # weights, and what each link reaches to
        o = owners[n]
        g = float(p.get("mass_g", DEFAULT_G.get(p.get("type"), 20))) if n != root else 0.0
        links[o]["points"].append((g, pos[n]))
        if n != o and not kids[n] and o != root and p.get("type") == "other":   # a limb's end (a foot, a hand):
            if links[o]["name"] == _name(o):                                    # names its link, gives its end
                links[o]["name"] = _name(n)
            links[o]["ends"].append(pos[n])
            if n.endswith("foot") and b.get("views", {}).get("main", {}).get("from", "front") == "front":
                links[o]["foot"] = pos[n]
            elif n.endswith("foot") and b.get("views", {}).get("main", {}).get("from") == "above":
                links[o]["ball"] = pos[n]                                       # a hexapod's foot: a ball
        q = p.get("parent")
        if q is not None and owners[n] == n:      # a joint: its parent link reaches to it
            links[owners[q]]["ends"].append(pos[n])
    shape = {}
    for n, L in links.items():
        o = L["origin"]
        if n == root:
            pts = list(L["ends"]) + [o]
            if len(links) == 1:                   # nothing turns (a quadcopter's frame): round every part
                pts += [pos[k] for k in ps]
            lo = [min(p[i] for p in pts) - BODY_PAD_MM / 1000 for i in range(3)]
            hi = [max(p[i] for p in pts) + BODY_PAD_MM / 1000 for i in range(3)]
            lo[1], hi[1] = min(lo[1], -0.025), max(hi[1], 0.025)
            size = [hi[i] - lo[i] for i in range(3)]
            centre = [(hi[i] + lo[i]) / 2 - o[i] for i in range(3)]
            shape[n] = (size, centre, [0.0, 0.0, 0.0])
        elif ps[n].get("type") == "wheel":       # a wheel: a cylinder round its axle, at its hub
            r, w = (float(ps[n].get("radius_mm", wheel[0] * 1000)) / 1000, float(ps[n].get("width_mm", wheel[1] * 1000)) / 1000)
            shape[n] = ([r, w], [0.0, 0.0, 0.0], _rpy_z_to(_axle(n, pos, ps)))
            L["wheel"] = True
        elif L["foot"] is not None:
            k = n                                 # its leg: from the joint on the body down to the sole
            while ps[k].get("parent") and ps[k]["parent"] != root:
                k = ps[k]["parent"]
            leg = abs(pos[k][2] - L["foot"][2])
            long, wide = float(ps[n].get("sole_long", FOOT_LONG)) * leg, float(ps[n].get("sole_wide", FOOT_WIDE)) * leg
            depth = o[2] - L["foot"][2]           # the joint to the sole
            size = [wide, long, depth]
            centre = [0.0, FOOT_AHEAD * long, -depth / 2]
            shape[n] = (size, centre, [0.0, 0.0, 0.0])
            L["sole"] = {"z": -depth, "x": [-wide / 2, wide / 2], "y": [centre[1] - long / 2, centre[1] + long / 2]}
        else:
            up = b.get("views", {}).get("main", {}).get("from") == "side"   # an arm's end reaches on up
            ends = L["ends"] or [[o[0], o[1], o[2] + (1 if up else -1) * BLOCK_MM / 1000]]
            far = max(ends, key=lambda e: sum((e[i] - o[i]) ** 2 for i in range(3)))
            d = [far[i] - o[i] for i in range(3)]
            length = math.sqrt(sum(x * x for x in d)) or BLOCK_MM / 1000
            t = BLOCK_MM / 1000
            size = [t, t, length + t / 2]
            centre = [x / 2 for x in d]
            shape[n] = (size, centre, _rpy_z_to(_unit(d)))
    own = sum(g for L in links.values() for g, _ in L["points"])
    total = float(total_g) if total_g else own + 300.0
    body_g = max(total - own, BODY_MIN_SHARE * total)
    links[root]["points"].append((body_g, [o + c for o, c in zip(links[root]["origin"], shape[root][1])]))
    out = {"links": {}, "joints": []}
    for n, L in links.items():
        o = L["origin"]
        m = sum(g for g, _ in L["points"]) / 1000
        size, centre, rpy = shape[n]
        if m <= 0:
            com = centre
            m = 0.005
        else:
            com = [sum(g * (p[i] - o[i]) for g, p in L["points"]) / 1000 / m for i in range(3)]
            if all(g == 0 for g, _ in L["points"][1:]) and n != root:
                com = centre
        out["links"][n] = {"name": L["name"], "mass": round(m, 4), "com": com, "box": size, "box_at": centre,
                           "box_rpy": rpy, "inertia": _wheel_inertia(m, size, _axle(n, pos, ps)) if L.get("wheel")
                           else _box_inertia(m, size), "sole": L.get("sole"), "wheel": bool(L.get("wheel")),
                           "ball": [L["ball"][i] - o[i] for i in range(3)] if L.get("ball") else None}
    for n, p in ps.items():
        if owners[n] != n or n == root:
            continue
        q = owners[p["parent"]]
        is_wheel = p.get("type") == "wheel"
        out["joints"].append({"name": _name(n), "parent": links[q]["name"], "child": links[n]["name"],
                              "xyz": [pos[n][i] - links[q]["origin"][i] for i in range(3)],
                              "axis": _axle(n, pos, ps) if is_wheel else _lift(p, n, pos, ps, kids) if above
                              else _upright(p) if side_main else _axis(p),
                              "channel": p.get("channel"), "continuous": is_wheel})
    return out


def _axle(n, pos, ps):
    """A wheel's axle: the line from its parent's joint out to it, pointing to the robot's left, so turning it
    the + way rolls the robot forward (y). One drawn on its parent's spot: across the robot (-x)."""
    q = ps[n].get("parent")
    d = [pos[n][0] - pos[q][0], pos[n][1] - pos[q][1], 0.0] if q in pos else [0.0, 0.0, 0.0]
    if math.hypot(d[0], d[1]) < 1e-6:
        d = [-1.0, 0.0, 0.0]
    u = _unit(d)
    if u[0] > 0 or (abs(u[0]) < 1e-9 and u[1] < 0):
        u = [-x for x in u]
    return [round(x, 9) + 0 for x in u]


def _wheel_inertia(m, size, axle):
    """A solid cylinder's inertia (size: radius, width) about the link's axes, its axle along x or y."""
    r, w = size
    along, across = m * r * r / 2, m * (3 * r * r + w * w) / 12
    return (along, across, across) if abs(axle[0]) >= abs(axle[1]) else (across, along, across)


def _f(x):
    s = f"{x:.6g}"
    return "0" if s in ("-0", "0") else s


def _v(v):
    return " ".join(_f(x) for x in v)


def make(rb, b=None, total_g=None, meshes=None, out_dir=None):
    """The block URDF of a robot (rb: a robots.Robot with a body.json), as text. b: its drawing (else
    its body.json); total_g: its weight (else the drawing's or robot.json "variants"'), for a robot not
    written yet (Software/addrobot.py). meshes: model_meshes() of its 3D model's URDF, each link
    whose channel it has shown as the model's meshes, their paths relative to out_dir (the folder the
    URDF goes in: else its robot.json "urdf"'s)."""
    b = b if b is not None else body.load(rb)
    m = model(b, total_g if total_g is not None else total_mass_g(rb, b))
    keys = _link_keys(b)
    if meshes and out_dir is None:
        out_dir = os.path.dirname(rb.path("urdf"))
    sv = (rb.data.get("servo") or {}) if rb is not None else {}
    effort, speed = float(sv.get("torque_nm", 1.0)), float(sv.get("velocity_rad_s", 5.235988))
    name = os.path.basename(rb.dir).lower() if rb is not None else "robot"
    drawing = os.path.basename(rb.data.get("paths", {}).get("body", "body.json")) if rb is not None else "body.json"
    L = ['<?xml version="1.0" encoding="utf-8"?>', f'<robot name="{name}">',
         f"  <!-- {MARK} from {drawing}"
         " (its body drawing): blocks, every size and weight a guess until measured. Never edit by hand:"
         " change the drawing and make it again. Zero pose: every joint at 0, the limbs straight. -->",
         '  <material name="block"><color rgba="0.55 0.6 0.68 1" /></material>',
         '  <material name="sole"><color rgba="0.15 0.15 0.17 1" /></material>']
    used = {}
    for n in m["links"]:
        for _, (c, rgba) in ((meshes or {}).get(keys.get(n)) or {}).get("visual", []):
            used[c] = rgba
    L += [f'  <material name="{c}"><color rgba="{_v(rgba)}" /></material>' for c, rgba in used.items()]
    for n, k in m["links"].items():
        ix, iy, iz = k["inertia"]
        shape = (f'<cylinder radius="{_f(k["box"][0])}" length="{_f(k["box"][1])}" />' if k.get("wheel")
                 else f'<box size="{_v(k["box"])}" />')
        geom = (f'      <origin xyz="{_v(k["box_at"])}" rpy="{_v(k["box_rpy"])}" />\n'
                f'      <geometry>{shape}</geometry>')
        L += [f'  <link name="{k["name"]}">',
              "    <inertial>", f'      <origin xyz="{_v(k["com"])}" rpy="0 0 0" />', f'      <mass value="{_f(k["mass"])}" />',
              f'      <inertia ixx="{_f(ix)}" ixy="0" ixz="0" iyy="{_f(iy)}" iyz="0" izz="{_f(iz)}" />', "    </inertial>"]
        mesh = (meshes or {}).get(keys.get(n))
        if mesh:                                  # the model's own shape, in this joint's frame
            def rel(f):
                return os.path.relpath(f, out_dir).replace(os.sep, "/")
            for f, (c, _) in mesh["visual"]:
                L += ["    <visual>", '      <origin xyz="0 0 0" rpy="0 0 0" />',
                      f'      <geometry><mesh filename="{rel(f)}" scale="0.001 0.001 0.001" /></geometry>',
                      f'      <material name="{c}" />', "    </visual>"]
            L += ["    <collision>", '      <origin xyz="0 0 0" rpy="0 0 0" />',
                  f'      <geometry><mesh filename="{rel(mesh["collision"])}" scale="0.001 0.001 0.001" /></geometry>',
                  "    </collision>", "  </link>"]
        else:
            L += ["    <visual>", geom, f'      <material name="{"sole" if k["sole"] else "block"}" />', "    </visual>",
                  "    <collision>", geom, "    </collision>"]
            if k.get("ball"):                     # a foot seen from above: the ball it stands on
                ball = (f'      <origin xyz="{_v(k["ball"])}" rpy="0 0 0" />\n'
                        f'      <geometry><sphere radius="{_f(FOOT_BALL_MM / 2000)}" /></geometry>')
                L += ["    <visual>", ball, '      <material name="sole" />', "    </visual>", "    <collision>", ball, "    </collision>"]
            L += ["  </link>"]
    for j in m["joints"]:
        L += [f'  <joint name="{j["name"]}" type="{"continuous" if j.get("continuous") else "revolute"}">']
        if j["channel"] is not None:
            L += [f"    <!-- servo channel {j['channel']} -->"]
        L += [f'    <parent link="{j["parent"]}" />', f'    <child link="{j["child"]}" />',
              f'    <origin xyz="{_v(j["xyz"])}" rpy="0 0 0" />', f'    <axis xyz="{_v(j["axis"])}" />']
        if not j.get("continuous"):               # a wheel turns round and round: no limits
            L += [f'    <limit lower="-1.5708" upper="1.5708" effort="{_f(effort)}" velocity="{_f(speed)}" />']
        L += ["  </joint>"]
    L.append("</robot>")
    return "\n".join(L) + "\n"


def _link_keys(b):
    """{a link's part: its key in model_meshes(): its channel, or "body" for the root}."""
    ps, root = body.parts(b), body.root(b)
    return {n: "body" if n == root else p.get("channel") for n, p in ps.items()
            if n == root or p.get("type") in TURNS}


def _model_joints(path):
    """A model URDF's joints: (its XML, {child link: (parent link, xyz, axis, channel)}, its root link)."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    t = ET.fromstring(text)
    chans = {m.group(2): int(m.group(1)) for m in
             re.finditer(r'<!--\s*servo channel (\d+)\s*-->\s*<parent link="[^"]*"\s*/>\s*<child link="([^"]*)"', text)}
    out = {}
    for j in t.findall("joint"):
        c = j.find("child").get("link")
        o, a = j.find("origin"), j.find("axis")
        out[c] = (j.find("parent").get("link"), [float(x) for x in (o.get("xyz") if o is not None else "0 0 0").split()],
                  [float(x) for x in (a.get("xyz") if a is not None else "1 0 0").split()], chans.get(c))
    root = next(l.get("name") for l in t.findall("link") if l.get("name") not in out)
    return t, out, root


def model_meshes(path):
    """The meshes of a robot's 3D model, from its URDF (generate_urdf.py's), by channel: {channel (its
    root: "body"): {"visual": [(mesh file, (material, rgba))], "collision": mesh file}}, files as full
    paths. A link with no channel, or no meshes, is left out."""
    t, joints, root = _model_joints(path)
    here = os.path.dirname(os.path.abspath(path))
    colours = {m.get("name"): [float(x) for x in m.find("color").get("rgba").split()]
               for m in t.findall("material") if m.find("color") is not None}
    out = {}
    for link in t.findall("link"):
        name = link.get("name")
        key = "body" if name == root else joints[name][3]
        col = link.find("collision/geometry/mesh")
        if key is None or col is None:
            continue
        vis = []
        for v in link.findall("visual"):
            g, mt = v.find("geometry/mesh"), v.find("material")
            if g is not None:
                c = mt.get("name") if mt is not None else "block"
                vis.append((os.path.normpath(os.path.join(here, g.get("filename"))), (c, colours.get(c, [0.55, 0.6, 0.68, 1]))))
        if vis:
            out[key] = {"visual": vis, "collision": os.path.normpath(os.path.join(here, col.get("filename")))}
    return out


def match(b, model_urdf, mm=3.0):
    """How far a drawing is from its robot's 3D model, joint by joint, matched by channel (a robot's
    URDF comes from its drawing only once they agree: the maintainer, 2026-11-29). The two are lined
    up by their shared joints' average place (each has its own body point). Returns {"rows":
    [{"channel", "part", "model", "off_mm", "axis": "same" | "sign" | "other", "drawing_axis",
    "model_axis"}], "only_drawing": [channels], "only_model": [channels], "ok"}: ok when every shared
    joint is within mm and turns the same way, and neither has a channel the other hasn't."""
    _, joints, _ = _model_joints(model_urdf)

    def world(link):
        j = joints.get(link)
        if j is None:
            return [0.0, 0.0, 0.0]
        w = world(j[0])
        return [w[i] + j[1][i] for i in range(3)]
    mod = {j[3]: (c, world(c), j[2]) for c, j in joints.items() if j[3] is not None}
    ps, pos = body.parts(b), layout(b)
    drw = {p["channel"]: (n, pos[n], list(_axis(p))) for n, p in ps.items()
           if p.get("type") in TURNS and p.get("channel") is not None}
    both = sorted(set(mod) & set(drw))
    shift = [sum(mod[c][1][i] - drw[c][1][i] for c in both) / len(both) for i in range(3)] if both else [0.0] * 3
    rows = []
    for c in both:
        d, m = drw[c], mod[c]
        off = math.sqrt(sum((d[1][i] + shift[i] - m[1][i]) ** 2 for i in range(3))) * 1000
        da, ma = [round(x, 6) + 0 for x in d[2]], [round(x, 6) + 0 for x in m[2]]
        way = "same" if da == ma else "sign" if da == [-x + 0 for x in ma] else "other"
        rows.append({"channel": c, "part": d[0], "model": m[0], "off_mm": round(off, 1), "axis": way,
                     "drawing_axis": da, "model_axis": ma})
    od, om = sorted(set(drw) - set(mod)), sorted(set(mod) - set(drw))
    return {"rows": rows, "only_drawing": od, "only_model": om,
            "ok": not od and not om and all(r["off_mm"] <= mm and r["axis"] == "same" for r in rows)}


def is_block(rb):
    """Is this robot's model a block URDF (made here)?"""
    if not rb.has("urdf") or not rb.has("body") or not os.path.isfile(rb.path("urdf")):
        return False
    with open(rb.path("urdf"), encoding="utf-8") as f:
        return MARK in f.read(2000)


def stale(root=None):
    """The robots whose block URDF isn't what their drawing makes now: [(robot, why)]."""
    out = []
    for n in robots.names(*([root] if root else [])):
        rb = robots.robot(n)
        if is_block(rb):
            with open(rb.path("urdf"), encoding="utf-8") as f:
                if f.read() != make(rb):
                    out.append((n, "its drawing (or the maker) changed: make it again"))
    return out


def write(rb):
    path = rb.path("urdf")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(make(rb))
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--robot", help="a robot folder with a robot.json and a body.json")
    ap.add_argument("--all", action="store_true", help="every robot whose model is a block URDF")
    ap.add_argument("--check", action="store_true", help="say which block URDFs are out of date; write nothing")
    a = ap.parse_args(argv)
    if a.check:
        bad = stale()
        for n, why in bad:
            print(f"{n}: {why}")
        print("every block URDF is up to date" if not bad else f"{len(bad)} out of date")
        return 1 if bad else 0
    names = [a.robot] if a.robot else [n for n in robots.names() if is_block(robots.robot(n))] if a.all else []
    if not names:
        ap.error("--robot <folder>, --all or --check")
    for n in names:
        print("wrote", os.path.relpath(write(robots.robot(n)), robots.ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
