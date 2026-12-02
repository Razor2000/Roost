"""Robot profiles: everything the mapper, explorer and simulator need to know about a robot.

One JSON file per robot (`Software/Mapping/robots/`), so the same code maps with a humanoid,
a hexapod or a car. Front-ends load the JSON and pass the dict in (no file access here).

    {
      "name": "...", "kind": "humanoid | hexapod | car | quadcopter | arm | ...",
      "maps": true,                          # optional: false for a robot that doesn't map (below)
      "radius_m": 0.09,                      # footprint: kept this far from obstacles
      "clearance_m": 0.03,                   # optional: more room on top (a quadcopter: a bump is a crash)
      "stop_m": 0.17,                        # optional: how far it goes once told to stop from its top speed
                                             #   (a car's: kept this far from an arena's drops, proposal 0084)
      "height_m": 0.31,                      # optional heights (an arena with heights uses them):
      "step_m": 0.02,                        #   how tall it is, what it walks over,
      "sensor_height_m": {"pan_ir": 0.27},   #   where each sensor kit sits (or one number),
      "flight_m": 0.20,                      #   and, flying, how high its base is
      "commands": {"scan": "R", "stop": "X", "header": "?"},   # letters for the robot link
      "moves": {                             # every move the robot can be asked to do
        "forward_walk": {"role": "forward", "code": "W", "dx": 0.10, "dy": 0, "dth": 0,
                         "sx": 0.01, "sth": 2, "time_s": 2.6, "explore": true, "source": "..."},
        ...
      },
      "variants": {                          # versions of the robot (stock, upgraded...)
        "stock": {"description": "...", "moves": ["forward_walk", ...],
                  "walk_spread": 0.10, "turn_spread": 0.25, "sag": 0.10, "curve_deg": 1.0}
      },
      "default_variant": "stock"
    }

Move roles:
- forward, backward: drive or walk (dx, dy in metres, robot frame: x ahead, y left)
- turn: dth degrees, + = left; dx/dy may be non-zero (a car can only turn while moving)
- strafe: sideways (crab walk, side-step)
- rest: stand or stop in place (a quadcopter: hover)
- recover: get up after a fall
- jump: a hop; "clears_m" is how high an obstacle it gets over (an arena with heights).
  Never chosen by the explorer.
- takeoff, land: a flying robot's; the runners send takeoff after the header (before the
  first scan) and land when exploring is done. Never chosen by the explorer.
"commands": "stop" is what ALL OFF sends: servos off for a walker, but LAND for a quadcopter
(cutting its motors would drop it), so its firmware must treat it that way.

"maps": false (default true) is a robot that doesn't drive round an arena (an arm), or doesn't
yet: the Control Room lists it (its folder's tabs: Probe, firmware, model), but it's never mapped,
simulated in an arena or put in an experiment, and it may have no moves ("moves": {}).

"explore": false keeps a move out of the explorer's choices (it can still be sent by hand).
"physics" says what the physics check runs for a move (proposal 0089, Decision 0047): a walker's names its
library move ("forward_walk"), or several that must all pass (a get-up: ["forward_standup",
"backward_standup"]); a car's is the drive step its command does ({"speed_cm_s", "steer_deg", and "s" or
"cm"}, Software/Simulation/physics/drive.py); a quadcopter's the flight targets it does, from where it is
([{"x_cm", "y_cm", "height_cm", "heading", "s", "hold_s"}, ...], flight.py). A move without one has no
physics check: an arena run leaves it out (a get-up without one refuses the run).
Noise (simulator only): each run draws how far its walks and turns really go
(walk_spread, turn_spread), how much the battery shortens them by the end (sag), and a
steady veer per walk (curve_deg).
"""

from typing import Any

DEFAULT_COMMANDS = {"scan": "R", "stop": "X", "header": "?"}
ROLES = ("forward", "backward", "turn", "strafe", "rest", "recover", "takeoff", "land", "jump")
DRIVE_KEYS = ("speed_cm_s", "steer_deg", "s", "cm")               # a car's drive step (proposal 0084)
FLIGHT_KEYS = ("x_cm", "y_cm", "height_cm", "heading", "s", "hold_s")   # a flight target (proposal 0083)


