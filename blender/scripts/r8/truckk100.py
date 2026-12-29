"""Kenworth K100E cabover (1984 on). Sources and confidence: research/trucks/kenworth-k100.md.

x = 0 at the front face of the bumper, +X forward. Proportions come from two third-party 1986
drawings, scaled by the cab width that a licence plate gives in a straight-on photo.
Frame, axles, bumper section and interior are shared with the 362.
"""
import math
import sys
from .geo import Mesh
from . import parts as P
from . import truck362 as T

IN = 0.0254
HW = 1.17                                       # half of the 92 in cab width
CAB_FRONT, BOW = -0.05, 0.035                   # face at the centreline, and how far it falls back at the sides
RF, RB = 0.17, 0.07
ARC_X = CAB_FRONT - BOW * ((HW - RF) / HW) ** 2 - RF
Z0, ZSILL, ZROOF = 0.85, 1.09, 2.89             # lower edge ahead of and behind the wheel, roof
ZBELT, ZW0, ZW1, ZSH = 2.02, 2.09, 2.67, 2.79
RAKE = 0.19
ARCH_C, ARCH_R = (T.FRONT_AXLE_X, P.TIRE_R), 0.575
DOOR_X, DOOR_Z, DOOR_WIN = (-1.12, -0.32), (1.29, 2.74), (-1.06, -0.38)
BAGGAGE = (-1.86, -1.24, 1.32, 1.88)
SHELL = (0.81, 1.80, 1.89, 0.45)                # grille shell: bottom, shoulder, crown, half width
# read by the shared cabover functions below, which take the truck module as K
MAT, GLASS_ARC, SEAL_BARS, SEAL_Y = "cabk100", (75, 70, 50, 0), (0.96, HW - RF), HW - 0.004
LEVELS = ([1.18, 1.32, 1.5, 1.7, 1.88, ZBELT, ZW0, 2.3, 2.5, ZW1, ZSH, 2.83, 2.86, 2.88, ZROOF], [ZBELT, ZW0, ZW1, 2.85, ZROOF])
BROW = [(2.875, 0.00), (2.845, 0.055), (2.79, 0.11), (2.725, 0.155), (2.70, 0.160), (2.70, 0.135), (2.735, 0.02)]
STYLES = {  # back of cab, wheelbase, tank centre, exhaust sides and height
    "standard": dict(back=-110 * IN, wb=204 * IN, tank=-2.52, stacks=(-1, 1), top=3.80, high=True),
    "flat": dict(back=-90 * IN, wb=184 * IN, tank=-2.42, stacks=(-1,), top=3.45, high=False),
    "daycab": dict(back=-50 * IN, wb=152 * IN, tank=-2.40, stacks=(-1,), top=3.45, high=False),
}
CAB_BACK = STYLES["standard"]["back"]           # the texture is laid out on the longest cab
# paint layout read by tex.py
VTOP = 3.50
PAINT_DZ, PAINT_GRILLE = 0.10, 0.47
NAME = (-1.535, 2.155, 0.62)  # between the grab rails
DOOR_TEXT = (-0.72, -0.10)
WEDGE_TOP = 2.86                                # stops at the Aerodyne seam
JOINT_X, SIDE_SEAM_Z = -1.19, 1.20
FACE_SEAMS = (0.90, 2.02, 1.29, 0.47)
RIVET_Z, RIVET_X = (2.035, 2.76, 1.225, 1.265, 2.825), (-1.215, -1.95, -2.15, -2.73)


