"""International CO9670 XL cabover (1981 to 1988). Sources and confidence: research/trucks/international-9670.md.

x = 0 at the front face of the bumper, +X forward. Proportions come from one third-party drawing of
the 9600, the same cab under its later name, scaled by the 110 in bumper-to-back-of-cab length in a
factory press caption. Frame, axles, mirrors and interior are shared with the 362, and the cab-skin
functions with the K100.
"""
import math
import sys
from .geo import Mesh
from . import parts as P
from . import truck362 as T
from . import truckk100 as KC

IN = 0.0254
HW = 1.19                                       # half of the cab width
AXLE = -0.74
CAB_FRONT, BOW = -0.06, 0.02
RF, RB = 0.20, 0.07
ARC_X = CAB_FRONT - BOW * ((HW - RF) / HW) ** 2 - RF
Z0, ZSILL, ZROOF = 0.89, 0.93, 2.93             # lower edge ahead of and behind the wheel, roof
ZBELT, ZW0, ZW1, ZSH = 2.12, 2.17, 2.77, 2.79
RAKE = 0.29
ARCH = [(-0.12, Z0), (-0.44, 1.21), (-0.93, 1.21), (-1.28, ZSILL)]     # straight-sided wheel opening
ARCH_C, ARCH_R = (AXLE, P.TIRE_R), 0.68         # round stand-in used for dirt and seams in the paint
DOOR_X, DOOR_Z, DOOR_WIN = (-1.22, -0.34), (1.39, 2.80), (-1.17, -0.46)
MAT, GLASS_ARC, SEAL_BARS, SEAL_IN = "cab9670", (55, 50, 50, 0), (), 0.014
SEAL_Y = HW - RF + RF * math.sin(math.radians(55))
LEVELS = ([1.24, 1.42, 1.6, 1.8, 1.96, ZBELT, ZW0, 2.35, 2.55, ZW1, ZSH, 2.83, 2.88, 2.915, ZROOF], [1.24, ZBELT, ZW0, ZW1, 2.88, ZROOF])
BROW = [(2.925, 0.0), (2.912, 0.035), (2.885, 0.070), (2.850, 0.098), (2.812, 0.110), (2.800, 0.095), (2.805, 0.01)]
STYLES = {  # back of cab, wheelbase, tank centre, exhaust sides and height, roof deflector with side extenders
    "standard": dict(back=-110 * IN, wb=204 * IN, tank=-2.52, stacks=(-1, 1), top=3.80, aero=False),
    "aero": dict(back=-86 * IN, wb=196 * IN, tank=-2.52, stacks=(-1,), top=3.55, aero=True),
    "daycab": dict(back=-68 * IN, wb=166 * IN, tank=-2.50, stacks=(-1,), top=3.55, aero=False),
}
CAB_BACK = STYLES["standard"]["back"]           # the texture is laid out on the longest cab
EXT = 0.40                                      # length of the side extenders
# paint layout read by tex.py
VTOP = ZROOF
PAINT_DZ, PAINT_GRILLE = 0.0, 0.66
NAME = (-1.51, 1.98, 0.42)                      # between the grab rails, below the bunk window
DOOR_TEXT = (-0.80, -0.02)
WEDGE_TOP = 2.74
JOINT_X, SIDE_SEAM_Z = -1.245, 1.29
FACE_SEAMS = (0.44, 2.12, 2.045, 0.66)
BAGGAGE = (-9.0, -8.5, 1.0, 1.1)                # modelled instead, because its place differs by cab length
RIVET_Z, RIVET_X = (2.085, 2.765, 1.255, 1.33, 0.975), (-1.29, -1.93, -2.12, -2.72)


def cab_outline(lod):
    """Closed plan outline from back centre: left side, front, right side, back centre."""
    nc, q, half = [5, 4, 2, 1][lod], math.pi / 2, []
    side = [-2.2, -1.75, -1.45, -1.28, -1.17, -1.05, -0.93, -0.70, -0.46, -0.44, -0.36]
    if lod >= 2:
        side = [-1.60, -1.28, -1.17, -0.93, -0.46]
    half += [(CAB_BACK + RB + RB * math.cos(a), HW - RB + RB * math.sin(a)) for a in (2 * q - q * i / nc for i in range(nc + 1))]
    half += [(x, HW) for x in side]
    half += [(ARC_X + RF * math.cos(a), HW - RF + RF * math.sin(a)) for a in (q - q * i / nc for i in range(nc + 1))]
    half += [(CAB_FRONT - BOW * (y / HW) ** 2, y) for y in ((0.95, 0.6, 0.3, 0.014) if lod < 2 else (0.95, 0.014))]
    return [(CAB_BACK, 0.0)] + half + [(x, -y) for x, y in reversed(half)] + [(CAB_BACK, 0.0)]


