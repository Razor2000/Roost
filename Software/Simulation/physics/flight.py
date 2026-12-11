#!/usr/bin/env python3
"""A flying robot in the physics (MuJoCo): its thrusts and a simple flight controller (proposal 0083).
The shared engine for anything that flies on propellers; the robot (default Flying/Example-Quadcopter, or
--robot) brings its block model (robot.json paths.urdf, from its body drawing), its motors (the drawing's
"motor" parts, by channel, each with its spin and its motor type's thrust: the drawing's "motor_types", proposal
0119 part G) and its battery (robot.json "electrics").

    .venv/Scripts/python.exe -I Software/Simulation/physics/flight.py                       # its hover sheet
    .venv/Scripts/python.exe -I Software/Simulation/physics/flight.py --variant good --hold 0.3
    .venv/Scripts/python.exe -I Software/Simulation/physics/flight.py --variant ok --flight desk_hop

    import flight
    q = flight.Quad("Flying/Example-Quadcopter", "stock")
    q.hover()                         # weight, thrust, the throttle it hovers at, amps, minutes
    log = q.fly(lambda t: (0, 0, 0.3, 0), 12.0)    # take off from the desk to 30 cm, facing forward

**The model:** the frame is one body free to move (a free joint): what the motors don't hold up falls, and it
lands on the desk (robot.json physics.friction). Each motor is a site at its place in the drawing, pushing
along the frame's up axis (MuJoCo's motor actuator on a site), with a twist about that axis the other way to
its propeller's turn (each motor's spin, its type's yaw_mm: what turns a quadcopter), reaching a new thrust
over its type's lag_s. A motor's thrust and current against throttle are its type's curve, straight lines
between the points. A variant's add-ons weigh what weights.py says, where it says.

**The flight controller** (the job a real one's firmware does, simply): it holds a place (x, y, height) and a
heading. Height and place: a PID on each (how far off, how fast, and for height how long), giving the push it
wants; the frame tilts to point its thrust that way, never more than MAX_TILT_DEG; each tilt and the heading a
PD (a geometric controller: the turn from where it points to where it should). The mixer shares the total and
the three turns among the motors (each a push at its place, a twist by its spin), each between 0 and flat out.
Its gains are set from the model's own weight and inertia (how quickly each loop answers, BANDWIDTH), as a
real one is tuned to its frame.

**Flights** (robot.json paths.flights, a flights.json): each a list of targets the controller follows (plan()):
a target names only what it changes (x_cm, y_cm in the desk's axes as it took off, height_cm above where it rests,
heading), "s" the seconds to get there in a straight line, "hold_s" the seconds it stays. A height of 0 lands it:
its motors stop after LANDED_S on the desk. **The verdict** (verdict()): "flies", or "can't lift off", or what went
wrong: LEAVES THE BOX, TIPS, LANDS OFF, NO HEADROOM (the limits below, a desktop micro quad's).

Simulated, never flown: every number is a guess (the robot's notes say which). Propellers off on the bench
(Development/Hazard-Log.md, Q1). Needs MuJoCo (`uv sync --group sim`).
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
import block_urdf  # noqa: E402  (where each part of the drawing is)

DEFAULT = "Flying/Example-Quadcopter"
DT = 0.002                  # seconds a step (500 a second: a real flight controller runs faster still)
G = 9.81
MAX_TILT_DEG = 25.0         # the controller never asks for more tilt than this
USABLE = 0.8                # the share of the pack's capacity flown before landing (a LiPo isn't run flat)
BANDWIDTH = {"tilt": (15.0, 0.7), "height": (3.0, 0.9), "place": (1.5, 0.9)}   # each loop: (rad/s, damping)
HEIGHT_KI = 2.0             # height's integral (1/s^2 per m.s), so a wrong guess of its weight still holds
INTEGRAL_MAX = 0.2          # m.s at most in the height's integral
INTEGRATE_NEAR = 0.05       # m: the integral adds up only this close to the height
LANDED_S = 0.5              # on the desk this long after its last target, its motors stop
LAND_EARLY_S = 0.5          # and it may touch down this long before the flight's end
ON_DESK_M = 0.005           # within this of its resting height counts as on the desk
# The verdict (proposal 0083, step 4): a desktop micro quad's
BOX_CM = (120, 60, 60)      # the box it must stay in: across (x), front to back (y), high, round where it took off
MAX_SAFE_TILT_DEG = 30.0    # never tilted past this
LAND_WITHIN_CM = 3.0        # landed upright this close to where its last target sent it
HEADROOM = 2.0              # its thrust at least this many times its weight
# A robot's robot.json "flight_limits" says these (proposal 0119 part E: an example's, inherited by a robot made from
# it); the defaults above where it says none.
LIMITS = {"max_tilt_deg": MAX_TILT_DEG, "usable": USABLE, "box_cm": list(BOX_CM), "max_safe_tilt_deg": MAX_SAFE_TILT_DEG,
          "land_within_cm": LAND_WITHIN_CM, "headroom": HEADROOM}


def limits(rb):
    """Its flight limits: robot.json "flight_limits" over these defaults (LIMITS)."""
    return {**LIMITS, **(rb.data.get("flight_limits") or {})}


def motor_type(rb, b=None):
    """Its motors' type from the drawing ("motor_types", Decision 0057): {"curve", "yaw_mm"?, "lag_s"?}. Every motor
    names the same one (the flight controller treats them alike); ValueError if they don't, or one names none."""
    b = b if b is not None else jsonc.load(rb.path("body"))
    names = {p.get("motor_type") for p in b.get("parts", {}).values() if p.get("type") == "motor" and p.get("channel") is not None}
    if len(names) != 1 or None in names:
        raise ValueError(f"{rb.name}: its motors should all name one motor_type in its drawing, not {sorted(map(str, names))}")
    return b["motor_types"][names.pop()]


