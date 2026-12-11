#!/usr/bin/env python3
"""Design a humanoid's basic move library from its model: the shared move designer (proposal 0086).

    .venv/Scripts/python.exe -I Software/Simulation/moves/basic_moves.py --robot Humanoid/Example-Humanoid
    .venv/Scripts/python.exe -I Software/Simulation/moves/basic_moves.py --robot Humanoid/Example-Humanoid --find-step
    .venv/Scripts/python.exe -I Software/Simulation/moves/basic_moves.py --robot Humanoid/Example-Humanoid --check

A new humanoid needs a few moves before anything else works: stand, walk, side-step, turn and get up.
This writes them for any humanoid drawn on the humanoid outline (its body.json names its joints
"left knee", "right hip roll", ...), from its block model's leg lengths (block_urdf.layout), into its
move library (robot.json "paths": "library"), in the library's format: frames of 24 servo values
(None: unchanged) with a SPEED, the way roboBASIC's MOVE and SPEED play them. Every move is new,
the project's own; none is copied from another robot (the maintainer, 2026-11-28).

The moves (each slow, a static walk: the weight over one foot before the other lifts):

    standard_pose                  stand, knees bent bend_deg (the robot.json standard_pose)
    forward_walk, backward_walk    one step with each foot, step_mm (the smallest that walks: --find-step)
    left_shift, right_shift        a side step, side_mm
    left_turn, right_turn          a scuff turn: the feet set apart front and back, then dragged together
    yaw_left, yaw_right            (a robot with hip yaw) a turn on the spot by the hip yaw servos, yaw_deg

Each number is its robot.json "gait"'s (and its get-ups its "get_up"), an example's inherited by a robot made from it
(proposal 0119 part E); the defaults below where it says none.
    backward_standup               get up from lying on its back
    forward_standup                get up from lying on its front

It's a design tool: --find-step tries the walk in the physics (../physics/physics.py: a few short
runs, one move each) for the smallest step that still walks, as the maintainer asked; --check runs
the balance check (balance.py) and the physics on every move once and prints what they say. The
move check across the variants (matrix.py) is scheduled, never run from here (Decision 0019).

Standard library only, except --find-step and --check (MuJoCo, `uv sync --group sim`).
"""

import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOFTWARE = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, SOFTWARE)
sys.path.insert(0, os.path.join(SOFTWARE, "Simulation", "urdf"))
import body          # noqa: E402  (Software/body.py)
import block_urdf    # noqa: E402  (the block model's layout)
import robots        # noqa: E402  (Software/robots.py)
sys.path.insert(0, os.path.join(SOFTWARE, "Simulation", "physics"))
import weights       # noqa: E402  (what a variant can do: Software/Simulation/physics/weights.py)

CHANNELS = 24
CENTRE = 100
# The gait (proposal 0119 part E): a robot's robot.json "gait" ({bend_deg, lift_mm, step_mm, side_mm, shift_mm,
# scuff_mm, yaw_deg, speed, hold_ms}), each left out these; an example's says them, so a robot made from it inherits them.
BEND_DEG = 20.0      # standing: each thigh forward this much, the knee bent twice it, the foot flat
LIFT_MM = 20.0       # a foot's lift off the floor when it steps
STEP_MM = 20.0       # a step's length (the smallest that walks: --find-step sets it)
SIDE_MM = 20.0       # a side step's width
SHIFT_MM = None      # how far the hips move sideways over a foot (None: to the middle of that foot)
SCUFF_MM = 25.0      # a scuff turn: each foot set this far ahead or behind before they're dragged together
YAW_DEG = 15.0       # a hip-yaw turn
SPEED = 5            # roboBASIC SPEED for most frames (1-15)
HOLD_MS = 150        # a pause after each weight shift, to let it settle
SIDES = ("left", "right")
LEG = ("hip yaw", "hip roll", "hip pitch", "knee", "ankle pitch", "ankle roll")
ARM = ("shoulder pitch", "shoulder roll", "elbow")
LIBRARY_ABOUT = ("The robot's move library: its basic moves, designed by Software/Simulation/moves/basic_moves.py "
                 "on its block model (proposal 0086), all new. GENERATED: make it again with basic_moves.py, never "
                 "edit by hand. Each move's frames are 24 servo values (null: unchanged) with a SPEED (roboBASIC's).")


