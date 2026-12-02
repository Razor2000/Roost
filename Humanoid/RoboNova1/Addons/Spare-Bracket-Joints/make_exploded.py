"""Draws the exploded views of the Spare-Bracket-Joints builds: one SVG per build, seen from
above and to the front-right, each part tagged STAYS, REUSE AS IS, ALTER (cuts and holes in
red) or NEW.

Generated files: the *-exploded.svg beside this script. Edit this script, not the SVGs, then run
    python make_exploded.py            (writes them beside this script)
    python make_exploded.py OUT_DIR    (writes them somewhere else, e.g. to compare)

Each part is a few boxes and cylinders in millimetres (x to the robot's left as you face it is
-x, so +x is to the viewer's right; y runs from the front to the back; z is up), projected with a
fixed three-quarter view. Sizes are the block model's (HSR-8498HB 40 x 20 x 36 mm, brackets
1.5 mm), simplified: these are drawings to show what goes where, not a fit check.
"""
import math
import os
import sys
import textwrap
from xml.sax.saxutils import escape as esc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else HERE
W = 900
CX = 210                      # the stack's centre line on the page
LX = 450                      # labels start here
S = 2.6                       # pixels per millimetre
YAW, PITCH = math.radians(32), math.radians(24)
LIGHT = (-0.35, -0.55, 0.76)  # from the front-left, above
TAGS = {  # name: (text, fg, bg)
    "stays": ("STAYS", "#444441", "#E4E2DA"),
    "reuse": ("REUSE AS IS", "#0F6E56", "#DDF3EA"),
    "alter": ("ALTER", "#A32D2D", "#FBE3E3"),
    "new":   ("NEW", "#185FA5", "#E3EEFA"),
}
GOLD, SPARE, ROBOT_GOLD = "#C9A227", "#E3C76A", "#C9A227"
SERVO, NEW_SERVO, HORN, RED = "#3A3A38", "#2F3F5C", "#55554F", "#C0392B"
GREY, BLOCK = "#9A9890", "#DAD8D0"


def text(x, y, s, size=12, fill="#2C2C2A", weight=None, anchor=None):
    w = f' font-weight="{weight}"' if weight else ""
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{w}{a}>{esc(s)}</text>'


# ---------------------------------------------------------------- 3D -> page
def view(p):
    """(x, y, z) mm -> (u, v, depth): u right, v down the page, depth away from the viewer."""
    x, y, z = p
    x1 = x * math.cos(YAW) + y * math.sin(YAW)
    y1 = -x * math.sin(YAW) + y * math.cos(YAW)
    y2 = y1 * math.cos(PITCH) - z * math.sin(PITCH)
    z2 = y1 * math.sin(PITCH) + z * math.cos(PITCH)
    return x1 * S, -z2 * S, y2


def facing(n):
    """True when a face with outward normal n faces the viewer."""
    return view(n)[2] < 0


def shade(hex_colour, n):
    dot = sum(a * b for a, b in zip(n, LIGHT))
    k = 0.62 + 0.38 * max(0.0, dot)
    r, g, b = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
    return f"#{min(255, int(r * k + 18)):02X}{min(255, int(g * k + 18)):02X}{min(255, int(b * k + 18)):02X}"


def darker(hex_colour, k=0.55):
    r, g, b = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
    return f"#{int(r * k):02X}{int(g * k):02X}{int(b * k):02X}"


class Part:
    """A list of faces, decals and lines in millimetres, drawn back to front."""

    def __init__(self, fade=False):
        self.faces = []      # (points, colour, normal)
        self.decals = []     # (points, fill, stroke, normal, dashed)
        self.lines = []      # (points, colour, dashed, width)
        self.fade = fade

    # ---- primitives
    def box(self, lo, hi, colour, frame=None):
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        c = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        quads = [((0, 1, 3, 2), (-1, 0, 0)), ((4, 6, 7, 5), (1, 0, 0)), ((0, 4, 5, 1), (0, -1, 0)),
                 ((2, 3, 7, 6), (0, 1, 0)), ((0, 2, 6, 4), (0, 0, -1)), ((1, 5, 7, 3), (0, 0, 1))]
        for idx, n in quads:
            pts = [c[i] for i in idx]
            if frame:
                pts = [frame(p) for p in pts]
                n = frame(n, vector=True)
            self.faces.append((pts, colour, n))

    def cylinder(self, centre, axis, r, h, colour, n=20, frame=None):
        a = _unit(axis)
        u, w = _perp(a)
        ring = [[centre[k] + r * (math.cos(t) * u[k] + math.sin(t) * w[k]) for k in range(3)]
                for t in (2 * math.pi * i / n for i in range(n))]
        top = [[p[k] + h * a[k] for k in range(3)] for p in ring]
        faces = [(list(reversed(ring)), tuple(-x for x in a)), (top, a)]
        for i in range(n):
            j = (i + 1) % n
            mid = 2 * math.pi * (i + 0.5) / n
            nn = tuple(math.cos(mid) * u[k] + math.sin(mid) * w[k] for k in range(3))
            faces.append(([ring[i], ring[j], top[j], top[i]], nn))
        for pts, nn in faces:
            if frame:
                pts = [frame(p) for p in pts]
                nn = frame(nn, vector=True)
            self.faces.append((pts, colour, nn))

    def disc(self, centre, normal, r, fill, stroke=None, dashed=False, n=20, frame=None):
        a = _unit(normal)
        u, w = _perp(a)
        c = [centre[k] + 0.05 * a[k] for k in range(3)]
        pts = [[c[k] + r * (math.cos(t) * u[k] + math.sin(t) * w[k]) for k in range(3)]
               for t in (2 * math.pi * i / n for i in range(n))]
        if frame:
            pts = [frame(p) for p in pts]
            a = frame(a, vector=True)
        self.decals.append((pts, fill, stroke, a, dashed))

    def patch(self, pts, normal, fill, stroke=None, dashed=False, frame=None):
        if frame:
            pts = [frame(p) for p in pts]
            normal = frame(normal, vector=True)
        self.decals.append((pts, fill, stroke, normal, dashed))

    def line(self, pts, colour=RED, dashed=True, width=2.2, frame=None):
        if frame:
            pts = [frame(p) for p in pts]
        self.lines.append((pts, colour, dashed, width))

    # ---- drawing
    def bbox(self):
        pts = [view(p) for f in self.faces for p in f[0]]
        us, vs = [p[0] for p in pts], [p[1] for p in pts]
        return min(us), max(us), min(vs), max(vs)

    def svg(self, du, dv):
        items, planes = [], []
        for pts, colour, n in self.faces:
            if not facing(n):
                continue
            vp = [view(p) for p in pts]
            depth = sum(p[2] for p in vp) / len(vp)
            nu = _unit(n)
            planes.append((nu, sum(a * b for a, b in zip(nu, pts[0])), depth, pts))
            fill = shade(colour, nu)
            items.append((depth, f'<polygon points="{_pts(vp, du, dv)}" fill="{fill}" stroke="{darker(fill)}" '
                                 f'stroke-width="0.6" stroke-linejoin="round"/>'))
        for pts, fill, stroke, n, dashed in self.decals:
            if not facing(n):
                continue
            vp = [view(p) for p in pts]
            depth = sum(p[2] for p in vp) / len(vp) - 0.5
            # a decal is drawn just in front of the face it lies on, wherever on that face it sits
            nu = _unit(n)
            c = [sum(p[k] for p in pts) / len(pts) for k in range(3)]
            for pn, d0, fdepth, fpts in planes:
                if sum(a * b for a, b in zip(pn, nu)) > 0.99 and abs(sum(a * b for a, b in zip(pn, c)) - d0) < 0.3 \
                        and _inside(c, fpts, pn):
                    depth = fdepth - 0.001
                    break
            st = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
            if dashed:
                st += ' stroke-dasharray="4 3"'
            items.append((depth, f'<polygon points="{_pts(vp, du, dv)}" fill="{fill}"{st}/>'))
        items.sort(key=lambda t: -t[0])
        body = "".join(s for _, s in items)
        for pts, colour, dashed, width in self.lines:
            vp = [view(p) for p in pts]
            da = ' stroke-dasharray="7 4"' if dashed else ""
            body += (f'<polyline points="{_pts(vp, du, dv)}" fill="none" stroke="{colour}" '
                     f'stroke-width="{width}"{da} stroke-linecap="round"/>')
        op = ' opacity="0.45"' if self.fade else ""
        return f"<g{op}>{body}</g>"


