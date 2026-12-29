"""Mack Super-Liner II (RW600/RW700), 1985-93. Sources and confidence: research/trucks/mack-super-liner.md.

Shares the 359's coordinate system (x = 0 at the bumper face, c = distance ahead of the back of
the cab) and its chassis. The cab, hood, grille, fenders, bumper and sleepers are its own.
"""
import math
from mathutils import Vector
from .geo import Mesh, smooth
from . import parts as P
from . import truck359 as C

IN = 0.0254
AXLE, BBC, GAP = 0.72, 2.92, 0.30       # bumper to axle, bumper to back of cab, cab to full-width sleeper
_COMMON = dict(bbc=BBC, axle=AXLE, stack=3.62, turnout=True, tail=0.77, stack_c=-0.155, step=(1.07, 0.36), tank_gap=-0.84)
STYLES = {  # sleeper length includes the narrow neck behind the cab, where the stacks stand
    "standard": dict(sleeper=1.605, high=False, wb=6.10, tank=1.58, cleaners=True, **_COMMON),
    "high": dict(sleeper=1.605, high=True, wb=6.10, tank=1.58, cleaners=True, **{**_COMMON, "stack": 3.80}),
    "daycab": dict(sleeper=0.0, high=False, wb=5.05, tank=1.30, cleaners=False, **_COMMON),
}
HWS = 1.11                              # sleeper half width
Z0, BELT, ZG, ZE, ZROOF = 1.14, 1.955, 2.025, 2.59, 2.70   # cab lower edge, beltline, foot of the glass, roof edge, roof
WIN_C, WIN_TOP = (0.256, 0.878), 2.53   # door glass
COWL = 1.27                             # hood rear edge
ZS0, CAP, ZHIGH = 1.14, 2.77, 3.50      # sleeper lower edge, flat roof, high roof
# paint layout, read by tex.py
C_MIN, C_MAX, V_LO, V_HI = C.C_MIN, C.C_MAX, C.V_LO, 3.65
DOOR, DOOR_Z = (0.08, 0.97), (1.20, 2.575)
WHEEL_C = BBC - AXLE
WEDGE_TOP = 2.62
PAINT_DZ, DOOR_TEXT_C = 0.13, 0.53
NAME = (-0.95, 2.655, 0.92, 0.11)
RIVET_COLS = (-0.335, -1.565)
RIVETS = ((1.175, -1.57, -0.33), (2.735, -1.57, -0.33))


# ---------------- cab ----------------
def side_y(c):
    return 0.895 - 0.02 * c


FRONT = [(1.02, 0.805), (1.06, 0.76), (1.13, 0.64), (1.19, 0.46), (1.225, 0.24), (1.24, 0.016), (1.24, 0.0)]   # windshield curve
BELOW = [(1.215, 0.872), (1.25, 0.855), (1.268, 0.78), (1.27, 0.46), (1.27, 0.24), (1.27, 0.04), (1.27, 0.0)]   # cowl under it


def outline(lod):
    """Half outline as pairs: position at the glass, position below the beltline."""
    n = [4, 3, 2, 1][lod]
    pts = [(0.0, 0.0), (0.0, 0.45)]
    pts += [(0.07 - 0.07 * math.cos(a), side_y(0) - 0.07 + 0.07 * math.sin(a)) for a in [i / n * math.pi / 2 for i in range(n + 1)]]
    pts += [(c, side_y(c)) for c in ([0.14, 0.256, 0.31, 0.53, 0.76, 0.825, 0.878, 0.97] if lod < 2 else [0.256, 0.878])]
    pairs = [(p, p) for p in pts] + [((1.003, 0.848), (1.12, 0.873))]
    keep = range(7) if lod < 2 else (0, 2, 5, 6)
    return pairs + [(FRONT[i], BELOW[i]) for i in keep]


def cab_pt(xb, pair, z, inset=0.0):
    (cu, yu), (cl, yl) = pair
    t = min(max((z - BELT) / (ZG - BELT), 0), 1)
    c, y = cl + (cu - cl) * t, yl + (yu - yl) * t
    c -= max(0.0, z - ZG) * 0.21 * min(max((cu - 0.80) / 0.25, 0), 1)
    y *= 1 - 0.05 * max(0.0, z - BELT) / 0.7
    k = max(0.0, 1 - inset / 0.8)
    return (xb + 0.58 + (c - 0.58) * k, y * k, z)


def pt(xb, c, y, z):
    return cab_pt(xb, ((c, y), (c, y)), z)


