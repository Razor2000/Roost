#!/usr/bin/env python3
"""The static balance check, shared by every humanoid (proposal 0086): is the centre of mass over
the feet in a pose? The RoboNova's own check (Humanoid/RoboNova1/Simulation/moves/
check_moves.py) made general, so any humanoid's robot.json can name it ("paths": "balance_check").

    import balance
    robot = balance.Robot(urdf_path, joint_map_path)
    robot.check(raw)      # raw: 24 servo values -> margin (mm, + inside the feet), stance, tilt
    robot.figure(raw)     # the same, to draw (the simulation player, the model viewer)
    balance.moves_report(robot, library_moves, standard_pose)   # every move's worst margin

    .venv/Scripts/python.exe -I Software/Simulation/moves/balance.py --robot Humanoid/Example-Humanoid

It reads the robot's URDF (link masses and centres, joint frames, each joint's servo channel from
the comment the URDF makers write) and its joint map (servo value -> joint angle). Its feet are the
links whose names end in "foot" (L_foot and R_foot, or left_foot and right_foot): each sole is the
bottom of its mesh (meshes/<foot>.stl beside the URDF), or of its box if it has no mesh (a block
URDF, Software/Simulation/urdf/block_urdf.py).

The check is STATIC: the centre of mass over the area the feet stand on, in each pose and at a few
poses between. It ignores momentum (the physics, ../physics/physics.py, adds that), so a fast move
can still fall when this says OK; and it can't judge a move meant to be on the floor (a get-up).

Standard library only (the RoboNova's mesh soles use generate_urdf.read_stl, standard library too).
"""

import argparse
import csv
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
SOFTWARE = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, SOFTWARE)
sys.path.insert(0, os.path.join(SOFTWARE, "Simulation", "urdf"))

CONTACT_MM = 3.0          # a sole point this close to the floor counts as touching
MARGIN_WARN_MM = 5.0      # closer than this to the edge of the feet = marginal
UPRIGHT_MAX_DEG = 60.0    # torso tilted more than this from vertical = not standing
SAMPLES = 4               # poses checked between keyframes
CENTRE = 100              # the servo value at a joint's zero offset in the joint map


# ---------------------------------------------------------------- small vector maths
def mat_mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def mat_vec(A, v):
    return [sum(A[i][k] * v[k] for k in range(3)) for i in range(3)]


def add(a, b):
    return [a[i] + b[i] for i in range(3)]


def dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def norm(a):
    n = math.sqrt(dot(a, a))
    return [x / n for x in a]


