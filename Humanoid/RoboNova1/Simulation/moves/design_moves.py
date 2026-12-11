#!/usr/bin/env python3
"""The RoboNova's own moves, designed from the project's robot model (no third-party numbers).

    .venv/Scripts/python.exe Humanoid/RoboNova1/Simulation/moves/design_moves.py          # check every move
    .venv/Scripts/python.exe Humanoid/RoboNova1/Simulation/moves/design_moves.py stance   # the standing pose

Why (Decision 0027): the library's first moves were copied out of Hitec's template program and
Matt Bauer's demo, which have no licence to share. These replace them under the same names, so
the programs that call them don't change, but every number here comes from this file: each
pose is described by what the body should do (feet flat, an ankle under the hip, the weight
over one foot, an arm straight up), and the angles are solved on the robot model
(`../urdf/robonova.urdf`, the same one the balance check uses) and turned into servo numbers
with `joint_map.csv` (1 unit = 1 degree).

How a pose is made:
- **Legs**: where each foot goes, in mm from where it hangs with the legs straight (x = the
  robot's right, y = forward, z = up), and how the torso leans; `leg_ik` finds the five leg
  joints that put the foot there, flat on the floor.
- **Balance**: `balanced` moves both feet together (the body over them) until the centre of mass
  is over the foot (or feet) it should stand on, with the model's weights.
- **Arms**: shoulder pitch (+ forward), shoulder roll (0 = hanging, 90 = straight out sideways,
  180 = straight up), elbow (+ bent), in degrees.

Everything is only as good as the model: the balance check (`check_moves.py`) and the physics
simulation (`../physics/`) check the moves; none has run on the robot yet. Standard library only.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_moves as cm  # noqa: E402

ROBOT = cm.Robot(cm.URDF, os.path.join(HERE, "joint_map.csv"))
LEG = ("hip_roll", "hip_pitch", "knee", "ankle_pitch", "ankle_roll")
ARM = ("shoulder_pitch", "shoulder_roll", "elbow")
BODY_JOINTS = [f"{s}_{j}" for s in "LR" for j in LEG + ARM]

# ---- the project's design choices (change here, then build_library.py) ----------------------
KNEE_STAND = 45.0        # degrees of knee bend when standing: springy, and room to lower a foot
KNEE_WALK = 65.0         # walking and side-stepping lower: the legs reach further
ARMS_DOWN = (0.0, 12.0, 20.0)   # pitch, roll, elbow: arms hanging, just clear of the hips
STEP_MM = 70.0           # forward_walk: how far one call moves the robot
LIFT_MM = 14.0           # how high a stepping foot lifts
SIDE_MM = 18.0           # left_shift / right_shift: how far one call moves it sideways
TURN_MM = 24.0           # turns: how far the front foot scuffs forward (proposal 0098: was 16, 8-11 degrees)
TURN_BACK_MM = {"L": 23.0, "R": 18.0}   # and the back one back, by the way it turns: tuned at 24/18 (about 14 degrees
                                        # each) with the dart launcher on the right hand, whose weight helped the left
                                        # turn; with the lighter grip (model made again 2026-12-04) 23 is the most a left
                                        # turn's back foot reaches at TURN_MARGIN_MM. To retune as a pair on the robot
WALK_SETTLE_MS = 300     # the walk waits this long on each new standing foot before lifting the other: without it
                         # the quick first weight shift jerked it 1.6-2.3 degrees and 14 mm left a call (0098)
MARGIN_MM = 14.0         # how far inside the standing foot the centre of mass is put (walking)
TURN_MARGIN_MM = 12.0    # less for the turns: with a foot ahead, more tips it the other way
HOLD_MARGIN_MM = 20.0    # more, for standing on one foot longer at standing height (kicks, foot_up)


# ---- small vector helpers ----------------------------------------------------------------------
def v_add(a, b):
    return [x + y for x, y in zip(a, b)]


def v_sub(a, b):
    return [x - y for x, y in zip(a, b)]


def v_scale(a, k):
    return [x * k for x in a]


def rot_x(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [[1, 0, 0], [0, c, -s], [0, s, c]]


def rot_y(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [[c, 0, s], [0, 1, 0], [-s, 0, c]]


def solve(J, r):
    """Least squares J dq = r (rows of J: residuals), damped, by Gaussian elimination."""
    n = len(J[0])
    A = [[sum(J[k][i] * J[k][j] for k in range(len(J))) + (1e-6 if i == j else 0) for j in range(n)]
         for i in range(n)]
    b = [sum(J[k][i] * r[k] for k in range(len(J))) for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(A[k][i]))
        A[i], A[p], b[i], b[p] = A[p], A[i], b[p], b[i]
        for k in range(i + 1, n):
            f = A[k][i] / A[i][i]
            A[k] = [x - f * y for x, y in zip(A[k], A[i])]
            b[k] -= f * b[i]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (b[i] - sum(A[i][j] * x[j] for j in range(i + 1, n))) / A[i][i]
    return x


# ---- the model ---------------------------------------------------------------------------------
ZERO = {j["name"]: 0.0 for j in ROBOT.joints}
_T0 = ROBOT.fk(ZERO)
HANG = {s: _T0[f"{s}_foot"][1] for s in "LR"}          # each foot with the legs straight down


def foot_error(ang, side, pos, up):
    """Residual: the foot's position (mm) from pos, and its sole's tilt from flat (deg)."""
    R, p = ROBOT.fk(ang)[f"{side}_foot"]
    z = [R[0][2], R[1][2], R[2][2]]
    tilt = [z[1] * up[2] - z[2] * up[1], z[2] * up[0] - z[0] * up[2]]   # cross(z, up), x and y
    return [(p[i] - pos[i]) * 1000 for i in range(3)] + [math.degrees(t) for t in tilt]


def leg_ik(ang, side, pos, up=(0.0, 0.0, 1.0)):
    """Set side's five leg joints so its foot is at pos (metres, torso frame), sole flat to up."""
    names = [f"{side}_{j}" for j in LEG]
    for _ in range(40):
        r = foot_error(ang, side, pos, up)
        if max(abs(x) for x in r) < 0.05:
            return ang
        J = [[0.0] * len(names) for _ in r]
        for i, n in enumerate(names):
            a2 = dict(ang)
            a2[n] += 0.5
            r2 = foot_error(a2, side, pos, up)
            for k in range(len(r)):
                J[k][i] = (r2[k] - r[k]) / 0.5
        dq = solve(J, [-x for x in r])
        step = max(abs(x) for x in dq)
        k = 1.0 if step < 15 else 15 / step
        for n, d in zip(names, dq):
            ang[n] += d * k
    raise ValueError(f"{side} foot can't reach {[round(x * 1000) for x in pos]} mm")