def _curve(rb):
    """A motor's curve: (throttles, newtons, amps) arrays, from its motor type's curve."""
    c = np.array(motor_type(rb)["curve"], dtype=float)
    return c[:, 0], c[:, 1] / 1000 * G, c[:, 2]


def motors(rb, b=None):
    """The drawing's motors: [(channel, part, (x, y, z) metres in the frame's own axes)], by channel (spins():
    which way each turns)."""
    b = b if b is not None else jsonc.load(rb.path("body"))
    pos = block_urdf.layout(b)
    out = [(p["channel"], n, tuple(pos[n])) for n, p in b.get("parts", {}).items()
           if p.get("type") == "motor" and p.get("channel") is not None]
    return sorted(out)


class Quad:
    """A flying robot (a robots.Robot's folder), one variant of it, in MuJoCo."""

    def __init__(self, name=None, variant=None, vary=None):
        """vary: the estimates scaled for one of measure.py's runs: {"mass", "friction", "power" (the thrust)}."""
        name = name or DEFAULT          # looked up when called, so a test can point it at its test robot (proposal 0099)
        self.vary = dict({"mass": 1.0, "friction": 1.0, "power": 1.0}, **(vary or {}))
        self.rb = name if isinstance(name, robots.Robot) else robots.robot(name)   # a what if's robot too
        self.variant = variant
        self.lim = limits(self.rb)
        th = motor_type(self.rb)
        b = jsonc.load(self.rb.path("body"))
        self.throttles, self.newtons, self.amps = _curve(self.rb)
        self.newtons = self.newtons * self.vary["power"]
        self.max_n = float(self.newtons[-1])
        self.yaw_m = float(th.get("yaw_mm", 6)) / 1000
        self.lag = float(th.get("lag_s", 0.03))
        self.motors = motors(self.rb)
        self.spins = [1.0 if b["parts"][part]["spin"] == "cw" else -1.0 for _, part, _ in self.motors]  # +: twists the frame anticlockwise
        self.extra = weights.weights(self.rb, variant) if variant else []
        self.model = self._build()
        self.data = mujoco.MjData(self.model)
        self.body = self.model.body(self.root).id
        self.mass = float(self.model.body_subtreemass[self.body])
        self.com = np.array(self.model.body_ipos[self.body], dtype=float)
        Ri = np.zeros(9)                                        # its inertia in the frame's own axes
        mujoco.mju_quat2Mat(Ri, self.model.body_iquat[self.body])
        Ri = Ri.reshape(3, 3)
        self.inertia = Ri @ np.diag(self.model.body_inertia[self.body]) @ Ri.T
        self.mix = np.linalg.inv(self._allocation())

    def _build(self):
        """The model: the frame free to move, its motors' thrust sites and actuators, the desk."""
        urdf = self.rb.path("urdf")
        import xml.etree.ElementTree as ET
        t = ET.parse(urdf).getroot()
        kids = {j.find("child").get("link") for j in t.findall("joint")}
        self.root = next(lk.get("name") for lk in t.findall("link") if lk.get("name") not in kids)
        spec = mujoco.MjSpec.from_file(urdf)
        spec.option.timestep = DT
        frame = spec.body(self.root)
        frame.add_freejoint()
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
        for g in spec.geoms:                                # the frame touches only the desk
            g.contype, g.conaffinity = 1, 0
            g.friction = [friction, 0.005, 0.0001]
        desk = spec.worldbody.add_geom()
        desk.type = mujoco.mjtGeom.mjGEOM_PLANE
        desk.size = [3, 3, 0.1]
        desk.contype, desk.conaffinity = 0, 1
        desk.friction = [friction, 0.005, 0.0001]
        for (ch, _, p), s in zip(self.motors, self.spins):
            site = frame.add_site()
            site.name, site.pos = f"motor{ch}", list(p)
            a = spec.add_actuator()
            a.name, a.target = f"motor{ch}", f"motor{ch}"
            a.trntype = mujoco.mjtTrn.mjTRN_SITE
            a.gear = [0, 0, 1, 0, 0, s * self.yaw_m]       # up along the frame, a twist about it
            a.dyntype = mujoco.mjtDyn.mjDYN_FILTEREXACT     # reaching a new thrust over lag_s
            a.dynprm = [self.lag] + [0] * 9
            a.gaintype = mujoco.mjtGain.mjGAIN_FIXED
            a.gainprm = [1] + [0] * 9
            a.biastype = mujoco.mjtBias.mjBIAS_NONE
            a.ctrlrange = [0, self.max_n]
            a.ctrllimited = mujoco.mjtLimited.mjLIMITED_TRUE
        return spec.compile()

    # --- the motors' curve ---
    def thrust_of(self, throttle):
        """Newtons from one motor at this throttle (0-1)."""
        return float(np.interp(throttle, self.throttles, self.newtons))

    def throttle_for(self, newtons):
        """The throttle (0-1) one motor needs for this many newtons; None past flat out."""
        return None if newtons > self.max_n + 1e-9 else float(np.interp(newtons, self.newtons, self.throttles))

    def amps_at(self, throttle):
        """Amps one motor draws at this throttle."""
        return float(np.interp(throttle, self.throttles, self.amps))

    def hover(self):
        """Its hover sheet: weight (g), all four flat out (g), thrust to weight, the throttle each motor
        hovers at (the sum of their thrusts equal to its weight; None: it can't lift off), the amps then and
        minutes on its battery (USABLE of it)."""
        n = len(self.motors)
        w = self.mass * G
        thr = self.throttle_for(w / n)
        e = self.rb.data.get("electrics", {})
        batt = e.get("batteries", {}).get(e.get("default_battery"), {})
        out = {"weight_g": round(self.mass * 1000, 1), "thrust_g": round(n * self.max_n / G * 1000, 1),
               "ratio": round(n * self.max_n / w, 2), "throttle": None if thr is None else round(thr, 3),
               "amps": None, "minutes": None}
        if thr is not None:
            amps = n * self.amps_at(thr) + float(e.get("electronics_a", 0.0))
            out["amps"] = round(amps, 2)
            if batt.get("mah"):
                out["minutes"] = round(batt["mah"] / 1000 * self.lim["usable"] / amps * 60, 1)
        return out

    # --- the state ---
    def start(self, z=None, heading_deg=0.0):
        """Put it on the desk (z None: its lowest point 1 mm above it, motors stopped) or z metres up, level,
        facing heading, its motors already holding its weight (shared so it doesn't turn; flat out if they can't)."""
        mujoco.mj_resetData(self.model, self.data)
        h = math.radians(heading_deg)
        self.data.qpos[3:7] = [math.cos(h / 2), 0, 0, math.sin(h / 2)]
        self.data.qpos[2] = 0.5
        mujoco.mj_forward(self.model, self.data)
        if z is None:
            low = min(self._lowest(), 0.5)
            self.data.qpos[2] -= low - 0.001
        else:
            self.data.qpos[2] = z
        mujoco.mj_forward(self.model, self.data)
        self._integral = 0.0
        if z is not None:
            self.set_thrusts(self.mix @ [self.mass * G, 0, 0, 0], now=True)

    def _lowest(self):
        m, d, low = self.model, self.data, 1e9
        for i in range(m.ngeom):
            if m.geom_bodyid[i] == 0:
                continue
            c, hlf = m.geom_aabb[i][:3], m.geom_aabb[i][3:]
            R, p = d.geom_xmat[i].reshape(3, 3), d.geom_xpos[i]
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        low = min(low, (p + R @ (c + hlf * np.array([sx, sy, sz])))[2])
        return low

    def set_thrusts(self, newtons, now=False):
        """Ask each motor (in channel order) for this many newtons; now: already there (no lag)."""
        f = np.clip(np.asarray(newtons, dtype=float), 0, self.max_n)
        self.data.ctrl[:] = f
        if now:
            self.data.act[:] = f
            mujoco.mj_forward(self.model, self.data)

    def pose(self):
        """(x, y, z) metres, tilt (degrees from level), heading (degrees, + anticlockwise from forward)."""
        R = self.data.xmat[self.body].reshape(3, 3)
        tilt = math.degrees(math.acos(max(-1.0, min(1.0, float(R[2, 2])))))
        heading = math.degrees(math.atan2(-R[0, 1], R[1, 1]))
        return [float(v) for v in self.data.xpos[self.body]], tilt, heading

    # --- the flight controller ---
    def _allocation(self):
        """What each motor's push gives: the total, the turn about x and about y (its place from the centre of
        mass), and the twist about z (its spin)."""
        rows = [[1.0] * len(self.motors), [], [], []]
        for (_, _, p), s in zip(self.motors, self.spins):
            rows[1].append(p[1] - self.com[1])
            rows[2].append(-(p[0] - self.com[0]))
            rows[3].append(s * self.yaw_m)
        return np.array(rows)

    def control(self, target, speed=(0.0, 0.0, 0.0)):
        """The thrusts (N, by channel) that steer it towards target (x, y, z, heading degrees), moving at
        speed (m/s: the target's own, so it keeps up with a climb instead of trailing it)."""
        d, m = self.data, self.mass
        p, v = np.array(d.qpos[0:3]), np.array(d.qvel[0:3])
        w = np.array(d.qvel[3:6])                              # its turning, in its own axes
        R = d.xmat[self.body].reshape(3, 3)
        x, y, z, heading = target
        e = p - np.array([x, y, z], dtype=float)
        v = v - np.array(speed, dtype=float)
        wn, zeta = BANDWIDTH["height"]
        if abs(e[2]) < INTEGRATE_NEAR:                         # only near the height: no wind-up on a climb
            self._integral = float(np.clip(self._integral + e[2] * DT, -INTEGRAL_MAX, INTEGRAL_MAX))
        az = -wn * wn * e[2] - 2 * zeta * wn * v[2] - HEIGHT_KI * self._integral
        wn, zeta = BANDWIDTH["place"]
        axy = -wn * wn * e[:2] - 2 * zeta * wn * v[:2]
        most = (G + az) * math.tan(math.radians(self.lim["max_tilt_deg"]))
        n = float(np.linalg.norm(axy))
        if n > most > 0:
            axy *= most / n
        F = m * np.array([axy[0], axy[1], G + az])
        b3 = F / max(1e-9, float(np.linalg.norm(F)))
        h = math.radians(heading)
        c = np.array([-math.sin(h), math.cos(h), 0.0])
        b1 = np.cross(c, b3)
        b1 /= max(1e-9, float(np.linalg.norm(b1)))
        Rd = np.column_stack([b1, np.cross(b3, b1), b3])
        E = 0.5 * (Rd.T @ R - R.T @ Rd)
        eR = np.array([E[2, 1], E[0, 2], E[1, 0]])
        wn, zeta = BANDWIDTH["tilt"]
        tau = self.inertia @ (-wn * wn * eR - 2 * zeta * wn * w)
        total = float(F @ R[:, 2])
        return np.clip(self.mix @ np.array([total, *tau]), 0, self.max_n)

    def fly(self, target, seconds, start=True, every=0.1):
        """Fly for this long, the controller following target(t) -> (x, y, z, heading). start: from the desk.
        A log row every `every` seconds: t, x, y, z, tilt, heading, each motor's throttle, amps."""
        if start:
            self.start()
        log, each = [], max(1, round(every / DT))
        for i in range(int(round(seconds / DT))):
            t = i * DT
            now, nxt = target(t), target(t + DT)
            f = self.control(now, [(b - a) / DT for a, b in zip(now[:3], nxt[:3])])
            self.set_thrusts(f)
            mujoco.mj_step(self.model, self.data)
            if i % each == 0:
                (x, y, z), tilt, hd = self.pose()
                thr = [self.throttle_for(float(a)) or 1.0 for a in self.data.act]
                amps = sum(self.amps_at(a) for a in thr)
                log.append({"t": round(t, 3), "x": x, "y": y, "z": z, "tilt": tilt, "heading": hd,
                            "throttle": [round(a, 3) for a in thr], "amps": round(amps, 2)})
        return log

    def rest_z(self):
        """The frame's height resting on the desk (its lowest point 1 mm above it)."""
        self.start()
        return float(self.data.xpos[self.body][2])

    def fly_flight(self, flight, after=1.0, every=0.1):
        """Fly a flight (flights.json: its targets) from the desk, then `after` seconds more. Landing (a height
        of 0): once on the desk for LANDED_S its motors stop. Returns {"log", "track"}: the log as fly()'s, and
        what the verdict needs: its extremes (x, y, height above resting), the most tilt, where and how it ended."""
        rest = self.rest_z()
        target, seconds = plan(flight["targets"], rest)
        each, log = max(1, round(every / DT)), []
        lo, hi, most_tilt, down_for, stopped = [1e9] * 3, [-1e9] * 3, 0.0, 0.0, False
        for i in range(int(round((seconds + after) / DT))):
            t = i * DT
            now, nxt = target(t), target(t + DT)
            if stopped:
                self.set_thrusts([0.0] * len(self.motors))
            else:
                self.set_thrusts(self.control(now, [(b - a) / DT for a, b in zip(now[:3], nxt[:3])]))
            mujoco.mj_step(self.model, self.data)
            (x, y, z), tilt, hd = self.pose()
            for k, v in enumerate((x, y, z - rest)):
                lo[k], hi[k] = min(lo[k], v), max(hi[k], v)
            most_tilt = max(most_tilt, tilt)
            if now[2] <= rest + 1e-6 and t >= seconds - LAND_EARLY_S and z - rest < ON_DESK_M:
                down_for += DT
                stopped = stopped or down_for >= LANDED_S
            else:
                down_for = 0.0
            if i % each == 0:
                thr = [self.throttle_for(float(a)) or 1.0 for a in self.data.act]
                log.append({"t": round(t, 3), "x": x, "y": y, "z": z, "tilt": tilt, "heading": hd,
                            "throttle": [round(a, 3) for a in thr],
                            "amps": round(sum(self.amps_at(a) for a in thr), 2)})
        (x, y, z), tilt, hd = self.pose()
        sent = target(seconds)
        return {"log": log, "track": {"low": lo, "high": hi, "most_tilt": most_tilt, "stopped": stopped,
                                      "end": {"x": x, "y": y, "height": z - rest, "tilt": tilt, "heading": hd},
                                      "sent": {"x": sent[0], "y": sent[1]}}}