def cab_outline(lod):
    """Closed plan outline from back centre: left side, front, right side, back centre."""
    nc, q, half = [5, 4, 2, 1][lod], math.pi / 2, []
    side = [-2.2, -1.75, -1.35, -1.06, -0.94, -0.82, -0.70, -0.60, -0.50, -0.38, -0.30]
    if lod >= 2:
        side = [-1.35, -1.06, -0.70, -0.38]
    half += [(CAB_BACK + RB + RB * math.cos(a), HW - RB + RB * math.sin(a)) for a in (2 * q - q * i / nc for i in range(nc + 1))]
    half += [(x, HW) for x in side]
    half += [(ARC_X + RF * math.cos(a), HW - RF + RF * math.sin(a)) for a in (q - q * i / nc for i in range(nc + 1))]
    half += [(CAB_FRONT - BOW * (y / HW) ** 2, y) for y in ((0.96, 0.6, 0.3, 0.03) if lod < 2 else (0.96, 0.03))]
    return [(CAB_BACK, 0.0)] + half + [(x, -y) for x, y in reversed(half)] + [(CAB_BACK, 0.0)]


outline_s = T.outline_s


def cut_outline(lod, back, K):
    """Outline for a shorter cab plus texture lengths borrowed from the long one, so one livery fits all.
    What is cut away collapses into a 5 mm seam ahead of the rear corner."""
    ref = K.cab_outline(lod)
    s = outline_s(ref)
    if abs(back - K.CAB_BACK) < 1e-6:
        return ref, s
    cut, shift, pts, us = back + K.RB + 0.005, back - K.CAB_BACK, [], []

    def at(sign):
        for (a, b), (sa, sb) in zip(zip(ref, ref[1:]), zip(s, s[1:])):
            if a[1] * sign > K.HW - 1e-6 and b[1] * sign > K.HW - 1e-6 and min(a[0], b[0]) <= cut <= max(a[0], b[0]):
                return sa + (sb - sa) * (cut - a[0]) / (b[0] - a[0])
    done = set()
    for (x, y), u in zip(ref, s):
        corner = x <= K.CAB_BACK + K.RB + 1e-6
        if not corner and x <= cut:
            continue
        if y > 0 and not corner and 1 not in done:
            done.add(1)
            pts.append((cut, K.HW))
            us.append(at(1))
        if y < 0 and corner and -1 not in done:
            done.add(-1)
            pts.append((cut, -K.HW))
            us.append(at(-1))
        pts.append((x + shift if corner else x, y))
        us.append(u)
    return pts, us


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
    """Bottom of the skin: level behind the axle, following the wheel arch down ahead of it."""
    dx = x - ARCH_C[0]
    if dx <= 0:
        return ZSILL
    return min(ZSILL, max(Z0, ARCH_C[1] + math.sqrt(max(0.0, ARCH_R ** 2 - dx * dx))))


def is_glass(a, b, z0, z1, arc_end):
    if not ZW0 < (z0 + z1) / 2 < ZW1:
        return False
    x, y = (a[0] + b[0]) / 2, abs(a[1] + b[1]) / 2
    if min(abs(a[1]), abs(b[1])) > HW - 1e-6:
        return DOOR_WIN[0] < x < DOOR_WIN[1]
    if x < -0.5:
        return False
    return 0.03 < y < 0.96 or (y > HW - RF and max(abs(a[1]), abs(b[1])) < arc_end)


def uv_at(s, z):
    return (s, (z - Z0) / (VTOP - Z0))


def plain_uv(p):
    """A stripe-free patch of the livery, high on the back of the cab."""
    return (0.004 + 0.012 * (p[1] + HW) / (2 * HW), 0.98 + 0.012 * (min(-p[0], 3.2) / 3.2))


