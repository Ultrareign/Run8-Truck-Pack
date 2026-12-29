"""Freightliner FLB cabover, set-back axle (1990s). Sources and confidence: research/trucks/freightliner-flb.md.

x = 0 at the front face of the bumper, +X forward. Proportions come from one third-party drawing,
scaled by the cab width that a licence plate gives in a straight-on photo. The frame, axles, mirrors
and interior are shared with the 362, and the cab-skin functions with the K100.
"""
import math
import sys
from .geo import Mesh
from . import parts as P
from . import truck362 as T
from . import truckk100 as KC

IN = 0.0254
HW = 1.19                                       # half of the cab width
AXLE = -1.30
CAB_FRONT, BOW = -0.04, 0.004
RF, RB = 0.24, 0.07
ARC_X = CAB_FRONT - BOW * ((HW - RF) / HW) ** 2 - RF
Z0, ZSILL, ZROOF = 0.82, 1.00, 3.00             # lower edge ahead of and behind the wheel, flat roof
ZBELT, ZW0, ZW1, ZSH = 1.89, 2.30, 2.79, 2.88
RAKE = 0.29
ARCH_C, ARCH_R = (AXLE, P.TIRE_R), 0.66
DOOR_X, DOOR_Z, DOOR_WIN = (-1.13, -0.32), (1.42, 2.85), (-1.09, -0.38)
MAT, GLASS_ARC, SEAL_BARS = "cabflb", (55, 50, 50, 0), ()
SEAL_Y = HW - RF + RF * math.sin(math.radians(55))
LEVELS = ([1.24, 1.42, 1.6, 1.75, ZBELT, 2.1, ZW0, 2.42, 2.6, ZW1, ZSH, 2.92, 2.96, 2.985, ZROOF], [1.24, ZBELT, ZW0, ZW1, 2.94, ZROOF])
BROW = [(2.99, 0.01), (2.975, 0.07), (2.93, 0.115), (2.87, 0.145), (2.815, 0.165), (2.805, 0.145), (2.84, 0.02)]
STYLES = {  # back of cab, wheelbase, tank centre, exhaust sides and height
    "standard": dict(back=-104 * IN, wb=176 * IN, tank=-2.56, stacks=(-1, 1), top=3.95, high=True),
    "flat": dict(back=-86 * IN, wb=158 * IN, tank=-2.56, stacks=(-1,), top=3.60, high=False),
    "daycab": dict(back=-75 * IN, wb=146 * IN, tank=-2.56, stacks=(-1,), top=3.60, high=False),
}
CAB_BACK = STYLES["standard"]["back"]           # the texture is laid out on the longest cab
# raised roof along the cab: x, height
CAP = [(-0.44, 2.98), (-0.50, 3.09), (-0.60, 3.22), (-0.80, 3.39), (-1.00, 3.51), (-1.25, 3.62), (-1.50, 3.70),
       (-1.82, 3.78), (-2.20, 3.84), (CAB_BACK + 0.06, 3.86), (CAB_BACK, 3.81)]
# paint layout read by tex.py
VTOP = 3.50
PAINT_DZ, PAINT_GRILLE = -0.09, 0.69
NAME = (-1.64, 2.69, 0.84)                      # above the grab rails, so the flat-roof cab keeps all of it
DOOR_TEXT = (-0.74, 0.08)
WEDGE_TOP = 2.76
JOINT_X, SIDE_SEAM_Z = -1.37, 1.42
FACE_SEAMS = (0.47, 2.29, 1.66, 0.67)
BAGGAGE = (-9.0, -8.5, 1.0, 1.1)                # modelled instead, because its place differs by cab length
RIVET_Z, RIVET_X = (1.70, 1.62, 2.87, 2.26, 1.46), (-1.345, -1.395, -2.02, -2.52)


