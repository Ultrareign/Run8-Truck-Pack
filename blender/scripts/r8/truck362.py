"""Peterbilt 362 cabover. Dimension sources and confidence: research/trucks/peterbilt-362.md.

x = 0 at the front face of the bumper, +X forward. build.py moves the origin to the ground
point under the fifth-wheel coupling. Cab proportions are ratios to tyre diameter averaged
from two third-party side drawings and cross-checked on photos.
"""
import math
from .geo import Mesh, smooth
from . import parts as P

IN = 0.0254
WB = {"short": 176 * IN, "standard": 204 * IN, "long": 220 * IN}
FRONT_AXLE_X = -0.70
CAB_FRONT, CAB_BACK, DAY_BACK = -0.10, -110 * IN, -54 * IN   # BBC is measured from the bumper
HW = 48 * IN                  # half of the 96 in cab width
Z0, ZW0, ZW1, ZROOF = 0.92, 2.21, 2.77, 2.93
ZBELT, ZSH = 2.13, 2.80       # rake starts, roof edge starts to round
RAKE = 0.21
ARCH_R, ARCH_C = 0.62, (FRONT_AXLE_X, P.TIRE_R)
RF, RB = 0.26, 0.07           # plan corner radii
COUPLING_Z = 49 * IN
DOOR_X, DOOR_Z = (-1.16, -0.38), (1.42, 2.84)
DOOR_WIN = (-1.04, -0.44)
BAGGAGE = (-2.38, -1.28, 1.47, 1.97)
GRILLE = (0.82, 1.86, 0.78)   # bottom, top, width
# paint layout read by tex.py; every cabover defines the same names
VTOP = ZROOF                  # height at the top of the cab texture
PAINT_DZ, PAINT_GRILLE = 0.0, 0.41
NAME = (-2.16, 2.28, 0.98)    # sleeper lettering: x, z, width
DOOR_TEXT = (-0.72, 0.0)      # door lettering: x, height offset
WEDGE_TOP = 9.0               # the rear wedge stripe runs to the roof
JOINT_X, SIDE_SEAM_Z = -1.21, 1.40
FACE_SEAMS = (0.90, 2.14, 1.51, 0.40)   # corner panel |y|, its top, level seam z, its inner |y|
RIVET_Z, RIVET_X = (2.155, 2.83, 1.43, 0.99), (-1.24, -2.45, -2.73)


def cab_outline(lod):
    """Closed plan outline from back centre: left side, front, right side, back centre."""
    nc = [5, 4, 2, 1][lod]
    pts = []

    def arc(cx, cy, r, a0, a1):
        for i in range(nc + 1):
            a = a0 + (a1 - a0) * i / nc
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))

    side_x = [-2.4, -1.9, -1.5, -1.28, -1.16, -1.04, -0.94, -0.83, -0.72, -0.61, -0.52, -0.44]
    if lod >= 2:
        side_x = [-1.28, -1.04, -0.72, -0.44]
    front_y = [0.93, 0.89, 0.6, 0.3, 0.035, -0.035, -0.3, -0.6, -0.89, -0.93]
    q = math.pi / 2
    pts.append((CAB_BACK, 0.0))
    arc(CAB_BACK + RB, HW - RB, RB, 2 * q, q)
    pts += [(x, HW) for x in side_x]
    arc(CAB_FRONT - RF, HW - RF, RF, q, 0)
    pts += [(CAB_FRONT, y) for y in front_y]
    arc(CAB_FRONT - RF, -(HW - RF), RF, 0, -q)
    pts += [(x, -HW) for x in reversed(side_x)]
    arc(CAB_BACK + RB, -(HW - RB), RB, -q, -2 * q)
    pts.append((CAB_BACK, 0.0))
    return pts


def outline_s(outline):
    s = [0.0]
    for a, b in zip(outline, outline[1:]):
        s.append(s[-1] + math.dist(a, b))
    return s


