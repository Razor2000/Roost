#!/usr/bin/env python3
"""What each of a robot's mapper moves really does, measured in the physics (proposal 0089 step 2, Decision 0047).

    .venv/Scripts/python.exe -I Software/Simulation/physics/measure.py --robot Humanoid/RoboNova1 --variant stock forward_walk
    .venv/Scripts/python.exe -I Software/Simulation/physics/measure.py --robot Car/Example-Car --variant stock

    import measure
    measure.measure(rb, "stock", "forward_walk")   # its verdict and numbers, from RUNS runs

Each move of the robot's mapper profile (robot.json paths.profile) says what the physics runs for it (its
"physics" field, rnmap/profile.py): a walker's library move (or several, a get-up's, that must all pass), a
car's drive step, a quadcopter's flight targets. It's run RUNS times on the variant (its weights from its
add-ons), each run drawing the estimates within their ranges, seeded so the runs repeat (the maintainer,
2026-12-01): every part's mass ±MASS, the floor's friction ±FRICTION, the servos' loaded speed, a car's motor
torque or a quadcopter's thrust ±POWER.

**Where each is measured** (in the robot's own axes when it started: dx forward, dy to its left, dth degrees
turned to its left, time_s): **a walker**'s library move played once from standing in its standard pose
(a get-up from lying down), then the move check's settle (physics.MATRIX_AFTER); the body's change of place
and heading, the move's own time. **A car**'s drive step from standing still, measured the moment its time is
up (or its distance gone), still moving (the maintainer, 2026-12-01). **A quadcopter**'s targets from hovering
at its profile's flight_m (takeoff: from the desk), then SETTLE_S.

**It passes** with its kind's word (a walker up or stands; a car on its wheels; a quadcopter flies: off the desk
if it took off, never tipped past 30 degrees, on the desk if it landed) in at least PASS_OF of its RUNS runs (the
maintainer, 2026-12-01). Its numbers: the median of the runs, and their spread, sx (dx's and dy's, the larger) and
sth (dth's), robust (spread()): one run gone wrong doesn't swamp them. The arena simulator draws each run's own
variation from them (Software/Mapping/simrun.py, run_spreads). Needs MuJoCo.
"""

import argparse
import os
import random
import statistics
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..")))
import jsonc    # noqa: E402  (Software/jsonc.py)
import kinds    # noqa: E402  (Software/kinds.py: how each kind's moves are measured, proposal 0119)
import robots   # noqa: E402  (Software/robots.py)
sys.path.insert(0, HERE)

RUNS, PASS_OF = 10, 9
MASS, FRICTION, POWER = 0.10, 0.20, 0.10
SETTLE_S = 0.5


def draws(rb, variant, move, runs=RUNS):
    """The estimates for each run: [{"mass", "friction", "power"}], seeded by the robot, variant and move."""
    rng = random.Random(zlib.crc32(f"{rb.name}|{variant}|{move}".encode()))
    return [{"mass": 1 + rng.uniform(-MASS, MASS), "friction": 1 + rng.uniform(-FRICTION, FRICTION),
             "power": 1 + rng.uniform(-POWER, POWER)} for _ in range(runs)]


def profile(rb):
    """The robot's mapper profile."""
    return jsonc.load(rb.path("profile"))


def kind_of(rb):
    """How the physics runs its moves: "car", "quadcopter" or "walker" (its kind's "measured_as", Software/kinds.json).
    ValueError for a kind that doesn't map or isn't known: never quietly a walker."""
    return kinds.measured_as(rb)


def _walker(rb, variant, field, d):
    import physics as P
    P.use_robot(rb.name)
    P.ROBOT = rb                                    # a what if's robot (its variants with the what if) stands in
    names = [field] if isinstance(field, str) else list(field)
    lib = {m["name"]: m for m in json_moves(P.LIB)}
    ok, end, secs = True, None, 0.0
    for n in names:
        r = P.run(n, P.start_of(n), variant=variant, after=P.MATRIX_AFTER, friction=P.FRICTION * d["friction"],
                  slow=P.LOADED / d["power"], mass_scale=d["mass"])
        ok = ok and P.verdict(lib[n], r) in ("up", "stands")
        if end is None:
            end, secs = r["end"], r["end"]["move_s"]
    return ok, end["dx_mm"] / 1000, end["dy_mm"] / 1000, end["dth_deg"], secs


def json_moves(path):
    return jsonc.load(path)["moves"]


