#!/usr/bin/env python3
"""Design a hexapod's move library from its model: the shared gait maker (proposal 0082, step 4).

    .venv/Scripts/python.exe -I Software/Simulation/moves/hexapod_moves.py --robot Hexapod/Example-Spider
    .venv/Scripts/python.exe -I Software/Simulation/moves/hexapod_moves.py --robot Hexapod/Example-Spider --check

A hexapod needs a few moves before anything else works. This writes them for any six-legged robot
drawn on the hexapod outline (its parts "front right hip", "middle left knee", "back right foot", ...),
from its block model (block_urdf.model: where each joint is, how it turns, the ball under each foot) and
its joint map (where 100 puts each joint), into its move library (robot.json "paths": "library"), in
the library's format: frames of servo values with a roboBASIC SPEED. Every move is the project's own.

Each foot is placed where a frame wants it by solving its leg's three joints (hip, knee, ankle) against
the model itself (a few Newton steps on its kinematics), not with a flat-leg formula: a spider's legs
are drawn bent in plan, so they aren't flat. Each frame's feet that are down make its support polygon
(support.py), and the centre of mass's shadow (the model's links, posed) must be at least its gait's min_margin_mm
inside it: the move's "check" says the worst. The moves:

    standard_pose               stand, the robot.json standard_pose
    sit                         the body lowered onto the desk, the feet where they stand
    forward_walk, backward_walk a tripod gait: three feet down (front and back of one side, the middle of
                                the other) while the other three swing, two steps of STEP_MM
    left_turn, right_turn       the tripod gait turning on the spot, TURN_DEG
    wave_walk                   one leg at a time (five feet always down), then the body pushed forward:
                                the slowest, steadiest gait, a step of STEP_MM

--check runs every move in the physics once (../physics/physics.py) and prints what it says; the move
check across the variants (matrix.py) is scheduled, never run from here (Decision 0019).

Standard library only, except --check (MuJoCo).
"""

import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOFTWARE = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, SOFTWARE, os.path.join(SOFTWARE, "Simulation", "urdf"), os.path.join(SOFTWARE, "Simulation", "physics")]
import body          # noqa: E402  (Software/body.py)
import block_urdf    # noqa: E402  (the block model)
import robots        # noqa: E402  (Software/robots.py)
import support       # noqa: E402  (the support polygon)
import weights       # noqa: E402  (what each variant can do)

CENTRE = 100
STEP_MM = 30.0       # a step's length
LIFT_MM = 20.0       # a foot's lift when it swings
TURN_DEG = 12.0      # a tripod turn
SIT_MM = 30.0        # how far the body comes down to sit
SPREAD_MM = 30.0     # standing, each front foot this far ahead of its hip, each back foot this far behind (a wider polygon)
SPEED = 6            # roboBASIC SPEED for most frames
MIN_MARGIN_MM = 10.0  # the centre of mass at least this far inside the feet that are down
# A robot's robot.json "gait" says these (proposal 0119 part E: an example's, inherited by a robot made from it); the
# defaults above where it says none.
GAIT = {"step_mm": STEP_MM, "lift_mm": LIFT_MM, "turn_deg": TURN_DEG, "sit_mm": SIT_MM, "spread_mm": SPREAD_MM,
        "speed": SPEED, "min_margin_mm": MIN_MARGIN_MM}


def gait(rb):
    """Its gait: robot.json "gait" over these defaults (GAIT)."""
    return {**GAIT, **(rb.data.get("gait") or {})}


TRIPOD = (("front right", "middle left", "back right"), ("front left", "middle right", "back left"))
WAVE = ("back right", "middle right", "front right", "back left", "middle left", "front left")
LIBRARY_ABOUT = ("A hexapod's basic moves, designed by Software/Simulation/moves/hexapod_moves.py (proposal 0082) from its "
                 "block model and joint map: GENERATED, never edited by hand (change the drawing or the maker, and make it again). "
                 "Each frame's centre of mass is checked inside its feet that are down (support.py); the physics check across "
                 "its variants is scheduled on the Experiments tab.")


# ---------------------------------------------------------------- a little 3D
def _rot(axis, a):
    x, y, z = axis
    c, s, t = math.cos(a), math.sin(a), 1 - math.cos(a)
    return [[t * x * x + c, t * x * y - s * z, t * x * z + s * y],
            [t * x * y + s * z, t * y * y + c, t * y * z - s * x],
            [t * x * z - s * y, t * y * z + s * x, t * z * z + c]]


def _mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _mv(A, v):
    return [sum(A[i][k] * v[k] for k in range(3)) for i in range(3)]


