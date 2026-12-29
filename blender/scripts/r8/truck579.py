"""Peterbilt 579, 124 in cab, the body style introduced in February 2021. Sources: research/trucks/peterbilt-579.md.

Printed sizes come from Peterbilt's 2021 body builder manual, heights measured from the bottom of the
frame rail. The curves of the hood, fenders, bumper and lamps were scaled from the same manual's three
views. Shares the 359's coordinate system, painted-skin helper, chassis and interior; the body is new.
"""
import math
from .geo import Mesh, smooth
from . import parts as P
from . import truck359 as C

IN = 0.0254
FRAME = 0.754                          # underside of the frame rail above the ground
BBC, GAP = 124.0 * IN, 1.8 * IN        # bumper to back of cab, cab to sleeper
AXLE = BBC - 74.1 * IN                 # bumper face to steer axle, set from the back of the cab
HALF = 94.0 / 2 * IN                   # over the fenders
SLEEPER_HW, MIRROR = 94.5 / 2 * IN, 120.6 / 2 * IN
ROOF = FRAME + 80.8 * IN
_SLEEPER = dict(bbc=BBC, axle=AXLE, tail=0.77, tank=1.40, tank_gap=-0.55, step=None, stacks=())
STYLES = {  # sleeper includes the gap behind the cab; front and roof are the sleeper's roof heights
    "standard": dict(sleeper=GAP + 63 * IN, front=3.08, roof=FRAME + 101.8 * IN, wb=240 * IN, **_SLEEPER),
    "loft": dict(sleeper=GAP + 70 * IN, front=3.33, roof=FRAME + 106.3 * IN, wb=248 * IN, **_SLEEPER),
    "daycab": dict(bbc=BBC, axle=AXLE, tail=0.77, sleeper=0.0, front=0, roof=ROOF, wb=190 * IN, tank=0.94, tank_gap=-0.98,
                   step=None, stacks=(-1,), stack=3.70, stack_c=-0.17),
}
# paint layout, read by tex.py
C_MIN, C_MAX, V_LO, V_HI = -2.12, 3.20, C.V_LO, 3.55
DOOR, DOOR_Z = (0.208, 1.170), (1.16, 2.60)
COWL = 1.432
WHEEL_C = BBC - AXLE
WEDGE_TOP = 3.10
PAINT_DZ = 0.03                        # keeps the lowest pinstripe clear of the fender crown
NAME = (-0.92, 2.62, 0.90, 0.12)
DOOR_TEXT_C = 0.69
RIVETS, RIVET_COLS = (), ()
EXTENDER = 0.25


# ---------------- curves scaled from the manual ----------------
def lerp(table, x):
    if x <= table[0][0]:
        return table[0][1]
    for (a, u), (b, v) in zip(table, table[1:]):
        if x <= b:
            return u + (v - u) * (x - a) / (b - a)
    return table[-1][1]


PLAN = [(0.0, 0.0), (0.13, -0.001), (0.25, -0.006), (0.45, -0.030), (0.64, -0.080), (0.82, -0.125), (0.97, -0.180), (1.05, -0.245), (1.12, -0.350), (1.17, -0.480), (HALF, -0.62)]
NOSE = [(0.75, -0.012), (0.96, -0.016), (1.18, -0.022), (1.39, -0.036), (1.52, -0.050), (1.60, -0.068)]
TOP = [(0.03, 1.530), (0.07, 1.590), (0.14, 1.655), (0.30, 1.728), (0.58, 1.828), (0.865, 1.899), (1.145, 1.958), (1.43, 2.000), (1.62, 2.018)]
CROWN = [(1.250, 0.790), (1.235, 0.880), (1.170, 0.985), (1.010, 1.095), (0.770, 1.200), (0.500, 1.305), (0.250, 1.370), (0.0, 1.394),
         (-0.200, 1.375), (-0.385, 1.300), (-0.550, 1.165), (-0.665, 1.000), (-0.725, 0.800), (-0.752, 0.560), (-0.755, 0.360)]


def plan(y):
    return lerp(PLAN, abs(y))


def hood_w(x):
    return 0.515 + 0.409 * min(1.0, max(0.0, (-x - 0.03) / 1.57)) ** 0.85


def paint_box(m, c, size, ch):
    """Chamfered box in the cab's paint."""
    t = Mesh("t")
    t.box(c, size, "black", ch)
    m.skin([[tuple(t.v[i]) for i in f] for f in t.f], lambda _: c)


