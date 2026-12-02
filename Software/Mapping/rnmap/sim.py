"""2D arena and simulated RoboNova for developing the mapper before the robot walks.

The simulated robot speaks the same report lines as the real one will (Mission/Mapping.md):
    S <sensor> <half-angle deg> <min cm> <max cm>   once, at the start: what the sensor is
    M <move>          a library move finished          B      it bumped into something (didn't move)
    H <degrees>       heading from a compass or IMU    R <angle deg> <cm>   a distance reading
    D                 done, ready for the next move     (cm = -1: nothing in range)
Angles: degrees, counter-clockwise; R angles are relative to the robot's front.

Truth: the robot's real pose, which the mapper never sees. Each run draws a floor (how far
the steps and turns really go compared with the nominal odometry) and per-move noise.
"""

import json
import math
import os
import random
from typing import Any

ROBOT_RADIUS = 0.09        # m: about 170 mm across the shoulders (model)
TALL = 0.40                # m: an obstacle without a height blocks robots and sensors, as before heights
INF = float("inf")


def seg_point_dist(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


class Arena:
    def __init__(self, d):
        """d = the arena's JSON, already loaded (arenas/*.json).

        Heights (metres, all optional): "wall_height" for every wall or "wall_heights" one per
        wall; "box_heights" one per box (default TALL: as before heights, everything blocks);
        a zone of kind "bridge" is a deck in the air from its "clear_m" (the gap under it) to its
        "height"; a "cables" zone is a low obstacle ("height", default 1.5 cm) that a robot
        steps over if its profile's step_m is higher. The map and score stay flat (walls and
        boxes); heights decide what blocks a robot (collides) and what a sensor sees (raycast)."""
        self.name = d["name"]
        self.walls = [tuple(w) for w in d["walls"]]
        # edges that are drops (a desk's: proposal 0084): a robot can't cross one (it falls), and no sensor
        # sees one (nothing to bounce off), so they're in neither segs nor bands
        self.drops = [tuple(s) for s in d.get("drops", [])]
        self.boxes = [tuple(b) for b in d["boxes"]]
        self.start = tuple(d["start"])                   # x, y, heading (deg)
        self.map_bounds = tuple(d["map_bounds"])         # x0, y0, x1, y1
        self.explore_bounds = tuple(d["explore_bounds"])
        self.interior = tuple(d["interior"])             # area scored for coverage
        self.segs = list(self.walls)
        for x, y, w, h in self.boxes:
            self.segs += [(x, y, x + w, y), (x + w, y, x + w, y + h),
                          (x + w, y + h, x, y + h), (x, y + h, x, y)]
        # every segment with its height band (bottom, top)
        wh = d.get("wall_heights") or [d.get("wall_height", TALL)] * len(self.walls)
        bh = d.get("box_heights") or [TALL] * len(self.boxes)
        self.bands = [(w, 0.0, h) for w, h in zip(self.walls, wh)]
        for (x, y, w, h), top in zip(self.boxes, bh):
            self.bands += [(s, 0.0, top) for s in rect_segs(x, y, w, h)]
        for z in d.get("zones", []):
            x, y, w, h = z["rect"]
            if z.get("kind") == "bridge":
                top = z.get("height", 0.30)
                self.bands += [(s, z.get("clear_m", top - 0.04), top) for s in rect_segs(x, y, w, h)]
            elif z.get("kind") == "cables":
                self.bands += [(s, 0.0, z.get("height", 0.015)) for s in rect_segs(x, y, w, h)]
        self.has_heights = any(k in d for k in ("wall_height", "wall_heights", "box_heights")) or any(
            z.get("kind") in ("bridge", "cables") for z in d.get("zones", []))

    def raycast(self, x, y, a, max_r, z=None, spread=0.0):
        """Distance along direction a (rad) to the nearest segment, or None. z: the sensor's
        height; then only what's at that height is seen (None: everything, as before). spread:
        the beam's half-angle up and down (degrees): a sonar's cone also sees lower and higher
        things further away (at distance t, from z - t tan(spread) to z + t tan(spread))."""
        ca, sa = math.cos(a), math.sin(a)
        best = None
        tv = math.tan(math.radians(spread))
        segs = [(s, -INF, INF) for s in self.segs] if z is None else self.bands
        for (x1, y1, x2, y2), lo, hi in segs:
            ex, ey = x2 - x1, y2 - y1
            den = ca * ey - sa * ex
            if abs(den) < 1e-12:
                continue
            t = ((x1 - x) * ey - (y1 - y) * ex) / den          # along the ray
            u = ((x1 - x) * sa - (y1 - y) * ca) / den          # along the segment
            if t > 1e-6 and 0 <= u <= 1 and (best is None or t < best):
                if z is not None and not (lo <= z + t * tv and hi >= z - t * tv):
                    continue                                    # above or below the beam
                best = t
        return best if best is not None and best <= max_r else None

    def collides(self, x, y, r=ROBOT_RADIUS, z0=0.0, z1=INF, step=0.0):
        """Would a robot of radius r, from height z0 to z1, touch anything here? Things lower
        than step (from the floor) it steps over. Without heights: everything, as before."""
        if z1 == INF and not step:
            return any(seg_point_dist(x, y, *s) < r for s in self.segs)
        return any(seg_point_dist(x, y, *s) < r for s, lo, hi in self.bands
                   if lo < z1 and hi > z0 and not (lo == 0.0 and hi <= step))

    def falls(self, x, y, r=ROBOT_RADIUS, fx=None, fy=None):
        """Would a robot of radius r here be over a drop: touching one, or (from fx, fy) gone across one?"""
        if any(seg_point_dist(x, y, *s) < r for s in self.drops):
            return True
        return fx is not None and any(_cross(fx, fy, x, y, *s) for s in self.drops)

    def blocker(self, x, y, r, z0, z1, step=0.0):
        """The height band of what it would touch (for reports), or None."""
        for s, lo, hi in self.bands:
            if lo < z1 and hi > z0 and not (lo == 0.0 and hi <= step) and seg_point_dist(x, y, *s) < r:
                return lo, hi
        return None

    def in_box(self, x, y):
        return any(bx <= x <= bx + bw and by <= y <= by + bh for bx, by, bw, bh in self.boxes)


# The sensor models are shared, keyed by the part (Software/sensors.json, proposal 0091): found beside
# this package in the repository (Software/), or one folder up in the page's Python (/app/).
_HERE = os.path.dirname(os.path.abspath(__file__))
_MODELS_AT = next(p for p in (os.path.join(_HERE, "..", "..", "sensors.json"), os.path.join(_HERE, "..", "sensors.json"))
                  if os.path.isfile(p))
with open(_MODELS_AT, encoding="utf-8") as _f:
    MODELS: dict[str, Any] = json.load(_f)


# Position fixes from outside the robot (Mission/Positioning.md): how often (every n moves)
# and how accurate; "heading" = the system gives heading too (degrees).
FIXES: dict[str, dict[str, Any] | None] = {"none": None, **{
    k: {f: v[f] for f in ("sigma", "every", "heading")} for k, v in MODELS["fixes"].items()}}
HEADING: dict[str, dict[str, Any] | None] = {"none": None, **{
    k: {f: v[f] for f in ("sigma", "bias", "drift")} for k, v in MODELS["headings"].items()}}


def kits_of_fit(fit):
    """A fit's sensors as the simulator's kits: one per add-on, part and height, the main one first,
    their angles together and their scan times added (two sonars fired in turn). A fit with no
    sensor feels its way (touch)."""
    kits: list[dict[str, Any]] = []
    for s in fit["sensors"]:
        same = next((k for k in kits if (k["addon"], k["part"], k["height"]) == (s["addon"], s["part"], s["height_m"])), None)
        if same:
            same["pans"] = same["pans"] + list(s["pans_deg"])
            same["scan_s"] += s["scan_s"]
            continue
        if s["type"] == "none":
            kits.append({"type": "none", "addon": s["addon"], "part": s["part"], "height": None, "pans": [], "scan_s": 0.0})
            continue
        kits.append({**{k: s[k] for k in ("type", "half", "min", "max", "sigma", "rel")}, "pans": list(s["pans_deg"]),
                     "scan_s": s["scan_s"], "height": s["height_m"], "addon": s["addon"], "part": s["part"]})
    return kits or [{"type": "none", "addon": None, "part": None, "height": None, "pans": [], "scan_s": 0.0}]


def _cross(ax, ay, bx, by, x1, y1, x2, y2):
    """Does the segment from (ax, ay) to (bx, by) cross the one from (x1, y1) to (x2, y2)?"""
    def side(px, py, qx, qy, rx, ry):
        return (qx - px) * (ry - py) - (qy - py) * (rx - px)
    return (side(x1, y1, x2, y2, ax, ay) * side(x1, y1, x2, y2, bx, by) < 0
            and side(ax, ay, bx, by, x1, y1) * side(ax, ay, bx, by, x2, y2) < 0)


def rect_segs(x, y, w, h):
    return [(x, y, x + w, y), (x + w, y, x + w, y + h), (x + w, y + h, x, y + h), (x, y + h, x, y)]


class SimRobot:
    def __init__(self, arena, profile, fit, seed=1, max_moves=400):
        """fit: a variant's fit (rnmap/fit.py: its sensors, heading, position fix and the robot's own moves)."""
        self.arena = arena
        self.profile = profile
        self.odo = profile.moves
        self.radius = profile.radius
        self.kits = kits_of_fit(fit)
        self.fix = FIXES[fit.get("fix") or "none"]
        self.heading = HEADING[fit.get("heading") or "none"]
        self.variant, self.body = profile.variant(fit.get("moves"))
        self.kit = "touch" if self.kits[0]["type"] == "none" else "fit"
        self.sensor = self.kits[0]
        self.air = False                         # a flying robot between takeoff and land
        self.fell = False                        # went over one of the arena's drops: the run ends there
        self.rng = random.Random(seed)
        self.max_moves = max_moves
        self.moves = 0
        x, y, h = arena.start
        self.x, self.y, self.th = x, y, math.radians(h)
        # this run's floor: how the real steps and turns compare with the nominal odometry
        b = self.body
        self.walk_scale = self.rng.uniform(1 - b["walk_spread"], 1 + b["walk_spread"])
        self.turn_scale = self.rng.uniform(1 - b["turn_spread"], 1 + b["turn_spread"])
        self.curve = math.radians(self.rng.gauss(0, b["curve_deg"]))   # walks veer a little, same way
        self.h_bias = math.radians(self.rng.uniform(-1, 1) * (self.heading or {}).get("bias", 0))
        self.h_drift = 0.0
        self.time_s = 0.0
        self.path = [(self.x, self.y)]

    def header(self):
        out = []
        for n in range(len(self.kits), 0, -1):   # extra sensors first ("S2"): "S" ends the header
            q = self.kits[n - 1]
            if q["type"] == "none":
                out.append("S touch 0 0 0")
            else:
                out.append(f"{'S' if n == 1 else f'S{n}'} {q['type']} {q['half']} "
                           f"{round(q['min'] * 100)} {round(q['max'] * 100)}")
        return out

    def execute(self, move):
        o, rng = self.odo[move], self.rng
        walk = abs(o["dx"]) + abs(o["dy"]) > 0
        if o["role"] in ("rest", "recover", "takeoff", "land"):   # stays where it is
            walk = False
        self.moves += 1
        sag = 1 - self.body["sag"] * min(1.0, self.moves / self.max_moves)   # battery running down
        dx = o["dx"] * self.walk_scale * sag + rng.gauss(0, o["sx"])
        dy = o["dy"] * self.walk_scale * sag + rng.gauss(0, o["sx"])
        dth = math.radians(o["dth"] * self.turn_scale + rng.gauss(0, o["sth"]))
        if walk:
            dth += self.curve
        nx = self.x + dx * math.cos(self.th) - dy * math.sin(self.th)
        ny = self.y + dx * math.sin(self.th) + dy * math.cos(self.th)
        lines = [f"M {move}"]
        if o["role"] == "takeoff":
            self.air = True
        elif o["role"] == "land":
            self.air = False
        base = self.profile.flight if self.air else 0.0
        step = max(self.profile.step, o.get("clears_m", 0.0))   # a jump clears more than a step
        if not self.air and self.arena.falls(nx, ny, self.radius, self.x, self.y):
            self.x, self.y, self.fell = nx, ny, True
            lines.append("F")                    # over a drop: it's down, and stays down
        elif self.arena.collides(nx, ny, self.radius, base, base + self.profile.height, step):
            lines.append("B")                    # blocked: it bumps and stays put
        else:
            self.x, self.y = nx, ny
            self.th += dth
        self.time_s += o["time_s"]
        self.path.append((self.x, self.y))
        lines += self.sense()
        lines.append("D")
        return lines

    def sense(self):
        out, rng = [], self.rng
        f = self.fix
        if f and self.moves % f["every"] == 0:               # a position fix from outside
            x = self.x + rng.gauss(0, f["sigma"])
            y = self.y + rng.gauss(0, f["sigma"])
            line = f"L {x * 100:.1f} {y * 100:.1f} {f['sigma'] * 100:.1f}"
            if f["heading"] is not None:
                line += f" {math.degrees(self.th) + rng.gauss(0, f['heading']):.1f} {f['heading']:.1f}"
            out.append(line)
        if self.heading:
            self.h_drift += math.radians(rng.gauss(0, self.heading["drift"]))
            h = self.th + self.h_bias + self.h_drift + math.radians(rng.gauss(0, self.heading["sigma"]))
            out.append(f"H {math.degrees(h):.1f}")
        if self.sensor["type"] == "none":
            return out
        for n, s in enumerate(self.kits):        # readings: "R" from the main sensor, "Q" from an extra one
            sz = s["height"]
            z = None if sz is None else sz + (self.profile.flight if self.air else 0.0)
            self.time_s += s["scan_s"]
            for pan in s["pans"]:                # a pan servo's stops, or one fixed sensor or zone per angle
                a = self.th + math.radians(pan)
                if s["type"] == "cone":          # nearest thing anywhere in the beam
                    ds = [self.arena.raycast(self.x, self.y, a + math.radians(k), s["max"], z, s["half"])
                          for k in range(-s["half"], s["half"] + 1, 2)]
                    ds = [d for d in ds if d is not None]
                    d = min(ds) if ds else None
                else:
                    d = self.arena.raycast(self.x, self.y, a, s["max"], z)
                if d is not None:
                    d = max(d + rng.gauss(0, s["sigma"] + s["rel"] * d), s["min"])   # too close reads as the minimum
                out.append(f"{'R' if n == 0 else 'Q'} {pan:g} {round(d * 100) if d is not None else -1}")
        return out