def centre_of_mass(ang):
    T = ROBOT.fk(ang)
    com, total = [0.0] * 3, 0.0
    for name, (m, c) in ROBOT.links.items():
        R, p = T[name]
        com = v_add(com, v_scale(v_add(p, cm.mat_vec(R, c)), m))
        total += m
    return v_scale(com, 1 / total), T


def sole_centre(T, side):
    R, p = T[f"{side}_foot"]
    pts = [v_add(p, cm.mat_vec(R, q)) for q in ROBOT.soles[f"{side}_foot"]]
    return [sum(q[i] for q in pts) / len(pts) for i in range(3)]


class Pose:
    """A whole-body pose: feet (mm from where they hang), torso lean (deg), arms (deg)."""

    def __init__(self, crouch_knee=KNEE_STAND):
        self.feet = {"L": [0.0, 0.0, 0.0], "R": [0.0, 0.0, 0.0]}
        self.pitch = 0.0         # torso lean, + forward
        self.roll = 0.0          # torso lean, + to its right
        self.arms = {"L": ARMS_DOWN, "R": ARMS_DOWN}
        self.raise_mm = stand_height(crouch_knee)   # both feet this far up: knees bent

    def copy(self):
        p = Pose.__new__(Pose)
        p.feet = {s: list(v) for s, v in self.feet.items()}
        p.pitch, p.roll, p.arms, p.raise_mm = self.pitch, self.roll, dict(self.arms), self.raise_mm
        return p

    def up(self):
        """Gravity's up in the torso's frame, with the torso leaning."""
        R = cm.mat_mul(rot_y(-self.roll), rot_x(self.pitch))
        return [R[0][2], R[1][2], R[2][2]]

    def angles(self):
        ang = dict(ZERO)
        up = self.up()
        for s in "LR":
            off = v_add(self.feet[s], [0, 0, self.raise_mm])
            # a leaning torso: the feet swing round the hips the other way
            pos = v_add(HANG[s], v_scale(off, 0.001))
            hip = _T0[f"{s}_thigh"][1]
            rel = v_sub(pos, hip)
            R = cm.mat_mul(rot_x(self.pitch), rot_y(-self.roll))
            pos = v_add(hip, [sum(R[i][k] * rel[k] for k in range(3)) for i in range(3)])
            leg_ik(ang, s, pos, up)
            p, r, e = self.arms[s]
            ang[f"{s}_shoulder_pitch"], ang[f"{s}_shoulder_roll"], ang[f"{s}_elbow"] = p, r, e
        return ang


def stand_height(knee):
    """How far the feet come up (mm) when the knees bend knee degrees, feet flat under the hips."""
    lo, hi = 0.0, 60.0
    for _ in range(30):
        mid = (lo + hi) / 2
        ang = dict(ZERO)
        for s in "LR":
            leg_ik(ang, s, v_add(HANG[s], [0, 0, mid / 1000]))
        if abs(ang["L_knee"]) < knee:
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2, 2)


def balanced(pose, over, margin=None, lean_y=0.0):
    """Move both feet together (the body over them) until the centre of mass is over `over`:
    "L", "R" or "both" (between the soles), margin mm inside towards the other foot.
    lean_y: put it this many mm in front of the sole's centre (for leaning moves)."""
    margin = MARGIN_MM if margin is None else margin
    p = pose.copy()
    for _ in range(12):
        ang = p.angles()
        com, T = centre_of_mass(ang)
        up = p.up()
        if over == "both":
            target = v_scale(v_add(sole_centre(T, "L"), sole_centre(T, "R")), 0.5)
        else:
            # margin mm inside the sole's inner edge (the side towards the other foot): enough to
            # stand on it, without carrying the body further over than it needs
            R, pf = T[f"{over}_foot"]
            xs = [v_add(pf, cm.mat_vec(R, q))[0] for q in ROBOT.soles[f"{over}_foot"]]
            x = max(xs) - margin / 1000 if over == "L" else min(xs) + margin / 1000
            target = sole_centre(T, over)
            target = [x, target[1], target[2]]
        target = v_add(target, [0, lean_y / 1000, 0])
        d = v_sub(com, target)
        d = v_sub(d, v_scale(up, sum(a * b for a, b in zip(d, up))))     # along the floor only
        if math.hypot(d[0], d[1]) < 0.0003:
            break
        for s in "LR":
            p.feet[s] = v_add(p.feet[s], v_scale(d, 1000))
    return p