# ---------------- cab ----------------
def outline(lod):
    n = [4, 3, 2, 1][lod]
    pts = [(0.0, 0.0), (0.0, 0.50)]
    pts += [(0.10 - 0.10 * math.cos(a), 0.90 + 0.10 * math.sin(a)) for a in [i / n * math.pi / 2 for i in range(n + 1)]]
    pts += [(c, 1.0 - 0.045 * c) for c in ([0.264, 0.42, 0.60, 0.78, 0.94, 1.106] if lod < 2 else [0.264, 1.106])]
    front = [(1.205, 0.932), (1.262, 0.905), (1.300, 0.870), (1.385, 0.74), (1.465, 0.53), (1.525, 0.28), (1.548, 0.0)]
    return pts + (front if lod < 2 else [front[0], front[2], front[4], front[6]])


def cab_pt(xb, c, y, z, inset=0.0):
    y *= 1 - 0.05 * max(0.0, z - 1.95) / 0.7
    w = min(max((c - 0.90) / 0.40, 0), 1)
    c -= max(0.0, z - 2.0) * 0.50 * w
    k = max(0.0, 1 - inset / 0.85)
    return (xb + 0.60 + (c - 0.60) * k, y * k, z)


WIN, WS = (1.94, 2.53), (2.00, 2.62)


def cab(m, xb, lod):
    half = outline(lod)
    ring = half + [(c, -y) for c, y in reversed(half[1:-1])]
    zs = [1.10, 1.25, 1.45, 1.70, 1.94, 2.00, 2.12, 2.26, 2.40, 2.53, 2.62, 2.665] if lod < 2 else [1.10, 1.94, 2.00, 2.53, 2.62, 2.665]
    k = [5, 4, 2, 1][lod]
    top = [(2.665 + 0.10 * math.sin(a), 0.15 * (1 - math.cos(a))) for a in [i / k * math.pi / 2 for i in range(1, k + 1)]]
    levels = [(z, 0.0) for z in zs] + top + [(2.790, 0.32), (ROOF - 0.004, 0.52), (ROOF, 0.66)]
    paint, glass, n = [], [], len(ring)
    for (z0, i0), (z1, i1) in zip(levels, levels[1:]):
        for i in range(n):
            a, b = ring[i], ring[(i + 1) % n]
            q = [cab_pt(xb, *a, z0, i0), cab_pt(xb, *b, z0, i0), cab_pt(xb, *b, z1, i1), cab_pt(xb, *a, z1, i1)]
            cm, ym, zm = (a[0] + b[0]) / 2, abs(a[1] + b[1]) / 2, (z0 + z1) / 2
            front = cm > 1.29 and ym < 0.872 and WS[0] < zm < WS[1]
            side = 0.264 < cm < 1.106 and ym > 0.8 and WIN[0] < zm < WIN[1]
            if front or side:
                s = 1 if a[1] + b[1] > 0 else -1
                glass.append([(p[0] - 0.012, p[1], p[2]) if front else (p[0], p[1] - s * 0.014, p[2]) for p in q])
            else:
                paint.append(q)
    inside = lambda c: (xb + 0.60, 0, min(max(c[2], 1.2), 2.5))
    m.skin(paint, inside)
    m.skin([[cab_pt(xb, *p, ROOF, 0.66) for p in ring]], inside)
    m.skin(glass, inside, "glass" if lod < 2 else "atlas")
    m.add([cab_pt(xb, *p, 1.12) for p in ring], [list(range(n))[::-1], list(range(n))], "black", closed=False)
    if lod > 1:
        return
    r = 0.015 if lod == 0 else 0.017
    front = [p for p in half if p[0] > 1.29]
    arc = front + [(c, -y) for c, y in reversed(front[:-1])]
    k = 6 if lod == 0 else 4
    m.tube([cab_pt(xb, *p, WS[0]) for p in arc] + [cab_pt(xb, *p, WS[1]) for p in reversed(arc)] + [cab_pt(xb, *arc[0], WS[0])], r, k, "black")
    hw = lambda c: 1.0 - 0.045 * c
    for s in (-1, 1):
        loop = [(0.264, WIN[0]), (1.106, WIN[0]), (1.106, WIN[1]), (0.264, WIN[1]), (0.264, WIN[0])]
        m.tube([cab_pt(xb, c, s * hw(c), z) for c, z in loop], r, k, "black")
        if lod == 0:
            for y0, y1 in ((0.10, 0.52),) if s > 0 else ((-0.66, -0.20),):                 # wipers parked low, both to one side
                f = lambda y: lerp([(q[1], q[0]) for q in reversed(front)], abs(y)) + 0.022
                m.tube([cab_pt(xb, f(y1 if s > 0 else y0), y1 if s > 0 else y0, 2.0), cab_pt(xb, f((y0 + y1) / 2), (y0 + y1) / 2, 2.055)], 0.008, 5, "black")
                m.tube([cab_pt(xb, f(y0 + (y1 - y0) * i / 4), y0 + (y1 - y0) * i / 4, 2.055) for i in range(5)], 0.009, 5, "black")


