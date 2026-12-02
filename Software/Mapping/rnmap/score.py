"""Score a map against the arena's truth (Mission/Obstacle-Course.md, "Mapping (E)").

    coverage        share of the arena's floor the map marks as seen (free or occupied)
    wall_error_cm   average distance from each true wall / box edge to the nearest mapped
                    obstacle square (capped at 50 cm): how completely and accurately walls
                    were found
    false_cm        average distance from each mapped obstacle square to the nearest true
                    one: blur and phantom walls
    boxes_found     boxes with at least 30 % of their outline mapped within 10 cm
    return_cm       distance from where the robot really stopped to its start (the door)
"""

import math


def truth_cells(m, segs):
    cells = set()
    for x1, y1, x2, y2 in segs:
        n = max(1, int(math.hypot(x2 - x1, y2 - y1) / (m.cell / 4)))
        for k in range(n + 1):
            c = m.cell_of(x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n)
            if c:
                cells.add(c)
    return cells


def nearest(c, cells, cell):
    if not cells:
        return 0.5
    return min(0.5, min(math.hypot(c[0] - d[0], c[1] - d[1]) for d in cells) * cell)


def score(m, arena, true_xy):
    occ_truth = truth_cells(m, arena.segs)
    x0, y0, x1, y1 = arena.interior
    grow = set()
    for c in occ_truth:
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                grow.add((c[0] + di, c[1] + dj))
    floor = []
    for j in range(m.ny):
        for i in range(m.nx):
            x, y = m.centre(i, j)
            if x0 < x < x1 and y0 < y < y1 and not arena.in_box(x, y) and (i, j) not in grow:
                floor.append((i, j))
    seen = sum(1 for c in floor if m.state(*c) != "unknown")
    margin = 0.15
    map_occ = {(i, j) for j in range(m.ny) for i in range(m.nx) if m.state(i, j) == "occ"
               and x0 - margin < m.centre(i, j)[0] < x1 + margin
               and y0 - margin < m.centre(i, j)[1] < y1 + margin}
    wall = sum(nearest(c, map_occ, m.cell) for c in occ_truth) / max(1, len(occ_truth))
    false = sum(nearest(c, occ_truth, m.cell) for c in map_occ) / max(1, len(map_occ))
    found = 0
    for bx, by, bw, bh in arena.boxes:
        outline = truth_cells(m, [(bx, by, bx + bw, by), (bx + bw, by, bx + bw, by + bh),
                                  (bx + bw, by + bh, bx, by + bh), (bx, by + bh, bx, by)])
        near = sum(1 for c in outline if nearest(c, map_occ, m.cell) <= 0.10)
        if outline and near / len(outline) >= 0.3:
            found += 1
    sx, sy = arena.start[0], arena.start[1]
    return {"coverage": round(seen / max(1, len(floor)), 3),
            "wall_error_cm": round(wall * 100, 1),
            "false_cm": round(false * 100, 1),
            "boxes_found": found, "boxes": len(arena.boxes),
            "return_cm": round(math.hypot(true_xy[0] - sx, true_xy[1] - sy) * 100, 1)}
