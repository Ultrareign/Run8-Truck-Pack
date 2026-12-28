"""Kenworth W900L and W900B, as drawn in Kenworth's 2012 body builder manual.
Sources and confidence: research/trucks/kenworth-w900.md.

Shares the 359's coordinate system (x = 0 at the bumper face, c = distance ahead of the back of
the cab) and its chassis. The cab, doors, hood, grille shell, fenders, lamps and sleepers are its own.
"""
import math
from .geo import Mesh, smooth
from . import parts as P
from . import truck359 as C

IN = 0.0254
_COMMON = dict(stack=3.85, turnout=True, tail=0.77, step=(0.57, 1.30), tank_gap=0.13)
STYLES = {  # bumper to back of cab, bumper to steer axle, bumper to grille shell, sleeper beyond the cab, wheelbase
    "standard": dict(bbc=130.1 * IN, axle=30.0 * IN, nose=0.0, sleeper=62 * IN, high=True, wb=6.35, tank=1.60, **_COMMON),
    "short": dict(bbc=125.0 * IN, axle=35.0 * IN, nose=3.5 * IN, sleeper=52 * IN, high=False, wb=5.79, tank=1.45, **_COMMON),
    "daycab": dict(bbc=130.1 * IN, axle=30.0 * IN, nose=0.0, sleeper=0.0, high=False, wb=5.55, tank=1.32, **_COMMON),
}
HW = 72.2 * IN / 2                      # cab half width at the back
HWS = 90.4 * IN / 2                     # sleeper half width
Z0, ZE, ZROOF = 1.094, 2.70, 0.765 + 82.0 * IN      # cab lower edge, roof edge, roof (82.0 in above the frame bottom)
WS, WY = (2.12, 2.70), 0.79             # windshield heights and half width
DOOR, DOOR_Z = (0.357, 1.21), (1.32, 2.645)
HOOD_C = 1.46
ZS0, CAP = 1.02, 2.66                   # sleeper lower edge, joint below the roof cap
# paint layout, read by tex.py
C_MIN, C_MAX, V_LO, V_HI = -1.72, 3.30, 0.35, 3.50
WHEEL_C = 100.1 * IN
WEDGE_TOP = 3.05
NAME = (-0.74, 2.755, 0.92, 0.11)
COWL = 1.30
RIVET_COLS = (0.28, 0.06, -0.06, -1.50)
RIVETS = ((1.20, -1.6, 1.25), (1.27, 0.0, 1.25), (CAP, -1.6, -0.05), (2.675, 0.0, 1.2))


# ---------------- cab ----------------
def side_y(c):
    return HW - 0.075 * c


def outline(lod):
    """Half outline (c, y) from the back centre, along the side, to the windshield centre."""
    n = [4, 3, 2, 1][lod]
    pts = [(0.0, 0.0), (0.0, 0.45)]
    pts += [(0.07 - 0.07 * math.cos(a), HW - 0.075 + 0.07 * math.sin(a)) for a in [i / n * math.pi / 2 for i in range(n + 1)]]
    side = [0.20, 0.357, 0.395, 0.45, 0.62, 0.80, 0.86, 1.10, 1.16, 1.21] if lod < 2 else [0.395, 0.80, 1.16]
    pts += [(c, side_y(c)) for c in side]
    pts += [(1.235 + 0.05 * math.sin(a), 0.770 + 0.05 * math.cos(a)) for a in [i / n * 1.1 for i in range(n + 1)]]
    front = [(1.300, WY), (1.335, 0.72), (1.42, 0.50), (1.475, 0.25), (1.50, 0.04)] if lod < 2 else [(1.300, WY), (1.50, 0.04)]
    return pts + front + [(1.503, 0.0)]


def cab_pt(xb, c, y, z, inset=0.0):
    w = min(max((c - 1.2) / 0.3, 0), 1)
    if 1.08 < c < 1.19:                                                     # the front edge of the door glass leans back
        c -= max(0.0, z - 2.12) * 0.13 if c > 1.12 else max(0.0, z - 2.12) * 0.10
    if z > ZE:                                                              # the roof climbs from the windshield to the back
        z = ZE + (z - ZE) * (1 - 0.42 * min(max((c - 0.25) / 1.1, 0), 1))
    c -= max(0.0, z - WS[0]) * 0.32 * w
    y *= 1 - 0.035 * max(0.0, z - WS[0]) / 0.7
    k = max(0.0, 1 - inset / 0.8)
    return (xb + 0.62 + (c - 0.62) * k, y * k, z)


GLASS_LO, GLASS_HI, DROP = 2.12, 2.606, 1.96