def cab_outline(lod):
    """Closed plan outline from back centre: left side, front, right side, back centre."""
    nc, q, half = [5, 4, 2, 1][lod], math.pi / 2, []
    side = [-2.2, -2.0, -1.755, -1.67, -1.55, -1.43, -1.30, -1.19, -1.09, -1.0, -0.91, -0.82, -0.76, -0.712, -0.52, -0.38, -0.30]
    if lod >= 2:
        side = [-1.755, -1.50, -1.09, -0.88, -0.712, -0.38]
    half += [(CAB_BACK + RB + RB * math.cos(a), HW - RB + RB * math.sin(a)) for a in (2 * q - q * i / nc for i in range(nc + 1))]
    half += [(x, HW) for x in side]
    half += [(ARC_X + RF * math.cos(a), HW - RF + RF * math.sin(a)) for a in (q - q * i / nc for i in range(nc + 1))]
    half += [(CAB_FRONT - BOW * (y / HW) ** 2, y) for y in ((0.93, 0.6, 0.3, 0.03) if lod < 2 else (0.93, 0.03))]
    return [(CAB_BACK, 0.0)] + half + [(x, -y) for x, y in reversed(half)] + [(CAB_BACK, 0.0)]


outline_s = T.outline_s


def cab_point(p, z, back):
    """Outline point lifted to height z with windshield rake and a rounded roof edge."""
    x, y = p
    x -= max(0.0, z - ZBELT) * RAKE * min(max((x + 0.65) / 0.6, 0), 1)
    if z > ZSH:
        t = (z - ZSH) / (ZROOF - ZSH)
        inset = 0.09 * (1 - math.sqrt(max(0.0, 1 - t * t)))
        y *= (HW - inset) / HW
        x += inset if p[0] < back + RB + 1e-3 else (-inset if p[0] > -0.4 else 0)
    return (x, y, z)


def lower_edge(x):
    """Bottom of the skin: over the wheel arch, down to the sill behind it and to the bumper ahead of it."""
    dx = x - ARCH_C[0]
    return max(ZSILL if dx < 0 else Z0, ARCH_C[1] + math.sqrt(max(0.0, ARCH_R ** 2 - dx * dx)))


def is_glass(a, b, z0, z1, arc_end):
    if not ZW0 < (z0 + z1) / 2 < ZW1:
        return False
    x, y = (a[0] + b[0]) / 2, abs(a[1] + b[1]) / 2
    if min(abs(a[1]), abs(b[1])) > HW - 1e-6:
        return DOOR_WIN[0] < x < DOOR_WIN[1]
    return x > -0.5 and y > 0.03 and max(abs(a[1]), abs(b[1])) < arc_end + 1e-3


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


def plain_low(p):
    """A stripe-free patch in the lower body colour, behind the front wheel."""
    return (side_u(-2.30 - 0.05 * p[1], 1), uv_at(0, 1.10 + 0.05 * p[2])[1])


def cap_height(x):
    for (xa, ha), (xb, hb) in zip(CAP, CAP[1:]):
        if xb <= x <= xa:
            return ha + (hb - ha) * (x - xa) / (xb - xa)


