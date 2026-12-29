"""Kenworth T680 "Next Gen", 124.6 in standard hood, the body style introduced in February 2021. Sources: research/trucks/kenworth-t680.md.

Printed sizes come from Kenworth's January 2022 body builder manual, heights measured from the bottom of the
frame rail. The curves of the hood, fenders, bumper, lamps and roofs were scaled from the same manual's
line drawings. Shares the 359's coordinate system, painted-skin helper, chassis and interior.
"""
import math
from .geo import Mesh, smooth
from . import parts as P
from . import truck359 as C
from .truck579 import lerp, paint_box

IN = 0.0254
FRAME = 0.754                          # underside of the frame rail above the ground
BBC = 124.6 * IN                       # bumper to back of cab
AXLE = 50.5 * IN                       # bumper face to steer axle
HALF = 1.200                           # over the fenders
SLEEPER = (190.1 - 124.6) * IN         # what the "76 in" sleeper adds behind the back of the cab
SLEEPER_HW, MIRROR = 94.7 / 2 * IN, 119.7 / 2 * IN
EXT_HW, EXTENDER = 99.0 / 2 * IN, (208.5 - 190.1) * IN
SKIRT = 159.0 * IN                     # steer axle to the end of the side fairings
SKIRT_DAY = 90.6 * IN
ROOF = FRAME + 83.8 * IN
BASE = 2.69                            # joint between the cab and the raised roof
_SLEEPER = dict(bbc=BBC, axle=AXLE, tail=0.77, sleeper=SLEEPER, wb=248 * IN, tank=1.40, tank_gap=0.36, step=None, stacks=(), tank_steps=False)
STYLES = {
    "standard": dict(lift=1.6 * IN, roof=FRAME + 125.9 * IN, line=[(1.915, 2.70), (1.980, 2.765), (2.050, 2.845), (2.263, 3.067), (2.600, 3.355), (3.168, 3.630), (3.687, 3.770), (4.270, 3.888), (4.730, 3.950), (4.90, 3.953)], **_SLEEPER),
    "mid": dict(lift=0.0, roof=FRAME + 104.0 * IN, line=[(1.915, 2.70), (1.990, 2.810), (2.094, 2.945), (2.375, 3.175), (2.696, 3.290), (3.160, 3.356), (3.980, 3.392), (4.730, 3.396), (4.90, 3.390)], **_SLEEPER),
    "daycab": dict(bbc=BBC, axle=AXLE, tail=0.77, sleeper=0.0, roof=ROOF, wb=200 * IN, tank=1.15, tank_gap=0.48,
                   step=None, stacks=(-1,), stack=3.70, stack_c=-0.17),
}
# paint layout, read by tex.py
C_MIN, C_MAX, V_LO, V_HI = -2.16, 3.20, C.V_LO, 4.05
DOOR, DOOR_Z = (0.197, 1.270), (1.16, 2.64)
COWL = 1.425
WHEEL_C = BBC - AXLE
WEDGE_TOP = 3.10
PAINT_DZ = 0.08
NAME = (-0.60, 2.44, 0.95, 0.15)
DOOR_TEXT_C = 0.49
RIVETS, RIVET_COLS = (), ()


# ---------------- curves scaled from the manual ----------------
PLAN = [(0.0, 0.0), (0.13, -0.001), (0.25, -0.006), (0.45, -0.030), (0.64, -0.080), (0.82, -0.130), (0.97, -0.195), (1.05, -0.260), (1.12, -0.365), (1.17, -0.500), (HALF, -0.65)]
NOSE = [(0.67, -0.030), (1.00, -0.036), (1.30, -0.050), (1.50, -0.068), (1.62, -0.090)]
TOP = [(0.06, 1.627), (0.126, 1.687), (0.305, 1.758), (0.604, 1.860), (0.903, 1.944), (1.200, 2.020), (1.489, 2.082), (1.62, 2.095)]
CREASE = [(0.0, 1.470), (0.155, 1.505), (0.710, 1.657), (1.710, 1.850)]                       # hood side crease under the vents
CROWN = [(1.120, 0.755), (1.085, 0.860), (0.980, 0.990), (0.800, 1.150), (0.560, 1.310), (0.320, 1.400), (0.080, 1.440), (-0.220, 1.425),
         (-0.440, 1.365), (-0.560, 1.240), (-0.700, 1.010), (-0.876, 0.720), (-1.040, 0.510), (-1.190, 0.325)]


def plan(y):
    return lerp(PLAN, abs(y))


def hood_w(x):
    """Half width at the crease."""
    return 0.522 + 0.392 * min(1.0, max(0.0, (-x - 0.05) / 1.65)) ** 0.90


def hood_half(x, zt, lod=0):
    """Half section of the hood from the bottom to the centre line."""
    k = [6, 4, 2, 1][lod]
    w, zc, ze = hood_w(x), lerp(CREASE, -x), zt - 0.045
    low = w + lerp([(0.05, 0.004), (0.20, 0.045), (0.50, 0.085), (1.60, 0.038)], -x)
    out = [(low, 0.74), (low, 1.10), (low, 1.36), (w + 0.012, zc)] if lod < 2 else [(low, 0.74), (low, 1.36), (w + 0.012, zc)]
    out += [(w - 0.10 + 0.10 * math.cos(a), zc + (ze - zc) * math.sin(a)) for a in [j / k * math.pi / 2 for j in range(1, k + 1)]]
    return out + [(w * 0.50, zt - 0.012), (w * 0.24, zt - 0.002), (0.0, zt)] if lod < 2 else out + [(0.0, zt)]


def side_w(c, z):
    """Half width of the cab and sleeper wall, c metres ahead of the back of the cab."""
    w = 1.050 - 0.080 * c if c > 0.15 else lerp([(-0.50, SLEEPER_HW), (-0.21, 1.165), (0.0, 1.078), (0.15, 1.038)], c)
    return w * (1 - lerp([(-0.25, 0.0), (0.10, 0.05)], c) * max(0.0, z - 1.95) / 0.7)


