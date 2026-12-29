"""Peterbilt 389 conventional with the 131 in hood (2007-2023). Sources: research/trucks/peterbilt-389.md.

Lengths, widths, roof heights and sleeper sizes come from Peterbilt's 2021 body builder manual, which
measures heights from the bottom of the frame rail. Shares the 359's coordinate system, cab skin and
chassis, and the 379's high-roof sleeper loft, resized here to the 389's figures.
"""
import math
from .geo import Mesh
from . import parts as P
from . import truck359 as C
from . import truck379 as D

IN = 0.0254
FRAME = 0.754                          # underside of the frame rail above the ground
AXLE = 31.0 * IN                       # bumper face to steer axle
BBC, GAP = 131.6 * IN, 2.3 * IN        # bumper to back of cab, cab to sleeper
HALF = 94.8 / 2 * IN                   # over the fenders
SLEEPER_HW, MIRROR = 94.5 / 2 * IN, 116.7 / 2 * IN
ROOF = FRAME + 79.4 * IN
_COMMON = dict(bbc=BBC, axle=AXLE, stack=3.96, turnout=True, tail=0.77)
STYLES = {  # sleeper includes the gap behind the cab; roof is the height of the sleeper roof
    "standard": dict(sleeper=GAP + 63 * IN, high=True, roof=FRAME + 99.4 * IN, wb=256 * IN, tank=1.88, **_COMMON),
    "flat": dict(sleeper=GAP + 48 * IN, high=False, roof=FRAME + 83.5 * IN, wb=240 * IN, tank=1.45, **_COMMON),
    "daycab": dict(sleeper=0.0, high=False, roof=ROOF, wb=222 * IN, tank=1.32, **_COMMON),
}
WY, WS = 0.765, (2.10, 2.58)           # windshield half width and heights
# paint layout, read by tex.py
C_MIN, C_MAX, V_LO, V_HI = C.C_MIN, C.C_MAX, C.V_LO, 3.50
DOOR, DOOR_Z = (0.27, 1.14), C.DOOR_Z
COWL = 1.475                           # rear edge of the hood, ahead of the back of the cab
WHEEL_C = BBC - AXLE
WEDGE_TOP = 3.20
NAME = (-0.74, 2.575, 0.88, 0.115)
RIVETS = ((1.17, -1.7, 1.2), (2.02, -0.05, 1.25), (D.CAP, -1.7, 0.95))
RIVET_COLS = (1.52, 0.20, -0.09)


def reshape(m, start, fn):
    for v in m.v[start:]:
        v.x, v.y, v.z = fn(v.x, v.y, v.z)


def sleeper(m, xb, st, lod):
    """The 379's sleeper shapes, moved back by the gap and stretched to the 389's width and roof height."""
    n0, length = len(m.v), st["sleeper"] - GAP
    if st["high"]:
        D.high_sleeper(m, xb - GAP, length, lod)
        z0, z1 = D.CAP, D.ZH1
    else:
        C.sleeper(m, xb - GAP, length, lod)
        z0, z1 = 2.45, C.ZS1
    k, w = (st["roof"] - z0) / (z1 - z0), SLEEPER_HW / C.HWS
    reshape(m, n0, lambda x, y, z: (x, y * w, z if z < z0 else z0 + (z - z0) * k))
    if lod < 3:
        m.box((xb - 0.05, 0, 1.85), (0.10, 1.50, 1.34), "black")                   # rubber boot between cab and sleeper