def _inside(c, pts, n):
    """Whether point c lies within the (convex) face pts, seen along its normal n."""
    sign = 0
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        e = [b[k] - a[k] for k in range(3)]
        w = [c[k] - a[k] for k in range(3)]
        cr = (e[1] * w[2] - e[2] * w[1], e[2] * w[0] - e[0] * w[2], e[0] * w[1] - e[1] * w[0])
        s = sum(cr[k] * n[k] for k in range(3))
        if abs(s) < 1e-9:
            continue
        if sign == 0:
            sign = 1 if s > 0 else -1
        elif (s > 0) != (sign > 0):
            return False
    return True


def _unit(v):
    m = math.sqrt(sum(x * x for x in v)) or 1.0
    return tuple(x / m for x in v)


def _perp(a):
    t = (0, 0, 1) if abs(a[2]) < 0.9 else (1, 0, 0)
    u = _unit((a[1] * t[2] - a[2] * t[1], a[2] * t[0] - a[0] * t[2], a[0] * t[1] - a[1] * t[0]))
    w = (a[1] * u[2] - a[2] * u[1], a[2] * u[0] - a[0] * u[2], a[0] * u[1] - a[1] * u[0])
    return u, w


def _pts(vp, du, dv):
    return " ".join(f"{p[0] + du:.1f},{p[1] + dv:.1f}" for p in vp)


def frame_of(x="x", y="y", z="z", at=(0, 0, 0)):
    """A local frame: where the local x, y and z axes point in the world ('x', '-y', ...)."""
    axes = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}

    def vec(s):
        v = axes[s[-1]]
        return tuple(-c for c in v) if s.startswith("-") else v
    X, Y, Z = vec(x), vec(y), vec(z)

    def f(p, vector=False):
        q = tuple(p[0] * X[k] + p[1] * Y[k] + p[2] * Z[k] for k in range(3))
        return q if vector else tuple(q[k] + at[k] for k in range(3))
    return f


# ---------------------------------------------------------------- the parts
def servo(colour=NEW_SERVO, idler=True, fade=False, **orient):
    """HSR-8498HB: shaft on local +z, the body 40 mm along local x (shaft 10 mm from one end),
    20 mm along local y, 36 mm along local z."""
    f = frame_of(**orient)
    p = Part(fade)
    p.box((-10, -10, -18), (30, 10, 18), colour, frame=f)
    p.cylinder((0, 0, 18), (0, 0, 1), 12, 5.5, HORN, frame=f)
    p.disc((0, 0, 23.5), (0, 0, 1), 3, "#888780", frame=f)
    if idler:
        p.cylinder((0, 0, -18), (0, 0, -1), 8, 4, HORN, frame=f)
    p.patch([(8, -10, 4), (24, -10, 4), (24, -10, 12), (8, -10, 12)], (0, -1, 0), "#E8E6DE", frame=f)
    return p


def ubracket(colour=SPARE, fade=False, span=49, width=24, ear=26, marks=(), **orient):
    """A U bracket: base in local z = 0..1.5, ears at local x = +-span/2 rising to local +z."""
    f = frame_of(**orient)
    p = Part(fade)
    h = span / 2
    p.box((-h, -width / 2, 0), (h, width / 2, 1.5), colour, frame=f)
    for s in (-1, 1):
        x0 = s * h - (1.5 if s > 0 else 0)
        p.box((x0, -width / 2, 0), (x0 + 1.5, width / 2, ear), colour, frame=f)
        p.disc((s * h, 0, ear - 7), (s, 0, 0), 4.5, "#FFFFFF", "#8A6D12", frame=f)
    p.disc((0, 0, 1.5), (0, 0, 1), 4, "#FFFFFF", "#8A6D12", frame=f)
    if "drill-ear" in marks:
        p.disc((h, 0, ear - 16), (1, 0, 0), 3, "#FFFFFF", RED, frame=f)
    return p


def plate(size, colour=SPARE, fade=False, hole=None, window=None, octagon=False, **orient):
    """A flat plate, size (x, y, z) with z the thin side, centred; optional round hole or window."""
    f = frame_of(**orient)
    p = Part(fade)
    sx, sy, sz = size
    p.box((-sx / 2, -sy / 2, 0), (sx / 2, sy / 2, sz), colour, frame=f)
    if hole:
        p.disc((hole[0], hole[1], sz), (0, 0, 1), hole[2], "#FFFFFF", "#8A6D12", frame=f)
    if window:
        wx, wy = window
        if octagon:
            pts = [(wx / 2 * math.cos(math.pi / 8 + i * math.pi / 4) / math.cos(math.pi / 8),
                    wy / 2 * math.sin(math.pi / 8 + i * math.pi / 4) / math.cos(math.pi / 8), sz + 0.05) for i in range(8)]
        else:
            pts = [(-wx / 2, -wy / 2, sz + 0.05), (wx / 2, -wy / 2, sz + 0.05), (wx / 2, wy / 2, sz + 0.05),
                   (-wx / 2, wy / 2, sz + 0.05)]
        p.patch(pts, (0, 0, 1), "#FFFFFF", "#8A6D12", frame=f)
    return p