# ---------------- cab ----------------
def outline(lod):
    n = [4, 3, 2, 1][lod]
    pts = [(0.0, 0.0), (0.0, 0.50)]
    pts += [(0.10 - 0.10 * math.cos(a), 0.942 + 0.10 * math.sin(a)) for a in [i / n * math.pi / 2 for i in range(n + 1)]]
    pts += [(c, 1.050 - 0.080 * c) for c in ([0.264, 0.42, 0.58, 0.715, 0.865, 1.106] if lod < 2 else [0.264, 1.106])]
    front = [(1.220, 0.948), (1.290, 0.922), (1.340, 0.882), (1.430, 0.745), (1.515, 0.53), (1.577, 0.28), (1.600, 0.0)]
    return pts + (front if lod < 2 else [front[0], front[2], front[4], front[6]])


def cab_pt(xb, c, y, z, inset=0.0):
    y *= 1 - 0.05 * max(0.0, z - 1.95) / 0.7
    w = min(max((c - 0.90) / 0.40, 0), 1)
    c -= max(0.0, z - 2.0) * 0.50 * w
    k = max(0.0, 1 - inset / 0.85)
    return (xb + 0.60 + (c - 0.60) * k, y * k, z)


WIN, WS, STEP = (1.90, 2.60), (2.04, 2.66), (0.715, 0.865)


def cab(m, xb, st, lod):
    half = outline(lod)
    ring = half + [(c, -y) for c, y in reversed(half[1:-1])]
    zs = [1.10, 1.25, 1.45, 1.70, 1.90, 2.04, 2.17, 2.31, 2.46, 2.60, 2.66, BASE] if lod < 2 else [1.10, 1.90, 2.04, 2.60, 2.66, BASE]
    k = [5, 4, 2, 1][lod]
    levels = [(z, 0.0) for z in zs]
    if not st["sleeper"]:
        levels += [(BASE + 0.13 * math.sin(a), 0.15 * (1 - math.cos(a))) for a in [i / k * math.pi / 2 for i in range(1, k + 1)]] + [(2.858, 0.32), (ROOF - 0.004, 0.52), (ROOF, 0.66)]
    paint, glass, n = [], [], len(ring)
    for (z0, i0), (z1, i1) in zip(levels, levels[1:]):
        for i in range(n):
            a, b = ring[i], ring[(i + 1) % n]
            q = [cab_pt(xb, *a, z0, i0), cab_pt(xb, *b, z0, i0), cab_pt(xb, *b, z1, i1), cab_pt(xb, *a, z1, i1)]
            cm, ym, zm = (a[0] + b[0]) / 2, abs(a[1] + b[1]) / 2, (z0 + z1) / 2
            front = cm > 1.31 and ym < 0.885 and WS[0] < zm < WS[1]
            side = 0.264 < cm < 1.106 and ym > 0.8 and WIN[0] < zm < WIN[1]
            s = 1 if a[1] + b[1] > 0 else -1
            back = lambda ps: [(p[0], p[1] - s * 0.014, p[2]) for p in ps]
            if front:
                glass.append([(p[0] - 0.012, p[1], p[2]) for p in q])
            elif side and zm < WS[0] and lod < 2 and cm < STEP[1]:                             # the sill steps up behind the mirror
                if cm < STEP[0]:
                    paint.append(q)
                else:
                    lo_f, lo_r, hi_f, hi_r = (q[1], q[0], q[2], q[3]) if b[0] > a[0] else (q[0], q[1], q[3], q[2])
                    paint.append([lo_f, lo_r, hi_r])
                    glass.append(back([lo_f, hi_f, hi_r]))
            elif side:
                glass.append(back(q))
            else:
                paint.append(q)
    inside = lambda c: (xb + 0.60, 0, min(max(c[2], 1.2), 2.5))
    m.skin(paint, inside)
    if st["sleeper"]:
        m.add([cab_pt(xb, *p, BASE - 0.004) for p in ring], [list(range(n)), list(range(n))[::-1]], "black", closed=False)
    else:
        m.skin([[cab_pt(xb, *p, ROOF, 0.66) for p in ring]], inside)
    m.skin(glass, inside, "glass" if lod < 2 else "atlas")
    m.add([cab_pt(xb, *p, 1.12) for p in ring], [list(range(n))[::-1], list(range(n))], "black", closed=False)
    if lod > 1:
        return
    r = 0.015 if lod == 0 else 0.017
    front = [p for p in half if p[0] > 1.31]
    arc = front + [(c, -y) for c, y in reversed(front[:-1])]
    k = 6 if lod == 0 else 4
    m.tube([cab_pt(xb, *p, WS[0]) for p in arc] + [cab_pt(xb, *p, WS[1]) for p in reversed(arc)] + [cab_pt(xb, *arc[0], WS[0])], r, k, "black")
    hw = lambda c: 1.050 - 0.080 * c
    for s in (-1, 1):
        loop = [(0.264, WS[0]), (STEP[0], WS[0]), (STEP[1], WIN[0]), (1.106, WIN[0]), (1.106, WIN[1]), (0.264, WIN[1]), (0.264, WS[0])]
        m.tube([cab_pt(xb, c, s * hw(c), z) for c, z in loop], r, k, "black")
        if lod == 0:
            for y0, y1 in ((0.10, 0.52),) if s > 0 else ((-0.66, -0.20),):                 # wipers parked low, both to one side
                f = lambda y: lerp([(q[1], q[0]) for q in reversed(front)], abs(y)) + 0.022
                m.tube([cab_pt(xb, f(y1 if s > 0 else y0), y1 if s > 0 else y0, 2.05), cab_pt(xb, f((y0 + y1) / 2), (y0 + y1) / 2, 2.105)], 0.008, 5, "black")
                m.tube([cab_pt(xb, f(y0 + (y1 - y0) * i / 4), y0 + (y1 - y0) * i / 4, 2.105) for i in range(5)], 0.009, 5, "black")