def raw(ang):
    """24 servo numbers for model angles (body joints only; the rest None)."""
    out = [None] * 24
    for name in BODY_JOINTS:
        ch, zero, d = ROBOT.map[name]
        out[ch] = max(10, min(190, int(round(100 + (ang[name] - zero) / d))))
    return out


# ---- moves -------------------------------------------------------------------------------------
class Move:
    def __init__(self, name, start, notes, floor=False, review=None):
        self.name, self.start, self.notes, self.floor, self.review = name, start, notes, floor, review
        self.steps = []        # (servo values or None per channel, speed, hold_ms)
        self.pose = Pose()

    def add(self, pose, speed, hold_ms=0, only=None):
        """A frame to this pose; only = the joint names it moves (default: the whole body)."""
        self.pose = pose
        r = raw(pose.angles())
        if only is not None:
            chans = {ROBOT.map[n][0] for n in only}
            r = [v if c in chans else None for c, v in enumerate(r)]
        self.steps.append((r, speed, hold_ms))
        return pose

    def joints(self, ang_changes, speed, hold_ms=0):
        """A frame that sets some joints directly (model degrees), for floor moves."""
        r = [None] * 24
        for name, deg in ang_changes.items():
            ch, zero, d = ROBOT.map[name]
            r[ch] = max(10, min(190, int(round(100 + (deg - zero) / d))))
        self.steps.append((r, speed, hold_ms))


def stance():
    return balanced(Pose(), "both")


def standing_arms(pose, L=None, R=None):
    p = pose.copy()
    if L:
        p.arms["L"] = L
    if R:
        p.arms["R"] = R
    return p


def mirror(side):
    return "R" if side == "L" else "L"


def weight_on(pose, side, margin=None):
    return balanced(pose, side, margin)


def lifted(pose, side, mm=LIFT_MM, dy=0.0, dx=0.0):
    p = pose.copy()
    p.feet[side] = v_add(p.feet[side], [dx, dy, mm])
    return p


def put_down(pose, side):
    p = pose.copy()
    p.feet[side][2] = pose.feet[mirror(side)][2]
    return p


def step(m, pose, side, dy=0.0, dx=0.0, fast=False, margin=None, settle_ms=0):
    """One step: weight onto the other foot (and settle_ms to let it settle), lift side's foot,
    move it, put it down."""
    sp = (10, 12) if fast else (6, 8)
    stand = mirror(side)
    p = m.add(weight_on(pose, stand, margin), sp[0], settle_ms)
    p = m.add(lifted(p, side), sp[1])
    p = m.add(lifted(p, side, dy=dy, dx=dx), sp[1])
    p = m.add(put_down(p, side), sp[1])
    return p


def centred(pose):
    """Both feet down, the weight between them, feet side by side again."""
    p = pose.copy()
    y = (p.feet["L"][1] + p.feet["R"][1]) / 2
    for s in "LR":
        p.feet[s][1] -= y
    p.feet["L"][0] = p.feet["R"][0] = (p.feet["L"][0] + p.feet["R"][0]) / 2
    return balanced(p, "both")


def walk(name, dy, fast=False):
    """A step-through walk: the right foot half a stride, the left a whole stride past it, the
    right closes up beside it. One call moves the robot one stride (dy mm)."""
    m = Move(name, "standard",
             f"A step-through walk {'forward' if dy > 0 else 'back'}: the right foot steps {abs(dy) / 2:.0f} mm, "
             f"the left {abs(dy):.0f} mm past it, the right closes up; one call moves the robot about "
             f"{abs(dy):.0f} mm (a design figure: measure it). A static walk: the weight is over the "
             "standing foot before the other lifts.")
    settle = 0 if fast else WALK_SETTLE_MS
    p = m.add(balanced(Pose(KNEE_WALK), "both"), 6)
    p = step(m, p, "R", dy=dy / 2, fast=fast, settle_ms=settle)
    p = step(m, p, "L", dy=dy, fast=fast, settle_ms=settle)
    p = step(m, p, "R", dy=dy / 2, fast=fast, settle_ms=settle)
    m.add(centred(p), 8 if not fast else 12)
    m.add(stance(), 6)
    return m


def shift(name, side):
    sgn = -1 if side == "L" else 1       # x: the robot's right is +
    m = Move(name, "standard", f"A side step {SIDE_MM:.0f} mm to the {'left' if side == 'L' else 'right'}: "
             "that foot first, then the other closes up (walking low, like the walk).")
    p = m.add(balanced(Pose(KNEE_WALK), "both"), 6)
    p = step(m, p, side, dx=sgn * SIDE_MM, settle_ms=300)
    p = step(m, p, mirror(side), dx=sgn * SIDE_MM, settle_ms=300)
    m.add(centred(p), 8)
    m.add(stance(), 6)
    return m


