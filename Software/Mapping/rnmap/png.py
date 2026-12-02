"""Draw a map as PNG bytes (standard library only: zlib + struct).

    grey = unknown, white = free, black = occupied (shaded by confidence)
    blue lines = the arena's true walls and boxes (if given)
    green = where the robot really went (simulator only), red = where it thinks it went

key() says the same for one picture, only what's in it (every diagram has a key:
Development/Coding-Standards.md, principle 7); the colours are named once, below, for both.
"""

import math
import struct
import zlib


UNKNOWN, FREE, OCCUPIED = [200, 200, 200], [255, 255, 255], [0, 0, 0]
WALLS, TRUE_PATH, BELIEVED = [40, 90, 220], [30, 160, 60], [220, 40, 40]


def hexed(c):
    """A colour as the web writes it: [30, 160, 60] -> "#1ea03c"."""
    return "#" + "".join(f"{v:02x}" for v in c)


def key(m=None, segs=None, true_path=None):
    """What each colour in render(m, segs, true_path)'s picture means, only those it draws:
    [(colour, what)]. Without a map, every colour a map can have."""
    cells = [m.get(i, j) for j in range(m.ny) for i in range(m.nx)] if m is not None else None
    out = [(hexed(UNKNOWN), "grey: not seen yet")]
    if cells is None or any(v <= -0.6 for v in cells):
        out.append((hexed(FREE), "white: free (lighter, surer)"))
    if cells is None or any(v >= 0.6 for v in cells):
        out.append((hexed(OCCUPIED), "black: something there (darker, surer)"))
    if segs:
        out.append((hexed(WALLS), "blue: the arena's walls and boxes"))
    if true_path and len(true_path) > 1:
        out.append((hexed(TRUE_PATH), "green: where it really went (the demo robot)"))
    if m is None or len(m.path or []) > 1:
        out.append((hexed(BELIEVED), "red: where it thinks it went"))
    out.append(("ring:" + hexed(BELIEVED), "red ring: where it thinks it is now, its size"))
    return out


def png_bytes(w, h, rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def render(m, segs=None, true_path=None, scale=6):
    W, H = m.nx * scale, m.ny * scale
    img = [UNKNOWN * W for _ in range(H)]

    def put(px, py, col):
        if 0 <= px < W and 0 <= py < H:
            img[py][px * 3:px * 3 + 3] = col

    for j in range(m.ny):
        for i in range(m.nx):
            v = m.get(i, j)
            g = UNKNOWN[0] if abs(v) < 0.6 else max(0, min(255, int(128 - v * 32)))   # toward FREE or OCCUPIED
            for dy in range(scale):
                row = img[H - 1 - (j * scale + dy)]
                row[i * scale * 3:(i + 1) * scale * 3] = [g, g, g] * scale

    def to_px(x, y):
        return int((x - m.x0) / m.cell * scale), H - 1 - int((y - m.y0) / m.cell * scale)

    def line(p, q, col):
        (x1, y1), (x2, y2) = to_px(*p), to_px(*q)
        n = max(abs(x2 - x1), abs(y2 - y1), 1)
        for k in range(n + 1):
            put(round(x1 + (x2 - x1) * k / n), round(y1 + (y2 - y1) * k / n), col)

    for s in segs or []:
        line((s[0], s[1]), (s[2], s[3]), WALLS)
    for path, col in ((true_path, TRUE_PATH), (m.path, BELIEVED)):
        if path:
            for p, q in zip(path, path[1:]):
                line(p, q, col)
    # the robot, where it thinks it is
    cx, cy = to_px(m.x, m.y)
    for a in range(0, 360, 10):
        put(cx + int(m.radius / m.cell * scale * math.cos(math.radians(a))),
            cy - int(m.radius / m.cell * scale * math.sin(math.radians(a))), BELIEVED)
    return png_bytes(W, H, img)