# ---------------- hood, grille, fenders, bumper ----------------
def hood(m, lod):
    ss = [[0, .02, .05, .10, .18, .28, .40, .52, .64, .76, .88, 1], [0, .02, .06, .15, .30, .50, .75, 1], [0, .06, .30, 1], [0, .10, 1]][lod]
    rings = []
    for s in ss:
        x0 = -0.05 - 1.57 * s
        f, zt = (1 - s) ** 8, lerp(TOP, -x0)
        for _ in range(6):                                                                  # height where the centre line really ends up
            zt = lerp(TOP, -(x0 + f * (0.05 + lerp(NOSE, zt))))
        ring = []
        for y, z in hood_half(x0, zt, lod):
            y *= 1 - 0.20 * f * max(0.0, 1.45 - z) / 0.70                                   # narrower towards the bumper
            x = x0 + f * (0.05 + lerp(NOSE, z) + plan(y) * 0.8) - 0.29 * s ** 3 * (y / 0.924) ** 4
            ring.append((x, y, z))
        rings.append(ring + [(x, -y, z) for x, y, z in reversed(ring[:-1])])
    m.skin(C.grid(rings), lambda c: (c[0] - 0.2, 0, 1.25))
    m.box((-1.00, 0, 1.12), (1.20, 0.84, 0.84), "black")                                     # engine mass
    if lod < 2:                                                                              # cowl panel under the wipers
        top = [p for p in rings[-1] if p[2] > 1.90]
        q = [[(a[0] + 0.02, a[1], a[2] - 0.012), (b[0] + 0.02, b[1], b[2] - 0.012), (b[0] - 0.16, b[1] * 0.99, 2.05), (a[0] - 0.16, a[1] * 0.99, 2.05)] for a, b in zip(top, top[1:])]
        m.skin(q, lambda c: (c[0], c[1] * 0.8, 1.5), "atlas")
        for s in (-1, 1):                                                                    # hood shut line ahead of the door
            m.tube([(-1.74, s * (lerp([(z, y) for y, z in hood_half(-1.62, 2.095)[:7]], z) + 0.001), z) for z in (1.40, 1.55, 1.70, 1.85, 1.95, 2.02)], 0.005, 4, "black")


def hood_y(x, z):
    half = hood_half(x, lerp(TOP, -x))
    return lerp([(b, a) for a, b in half[2:-3]], z)


def side_vents(m, lod):
    """Mesh vent under a bright blade that runs back to the cowl, with a blank badge."""
    if lod == 3:
        return
    low = [(-0.72, 1.662), (-0.95, 1.715), (-1.20, 1.770), (-1.58, 1.856)]
    top = [(-0.74, 1.690), (-0.95, 1.795), (-1.20, 1.888), (-1.58, 1.990)]
    lip = [(-0.76, 1.712), (-0.95, 1.818), (-1.20, 1.914), (-1.58, 2.016)]

    def strip(a, b, out, sw, s):
        v = [(x, s * (hood_y(x, z) + out), z + out * 0.4) for p in zip(a, b) for x, z in p]
        m.add(v, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1][::-s] for i in range(len(a) - 1)], sw, closed=False)
    mix = lambda t: [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(low, top)]
    for s in (-1, 1):
        strip(low, top, 0.007, "black", s)
        strip(top, lip, 0.012, "chrome", s)
        if lod == 0:
            for i in range(4):
                strip(mix(0.16 + i * 0.2), mix(0.23 + i * 0.2), 0.010, "steel", s)
            for x in [-0.86 - i * 0.06 for i in range(12)]:
                a, b = lerp([(-p, z) for p, z in low], -x), lerp([(-p, z) for p, z in top], -x)
                v = [(x + d, s * (hood_y(x, z) + 0.0095), z) for d in (-0.003, 0.003) for z in (a, b)]
                m.add(v, [[0, 1, 3, 2][::-s]], "steel", closed=False)
        if lod < 2:
            x, n = -1.655, 12 if lod == 0 else 7
            for rr, out, sw in ((1.0, 0.012, "chrome"), (0.80, 0.017, "redpaint")):
                pts = [(x + 0.040 * rr * math.cos(i * math.tau / n), s * (hood_y(x, 1.93) + out), 1.93 + 0.055 * rr * math.sin(i * math.tau / n)) for i in range(n)]
                m.add(pts, [list(range(n)) if s < 0 else list(range(n))[::-1]], sw, closed=False)