def turn(name, side):
    """A scuff turn: one foot forward, one back, then both slide back to level with the weight
    between them; the soles' friction turns the body. How far is for the robot to show."""
    m = Move(name, "standard",
             f"Turns {'left' if side == 'L' else 'right'} on the spot by scuffing: the {'right' if side == 'L' else 'left'} "
             f"foot steps {TURN_MM:.0f} mm forward and the other {TURN_BACK_MM[side]:.0f} mm back, then both slide level "
             "together. How far it turns depends on the floor: measure it.",
             review="a turn by scuffing: the balance check can't see sliding, so only the physics "
                    "simulation and the robot can tell how far it turns")
    fwd, back = mirror(side), side
    p = m.add(balanced(Pose(KNEE_WALK), "both"), 6)
    p = step(m, p, fwd, dy=TURN_MM, margin=TURN_MARGIN_MM, settle_ms=300)
    p = step(m, p, back, dy=-TURN_BACK_MM[side], margin=TURN_MARGIN_MM, settle_ms=300)
    p = m.add(balanced(p, "both"), 6)
    m.add(centred(p), 4)                 # both slide level at once: the turn
    m.add(stance(), 6)
    return m


ARMS_UP = (0.0, 170.0, 0.0)
ARMS_OUT = (0.0, 90.0, 0.0)
ARMS_FWD = (90.0, 12.0, 0.0)


def pose_move(name, notes, arms=None, pitch=0.0, knee=KNEE_STAND, hold=0, end_sit=False, start="any", speed=8):
    m = Move(name, start, notes)
    p = Pose(knee)
    p.pitch = pitch
    if arms:
        p.arms = {"L": arms[0], "R": arms[1]}
    m.add(balanced(p, "both"), speed, hold)
    return m


KNEE_SIT = 105.0


def sit():
    p = Pose(KNEE_SIT)
    p.pitch = 18.0                     # lean forward so the weight stays over the feet
    p.arms = {"L": (25.0, 14.0, 30.0), "R": (25.0, 14.0, 30.0)}
    return balanced(p, "both")


def design():
    """Every rebuilt move, by name."""
    mv = {}
    st = stance()

    mv["standard_pose"] = Move("standard_pose", "any",
                               f"The project's standing pose: knees bent {KNEE_STAND:.0f} degrees, feet flat "
                               "under the hips, the weight between them, arms hanging.")
    mv["standard_pose"].add(st, 8)

    mv["bow_pose"] = pose_move("bow_pose", "A bow: the torso leans 30 degrees forward, arms forward-down, held 1 s.",
                               arms=((40.0, 12.0, 10.0), (40.0, 12.0, 10.0)), pitch=30.0, hold=1000)
    mv["hans_up"] = pose_move("hans_up", "Reaches up: both arms straight up, standing taller (knees 30 degrees).",
                              arms=(ARMS_UP, ARMS_UP), knee=KNEE_STAND - 15, hold=1000, speed=5)
    s = Move("sit_down_pose", "any", f"A deep squat (knees {KNEE_SIT:.0f} degrees), leaning forward over the feet.")
    s.add(sit(), 6)
    mv["sit_down_pose"] = s
    s = Move("sit_hans_up", "any", "The squat, both arms up.")
    s.add(standing_arms(sit(), ARMS_UP, ARMS_UP), 6, 500)
    mv["sit_hans_up"] = s

    m = Move("foot_up", "any", "Stands on the left foot and lifts the right knee high, held, then puts it down.")
    p = m.add(weight_on(st, "L", HOLD_MARGIN_MM), 4)
    p = m.add(lifted(p, "R", mm=35), 6, 1500)
    p = m.add(put_down(p, "R"), 6)
    m.add(st, 6)
    mv["foot_up"] = m

    m = Move("body_move", "any", "Sways the body over one foot and then the other, twice, arms out, "
             "pausing at each side and in the middle so it doesn't rock itself over.")
    p = m.add(standing_arms(st, ARMS_OUT, ARMS_OUT), 8)
    for _ in range(2):
        for side in "LR":
            p = m.add(standing_arms(weight_on(st, side), ARMS_OUT, ARMS_OUT), 4, 400)
            p = m.add(standing_arms(st, ARMS_OUT, ARMS_OUT), 4, 300)
    m.add(st, 7)
    mv["body_move"] = m

    m = Move("wing_move", "any", "Flaps both arms like wings, four times, knees bobbing.")
    lo, hi = Pose(KNEE_STAND + 15), Pose(KNEE_STAND)
    for _ in range(4):
        m.add(balanced(standing_arms(hi, (0, 120, 0), (0, 120, 0)), "both"), 12)
        m.add(balanced(standing_arms(lo, (0, 60, 20), (0, 60, 20)), "both"), 12)
    m.add(st, 8)
    mv["wing_move"] = m

    for name, side in (("right_shoot", "R"), ("left_shoot", "L")):
        m = Move(name, "any", f"A kick with the {'right' if side == 'R' else 'left'} foot: stand on the other, "
                 "lift, kick forward fast, bring it back.")
        p = m.add(weight_on(st, mirror(side), HOLD_MARGIN_MM), 4)
        p = m.add(lifted(p, side, mm=22), 8)
        p = m.add(lifted(p, side, mm=10, dy=40), 15)
        p = m.add(lifted(p, side, mm=-10, dy=-40), 10)
        p = m.add(put_down(p, side), 8)
        m.add(st, 6)
        mv[name] = m

    for name, side, dy in (("left_forward", "L", 1), ("right_forward", "R", 1),
                           ("left_attack", "L", 0), ("right_attack", "R", 0)):
        what = "lunge and punch forward" if dy else "strike sideways"
        m = Move(name, "any", f"From the squat, a {'left' if side == 'L' else 'right'} {what}, then back to the squat.")
        base = sit()
        arm = (90.0, 14.0, 0.0) if dy else (0.0, 95.0, 0.0)
        m.add(base, 8)
        m.add(standing_arms(base, **{side: arm}), 15, 300)
        m.add(base, 8)
        mv[name] = m

    m = Move("forward_punch", "any", "Punches forward with the left, the right, then both, from a crouch.")
    base = balanced(Pose(KNEE_STAND + 15), "both")
    guard = (60.0, 14.0, 90.0)
    p = m.add(standing_arms(base, guard, guard), 8)
    for L, R in ((ARMS_FWD, guard), (guard, ARMS_FWD), (ARMS_FWD, ARMS_FWD)):
        m.add(standing_arms(base, L, R), 15, 200)
        m.add(standing_arms(base, guard, guard), 12)
    m.add(st, 8)
    mv["forward_punch"] = m

    mv["forward_walk"] = walk("forward_walk", STEP_MM)
    mv["backward_walk"] = walk("backward_walk", -STEP_MM * 0.8)
    mv["fast_walk"] = walk("fast_walk", STEP_MM * 0.7, fast=True)
    mv["left_shift"] = shift("left_shift", "L")
    mv["right_shift"] = shift("right_shift", "R")
    mv["left_turn"] = turn("left_turn", "L")
    mv["right_turn"] = turn("right_turn", "R")

    mv.update(floor_moves(st))
    mv.update(exercises(st))
    return mv


