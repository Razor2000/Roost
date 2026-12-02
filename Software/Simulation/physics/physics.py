#!/usr/bin/env python3
"""Run library moves in a physics simulation (MuJoCo): does the robot stay up, get up, roll over?
The shared engine: the robot (--robot, or ROBOT=<folder>, else roost.json's default) brings its URDF,
move library, add-ons' weights (weights.py), joint map, standing pose and servo settings in its robot.json
(../../robots.py). What follows describes the RoboNova, the robot it was written for.

    .venv/Scripts/python.exe -I Software/Simulation/physics/physics.py forward_walk
    .venv/Scripts/python.exe -I Software/Simulation/physics/physics.py backward_standup --start back
    .venv/Scripts/python.exe -I Software/Simulation/physics/physics.py backward_standup_roll --start back --backpack
    .venv/Scripts/python.exe -I Software/Simulation/physics/physics.py bow_pose --variant gyros-head --start auto --record bow.json

--record writes the run to watch: the torso's place and turn and every joint's angle, 30 times
a second, for the robot model viewer (../urdf/urdf-viewer.html?physics=...; the Control Room's
Move library and Experiments tab open it). With it, the static balance check of the pose the
servos are told to be in at each moment, on the variant's weight (the robot's own check,
robot.json paths.balance_check), so the viewer shows both side by side. --start auto starts a
get-up lying down, as matrix.py does.

The balance check (../moves/check_moves.py) is static: centre of mass over the feet, no
momentum, and it can't follow a move on the floor. This adds what it can't see: gravity,
momentum, the floor, friction, the servos' strength and speed.

The model is ../urdf/robonova.urdf (sizes from the manual, masses ESTIMATED) on a flat floor:
- every joint is a position servo, at most 0.98 N.m (the HSR-8498HB's 10 kg.cm), moving at
  the speed roboBASIC's SPEED gives (the same rule as the balance check: 300 x speed / 15
  units a second);
- only the robot and the floor touch (its own parts pass through each other: the moves are
  written not to collide);
- --backpack adds the robot's backpack box (its robot.json physics.backpack: the RoboNova's LCD backpack, 45 g on its back plate);
- --start back / front: it starts lying on its back or front, in the move's first pose.

Prints what happened: whether it ends upright, how high its body is, and (for a roll) when
it turned over. A simulation is evidence, not proof: friction, servo stiffness and the masses
are guesses, so check a result on the real robot, held, before trusting it. Needs MuJoCo
(`uv sync --group sim`).
"""

import argparse
import csv
import importlib.util
import json
import math
import os
import re
import struct
import sys
import tempfile

import mujoco
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..")))
import robots   # noqa: E402  (Software/robots.py)
import addons   # noqa: E402  (Software/addons.py: an add-on held off the robot, proposal 0094)
sys.path.insert(0, HERE)
import weights  # noqa: E402  (a variant's weights from its add-ons, proposal 0091)

FRICTION = 0.8            # a firm mat or carpet (a robot's robot.json physics.friction: the floor it's on)
ROOT = "torso"            # the robot's root link (its URDF's: the body it's all hung from)
STANDS_MM = 120           # its root this high, upright, counts as standing (robot.json physics.stands_mm)
DT = 0.002

# The robot's specifics (use_robot; robot.json "paths", "standard_pose", "servo", "physics")
ROBOT = None
URDF = LIB = JOINT_MAP = ""
STANDARD_POSE: list = []
SERVO_TORQUE = SERVO_KP = ARMATURE = DAMPING = LOADED = 0.0
SERVO_RANGE, SERVO_CENTRE, SERVO_TOP_DEG_S = (10, 190), 100, 300.0
BACKPACK: dict = {}
FEET = ()                    # the links it stands on: its robot.json physics.feet (never guessed)
ELECTRICS: dict | None = None
SERVO_RAD_S = 5.236
MOVING_RAD_S = 0.2          # a servo turning faster than this (about 11 deg/s) counts as moving
WORKING = 0.5               # and one using more than this share of its torque as working hard