def plan(targets, rest=0.0, height=0.0):
    """A flight's targets (flights.json) as target(t) -> (x, y, z, heading) and its length in seconds: each target
    moves what it names in a straight line over its "s", then stays for its "hold_s". z: rest + height_cm. height:
    where it starts above rest (metres: a profile move's from hovering), else on the desk."""
    keys = (("x_cm", 0.01), ("y_cm", 0.01), ("height_cm", 0.01), ("heading", 1.0))
    cur, t, legs = [0.0, 0.0, float(height), 0.0], 0.0, []
    for tg in targets:
        bad = set(tg) - {k for k, _ in keys} - {"s", "hold_s"}
        if bad:
            raise ValueError(f"a flight target has {', '.join(sorted(bad))}: only x_cm, y_cm, height_cm, heading, s, hold_s")
        new = [tg[k] * f if k in tg else c for (k, f), c in zip(keys, cur)]
        s = float(tg.get("s", 0.0))
        if s > 0:
            legs.append((t, t + s, list(cur), new))
            t += s
        cur = new
        hold = float(tg.get("hold_s", 0.0))
        if hold > 0:
            legs.append((t, t + hold, list(cur), list(cur)))
            t += hold
    end = list(cur)

    def target(at):
        for a, b, p0, p1 in legs:
            if at < b:
                f = max(0.0, (at - a) / (b - a))
                v = [p + (q - p) * f for p, q in zip(p0, p1)]
                return (v[0], v[1], rest + v[2], v[3])
        return (end[0], end[1], rest + end[2], end[3])
    return target, t