def cab(m, xb, lod):
    half = outline(lod)
    flip = lambda p: (p[0], -p[1])
    ring = half + [(flip(a), flip(b)) for a, b in reversed(half[1:-1])]
    n, near = len(ring), lambda a, b: abs(a - b) < 1e-6
    zs = [Z0, 1.35, 1.60, 1.80, BELT, ZG, 2.08, 2.28, 2.47, WIN_TOP, ZE] if lod < 2 else [Z0, BELT, ZG, WIN_TOP, ZE]
    k = [5, 4, 2, 1][lod]
    levels = [(z, 0.0) for z in zs]
    levels += [(ZE + (ZROOF - 0.012 - ZE) * math.sin(a), 0.13 * (1 - math.cos(a))) for a in [i / k * math.pi / 2 for i in range(1, k + 1)]]
    levels += [(ZROOF - 0.004, 0.34), (ZROOF, 0.58)]
    paint, glass = [], []
    for (z0, i0), (z1, i1) in zip(levels, levels[1:]):
        for i in range(n):
            a, b = ring[i], ring[(i + 1) % n]
            q = [cab_pt(xb, a, z0, i0), cab_pt(xb, b, z0, i0), cab_pt(xb, b, z1, i1), cab_pt(xb, a, z1, i1)]
            (ca, ya), (cb, yb) = a[0], b[0]
            lo, hi, ym = min(ca, cb), max(ca, cb), max(abs(ya), abs(yb))
            pane = z0 > ZG - 1e-6 and z1 < ZE + 1e-6
            front = pane and lo > 1.019 and ym > 0.03
            side = pane and lo > WIN_C[0] - 1e-6 and hi < WIN_C[1] + 1e-6 and z1 < WIN_TOP + 1e-6
            if not (front or side):
                paint.append(q)
                continue
            corner = None                                                    # round the corners of the pane
            if lod < 2:
                low, high = near(z0, ZG), near(z1, ZE if front else WIN_TOP)
                if front and near(max(abs(ya), abs(yb)), FRONT[0][1]):
                    out = 0 if abs(ya) > abs(yb) else 1
                elif side and (near(lo, WIN_C[0]) or near(hi, WIN_C[1])):
                    out = 0 if near(ca, WIN_C[0]) or near(ca, WIN_C[1]) else 1
                else:
                    low = high = False
                if low or high:
                    corner = out if low else 3 - out
            s = 1 if ya + yb > 0 else -1
            depth = lambda p: (p[0] - 0.016, p[1], p[2]) if front else (p[0], p[1] - s * 0.016, p[2])
            if corner is None:
                glass.append([depth(p) for p in q])
            else:
                paint.append([q[(corner - 1) % 4], q[corner], q[(corner + 1) % 4]])
                glass.append([depth(q[(corner + j) % 4]) for j in (1, 2, 3)])
    inside = lambda c: (xb + 0.58, 0, min(max(c[2], 1.3), 2.5))
    m.skin(paint, inside)
    m.skin([[cab_pt(xb, p, ZROOF, 0.58) for p in ring]], inside)
    m.skin(glass, inside, "glass" if lod < 2 else "atlas")
    m.add([cab_pt(xb, p, 1.22) for p in ring], [list(range(n))[::-1], list(range(n))], "black", closed=False)
    if lod < 3:
        brow(m, xb, lod)
    if lod < 2:
        m.tube([pt(xb, 1.243, 0, z) for z in (ZG, 2.3, ZE)], 0.020, 6, "black")                 # centre strip
    if lod:
        return
    for s in (-1, 1):
        run = [(*FRONT[0], 2.08), (*FRONT[1], ZG)] + [(*p, ZG) for p in FRONT[2:]]
        up = [(*p, ZE) for p in reversed(FRONT[2:])] + [(*FRONT[1], ZE), (*FRONT[0], WIN_TOP)]
        for r in (run, up, [up[-1], run[0]]):
            m.tube([pt(xb, c, s * y, z) for c, y, z in r], 0.015, 6, "black")
        (a, b), t = WIN_C, WIN_TOP
        loop = [(0.31, ZG), (0.825, ZG), (b, 2.08), (b, 2.47), (0.825, t), (0.31, t), (a, 2.47), (a, 2.08), (0.31, ZG)]
        m.tube([pt(xb, c, s * side_y(c), z) for c, z in loop], 0.014, 6, "black")
        m.tube([pt(xb, 0.76, s * side_y(0.76), z) for z in (ZG, t)], 0.011, 6, "black")          # vent window bar
        r, (a, b), (e, f), pts = 0.07, DOOR, DOOR_Z, []
        for cx, cz, q in ((b - r, f - r, 0), (a + r, f - r, 90), (a + r, e + r, 180), (b - r, e + r, 270)):
            pts += [(cx + r * math.cos(math.radians(q + i * 30)), cz + r * math.sin(math.radians(q + i * 30))) for i in range(4)]
        m.tube([pt(xb, c, s * (side_y(c) + 0.001), z) for c, z in pts + pts[:1]], 0.007, 5, "black")
        for y0, y1 in ((0.50, 0.10),):                                                           # wipers parked along the foot of the glass
            m.tube([pt(xb, 1.275, s * y0, 2.03), pt(xb, 1.265, s * 0.30, 2.085)], 0.007, 5, "steel")
            m.tube([pt(xb, 1.215, s * 0.52, 2.075), pt(xb, 1.262, s * y1, 2.095)], 0.009, 5, "black")