def physics_problem(f: Any) -> str | None:
    """What's wrong with a move's "physics" field (None: it's sound): library move names, a drive step, or
    a list of flight targets."""
    if isinstance(f, str):
        return None if f else "an empty name"
    if isinstance(f, list) and f and all(isinstance(x, str) and x for x in f):
        return None
    if isinstance(f, dict):
        bad = sorted(set(f) - set(DRIVE_KEYS))
        if bad:
            return f"a drive step has {', '.join(bad)}: only {', '.join(DRIVE_KEYS)}"
        if ("s" in f) == ("cm" in f):
            return "a drive step needs s or cm, one of them"
        return None
    if isinstance(f, list) and f and all(isinstance(x, dict) for x in f):
        for t in f:
            bad = sorted(set(t) - set(FLIGHT_KEYS))
            if bad:
                return f"a flight target has {', '.join(bad)}: only {', '.join(FLIGHT_KEYS)}"
        return None
    return "it should be a library move's name (or a list of them), a drive step or a list of flight targets"
DEFAULT_NOISE = {"walk_spread": 0.05, "turn_spread": 0.10, "sag": 0.0, "curve_deg": 0.5}


class Profile:
    def __init__(self, d: dict[str, Any]) -> None:
        self.name = d["name"]
        self.kind = d.get("kind", "robot")
        self.radius = float(d.get("radius_m", 0.10))
        self.clearance = float(d.get("clearance_m", 0.03))
        self.stop = float(d.get("stop_m", 0.0))            # kept this far from a drop (an arena's "drops")
        self.height = float(d.get("height_m", float("inf")))      # inf: as before heights
        self.step = float(d.get("step_m", 0.0))
        self.flight = float(d.get("flight_m", 0.0))
        self.maps = bool(d.get("maps", True))
        if self.maps and not d["moves"]:
            raise ValueError(f"{self.name}: a robot that maps needs moves (or \"maps\": false)")
        self._sensor_z = d.get("sensor_height_m")
        self.moves = d["moves"]
        for name, m in self.moves.items():
            for k, v in (("dx", 0.0), ("dy", 0.0), ("dth", 0.0), ("sx", 0.01), ("sth", 2.0),
                         ("time_s", 1.0), ("explore", True)):
                m.setdefault(k, v)
            if m.get("role") not in ROLES:
                raise ValueError(f"{self.name}: move {name} has no valid role")
            if "physics" in m and physics_problem(m["physics"]):
                raise ValueError(f"{self.name}: move {name}'s physics: {physics_problem(m['physics'])}")
        self.commands = dict(DEFAULT_COMMANDS, **d.get("commands", {}))
        self.variants = d.get("variants") or {"default": {"moves": list(self.moves)}}
        self.default_variant: str = d.get("default_variant") or next(iter(self.variants))
        self.codes = {n: m["code"] for n, m in self.moves.items() if m.get("code")}
        self.move_of = {c: n for n, c in self.codes.items()}
        letters = list(self.codes.values()) + list(self.commands.values())
        dup = sorted({c for c in letters if letters.count(c) > 1})
        if dup:
            raise ValueError(f"{self.name}: these letters are used twice: {dup}")

    def variant(self, name: str | None = None) -> tuple[str, dict[str, Any]]:
        """(name, settings) for a variant, falling back to the default one."""
        if name is None or name not in self.variants:
            name = self.default_variant
        v = dict(DEFAULT_NOISE, **self.variants[name])
        v.setdefault("moves", list(self.moves))
        unknown = [n for n in v["moves"] if n not in self.moves]
        if unknown:
            raise ValueError(f"{self.name}: variant {name} lists unknown moves {unknown}")
        return name, v

    def sensor_height(self, kit: str) -> float | None:
        """Where a sensor kit sits above its base (metres), or None: it sees at every height."""
        z = self._sensor_z
        if isinstance(z, dict):
            v = z.get(kit, z.get("default"))
            return None if v is None else float(v)
        return None if z is None else float(z)

    def physics(self, name: str) -> Any:
        """What the physics check runs for a move (its "physics" field), or None: it has none."""
        return self.moves[name].get("physics")

    @property
    def flies(self) -> bool:
        """It takes off and lands (a quadcopter): the runners do both."""
        return any(m["role"] == "takeoff" for m in self.moves.values())

    def first_of(self, role: str) -> str | None:
        """The command letter of its first move with this role, or None."""
        return next((m["code"] for m in self.moves.values() if m["role"] == role and m.get("code")), None)

    def moves_with(self, role: str, variant: str | None = None, explore_only: bool = True) -> list[str]:
        _, v = self.variant(variant)
        return [n for n in v["moves"] if self.moves[n]["role"] == role
                and (self.moves[n]["explore"] or not explore_only)]