def cab_shell(m, lod, back, K):
    ref = K.cab_outline(lod)
    total = outline_s(ref)[-1]
    outline, s = cut_outline(lod, back, K)
    n = len(outline) - 1
    zs = K.LEVELS[lod > 1]
    arc_end = K.HW - K.RF + K.RF * math.sin(math.radians(K.GLASS_ARC[lod]))
    verts, faces, uvs = [], [], []
    for k in range(len(zs)):
        for i in range(n):
            pts = []
            for ci, ck in ((i + 1, k - 1), (i, k - 1), (i, k), (i + 1, k)):
                p = outline[ci]
                z = zs[ck] if ck >= 0 else (K.lower_edge(p[0]) if abs(p[1]) > K.HW - K.RF - 1e-6 else (K.ZSILL if p[0] < -0.5 else K.Z0))
                pts.append((K.cab_point(p, z, back), ci))
            quad = [p[0] for p in pts]
            if k and K.is_glass(outline[i], outline[i + 1], zs[k - 1], zs[k], arc_end):
                side = abs(outline[i][1]) > K.HW - 1e-6 and abs(outline[i + 1][1]) > K.HW - 1e-6
                sy = 1 if outline[i][1] > 0 else -1
                quad = [(x, y - sy * 0.020, z) if side else (x - 0.014, y * 0.994, z) for x, y, z in quad]
                m.add(quad, [[0, 1, 2, 3]], "black", mat="glass" if lod < 2 else None,
                      uvs=[[(1, 0), (0, 0), (0, 1), (1, 1)]] if lod < 2 else None, closed=False)
                continue
            strip = s[i + 1] - s[i] > 0.3 and abs(outline[i][0] - outline[i + 1][0]) < 0.02 and abs(outline[i][1]) > K.HW - 0.01
            u0 = s[i] if outline[i][0] > outline[i + 1][0] else s[i + 1]    # the seam keeps the colour beside it
            o = len(verts)
            verts += quad
            faces.append([o, o + 1, o + 2, o + 3])
            uvs.append([K.uv_at((u0 if strip else s[ci]) / total, p[2]) for p, ci in pts])
    m.add(verts, faces, mat=K.MAT, uvs=uvs, closed=False)
    roof = [K.cab_point(p, K.ZROOF, back) for p in outline[:-1]][::-1]
    m.add(roof, [list(range(n))], mat=K.MAT, closed=False, uvs=[[K.plain_uv(p) for p in roof]])
    m.add([K.cab_point(p, K.ZSILL + 0.06, back) for p in outline[:-1]], [list(range(n))], "black", closed=False)
    return outline