def rot(axis, deg):
    """The rotation of deg degrees about axis."""
    x, y, z = norm(axis)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    C = 1 - c
    return [[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
            [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
            [z * x * C - y * s, z * y * C + x * s, c + z * z * C]]


def rot_rpy(r, p, y):
    """URDF's fixed-axis roll, pitch, yaw (radians) as a matrix."""
    return mat_mul(rot([0, 0, 1], math.degrees(y)), mat_mul(rot([0, 1, 0], math.degrees(p)), rot([1, 0, 0], math.degrees(r))))


def rot_between(a, b):
    """The smallest rotation taking unit vector a onto unit vector b."""
    ax = cross(a, b)
    s, c = math.sqrt(dot(ax, ax)), dot(a, b)
    if s < 1e-9:
        return [[1, 0, 0], [0, 1, 0], [0, 0, 1]] if c > 0 else rot([1, 0, 0], 180)
    return rot(ax, math.degrees(math.atan2(s, c)))


def hull2d(pts):
    """The convex hull of 2D points, anticlockwise."""
    pts = sorted({(round(p[0], 6), round(p[1], 6)) for p in pts})
    if len(pts) < 3:
        return pts

    def turn(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and turn(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and turn(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def seg_dist(p, a, b):
    ab = (b[0] - a[0], b[1] - a[1])
    L = ab[0] ** 2 + ab[1] ** 2
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / L))
    q = (a[0] + t * ab[0], a[1] + t * ab[1])
    return math.hypot(p[0] - q[0], p[1] - q[1])


def margin(p, poly):
    """The signed distance from p to the polygon's edge: + inside, - outside."""
    if len(poly) < 3:
        return -min((math.hypot(p[0] - q[0], p[1] - q[1]) for q in poly), default=1e9)
    d = min(seg_dist(p, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))
    inside = all((poly[(i + 1) % len(poly)][0] - poly[i][0]) * (p[1] - poly[i][1])
                 - (poly[(i + 1) % len(poly)][1] - poly[i][1]) * (p[0] - poly[i][0]) >= 0
                 for i in range(len(poly)))
    return d if inside else -d


def _floats(s, n=3):
    return [float(v) for v in (s or " ".join(["0"] * n)).split()]


# ---------------------------------------------------------------- the robot's model
class Robot:
    """A humanoid's model for the static check: its URDF and joint map."""

    def __init__(self, urdf_path, map_path):
        text = open(urdf_path, encoding="utf-8").read()
        root = ET.fromstring(text)
        self.channel = {m.group(1): int(m.group(2)) for m in re.finditer(
            r'<joint name="([^"]+)" type="revolute">\s*<!-- servo channel (\d+) -->', text)}
        self.joints = []
        for j in root.findall("joint"):
            o, a = j.find("origin"), j.find("axis")
            self.joints.append({"name": j.get("name"), "parent": j.find("parent").get("link"),
                                "child": j.find("child").get("link"),
                                "xyz": _floats(o.get("xyz") if o is not None else None),
                                "axis": _floats(a.get("xyz") if a is not None else "1 0 0")})
        self.links, boxes = {}, {}
        for link in root.findall("link"):
            i = link.find("inertial")
            self.links[link.get("name")] = (float(i.find("mass").get("value")), _floats(i.find("origin").get("xyz")))
            c = link.find("collision")
            box = c.find("geometry/box") if c is not None else None
            if box is not None:
                o = c.find("origin")
                boxes[link.get("name")] = (_floats(box.get("size")), _floats(o.get("xyz") if o is not None else None),
                                           _floats(o.get("rpy") if o is not None else None))
        self.root = next(n for n in self.links if n not in {j["child"] for j in self.joints})
        self.total = sum(m for m, _ in self.links.values())
        self.extra = []          # [(link, kg, point in the link's frame)]: a build's add-ons
        self.map = {}
        with open(map_path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                self.map[row["joint"]] = (int(row["channel"]), float(row["model_deg_at_100"]), int(row["direction"]))
        self.feet = sorted(n for n in self.links if n.lower().endswith("foot"))
        if len(self.feet) != 2:
            raise ValueError(f"{urdf_path}: a humanoid needs two links named ...foot (found {self.feet})")
        mesh_dir = os.path.join(os.path.dirname(urdf_path), "meshes")
        self.soles = {}
        for foot in self.feet:                   # each sole's outline, in its foot's frame (metres)
            mesh = os.path.join(mesh_dir, foot + ".stl")
            if os.path.isfile(mesh):
                from generate_urdf import read_stl
                pts = [[c * 0.001 for c in v] for t in read_stl(mesh) for v in t]
            elif foot in boxes:
                (sx, sy, sz), at, rpy = boxes[foot]
                R = rot_rpy(*rpy)
                pts = [add(at, mat_vec(R, [dx * sx / 2, dy * sy / 2, dz * sz / 2]))
                       for dx in (-1, 1) for dy in (-1, 1) for dz in (-1, 1)]
            else:
                raise ValueError(f"{urdf_path}: {foot} has no mesh and no box to stand on")
            zmin = min(p[2] for p in pts)
            hull = hull2d([p for p in pts if p[2] < zmin + 0.0005])
            self.soles[foot] = [[x, y, zmin] for x, y in hull]

    def angles(self, raw):
        """Each joint's angle (degrees) for a pose's servo values (raw[channel])."""
        out = {}
        for j in self.joints:
            if j["name"] in self.map:
                ch, zero, d = self.map[j["name"]]
                out[j["name"]] = zero + d * (raw[ch] - CENTRE)
            else:
                out[j["name"]] = 0.0
        return out

    def fk(self, ang):
        """Each link's frame (rotation, origin) in the body's frame."""
        T = {self.root: ([[1, 0, 0], [0, 1, 0], [0, 0, 1]], [0.0, 0.0, 0.0])}
        todo = list(self.joints)
        while todo:
            moved = False
            for j in list(todo):
                if j["parent"] in T:
                    R, p = T[j["parent"]]
                    T[j["child"]] = (mat_mul(R, rot(j["axis"], ang[j["name"]])), add(p, mat_vec(R, j["xyz"])))
                    todo.remove(j)
                    moved = True
            if not moved:
                raise ValueError("the URDF's joints don't make one tree")
        return T

    def set_extra(self, extra):
        """Weight added (or, negative, taken off) for a robot build: [(link, kg, point)], the point
        in the link's frame (metres), or None for the link's own centre of mass."""
        self.extra = [(link, kg, pt if pt is not None else self.links[link][1]) for link, kg, pt in extra]

    def check(self, raw):
        """One pose: the centre of mass's margin inside the feet (mm), the stance, the torso's tilt."""
        ang = self.angles(raw)
        T = self.fk(ang)
        com = [0.0] * 3
        for name, (m, c) in self.links.items():
            R, p = T[name]
            com = add(com, [m * x for x in add(p, mat_vec(R, c))])
        for name, m, c in self.extra:
            R, p = T[name]
            com = add(com, [m * x for x in add(p, mat_vec(R, c))])
        com = [x / (self.total + sum(m for _, m, _ in self.extra)) for x in com]
        soles = {f: [add(T[f][1], mat_vec(T[f][0], q)) for q in pts] for f, pts in self.soles.items()}
        best = None
        for f in soles:
            n = mat_vec(T[f][0], [0, 0, 1])                  # standing on this foot: its up is gravity's up
            base = min(dot(q, n) for q in soles[f])
            other = [g for g in soles if g != f][0]
            h_other = [dot(q, n) - base for q in soles[other]]
            ok = min(h_other) >= -CONTACT_MM / 1000
            score = (ok, -max(dot(q, n) - base for q in soles[f]))   # a flat stance foot first
            if best is None or score > best[0]:
                best = (score, f, n, base, other, h_other)
        _, f, n, base, other, h_other = best
        contact = [q for q in soles[f] if dot(q, n) - base < CONTACT_MM / 1000]
        both = [q for q, h in zip(soles[other], h_other) if h < CONTACT_MM / 1000]
        contact += both
        u = norm(cross(n, [1, 0, 0]) if abs(n[0]) < 0.9 else cross(n, [0, 1, 0]))
        v = cross(n, u)
        poly = hull2d([(dot(q, u), dot(q, v)) for q in contact])
        m_mm = margin((dot(com, u), dot(com, v)), poly) * 1000
        tilt = math.degrees(math.acos(max(-1, min(1, n[2]))))
        stance = "both" if both else f
        R = rot_between(n, [0, 0, 1])
        lift = -min(mat_vec(R, q)[2] for q in contact)
        return {"margin_mm": round(m_mm, 1), "tilt_deg": round(tilt, 1), "stance": stance,
                "com_mm": [round(x * 1000, 1) for x in com], "angles": ang, "torso_R": R, "torso_z": lift}

    def figure(self, raw):
        """One pose as the check sees it, to draw: standing on its stance sole, in mm, z up, front +y.
        The stick figure (bones), each sole from above, the area it stands on (support), the centre
        of mass, and the check's margin, stance and tilt."""
        r = self.check(raw)
        T = self.fk(self.angles(raw))
        R, lift = r["torso_R"], r["torso_z"]

        def world(p):
            q = mat_vec(R, p)
            return [q[0], q[1], q[2] + lift]
        P = {name: world(p) for name, (_, p) in T.items()}
        bones = [[P[j["parent"]], P[j["child"]]] for j in self.joints]
        soles = {f: [world(add(T[f][1], mat_vec(T[f][0], q))) for q in pts] for f, pts in self.soles.items()}
        zmin = min(q[2] for pts in soles.values() for q in pts)
        contact = [q for pts in soles.values() for q in pts if q[2] - zmin < CONTACT_MM / 1000]
        poly = hull2d([(q[0], q[1]) for q in contact])
        com = world([c / 1000 for c in r["com_mm"]])

        def mm(v):
            return [round(x * 1000, 1) for x in v]
        return {"bones": [[mm(a), mm(b)] for a, b in bones],
                "soles": {f: [mm([x, y, sum(q[2] for q in pts) / len(pts)]) for x, y in hull2d([(q[0], q[1]) for q in pts])]
                          for f, pts in soles.items()},
                "support": [mm([x, y, 0]) for x, y in poly], "com": mm(com), "margin": r["margin_mm"],
                "stance": r["stance"], "tilt": r["tilt_deg"]}


# ---------------------------------------------------------------- a move's verdict
def frames_checked(robot, frames, start):
    """Each keyframe and SAMPLES poses on the way to it, from start (24 servo values): [result]."""
    out, prev = [], list(start)
    for k, fr in enumerate(frames):
        new = [p if v is None else v for p, v in zip(prev, fr["servos"])]
        for s in range(1, SAMPLES + 2):
            raw = [a + (b - a) * s / (SAMPLES + 1) for a, b in zip(prev, new)]
            r = robot.check(raw)
            r["frame"], r["key"] = k, s == SAMPLES + 1
            out.append(r)
        prev = new
    return out


def verdict(results, floor=False):
    """The move's word, as the RoboNova's check gives it: floor (meant to be on the floor, or not
    upright), TIPS (a keyframe outside the feet), check (only a pose between), marginal, OK; and its
    worst margin (mm)."""
    keys = [r for r in results if r["key"]] or results
    worst_key = min(r["margin_mm"] for r in keys)
    worst = min(r["margin_mm"] for r in results)
    if floor or any(r["tilt_deg"] > UPRIGHT_MAX_DEG for r in results):
        return "floor", worst_key
    if worst_key < 0:
        return "TIPS", worst_key
    if worst < 0:
        return "check", worst
    if worst < MARGIN_WARN_MM:
        return "marginal", worst
    return "OK", worst


def moves_report(robot, moves, start):
    """{move: (verdict, worst margin mm)} for library moves (each with "frames" and "floor")."""
    return {m["name"]: verdict(frames_checked(robot, m["frames"], start), m.get("floor", False)) for m in moves}


def main(argv=None):
    import robots   # Software/robots.py
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--robot", required=True, help="a robot folder with a URDF, joint map and move library")
    a = ap.parse_args(argv)
    rb = robots.robot(a.robot)
    robot = Robot(rb.path("urdf"), rb.path("joint_map"))
    with open(rb.path("library"), encoding="utf-8") as f:
        lib = json.load(f)["moves"]
    for name, (word, mm) in moves_report(robot, lib, rb.data["standard_pose"]).items():
        print(f"{name:22s} {word:9s} {mm:+7.1f} mm")
    return 0


if __name__ == "__main__":
    sys.exit(main())