def fenders(m, lod):
    """Broad fenders: squared-off front corner for the lamps, round wheel opening, long rear sweep."""
    nf, zc = [20, 14, 8, 4][lod], 0.54
    hw, lip = HALF, 0.60
    sec = [(0.60, 0.0, 0), (0.80, -0.004, 0), (0.98, 0.0, 0), (1.09, 0.014, 0), (hw - 0.035, 0.05, 0), (hw - 0.004, 0.10, 0), (hw, 0.14, 0), (hw, 0.14, 1)]
    if lod == 2:
        sec = [(0.60, 0.0, 0), (1.06, 0.0, 0), (hw, 0.10, 0), (hw, 0.14, 1)]
    if lod == 3:
        sec = [(0.60, 0.0, 0), (hw, 0.0, 0), (hw, 0.14, 1)]
    line = [math.radians(16 + 164 * i / nf) for i in range(nf + 1)]
    for s in (-1, 1):
        rings = []
        for y, d, b in sec:
            row = []
            for a in line:
                cx, sz = math.cos(a), max(math.sin(a), 0.0)
                if cx > 0:                                                          # boxier ahead of the axle
                    ox, oz = (0.70 - d) * cx ** 0.55, (0.715 - d) * sz ** 0.75
                else:
                    ox, oz = (0.755 - d) * cx, (0.715 - d) * sz ** 0.92
                row.append((-AXLE + (lip * cx if b else ox), s * y, zc + (lip * sz if b else oz)))
            back = lip if b else 0.755 - d
            row += [(-AXLE - back, s * y, z) for z in (0.50, 0.44)]
            rings.append(row)
        quads = C.grid(rings)
        ref = lambda c: (-AXLE, c[1] * 0.75, 0.5)
        m.skin(quads, ref)
        if lod < 3:                                                                  # dark underside
            inner = [[(-AXLE + (p[0] + AXLE) * 0.975, p[1] - s * 0.006, 0.5 + (p[2] - 0.5) * 0.98) for p in q] for q in quads]
            o = len(m.f)
            m.skin(inner, ref, "atlas")
            for j in range(o, len(m.f)):
                m.f[j] = m.f[j][::-1]
        if lod == 3:
            continue
        hi, c = lod == 0, 0.005 if lod == 0 else 0
        m.box((-AXLE - 0.77, s * 0.98, 0.36), (0.014, 0.44, 0.30), "rubber")          # splash flap
        m.box((-0.10, s * 0.945, 0.875), (0.10, 0.48, 0.035), "chrome", c)             # bright strip above the bumper
        if lod < 2:
            m.tube([(-AXLE + lip * math.cos(a), s * (hw + 0.002), zc + lip * math.sin(a)) for a in line], 0.008, 5 if hi else 3, "black")


def bumper(m, lod):
    """Deep flat bumper with creased ends, the lower edge sweeping up towards them."""
    row = [(0.0, 0.0), (0.0, 0.55), (0.0, 0.93), (-0.016, 1.06), (-0.075, HALF - 0.004), (-0.30, HALF)]
    row = [(x, -y) for x, y in reversed(row[1:])] + row
    top, k = 0.850, len(row)
    lo = lambda y: 0.405 + 0.135 * max(0.0, abs(y) - 0.55) / (HALF - 0.55)
    prof = [(-0.055, lo), (-0.010, lambda y: lo(y) + 0.003), (0.0, lambda y: lo(y) + 0.018), (0.0, lambda y: top - 0.018),
            (-0.010, lambda y: top - 0.003), (-0.055, lambda y: top)]
    if lod > 1:
        prof = [prof[0], prof[2], prof[3], prof[5]] if lod == 2 else [prof[2], prof[3]]
    v = [(x + d * (1 if abs(y) < 1.15 else 0), y - math.copysign(-d * (0 if abs(y) < 1.15 else 1), y), z(y)) for d, z in prof for x, y in row]
    f = [[a * k + i, a * k + i + 1, (a + 1) * k + i + 1, (a + 1) * k + i] for a in range(len(prof) - 1) for i in range(k - 1)]
    m.add(v, f, "chrome", closed=False)
    m.add([(x - 0.012, y * 0.99, z) for x, y, z in v], [q[::-1] for q in f], "frame", closed=False)
    if lod > 1:
        m.box((-0.14, 0, 0.70), (0.2, 0.9, 0.2), "frame")
        return
    hi = lod == 0
    for s in (-1, 1):
        m.box((0.0, s * 0.44, 0.755), (0.010, 0.075, 0.075), "black", 0.006 if hi else 0)           # tow pin openings
        m.box((-0.14, s * 0.43, 0.74), (0.26, 0.09, 0.16), "frame")
        for y, z in ((0.44, 0.60), (0.30, 0.50)) if hi else ():
            m.cyl((-0.002, s * y, z), (0.007, s * y, z), 0.014, 8, "steel")
    m.box((0.002, 0, 0.58), (0.010, 0.305, 0.152), "white")


def skirts(m, lod):
    """Bracket panel that closes the space between the front wheel and the step."""
    if lod == 3:
        return
    out = [(-1.600, 0.98), (-2.043, 0.98), (-1.96, 0.60), (-1.90, 0.475), (-1.650, 0.475)]
    for s in (-1, 1):
        v = [(x, s * y, z) for y in (0.80, 0.83) for x, z in out]
        m.add(v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5] for i in range(5)], "frame")
        if lod == 0:
            for x, z in ((-1.66, 0.92), (-1.80, 0.92), (-1.94, 0.92), (-1.69, 0.53), (-1.86, 0.53)):
                m.cyl((x, s * 0.83, z), (x, s * 0.838, z), 0.012, 6, "steel")