def brow(m, xb, lod):
    """Painted peak moulded into the front edge of the roof."""
    row = [(0.90, 0.872), (0.99, 0.855), (1.04, 0.80), (1.08, 0.75), (1.14, 0.64), (1.20, 0.46), (1.235, 0.24), (1.25, 0.0)]
    row = row if lod < 2 else [row[i] for i in (0, 2, 4, 7)]
    prof = [(2.672, -0.05), (2.664, 0.07), (2.640, 0.148), (2.620, 0.150), (2.598, -0.01)]
    rows = row + [(c, -y) for c, y in reversed(row[:-1])]
    rings = []
    for z, out in prof:
        ring = []
        for c, y in rows:
            f = min(max((c - 0.88) / 0.22, 0.08), 1)
            p = pt(xb, c, y, 2.60)
            g = min(max((c - 0.88) / 0.12, 0.0), 1)                                # runs out flush at the door pillar
            ring.append((p[0] + out * f, p[1] * (1 + max(out, 0) * 0.14 * g) * (1 - 0.03 * (1 - g)), 2.61 + (z - 2.61) * (0.15 + 0.85 * g)))
        rings.append(ring)
    m.skin(C.grid(rings), lambda q: (q[0] - 0.06, q[1] * 0.97, 2.628))


# ---------------- hood, grille, fenders, bumper ----------------
def hood_section(t, k, d=0.0, foot=0.95):
    """Half section (y, z) from the foot of the side to the centre; d pulls the outline in towards the grille."""
    w, zt, r = 0.756 + 0.112 * t - d, 1.928 + 0.040 * t - d * 0.4, 0.075
    out = [(w, z) for z in (foot, (foot + 1.45) / 2, 1.45, 1.65)] + [(w, zt - r)]
    out += [(w - r + r * math.cos(a), zt - r + r * math.sin(a)) for a in [j / k * 1.45 for j in range(1, k + 1)]]
    return out + [(w * 0.62, zt + 0.010), (0.0, zt + 0.014)]


def hood(m, xb, lod):
    xf, xr = -0.075, xb + COWL + 0.004
    nx, k = [9, 6, 3, 1][lod], [5, 3, 2, 1][lod]
    st = [(xf, 0.0, 0.10), (xf - 0.004, 0.0, 0.035), (xf - 0.018, 0.0, 0.010), (xf - 0.045, 0.0, 0.0)] if lod < 2 else [(xf, 0.0, 0.10), (xf - 0.02, 0.0, 0.0)]
    a = st[-1][0]
    st += [(a + (xr - a) * i / nx, i / nx, 0.0) for i in range(1, nx + 1)]
    rings = []
    for x, t, d in st:
        half = hood_section(t, k, d, 1.27 if -1.42 < x < -0.20 else 0.95)               # open above the wheel
        rings.append([(x, y, z) for y, z in half] + [(x, -y, z) for y, z in reversed(half[:-1])])
    quads = C.grid(rings)
    ref = lambda c: (c[0] - (0.5 if c[0] > xf - 0.03 else 0), 0, 1.3)
    m.skin(quads, ref)
    m.box(((xf + xr) / 2 - 0.05, 0, 1.12), (abs(xr - xf) - 0.25, 0.90, 1.02), "black")            # engine mass blocks the view through
    if lod > 1:
        return
    hi, c = lod == 0, 0.006 if lod == 0 else 0
    m.tube([(xr - 0.004, y, z) for _, y, z in rings[-1]], 0.012, 5 if hi else 3, "black")         # cowl seal
    for s in (-1, 1):                                                                             # blank name bars, hood latch
        m.box((-0.62, s * 0.803, 1.80), (0.20, 0.016, 0.050), "chrome", c)
        n = 16 if hi else 8
        for rr, dy, sw in ((1.0, 0.014, "chrome"), (0.80, 0.018, "black")):
            y = 0.756 + 0.112 * (0.25 - 0.12) / (abs(xr) - 0.12)
            pts = [(-0.25 + 0.075 * rr * math.cos(i * math.tau / n), s * (y + dy), 1.79 + (0.045 * math.sin(i * math.tau / n) + 0.020 * math.cos(i * math.tau / n)) * rr) for i in range(n)]
            m.add(pts, [list(range(n))[::-1] if s > 0 else list(range(n))], sw, closed=False)
        m.box((xr - 0.02, s * 0.893, 1.86), (0.21, 0.018, 0.028), "chrome", c)
        m.box((xr + 0.05, s * 0.880, 1.30), (0.05, 0.03, 0.15), "rubber", c)


