#!/usr/bin/env python3
"""Every library move on the robot's variants, in the physics simulation (each variant's weights from its
add-ons: weights.py, proposal 0091); the Experiments tab's + Move check asks for them.

    .venv/Scripts/python.exe Software/Simulation/physics/matrix.py --variant stock,current
    .venv/Scripts/python.exe Software/Simulation/physics/matrix.py forward_walk wave --variant stock
    .venv/Scripts/python.exe Software/Simulation/physics/matrix.py --variant current --moves bow_pose

Some moves or variants only: those cells are worked out again and the rest of results.json is
kept, except a variant the robot no longer has: its cells leave it. The Control Room's Experiments page schedules it (batch.py, "+ Move check").

Writes results.json (read by the Control Room's Move library) and results.md (the table). For
each move and variant:
  up      a standing move that stays up (the body never tipped past 60 degrees) and ends upright
  FALLS   a standing move that tips over
  stands  a get-up that ends standing;  fails: a get-up that doesn't
  floor   a floor move's end (on its back, front or side; or standing)
  -       the move isn't valid for the variant (needs a part it hasn't got, or one is in the way)
A flying robot (robot.json paths.flights, proposal 0083) flies each of its flights instead (flight.py):
  flies           stays in its box, never tipped past 30 degrees, landed where it was sent, thrust to spare
  can't lift off  its thrust is less than its weight (nothing flown)
  LEAVES THE BOX, TIPS, LANDS OFF, NO HEADROOM: what went wrong (more than one, comma-separated)
with each variant's hover sheet (thrust to weight, hover throttle, amps, minutes) in results.json "hover".
A wheeled robot (robot.json paths.drives, proposal 0084) drives each of its drives (drive.py):
  drives          stayed on its wheels, and its mapper's profile agrees (its full-lock circle, its stop)
  TIPS, PROFILE OFF: what went wrong; each cell's measures in results.json "details".
An arm (robot.json paths.arm_moves with a model, proposal 0085) plays each of its moves (arm_physics.py):
  holds           every servo under its margin, only the gripper touching the desk
  carries <g> g   a carrying move: the heaviest of its payloads it does that with, holding it
  OVER TORQUE, HITS THE DESK, DROPS IT: what went wrong (at the lightest payload it fails at); "details" as above.
The mapper's moves, measured (proposal 0089, measure.py): each move of the robot's profile with a "physics"
field, 10 runs on each variant with the estimates varied; its verdict (passes: 9 of 10) and numbers (dx, dy, dth,
time_s and their spread sx, sth) in results.json "measured", by move and variant, for the arena simulator.
Get-ups start lying down (backward_standup on its back, forward_standup on its front);
everything else starts standing in the standard pose. A simulation is evidence, not proof
(physics.py: masses, friction and servo speed are estimates).
"""

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import physics as P   # noqa: E402
import cells          # noqa: E402  (each cell's fingerprint, saved for the freshness check)

# the robot: ROBOT=<folder> (default Humanoid/RoboNova1); it reads its moves and variants, and writes
# results.json and results.md into its own folder (robot.json "paths.physics_results")
RB = P.robots.robot()
FLYING = cells.flying(RB)                  # its flights are its moves (flight.py)
DRIVING = cells.driving(RB)                # its drives are its moves (drive.py)
ARMING = cells.arming(RB)                  # its arm moves as they are (arm_physics.py)
if not (FLYING or DRIVING or ARMING):
    P.use_robot()
LIB = RB.path("flights") if FLYING else RB.path("drives") if DRIVING else RB.path("arm_moves") if ARMING else P.LIB
OUT = RB.path("physics_results")


start_of = P.start_of        # a get-up starts lying down (physics.py)