def grille(m, lod):
    """Bright frame with a centre bar, two mesh panels and a blank badge."""
    hi, n = lod == 0, [6, 4, 2, 1][lod]
    face = lambda y, z, dx: (lerp(NOSE, z) + plan(y) * 0.8 + dx, y, z)

    def ring(k_top, k_bot, z0, z1, r, dx):
        half = [(0.0, z0), (k_bot - 0.03, z0), (k_bot, z0 + 0.03)]
        half += [(k_top - r + r * math.cos(a), z1 - r + r * math.sin(a)) for a in [i / n * math.pi / 2 for i in range(n + 1)]]
        half += [(k_top * 0.45, z1 + 0.012), (0.0, z1 + 0.016)]
        pts = [face(y, z, dx) for y, z in half]
        return pts + [(x, -y, z) for x, y, z in reversed(pts[1:-1])]
    a = ring(0.524, 0.398, 0.668, 1.592, 0.085, -0.006)
    b = ring(0.508, 0.388, 0.676, 1.576, 0.078, 0.020)
    c = ring(0.446, 0.362, 0.712, 1.512, 0.045, 0.016)
    d = ring(0.436, 0.354, 0.722, 1.500, 0.040, -0.040)
    k = len(a)
    m.add([p for r in (a, b, c, d) for p in r], [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(3) for j in range(k)], "chrome", closed=False)
    m.add(d, [list(range(k))], "black", closed=False)
    edge = lambda z: lerp([(0.72, 0.352), (1.50, 0.436)], z)
    bar = lambda z: lerp([(0.72, 0.030), (1.30, 0.036), (1.52, 0.056)], z)
    zs = [0.700 + (1.525 - 0.700) * i / 4 for i in range(5)] if lod < 2 else [0.70, 1.525]
    v = []
    for z in zs:                                                                               # centre bar, a shallow vee
        w = bar(z)
        v += [face(-w, z, -0.040), face(-w, z, 0.010), face(0.0, z, 0.024), face(w, z, 0.010), face(w, z, -0.040)]
    m.add(v, [[5 * i + j, 5 * i + j + 1, 5 * i + j + 6, 5 * i + j + 5] for i in range(len(zs) - 1) for j in range(4)], "chrome", closed=False)
    if lod > 1:
        return
    rows = 30 if hi else 14
    for i in range(rows):
        z = 0.738 + i * 0.755 / (rows - 1)
        h = 0.004 if hi else 0.007
        for s in (-1, 1):
            ys = [s * (bar(z) + (edge(z) - bar(z)) * j / 2) for j in range(3)][::s]
            v = [face(y, z - h, -0.024) for y in ys] + [face(y, z + h, -0.024) for y in ys]
            m.add(v, [[j, j + 1, j + 4, j + 3] for j in range(2)], "steel", closed=False)
    cols = 13 if hi else 4
    for s in (-1, 1):
        for j in range(cols):
            f = (j + 1) / (cols + 1)
            p, q = [face(s * (bar(z) + (edge(z) - bar(z)) * f), z, -0.022) for z in (0.73, 1.49)]
            h = 0.0035
            m.add([(p[0], p[1] - h, p[2]), (p[0], p[1] + h, p[2]), (q[0], q[1] + h, q[2]), (q[0], q[1] - h, q[2])], [[0, 1, 2, 3]], "steel", closed=False)
    nn = 20 if hi else 10
    for rr, dx, sw in ((1.0, 0.028, "chrome"), (0.84, 0.032, "redpaint")):                    # round head over a tapering tail, left blank
        t = [(0.027 * rr, 1.515), (0.027 * rr, 1.395 + (1 - rr) * 0.03), (0.0, 1.385 + (1 - rr) * 0.03), (-0.027 * rr, 1.395 + (1 - rr) * 0.03), (-0.027 * rr, 1.515)]
        m.add([face(y, z, dx) for y, z in t], [list(range(5))[::-1]], sw, closed=False)
        m.add([face(0.052 * rr * math.cos(i * math.tau / nn), 1.535 + 0.052 * rr * math.sin(i * math.tau / nn), dx + 0.001) for i in range(nn)], [list(range(nn))], sw, closed=False)


def crown(lod):
    if lod < 2:
        return [(p.x, p.z) for p in smooth([(x, 0, z) for x, z in CROWN], 2)] if lod == 0 else CROWN
    keep = (0, 2, 4, 6, 8, 10, 13) if lod == 2 else (0, 3, 6, 9, 13)
    return [CROWN[i] for i in keep]


def fender_x(dx, y):
    """Bring the front of the fender back to follow the bumper's plan curve."""
    return -AXLE + (dx * (AXLE + plan(y)) / AXLE if dx > 0 else dx)


def fenders(m, lod):
    lip, zc = 0.655, 0.54
    hw = HALF
    sec = [(0.42, 0, 0), (0.70, 0, 0), (0.80, 0, 0), (0.86, 0, 0), (0.92, 0, 0), (1.02, 0.006, 0), (1.10, 0.030, 0), (1.16, 0.072, 0), (hw - 0.004, 0.125, 0), (hw, 0.17, 0), (hw, 0.17, 1)]
    if lod > 1:
        sec = [(0.42, 0, 0), (1.04, 0.0, 0), (hw, 0.12, 0), (hw, 0.17, 1)]
    line = crown(lod)
    for s in (-1, 1):
        rings = []
        for y, d, b in sec:
            row = []
            for dx, z in line:
                a = math.atan2(z - zc, dx)
                ox, oz = dx - d * math.cos(a) * (1 if dx < 0 else 0.4), z - d * max(0.0, math.sin(a)) * (1 if z > 0.95 else 0.4)
                if b:
                    ox, oz = (lip * math.cos(a), zc + lip * math.sin(a)) if z > zc else (-lip, z)
                    row.append((-AXLE + ox, s * y, max(oz, 0.72) if dx > 0 else oz))
                else:
                    row.append((fender_x(ox, y), s * y, oz))
            rings.append(row)
        quads = C.grid(rings)
        ref = lambda c: (-AXLE, c[1] * 0.72, 0.55)
        m.skin(quads, ref)
        if lod < 3:                                                                          # dark underside
            inner = [[(-AXLE + (p[0] + AXLE) * 0.975, p[1] - s * 0.006, 0.5 + (p[2] - 0.5) * 0.98) for p in q] for q in quads]
            o = len(m.f)
            m.skin(inner, ref, "atlas")
            for j in range(o, len(m.f)):
                m.f[j] = m.f[j][::-1]
        if lod < 2:
            m.box((-AXLE - 0.765, s * 0.98, 0.36), (0.014, 0.42, 0.26), "rubber")
            m.tube([(x, y + s * 0.001, z) for x, y, z in rings[-1]], 0.007, 5 if lod == 0 else 3, "black")
            blade = [(-0.545, 1.225), (-0.700, 0.965), (-0.800, 0.800)]                           # turn signal along the trailing edge
            for w, out, sw in ((0.052, 0.006, "black"), (0.030, 0.011, "amber")):
                v = [(-AXLE + x + k * w, s * (hw + out - (0.055 if z > 1.1 else 0.0)), z + k * w * 0.35) for x, z in blade for k in (0.15, 1.0)]
                m.add(v, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2][::s] for i in range(2)], sw, closed=False)