def raised_roof(m, lod):
    """Raised roof: flush with the cab sides, rounded shoulders, and a long curved nose."""
    st = CAP if lod < 2 else [CAP[i] for i in ((0, 2, 4, 7, 9, 10) if lod == 2 else (0, 3, 6, 9, 10))]
    n = [6, 4, 2, 1][lod]
    rows = []
    for x, h in st:
        t = 1 - min((CAP[0][0] - x) / 0.40, 1)
        w = HW + 0.004 - 0.10 * t * t - (0.03 if x == CAB_BACK else 0)
        r = min(0.24, 0.8 * (h - 2.86))
        half = [(w, 2.86), (w, h - r)] + [(w - r + r * math.cos(a), h - r + r * math.sin(a)) for a in (math.pi / 2 * i / n for i in range(1, n + 1))]
        half += [(0.64, h)]                                                         # clear of the skylight, or its baked shadow smears
        rows.append([(x, y, z) for y, z in half] + [(x, -y, z) for y, z in reversed(half)])
    k = len(rows[0])
    for i in range(len(rows) - 1):
        for j in range(k - 1):
            q = [rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1], rows[i][j]]
            m.add(q, [[0, 1, 2, 3]], mat=MAT, uvs=[[plain_uv(p) for p in q]], closed=False)
    back = rows[-1][::-1]
    m.add(back, [list(range(k))], mat=MAT, uvs=[[plain_uv(p) for p in back]], closed=False)
    if lod == 3:
        return

    def pane(pts, flip=False):
        idx = list(range(len(pts)))
        if flip:
            idx.reverse()
        glass = lod < 2
        m.add(pts, [idx], "black", mat="glass" if glass else None, uvs=[[(0.5, 0.5)] * len(pts)] if glass else None, closed=False)

    def rounded(corners, r):                                                        # corner points in order round the pane
        out = []
        for i, c in enumerate(corners):
            for d in (corners[i - 1], corners[(i + 1) % len(corners)]):
                L = math.dist(c, d)
                out.append(tuple(c[j] + (d[j] - c[j]) * r / L for j in range(2)))
        return out
    for s in (-1, 1):                                                               # upper bunk windows
        y = s * (HW + 0.010)
        ring = rounded([(-2.30, 3.17), (-1.70, 3.17), (-1.70, 3.38), (-1.92, 3.49), (-2.30, 3.51)], 0.05)
        pane([(x, y, z) for x, z in ring], s > 0)
        if lod < 2:
            pts = [(x, y, z) for x, z in ring]
            m.tube(pts + pts[:1], 0.013, 5 if lod == 0 else 3, "black")
            m.tube([(-2.30, y, 3.29), (-1.70, y, 3.29)], 0.009, 4, "black")
            m.tube([(-2.00, y, 3.29), (-2.00, y, 3.17)], 0.009, 4, "black")
    a, b = -0.83, -1.23                                                             # skylight in the nose, on the slope
    xs = [a, -1.00, b]
    for x0, x1 in zip(xs, xs[1:]):
        pane([(x0, -0.40, cap_height(x0) + 0.012), (x0, 0.40, cap_height(x0) + 0.012), (x1, 0.40, cap_height(x1) + 0.012), (x1, -0.40, cap_height(x1) + 0.012)])
    if lod < 2:
        loop = [(x, -0.40, cap_height(x) + 0.010) for x in xs] + [(x, 0.40, cap_height(x) + 0.010) for x in reversed(xs)]
        m.tube(loop + loop[:1], 0.013, 5 if lod == 0 else 3, "black")


def arch_line(half, bottom, top, r, n):
    """Upside-down U: straight sides and rounded top corners."""
    right = [(half, bottom)] + [(half - r + r * math.cos(a), top - r + r * math.sin(a)) for a in (math.pi / 2 * i / n for i in range(n + 1))]
    return right + [(-y, z) for y, z in reversed(right)]