def brow(m, outline, lod, back, K):
    """Roof brow: part of the cab on a K100, it curls forward and down over the windshield."""
    row = [p for p in outline if p[0] > -0.42]
    prof = K.BROW
    if lod >= 2:
        prof = [prof[i] for i in (0, 3, 5, 6)]
    rings = []
    for z, out in prof:
        ring = []
        for p in row:
            q = K.cab_point(p, z, back)
            f = min(max((p[0] + 0.42) / 0.30, 0), 1)
            edge = 0.006 + 0.022 * f * min(out / 0.1, 1)
            ring.append((q[0] + out * f, q[1] * (1 + edge / K.HW), q[2] + (1 - f) * 0.02))
        rings.append(ring)
    k = len(row)
    v = [p for r in rings for p in r]
    f = [[l * k + i, (l + 1) * k + i, (l + 1) * k + i + 1, l * k + i + 1] for l in range(len(rings) - 1) for i in range(k - 1)]
    a, b, c = (v[i] for i in f[k // 2][:3])                       # orient outward: the first band faces up
    nz = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if nz < 0:
        f = [q[::-1] for q in f]
    m.add(v, f, mat=K.MAT, uvs=[[K.plain_uv(v[i]) for i in q] for q in f], closed=False)


def aerodyne(m, lod, back):
    """Raised Aerodyne roof: V-shaped prow with two swept windows, then slanted shoulders onto a full-width box."""
    ref = cab_outline(0)
    s_ref = outline_s(ref)
    total = s_ref[-1]

    def side_u(x, sign):
        x = max(x, CAB_BACK + RB)                                                   # stay on the flat of the side
        for (a, b), (sa, sb) in zip(zip(ref, ref[1:]), zip(s_ref, s_ref[1:])):
            if a[1] * sign > HW - 1e-6 and b[1] * sign > HW - 1e-6 and min(a[0], b[0]) <= x <= max(a[0], b[0]):
                return (sa + (sb - sa) * (x - a[0]) / (b[0] - a[0])) / total
    w, r = HW + 0.003, 0.05
    A0, A1, C1 = (-0.36, 0, 2.885), (-0.66, 0, 3.31), (-1.24, 0, 3.43)
    B0, B1 = (-1.00, HW - 0.07, 2.875), (-1.137, 0.74, 3.37)      # B1 lies in the plane of the other three
    W0, F = (-1.02, w, 2.78), (-1.60, w, 3.08)
    G, H, R1 = (back + r, w, 3.08), (back + r, 0.78, 3.39), (back + r, 0, 3.44)
    Gb, Hb, Rb = (back, w - r, 3.06), (back, 0.76, 3.35), (back, 0, 3.40)
    GL, GbL = (back + r, w, 2.78), (back, w - r, 2.78)
    polys = [([A0, A1, B1, B0], 0), ([A1, C1, B1], 0), ([B0, B1, F], 0), ([W0, B0, F], 1), ([W0, F, G, GL], 1),
             ([F, B1, H, G], 0), ([B1, C1, R1, H], 0), ([G, H, Hb, Gb], 0), ([H, R1, Rb, Hb], 0), ([GL, G, Gb, GbL], 1),
             ([GbL, Gb, Hb, Rb, (back, 0, 2.78)], 0)]

    def normal(a, b, c):
        e, f = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        return (e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0])
    for sign in (1, -1):
        for poly, side in polys:
            v = [(x, y * sign, z) for x, y, z in poly]
            mid = [sum(p[i] for p in v) / len(v) - (-1.6, 0, 2.9)[i] for i in range(3)]
            if sum(a * b for a, b in zip(normal(*v[:3]), mid)) < 0:
                v = v[::-1]
            uv = [uv_at(side_u(x, sign), z) for x, y, z in v] if side else [plain_uv(p) for p in v]
            m.add(v, [list(range(len(v)))], mat="cabk100", uvs=[uv], closed=False)
        # window in the prow face, laid just above the skin
        flip = lambda p: (p[0], p[1] * sign, p[2])
        out = normal(flip(A0), flip(B0), flip(A1))
        ln = math.sqrt(sum(q * q for q in out)) * (1 if out[0] > 0 else -1)
        out = [q / ln for q in out]

        def on(u, t, off):
            lo = [A0[i] + (B0[i] - A0[i]) * u for i in range(3)]
            up = [A1[i] + (B1[i] - A1[i]) * u for i in range(3)]
            p = flip([lo[i] + (up[i] - lo[i]) * t for i in range(3)])
            return tuple(p[i] + out[i] * off for i in range(3))
        k = 4 if lod == 0 else 1
        ring = []
        for cu, ct, q in ((0.80, 0.80, 0), (0.09, 0.80, 90), (0.09, 0.24, 180), (0.74, 0.24, 270)):
            for i in range(k):
                a = math.radians(q + (90 * i / (k - 1) if k > 1 else 45))
                ring.append((cu + 0.05 * math.cos(a), ct + 0.08 * math.sin(a)))
        for sw, mat, off in (("black", None, 0.014), ("black", "glass", 0.020)):
            if mat and lod >= 2:
                continue
            v = [on(u, t, off) for u, t in ring]
            idx = list(range(len(v)))
            if normal(v[0], v[k], v[2 * k])[0] < 0:
                idx.reverse()
            m.add(v, [idx], sw, mat=mat, uvs=[[(0.5, 0.5)] * len(v)] if mat else None, closed=False)
        if lod < 2:
            v = [on(u, t, 0.018) for u, t in ring]
            m.tube(v + v[:1], 0.012, 5 if lod == 0 else 3, "black")


def window_seals(m, outline, back, K):
    lift = lambda p, z: K.cab_point(p, z, back)
    for s in (1, -1):
        row = [p for p in outline if p[0] > -0.35 and getattr(K, "SEAL_IN", 0.03) - 1e-6 <= p[1] * s and abs(p[1]) < K.SEAL_Y]
        row.sort(key=lambda p: p[1] * s)
        lo, hi = [lift(p, K.ZW0) for p in row], [lift(p, K.ZW1) for p in row]
        m.tube(lo + hi[::-1] + [lo[0]], 0.017, 5, "black")
        for y in K.SEAL_BARS:                                                   # corner glass division
            p = min(row, key=lambda q: abs(q[1] * s - y))
            m.tube([lift(p, K.ZW0), lift(p, K.ZW1)], 0.012, 4, "black")
        a, b, y = *K.DOOR_WIN, s * K.HW
        m.tube([lift((x, y), z) for x, z in ((a, K.ZW0), (b, K.ZW0), (b, K.ZW1), (a, K.ZW1), (a, K.ZW0))], 0.017, 5, "black")
        m.tube([lift((b - 0.19, y), K.ZW0), (b - 0.20, y, K.ZW1)], 0.011, 4, "chrome")   # vent window bar


def shell_line(half, shoulder, crown, bottom, n):
    """Kenworth grille arch: straight sides, tight shoulders, shallow crown."""
    r = 0.09
    pts = [(half, bottom)]
    pts += [(half - r + r * math.cos(a), shoulder - r + r * math.sin(a)) for a in [i / n * math.radians(64) for i in range(n + 1)]]
    y1, z1 = pts[-1]                                                                # the crown is level at the centre
    pts += [(y1 * (1 - t), z1 + (crown - z1) * (1 - (1 - t) ** 2)) for t in ([0.25, 0.5, 0.75, 1.0] if n > 1 else [1.0])]
    return pts + [(-y, z) for y, z in reversed(pts[:-1])]


def front_fascia(m, lod):
    fx, hi = CAB_FRONT, lod == 0
    z0, zsh, zc, hw = SHELL
    n = 5 if hi else (2 if lod == 1 else 1)
    outer = shell_line(hw, zsh, zc, z0, n)
    inner = shell_line(hw - 0.055, zsh - 0.045, zc - 0.05, z0 + 0.03, n)
    k, x1 = len(outer), fx + 0.055
    v = [(fx - 0.02, y, z) for y, z in outer] + [(x1, y * 0.985, z - 0.005) for y, z in outer]
    v += [(x1, y, z) for y, z in inner] + [(fx + 0.012, y, z) for y, z in inner]
    f = [[l * k + i, l * k + i + 1, (l + 1) * k + i + 1, (l + 1) * k + i] for l in range(3) for i in range(k - 1)]
    m.add(v, [q[::-1] for q in f], "chrome", closed=False)
    ztop = 1.66                                                                     # screen top; plate above it
    m.add([(fx + 0.014, y, z) for y, z in inner], [list(range(k))], "alu" if lod < 3 else "chrome", closed=False)
    w = hw - 0.055
    m.box((fx + 0.018, 0, (z0 + ztop) / 2), (0.02, 2 * w - 0.01, ztop - z0), "black")
    m.box((x1 - 0.02, 0, z0 + 0.02), (0.04, 2 * w + 0.02, 0.04), "chrome", 0.01 if hi else 0)
    if lod < 3:
        m.box((fx + 0.040, 0, (z0 + ztop) / 2), (0.022, 0.026, ztop - z0), "chrome", 0.006 if hi else 0)
        m.box((fx + 0.034, 0, ztop), (0.022, 2 * w, 0.026), "chrome", 0.006 if hi else 0)
    if lod < 2:
        rows, g = 26 if hi else 12, w - 0.03
        for s in (-1, 1):
            for i in range(rows):
                m.box((fx + 0.032, s * (0.02 + g / 2), z0 + 0.06 + i * (ztop - z0 - 0.09) / (rows - 1)), (0.008, g, 0.010), "steel")
            for i in range(7 if hi else 3):
                m.box((fx + 0.034, s * (0.055 + i * (0.052 if hi else 0.13)), (z0 + ztop) / 2), (0.006, 0.006, ztop - z0 - 0.06), "steel")
            for i in range(3 if hi else 0):                                         # round holes in the top plate
                m.cyl((fx + 0.012, s * (0.13 + i * 0.09), 1.725), (fx + 0.018, s * (0.13 + i * 0.09), 1.725), 0.026, 12, "black")
        m.box((fx + 0.050, 0, zc - 0.085), (0.03, 0.055, 0.15), "chrome", 0.012 if hi else 0)   # blank crest, no logo
        m.box((fx + 0.068, 0, zc - 0.080), (0.008, 0.036, 0.11), "redpaint", 0.003 if hi else 0)
    m.box((fx - 0.09, 0, 0.83), (0.06, 2.0, 0.16), "black")                         # gap between cab and bumper
    if lod >= 2:                                                                    # hides the inside of the skirt ahead of the wheel
        m.box((fx - 0.12, 0, 1.0), (0.10, 2.12, 0.30), "black")
    face = lambda y: CAB_FRONT - BOW * (y / HW) ** 2
    for s in (-1, 1):
        y, z = s * 0.80, 0.965
        x = face(y)
        if lod == 2:
            m.box((x + 0.01, y, z), (0.04, 0.36, 0.13), "lens")
        if lod >= 2:
            continue
        m.box((x + 0.008, y, z), (0.05, 0.42, 0.20), "chrome", 0.022 if hi else 0)
        m.box((x + 0.026, y, z), (0.02, 0.385, 0.165), "black", 0.006 if hi else 0)
        for dy in (-0.093, 0.093):
            m.box((x + 0.036, y + dy, z), (0.02, 0.17, 0.118), "lens", 0.008 if hi else 0)
        yh = s * 0.55                                                               # wash handles under the glass
        m.tube([(face(yh), yh - 0.11, 1.975), (face(yh) + 0.05, yh - 0.095, 1.97), (face(yh) + 0.05, yh + 0.095, 1.97), (face(yh), yh + 0.11, 1.975)],
               0.012, 5 if hi else 3)
        if hi:
            on = lambda yy, zz, off: (face(yy) - max(0, zz - ZBELT) * RAKE + off, yy, zz)
            m.tube([on(s * 0.20, 2.045, 0.02), on(s * 0.36, 2.15, 0.03), on(s * 0.56, 2.28, 0.03)], 0.008, 4, "black")
            m.tube([on(s * 0.30, 2.17, 0.004), on(s * 0.80, 2.38, 0.004)], 0.012, 4, "black")
            m.cyl(on(s * 0.20, 2.045, -0.005), on(s * 0.20, 2.045, 0.03), 0.022, 8, "black")
    if hi:                                                                          # cowl louvre on the right of the face
        for i in range(6):
            m.box((face(0.72) + 0.004, -0.72, 1.44 + i * 0.024), (0.014, 0.28, 0.010), "black")


def doors_and_sides(m, lod, back, high):
    if lod == 3:
        return
    hi, day = lod == 0, back > -1.5
    c = 0.008 if hi else 0
    for s in (-1, 1):
        y = s * HW
        n = [14, 7, 4][lod]
        a0, a1 = math.radians(38), math.radians(158)                                # rubber fender lip and liner
        arc = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        pt = lambda a, yy, r=ARCH_R: (ARCH_C[0] + r * math.cos(a), yy, ARCH_C[1] + r * math.sin(a))
        m.tube([pt(a, y - s * 0.005) for a in arc], 0.024, 6 if hi else 4, "black")
        if lod < 2:
            v = [pt(a, yy, ARCH_R + 0.004) for yy in (y - s * 0.01, y - s * 0.42) for a in arc]
            f = [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)]
            m.add(v, f if s < 0 else [q[::-1] for q in f], "black", closed=False)
        if lod > 1:
            continue
        for x, z1 in ((-1.17, 2.52),) + (() if day else ((-1.90, 2.52),)):          # full-height grab rails
            o = y + s * 0.075
            m.tube([(x, o, 1.10), (x, o, z1)], 0.016, 8 if hi else 4)
            for z in (1.13, 1.80, z1 - 0.03):
                m.box((x, y + s * 0.035, z), (0.055, 0.075, 0.045), "alu", 0.01 if hi else 0)
        for x, z in [(-1.02, 1.45)] + ([] if day else [(-1.74, 1.60)]):             # shield-shaped latches
            m.box((x, y + s * 0.008, z), (0.085, 0.02, 0.13), "chrome", c)
            m.box((x, y + s * 0.019, z - 0.01), (0.05, 0.01, 0.07), "black", 0.003 if hi else 0)
        m.box((-0.76, y + s * 0.004, 1.185), (0.36, 0.022, 0.10), "alu", c)         # step recess below the door
        m.box((-0.76, y + s * 0.012, 1.18), (0.31, 0.014, 0.065), "black", 0.003 if hi else 0)
        m.box((-0.45, y + s * 0.004, 1.185), (0.18, 0.016, 0.05), "chrome", 0.004 if hi else 0)   # blank nameplate
        m.box((-0.285, y + s * 0.04, 1.72), (0.085, 0.09, 0.115), "amber", 0.018 if hi else 0)    # turn signal
        if not day:
            for i in range(3):
                P.marker(m, (-1.32 - i * 0.40, y, 1.145), lod, "amber", "y" if s > 0 else "-y")
            for z in (2.36,) + ((2.93,) if high else ()):                           # bunk vent doors
                m.box((-1.45, y + s * 0.004, z), (0.13, 0.024, 0.26), "chrome", 0.010 if hi else 0)
                m.box((-1.45, y + s * 0.012, z), (0.10, 0.016, 0.23), "alu", 0.007 if hi else 0)
            if hi:
                x0, x1, z0, z1 = BAGGAGE
                m.tube([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), (x0, y, z0)], 0.006, 4, "black")
                for z in (z0 + 0.1, z1 - 0.1):
                    m.cyl((x1 + 0.02, y + s * 0.008, z - 0.04), (x1 + 0.02, y + s * 0.008, z + 0.04), 0.011, 6, "steel")
        for z in (1.50, 2.00):                                                      # door hinges
            m.cyl((-0.312, y + s * 0.010, z - 0.05), (-0.312, y + s * 0.010, z + 0.05), 0.013, 8 if hi else 5, "chrome")
        # rail over the door that carries the mirror arm
        m.tube([(-0.44, y, 2.765), (-0.46, y + s * 0.06, 2.775), (-1.10, y + s * 0.06, 2.775), (-1.12, y, 2.765)], 0.017, 6 if hi else 4)