def verdict(hover, track=None, lim=None):
    """The check's word for a flight (step 4): "can't lift off" (its hover sheet: no throttle holds its weight),
    else "flies" or what went wrong, each with why: LEAVES THE BOX (outside BOX_CM round where it took off),
    TIPS (past MAX_SAFE_TILT_DEG), LANDS OFF (not upright on the desk within LAND_WITHIN_CM of where it was
    sent, or its motors never stopped), NO HEADROOM (its thrust under HEADROOM times its weight).
    lim: its flight limits (limits(rb)), else the defaults. Returns {"word", "why": [...]}."""
    lim = lim or LIMITS
    if hover["throttle"] is None:
        return {"word": "can't lift off", "why": [f"{hover['thrust_g']} g of thrust for {hover['weight_g']} g"]}
    why, words = [], []
    w, d, h = lim["box_cm"]
    lo, hi = track["low"], track["high"]
    if lo[0] < -w / 200 or hi[0] > w / 200 or lo[1] < -d / 200 or hi[1] > d / 200 or hi[2] > h / 100:
        words.append("LEAVES THE BOX")
        why.append(f"x {lo[0] * 100:.1f} to {hi[0] * 100:.1f} cm, y {lo[1] * 100:.1f} to {hi[1] * 100:.1f} cm, "
                   f"up to {hi[2] * 100:.1f} cm (the box: {w} x {d} x {h} cm)")
    if track["most_tilt"] > lim["max_safe_tilt_deg"]:
        words.append("TIPS")
        why.append(f"tilted {track['most_tilt']:.0f} degrees")
    e, m = track["end"], track["sent"]
    off = math.hypot(e["x"] - m["x"], e["y"] - m["y"])
    if off > lim["land_within_cm"] / 100 or e["tilt"] > 10 or e["height"] > ON_DESK_M or not track["stopped"]:
        words.append("LANDS OFF")
        why.append(f"{off * 100:.1f} cm from where it was sent, tilted {e['tilt']:.0f} degrees, "
                   f"{e['height'] * 1000:.0f} mm up, motors {'stopped' if track['stopped'] else 'still running'}")
    if hover["ratio"] < lim["headroom"]:
        words.append("NO HEADROOM")
        why.append(f"thrust {hover['ratio']} times its weight (wanted {lim['headroom']}), "
                   f"hovering at {hover['throttle'] * 100:.0f} %")
    return {"word": ", ".join(words) if words else "flies", "why": why}


