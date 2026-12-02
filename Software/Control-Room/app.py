"""The Control Room's Python side: runs in the browser under Pyodide, alongside the unchanged
mapping core (Software/Mapping/rnmap/) and run_robot.py's simulated robot.

The page (index.html) does the robot link (Web Serial or the demo), the buttons and the
screen; this module does the map and the next move, exactly as run_robot.py does on the PC.
Plain standard-library Python, so it can also be tested on the PC (test_app.py).
"""

import json
import os

from rnmap.mapper import Mapper
from rnmap.explorer import Explorer, goal_points
from rnmap.png import render, key as map_key
from rnmap.profile import Profile
from rnmap.sim import Arena, MODELS, HEADING, FIXES, kits_of_fit
from rnmap.score import score
from run_robot import SimLink
import jsonc    # JSON with // comments (Software/jsonc.py; the page copies it in beside this file)


class Session:
    """One mapping session: a robot profile, an arena (bounds and start), a mapper and an
    explorer. Feed it every line the robot sends; ask it for the next move."""

    def __init__(self, profile_json, arena_json, fit=None, look=0, mode=None):
        """fit: what the demo robot is fitted with (a variant's fit as JSON text or a dict, fit_json() gives it), whose
        moves are the robot's own; None for a real robot. mode: None or "map" (map mode), "route" (the arena's route
        in order) or "find" (its finish)."""
        self.fit = json.loads(fit) if isinstance(fit, str) and fit else (fit or None)
        self.profile = Profile(jsonc.loads(profile_json))
        if not self.profile.maps:
            raise ValueError(f"{self.profile.name} doesn't map (its profile says \"maps\": false)")
        arena_d = self.arena_d = jsonc.loads(arena_json)
        self.arena = Arena(arena_d)
        self.mapper = Mapper(self.arena.map_bounds, self.arena.start, self.profile)
        self.explorer = Explorer(self.arena.explore_bounds, self.profile, (self.fit or {}).get("moves"), look=look,
                                 route=goal_points(arena_d, mode), drops=self.arena.drops)
        self.done = False
        self.demo = None

    # ---- changed while connected (the map so far is kept)
    def set_mode(self, mode=None):
        """Another mode from here on: None or "map", "route" or "find". What's been mapped
        and visited is kept; the route's progress starts again from where the robot is (set
        here, not in rnmap/explorer.py, so the saved simulation results stay up to date)."""
        e = self.explorer
        e.route = [tuple(p[:2]) for p in (goal_points(self.arena_d, mode) or [])]
        e.route_moves, e.route_best, e.route_done = 0, None, []
        e.queue, e.target, e.recent = [], None, []
        e.phase = "route" if e.route else "explore"
        self.done = False

    def set_look(self, look=0):
        self.explorer.look = look

    # ---- the robot's lines in
    def feed(self, line):
        self.mapper.feed(line.strip())

    # ---- what to do next
    def next_letter(self):
        """The next move's command letter, or "" when exploring is finished (back at the start)."""
        mv = self.explorer.next_move(self.mapper)
        if mv is None:
            self.done = True
            return ""
        return self.profile.codes.get(mv, "")

    # ---- pictures and numbers out
    def png(self, plan=False):
        """The map; plan=True (nothing connected yet) also draws the arena's walls as described."""
        if self.demo:
            return bytes(render(self.mapper, self.arena.segs, self.demo.robot.path))
        return bytes(render(self.mapper, self.arena.segs if plan else None, None))

    def key(self, plan=False):
        """What each colour in png()'s map means, only those in it: JSON [[colour, what]]."""
        segs = self.arena.segs if (self.demo or plan) else None
        return json.dumps(map_key(self.mapper, segs, self.demo.robot.path if self.demo else None))

    def status(self):
        m = self.mapper
        s = {"moves": m.moves, "x_cm": round(m.x * 100, 1), "y_cm": round(m.y * 100, 1),
             "heading_deg": round(m.th * 57.29578, 1), "done": self.done,
             "phase": self.explorer.phase,
             "route": [r for _, r in self.explorer.route_done], "route_left": len(self.explorer.route)}
        if self.demo:
            r = self.demo.robot
            s["score"] = score(m, self.arena, (r.x, r.y))
        return json.dumps(s)

    def moves_json(self):
        """The profile's moves and commands, for the Direct control buttons."""
        mv = {n: {"code": o.get("code"), "role": o["role"]} for n, o in self.profile.moves.items()}
        return json.dumps({"name": self.profile.name, "kind": self.profile.kind, "moves": mv,
                           "commands": self.profile.commands, "flies": self.profile.flies,
                           "takeoff": self.profile.first_of("takeoff"), "land": self.profile.first_of("land")})

    # ---- the demo robot (run_robot.py's simulated robot, speaking the real protocol)
    def start_demo(self, seed=1):
        """The demo robot, fitted as this session's fit says (Software/Links/transports/sim.py; ValueError, saying why,
        for one it can't speak)."""
        if not self.fit:
            raise ValueError("the demo robot needs a fit: a variant's (fit_json)")
        self.demo = SimLink()
        self.demo.open({"arena": self.arena, "profile": self.profile, "fit": self.fit, "seed": int(seed)})

    def demo_send(self, letter):
        self.demo.send(letter)
        lines = []
        while True:
            line = self.demo.readLine(0)
            if line is None:
                break
            lines.append(line)
        return "\n".join(lines)