# The get-ups, as joint angles (degrees, the block model's: + swings a leg or arm forward, the knee
# - bent): found by trying them in the physics (an evolutionary search, then refined) on both example
# humanoids' stock, OK and Good variants, on a slippery and a grippy floor (friction 0.6 and 1.0),
# 2026-11-28. They stand on stock and OK; the Good variant's LiDAR, high on the head, stops them (the
# move check shows it). Each row: ({joint: degrees}, SPEED, hold ms). A robot's robot.json "get_up" says its own.
GETUP_FRONT = [     # on its front
    ({"hip pitch": 0, "knee": 0, "ankle pitch": 0, "shoulder pitch": 90, "elbow": -80, "arms out": 40}, 8, 300),    # a push-up, elbows bent, arms out
    ({"hip pitch": 0, "knee": 0, "ankle pitch": 0, "shoulder pitch": 90, "elbow": 0, "arms out": 40}, 5, 500),    # arms straight
    ({"hip pitch": 112, "knee": -168, "ankle pitch": 118, "shoulder pitch": 90, "elbow": 0, "arms out": 40}, 5, 500),    # knees tucked right under
    ({"hip pitch": 84, "knee": -171, "ankle pitch": 111, "shoulder pitch": -75, "elbow": -8, "arms out": 12}, 12, 108),    # the arms swung back fast: the weight rocks over the feet
    ({"hip pitch": 112, "knee": -115, "ankle pitch": 53, "shoulder pitch": 11, "elbow": -62, "arms out": 4}, 10, 0),    # on its feet, crouched
    ({"hip pitch": 31, "knee": -47, "ankle pitch": 24, "shoulder pitch": 64, "elbow": -66, "arms out": 34}, 3, 555),    # the squat
    ({}, 2, 400)]                                                                                  # stands: its standing pose
ROLL_OVER = [       # on its back: knees up, arms push down behind, legs kicked straight: over onto its front
    ({"hip pitch": 0, "knee": 0, "ankle pitch": 0, "shoulder pitch": 0, "elbow": 0, "arms out": 15}, 8, 100),
    ({"hip pitch": 100, "knee": -140, "ankle pitch": 100, "shoulder pitch": 0, "elbow": 0, "arms out": 15}, 5, 300),
    ({"hip pitch": 100, "knee": -140, "ankle pitch": 100, "shoulder pitch": -90, "elbow": 0, "arms out": 15}, 5, 300),
    ({"hip pitch": 0, "knee": 0, "ankle pitch": 0, "shoulder pitch": -90, "elbow": 0, "arms out": 15}, 6, 500),
    ({"hip pitch": 0, "knee": 0, "ankle pitch": 0, "shoulder pitch": -30, "elbow": 0, "arms out": 45}, 3, 500)]


GAIT = {"bend_deg": BEND_DEG, "lift_mm": LIFT_MM, "step_mm": STEP_MM, "side_mm": SIDE_MM, "shift_mm": SHIFT_MM,
        "scuff_mm": SCUFF_MM, "yaw_deg": YAW_DEG, "speed": SPEED, "hold_ms": HOLD_MS}


def gait(rb):
    """Its gait: robot.json "gait" over these defaults (GAIT)."""
    return {**GAIT, **(rb.data.get("gait") or {})}


def get_up(rb):
    """Its get-ups: robot.json "get_up" ({"front": rows, "roll_over": rows}, each row [{joint: degrees}, speed,
    hold ms]) over these defaults (GETUP_FRONT, ROLL_OVER)."""
    return {"front": GETUP_FRONT, "roll_over": ROLL_OVER, **(rb.data.get("get_up") or {})}