def cab(m, xb, lod):
    half = outline(lod)
    ring = half + [(c, -y) for c, y in reversed(half[1:-1])]
    zs = [Z0, 1.25, 1.40, 1.60, 1.80, DROP, GLASS_LO, 2.18, 2.36, 2.55, GLASS_HI, 2.64, ZE] if lod < 2 else [Z0, DROP, GLASS_LO, GLASS_HI, ZE]
    k, rise = [5, 4, 2, 1][lod], ZROOF - 0.012 - ZE
    levels = [(z, 0.0) for z in zs]
    levels += [(ZE + rise * math.sin(a), 0.15 * (1 - math.cos(a))) for a in [i / k * math.pi / 2 for i in range(1, k + 1)]]
    levels += [(ZROOF - 0.004, 0.36), (ZROOF, 0.62)]
    paint, glass, n = [], [], len(ring)
    near = lambda a, b: abs(a - b) < 1e-6
    for (z0, i0), (z1, i1) in zip(levels, levels[1:]):
        for i in range(n):
            a, b = ring[i], ring[(i + 1) % n]
            q = [cab_pt(xb, *a, z0, i0), cab_pt(xb, *b, z0, i0), cab_pt(xb, *b, z1, i1), cab_pt(xb, *a, z1, i1)]
            lo, hi = sorted((a, b))                                          # rear and front edge of this cell
            sgn = 1 if a[1] + b[1] > 0 else -1
            ym = abs(a[1] + b[1]) / 2
            front = lo[0] > 1.29 and ym > 0.02 and z0 > WS[0] - 1e-6 and z1 < WS[1] + 1e-6
            side = ym > 0.80 and lo[0] > 0.39 and hi[0] < 1.17 and z1 < GLASS_HI + 1e-6 and (
                z0 > GLASS_LO - 1e-6 or (z0 > DROP - 1e-6 and lo[0] > 0.79))
            if not (front or side):
                paint.append(q)
                continue
            # corner cells are split: glass towards the middle of the pane, paint outside
            cut = None
            if lod < 2:
                low, high = near(z0, WS[0]), near(z1, WS[1])
                if front and near(max(abs(a[1]), abs(b[1])), WY):
                    cut = ("front", low, high)
                elif side and near(lo[0], 0.395):
                    cut = ("rear", near(z0, GLASS_LO), near(z1, GLASS_HI))
                elif side and near(hi[0], 1.16):
                    cut = ("fore", False, near(z1, GLASS_HI))
                elif side and near(lo[0], 0.80) and near(z1, GLASS_LO):
                    cut = ("rear", True, False)
            corner = None
            if cut and (cut[1] or cut[2]):
                kind, low, _ = cut
                if kind == "front":
                    out = 0 if abs(a[1]) > abs(b[1]) else 1
                elif kind == "rear":
                    out = 0 if a[0] < b[0] else 1
                else:
                    out = 0 if a[0] > b[0] else 1
                corner = out if low else 3 - out
            depth = lambda p: (p[0] - 0.016, p[1], p[2]) if front else (p[0], p[1] - sgn * 0.016, p[2])
            if corner is None:
                glass.append([depth(p) for p in q])
            else:
                paint.append([q[(corner - 1) % 4], q[corner], q[(corner + 1) % 4]])
                glass.append([depth(q[(corner + 1) % 4]), depth(q[(corner + 2) % 4]), depth(q[(corner + 3) % 4])])
    inside = lambda c: (xb + 0.62, 0, min(max(c[2], 1.2), 2.5))
    m.skin(paint, inside)
    m.skin([[cab_pt(xb, *p, ZROOF, 0.62) for p in ring]], inside)
    m.skin(glass, inside, "glass" if lod < 2 else "atlas")
    m.add([cab_pt(xb, *p, 1.20) for p in ring], [list(range(n))[::-1], list(range(n))], "black", closed=False)
    if lod < 2:
        m.tube([cab_pt(xb, 1.503, 0, z) for z in WS], 0.014, 6, "black")                       # centre strip
    if lod:
        return
    for s in (-1, 1):
        side = [(1.300, WY), (1.335, 0.72), (1.42, 0.50), (1.475, 0.25), (1.503, 0.0)]
        loop = [(*side[0], 2.18), (*side[1], WS[0])] + [(*p, WS[0]) for p in side[2:]]
        up = [(*p, WS[1]) for p in reversed(side[2:])] + [(*side[1], WS[1]), (*side[0], 2.64)]
        for run in (loop, up, [up[-1], loop[0]]):
            m.tube([cab_pt(xb, c, s * y, z) for c, y, z in run], 0.015, 6, "black")
        loop = [(0.45, GLASS_LO), (0.80, GLASS_LO), (0.86, DROP), (1.16, DROP), (1.16, 2.12), (1.16, 2.55), (1.10, GLASS_HI),
                (0.45, GLASS_HI), (0.395, 2.55), (0.395, 2.18), (0.45, GLASS_LO)]
        m.tube([cab_pt(xb, c, s * side_y(c), z) for c, z in loop], 0.013, 6, "black")
        r, (a, b), (e, f), pts = 0.07, DOOR, DOOR_Z, []                       # door weather strip
        for cx, cz, q in ((b - r, f - r, 0), (a + r, f - r, 90), (a + r, e + r, 180), (b - r, e + r, 270)):
            pts += [(cx + r * math.cos(math.radians(q + i * 30)), cz + r * math.sin(math.radians(q + i * 30))) for i in range(4)]
        m.tube([cab_pt(xb, c, s * (side_y(c) + 0.001), z) for c, z in pts + pts[:1]], 0.007, 5, "black")
        for y0, y1 in ((0.05, 0.42),):                                        # wipers hinge low at the centre
            p, q = [cab_pt(xb, c, s * y, z) for c, y, z in ((1.535, y0, WS[0] + 0.01), (1.485, y1, 2.33))]
            m.tube([p, q], 0.007, 5, "steel")
            m.tube([cab_pt(xb, c, s * y, z) for c, y, z in ((1.525, 0.24, 2.17), (1.468, 0.50, 2.42))], 0.009, 5, "black")