def lamps(m, lod):
    """Lamps follow the fender skin: dark housing, light blade along the top, two projectors, amber outer end."""
    front = [(z, dx) for dx, z in crown(min(lod, 1)) if dx > 0.4]
    drop = [(0.90, 0.0), (1.02, 0.004), (1.10, 0.020), (1.16, 0.050)]
    low = [(0.0, 0.826), (0.5, 0.846), (1.0, 0.885)]
    top = [(0.0, 0.856), (0.18, 0.925), (0.38, 1.030), (0.66, 1.108), (1.0, 1.158)]

    def at(p, q, out):
        y = 0.605 + (0.490 + 0.050 * q) * p
        z = lerp(low, p) + (lerp(top, p) - lerp(low, p)) * q
        return (fender_x(lerp(front, z) - lerp(drop, y), y) + out * (1 - 0.35 * p), y + out * (0.15 + 0.85 * p), z + out * 0.45)

    nx, ny = [(14, 4), (7, 3), (3, 1), (1, 1)][lod]

    def patch(p0, p1, q0, q1, out, sw, s):
        v = []
        for i in range(nx + 1):
            for j in range(ny + 1):
                x, y, z = at(p0 + (p1 - p0) * i / nx, q0 + (q1 - q0) * j / ny, out)
                v.append((x, s * y, z))
        f = [[i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1] for i in range(nx) for j in range(ny)]
        m.add(v, f if s > 0 else [g[::-1] for g in f], sw, closed=False)
    for s in (-1, 1):
        patch(0.0, 1.0, 0.0, 1.0, 0.012 if lod < 2 else 0.028, "black" if lod < 2 else "lens", s)
        if lod > 1:
            continue
        patch(0.06, 0.97, 0.06, 0.94, 0.016, "alu", s)
        patch(0.10, 0.95, 0.12, 0.70, 0.019, "black", s)
        patch(0.06, 0.80, 0.80, 0.94, 0.021, "lens", s)                                       # light blade
        patch(0.84, 0.965, 0.42, 0.92, 0.021, "amber", s)
        n = 18 if lod == 0 else 9
        for p, r in ((0.36, 0.034), (0.62, 0.042)):
            x, y, z = at(p, 0.40, 0.012)
            ax = (0.92, s * 0.36, 0.12)
            e = lambda t: (x + ax[0] * t, s * y + ax[1] * t, z + ax[2] * t)
            m.cyl(e(-0.01), e(0.014), r, n, "chrome", r1=r * 0.94)
            m.cyl(e(0.012), e(0.024), r * 0.80, n, "lens", r1=r * 0.5)


def bumper(m, lod):
    ys = [0.0, 0.13, 0.25, 0.35, 0.45, 0.64, 0.82, 0.97, 1.05, 1.12, 1.17, HALF] if lod < 2 else [0.0, 0.45, 0.82, 1.05, HALF]
    if lod == 3:
        ys = [0.0, 0.64, 1.05, HALF]
    row = [(plan(y), y) for y in ys] + [(-0.70, HALF)]
    row = [(x, -y) for x, y in reversed(row[1:])] + row
    lo = lambda y: 0.295 - 0.100 * min(1.0, max(0.0, abs(y) - 0.62) / 0.50)
    zt = lambda y: 0.652 + 0.098 * min(1.0, max(0.0, (abs(y) - 0.42) / 0.50))
    prof = [(-0.070, lo), (-0.020, lambda y: lo(y) + 0.02), (0.0, lambda y: 0.385), (0.004, lambda y: 0.520), (0.0, lambda y: zt(y) - 0.05), (-0.006, lambda y: zt(y) - 0.012), (-0.045, zt)]
    use = range(7) if lod < 2 else (0, 2, 6)
    rings = []
    for j in use:
        d, z = prof[j]
        ring = []
        for x, y in row:
            side = min(1.0, max(0.0, (abs(y) - 0.95) / 0.24))
            ring.append((x + d * (1 - side), y * (1 + d * side * 0.8), z(y)))
        rings.append(ring)
    dam = 3 if lod < 2 else 2
    m.skin(C.grid(rings[:dam]), lambda c: (-0.75, c[1] * 0.55, 0.55), "atlas")                 # black chin
    m.skin(C.grid(rings[dam - 1:]), lambda c: (-0.75, c[1] * 0.55, 0.55))
    m.skin([[(x - 0.012, y * 0.988, z) for x, y, z in q] for q in C.grid([rings[0], rings[-1]])], lambda c: (c[0] * 2 + 2, c[1] * 3, 0.55), "atlas")
    hi = lod == 0
    m.add([(x - 0.030, y * 0.985, zt(y) + dz) for dz in (-0.02, 0.055) for x, y in row], [[i, i + 1, i + 1 + len(row), i + len(row)] for i in range(len(row) - 1)], "black", closed=False)
    if lod > 1:
        return
    for s in (-1, 1):
        f = lambda y, z, out=0.012: (plan(y) + out, s * y, z)

        def strip(ys, low, high, out, sw):                                                     # follows the bumper's curve
            v = [f(y, z, out) for y in ys for z in (lerp(low, y), lerp(high, y))]
            m.add(v, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1][::s] for i in range(len(ys) - 1)], sw, closed=False)
        ys = [0.0, 0.13, 0.25, 0.35, 0.36, 0.45, 0.49]                                        # dark centre intake
        low = [(0.0, 0.386), (0.36, 0.386), (0.49, 0.588)]
        strip(ys, low, [(0.0, 0.600)], 0.008, "black")
        for i in range(9 if hi else 0):
            z = 0.405 + i * 0.021
            e = 0.35 + 0.13 * (z - 0.386) / 0.202
            strip([0.17, 0.25, 0.35, e] if e > 0.352 else [0.17, 0.25, e], [(0, z)], [(0, z + 0.006)], 0.011, "steel")
        strip([0.36, 0.45, 0.49], [(0.36, 0.380), (0.49, 0.582)], [(0.36, 0.396), (0.49, 0.600)], 0.012, "alu")
        y, z, n = 0.897, 0.500, 18 if hi else 9                                                # round fog lamp in a dark bezel
        t = math.atan2(plan(0.82) - plan(0.97), 0.15)
        ax = (math.cos(t), s * math.sin(t), 0.0)
        e = lambda q: (plan(y) + ax[0] * q, s * y + ax[1] * q, z)
        strip([0.810, 0.835, 0.935, 0.985], [(0.810, 0.495), (0.835, 0.435), (0.935, 0.435), (0.985, 0.480)], [(0.810, 0.510), (0.835, 0.565), (0.935, 0.565), (0.985, 0.530)], 0.010, "black")
        m.cyl(e(0.0), e(0.022), 0.050, n, "chrome", r1=0.047)
        m.cyl(e(0.020), e(0.030), 0.040, n, "lens", r1=0.026)
        for y0 in (0.545,):                                                                    # tow hook covers
            strip([y0, y0 + 0.07], [(0, 0.530)], [(0, 0.590)], 0.010, "black")
    m.box((0.000, 0, 0.485), (0.016, 0.305, 0.152), "white")


