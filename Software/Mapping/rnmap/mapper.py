"""Position estimate and occupancy grid, built from the robot's report lines.

Feed it every line the robot sends (S / M / B / H / R / D, see sim.py). It never sees the
truth: its idea of where the robot is comes only from the nominal odometry of each move,
replaced by the heading sensor when there is one.

Grid: squares of `cell` metres holding log-odds (+ = occupied, - = free, 0 = unknown).
"""

import math
from collections.abc import Callable

from .protocol import SENSORS

L_FREE, L_OCC, L_MAX = -0.4, 0.9, 4.0
OCC, FREE = 0.6, -0.3           # thresholds for "occupied" / "free" (one clear sighting = free)


class Mapper:
    def __init__(self, bounds, start, profile, cell=0.05):
        """profile: rnmap.profile.Profile (the robot's moves, size and command letters)."""
        self.x0, self.y0, x1, y1 = bounds
        self.cell = cell
        self.nx = int(math.ceil((x1 - self.x0) / cell))
        self.ny = int(math.ceil((y1 - self.y0) / cell))
        self.L = [0.0] * (self.nx * self.ny)
        self.occ: set[int] = set()         # the squares now "occupied" (L > OCC), kept by add()
        self.profile = profile
        self.odo = profile.moves
        self.move_of = profile.move_of
        self.radius = profile.radius
        self.start = (start[0], start[1])
        self.x, self.y, self.th = start[0], start[1], math.radians(start[2])
        self.prev = (self.x, self.y, self.th)
        self.var_xy = 0.01 ** 2            # how unsure the position is (m^2) and the heading (rad^2)
        self.var_th = math.radians(1) ** 2
        self.sensor: tuple[str, float, float, float] | None = None   # (type, half-angle deg, min m, max m)
        self.convert: Callable[[float], float] | None = None          # raw AD -> cm, for the robot's "A" lines
        self.sensor2: tuple[str, float, float, float] | None = None  # a second sensor, low down ("S2")
        self.convert2: Callable[[float], float] | None = None
        self.pan_sign = 1                  # -1 if the pan servo turns the other way
        self.tilt = None
        self.fallen = False
        self.f_now = False
        self.battery = None
        self.readings = []
        self.last_move = None
        self.touched: set[int] = set()     # cells it bumped into: a sensor looking over them can't clear them
        self.low_hits: set[int] = set()    # cells the low sensor saw something in: only it can clear them
        self._low = False                  # True while a low-sensor reading is being added
        self.bumped = False
        self.moves = 0
        self.path = [(self.x, self.y)]

    # ---------------------------------------------------------------- grid
    def cell_of(self, x, y):
        i, j = int((x - self.x0) / self.cell), int((y - self.y0) / self.cell)
        return (i, j) if 0 <= i < self.nx and 0 <= j < self.ny else None

    def centre(self, i, j):
        return self.x0 + (i + 0.5) * self.cell, self.y0 + (j + 0.5) * self.cell

    def get(self, i, j):
        return self.L[j * self.nx + i]

    def add(self, c, v):
        if c:
            k = c[1] * self.nx + c[0]
            if v < 0 and k in self.touched:
                return                     # it bumped into something here: a sensor looking over it can't clear it
            if self._low:                  # the low sensor: it alone keeps or clears its own hits
                if v > 0:
                    self.low_hits.add(k)
                else:
                    self.low_hits.discard(k)
            elif v < 0 and k in self.low_hits:
                return                     # the higher sensor looks over what the low one found
            old = self.L[k]
            new = self.L[k] = max(-L_MAX, min(L_MAX, old + v))
            if (new > OCC) != (old > OCC):  # kept as it changes, so no one has to scan the grid for them
                if new > OCC:
                    self.occ.add(k)
                else:
                    self.occ.discard(k)

    def state(self, i, j):
        v = self.get(i, j)
        return "occ" if v > OCC else "free" if v < FREE else "unknown"

    # ---------------------------------------------------------------- lines in
    def feed(self, line):
        p = line.split()
        if not p:
            return
        k = p[0]
        if k == "S2":                              # the low sensor: as "S", for its own readings
            if len(p) == 2:
                kind, half, dmin, dmax, conv = SENSORS[p[1]]
                self.sensor2, self.convert2 = (kind, half, dmin, dmax), conv
            else:
                self.sensor2 = (p[1], float(p[2]), float(p[3]) / 100, float(p[4]) / 100)
        elif k == "S":
            if len(p) == 2:                        # the robot: a sensor model name
                kind, half, dmin, dmax, conv = SENSORS[p[1]]
                self.sensor = (kind, half, dmin, dmax)
                self.convert = conv
            else:                                  # the simulator: type, half-angle, range
                self.sensor = (p[1], float(p[2]), float(p[3]) / 100, float(p[4]) / 100)
        elif k == "M":
            move = self.move_of.get(p[1], p[1])    # the robot sends letters
            self.prev = (self.x, self.y, self.th)
            self.last_move = move
            self.bumped = False
            self.moves += 1
            o = self.odo[move]
            # uncertainty grows with every move: its own spread, plus heading error times distance
            dist = math.hypot(o["dx"], o["dy"])
            self.var_th += math.radians(o["sth"]) ** 2
            self.var_xy += o["sx"] ** 2 + self.var_th * dist * dist
            self.x += o["dx"] * math.cos(self.th) - o["dy"] * math.sin(self.th)
            self.y += o["dx"] * math.sin(self.th) + o["dy"] * math.cos(self.th)
            self.th += math.radians(o["dth"])
        elif k == "B":
            # it didn't move: undo, and mark what it touched in the direction it tried to go
            self.x, self.y, self.th = self.prev
            self.bumped = True
            o = self.odo[self.last_move]
            if o["dx"] or o["dy"]:
                a = self.th + math.atan2(o["dy"], o["dx"])
                r = self.radius + 0.03
                c = self.cell_of(self.x + r * math.cos(a), self.y + r * math.sin(a))
                self.add(c, 2.5)
                if c:                              # something low its sensor may look straight over
                    self.touched.add(c[1] * self.nx + c[0])
        elif k == "H":
            self.th = math.radians(float(p[1]))
            self.var_th = math.radians(3) ** 2      # a heading sensor: a few degrees
        elif k == "L":
            # position fix from outside: x y (cm), its accuracy (cm), maybe heading and its
            # accuracy (deg). Blended with the estimate by how sure each is (a simple Kalman
            # update), so a rough fix nudges and a precise one takes over.
            fx, fy, s = float(p[1]) / 100, float(p[2]) / 100, float(p[3]) / 100
            kg = self.var_xy / (self.var_xy + s * s)
            self.x += kg * (fx - self.x)
            self.y += kg * (fy - self.y)
            self.var_xy *= 1 - kg
            if len(p) > 5:
                fh, sh = math.radians(float(p[4])), math.radians(float(p[5]))
                d = (fh - self.th + math.pi) % (2 * math.pi) - math.pi
                kh = self.var_th / (self.var_th + sh * sh)
                self.th += kh * d
                self.var_th *= 1 - kh
        elif k == "R":
            cm = float(p[2])
            self.readings.append((math.radians(float(p[1])), None if cm < 0 else cm / 100))
        elif k == "A" and self.convert and self.sensor:   # raw AD reading (after the "S" header)
            cm = self.convert(float(p[2])) / 100
            dmin, dmax = self.sensor[2], self.sensor[3]
            self.readings.append((math.radians(float(p[1]) * self.pan_sign), None if cm > dmax else max(cm, dmin)))
        elif k == "Q" and self.sensor2:            # the low sensor, in cm (the simulator)
            cm = float(p[2])
            self.readings.append((math.radians(float(p[1])), None if cm < 0 else cm / 100, self.sensor2))
        elif k == "K" and self.convert2 and self.sensor2:   # the low sensor, raw (the robot)
            cm = self.convert2(float(p[2])) / 100
            dmin, dmax = self.sensor2[2], self.sensor2[3]
            self.readings.append((math.radians(float(p[1])), None if cm > dmax else max(cm, dmin), self.sensor2))
        elif k == "T":
            self.tilt = int(p[1])
        elif k == "F":
            self.f_now = True
        elif k == "V":
            self.battery = int(p[1])
        elif k == "D":
            self.fallen = self.f_now               # it sends F in every report while it's down
            self.f_now = False
            self.footprint()
            for a, d, *which in self.readings:
                self.reading(self.th + a, d, which[0] if which else None)
            self.readings = []
            self.path.append((self.x, self.y))

    # ---------------------------------------------------------------- updates
    def footprint(self):
        """Where the robot stands is free."""
        r = self.radius * 0.8
        n = int(r / self.cell) + 1
        c = self.cell_of(self.x, self.y)
        if not c:
            return
        for di in range(-n, n + 1):
            for dj in range(-n, n + 1):
                cc = (c[0] + di, c[1] + dj)
                if 0 <= cc[0] < self.nx and 0 <= cc[1] < self.ny:
                    cx, cy = self.centre(*cc)
                    if math.hypot(cx - self.x, cy - self.y) <= r:
                        self.add(cc, 2 * L_FREE)

    def beam(self, a, dist, occ_end, w_occ=L_OCC, w_free=L_FREE, seen=None):
        """Free squares along direction a up to dist; occupied at the end if occ_end."""
        seen = set() if seen is None else seen
        step = self.cell / 2
        end = self.cell_of(self.x + dist * math.cos(a), self.y + dist * math.sin(a)) if occ_end else None
        s = 0.0
        while s < dist - self.cell * 0.5:
            c = self.cell_of(self.x + s * math.cos(a), self.y + s * math.sin(a))
            if c is None:
                break
            if c not in seen and c != end:
                seen.add(c)
                self.add(c, w_free)
            s += step
        return end

    def reading(self, a, d, sensor=None):
        self._low = sensor is not None and sensor is self.sensor2
        try:
            self._reading(a, d, sensor)
        finally:
            self._low = False

    def _reading(self, a, d, sensor=None):
        sensor = sensor or self.sensor             # the main sensor, or the low one's own range
        if not sensor or sensor[0] == "touch":
            return
        kind, half, dmin, dmax = sensor
        if kind == "cone":
            # sonar: something somewhere in the cone at distance d; free closer than that
            if d is None:
                return                                 # sonar silence isn't trustworthy
            seen: set[tuple[int, int]] = set()
            ends: set[tuple[int, int]] = set()
            steps = list(range(-int(half), int(half) + 1, 3))
            for k in steps:
                e = self.beam(a + math.radians(k), d, True, seen=seen)
                if e:
                    ends.add(e)
            for e in ends:
                # the echo came from somewhere on this arc, not all of it: a weak vote per square,
                # so a doorway seen from several angles opens up again
                self.add(e, 0.25)
        else:
            if d is None:
                self.beam(a, dmax * 0.95, False)       # nothing in range: all free
            else:
                e = self.beam(a, d, True)
                self.add(e, L_OCC)