def iplates(colour=SPARE, fade=False, length=56, gap=26, **orient):
    """A pair of I-plates: long along local z, faces along local y, a hole at each end."""
    f = frame_of(**orient)
    p = Part(fade)
    for y in (-gap / 2, gap / 2 - 1.5):
        p.box((-7, y, 0), (7, y + 1.5, length), colour, frame=f)
        for z in (7, length - 7):
            p.disc((0, y, z), (0, -1, 0), 3.5, "#FFFFFF", "#8A6D12", frame=f)
    return p


def head():
    p = Part()
    p.box((-17.5, -17.5, 0), (17.5, 17.5, 32), GOLD)
    p.patch([(-12, -17.5, 12), (12, -17.5, 12), (12, -17.5, 22), (-12, -17.5, 22)], (0, -1, 0), "#2C2C2A")
    p.disc((0, -17.55, 17), (0, -1, 0), 3.5, "#378ADD")
    return p


def horn():
    p = Part()
    p.cylinder((0, 0, 0), (0, 0, 1), 12, 5.5, HORN)
    p.disc((0, 0, 5.5), (0, 0, 1), 3, "#888780")
    return p


def screws(n=2, spread=24):
    p = Part()
    for i in range(n):
        x = -spread / 2 + i * spread / max(n - 1, 1)
        p.cylinder((x, 0, 0), (0, 0, 1), 1, 8, "#888780", n=10)
        p.cylinder((x, 0, 8), (0, 0, 1), 2.2, 1.5, "#5F5E5A", n=12)
    return p


def camera():
    p = Part()
    p.box((-15, -10, 0), (15, 10, 18), "#7A7870")
    p.cylinder((0, -10, 9), (0, -1, 0), 6, 4, "#2C2C2A")
    p.disc((0, -14.05, 9), (0, -1, 0), 4, "#378ADD")
    return p


def gripper(marks=()):
    p = Part()
    p.box((-16, -10, 22), (16, 10, 32), "#7A7870")
    for s in (-1, 1):
        p.box((s * 12 - 3, -6, 0), (s * 12 + 3, 6, 22), "#5F5E5A")
    if "drill" in marks:
        for x in (-8, 8):
            p.disc((x, 0, 32), (0, 0, 1), 2.5, "#FFFFFF", RED)
    return p


def block(w=80, d=50, h=26):
    p = Part()
    p.box((-w / 2, -d / 2, 0), (w / 2, d / 2, h), BLOCK)
    return p


def frame_pair(colour=SPARE, w=74, h=34, depth=44, cut=None, drill=0, window=True):
    """A pair of cut body-frame halves: vertical plates at the front and back."""
    p = Part()
    for y in (-depth / 2, depth / 2 - 1.5):
        p.box((-w / 2, y, 0), (w / 2, y + 1.5, h), colour)
    if window:
        p.patch([(-w / 2 + 12, -depth / 2 - 0.05, 8), (w / 2 - 12, -depth / 2 - 0.05, 8),
                 (w / 2 - 12, -depth / 2 - 0.05, h - 8), (-w / 2 + 12, -depth / 2 - 0.05, h - 8)], (0, -1, 0),
                "#FFFFFF", "#8A6D12")
    zc = {"top": h, "bottom": 0}.get(cut)
    if zc is not None:
        for y in (-depth / 2 - 0.1, depth / 2 + 0.1):
            p.line([(-w / 2 - 4, y, zc), (w / 2 + 4, y, zc)])
    for i in range(drill):
        x = -w / 2 + 10 + i * (w - 20) / max(drill - 1, 1)
        p.disc((x, -depth / 2, h / 2 if cut is None else (5 if cut == "bottom" else h - 5)), (0, -1, 0), 2.6,
               "#FFFFFF", RED)
    return p


# ---------------------------------------------------------------- the page
def tag(x, y, name):
    t, fg, bg = TAGS[name]
    w = 8 + 7.2 * len(t)
    return (f'<rect x="{x}" y="{y - 12}" width="{w:.1f}" height="17" rx="8.5" fill="{bg}" stroke="{fg}" '
            f'stroke-width="0.8"/>' + text(x + w / 2, y + 1, t, 10.5, fg, "700", "middle")), w


# Marks for the drawings' keys, each in a 28 x 16 box from (0, -12), with what it means
CUT = (f'<line x1="0" y1="-4" x2="28" y2="-4" stroke="{RED}" stroke-width="2.2" stroke-dasharray="5 4"/>', "a cut or a hole to make")
ASSEMBLY = ('<line x1="0" y1="-4" x2="28" y2="-4" stroke="#B4B2A9" stroke-width="1" stroke-dasharray="2 4"/>', "the assembly line the parts slide along")
SPARE_MARK = (f'<rect x="4" y="-12" width="20" height="16" fill="{SPARE}" stroke="{darker(SPARE)}"/>', "a spare bracket (the robot's own: darker gold)")
SERVO_MARK = (f'<rect x="4" y="-12" width="20" height="16" fill="{NEW_SERVO}"/>', "a new servo (the robot's own: near black)")
CALLOUT = ('<circle cx="14" cy="-4" r="7" fill="#185FA5"/><text x="14" y="-0.5" font-size="9.5" fill="#FFFFFF" font-weight="700" text-anchor="middle">A</text>',
           "a fixing, lettered as in the list beside it")
FADED = (f'<rect x="4" y="-12" width="20" height="16" fill="{GOLD}" opacity="0.3"/>', "faint: fitted in an earlier step")
HOLE = (f'<circle cx="14" cy="-4" r="4" fill="none" stroke="{RED}" stroke-width="1.6"/>', "red: a hole to drill")
SCREW_OUT = ('<line x1="0" y1="-4" x2="28" y2="-4" stroke="#55554F" stroke-width="1.2" stroke-dasharray="3 3"/>', "dashed: where a screw goes, pulled out of its hole")


def key_rows(marks, ly, x=40, col=420):
    """Two to a row: each mark, then what it means. Returns (svg, the y below them)."""
    out = ""
    for i, (m, desc) in enumerate(marks):
        lx = x + col * (i % 2)
        out += f'<g transform="translate({lx} {ly})">{m}</g>' + text(lx + 36, ly, desc, 11.5, "#5F5E5A")
        if i % 2:
            ly += 24
    return out, ly + 24 * (len(marks) % 2)