class Humanoid:
    """A humanoid's joints and leg lengths, from its drawing and joint map."""

    def __init__(self, rb, b=None):
        """rb: a robots.Robot; b: its drawing (else its body.json: a robot not written yet passes it)."""
        self.rb = rb
        self.g, self.get_up = gait(rb), get_up(rb)
        b = b if b is not None else body.load(rb)
        ps = body.parts(b)
        pos = block_urdf.layout(b)
        self.jm = {}                              # part -> (channel, zero, direction)
        for n, p in ps.items():
            row = p.get("joint_map")
            if p.get("type") == "servo" and p.get("channel") is not None and isinstance(row, dict):
                self.jm[n] = (p["channel"], float(row.get("model_deg_at_100", 0)), int(row.get("direction", 1)))
        self.n = max([CHANNELS] + [ch + 1 for ch, _, _ in self.jm.values()])   # servo values in a pose
        self.has_yaw = all(f"{s} hip yaw" in self.jm for s in SIDES)
        need = [f"{s} {j}" for s in SIDES for j in LEG[1:]]
        missing = [n for n in need if n not in self.jm]
        if missing:
            raise ValueError(f"{rb.name}: not a humanoid on the outline (no {', '.join(missing)})")

        def z(n):
            return pos[n][2]
        s = "right"
        self.upper = z(f"{s} hip pitch") - z(f"{s} knee")          # thigh, m
        self.lower = z(f"{s} knee") - z(f"{s} ankle pitch")        # shin
        self.roll_h = z(f"{s} hip roll") - z(f"{s} ankle roll")    # hip roll to ankle roll
        self.half = abs(pos[f"{s} ankle roll"][0])                 # each foot this far from the middle
        self.std = self.pose()

    # ------------------------------------------------------------ angles -> servo values
    def value(self, part, deg):
        ch, zero, d = self.jm[part]
        return ch, round(CENTRE + (deg - zero) / d, 1)

    def leg(self, side, f=0.0, e=0.0, lift=0.0, yaw=0.0, bend=None):
        """One leg's joint angles (degrees): its foot f metres ahead of its hip, e to the robot's right
        (+x) of where it stands, lift metres up, flat on the floor, turned yaw degrees; the standing
        knee bend (its gait's bend_deg) sets the height."""
        bend = self.g["bend_deg"] if bend is None else bend
        h0 = (self.upper + self.lower) * math.cos(math.radians(bend))
        h = h0 - lift
        rho = -math.degrees(math.atan2(e, self.roll_h))              # + roll moves the foot to -x
        d = math.hypot(f, h)
        d = min(d, (self.upper + self.lower) * 0.999)
        a1, a2 = self.upper, self.lower
        gamma = math.acos(max(-1.0, min(1.0, (a1 * a1 + a2 * a2 - d * d) / (2 * a1 * a2))))
        phi = math.acos(max(-1.0, min(1.0, (a1 * a1 + d * d - a2 * a2) / (2 * a1 * d))))
        alpha = math.atan2(f, h)
        hip = math.degrees(alpha + phi)                               # + swings the leg forward
        knee = -math.degrees(math.pi - gamma)                         # the shin back
        out = {"hip roll": rho, "hip pitch": hip, "knee": knee, "ankle pitch": -(hip + knee), "ankle roll": -rho}
        if self.has_yaw:
            out["hip yaw"] = yaw
        return out

    def pose(self, legs=None, arms=None):
        """24 servo values: each side's leg (keyword args of leg()) and arm ({joint: degrees})."""
        raw = [CENTRE] * self.n
        for s in SIDES:
            for j, deg in self.leg(s, **(legs or {}).get(s, {})).items():
                ch, v = self.value(f"{s} {j}", deg)
                raw[ch] = v
            for j in ARM:
                part = f"{s} {j}"
                if part in self.jm:
                    ch, v = self.value(part, (arms or {}).get(s, {}).get(j, 0.0))
                    raw[ch] = v
        return raw

    # ------------------------------------------------------------ the moves
    def shift(self, side):
        """How far the hips go over a foot: to its middle (or its gait's shift_mm)."""
        m = self.g['shift_mm'] / 1000 if self.g['shift_mm'] is not None else self.half
        return m if side == "right" else -m

    def walk(self, step_mm, back=False):
        """One step with each foot (left first), the weight over the standing foot each time."""
        s = (step_mm / 1000) * (-1 if back else 1)
        lift = self.g['lift_mm'] / 1000
        on_r, on_l = -self.shift("right"), -self.shift("left")     # feet's e when the hips are over that foot
        P = []
        P.append(({"left": {"e": on_r}, "right": {"e": on_r}}, self.g['speed'], self.g['hold_ms']))                     # over the right foot
        P.append(({"left": {"e": on_r, "lift": lift}, "right": {"e": on_r}}, self.g['speed'], 0))              # left up
        P.append(({"left": {"e": on_r, "lift": lift, "f": s}, "right": {"e": on_r}}, self.g['speed'], 0))      # left forward
        P.append(({"left": {"e": on_r, "f": s}, "right": {"e": on_r}}, self.g['speed'], self.g['hold_ms']))              # left down
        P.append(({"left": {"e": 0, "f": s / 2}, "right": {"e": 0, "f": -s / 2}}, self.g['speed'], self.g['hold_ms']))   # the weight between
        P.append(({"left": {"e": on_l}, "right": {"e": on_l, "f": -s}}, self.g['speed'], self.g['hold_ms']))             # over the left foot
        P.append(({"left": {"e": on_l}, "right": {"e": on_l, "f": -s, "lift": lift}}, self.g['speed'], 0))     # right up
        P.append(({"left": {"e": on_l}, "right": {"e": on_l, "lift": lift}}, self.g['speed'], 0))              # right alongside
        P.append(({"left": {"e": on_l}, "right": {"e": on_l}}, self.g['speed'], self.g['hold_ms']))                      # right down
        P.append(({}, self.g['speed'], 0))                                                                     # stand
        return P

    def side_step(self, side_mm, to):
        """A side step to the robot's left or right: the leading foot out, then the other in."""
        w = side_mm / 1000 * (1 if to == "right" else -1)
        lead, trail = ("right", "left") if to == "right" else ("left", "right")
        lift = self.g['lift_mm'] / 1000
        on_t = -self.shift(trail)
        P = [({lead: {"e": on_t}, trail: {"e": on_t}}, self.g['speed'], self.g['hold_ms']),
             ({lead: {"e": on_t, "lift": lift}, trail: {"e": on_t}}, self.g['speed'], 0),
             ({lead: {"e": on_t + w, "lift": lift}, trail: {"e": on_t}}, self.g['speed'], 0),
             ({lead: {"e": on_t + w}, trail: {"e": on_t}}, self.g['speed'], self.g['hold_ms']),
             ({lead: {"e": w / 2}, trail: {"e": -w / 2}}, self.g['speed'], self.g['hold_ms'])]
        on_l = -self.shift(lead)
        P += [({lead: {"e": on_l}, trail: {"e": on_l - w}}, self.g['speed'], self.g['hold_ms']),
              ({lead: {"e": on_l}, trail: {"e": on_l - w, "lift": lift}}, self.g['speed'], 0),
              ({lead: {"e": on_l}, trail: {"e": on_l, "lift": lift}}, self.g['speed'], 0),
              ({lead: {"e": on_l}, trail: {"e": on_l}}, self.g['speed'], self.g['hold_ms']),
              ({}, self.g['speed'], 0)]
        return P

    def scuff_turn(self, to):
        """A turn without hip yaw: one foot swung ahead while the hips move forward over the other
        (so that one is behind), then both dragged back under the hips together, which twists the
        body round. Only the one foot lifts: the weight never stands on the foot ahead."""
        s = self.g['scuff_mm'] / 1000
        ahead, behind = ("right", "left") if to == "left" else ("left", "right")
        lift = self.g['lift_mm'] / 1000
        on_b = -self.shift(behind)
        return [({ahead: {"e": on_b}, behind: {"e": on_b}}, self.g['speed'], self.g['hold_ms']),                         # over the one behind
                ({ahead: {"e": on_b, "lift": lift}, behind: {"e": on_b}}, self.g['speed'], 0),
                ({ahead: {"e": on_b, "lift": lift, "f": s}, behind: {"e": on_b, "f": -s}}, self.g['speed'], 0),  # one ahead, hips forward
                ({ahead: {"e": on_b, "f": s}, behind: {"e": on_b, "f": -s}}, self.g['speed'], self.g['hold_ms']),
                ({ahead: {"f": s}, behind: {"f": -s}}, self.g['speed'], self.g['hold_ms']),                               # the weight on both
                ({}, 3, self.g['hold_ms'])]                                     # dragged together: the twist

    def yaw_turn(self, to):
        """A turn on the spot by hip yaw: standing on one foot, its hip turns the body; the other foot,
        lifted, comes round with it; then that one's hip straightens in the air."""
        if not self.has_yaw:
            return None
        y = self.g['yaw_deg'] if to == "left" else -self.g['yaw_deg']
        stand, swing = ("left", "right") if to == "left" else ("right", "left")
        lift = self.g['lift_mm'] / 1000
        on_s, on_w = -self.shift(stand), -self.shift(swing)
        return [({stand: {"e": on_s}, swing: {"e": on_s}}, self.g['speed'], self.g['hold_ms']),
                ({stand: {"e": on_s}, swing: {"e": on_s, "lift": lift}}, self.g['speed'], 0),
                ({stand: {"e": on_s, "yaw": -y}, swing: {"e": on_s, "lift": lift}}, 3, 0),    # the body turns
                ({stand: {"e": on_s, "yaw": -y}, swing: {"e": on_s}}, self.g['speed'], self.g['hold_ms']),
                ({stand: {"e": on_w, "yaw": -y}, swing: {"e": on_w}}, self.g['speed'], self.g['hold_ms']),
                ({stand: {"e": on_w, "yaw": -y, "lift": lift}, swing: {"e": on_w}}, self.g['speed'], 0),
                ({stand: {"e": on_w, "lift": lift}, swing: {"e": on_w}}, self.g['speed'], 0),           # straightened in the air
                ({stand: {"e": on_w}, swing: {"e": on_w}}, self.g['speed'], self.g['hold_ms']),
                ({}, self.g['speed'], 0)]

    def angle_frames(self, table):
        """Frames from a table of joint angles ([({joint: degrees}, speed, hold_ms)]): each joint named
        once for both sides (the legs' and arms' pitch joints the same on both), "arms out" the shoulder
        rolls mirrored (+ spreads both arms); a joint not named stays as it stands."""
        out = []
        for angles, speed, hold in table:
            raw = list(self.std)
            for s in SIDES:
                for j, deg in angles.items():
                    if j == "arms out":
                        j, deg = "shoulder roll", deg if s == "left" else -deg
                    part = f"{s} {j}"
                    if part in self.jm:
                        ch, v = self.value(part, deg)
                        raw[ch] = v
            f = {"speed": speed, "servos": raw}
            if hold:
                f["hold_ms"] = hold
            out.append(f)
        return out

    # ------------------------------------------------------------ the library
    def frames(self, plan):
        out = []
        for legs, speed, hold in plan:
            f = {"speed": speed, "servos": self.pose(legs)}
            if hold:
                f["hold_ms"] = hold
            out.append(f)
        return out

    def moves(self, step_mm=None):
        """[(name, frames, about, floor, start)] for the whole basic library (step_mm: its gait's if left out)."""
        step_mm = self.g["step_mm"] if step_mm is None else step_mm
        out = [("standard_pose", [{"speed": 6, "servos": list(self.std)}],
                f"Stands, knees bent {self.g['bend_deg'] * 2:.0f} degrees, feet flat under the hips.", False, "any"),
               ("forward_walk", self.frames(self.walk(step_mm)), f"One step with each foot, {step_mm:g} mm, the weight over the standing foot each time.", False, "standard"),
               ("backward_walk", self.frames(self.walk(step_mm, back=True)), f"One step back with each foot, {step_mm:g} mm.", False, "standard"),
               ("left_shift", self.frames(self.side_step(self.g['side_mm'], "left")), f"A side step to its left, {self.g['side_mm']:g} mm.", False, "standard"),
               ("right_shift", self.frames(self.side_step(self.g['side_mm'], "right")), f"A side step to its right, {self.g['side_mm']:g} mm.", False, "standard"),
               ("left_turn", self.frames(self.scuff_turn("left")), "A scuff turn to its left: the feet set apart front and back, then dragged together.", False, "standard"),
               ("right_turn", self.frames(self.scuff_turn("right")), "A scuff turn to its right.", False, "standard")]
        if self.has_yaw:
            out += [("yaw_left", self.frames(self.yaw_turn("left")), f"A turn to its left on the spot by hip yaw, {self.g['yaw_deg']:g} degrees.", False, "standard"),
                    ("yaw_right", self.frames(self.yaw_turn("right")), f"A turn to its right on the spot by hip yaw, {self.g['yaw_deg']:g} degrees.", False, "standard")]
        out += [("backward_standup", self.angle_frames(self.get_up['roll_over'] + self.get_up['front']),
                 "Gets up from lying on its back: knees up, the arms push down behind it and it rolls backwards over "
                 "its shoulders onto its front, then the front get-up.", True, "back"),
                ("forward_standup", self.angle_frames(self.get_up['front']),
                 "Gets up from lying on its front: a push-up with the arms out, the knees tucked right under, a quick "
                 "swing of the arms back that rocks the weight over the feet, the squat, then it stands.", True, "front")]
        return out

    def library(self, step_mm=None, rb=None):
        """The library: each move with what each of the robot's variants (rb's, else this one's) can do
        with it (weights.validity: its add-ons' weights and what they take)."""
        rb = rb or self.rb
        moves = []
        for name, frames, about, floor, start in self.moves(step_mm):
            t = sum(_frame_s(a, b) for a, b in zip([self.std] + [f["servos"] for f in frames], frames))
            moves.append({"name": name, "aliases": [], "origin": "project",
                          "source": "basic_moves.py (proposal 0086), on the block model", "used_by": [],
                          "start": "any" if start == "any" else ("lying on its " + start if floor else "standard"),
                          "end": "standard", "floor": floor, "sets_trigger": False,
                          "check": {"result": "not checked", "worst_margin_mm": None}, "status": "simulated",
                          "robot_tested": None, "notes": "", "time_s": round(t, 1), "auto_notes": about,
                          "needs": [], "contacts": ["back" if start == "back" else "front", "hands"] if floor else [],
                          "frames": frames})
        for mv in moves:
            mv["variants"] = {v: {k: can[k] for k in ("valid", "why", "warn")}
                              for v in rb.variants() for can in [weights.validity(rb, v, mv)]}
            mv["frames"] = mv.pop("frames")
        return {"about": LIBRARY_ABOUT, "robot": self.rb.name, "step_mm": step_mm, "moves": moves}