def _solve3(J, e):
    """J x = e for a 3x3 J (Cramer's rule); None if it's singular."""
    def det(M):
        return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
                + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    d = det(J)
    if abs(d) < 1e-12:
        return None
    out = []
    for c in range(3):
        M = [row[:] for row in J]
        for r in range(3):
            M[r][c] = e[r]
        out.append(det(M) / d)
    return out


class Hexapod:
    """A hexapod's model: its legs, each a chain hip, knee, ankle ending in a foot ball."""

    def __init__(self, rb):
        self.rb = rb
        self.g = gait(rb)
        b = body.load(rb)
        self.model = block_urdf.model(b, block_urdf.total_mass_g(rb, b))
        self.links = {k["name"]: k for k in self.model["links"].values()}
        self.parent = {j["child"]: j for j in self.model["joints"]}
        self.root = next(n for n in self.links if n not in self.parent)
        self.jmap = {r["joint"]: (int(r["channel"]), float(r["model_deg_at_100"]), int(r["direction"])) for r in body.joint_map(b)}
        self.std = list(rb.data["standard_pose"])
        self.legs = {}
        for side in ("front", "middle", "back"):
            for lr in ("right", "left"):
                leg = f"{side} {lr}"
                names = [f"{leg} {j}".replace(" ", "_") for j in ("hip", "knee", "ankle")]
                foot = next(j["child"] for j in self.model["joints"] if j["name"] == names[2])
                self.legs[leg] = (names, foot)
        if len(self.legs) != 6 or any(not self.links[f].get("ball") for _, f in self.legs.values()):
            raise ValueError(f"{rb.name}: not a hexapod drawn on the outline (six legs, each hip, knee, ankle and a foot)")
        self.ball_r = block_urdf.FOOT_BALL_MM / 2000

    # angles <-> servo values
    def angle(self, joint, values):
        ch, zero, d = self.jmap[joint]
        return math.radians(zero + d * (values[ch] - CENTRE))

    def value(self, joint, rad):
        ch, zero, d = self.jmap[joint]
        return round(CENTRE + (math.degrees(rad) - zero) / d, 1)

    def frames_of(self, link, q):
        """Every link's (rotation, position) in the body's frame, for joint angles q {joint: radians}."""
        out = {self.root: ([[1, 0, 0], [0, 1, 0], [0, 0, 1]], [0.0, 0.0, 0.0])}

        def get(n):
            if n in out:
                return out[n]
            j = self.parent[n]
            R0, p0 = get(j["parent"])
            p = [p0[i] + _mv(R0, j["xyz"])[i] for i in range(3)]
            out[n] = (_mm(R0, _rot(j["axis"], q.get(j["name"], 0.0))), p)
            return out[n]
        get(link)
        return out

    def foot(self, leg, q):
        """A foot ball's centre in the body's frame."""
        f = self.legs[leg][1]
        R, p = self.frames_of(f, q)[f]
        return [p[i] + _mv(R, self.links[f]["ball"])[i] for i in range(3)]

    def angles(self, values):
        return {j: self.angle(j, values) for j in self.jmap}

    def ik(self, leg, target, q):
        """The leg's three angles that put its foot at target (body frame), from q; raises if it can't reach."""
        names = self.legs[leg][0]
        q = dict(q)
        for _ in range(40):
            p = self.foot(leg, q)
            e = [target[i] - p[i] for i in range(3)]
            if math.sqrt(sum(x * x for x in e)) < 1e-5:
                return q
            J = [[0.0] * 3 for _ in range(3)]
            for c, n in enumerate(names):
                q2 = dict(q)
                q2[n] += 1e-5
                p2 = self.foot(leg, q2)
                for r in range(3):
                    J[r][c] = (p2[r] - p[r]) / 1e-5
            dq = _solve3(J, e)
            if dq is None:
                break
            for c, n in enumerate(names):
                q[n] += max(-0.3, min(0.3, dq[c]))
        raise ValueError(f"{self.rb.name}: the {leg} foot can't reach {[round(x * 1000) for x in target]} mm")

    def com(self, q):
        """The centre of mass in the body's frame."""
        fr = self.frames_of(self.root, q)
        for n in self.links:
            if n not in fr:
                fr.update(self.frames_of(n, q))
        tot, acc = 0.0, [0.0, 0.0, 0.0]
        for n, k in self.links.items():
            R, p = fr[n]
            c = [p[i] + _mv(R, k["com"])[i] for i in range(3)]
            tot += k["mass"]
            acc = [acc[i] + k["mass"] * c[i] for i in range(3)]
        return [x / tot for x in acc]

    # a pose from foot places
    def stand_feet(self):
        """Where each foot stands: as far out and as low as the robot.json standard_pose puts it, but straight out
        from its hip, the front feet its gait's spread_mm ahead of their hips and the back ones behind (so the feet's polygon
        is centred on the centre of mass front to back, however the legs are drawn)."""
        q0 = self.angles(self.std)
        base = {}
        for leg, (names, _) in self.legs.items():
            hip = self.frames_of(names[0], q0)[names[0]][1]
            p = self.foot(leg, q0)
            base[leg] = [p[0], hip[1] + {"front": 1, "middle": 0, "back": -1}[leg.split()[0]] * self.g["spread_mm"] / 1000, p[2]]
        mid = 0.0                                  # centred front to back on its own centre of mass (which moves with
        for _ in range(6):                         # the legs: worked out again until it settles), not the drawing's point
            out = {leg: [p[0], p[1] + mid, p[2]] for leg, p in base.items()}
            q = q0
            for leg, t in out.items():
                q = self.ik(leg, t, q)
            feet_mid = sum(p[1] for p in out.values()) / 6
            mid += self.com(q)[1] - feet_mid
        return {leg: [p[0], p[1] + mid, p[2]] for leg, p in base.items()}

    def pose(self, feet):
        """Servo values putting each foot at feet[leg] (body frame), the rest as standing."""
        values = list(self.std)
        q = self.angles(self.std)
        for leg, target in feet.items():
            q = self.ik(leg, target, q)
        lo, hi = self.rb.data["servo"]["values"]
        for j, a in q.items():
            ch = self.jmap[j][0]
            values[ch] = self.value(j, a)
            if not lo <= values[ch] <= hi:
                raise ValueError(f"{self.rb.name}: {j} would need {values[ch]}, outside its servo's {lo}-{hi}")
        return values, q

    def margin_mm(self, feet, down, q):
        """The support polygon's margin (mm) with the feet in down on the ground."""
        c = self.com(q)
        return 1000 * support.margin([(feet[leg][0], feet[leg][1]) for leg in down], (c[0], c[1]))


