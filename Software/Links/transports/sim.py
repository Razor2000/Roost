"""The simulated robot, as a transport (proposals 0041 and 0080): a robot in the simulator
(Software/Mapping/rnmap/sim.py) that speaks Mapping-Robot.bas's letters, raw readings and all, so
run_robot.py and the Control Room's demo robot drive it exactly as they drive the real one. Moved here
from Software/Mapping/run_robot.py's SimLink (step A2c).

    t = Transport()
    t.open({"arena": arena, "profile": profile, "fit": fit, "seed": 1})   # rnmap's Arena and Profile; a variant's fit (rnmap/fit.py)
    t.send("W")
    t.readLine(0)        # its next line ("M W", "A 0 112", ..., "D"), or None when it has said everything
    t.close()

It answers at once, so readLine never waits. The contract every transport keeps is in
Software/Links/README.md. Standard library only (it also runs in the page under Pyodide, beside rnmap).
"""

import os
import sys

_MAPPING = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Mapping"))
if os.path.isdir(_MAPPING) and _MAPPING not in sys.path:   # in the page, rnmap is already beside run_robot.py
    sys.path.insert(0, _MAPPING)
from rnmap.protocol import raw_from_cm, no_reading, SENSORS as PROTOCOL_SENSORS    # noqa: E402
from rnmap.sim import SimRobot, MODELS, kits_of_fit    # noqa: E402

NAME = "sim"
LABEL = "The simulated robot (no hardware)"
SETTINGS = {"seed": 1}


def available():
    return True


class Transport:
    """A simulated robot that speaks Mapping-Robot.bas's protocol: letters in, raw readings out."""
    def __init__(self):
        self.out, self.robot, self.closed = [], None, False

    @staticmethod
    def readable(fit):
        """The fit with only the sensors the robot program reads (sensors.json "reports" one of its names), and the
        names of those it skips: a variant runs on what its program reads, the rest named, not simulated here
        (the RoboNova's LED pair beside its MaxSonar: the maintainer, 2026-12-01, proposal 0094)."""
        reads = [s for s in fit["sensors"]
                 if s["type"] == "none" or MODELS["sensors"][s["part"]].get("reports") in PROTOCOL_SENSORS]
        skipped = sorted({MODELS["sensors"][s["part"]]["name"] for s in fit["sensors"] if s not in reads})
        return {**fit, "sensors": reads}, skipped

    @staticmethod
    def models(fit):
        """The names the robot program reports a fit's sensors by (sensors.json "reports": EZ1, GP2Y0A02), the main
        one first and at most one extra after it (the program's S2 and K lines), skipping sensors it can't speak
        (readable()). ValueError, saying why, for a fit with none it can speak (a ToF, a LiDAR: no "reports"), or
        with none at all (touch only)."""
        out = []
        sensing = [k for k in kits_of_fit(fit) if k["type"] != "none"]
        read_fit, skipped = Transport.readable(fit)
        if sensing and not [k for k in kits_of_fit(read_fit) if k["type"] != "none"]:
            raise ValueError(f"the robot program doesn't read {', '.join(skipped)}: it reads only {', '.join(sorted(PROTOCOL_SENSORS))}")
        for k in kits_of_fit(read_fit):
            if k["type"] == "none":
                continue
            out.append(MODELS["sensors"][k["part"]]["reports"])
        if not out:
            raise ValueError("the robot program reads a distance sensor, and this fit has none, only touch")
        if len(out) > 2:
            raise ValueError(f"the robot program reads one extra sensor beside its main one, not {len(out) - 1}")
        return out

    def open(self, settings):
        fit, self.skipped = self.readable(settings["fit"])       # only what the program reads is simulated here
        self.profile = settings["profile"]
        reads = self.models(fit)
        self.model, self.low_model = reads[0], reads[1] if len(reads) > 1 else None
        self.robot = SimRobot(settings["arena"], self.profile, fit, int(settings.get("seed", SETTINGS["seed"])))
        self.out, self.closed = [], False

    def _report(self, sim_lines):
        for line in sim_lines:
            p = line.split()
            if p[0] == "Q" and self.low_model:        # the low sensor: K <angle> <raw>
                cm = float(p[2])
                self.out.append(f"K {p[1]} {raw_from_cm(self.low_model, cm) if cm >= 0 else no_reading(self.low_model)}")
            elif p[0] == "R":
                cm = float(p[2])
                raw = raw_from_cm(self.model, cm) if cm >= 0 else no_reading(self.model)   # nothing in range: its own count (sensors.json)
                self.out.append(f"A {p[1]} {raw}")
            elif p[0] in ("H", "B", "L"):
                self.out.append(line)
        self.out += ["T 100", "V 180", "D"]

    def send(self, data):
        if self.closed:
            raise ConnectionError("the simulated robot's link is closed")
        letter = data.decode("ascii") if isinstance(data, (bytes, bytearray)) else data
        cmd, move_of = self.profile.commands, self.profile.move_of
        if letter == cmd["header"]:
            if self.low_model:
                self.out.append(f"S2 {self.low_model}")
            self.out.append(f"S {self.model}")
        elif letter == cmd["scan"]:
            self._report(self.robot.sense())
        elif letter in move_of:
            move = move_of[letter]
            if self.profile.moves[move]["role"] in ("rest", "recover"):
                self.out.append(f"M {letter}")
                self._report(self.robot.sense())
                return
            lines = self.robot.execute(move)
            self.out.append(f"M {letter}")
            self._report([ln for ln in lines if ln not in ("D",) and not ln.startswith("M ")])

    def readLine(self, timeout_ms=0):
        if self.closed:
            raise ConnectionError("the simulated robot's link is closed")
        return self.out.pop(0) if self.out else None

    def close(self):
        self.closed = True