def day_outline(lod):
    """Day-cab outline plus texture coordinates borrowed from the sleeper cab, so one livery
    fits both. The unused sleeper strip collapses into a 5 mm seam ahead of the rear corner."""
    ref = cab_outline(lod)
    s = outline_s(ref)
    cut = DAY_BACK + RB + 0.005
    s_at = {}
    for (a, b), (sa, sb) in zip(zip(ref, ref[1:]), zip(s, s[1:])):
        if abs(a[1]) > HW - 1e-6 and abs(b[1]) > HW - 1e-6 and min(a[0], b[0]) <= cut <= max(a[0], b[0]):
            s_at[a[1] > 0] = sa + (sb - sa) * (cut - a[0]) / (b[0] - a[0])
    pts, us, shift = [], [], DAY_BACK - CAB_BACK
    for (x, y), u in zip(ref, s):
        if x <= CAB_BACK + RB + 1e-6:
            if y < 0 and not any(p == (cut, -HW) for p in pts):
                pts.append((cut, -HW))
                us.append(s_at[False])
            pts.append((x + shift, y))
            us.append(u)
        elif x > cut:
            if y > 0 and not any(p == (cut, HW) for p in pts):
                pts.append((cut, HW))
                us.append(s_at[True])
            pts.append((x, y))
            us.append(u)
    return pts, us


def z_levels(lod):
    if lod >= 2:
        return [Z0, 1.16, ZW0, ZW1, ZROOF - 0.08, ZROOF]
    return [Z0, 1.02, 1.14, 1.26, 1.46, 1.68, 1.9, 2.05, ZBELT, ZW0, 2.3, 2.5, 2.67, ZW1, 2.81, 2.85, 2.89, 2.915, ZROOF]


def cab_point(p, z):
    """Outline point lifted to height z with windshield rake and a rounded roof edge."""
    x, y = p[0], p[1]
    w = min(max((x - (CAB_FRONT - 0.6)) / 0.6, 0), 1)
    x -= max(0.0, z - ZBELT) * RAKE * w
    if z > ZSH:
        t = (z - ZSH) / (ZROOF - ZSH)
        inset = 0.11 * (1 - math.sqrt(max(0.0, 1 - t * t)))
        y *= (HW - inset) / HW
        x += -inset if p[0] > CAB_FRONT - 0.5 else (inset if p[0] < CAB_BACK + 0.1 or DAY_BACK - 0.01 < p[0] < DAY_BACK + RB + 0.001 else 0)
    return (x, y, z)


def is_glass(a, b, z0, z1):
    x, y = (a[0] + b[0]) / 2, abs((a[1] + b[1]) / 2)
    if not ZW0 < (z0 + z1) / 2 < ZW1:
        return False
    if x > CAB_FRONT - RF + 0.02:  # split windshield and curved corner panes
        return 0.05 < y < 0.89 or (y > 0.93 and x > CAB_FRONT - 0.2)
    return y > HW - 0.02 and DOOR_WIN[0] < x < DOOR_WIN[1]


def cab_shell(m, lod, day):
    ref = cab_outline(lod)
    total = outline_s(ref)[-1]
    outline, s = day_outline(lod) if day else (ref, outline_s(ref))
    n = len(outline) - 1
    zs = z_levels(lod)

    def fixed(i, z):
        """Cab point, pushed out to the wheel-arch circle when it falls inside."""
        p = list(cab_point(outline[i % n], z))
        dx, dz = p[0] - ARCH_C[0], p[2] - ARCH_C[1]
        d = math.hypot(dx, dz)
        inside = abs(p[1]) > HW - 0.05 and d < ARCH_R - 1e-4
        if inside:
            p[0], p[2] = ARCH_C[0] + dx / d * ARCH_R, ARCH_C[1] + dz / d * ARCH_R
        return tuple(p), inside

    verts, faces, uvs = [], [], []
    for k in range(len(zs) - 1):
        for i in range(n):
            corners = [(i + 1, k), (i, k), (i, k + 1), (i + 1, k + 1)]
            pts = [fixed(ci, zs[ck]) for ci, ck in corners]
            if all(p[1] for p in pts):
                continue
            quad = [p[0] for p in pts]
            if is_glass(outline[i], outline[i + 1], zs[k], zs[k + 1]):
                on_side = abs(outline[i][1]) > HW - 0.001 and outline[i][0] < CAB_FRONT - RF
                sy = 1 if outline[i][1] > 0 else -1
                quad = [(p[0], p[1] - sy * 0.022, p[2]) if on_side else (p[0] - 0.018, p[1], p[2]) for p in quad]
                if lod < 2:
                    m.add(quad, [[0, 1, 2, 3]], mat="glass", uvs=[[(1, 0), (0, 0), (0, 1), (1, 1)]], closed=False)
                else:
                    m.add(quad, [[0, 1, 2, 3]], "black", closed=False)
                continue
            o = len(verts)
            verts += quad
            faces.append([o, o + 1, o + 2, o + 3])
            strip = abs(s[i + 1] - s[i]) > 0.9 and abs(outline[i][0] - outline[i + 1][0]) < 0.02  # day-cab seam
            u_strip = s[i] if outline[i][0] > outline[i + 1][0] else s[i + 1]
            uvs.append([((u_strip if strip else s[ci]) / total, (p[2] - Z0) / (ZROOF - Z0)) for (ci, _), p in zip(corners, quad)])
    m.add(verts, faces, mat="cab", uvs=uvs, closed=False)
    roof = [cab_point(p, ZROOF) for p in outline[:-1]][::-1]
    m.add(roof, [list(range(n))], mat="cab", closed=False, uvs=[[plain_uv(p) for p in roof]])
    floor = [cab_point(p, Z0 + 0.3) for p in outline[:-1]]
    m.add(floor, [list(range(n))], "black", closed=False)
    return outline