# ---------------- hood, grille, fenders, bumper ----------------
def hood(m, lod):
    k = [6, 4, 2, 1][lod]
    ss = [[0, .02, .05, .10, .18, .28, .40, .52, .64, .76, .88, 1], [0, .02, .06, .15, .30, .50, .75, 1], [0, .06, .30, 1], [0, .10, 1]][lod]
    rings = []
    for s in ss:
        x0 = -0.03 - 1.57 * s
        f, zt = (1 - s) ** 8, lerp(TOP, -x0)
        for _ in range(6):                                                                  # height where the centre line really ends up
            zt = lerp(TOP, -(x0 + f * (0.03 + lerp(NOSE, zt))))
        w, r = hood_w(x0), 0.10 + 0.05 * min(1, s * 4)
        half = [(w, 0.80), (w, 1.10), (w, 1.32), (w, zt - 0.055 - r)] if lod < 2 else [(w, 0.80), (w, zt - 0.055 - r)]
        half += [(w - r + r * math.cos(a), zt - 0.055 - r + r * math.sin(a)) for a in [j / k * math.pi / 2 for j in range(1, k + 1)]]
        half += [(w * 0.52, zt - 0.016), (0.0, zt)]
        ring = []
        for y, z in half:
            y *= 1 - 0.17 * f * max(0.0, 1.45 - z) / 0.65                                   # narrower towards the bumper
            x = x0 + f * (0.03 + lerp(NOSE, z) + plan(y) * 0.8) - 0.33 * s ** 3 * (y / 0.924) ** 4
            ring.append((x, y, z))
        rings.append(ring + [(x, -y, z) for x, y, z in reversed(ring[:-1])])
    m.skin(C.grid(rings), lambda c: (c[0] - 0.2, 0, 1.25))
    m.box((-1.00, 0, 1.12), (1.20, 0.84, 0.84), "black")                                     # engine mass
    if lod < 2:                                                                              # cowl panel under the wipers
        edge = rings[-1]
        top = [p for p in edge if p[2] > 1.86]
        q = [[(a[0] + 0.02, a[1], a[2] - 0.012), (b[0] + 0.02, b[1], b[2] - 0.012), (b[0] - 0.16, b[1] * 0.99, 2.0), (a[0] - 0.16, a[1] * 0.99, 2.0)] for a, b in zip(top, top[1:])]
        m.skin(q, lambda c: (c[0], c[1] * 0.8, 1.5), "atlas")
    return rings[0]


def side_vents(m, lod):
    if lod == 3:
        return
    poly = [(-0.556, 1.459), (-0.696, 1.600), (-1.370, 1.755), (-1.230, 1.612)]
    cx, cz = sum(p[0] for p in poly) / 4, sum(p[1] for p in poly) / 4
    for s in (-1, 1):
        for k, out, sw in ((1.0, 0.008, "black"), (0.80, 0.012, "steel"))[:2 if lod < 2 else 1]:
            v = [(cx + (x - cx) * k, s * (hood_w(x) + out), cz + (z - cz) * k) for x, z in poly]
            m.add(v, [[0, 1, 2, 3] if s < 0 else [3, 2, 1, 0]], sw, closed=False)
        if lod < 2:
            m.tube([(x, s * (hood_w(x) + 0.010), z) for x, z in (poly[0], poly[1], poly[2])], 0.009, 5 if lod == 0 else 3, "chrome")
            n = 14 if lod == 0 else 8
            for rr, out, sw in ((1.0, 0.015, "chrome"), (0.84, 0.019, "redpaint")):          # blank maker's oval
                pts = [(-1.27 + 0.085 * rr * math.cos(i * math.tau / n), s * (hood_w(-1.27) + out), 1.668 + 0.040 * rr * math.sin(i * math.tau / n)) for i in range(n)]
                m.add(pts, [list(range(n)) if s < 0 else list(range(n))[::-1]], sw, closed=False)
        if lod == 0:
            for i in range(7):
                x = -0.72 - i * 0.075
                z = 1.545 + i * 0.0165
                m.box((x, s * (hood_w(x) + 0.014), z), (0.012, 0.012, 0.085), "black")


