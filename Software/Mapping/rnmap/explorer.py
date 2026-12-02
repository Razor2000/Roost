"""Choose the robot's next move from the map, for any robot described by a profile.

Frontier exploration:
  - head for the nearest free square next to unknown ones, inside the explore area
  - when none are left, go back to the start (the door) and stop.
Paths are planned on the grid (Dijkstra, 8 neighbours):
  - occupied squares are grown by the robot's radius (plus a margin) and avoided
  - unknown squares can be crossed, at a higher cost, so a touch-only robot can still go and
    feel.

Choosing the move: every move the robot may use for exploring (profile roles forward, turn,
strafe) is tried in imagination from its nominal odometry. The one that ends closest to a
point 25 cm along the path, facing along it, wins. Moves that would end inside an
obstacle's safety zone are ruled out. So a humanoid turns then walks, a hexapod may crab
sideways, and a car (which can't turn on the spot) drives arcs.

After a bump it backs off (if it has a backward move) and turns away.

Route and find mode: exploring only maps, and once the robot can see a section it has no reason
to walk into it. So route mode gives it points to reach, in order (route=[(x, y), ...]):
  - waypoints: the arena's "route", every section in order;
  - find your way: only the arena's "finish"; the path there goes through unknown squares
    (allowed, at a higher cost) and is planned again after every move as the map fills in.
It reaches each point (squeezing through narrow places carefully if it must, as it does going
home through the door), then explores what is still unknown, then goes home. A point is
skipped after ROUTE_PATIENCE moves without getting any closer to it.

Doorways (doorways=True, off by default): while exploring it keeps out of obstacles' safety
zones, so it doesn't bump along walls; with this, when no such path reaches any frontier but a
big stretch of frontier (DOORWAY_CELLS squares or more) lies behind a narrow gap, it squeezes
through. In simulation it saw more (+1-3 % coverage with the head and esp32 fits) but bumped up to twice
as often, so it's an option (Development/Decisions/0013-route-mode.md).

Optional look-around (look=degrees) for a sensor that only looks straight ahead: see
__init__. It halves the bumps at the cost of some coverage (Software/Mapping/README.md).
"""

import heapq
import math

from .mapper import FREE, OCC

GOAL_MODES = ("route", "find")   # route mode: the route's points in order; find mode: only the finish


def goal_points(arena_d, mode):
    """The points a run must reach in route or find mode: "route" = the arena's route in order,
    "find" = only its finish. None, "" or "map" = map mode: none."""
    if not mode or mode == "map":
        return None
    if mode not in GOAL_MODES:
        raise ValueError(f"mode must be map or one of {GOAL_MODES}")
    pts = arena_d.get("route") if mode == "route" else ([arena_d["finish"]] if arena_d.get("finish") else None)
    if not pts:
        raise ValueError(f"this arena has no {'route' if mode == 'route' else 'finish'}")
    return pts

SQ2 = math.sqrt(2)
# the 8 squares round one, in the order the search tries them, with the length of the step
NEIGHBOURS = [(di, dj, SQ2 if di and dj else 1.0) for di in (-1, 0, 1) for dj in (-1, 0, 1) if di or dj]
LOOKAHEAD = 0.25          # m along the path to aim for
DOORWAY_CELLS = 8         # a frontier this many squares long (0.4 m) counts as a way into new space
ROUTE_REACHED = 0.15      # m: close enough to a route point
ROUTE_PATIENCE = 60       # moves without getting closer to a route point before skipping it
ANGLE_WEIGHT = 0.15       # m per radian of facing the wrong way


SPOT_SHARE = 0.25   # a turn moving less than this share of the robot's radius counts as one on the spot


def _seg_dist(px, py, x1, y1, x2, y2):
    """How far a point is from a segment (metres)."""
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


