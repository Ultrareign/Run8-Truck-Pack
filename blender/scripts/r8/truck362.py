"""Peterbilt 362 cabover. Dimension sources and confidence: research/trucks/peterbilt-362.md.

x = 0 at the front face of the bumper, +X forward. build.py moves the origin to the ground
point under the fifth-wheel coupling.
"""
import math
from .geo import Mesh, smooth
from . import parts as P

IN = 0.0254
WB = {"short": 176 * IN, "standard": 204 * IN, "long": 220 * IN}
FRONT_AXLE_X = -1.36          # bumper to steer axle, photo estimate
CAB_FRONT, CAB_BACK = -0.20, -0.20 - 110 * IN
HW = 48 * IN                  # half of the 96 in cab width
Z0, ZW0, ZW1, ZROOF = 0.98, 2.36, 3.00, 3.22
ARCH_R, ARCH_C = 0.66, (FRONT_AXLE_X, P.TIRE_R)
RF, RB = 0.26, 0.07           # plan corner radii
COUPLING_Z = 49 * IN
DOOR_X = (-1.42, -0.50)
DOOR_WIN = (-1.22, -0.60)


def cab_outline(lod):
    """Closed plan outline from back centre: left side, front, right side, back centre."""
    nc = [5, 3, 1, 1][lod]
    pts = []

    def arc(cx, cy, r, a0, a1):
        for i in range(nc + 1):
            a = a0 + (a1 - a0) * i / nc
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))

    side_x = [-2.45, -1.99, -1.82, -1.66, -1.51, -1.42, -1.36, -1.22, -1.06, -0.91, -0.78, -0.71, -0.60, -0.50]
    if lod >= 2:
        side_x = [-1.99, -1.66, -1.22, -0.71, -0.60]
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


def z_levels(lod):
    if lod >= 2:
        return [Z0, 1.19, ZW0, ZW1, ZROOF - 0.08, ZROOF]
    return [Z0, 1.08, 1.19, 1.32, 1.5, 1.72, 1.95, 2.18, 2.30, ZW0, 2.45, 2.68, 2.90, ZW1, 3.08, 3.14, 3.19, ZROOF]


def cab_point(p, z):
    """Outline point lifted to height z with windshield rake and a rounded roof edge."""
    x, y = p[0], p[1]
    w = min(max((x - (CAB_FRONT - 0.6)) / 0.6, 0), 1)
    x -= max(0.0, z - 2.28) * 0.11 * w
    if z > 3.08:
        t = (z - 3.08) / (ZROOF - 3.08)
        inset = 0.09 * (1 - math.sqrt(max(0.0, 1 - t * t)))
        y *= (HW - inset) / HW
        x += -inset if p[0] > CAB_FRONT - 0.5 else (inset if p[0] < CAB_BACK + 0.1 else 0)
    return (x, y, z)


def outline_s(outline):
    s = [0.0]
    for a, b in zip(outline, outline[1:]):
        s.append(s[-1] + math.dist(a, b))
    return s


def is_glass(a, b, z0, z1):
    x, y = (a[0] + b[0]) / 2, abs((a[1] + b[1]) / 2)
    if not ZW0 < (z0 + z1) / 2 < ZW1:
        return False
    if x > CAB_FRONT - RF + 0.02:  # split windshield and curved corner panes
        return 0.05 < y < 0.89 or (y > 0.93 and x > CAB_FRONT - 0.2)
    return y > HW - 0.02 and DOOR_WIN[0] < x < DOOR_WIN[1]


def cab_shell(m, lod):
    outline = cab_outline(lod)
    n = len(outline) - 1
    s = outline_s(outline)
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
            uvs.append([(s[ci] / s[-1], (p[2] - Z0) / (ZROOF - Z0)) for (ci, _), p in zip(corners, quad)])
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
        m.tube([(a, y, ZW0), (b, y, ZW0), (b, y, ZW1), (a, y, ZW1), (a, y, ZW0)], 0.018, 5, "black")