def lamps(m, lod):
    """Swept oval pods: two round lamps, amber outer end, bright bezel that wraps round the fender corner."""
    def at(t, w, out):
        """t from the grille outwards (0-1), w up or down from the pod's centre line (-1 to 1), out from its face."""
        y = 0.695 + 0.475 * t
        x = -0.015 - 0.030 * t - 0.200 * max(0.0, t - 0.45) ** 1.7 * 2.6
        half = 0.105 - 0.030 * t ** 2
        return (x + out, s * y, 1.200 + 0.014 * t + w * half)

    def outline(shrink, out, n):
        pts = []
        for i in range(n):                                                           # superellipse in (t, w)
            a = i * math.tau / n
            ca, sa = math.cos(a), math.sin(a)
            t = 0.5 + 0.5 * shrink * math.copysign(abs(ca) ** 0.55, ca)
            w = (shrink - (1 - shrink) * 0.9) * math.copysign(abs(sa) ** 0.60, sa)
            pts.append(at(t, w, out))
        return pts
    n = [28, 16, 10, 8][lod]
    for s in (-1, 1):
        if lod == 3:
            m.box((-0.09, s * 0.93, 1.20), (0.14, 0.46, 0.18), "chrome")
            continue
        rings = [outline(1.0, -0.17, n), outline(1.0, -0.012, n), outline(0.965, 0.002, n), outline(0.90, 0.004, n), outline(0.87, -0.022, n)]
        v, f = [p for r in rings for p in r], []
        for a in range(len(rings) - 1):
            for i in range(n):
                q = [a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i]
                f.append(q if s > 0 else q[::-1])
        m.add(v, f, "chrome", closed=False)
        m.add(rings[0], [list(range(n))[::-1] if s > 0 else list(range(n))], "black", closed=False)
        k = [16, 8, 4][lod]                                                           # inner face in strips, amber outside
        for lo, hi_, sw in ((0.065, 0.74, "steel" if lod < 2 else "lens"), (0.74, 0.935, "amber")):
            v, f = [], []
            m0 = max(2, round(k * (hi_ - lo)))
            for i in range(m0 + 1):
                t = lo + (hi_ - lo) * i / m0
                e = min(1.0, abs(2 * t - 1) / 0.87)
                w = 0.77 * (1 - e ** (2 / 0.55)) ** 0.30
                v += [at(t, -w, -0.016), at(t, w, -0.016)]
            for i in range(m0):
                q = [2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1]
                f.append(q if s > 0 else q[::-1])
            m.add(v, f, sw, closed=False)
        c = 18 if lod == 0 else 9
        for t in (0.245, 0.555) if lod < 2 else ():
            x, y, z = at(t, 0.0, 0.0)
            m.cyl((x - 0.014, y, z), (x + 0.004, y, z), 0.070, c, "chrome", r1=0.064)
            m.cyl((x + 0.000, y, z), (x + 0.012, y, z), 0.056, c, "lens", r1=0.040)


def air_cleaners(m, xb, lod):
    hi, n = lod == 0, [26, 16, 8, 5][lod]
    ax, r = xb + 1.315, 0.172
    for s in (-1, 1):
        y = s * 1.015
        if lod > 1:
            m.cyl((ax, y, 1.18), (ax, y, 2.00), r, n, "alu")
            continue
        m.cyl((ax, y, 1.15), (ax, y, 1.20), 0.10, n, "chrome", r1=r)
        m.cyl((ax, y, 1.20), (ax, y, 1.79), r, n, "alu")
        m.cyl((ax, y, 1.79), (ax, y, 1.96), r - 0.010, n, "steel")                     # screened inlet
        m.cyl((ax, y, 1.96), (ax, y, 1.985), r + 0.004, n, "chrome")
        m.cyl((ax, y, 1.985), (ax, y, 2.005), r, n, "chrome", r1=r - 0.04)
        for z in (1.36, 1.78):
            m.cyl((ax, y, z - 0.020), (ax, y, z + 0.020), r + 0.005, n, "chrome")
        m.cyl((ax, s * 0.76, 1.66), (ax, s * 0.89, 1.66), 0.085, 14 if hi else 7, "black")   # duct through the cowl
        m.box((ax + 0.12, s * 0.845, 1.47), (0.10, 0.10, 0.30), "chrome", 0.006 if hi else 0)  # mounting bracket
        if hi:
            for row in range(4):
                for i in range(15):
                    a = math.radians(s * (-70 + i * 17.5))
                    px, py = ax + (r - 0.009) * math.sin(a), y + s * (r - 0.009) * math.cos(a)
                    m.cyl((px, py, 1.808 + row * 0.038), (px, py, 1.830 + row * 0.038), 0.009, 4, "black")