def grille(m, lod):
    hi, n = lod == 0, [6, 4, 2, 1][lod]
    f = -0.030
    rings = [C.rounded(0.652, 0.958, 1.955, 0.045, n, x, 0.012, 0.012) for x in (f - 0.13, f - 0.016)]
    rings += [C.rounded(0.638, 0.972, 1.941, 0.036, n, f, 0.010, 0.012), C.rounded(0.592, 1.032, 1.760, 0.012, n, f, 0.012),
              C.rounded(0.584, 1.040, 1.752, 0.010, n, f - 0.050, 0.010)]
    k = len(rings[0])
    v = [p for r in rings for p in r]
    m.add(v, [[a * k + i, a * k + (i + 1) % k, (a + 1) * k + (i + 1) % k, (a + 1) * k + i] for a in range(len(rings) - 1) for i in range(k)], "chrome", closed=False)
    m.add(rings[-1], [list(range(k))], "black", closed=False)
    z0, z1 = 1.045, 1.747
    if lod < 3:                                                                                  # close-set level bars
        rows = [33, 17, 8][lod]
        for i in range(rows):
            m.box((f - 0.026, 0, z0 + (i + 0.5) * (z1 - z0) / rows), (0.030, 1.172, 0.011 if lod < 2 else 0.035), "steel" if lod else "alu", 0)
    if lod < 2:
        for y in (-0.39, 0.0, 0.39) if not hi else [(i - 7) * 0.078 for i in range(15)]:
            m.box((f - 0.034, y, (z0 + z1) / 2), (0.022, 0.006, z1 - z0), "steel")
        c = 0.006 if hi else 0
        m.box((f + 0.004, 0, 1.850), (0.012, 0.44, 0.070), "black", c)                            # name plate, no logo artwork
        m.box((f + 0.008, 0, 1.850), (0.012, 0.41, 0.046), "chrome", c)
        m.box((f - 0.050, 0, 1.985), (0.09, 0.045, 0.050), "chrome", 0.014 if hi else 0)          # plain hood ornament
        m.cyl((f - 0.055, 0, 1.99), (f - 0.035, 0, 2.05), 0.020, 8 if hi else 5, "chrome", r1=0.012)
    if hi:
        for s in (-1, 1):
            for i in range(5):
                m.cyl((f - 0.002, s * 0.616, 1.08 + i * 0.16), (f + 0.004, s * 0.616, 1.08 + i * 0.16), 0.007, 6, "steel")


CROWN = [(0.115, 0.944), (0.140, 1.08), (0.172, 1.22), (0.200, 1.34), (0.250, 1.43), (0.345, 1.480), (0.50, 1.490),
         (0.98, 1.490), (1.11, 1.470), (1.25, 1.370), (1.40, 1.170), (1.51, 0.950), (1.565, 0.740)]
LIP = [(0.178, 0.944), (0.215, 1.00), (0.265, 1.06), (0.320, 1.12), (0.370, 1.165), (0.430, 1.200), (0.52, 1.215),
       (0.93, 1.215), (1.01, 1.200), (1.09, 1.130), (1.20, 0.980), (1.30, 0.820), (1.345, 0.740)]


def face_x(z):
    """x of the front of the fender at height z."""
    for (a, za), (b, zb) in zip(CROWN, CROWN[1:]):
        if za <= z <= zb:
            return -(a + (b - a) * (z - za) / (zb - za))
    return -CROWN[0][0]