verdict = P.verdict          # up, FALLS, stands, fails, floor: ... (physics.py)


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("moves", nargs="*", help="library moves (default: every one)")
    ap.add_argument("--moves", dest="more", default="", help="library moves, comma-separated (as the ones above)")
    ap.add_argument("--variant", default="", help="the robot's variants, comma-separated (default: every one)")
    ap.add_argument("--table", action="store_true", help="only write results.md again from results.json (nothing simulated)")
    ap.add_argument("--whatif", help='a what if, {"name", "addons"} as JSON: measure its mapper moves only, on the weights '
                    'its add-ons give, into results.json "measured_whatifs" (proposal 0089)')
    a = ap.parse_args()
    if a.whatif:
        measure_whatif(json.loads(a.whatif))
        return
    if a.table:
        write_md(json.load(open(os.path.join(OUT, "results.json"), encoding="utf-8")))
        print("results.md written again from results.json")
        return
    lib = cells.moves(RB)
    all_variants = RB.variants()
    want = [v for v in a.variant.split(",") if v]
    only = a.moves + [m for m in a.more.split(",") if m]
    unknown = [x for x in want if x not in all_variants] + [x for x in only if x not in {m["name"] for m in lib}]
    if unknown:
        sys.exit(f"not a variant or library move: {', '.join(unknown)}")
    variants = [k for k in all_variants if not want or k in want]
    out_path = os.path.join(OUT, "results.json")
    partial = bool(only or want)
    res = json.load(open(out_path, encoding="utf-8")) if partial and os.path.isfile(out_path) else {}
    res.pop("builds", None)                      # the old builds' names (before proposal 0091 step 4c)
    res.setdefault("about", "physics.py on every move and robot variant (matrix.py)")
    res.setdefault("moves", {})
    res.setdefault("cells", {})
    if FLYING:
        import flight
        res["kind"] = "flights"
        res.setdefault("hover", {})
    if DRIVING:
        import drive
        res["kind"] = "drives"
        res.setdefault("details", {})
    if ARMING:
        import arm_physics
        res["kind"] = "arm"
        res.setdefault("details", {})
    common = cells.common_hash(RB)               # as it was when it started
    made_from = cells.made_from(RB)
    t0 = time.time()
    for mv in lib:
        if only and mv["name"] not in only:
            continue
        row = dict(res.get("moves", {}).get(mv["name"], {})) if want else {}   # other variants' cells kept
        fps = dict(res["cells"].get(mv["name"], {})) if want else {}
        for v in variants:
            ok = cells.valid(RB, mv, v)
            fps[v] = cells.cell(common, mv, v, cells.stands(RB, v), ok)
            if not ok:
                row[v] = "-"
                continue
            if FLYING:
                c = flight.check(RB.name, v, mv)
                row[v], res["hover"][v] = c["verdict"]["word"], c["hover"]
                continue
            if DRIVING:
                c = drive.check(RB.name, v, mv)
                row[v] = c["verdict"]["word"]
                res["details"].setdefault(mv["name"], {})[v] = {"why": c["verdict"]["why"], "measures": c["verdict"]["measures"]}
                continue
            if ARMING:
                c = arm_physics.check(RB.name, v, mv)
                row[v] = c["verdict"]["word"]
                res["details"].setdefault(mv["name"], {})[v] = {"why": c["verdict"]["why"], "runs": c["runs"]}
                continue
            r = P.run(mv["name"], start_of(mv["name"]), variant=v, after=P.MATRIX_AFTER)
            row[v] = verdict(mv, r)
            if r["end"].get("backpack_max_N"):
                row[v] += f" ({float(r['end']['backpack_max_N']):.0f} N on the backpack)"
        res["moves"][mv["name"]] = row
        res["cells"][mv["name"]] = fps
        print(f"{mv['name']:22s} " + "  ".join(f"{b}:{v.split(' (')[0]}" for b, v in row.items()), flush=True)
    import measure                               # the mapper's moves, measured (measure.py, proposal 0089)
    meas = res.get("measured", {}) if partial else {}
    for name in measure.measured_moves(RB):
        checks = measure.profile(RB)["moves"][name]["physics"]
        ran = [c for c in (checks if isinstance(checks, list) else [checks]) if isinstance(c, str)]   # library moves
        if only and not set(ran) & set(only):    # some moves only: the mapper moves that ran one of them
            continue
        row = dict(meas.get(name, {}))
        for v in variants:
            row[v] = measure.measure(RB, v, name)
            row[v]["checks"] = ran or None                                       # its library moves (a walker's)
            row[v]["checks_hash"] = cells.checks_hash(RB, checks)                # as they were: stale if rebuilt
        meas[name] = {k: x for k, x in row.items() if k in all_variants}
        print(f"measured {name:14s} " + "  ".join(f"{k}:{'passes' if x['passes'] else 'FAILS'} {x['dx'] * 100:.1f} cm"
                                                 for k, x in meas[name].items()), flush=True)
    res["measured"] = {n: r for n, r in meas.items() if n in measure.measured_moves(RB)}
    if not partial:                              # moves no longer in the library leave the results
        res["cells"] = {k: v for k, v in res["cells"].items() if k in res["moves"]}
    # only the robot's variants: the cells of one it no longer has (or an old build's key) leave the results
    for part in ("moves", "cells"):
        res[part] = {name: {b: v for b, v in row.items() if b in all_variants} for name, row in res[part].items()}
    have = {b for row in res["moves"].values() for b in row}     # the variants it has results for
    res["variants"] = {k: v.get("name", k) for k, v in all_variants.items() if k in have}
    res["made_from"] = made_from
    res["written"] = time.strftime("%Y-%m-%d %H:%M")
    if FLYING:
        res["hover"] = {k: v for k, v in res["hover"].items() if k in all_variants}
        lim = flight.limits(RB)                                  # its robot.json "flight_limits" (proposal 0119 part E)
        res["settings"] = {"box_cm": list(lim["box_cm"]), "max_tilt_deg": lim["max_safe_tilt_deg"],
                           "land_within_cm": lim["land_within_cm"], "headroom": lim["headroom"]}
    elif DRIVING or ARMING:
        res["details"] = {n: {k: d for k, d in row.items() if k in all_variants} for n, row in res["details"].items()
                          if n in res["moves"]}
        res["settings"] = ({"upright": drive.UPRIGHT, "profile_share": drive.PROFILE_SHARE} if DRIVING else
                           {"torque_margin": RB.data["physics"].get("torque_margin", 0.8),
                            "payloads_g": RB.data["physics"].get("payloads_g", [0])})
    else:
        res["settings"] = {"servo_torque_Nm": P.SERVO_TORQUE, "servo_kp": P.SERVO_KP, "loaded_speed": 1 / P.LOADED,
                           "friction": P.FRICTION}
    json.dump(res, open(out_path, "w", encoding="utf-8"), indent=1)
    write_md(res)
    print(f"\n{len(only) if only else len(lib)} moves x {len(variants)} variants in {time.time() - t0:.0f} s -> results.md")


