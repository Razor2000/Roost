#!/usr/bin/env python3
"""Convert a roboBASIC program's moves and check each one for tipping over.

    python check_moves.py                       # every routine in Owner-Safe-Start.bas -> report.md
    python check_moves.py --routine bow_pose    # one routine, frame by frame
    python check_moves.py --scad forward_walk   # also write out/forward_walk.scad (OpenSCAD playback)
    python check_moves.py --set DartFitted=0     # override a program setting

Standard library only. Uses:
  bas_moves.py               roboBASIC -> servo keyframes
  joint_map.csv              servo value -> model joint angle (zero offset + direction per channel)
  ../urdf/robonova.urdf      link masses, centres of mass, joint frames
  ../urdf/meshes/*_foot.stl  sole outlines

The tip-over check is STATIC: it asks whether the centre of mass is over the feet in each
pose (and at a few points between poses). It ignores momentum, so fast moves (kicks, walks
at SPEED 14-15) can still fall when this says OK, and it can't judge moves where the robot
is meant to be on the floor (tumbles, push-ups, get-ups): those are marked "floor".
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
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "..", "..", "Software", "Simulation", "urdf"))   # the shared URDF engine (read_stl)
from bas_moves import Program, STANDARD_POSE, PROGRAMS   # noqa: E402
from generate_urdf import read_stl             # noqa: E402

DEFAULT_BAS = os.path.join(PROGRAMS, "Owner-Safe-Start.bas")   # its main variant's (proposal 0060)
URDF = os.path.join(HERE, "..", "urdf", "robonova.urdf")
CONTACT_MM = 3.0          # a sole point this close to the floor counts as touching
MARGIN_WARN_MM = 5.0      # closer than this to the edge of the feet = marginal
UPRIGHT_MAX_DEG = 60.0    # torso tilted more than this from vertical = not standing
SAMPLES = 4               # extra poses checked between keyframes
FLOOR_WORDS = ("tumbl", "standup", "stand_up", "pushup", "handstand", "fall_", "crunch",
               "leglift", "bridge", "kneeling", "lay_", "sit2", "back_stand", "getup")


# ---------------------------------------------------------------- small vector maths
def mat_mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def mat_vec(A, v):
    return [sum(A[i][k] * v[k] for k in range(3)) for i in range(3)]


def add(a, b):
    return [a[i] + b[i] for i in range(3)]


def sub(a, b):
    return [a[i] - b[i] for i in range(3)]


def dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def norm(a):
    n = math.sqrt(dot(a, a))
    return [x / n for x in a]


def rot(axis, deg):
    x, y, z = norm(axis)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    C = 1 - c
    return [[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
            [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
            [z * x * C - y * s, z * y * C + x * s, c + z * z * C]]


def rot_between(a, b):
    """Smallest rotation taking unit vector a onto unit vector b."""
    ax = cross(a, b)
    s, c = math.sqrt(dot(ax, ax)), dot(a, b)
    if s < 1e-9:
        return [[1, 0, 0], [0, 1, 0], [0, 0, 1]] if c > 0 else rot([1, 0, 0], 180)
    return rot(ax, math.degrees(math.atan2(s, c)))


def hull2d(pts):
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
    """Signed distance from p to the polygon's edge: + inside, - outside."""
    if len(poly) < 3:
        return -min((math.hypot(p[0] - q[0], p[1] - q[1]) for q in poly), default=1e9)
    d = min(seg_dist(p, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))
    inside = all((poly[(i + 1) % len(poly)][0] - poly[i][0]) * (p[1] - poly[i][1])
                 - (poly[(i + 1) % len(poly)][1] - poly[i][1]) * (p[0] - poly[i][0]) >= 0
                 for i in range(len(poly)))
    return d if inside else -d