def use_robot(name=None):
    """Simulate this robot (a folder with a robot.json): its URDF, moves and servo settings.
    See Humanoid/RoboNova1/robot.json for what each setting means."""
    global ROBOT, URDF, LIB, JOINT_MAP, STANDARD_POSE, SERVO_TORQUE, SERVO_KP, ARMATURE, DAMPING
    global LOADED, SERVO_RANGE, SERVO_CENTRE, SERVO_TOP_DEG_S, BACKPACK, _MESHES, ELECTRICS, SERVO_RAD_S, FEET
    global FRICTION, ROOT, STANDS_MM
    rb = robots.robot(name)
    if ROBOT is not None and rb.name == ROBOT.name:
        return rb
    ROBOT = rb
    URDF, JOINT_MAP = rb.path("urdf"), rb.path("joint_map")
    LIB = rb.path("library") if rb.has("library") else ""     # a robot with no moves yet can still stand (a pose)
    # Only the sections in cells.ROBOT_SECTIONS: they're what the physics results are fingerprinted
    # by (Decision 0031), so reading another one here means adding it there (test_physics.py checks).
    STANDARD_POSE = list(rb.data["standard_pose"])
    sv, ph = rb.data["servo"], rb.data["physics"]
    SERVO_RANGE, SERVO_CENTRE, SERVO_TOP_DEG_S = tuple(sv["values"]), sv["centre"], sv["top_deg_s"]
    SERVO_TORQUE, SERVO_KP, ARMATURE, DAMPING, LOADED = (ph["torque_nm"], ph["kp"], ph["armature"],
                                                         ph["damping"], ph["loaded"])
    BACKPACK = ph.get("backpack", {})
    FEET = tuple(ph.get("feet") or ())
    # by kind (proposal 0082): the floor it's on, how high counts as up, and the link it's all hung from
    FRICTION, STANDS_MM = float(ph.get("friction", 0.8)), float(ph.get("stands_mm", 120))
    ROOT = root_link(URDF)
    ELECTRICS = rb.data.get("electrics")                 # the power estimates (None: no power HUD)
    SERVO_RAD_S = float(sv.get("velocity_rad_s", 5.236))
    _MESHES = None                                       # another robot's meshes
    _MODELS.clear()
    return rb


def root_link(urdf):
    """A URDF's root link: the one that's no joint's child (the RoboNova's and the humanoids' torso, a spider's body)."""
    import xml.etree.ElementTree as ET
    t = ET.parse(urdf).getroot()
    kids = {j.find("child").get("link") for j in t.findall("joint")}
    return next(lk.get("name") for lk in t.findall("link") if lk.get("name") not in kids)


