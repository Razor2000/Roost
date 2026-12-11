#!/usr/bin/env python3
"""An arm in the physics (MuJoCo): its base clamped to a desk, its servos, its moves as they are (proposal 0085).
The shared engine for any arm; the robot (default Arm/Example-Arm, or --robot) brings its block model (robot.json
paths.urdf, from its body drawing: upright at zero), its moves (paths.arm_moves, the arm engine's: degrees from the
zero pose, ../../Arm/arm_moves.py), its joints' limits and speed (robot.json "arm") and its servos ("physics").

    .venv/Scripts/python.exe -I Software/Simulation/physics/arm_physics.py                     # every move, no payload
    .venv/Scripts/python.exe -I Software/Simulation/physics/arm_physics.py pick_place --variant ok

    import arm_physics
    a = arm_physics.Arm("Arm/Example-Arm", "stock")
    r = a.run_move("pick_place", payload_g=50)     # the most each servo gave, what touched the desk, whether it held
    arm_physics.check("Arm/Example-Arm", "stock", "pick_place")   # the verdict, at each payload

**The model:** the base fixed (clamped) with its underside on the desk top, which the rest of the arm can hit.
Each joint a position servo (physics.joints: the most torque it gives, torque_nm, and its stiffness: all of it at
STIFF_RAD off target), within the arm's joint limits; a frame's joints move together at the arm's feed rate (arm.
gcode.feed_deg_min), the joints a frame leaves out holding, then a pause (PAUSE_S). The arm doesn't collide with
itself (proposal 0023). **A payload** (physics.payloads_g) is a mass at the gripper's tip, carried in a move that
says "carries": from the frame that closes the gripper after opening it until it opens again; **held** while the
grip's friction (twice grip_friction times the squeeze: the gripper servo's torque over jaw_mm) is more than its
weight and swing.

**The verdict** (verdict()): "holds" (every servo under torque_margin of its torque, only the gripper touching
the desk), "carries <g> g" for a carrying move (the heaviest of its payloads it does all that with, holding it), or
what went wrong, for the lightest payload it fails at: OVER TORQUE (which joint), HITS THE DESK (which part),
DROPS IT. Simulated, never run on an arm. Needs MuJoCo (`uv sync --group sim`).
"""

import argparse
import math
import os
import sys

import mujoco
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..")))
import jsonc    # noqa: E402  (Software/jsonc.py)
import robots   # noqa: E402  (Software/robots.py)
import body     # noqa: E402  (Software/body.py: the drawing, its gripper's tip)
sys.path.insert(0, HERE)
import weights  # noqa: E402  (a variant's weights from its add-ons, proposal 0091)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "Arm")))
import arm_moves  # noqa: E402  (the arm engine: poses, start poses)

DEFAULT = "Arm/Example-Arm"
DT = 0.002
STIFF_RAD = 0.05            # a servo gives all its torque this far (about 3 degrees) off its target
PAUSE_S = 0.3               # after each frame, as the arm engine's timing has it
TIP_MM = 40                 # the payload sits this far up the gripper from its joint (between the jaws), where its
#                             drawing's gripper has no "tip_mm" (proposal 0119 part E)