def grille(m, rim, lod):
    """Bright surround inside the hood opening, four mesh panels, blank red oval."""
    hi, n = lod == 0, [6, 4, 2, 1][lod]

    def ring(k_top, k_bot, z0, z1, r, dx):
        half = [(0.0, z0), (k_bot - 0.03, z0), (k_bot, z0 + 0.03)]
        half += [(k_top - r + r * math.cos(a), z1 - r + r * math.sin(a)) for a in [i / n * math.pi / 2 for i in range(n + 1)]]
        half += [(k_top * 0.45, z1 + 0.022), (0.0, z1 + 0.030)]
        pts = [(lerp(NOSE, z) + plan(y) * 0.8 + dx, y, z) for y, z in half]
        return pts + [(x, -y, z) for x, y, z in reversed(pts[1:-1])]
    a = ring(0.512, 0.428, 0.775, 1.552, 0.095, -0.004)
    b = ring(0.494, 0.415, 0.785, 1.534, 0.085, 0.014)
    c = ring(0.462, 0.390, 0.810, 1.430, 0.04, 0.012)
    d = ring(0.450, 0.380, 0.822, 1.418, 0.035, -0.045)
    k = len(a)
    v = [p for r in (a, b, c, d) for p in r]
    m.add(v, [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(3) for j in range(k)], "chrome", closed=False)
    m.add(d, [list(range(k))], "black", closed=False)
    if lod == 3:
        return
    col = lambda f, z: f * lerp([(0.82, 0.380), (1.42, 0.450)], z)
    x_at = lambda y, z, dx: lerp(NOSE, z) + plan(y) * 0.8 + dx
    zs = [0.825 + (1.43 - 0.825) * i / 4 for i in range(5)]
    for f in (-0.5, 0.0, 0.5):
        m.tube([(x_at(col(f, z), z, 0.000), col(f, z), z) for z in zs], 0.013, 6 if hi else 4, "chrome")
    if lod < 2:
        rows = 34 if hi else 14
        for i in range(rows):
            z = 0.835 + i * 0.59 / (rows - 1)
            w = col(1.0, z)
            ys = [-w, -w / 2, 0, w / 2, w]
            pts = [(x_at(y, z, -0.028), y, z) for y in ys]
            h = 0.004 if hi else 0.007
            v = [(x, y, z - h) for x, y, z in pts] + [(x, y, z + h) for x, y, z in pts]
            m.add(v, [[j, j + 1, j + 6, j + 5] for j in range(4)], "steel", closed=False)
        cols = 7 if hi else 2
        for g in range(4):
            for j in range(cols):
                f = -1 + 0.5 * g + 0.5 * (j + 1) / (cols + 1)
                p, q = [(x_at(col(f, z), z, -0.026), col(f, z), z) for z in (0.83, 1.43)]
                h = 0.0035
                m.add([(p[0], p[1] - h, p[2]), (p[0], p[1] + h, p[2]), (q[0], q[1] + h, q[2]), (q[0], q[1] - h, q[2])], [[0, 1, 2, 3]], "steel", closed=False)
        nn = 20 if hi else 10
        for rr, dx, sw in ((1.0, 0.024, "chrome"), (0.86, 0.029, "redpaint")):
            m.add([(lerp(NOSE, 1.49) + dx, 0.092 * rr * math.cos(i * math.tau / nn), 1.494 + 0.036 * rr * math.sin(i * math.tau / nn)) for i in range(nn)], [list(range(nn))], sw, closed=False)


def crown(lod):
    if lod < 2:
        return [(p.x, p.z) for p in smooth([(x, 0, z) for x, z in CROWN], 2)] if lod == 0 else CROWN
    keep = (0, 2, 4, 7, 9, 11, 12, 14) if lod == 2 else (0, 3, 7, 10, 14)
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
            x, z = -0.735, 0.925                                                              # side marker ahead of the wheel
            v = [(x - 0.075, s * (hw + 0.007), z + 0.005), (x + 0.02, s * (hw + 0.007), z - 0.065), (x + 0.065, s * (hw + 0.007), z - 0.03), (x - 0.02, s * (hw + 0.007), z + 0.065)]
            m.add(v, [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]], "amber", closed=False)


def lamps(m, lod):
    """Lamps follow the fender skin: dark surround, bright bowl, two lenses, amber outer end."""
    front = [(z, dx) for dx, z in crown(lod) if dx > 0.4]
    drop = [(0.90, 0.0), (1.02, 0.004), (1.10, 0.022), (1.16, 0.055)] if lod < 2 else [(1.04, 0.0), (HALF, 0.05)]

    def at(p, q, out):
        y = 0.630 + 0.515 * p
        z0, z1 = 0.805 + 0.060 * p, 0.905 + 0.150 * p ** 0.75
        z = z0 + (z1 - z0) * q
        d = lerp(drop, y)
        return (fender_x(lerp(front, z) - d, y) + out * (1 - 0.35 * p), y + out * (0.15 + 0.85 * p), z + out * 0.35)

    nx, ny = [(12, 4), (6, 2), (3, 1), (1, 1)][lod]

    def patch(p0, p1, q0, q1, out, sw, s):
        v = []
        for i in range(nx + 1):
            for j in range(ny + 1):
                x, y, z = at(p0 + (p1 - p0) * i / nx, q0 + (q1 - q0) * j / ny, out)
                v.append((x, s * y, z))
        f = [[i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1] for i in range(nx) for j in range(ny)]
        m.add(v, f if s > 0 else [g[::-1] for g in f], sw, closed=False)
    for s in (-1, 1):
        patch(0.0, 1.0, 0.0, 1.0, 0.007 if lod < 2 else 0.030, "black" if lod < 2 else "lens", s)
        if lod > 1:
            continue
        patch(0.03, 0.97, 0.08, 0.92, 0.012, "alu", s)
        patch(0.05, 0.95, 0.74, 0.88, 0.016, "lens", s)                                       # light bar along the top
        n = 18 if lod == 0 else 9
        for p, r in ((0.30, 0.036), (0.60, 0.044)):
            x, y, z = at(p, 0.40, 0.010)
            ax = (0.92, s * 0.36, 0.12)
            e = lambda t: (x + ax[0] * t, s * y + ax[1] * t, z + ax[2] * t)
            m.cyl(e(-0.01), e(0.010), r, n, "chrome", r1=r * 0.94)
            m.cyl(e(0.008), e(0.020), r * 0.80, n, "lens", r1=r * 0.5)