def front_fascia(m, lod):
    hi, fx = lod == 0, CAB_FRONT
    n = [6, 4, 2, 1][lod]
    x1 = fx + 0.045
    outer, inner = arch_line(0.67, 0.80, 2.01, 0.16, n), arch_line(0.575, 0.80, 1.955, 0.09, n)
    k = len(outer)
    ref = cab_outline(0)
    s = outline_s(ref)
    fr = [(p[1], u / s[-1]) for p, u in zip(ref, s) if p[0] > fx - 0.01][::-1]      # texture position across the face

    def face_uv(p):
        y = min(max(p[1], fr[0][0]), fr[-1][0])
        for (ya, ua), (yb, ub) in zip(fr, fr[1:]):
            if ya <= y <= yb:
                return uv_at(ua + (ub - ua) * (y - ya) / max(yb - ya, 1e-9), p[2])
    zr = lambda z: fx - max(0.0, z - ZBELT) * RAKE                                  # the face leans back above the belt
    v = [(zr(z) - 0.01, y, z) for y, z in outer] + [(zr(z) + 0.045, y * 0.98, z - 0.012 * (z > 0.9)) for y, z in outer]
    v += [(zr(z) + 0.045, y, z) for y, z in inner] + [(fx - 0.02, y, z) for y, z in inner]
    f = [[l * k + i + 1, l * k + i, (l + 1) * k + i, (l + 1) * k + i + 1] for l in range(3) for i in range(k - 1)]
    f = [q[::-1] for q in f]
    m.add(v, f, mat=MAT, uvs=[[face_uv(v[i]) for i in q] for q in f], closed=False)
    g0, g1, gw = 1.19, 1.945, 0.565                                                 # grille opening
    m.box((fx - 0.005, 0, 1.38), (0.02, 1.15, 1.15), "black")
    if lod < 3:
        for z, h in ((g1 - 0.035, 0.07), (g0 + 0.025, 0.05)):
            m.box((x1 - 0.022, 0, z), (0.05, 2 * gw, h), "chrome", 0.010 if hi else 0)
        for sg in (-1, 1):
            m.box((x1 - 0.022, sg * (gw - 0.012), (g0 + g1) / 2), (0.046, 0.024, g1 - g0), "chrome", 0.006 if hi else 0)
        rows = [15, 15, 7][lod]
        for i in range(rows):                                                       # horizontal bars
            z = g0 + 0.075 + i * (g1 - g0 - 0.165) / (rows - 1)
            m.box((x1 - 0.026, 0, z), (0.032, 2 * gw - 0.03, 0.024 if rows > 8 else 0.05), "chrome", 0.006 if hi else 0)
        for sg in (-1, 1):
            if lod < 2:
                m.box((x1 - 0.048, sg * 0.25, (g0 + g1) / 2), (0.012, 0.02, g1 - g0 - 0.1), "steel")
    else:
        m.box((x1 - 0.03, 0, (g0 + g1) / 2), (0.03, 2 * gw, g1 - g0), "steel")
    # painted panel with two slots between the grille and the bumper
    y0, y1, z0, z1 = -0.575, 0.575, 0.80, g0
    q = [(x1 - 0.030, y0, z0), (x1 - 0.030, y1, z0), (x1 - 0.030, y1, z1), (x1 - 0.030, y0, z1)]
    m.add(q, [[0, 1, 2, 3]], mat=MAT, uvs=[[face_uv(p) for p in q]], closed=False)
    if lod < 3:
        for z, h in ((1.085, 0.075), (0.975, 0.075)):
            m.box((x1 - 0.028, 0, z), (0.012, 0.78, h), "black", 0.004 if hi else 0)
        for z in (1.085, 0.975) if hi else ():
            m.box((x1 - 0.024, 0, z), (0.014, 0.76, 0.012), "frame")
            m.box((x1 - 0.022, 0, z), (0.018, 0.02, 0.075), "frame")
    m.box((fx - 0.12, 0, 0.83), (0.06, 2.0, 0.16), "black")                         # gap between cab and bumper
    if lod >= 2:                                                                    # hides the inside of the skirt ahead of the wheel
        m.box((fx - 0.16, 0, 1.0), (0.10, 2.0, 0.36), "black")
        m.box((-0.47, 0, 1.18), (0.50, 2.12, 0.30), "black")

    def oval(z, x, half, r, sw, thick, edge):
        c = half - r
        nn = 5 if hi else 3
        ring = [(c * (1 if abs(a) <= math.pi / 2 else -1) + r * math.cos(a), r * math.sin(a))
                for a in [-math.pi / 2 + math.pi * i / nn for i in range(nn + 1)] + [math.pi / 2 + math.pi * i / nn + 1e-6 for i in range(nn + 1)]]
        v = [(zr(z + dz) + x, y, z + dz) for y, dz in ring] + [(zr(z + dz * 0.8) + x + thick, y * 0.95, z + dz * 0.8) for y, dz in ring]
        kk = len(ring)
        m.add(v, [[i, (i + 1) % kk, kk + (i + 1) % kk, kk + i] for i in range(kk)], edge, closed=False)
        m.add(v[kk:], [list(range(kk))], sw, closed=False)
    if lod < 2:
        oval(1.905, 0.048, 0.17, 0.032, "black", 0.014, "chrome")                   # blank emblem, no logo
        oval(2.12, -0.004, 0.31, 0.075, "frame", 0.022, "frame")                    # vent above the grille
        oval(2.12, 0.018, 0.27, 0.042, "black", 0.004, "steel")
    for sg in (-1, 1):
        y, z = sg * 0.925, 1.055
        if lod == 2:
            m.box((fx - 0.04, y, z), (0.13, 0.36, 0.14), "lens")
        if lod >= 2:
            continue
        m.box((fx - 0.055, y, z), (0.17, 0.39, 0.175), "chrome", 0.022 if hi else 0)
        m.box((fx + 0.028, y, z), (0.02, 0.345, 0.130), "black", 0.006 if hi else 0)
        for dy in (-0.084, 0.084):
            m.box((fx + 0.037, y + dy, z), (0.02, 0.155, 0.105), "lens", 0.008 if hi else 0)
        m.box((fx - 0.115, sg * 1.135, z), (0.17, 0.10, 0.150), "amber", 0.022 if hi else 0)      # corner turn signal
        yh = sg * 0.72                                                              # wash handles under the glass
        m.tube([(zr(2.17), yh - 0.11, 2.17), (zr(2.17) + 0.05, yh - 0.095, 2.17), (zr(2.17) + 0.05, yh + 0.095, 2.17), (zr(2.17), yh + 0.11, 2.17)],
               0.011, 5 if hi else 3)
        if hi:
            on = lambda yy, zz, off: (zr(zz) + off, yy, zz)                         # wipers
            a = -0.42 if sg < 0 else 0.60
            m.tube([on(a, 2.235, 0.02), on(a - 0.12, 2.30, 0.03), on(a - 0.34, 2.40, 0.03)], 0.008, 4, "black")
            m.tube([on(a - 0.10, 2.33, 0.004), on(a - 0.56, 2.47, 0.004)], 0.012, 4, "black")
            m.cyl(on(a, 2.235, -0.005), on(a, 2.235, 0.03), 0.022, 8, "black")
    if lod < 2:                                                                     # grab slots in the right corner panel
        for y in (-0.80, -0.92):
            m.box((fx, y, 1.555), (0.014, 0.10, 0.055), "black", 0.004 if hi else 0)
    if hi:                                                                          # inspection panel on the left
        x, a, b, c, d = fx + 0.002, 0.76, 0.93, 1.33, 1.46
        m.tube([(x, a, c), (x, b, c), (x, b, d), (x, a, d), (x, a, c)], 0.004, 4, "black")