def mirrors(m, xb, lod):
    """Tall rounded mirrors on a bent tube frame, 116.7 in over both."""
    hi, x = lod == 0, xb + 1.03
    for s in (-1, 1):
        yo, z, w = s * (MIRROR - 0.105), 2.285, 0.21
        m.box((x + 0.02, yo, z), (0.085, w, 0.47), "chrome", 0.034 if hi else 0)
        if lod > 1:
            m.box((x, s * 1.09, 2.52), (0.03, 0.50, 0.03), "chrome")
            continue
        m.box((x - 0.026, yo, z + 0.05), (0.010, w - 0.05, 0.31), "lens")
        m.box((x - 0.026, yo, z - 0.165), (0.010, w - 0.05, 0.085), "lens")
        k = 7 if hi else 4
        yi = yo - s * (w / 2 + 0.055)
        for zz, y0 in ((2.575, 0.80), (1.99, 0.835)):
            dz = -0.06 if zz > 2.3 else 0.06
            m.tube([(x, s * y0, zz), (x, yi - s * 0.05, zz), (x, yi, zz + dz)], 0.013, k)
        m.tube([(x, yi, 2.515), (x, yi, 2.05)], 0.013, k)
        for zz in (2.43, 2.14):
            m.box((x + 0.005, yi + s * 0.045, zz), (0.03, 0.09, 0.03), "chrome")


def build(lod=0, style="standard"):
    st = STYLES[style]
    xb, hi = -BBC, lod == 0
    body, chas, lines, wheels = C.Body("cab_body", xb, "cab389", V_HI), Mesh("chassis"), Mesh("air_lines"), []
    C.cab(body, xb, lod, WY, WS, True)
    C.visor(body, xb, lod, WY)
    if lod < 2 and not st["sleeper"]:
        body.box((xb - 0.004, 0, 2.32), (0.02, 1.03, 0.46), "black", 0.006 if hi else 0)
        body.tube([(xb - 0.012, y, z) for y, z in ((-0.52, 2.09), (0.52, 2.09), (0.52, 2.55), (-0.52, 2.55), (-0.52, 2.09))], 0.014, 6, "black")
    C.fittings(body, xb, lod, cleaner=False, mirrors=False)
    lift = ROOF - 2.76
    reshape(body, 0, lambda x, y, z: (x, y, z + lift * min(1.0, max(0.0, (z - 2.60) / 0.14))))
    mirrors(body, xb, lod)
    if st["sleeper"]:
        sleeper(body, xb, st, lod)
    air_cleaners(body, xb, lod)
    C.hood(body, xb, lod, 1.945, 1.965)
    n0 = len(body.v)
    C.grille(body, lod)
    reshape(body, n0, lambda x, y, z: (x, y * 0.97, 0.87 + (z - 0.80) * 0.93))
    fenders(body, lod)
    lamps(body, lod)
    bumper(body, lod)
    skirts(body, lod)
    C.interior(body, xb, lod)
    rears, fw_x, end = C.chassis(chas, lines, st, lod)
    P.axle_set(wheels, "steer", -AXLE, lod, False, 1.05)
    for i, x in enumerate(rears):
        P.axle_set(wheels, f"drive{i + 1}", x, lod, True, 1.08)
    back = xb - st["sleeper"]
    info = {"fifth_wheel_x": fw_x, "coupling_z": C.COUPLING_Z, "wheelbase_m": st["wb"], "cab_back_x": back, "frame_end_x": end,
            "axles_x": [-AXLE] + rears, "tandem": True, "cab": "day" if style == "daycab" else "sleeper",
            "bbc_m": round(BBC, 3), "sleeper_m": round(max(0.0, st["sleeper"] - GAP), 3), "air_socket": [back - 0.055, 0, 1.62]}
    return [body, chas] + ([lines] if lod == 0 else []) + wheels, info