def bumper(m, lod):
    ys = [0.0, 0.13, 0.25, 0.35, 0.45, 0.64, 0.82, 0.97, 1.05, 1.12, 1.17, HALF] if lod < 2 else [0.0, 0.45, 0.82, 1.05, HALF]
    if lod == 3:
        ys = [0.0, 0.64, 1.05, HALF]
    row = [(plan(y), y) for y in ys] + [(-0.66, HALF)]
    row = [(x, -y) for x, y in reversed(row[1:])] + row
    lo = lambda y: 0.300 + 0.06 * max(0.0, abs(y) - 0.6) ** 2 / 0.36
    prof = [(-0.070, 0.0), (-0.020, 0.02), (0.0, 0.10), (0.004, None), (0.0, None), (-0.006, None), (-0.045, None)]
    tops = {3: 0.62, 4: 0.69, 5: 0.752, 6: 0.768}
    use = range(7) if lod < 2 else (0, 2, 6)
    rings = []
    for j in use:
        d, e = prof[j]
        ring = []
        for x, y in row:
            side = min(1.0, max(0.0, (abs(y) - 0.95) / 0.24))
            z = tops[j] if e is None else lo(y) + e
            ring.append((x + d * (1 - side), y * (1 + d * side * 0.8), z))
        rings.append(ring)
    dam = 3 if lod < 2 else 2
    m.skin(C.grid(rings[:dam]), lambda c: (-0.75, c[1] * 0.55, 0.55), "atlas")                 # black air dam
    m.skin(C.grid(rings[dam - 1:]), lambda c: (-0.75, c[1] * 0.55, 0.55))
    m.skin([[(x - 0.012, y * 0.988, z) for x, y, z in q] for q in C.grid([rings[0], rings[-1]])], lambda c: (c[0] * 2 + 2, c[1] * 3, 0.55), "atlas")
    hi = lod == 0
    m.add([(x + dd, y * 0.985, z) for z, dd in ((0.745, -0.030), (0.830, -0.030)) for x, y in row], [[i, i + 1, i + 1 + len(row), i + len(row)] for i in range(len(row) - 1)], "black", closed=False)
    if lod > 1:
        return
    for s in (-1, 1):
        f = lambda y, z, out=0.012: (plan(y) + out, s * y, z)

        def strip(ys, low, high, out, sw):                                                     # follows the bumper's curve
            v = [f(y, z, out) for y in ys for z in (lerp(low, y), lerp(high, y))]
            m.add(v, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1][::s] for i in range(len(ys) - 1)], sw, closed=False)
        ys = [0.0, 0.13, 0.25, 0.35, 0.44, 0.45, 0.47]                                        # dark centre intake
        strip(ys, [(0.0, 0.485), (0.35, 0.500), (0.44, 0.530), (0.47, 0.590)], [(0.0, 0.660), (0.44, 0.660), (0.47, 0.640)], 0.007, "black")
        for i in range(5 if hi else 0):
            z = 0.535 + i * 0.022
            strip([0.24 - i * 0.02, 0.25, 0.35, 0.435], [(0, z)], [(0, z + 0.006)], 0.010, "steel")
        low, top = [(0.68, 0.625), (0.72, 0.602), (1.01, 0.602)], [(0.68, 0.680), (1.01, 0.690)]
        strip([0.67, 0.72, 0.82, 0.97, 1.02], [(0.67, 0.615), (0.72, 0.592), (1.02, 0.592)], [(0.67, 0.690), (1.02, 0.700)], 0.012, "black")
        strip([0.68, 0.72, 0.82, 0.87], low, top, 0.018, "lens")                              # fog lamp, marker beside it
        strip([0.875, 0.92, 0.97, 1.01], low, top, 0.018, "alu")
        x, y, z = f(0.545, 0.570, 0.0)
        m.box((x, y, z), (0.030, 0.062, 0.062), "black", 0.006 if hi else 0)
    m.box((0.004, 0, 0.430), (0.012, 0.305, 0.152), "white")