def _car(rb, variant, field, d):
    import mujoco
    import drive
    c = drive.Car(rb, variant, vary=d)
    c.start()
    sp = field.get("speed_cm_s", 0)
    speed = c.top if sp == "top" else -c.top if sp == "-top" else float(sp) / 100
    steer = float(field.get("steer_deg", 0))
    x0, y0, h0, _, _ = c.pose()
    gone, t, least = 0.0, 0.0, 1.0
    while (t < field["s"]) if "s" in field else (gone < field["cm"] / 100 and t < 60):
        c.command(speed, steer)
        mujoco.mj_step(c.model, c.data)
        _, _, _, up, v = c.pose()
        gone += abs(v) * drive.DT
        t += drive.DT
        least = min(least, up)
    x, y, h, _, _ = c.pose()
    return least >= drive.UPRIGHT, y - y0, -(x - x0), (h - h0 + 180) % 360 - 180, t


def _quad(rb, variant, field, d, role, hover_m):
    import mujoco
    import flight
    q = flight.Quad(rb, variant, vary=d)
    if q.hover()["throttle"] is None:
        return False, 0.0, 0.0, 0.0, 0.0
    rest = q.rest_z()
    up = 0.0 if role == "takeoff" else hover_m
    if up:
        q.start(z=rest + up)
    target, seconds = flight.plan(field, rest, up)
    x0, y0, z0 = (float(v) for v in q.data.xpos[q.body])
    _, _, h0 = q.pose()
    most = 0.0
    for i in range(int(round((seconds + SETTLE_S) / flight.DT))):
        t = i * flight.DT
        now, nxt = target(t), target(t + flight.DT)
        q.set_thrusts(q.control(now, [(b - a) / flight.DT for a, b in zip(now[:3], nxt[:3])]))
        mujoco.mj_step(q.model, q.data)
        most = max(most, q.pose()[1])
    (x, y, z), _, h = q.pose()
    ends = target(seconds)[2] - rest
    ok = most <= q.lim["max_safe_tilt_deg"] and abs((z - rest) - ends) < 0.05
    return ok, y - y0, -(x - x0), (h - h0 + 180) % 360 - 180, seconds


def measure(rb, variant, move, runs=RUNS):
    """One mapper move on one variant: {"passes", "passed" (how many of the runs), "runs", "dx", "dy", "dth", "time_s",
    "sx", "sth"} (metres, degrees, seconds; the means and spreads of every run); None if it has no "physics" field."""
    prof = profile(rb)
    m = prof["moves"][move]
    field = m.get("physics")
    if field is None:
        return None
    kind = kind_of(rb)
    out = []
    for d in draws(rb, variant, move, runs):
        if kind == "car":
            out.append(_car(rb, variant, field, d))
        elif kind == "quadcopter":
            out.append(_quad(rb, variant, field, d, m.get("role"), float(prof.get("flight_m", 0.2))))
        else:
            out.append(_walker(rb, variant, field, d))
    passed = sum(1 for r in out if r[0])
    col = list(zip(*out))
    return {"passes": passed >= min(PASS_OF, runs), "passed": passed, "runs": runs,
            "dx": round(statistics.median(col[1]), 4), "dy": round(statistics.median(col[2]), 4),
            "dth": round(statistics.median(col[3]), 2), "time_s": round(statistics.median(col[4]), 2),
            "sx": round(max(spread(col[1]), spread(col[2])), 4), "sth": round(spread(col[3]), 2)}


def spread(xs):
    """A robust spread: 1.4826 times the median absolute deviation (the standard deviation when the runs are normal),
    so one run that went wrong while staying up (a turn that spun) doesn't swamp the rest."""
    if len(xs) < 2:
        return 0.0
    m = statistics.median(xs)
    return 1.4826 * statistics.median(abs(x - m) for x in xs)


def measured_moves(rb):
    """The robot's mapper moves that have a "physics" field."""
    return [n for n, m in profile(rb)["moves"].items() if "physics" in m] if rb.has("profile") else []


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("moves", nargs="*", help="its mapper moves (default: every one with a physics field)")
    ap.add_argument("--robot", required=True)
    ap.add_argument("--variant", default=None)
    ap.add_argument("--runs", type=int, default=RUNS)
    a = ap.parse_args()
    rb = robots.robot(a.robot)
    v = a.variant or next(iter(rb.variants()))
    for n in a.moves or measured_moves(rb):
        r = measure(rb, v, n, a.runs)
        print(f"{n:16s} " + ("no physics field" if r is None else
              f"{'passes' if r['passes'] else 'FAILS'} ({r['passed']}/{r['runs']})  dx {r['dx'] * 100:.1f} cm  "
              f"dy {r['dy'] * 100:.1f} cm  dth {r['dth']:.1f}  {r['time_s']} s  sx {r['sx'] * 100:.2f} cm  sth {r['sth']:.2f}"))


if __name__ == "__main__":
    main()