def _moved(p, dx=0.0, dy=0.0, dz=0.0, turn=0.0):
    """A foot place shifted (body frame, metres) and turned about the body's centre (radians, anticlockwise)."""
    c, s = math.cos(turn), math.sin(turn)
    x, y = p[0] * c - p[1] * s, p[0] * s + p[1] * c
    return [x + dx, y + dy, p[2] + dz]


def plans(h):
    """{move: [(feet, down, speed)]}: each frame's foot places and which feet are down."""
    home, legs = h.stand_feet(), list(h.legs)
    g = h.g
    lift, step, turn = g["lift_mm"] / 1000, g["step_mm"] / 1000, math.radians(g["turn_deg"])

    def at(changes):
        return {leg: changes.get(leg, home[leg]) for leg in legs}

    def tripod(dy=0.0, dturn=0.0):
        """Two tripod steps: A swings forward while B pushes back, then B, then A home. dy a step's length (its
        sign the way), dturn the turn of a step."""
        h2, t2 = dy / 2, dturn / 2
        A, B = TRIPOD if dy >= 0 else TRIPOD[::-1]       # back: the other tripod first (the legs aren't drawn symmetric)
        f = []
        fwd = {leg: _moved(home[leg], dy=h2, turn=t2) for leg in legs}
        back = {leg: _moved(home[leg], dy=-h2, turn=-t2) for leg in legs}
        up = {leg: [p[0], p[1], p[2] + lift] for leg, p in fwd.items()}
        f.append((at({**{l: up[l] for l in A}, **{l: back[l] for l in B}}), B, g["speed"]))       # A up and forward, B pushes back
        f.append((at({**{l: fwd[l] for l in A}, **{l: back[l] for l in B}}), legs, g["speed"]))   # A down
        f.append((at({**{l: back[l] for l in A}, **{l: up[l] for l in B}}), A, g["speed"]))       # B up and forward, A pushes back
        f.append((at({**{l: back[l] for l in A}, **{l: fwd[l] for l in B}}), legs, g["speed"]))   # B down
        mid = {leg: [p[0], p[1], p[2] + lift] for leg, p in home.items()}
        f.append((at({**{l: mid[l] for l in A}, **{l: home[l] for l in B}}), B, g["speed"]))      # A up and home, B pushes home
        f.append((at({}), legs, g["speed"]))                                                       # A down: standing
        return f

    def wave():
        f = []
        for leg in WAVE:                                                     # each leg in turn, forward a step
            done = {l: _moved(home[l], dy=step) for l in WAVE[:WAVE.index(leg)]}
            lifted = _moved(home[leg], dy=step / 2, dz=lift)
            down = [l for l in legs if l != leg]
            f.append((at({**done, leg: lifted}), down, g["speed"]))
            f.append((at({**done, leg: _moved(home[leg], dy=step)}), legs, g["speed"]))
        f.append((at({}), legs, g["speed"] - 2))                                  # all six push: the body forward a step
        return f

    sit = {leg: [p[0], p[1], p[2] + g["sit_mm"] / 1000] for leg, p in home.items()}
    return {"standard_pose": [(at({}), legs, g["speed"])],
            "sit": [(sit, legs, g["speed"] - 2)],
            "forward_walk": tripod(dy=step), "backward_walk": tripod(dy=-step),
            "left_turn": tripod(dturn=turn), "right_turn": tripod(dturn=-turn),
            "wave_walk": wave()}