_FITS = None


def fits():
    """fits.json (Software/Mapping/make_fits.py): every mapping robot's variants' fits, for the page. Found beside
    this file in the page's Python (/app/), else in Software/Mapping/."""
    global _FITS
    if _FITS is None:
        here = os.path.dirname(os.path.abspath(__file__))
        at = next(p for p in (os.path.join(here, "fits.json"), os.path.join(here, "..", "Mapping", "fits.json")) if os.path.isfile(p))
        _FITS = jsonc.load(at)
    return _FITS


def robot_fits(profile_file, kind):
    """The fits a profile runs: its own robot's variants, or (a profile with no robot folder) its kind's demo
    robot's. (profile name, {"robot", "main", "variants": {id: {"name", "fit"}}}), or (None, None) for a
    robot that has none (an arm)."""
    name = profile_file[:-5] if profile_file.endswith(".json") else profile_file
    d = fits()
    if name not in d["robots"]:
        name = d["kinds"].get(kind)
    return (name, d["robots"][name]) if name in d["robots"] else (None, None)


def fit_json(profile_file, kind, variant):
    """The fit of a profile's variant (robot_fits), as JSON text for Session; "" if there is none."""
    _, r = robot_fits(profile_file, kind)
    v = r["variants"].get(variant) if r else None
    return json.dumps(v["fit"]) if v else ""


def variants_json(profile_file, kind):
    """What the Control Room's demo robot can be fitted with, for its menu and the variants' dialog: the variants of
    robot_fits, each with its sensors, heading, fix and moves, whether the demo robot can speak it ("demo", else
    "why" not), and the simulator's heading and fix tables (sensors.json). JSON."""
    name, r = robot_fits(profile_file, kind)
    out = []
    for vid, v in (r["variants"] if r else {}).items():
        f = v["fit"]
        try:
            SimLink.models(f)
            why = ""
        except ValueError as e:
            why = str(e)
        read_fit, not_read = SimLink.readable(f)        # the sensors its program reads; the rest named (proposal 0094)
        sensors = []
        for k in kits_of_fit(read_fit):
            if k["type"] == "none":
                continue
            part = MODELS["sensors"][k["part"]]
            pans = k["pans"]
            sensors.append({"part": k["part"], "name": part["name"], "type": k["type"], "half": k["half"], "min": k["min"],
                            "max": k["max"], "readings": len(pans), "pan_from": round(min(pans), 1), "pan_to": round(max(pans), 1),
                            "height": k["height"], "scan_s": round(k["scan_s"], 2)})
        out.append({"id": vid, "name": v["name"], "main": vid == r["main"], "demo": not why, "why": why, "sensors": sensors, "not_read": not_read,
                    "heading": f["heading"], "fix": f["fix"], "moves": f["moves"], "not_simulated": f["not_simulated"]})
    return json.dumps({"profile": name, "robot": r["robot"] if r else "", "variants": out, "heading": HEADING, "fixes": FIXES})


def validate_profile(text):
    """Check an edited robot profile with the same code that loads it (rnmap/profile.py), and
    that the explorer can drive it. Returns {"ok", "errors", "summary"} as JSON."""
    try:
        d = jsonc.loads(text)
    except ValueError as e:
        return json.dumps({"ok": False, "errors": [f"not valid JSON: {e}"]})
    errors = []
    try:
        prof = Profile(d)
        for name in list(prof.variants) if prof.maps else []:     # a robot that doesn't map: no explorer
            try:
                prof.variant(name)
                Explorer([0, 0, 1, 1], prof, name)
            except Exception as e:
                errors.append(f"variant '{name}': {e}")
    except Exception as e:
        return json.dumps({"ok": False, "errors": [str(e)]})
    return json.dumps({"ok": not errors, "errors": errors,
                       "summary": f"{prof.name}: {len(prof.moves)} moves, {len(prof.variants)} variant(s), "
                                  f"letters {''.join(sorted(prof.codes.values()))}"})