def draw(name, title, items, aside=None):
    body, y = [], 110
    for it in items:
        notes = []
        for line in it.get("notes", []):
            red = "!" if line.startswith("!") else ""
            notes += [red + w for w in textwrap.wrap(line.lstrip("!"), 62)]
        it = {**it, "notes": notes}
        part = it["part"]
        u0, u1, v0, v1 = part.bbox()
        dv = y - v0
        body.append(part.svg(CX, dv))
        lines = 1 + len(it.get("notes", []))
        mid = y + (v1 - v0) / 2
        ly = mid - 15 * (lines - 1) / 2 + 4
        tg, tw = tag(LX, ly, it["tag"])
        body.append(f'<line x1="{CX + u1 + 8:.1f}" y1="{mid:.1f}" x2="{LX - 8}" y2="{ly - 4:.1f}" stroke="#B4B2A9" '
                    f'stroke-width="0.8"/>')
        body.append(tg)
        body.append(text(LX + tw + 8, ly + 1, it["title"], 13, weight="600"))
        for i, line in enumerate(it.get("notes", [])):
            red = line.startswith("!")
            body.append(text(LX, ly + 18 + 15 * i, line.lstrip("!"), 12, "#C0392B" if red else "#5F5E5A"))
        y += max(v1 - v0, 15 * lines + 6) + it.get("gap", 26)
    axis = f'<line x1="{CX}" y1="100" x2="{CX}" y2="{y - 16}" stroke="#B4B2A9" stroke-width="1" stroke-dasharray="2 4"/>'
    extra = ""
    if aside and isinstance(aside, tuple):
        aside = [aside]
    for tg_name, lines in (aside or []):
        extra += f'<rect x="20" y="{y}" width="{W - 40}" height="{20 + 16 * len(lines)}" rx="8" fill="#FAF9F5" stroke="#D3D1C7"/>'
        tg, tw = tag(34, y + 22, tg_name)
        extra += tg
        for i, line in enumerate(lines):
            extra += text(34 + tw + 10, y + 23 + 16 * i, line, 12)
        y += 30 + 16 * len(lines)
    leg = ""
    rows = [[("stays", "the robot's own part, unchanged (drawn faint)"), ("reuse", "a spare or robot part, used unchanged")],
            [("alter", "cut or drilled: the red marks show where"), ("new", "to buy (new servos in blue-grey)")]]
    ly = y + 22
    for row in rows:
        lx = 40
        for k, desc in row:
            tg, tw = tag(lx, ly, k)
            leg += tg + text(lx + tw + 6, ly + 1, desc, 11.5, "#5F5E5A")
            lx += 420
        ly += 24
    # the marks and colours too (every diagram has a key: Development/Coding-Standards.md, principle 7)
    more, ly = key_rows([CUT, ASSEMBLY, SPARE_MARK, SERVO_MARK], ly)
    H = ly + 8
    leg = '<g class="diagram-key">' + leg + more + "</g>"
    desc = (f"{title}, exploded along its assembly line and seen from above and to the front-right. Each part is "
            f"tagged STAYS (the robot's own, unchanged), REUSE AS IS (a spare or robot part used unchanged), ALTER "
            f"(cut or drilled; the cuts and holes are marked in red) or NEW (to buy). "
            + " ".join(i["title"] + ": " + "; ".join(n.lstrip("!") for n in i.get("notes", [])) + "." for i in items))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H:.0f}" viewBox="0 0 {W} {H:.0f}" role="img" '
           f'font-family="Segoe UI, Helvetica, Arial, sans-serif">\n<title>{esc(title)} (exploded, estimate)</title>\n'
           f'<desc>{esc(desc)}</desc>\n<rect width="{W}" height="{H:.0f}" fill="#FFFFFF"/>\n'
           + text(W / 2, 32, title + ": exploded view", 17, weight="600", anchor="middle") + "\n"
           + text(W / 2, 52, "Seen from above and to the front-right. Not to scale: a design draft, nothing here "
                  "has been test-fitted.", 12, "#5F5E5A", anchor="middle") + "\n"
           + text(CX, 88, "parts in assembly order, top to bottom", 11, "#888780", anchor="middle") + "\n"
           + axis + "\n" + "\n".join(body) + "\n" + extra + leg + "\n</svg>\n")
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("wrote", name)


def top_frame():
    """The spare top frame (0007), as in the manual (p.36): a window over each shoulder servo and,
    between them, two round holes one behind the other with the horn's spot (no hole) between
    them; a flange bent down at each end. The shaft goes up the front hole (-y), opened out if
    needed (red dashes); two case-screw holes to drill behind it (red)."""
    p = plate((80, 50, 1.5), window=None)
    for x in (-27, 27):
        p.patch([(x - 10, -14, 1.55), (x + 10, -14, 1.55), (x + 10, 14, 1.55), (x - 10, 14, 1.55)], (0, 0, 1),
                "#FFFFFF", "#8A6D12")
    for y in (-15, 15):
        p.disc((0, y, 1.5), (0, 0, 1), 6.5, "#FFFFFF", "#8A6D12")
    for x, y in ((-6, -6), (6, -6), (-6, 6), (6, 6)):
        p.disc((x, y, 1.5), (0, 0, 1), 1.1, "#FFFFFF", "#8A6D12", n=10)
    p.disc((0, -15, 1.5), (0, 0, 1), 8.5, "none", RED, dashed=True)
    for x in (-7, 7):
        p.disc((x, 12, 1.5), (0, 0, 1), 1.6, "#FFFFFF", RED)
    for x in (-40, 38.5):
        p.box((x, -25, -10), (x + 1.5, 25, 0), SPARE)
    return p


def floor_plate():
    """The lower strip cut from the spare front frame (0006), laid flat: its horn holes opened 3 mm
    outward (dashed) and the yaw servos' case-screw holes (red)."""
    p = plate((110, 26, 1.5))
    for x in (-27, 27):
        p.disc((x, 0, 1.5), (0, 0, 1), 7, "#FFFFFF", "#8A6D12")
        p.disc((x + (3 if x > 0 else -3), 0, 1.5), (0, 0, 1), 7, "none", RED, dashed=True)
        for y in (-6, 6):
            p.disc((x + (-22 if x > 0 else 22), y, 1.5), (0, 0, 1), 1.2, "#FFFFFF", RED, n=10)
    p.line([(-58, 13.2, 1.6), (58, 13.2, 1.6)])
    return p


def corner_pair():
    p = Part()
    for x in (-42, 42):
        f = frame_of(at=(x, 0, 0))
        q = ubracket(span=22, width=16, ear=18, marks=("drill-ear",))
        for pts, c, n in q.faces:
            p.faces.append(([f(v) for v in pts], c, n))
        for pts, fill, st, n, d in q.decals:
            p.decals.append(([f(v) for v in pts], fill, st, n, d))
    return p


def mount_pair_x():
    """The 0010 + 0009 mount for a servo whose shaft runs left to right: two plates facing +-x."""
    p = Part()
    for x, octagon in ((22, False), (-23.5, True)):
        q = plate((42, 24, 1.5), hole=None if octagon else (0, 0, 7), window=(20, 16) if octagon else None,
                  octagon=octagon, x="y", y="z", z="x", at=(x, 0, 0))
        p.faces += q.faces
        p.decals += q.decals
    return p


def mount_plate(octagon):
    return plate((42, 24, 1.5), hole=None if octagon else (0, 0, 7), window=(20, 16) if octagon else None,
                 octagon=octagon, x="x", y="z", z="-y")


def adapter_plate():
    """The adapter cut from the spare front frame's offcut: spans the mount's two lower flanges."""
    p = plate((26, 42, 1.5))
    for x in (-8, 8):
        for y in (-16, 16):
            p.disc((x, y, 1.5), (0, 0, 1), 1.2, "#FFFFFF", RED, n=10)
    return p