def fenders(m, lod):
    crown, lip = ([(-x, z) for x, z in p] for p in (CROWN, LIP))
    if lod == 3:
        crown, lip = ([p[i] for i in (0, 4, 7, 9, 12)] for p in (crown, lip))
    elif lod < 2:
        crown, lip = ([tuple(q)[0::2] for q in smooth([(x, 0, z) for x, z in p], 3 - lod)] for p in (crown, lip))
    # (y, lift where it meets the hood, blend towards the wheel opening)
    sec = [(0.74, 0.030, 0), (0.80, 0.012, 0), (0.88, 0, 0), (1.06, 0, 0), (1.14, 0, 0.02), (1.180, 0, 0.09), (1.200, 0, 0.22), (1.207, 0, 0.85), (1.215, 0, 1.0)]
    if lod >= 2:
        sec = [(0.74, 0.02, 0), (1.14, 0, 0.02), (1.200, 0, 0.18), (1.210, 0, 1.0)]
    if lod == 3:
        sec = [(0.74, 0, 0), (1.200, 0, 0.05), (1.210, 0, 1.0)]
    hi, c = lod == 0, 0.010 if lod == 0 else 0
    for s in (-1, 1):
        rings = [[(cx + (lx - cx) * t, s * y, cz + (lz - cz) * t + lift * min(max((cz - 1.2) / 0.25, 0), 1))
                  for (cx, cz), (lx, lz) in zip(crown, lip)] for y, lift, t in sec]
        quads = C.grid(rings)
        ref = lambda q: (-0.75 + (q[0] + 0.75) * 0.3, q[1] * 0.75, 0.75)
        m.skin(quads, ref)
        if lod == 3:
            continue
        inner = [[(-0.75 + (p[0] + 0.75) * 0.97, p[1] - s * 0.007, 0.5 + (p[2] - 0.5) * 0.98) for p in q] for q in quads]
        o = len(m.f)
        m.skin(inner, ref, "atlas")                                                              # dark underside
        for j in range(o, len(m.f)):
            m.f[j] = m.f[j][::-1]
        y, z = s * 0.950, 1.315
        x = face_x(z)
        m.box((x - 0.020, y, z), (0.085, 0.365, 0.180), "chrome", c)                              # paired rectangular lamps
        if lod == 2:
            m.box((x + 0.022, y, z), (0.010, 0.32, 0.12), "lens")
        else:
            m.box((x + 0.019, y, z), (0.010, 0.340, 0.150), "black")
            for d in (-0.083, 0.083):
                m.box((x + 0.026, y + d, z), (0.012, 0.155, 0.110), "lens", 0.005 if hi else 0)
            m.box((-0.52, s * 1.06, 1.515), (0.05, 0.05, 0.06), "chrome", 0.006 if hi else 0)       # turn signal on the crown
            n = 14 if hi else 8
            m.cyl((-0.550, s * 1.06, 1.585), (-0.490, s * 1.06, 1.585), 0.055, n, "chrome")
            for a, b in ((-0.490, -0.470), (-0.550, -0.570)):
                m.cyl((a, s * 1.06, 1.585), (b, s * 1.06, 1.585), 0.050, n, "amber", r1=0.036)
            m.box((-0.52, s * 1.207, 1.400), (0.110, 0.022, 0.034), "amber", 0.008 if hi else 0)
        m.box((-1.40, s * 0.98, 0.52), (0.014, 0.42, 0.46), "rubber")                             # splash flap
        m.box((-1.45, s * 0.90, 0.86), (0.10, 0.30, 0.05), "frame")


def bumper(m, lod):
    """Bright channel bumper: level top, lower edge rising towards the ends."""
    top = 0.925
    lo = lambda y: 0.395 + 0.14 * min(max((abs(y) - 0.74) / 0.46, 0), 1)
    n = [4, 2, 1, 1][lod]
    half = [(0.0, 0.0), (0.0, 0.40), (0.0, 0.74), (0.0, 0.80), (0.0, 1.03), (0.0, 1.075)] if lod < 2 else [(0.0, 0.0), (0.0, 0.74), (0.0, 1.075)]
    half += [(-0.14 + 0.14 * math.cos(a), 1.08 + 0.14 * math.sin(a)) for a in [i / n * math.pi / 2 for i in range(1, n + 1)]] + [(-0.26, 1.22)]
    row = [(x, -y) for x, y in reversed(half[1:])] + half
    k = len(row)
    prof = [(-0.07, 0, 0.010), (-0.012, 0, 0.0), (0.0, 0, 0.014), (0.0, 1, -0.014), (-0.012, 1, 0.0), (-0.07, 1, 0.0)]
    if lod == 3:
        prof = [prof[1], prof[4]]
    rings = []
    for d, up, e in prof:
        ring = []
        for x, y in row:
            in_y = max(abs(y) - 1.08, 0) / 0.14
            ring.append((x + d * (1 - in_y), y + d * in_y * (1 if y > 0 else -1), (top if up else lo(y)) + e))
        rings.append(ring)
    v = [p for r in rings for p in r]
    f = [[a * k + i, a * k + i + 1, (a + 1) * k + i + 1, (a + 1) * k + i] for a in range(len(prof) - 1) for i in range(k - 1)]
    m.add(v, f, "chrome", closed=False)
    m.add([(x - 0.010, y * 0.99, z) for x, y, z in v], [q[::-1] for q in f], "frame", closed=False)
    m.box((-0.16, 0, 0.72), (0.2, 0.95, 0.22), "frame")
    if lod > 1:
        return
    hi, c = lod == 0, 0.004 if lod == 0 else 0
    for s in (-1, 1):
        m.box((0.0, s * 0.62, 0.80), (0.012, 0.20, 0.095), "black", c)                            # tow hook openings
        m.tube([(-0.05, s * 0.66, 0.80), (0.012, s * 0.66, 0.80), (0.020, s * 0.60, 0.80), (0.005, s * 0.57, 0.80)], 0.014, 6 if hi else 4, "steel")
        if hi:
            for y, z in ((0.44, 0.52), (0.44, 0.86), (0.90, 0.60)):
                m.cyl((-0.002, s * y, z), (0.007, s * y, z), 0.014, 8, "steel")
    m.box((0.002, 0, 0.800), (0.010, 0.305, 0.152), "white")
    m.box((0.001, 0, 0.560), (0.010, 0.300, 0.070), "black", c)