# ---------------------------------------------------------------- robot model
class Robot:
    def __init__(self, urdf_path, map_path):
        text = open(urdf_path, encoding="utf-8").read()
        root = ET.fromstring(text)
        self.channel = {m.group(1): int(m.group(2)) for m in re.finditer(
            r'<joint name="([^"]+)" type="revolute">\s*<!-- servo channel (\d+) -->', text)}
        self.joints = []
        for j in root.findall("joint"):
            self.joints.append({
                "name": j.get("name"), "parent": j.find("parent").get("link"),
                "child": j.find("child").get("link"),
                "xyz": [float(v) for v in j.find("origin").get("xyz").split()],
                "axis": [float(v) for v in j.find("axis").get("xyz").split()]})
        self.links = {}
        for l in root.findall("link"):
            i = l.find("inertial")
            self.links[l.get("name")] = (float(i.find("mass").get("value")),
                                         [float(v) for v in i.find("origin").get("xyz").split()])
        self.total = sum(m for m, _ in self.links.values())
        self.extra = []          # [(link, kg, point in the link's frame or None)]: a build's add-ons
        self.map = {}
        with open(map_path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                self.map[row["joint"]] = (int(row["channel"]), float(row["model_deg_at_100"]),
                                          int(row["direction"]))
        # sole outline of each foot, in the foot's frame (metres)
        self.soles = {}
        mesh_dir = os.path.join(os.path.dirname(urdf_path), "meshes")
        for foot in ("L_foot", "R_foot"):
            pts = [[c * 0.001 for c in v] for t in read_stl(os.path.join(mesh_dir, foot + ".stl"))
                   for v in t]
            zmin = min(p[2] for p in pts)
            hull = hull2d([p for p in pts if p[2] < zmin + 0.0005])
            self.soles[foot] = [[x, y, zmin] for x, y in hull]

    def angles(self, raw):
        """Model joint angles (degrees) for 24 servo values."""
        out = {}
        for j in self.joints:
            ch, zero, d = self.map.get(j["name"], (self.channel.get(j["name"]), 0.0, 1))
            out[j["name"]] = zero + d * (raw[ch] - 100) if j["name"] in self.map else 0.0
        return out

    def model_vector(self, ang):
        """24-entry list for RoboNova.scad's robonova_ch()."""
        a = [0.0] * 24
        for name, deg in ang.items():
            a[self.channel[name]] = round(deg, 2)
        return a

    def fk(self, ang):
        T = {"torso": ([[1, 0, 0], [0, 1, 0], [0, 0, 1]], [0.0, 0.0, 0.0])}
        todo = list(self.joints)
        while todo:
            for j in list(todo):
                if j["parent"] in T:
                    R, p = T[j["parent"]]
                    T[j["child"]] = (mat_mul(R, rot(j["axis"], ang[j["name"]])),
                                     add(p, mat_vec(R, j["xyz"])))
                    todo.remove(j)
        return T

    def set_extra(self, extra):
        """Weight added (or, negative, taken off) for a robot build: [(link, kg, point)], the
        point in the link's frame (metres) or None for the link's own centre of mass."""
        self.extra = [(l, kg, pt if pt is not None else self.links[l][1]) for l, kg, pt in extra]

    def check(self, raw):
        """Stance, torso tilt and centre-of-mass margin for one pose."""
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
            n = mat_vec(T[f][0], [0, 0, 1])                  # this foot's "up" = gravity's up
            base = min(dot(q, n) for q in soles[f])
            other = [g for g in soles if g != f][0]
            h_other = [dot(q, n) - base for q in soles[other]]
            ok = min(h_other) >= -CONTACT_MM / 1000
            score = (ok, -max(dot(q, n) - base for q in soles[f]))   # prefer a flat stance foot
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
        tilt = math.degrees(math.acos(max(-1, min(1, n[2]))))   # torso z vs gravity up
        stance = "both" if both else f[0]
        # torso placement with the stance sole on the floor (for playback)
        R = rot_between(n, [0, 0, 1])
        lift = -min(mat_vec(R, q)[2] for q in contact)
        return {"margin_mm": round(m_mm, 1), "tilt_deg": round(tilt, 1), "stance": stance,
                "com_mm": [round(x * 1000, 1) for x in com], "angles": ang,
                "torso_R": R, "torso_z": lift}

    def figure(self, raw):
        """One pose as the balance check sees it, to draw (the simulation player, and the model
        viewer's Balance panel): standing on its stance sole, in mm, z up, the model's front +y.
        The stick figure (bones), each sole's outline from above, the area it stands on
        (support), the centre of mass, and the check's margin, stance and tilt."""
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
                # each sole's outline seen from above, at that foot's height
                "soles": {f: [mm([x, y, sum(q[2] for q in pts) / len(pts)])
                              for x, y in hull2d([(q[0], q[1]) for q in pts])]
                          for f, pts in soles.items()},
                "support": [mm([x, y, 0]) for x, y in poly],
                "com": mm(com), "margin": r["margin_mm"], "stance": r["stance"],
                "tilt": r["tilt_deg"]}