def _frame_s(prev, f):
    p = prev if isinstance(prev, list) else prev["servos"]
    delta = max(abs(a - b) for a, b in zip(f["servos"], p))
    return max(delta / (300 * f["speed"] / 15), 0.02) * 1.5 + f.get("hold_ms", 0) / 1000


def check_library(rb, lib):
    """Each move's balance check (static) and physics verdict on the stock variant: {name: (word, mm, verdict, end)}."""
    sys.path.insert(0, os.path.join(SOFTWARE, "Simulation", "physics"))
    import balance
    import physics as P
    P.use_robot(rb.name)
    robot = balance.Robot(rb.path("urdf"), rb.path("joint_map"))
    out = {}
    for m in lib["moves"]:
        word, mm = balance.verdict(balance.frames_checked(robot, m["frames"], rb.data["standard_pose"]), m["floor"])
        r = P.run(m["frames"], P.start_of(m["name"]), after=P.MATRIX_AFTER)
        out[m["name"]] = (word, mm, P.verdict(m, r), r["end"])
    return out


def find_step(h, lo=5.0, hi=60.0, by=5.0):
    """The smallest step that still walks, in the physics: each step from lo up, the first whose walk
    stays up and gets forward at least half its length (and back the same), else None."""
    sys.path.insert(0, os.path.join(SOFTWARE, "Simulation", "physics"))
    import physics as P
    P.use_robot(h.rb.name)
    s = lo
    while s <= hi + 1e-9:
        ok = True
        for back in (False, True):
            r = P.run(h.frames(h.walk(s, back)), after=P.MATRIX_AFTER)
            e = r["end"]
            moved = -e["dx_mm"] if back else e["dx_mm"]
            print(f"  step {s:4.1f} mm {'back' if back else 'fwd '}: moved {moved:+5d} mm, upright {e['upright']:+.2f}", flush=True)
            ok = ok and e["standing"] and moved >= s / 2
        if ok:
            return s
        s += by
    return None


