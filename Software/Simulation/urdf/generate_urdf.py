#!/usr/bin/env python3
"""Build a robot's URDF from its OpenSCAD block model: the shared engine, for any robot.

    python generate_urdf.py                       # the default robot (roost.json's)
    python generate_urdf.py --robot Humanoid/RoboNova1     # a robot folder with a robot.json
    python generate_urdf.py --skip-export         # reuse the meshes already exported
    python generate_urdf.py --total-mass 1650     # scale the estimated masses to a weighed total (grams)

Standard library only. The robot's specifics come from its robot.json (../../robots.py):
"paths.model" (the .scad), "paths.urdf" (where the URDF goes, meshes/ beside it), and "urdf"
(the link masses, colours, OpenSCAD settings for the export, extra meshes for the viewer) and
"servo" (the joints' effort and speed). It:
  1. runs OpenSCAD on the model to print the joint table (joint_list=true) and to export
     every link as an STL in its own joint frame (part="<link>", labels off); and, if the
     model has `bracket_part`, each link's brackets and the rest of it as two more meshes
     (<link>_brackets.stl, <link>_body.stl), so the URDF can give them their own colours;
  2. works out each link's centre of mass and inertia from its mesh, assuming the link's
     mass (estimates until the robot is weighed) is spread evenly through it;
  3. writes the URDF (metres, radians, kg) with a revolute joint for every servo channel;
  4. checks the result and prints a summary (total mass, centre of mass over the feet).

The model must define `part`, `labels`, `joint_list` (an ECHO "JOINT,..." table), as
Humanoid/RoboNova1/3D-Models/RoboNova-Block-Model/RoboNova.scad does. Zero pose = the model's
straight standing pose.
"""

import argparse
import math
import os
import re
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
SOFTWARE = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, SOFTWARE)
import robots   # noqa: E402  (Software/robots.py)

ROOT = robots.ROOT
DEFAULT_OPENSCAD = os.environ.get("OPENSCAD", os.path.join(ROOT, "_Not-In-Repo", "Tools", "openscad-2021.01", "openscad.com"))

# set for the robot being built (use_robot)
SPEC: dict = {}
COLOURS: dict = {}
EFFORT_NM = 0.0
VELOCITY = 0.0


def use_robot(rb):
    """Take the robot's specifics from its robot.json."""
    global SPEC, COLOURS, EFFORT_NM, VELOCITY
    SPEC = rb.data["urdf"]
    COLOURS = {k: tuple(v) for k, v in SPEC["colours"].items()}
    EFFORT_NM = rb.data["servo"]["torque_nm"]
    VELOCITY = rb.data["servo"]["velocity_rad_s"]


def link_kind(name):
    return name.split("_", 1)[1] if name[:2] in ("L_", "R_") else name


def link_colour(name):
    k = link_kind(name)
    for colour, kinds in SPEC["link_colours"].items():
        if colour != "default" and k in kinds:
            return colour
    return SPEC["link_colours"].get("default", "black")


# ---------------------------------------------------------------- OpenSCAD
def run_openscad(openscad, scad, out, defines, may_be_empty=False):
    cmd = [openscad, "-o", out]
    for k, v in defines.items():
        cmd += ["-D", f"{k}={v}"]
    cmd.append(scad)
    r = subprocess.run(cmd, capture_output=True, text=True)
    log = (r.stdout or "") + (r.stderr or "")
    if may_be_empty and "top level object is empty" in log and "ERROR" not in log:
        return log                                     # nothing to draw (a link with no brackets, say)
    if r.returncode != 0 or "ERROR" in log:
        sys.exit(f"OpenSCAD failed on {' '.join(cmd)}:\n{log}")
    return log


def read_joint_table(openscad, scad):
    with tempfile.TemporaryDirectory() as tmp:
        echo = os.path.join(tmp, "joints.echo")
        # with the export's own settings: one that changes a hand (the RoboNova's right grip) changes the joints too
        run_openscad(openscad, scad, echo, {**SPEC.get("export_defines", {}), "joint_list": "true", "servo_list": "false"})
        with open(echo, encoding="utf-8") as f:
            text = f.read()
    rows = re.findall(r'ECHO: "JOINT,([^"]*)"', text)
    header, data = rows[0].split(","), [r.split(",") for r in rows[1:]]
    if header[0] != "name":
        sys.exit("Unexpected joint table header: " + rows[0])
    joints = []
    for d in data:
        j = dict(zip(header, d))
        joints.append({
            "name": j["name"], "channel": int(j["channel"]),
            "parent": j["parent"], "child": j["child"],
            "xyz": [float(j[k]) / 1000 for k in ("x", "y", "z")],
            "axis": [float(j[k]) for k in ("axis_x", "axis_y", "axis_z")],
            "lower": math.radians(float(j["min_deg"])), "upper": math.radians(float(j["max_deg"])),
        })
    return joints