# ---- on the floor: lying, getting up, rolling ---------------------------------------------------
# Lying poses set joints directly (model degrees): the balance check can't judge them (it marks
# them "floor"), so they're for the physics simulation and the robot, held and on a mat.
def legs_bent(hip, knee, ankle, roll=0.0):
    out = {}
    for s in "LR":
        out.update({f"{s}_hip_pitch": hip, f"{s}_knee": knee, f"{s}_ankle_pitch": ankle,
                    f"{s}_hip_roll": roll if s == "R" else -roll, f"{s}_ankle_roll": 0.0})
    return out


def arms_at(pitch, roll, elbow, rpitch=None, rroll=None, relbow=None):
    return {"L_shoulder_pitch": pitch, "L_shoulder_roll": roll, "L_elbow": elbow,
            "R_shoulder_pitch": pitch if rpitch is None else rpitch,
            "R_shoulder_roll": roll if rroll is None else rroll,
            "R_elbow": elbow if relbow is None else relbow}


def crouch_angles(knee):
    a = Pose(knee).angles()
    return {k: a[k] for k in BODY_JOINTS if not k.endswith(ARM)}


# Found in the physics simulation (Software/Simulation/physics/physics.py) while designing:
# lying face down, hands under the shoulders with the elbows bent, then a push-up, the knees
# tucked right under and a slow lean back over the feet gets it up; swinging straight arms down
# from the sides instead flips it onto its head. From its back, pushing the arms down behind it
# rolls it backwards over its head onto its front, and the front get-up follows. The hands go
# wide (shoulder roll 45): narrower, the dart launcher on the right hand rolls it onto its side;
# the arms only 40 degrees forward going into the squat, or heavier hands tip it onto its face.
# Proposal 0098 (2026-12-01), on the measured model with no dart launcher (no variant has it): the arms only 15
# degrees forward for the lean back (was 60: the hands stay under the shoulders and it leans back over its feet,
# not onto its forearms; 30 still drops gyros-head's heavier head forward), and the arms pushed down behind it at
# SPEED 11 (was 5: it goes over its head instead of stopping on top of it). Simulated, 30 runs each with the
# estimates varied: Stock and Current stand 30/30 from the front, 29/30 from the back; gyros-head 30 and 20.
FRONT_GETUP = {"elbow0": 90, "wide": 45, "hip": 113, "knee": 170, "ankle": 120, "arms_back": 15,
               "arms_tuck": 40, "speed": 5, "hold": 500}
# 2026-12-11: since the model was made again with a grip on each hand (2026-12-04), the front get-up's first frame,
# swinging the arms from its sides under the chest to above its head, levered the chest up and tipped it back over
# onto its back on every variant. So the roll ends with the arms out to the sides ("arms_out": shoulder roll 90
# degrees) and swung forward there, never under the chest. Simulated, 8 runs each at the corners of the estimates
# (friction 0.64/0.96, masses 0.9/1.1, servo speed 0.9/1.1): Stock, Current and gyros-head stand 8 of 8.
BACK_ROLL = {"hip": 100, "knee": 140, "ankle": 100, "arms": -90, "speed": 5, "push_speed": 11, "arms_out": 90}