# ---------------- raised roof, sleeper, extenders, skirts ----------------
def roof_rings(xb, st, lod):
    """One moulding from the windshield header to the back of the sleeper."""
    tab = [(p.x, p.z) for p in smooth([(x, 0, z) for x, z in st["line"]], 4)]
    n, k = [16, 10, 5, 3][lod], [9, 6, 3, 2][lod]
    front = [(y, c) for c, y in reversed(outline(1)) if c > 1.2]
    c0 = cab_pt(xb, 1.6, 0, BASE)[0]
    hdr = lambda f: cab_pt(xb, lerp(front, f * 0.948), 0, BASE)[0] - c0                       # sweep of the header
    x1, rr = xb - st["sleeper"], 0.06
    ts = [((i / n) ** 1.5, 0.0) for i in range(n)]
    xs = [(-1.915 + (x1 + rr + 1.915) * t, (1 - t) ** 3, 0.0) for t, _ in ts]
    xs += [(x1 + rr * (1 - math.sin(a)), 0.0, rr * (1 - math.cos(a))) for a in ([0, math.pi / 4, math.pi / 2] if lod < 2 else [0, math.pi / 2])]
    rings = []
    for x, f, d in xs:
        h = lerp(tab, -x) - BASE - d
        w = side_w(x + hdr(1.0) * f - xb, BASE) + 0.004 - d
        ring = []
        for j in range(k + 1):
            e, g = 5.2, 2 * j / k - 1                                                         # points crowd into the corner
            a = math.pi / 4 * (1 + math.copysign(abs(g) ** 1.6, g))
            r = (abs(math.cos(a)) ** e + abs(math.sin(a)) ** e) ** (-1 / e)
            u, v = r * math.cos(a), r * math.sin(a)
            u = 0.0 if j == k else u
            ring.append((x + hdr(u) * f, w * u, BASE + h * v))
        rings.append(ring + [(a, -b, c) for a, b, c in reversed(ring[:-1])])
    return rings