def plain_uv(p):
    """A stripe-free patch of the livery (roof edge at the back of the cab)."""
    return (0.004 + 0.012 * (p[1] + HW) / (2 * HW), 0.98 + 0.012 * ((-p[0]) / 3.2))


def window_seals(m, outline):
    for y0, y1 in ((0.035, 0.89), (-0.89, -0.035), (0.93, HW), (-HW, -0.93)):
        row = [p for p in outline if p[0] > CAB_FRONT - 0.21 and y0 - 1e-3 <= p[1] <= y1 + 1e-3]
        lo = [cab_point(p, ZW0) for p in row]
        hi = [cab_point(p, ZW1) for p in row]
        m.tube(lo + hi[::-1] + [lo[0]], 0.016, 5, "black")
    a, b = DOOR_WIN
    for y in (HW, -HW):
        loop = [cab_point((x, y), z) for x, z in ((a, ZW0), (b, ZW0), (b, ZW1), (a, ZW1), (a, ZW0))]
        m.tube(loop, 0.018, 5, "black")
        vent = b - 0.17  # division bar of the front quarter light
        m.tube([cab_point((vent, y), ZW0), cab_point((vent, y), ZW1)], 0.012, 4, "black")


def visor(m, outline, lod):
    """Bright sun visor that wraps the windshield header."""
    if lod == 3:
        return
    row = [p for p in outline if p[0] > CAB_FRONT - RF - 0.1]
    rings = []
    for z, out in ((ZSH + 0.06, 0.012), (ZW1 + 0.03, 0.075), (ZW1 - 0.035, 0.15)):
        ring = []
        for p in row:
            q = cab_point(p, z)
            f = min(max((p[0] - (CAB_FRONT - RF - 0.1)) / 0.36, 0), 1)
            ring.append((q[0] + 0.004 + out * f, q[1] * (1 + 0.016 * (1 - f) + 0.004), q[2]))
        rings.append(ring)
    k = len(row)
    verts = [p for r in rings for p in r]
    under = [(x - 0.012, y, z - 0.010) for x, y, z in verts]
    f = [[l * k + i, l * k + i + 1, (l + 1) * k + i + 1, (l + 1) * k + i] for l in range(2) for i in range(k - 1)]
    lip = [[2 * k + i, 2 * k + i + 1, 5 * k + i + 1, 5 * k + i] for i in range(k - 1)]
    m.add(verts + under, f + lip + [[i + 3 * k for i in q][::-1] for q in f], "chrome", closed=False)


def fairing(m, lod):
    """Raised aerodynamic roof cap over the sleeper."""
    nx = [16, 11, 6, 3][lod]
    x0, x1 = -1.0, CAB_BACK + 0.02
    verts = []
    # superellipse section: flat top, upright sides, soft shoulders
    ns = [18, 14, 10, 4][lod]
    ang = [math.pi - math.pi * j / ns for j in range(ns + 1)]
    section = [(math.copysign(abs(math.cos(a)) ** 0.42, math.cos(a)), abs(math.sin(a)) ** 0.5) for a in ang]
    section[0], section[-1] = (-1, 0), (1, 0)
    for i in range(nx):
        t = i / (nx - 1)
        h = 0.05 + 0.68 * math.sin(min(t / 0.62, 1.0) * math.pi / 2) ** 1.2
        w = (HW - 0.24) + 0.16 * min(t / 0.5, 1.0)
        for fy, fz in section:
            verts.append((x0 + (x1 - x0) * t, fy * w, ZROOF - 0.01 + fz * h))
    k = ns + 1
    faces = [[i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j] for i in range(nx - 1) for j in range(k - 1)]
    faces += [list(range(k))[::-1], [(nx - 1) * k + j for j in range(k)]]
    faces += [[i * k, (i + 1) * k, (i + 1) * k + k - 1, i * k + k - 1] for i in range(nx - 1)]
    m.add(verts, faces, mat="cab", uvs=[[plain_uv(verts[i]) for i in f] for f in faces])