class Arm:
    """An arm (a robots.Robot's folder), one variant of it, in MuJoCo, clamped to a desk."""

    def __init__(self, name=None, variant=None):
        self.rb = robots.robot(name or DEFAULT)   # looked up when called, so a test can point it at its test robot (proposal 0099)
        self.variant = variant
        self.arm = arm_moves.arm_of(self.rb)   # limits from its drawing, G-code from its controller (Decision 0057)
        self.ph = self.rb.data["physics"]
        self.lib = jsonc.load(self.rb.path("arm_moves"))
        self.extra = weights.weights(self.rb, variant) if variant else []
        grip = next((p for p in body.parts(body.load(self.rb) or {}).values() if p.get("axis") == "grips"), {})
        self.tip_m = float(grip.get("tip_mm", TIP_MM)) / 1000
        self.model = self._build()
        self.data = mujoco.MjData(self.model)
        self.joints = [self.model.actuator(i).name for i in range(self.model.nu)]
        self.torque = np.array([float(self.ph["joints"][j]["torque_nm"]) for j in self.joints])
        self.grip_body = self.model.body("gripper").id if "gripper" in self.joints else None
        self.grip_mass = float(self.model.body_mass[self.grip_body]) if self.grip_body is not None else 0.0
        self.grip_ipos = np.array(self.model.body_ipos[self.grip_body]) if self.grip_body is not None else None
        self.tip = self.model.site("tip").id if self.grip_body is not None else None

    def _build(self):
        spec = mujoco.MjSpec.from_file(self.rb.path("urdf"))
        spec.option.timestep = DT
        for link, kg, pt in self.extra:                     # a variant's add-ons: mass and where it sits
            b = spec.body(link)
            m0, c0 = b.mass, np.array(b.ipos, dtype=float)
            c = c0 if pt is None else np.array(pt, dtype=float)
            b.mass = max(0.002, m0 + kg)
            b.ipos = (m0 * c0 + kg * c) / b.mass
        friction = float(self.ph.get("friction", 0.5))
        m0 = spec.compile()
        d0 = mujoco.MjData(m0)
        mujoco.mj_forward(m0, d0)
        import xml.etree.ElementTree as ET                  # the root link: clamped (no free joint)
        t = ET.parse(self.rb.path("urdf")).getroot()
        kids = {j.find("child").get("link") for j in t.findall("joint")}
        root = next(lk.get("name") for lk in t.findall("link") if lk.get("name") not in kids)
        names = [m0.body(i).name for i in range(m0.nbody)]
        base_id = names.index(root) if root in names else 0  # fixed to the world, MuJoCo may merge it in
        low = min(float(d0.geom_xpos[i][2] - np.abs(d0.geom_xmat[i].reshape(3, 3) @ m0.geom_aabb[i][3:]).max())
                  for i in range(m0.ngeom) if m0.geom_bodyid[i] == base_id)
        for g in spec.geoms:                                # the arm touches only the desk
            g.contype, g.conaffinity = 1, 0
            g.friction = [friction, 0.005, 0.0001]
        for g in (spec.body(root).geoms if root in names else spec.worldbody.geoms):
            g.contype = 0                                   # the base sits on it
        desk = spec.worldbody.add_geom()
        desk.name = "desk"
        desk.type = mujoco.mjtGeom.mjGEOM_PLANE
        desk.size = [2, 2, 0.1]
        desk.pos = [0, 0, low]
        desk.contype, desk.conaffinity = 0, 1
        desk.friction = [friction, 0.005, 0.0001]
        limits = {j["name"]: (j["min_deg"], j["max_deg"]) for j in self.arm["joints"]}
        for name, js in self.ph["joints"].items():
            j = spec.joint(name)
            if name in limits:
                j.range = [math.radians(limits[name][0]), math.radians(limits[name][1])]
                j.limited = mujoco.mjtLimited.mjLIMITED_TRUE
            j.armature, j.damping = 0.002, [0.02, 0, 0]
            a = spec.add_actuator()
            a.name, a.target = name, name
            a.trntype = mujoco.mjtTrn.mjTRN_JOINT
            t = float(js["torque_nm"])
            a.set_to_position(kp=t / STIFF_RAD, kv=t / STIFF_RAD * 0.05)
            a.forcerange = [-t, t]
            a.forcelimited = mujoco.mjtLimited.mjLIMITED_TRUE
        if "gripper" in self.ph["joints"]:
            s = spec.body("gripper").add_site()
            s.name, s.pos = "tip", [0, 0, self.tip_m]
        self.desk_z = low
        return spec.compile()

    # --- the payload ---
    def hold(self, kg):
        """Put kg in the gripper (at its tip), or take it out (0)."""
        if self.grip_body is None:
            return
        m = self.grip_mass + kg
        self.model.body_mass[self.grip_body] = m
        self.model.body_ipos[self.grip_body] = (self.grip_mass * self.grip_ipos + kg * np.array([0, 0, self.tip_m])) / m

    def grip_n(self):
        """The most the grip holds (newtons): friction on two jaws, squeezed by the gripper servo's torque over its jaws."""
        squeeze = float(self.ph["joints"]["gripper"]["torque_nm"]) / (float(self.ph.get("jaw_mm", 40)) / 1000)
        return 2 * float(self.ph.get("grip_friction", 0.5)) * squeeze

    # --- moves ---
    def _targets(self, pose):
        return np.array([math.radians(pose.get(j, 0.0)) if j != "gripper" else 0.0 for j in self.joints])

    def set_pose(self, pose):
        """Stand still in this pose (degrees by joint), the servos holding it."""
        mujoco.mj_resetData(self.model, self.data)
        q = self._targets(pose)
        for j, v in zip(self.joints, q):
            self.data.qpos[self.model.joint(j).qposadr[0]] = v
        self.data.ctrl[:] = q
        mujoco.mj_forward(self.model, self.data)

    def run_move(self, move, payload_g=0, settle=0.5):
        """Play a move (its name in the arm's moves, or the move itself) from where it starts. Returns {"load": the
        most of its torque each servo gave (share, by joint), "touched": parts other than the gripper that touched
        the desk, "held": whether it kept the payload, "need_n" the most the grip needed, "grip_n" what it gives}."""
        mv = move if isinstance(move, dict) else next(m for m in self.lib["moves"] if m["name"] == move)
        start = arm_moves.start_pose(self.arm, self.lib, mv)
        self.hold(0)
        self.set_pose(start)
        for _ in range(int(settle / DT)):
            mujoco.mj_step(self.model, self.data)
        speed = math.radians(float(self.arm["gcode"]["feed_deg_min"]) / 60)
        load = np.zeros(len(self.joints))
        touched, need, held_ok = set(), 0.0, True
        carrying, opened = False, False
        before = start
        kg = payload_g / 1000
        tip_v = None
        for pose in arm_moves.poses(self.arm, mv, start):
            g = pose.get("gripper", 0.0)
            if mv.get("carries") and kg:
                if g > 50:
                    opened, carrying = True, False
                elif opened and g <= 50 and not carrying:
                    carrying = True
                self.hold(kg if carrying else 0)
            a, b = self._targets(before), self._targets(pose)
            move_s = max(float(np.max(np.abs(b - a))) / speed, DT)
            n = int(move_s / DT)
            for i in range(n + int(PAUSE_S / DT)):
                self.data.ctrl[:] = a + (b - a) * min(1.0, (i + 1) / n)
                mujoco.mj_step(self.model, self.data)
                load = np.maximum(load, np.abs(self.data.actuator_force) / self.torque)
                for c in range(self.data.ncon):
                    con = self.data.contact[c]
                    for gid in (con.geom1, con.geom2):
                        part = self.model.body(self.model.geom_bodyid[gid]).name
                        if self.model.geom_bodyid[gid] != 0 and part != "gripper":
                            touched.add(part)
                if self.tip is not None:                        # the tip's speed and acceleration, step to step
                    pos = np.array(self.data.site_xpos[self.tip])
                    v = (pos - tip_v[0]) / DT if tip_v is not None else np.zeros(3)
                    acc = (v - tip_v[1]) / DT if tip_v is not None else np.zeros(3)
                    tip_v = (pos, v)
                    if carrying:
                        f = kg * float(np.linalg.norm(np.array([0, 0, 9.81]) + acc))
                        need = max(need, f)
            before = pose
        grip = self.grip_n() if self.grip_body is not None else 0.0
        held_ok = need <= grip
        self.hold(0)
        return {"load": {j: round(float(x), 3) for j, x in zip(self.joints, load)}, "touched": sorted(touched),
                "held": held_ok, "need_n": round(need, 3), "grip_n": round(grip, 3)}