# ---------------- roof fairing, sleeper, skirts ----------------
def fairing(m, xb, st, lod):
    """Roof fairing that rises from the cab roof into the sleeper."""
    x0, x1 = xb + 0.98, xb - GAP - 0.22
    k, n = [12, 8, 4, 2][lod], [5, 3, 2, 1][lod]
    zf, rings = st["front"] - 0.015, []
    for i in range(k + 1):
        t = i / k
        x = x0 + (x1 - x0) * t
        h = 2.735 + (zf - 2.735) * math.sin(t * math.pi / 2) ** 1.15
        w = 0.72 + 0.36 * math.sin(t * math.pi / 2) ** 0.8
        r = min(0.20, 0.02 + (h - 2.68) * 0.45)
        half = [(w, 2.68), (w - 0.01, h - r)] + [(w - 0.01 - r + r * math.cos(a), h - r + r * math.sin(a)) for a in [j / n * math.pi / 2 for j in range(1, n + 1)]]
        half += [(0.35, h + 0.012), (0.0, h + 0.018)]
        ring = [(x + 0.10 * (1 - (y / w) ** 2) * (1 - t), y, z) for y, z in half]
        rings.append(ring + [(a, -b, c) for a, b, c in reversed(ring[:-1])])
    m.skin(C.grid(rings), lambda c: (c[0] - 0.3, 0, 2.3))
    if st["roof"] > 3.4 and lod < 3:                                                          # upper windows on the tall sleeper
        for s in (-1, 1):
            w = lambda x: 0.72 + 0.36 * math.sin((x - x0) / (x1 - x0) * math.pi / 2) ** 0.8 + 0.004
            pts = [(xb + 0.06, 2.86), (xb + 0.50, 2.86), (xb + 0.36, 3.00), (xb + 0.06, 3.09)]
            m.add([(x, s * w(x), z) for x, z in pts], [[0, 1, 2, 3] if s < 0 else [3, 2, 1, 0]], "black", closed=False)


def sleeper(m, xb, st, lod):
    length = st["sleeper"] - GAP
    x0, x1 = xb - GAP, xb - GAP - length
    k, na = [5, 3, 2, 1][lod], [6, 4, 2, 1][lod]
    rf, rr, rs = 0.20, 0.07, 0.24
    zf, zr, cap = st["front"], st["roof"] - 0.03, 2.66
    ends = [i / k * math.pi / 2 for i in range(k + 1)]
    stations = [(x0 - rf * (1 - math.cos(a)), rf * (1 - math.sin(a))) for a in ends]
    mid = [8, 5, 3, 1][lod]
    a0, a1 = x0 - rf, x1 + rr
    stations += [(a0 + (a1 - a0) * i / mid, 0.0) for i in range(1, mid)]
    stations += [(x1 + rr * (1 - math.sin(a)), rr * (1 - math.cos(a))) for a in ends]
    rings = []
    for x, d in stations:
        t = min(max((x0 - x) / (length * 0.95), 0), 1)
        h = zf + (zr - zf) * math.sin(t * math.pi / 2) - d
        w = SLEEPER_HW - d
        half = [(w, min(z, h - rs - 0.01)) for z in ([1.0, 1.3, 1.6, 1.9, 2.2, 2.45, cap] if lod < 2 else [1.0, cap])]
        half += [(w - rs + rs * math.cos(a), h - rs + rs * math.sin(a)) for a in [i / na * math.pi / 2 for i in range(na + 1)]]
        half += [(0.45, h + 0.02)] if lod < 3 else []
        rings.append([(x, y, z) for y, z in half] + [(x, 0.0, h + 0.03)] + [(x, -y, z) for y, z in reversed(half)])
    inside = lambda c: (min(max(c[0], x1 + 0.4), x0 - 0.4), max(min(c[1], 0.7), -0.7), min(max(c[2], 1.2), 2.6))
    m.skin(C.grid(rings), inside)
    n = len(rings[0]) // 2
    caps = []
    for r in (rings[0], rings[-1]):
        foot = (r[0][0], 0.0, 1.0)
        caps += [r[:n + 1] + [foot], [foot] + r[n:]]
    m.skin(caps, lambda c: ((x0 + x1) / 2, c[1], c[2]))
    floor = [r[0] for r in rings] + [r[-1] for r in reversed(rings)]
    m.add(floor, [list(range(len(floor))), list(range(len(floor)))[::-1]], "black", closed=False)
    m.box((xb - GAP / 2, 0, 1.85), (GAP + 0.06, 1.70, 1.50), "black")                         # boot between cab and sleeper
    hw, top = SLEEPER_HW, st["roof"] - 0.42
    for s in (-1, 1):                                                                          # side extenders with a rubber edge
        e = [(x1 + 0.05, 1.05), (x1 - EXTENDER, 1.05), (x1 - EXTENDER, top - 0.05), (x1 + 0.05, top)]
        for y, dy in ((hw - 0.004, 1), (hw - 0.030, -1)):
            m.skin([[(x, s * y, z) for x, z in e]], lambda c, y=y, dy=dy: (c[0], c[1] - s * dy, c[2]))
        m.box((x1 - EXTENDER - 0.010, s * (hw - 0.017), (1.05 + top - 0.05) / 2), (0.030, 0.034, top - 1.10), "rubber")
    if lod > 1:
        return
    hi, c = lod == 0, 0.006 if lod == 0 else 0
    a, b = x1 + 0.12, x1 + 0.62
    for s in (-1, 1):
        y, r, pts = s * (hw + 0.002), 0.07, []
        for cx, cz, q in ((b - r, 1.66 - r, 0), (a + r, 1.66 - r, 90), (a + r, 1.12 + r, 180), (b - r, 1.12 + r, 270)):   # luggage door
            pts += [(cx + r * math.cos(math.radians(q + i * 30)), y, cz + r * math.sin(math.radians(q + i * 30))) for i in range(4)]
        m.tube(pts + pts[:1], 0.008, 5 if hi else 3, "black")
        m.box((a + 0.10, s * (hw + 0.008), 1.40), (0.09, 0.022, 0.06), "black", c)             # latch
        m.box((x1 + 0.30, s * (hw + 0.010), 2.12), (0.05, 0.026, 0.26), "chrome", 0.010 if hi else 0)   # vent
        m.tube([(a0 + (a1 - a0) * i / 8, s * (hw + 0.001), 2.40) for i in range(9)], 0.005, 4 if hi else 3, "black")      # panel joint
        for i in range(2):
            P.marker(m, (x1 + 0.10 + i * (length - 0.42), s * hw, 1.055), lod, "amber", "y" if s > 0 else "-y")
        if st["roof"] > 3.4:                                                                    # bunk window
            m.box((x0 - 0.62, s * (hw + 0.004), 2.12), (0.52, 0.014, 0.40), "black", c)