# ---------------- cab fittings ----------------
def fittings(m, xb, lod, cleaners):
    hi, c = lod == 0, 0.008 if lod == 0 else 0
    if lod < 2:
        for y in (-0.63, -0.19, 0.0, 0.19, 0.63):                                                # roof marker lamps
            x, z, n = xb + (0.93 if abs(y) > 0.5 else 1.02), 2.735, 10 if hi else 6
            m.cyl((x - 0.15, y, z), (x, y, z + 0.004), 0.014, n, "chrome", r1=0.044)
            m.cyl((x, y, z + 0.004), (x + 0.045, y, z + 0.004), 0.040, n, "amber", r1=0.024)
            m.box((x - 0.03, y, 2.708), (0.06, 0.03, 0.05), "chrome")
        for s in (-1, 1):                                                                        # horns
            y, z, n = s * 0.42, 2.795, 14 if hi else 7
            m.cyl((xb + 0.40, y, z), (xb + 0.82, y, z), 0.020, n, "chrome", r1=0.034)
            m.cyl((xb + 0.82, y, z), (xb + 0.93, y, z), 0.034, n, "chrome", r1=0.075)
            for d in (0.46, 0.74):
                m.box((xb + d, y, 2.745), (0.04, 0.04, 0.10), "chrome")
    for s in (-1, 1):
        ys, yo, x = s * side_y(0.8), s * 1.165, xb + 0.72
        if lod < 2:
            for z in (2.545, 2.105):                                                              # tripod mirror arms
                m.tube([(xb + 0.93, ys * 0.965, 2.56 if z > 2.3 else 2.0), (x, yo, z)], 0.012, 6 if hi else 4)
            m.tube([(xb + 0.55, ys * 0.99, 1.99), (x, yo, 2.105)], 0.010, 5 if hi else 3)
            m.tube([(x, yo, 2.105), (x, yo, 2.545)], 0.011, 6 if hi else 4)
            m.box((x - 0.031, yo, 2.325), (0.010, 0.150, 0.375), "lens")
            m.cyl((x - 0.025, yo, 2.035), (x + 0.03, yo, 2.035), 0.080, 14 if hi else 8, "chrome", r1=0.045)
        m.box((x + 0.005, yo, 2.325), (0.065, 0.178, 0.410), "chrome", 0.022 if hi else 0)
        if lod < 2:
            m.box((xb + 0.30, s * (side_y(0.3) + 0.012), 1.850), (0.170, 0.026, 0.034), "chrome", c)    # door handle
            m.box((xb + 0.24, s * (side_y(0.3) + 0.008), 1.815), (0.045, 0.018, 0.050), "chrome", 0.005 if hi else 0)
            for z in (1.42, 1.80):
                m.cyl((xb + 0.985, s * 0.880, z - 0.05), (xb + 0.985, s * 0.880, z + 0.05), 0.013, 8 if hi else 5, "chrome")
            m.box((xb + 0.60, s * 0.872, 1.105), (1.16, 0.045, 0.060), "alu", c)                   # sill trim
            m.tube([(xb + 0.03, s * 0.86, 1.36), (xb + 0.03, s * 0.945, 1.40), (xb + 0.03, s * 0.945, 2.32), (xb + 0.03, s * 0.84, 2.36)], 0.014, 7 if hi else 4)
        n = [28, 16, 8, 5][lod]
        m.cyl((xb + 1.36, s * 0.98, 0.56), (xb + 0.86, s * 0.98, 0.56), 0.115, n, "alu")           # air tank under the battery box
        if lod < 2:
            m.cyl((xb + 1.36, s * 0.98, 0.56), (xb + 1.40, s * 0.98, 0.56), 0.115, n, "alu", r1=0.06)
        if not cleaners:
            continue
        ax, ay, r = xb + 1.30, s * 1.085, 0.180
        if lod > 1:
            m.cyl((ax, ay, 1.42), (ax, ay, 2.03), r, n, "alu")
            continue
        m.cyl((ax, ay, 1.37), (ax, ay, 1.43), 0.11, n, "chrome", r1=r)
        m.cyl((ax, ay, 1.43), (ax, ay, 1.94), r, n, "alu")
        m.cyl((ax, ay, 1.94), (ax, ay, 1.985), r - 0.030, n, "black")
        m.cyl((ax, ay, 1.985), (ax, ay, 2.005), r + 0.016, n, "chrome")
        m.cyl((ax, ay, 2.005), (ax, ay, 2.045), r + 0.016, n, "chrome", r1=r - 0.05)
        for z in (1.46, 1.58, 1.91):
            m.cyl((ax, ay, z - 0.013), (ax, ay, z + 0.013), r + 0.005, n, "chrome")
        duct = [(ax + 0.08, ay, 1.79), (ax + 0.20, ay, 1.79), (ax + 0.275, s * 1.0, 1.79), (ax + 0.285, s * 0.80, 1.79)]
        m.tube(smooth(duct, 4 if hi else 1), 0.080, 16 if hi else 7, "black")
        m.cyl((ax + 0.170, ay, 1.79), (ax + 0.190, ay, 1.79), 0.087, 16 if hi else 7, "chrome")
        for z in (1.50, 1.88):
            m.box((ax - 0.05, s * 0.90, z), (0.05, 0.12, 0.04), "steel")


