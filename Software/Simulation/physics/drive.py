#!/usr/bin/env python3
"""A wheeled robot in the physics (MuJoCo): its wheels, its steering and its drive motor (proposal 0084).
The shared engine for anything that drives on wheels; the robot (default Car/Example-Car, or --robot) brings
its block model (robot.json paths.urdf, from its body drawing: each wheel a cylinder on its own joint), its
drive (its drawing's numbers: the wheels' radius_mm, the drive motor's top_speed_m_s and torque_nm, the steering
servo's speed_deg_s and steer_kp; proposal 0119 part G) and the floor it's on (physics.friction).

    .venv/Scripts/python.exe -I Software/Simulation/physics/drive.py                  # its numbers, a full-lock circle
    .venv/Scripts/python.exe -I Software/Simulation/physics/drive.py --variant ok

    import drive
    c = drive.Car("Car/Example-Car", "stock")
    c.numbers()                      # wheelbase, track, lock, the turning circle the bicycle-model sum gives
    log = c.run(lambda t: (0.2, 30), 8.0)      # 0.2 m/s at 30 degrees of lock (+: to its left) for 8 s

**The model:** the chassis free to move (a free joint), on its wheels on the floor. From the drawing: a wheel
hung from a "motor" part is driven, one hung from a servo is steered by it (the servo turning the axle it's on).
**The drive motor** turns its wheels through an open differential (a tendon: the average of their speeds, its
torque shared between them), a speed actuator: it turns them as fast as it's asked, up to the motor's
top_speed_m_s, with at most its torque_nm at the axle. **The steering servo** a position actuator (its steer_kp),
its target moving at its speed_deg_s, within its drawn range_deg (the lock). The other wheels roll freely.
A plain friction contact: no tyre slip curve, no suspension, no slopes (proposal 0070 adds them).

**Drives** (robot.json paths.drives, a drives.json): each a list of steps, each a speed (speed_cm_s, + forward;
"top" its top speed) and a steering angle (steer_deg, + to its left; kept from the step before if not named),
held for s seconds or until it has gone cm along its path. A speed of 0 brakes: the motor holds its wheels still.
**The verdict** (verdict()): "drives", or TIPS, or PROFILE OFF (its full-lock circle or its stop against its
mapper's profile), with every step's measures (how far, how much it turned, its circle, its stopping distance).

Simulated, never driven: every number is a guess (the robot's notes say which). Needs MuJoCo
(`uv sync --group sim`).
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
sys.path.insert(0, HERE)
import weights  # noqa: E402  (a variant's weights from its add-ons, proposal 0091)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "urdf")))
import block_urdf  # noqa: E402  (where each part of the drawing is, and the links' names)

DEFAULT = "Car/Example-Car"
DT = 0.001                  # seconds a step (a small car's wheels need short steps)
ROLL_DAMPING = 2e-5         # N.m per rad/s: a free wheel's bearing
DRIVE_SLIP = 2.0            # rad/s short of its target speed at which the drive motor gives all its torque
# (a robot's robot.json "physics" "roll_damping" and "drive_slip" say these: proposal 0119 part E)
# The verdict (proposal 0084, step 3)
UPRIGHT = 0.7               # its up axis's z under this: off its wheels (about 45 degrees)
PROFILE_SHARE = 0.25        # a full-lock circle this share off the profile's turns: the profile is wrong


def parts(rb, b=None):
    """From the drawing: its wheels {part: (link name, hub (x, y, z) metres, "driven" | "steered" | "free")}, its
    steering servos {part: (joint name, (low, high) degrees)}, and the chassis (the root part's link name)."""
    b = b if b is not None else jsonc.load(rb.path("body"))
    ps, root = b.get("parts", {}), None
    pos = block_urdf.layout(b)
    for n, p in ps.items():
        if p.get("type") == "body":
            root = n
    wheels, steers = {}, {}
    for n, p in ps.items():
        if p.get("type") != "wheel":
            continue
        q = ps.get(p.get("parent"), {})
        how = "driven" if q.get("type") == "motor" else "steered" if q.get("type") == "servo" else "free"
        wheels[n] = (block_urdf._name(n), tuple(pos[n]), how)
        if how == "steered":
            steers[p["parent"]] = (block_urdf._name(p["parent"]), tuple(q.get("range_deg", (-30, 30))))
    return wheels, steers, block_urdf._name(root)


def drive_numbers(rb, b=None):
    """Its drive's numbers from the drawing (Decision 0057): {"radius_m", "top", "torque", "steer_kp", "steer_rate"}:
    the driven wheels' radius, the motor that drives them, the servo that steers (its speed and gain, else 300
    degrees a second and 2.0). ValueError if the drawing has no driven wheel or its numbers are missing."""
    b = b if b is not None else jsonc.load(rb.path("body"))
    ps = b.get("parts", {})
    driven = [p for p in ps.values() if p.get("type") == "wheel" and ps.get(p.get("parent"), {}).get("type") == "motor"]
    if not driven:
        raise ValueError(f"{rb.name}: its drawing has no wheel on a motor (nothing drives it)")
    motor, wheel = ps[driven[0]["parent"]], driven[0]
    steer = next((ps[p["parent"]] for p in ps.values() if p.get("type") == "wheel"
                  and ps.get(p.get("parent"), {}).get("type") == "servo"), {})
    missing = [k for k, d in (("radius_mm", wheel), ("top_speed_m_s", motor), ("torque_nm", motor)) if k not in d]
    if missing:
        raise ValueError(f"{rb.name}: its drawing's drive needs {', '.join(missing)} (on its driven wheel and its motor)")
    return {"radius_m": float(wheel["radius_mm"]) / 1000, "top": float(motor["top_speed_m_s"]), "torque": float(motor["torque_nm"]),
            "steer_kp": float(steer.get("steer_kp", 2.0)), "steer_rate": float(steer.get("speed_deg_s", 300))}


class Car:
    """A wheeled robot (a robots.Robot's folder), one variant of it, in MuJoCo."""

    def __init__(self, name=None, variant=None, vary=None):
        """vary: the estimates scaled for one of measure.py's runs: {"mass", "friction", "power" (the motor's torque)}."""
        name = name or DEFAULT          # looked up when called, so a test can point it at its test robot (proposal 0099)
        self.vary = dict({"mass": 1.0, "friction": 1.0, "power": 1.0}, **(vary or {}))
        self.rb = name if isinstance(name, robots.Robot) else robots.robot(name)   # a what if's robot too
        self.variant = variant
        dr = drive_numbers(self.rb)
        self.radius, self.top = dr["radius_m"], dr["top"]
        self.torque = dr["torque"] * self.vary["power"]
        self.steer_kp, self.steer_rate = dr["steer_kp"], dr["steer_rate"]
        self.wheels, self.steers, self.root = parts(self.rb)
        self.extra = weights.weights(self.rb, variant) if variant else []
        self.model = self._build()
        self.data = mujoco.MjData(self.model)
        self.body = self.model.body(self.root).id
        self.mass = float(self.model.body_subtreemass[self.body])
        self._steer_now = 0.0

    def _build(self):
        spec = mujoco.MjSpec.from_file(self.rb.path("urdf"))
        spec.option.timestep = DT
        chassis = spec.body(self.root)
        chassis.add_freejoint()
        for link, kg, pt in self.extra:                     # a variant's add-ons: mass and where it sits
            b = spec.body(link)
            m0, c0 = b.mass, np.array(b.ipos, dtype=float)
            c = c0 if pt is None else np.array(pt, dtype=float)
            b.mass = max(0.002, m0 + kg)
            b.ipos = (m0 * c0 + kg * c) / b.mass
        friction = float(self.rb.data.get("physics", {}).get("friction", 0.5)) * self.vary["friction"]
        for b in spec.bodies:                               # heavier or lighter (measure.py)
            if self.vary["mass"] != 1.0 and b.name != "world":
                b.mass *= self.vary["mass"]
                b.inertia = [x * self.vary["mass"] for x in b.inertia]
        for g in spec.geoms:                                # the car touches only the floor
            g.contype, g.conaffinity = 1, 0
            g.friction = [friction, 0.005, 0.0001]
        floor = spec.worldbody.add_geom()
        floor.type = mujoco.mjtGeom.mjGEOM_PLANE
        floor.size = [5, 5, 0.1]
        floor.contype, floor.conaffinity = 0, 1
        floor.friction = [friction, 0.005, 0.0001]
        for link, _, _ in self.wheels.values():
            spec.joint(link).damping = [float(self.rb.data.get("physics", {}).get("roll_damping", ROLL_DAMPING)), 0, 0]
        driven = [link for link, _, how in self.wheels.values() if how == "driven"]
        if driven:
            t = spec.add_tendon()
            t.name = "drive"
            for link in driven:
                t.wrap_joint(link, 1.0 / len(driven))      # the average of their speeds: an open differential
            a = spec.add_actuator()
            a.name, a.target = "drive", "drive"
            a.trntype = mujoco.mjtTrn.mjTRN_TENDON
            a.set_to_velocity(kv=self.torque / float(self.rb.data.get("physics", {}).get("drive_slip", DRIVE_SLIP)))
            a.forcerange = [-self.torque, self.torque]
            a.forcelimited = mujoco.mjtLimited.mjLIMITED_TRUE
        for joint, (lo, hi) in self.steers.values():
            j = spec.joint(joint)
            j.range = [math.radians(lo), math.radians(hi)]
            j.limited = mujoco.mjtLimited.mjLIMITED_TRUE
            a = spec.add_actuator()
            a.name, a.target = joint, joint
            a.trntype = mujoco.mjtTrn.mjTRN_JOINT
            a.set_to_position(kp=self.steer_kp, kv=0.02)
        return spec.compile()

    # --- what the drawing says ---
    def numbers(self):
        """Its wheelbase and track (mm, from the drawing), its lock (degrees), and the turning circle the
        bicycle-model sum gives at full lock: the radius its back axle's middle turns on (mm), wheelbase / tan(lock)."""
        back = [p for _, p, how in self.wheels.values() if how != "steered"]
        front = [p for _, p, how in self.wheels.values() if how == "steered"]
        by = sum(p[1] for p in back) / len(back)
        fy = sum(p[1] for p in front) / len(front)
        base = fy - by
        track = max(p[0] for p in back) - min(p[0] for p in back)
        lock = min(min(abs(lo), abs(hi)) for _, (lo, hi) in self.steers.values())
        return {"wheelbase_mm": round(base * 1000, 1), "track_mm": round(track * 1000, 1), "lock_deg": lock,
                "circle_mm": round(base / math.tan(math.radians(lock)) * 1000, 1), "mass_g": round(self.mass * 1000, 1)}

    def back_axle(self):
        """The middle of its back axle, now, in the world (x, y)."""
        back = [np.array(p) for _, p, how in self.wheels.values() if how != "steered"]
        mid = sum(back) / len(back)
        R = self.data.xmat[self.body].reshape(3, 3)
        w = self.data.xpos[self.body] + R @ mid
        return float(w[0]), float(w[1])

    # --- the state ---
    def start(self, settle=0.5):
        """On its wheels on the floor, facing forward (+y), standing still for settle seconds."""
        mujoco.mj_resetData(self.model, self.data)
        self.data.qpos[2] = 0.5
        mujoco.mj_forward(self.model, self.data)
        low = 1e9
        for i in range(self.model.ngeom):
            if self.model.geom_bodyid[i] == 0:
                continue
            c, h = self.model.geom_aabb[i][:3], self.model.geom_aabb[i][3:]
            R, p = self.data.geom_xmat[i].reshape(3, 3), self.data.geom_xpos[i]
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        low = min(low, (p + R @ (c + h * np.array([sx, sy, sz])))[2])
        self.data.qpos[2] -= low - 0.001
        mujoco.mj_forward(self.model, self.data)
        self._steer_now = 0.0
        for _ in range(int(settle / DT)):
            mujoco.mj_step(self.model, self.data)

    def pose(self):
        """(x, y) metres, heading (degrees, + anticlockwise from forward), how upright (its up axis's z), speed (m/s)."""
        R = self.data.xmat[self.body].reshape(3, 3)
        heading = math.degrees(math.atan2(-R[0, 1], R[1, 1]))
        v = self.data.qvel[0:3]
        speed = float(v[0] * R[0, 1] + v[1] * R[1, 1])      # along its forward axis
        return float(self.data.xpos[self.body][0]), float(self.data.xpos[self.body][1]), heading, float(R[2, 2]), speed

    def command(self, speed, steer_deg):
        """Ask for this speed (m/s, + forward, within its top speed) and this lock (degrees, + to its left)."""
        if "drive" in [self.model.actuator(i).name for i in range(self.model.nu)]:
            self.data.ctrl[self.model.actuator("drive").id] = max(-self.top, min(self.top, speed)) / self.radius
        step = self.steer_rate * DT
        self._steer_now += max(-step, min(step, steer_deg - self._steer_now))
        for joint, (lo, hi) in self.steers.values():
            self.data.ctrl[self.model.actuator(joint).id] = math.radians(max(lo, min(hi, self._steer_now)))

    def run(self, plan, seconds, start=True, every=0.05):
        """Drive for this long: plan(t) -> (speed m/s, steering degrees). A log row every `every` seconds:
        t, x, y, heading, upright, speed, and the back axle's middle (ax, ay)."""
        if start:
            self.start()
        log, each = [], max(1, round(every / DT))
        for i in range(int(round(seconds / DT))):
            self.command(*plan(i * DT))
            mujoco.mj_step(self.model, self.data)
            if i % each == 0:
                x, y, hd, up, v = self.pose()
                ax, ay = self.back_axle()
                log.append({"t": round(i * DT, 3), "x": x, "y": y, "heading": hd, "upright": up, "speed": v,
                            "ax": ax, "ay": ay})
        return log


    def run_drive(self, drive_, after=1.0):
        """Drive one of its drives (drives.json: its steps) from standing, then `after` seconds more (the last
        step's speed and steering held). Returns {"steps": [each step's measures], "upright": the least upright it
        was, "track": the chassis's centre every 0.05 s}. A step's measures: "cm" how far it went along its path,
        "turned" degrees, "circle_cm" the circle its centre was on (a step that turned 90 degrees or more), and
        after moving, a step at speed 0: "stop_cm", how far it went before standing still."""
        self.start()
        out, least, track = [], 1.0, []
        steer, every = 0.0, max(1, round(0.05 / DT))
        steps = list(drive_["steps"])
        for k, st in enumerate(steps + [None]):
            if st is None:                                  # after the drive: hold the last step
                st = dict(steps[-1], s=after)
                st.pop("cm", None)
            bad = set(st) - {"speed_cm_s", "steer_deg", "s", "cm"}
            if bad or ("s" in st) == ("cm" in st):
                raise ValueError(f"a drive step needs s or cm (one of them) and only speed_cm_s, steer_deg: {st}")
            sp = st.get("speed_cm_s", 0)
            speed = self.top if sp == "top" else -self.top if sp == "-top" else float(sp) / 100
            steer = float(st.get("steer_deg", steer))
            _, _, h_was, _, v0 = self.pose()
            gone, t, still_at, pts, i, turned = 0.0, 0.0, None, [], 0, 0.0
            while (t < st["s"]) if "s" in st else (gone < st["cm"] / 100 and t < 60):
                self.command(speed, steer)
                mujoco.mj_step(self.model, self.data)
                x, y, h, up, v = self.pose()
                turned += (h - h_was + 180) % 360 - 180            # added up as it goes: a circle is 360
                h_was = h
                gone += abs(v) * DT
                t += DT
                least = min(least, up)
                if still_at is None and speed == 0 and abs(v) < 0.002 and abs(v0) > 0.01:
                    still_at = gone
                if i % every == 0:
                    pts.append((x, y))
                    track.append([round(x, 4), round(y, 4)])
                i += 1
            if k == len(steps):
                break
            m = {"cm": round(gone * 100, 1), "turned": round(turned, 1)}
            if len(pts) > 10 and steer and t >= 1:
                arc = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
                _, _, r = circle(pts)
                if arc / max(r, 1e-6) >= math.radians(90):
                    m["circle_cm"] = round(r * 100, 1)
            if speed == 0 and abs(v0) > 0.01:
                m["stop_cm"] = round((still_at if still_at is not None else gone) * 100, 1)
            out.append(m)
        return {"steps": out, "upright": round(least, 3), "track": track}


def profile_numbers(rb):
    """What its mapper's profile (robot.json paths.profile) says: the circle its turning moves imply (cm, the
    radius of a move's arc: its chord over twice the sine of half its turn), and its stopping distance (stop_m, cm)."""
    p = jsonc.load(rb.path("profile")) if rb.has("profile") else {}
    radii = []
    for mv in p.get("moves", {}).values():
        th = math.radians(abs(mv.get("dth", 0)))
        chord = math.hypot(mv.get("dx", 0), mv.get("dy", 0))
        if mv.get("role") == "turn" and th > 0 and chord > 0:
            radii.append(chord / (2 * math.sin(th / 2)))
    return {"circle_cm": round(sum(radii) / len(radii) * 100, 1) if radii else None,
            "stop_cm": round(p["stop_m"] * 100, 1) if "stop_m" in p else None}


def verdict(run, prof):
    """The check's word for a drive (proposal 0084 step 3): "drives", or what went wrong: TIPS (off its wheels:
    its up axis under UPRIGHT), PROFILE OFF (its mapper's profile says otherwise: a full-lock circle more than
    PROFILE_SHARE from the profile's, or a stop longer than its stop_m, which would take it too near a drop).
    Returns {"word", "why": [...], "measures": [...]}: every step's measures beside the profile's."""
    words, why = [], []
    if run["upright"] < UPRIGHT:
        words.append("TIPS")
        why.append(f"its up axis down to {run['upright']:.2f}")
    for m in run["steps"]:
        if "circle_cm" in m and prof.get("circle_cm"):
            off = m["circle_cm"] / prof["circle_cm"] - 1
            why.append(f"a circle of {m['circle_cm']} cm (the profile's turns: {prof['circle_cm']} cm)")
            if abs(off) > PROFILE_SHARE:
                words.append("PROFILE OFF")
        if "stop_cm" in m:
            why.append(f"stops in {m['stop_cm']} cm (the profile's stop_m: {prof.get('stop_cm')} cm)")
            if prof.get("stop_cm") is None or m["stop_cm"] > prof["stop_cm"]:
                words.append("PROFILE OFF")
    words = list(dict.fromkeys(words))
    return {"word": ", ".join(words) if words else "drives", "why": why, "measures": run["steps"]}


def drives(rb):
    """A wheeled robot's drives (robot.json paths.drives), by name."""
    return {d["name"]: d for d in jsonc.load(rb.path("drives"))["drives"]} if rb.has("drives") else {}


def check(name=None, variant=None, drive_=None):
    """One cell of the move check for a wheeled robot: a drive on a variant, its verdict and measures."""
    name = name or DEFAULT          # looked up when called, so a test can point it at its test robot (proposal 0099)
    c = Car(name, variant)
    d = drive_ if isinstance(drive_, dict) else drives(c.rb)[drive_]
    run = c.run_drive(d)
    return {"verdict": verdict(run, profile_numbers(c.rb)), "numbers": c.numbers(), "upright": run["upright"]}


def circle(points):
    """The circle through these (x, y) points, least squares: (centre x, centre y, radius)."""
    p = np.array(points, dtype=float)
    A = np.column_stack([2 * p[:, 0], 2 * p[:, 1], np.ones(len(p))])
    b = (p ** 2).sum(axis=1)
    cx, cy, c = np.linalg.lstsq(A, b, rcond=None)[0]
    return float(cx), float(cy), float(math.sqrt(c + cx * cx + cy * cy))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--robot", default=DEFAULT, help=f"a wheeled robot's folder (default: {DEFAULT})")
    ap.add_argument("--variant", help="one of its variants (its add-ons' weights)")
    ap.add_argument("--drive", help="drive one of its drives (robot.json paths.drives) and give the check's verdict")
    a = ap.parse_args()
    if a.drive:
        v = check(a.robot, a.variant, a.drive)["verdict"]
        print(f"{a.drive}: {v['word']}" + "".join(f"\n  {w}" for w in v["why"]) + "".join(
            f"\n  step {i + 1}: {m}" for i, m in enumerate(v["measures"])))
        return
    c = Car(a.robot, a.variant)
    n = c.numbers()
    print(f"{c.rb.name} ({a.variant or 'its model'}): {n['mass_g']} g, wheelbase {n['wheelbase_mm']} mm, "
          f"track {n['track_mm']} mm, lock {n['lock_deg']} degrees: a circle of {n['circle_mm']} mm by the sum")
    log = c.run(lambda t: (0.15, n["lock_deg"]), 10.0)
    _, _, r = circle([(row["ax"], row["ay"]) for row in log if row["t"] >= 2.0])
    print(f"  at full lock, 0.15 m/s: its back axle's middle on a circle of {r * 1000:.0f} mm")


if __name__ == "__main__":
    main()