SPLIT = ("body", "brackets")     # a link's two coloured pieces (the model's bracket_part)


def export_meshes(openscad, scad, links, mesh_dir):
    os.makedirs(mesh_dir, exist_ok=True)
    common = {"labels": "false", "servo_list": "false", "xray": "false", **SPEC.get("export_defines", {})}
    split = "bracket_part" in open(scad, encoding="utf-8").read()
    for i, name in enumerate(links, 1):
        out = os.path.join(mesh_dir, name + ".stl")
        print(f"  [{i}/{len(links)}] {name}.stl" + (" (+ body, brackets)" if split else ""))
        run_openscad(openscad, scad, out, {**common, "part": f'"{name}"'})
        for piece in SPLIT:                            # an empty piece writes no file: no visual for it
            p = os.path.join(mesh_dir, f"{name}_{piece}.stl")
            if os.path.exists(p):
                os.remove(p)
            if split:
                run_openscad(openscad, scad, p, {**common, "part": f'"{name}"', "bracket_part": f'"{piece}"'}, may_be_empty=True)
    for extra in SPEC.get("viewer_meshes", []):        # more meshes for the model viewer only
        if any(n.endswith(extra.get("if_link_endswith", "")) for n in links):
            print(f"  (viewer) {extra['file']}")
            run_openscad(openscad, scad, os.path.join(mesh_dir, extra["file"]), {**common, **extra["defines"]})