outline_s = T.outline_s


def cab_point(p, z, back):
    """Outline point lifted to height z with windshield rake and a rounded roof edge."""
    x, y = p
    x -= max(0.0, z - ZBELT) * RAKE * min(max((x + 0.80) / 0.6, 0), 1)
    if z > ZSH:
        t = (z - ZSH) / (ZROOF - ZSH)
        inset = 0.08 * (1 - math.sqrt(max(0.0, 1 - t * t)))
        y *= (HW - inset) / HW
        x += inset if p[0] < back + RB + 1e-3 else (-inset if p[0] > -0.4 else 0)
    return (x, y, z)


def lower_edge(x):
    """Bottom of the skin: sloped sides and a level top over the front wheel."""
    if x >= ARCH[0][0]:
        return Z0
    for (xa, za), (xb, zb) in zip(ARCH, ARCH[1:]):
        if x >= xb:
            return za + (zb - za) * (x - xa) / (xb - xa)
    return ZSILL


def is_glass(a, b, z0, z1, arc_end):
    if not ZW0 < (z0 + z1) / 2 < ZW1:
        return False
    x, y = (a[0] + b[0]) / 2, abs(a[1] + b[1]) / 2
    if min(abs(a[1]), abs(b[1])) > HW - 1e-6:
        return DOOR_WIN[0] < x < DOOR_WIN[1]
    return x > -0.5 and y > 0.014 and max(abs(a[1]), abs(b[1])) < arc_end + 1e-3


def uv_at(s, z):
    return (s, (z - Z0) / (VTOP - Z0))


def plain_uv(p):
    """A stripe-free patch of the livery, high on the back of the cab."""
    return (0.004 + 0.012 * (p[1] + HW) / (2 * HW), 0.98 + 0.012 * (min(-p[0], 3.2) / 3.2))


def side_u(x, sign):
    """Texture position along the side of the long cab."""
    ref = cab_outline(0)
    s = outline_s(ref)
    x = min(max(x, CAB_BACK + RB), -0.30)
    for (a, b), (sa, sb) in zip(zip(ref, ref[1:]), zip(s, s[1:])):
        if a[1] * sign > HW - 1e-6 and b[1] * sign > HW - 1e-6 and min(a[0], b[0]) <= x <= max(a[0], b[0]):
            return (sa + (sb - sa) * (x - a[0]) / (b[0] - a[0])) / s[-1]


def rounded(corners, r, n):
    """Round the corners of a closed (y, z) polygon."""
    out = []
    for i, c in enumerate(corners):
        ends = []
        for d in (corners[i - 1], corners[(i + 1) % len(corners)]):
            L = math.dist(c, d)
            ends.append([c[j] + (d[j] - c[j]) * r / L for j in (0, 1)])
        for k in range(n + 1):
            t = k / n
            out.append(tuple((1 - t) ** 2 * ends[0][j] + 2 * t * (1 - t) * c[j] + t * t * ends[1][j] for j in (0, 1)))
    return out


def bezel(m, outer, inner, xo, base, sw):
    """Raised frame between two (y, z) rings; xo(z) is its face, base the skin behind it."""
    k = len(outer)
    v = [(base, y, z) for y, z in outer] + [(xo(z), y, z) for y, z in outer]
    v += [(xo(z), y, z) for y, z in inner] + [(base, y, z) for y, z in inner]
    f = [[l * k + i, l * k + (i + 1) % k, (l + 1) * k + (i + 1) % k, (l + 1) * k + i] for l in range(3) for i in range(k)]
    a, b, c = (v[i] for i in f[k][:3])                                              # the second band faces forward
    if (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]) < 0:
        f = [q[::-1] for q in f]
    m.add(v, f, sw, closed=False)