def measure_whatif(w):
    """A what if's mapper moves, measured (measure.py) as if it were a variant, its weights from its add-ons, into
    results.json "measured_whatifs" under its key (physics_ready.whatif_key); everything else in the file kept."""
    sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "Mapping")))
    import measure
    import physics_ready
    import simrun
    rb = simrun.whatif_robot(RB, w)                  # the robot as if fitted with the what if's add-ons
    out_path = os.path.join(OUT, "results.json")
    res = json.load(open(out_path, encoding="utf-8")) if os.path.isfile(out_path) else {}
    got = {}
    for name in measure.measured_moves(RB):
        got[name] = measure.measure(rb, w["name"], name)
        got[name]["checks_hash"] = cells.checks_hash(RB, measure.profile(RB)["moves"][name]["physics"])
        print(f"measured {name:14s} {w['name']}:{'passes' if got[name]['passes'] else 'FAILS'} {got[name]['dx'] * 100:.1f} cm",
              flush=True)
    res.setdefault("measured_whatifs", {})[physics_ready.whatif_key(w)] = got
    json.dump(res, open(out_path, "w", encoding="utf-8"), indent=1)


def write_md(res):
    """results.md: a column per variant."""
    names = res.get("variants") or {}
    b = list(names)
    if res.get("kind") == "flights":
        write_flights_md(res, names, b)
        return
    if res.get("kind") in ("drives", "arm"):
        write_drives_md(res, names, b)
        return
    lines = ["# Physics results: every move on each variant", "",
             "Written by `matrix.py` (MuJoCo, `physics.py`), each variant on the weights its add-ons give "
             "(`weights.py`). **up** stays up; **FALLS** tips over; "
             "**stands** / **fails**: a get-up; **floor**: how a floor move ends; **-**: not valid for "
             "that variant (what the move needs, or what is in the way: the library's `variants`). Evidence, not proof: check on the robot, held.", "",
             "| Variant | " + " | ".join(names.get(k, k) for k in b) + " |", "|---|" + "---|" * len(b),
             "| *its id* | " + " | ".join(f"`{k}`" for k in b) + " |"]
    for name, row in sorted(res["moves"].items()):
        shown = []
        for k in b:
            v = row.get(k, "?")
            shown.append("**FALLS**" if v == "FALLS" else "**fails**" if v == "fails" else v.replace("floor: ends ", "")
                         .replace(" on the backpack", " pack"))
        lines.append(f"| `{name}` | " + " | ".join(shown) + " |")
    falls = {k: sum(1 for r in res["moves"].values() if r.get(k) in ("FALLS", "fails")) for k in b}
    lines += ["", "**Falls or failed get-ups per variant:** " + ", ".join(f"{names.get(k, k)} {n}" for k, n in falls.items()), ""]
    open(os.path.join(OUT, "results.md"), "w", encoding="utf-8").write("\n".join(lines))