# ---------------------------------------------------------------- the hip-yaw build, step by step
# World millimetres for the left hip: x outward (+x, the viewer's right as you face the robot),
# y front (-) to back (+), z up. The yaw axis is x = 0 in steps 3 and 4; steps 1 and 2 show the
# whole pelvis bottom, the hips at x = +-HIP. All sizes are estimates from the block model.
HIP = 30          # yaw axes from the centre line: 3 mm further out than the hip-roll axes (27)
SPAN = 47         # a U's ears, outside to outside (a servo over its horn and idler)
FRAME_Y = 18      # the robot's front and back frames' inner faces (the hip servos' faces)


def merge(*parts):
    p = Part()
    for q in parts:
        p.faces += q.faces
        p.decals += q.decals
        p.lines += q.lines
    return p


def moved(part, dx=0, dy=0, dz=0):
    p = Part(part.fade)
    sh = lambda pts: [(a + dx, b + dy, c + dz) for a, b, c in pts]  # noqa: E731
    p.faces = [(sh(pts), c, n) for pts, c, n in part.faces]
    p.decals = [(sh(pts), f, s, n, d) for pts, f, s, n, d in part.decals]
    p.lines = [(sh(pts), c, d, w) for pts, c, d, w in part.lines]
    return p


def screw(at, axis, pull=7, length=4, head=2.0, colour="#B8B6AE"):
    """A screw pulled out of its hole by `pull` mm against `axis` (the way it goes in), with a
    dashed line to the hole. Returns (part, head point) for the label."""
    a = _unit(axis)
    start = tuple(at[k] - a[k] * pull for k in range(3))
    p = Part()
    p.cylinder(start, a, 0.9, length, "#888780", n=8)
    p.cylinder(tuple(start[k] - a[k] * 1.4 for k in range(3)), a, head, 1.4, colour, n=10)
    p.line([tuple(start[k] + a[k] * length for k in range(3)), at], "#5F5E5A", True, 1.0)
    return p, tuple(start[k] - a[k] * 1.4 for k in range(3))


def flanged_mount_plate(front, colour=SPARE):
    """0010 (front, round horn hole) or 0009 (back, octagon) on a roll servo whose shaft points to
    -y, its body reaching +x from the shaft; flanges along the top and bottom edges, bent toward
    the servo. World coordinates, yaw axis x = 0, roll axis at z = ROLL_Z."""
    p = Part()
    y0 = -FRAME_Y - 1.5 if front else FRAME_Y
    into = 1 if front else -1                     # the flanges point toward the servo
    x0, x1, zc = -11, 31, ROLL_Z
    p.box((x0, y0, zc - 12), (x1, y0 + 1.5, zc + 12), colour)
    for z in (zc - 12, zc + 10.5):
        ya, yb = (y0, y0 + into * 8) if front else (y0 + 1.5 + into * 8, y0 + 1.5)
        p.box((x0, min(ya, yb), z), (x1, max(ya, yb), z + 1.5), colour)
    n = (0, -1, 0) if front else (0, 1, 0)
    yy = y0 - 0.05 if front else y0 + 1.55
    if front:
        p.disc((0, yy, zc), n, 7, "#FFFFFF", "#8A6D12")
    else:
        p.patch([(10 * math.cos(math.pi / 8 + i * math.pi / 4) / math.cos(math.pi / 8), yy,
                  zc + 10 * math.sin(math.pi / 8 + i * math.pi / 4) / math.cos(math.pi / 8)) for i in range(8)],
                n, "#FFFFFF", "#8A6D12")
    return p


ROLL_Z = -20.5    # step 3: the roll axis, below the yaw horn's face (z = 0)