# ---------------- sleepers ----------------
def sleeper(m, xb, length, lod, high):
    x0, x1 = xb - GAP, xb - length
    k, na = [4, 3, 1, 1][lod], [5, 3, 2, 1][lod]
    r, rs = 0.055, 0.065
    ends = [i / k * math.pi / 2 for i in range(k + 1)]

    def top(x):                                                                                  # a raised front leans back
        t = x0 - x
        return CAP if not high else CAP + (ZHIGH - CAP) * min(max((t - 0.02) / 0.235, 0), 1)
    stations = [(x0 - r * (1 - math.cos(a)), r * (1 - math.sin(a))) for a in ends]
    if high:
        stations += [(x0 - 0.02 - 0.235 * i / 3, 0.0) for i in range(1, 4)] if lod < 2 else [(x0 - 0.255, 0.0)]
    a0, a1, mid = stations[-1][0], x1 + r, [6, 4, 2, 1][lod]
    stations += [(a0 + (a1 - a0) * i / mid, 0.0) for i in range(1, mid)]
    stations += [(x1 + r * (1 - math.sin(a)), r * (1 - math.cos(a))) for a in ends]
    rings = []
    for x, d in stations:
        z1, w = top(x) - d, HWS - d
        half = [(w, z) for z in ([ZS0, 1.45, 1.80, 2.15, 2.45] if lod < 2 else [ZS0])]
        half += [(w - rs + rs * math.cos(a), z1 - rs + rs * math.sin(a)) for a in [i / na * math.pi / 2 for i in range(na + 1)]]
        half += [(0.50, z1 + 0.006)] if lod < 3 else []
        rings.append([(x, y, z) for y, z in half] + [(x, 0.0, z1 + 0.010)] + [(x, -y, z) for y, z in reversed(half)])
    inside = lambda c: (min(max(c[0], x1 + 0.35), x0 - 0.45), max(min(c[1], 0.7), -0.7), min(max(c[2], 1.4), 2.4))
    m.skin(C.grid(rings), inside)
    n, caps = len(rings[0]) // 2, []
    for q in (rings[0], rings[-1]):
        foot = (q[0][0], 0.0, ZS0)
        caps += [q[:n + 1] + [foot], [foot] + q[n:]]
    m.skin(caps, lambda c: ((x0 + x1) / 2, c[1], c[2]))
    floor = [q[0] for q in rings] + [q[-1] for q in reversed(rings)]
    m.add(floor, [list(range(len(floor))), list(range(len(floor)))[::-1]], "black", closed=False)
    neck = [(0.80, 1.18), (0.80, 2.50), (0.74, 2.56), (0.0, 2.56), (-0.74, 2.56), (-0.80, 2.50), (-0.80, 1.18), (0.0, 1.18)]
    m.skin(C.grid([[(x, y, z) for y, z in neck] for x in (xb + 0.02, x0 - 0.03)], True), lambda c: (c[0], 0, 1.9))   # joins cab and bunk
    if lod == 3:
        return
    hi, c = lod == 0, 0.006 if lod == 0 else 0

    def panel(pts, normal, sw="black"):
        o = len(m.f)
        m.add(pts, [list(range(len(pts)))], sw, closed=False)
        a, b, d = (m.v[i] for i in m.f[o][:3])
        if (b - a).cross(d - b).dot(normal) < 0:
            m.f[o], m.uv[o] = m.f[o][::-1], m.uv[o][::-1]

    if high:                                                                                     # two raised front windows
        lean = (ZHIGH - CAP) / 0.235
        nrm = Vector((lean, 0, 1)).normalized()
        for s in (-1, 1):
            pts = []
            for y, z in ((0.13, 2.95), (0.17, 2.91), (0.79, 2.91), (0.83, 2.95), (0.83, 3.30), (0.79, 3.34), (0.17, 3.34), (0.13, 3.30)):
                p = Vector((x0 - 0.02 - (z - CAP) / lean, s * y, z)) + nrm * 0.006
                pts.append(tuple(p))
            panel(pts, nrm)
            if lod < 2:
                m.tube(pts + pts[:1], 0.010, 5 if hi else 3, "black")
        for s in (-1, 1):                                                                        # side bunk window
            pts = [(x, s * (HWS + 0.004), z) for x, z in ((x1 + 0.22, 2.93), (x1 + 0.72, 2.93), (x1 + 0.75, 2.97), (x1 + 0.75, 3.23), (x1 + 0.71, 3.27), (x1 + 0.22, 3.27), (x1 + 0.18, 3.23), (x1 + 0.18, 2.97))]
            panel(pts, Vector((0, s, 0)))
            if lod < 2:
                m.tube(pts + pts[:1], 0.010, 5 if hi else 3, "alu")
    if lod > 1:
        return
    roof = ZHIGH if high else CAP
    a, b = xb - 1.230, xb - 0.560
    for s in (-1, 1):
        y, rr = s * (HWS + 0.002), 0.045
        for z0, z1 in ((1.65, 2.52), (1.21, 1.60)) if s > 0 else ((1.21, 1.60),):                 # bunk door on the left, luggage doors both sides
            pts = []
            for cx, cz, q in ((b - rr, z1 - rr, 0), (a + rr, z1 - rr, 90), (a + rr, z0 + rr, 180), (b - rr, z0 + rr, 270)):
                pts += [(cx + rr * math.cos(math.radians(q + i * 30)), y, cz + rr * math.sin(math.radians(q + i * 30))) for i in range(4)]
            m.tube(pts + pts[:1], 0.009, 5 if hi else 3, "black")
            zl = 1.97 if z1 > 2 else 1.40
            m.box((a + 0.12, s * (HWS + 0.010), zl), (0.120, 0.026, 0.085), "chrome", c)
            if hi:
                m.box((a + 0.12, s * (HWS + 0.024), zl), (0.075, 0.010, 0.045), "black")
                for h in (z0 + 0.09, z1 - 0.09):
                    m.cyl((b + 0.012, s * (HWS + 0.004), h - 0.04), (b + 0.012, s * (HWS + 0.004), h + 0.04), 0.010, 8, "chrome")
        for x in (x0 - 0.125 if not high else x0 - 0.36, x1 + 0.185):                              # corner clearance lamps
            for z in (1.27, roof - 0.17):
                P.marker(m, (x if z > 2 else (x0 - 0.125 if x > x1 + 0.3 else x), s * HWS, z), lod, "amber", "y" if s > 0 else "-y")
        o = s * (HWS + 0.055)
        m.tube([(x1 + 0.07, s * HWS, 1.40), (x1 + 0.07, o, 1.44), (x1 + 0.07, o, 2.20), (x1 + 0.07, s * HWS, 2.24)], 0.014, 7 if hi else 4)
        m.box(((x0 + x1) / 2, s * (HWS + 0.003), 1.105), (x0 - x1 - 0.06, 0.016, 0.070), "alu", 0.004 if hi else 0)
        for i in range(4 if hi else 0):                                                          # seams down the back wall
            m.box((x1 - 0.003, (i - 1.5) * 0.48, 1.95), (0.008, 0.022, 1.45), "steel")