def validate_arena(text):
    """Check an edited arena: parses with rnmap/sim.py's Arena, the start is inside the map, the
    robot fits at the start, and the route is a list of [x, y] inside the map (a waypoint too
    close to a wall or box is noted: a route run skips one it can't reach)."""
    try:
        d = jsonc.loads(text)
    except ValueError as e:
        return json.dumps({"ok": False, "errors": [f"not valid JSON: {e}"]})
    errors = []
    try:
        a = Arena(d)
    except Exception as e:
        return json.dumps({"ok": False, "errors": [f"{type(e).__name__}: {e}"]})
    x0, y0, x1, y1 = a.map_bounds
    sx, sy = a.start[0], a.start[1]
    if not (x0 <= sx <= x1 and y0 <= sy <= y1):
        errors.append("the start is outside map_bounds")
    if a.collides(sx, sy, 0.09):
        errors.append("the start is too close to a wall or box for the robot (9 cm)")
    if "box_heights" in d and len(d["box_heights"]) != len(d.get("boxes", [])):
        errors.append("box_heights should have one height per box")
    eb = d.get("explore_bounds")
    if not eb or len(eb) != 4 or eb[0] >= eb[2] or eb[1] >= eb[3]:
        errors.append("explore_bounds should be [x0, y0, x1, y1] with x0 < x1 and y0 < y1")
    notes = []                                   # worth knowing, but it still runs (a route run skips what it can't reach)
    route = d.get("route", [])
    if not isinstance(route, list) or not all(isinstance(p, list) and len(p) == 2 and
                                              all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in p) for p in route):
        errors.append("route should be a list of [x, y] waypoints, in metres")
        route = []
    for i, (x, y) in enumerate(route, 1):
        if not (x0 <= x <= x1 and y0 <= y <= y1):
            errors.append(f"route waypoint {i} ({x}, {y}) is outside map_bounds")
        elif a.collides(x, y, 0.09):
            notes.append(f"route waypoint {i} ({x}, {y}) is too close to a wall or box for the robot to stand there (9 cm): it would be skipped")
    return json.dumps({"ok": not errors, "errors": errors,
                       "summary": f"{len(a.segs)} wall and box edges, {len(a.boxes)} boxes"
                                  + (f", a route of {len(route)} waypoints" if route else "")
                                  + ("".join(f". Note: {n}" for n in notes) if notes else "")})


def simulate_run(profile_json, arena_json, fit, seed=1, max_moves=600):
    """A whole simulated run for the 3D fly-through: the demo robot (the real robot program's
    protocol) in route mode if the arena has a route, else in map mode. Returns JSON:
    the robot's TRUE pose after each move (x, y, heading in radians), the move, its time, and
    whether it was in the air (a quadcopter between takeoff and land)."""
    arena_d = jsonc.loads(arena_json)
    mode = "route" if arena_d.get("route") else None
    s = Session(profile_json, arena_json, fit, 0, mode)
    s.start_demo(seed)
    prof, robot = s.profile, s.demo.robot
    steps = [{"x": robot.x, "y": robot.y, "th": robot.th, "move": "start", "t": 0.0, "air": False}]
    air = False

    def do(letter):
        nonlocal air
        name = prof.move_of.get(letter, "")
        role = prof.moves[name]["role"] if name else ""
        for line in s.demo_send(letter).splitlines():
            s.feed(line)
        air = (air or role == "takeoff") and role != "land"
        steps.append({"x": round(robot.x, 4), "y": round(robot.y, 4), "th": round(robot.th, 4), "move": name or letter,
                      "t": round(prof.moves[name]["time_s"] if name else 1.0, 2), "air": air, "role": role})

    for line in s.demo_send(prof.commands["header"]).splitlines():
        s.feed(line)
    if prof.flies:
        do(prof.first_of("takeoff"))
    do(prof.commands["scan"])
    n = 0
    while n < max_moves:
        letter = s.next_letter()
        if not letter:
            break
        do(letter)
        n += 1
    if prof.flies:
        do(prof.first_of("land"))
    inf = float("inf")
    return json.dumps({"kind": prof.kind, "radius": prof.radius, "mode": mode or "map", "steps": steps,
                       "height": None if prof.height == inf else prof.height, "step": prof.step,
                       "flight": prof.flight or 0.30, "name": prof.name,
                       "status": json.loads(s.status())})