def front_fascia(m, lod):
    hi, fx = lod == 0, CAB_FRONT
    c = lambda r: r if hi else 0
    n = [3, 2, 1, 1][lod]
    zr = lambda z: fx - max(0.0, z - ZBELT) * RAKE
    # upper grille: a trapezoid whose foot stands further out than its head
    g0, g1, wt, wb = 1.265, 1.845, 0.60, 0.645
    half = lambda z: wb + (wt - wb) * (z - g0) / (g1 - g0)
    xu = lambda z: fx + 0.022 + 0.040 * (g1 - z) / (g1 - g0)
    ring = lambda d: [(half(g0) - d, g0 + d), (half(g1) - d, g1 - d), (d - half(g1), g1 - d), (d - half(g0), g0 + d)]
    if lod < 3:
        bezel(m, rounded(ring(0), 0.03, n), rounded(ring(0.05), 0.012, n), xu, fx - 0.02, "alu")
    q = [(xu(z) - (0.017 if lod < 3 else 0), y, z) for y, z in ring(0.03 if lod < 3 else 0)]
    m.add(q, [[0, 1, 2, 3]], "black" if lod < 3 else "steel", closed=False)
    if lod < 3:
        rows = [6, 6, 4][lod]
        for i in range(rows):
            z = g0 + 0.05 + (i + 1) * (g1 - g0 - 0.10) / (rows + 1)
            m.box((xu(z) - 0.012, 0, z), (0.030, 2 * half(z) - 0.09, 0.022 if lod < 2 else 0.035), "chrome", c(0.006))
        for y in (-0.355, 0.0, 0.355) if lod < 2 else ():
            a, b = (y * 1.03, g0 + 0.04), (y * 0.97, g1 - 0.04)
            m.tube([(xu(a[1]) - 0.004, *a), (xu(b[1]) - 0.004, *b)], 0.010, 5 if hi else 3, "chrome")
    # blank name plate above it
    m.box((fx + 0.006, 0, 1.905), (0.024, 1.18, 0.080), "alu", c(0.006))
    if lod < 2:
        m.box((fx + 0.016, 0, 1.905), (0.010, 1.10, 0.052), "chrome", c(0.003))
    # lower panel with the lamps at its ends
    p0, p1, pw = 0.915, 1.240, 1.04
    xl = lambda z: fx + 0.058
    box = lambda d: [(pw - d, p0 + d), (pw - d, p1 - d), (d - pw, p1 - d), (d - pw, p0 + d)]
    if lod < 3:
        bezel(m, rounded(box(0), 0.05, n + 1), rounded(box(0.034), 0.03, n + 1), xl, fx - 0.05, "chrome")
    q = [(xl(0) - (0.034 if lod < 3 else 0), y, z) for y, z in box(0.02 if lod < 3 else 0)]
    m.add(q, [[0, 1, 2, 3]], "black" if lod < 3 else "steel", closed=False)
    for sg in (-1, 1) if lod < 3 else ():
        y, z = sg * 0.875, 1.078
        if lod < 2:
            m.box((xl(0) - 0.030, y, z), (0.03, 0.262, 0.206), "chrome", c(0.012))
            m.box((xl(0) - 0.014, y, z), (0.02, 0.222, 0.166), "black", c(0.006))
        m.box((xl(0) - 0.008, y, z), (0.03, 0.200, 0.142), "lens", c(0.010))
    if lod < 3:
        rows = [5, 5, 3][lod]
        for i in range(rows):
            z = p0 + 0.034 + (i + 1) * (p1 - p0 - 0.068) / (rows + 1)
            m.box((xl(0) - 0.014, 0, z), (0.030, 1.46, 0.018 if lod < 2 else 0.032), "chrome", c(0.005))
        for y in (-0.72, -0.355, 0.0, 0.355, 0.72) if lod < 2 else ():
            m.box((xl(0) - 0.006, y, (p0 + p1) / 2), (0.022, 0.022, p1 - p0 - 0.07), "chrome", c(0.005))
    if lod < 2:
        m.box((xl(0) + 0.004, 0.60, 1.078), (0.016, 0.115, 0.115), "steel", c(0.006))             # blank emblem, no logo
    m.box((fx - 0.10, 0, 0.88), (0.06, 2.0, 0.12), "black")                                      # gap between cab and bumper
    m.box((-0.42, 0, 1.16), (0.52, 2.10, 0.30), "black")                                         # hides the inside of the skirt
    zs = [ZBELT, ZW0 - 0.01, ZW1 + 0.01]                                                         # thin windshield divider
    for a, b in zip(zs, zs[1:]) if lod < 3 else ():
        m.add([(zr(z) + o, y, z) for z in (a, b) for o, y in ((0.004, -0.020), (0.012, -0.012), (0.012, 0.012), (0.004, 0.020))],
              [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6]], "black", closed=False)
    if lod >= 2:
        return
    # louvred intake on the right of the face
    m.box((fx + 0.001, -0.80, 1.50), (0.022, 0.205, 0.300), "alu", c(0.010))
    for i in range(11 if hi else 5):
        m.box((fx + 0.013, -0.80, 1.395 + i * 0.21 / (10 if hi else 4)), (0.010, 0.150, 0.010), "black")
    m.tube([(fx, -0.15, 2.045), (fx + 0.045, -0.13, 2.045), (fx + 0.045, 0.13, 2.045), (fx, 0.15, 2.045)], 0.012, 6 if hi else 4)
    if hi:                                                                                       # frame screws
        screws = [(xu(g1 - 0.025), y, g1 - 0.025) for y in (-0.44, -0.15, 0.15, 0.44)] + [(xu(g0 + 0.025), y, g0 + 0.025) for y in (-0.44, -0.15, 0.15, 0.44)]
        screws += [(xu(z), sg * (half(z) - 0.026), z) for sg in (-1, 1) for z in (1.36, 1.55, 1.74)]
        screws += [(fx + 0.012, y, z) for y in (-0.885, -0.715) for z in (1.365, 1.635)]
        screws += [(xl(0), y, z) for y in (-0.95, -0.55, -0.18, 0.18, 0.55, 0.95) for z in (p0 + 0.017, p1 - 0.017)]
        for x, y, z in screws:
            m.cyl((x - 0.004, y, z), (x + 0.004, y, z), 0.008, 8, "steel")
    if hi:                                                                                       # wipers and their pivot covers
        on = lambda yy, zz, off: (zr(zz) + off, yy, zz)
        for y in (-0.36, 0.72):
            q = rounded([(y - 0.11, 2.03), (y + 0.11, 2.03), (y + 0.11, 2.125), (y - 0.11, 2.125)], 0.02, 2)
            m.tube([(fx, a, b) for a, b in q + q[:1]], 0.003, 4, "black")
            m.cyl(on(y, 2.08, 0.0), on(y, 2.08, 0.035), 0.018, 8, "black")
            m.tube([on(y, 2.08, 0.03), on(y - 0.20, 2.19, 0.035), on(y - 0.38, 2.27, 0.03)], 0.009, 4, "black")
            m.tube([on(y - 0.62, 2.285, 0.006), on(y - 0.14, 2.245, 0.006)], 0.012, 4, "black")