class Explorer:
    def __init__(self, explore_bounds, profile, variant=None, home_tol=0.12, feel=False,
                 look=0, look_spacing=0.4, doorways=False, route=None, drops=None):
        """feel=True for a robot with no distance sensor: head for unknown squares themselves
        (it only learns by walking and bumping), not for the edges of what it has seen.
        look=degrees for a robot whose sensor only looks straight ahead: at each new spot
        (look_spacing apart) it sweeps its body left and right by that much on the spot,
        reading as it goes, so the body does what a pan servo would. Left, right twice as far,
        then left again: the turns cancel out, and with them most of their error.
        drops: the arena's edges that are drops ([x1, y1, x2, y2] each, known before it starts: a desk's):
        no move is planned to end, or pass halfway, nearer one than its radius and its profile's stop_m
        (proposal 0084)."""
        self.bounds = explore_bounds
        self.profile = profile
        self.feel = feel
        self.look = look
        self.look_spacing = look_spacing
        self.doorways = doorways
        self.route = [tuple(p[:2]) for p in (route or [])]
        self.route_moves = 0      # moves since it last got closer to the next point
        self.route_best = None    # the closest it has been to the next point
        self.route_done = []      # (point, "reached" or "skipped")
        self.look_spots = []
        self.drops = [tuple(s) for s in (drops or [])]
        self.drop_gap = profile.radius + profile.stop
        self.margin = profile.clearance   # kept clear of mapped obstacles, on top of the robot's radius (default 3 cm)
        self.radius = profile.radius
        self.home_tol = home_tol
        _, v = profile.variant(variant)
        mv = profile.moves
        self.candidates = [n for n in v["moves"]
                           if mv[n]["role"] in ("forward", "turn", "strafe") and mv[n]["explore"]]
        if not self.candidates:
            raise ValueError(f"{profile.name}: no moves to explore with")
        self.backward = next((n for n in v["moves"] if mv[n]["role"] == "backward"), None)
        self.recover = next((n for n in v["moves"] if mv[n]["role"] == "recover"), None)
        turns = [n for n in v["moves"] if mv[n]["role"] == "turn"]
        # on the spot: moving less than a quarter of its radius (a turn the physics measured drifts a centimetre:
        # proposal 0089; a car's arcs, many times that, stay arcs)
        spot = [n for n in turns if math.hypot(mv[n]["dx"], mv[n]["dy"]) <= SPOT_SHARE * profile.radius]
        back = [n for n in turns if mv[n]["dx"] < 0]                            # reversing arcs
        pool = spot or back
        self.turn_left = [n for n in pool if mv[n]["dth"] > 0]
        self.turn_right = [n for n in pool if mv[n]["dth"] < 0]
        self.turn_deg = min((abs(mv[n]["dth"]) for n in pool), default=30) or 30
        self.all_moves = [n for n in v["moves"] if mv[n]["role"] in ("forward", "turn", "strafe")]
        self.failed, self.failed_at = set(), None
        self.visited = set()
        self.blacklist = set()
        self.queue = []
        self.target = None
        self.target_moves = 0
        self.recent = []
        self.bumps = 0
        self.phase = "route" if self.route else "explore"
        self.entered = False
        self.blocked = set()
        self.squeezing = False
        # speed: these are worked out once per grid (they depend only on its shape and the
        # bounds), and the grown obstacles only when an occupied square changes
        self._grid = None                 # (nx, ny, cell, x0, y0) the caches below are for
        self._inside = b""                # 1 where a square is inside the explore area
        self._near = b""                  # 1 where it's within 0.5 m of the start
        self._occ = None                  # the occupied squares self.blocked was grown from
        self._cover: dict[tuple[int, int], int] = {}   # how many occupied squares reach each blocked one
        self._disc: list[tuple[int, int]] = []
        self._bmask = bytearray()         # self.blocked as a flat array like the map's (1 = blocked), for _plan

    # ---------------------------------------------------------------- the grid
    def inside(self, m, i, j):
        """Inside the area to explore (frontiers only count here; paths may go anywhere)."""
        x, y = m.centre(i, j)
        x0, y0, x1, y1 = self.bounds
        return x0 <= x <= x1 and y0 <= y <= y1

    def near_start(self, m, i, j):
        """The way in: within 0.5 m of the start (outside the area, by the door)."""
        x, y = m.centre(i, j)
        return math.hypot(x - m.start[0], y - m.start[1]) <= 0.5

    def _masks(self, m):
        """The inside and near-the-start squares, as flat arrays like the map's own."""
        grid = (m.nx, m.ny, m.cell, m.x0, m.y0)
        if grid != self._grid:
            self._grid = grid
            self._inside = bytes(self.inside(m, i, j) for j in range(m.ny) for i in range(m.nx))
            self._near = bytes(self.near_start(m, i, j) for j in range(m.ny) for i in range(m.nx))
            self._occ = None

    def blocked_set(self, m):
        """Occupied squares grown by the robot's radius and margin, kept up to date: only the
        squares that became occupied, or stopped being, since last move are worked on."""
        nx = m.nx
        occ = set(m.occ)                         # the mapper keeps them (a copy: it changes after this)
        ny = m.ny
        if self._occ is None:                    # a new grid: start again
            self._occ, self._cover, self.blocked = set(), {}, set()
            self._bmask = bytearray(nx * ny)
            r = int(math.ceil((self.radius + self.margin) / m.cell))
            self._disc = [(di, dj) for di in range(-r, r + 1) for dj in range(-r, r + 1)
                          if di * di + dj * dj <= r * r + 1]
            for j in range(ny):                  # near a drop: blocked for good (its stopping distance)
                for i in range(nx):
                    cx, cy = m.centre(i, j)
                    if self.drops and min(_seg_dist(cx, cy, *s) for s in self.drops) < self.drop_gap:
                        self._cover[(i, j)] = 1
                        self.blocked.add((i, j))
                        self._bmask[j * nx + i] = 1
        cover, blocked, disc, mask = self._cover, self.blocked, self._disc, self._bmask
        for k in occ - self._occ:                # newly occupied: one more obstacle over each square near it
            i, j = k % nx, k // nx
            for di, dj in disc:
                c = (i + di, j + dj)
                cover[c] = cover.get(c, 0) + 1
                blocked.add(c)
                if 0 <= c[0] < nx and 0 <= c[1] < ny:
                    mask[c[1] * nx + c[0]] = 1
        for k in self._occ - occ:                # cleared again
            i, j = k % nx, k // nx
            for di, dj in disc:
                c = (i + di, j + dj)
                cover[c] -= 1
                if not cover[c]:
                    del cover[c]
                    blocked.discard(c)
                    if 0 <= c[0] < nx and 0 <= c[1] < ny:
                        mask[c[1] * nx + c[0]] = 0
        self._occ = occ
        return blocked

    def plan(self, m, goal_test, squeeze_ok=False):
        """Cheapest path to the first square passing goal_test, keeping out of obstacles'
        safety zones. With squeeze_ok (going in or home through the door) and no such path,
        one that squeezes through them. Never while exploring: frontiers by walls would
        draw it into bumping along them."""
        self.squeezing = False
        path = self._plan(m, goal_test, soft=False)
        if path is None and squeeze_ok:
            path = self._plan(m, goal_test, soft=True)
            self.squeezing = path is not None
        return path

    def _plan(self, m, goal_test, soft):
        """Dijkstra over the grid. For speed it works on flat arrays (a square's number), not
        (i, j) pairs and dicts; the heap's key, i * ny + j, sorts exactly as (i, j) does, so
        ties are broken as before and the paths are the same."""
        start = m.cell_of(m.x, m.y)
        if start is None:
            return None
        near = int(math.ceil(self.radius / m.cell)) + 1      # it may be standing in the grown zone
        L, nx, ny, inside, near_start = m.L, m.nx, m.ny, self._inside, self._near   # read the grid directly
        mask = self._bmask if len(self._bmask) == nx * ny else             bytearray(1 if (i, j) in self.blocked else 0 for j in range(ny) for i in range(nx))
        si, sj = start
        big = 1e18
        dist = [big] * (nx * ny)                 # by the heap's key, i * ny + j
        prev: dict[int, int] = {}
        s0 = si * ny + sj
        dist[s0] = 0.0
        pq = [(0.0, s0)]
        pop, push = heapq.heappop, heapq.heappush
        while pq:
            d, h = pop(pq)
            if d > dist[h]:
                continue
            ci, cj = divmod(h, ny)
            if h != s0 and goal_test((ci, cj)):
                path = [h]
                while path[-1] in prev:
                    path.append(prev[path[-1]])
                return [divmod(x, ny) for x in reversed(path)]
            for di, dj, step in NEIGHBOURS:
                i, j = ci + di, cj + dj
                if not (0 <= i < nx and 0 <= j < ny):
                    continue
                k = j * nx + i
                v = L[k]
                if v > OCC:
                    continue
                if v < FREE:
                    w = step
                else:                   # unknown
                    if not inside[k] and not near_start[k]:
                        continue        # don't wander off round the outside of the area
                    w = step * 2.5
                if mask[k] and max(abs(i - si), abs(j - sj)) > near:
                    if not soft:
                        continue
                    w *= 8              # close to an obstacle: allowed (a narrow door), but costly
                nd = d + w
                n = i * ny + j
                if nd < dist[n]:
                    dist[n], prev[n] = nd, h
                    push(pq, (nd, n))
        return None

    def is_frontier(self, m, c):
        L, nx, ny, inside = m.L, m.nx, m.ny, self._inside
        ci, cj = c
        k = cj * nx + ci
        if not L[k] < FREE or not inside[k] or c in self.visited or c in self.blacklist:
            return False
        unknown = 0
        for di, dj, _ in NEIGHBOURS:
            i, j = ci + di, cj + dj
            if 0 <= i < nx and 0 <= j < ny:
                k = j * nx + i
                if inside[k] and FREE <= L[k] <= OCC:
                    unknown += 1
        return unknown >= 3          # a real edge of the unknown, not one stray square

    def doorway_frontiers(self, m):
        """Frontier squares in stretches of DOORWAY_CELLS or more (8-connected): edges of real
        unseen space, worth squeezing through a narrow gap for."""
        front = {(i, j) for j in range(m.ny) for i in range(m.nx) if self.is_frontier(m, (i, j))}
        out, seen = set(), set()
        for c in front:
            if c in seen:
                continue
            group, todo = [], [c]
            seen.add(c)
            while todo:
                a = todo.pop()
                group.append(a)
                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1):
                        n = (a[0] + di, a[1] + dj)
                        if n in front and n not in seen:
                            seen.add(n)
                            todo.append(n)
            if len(group) >= DOORWAY_CELLS:
                out.update(group)
        return out

    def mark_visited(self, m):
        r = 0.10
        n = int(r / m.cell) + 1
        c = m.cell_of(m.x, m.y)
        if not c:
            return
        for di in range(-n, n + 1):
            for dj in range(-n, n + 1):
                cc = (c[0] + di, c[1] + dj)
                cx, cy = m.centre(*cc)
                if math.hypot(cx - m.x, cy - m.y) <= r:
                    self.visited.add(cc)

    # ---------------------------------------------------------------- choosing a move
    def predict(self, m, name):
        o = self.profile.moves[name]
        c, s = math.cos(m.th), math.sin(m.th)
        return (m.x + o["dx"] * c - o["dy"] * s, m.y + o["dx"] * s + o["dy"] * c,
                m.th + math.radians(o["dth"]))

    def safe(self, m, x, y, squeeze=False):
        """No obstacle halfway or at the end, and not into an obstacle's safety zone, unless
        it's already inside one (walking out) or the path itself goes through one (squeeze:
        a narrow door)."""
        if not self.drop_ok(m, x, y):
            return False
        here = m.cell_of(m.x, m.y)
        inside_zone = here in self.blocked or squeeze
        for f in (0.5, 1.0):                                # halfway and at the end
            c = m.cell_of(m.x + (x - m.x) * f, m.y + (y - m.y) * f)
            if c is None or m.state(*c) == "occ":
                return False
            if c in self.blocked and c != here and not inside_zone:
                return False
        return True

    def drop_ok(self, m, x, y):
        """Moving to (x, y) keeps it its radius and stopping distance from every drop, or at least takes it no
        nearer one than it is (walking out of the gap): checked a quarter, half, three quarters and all the way."""
        if not self.drops:
            return True
        now = min(_seg_dist(m.x, m.y, *s) for s in self.drops)
        for f in (0.25, 0.5, 0.75, 1.0):
            px, py = m.x + (x - m.x) * f, m.y + (y - m.y) * f
            d = min(_seg_dist(px, py, *s) for s in self.drops)
            if d < self.drop_gap and d < now - 1e-6:
                return False
        return True

    def steer(self, m, path):
        """The move that best heads along the path (see the module docstring)."""
        look = path[-1]
        for c in path[1:]:
            cx, cy = m.centre(*c)
            if math.hypot(cx - m.x, cy - m.y) >= LOOKAHEAD:
                look = c
                break
        squeeze = self.squeezing          # no clear path: it may go close to things (a narrow door)
        tx, ty = m.centre(*look)
        d = math.hypot(tx - m.x, ty - m.y)
        if 1e-6 < d < LOOKAHEAD:          # a close target: aim the same way, but further out,
            tx = m.x + (tx - m.x) * LOOKAHEAD / d          # or every step overshoots and it
            ty = m.y + (ty - m.y) * LOOKAHEAD / d          # only ever turns
        last = self.profile.moves.get(m.last_move or "", {})
        best, best_score = None, None
        for name in self.candidates:
            x, y, th = self.predict(m, name)
            if (x, y) != (m.x, m.y) and not self.safe(m, x, y, squeeze):
                continue
            score = math.hypot(tx - x, ty - y) + ANGLE_WEIGHT * abs(wrap(math.atan2(ty - y, tx - x) - th))
            o = self.profile.moves[name]
            if last.get("role") == "turn" and o["role"] == "turn" and o["dth"] * last["dth"] < 0:
                score += 0.03                              # don't dither left-right
            if best_score is None or score < best_score:
                best, best_score = name, score
        if best is None:                                    # boxed in: turn towards the path, or back off
            b = wrap(math.atan2(ty - m.y, tx - m.x) - m.th)
            side = self.turn_left if b > 0 else self.turn_right
            best = side[0] if side else self.backward
        return best

    def recovery(self, m):
        """After a bump: back off, then turn about 45 degrees away (alternating sides). Moves
        that have already bumped at this spot aren't tried again there, so a wedged robot
        works through everything it can do (a car may need to drive forward out of it)."""
        here = m.cell_of(m.x, m.y)
        if here != self.failed_at:
            self.failed, self.failed_at = set(), here
        self.failed.add(m.last_move)
        side = self.turn_left if self.bumps % 2 else self.turn_right
        side = side or self.turn_left or self.turn_right
        mv = self.profile.moves
        others = [n for n in self.all_moves if n not in side and n != self.backward]
        others.sort(key=lambda n: ["turn", "forward", "strafe"].index(mv[n]["role"]))
        order = ([self.backward] if self.backward else []) + list(side) + others
        untried = [n for n in order if n not in self.failed]
        if not untried:                         # everything bumped here: start the list again
            self.failed = {m.last_move}
            untried = [n for n in order if n != m.last_move] or order
        first = untried[0]
        q = [first]
        if first == self.backward and side and side[0] not in self.failed:
            q += [side[0]] * max(1, int(math.ceil(45 / self.turn_deg)))
        return q

    def next_move(self, m):
        """The next move (None: done). Whatever chose it (a path, a recovery, a look round), a move that would
        take it nearer a drop than its stopping distance is swapped for one that doesn't, else it stops."""
        mv = self._next_move(m)
        if mv is None or not self.drops or m.fallen or self.drop_ok(m, *self.predict(m, mv)[:2]):
            return mv
        self.queue = []
        for alt in self.all_moves + ([self.backward] if self.backward else []):
            if self.drop_ok(m, *self.predict(m, alt)[:2]):
                return alt
        return None

    def _next_move(self, m):
        if m.fallen:
            return self.recover                    # the robot obeys nothing else while it's down
        self._masks(m)
        self.blocked = self.blocked_set(m)
        self.mark_visited(m)
        c = m.cell_of(m.x, m.y)
        if c and self.inside(m, *c):
            self.entered = True
        if m.bumped:
            self.bumps += 1
            self.queue = self.recovery(m)
            m.bumped = False
        if self.queue:
            return self.queue.pop(0)

        # no progress for a while: give up on this target
        self.recent = (self.recent + [(m.x, m.y)])[-14:]
        if len(self.recent) == 14 and max(math.hypot(x - m.x, y - m.y) for x, y in self.recent) < 0.06:
            if self.target:
                for di in range(-3, 4):
                    for dj in range(-3, 4):
                        self.blacklist.add((self.target[0] + di, self.target[1] + dj))
            self.recent = []
            self.target = None

        if self.phase == "route":
            while self.route and math.hypot(m.x - self.route[0][0], m.y - self.route[0][1]) < ROUTE_REACHED:
                self.route_done.append((self.route.pop(0), "reached"))
                self.route_moves, self.route_best = 0, None
            if self.route:
                d = math.hypot(m.x - self.route[0][0], m.y - self.route[0][1])
                if self.route_best is None or d < self.route_best - 0.02:
                    self.route_best, self.route_moves = d, 0
            if self.route and self.route_moves >= ROUTE_PATIENCE:
                self.route_done.append((self.route.pop(0), "skipped"))
                self.route_moves, self.route_best = 0, None
            if self.route:
                wx, wy = self.route[0]

                def goal(cc):
                    gx, gy = m.centre(*cc)
                    return math.hypot(gx - wx, gy - wy) < ROUTE_REACHED - 0.03

                path = self.plan(m, goal, True)
                if path:
                    self.route_moves += 1
                    self.entered = True
                    return self.steer(m, path)
                self.route_done.append((self.route.pop(0), "skipped"))
                self.route_moves, self.route_best = 0, None
                return self._next_move(m)
            self.phase = "explore"
            self.recent = []

        if self.phase == "explore" and self.look and c and self.inside(m, *c) \
                and self.turn_left and self.turn_right \
                and all(math.hypot(x - m.x, y - m.y) > self.look_spacing for x, y in self.look_spots):
            self.look_spots.append((m.x, m.y))
            k = max(1, int(round(self.look / self.turn_deg)))
            self.queue = [self.turn_left[0]] * k + [self.turn_right[0]] * (2 * k) \
                + [self.turn_left[0]] * k
            return self.queue.pop(0)

        if self.phase == "explore":
            goal = ((lambda c: m.state(*c) == "unknown" and self.inside(m, *c)
                     and c not in self.blacklist) if self.feel else (lambda c: self.is_frontier(m, c)))
            path = self.plan(m, goal)
            if not path and self.doorways and not self.feel:
                big = self.doorway_frontiers(m)          # through a narrow gap into new space
                if big:
                    path = self._plan(m, lambda c: c in big, soft=True)
                    self.squeezing = path is not None
            if path:
                if path[-1] != self.target:
                    self.target, self.target_moves = path[-1], 0
                self.target_moves += 1
                if self.target_moves > 40:
                    self.blacklist.add(self.target)
                    self.target = None
                return self.steer(m, path)
            # nothing to explore yet, but it hasn't been inside: go in first
            if not (c and self.inside(m, *c)) and not self.entered:
                path = self.plan(m, lambda c: self.inside(m, *c) and m.state(*c) != "occ", True)
                if path:
                    return self.steer(m, path)
            self.phase = "home"

        # home: back to the start square
        if math.hypot(m.x - m.start[0], m.y - m.start[1]) < self.home_tol:
            return None
        goal = m.cell_of(*m.start)
        path = self.plan(m, lambda c: c == goal, True)
        if not path:
            return None
        return self.steer(m, path)