def fairing(m, lod):
    """Raised aerodynamic roof cap over the sleeper."""
    nx = [16, 7, 4, 3][lod]
    x0, x1 = -0.95, CAB_BACK + 0.02
    verts = []
    # superellipse section: flat top, upright sides, soft shoulders
    ns = [18, 10, 8, 4][lod]
    ang = [math.pi - math.pi * j / ns for j in range(ns + 1)]
    section = [(math.copysign(abs(math.cos(a)) ** 0.42, math.cos(a)), abs(math.sin(a)) ** 0.5) for a in ang]
    section[0], section[-1] = (-1, 0), (1, 0)
    for i in range(nx):
        t = i / (nx - 1)
        h = 0.05 + 0.68 * math.sin(min(t / 0.62, 1.0) * math.pi / 2) ** 1.2
        w = (HW - 0.22) + 0.17 * min(t / 0.5, 1.0)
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
    g0, g1, gw, fr = 1.0, 2.04, 0.74, 0.045
    gc = (g0 + g1) / 2
    m.box((fx + 0.005, 0, gc), (0.03, gw - 0.04, g1 - g0 - 0.04), "black")
    if lod < 3:
        for y in (-gw / 2 + fr / 2, 0.0, gw / 2 - fr / 2):
            m.box((fx + 0.03, y, gc), (0.05, fr, g1 - g0), "chrome", 0.012 if hi else 0)
        for z in (g0 + fr / 2, g1 - fr / 2):
            m.box((fx + 0.028, 0, z), (0.046, gw, fr), "chrome", 0.012 if hi else 0)
    if hi:
        for s in (-1, 1):
            for i in range(20):
                m.box((fx + 0.024, s * 0.172, g0 + 0.07 + i * (g1 - g0 - 0.14) / 19), (0.008, 0.3, 0.01), "steel")
            for i in range(6):
                m.box((fx + 0.027, s * (0.06 + i * 0.047), gc), (0.006, 0.007, g1 - g0 - 0.1), "steel")
    if lod >= 2:
        return
    # maker's oval, deliberately without logo artwork
    n = 20 if hi else 8
    ang = [i * math.tau / n for i in range(n)]
    face = [(fx + 0.018, 0.14 * math.cos(a), 2.165 + 0.06 * math.sin(a)) for a in ang]
    rim = [(fx + 0.012, 0.16 * math.cos(a), 2.165 + 0.078 * math.sin(a)) for a in ang]
    back = [(fx - 0.002, 0.165 * math.cos(a), 2.165 + 0.083 * math.sin(a)) for a in ang]
    ring = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    m.add(back + rim, ring, "chrome", closed=False)
    m.add(rim + face, ring, "chrome", closed=False)
    m.add(face, [list(range(n))], "redpaint", closed=False)
    for s in (-1, 1):
        y = s * 0.735
        m.box((fx + 0.012, y, 1.27), (0.05, 0.46, 0.22), "chrome", 0.025 if hi else 0)
        m.box((fx + 0.03, y, 1.27), (0.02, 0.41, 0.165), "black", 0.006 if hi else 0)
        for dy in (-0.1, 0.1):
            m.box((fx + 0.04, y + dy, 1.27), (0.02, 0.18, 0.135), "lens", 0.008 if hi else 0)
        # wrap-around turn signal ahead of the door
        m.box((-0.62, s * (HW + 0.02), 1.6), (0.17, 0.06, 0.09), "amber", 0.015 if hi else 0)
        m.tube([(fx, s * 0.42, 2.2), (fx + 0.055, s * 0.44, 2.21), (fx + 0.055, s * 0.6, 2.21), (fx, s * 0.62, 2.2)],
               0.013, 5 if hi else 3)
        if hi:
            m.tube([(fx + 0.02, s * 0.25, 2.29), (fx + 0.035, s * 0.45, 2.40), (fx - 0.005, s * 0.62, 2.60)], 0.009, 4, "black")
            m.tube([(fx + 0.012, s * 0.50, 2.41), (fx - 0.025, s * 0.72, 2.78)], 0.014, 4, "black")


