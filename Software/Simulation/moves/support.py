#!/usr/bin/env python3
"""The support polygon: is a legged robot's centre of mass over its feet? (proposal 0082, for any legged robot)

A robot standing on three or more feet stays up, slowly moved, while the shadow of its centre of mass
(straight down onto the ground) is inside the polygon its feet that are down make (their convex hull).
How far inside is the **static margin**: the distance from the shadow to the polygon's nearest edge,
negative when it's outside (the robot tips). Momentum, a foot slipping and the servos' strength are the
physics' (physics.py); this is the simple, static part, the balance check a hexapod's moves are written
against, and the first part of proposal 0072 (a hexapod's gait stability: the margin through a gait).

    import support
    support.margin([(0, 0), (1, 0), (1, 1), (0, 1)], (0.5, 0.5))     # 0.5: half the side
    support.hull(points)                                             # the polygon, anticlockwise

Points are (x, y) in metres on the ground. Fewer than three feet down make no area: the margin is then
the distance to the line (two feet) or the point (one), negative (it can only balance on a knife edge).
Standard library only.
"""

import math


def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def hull(points):
    """The convex hull of points, anticlockwise, without repeats (the monotone chain)."""
    pts = sorted({(float(x), float(y)) for x, y in points})
    if len(pts) <= 2:
        return pts
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and _cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and _cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _to_segment(p, a, b):
    """The distance from p to the segment a-b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dy * dy
    t = 0.0 if n == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / n))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def margin(feet, com):
    """The static margin (metres): how far the centre of mass's shadow com (x, y) is inside the support
    polygon of the feet that are down (their (x, y)), to its nearest edge; negative outside it, and
    with fewer than three feet (no area) minus the distance to what they make."""
    poly = hull(feet)
    if not poly:
        return -math.inf
    if len(poly) < 3:
        a, b = poly[0], poly[-1]
        return -_to_segment(com, a, b)
    edge = min(_to_segment(com, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))
    inside = all(_cross(poly[i], poly[(i + 1) % len(poly)], com) >= 0 for i in range(len(poly)))
    return edge if inside else -edge