def write(rb, lib):
    path = rb.path("library")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(lib, f, indent=1)
        f.write("\n")
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--robot", required=True, help="a humanoid's folder (its robot.json names its library)")
    ap.add_argument("--step", type=float, help="the step length (mm); default: the library's, else its gait's (robot.json gait)")
    ap.add_argument("--find-step", action="store_true", help="find the smallest step that walks, in the physics, and use it")
    ap.add_argument("--check", action="store_true", help="the balance check and the physics on each move; write nothing")
    a = ap.parse_args(argv)
    rb = robots.robot(a.robot)
    h = Humanoid(rb)
    step = a.step
    if step is None and os.path.isfile(rb.path("library")):
        with open(rb.path("library"), encoding="utf-8") as f:
            step = json.load(f).get("step_mm")
    step = step or h.g["step_mm"]
    if a.find_step:
        found = find_step(h)
        if found is None:
            sys.exit("no step up to 60 mm walks: the moves need work")
        step = found
        print(f"the smallest step that walks: {step:g} mm")
    lib = h.library(step)
    if a.check:
        for name, (word, mm, v, end) in check_library(rb, lib).items():
            print(f"{name:18s} balance {word:8s} {mm:+6.1f} mm   physics {v:12s} moved {end['dx_mm']:+4d} mm, up {end['upright']:+.2f}")
        return 0
    if [round(x, 1) for x in rb.data["standard_pose"]] != [round(x, 1) for x in h.std]:
        print(f"note: robot.json standard_pose should be {json.dumps(h.std)}")
    print("wrote", os.path.relpath(write(rb, lib), robots.ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