# ---------------------------------------------------------------- mesh maths
def read_stl(path):
    with open(path, "rb") as f:
        data = f.read()
    tris = []
    if data[:5] == b"solid" and b"facet" in data[:512]:
        verts = [tuple(float(v) for v in m.groups())
                 for m in re.finditer(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", data)]
        tris = [verts[i:i + 3] for i in range(0, len(verts) - 2, 3)]
    else:
        n = struct.unpack_from("<I", data, 80)[0]
        for i in range(n):
            v = struct.unpack_from("<12f", data, 84 + 50 * i)
            tris.append((v[3:6], v[6:9], v[9:12]))
    return tris


def mass_properties(tris, mass_kg, scale=0.001):
    """Volume, centre of mass and inertia (about the COM) of a closed mesh of uniform density."""
    V = 0.0
    c = [0.0, 0.0, 0.0]
    C = [[0.0] * 3 for _ in range(3)]          # second moments about the origin, per unit density
    for tri in tris:
        a, b, d = ([p * scale for p in v] for v in tri)
        v = (a[0] * (b[1] * d[2] - b[2] * d[1]) - a[1] * (b[0] * d[2] - b[2] * d[0])
             + a[2] * (b[0] * d[1] - b[1] * d[0])) / 6.0
        V += v
        s = [a[i] + b[i] + d[i] for i in range(3)]
        for i in range(3):
            c[i] += v * s[i] / 4.0
            for k in range(3):
                C[i][k] += v / 20.0 * (a[i] * a[k] + b[i] * b[k] + d[i] * d[k] + s[i] * s[k])
    if V <= 0:
        raise ValueError("mesh has no volume (open or inside out)")
    com = [ci / V for ci in c]
    rho = mass_kg / V
    Ccom = [[rho * C[i][k] - mass_kg * com[i] * com[k] for k in range(3)] for i in range(3)]
    tr = Ccom[0][0] + Ccom[1][1] + Ccom[2][2]
    I = [[(tr if i == k else 0.0) - Ccom[i][k] for k in range(3)] for i in range(3)]
    return V, com, I


# ---------------------------------------------------------------- URDF
def fmt(x):
    return f"{x:.6g}"


def vec(v):
    return " ".join(fmt(x) for x in v)


def mass_key(name, links):
    """The link's key in urdf.mass_g: its kind, or a variant chosen by what else is on its side."""
    k = link_kind(name)
    var = SPEC.get("variants", {}).get(k)
    if not var:
        return k
    side = name[:2]
    for suffix, key in var.items():
        if suffix != "default" and any(n.startswith(side) and n.endswith(suffix) for n in links):
            return key
    return var["default"]


def build_urdf(links, joints, props, scad_name="", mesh_dir=""):
    robot = ET.Element("robot", name=SPEC["name"])
    robot.append(ET.Comment(
        f" Generated by Software/Simulation/urdf/generate_urdf.py from {scad_name}. "
        "Zero pose = the model's straight standing pose. Masses are estimates until weighed. "))
    for cname, rgba in COLOURS.items():
        m = ET.SubElement(robot, "material", name=cname)
        ET.SubElement(m, "color", rgba=vec(rgba))
    for name in links:
        mass, com, I = props[name]
        link = ET.SubElement(robot, "link", name=name)
        inertial = ET.SubElement(link, "inertial")
        ET.SubElement(inertial, "origin", xyz=vec(com), rpy="0 0 0")
        ET.SubElement(inertial, "mass", value=fmt(mass))
        ET.SubElement(inertial, "inertia", ixx=fmt(I[0][0]), ixy=fmt(I[0][1]), ixz=fmt(I[0][2]),
                      iyy=fmt(I[1][1]), iyz=fmt(I[1][2]), izz=fmt(I[2][2]))
        # what it looks like: its brackets and the rest in their own colours when both were
        # exported (export_meshes), else the whole link in its colour; what it touches with and
        # its mass: always the whole link
        pieces = {p: f"meshes/{name}_{p}.stl" for p in SPLIT
                  if mesh_dir and os.path.isfile(os.path.join(mesh_dir, f"{name}_{p}.stl"))}
        if len(pieces) == 2:
            looks = [(pieces["body"], link_colour(name)), (pieces["brackets"], SPEC.get("bracket_colour", "gold"))]
        elif "brackets" in pieces:
            looks = [(f"meshes/{name}.stl", SPEC.get("bracket_colour", "gold"))]
        else:
            looks = [(f"meshes/{name}.stl", link_colour(name))]
        for tag, mesh, colour in [("visual", m, c) for m, c in looks] + [("collision", f"meshes/{name}.stl", None)]:
            el = ET.SubElement(link, tag)
            ET.SubElement(el, "origin", xyz="0 0 0", rpy="0 0 0")
            geo = ET.SubElement(el, "geometry")
            ET.SubElement(geo, "mesh", filename=mesh, scale="0.001 0.001 0.001")
            if colour:
                ET.SubElement(el, "material", name=colour)
    for j in joints:
        je = ET.SubElement(robot, "joint", name=j["name"], type="revolute")
        je.append(ET.Comment(f" servo channel {j['channel']} "))
        ET.SubElement(je, "parent", link=j["parent"])
        ET.SubElement(je, "child", link=j["child"])
        ET.SubElement(je, "origin", xyz=vec(j["xyz"]), rpy="0 0 0")
        ET.SubElement(je, "axis", xyz=vec(j["axis"]))
        ET.SubElement(je, "limit", lower=fmt(j["lower"]), upper=fmt(j["upper"]),
                      effort=fmt(EFFORT_NM), velocity=fmt(VELOCITY))
        ET.SubElement(je, "dynamics", damping="0.05", friction="0.02")
    ET.indent(robot, "  ") if hasattr(ET, "indent") else None
    return ET.ElementTree(robot)


# ---------------------------------------------------------------- checks
def check(links, joints, props, mesh_dir):
    problems = []
    children = [j["child"] for j in joints]
    roots = [l for l in links if l not in children]
    if roots != ["torso"]:
        problems.append(f"expected one root link 'torso', found {roots}")
    if len(set(children)) != len(children):
        problems.append("a link has two parent joints")
    for j in joints:
        if j["parent"] not in links or j["child"] not in links:
            problems.append(f"joint {j['name']} names a missing link")
        if abs(math.sqrt(sum(a * a for a in j["axis"])) - 1) > 1e-6:
            problems.append(f"joint {j['name']} axis is not a unit vector")
    for name in links:
        if not os.path.isfile(os.path.join(mesh_dir, name + ".stl")):
            problems.append(f"missing mesh {name}.stl")
        m, _, I = props[name]
        a, b, c = I[0][0], I[1][1], I[2][2]
        det = (I[0][0] * (I[1][1] * I[2][2] - I[1][2] * I[2][1])
               - I[0][1] * (I[1][0] * I[2][2] - I[1][2] * I[2][0])
               + I[0][2] * (I[1][0] * I[2][1] - I[1][1] * I[2][0]))
        minor = I[0][0] * I[1][1] - I[0][1] * I[1][0]
        if m <= 0 or a <= 0 or minor <= 0 or det <= 0:
            problems.append(f"{name}: inertia is not positive definite")
        if a + b < c * 0.999 or a + c < b * 0.999 or b + c < a * 0.999:
            problems.append(f"{name}: inertia breaks the triangle inequality")
    return problems


def summary(links, joints, props):
    # Link origins in the robot frame at zero pose (all frames are parallel there)
    origin = {"torso": [0.0, 0.0, 0.0]}
    pending = list(joints)
    while pending:
        for j in list(pending):
            if j["parent"] in origin:
                origin[j["child"]] = [origin[j["parent"]][i] + j["xyz"][i] for i in range(3)]
                pending.remove(j)
    total = sum(props[n][0] for n in links)
    com = [sum(props[n][0] * (origin[n][i] + props[n][1][i]) for n in links) / total for i in range(3)]
    return total, com, origin


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--robot", help="a robot folder with a robot.json (default: roost.json's default robot)")
    ap.add_argument("--openscad", default=DEFAULT_OPENSCAD, help="openscad.com / openscad executable")
    ap.add_argument("--skip-export", action="store_true", help="reuse the STLs already in meshes/")
    ap.add_argument("--total-mass", type=float, help="weighed robot mass in grams: scales every link")
    a = ap.parse_args()

    rb = robots.robot(a.robot)
    use_robot(rb)
    scad, urdf = rb.path("model"), rb.path("urdf")
    out_dir = os.path.dirname(urdf)
    mesh_dir = os.path.join(out_dir, "meshes")
    print(f"{rb.name}: reading the joint table from", os.path.relpath(scad, ROOT))
    joints = read_joint_table(a.openscad, scad)
    links = ["torso"] + [j["child"] for j in joints]
    print(f"  {len(joints)} joints, {len(links)} links")

    if not a.skip_export:
        print("Exporting meshes (labels off) ...")
        export_meshes(a.openscad, scad, links, mesh_dir)

    mass_g = SPEC["mass_g"]
    est_total = sum(mass_g[mass_key(n, links)] for n in links)
    scale = a.total_mass / est_total if a.total_mass else 1.0
    props = {}
    for name in links:
        m = mass_g[mass_key(name, links)] * scale / 1000.0
        V, com, I = mass_properties(read_stl(os.path.join(mesh_dir, name + ".stl")), m)
        props[name] = (m, com, I)

    tree = build_urdf(links, joints, props, os.path.basename(scad), mesh_dir)
    tree.write(urdf, encoding="utf-8", xml_declaration=True)
    print("Wrote", os.path.relpath(urdf, ROOT))

    problems = check(links, joints, props, mesh_dir)
    ET.parse(urdf)  # re-read: must be well-formed XML
    total, com, origin = summary(links, joints, props)
    # lowest mesh point of the feet = the sole
    zs =[p[2] * 0.001 + origin[n][2] for n in links if n.endswith("_foot")
          for t in read_stl(os.path.join(mesh_dir, n + ".stl")) for p in t]
    sole_z = min(zs)
    feet_x = [origin[n][0] for n in links if n.endswith("_foot")]
    print(f"\nTotal mass {total * 1000:.0f} g ({'scaled to the weighed total' if a.total_mass else 'estimates'})")
    print(f"Centre of mass at zero pose: x {com[0] * 1000:+.1f} mm (right +), "
          f"y {com[1] * 1000:+.1f} mm (forward +), {(com[2] - sole_z) * 1000:.1f} mm above the soles")
    print(f"  ankle-roll axes at x {feet_x[0] * 1000:+.1f} / {feet_x[1] * 1000:+.1f} mm; "
          f"ankle-pitch axes at y 0")
    if problems:
        print("\nPROBLEMS:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("Checks passed: one tree from 'torso', meshes present, unit axes, valid inertias.")


if __name__ == "__main__":
    main()