def bumper(m, lod):
    zc, h = 0.68, 0.56
    ys = [-1.24, -1.21, -1.1, 1.1, 1.21, 1.24]
    xs = [-0.30, -0.07, 0.0, 0.0, -0.07, -0.30]
    poly = list(zip(xs, ys)) + [(x - 0.09, y * 0.96) for x, y in reversed(list(zip(xs, ys)))]
    n = len(poly)
    verts = [(x - d, y, zc + z) for z, d in ((-h / 2, 0.02), (-h / 2 + 0.03, 0), (h / 2 - 0.03, 0), (h / 2, 0.02)) for x, y in poly]
    faces = [[l * n + i, l * n + (i + 1) % n, (l + 1) * n + (i + 1) % n, (l + 1) * n + i] for l in range(3) for i in range(n)]
    m.add(verts, faces + [list(range(n))[::-1], list(range(3 * n, 4 * n))], "chrome")
    if lod < 2:
        ch = 0.02 if lod == 0 else 0
        for s in (-1, 1):
            m.box((0, s * 0.68, 0.85), (0.012, 0.21, 0.09), "black")
            m.cyl((-0.01, s * 0.68, 0.52), (0.006, s * 0.68, 0.52), 0.075, 14 if lod == 0 else 8, "black")
        m.box((0.002, 0, 0.52), (0.012, 0.305, 0.152), "white")
        m.box((0, 0, 0.77), (0.012, 0.17, 0.09), "black", ch * 0)


def doors_and_access(m, lod):
    hi = lod == 0
    for s in (-1, 1):
        y = s * HW
        if lod < 2:
            for x, z0, z1 in ((-0.475, 1.68, 2.95), (-1.50, 1.68, 3.02)):  # full-height grab rails
                o = y + s * 0.075
                m.tube([(x, y, z0), (x, o, z0 + 0.06), (x, o, z1 - 0.06), (x, y, z1)], 0.017, 6 if hi else 4)
            m.box((-1.33, y + s * 0.012, 2.0), (0.1, 0.035, 0.05), "chrome", 0.008 if hi else 0)
            m.box((-0.98, y + s * 0.012, 1.31), (0.42, 0.03, 0.09), "alu", 0.01 if hi else 0)
        if lod < 3:
            n = 14 if hi else 6
            arc = [math.radians(44 + 92 * i / n) for i in range(n + 1)]
            m.tube([(ARCH_C[0] + ARCH_R * math.cos(a), y, ARCH_C[1] + ARCH_R * math.sin(a)) for a in arc], 0.028, 6 if hi else 4, "black")
        # wheel-well liner so the arch is not open to the interior
        if lod < 2:
            n = 10 if hi else 5
            arc = [math.radians(44 + 92 * i / n) for i in range(n + 1)]
            v = [(ARCH_C[0] + ARCH_R * math.cos(a), yy, ARCH_C[1] + ARCH_R * math.sin(a)) for yy in (y, y - s * 0.45) for a in arc]
            f = [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)]
            m.add(v, f if s < 0 else [q[::-1] for q in f], "black", closed=False)


def mirrors(m, lod):
    hi = lod == 0
    for s in (-1, 1):
        yb, yo, x = s * HW, s * (HW + 0.24), -0.44
        if lod < 2:
            m.tube([(-0.53, yb, 3.02), (x, yo, 2.96), (x, yo, 2.02), (-0.53, yb, 1.95)], 0.017, 6 if hi else 4)
        m.box((x, yo, 2.62), (0.08, 0.2, 0.5), "chrome", 0.03 if hi else 0)
        if lod < 2:
            m.box((x - 0.038, yo, 2.62), (0.012, 0.16, 0.45), "lens")
            m.box((x, yo, 2.2), (0.07, 0.17, 0.17), "chrome", 0.03 if hi else 0)