def steps_hip():
    """The four steps of the hip-yaw build: (title, faded parts, parts, [(head point, letter)], rows)."""
    steps = []

    # Step 1: floor plate and corner brackets under the pelvis (both hips).
    fade = []
    for y in (-FRAME_Y - 1.5, FRAME_Y):
        q = Part(True)
        q.box((-50, y, 3), (50, y + 1.5, 40), GOLD)
        fade.append(q)
    fp = Part()
    fp.box((-56, -13, 0), (56, 13, 1.5), SPARE)
    for x in (-HIP, HIP):
        fp.disc((x, 0, 1.5), (0, 0, 1), 7, "#FFFFFF", "#8A6D12")
        for sx in (-6, 6):
            fp.disc((x + (25 if x < 0 else -25), sx, 1.5), (0, 0, 1), 1.2, "#FFFFFF", RED, n=10)
    parts, calls = [fp], []
    for x in (-48, 48):
        u = ubracket(span=SPAN, width=14, ear=22, x="y", y="x", at=(x, 0, -1.5))
        parts.append(u)
        for y in (-6, 6):
            s, h = screw((x, y, 1.5), (0, 0, -1))
            parts.append(s)
            calls.append((h, "A"))
        for y, sgn in ((-SPAN / 2, 1), (SPAN / 2, -1)):
            s, h = screw((x, y, 14), (0, sgn, 0), pull=9, length=7)
            parts.append(s)
            calls.append((h, "B"))
    steps.append(("1. The floor plate and its corner brackets (under the pelvis)", fade, parts, calls, [
        ("A", "4 × PH/M 2×4 (from the hip crosses)", "down through the floor plate into each corner U's base (tapped): drill the plate 2.2 mm"),
        ("B", "4 × M2 × 6, nut and spacer (NEW)", "through each corner U's ear into the robot's front or back frame, low down: drill both. The ears sit about 2.5 mm off the frames: pack the gap with a nut or washers"),
        ("", "Red holes", "the yaw servos' front case-screw holes, 25 mm in from each horn hole (estimate): drill if the strip's own don't line up"),
    ]))

    # Step 2: the yaw servos (the old hip-roll servos), shafts down through the floor plate.
    parts, calls = [fp], []
    for x in (-HIP, HIP):
        inward = "x" if x < 0 else "-x"
        parts.append(servo(colour=SERVO, x=inward, y="y", z="-z", at=(x, 0, 1.5 + 18 + 6)))
        for y in (-6, 6):
            xs = x + (25 if x < 0 else -25)
            s, h = screw((xs, y, 0), (0, 0, 1), pull=8)
            parts.append(s)
            calls.append((h, "C"))
        parts.append(moved(horn(), x, 0, -14))
        s, h = screw((x, 0, -8.5), (0, 0, 1), pull=6)
        parts.append(s)
        calls.append((h, "D"))
    steps.append(("2. The yaw servos: the robot's hip-roll servos, moved, shafts down", [], parts, calls, [
        ("C", "4 × the servos' own front case screws", "up through the floor plate into each servo's horn face (join 4). Bodies reach inward and meet in the middle: no room left for the battery"),
        ("D", "2 × the horns' own screws", "each horn back on its shaft below the plate. Set the servo to 100 first, horn screw holes square to the front"),
    ]))

    # Step 3: the roll module of the left hip, hung from the yaw horn.
    parts, calls = [], []
    parts.append(ubracket(colour=ROBOT_GOLD, span=SPAN, width=24, ear=26, x="y", y="x", z="-z", at=(0, 0, -1.5)))
    for x, y in ((-6, -6), (6, -6), (-6, 6), (6, 6)):
        s, h = screw((x, y, -1.5), (0, 0, 1), pull=9)
        parts.append(s)
        calls.append((h, "E"))
    parts.append(servo(x="x", y="z", z="-y", at=(0, 0, ROLL_Z)))
    parts.append(flanged_mount_plate(True))
    parts.append(flanged_mount_plate(False))
    for x, z in ((24, ROLL_Z - 6), (24, ROLL_Z + 6)):
        s, h = screw((x, -FRAME_Y - 1.5, z), (0, 1, 0), pull=10)
        parts.append(s)
        calls.append((h, "G"))
        s, h = screw((x, FRAME_Y + 1.5, z), (0, -1, 0), pull=10)
        parts.append(s)
        calls.append((h, "H"))
    for dz in (-6, 6):
        s, h = screw((dz, -SPAN / 2, ROLL_Z), (0, 1, 0), pull=8)
        parts.append(s)
        calls.append((h, "F"))
        s, h = screw((dz, SPAN / 2, ROLL_Z), (0, -1, 0), pull=8)
        parts.append(s)
        calls.append((h, "F"))
    yaw = moved(horn(), 0, 0, 0)
    yaw.fade = True
    steps.append(("3. The roll joint (left hip), hung from the yaw horn", [yaw], parts, calls, [
        ("E", "4 × PH/T 2×4", "up through the 0002's base (from the hip cross) into the yaw horn (join 3), ears front and back"),
        ("G", "2 × the servo's front case screws", "through the spare 0010 into the new roll servo's front face, its horn through the round hole. Made for an HB3: check they line up"),
        ("H", "2-4 × the servo's back case screws", "through the spare 0009 into its back face, the idler through the octagon. Drill the 0009 for any that don't line up"),
        ("F", "8 × PH/T 2×4", "through the 0002's front ear into the roll horn and its back ear into the idler, 4 each (join 1). Body reaching outward"),
    ]))

    # Step 4: the adapter plate and the hip cross's 0001 down to the leg.
    fade = [servo(colour=SERVO, fade=True, x="x", y="z", z="-y", at=(0, 0, ROLL_Z)),
            flanged_mount_plate(True, colour=BLOCK), flanged_mount_plate(False, colour=BLOCK)]
    for q in fade:
        q.fade = True
    za = ROLL_Z - 12 - 1.5            # the adapter's top, under the lower flanges
    parts, calls = [moved(adapter_plate(), 10, 0, za - 1.5)], []
    for x in (2, 18):
        for y in (-16, 16):
            s, h = screw((x, y, za - 1.5), (0, 0, 1), pull=7)
            parts.append(s)
            calls.append((h, "J"))
    zb = za - 1.5 - 6                 # the 0001's base, drawn 6 mm down from the adapter
    parts.append(ubracket(colour=ROBOT_GOLD, span=49, width=24, ear=24, z="-z", y="-y", at=(0, 0, zb)))
    for x in (-8, 8):
        for y in (-6, 6):
            s, h = screw((x, y, za - 1.5), (0, 0, -1), pull=5 + 6 + 3, length=4)
            parts.append(s)
            calls.append((h, "K"))
    parts.append(servo(colour=SERVO, x="-z", y="y", z="x", at=(0, 0, zb - 19)))
    steps.append(("4. The adapter plate and the thigh's U (left hip)", fade, parts, calls, [
        ("J", "4 × PH/M 2×4 (from the hip crosses)", "up through the adapter into the mount's two lower flanges, 2 each (the flanges take PH/M on the shoulders, p.31, so are probably tapped). Outside the 0001's footprint"),
        ("K", "4 × PH/M 2×4", "down through the adapter into the 0001's tapped base, centred under the roll axis (not under the servo's middle)"),
        ("", "Adapter", "cut from the spare front frame's offcut, about 26 × 42 mm: the 0001's base (24 mm) is narrower than the flanges' spacing (about 36 mm), so it can't reach both"),
        ("", "Unchanged", "the 0001's ears stay on the hip-pitch servo's horn and idler (8 PH/T 2×4), as now"),
    ]))
    return steps


def draw_steps(name, title, steps, footer, scales=()):
    global S
    body, y, s0 = [], 100, S
    for i, (st_title, fade, parts, calls, rows) in enumerate(steps):
        S = scales[i] if i < len(scales) else s0
        allp = fade + parts
        u0 = min(p.bbox()[0] for p in allp)
        u1 = max(p.bbox()[1] for p in allp)
        v0 = min(p.bbox()[2] for p in allp)
        v1 = max(p.bbox()[3] for p in allp)
        body.append(text(20, y, st_title, 15, weight="600"))
        top = y + 18
        du, dv = 215 - (u0 + u1) / 2, top - v0
        for p in fade:
            body.append(p.svg(du, dv))
        body.append(merge(*parts).svg(du, dv))
        seen = {}
        for pt, letter in calls:
            u, v, _ = view(pt)
            u, v = u + du, v + dv
            body.append(f'<circle cx="{u:.1f}" cy="{v:.1f}" r="7" fill="#185FA5" stroke="#FFFFFF" stroke-width="1"/>'
                        + text(u, v + 3.5, letter, 9.5, "#FFFFFF", "700", "middle"))
            seen[letter] = True
        ty = top + 6
        for letter, what, where in rows:
            if letter:
                body.append(f'<circle cx="{LX + 8}" cy="{ty - 4}" r="8" fill="#185FA5"/>'
                            + text(LX + 8, ty, letter, 10, "#FFFFFF", "700", "middle"))
            body.append(text(LX + 22, ty, what, 12.5, weight="600"))
            for i, line in enumerate(textwrap.wrap(where, 58)):
                body.append(text(LX + 22, ty + 16 + 14.5 * i, line, 12, "#5F5E5A"))
            ty += 16 + 14.5 * len(textwrap.wrap(where, 58)) + 10
        y = max(top + (v1 - v0), ty) + 34
    S = s0
    extra = ""
    for line in footer:
        extra += text(20, y, line, 12, "#5F5E5A")
        y += 16
    keyed, y = key_rows([CALLOUT, FADED, SCREW_OUT, HOLE, SPARE_MARK, SERVO_MARK], y + 18)
    extra += '<g class="diagram-key">' + keyed + "</g>"
    H = y + 4
    desc = title + ". " + " ".join(s[0] + ": " + "; ".join(f"{r[0]} {r[1]}: {r[2]}" for r in s[4]) + "." for s in steps)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H:.0f}" viewBox="0 0 {W} {H:.0f}" role="img" '
           f'font-family="Segoe UI, Helvetica, Arial, sans-serif">\n<title>{esc(title)} (estimate)</title>\n'
           f'<desc>{esc(desc)}</desc>\n<rect width="{W}" height="{H:.0f}" fill="#FFFFFF"/>\n'
           + text(W / 2, 32, title, 17, weight="600", anchor="middle") + "\n"
           + text(W / 2, 52, "Seen from above and to the front-right; screws pulled out of their holes (dashed). "
                  "Sizes estimated: nothing here has been test-fitted.", 12, "#5F5E5A", anchor="middle") + "\n"
           + "\n".join(body) + "\n" + extra + "\n</svg>\n")
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("wrote", name)