def about(g):
    """Each move's words, from its gait."""
    return {"standard_pose": "Stands, its belly about 4 cm up.",
            "sit": f"Lowers its body {g['sit_mm']:g} mm onto the desk, its feet where they stand.",
            "forward_walk": f"A tripod gait: two steps forward of {g['step_mm']:g} mm, three feet always down.",
            "backward_walk": f"A tripod gait: two steps back of {g['step_mm']:g} mm.",
            "left_turn": f"The tripod gait turning to its left on the spot, {2 * g['turn_deg']:g} degrees.",
            "right_turn": f"The tripod gait turning to its right on the spot, {2 * g['turn_deg']:g} degrees.",
            "wave_walk": f"One leg at a time, back to front on each side, a step of {g['step_mm']:g} mm; then the body pushed forward. "
                         "Five feet always down: the slowest, steadiest gait."}


def library(rb):
    """The move library, each move's frames, its worst margin and each variant's validity."""
    h = Hexapod(rb)
    moves = []
    for name, plan in plans(h).items():
        frames, worst = [], math.inf
        for feet, down, speed in plan:
            values, q = h.pose(feet)
            if name == "standard_pose":                # its own standard pose, exactly (the maker's stance, rounded)
                values, q = list(h.std), h.angles(h.std)
            worst = min(worst, h.margin_mm(feet, down, q))
            frames.append({"speed": speed, "servos": values})
        ok = worst >= h.g["min_margin_mm"]
        mv = {"name": name, "aliases": [], "origin": "project", "source": "hexapod_moves.py (proposal 0082), on the block model",
              "used_by": [], "start": "any" if name in ("standard_pose", "sit") else "standard",
              "end": "sitting" if name == "sit" else "standard", "floor": False, "sets_trigger": False,
              "check": {"result": "ok" if ok else "near the edge", "worst_margin_mm": round(worst, 1)}, "status": "simulated",
              "robot_tested": None, "notes": "", "auto_notes": about(h.g)[name], "needs": [], "contacts": [], "frames": frames}
        mv["variants"] = {v: {k: can[k] for k in ("valid", "why", "warn")} for v in rb.variants() for can in [weights.validity(rb, v, mv)]}
        mv["frames"] = mv.pop("frames")
        moves.append(mv)
    return {"about": LIBRARY_ABOUT, "robot": rb.name, "step_mm": h.g["step_mm"], "moves": moves}


def write(rb, lib):
    with open(rb.path("library"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(lib, f, indent=1)
        f.write("\n")
    return rb.path("library")


def stale(rb):
    """Is its library not what the maker makes now?"""
    with open(rb.path("library"), encoding="utf-8") as f:
        return json.load(f) != json.loads(json.dumps(library(rb)))


def check(rb, lib):
    """Each move once in the physics: {name: (verdict, end)}."""
    import physics as P
    P.use_robot(rb.name)
    out = {}
    for m in lib["moves"]:
        r = P.run(m["frames"], "stand", after=P.MATRIX_AFTER, record=10)
        out[m["name"]] = (P.verdict(m, r), r["end"], turned_deg(r))
    return out


def turned_deg(r):
    """How far the body turned in a run (degrees, + anticlockwise from above), from its recording."""
    rec = (r.get("recording") or {}).get("samples") or []     # each: the body's x, y, z, then w, x, y, z, then the joints
    if len(rec) < 2 or len(rec[0]) < 7:
        return None

    def yaw(row):
        w, x, y, z = row[3:7]
        return math.degrees(math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)))
    d = yaw(rec[-1]) - yaw(rec[0])
    return round((d + 180) % 360 - 180, 1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--robot", required=True, help="a hexapod's folder")
    ap.add_argument("--check", action="store_true", help="run each move once in the physics and say what happens")
    a = ap.parse_args(argv)
    rb = robots.robot(a.robot)
    lib = library(rb)
    for m in lib["moves"]:
        print(f"{m['name']:15s} {len(m['frames'])} frames, worst margin {m['check']['worst_margin_mm']} mm ({m['check']['result']})")
    if a.check:
        for name, (word, end, turned) in check(rb, lib).items():
            print(f"  {name:15s} {word:8s} moved {end['dx_mm']:+d} mm, turned {turned} deg, upright {end['upright']}, {end['height_mm']} mm up")
        return 0
    print("wrote", os.path.relpath(write(rb, lib), robots.ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