def build(lod=0, style="standard"):
    st = STYLES[style]
    xb = -BBC
    body, chas, lines, wheels = C.Body("cab_body", xb, "cabsl", V_HI), Mesh("chassis"), Mesh("air_lines"), []
    cab(body, xb, lod)
    if st["sleeper"]:
        sleeper(body, xb, st["sleeper"], lod, st["high"])
    elif lod < 2:
        body.box((xb - 0.004, 0, 2.27), (0.02, 0.98, 0.42), "black", 0.006 if lod == 0 else 0)
        body.tube([(xb - 0.012, y, z) for y, z in ((-0.50, 2.06), (0.50, 2.06), (0.50, 2.48), (-0.50, 2.48), (-0.50, 2.06))], 0.014, 6, "black")
    fittings(body, xb, lod, st["cleaners"])
    hood(body, xb, lod)
    grille(body, lod)
    fenders(body, lod)
    bumper(body, lod)
    n0 = len(body.v)
    C.interior(body, xb, lod)
    for v in body.v[n0:]:                # the shared interior, moved back to fit the shorter cab
        v.x, v.z, v.y = max(v.x - 0.17, xb + 0.03), v.z - 0.06, v.y * 0.97
    rears, fw_x, end = C.chassis(chas, lines, st, lod)
    P.axle_set(wheels, "steer", -AXLE, lod, False, 1.05)
    for i, x in enumerate(rears):
        P.axle_set(wheels, f"drive{i + 1}", x, lod, True, 1.08)
    back = xb - st["sleeper"]
    info = {"fifth_wheel_x": fw_x, "coupling_z": C.COUPLING_Z, "wheelbase_m": st["wb"], "cab_back_x": back, "frame_end_x": end,
            "axles_x": [-AXLE] + rears, "tandem": True, "cab": "day" if style == "daycab" else "sleeper",
            "bbc_m": BBC, "sleeper_m": round(st["sleeper"], 3), "air_socket": [back - 0.055, 0, 1.62]}
    return [body, chas] + ([lines] if lod == 0 else []) + wheels, info