def bumper(m, lod, painted):
    """Deep moulded bumper that wraps back to the front wheels."""
    ref = cab_outline(lod)
    top = []
    for x, y in ref:
        if x < -0.72:
            continue
        sg = 1 if y > 0 else -1
        if x < ARC_X + 1e-6:
            p = (x, sg * (HW + 0.02))
        elif abs(y) > HW - RF + 1e-6:
            dx, dy = x - ARC_X, y - sg * (HW - RF)
            p = (x + dx / RF * 0.04, y + dy / RF * 0.02)
        else:
            p = (x - CAB_FRONT, y)
        top.append(p)

    def ring(inset, z, rear=0.0):
        out = []
        for x, y in top:
            sg = 1 if y > 0 else -1
            out.append((x - (inset if x > ARC_X else 0), y - sg * min(inset, abs(y)), z + rear * min(max((-0.25 - x) / 0.45, 0), 1)))
        return out
    if lod < 2:
        prof = [(0.07, 0.40, 0.10), (0.015, 0.42, 0.10), (0.0, 0.50, 0.04), (0.0, 0.745, 0.0), (0.02, 0.785, 0.0), (0.12, 0.79, 0.0)]
    else:
        prof = [(0.02, 0.41, 0.10), (0.0, 0.78, 0.0), (0.12, 0.79, 0.0)]
    rings = [ring(*p) for p in prof]
    k = len(top)
    v = [p for r in rings for p in r]
    f = [[l * k + i + 1, l * k + i, (l + 1) * k + i, (l + 1) * k + i + 1] for l in range(len(rings) - 1) for i in range(k - 1)]
    a, b, c = (v[i] for i in f[k // 2][:3])                                         # outward means +x at the middle
    if (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]) < 0:
        f = [q[::-1] for q in f]
    if painted:
        m.add(v, f, mat=MAT, uvs=[[plain_low(v[i]) for i in q] for q in f], closed=False)
    else:
        m.add(v, f, "black", closed=False)
    m.box((-0.45, 0, 0.60), (0.50, 2.12, 0.24), "black")                            # solid core, hides the open back
    if lod >= 2:
        return
    hi = lod == 0
    dark = "black" if painted else "frame"
    for y, w in ((0.0, 0.28), (-0.25, 0.15), (0.25, 0.15), (-0.83, 0.17), (0.83, 0.17)):
        m.box((0.0, y, 0.655), (0.012, w, 0.095), dark, 0.004 if hi else 0)
    for sg in (-1, 1):
        m.box((0.0, sg * 0.57, 0.62), (0.006, 0.008, 0.30), dark)                   # joints between the three sections
        m.box((-0.56, sg * (HW + 0.016), 0.80), (0.26, 0.07, 0.03), "alu", 0.008 if hi else 0)       # tread ahead of the wheel
    m.box((0.004, 0, 0.50), (0.012, 0.305, 0.152), "white")
    for i in range(4 if hi else 0):
        m.cyl((0.0, -0.36 + i * 0.24, 0.455), (0.008, -0.36 + i * 0.24, 0.455), 0.012, 8, "steel")


def sides(m, lod, back, high):
    if lod == 3:
        return
    hi, day = lod == 0, back > -2.0
    c = 0.008 if hi else 0
    for s in (-1, 1):
        y = s * HW
        n = [16, 8, 4][lod]
        a0, a1 = math.radians(27), math.radians(133)                                # rubber arch lip and liner
        arc = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        pt = lambda a, yy, r=ARCH_R: (ARCH_C[0] + r * math.cos(a), yy, ARCH_C[1] + r * math.sin(a))
        m.tube([pt(a, y + s * 0.004) for a in arc], 0.034, 6 if hi else 4, "black")
        if lod < 2:
            v = [pt(a, yy, ARCH_R + 0.004) for yy in (y - s * 0.01, y - s * 0.42) for a in arc]
            f = [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)]
            m.add(v, f if s < 0 else [q[::-1] for q in f], "black", closed=False)
        if lod > 1:
            continue
        for x in (-1.19,) + (() if day else (-1.575,)):                             # grab rails
            o = y + s * 0.075
            m.tube([(x, o, 1.47), (x, o, 2.54)], 0.016, 8 if hi else 4)
            for z in (1.50, 2.02, 2.51):
                m.box((x, y + s * 0.035, z), (0.055, 0.075, 0.045), "alu", 0.01 if hi else 0)
        m.box((-1.02, y + s * 0.008, 1.565), (0.11, 0.02, 0.11), "chrome", c)       # door latch
        m.box((-1.02, y + s * 0.019, 1.555), (0.07, 0.01, 0.06), "black", 0.003 if hi else 0)
        m.box((-0.48, y - s * 0.004, 1.24), (0.30, 0.022, 0.20), "black", 0.006 if hi else 0)        # step pocket ahead of the wheel
        m.box((-0.48, y + s * 0.004, 1.145), (0.27, 0.03, 0.02), "alu")
        m.box((-1.24, y + s * 0.006, 1.305), (0.17, 0.018, 0.042), "chrome", 0.004 if hi else 0)     # blank nameplate
        P.marker(m, (-1.66 if day else -1.84, y, 1.31), lod, "amber", "y" if s > 0 else "-y")
        for z in (1.62, 2.10):                                                      # door hinges
            m.cyl((-0.312, y + s * 0.010, z - 0.05), (-0.312, y + s * 0.010, z + 0.05), 0.013, 8 if hi else 5, "chrome")
        if s < 0:                                                                   # kerb window low in the right door
            m.box((-0.45, y + s * 0.002, 1.70), (0.20, 0.018, 0.34), "black", 0.007 if hi else 0)
            m.box((-0.45, y + s * 0.010, 1.70), (0.155, 0.010, 0.29), "frame", 0.004 if hi else 0)
        if day:
            continue
        x0, x1 = back + 0.32, back + 0.86 if high else back + 0.60                  # baggage door
        r, pts = 0.05, []
        for cx, cz, q in ((x1 - r, 1.94 - r, 0), (x0 + r, 1.94 - r, 90), (x0 + r, 1.51 + r, 180), (x1 - r, 1.51 + r, 270)):
            pts += [(cx + r * math.cos(math.radians(q + i * 30)), y + s * 0.002, cz + r * math.sin(math.radians(q + i * 30))) for i in range(4)]
        m.tube(pts + pts[:1], 0.010, 5 if hi else 3, "black")
        m.box((x0 + 0.06, y + s * 0.006, 1.72), (0.05, 0.02, 0.08), "chrome", c)
        xv, zv = back + 0.36, 2.58 if high else 2.28                                # bunk vent door
        m.box((xv, y + s * 0.004, zv), (0.14, 0.020, 0.27), "chrome", 0.009 if hi else 0)
        m.box((xv, y + s * 0.011, zv), (0.11, 0.014, 0.24), "alu", 0.006 if hi else 0)
        if s > 0 and high:                                                          # bunk window on the left
            m.box((-2.10, y + s * 0.003, 2.16), (0.32, 0.016, 0.36), "black", 0.007 if hi else 0)
            m.box((-2.10, y + s * 0.012, 2.16), (0.32, 0.010, 0.014), "frame")
    if day and hi:                                                                  # rear window
        m.box((back - 0.002, 0, 2.52), (0.016, 1.20, 0.42), "black", 0.006)