def front_fascia(m, lod):
    fx, hi = CAB_FRONT, lod == 0
    # tall two-panel grille in a chrome surround
    g0, g1, gw = GRILLE
    fr = 0.045
    gc = (g0 + g1) / 2
    m.box((fx + 0.005, 0, gc), (0.03, gw - 0.04, g1 - g0 - 0.04), "black")
    if lod < 3:
        for y in (-gw / 2 + fr / 2, 0.0, gw / 2 - fr / 2):
            m.box((fx + 0.03, y, gc), (0.05, fr, g1 - g0), "chrome", 0.012 if hi else 0)
        for z in (g0 + fr / 2, g1 - fr / 2):
            m.box((fx + 0.028, 0, z), (0.046, gw, fr), "chrome", 0.012 if hi else 0)
    if lod < 2:
        half = gw / 2 - 0.075
        for s in (-1, 1):
            rows = 24 if hi else 12
            for i in range(rows):
                m.box((fx + 0.024, s * (0.03 + half / 2), g0 + 0.07 + i * (g1 - g0 - 0.14) / (rows - 1)), (0.008, half, 0.009), "steel")
            for i in range(8 if hi else 4):
                m.box((fx + 0.027, s * (0.055 + i * (0.041 if hi else 0.09)), gc), (0.006, 0.006, g1 - g0 - 0.1), "steel")
    # dark gap between cab floor and bumper
    m.box((fx - 0.05, 0, 0.84), (0.05, 2.1, 0.2), "black")
    if lod >= 2:
        return
    # maker's oval, deliberately without logo artwork
    n, zb = (20 if hi else 8), 1.99
    ang = [i * math.tau / n for i in range(n)]
    face = [(fx + 0.018, 0.14 * math.cos(a), zb + 0.055 * math.sin(a)) for a in ang]
    rim = [(fx + 0.012, 0.16 * math.cos(a), zb + 0.072 * math.sin(a)) for a in ang]
    back = [(fx - 0.002, 0.165 * math.cos(a), zb + 0.077 * math.sin(a)) for a in ang]
    ring = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    m.add(back + rim, ring, "chrome", closed=False)
    m.add(rim + face, ring, "chrome", closed=False)
    m.add(face, [list(range(n))], "redpaint", closed=False)
    for s in (-1, 1):
        y, zh = s * 0.80, 1.07
        m.box((fx + 0.012, y, zh), (0.05, 0.42, 0.21), "chrome", 0.025 if hi else 0)
        m.box((fx + 0.03, y, zh), (0.02, 0.38, 0.165), "black", 0.006 if hi else 0)
        for dy in (-0.092, 0.092):
            m.box((fx + 0.04, y + dy, zh), (0.02, 0.165, 0.125), "lens", 0.008 if hi else 0)
        # wrap-around turn signal ahead of the door
        m.box((-0.32, s * (HW + 0.012), 1.36), (0.13, 0.06, 0.08), "amber", 0.015 if hi else 0)
        m.tube([(fx, s * 0.40, 2.0), (fx + 0.055, s * 0.42, 2.01), (fx + 0.055, s * 0.58, 2.01), (fx, s * 0.60, 2.0)],
               0.013, 5 if hi else 3)
        if hi:
            def on_glass(yy, z, off=0.02):
                return (cab_point((fx, yy), z)[0] + off, yy, z)
            m.tube([on_glass(s * 0.12, 2.17), on_glass(s * 0.34, 2.24), on_glass(s * 0.52, 2.40)], 0.008, 4, "black")
            m.tube([on_glass(s * 0.36, 2.26, 0.004), on_glass(s * 0.62, 2.56, 0.004)], 0.012, 4, "black")


