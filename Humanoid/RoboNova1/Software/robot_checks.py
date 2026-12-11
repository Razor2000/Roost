"""The RoboNova's own checks (proposal 0099): what's particular to it, run by the Control Room (Software/checks.py).

Its robot.json names this file (paths.checks); its own code's tests are in its "tests". These were Development/
check_all.py's checks of the RoboNova until 2026-12-01: the developers' check tests the software on the test robots
only (Software/Testbots/), and what is true of this robot as it is now shows on its Checks tab instead.
"""

import json
import os
import subprocess
import sys

import checks   # Software/checks.py: Check (it loads this file, with Software/ on the path)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "roboBasic"))
import regenerate_all   # noqa: E402  (its program maker: the automatic programs and the dart moves, one list)

STRICT_PROGRAMS = [n + ".bas" for n in regenerate_all.AUTOMATIC]
DART_MOVES = regenerate_all.DART_MOVES
# Get-It-Working.bas runs the filmed checks by itself once started (proposal 0116): no dart move in it either
DART_FREE = STRICT_PROGRAMS + ["Get-It-Working.bas"]


def _where(rb, variant, p):
    """A program's file: in the variant's folder, else the first variant's that has it (the filmed checks are programs
    of their own only for a variant without the link, proposal 0116); None if no variant has it."""
    return next((f for v in [variant or rb.main(), *rb.variants()] for f in [os.path.join(rb.programs_dir(v), p)]
                 if os.path.isfile(f)), None)


def _py(rb, *args):
    return subprocess.run([sys.executable, "-I", *args], cwd=rb.dir, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=900)


def programs_strict(rb, variant=None):
    """Its automatic programs use only library moves (check_program.py --strict)."""
    out, bad = [], []
    for p in STRICT_PROGRAMS:
        f = _where(rb, variant, p)
        if not f:
            out.append(f"{p}: in no variant's folder")
            continue
        r = _py(rb, "Simulation/moves/check_program.py", "--bas", f, "--strict")
        summary = next((l for l in r.stdout.splitlines() if l.startswith("Summary")), r.stdout[-200:])
        (out if r.returncode == 0 else bad).append(f"{p}: {'OK' if r.returncode == 0 else 'FAILED'} ({summary[9:110]})")
    if bad:
        return {"ok": False, "why": bad, "stops": {"programs": [b.split(":")[0] for b in bad]}}
    return True, out


def no_dart_in_auto(rb, variant=None):
    """Hazard G1: the dart moves only behind a deliberate key, never in an automatic program."""
    bad = []
    for p in DART_FREE:
        path = _where(rb, variant, p)
        if not path:
            continue
        with open(path, encoding="latin-1") as f:
            text = f.read().lower()
        bad += [f"{p} includes {m}" for m in DART_MOVES if m in text]
    if bad:
        return {"ok": False, "why": bad, "stops": {"programs": sorted({b.split(" ")[0] for b in bad})}}
    return True, [f"{', '.join(DART_FREE)}: no dart moves (Hazard-Log.md G1)"]


def trigger_only_in_dart_moves(rb, variant=None):
    """Hazard G1: no library move but dart_load and dart_fire may set the dart trigger (ch 16)."""
    with open(rb.path("library"), encoding="utf-8") as f:
        lib = json.load(f)
    bad = [m["name"] for m in lib["moves"] if m["name"] not in ("dart_load", "dart_fire")
           and any(len(fr["servos"]) > 16 and fr["servos"][16] is not None for fr in m["frames"])]
    if bad:
        return {"ok": False, "why": [f"these moves set the dart trigger (ch 16): {', '.join(bad)}"], "stops": {"moves": bad}}
    return True, ["only dart_load and dart_fire set the dart trigger (ch 16)"]


def owner_safe_start(rb, variant=None):
    """Owner-Safe-Start, as converted into the library's moves, moves exactly as the original program did."""
    r = _py(rb, "Simulation/moves/switch_program.py", "--verify",
            "Simulation/moves/library/source/Owner-Safe-Start-2026-11-12.bas", os.path.join(rb.programs_dir(variant), "Owner-Safe-Start.bas"))
    return r.returncode == 0, [r.stdout.strip() or r.stderr.strip()[-300:]]


def simulator_maps(rb, variant):
    """The simulator still maps with this variant: arena E, seed 1, 400 moves; over 80 % covered and finished."""
    import profiles
    import run_sim
    import simrun
    from rnmap.profile import Profile
    arena = run_sim.load(os.path.join(checks.REPO, "Software/Mapping/arenas/arena_e.json"))
    prof = Profile(profiles.load("robonova1"))
    s = run_sim.run(arena, prof, simrun.fit_of({"robot": "robonova1", "variant": variant}), 1, 400)[4]
    ok = s["coverage"] > 0.8 and s["finished"]
    return ok, [f"{variant}, seed 1: coverage {s['coverage']:.0%}, finished {s['finished']}, back at the door "
                f"{s['return_cm']:.0f} cm (expect over 80 %, finished)"]


def sketches_listed(rb, variant=None):
    """Every ESP32 sketch in its folder (Addons/, Software/) is a build in its firmware record."""
    with open(rb.path("firmware"), encoding="utf-8") as f:
        import jsonc
        data = jsonc.loads(f.read())
    listed = {b["file"] for c in data["controllers"] if c["id"] == "esp32" for b in c["builds"]}
    there = {os.path.relpath(os.path.join(root, f), rb.dir).replace("\\", "/")
             for top in ("Addons", "Software") for root, _, fs in os.walk(os.path.join(rb.dir, top))
             for f in fs if f.endswith(".ino")}
    bad = [f"not in firmware.json: {f}" for f in sorted(there - listed)] + [f"listed, not there: {f}" for f in sorted(listed - there)]
    return not bad, bad or [f"{len(there)} ESP32 sketches, each listed"]


CHECKS = [
    checks.Check("sketches-listed", "Every ESP32 sketch in its firmware record", sketches_listed,
                 about="an add-on's sketch the Firmware tab doesn't know about"),
    checks.Check("programs-strict", "Programs use only library moves", programs_strict, stops={"stages": ["moves", "map"]},
                 about="a move outside the library hasn't been balance-checked"),
    checks.Check("no-dart-auto", "No dart moves in automatic programs", no_dart_in_auto, stops={"stages": ["handles"]},
                 about="Hazard G1: the dart only behind a deliberate key"),
    checks.Check("dart-trigger", "Dart trigger only in the dart moves", trigger_only_in_dart_moves,
                 stops={"stages": ["handles"]}, about="Hazard G1"),
    checks.Check("owner-safe-start", "Owner-Safe-Start unchanged in motion", owner_safe_start, slow=True,
                 stops={"stages": ["bringup"], "programs": ["Owner-Safe-Start"]},
                 about="the owner's first program, converted to library moves, must move as the original did"),
    checks.Check("simulator-maps", "Simulator still maps (gyros-head)", lambda rb, v: simulator_maps(rb, "gyros-head"),
                 applies=lambda rb: "gyros-head" in rb.variants(), slow=True, stops={"stages": ["route", "map", "find"]},
                 about="the mapping variant still maps arena E in the simulator"),
]