def verdict(runs, margin):
    """The check's word for a move (step 3) from its runs, {payload g: run_move()}: "holds", or "carries <g> g" for
    a carrying move, or what went wrong at the lightest payload it fails at: OVER TORQUE, HITS THE DESK, DROPS IT.
    Returns {"word", "why": [...]}."""
    ok, why = [], []
    for g in sorted(runs):
        r = runs[g]
        words = []
        over = [j for j, x in r["load"].items() if x > margin]
        if over:
            words.append("OVER TORQUE")
            why.append(f"{g} g: " + ", ".join(f"{j} at {round(100 * r['load'][j])} %" for j in over) + f" of its torque (over {round(100 * margin)} %)")
        if r["touched"]:
            words.append("HITS THE DESK")
            why.append(f"{g} g: " + ", ".join(r["touched"]) + " touched the desk")
        if not r["held"]:
            words.append("DROPS IT")
            why.append(f"{g} g: needed {r['need_n']} N of grip, it gives {r['grip_n']} N")
        if words:
            word = ", ".join(words) + (f" at {g} g" if len(runs) > 1 else "")
            return {"word": word + (f" (carries {ok[-1]} g)" if ok else ""), "why": why}
        ok.append(g)
    if len(runs) > 1:
        return {"word": f"carries {max(ok)} g", "why": why}
    return {"word": "holds", "why": why}


def check(name=None, variant=None, move=None):
    """One cell of the move check for an arm: a move on a variant, at each payload if it carries."""
    name = name or DEFAULT          # looked up when called, so a test can point it at its test robot (proposal 0099)
    a = Arm(name, variant)
    mv = move if isinstance(move, dict) else next(m for m in a.lib["moves"] if m["name"] == move)
    loads = [float(g) for g in a.ph.get("payloads_g", [0])] if mv.get("carries") else [0.0]
    runs = {int(g): a.run_move(mv, g) for g in loads}
    v = verdict(runs, float(a.ph.get("torque_margin", 0.8)))
    return {"verdict": v, "runs": runs}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("moves", nargs="*", help="its moves (default: every one)")
    ap.add_argument("--robot", default=DEFAULT, help=f"an arm's folder (default: {DEFAULT})")
    ap.add_argument("--variant", help="one of its variants (its add-ons' weights)")
    a = ap.parse_args()
    lib = jsonc.load(robots.robot(a.robot).path("arm_moves"))["moves"]
    for mv in lib:
        if a.moves and mv["name"] not in a.moves:
            continue
        c = check(a.robot, a.variant, mv)
        print(f"{mv['name']:16s} {c['verdict']['word']}" + "".join(f"\n    {w}" for w in c["verdict"]["why"]))
        for g, r in c["runs"].items():
            print(f"    {g} g: most torque " + ", ".join(f"{j} {round(100 * x)} %" for j, x in r["load"].items()))


if __name__ == "__main__":
    main()