def bumper(m, lod, half=1.215, z0=0.34, z1=0.75, rise=0.14):
    ys = [-half, -half + 0.035, -0.72, 0.72, half - 0.035, half]
    xs = [-0.10, -0.035, 0.0, 0.0, -0.035, -0.10]
    ins = [-0.13, -0.10, -0.07, -0.07, -0.10, -0.13]
    poly = list(zip(xs, ys)) + [(x, y * 0.985) for x, y in reversed(list(zip(ins, ys)))]
    n = len(poly)

    def low(y):  # the lower edge rises toward the ends
        return z0 + rise * max(0.0, abs(y) - 0.72) / (half - 0.72)
    rings = [[(x - 0.018, y, low(y)) for x, y in poly], [(x, y, low(y) + 0.03) for x, y in poly],
             [(x, y, z1) for x, y in poly], [(x - 0.018, y, z1 + 0.03) for x, y in poly]]
    verts = [p for r in rings for p in r]
    faces = [[l * n + i, l * n + (i + 1) % n, (l + 1) * n + (i + 1) % n, (l + 1) * n + i] for l in range(3) for i in range(n)]
    for l in (0, 3):  # caps as a strip, because the lower edge is not flat
        for i in range(5):
            q = [l * n + i, l * n + i + 1, l * n + n - 2 - i, l * n + n - 1 - i]
            faces.append(q[::-1] if l == 0 else q)
    m.add(verts, faces, "chrome")
    if lod < 2:
        hi = lod == 0
        for s in (-1, 1):
            m.box((0, s * 0.62, 0.66), (0.012, 0.22, 0.10), "black", 0.004 if hi else 0)
            m.cyl((-0.01, s * 0.45, 0.46), (0.006, s * 0.45, 0.46), 0.05, 14 if hi else 8, "black")
            if hi:
                for zb in (0.45, 0.70):
                    m.cyl((0, s * 0.33, zb), (0.012, s * 0.33, zb), 0.014, 8, "steel")
        m.box((0.002, 0, 0.47), (0.012, 0.305, 0.152), "white")
        m.box((0, 0, 0.68), (0.012, 0.17, 0.08), "black")


def doors_and_access(m, lod, day):
    hi = lod == 0
    c = 0.008 if hi else 0
    for s in (-1, 1):
        y = s * HW
        if lod < 2:
            rails = [(-1.225, 1.50, 2.45)] + ([] if day else [(-1.57, 1.10, 2.80)])
            for x, z0, z1 in rails:
                o = y + s * 0.07
                m.tube([(x, y, z0), (x, o, z0 + 0.05), (x, o, z1 - 0.05), (x, y, z1)], 0.016, 6 if hi else 4)
            m.box((-1.08, y + s * 0.012, 1.62), (0.07, 0.035, 0.12), "chrome", c)              # door latch
            m.box((-0.72, y + s * 0.015, 1.34), (0.58, 0.035, 0.07), "alu", 0.01 if hi else 0)  # sill step
            m.box((-1.30 if day else -1.42, y + s * 0.006, 1.10), (0.10 if day else 0.46, 0.02, 0.15), "chrome", c)
            if not day:
                m.box((-1.42, y + s * 0.014, 1.10), (0.42, 0.012, 0.11), "black", 0.004 if hi else 0)
                m.box((-2.25, y + s * 0.008, 2.56), (0.12, 0.02, 0.24), "chrome", c)            # bunk vent
                for i in range(5):
                    P.marker(m, (-1.12 - i * 0.30, y, 1.385), lod, "amber", "y" if s > 0 else "-y")
        if lod < 2:
            for z in (1.62, 2.02, 2.62):  # exposed door hinges
                m.cyl((-0.365, y + s * 0.012, z - 0.045), (-0.365, y + s * 0.012, z + 0.045), 0.014, 8 if hi else 5, "chrome")
            if not day:
                x0, x1, z0, z1 = BAGGAGE
                r, pts = 0.07, []
                for cx, cz, a0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
                    pts += [(cx + r * math.cos(math.radians(a0 + k * 30)), y + s * 0.002, cz + r * math.sin(math.radians(a0 + k * 30)))
                            for k in range(4)]
                m.tube(pts + [pts[0]], 0.010, 5 if hi else 3, "black")
                for x in (x0 + 0.2, x1 - 0.2):
                    m.box((x, y + s * 0.01, z0 + 0.06), (0.09, 0.025, 0.04), "chrome", c)
                for i in range(7):
                    m.box((-2.25, y + s * 0.02, 2.47 + i * 0.03), (0.09, 0.008, 0.012), "black")
        if lod < 3:
            n = 14 if hi else 6
            arc = [math.radians(42 + 96 * i / n) for i in range(n + 1)]
            m.tube([(ARCH_C[0] + ARCH_R * math.cos(a), y, ARCH_C[1] + ARCH_R * math.sin(a)) for a in arc], 0.026, 6 if hi else 4, "black")
        # wheel-well liner so the arch is not open to the interior
        if lod < 2:
            n = 10 if hi else 5
            arc = [math.radians(42 + 96 * i / n) for i in range(n + 1)]
            v = [(ARCH_C[0] + ARCH_R * math.cos(a), yy, ARCH_C[1] + ARCH_R * math.sin(a)) for yy in (y, y - s * 0.45) for a in arc]
            f = [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)]
            m.add(v, f if s < 0 else [q[::-1] for q in f], "black", closed=False)