def flights(rb):
    """A flying robot's flights (robot.json paths.flights), by name."""
    return {f["name"]: f for f in jsonc.load(rb.path("flights"))["flights"]} if rb.has("flights") else {}


def check(name=None, variant=None, flight=None):
    """One cell of the move check for a flying robot: a variant's hover sheet and one flight's verdict and track."""
    name = name or DEFAULT          # looked up when called, so a test can point it at its test robot (proposal 0099)
    q = Quad(name, variant)
    h = q.hover()
    if h["throttle"] is None:
        return {"hover": h, "verdict": verdict(h, lim=q.lim), "track": None}
    fl = flight if isinstance(flight, dict) else flights(q.rb)[flight]
    run = q.fly_flight(fl)
    return {"hover": h, "verdict": verdict(h, run["track"], q.lim), "track": run["track"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--robot", default=DEFAULT, help=f"a flying robot's folder (default: {DEFAULT})")
    ap.add_argument("--variant", help="one of its variants (its add-ons' weights)")
    ap.add_argument("--hold", type=float, help="take off and hold this height (m) for 10 s, and say how well")
    ap.add_argument("--flight", help="fly one of its flights (robot.json paths.flights) and give the check's verdict")
    a = ap.parse_args()
    q = Quad(a.robot, a.variant)
    h = q.hover()
    print(f"{q.rb.name} ({a.variant or 'its model'}): {h['weight_g']} g, {h['thrust_g']} g of thrust flat out "
          f"({h['ratio']} times its weight)")
    if a.flight:
        c = check(a.robot, a.variant, a.flight)
        print(f"  {a.flight}: {c['verdict']['word']}" + "".join(f"\n    {w}" for w in c["verdict"]["why"]))
    if h["throttle"] is None:
        print("  can't lift off")
        return
    print(f"  hovers at {h['throttle'] * 100:.0f} % throttle, {h['amps']} A, about {h['minutes']} minutes")
    if a.hold:
        log = q.fly(lambda t: (0, 0, min(a.hold, 0.016 + (a.hold - 0.016) * t / 1.5), 0), 12.5)
        held = [r for r in log if r["t"] >= 2.5]
        print(f"  held {a.hold * 100:.0f} cm: within {max(abs(r['z'] - a.hold) for r in held) * 100:.1f} cm, "
              f"tilted at most {max(r['tilt'] for r in held):.1f} degrees")


if __name__ == "__main__":
    main()
