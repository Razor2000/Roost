"""Physics before the arena (proposal 0089, Decision 0047): which of a robot's mapper moves an arena run may use.

    import physics_ready
    r = physics_ready.check(rb, "stock")            # rb: a robots.Robot; moves: the run's move set (default: its profile's)
    r["ready"], r["refused"], r["needs_check"], r["moves"], r["left_out"], r["numbers"]

An arena simulation runs only on moves the physics check passed, moved by what the physics measured:

- **No physics model, no arena simulation:** a robot that maps needs a model (robot.json paths.urdf) and a move
  check (a move library, flights or drives) with somewhere for its results (paths.physics_results). Refused,
  saying so.
- **Its results must be there and up to date** (results.json "measured", made from what the robot is made from
  now: Simulation/physics/cells.py; a walker's each measured on the library moves it ran as they are now,
  cells.checks_hash, so a rebuilt library makes them out of date). If not, or a move with a "physics" field has no verdict for this variant,
  it needs its move check first: `needs_check` names the moves (the queue puts the move check ahead of the
  experiment); nothing is refused for that.
- **Only the moves that passed** (measured in 9 of 10 runs, Simulation/physics/measure.py). A move that failed,
  or has no "physics" field, is left out, with why. **Except a get-up** (role recover): one failing or with no
  check refuses the run, since a fall in it could never be recovered.
- **What's left must drive it,** by kind (the maintainer, 2026-12-01): a walker (a humanoid, a spider) forward
  and a turn each way; a car forward, backward and a turn each way; a quadcopter takeoff, land, forward and a
  turn each way. Else refused, naming what's missing.

`numbers` are the passing moves' measured dx, dy, dth, time_s, sx, sth, which the arena run uses in place of the
profile's guesses (the run itself keeps a spread never below the profile's). No MuJoCo needed.
"""

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import jsonc    # noqa: E402  (Software/jsonc.py)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "Simulation", "physics")))
import cells    # noqa: E402  (what a robot's physics results are made from)

CHECKS = ("library", "flights", "drives")
MUST = {"walker": ("forward", "turn left", "turn right"),
        "car": ("forward", "backward", "turn left", "turn right"),
        "quadcopter": ("takeoff", "land", "forward", "turn left", "turn right")}


def kind_of(rb):
    """walker, car or quadcopter: what its kind must keep."""
    k = rb.data.get("kind", "")
    return k if k in ("car", "quadcopter") else "walker"


def whatif_key(whatif):
    """A what if's key in its robot's results ("measured_whatifs"): its add-ons decide its weights, not its name."""
    text = json.dumps(whatif.get("addons", []), sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def results(rb):
    """Its saved physics results (results.json), or None."""
    path = os.path.join(rb.path("physics_results"), "results.json")
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _role(name, m, number):
    """What a move does for the kind's must-haves: its role, a turn by which way it turns."""
    if m["role"] != "turn":
        return m["role"]
    dth = number["dth"] if number else m.get("dth", 0)
    return "turn left" if dth > 0 else "turn right" if dth < 0 else "turn"


def check(rb, variant, moves=None, whatif=None):
    """Which of its mapper moves an arena run of this variant may use. Returns {"ready", "refused" (why, or None),
    "needs_check" (moves whose move check is missing or out of date), "moves" (usable), "left_out" ({move: why}),
    "numbers" ({move: measured})}. whatif ({"name", "addons"}): a what if's run, its moves measured with its own
    add-ons' weights (results.json "measured_whatifs", by whatif_key: the maintainer, 2026-12-01)."""
    out = {"ready": False, "refused": None, "needs_check": [], "moves": [], "left_out": {}, "numbers": {}}
    if not rb.has("profile"):
        out["refused"] = "no mapper profile"
        return out
    prof = jsonc.load(rb.path("profile"))
    if prof.get("maps") is False:
        out["refused"] = "it doesn't map (its profile says \"maps\": false)"
        return out
    if not (rb.has("urdf") and rb.has("physics_results") and any(rb.has(k) for k in CHECKS)):
        out["refused"] = "no physics model (a model, a move check and somewhere for its results: proposal 0089)"
        return out
    names = list(moves) if moves is not None else list(prof["moves"])
    res = results(rb)
    measured = (res or {}).get("measured", {})
    if whatif is not None:                              # a what if's own measured moves, as if it were a variant
        own = (res or {}).get("measured_whatifs", {}).get(whatif_key(whatif), {})
        measured = {m: {variant: r} for m, r in own.items()}
    fresh = bool(res) and res.get("made_from") == cells.made_from(rb)
    def current(n):                                     # measured, and on the library moves it ran as they are now
        got = measured.get(n, {}).get(variant)
        want = cells.checks_hash(rb, prof["moves"][n]["physics"])
        return got is not None and (want is None or got.get("checks_hash") == want)
    out["needs_check"] = [n for n in names if "physics" in prof["moves"][n] and (not fresh or not current(n))]
    if out["needs_check"]:
        return out
    for n in names:
        m = prof["moves"][n]
        got = measured.get(n, {}).get(variant)
        why = ("no physics check (its profile move has no \"physics\" field)" if "physics" not in m
               else None if got["passes"] else f"fails in the physics ({got['passed']} of {got['runs']} runs pass)")
        if why and m["role"] == "recover":
            out["refused"] = f"its get-up {n} {why}: a fall could never be recovered"
            return out
        if why:
            out["left_out"][n] = why
        else:
            out["moves"].append(n)
            out["numbers"][n] = {k: got[k] for k in ("dx", "dy", "dth", "time_s", "sx", "sth")}
    have = {_role(n, prof["moves"][n], out["numbers"][n]) for n in out["moves"]}
    missing = [r for r in MUST[kind_of(rb)] if r not in have]
    if missing:
        out["refused"] = "what's left can't drive it: no " + ", no ".join(missing) + " move"
        return out
    out["ready"] = True
    return out