def routine_status(name, results, frames):
    """TIPS = a keyframe has the centre of mass outside the feet; check = only a pose between
    keyframes does (straight-line blending can lift a foot before the weight has moved, which
    the real robot avoids, so these are worth a look rather than certain falls)."""
    floorish = any(w in name.lower() for w in FLOOR_WORDS)
    not_up = [r for r in results if r["tilt_deg"] > UPRIGHT_MAX_DEG]
    keys = [r for r in results if r["key"]] or results
    worst_key = min(keys, key=lambda r: r["margin_mm"])
    worst = min(results, key=lambda r: r["margin_mm"])
    if floorish or not_up:
        return "floor", worst_key, (not_up or [worst_key])[0]
    if worst_key["margin_mm"] < 0:
        return "TIPS", worst_key, next(r for r in keys if r["margin_mm"] < 0)
    if worst["margin_mm"] < 0:
        return "check", worst, next(r for r in results if r["margin_mm"] < 0)
    if worst["margin_mm"] < MARGIN_WARN_MM:
        return "marginal", worst, worst
    return "OK", worst, worst


def analyse(robot, prog, name):
    frames, notes = prog.run(name)
    frames, results = analyse_frames(robot, frames)
    return frames, notes, results


def analyse_frames(robot, frames):
    """Balance-check a list of frames (each with a full 24-value "raw" pose) from the standard pose."""
    results = []
    prev = list(STANDARD_POSE)
    for fr in frames:
        for k in range(1, SAMPLES + 1):           # poses on the way, then the keyframe
            raw = [a + (b - a) * k / (SAMPLES + 1) for a, b in zip(prev, fr["raw"])] \
                if k <= SAMPLES else fr["raw"]
            r = robot.check(raw)
            r["line"], r["key"] = fr["line"], False
            results.append(r)
        r = robot.check(fr["raw"])
        r["line"], r["key"] = fr["line"], True
        results.append(r)
        fr.update({k: r[k] for k in ("margin_mm", "tilt_deg", "stance")})
        fr["angles"] = {k: round(v, 1) for k, v in r["angles"].items()}
        prev = fr["raw"]
    return frames, results