def skirts(m, xb, rear_x, lod):
    """Painted side fairings from the front wheel to the drive wheels, with steps under the door."""
    x0, x1 = -AXLE - 0.80, rear_x
    prof = [(1.115, 0.335), (1.165, 0.365), (1.180, 0.42), (1.185, 0.70), (1.175, 0.95), (1.130, 1.015)]
    if lod > 1:
        prof = [(1.150, 0.335), (1.185, 0.70), (1.140, 1.015)]
    nx = [6, 4, 1, 1][lod]
    for s in (-1, 1):
        rings = [[(x0 + (x1 - x0) * i / nx, s * y, z) for i in range(nx + 1)] for y, z in prof]
        m.skin(C.grid(rings), lambda c: (c[0], 0.0, 0.66))
        m.skin([[(x, y - s * 0.012, z) for x, y, z in q] for q in C.grid([rings[0], rings[-1]])], lambda c: (c[0], c[1] * 3, 0.66), "atlas")
        for x in (x0, x1):
            m.box((x + (0.008 if x == x1 else -0.008), s * 1.10, 0.68), (0.016, 0.14, 0.64), "black")
        if lod > 1:
            continue
        hi, c = lod == 0, 0.008 if lod == 0 else 0
        sx = xb + 0.62
        for z in (0.47, 0.80):                                                                  # step openings and treads
            m.box((sx, s * 1.172, z + 0.055), (0.62, 0.034, 0.17), "black", c)
            m.box((sx, s * 1.150, z - 0.020), (0.60, 0.115, 0.030), "alu", c)
            for i in range(9 if hi else 0):
                m.box((sx - 0.26 + i * 0.065, s * 1.165, z - 0.002), (0.018, 0.075, 0.008), "steel")
        for x in (sx - 0.44, (sx - 0.44 + x1) / 2):                                             # panel joints
            m.tube([(x, s * (y + 0.002), z) for y, z in prof], 0.005, 4 if hi else 3, "black")
        for x in (sx - 0.70, x1 + 0.30):
            m.cyl((x, s * 1.180, 0.60), (x, s * 1.192, 0.60), 0.028, 10 if hi else 6, "black")