def roof_kit(m, lod, high):
    if lod >= 2:
        return
    hi = lod == 0
    for y in (-0.88, -0.16, 0.0, 0.16, 0.88):                                       # lamps along the top of the brow
        m.box((-0.285, y, 2.992), (0.10, 0.095, 0.045), "amber", 0.014 if hi else 0)
    if not high:
        n, z = 14 if hi else 6, ZROOF + 0.09
        for y in (-0.52, 0.52):
            m.cyl((-0.95, y, z), (-0.52, y, z), 0.017, n, "chrome", r1=0.026)
            m.cyl((-0.52, y, z), (-0.40, y, z), 0.026, n, "chrome", r1=0.075)
            m.cyl((-0.404, y, z), (-0.399, y, z), 0.060, n, "black")
            for x in (-0.56, -0.88):
                m.box((x, y, ZROOF + 0.045), (0.04, 0.035, 0.09), "chrome")
    if hi:
        for s in (-1, 1):
            m.tube([(-0.50, s * (HW + 0.01), 2.70), (-0.50, s * (HW + 0.07), 2.76), (-0.50, s * (HW + 0.09), 3.65)], 0.005, 4, "black")


def build(lod=0, style="standard"):
    K = sys.modules[__name__]
    st = STYLES[style]
    back, day, high = st["back"], style == "daycab", st["high"]
    body, chas, lines, wheels = Mesh("cab_body"), Mesh("chassis"), Mesh("air_lines"), []
    outline = KC.cab_shell(body, lod, back, K)
    if lod == 0:
        KC.window_seals(body, outline, back, K)
    KC.brow(body, outline, lod, back, K)
    if high:
        raised_roof(body, lod)
    front_fascia(body, lod)
    sides(body, lod, back, high)
    KC.shared(body, lambda t: T.mirrors(t, lod), 0.02, hw=HW)
    roof_kit(body, lod, high)
    KC.shared(body, lambda t: T.interior(t, lod, False), 0.06, hw=HW)
    bumper(body, lod, high)
    rears, fw_x = T.chassis(chas, lines, lod, st["wb"], True, False, back, st["stacks"], st["top"], True, st["tank"], AXLE, -3.47)
    P.axle_set(wheels, "steer", AXLE, lod, False, 1.03)
    for i, x in enumerate(rears):
        P.axle_set(wheels, f"drive{i + 1}", x, lod, True, 1.08)
    info = {"fifth_wheel_x": fw_x, "coupling_z": T.COUPLING_Z, "wheelbase_m": round(st["wb"], 3), "cab_back_x": back,
            "frame_end_x": rears[-1] - 0.85, "axles_x": [AXLE] + rears, "tandem": True,
            "roof": "raised" if high else "flat", "cab": "day" if day else "sleeper", "air_socket": [back - 0.03, 0, 1.62]}
    return [body, chas] + ([lines] if lod == 0 else []) + wheels, info