def sleeper(m, xb, st, lod):
    x0, x1, rr = xb + 0.19, xb - st["sleeper"], 0.06
    zs = [1.05, 1.14, 1.45, 1.75, 2.05, 2.35, BASE] if lod < 2 else [1.05, BASE]
    cs = [(c, 0.0) for c in ([0.19, 0.10, 0.0, -0.10, -0.21, -0.35, -0.50, -0.80, -1.10, -1.40] if lod < 2 else [0.19, 0.0, -0.21, -0.50])]
    cs += [(-st["sleeper"] + rr * (1 - math.sin(a)), rr * (1 - math.cos(a))) for a in ([0, math.pi / 4, math.pi / 2] if lod < 2 else [0, math.pi / 2])]
    rings = roof_rings(xb, st, lod)
    m.skin(C.grid(rings), lambda c: (min(c[0] - 0.4, xb + 0.4) if c[0] > xb + 0.5 else max(c[0], x1 + 0.4), 0, 2.6))
    back = {}
    for s in (-1, 1):
        wall = [[(xb + c, s * (side_w(c, z) + 0.004 - d), z) for z in zs] for c, d in cs]
        m.skin(C.grid(wall), lambda c: (c[0], 0, c[2]) if c[0] > x1 + 0.05 else (c[0] + 1, 0, c[2]))
        back[s] = wall[-1]
    k = len(rings[-1]) // 2
    loop_l = back[1] + rings[-1][1:k + 1]
    loop_r = [(x, -y, z) for x, y, z in loop_l]
    foot = (x1, 0.0, 1.05)
    m.skin([[foot] + loop_l, [foot] + loop_r], lambda c: (x1 + 0.8, c[1], c[2]))
    m.box(((x0 + x1) / 2, 0, 1.06), (x0 - x1 - 0.02, 2.0, 0.03), "black")
    # side extenders and the trailing edge of the roof, one dark moulding
    near, far, zt = [], [], loop_l[-1][2]
    for x, y, z in loop_l[1:] + loop_r[-2:0:-1]:
        t = max(0.0, (z - 0.76 * zt) / (0.24 * zt)) ** 2
        g = 1 / (SLEEPER_HW + 0.004 - rr)                                # the wall ends rounded in by rr
        zz = max(z, 1.148)
        near.append((x + rr + 0.02, y * g * (SLEEPER_HW + 0.012), zz + (rr + 0.006) * t))
        far.append((x - (EXTENDER - 0.014) * (1 - 0.16 * t), y * g * (EXT_HW - 0.012), zz + (rr + st["lift"]) * t))
    ref = lambda c: (c[0], c[1] * 0.5, 2.0)
    m.skin(C.grid([near, far]), ref, "atlas")
    m.skin([[(x, y * 0.982, z - 0.02 if z > 2.7 else z) for x, y, z in q] for q in C.grid([near, far])], lambda c: (c[0], c[1] * 3, c[2] + (3 if c[2] > 3.1 and abs(c[1]) < 1.0 else 0)), "atlas")
    if lod > 1:
        return
    hi = lod == 0
    m.tube([(x + 0.004, y * 0.992, z - 0.008 if z > 2.7 else z) for x, y, z in far], 0.014, 5 if hi else 3, "rubber")
    wy = lambda x, z: side_w(x - xb, z) + 0.005

    def outline_door(a, b, z0, z1, r, s):
        pts = []
        for cx, cz, q in ((b - r, z1 - r, 0), (a + r, z1 - r, 90), (a + r, z0 + r, 180), (b - r, z0 + r, 270)):
            pts += [(cx + r * math.cos(math.radians(q + i * 30)), s * wy(cx, cz), cz + r * math.sin(math.radians(q + i * 30))) for i in range(4)]
        m.tube(pts + pts[:1], 0.007, 5 if hi else 3, "black")
    mid = st["roof"] < 3.7
    for s in (-1, 1):
        outline_door(xb - 1.50, xb - 0.855, 1.273, 1.684, 0.07, s)                              # luggage door
        m.box((xb - 1.37, s * (SLEEPER_HW + 0.006), 1.45), (0.085, 0.022, 0.12), "black", 0.006 if hi else 0)
        if mid:
            outline_door(xb - 1.52, xb - 0.855, 1.76, 2.61, 0.09, s)                            # bunk door
        m.box((xb - 1.19, s * (SLEEPER_HW + 0.007), 2.35), (0.125, 0.020, 0.28), "black", 0.010 if hi else 0)   # vent
        m.box((xb - 1.19, s * (SLEEPER_HW + 0.013), 2.35), (0.095, 0.020, 0.24), "steel", 0.008 if hi else 0)
        for c in (-0.21, -1.545):                                                               # body joints
            m.tube([(xb + c, s * (side_w(c, z) + 0.004), z) for z in zs[1:]], 0.004, 4 if hi else 3, "black")
        m.tube([(xb + 0.17 - (x0 - x1 - 0.03) * i / 14, s * (side_w(0.17 - (x0 - x1 - 0.03) * i / 14, BASE) + 0.004), BASE - 0.004) for i in range(15)], 0.006, 4 if hi else 3, "black")
        P.marker(m, (xb - 0.42, s * (side_w(-0.42, 1.10)), 1.10), lod, "amber", "y" if s > 0 else "-y")
        P.marker(m, (x1 + 0.14, s * SLEEPER_HW, 1.10), lod, "amber", "y" if s > 0 else "-y")
        # upper windows, laid on the moulding
        z0 = 2.985 if not mid else 2.850
        grid, n = [], 6
        for j in range(3 * (n + 1)):                                                        # a small grid that follows the curved wall
            c, v = -1.42 + 0.73 * (j // 3) / n, (j % 3) / 2
            grid.append((c, z0 + (0.285 - 0.165 * min(1.0, (c + 1.42) / 0.72)) * v))
        pts = []
        for c, z in grid:
            near_ = sorted(rings, key=lambda r: abs(r[0][0] - (xb + c)))[:2]
            y0, y1 = (lerp([(p[2], p[1]) for p in r[:k]], z) for r in near_)
            xa, xc = near_[0][0][0], near_[1][0][0]
            y = y0 + (y1 - y0) * (xb + c - xa) / (xc - xa)
            pts.append((xb + c, s * (y + 0.014), z))
        m.add(pts, [[3 * a + b, 3 * a + 3 + b, 3 * a + 4 + b, 3 * a + 1 + b][::-s] for a in range(n) for b in range(2)], "black", closed=False)
        loop = [3 * a for a in range(n + 1)] + [3 * n + 1] + [3 * a + 2 for a in range(n, -1, -1)] + [1, 0]
        m.tube([pts[a] for a in loop], 0.006, 4 if hi else 3, "black")
    m.box((x1 - 0.006, 0, FRAME + 60.05 * IN), (0.022, 35 * IN, 18.1 * IN), "black", 0.010 if hi else 0)      # rear window


def skirts(m, xb, x1, lod):
    """Painted side fairings with a rubber lower edge and two steps under the door."""
    x0 = -AXLE - 0.72
    prof = [(1.170, 0.325), (1.183, 0.42), (1.185, 0.70), (1.175, 0.90), (1.130, 0.980)]
    if lod > 1:
        prof = [(1.183, 0.325), (1.183, 0.80), (1.130, 0.980)]
    nx = [6, 4, 1, 1][lod]
    for s in (-1, 1):
        rings = [[(x0 + (x1 - x0) * i / nx, s * y, z) for i in range(nx + 1)] for y, z in prof]
        m.skin(C.grid(rings), lambda c: (c[0], 0.0, 0.66))
        m.skin([[(x, y - s * 0.012, z) for x, y, z in q] for q in C.grid([rings[0], rings[-1]])], lambda c: (c[0], c[1] * 3, 0.66), "atlas")
        m.box(((x0 + x1) / 2 - 0.03, s * 1.160, 0.240), (x0 - x1 - 0.06, 0.030, 0.190), "rubber", 0.008 if lod == 0 else 0)
        for x in (x0, x1):
            m.box((x + (0.008 if x == x1 else -0.008), s * 1.10, 0.65), (0.016, 0.14, 0.64), "black")
        if lod > 1:
            continue
        hi, c = lod == 0, 0.008 if lod == 0 else 0
        for sx, ln, z in ((xb + 0.42, 0.86, 0.86), (xb + 0.27, 0.86, 0.46)):                    # step openings and treads
            m.box((sx, s * 1.168, z + 0.052), (ln, 0.036, 0.125), "black", c)
            m.box((sx, s * 1.150, z - 0.018), (ln - 0.02, 0.105, 0.028), "alu", c)
            for i in range(12 if hi else 0):
                m.box((sx - ln / 2 + 0.07 + i * (ln - 0.14) / 11, s * 1.165, z - 0.001), (0.018, 0.070, 0.008), "steel")
        joints = [xb - 0.42] + ([xb - 0.90] if x1 < xb - 1.2 else [])
        for x in joints:                                                                        # panel joints
            m.tube([(x, s * (y + 0.002), z) for y, z in prof], 0.005, 4 if hi else 3, "black")
        if x1 < xb - 1.2:                                                                       # dark sweep at the back of the fairing
            v = [(x1 + 0.004, s * 1.1885, 0.89), (x1 + 0.30, s * 1.1885, 0.89), (x1 + 0.95, s * 1.1865, 0.43), (x1 + 0.004, s * 1.1865, 0.43)]
            mid_ = [(x1 + 0.004, s * 1.1895, 0.70), (x1 + 0.57, s * 1.1895, 0.70)]
            m.add([v[0], v[1], mid_[1], mid_[0]], [[0, 1, 2, 3][::-s]], "black", closed=False)
            m.add([mid_[0], mid_[1], v[2], v[3]], [[0, 1, 2, 3][::-s]], "black", closed=False)


def fittings(m, xb, st, lod):
    hi, c = lod == 0, 0.008 if lod == 0 else 0
    x = xb + 1.300
    for s in (-1, 1):                                                                          # mirrors on two arms from the cowl
        yo = s * (MIRROR - 0.100)
        paint_box(m, (x + 0.030, yo, 2.083), (0.15, 0.20, 0.53), 0.055 if hi else (0.045 if lod == 1 else 0))
        m.box((x + 0.030, yo, 1.853), (0.156, 0.206, 0.075), "black", 0.030 if lod < 2 else 0)      # dark foot
        m.box((x - 0.050, yo, 2.083), (0.014, 0.165, 0.46), "black", c)
        if lod < 2:
            m.box((x - 0.059, yo, 2.140), (0.008, 0.148, 0.31), "lens")
            m.box((x - 0.059, yo, 1.915), (0.008, 0.148, 0.10), "lens")
            for z, dz in ((2.020, 0.0), (1.945, -0.02)):
                m.tube([(x + 0.06, s * 0.915, z), (x + 0.05, s * 1.10, z + dz), (x + 0.03, yo, z)], 0.021, 7 if hi else 4, "black")
        elif lod == 2:
            m.box((x + 0.03, s * 1.12, 1.98), (0.04, 0.46, 0.06), "black")
    if lod > 1:
        return
    top = {0.0: (0.0, 2.755), 0.15: (0.008, 2.755), 0.63: (0.092, 2.750)}
    for y in (-0.63, -0.15, 0.0, 0.15, 0.63):                                                    # roof lamps over the windshield
        d, z = top[abs(y)]
        lx = xb + 1.200 - d if st["sleeper"] else xb + 1.180 - d
        m.box((lx, y, z), (0.090, 0.100, 0.034), "chrome", 0.012 if hi else 0)
        m.box((lx + 0.020, y, z + 0.004), (0.065, 0.080, 0.030), "amber", 0.010 if hi else 0)
    hw = lambda c: 1.050 - 0.080 * c
    for s in (-1, 1):
        m.box((xb + 0.40, s * (hw(0.40) + 0.003), 1.40), (0.24, 0.020, 0.080), "black", c)      # door handle
        m.box((xb + 0.39, s * (hw(0.40) + 0.016), 1.408), (0.17, 0.018, 0.028), "chrome", c)
        if not st["sleeper"]:
            m.tube([(xb - 0.04, s * 1.00, 1.30), (xb - 0.04, s * 1.06, 1.35), (xb - 0.04, s * 1.06, 2.20), (xb - 0.04, s * 1.00, 2.25)], 0.014, 7 if hi else 4, "chrome")
        m.tube([(xb + 1.02, s * 0.935, 2.62), (xb + 1.00, s * 0.955, 3.30)], 0.005, 4, "black")   # aerials


def build(lod=0, style="standard"):
    st = STYLES[style]
    xb = -BBC
    body, chas, lines, wheels = C.Body("cab_body", xb, "cabt680", V_HI, (C_MIN, C_MAX)), Mesh("chassis"), Mesh("air_lines"), []
    cab(body, xb, st, lod)
    if st["sleeper"]:
        sleeper(body, xb, st, lod)
    elif lod < 2:                                                                              # rear windows of the day cab, sizes printed in the manual
        z = FRAME + (53.6 + 18.3 / 2) * IN
        for y, w in ((0, 35.1), (0.735, 11.3), (-0.735, 11.3)):
            body.box((xb - 0.004, y, z), (0.02, w * IN, 18.3 * IN), "black", 0.010 if lod == 0 else 0)
    fittings(body, xb, st, lod)
    hood(body, lod)
    side_vents(body, lod)
    grille(body, lod)
    fenders(body, lod)
    lamps(body, lod)
    bumper(body, lod)
    C.interior(body, xb, lod)
    rears, fw_x, end = C.chassis(chas, lines, st, lod)
    skirts(body, xb, -AXLE - (SKIRT if st["sleeper"] else SKIRT_DAY), lod)
    P.axle_set(wheels, "steer", -AXLE, lod, False, 1.045)
    for i, x in enumerate(rears):
        P.axle_set(wheels, f"drive{i + 1}", x, lod, True, 1.08)
    back = xb - st["sleeper"]
    info = {"fifth_wheel_x": fw_x, "coupling_z": C.COUPLING_Z, "wheelbase_m": st["wb"], "cab_back_x": back, "frame_end_x": end,
            "axles_x": [-AXLE] + rears, "tandem": True, "cab": "day" if style == "daycab" else "sleeper",
            "bbc_m": round(BBC, 3), "sleeper_m": round(st["sleeper"], 3), "air_socket": [back - 0.055, 0, 1.62]}
    return [body, chas] + ([lines] if lod == 0 else []) + wheels, info