def roof_kit(m, lod):
    if lod >= 2:
        return
    xr = CAB_FRONT - 0.3
    for y in (-1.0, -0.24, 0.0, 0.24, 1.0):
        P.marker(m, (xr, y, ZROOF - 0.01), lod, "amber", "z")
    n = 14 if lod == 0 else 6
    for s in (-1, 1):  # trumpet air horns
        y, z = s * 0.72, ZROOF + 0.09
        m.cyl((xr - 0.35, y, z), (xr, y, z), 0.025, n, "chrome", r1=0.04)
        m.cyl((xr, y, z), (xr + 0.13, y, z), 0.04, n, "chrome", r1=0.09)
        m.box((xr - 0.2, y, ZROOF + 0.035), (0.08, 0.05, 0.09), "chrome")
        if lod == 0:
            m.tube([(-0.55, s * 1.2, 3.1), (-0.55, s * 1.4, 3.13), (-0.55, s * 1.4, 4.0)], 0.006, 4, "black")


def interior(m, lod):
    if lod > 1:
        return
    hi = lod == 0
    m.box((-0.56, 0, 2.17), (0.3, 2.2, 0.26), "frame", 0.06 if hi else 0)
    m.box((-1.75, 0, 2.2), (0.06, 2.3, 1.7), "interior")
    m.box((-1.1, 0, 1.6), (1.3, 0.75, 0.55), "interior", 0.08 if hi else 0)  # doghouse over the engine
    for s in (-1, 1):
        m.box((-1.2, s * 0.68, 1.95), (0.5, 0.52, 0.16), "interior", 0.05 if hi else 0)
        m.box((-1.45, s * 0.68, 2.33), (0.14, 0.5, 0.72), "interior", 0.05 if hi else 0)
    if hi:
        c, r = (-0.8, 0.68, 2.36), 0.23
        ring = [(c[0] - 0.12 * math.cos(a), c[1] + r * math.sin(a), c[2] + r * 0.85 * math.cos(a)) for a in [i * math.tau / 16 for i in range(17)]]
        m.tube(ring, 0.016, 5, "black")
        m.tube([c, (-0.62, 0.68, 2.2)], 0.03, 5, "black")