def mirrors(m, lod):
    hi = lod == 0
    for s in (-1, 1):
        yb, yo, x = s * HW, s * (HW + 0.25), -0.52
        if lod < 2:
            m.tube([(-0.46, yb, 2.83), (x, yo, 2.79), (x, yo, 1.99), (-0.40, yb, 1.95)], 0.015, 6 if hi else 4)
        m.box((x, yo, 2.52), (0.08, 0.19, 0.46), "chrome", 0.03 if hi else 0)
        if lod < 2:
            m.box((x - 0.038, yo, 2.52), (0.012, 0.155, 0.41), "lens")
            m.box((x, yo, 2.14), (0.07, 0.17, 0.17), "chrome", 0.03 if hi else 0)
            m.box((x - 0.034, yo, 2.14), (0.01, 0.13, 0.13), "lens")
        if hi:
            m.tube([(x, yo, 2.42), (-0.62, yb, 2.36)], 0.010, 5, "chrome")


def roof_kit(m, lod):
    if lod >= 2:
        return
    xr = -0.56
    for y in (-0.98, -0.22, 0.0, 0.22, 0.98):
        P.marker(m, (xr + 0.06, y, ZROOF - 0.012), lod, "amber", "z")
    n = 14 if lod == 0 else 6
    for s in (-1, 1):  # trumpet air horns
        y, z = s * 0.52, ZROOF + 0.09
        m.cyl((xr - 0.35, y, z), (xr, y, z), 0.025, n, "chrome", r1=0.04)
        m.cyl((xr, y, z), (xr + 0.13, y, z), 0.04, n, "chrome", r1=0.085)
        for dx in (-0.30, -0.08):
            m.box((xr + dx, y, ZROOF + 0.03), (0.05, 0.05, 0.08), "chrome")
        if lod == 0:
            m.tube([(-0.50, s * HW, 2.55), (-0.50, s * 1.42, 2.58), (-0.50, s * 1.42, 3.65)], 0.006, 4, "black")


def interior(m, lod, day):
    if lod > 1:
        return
    hi = lod == 0
    c = 0.05 if hi else 0
    m.box((-0.42, 0, 2.04), (0.30, 2.2, 0.24), "frame", c)
    wall = DAY_BACK + 0.04 if day else -1.30
    m.box((wall, 0, 2.05), (0.05, 2.3, 1.6), "interior")
    m.box((-0.80, 0, 1.55), (0.95, 0.72, 0.60), "interior", 0.08 if hi else 0)  # doghouse over the engine
    for s in (-1, 1):
        m.box((-0.92, s * 0.70, 1.80), (0.48, 0.52, 0.15), "interior", c)
        m.box((-1.14, s * 0.70, 2.14), (0.13, 0.50, 0.68), "interior", c)
        if lod < 2:
            m.box((-1.16, s * 0.70, 2.55), (0.09, 0.28, 0.18), "interior", 0.04)          # headrest
            m.box((-0.92, s * 0.70, 1.48), (0.36, 0.36, 0.5), "frame", 0.02)
            m.box((-0.76, s * (HW - 0.05), 1.85), (0.62, 0.04, 0.42), "interior", 0.015)  # door trim
            m.box((-0.80, s * (HW - 0.11), 1.98), (0.36, 0.09, 0.05), "black", 0.015)
            m.box((-0.43, s * 0.55, ZW1 - 0.02), (0.05, 0.62, 0.13), "interior", 0.012)   # sun shade
    if hi:
        c0, r = (-0.68, 0.70, 2.19), 0.23
        ring = [(c0[0] - 0.12 * math.cos(a), c0[1] + r * math.sin(a), c0[2] + r * 0.6 * math.cos(a)) for a in [i * math.tau / 20 for i in range(21)]]
        m.tube(ring, 0.015, 6, "black")
        for a in (0.5, 2.6, 4.7):
            m.tube([c0, (c0[0] - 0.12 * math.cos(a), c0[1] + r * math.sin(a), c0[2] + r * 0.6 * math.cos(a))], 0.010, 4, "black")
        m.tube([c0, (-0.48, 0.70, 2.02)], 0.03, 6, "black")
        m.box((-0.575, 0.70, 2.10), (0.02, 0.55, 0.13), "black", 0.006)
        for i in range(6):
            m.cyl((-0.585, 0.48 + i * 0.088, 2.10), (-0.592, 0.48 + i * 0.088, 2.10), 0.034, 10, "white")
        m.tube([(-0.86, 0.22, 1.84), (-0.84, 0.25, 2.08)], 0.012, 5, "chrome")
        m.box((-0.84, 0.25, 2.11), (0.05, 0.05, 0.07), "black", 0.015)
        if day:
            m.box((DAY_BACK - 0.004, 0, 2.48), (0.014, 1.30, 0.44), "black", 0.004)
            m.tube([(DAY_BACK - 0.01, a, b) for a, b in ((-0.65, 2.26), (0.65, 2.26), (0.65, 2.70), (-0.65, 2.70), (-0.65, 2.26))], 0.014, 5, "alu")