def write_flights_md(res, names, b):
    """results.md for a flying robot: each flight on each variant, and each variant's hover sheet."""
    s = res.get("settings", {})
    box = " x ".join(str(x) for x in s.get("box_cm", []))
    lines = ["# Physics results: every flight on each variant", "",
             "Written by `matrix.py` (MuJoCo, `flight.py`), each variant on the weights its add-ons give (`weights.py`). "
             f"**flies**: stayed in its box ({box} cm), never tipped past {s.get('max_tilt_deg')} degrees, landed within "
             f"{s.get('land_within_cm')} cm of where it was sent, thrust {s.get('headroom')} times its weight or more; "
             "**can't lift off**: less thrust than weight; otherwise what went wrong (LEAVES THE BOX, TIPS, LANDS OFF, "
             "NO HEADROOM). Evidence, not proof: every number is a guess until measured.", "",
             "| Variant | " + " | ".join(names.get(k, k) for k in b) + " |", "|---|" + "---|" * len(b),
             "| *its id* | " + " | ".join(f"`{k}`" for k in b) + " |"]
    for name, row in sorted(res["moves"].items()):
        lines.append(f"| `{name}` | " + " | ".join(row.get(k, "?") if row.get(k) in ("flies", "-") else f"**{row.get(k, '?')}**"
                                                     for k in b) + " |")
    hv = res.get("hover", {})

    def sheet(k, field, fmt):
        v = (hv.get(k) or {}).get(field)
        return "-" if v is None else fmt(v)
    lines += ["", "**Hover sheet:**", "", "| | " + " | ".join(names.get(k, k) for k in b) + " |", "|---|" + "---|" * len(b),
              "| weight | " + " | ".join(sheet(k, "weight_g", lambda v: f"{v:g} g") for k in b) + " |",
              "| thrust to weight | " + " | ".join(sheet(k, "ratio", lambda v: f"{v:g}") for k in b) + " |",
              "| hover throttle | " + " | ".join(sheet(k, "throttle", lambda v: f"{v * 100:.0f} %") for k in b) + " |",
              "| amps hovering | " + " | ".join(sheet(k, "amps", lambda v: f"{v:g} A") for k in b) + " |",
              "| minutes hovering | " + " | ".join(sheet(k, "minutes", lambda v: f"{v:g}") for k in b) + " |", ""]
    open(os.path.join(OUT, "results.md"), "w", encoding="utf-8").write("\n".join(lines))


def write_drives_md(res, names, b):
    """results.md for a wheeled robot (each drive on each variant, and what it measured beside its profile's) or an
    arm (each move on each variant, at each payload for a carrying move)."""
    s = res.get("settings", {})
    if res.get("kind") == "arm":
        title, good = "every move on each variant, clamped to a desk", ("holds",)
        legend = ("Written by `matrix.py` (MuJoCo, `arm_physics.py`), each variant on the weights its add-ons give (`weights.py`), "
                  f"its base clamped to a desk. **holds**: every servo under {round(100 * s.get('torque_margin', 0.8))} % of its "
                  "torque, only the gripper touching the desk; **carries** *g* **g**: a carrying move with the heaviest of its "
                  f"payloads ({', '.join(str(g) for g in s.get('payloads_g', []))} g) it does that with, holding it; otherwise "
                  "what went wrong (OVER TORQUE, HITS THE DESK, DROPS IT). Evidence, not proof: every number is a guess until measured.")
    else:
        title, good = "every drive on each variant", ("drives",)
        legend = ("Written by `matrix.py` (MuJoCo, `drive.py`), each variant on the weights its add-ons give (`weights.py`). "
                  f"**drives**: stayed on its wheels (its up axis above {s.get('upright')}) and its mapper's profile agrees; "
                  f"**TIPS**: off its wheels; **PROFILE OFF**: its full-lock circle more than {round(100 * s.get('profile_share', 0))} % "
                  "from the profile's turns, or its stop longer than the profile's stop_m. Evidence, not proof: every number is a "
                  "guess until measured.")
    lines = [f"# Physics results: {title}", "", legend, "",
             "| Variant | " + " | ".join(names.get(k, k) for k in b) + " |", "|---|" + "---|" * len(b),
             "| *its id* | " + " | ".join(f"`{k}`" for k in b) + " |"]
    for name, row in sorted(res["moves"].items()):
        lines.append(f"| `{name}` | " + " | ".join(row.get(k, "?") if row.get(k) in (*good, "-") or row.get(k, "").startswith("carries")
                                                     else f"**{row.get(k, '?')}**" for k in b) + " |")
    lines += ["", "**What each measured:**", ""]
    for name, row in sorted(res.get("details", {}).items()):
        for k in b:
            if row.get(k, {}).get("why"):
                lines.append(f"- `{name}` on {names.get(k, k)}: " + "; ".join(row[k]["why"]))
    lines.append("")
    open(os.path.join(OUT, "results.md"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