# ---------------- hood, grille shell, fenders, lamps ----------------
def hood_section(t, k):
    """Half section (y, z) from the side to the centre crease; t runs 0 at the shell to 1 at the cowl."""
    w = 0.515 + 0.245 * t ** 1.15
    zs, zc, r = 1.888 + 0.145 * t, 1.968 + 0.162 * t, 0.075 + 0.06 * t
    out = [(w, z) for z in (0.84, 1.10, 1.40, 1.65)] + [(w, zs - r)]
    out += [(w - r + r * math.cos(a), zs - r + r * math.sin(a)) for a in [j / k * 1.40 for j in range(1, k + 1)]]
    return out + [(w * 0.40, zc - 0.022), (0.0, zc)]


def hood(m, xb, lod, nose):
    xf, xr = -nose - 0.11, xb + HOOD_C
    nx, k = [10, 7, 3, 1][lod], [5, 3, 2, 1][lod]
    rings = []
    for i in range(nx + 1):
        half = hood_section(i / nx, k)
        x = xf + (xr - xf) * i / nx
        rings.append([(x, y, z) for y, z in half] + [(x, -y, z) for y, z in reversed(half[:-1])])
    m.skin(C.grid(rings), lambda c: (c[0], 0, 1.3))
    m.box(((xf + xr) / 2 - 0.05, 0, 1.15), (abs(xr - xf) - 0.35, 0.78, 1.0), "black")            # engine mass blocks the view through
    if lod > 1:
        return
    hi = lod == 0
    m.tube([(r[len(r) // 2][0], 0, r[len(r) // 2][2] + 0.002) for r in rings], 0.007, 4, "alu")   # centre hinge line
    m.tube([(xr - 0.004, y, z) for _, y, z in rings[-1]], 0.012, 5 if hi else 3, "black")         # cowl seal
    for s in (-1, 1):
        t = 0.30
        x, y = xf + (xr - xf) * t, 0.515 + 0.245 * t ** 1.15
        dy = 0.245 * 1.15 * t ** 0.15 / abs(xr - xf) * 0.18                                       # plain bar where the maker's name goes
        plate = [(x + d, s * (y - dy * d / 0.18 + o), z) for o in (-0.004, 0.012) for d, z in ((0.18, 1.70), (0.16, 1.66), (-0.16, 1.66), (-0.18, 1.70))]
        m.add(plate, [[0, 1, 2, 3], [4, 5, 6, 7]] + [[i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4] for i in range(4)], "chrome")
        m.box((xr + 0.06, s * 0.765, 1.40), (0.10, 0.03, 0.05), "rubber", 0.008 if hi else 0)     # hood catch


def shell(hw, z0, zs, zp, r, x, n):
    """Closed outline of the grille shell: square foot, rounded shoulders, a shallow peak."""
    slope = math.atan2(zp - zs, hw - r)
    right = [(hw, z0)] + [(hw - r + r * math.cos(a), zs - r + r * math.sin(a)) for a in [i / n * (math.pi / 2 - slope) for i in range(n + 1)]]
    pts = right + [(0.05, zp - 0.05 * math.tan(slope) * 0.5), (-0.05, zp - 0.05 * math.tan(slope) * 0.5)] + [(-y, z) for y, z in reversed(right)]
    return [(x, y, z) for y, z in pts]


def grille(m, lod, nose):
    hi, n, f = lod == 0, [6, 4, 2, 1][lod], -nose
    rings = [shell(0.534, 0.822, 1.905, 1.990, 0.075, f - 0.16, n), shell(0.534, 0.822, 1.905, 1.990, 0.075, f - 0.030, n),
             shell(0.518, 0.836, 1.889, 1.974, 0.062, f - 0.010, n), shell(0.492, 0.848, 1.860, 1.945, 0.050, f - 0.012, n),
             shell(0.484, 0.852, 1.850, 1.935, 0.045, f - 0.040, n)]
    k = len(rings[0])
    v = [p for r in rings for p in r]
    m.add(v, [[a * k + i, a * k + (i + 1) % k, (a + 1) * k + (i + 1) % k, (a + 1) * k + i] for a in range(len(rings) - 1) for i in range(k)], "chrome", closed=False)
    m.add(rings[-1], [list(range(k))], "chrome", closed=False)                                   # polished header plate
    z0, z1 = 0.880, 1.735
    m.box((f - 0.047, 0, (z0 + z1) / 2), (0.024, 0.944, z1 - z0), "black")
    if lod < 2:
        rows, cols = (44, 28) if hi else (18, 8)
        for i in range(rows):
            m.box((f - 0.033, 0, z0 + 0.01 + i * (z1 - z0 - 0.02) / (rows - 1)), (0.006, 0.935, 0.006 if hi else 0.012), "steel")
        for i in range(cols):
            m.box((f - 0.031, -0.455 + 0.91 * i / (cols - 1), (z0 + z1) / 2), (0.005, 0.005, z1 - z0), "steel")
    if lod < 3:
        for i in range(7):                                                                       # spear bars
            y = (i - 3) * 0.128
            m.box((f - 0.018, y, 1.31), (0.026, 0.017, 0.92), "chrome", 0.005 if hi else 0)
            tip = [(f - 0.031, y - 0.0085, 1.77), (f - 0.031, y + 0.0085, 1.77), (f - 0.005, y + 0.0085, 1.77), (f - 0.005, y - 0.0085, 1.77), (f - 0.022, y, 1.845)]
            m.add(tip, [[0, 1, 2, 3], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], "chrome")
    if lod < 2:                                                                                  # crest, no logo artwork
        c = 0.012 if hi else 0
        m.box((f - 0.012, 0, 1.945), (0.030, 0.105, 0.150), "chrome", c)
        m.box((f - 0.002, 0, 1.955), (0.018, 0.080, 0.095), "redpaint", 0.007 if hi else 0)
        for y in (-0.024, 0, 0.024):
            m.box((f - 0.006, y, 1.838), (0.020, 0.012, 0.080), "redpaint")
        m.box((f - 0.06, 0, 2.002), (0.10, 0.060, 0.050), "chrome", c)
    if hi:
        for s in (-1, 1):
            for i in range(9):
                m.cyl((f - 0.016, s * 0.505, 0.93 + i * 0.105), (f - 0.007, s * 0.505, 0.93 + i * 0.105), 0.006, 6, "steel")


def fenders(m, xb, lod, a, nose):
    """a = steer axle x. Lofted from the hood side out to the wheel opening; the front is a flat lamp face."""
    x0 = -nose - 0.055
    crown = [(x0, 0.80), (x0, 0.92), (x0 - 0.003, 1.04), (x0 - 0.035, 1.14), (x0 - 0.14, 1.215), (x0 - 0.36, 1.268), (a, 1.285),
             (a - 0.25, 1.24), (a - 0.45, 1.10), (a - 0.575, 0.90), (a - 0.645, 0.70), (a - 0.66, 0.48)]
    lip = [(a + 0.545, 0.80), (a + 0.530, 0.86), (a + 0.490, 0.94), (a + 0.420, 1.02), (a + 0.320, 1.085), (a + 0.170, 1.130), (a, 1.145),
           (a - 0.22, 1.11), (a - 0.40, 1.00), (a - 0.53, 0.83), (a - 0.60, 0.66), (a - 0.62, 0.48)]
    if lod == 3:
        crown, lip = ([p[i] for i in (0, 2, 4, 6, 8, 11)] for p in (crown, lip))
    elif lod < 2:
        crown, lip = ([tuple(q)[0::2] for q in smooth([(x, 0, z) for x, z in p], 3 - lod)] for p in (crown, lip))
    # (y, lift at the crown, blend towards the lip)
    sec = [(0.50, 0.10, 0), (0.64, 0.095, 0), (0.76, 0.055, 0), (0.88, 0.015, 0), (1.02, 0, 0), (1.12, 0, 0.10), (1.175, 0, 0.32), (1.200, 0, 0.66), (1.205, 0, 1.0)]
    if lod >= 2:
        sec = [(0.50, 0.10, 0), (0.80, 0.04, 0), (1.10, 0, 0.05), (1.205, 0, 1.0)]
    if lod == 3:
        sec = [(0.50, 0.08, 0), (1.12, 0, 0.0), (1.205, 0, 1.0)]
    hi, c = lod == 0, 0.010 if lod == 0 else 0
    for s in (-1, 1):
        rings = []
        for y, lift, t in sec:
            rings.append([(cx + (lx - cx) * t, s * y, cz + (lz - cz) * t + lift * min(max((cz - 1.02) / 0.26, 0), 1))
                          for (cx, cz), (lx, lz) in zip(crown, lip)])
        quads = C.grid(rings)
        ref = lambda q: (a + (q[0] - a) * 0.3, q[1] * 0.75, 0.55)
        m.skin(quads, ref)
        if lod < 3:                                                                              # dark underside
            inner = [[(a + (p[0] - a) * 0.97, p[1] - s * 0.007, 0.5 + (p[2] - 0.5) * 0.98) for p in q] for q in quads]
            o = len(m.f)
            m.skin(inner, ref, "atlas")
            for j in range(o, len(m.f)):
                m.f[j] = m.f[j][::-1]
        # side panel that closes the gap between the fender and the cab step
        xa, xz, y = a - 0.655, xb + COWL, s * 0.985
        panel = [(xa, y, 0.50), (xz, y, 0.50), (xz, y, 1.06), (xa, y, 1.06)]
        if xa - xz > 0.05:
            m.skin([panel], lambda q: (q[0], 0, q[2]))
            m.add([(p[0], p[1] - s * 0.01, p[2]) for p in panel], [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]], "black", closed=False)
            m.box(((xa + xz) / 2, s * 0.86, 1.065), (xa - xz, 0.27, 0.012), "alu", 0.003 if hi else 0)
        if lod == 3:
            continue
        y, z = s * 0.815, 1.045                                                                  # paired rectangular lamps
        m.box((x0 - 0.005, y, z), (0.05, 0.445, 0.225), "chrome", c)
        if lod == 2:
            m.box((x0 + 0.022, y, z + 0.012), (0.010, 0.380, 0.130), "lens")
        if lod < 2:
            m.box((x0 + 0.019, y, z + 0.012), (0.008, 0.400, 0.150), "black")
            for d in (-0.099, 0.099):
                m.box((x0 + 0.025, y + d, z + 0.012), (0.012, 0.178, 0.112), "lens", 0.005 if hi else 0)
            m.box((x0 + 0.021, y, z - 0.085), (0.012, 0.380, 0.026), "amber", 0.004 if hi else 0)
            m.box((x0 - 0.10, s * 0.80, 0.80), (0.16, 0.62, 0.02), "steel", 0.004 if hi else 0)
            m.box((a - 0.02, s * 1.10, 1.300), (0.085, 0.060, 0.085), "amber", c)                  # side turn signal
            m.box((a - 0.02, s * 1.10, 1.262), (0.095, 0.070, 0.030), "chrome")
        m.box((a - 0.67, s * 1.02, 0.34), (0.014, 0.40, 0.30), "rubber")                          # splash flap


# ---------------- cab fittings ----------------
def fittings(m, xb, lod):
    hi, c = lod == 0, 0.008 if lod == 0 else 0
    if lod < 2:
        for y in (-0.68, -0.14, 0.0, 0.14, 0.68):                                                # roof marker lamps
            x, z = xb + 1.10 - 0.10 * abs(y), 2.785 if abs(y) > 0.5 else 2.806
            m.box((x, y, z), (0.13, 0.085, 0.022), "chrome", 0.006 if hi else 0)
            m.box((x + 0.005, y, z + 0.028), (0.10, 0.072, 0.040), "amber", 0.014 if hi else 0)
        for s in (-1, 1):                                                                        # horns
            y, z, n = s * 0.42, 2.925, 14 if hi else 7
            m.cyl((xb + 0.16, y, z), (xb + 0.70, y, z), 0.022, n, "chrome", r1=0.036)
            m.cyl((xb + 0.70, y, z), (xb + 0.82, y, z), 0.036, n, "chrome", r1=0.080)
            for d in (0.24, 0.58):
                m.box((xb + d, y, 2.875), (0.05, 0.05, 0.09), "chrome")
    for s in (-1, 1):
        ys, yo, x = s * side_y(1.18), s * 1.345, xb + 1.19                                       # 113.0 in across the mirrors
        if lod < 2:
            for z in (2.62, 2.10):
                m.tube([(xb + 1.19, ys * 0.98, z), (x, s * 1.27, z), (x, yo, z - 0.015 if z > 2.3 else z + 0.015)], 0.013, 6 if hi else 4)
            m.tube([(x, yo, 2.115), (x, yo, 2.605)], 0.011, 6 if hi else 4)
            m.tube([(x, s * 1.26, 2.60), (xb + 1.17, ys, 2.16)], 0.010, 5 if hi else 3)
            m.box((x - 0.030, yo, 2.365), (0.010, 0.145, 0.375), "lens")
            m.cyl((x - 0.025, yo, 2.045), (x + 0.03, yo, 2.045), 0.085, 14 if hi else 8, "chrome", r1=0.045)
        m.box((x + 0.005, yo, 2.365), (0.065, 0.174, 0.410), "chrome", 0.022 if hi else 0)
        if lod < 2:
            m.box((xb + 0.47, s * (side_y(0.47) + 0.010), 1.475), (0.095, 0.028, 0.150), "chrome", c)   # latch
            m.box((xb + 0.47, s * (side_y(0.47) + 0.026), 1.475), (0.055, 0.010, 0.095), "black")
            m.tube([(xb + 0.31, s * 0.89, 1.36), (xb + 0.31, s * 0.96, 1.40), (xb + 0.31, s * 0.96, 2.42), (xb + 0.31, s * 0.89, 2.46)], 0.014, 7 if hi else 4)
            for z in (1.50, 1.90):
                m.cyl((xb + 1.222, s * 0.832, z - 0.05), (xb + 1.222, s * 0.832, z + 0.05), 0.013, 8 if hi else 5, "chrome")
            m.box((xb + 0.66, s * 0.875, 1.150), (1.06, 0.045, 0.105), "alu", c)                      # sill trim
            for i in range(3):
                P.marker(m, (xb + 0.40 + i * 0.30, s * 0.892, 1.150), lod, "amber", "y" if s > 0 else "-y")
        n = [28, 16, 8, 5][lod]                                                                  # air cleaner
        ax, ay, r = xb + 1.417, s * 1.02, 0.172
        if lod > 1:
            m.cyl((ax, ay, 1.34), (ax, ay, 2.03), r, n, "alu")
            continue
        m.cyl((ax, ay, 1.30), (ax, ay, 1.36), 0.12, n, "chrome", r1=r)
        m.cyl((ax, ay, 1.36), (ax, ay, 1.90), r, n, "chrome")
        m.cyl((ax, ay, 1.90), (ax, ay, 2.005), r - 0.010, n, "steel")                              # ribbed inlet
        m.cyl((ax, ay, 2.005), (ax, ay, 2.036), r + 0.006, n, "chrome", r1=r - 0.02)
        for z in (1.375, 1.565, 1.625, 1.895):
            m.cyl((ax, ay, z - 0.012), (ax, ay, z + 0.012), r + 0.005, n, "alu")
        duct = [(ax + 0.10, ay, 1.775), (ax + 0.185, ay, 1.775), (ax + 0.235, s * 0.94, 1.775), (ax + 0.235, s * 0.70, 1.775)]
        m.tube(smooth(duct, 4 if hi else 1), 0.098, 16 if hi else 7, "black")
        for z in (1.52, 1.90):
            m.box((ax, s * 0.83, z), (0.05, 0.10, 0.04), "steel")
        if hi:
            for i in range(4):
                m.cyl((ax, ay, 1.915 + i * 0.024), (ax, ay, 1.923 + i * 0.024), r - 0.004, n, "chrome")


# ---------------- sleepers ----------------
def roof_line(length, high):
    """Height of the sleeper roof at a distance t behind the back of the cab."""
    top = 132 * IN if high else 2.985
    front, reach = (2.90, 0.62) if high else (2.875, 0.55)

    def h(t):
        k = min(max(t / reach, 0), 1)
        return front + (top - 0.03 - front) * (math.sin(k * math.pi / 2) if high else k * k * (3 - 2 * k)) - 0.02 * max(0.0, t - reach)
    return h


def sleeper(m, xb, length, lod, high):
    x0, x1 = xb - 0.012, xb - length
    h = roof_line(length, high)
    k, na = [5, 3, 2, 1][lod], [6, 4, 2, 1][lod]
    rf, rr, rs = 0.10, 0.09, 0.17
    ends = [i / k * math.pi / 2 for i in range(k + 1)]
    stations = [(x0 - rf * (1 - math.cos(a)), rf * (1 - math.sin(a))) for a in ends]
    mid = [11, 7, 3, 2][lod]
    a0, a1 = x0 - rf, x1 + rr
    stations += [(a0 + (a1 - a0) * i / mid, 0.0) for i in range(1, mid)]
    stations += [(x1 + rr * (1 - math.sin(a)), rr * (1 - math.cos(a))) for a in ends]
    rings = []
    for x, d in stations:
        z1, w = h(x0 - x) - d, HWS - d
        half = [(w, z) for z in ([ZS0, 1.3, 1.6, 1.9, 2.2, 2.45, CAP] if lod < 2 else [ZS0, CAP])]
        half += [(w - rs + rs * math.cos(a), z1 - rs + rs * math.sin(a)) for a in [i / na * math.pi / 2 for i in range(na + 1)]]
        half += [(0.45, z1 + 0.02)] if lod < 3 else []
        rings.append([(x, y, z) for y, z in half] + [(x, 0.0, z1 + 0.03)] + [(x, -y, z) for y, z in reversed(half)])
    inside = lambda c: (min(max(c[0], x1 + 0.35), x0 - 0.35), max(min(c[1], 0.7), -0.7), min(max(c[2], 1.2), 2.6))
    m.skin(C.grid(rings), inside)
    n, caps = len(rings[0]) // 2, []
    for r in (rings[0], rings[-1]):
        foot = (r[0][0], 0.0, ZS0)
        caps += [r[:n + 1] + [foot], [foot] + r[n:]]
    m.skin(caps, lambda c: ((x0 + x1) / 2, c[1], c[2]))
    floor = [r[0] for r in rings] + [r[-1] for r in reversed(rings)]
    m.add(floor, [list(range(len(floor))), list(range(len(floor)))[::-1]], "black", closed=False)
    if lod == 3:
        return
    hi, c = lod == 0, 0.006 if lod == 0 else 0

    def pane(s, a, b, z0, z1, r, slope=0.0):
        """Side window: dark glass on a bright frame. The upper front corner can lean back by slope."""
        pts = []
        for cx, cz, q in ((b - r, z1 - r, 0), (a + r, z1 - r, 90), (a + r, z0 + r, 180), (b - r, z0 + r, 270)):
            pts += [(cx + r * math.cos(math.radians(q + i * 30)) - (slope if q == 0 else 0), s * (HWS + 0.004), cz + r * math.sin(math.radians(q + i * 30))) for i in range(4)]
        m.add(pts, [list(range(16)) if s < 0 else list(range(16))[::-1]], "black", closed=False)
        o = len(m.f) - 1                                                                         # face it outward
        p, q, t = (m.v[i] for i in m.f[o][:3])
        if (q - p).cross(t - p).y * s < 0:
            m.f[o], m.uv[o] = m.f[o][::-1], m.uv[o][::-1]
        if lod < 2:
            m.tube(pts + pts[:1], 0.009, 5 if hi else 3, "steel")

    a, b = x1 + 0.17, x1 + 0.17 + (0.66 if length > 1.4 else 0.58)                               # access door
    for s in (-1, 1):
        pane(s, a + 0.10, b - 0.10, 2.06, 2.50, 0.05)
        if high:
            pane(s, x1 + 0.14, x1 + 0.86, 2.86, 3.11, 0.06, 0.10)
    if high:                                                                                     # raised front windows
        steps = 6 if hi else 3
        for s in (-1, 1):
            z = lambda x, y: h(x0 - x) + 0.034 - 0.01 * abs(y) / 0.45
            strips = []
            for i in range(steps + 1):
                x = x0 - 0.13 - 0.30 * i / steps
                strips.append([(x, s * y, z(x, y)) for y in (0.045, 0.45, 0.80 - 0.10 * i / steps)])
            v = [p for r in strips for p in r]
            f = [[i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3] for i in range(steps) for j in (0, 1)]
            m.add(v, [q if s > 0 else q[::-1] for q in f], "black", closed=False)
            p, q, t = (m.v[i] for i in m.f[-1][:3])
            if (q - p).cross(t - p).z < 0:
                for i in range(len(m.f) - len(f), len(m.f)):
                    m.f[i], m.uv[i] = m.f[i][::-1], m.uv[i][::-1]
    if lod > 1:
        return
    if high:
        for y in (-0.66, -0.15, 0.0, 0.15, 0.66):
            x = x0 - 0.52
            m.box((x, y, h(x0 - x) + 0.045), (0.10, 0.075, 0.045), "amber", 0.012 if hi else 0)
    for s in (-1, 1):
        y, r = s * (HWS + 0.002), 0.08
        for z0, z1 in ((1.86, 2.60), (1.16, 1.76)):                                               # door above, luggage door below
            pts = []
            for cx, cz, q in ((b - r, z1 - r, 0), (a + r, z1 - r, 90), (a + r, z0 + r, 180), (b - r, z0 + r, 270)):
                pts += [(cx + r * math.cos(math.radians(q + i * 30)), y, cz + r * math.sin(math.radians(q + i * 30))) for i in range(4)]
            m.tube(pts + pts[:1], 0.009, 5 if hi else 3, "black")
        m.box((a + 0.10, s * (HWS + 0.012), 1.46), (0.095, 0.03, 0.150), "chrome", c)
        if hi:
            m.box((a + 0.10, s * (HWS + 0.027), 1.46), (0.055, 0.010, 0.095), "black")
        m.box((xb - 0.13 + (x1 - xb + 0.24) / 2, s * (HWS + 0.004), 1.075), (length - 0.20, 0.014, 0.085), "alu", 0.004 if hi else 0)
        for i in range(4):
            P.marker(m, (x1 + 0.20 + i * 0.30, s * (HWS + 0.008), 1.075), lod, "amber", "y" if s > 0 else "-y")
    m.box((x1 - 0.004, 0, 2.30), (0.02, 0.73, 0.45), "black", c)                                  # rear window, 28.7 x 17.7 in


def build(lod=0, style="standard"):
    st = STYLES[style]
    xb, nose = -st["bbc"], st["nose"]
    body, chas, lines, wheels = C.Body("cab_body", xb, "cabw900", V_HI), Mesh("chassis"), Mesh("air_lines"), []
    cab(body, xb, lod)
    C.visor(body, xb, lod, row=[(1.17, 0.835), (1.24, 0.825), (1.30, WY), (1.42, 0.50), (1.475, 0.25), (1.503, 0.0)], zs=(2.735, 2.70, 2.635), pt=cab_pt)
    if st["sleeper"]:
        sleeper(body, xb, st["sleeper"], lod, st["high"])
    elif lod < 2:                        # factory: 37.0 x 17.7 in, 51.2 in above the frame bottom
        body.box((xb - 0.004, 0, 0.765 + (51.2 + 17.7 / 2) * IN), (0.02, 37 * IN, 17.7 * IN), "black", 0.006 if lod == 0 else 0)
    fittings(body, xb, lod)
    hood(body, xb, lod, nose)
    grille(body, lod, nose)
    fenders(body, xb, lod, -st["axle"], nose)
    n0 = len(body.v)
    C.bumper(body, lod, rise=0.0)
    for v in body.v[n0:]:                # 0.29 to 0.75 m above the ground
        v.z = 0.294 + (v.z - 0.36) * 1.034
        v.y *= 0.992
        if abs(v.y) > 1.05 and v.x < -0.05:                                # short return at the ends
            v.x = -0.05 + (v.x + 0.05) * 0.25
    n0 = len(body.v)
    C.interior(body, xb, lod)
    for v in body.v[n0:]:
        v.z += 0.06
        v.x += 0.06
    rears, fw_x, end = C.chassis(chas, lines, st, lod)
    P.axle_set(wheels, "steer", -st["axle"], lod, False, 1.05)
    for i, x in enumerate(rears):
        P.axle_set(wheels, f"drive{i + 1}", x, lod, True, 1.113)      # 98.5 in over the tyres
    back = xb - st["sleeper"]
    info = {"fifth_wheel_x": fw_x, "coupling_z": C.COUPLING_Z, "wheelbase_m": st["wb"], "cab_back_x": back, "frame_end_x": end,
            "axles_x": [-st["axle"]] + rears, "tandem": True, "cab": "day" if style == "daycab" else "sleeper",
            "bbc_m": round(st["bbc"], 3), "sleeper_m": round(st["sleeper"], 3), "air_socket": [back - 0.055, 0, 1.62]}
    return [body, chas] + ([lines] if lod == 0 else []) + wheels, info