def airline(m, a, b, sag, lod=0):
    """Three service lines between gladhand sockets a and b (each the middle line's end)."""
    a, b = [list(p) for p in (a, b)]
    for y, sw in ((0.16, "redpaint"), (0.0, "black"), (-0.16, "black")):
        pts = []
        for i in range(9):
            t = i / 8
            p = [a[k] + (b[k] - a[k]) * t for k in range(3)]
            p[1] += y
            p[2] -= sag * 4 * t * (1 - t)
            pts.append(p)
        m.tube(smooth(pts, 3), 0.014, 5, sw)


def chassis(m, lines, lod, wb, tandem, day, back=None, stacks=(-1, 1), stack_top=3.72, cleaners=True, tank_x=-2.52, axle_x=FRONT_AXLE_X, box_x=-1.56):
    """Frame, axles, tanks and exhaust. The other cabovers pass their own cab back, stacks, tank, axle and battery box."""
    hi = lod == 0
    back = back or (DAY_BACK if day else CAB_BACK)
    rear_c = axle_x - wb
    rears = [rear_c + 0.66, rear_c - 0.66] if tandem else [rear_c]
    end = rears[-1] - 0.85
    fw_x = rear_c + (0.25 if tandem else 0.3)
    P.frame_rails(m, -0.17, end, 0.90, lod)
    sx = back - 0.2
    n = [20, 14, 8, 5][lod]
    tank_z, tank_r = 0.66, 0.31
    for s in (-1, 1):
        P.fuel_tank(m, tank_x, s, lod, 1.24, tank_r, tank_z, 0.89)
        if s in stacks:
            m.cyl((sx, s * 1.05, 1.45), (sx, s * 1.05, 2.60), 0.095, n, "chrome")   # muffler shield
            m.cyl((sx, s * 1.05, 2.60), (sx, s * 1.05, stack_top), 0.064, n, "chrome")
        m.box((box_x, s * 0.94, 0.62), (0.44, 0.50, 0.54), "alu", 0.03 if hi else 0)  # battery box and step
    if lod == 3:
        return rears, fw_x
    P.axle_beam(m, axle_x, lod)
    for x in rears:
        P.axle_beam(m, x, lod, drive=True)
    P.fifth_wheel(m, fw_x, COUPLING_Z, lod)
    for s in (-1, 1):
        y = s * 1.05
        P.mudflap(m, rears[-1] - 0.66, s * 0.93, lod)
        if s in stacks:
            m.tube(smooth([(sx + 0.1, s * 0.5, 0.95), (sx, s * 0.85, 1.08), (sx, y, 1.22), (sx, y, 1.47)], 4 if hi else 1), 0.06, max(5, n // 2), "steel")
        if cleaners and not day:  # external air cleaner behind the sleeper
            m.cyl((back - 0.2, s * 0.62, 1.75), (back - 0.2, s * 0.62, 2.62), 0.15, n, "chrome")
            m.cyl((back - 0.2, s * 0.62, 2.62), (back - 0.2, s * 0.62, 2.72), 0.10, n, "black", r1=0.13)
        if lod < 2:
            for z, w in ((0.36, 0.42), (0.90, 0.44)):  # battery-box treads
                m.box((box_x, s * 1.215, z), (w, 0.09, 0.035), "alu", 0.008 if hi else 0)
            for z in (0.40, 0.78):  # tank steps
                m.box((tank_x + 0.47, s * 1.205, z), (0.36, 0.11, 0.035), "alu", 0.008 if hi else 0)
        P.marker(m, (end, s * 0.43, 0.9), lod, "red", "-x")
        if hi:
            for i, l in enumerate((1.02, 0.86, 0.62)):  # steer leaf springs
                m.box((axle_x - 0.04, s * 0.43, 0.66 - i * 0.022), (l, 0.09, 0.018), "frame")
            for i in range(12 if s in stacks else 0):  # heat-shield slots
                m.box((sx, y + s * 0.093, 1.54 + i * 0.09), (0.08, 0.008, 0.028), "black")
            for z in (1.55, 2.5) if s in stacks else ():
                m.box((sx + 0.1, y - s * 0.02, z), (0.2, 0.04, 0.05), "frame")
                m.cyl((sx, y, z - 0.02), (sx, y, z + 0.02), 0.100, 16, "steel")
            for x in (box_x - 0.12, box_x + 0.12):  # battery-box latches and lid line
                m.box((x, s * 1.195, 0.74), (0.04, 0.02, 0.08), "chrome", 0.006)
            m.box((box_x, s * 1.192, 0.80), (0.42, 0.008, 0.012), "black")
            for i in range(3):  # tail lamps
                P.marker(m, (end + 0.02, s * (0.62 + i * 0.12), 0.9), 0, "red", "-x")
            m.box((end + 0.03, s * 0.74, 0.9), (0.03, 0.42, 0.13), "frame", 0.006)
            for x in rears:  # torque rods and hangers
                m.cyl((x + 0.55, s * 0.2, 0.80), (x, s * 0.12, 0.72), 0.025, 8, "steel")
            for x in (tank_x - 0.45, tank_x + 0.45):
                m.box((x, s * 0.56, 0.72), (0.08, 0.24, 0.34), "frame", 0.01)
    if lod < 2:
        gap = back - (rears[0] + P.TIRE_R)
        deck = min(0.9, gap - 0.45)
        m.box((back - 0.42 - deck / 2, 0, 1.055), (deck, 0.95, 0.03), "alu", 0.008 if hi else 0)
        for i in range(8 if hi else 0):
            m.box((back - 0.42 - deck * (i + 0.5) / 8, 0, 1.074), (0.02, 0.9, 0.01), "steel")
        m.cyl((back - 0.03, 0.30, 1.55), (back - 0.03, 0.30, 2.2), 0.02, 6, "frame")
        for x in (rears[0] + 0.72, rears[0] + 1.02):
            m.cyl((x, -0.3, 0.70), (x, 0.3, 0.70), 0.13, 14 if hi else 8, "black")
        m.box((-1.25, 0, 0.95), (1.5, 0.62, 0.62), "frame", 0.05 if hi else 0)  # engine / gearbox mass
        m.box((-0.28, 0, 1.22), (0.08, 0.72, 0.72), "black", 0.02 if hi else 0)  # radiator core
        m.cyl((-2.0, 0, 0.8), (rears[0], 0, 0.62), 0.055, 10 if hi else 5, "steel")
        m.box((back - 0.012, 0, 1.62), (0.024, 0.52, 0.16), "frame", 0.006 if hi else 0)  # gladhand panel
    if hi:
        m.box((-1.25, 0, 0.56), (0.75, 0.42, 0.2), "black", 0.05)  # oil pan
        a = (back - 0.03, 0, 1.62)
        airline(lines, a, (a[0] - 0.10, 0, 1.98), 0.42)
    return rears, fw_x


def build(lod=0, wheelbase="standard", tandem=True, roof="raised", day=False):
    wb = WB[wheelbase]
    body, chas, lines, wheels = Mesh("cab_body"), Mesh("chassis"), Mesh("air_lines"), []
    outline = cab_shell(body, lod, day)
    if lod == 0:
        window_seals(body, outline)
    visor(body, outline, lod)
    front_fascia(body, lod)
    doors_and_access(body, lod, day)
    mirrors(body, lod)
    roof_kit(body, lod)
    interior(body, lod, day)
    bumper(body, lod)
    if roof == "raised" and not day:
        fairing(body, lod)
    rears, fw_x = chassis(chas, lines, lod, wb, tandem, day)
    P.axle_set(wheels, "steer", FRONT_AXLE_X, lod, False, 1.05)
    for i, x in enumerate(rears):
        P.axle_set(wheels, f"drive{i + 1}", x, lod, True, 1.08)
    back = DAY_BACK if day else CAB_BACK
    info = {"fifth_wheel_x": fw_x, "coupling_z": COUPLING_Z, "wheelbase_m": round(wb, 3), "cab_back_x": back,
            "frame_end_x": rears[-1] - 0.85, "axles_x": [FRONT_AXLE_X] + rears, "tandem": tandem, "roof": roof,
            "cab": "day" if day else "sleeper", "air_socket": [back - 0.03, 0, 1.62]}
    return [body, chas] + ([lines] if lod == 0 else []) + wheels, info