def write_scad(robot, frames, name, path, fps=12):
    """OpenSCAD playback: View > Animate, FPS 12, Steps = the number printed at the top."""
    poses, prev = [], list(STANDARD_POSE)
    for fr in frames:
        n = max(1, round(fr["move_s"] * fps))
        for k in range(1, n + 1):
            poses.append([a + (b - a) * k / n for a, b in zip(prev, fr["raw"])])
        poses += [fr["raw"]] * round(fr["hold_s"] * fps)
        prev = fr["raw"]
    if not poses:
        poses = [prev]
    rows = []
    for raw in poses:
        r = robot.check(raw)
        R, z = r["torso_R"], r["torso_z"] * 1000
        M = [[round(R[i][j], 5) for j in range(3)] + [0 if i < 2 else round(z, 2)] for i in range(3)]
        rows.append(f"  [{robot.model_vector(r['angles'])}, {M + [[0, 0, 0, 1]]}]")
    rel = os.path.relpath(os.path.join(REPO, "3D-Models", "RoboNova-Block-Model", "RoboNova.scad"),
                          os.path.dirname(path)).replace("\\", "/")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"// {name}: generated by check_moves.py. View > Animate, FPS {fps}, Steps {len(poses)}.\n")
        f.write("// Or set frame = N to see one pose. Feet on the floor at z = 0.\n")
        f.write(f'use <{rel}>\n')
        f.write("frame = -1;   // -1 = follow the animation\n")
        f.write("poses = [\n" + ",\n".join(rows) + "\n];\n")
        f.write("i = frame >= 0 ? min(frame, len(poses) - 1) : min(floor($t * len(poses)), len(poses) - 1);\n")
        f.write("multmatrix(poses[i][1]) robonova_ch(poses[i][0], 0, xray = false, labels = false);\n")
        f.write("color([0.85, 0.85, 0.85]) translate([-150, -150, -1]) cube([300, 300, 1]);\n")
    return len(poses)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bas", default=DEFAULT_BAS)
    ap.add_argument("--routine", help="check one routine and print it frame by frame")
    ap.add_argument("--scad", action="append", default=[], help="write OpenSCAD playback for a routine")
    ap.add_argument("--set", action="append", default=[], help="override a setting, e.g. DartFitted=0")
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    a = ap.parse_args()

    settings = {}
    for s in a.set:
        k, v = s.split("=")
        settings[k.strip().lower()] = int(v)
    prog = Program(a.bas, settings)
    robot = Robot(URDF, os.path.join(HERE, "joint_map.csv"))
    os.makedirs(a.out, exist_ok=True)

    for name in a.scad:
        frames, _, _ = analyse(robot, prog, name)
        path = os.path.join(a.out, name + ".scad")
        n = write_scad(robot, frames, name, path)
        print(f"Wrote {os.path.relpath(path, REPO)} ({n} poses)")

    if a.routine:
        frames, notes, results = analyse(robot, prog, a.routine)
        status, worst, first = routine_status(a.routine, results, frames)
        print(f"{a.routine}: {len(frames)} frames, {status}, worst margin {worst['margin_mm']} mm (line {worst['line']})")
        for i, fr in enumerate(frames):
            print(f"  {i:3d} line {fr['line']:5d}  SPEED {fr['speed']:2d}  {fr['move_s']:.2f}s + {fr['hold_s']:.1f}s  "
                  f"stance {fr['stance']:4s} tilt {fr['tilt_deg']:5.1f}  margin {fr['margin_mm']:6.1f} mm")
        for n in notes:
            print("  note:", n)
        return

    if a.scad:
        return
    rows, data = [], {}
    for name in prog.routines():
        frames, notes, results = analyse(robot, prog, name)
        if not frames:
            continue
        status, worst, first = routine_status(name, results, frames)
        t = sum(f["move_s"] + f["hold_s"] for f in frames)
        rows.append((name, len(frames), t, status, worst, first, notes))
        data[name] = {"status": status, "frames": frames, "notes": notes}
    with open(os.path.join(a.out, "moves.json"), "w", encoding="utf-8") as f:
        json.dump({"program": os.path.relpath(a.bas, REPO), "settings": settings, "routines": data}, f, indent=1)

    order = {"TIPS": 0, "check": 1, "marginal": 2, "OK": 3, "floor": 4}
    rows.sort(key=lambda r: (order[r[3]], r[4]["margin_mm"]))
    counts = {s: sum(1 for r in rows if r[3] == s) for s in order}
    lines = [f"# Move check: {os.path.basename(a.bas)}", "",
             "Generated by `check_moves.py`. **Static** check: is the centre of mass over the feet in "
             "each pose (and at 4 points between poses)? Momentum is ignored, so a fast move marked "
             "OK can still fall. Masses and the channel mapping are estimates (see README.md).", "",
             f"Settings: {settings or 'as in the program'} (DartFitted = {prog.base_vars.get('dartfitted')}). "
             f"{len(rows)} routines with moves: **{counts['TIPS']} tip over** in a held pose, "
             f"{counts['check']} only between poses (check), {counts['marginal']} marginal "
             f"(< {MARGIN_WARN_MM:.0f} mm), {counts['OK']} OK, {counts['floor']} go to the floor (not judged).", "",
             "Margin = how far the centre of mass is inside the edge of the foot (or feet) on the "
             "ground, in mm; negative = outside, so it would tip. Line = where in the program.",
             "**TIPS** = a pose the robot moves to (a keyframe) has the weight outside the feet. "
             "**check** = only a point between two poses does: straight-line blending can lift a "
             "foot before the weight has moved, which the real robot doesn't do, so look at these "
             "but don't assume they fall.", "",
             "| Routine | Result | Worst margin | At line | Frames | Time (est.) | Notes |",
             "|---|---|---|---|---|---|---|"]
    for name, n, t, status, worst, first, notes in rows:
        where = first["line"] if status in ("TIPS", "floor") else worst["line"]
        cont = [x for x in notes if x.startswith("continues into")]
        loop = any(x.startswith("stopped") for x in notes)
        unk = len(notes) - len(cont) - loop
        note = "; ".join(([f"continues into `{cont[0].split()[2]}`"] if cont else [])
                         + (["waits for a key or sensor (loops)"] if loop else [])
                         + ([f"{unk} sensor value(s) assumed"] if unk else []))
        tt = "waits" if loop else f"{t:.1f} s"
        lines.append(f"| `{name}` | {status} | {worst['margin_mm']:+.0f} mm | {where} | {n} | {tt} | {note} |")
    with open(os.path.join(HERE, "report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{len(rows)} routines: " + ", ".join(f"{counts[s]} {s}" for s in order))
    print("Wrote", os.path.relpath(os.path.join(HERE, "report.md"), REPO), "and out/moves.json")


if __name__ == "__main__":
    main()