draw("head-pan-exploded.svg", "1. Head pan", [
    {"part": head(), "tag": "reuse", "title": "The robot's head",
         "notes": ["Unchanged: screws to the horn with its 2 PH/T 2×8 screws, as now"]},
    {"part": horn(), "tag": "reuse", "title": "Horn HSR8498HA2 (the robot's)",
         "notes": ["Moves from the top frame onto the new servo's shaft (its horn screw)",
                   "Leave out the 4 PH/T 2×8 that held it to the frame: it must turn"]},
    {"part": top_frame(), "tag": "alter", "title": "Spare top frame HR1B-0007",
         "notes": ["No centre hole: two round holes, the horn's spot between them.",
                   "The shaft goes up the front one: the head sits ~10-12 mm forward",
                   "!Open the front hole out only if the servo's collar doesn't clear it",
                   "!Drill 2 holes for the case screws (unless small holes line up)"]},
    {"part": screws(), "tag": "reuse", "title": "The servo's 2 front case screws",
         "notes": ["Taken out of the servo and put back through the frame"]},
    {"part": servo(x="-y", y="x", z="z"), "tag": "new", "title": "HSR-8498HB, HB2 case, 200 mm (ch 10)",
         "notes": ["Sticker 5 or 7's version; shaft up the front hole, body reaching back",
                   "(an HSR-5498SG or a modern servo also works)"]},
], aside=("stays", ["The robot's own top frame comes out and is kept whole; the spare one goes in its place."]))

draw("swivel-hip-exploded.svg", "2. Hip yaw (left hip)", [
    {"part": servo(colour=SERVO, x="-x", y="-y", z="-z"), "tag": "reuse", "title": "The robot's hip-roll servo (sticker 5)",
         "notes": ["Moved: now the yaw servo (ch 5), inside the pelvis, shaft down,",
                   "body reaching in toward the centre line",
                   "Hung from the floor plate by its 2 front case screws"]},
    {"part": floor_plate(), "tag": "alter", "title": "Floor plate: spare front frame HR1B-0006",
         "notes": ["!Cut off the lower strip below the folded centre channel (red line)",
                   "!Open each horn hole 3 mm outward (the yaw servos meet in the middle)",
                   "!Drill 2 case-screw holes per servo if the strip's own don't line up"]},
    {"part": corner_pair(), "tag": "alter", "title": "2 spare HR1B-0001 as corner brackets",
         "notes": ["Bases under the floor plate's ends: PH/M 2×4 into their tapped holes",
                   "!Drill each ear to meet a hole drilled low in each frame;", "M2 screws, nuts and spacers (NEW)"]},
    {"part": ubracket(colour=ROBOT_GOLD, x="y", y="-x", z="-z"), "tag": "reuse", "title": "HR1B-0002 from the robot's hip cross",
         "notes": ["Base on the yaw horn (4 PH/T 2×4), ears front and back"]},
    {"part": mount_plate(False), "tag": "reuse", "title": "Spare HR1B-0010",
         "notes": ["On the new roll servo's horn face (front)", "Made for an HB3: check its 2 holes on an HB2"],
         "gap": 14},
    {"part": servo(x="x", y="z", z="-y"), "tag": "new", "title": "HSR-8498HB, HB2 case, 300 mm (ch 4)",
         "notes": ["Sticker 11's version: the new roll servo, body reaching outward",
                   "Lies flat; the 0002's ears hold its horn and idler"], "gap": 14},
    {"part": mount_plate(True), "tag": "alter", "title": "Spare HR1B-0009",
         "notes": ["On its back face; check the idler clears the octagon",
                   "!Made for an HB3's 4 back screws: drill for the HB2's"]},
    {"part": adapter_plate(), "tag": "alter", "title": "Adapter plate, about 26 × 42 mm",
         "notes": ["!Cut from the spare front frame's offcut; drill 8 holes",
                   "Across the mount's 2 lower flanges: the 0001 is too narrow to reach both"]},
    {"part": ubracket(colour=ROBOT_GOLD, span=49, z="-z", y="-y"), "tag": "reuse", "title": "HR1B-0001 from the robot's hip cross",
         "notes": ["Base under the adapter, centred under the roll axis (4 PH/M 2×4)"]},
    {"part": servo(colour=SERVO, fade=True, x="-z", y="y", z="x"), "tag": "stays", "title": "Hip-pitch servo (ch 3) and the leg",
         "notes": ["Unchanged"]},
], aside=("stays", ["The robot's front and back frames stay, still holding the shoulders. Where every screw goes: swivel-hip-steps.svg.",
                    "The right hip is the mirror image: sticker 7 becomes yaw (ch 23); a new HB2 300 mm (sticker 12's version) is roll (ch 22)."]))

draw_steps("swivel-hip-steps.svg", "2. Hip yaw: how it goes together, step by step", steps_hip(), [
    "The right hip is the mirror image. Before any step: take the hip crosses apart (4 PH/M 2×4 each: keep them),",
    "and the hip-roll servos off the front frame (front horns, 2 front screws) and back frame (idlers, 2 back screws), p.31-33.",
], scales=(2.6, 2.6, 3.6, 3.4))

draw("waist-yaw-exploded.svg", "3. Waist yaw", [
    {"part": block(), "tag": "stays", "title": "Everything above the waist",
         "notes": ["Chest, shoulders, head: move onto the new chest halves unchanged"]},
    {"part": frame_pair(cut="bottom", drill=2), "tag": "alter", "title": "Chest: upper halves of the spare HR1B-0005 and 0006",
         "notes": ["!Cut each frame across at the waist (red line)", "!Drill 2 holes in each for the U's ears"]},
    {"part": ubracket(x="y", y="-x"), "tag": "reuse", "title": "Spare HR1B-0002",
         "notes": ["Base on the waist horn, ears up to the chest halves"]},
    {"part": plate((42, 24, 1.5), hole=(0, 0, 7), x="y", y="-x"), "tag": "reuse", "title": "Spare HR1B-0010",
         "notes": ["On the horn face (top)"], "gap": 14},
    {"part": servo(idler=False, x="y", y="-x", z="z"), "tag": "new", "title": "HSR-8498HB, HB3 case, 200 mm (ch 17)",
         "notes": ["Sticker 9 or 10's version (no idler), plus an extension lead"], "gap": 14},
    {"part": plate((42, 24, 1.5), window=(20, 16), octagon=True, x="y", y="-x"), "tag": "reuse", "title": "Spare HR1B-0009",
         "notes": ["On the back face"]},
    {"part": frame_pair(cut="top", drill=2), "tag": "alter", "title": "Pelvis: lower halves of the spare HR1B-0005 and 0006",
         "notes": ["!The other halves of the same cut", "!Drill 4 holes in each for the mount's flanges"]},
    {"part": block(), "tag": "stays", "title": "Everything below the waist",
         "notes": ["Hip-roll servos, legs, battery: the servos move onto the pelvis halves"]},
], aside=[("alter", ["The spare front cover (HR1C-0001): cut across at the waist."]),
          ("stays", ["The robot's own front and back frames come out and are kept whole."])])