def front_getup(m, stand_angles, g=None):
    """Face down to standing (FRONT_GETUP)."""
    g = g or FRONT_GETUP
    tuck = crouch_angles(KNEE_SIT)
    w = g["wide"]
    m.joints({**legs_bent(0, 0, 0), **arms_at(90, w, g["elbow0"])}, 8, 300)     # hands under the shoulders, wide
    m.joints(arms_at(90, w, 0), g["speed"], g["hold"])                           # push up
    m.joints(legs_bent(g["hip"], g["knee"], g["ankle"]), g["speed"], g["hold"])  # knees right under
    m.joints(arms_at(g["arms_back"], w, 0), 3, g["hold"])                        # lean back over the feet
    m.joints({**tuck, **arms_at(g["arms_tuck"], 14, 30)}, 3, g["hold"])          # into the squat
    m.joints(stand_angles, 4)


def roll_to_front(m, r=None):
    """On its back: knees up, arms push down behind it, over the head onto its front."""
    r = r or BACK_ROLL
    m.joints({**legs_bent(0, 0, 0), **arms_at(0, 15, 0)}, 8, 100)
    m.joints(legs_bent(r["hip"], r["knee"], r["ankle"]), r["speed"], 300)
    m.joints(arms_at(r["arms"], 15, 0), r.get("push_speed", r["speed"]), 300)   # push: fast enough to go over
    m.joints({**legs_bent(0, 0, 0), **arms_at(r["arms"], 15, 0)}, 6, 500)
    m.joints(arms_at(-30, 45, 0), 3, 500)                                         # arms down before the get-up
    m.joints(arms_at(-30, r["arms_out"], 0), 5, 300)                              # arms out to the sides
    m.joints(arms_at(90, r["arms_out"], 90), 5, 300)                              # swung forward there, not under it


def lie_on_back(m):
    """Standing to lying on its back: squat, open the hips (the torso tips back), lie flat."""
    m.joints({**crouch_angles(KNEE_SIT), **arms_at(40, 14, 20)}, 6, 300)
    m.joints({**legs_bent(0, 100, 0), **arms_at(0, 20, 0)}, 6, 500)             # hips open: tips back
    m.joints({**legs_bent(0, 0, 0), **arms_at(0, 20, 0)}, 4, 800)               # lie flat


def floor_moves(st):
    mv = {}
    tuck = crouch_angles(KNEE_SIT)
    stand_angles = {k: v for k, v in st.angles().items() if k in BODY_JOINTS}
    rev = "a floor move: tuned in the physics simulation; only the robot (held, on a mat) can tell if it works"

    m = Move("forward_standup", "any", "Gets up from lying face down: hands under the shoulders, a push-up, "
             "the knees tucked right under, a slow lean back over the feet, the squat, then stands.",
             floor=True, review=rev)
    front_getup(m, stand_angles)
    mv["forward_standup"] = m

    m = Move("backward_standup", "any", "Gets up from lying on its back: knees up, the arms push down behind "
             "it and roll it backwards over its head onto its front, then the front get-up.",
             floor=True, review=rev)
    roll_to_front(m)
    front_getup(m, stand_angles)
    mv["backward_standup"] = m

    m = Move("back_tumbling", "standard", "A backward roll: squat, sit back and lie down, roll backwards "
             "over the head onto the front, then get up.", floor=True, review=rev)
    lie_on_back(m)
    roll_to_front(m)
    front_getup(m, stand_angles)
    mv["back_tumbling"] = m

    m = Move("forward_tumbling", "standard", "A forward roll: squat, hands down in front, the legs push it over "
             "the tucked head onto its back; then back over onto its front and up.", floor=True, review=rev)
    m.joints({**tuck, **arms_at(60, 14, 20)}, 6, 200)
    m.joints(arms_at(90, 14, 0), 6, 200)                                          # hands down in front
    m.joints(legs_bent(40, 30, 10), 15, 300)                                      # push: legs straighten fast
    m.joints({**legs_bent(113, 170, 50), **arms_at(0, 15, 0)}, 12, 500)           # tuck: roll over
    roll_to_front(m)
    front_getup(m, stand_angles)
    mv["forward_tumbling"] = m

    for name, side in (("left_tumbling", "L"), ("righ_tumbling", "R")):
        lead = mirror(side)            # rolling right, the left leg and arm swing over the body
        m = Move(name, "standard", f"A sideways roll to the {'left' if side == 'L' else 'right'}: lie on the back, "
                 f"the {'right' if side == 'L' else 'left'} leg swings up and across while the arms push down "
                 "behind, rolling it over its side onto its front, then it gets up."
                 + (" (The name keeps the original's spelling: programs call it.)" if side == "R" else ""),
                 floor=True, review=rev)
        lie_on_back(m)
        m.joints({f"{lead}_hip_pitch": 60.0, f"{lead}_knee": 0.0, f"{lead}_hip_roll": 30.0,
                  f"{lead}_shoulder_pitch": -90.0, f"{lead}_shoulder_roll": 15.0,
                  f"{side}_shoulder_pitch": -90.0}, 10, 600)
        m.joints({**legs_bent(0, 0, 0), **arms_at(0, 20, 0)}, 6, 600)
        m.joints(arms_at(-30, 45, 0), 3, 500)
        front_getup(m, stand_angles)
        mv[name] = m

    m = Move("handstanding", "standard", "Hands down: squat, hands on the floor in front, the hips rise with "
             "straight legs (a pike), held; then down onto its front and up. Not a real handstand: the "
             "RoboNova's arms are too weak for one.", floor=True, review=rev)
    m.joints({**tuck, **arms_at(60, 14, 20)}, 6, 200)
    m.joints(arms_at(90, 14, 0), 6, 300)
    m.joints(legs_bent(100, 10, 30), 4, 1500)
    m.joints({**legs_bent(0, 0, 0), **arms_at(90, 15, 90)}, 4, 800)               # down onto its front
    front_getup(m, stand_angles)
    mv["handstanding"] = m
    return mv