def fittings(m, xb, st, lod):
    hi, c = lod == 0, 0.008 if lod == 0 else 0
    x = xb + 1.17
    for s in (-1, 1):                                                                          # mirrors on one dark arm
        yo = s * (MIRROR - 0.115)
        paint_box(m, (x + 0.035, yo, 2.115), (0.14, 0.23, 0.50), 0.055 if hi else (0.045 if lod == 1 else 0))
        m.box((x - 0.040, yo, 2.115), (0.014, 0.185, 0.43), "black", c)
        if lod < 2:
            m.box((x - 0.049, yo, 2.165), (0.008, 0.165, 0.29), "lens")
            m.box((x - 0.049, yo, 1.955), (0.008, 0.165, 0.09), "lens")
            m.tube([(xb + 1.19, s * 0.93, 1.835), (xb + 1.19, s * 1.03, 1.838), (x + 0.03, s * 1.20, 1.845), (x + 0.03, yo, 1.875)], 0.036, 8 if hi else 5, "black")
            m.box((xb + 1.19, s * 0.940, 1.830), (0.17, 0.05, 0.12), "black", 0.018 if hi else 0)
        elif lod == 2:
            m.box((x, s * 1.15, 1.90), (0.03, 0.42, 0.04), "black")
    if lod > 1:
        return
    for y in (-0.72, -0.21, 0.0, 0.21, 0.72):                                                    # low roof lamps
        z = 2.752 - 0.030 * (y / 0.72) ** 2
        cx = xb + 1.125 - 0.10 * (y / 0.72) ** 2
        m.box((cx - 0.03, y, z), (0.13, 0.075, 0.045), "black", 0.015 if hi else 0)
        m.box((cx + 0.02, y, z + 0.006), (0.075, 0.062, 0.042), "amber", 0.014 if hi else 0)
    for s in (-1, 1):
        hw = 1.0 - 0.045 * 0.36
        m.box((xb + 0.36, s * (hw + 0.004), 1.40), (0.20, 0.020, 0.075), "black", c)            # door handle
        m.box((xb + 0.35, s * (hw + 0.016), 1.405), (0.13, 0.018, 0.028), "chrome", c)
        m.tube([(xb + 0.12, s * 1.00, 1.42), (xb + 0.12, s * 1.055, 1.47), (xb + 0.12, s * 1.055, 2.18), (xb + 0.12, s * 0.985, 2.23)], 0.014, 7 if hi else 4, "chrome")
        y = s * (1.0 - 0.045 * 1.24 + 0.012)                                                    # turn repeater at the foot of the door
        v = [(xb + 1.30, y, 1.40), (xb + 1.255, y, 1.40), (xb + 1.165, y, 1.30), (xb + 1.21, y, 1.30)]
        m.add(v, [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]], "amber", closed=False)
        m.tube([(xb + 1.02, s * 0.93, 2.60), (xb + 1.00, s * 0.95, 3.30)], 0.005, 4, "black")    # aerials
        if not st["sleeper"]:
            yh, zh, n = s * 0.50, ROOF + 0.075, 14 if hi else 7                                   # trumpet horns on the day cab
            m.cyl((xb + 0.28, yh, zh), (xb + 0.72, yh, zh), 0.020, n, "chrome", r1=0.032)
            m.cyl((xb + 0.72, yh, zh), (xb + 0.82, yh, zh), 0.032, n, "chrome", r1=0.072)
            for d in (0.32, 0.64):
                m.box((xb + d, yh, ROOF + 0.025), (0.045, 0.045, 0.09), "chrome")


def build(lod=0, style="standard"):
    st = STYLES[style]
    xb = -BBC
    body, chas, lines, wheels = C.Body("cab_body", xb, "cab579", V_HI, (C_MIN, C_MAX)), Mesh("chassis"), Mesh("air_lines"), []
    cab(body, xb, lod)
    if st["sleeper"]:
        sleeper(body, xb, st, lod)
        fairing(body, xb, st, lod)
    elif lod < 2:
        body.box((xb - 0.004, 0, 2.26), (0.02, 1.20, 0.50), "black", 0.006 if lod == 0 else 0)
    fittings(body, xb, st, lod)
    rim = hood(body, lod)
    side_vents(body, lod)
    grille(body, rim, lod)
    fenders(body, lod)
    lamps(body, lod)
    bumper(body, lod)
    C.interior(body, xb, lod)
    rears, fw_x, end = C.chassis(chas, lines, st, lod)
    if st["sleeper"]:
        skirts(body, xb, rears[0] + 0.74, lod)
    P.axle_set(wheels, "steer", -AXLE, lod, False, 1.045)
    for i, x in enumerate(rears):
        P.axle_set(wheels, f"drive{i + 1}", x, lod, True, 1.08)
    back = xb - st["sleeper"]
    info = {"fifth_wheel_x": fw_x, "coupling_z": C.COUPLING_Z, "wheelbase_m": st["wb"], "cab_back_x": back, "frame_end_x": end,
            "axles_x": [-AXLE] + rears, "tandem": True, "cab": "day" if style == "daycab" else "sleeper",
            "bbc_m": round(BBC, 3), "sleeper_m": round(max(0.0, st["sleeper"] - GAP), 3), "air_socket": [back - 0.055, 0, 1.62]}
    return [body, chas] + ([lines] if lod == 0 else []) + wheels, info