def binary_stl(src, dst):
    """MuJoCo reads binary STL; the meshes are ASCII (OpenSCAD's export)."""
    v = [float(x) for x in re.findall(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", open(src).read()) for x in x]
    n = len(v) // 9
    with open(dst, "wb") as f:
        f.write(b"\0" * 80 + struct.pack("<I", n))
        for i in range(n):
            f.write(struct.pack("<3f", 0, 0, 0) + struct.pack("<9f", *v[i * 9:i * 9 + 9]) + b"\0\0")


def build_extra(variant):
    """A variant's weights (weights.py, from its add-ons): [(link, kg, point or None)] to add (negative:
    take off) against the model, whether the LCD backpack's box is drawn (robot.json physics.backpack's
    "addon" is fitted), and the links that aren't there at all (an add-on with its own link taken off:
    the dart launcher). Their shape mustn't touch the floor."""
    if ROBOT is None:
        use_robot()
    on_robot = {a.get("id") for a, s in ROBOT.fitted(variant) if not addons.off_robot(a, s)}   # held off it: no box
    return weights.weights(ROBOT, variant), BACKPACK.get("addon") in on_robot, weights.absent(ROBOT, variant)


def static_check(poses, extra):
    """The robot's static balance check (robot.json paths.balance_check: centre of mass over the
    feet, no momentum, as the move library's check) of each pose (24 servo values), on a variant's
    weight (build_extra): its figure (the check's Robot.figure: the pose standing on its stance
    sole, the soles, the area it stands on, the centre of mass, the margin in mm (+ inside the
    feet), stance and tilt), to draw beside the run. None if the robot has no balance check."""
    if ROBOT is None or not ROBOT.has("balance_check"):
        return None
    spec = importlib.util.spec_from_file_location("balance_check", ROBOT.path("balance_check"))
    cm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cm)
    robot = cm.Robot(URDF, JOINT_MAP)
    robot.set_extra(list(extra))
    seen, out = {}, []
    for raw in poses:
        key = tuple(round(v, 1) for v in raw)
        if key not in seen:
            seen[key] = robot.figure(list(key))
        out.append(seen[key])
    return out


_MESHES, _MODELS = None, {}


def build(backpack=False, friction=None, extra=(), absent=(), mass_scale=1.0):
    """The model: robot (free to move), floor, servos. extra: a variant's weight changes
    (build_extra); absent: links that aren't fitted (no contact with the floor). Returns
    (model, fresh data, joint names); models are kept for reuse."""
    global _MESHES
    friction = FRICTION if friction is None else friction
    key = (ROBOT.name if ROBOT else "", backpack, friction,
           tuple((l, kg, tuple(p) if p else None) for l, kg, p in extra), tuple(absent),
           SERVO_KP, SERVO_TORQUE, ARMATURE, DAMPING, mass_scale)
    if key in _MODELS:
        model, names = _MODELS[key]
        return model, mujoco.MjData(model), names
    if _MESHES is None:                                    # binary copies of the meshes, once
        _MESHES = tempfile.mkdtemp(prefix="robot-mj-")
        os.makedirs(os.path.join(_MESHES, "meshes"))
        mesh_dir = os.path.join(os.path.dirname(URDF), "meshes")
        for f in (os.listdir(mesh_dir) if os.path.isdir(mesh_dir) else ()):   # a block URDF has none
            if f.endswith(".stl"):
                binary_stl(os.path.join(mesh_dir, f), os.path.join(_MESHES, "meshes", f))
    tmp = _MESHES
    urdf = open(URDF, encoding="utf-8").read()
    urdf = urdf.replace("<robot ", '<robot ', 1)
    path = os.path.join(tmp, os.path.basename(URDF))
    open(path, "w", encoding="utf-8").write(urdf)
    spec = mujoco.MjSpec.from_file(path)
    spec.option.timestep = DT
    torso = spec.body(ROOT)
    torso.add_freejoint()
    for link, kg, pt in extra:                             # a variant's add-ons: mass and where it sits
        b = spec.body(link)
        m0, c0 = b.mass, np.array(b.ipos, dtype=float)
        c = c0 if pt is None else np.array(pt, dtype=float)
        b.mass = max(0.005, m0 + kg)
        b.ipos = (m0 * c0 + kg * c) / b.mass
    for g in spec.geoms:                                   # the robot touches only the floor
        g.contype, g.conaffinity = 1, 0
        g.friction = [friction, 0.005, 0.0001]
    for link in absent:                                    # not fitted in this variant: nothing to land on
        for g in spec.body(link).geoms:
            g.contype = 0
    floor = spec.worldbody.add_geom()
    floor.type = mujoco.mjtGeom.mjGEOM_PLANE
    floor.size = [3, 3, 0.1]
    floor.contype, floor.conaffinity = 0, 1
    floor.friction = [friction, 0.005, 0.0001]
    if backpack:
        g = torso.add_geom()
        g.type = mujoco.mjtGeom.mjGEOM_BOX
        g.pos, g.size, g.mass = BACKPACK["pos"], BACKPACK["half"], BACKPACK["mass"]
        g.contype, g.conaffinity = 1, 0
        g.friction = [friction, 0.005, 0.0001]
    names = [j.name for j in spec.joints if j.type == mujoco.mjtJoint.mjJNT_HINGE]
    jmap = joint_map()
    for j in spec.joints:                                  # a servo turns through its gearbox
        if j.type == mujoco.mjtJoint.mjJNT_HINGE:
            j.armature, j.damping = ARMATURE, [DAMPING, 0, 0]
            if j.name in jmap:                             # its real range: servo values 10 to 190
                _, zero, d = jmap[j.name]                  # (the URDF's +-90 deg is round the
                ends = sorted(math.radians(zero + d * (v - SERVO_CENTRE)) for v in SERVO_RANGE)   # model's zero)
                j.range = ends
                j.limited = mujoco.mjtLimited.mjLIMITED_TRUE
    for n in names:
        a = spec.add_actuator()
        a.name, a.target = n, n
        a.trntype = mujoco.mjtTrn.mjTRN_JOINT
        a.set_to_position(kp=SERVO_KP, kv=0.15)
        a.forcerange = [-SERVO_TORQUE, SERVO_TORQUE]
        a.forcelimited = True
    model = spec.compile()
    if mass_scale != 1.0:                                  # every part heavier or lighter (measure.py's estimates)
        model.body_mass[:] *= mass_scale
        model.body_inertia[:] *= mass_scale
    _MODELS[key] = (model, names)
    return model, mujoco.MjData(model), names


def joint_map():
    out = {}
    for row in csv.DictReader(open(JOINT_MAP, newline="", encoding="utf-8")):
        out[row["joint"]] = (int(row["channel"]), float(row["model_deg_at_100"]), int(row["direction"]))
    return out


def targets(raw, names, jmap):
    """Servo values (roboBASIC, 100 = centre) -> joint angles (radians) for the actuators."""
    out = []
    for n in names:
        ch, zero, d = jmap.get(n, (None, 0.0, 1))
        out.append(math.radians(zero + d * (raw[ch] - SERVO_CENTRE)) if ch is not None else 0.0)
    return np.array(out)


def quat_from_matrix(R):
    q = np.zeros(4)
    mujoco.mju_mat2Quat(q, np.asarray(R, dtype=float).flatten())
    return q


LYING = {   # torso axes (x right, y forward, z up its spine) in the world, lying along +x
    "back": [[0, 0, 1], [1, 0, 0], [0, 1, 0]],     # face up
    "front": [[0, 0, 1], [-1, 0, 0], [0, -1, 0]],  # face down
}


def lowest_point(model, data):
    """The lowest point of the robot (its meshes' corners), in the world."""
    low = 1e9
    for i in range(model.ngeom):
        if model.geom_bodyid[i] == 0:
            continue                                       # the floor
        c, h = model.geom_aabb[i][:3], model.geom_aabb[i][3:]
        R, p = data.geom_xmat[i].reshape(3, 3), data.geom_xpos[i]
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    low = min(low, (p + R @ (c + h * np.array([sx, sy, sz])))[2])
    return low


def backpack_force(model, data, geom):
    """The floor's push on the backpack now (newtons)."""
    f, out = np.zeros(6), 0.0
    for i in range(data.ncon):
        c = data.contact[i]
        if geom in (c.geom1, c.geom2):
            mujoco.mj_contactForce(model, data, i, f)
            out += abs(f[0])
    return out


def _heading(model, data):
    """Which way the body faces, degrees (+ anticlockwise from world +y, standing: its forward)."""
    R = data.xmat[model.body(ROOT).id].reshape(3, 3)
    return math.degrees(math.atan2(-R[0, 1], R[1, 1]))


def torso_axes(model, data):
    R = data.xmat[model.body(ROOT).id].reshape(3, 3)
    return R[:, 1], R[:, 2]          # its forward and its up (spine), in the world


def battery_of(variant):
    """The battery a variant has (robot.json electrics: the add-on that brings one, else the default)."""
    e = ELECTRICS or {}
    fitted = [a.get("id") for a, _ in ROBOT.fitted(variant)] if variant else []
    key = next((b for a, b in e.get("battery_addon", {}).items() if a in fitted), e.get("default_battery"))
    return key, e.get("batteries", {}).get(key)


def electrics(loads, speeds, battery):
    """Estimated power, now (robot.json electrics; see its note): each servo's amps from the share
    of its torque it's using (loads, -1..1) and its speed (speeds, rad/s); the total; the
    battery's voltage under that load; watts; how many servos are moving and working hard."""
    e, sv = ELECTRICS, ELECTRICS["servo"]

    def amps_at(v):
        stall = sv["stall_a_at_6v"] + (sv["stall_a_at_7v4"] - sv["stall_a_at_6v"]) * (v - 6.0) / 1.4
        return [sv["idle_a"] + sv["running_a"] * min(1.0, abs(w) / SERVO_RAD_S) + stall * min(1.0, abs(f))
                for f, w in zip(loads, speeds)]
    v = battery["volts"]
    for _ in range(2):                                     # the servos' current depends on the voltage, and back
        each = amps_at(v)
        total = sum(each) + e.get("electronics_a", 0.0)
        v = battery["volts"] - total * battery["ohms"]
    return {"V": round(v, 3), "A": round(total, 3), "W": round(v * total, 2), "each": [round(a, 3) for a in each],
            "moving": sum(1 for w in speeds if abs(w) > MOVING_RAD_S), "working": sum(1 for f in loads if abs(f) > WORKING)}


def start_of(name):
    """Where a move starts: a get-up lying down (backward_standup on its back, forward_standup
    on its front), everything else standing (matrix.py, and --start auto)."""
    if name.startswith("backward_standup"):
        return "back"
    if name.startswith("forward_standup"):
        return "front"
    return "stand"


MATRIX_AFTER = 1.0        # seconds simulated after a move, in the test ladder (matrix.py) and its recordings


def verdict(mv, r):
    """The test ladder's word for a run: up / FALLS (standing moves), stands / fails (get-ups),
    or how a floor move ends. mv: the library move; r: run()'s result."""
    e, rows = r["end"], r["frames"]
    if mv["name"].endswith("standup") or "standup" in mv["name"]:
        return "stands" if e["standing"] else "fails"
    if not mv["floor"]:
        tipped = min([row["upright"] for row in rows] + [e["upright"]]) < 0.5
        return "FALLS" if tipped or e["upright"] < 0.7 else "up"
    if e["standing"]:
        return "floor: ends standing"
    pos = "front" if e["facing"] < -0.6 else "back" if e["facing"] > 0.6 else "side" if e["upright"] < 0.5 else "sitting"
    return f"floor: ends on its {pos}" if pos != "sitting" else "floor: ends sitting"


def run(move, start="stand", backpack=False, settle=1.0, after=1.5, friction=None, trace=False, slow=None,
        variant=None, record=None, mass_scale=1.0):
    """Play a library move. Returns a dict: upright at the end, body height, turned over when.
    variant: a variant of the robot (its weight from its add-ons, and its backpack if fitted).
    record: samples a second to keep for watching it ("recording": the torso's position and
    quaternion (w, x, y, z) and every joint's angle); it doesn't change the run."""
    if ROBOT is None:
        use_robot()
    slow = LOADED if slow is None else slow
    lib = {m["name"]: m for m in json.load(open(LIB, encoding="utf-8"))["moves"]} if LIB else {}
    mv = lib[move] if isinstance(move, str) else {"name": "frames", "frames": move}
    extra = ()
    if variant:
        extra, has_pack, absent = build_extra(variant)
        backpack = backpack or has_pack
    else:
        absent = ()
    model, data, names = build(backpack, friction, extra, absent, mass_scale)
    bp_geom = model.ngeom - 1 if backpack else None
    press = 0.0                                            # the hardest push on the backpack (N)
    jmap = joint_map()
    qadr = [model.joint(n).qposadr[0] for n in names]
    raw = list(STANDARD_POSE)
    if start != "stand":
        for v_i, v in enumerate(mv["frames"][0]["servos"]):
            if v is not None:
                raw[v_i] = v
    q0 = targets(raw, names, jmap)
    data.qpos[qadr] = q0
    data.qpos[3:7] = quat_from_matrix(LYING[start]) if start != "stand" else [1, 0, 0, 0]
    data.qpos[2] = 0.5
    data.ctrl[:] = q0
    mujoco.mj_forward(model, data)
    data.qpos[2] -= lowest_point(model, data) - 0.001      # its lowest point 1 mm above the floor
    mujoco.mj_forward(model, data)
    for _ in range(int(settle / DT)):
        mujoco.mj_step(model, data)
    log, t = [], 0.0
    prev = raw
    y0 = float(data.xpos[model.body(ROOT).id][1])      # standing, it faces world +y
    x0 = float(data.xpos[model.body(ROOT).id][0])
    h0 = _heading(model, data)
    if not FEET:
        raise ValueError(f"{ROBOT.name if ROBOT else 'the robot'}: its robot.json's physics.feet doesn't name the links it stands on")
    feet = [model.body(n).id for n in FEET]
    floor_feet = min(float(data.xpos[i][2]) for i in feet)
    lift = 0.0
    torso = model.body(ROOT).id
    rec, hud, every, n_step = [], [], max(1, round(1 / (record * DT))) if record else 0, [0]
    told, cmds = [list(raw)], []            # the pose the servos are told to be in now; at each sample
    dofs = [model.joint(n).dofadr[0] for n in names]
    batt_key, batt = battery_of(variant) if ELECTRICS else (None, None)
    cf = np.zeros(6)

    def heads_up():
        """What the viewer's HUD shows, now: the whole robot's centre of mass, how tilted the
        body is, each part touching the floor and how hard (N), where (the contact points),
        and each servo's effort as a share of its strength (+-1 = all it has)."""
        touch, pts = {}, []
        for i in range(data.ncon):
            c = data.contact[i]
            b1, b2 = int(model.geom_bodyid[c.geom1]), int(model.geom_bodyid[c.geom2])
            if 0 not in (b1, b2):
                continue
            body = model.body(b2 if b1 == 0 else b1).name
            mujoco.mj_contactForce(model, data, i, cf)
            touch[body] = touch.get(body, 0.0) + abs(float(cf[0]))
            pts.append([round(float(c.pos[0]), 4), round(float(c.pos[1]), 4)])
        _, up = torso_axes(model, data)
        loads = [float(f) / SERVO_TORQUE for f in data.actuator_force]
        out = {"com": [round(float(v), 4) for v in data.subtree_com[torso]],
               "tilt": round(math.degrees(math.acos(max(-1.0, min(1.0, float(up[2]))))), 1),
               "touch": {k: round(v, 1) for k, v in touch.items() if v > 0.05}, "pts": pts,
               "load": [round(f, 2) for f in loads]}
        if batt:
            out["power"] = electrics(loads, [float(data.qvel[d]) for d in dofs], batt)
        return out

    def step():
        mujoco.mj_step(model, data)
        if every:
            if n_step[0] % every == 0:
                rec.append([round(float(v), 4) for v in data.xpos[torso]] + [round(float(v), 4) for v in data.xquat[torso]]
                           + [round(float(data.qpos[a]), 4) for a in qadr])
                hud.append(heads_up())
                cmds.append(told[0])
            n_step[0] += 1

    for k, f in enumerate(mv["frames"]):
        new = [p if v is None else v for p, v in zip(prev, f["servos"])]
        speed = f["speed"] or 10
        delta = max(abs(a - b) for a, b in zip(new, prev))
        move_s = max(delta / (SERVO_TOP_DEG_S * speed / 15), 0.02) * slow     # slow: x times longer than the SPEED rule
        a, b = targets(prev, names, jmap), targets(new, names, jmap)
        steps = int(move_s / DT)
        for s in range(steps + int(f.get("hold_ms", 0) / 1000 / DT)):
            frac = min(1.0, (s + 1) / steps)
            data.ctrl[:] = a + (b - a) * frac
            if every:
                told[0] = [p + (q - p) * frac for p, q in zip(prev, new)]
            step()
            if bp_geom is not None:
                press = max(press, backpack_force(model, data, bp_geom))
            lift = max(lift, min(float(data.xpos[i][2]) for i in feet) - floor_feet)
        t += move_s + f.get("hold_ms", 0) / 1000
        fwd, up = torso_axes(model, data)
        side = data.xmat[model.body(ROOT).id].reshape(3, 3)[:, 0]
        log.append({"frame": k + 1, "t": round(t, 2), "facing": round(float(fwd[2]), 2),
                    "right_side_up": round(float(side[2]), 2),
                    "upright": round(float(up[2]), 2), "height_mm": round(float(data.xpos[model.body(ROOT).id][2]) * 1000)})
        prev = new
    for _ in range(int(after / DT)):
        step()
    fwd, up = torso_axes(model, data)
    end = {"upright": round(float(up[2]), 2), "facing": round(float(fwd[2]), 2),
           "height_mm": round(float(data.xpos[model.body(ROOT).id][2]) * 1000)}
    end["standing"] = end["upright"] > 0.85 and end["height_mm"] > STANDS_MM
    end["dx_mm"] = round((float(data.xpos[model.body(ROOT).id][1]) - y0) * 1000)   # +: forward (from standing)
    end["dy_mm"] = round(-(float(data.xpos[model.body(ROOT).id][0]) - x0) * 1000)  # +: to its left
    end["dth_deg"] = round((_heading(model, data) - h0 + 180) % 360 - 180, 1)     # +: turned left
    end["move_s"] = round(t, 2)                            # the move's own time (its frames and holds)
    end["max_lift_mm"] = round(lift * 1000)                # both feet off the floor by this much at most
    end["rolled_over"] = any(row["facing"] < -0.7 for row in log)     # face down at some point
    if backpack:
        end["backpack_max_N"] = round(press, 1)
    if trace:
        for row in log:
            print("  frame {frame:2d}  t {t:5.2f} s  torso up {upright:+.2f}  facing up {facing:+.2f}  "
                  "right side up {right_side_up:+.2f}  hips {height_mm} mm".format(**row))
    out = {"move": move, "start": start, "backpack": backpack, "end": end, "frames": log}
    if every:
        out["recording"] = {"fps": round(1 / (every * DT), 3), "joints": list(names),
                            "times": [round(row["t"], 2) for row in log], "samples": rec, "hud": hud,
                            "servo_torque_Nm": SERVO_TORQUE, "mass_kg": round(float(model.body_subtreemass[torso]), 3),
                            "battery": dict(batt, key=batt_key) if batt else None,
                            "static": static_check(cmds, extra)}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("move")
    ap.add_argument("--robot", help="a robot folder with a robot.json (default: roost.json's default robot)")
    ap.add_argument("--start", choices=("stand", "back", "front", "auto"), default="stand")
    ap.add_argument("--backpack", action="store_true")
    ap.add_argument("--friction", type=float, default=None, help="the floor's (default: the robot's, else 0.8)")
    ap.add_argument("--variant", help="one of the robot's variants (its weight from its add-ons), e.g. stock or current")
    ap.add_argument("--record", help="write the run to watch to this .json file (30 samples a second), as the "
                    "test ladder runs it (matrix.py: its time after the move, and its verdict)")
    a = ap.parse_args()
    use_robot(a.robot)
    if a.start == "auto":
        a.start = start_of(a.move)
    r = run(a.move, a.start, a.backpack, friction=a.friction, trace=not a.record, variant=a.variant,
            record=30 if a.record else None, **({"after": MATRIX_AFTER} if a.record else {}))
    if a.record:
        mv = {m["name"]: m for m in json.load(open(LIB, encoding="utf-8"))["moves"]}[a.move]
        r.update(robot=ROBOT.name, variant=a.variant, verdict=verdict(mv, r), floor=mv["floor"])
        with open(a.record, "w", encoding="utf-8") as f:
            json.dump(r, f, separators=(",", ":"))
    e = r["end"]
    print(f"{a.move} from {a.start}{' with the backpack' if a.backpack else ''}: "
          f"{'STANDING' if e['standing'] else 'NOT standing'} (torso up {e['upright']:+.2f}, "
          f"facing up {e['facing']:+.2f}, hips {e['height_mm']} mm)")


if __name__ == "__main__":
    main()