def shared(m, build, dz, dx=0.0, hw=HW):
    """Reuse a 362 part, narrowed to this cab and shifted by dx and dz."""
    t = Mesh("tmp")
    build(t)
    k, o = hw / T.HW, len(m.v)
    for p in t.v:
        q = p.copy()
        q.x, q.y, q.z = q.x + dx, q.y * k, q.z + dz
        m.v.append(q)
    for key in t.mats:
        if key not in m.mats:
            m.mats.append(key)
    m.f += [[i + o for i in f] for f in t.f]
    m.uv += t.uv
    m.m += [m.mats.index(t.mats[i]) for i in t.m]


def roof_kit(m, lod, high):
    if lod >= 2:
        return
    hi = lod == 0
    n, zr = 14 if hi else 6, ZROOF - 0.005
    for y in (-0.92, -0.25, 0.0, 0.25, 0.92):
        if high:                                                                    # flush lamps on the brow
            m.box((-0.085 - 0.02 * abs(y), y, 2.838), (0.16, 0.055, 0.045), "amber", 0.014 if hi else 0)
        else:                                                                       # bullet lamps, tail to the rear
            m.cyl((-0.42, y, zr + 0.055), (-0.62, y, zr + 0.030), 0.036, 10 if hi else 6, "chrome", r1=0.008)
            m.cyl((-0.42, y, zr + 0.055), (-0.385, y, zr + 0.055), 0.036, 10 if hi else 6, "amber", r1=0.020)
            m.box((-0.46, y, zr + 0.02), (0.06, 0.03, 0.05), "chrome")
    # air horns: length, y, nose x, height, scale
    horns = ((0.46, 0.98, -0.50, 0.07, 0.8), (0.36, 0.84, -0.50, 0.07, 0.8)) if high else ((0.62, -0.54, -0.36, 0.10, 1), (0.62, 0.54, -0.36, 0.10, 1))
    for L, y, x, dz, q in horns:
        z = zr + dz
        m.cyl((x - L, y, z), (x - 0.12, y, z), 0.017 * q, n, "chrome", r1=0.026 * q)
        m.cyl((x - 0.12, y, z), (x, y, z), 0.026 * q, n, "chrome", r1=0.075 * q)
        m.cyl((x - 0.004, y, z), (x + 0.001, y, z), 0.060 * q, n, "black")
        for dx in (-0.16, -L + 0.05):
            m.box((x + dx, y, (z + zr) / 2), (0.04, 0.035, z - zr), "chrome")
    if hi:
        for s in (-1, 1):
            m.tube([(-0.62, s * (HW + 0.06), 2.775), (-0.62, s * (HW + 0.10), 3.55)], 0.005, 4, "black")