draw("wrist-roll-exploded.svg", "4. Wrist roll (left hand)", [
    {"part": servo(x="-z", y="x", z="-y"), "tag": "new", "title": "New elbow: HSR-8498HB, HB1, 300 mm (ch 8)",
         "notes": ["Sticker 2's version. The stock elbow (sticker 11) is an HB2,",
                   "with no pentagons for the plates: it comes out",
                   "Hangs from the upper arm's I-plates by its horn and idler"]},
    {"part": iplates(), "tag": "reuse", "title": "2 spare I-plates HR1B-0003",
         "notes": ["Pentagon ends on the new elbow's pentagons, down the arm"]},
    {"part": ubracket(x="y", y="-x", span=28, width=16, ear=20), "tag": "reuse", "title": "A spare U (0001 or 0002)",
         "notes": ["Ears on the plates' horn ends, base down",
                   "8 M2 × 6 screws and nuts (NEW): neither part is tapped"]},
    {"part": servo(), "tag": "new", "title": "Wrist: HSR-8498HB, HB1, 300 mm (ch 11)",
         "notes": ["Sticker 2's version, plus an extension lead", "Its horn screws to the U's base (4 PH/T 2×4)"]},
    {"part": gripper(marks=("drill",)), "tag": "alter", "title": "The robot's gripper (ch 9)",
         "notes": ["!Needs an adapter to the wrist servo's lower pentagon,",
                   "!copied from how it is fixed now (check 6). Never to the idler"]},
])

draw("head-tilt-exploded.svg", "5. Head tilt", [
    {"part": camera(), "tag": "new", "title": "Camera or sensor", "notes": ["M2 screws into the platform's tapped holes"]},
    {"part": ubracket(x="z", y="x", z="-y", span=46, width=20, ear=14), "tag": "reuse",
         "title": "Spare HR1B-0001: the platform",
         "notes": ["Ears on the I-plates' horn ends, base forward", "8 M2 × 6 screws and nuts (NEW)"]},
    {"part": iplates(x="z", y="x", z="-y", length=46, gap=46), "tag": "reuse", "title": "2 spare I-plates HR1B-0003",
         "notes": ["Pentagon ends on the tilt servo's pentagons, pointing forward"]},
    {"part": servo(x="y", y="z", z="x"), "tag": "new", "title": "HSR-8498HB, HB1 case, 200 mm (ch 11 or 17)",
         "notes": ["Sticker 1 or 3's version", "Shaft left to right; the U's ears hold its horn and idler"]},
    {"part": ubracket(), "tag": "reuse", "title": "A spare U (0001 or 0002)",
         "notes": ["Base on the pan horn (4 PH/T 2×4), ears up"]},
    {"part": servo(colour=SERVO, fade=True, x="-y", y="x"), "tag": "stays", "title": "The head-pan servo (build 1)",
         "notes": ["Unchanged"]},
], aside=("stays", ["The stock head and its LED eye come off and are kept."]))

draw("waist-pitch-exploded.svg", "6. Waist pitch", [
    {"part": block(), "tag": "stays", "title": "Everything above the waist",
         "notes": ["Chest, shoulders, head: move onto the new chest halves unchanged"]},
    {"part": frame_pair(cut="bottom", drill=2), "tag": "alter", "title": "Chest: upper halves of the spare HR1B-0005 and 0006",
         "notes": ["!Cut each frame across at the waist (red line)", "!Drill 4 holes in each for the mount's flanges"]},
    {"part": mount_pair_x(), "tag": "reuse", "title": "Spare HR1B-0010 and 0009",
         "notes": ["The mount, on the waist servo's two faces"], "gap": 14},
    {"part": servo(x="y", y="z", z="x"), "tag": "new", "title": "HSR-8498HB, HB2 case, 300 mm (ch 11)",
         "notes": ["Sticker 11 or 12's version; shaft left to right", "Check that an HB2 takes the mount"]},
    {"part": ubracket(span=60), "tag": "reuse", "title": "Spare HR1B-0002",
         "notes": ["Ears on the waist servo's horn and idler, base down"]},
    {"part": frame_pair(cut="top", drill=2), "tag": "alter", "title": "Pelvis: lower halves of the spare HR1B-0005 and 0006",
         "notes": ["!The other halves of the same cut", "!Drill 2 holes across the top for the U's base"]},
    {"part": block(), "tag": "stays", "title": "Everything below the waist", "notes": ["Hip-roll servos, legs, battery: unchanged"]},
], aside=[("alter", ["The spare front cover (HR1C-0001): cut across at the waist."]),
          ("stays", ["The robot's own front and back frames come out and are kept whole."])])

draw("arm-twist-exploded.svg", "7. Upper-arm twist (right arm)", [
    {"part": servo(colour=SERVO, fade=True, x="-z", y="x", z="-y"), "tag": "stays", "title": "The robot's shoulder-roll servo (ch 13)",
         "notes": ["Unchanged"], "gap": 10},
    {"part": iplates(colour=ROBOT_GOLD, fade=True), "tag": "stays", "title": "Its own 2 I-plates",
         "notes": ["Unchanged; their lower ends now hold the U"]},
    {"part": ubracket(x="y", y="-x", span=28, width=16, ear=20), "tag": "reuse", "title": "A spare U (0001 or 0002)",
         "notes": ["Ears on the plates' horn ends, base down", "8 M2 × 6 screws and nuts (NEW)"]},
    {"part": servo(), "tag": "new", "title": "HSR-8498HB, HB1 case, 300 mm (ch 17)",
         "notes": ["Sticker 4's version (the right arm)", "Its horn screws to the U's base"]},
    {"part": iplates(), "tag": "reuse", "title": "2 spare I-plates HR1B-0003",
         "notes": ["On the twist servo's pentagon screws, down to the elbow"]},
    {"part": servo(colour=SERVO, fade=True, x="-z", y="x", z="-y"), "tag": "stays", "title": "The robot's elbow servo (ch 14)",
         "notes": ["Unchanged"]},
], aside=("stays", ["The left arm is the mirror image: channel 11, sticker 2's version, another spare U and two more I-plates."]))