def chassis(m, lod, wb, tandem):
    hi = lod == 0
    rear_c = FRONT_AXLE_X - wb
    rears = [rear_c + 0.66, rear_c - 0.66] if tandem else [rear_c]
    end = rears[-1] - 0.85
    fw_x = rear_c + (0.25 if tandem else 0.3)
    P.frame_rails(m, -0.35, end, 0.90, lod)
    sx = CAB_BACK - 0.2
    n = [18, 10, 6, 5][lod]
    for s in (-1, 1):
        P.fuel_tank(m, -2.72, s, lod, 1.28, 0.33, 0.72, 0.88)
        m.cyl((sx, s * 1.05, 1.5), (sx, s * 1.05, 2.75), 0.095, n, "chrome")   # muffler shield
        m.cyl((sx, s * 1.05, 2.75), (sx, s * 1.05, 3.9), 0.064, n, "chrome")
    if lod == 3:
        return rears, fw_x
    P.axle_beam(m, FRONT_AXLE_X, lod)
    for x in rears:
        P.axle_beam(m, x, lod, drive=True)
    P.fifth_wheel(m, fw_x, COUPLING_Z, lod)
    for s in (-1, 1):
        y = s * 1.05
        P.mudflap(m, rears[-1] - 0.66, s * 0.93, lod)
        m.tube(smooth([(sx + 0.1, s * 0.5, 0.85), (sx, s * 0.85, 0.95), (sx, y, 1.15), (sx, y, 1.52)], 4 if hi else 1), 0.06, max(5, n // 2), "steel")
        if lod < 2:  # cab-access steps on the tank
            for z in (0.42, 0.78):
                m.box((-2.28, s * 1.2, z), (0.4, 0.13, 0.04), "alu", 0.008 if hi else 0)
        P.marker(m, (end, s * 0.43, 0.9), lod, "red", "-x")
        if hi:
            for i, l in enumerate((1.3, 1.05, 0.75)):  # steer leaf springs
                m.box((FRONT_AXLE_X, s * 0.43, 0.66 - i * 0.022), (l, 0.09, 0.018), "frame")
            for i in range(12):  # heat-shield slots
                m.box((sx, y + s * 0.093, 1.62 + i * 0.09), (0.08, 0.008, 0.028), "black")
            for z in (1.6, 2.65):
                m.box((sx + 0.1, y - s * 0.02, z), (0.22, 0.04, 0.05), "frame")
            for i in range(3):  # tail lamps
                P.marker(m, (end + 0.02, s * (0.62 + i * 0.12), 0.9), 0, "red", "-x")
            m.box((end + 0.03, s * 0.74, 0.9), (0.03, 0.42, 0.13), "frame", 0.006)
    if lod < 2:
        m.box((CAB_BACK - 0.95, 0, 1.06), (0.9, 0.95, 0.03), "alu", 0.008 if hi else 0)
        for s in (-1, 1):
            m.box((-3.75, s * 0.72, 0.72), (0.52, 0.42, 0.4), "alu", 0.03 if hi else 0)  # battery / tool boxes
        m.cyl((CAB_BACK - 0.03, 0.62, 1.7), (CAB_BACK - 0.03, 0.62, 2.35), 0.0001 + 0.02, 6, "frame")
        for x in (-4.35, -4.7):
            m.cyl((x, -0.3, 0.72), (x, 0.3, 0.72), 0.13, 12 if hi else 8, "black")
        m.box((-1.9, 0, 0.92), (1.5, 0.62, 0.62), "frame", 0.05 if hi else 0)  # engine / gearbox mass
        m.cyl((-2.7, 0, 0.8), (rears[0], 0, 0.62), 0.055, 8 if hi else 5, "steel")
    if hi:
        for y, sw in ((0.16, "redpaint"), (0.0, "black"), (-0.16, "black")):  # air and electrical lines
            m.tube(smooth([(CAB_BACK, y, 2.1), (CAB_BACK - 0.22, y, 1.7), (CAB_BACK - 0.5, y * 1.5, 1.35),
                    (CAB_BACK - 0.8, y * 1.8, 1.5), (CAB_BACK - 0.6, y * 1.4, 1.95), (CAB_BACK, y, 2.02)]), 0.015, 5, sw)
    return rears, fw_x


def build(lod=0, wheelbase="standard", tandem=True, roof="raised"):
    wb = WB[wheelbase]
    body, chas, wheels = Mesh("cab_body"), Mesh("chassis"), []
    outline = cab_shell(body, lod)
    if lod == 0:
        window_seals(body, outline)
    front_fascia(body, lod)
    doors_and_access(body, lod)
    mirrors(body, lod)
    roof_kit(body, lod)
    interior(body, lod)
    bumper(body, lod)
    if roof == "raised":
        fairing(body, lod)
    rears, fw_x = chassis(chas, lod, wb, tandem)
    P.axle_set(wheels, "steer", FRONT_AXLE_X, lod, False, 1.05)
    for i, x in enumerate(rears):
        P.axle_set(wheels, f"drive{i + 1}", x, lod, True, 1.08)
    info = {"fifth_wheel_x": fw_x, "coupling_z": COUPLING_Z, "wheelbase_m": round(wb, 3), "cab_back_x": CAB_BACK,
            "frame_end_x": rears[-1] - 0.85, "axles_x": [FRONT_AXLE_X] + rears, "tandem": tandem, "roof": roof}
    return [body, chas] + wheels, info