def intake(m, lod, back):
    """Intake pipe up the left rear corner with a rain cap, as on the 1986 drawings."""
    n = [18, 10, 6, 4][lod]
    x, y = back - 0.17, 0.98
    m.cyl((x, y, 1.42), (x, y, 2.98), 0.085, n, "black")
    m.cyl((x, y, 2.98), (x, y, 3.03), 0.10, n, "black", r1=0.17)
    m.cyl((x, y, 3.03), (x, y, 3.10), 0.17, n, "black", r1=0.14)
    if lod < 2:
        m.cyl((x, y, 1.15), (x, y, 1.42), 0.15, n, "black")
        for z in (1.75, 2.55):
            m.box((x + 0.09, y, z), (0.18, 0.05, 0.05), "frame")
            m.cyl((x, y, z - 0.02), (x, y, z + 0.02), 0.092, n, "steel")


def build(lod=0, style="standard"):
    st = STYLES[style]
    back, day, high = st["back"], style == "daycab", st["high"]
    K = sys.modules[__name__]
    body, chas, lines, wheels = Mesh("cab_body"), Mesh("chassis"), Mesh("air_lines"), []
    outline = cab_shell(body, lod, back, K)
    if lod == 0:
        window_seals(body, outline, back, K)
    brow(body, outline, lod, back, K)
    if high:
        aerodyne(body, lod, back)
    front_fascia(body, lod)
    doors_and_sides(body, lod, back, high)
    shared(body, lambda t: T.mirrors(t, lod), -0.12)
    roof_kit(body, lod, high)
    shared(body, lambda t: T.interior(t, lod, day), -0.13, back - T.DAY_BACK if day else 0.0)
    T.bumper(body, lod, half=1.20, z0=0.36, z1=0.75, rise=0.05)
    rears, fw_x = T.chassis(chas, lines, lod, st["wb"], True, day, back, st["stacks"], st["top"], high, st["tank"])
    if not high:
        intake(chas, lod, back)
    P.axle_set(wheels, "steer", T.FRONT_AXLE_X, lod, False, 1.03)
    for i, x in enumerate(rears):
        P.axle_set(wheels, f"drive{i + 1}", x, lod, True, 1.08)
    info = {"fifth_wheel_x": fw_x, "coupling_z": T.COUPLING_Z, "wheelbase_m": round(st["wb"], 3), "cab_back_x": back,
            "frame_end_x": rears[-1] - 0.85, "axles_x": [T.FRONT_AXLE_X] + rears, "tandem": True,
            "roof": "aerodyne" if high else "flat", "cab": "day" if day else "sleeper", "air_socket": [back - 0.03, 0, 1.62]}
    return [body, chas] + ([lines] if lod == 0 else []) + wheels, info