# ---- exercises (the names are the old demo's; the moves are this project's) ---------------------
def exercises(st):
    mv = {}
    rev_floor = "a floor move: only the physics simulation and the robot (held, on a mat) can tell if it works"
    stand_angles = {k: v for k, v in st.angles().items() if k in BODY_JOINTS}

    def arm_seq(name, notes, seq, speed, hold=0, repeat=1, base=st):
        m = Move(name, "standard", notes)
        for _ in range(repeat):
            for L, R in seq:
                m.add(standing_arms(base, L, R), speed, hold, only=[n for n in BODY_JOINTS if n.endswith(ARM)])
        m.add(st, 8)
        return m

    mv["arm_breathe"] = arm_seq("arm_breathe", "Breathing: arms rise slowly out to the sides and up, then down, three times.",
                                [((0, 90, 0), (0, 90, 0)), ((0, 150, 0), (0, 150, 0)), (ARMS_DOWN, ARMS_DOWN)],
                                3, 300, repeat=3)
    mv["shoulder_shrug_fwd"] = arm_seq("shoulder_shrug_fwd", "Shoulder rolls forward: arms swing forward and round, four times.",
                                       [((30, 25, 20), (30, 25, 20)), ((15, 35, 20), (15, 35, 20)), (ARMS_DOWN, ARMS_DOWN)],
                                       8, repeat=4)
    mv["shoulder_shrug_bck"] = arm_seq("shoulder_shrug_bck", "Shoulder rolls back: arms swing back and round, four times.",
                                       [((-25, 25, 20), (-25, 25, 20)), ((-10, 35, 20), (-10, 35, 20)), (ARMS_DOWN, ARMS_DOWN)],
                                       8, repeat=4)
    mv["peek_a_boo"] = arm_seq("peek_a_boo", "Peek-a-boo: hands up over the face, then open wide, three times.",
                               [((90, 15, 90), (90, 15, 90)), ((60, 80, 30), (60, 80, 30))], 10, 600, repeat=3)
    mv["fast_arms"] = arm_seq("fast_arms", "Quick arms: up, out, forward, down, twice.",
                              [(ARMS_UP, ARMS_UP), (ARMS_OUT, ARMS_OUT), (ARMS_FWD, ARMS_FWD), (ARMS_DOWN, ARMS_DOWN)],
                              14, repeat=2)
    mv["fast_arms1"] = arm_seq("fast_arms1", "Quick arms, crossing: one up while the other goes forward, four times.",
                               [(ARMS_UP, ARMS_FWD), (ARMS_FWD, ARMS_UP)], 14, repeat=4)
    mv["fast_arms2"] = arm_seq("fast_arms2", "Quick arms, alternating: one out while the other is down, four times.",
                               [(ARMS_OUT, ARMS_DOWN), (ARMS_DOWN, ARMS_OUT)], 14, repeat=4)
    circle = [((60, 40, 0), (60, 40, 0)), ((0, 90, 0), (0, 90, 0)), ((-40, 40, 0), (-40, 40, 0)), ((0, 15, 0), (0, 15, 0))]
    mv["arm_circles"] = arm_seq("arm_circles", "Arm circles: forward, out, back and down, three times.", circle, 10, repeat=3)
    mv["rapid_cong"] = arm_seq("rapid_cong", "Rapid claps: hands meet in front and part, six times.",
                               [((90, 5, 30), (90, 5, 30)), ((90, 40, 30), (90, 40, 30))], 15, repeat=6)
    mv["rapid_armout"] = arm_seq("rapid_armout", "Rapid punches out to the sides, alternating, six times.",
                                 [((0, 90, 0), (0, 25, 90)), ((0, 25, 90), (0, 90, 0))], 15, repeat=6)
    mv["rapid_armfwd"] = arm_seq("rapid_armfwd", "Rapid punches forward, alternating, six times.",
                                 [(ARMS_FWD, (40, 14, 90)), ((40, 14, 90), ARMS_FWD)], 15, repeat=6)

    for name, side in (("combine_legsl", "L"), ("spread_legsr", "R")):
        m = Move(name, "any", f"{'Brings the left foot in beside the right' if side == 'L' else 'Spreads the right foot out'} "
                 "(a narrow or wide stance), and back.")
        dx = 10 if side == "L" else 18
        p = m.add(balanced(Pose(KNEE_WALK), "both"), 6)
        p = step(m, p, side, dx=dx, settle_ms=300)
        p = m.add(balanced(p, "both"), 5, 500)
        p = step(m, p, side, dx=-dx, settle_ms=300)
        m.add(centred(p), 6)
        m.add(st, 6)
        mv[name] = m

    for name, first in (("hip_gyrationsl", "L"), ("hip_gyrationsr", "R")):
        m = Move(name, "standard", f"Hip circles, starting {'left' if first == 'L' else 'right'}: the body moves "
                 "over the left foot, forward, over the right, back, twice.")
        order = ("L", "fwd", "R", "back") if first == "L" else ("R", "fwd", "L", "back")
        for _ in range(2):
            for o in order:
                if o in ("L", "R"):
                    m.add(balanced(st, o), 4, 300)
                else:
                    m.add(balanced(st, "both", lean_y=8 if o == "fwd" else -8), 4, 300)
        m.add(st, 6)
        mv[name] = m

    m = Move("arch_stretch", "standard", "A stretch: arms up, then a small lean back, held, and back up.")
    p = m.add(standing_arms(st, ARMS_UP, ARMS_UP), 5, 500)
    lean = standing_arms(Pose(), ARMS_UP, ARMS_UP)
    lean.pitch = -8.0
    m.add(balanced(lean, "both"), 3, 1500)
    m.add(p, 4)
    m.add(st, 6)
    mv["arch_stretch"] = m

    m = Move("bendover", "standard", "Bends over, reaching the hands down towards the toes, twice.")
    for _ in range(2):
        b = Pose(KNEE_STAND + 25)
        b.pitch = 35.0
        b.arms = {"L": (80, 12, 0), "R": (80, 12, 0)}
        m.add(balanced(b, "both"), 4, 800)
        m.add(st, 4, 300)
    mv["bendover"] = m

    m = Move("leg_touch", "standard", "Touches the knees: bends, hands to the knees, and up, three times.")
    for _ in range(3):
        b = Pose(KNEE_STAND + 30)
        b.pitch = 25.0
        b.arms = {"L": (45, 14, 25), "R": (45, 14, 25)}
        m.add(balanced(b, "both"), 6, 400)
        m.add(st, 6)
    mv["leg_touch"] = m

    m = Move("leg_glide", "standard", "Leg glides: each foot slides out to the side and back, twice each.")
    p = st
    for side in ("L", "R", "L", "R"):
        sgn = -1 if side == "L" else 1
        p = m.add(weight_on(p, mirror(side)), 6)
        p = m.add(lifted(p, side, mm=6, dx=sgn * 30), 5, 400)
        p = m.add(put_down(lifted(p, side, mm=6, dx=-sgn * 30), side), 5)
        p = m.add(centred(p), 6)
    m.add(st, 6)
    mv["leg_glide"] = m

    def lying(name, notes, frames):
        """Down onto its back (lie_on_back), the exercise; it stays lying there."""
        m = Move(name, "standard", notes + " Lies down on its back first and stays there.", floor=True, review=rev_floor)
        lie_on_back(m)
        for ang, sp, hold in frames:
            m.joints(ang, sp, hold)
        return m

    mv["crunches"] = lying("crunches", "Crunches: lying on its back, knees up, the chest curls towards the knees, four times.",
                           [({**legs_bent(70, 100, 30), **arms_at(0, 160, 90)}, 6, 300)]
                           + [(legs_bent(100, 100, 30), 7, 300), (legs_bent(70, 100, 30), 7, 300)] * 4)
    mv["lay_leglift"] = lying("lay_leglift", "Leg lifts: lying on its back, straight legs rise to about 60 degrees and down, four times.",
                              [(legs_bent(60, 0, 0), 5, 300), (legs_bent(0, 0, 0), 5, 300)] * 4)
    mv["bridge_leglift"] = lying("bridge_leglift", "A bridge: lying on its back, knees up, hips lift, one leg straightens, both sides.",
                                 [(legs_bent(60, 100, 30), 6, 300),
                                  (legs_bent(10, 90, 60), 5, 600),
                                  ({"L_knee": 0.0, "L_hip_pitch": 10.0}, 5, 800),
                                  ({"L_knee": 90.0, "L_hip_pitch": 10.0}, 5, 300),
                                  ({"R_knee": 0.0, "R_hip_pitch": 10.0}, 5, 800),
                                  ({"R_knee": 90.0, "R_hip_pitch": 10.0}, 5, 300),
                                  (legs_bent(0, 0, 0), 5, 300)])
    m = Move("kneelingleglift", "standard", "Kneeling leg lifts: down onto the knees and hands, each leg lifts "
             "back, twice each. Stays on the floor.", floor=True, review=rev_floor)
    m.joints({**crouch_angles(KNEE_SIT), **arms_at(60, 14, 20)}, 6, 200)
    m.joints({**legs_bent(90, 90, 0), **arms_at(90, 14, 0)}, 5, 400)            # on hands and knees
    for _ in range(2):
        for s in "LR":
            m.joints({f"{s}_hip_pitch": -15.0, f"{s}_knee": 10.0}, 5, 600)
            m.joints({f"{s}_hip_pitch": 90.0, f"{s}_knee": 90.0}, 5, 300)
    mv["kneelingleglift"] = m
    del stand_angles
    return mv


def main():
    if "stance" in sys.argv:
        st = stance()
        ang = st.angles()
        print(f"stand height {Pose().raise_mm} mm; standing pose servos: {raw(ang)}")
        print({k: round(v, 1) for k, v in ang.items() if k in BODY_JOINTS})
        print(ROBOT.check([v if v is not None else 100 for v in raw(ang)]))
        return
    for name, m in design().items():
        print(f"{name:20s} {len(m.steps):3d} frames  start {m.start}")


if __name__ == "__main__":
    main()