def bumper(m, lod):
    """Deep bright bumper with rounded corners that wrap back to the wheels."""
    hi, w, r = lod == 0, 1.21, 0.13
    n = [5, 3, 1, 1][lod]
    right = [(-0.30, w)] + [(-r + r * math.sin(a), w - r + r * math.cos(a)) for a in (math.pi / 2 * i / n for i in range(n + 1))]
    row = right + [(x, -y) for x, y in reversed(right)]
    prof = [(0.045, 0.505), (0.012, 0.515), (0.0, 0.545), (0.0, 0.825), (0.012, 0.855), (0.07, 0.862)]
    if lod >= 2:
        prof = [prof[i] for i in (1, 4, 5)]
    k, v = len(row), []
    for d, z in prof:
        for x, y in row:
            v.append((x - (d if x > -0.29 else 0), y - math.copysign(d, y), z))
    f = [[l * k + i, l * k + i + 1, (l + 1) * k + i + 1, (l + 1) * k + i] for l in range(len(prof) - 1) for i in range(k - 1)]
    a, b, c = (v[i] for i in f[(len(prof) // 2 - 1) * (k - 1) + k // 2 - 1][:3])
    if (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]) < 0:
        f = [q[::-1] for q in f]
    m.add(v, f, "chrome", closed=False)
    m.box((-0.165, 0, 0.68), (0.25, 2.34, 0.31), "black")                                        # solid core, hides the open back
    if lod >= 2:
        return
    for s in (-1, 1):
        for y, ww in ((0.72, 0.17), (0.28, 0.13)):                                               # tow and lamp openings
            m.box((0.0, s * y, 0.635), (0.014, ww, 0.095), "steel", 0.004 if hi else 0)
            m.box((0.004, s * y, 0.635), (0.012, ww - 0.025, 0.070), "black")
        for y, z in ((0.93, 0.78), (0.87, 0.78), (0.50, 0.78), (0.50, 0.71), (0.50, 0.57)) if hi else ():
            m.cyl((0, s * y, z), (0.010, s * y, z), 0.016, 8, "steel")
    m.box((0.004, 0, 0.72), (0.010, 0.305, 0.152), "white")


def sides(m, lod, back, day, aero):
    if lod == 3:
        return
    hi = lod == 0
    c = 0.008 if hi else 0
    for s in (-1, 1):
        y = s * HW
        v = [(x, yy, z + 0.004) for yy in (y - s * 0.004, y - s * 0.42) for x, z in ARCH]        # lining of the wheel opening
        f = [[i, i + 1, 5 + i, 4 + i] for i in range(3)]
        m.add(v, [q[::-1] for q in f] if s < 0 else f, "black", closed=False)
        if lod > 1:
            continue
        rails = [(-1.275, 1.33, 2.76, 0.060)] + ([] if day else [(-1.755, 1.89, 2.76, 0.060)])
        if aero:
            rails.append((back - EXT + 0.09, 1.55, 2.46, 0.060))
        for x, z0, z1, off in rails:                                                             # grab rails
            m.tube([(x, y + s * off, z0), (x, y + s * off, z1)], 0.017, 8 if hi else 4)
            for z in (z0 + 0.03, z1 - 0.03):
                m.box((x, y + s * off / 2, z), (0.045, off + 0.02, 0.055), "alu", 0.010 if hi else 0)
        x, z = -0.41 - 0.62, 1.52                                                                # door latch
        m.box((x, y + s * 0.007, z), (0.085, 0.018, 0.135), "chrome", c)
        m.box((x, y + s * 0.017, z - 0.012), (0.055, 0.008, 0.07), "black", 0.003 if hi else 0)
        m.box((-0.60, y + s * 0.006, 1.435), (0.33, 0.014, 0.038), "steel", 0.004 if hi else 0)   # blank name plate
        m.box((-0.17, y + s * 0.015, 1.615), (0.085, 0.10, 0.115), "amber", 0.018 if hi else 0)   # turn signal at the corner
        P.marker(m, (-0.35, y, 1.285), lod, "amber", "y" if s > 0 else "-y")
        for i in range(1 if day else 3):
            P.marker(m, (-1.60 - i * (0.27 if back > -2.5 else 0.45), y, 0.985), lod, "amber", "y" if s > 0 else "-y")
        for z in (1.52, 1.82, 2.08):                                                             # door hinges
            m.cyl((-0.325, y + s * 0.008, z - 0.05), (-0.325, y + s * 0.008, z + 0.05), 0.013, 8 if hi else 5, "chrome")
        pts = [(-1.12, 1.18), (-1.55, 1.18), (-1.55, 1.02), (-1.29, 1.02)]                       # step pocket behind the wheel
        ring = [(x, y + s * 0.003, z) for x, z in (rounded(pts, 0.03, 3) if hi else pts)]
        idx = list(range(len(ring)))
        m.add(ring, [idx if s > 0 else idx[::-1]], "black", closed=False)
        m.tube(ring + ring[:1], 0.008, 4, "frame")
        m.box((-1.41, y + s * 0.006, 1.035), (0.24, 0.014, 0.022), "alu")
        o = y + s * 0.012                                                                        # step hung in the wheel opening
        m.tube([(-0.47, o, 1.225), (-0.47, o, 1.10), (-0.88, o, 1.10), (-0.88, o, 1.225)], 0.014, 5 if hi else 3, "alu")
        m.box((-0.675, y - s * 0.04, 1.10), (0.41, 0.12, 0.022), "alu", 0.005 if hi else 0)
        m.box((-0.675, y - s * 0.05, 1.225), (0.45, 0.10, 0.02), "frame")
        if s < 0:                                                                                # kerb window low in the right door
            m.box((-0.44, y + s * 0.002, 1.73), (0.13, 0.018, 0.33), "black", 0.007 if hi else 0)
            m.box((-0.44, y + s * 0.010, 1.73), (0.09, 0.010, 0.28), "frame", 0.004 if hi else 0)
        if day:
            continue
        m.box((-1.515, y + s * 0.003, 2.415), (0.175, 0.018, 0.40), "black", 0.008 if hi else 0)  # bunk window
        m.box((-1.515, y + s * 0.011, 2.415), (0.125, 0.010, 0.35), "frame", 0.004 if hi else 0)
        for x0, x1 in ((-2.05, -1.40),) if aero else ((-1.70, -1.36), (-2.70, -1.88)):           # baggage doors
            pts = rounded([(x1, 1.38), (x1, 1.82), (x0, 1.82), (x0, 1.38)], 0.06, 3 if hi else 1)
            ring = [(x, y + s * 0.001, z) for x, z in pts]
            m.tube(ring + ring[:1], 0.008, 5 if hi else 3, "black")
            m.box(((x0 + x1) / 2, y + s * 0.006, 1.435), (0.12, 0.018, 0.035), "chrome", c)
    if day and hi:                                                                               # rear window
        m.box((back - 0.002, 0, 2.46), (0.016, 1.20, 0.42), "black", 0.006)


def extenders(m, lod, back):
    """Painted panels that carry the cab sides back toward the trailer."""
    for s in (-1, 1):
        y, t = s * (HW - 0.004), 0.022
        x0, x1, z0, z1 = back - 0.012, back - EXT, 0.95, 2.80
        for off in (0.0, t):                                                                     # outer and inner skins
            q = [(x0, y - s * off, z0), (x1, y - s * off, z0), (x1, y - s * off, z1), (x0, y - s * off, z1)]
            uv = [(side_u(x, s), uv_at(0, z)[1]) for x, _, z in q]
            f = [0, 3, 2, 1] if (s > 0) == (off > 0) else [0, 1, 2, 3]
            m.add(q, [f], mat=MAT, uvs=[[uv[i] for i in f]], closed=False)
        m.box(((x0 + x1) / 2, y - s * t / 2, z1), (EXT - 0.012, t + 0.004, 0.012), "frame")
        m.box((x1, y - s * t / 2, (z0 + z1) / 2), (0.012, t + 0.004, z1 - z0), "frame")
        if lod < 2:
            for z in (1.25, 2.55):                                                               # brackets to the cab wall
                m.tube([(back, y - s * 0.14, z), (x1 + 0.12, y - s * t, z)], 0.012, 4, "frame")


def deflector(m, lod):
    """Roof air deflector: a curved ramp with closed sides and back."""
    prof = [(-0.66, 2.915), (-0.71, 3.02), (-0.80, 3.16), (-0.93, 3.31), (-1.09, 3.45), (-1.28, 3.57), (-1.50, 3.66)]
    if lod >= 2:
        prof = [prof[i] for i in ((0, 2, 4, 6) if lod == 2 else (0, 3, 6))]
    n, rows = [4, 3, 2, 1][lod], []
    for x, z in prof:
        t = (z - prof[0][1]) / (prof[-1][1] - prof[0][1])
        w, r = 0.83 - 0.15 * t, 0.002 + 0.09 * min(t * 3, 1)
        half = [(x, 0.84, 2.90)] + [(x, w - r + r * math.cos(a), z - r + r * math.sin(a)) for a in (math.pi / 2 * i / n for i in range(n + 1))]
        rows.append(half + [(a, -b, c) for a, b, c in reversed(half)])
    k = len(rows[0])
    for ra, rb in zip(rows, rows[1:]):
        for j in range(k - 1):
            q = [rb[j], rb[j + 1], ra[j + 1], ra[j]]
            m.add(q, [[0, 1, 2, 3]], mat=MAT, uvs=[[plain_uv(p) for p in q]], closed=False)
    back = rows[-1][::-1]
    m.add(back, [list(range(k))], "black", closed=False)
    if lod == 0:                                                                                 # moulded edge and fixing feet
        m.tube([(x + 0.004, 0.845, 2.915) for x in (-0.66, -1.50)], 0.010, 4, "black")
        m.tube([(x + 0.004, -0.845, 2.915) for x in (-0.66, -1.50)], 0.010, 4, "black")


def roof_kit(m, lod, aero):
    if lod >= 2:
        return
    hi = lod == 0
    n, zr = 14 if hi else 6, ZROOF - 0.005
    for y in (-0.95, -0.22, 0.0, 0.22, 0.95):                                                    # bullet lamps
        m.cyl((-0.40, y, zr + 0.050), (-0.58, y, zr + 0.028), 0.034, 10 if hi else 6, "chrome", r1=0.008)
        m.cyl((-0.40, y, zr + 0.050), (-0.36, y, zr + 0.050), 0.034, 10 if hi else 6, "amber", r1=0.020)
        m.box((-0.44, y, zr + 0.018), (0.06, 0.03, 0.045), "chrome")
    y0, L = (1.02, 0.52) if aero else (0.60, 0.64)
    for y in (-y0, y0):                                                                          # air horns
        x, z = -0.34, zr + 0.10
        m.cyl((x - L, y, z), (x - 0.12, y, z), 0.015, n, "chrome", r1=0.024)
        m.cyl((x - 0.12, y, z), (x, y, z), 0.024, n, "chrome", r1=0.078)
        m.cyl((x - 0.004, y, z), (x + 0.001, y, z), 0.062, n, "black")
        for dx in (-0.16, -L + 0.05):
            m.box((x + dx, y, (z + zr) / 2 - 0.01), (0.035, 0.03, z - zr + 0.02), "chrome")
    if hi:
        for s in (-1, 1):
            m.tube([(-1.31, s * (HW + 0.01), 2.70), (-1.31, s * (HW + 0.05), 2.78), (-1.31, s * (HW + 0.06), 3.60)], 0.005, 4, "black")


def fenders(m, lod, x):
    """Bright quarter fenders ahead of the first drive axle, on a bracket from the frame."""
    if lod == 3:
        return
    n, r = [14, 7, 3][lod], 0.605
    arc = [math.radians(8 + 76 * i / n) for i in range(n + 1)]                                   # from the top toward the front
    pt = lambda a, y, q: (x + q * math.sin(a), y, P.TIRE_R + q * math.cos(a))
    for s in (-1, 1):
        y0, y1 = s * 0.60, s * 1.20
        rows = [(y0, r - 0.012), (y0, r), (y1, r), (y1, r - 0.025), (y1 - s * 0.012, r - 0.025), (y1 - s * 0.012, r - 0.012)]
        if lod == 2:
            rows = [(y0, r), (y1, r), (y1, r - 0.012)]
        k, v = n + 1, [pt(a, y, q) for y, q in rows for a in arc]
        w = len(rows)
        f = [[l * k + i, l * k + i + 1, ((l + 1) % w) * k + i + 1, ((l + 1) % w) * k + i] for l in range(w) for i in range(n)]
        f += [[l * k for l in range(w)][::-1], [l * k + n for l in range(w)]]
        m.add(v, f if s < 0 else [q[::-1] for q in f], "chrome")
        if lod < 2:
            for a in (arc[n // 4], arc[-1 - n // 4]):
                m.tube([(x + 0.60, s * 0.44, 0.88), pt(a, y0, r - 0.03), pt(a, y1 - s * 0.06, r - 0.03)], 0.014, 5, "frame")


def build(lod=0, style="standard"):
    K = sys.modules[__name__]
    st = STYLES[style]
    back, day, aero = st["back"], style == "daycab", st["aero"]
    body, chas, lines, wheels = Mesh("cab_body"), Mesh("chassis"), Mesh("air_lines"), []
    outline = KC.cab_shell(body, lod, back, K)
    if lod == 0:
        KC.window_seals(body, outline, back, K)
    KC.brow(body, outline, lod, back, K)
    front_fascia(body, lod)
    sides(body, lod, back, day, aero)
    if aero:
        extenders(body, lod, back)
        deflector(body, lod)
    KC.shared(body, lambda t: T.mirrors(t, lod), -0.03, -0.09, hw=HW)
    roof_kit(body, lod, aero)
    KC.shared(body, lambda t: T.interior(t, lod, False), 0.0, hw=HW)
    bumper(body, lod)
    rears, fw_x = T.chassis(chas, lines, lod, st["wb"], True, False, back, st["stacks"], st["top"], not day, st["tank"], AXLE)
    fenders(chas, lod, rears[0])
    P.axle_set(wheels, "steer", AXLE, lod, False, 1.03)
    for i, x in enumerate(rears):
        P.axle_set(wheels, f"drive{i + 1}", x, lod, True, 1.08)
    info = {"fifth_wheel_x": fw_x, "coupling_z": T.COUPLING_Z, "wheelbase_m": round(st["wb"], 3), "cab_back_x": back,
            "frame_end_x": rears[-1] - 0.85, "axles_x": [AXLE] + rears, "tandem": True,
            "roof": "deflector" if aero else "flat", "cab": "day" if day else "sleeper", "air_socket": [back - 0.03, 0, 1.62]}
    return [body, chas] + ([lines] if lod == 0 else []) + wheels, info
