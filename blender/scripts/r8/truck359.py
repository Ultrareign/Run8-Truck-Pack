"""Peterbilt 359 conventional, 1973-86 cab. Sources and confidence: research/trucks/peterbilt-359.md.

x = 0 at the front face of the bumper, +X forward. Cab parts are placed by c, the distance
ahead of the back of the cab, so one cab serves both hood lengths. Paint is a side projection
in (c, z): the left side uses the upper half of the texture, the right side the lower half.
"""
import math
from .geo import Mesh, smooth
from . import parts as P
from .truck362 import airline

IN = 0.0254
AXLE = 0.66                            # bumper face to steer axle
SPREAD = 0.66                          # half the tandem spacing
STYLES = {  # bumper to back of cab, sleeper length, wheelbase, frame behind last axle, tank length
    "standard": dict(bbc=119 * IN, sleeper=36 * IN, wb=5.54, tail=0.724, tank=1.25),
    "exhd": dict(bbc=127 * IN, sleeper=63 * IN, wb=6.38, tail=0.724, tank=1.88),
    "daycab": dict(bbc=119 * IN, sleeper=0.0, wb=190 * IN, tail=0.724, tank=1.10),
}
COUPLING_Z = 49 * IN
Z0, ZROOF = 1.05, 2.74                 # cab floor edge, cab roof
ZS0, ZS1, HWS = 0.99, 2.83, 1.16       # sleeper bottom, top, half width
WIN, WS = (2.04, 2.58), (2.10, 2.58)   # door glass and windshield heights
DOOR, DOOR_Z = (0.31, 1.14), (1.22, 2.64)
HOOD_C, HOOD_Z = 1.30, 2.02            # hood rear edge, top at the cowl
STACK_TOP = 3.7338                     # museum measurement of overall height
C_MIN, C_MAX, V_LO, V_HI = -1.72, 3.30, 0.35, 2.90   # extent of the paint texture
WHEEL_C = 119 * IN - AXLE              # steer wheel in paint coordinates, for road spray
WEDGE_TOP = 2.66                       # top of the slanted sleeper panel in the sweep scheme
NAME = (-0.46, 2.58, 0.60, 0.11)       # company name on the sleeper: c, z, width, height
RIVETS = ((1.80, 1.30, 3.0), (1.17, -1.7, 1.2), (2.02, -0.05, 1.25), (2.655, -1.7, 1.2))   # rows: z, from c, to c


def paint_uv(c, y_side, z, v_hi=V_HI, span=(C_MIN, C_MAX)):
    u = (span[1] - c) if y_side > 0 else (c - span[0])
    v = min(max((z - V_LO) / (v_hi - V_LO), 0.003), 0.997)
    return (min(max(u / (span[1] - span[0]), 0.001), 0.999), v / 2 + (0.5 if y_side > 0 else 0))


class Body(Mesh):
    """Mesh with a painted-skin helper; xb is the back of the cab."""

    def __init__(self, name, xb, paint="cab359", v_hi=V_HI, span=(C_MIN, C_MAX)):
        super().__init__(name)
        self.xb, self.paint, self.v_hi, self.span = xb, paint, v_hi, span

    def skin(self, quads, ref, mat=None):
        """Painted faces turned away from ref(centre), a point inside the body."""
        mat = mat or self.paint
        verts, faces, uvs = [], [], []
        for q in quads:
            n = len(q)
            c = [sum(p[k] for p in q) / n for k in range(3)]
            nx = ny = nz = 0.0
            for i in range(n):  # Newell normal copes with slightly warped quads
                a, b = q[i], q[(i + 1) % n]
                nx += (a[1] - b[1]) * (a[2] + b[2])
                ny += (a[2] - b[2]) * (a[0] + b[0])
                nz += (a[0] - b[0]) * (a[1] + b[1])
            r = ref(c)
            if nx * (c[0] - r[0]) + ny * (c[1] - r[1]) + nz * (c[2] - r[2]) < 0:
                q = q[::-1]
            faces.append(list(range(len(verts), len(verts) + n)))
            verts += q
            if mat == self.paint:
                uvs.append([paint_uv(p[0] - self.xb, c[1], p[2], self.v_hi, self.span) for p in q])
            else:
                uvs.append([(2.5 / 17, 0.2)] * n)
        if faces:
            self.add(verts, faces, mat=mat, uvs=uvs, closed=False)


def grid(rings, close=False):
    n = len(rings[0])
    return [[a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]] for a, b in zip(rings, rings[1:]) for i in range(n if close else n - 1)]


# ---------------- cab ----------------
def cab_half(lod, wy=0.70):
    """Half outline (c, y) from the back centre, along the side, to the windshield centre."""
    n = [4, 3, 2, 1][lod]
    pts = [(0.0, 0.0), (0.0, 0.45)]
    pts += [(0.07 - 0.07 * math.cos(a), 0.85 + 0.07 * math.sin(a)) for a in [i / n * math.pi / 2 for i in range(n + 1)]]
    side = [0.20, 0.31, 0.42, 0.57, 0.72, 0.87, 1.02, 1.14] if lod < 2 else [0.42, 1.02]
    pts += [(c, 0.92 - 0.085 * c) for c in side]
    pts += [(1.19 + 0.06 * math.sin(a), 0.758 + 0.06 * math.cos(a)) for a in [i / n * 1.2 for i in range(n + 1)]]
    return pts + [(1.262, wy), (1.40, 0.05), (1.41, 0.0)]


def cab_pt(xb, c, y, z, inset=0.0):
    y *= 1 - 0.05 * max(0.0, z - 1.98) / 0.7
    w = min(max((c - 0.9) / 0.3, 0), 1)
    c -= max(0.0, z - HOOD_Z) * 0.45 * w
    k = max(0.0, 1 - inset / 0.8)
    return (xb + 0.62 + (c - 0.62) * k, y * k, z)


def cab(m, xb, lod, wy=0.70, WS=WS, flat_wipers=False):
    half = cab_half(lod, wy)
    ring = half + [(c, -y) for c, y in reversed(half[1:-1])]
    zs = ([1.05, 1.22, 1.4, 1.6, 1.8, 1.98, 2.04, 2.10, 2.25, 2.42, 2.58, 2.64] if lod < 2 else [1.05, 1.98, 2.04, 2.10, 2.58, 2.64])
    k = [5, 4, 2, 1][lod]
    top = [(2.64 + 0.10 * math.sin(a), 0.13 * (1 - math.cos(a))) for a in [i / k * math.pi / 2 for i in range(1, k + 1)]]
    levels = [(z, 0.0) for z in zs] + top + [(2.755, 0.36), (2.76, 0.62)]
    paint, glass = [], []
    n = len(ring)
    for (z0, i0), (z1, i1) in zip(levels, levels[1:]):
        for i in range(n):
            a, b = ring[i], ring[(i + 1) % n]
            q = [cab_pt(xb, *a, z0, i0), cab_pt(xb, *b, z0, i0), cab_pt(xb, *b, z1, i1), cab_pt(xb, *a, z1, i1)]
            cm, ym, zm = (a[0] + b[0]) / 2, abs(a[1] + b[1]) / 2, (z0 + z1) / 2
            front = cm > 1.26 and 0.05 < ym < wy and WS[0] < zm < WS[1]
            side = 0.42 < cm < 1.02 and ym > 0.8 and WIN[0] < zm < WIN[1]
            if front or side:
                s = 1 if a[1] + b[1] > 0 else -1
                q = [(p[0] - 0.018, p[1], p[2]) if front else (p[0], p[1] - s * 0.018, p[2]) for p in q]
                glass.append(q)
            else:
                paint.append(q)
    inside = lambda c: (xb + 0.62, 0, min(max(c[2], 1.2), 2.5))
    m.skin(paint, inside)
    m.skin([[cab_pt(xb, *p, 2.76, 0.62) for p in ring]], inside)
    if lod < 2:
        m.skin(glass, inside, "glass")
    else:
        m.skin(glass, inside, "atlas")
    m.add([cab_pt(xb, *p, 1.20) for p in ring], [list(range(n))[::-1], list(range(n))], "black", closed=False)
    if lod == 0:
        for s in (-1, 1):
            loop = [(1.262, s * wy, WS[0]), (1.40, s * 0.05, WS[0]), (1.40, s * 0.05, WS[1]), (1.262, s * wy, WS[1])]
            m.tube([cab_pt(xb, *p) for p in loop + loop[:1]], 0.016, 6, "black")
            hw = lambda c: 0.92 - 0.085 * c
            loop = [(0.42, WIN[0]), (1.02, WIN[0]), (1.02, WIN[1]), (0.42, WIN[1]), (0.42, WIN[0])]
            m.tube([cab_pt(xb, c, s * hw(c), z) for c, z in loop], 0.016, 6, "black")
            m.tube([cab_pt(xb, 0.80, s * hw(0.8), z) for z in WIN], 0.012, 6, "chrome")     # vent bar
            if flat_wipers:                                                 # parked along the lower edge of the glass
                p, q = [cab_pt(xb, 1.435 - 0.19 * y, s * y, z) for y, z in ((0.60, WS[0] - 0.02), (0.34, WS[0] + 0.045))]
                m.tube([p, q], 0.007, 5, "steel")
                m.tube([cab_pt(xb, 1.43 - 0.19 * y, s * y, WS[0] + 0.05) for y in (0.10, 0.58)], 0.009, 5, "black")
            for y0, y1, z1 in () if flat_wipers else ((0.14, 0.40, 2.40),):
                p, q = [cab_pt(xb, 1.43 - 0.212 * y, s * y, z) for y, z in ((y0, 2.09), (y1, z1))]
                m.tube([p, q], 0.007, 5, "steel")
                m.tube([cab_pt(xb, 1.42 - 0.212 * y1, s * (y1 + d), z1 + e) for d, e in ((-0.05, -0.20), (0.03, 0.08))], 0.009, 5, "black")
    if lod < 2:
        m.tube([cab_pt(xb, 1.405, 0, z) for z in WS], 0.022, 6, "chrome")                      # centre pillar


def visor(m, xb, lod, wy=0.70, row=None, zs=(2.655, 2.62, 2.56), pt=cab_pt):
    if lod == 3:
        return
    row = list(row or [(1.12, 0.80), (1.21, 0.80), (1.262, wy), (1.33, 0.38), (1.40, 0.0)])
    row += [(c, -y) for c, y in reversed(row[:-1])]
    rings = []
    for z, out in zip(zs, (0.015, 0.09, 0.17)):
        ring = []
        for i, (c, y) in enumerate(row):
            p = pt(xb, c, y, z)
            f = 0.15 if i in (0, len(row) - 1) else 1.0
            ring.append((p[0] + out * f, p[1] * 1.03, p[2]))
        rings.append(ring)
    up = grid(rings)
    v = [p for q in up for p in q]
    f = [[4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3] for i in range(len(up))]
    low = [(x - 0.008, y, z - 0.012) for x, y, z in v]
    m.add(v, f, "chrome", closed=False)
    m.add(low, [q[::-1] for q in f], "chrome", closed=False)
    fix = m.f[-2 * len(f):]                                  # the outer skin must face forward and up
    a, b, c = (m.v[i] for i in fix[0][:3])
    if (b - a).cross(c - a).x < 0:
        m.f[-2 * len(f):] = [q[::-1] for q in fix]
        m.uv[-2 * len(f):] = [q[::-1] for q in m.uv[-2 * len(f):]]


def sleeper(m, xb, length, lod):
    n, r = [6, 4, 2, 1][lod], 0.14
    x0, x1 = xb - 0.015, xb - length
    mid = (x0 + x1) / 2

    def ring(z, d):
        rr, pts = r, []
        for cx, cy, a0 in ((x0 - rr, HWS - rr, 90), (x1 + rr, HWS - rr, 0), (x1 + rr, -HWS + rr, 270), (x0 - rr, -HWS + rr, 180)):
            sweep = [a0 + 90 * i / n - 90 for i in range(n + 1)]
            for a in sweep[::-1]:
                sx = 1 if cx == x0 - rr else -1
                sy = 1 if cy > 0 else -1
                t = abs(math.radians((a - (a0 - 90))))
                t = t if sx * sy > 0 else math.pi / 2 - t
                pts.append((cx + sx * rr * math.sin(t), cy + sy * rr * math.cos(t)))
        out = []
        for x, y in pts:
            out.append((mid + (x - mid) * (1 - d / (abs(x0 - x1) / 2)), y * (1 - d / HWS), z))
        # an explicit centre vertex keeps left and right paint separate
        full = []
        for i, p in enumerate(out):
            full.append(p)
            q = out[(i + 1) % len(out)]
            if p[1] * q[1] < 0:
                full.append(((p[0] + q[0]) / 2, 0.0, z))
        return full
    side = [ZS0, 1.3, 1.6, 1.9, 2.2, 2.45, 2.68] if lod < 2 else [ZS0, 2.68]
    k = [6, 4, 2, 1][lod]
    levels = [(z, 0.0) for z in side] + [(2.68 + 0.13 * math.sin(a), 0.15 * (1 - math.cos(a))) for a in [i / k * math.pi / 2 for i in range(1, k + 1)]]
    levels += [(ZS1 - 0.005, 0.28), (ZS1, 0.40)] if lod < 3 else []
    rings = [ring(z, d) for z, d in levels]
    inside = lambda c: (min(max(c[0], x1 + 0.4), x0 - 0.4) if length > 1 else mid, max(min(c[1], 0.7), -0.7), min(max(c[2], 1.2), 2.4))
    m.skin(grid(rings, True), inside)
    left = [p for p in rings[-1] if p[1] >= 0]
    right = [p for p in rings[-1] if p[1] <= 0]
    m.skin([sorted(h, key=lambda p: math.atan2(p[1] - (0.3 if s else -0.3), p[0] - mid)) for h, s in ((left, 1), (right, 0))], inside)
    m.add(rings[0], [list(range(len(rings[0])))], "black", closed=False)
    m.add(rings[0], [list(range(len(rings[0])))[::-1]], "black", closed=False)
    if lod > 1:
        return
    hi, c = lod == 0, 0.006 if lod == 0 else 0
    w = 0.46 if length < 1 else 0.60
    a, b = x1 + 0.17, x1 + 0.17 + w                                  # luggage / bunk door near the rear edge
    for s in (-1, 1):
        y, rr, pts = s * (HWS + 0.002), 0.08, []
        for cx, cz, a0 in ((b - rr, 2.48 - rr, 0), (a + rr, 2.48 - rr, 90), (a + rr, 1.18 + rr, 180), (b - rr, 1.18 + rr, 270)):
            pts += [(cx + rr * math.cos(math.radians(a0 + i * 30)), y, cz + rr * math.sin(math.radians(a0 + i * 30))) for i in range(4)]
        m.tube(pts + pts[:1], 0.010, 5 if hi else 3, "black")
        m.box((a + 0.13, s * (HWS + 0.012), 2.20), (0.07, 0.03, 0.30), "chrome", 0.012 if hi else 0)       # vent
        m.box((a + 0.10, s * (HWS + 0.012), 1.36), (0.07, 0.03, 0.12), "chrome", c)                         # latch
        m.box((b + 0.012, s * (HWS + 0.008), 1.80), (0.018, 0.018, 0.92), "chrome", c)                      # piano hinge
        o = s * (HWS + 0.065)
        m.tube([(x1 + 0.09, s * HWS, 1.38), (x1 + 0.09, o, 1.42), (x1 + 0.09, o, 2.16), (x1 + 0.09, s * HWS, 2.20)], 0.015, 7 if hi else 4)
        for i in range(3 if length < 1 else 5):
            P.marker(m, (x1 + 0.14 + i * 0.30, s * HWS, 1.045), lod, "amber", "y" if s > 0 else "-y")
    m.box((x1 - 0.004, 0, 2.30), (0.02, 0.92, 0.46), "black", c)                                             # rear window


# ---------------- hood, grille shell, fenders ----------------
def hood(m, xb, lod, zf=1.955, zc=HOOD_Z + 0.015):
    xr, xf = xb + HOOD_C, -0.15
    nx = [10, 7, 3, 1][lod]
    k = [6, 4, 2, 1][lod]
    rings = []
    for i in range(nx + 1):
        t = i / nx
        x = xf + (xr - xf) * t
        w = 0.665 + 0.145 * t ** 1.3
        zt = zf + (zc - zf) * t
        r = 0.15
        half = [(w, 0.84), (w, 1.10), (w, 1.40), (w, 1.62), (w, zt - 0.03 - r)]
        half += [(w - r + r * math.cos(a), zt - 0.03 - r + r * math.sin(a)) for a in [j / k * math.pi / 2 for j in range(1, k + 1)]]
        half += [(0.34, zt + 0.018), (0.0, zt + 0.032)]
        rings.append([(x, y, z) for y, z in half] + [(x, -y, z) for y, z in reversed(half[:-1])])
    m.skin(grid(rings), lambda c: (c[0], 0, 1.3))
    if lod < 2:
        for s in (-1, 1):  # panel joint, hinge line and hood catches
            joint = [q[4] if s > 0 else q[-5] for q in rings]
            m.tube([(x, y + s * 0.002, z) for x, y, z in joint], 0.006, 4, "alu")
        m.tube([(p[0], p[1], p[2] + 0.004) for p in (r[len(r) // 2] for r in rings)], 0.007, 4, "alu")
        for s in (-1, 1):
            m.box((xr - 0.10, s * 0.812, 1.52), (0.05, 0.03, 0.14), "chrome", 0.006 if lod == 0 else 0)
            n = 14 if lod == 0 else 8                              # maker's oval on the hood, no logo artwork
            x0 = -0.95
            y = 0.665 + 0.145 * ((-0.15 - x0) / (-0.15 - xr)) ** 1.3
            for rr, dy, sw in ((1.0, 0.010, "chrome"), (0.86, 0.014, "redpaint")):
                pts = [(x0 + 0.095 * rr * math.cos(i * math.tau / n), s * (y + dy), 1.70 + 0.045 * rr * math.sin(i * math.tau / n)) for i in range(n)]
                m.add(pts, [list(range(n))[::-1] if s > 0 else list(range(n))], sw, closed=False)
    m.box(((xf + xr) / 2 - 0.1, 0, 1.12), (abs(xr - xf) - 0.35, 0.84, 1.0), "black")   # engine mass blocks the view through


def rounded(hw, z0, z1, r, n, x, r0=None, crown=0.0):
    """Closed outline in the y-z plane; r0 is the lower corner radius."""
    r0 = r if r0 is None else r0
    out = []
    for cy, cz, rr, a0 in ((hw - r, z1 - r, r, 0), (-hw + r, z1 - r, r, 90), (-hw + r0, z0 + r0, r0, 180), (hw - r0, z0 + r0, r0, 270)):
        if a0 == 90:  # gentle crown along the top edge
            for f in (0.6, 0.2, -0.2, -0.6):
                y = (hw - r) * f
                out.append((x, y, z1 + crown * (1 - (y / (hw - r)) ** 2)))
        out += [(x, cy + rr * math.cos(math.radians(a0 + 90 * i / n)), cz + rr * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return out


def grille(m, lod):
    hi, n = lod == 0, [7, 5, 3, 1][lod]
    c = 0.006 if hi else 0
    outer = dict(hw=0.70, z0=0.80, z1=1.975, r=0.13, n=n, r0=0.02, crown=0.045)
    rings = [rounded(x=-0.17, **outer), rounded(x=-0.045, **outer),
             rounded(0.672, 0.825, 1.948, 0.12, n, -0.015, 0.02, 0.043),
             rounded(0.580, 0.885, 1.850, 0.045, n, -0.022), rounded(0.565, 0.900, 1.835, 0.035, n, -0.012),
             rounded(0.550, 0.915, 1.820, 0.030, n, -0.075)]
    k = len(rings[0])
    v = [p for r in rings for p in r]
    m.add(v, [[a * k + i, a * k + (i + 1) % k, (a + 1) * k + (i + 1) % k, (a + 1) * k + i] for a in range(5) for i in range(k)], "chrome", closed=False)
    m.add(rings[-1], [list(range(k))], "black", closed=False)
    if lod < 3:
        for y in (-0.275, 0.0, 0.275):
            m.box((-0.045, y, 1.367), (0.03, 0.022, 0.90), "chrome", c)
    if lod < 2:
        rows, cols = (46, 9) if hi else (20, 3)
        for i in range(rows):
            m.box((-0.062, 0, 0.935 + i * 0.865 / (rows - 1)), (0.008, 1.09, 0.007 if hi else 0.012), "steel")
        for g in range(4):
            for j in range(cols):
                m.box((-0.058, -0.55 + 0.275 * g + 0.275 * (j + 1) / (cols + 1), 1.367), (0.005, 0.005, 0.89), "steel")
        for y, z in [(0, 0)]:                                     # crown badge, no logo artwork
            nn = 20 if hi else 10
            for rr, x, sw in ((1.0, -0.008, "chrome"), (0.86, -0.004, "redpaint")):
                m.add([(x, 0.088 * rr * math.cos(i * math.tau / nn), 1.925 + 0.042 * rr * math.sin(i * math.tau / nn)) for i in range(nn)],
                      [list(range(nn))], sw, closed=False)
    if hi:
        for s in (-1, 1):  # shell rivets
            for i in range(13):
                m.cyl((-0.02, s * 0.628, 0.95 + i * 0.068), (-0.011, s * 0.628, 0.95 + i * 0.068), 0.006, 6, "alu")


def fenders(m, lod, AXLE=AXLE, turn_lamps=True):
    nf = [18, 13, 7, 4][lod]
    zc = 0.54
    # offsets across the fender: (y, how far below the crown line)
    sec = [(0.60, 0.0), (0.80, -0.004), (0.98, 0.0), (1.09, 0.012), (1.165, 0.045), (1.20, 0.10), (1.205, 0.135)]
    if lod >= 2:
        sec = [(0.60, 0.0), (1.05, 0.0), (1.17, 0.045), (1.205, 0.12)]
    if lod == 3:
        sec = [(0.60, 0.0), (1.20, 0.0)]
    line = []
    for i in range(nf + 1):
        a = math.radians(24 + 156 * i / nf)
        rx = 0.585 + 0.10 * min(max((90 - math.degrees(a)) / -60, 0), 1)
        line.append((math.cos(a), math.sin(a), rx))
    for s in (-1, 1):
        rings = []
        for y, d in sec:
            row = [(-AXLE + (rx - d) * cx, s * y, zc + (0.70 - d) * sz) for cx, sz, rx in line]
            row += [(-AXLE - 0.685 + d, s * y, z) for z in (0.48, 0.42)]
            rings.append(row)
        quads = grid(rings)
        ref = lambda c: (-AXLE, c[1] * 0.75, 0.5)
        m.skin(quads, ref)
        if lod < 3:  # dark underside, just inside the painted skin
            inner = [[(-AXLE + (p[0] + AXLE) * 0.975, p[1] - s * 0.006, 0.5 + (p[2] - 0.5) * 0.98) for p in q] for q in quads]
            o = len(m.f)
            m.skin(inner, ref, "atlas")
            for j in range(o, len(m.f)):
                m.f[j] = m.f[j][::-1]
        if lod == 3:
            continue
        hi, c = lod == 0, 0.008 if lod == 0 else 0
        m.box((-AXLE - 0.69, s * 0.98, 0.33), (0.014, 0.44, 0.26), "rubber")                                   # splash flap
        if lod < 2:
            m.box((-0.14, s * 0.90, 0.86), (0.16, 0.44, 0.02), "steel", 0.004 if hi else 0)                    # front bracket
            if turn_lamps:
                m.box((-0.24, s * 1.185, 0.98), (0.10, 0.03, 0.035), "amber", c)
            P.marker(m, (-AXLE - 0.05, s * 1.02, 1.232), lod, "red", "z")


def lamps(m, lod):
    if lod == 3:
        return
    hi, c = lod == 0, 0.02 if lod == 0 else 0
    for s in (-1, 1):
        y, z = s * 0.92, 1.27
        m.box((-0.13, y, z), (0.19, 0.38, 0.19), "chrome", c)
        if lod < 2:
            m.box((-0.034, y, z), (0.012, 0.33, 0.14), "black")
            for d in (-0.082, 0.082):
                m.box((-0.026, y + d, z), (0.014, 0.148, 0.112), "lens", 0.006 if hi else 0)
            m.tube(smooth([(-0.10, s * 0.68, 1.06), (-0.11, s * 0.80, 1.10), (-0.13, y, 1.12), (-0.13, y, 1.19)], 3 if hi else 1), 0.024, 7 if hi else 4, "chrome")


def bumper(m, lod, rise=0.09):
    if lod == 3:
        m.box((-0.04, 0, 0.58), (0.08, 2.4, 0.42), "chrome")
        return
    n = 3 if lod == 0 else 1
    half = [(0.0, 0.0), (0.0, 0.60), (0.0, 1.00)] + [(-0.10 + 0.10 * math.cos(a), 1.10 + 0.115 * math.sin(a)) for a in [i / n * math.pi / 2 for i in range(n + 1)]] + [(-0.30, 1.215)]
    row = [(x, -y) for x, y in reversed(half[1:])] + half
    k = len(row)

    def lo(y):
        return 0.36 + rise * max(0.0, abs(y) - 0.85) / 0.365
    prof = [(-0.05, 0.0), (-0.012, 0.004), (0.0, 0.03), (0.0, None), (-0.012, None), (-0.05, None)]
    rings = []
    for j, (d, e) in enumerate(prof):
        z = (lambda y, e=e: lo(y) + e) if e is not None else (lambda y, j=j: (0.77, 0.80, 0.805)[j - 3])
        rings.append([(x + d * (1 if abs(y) < 1.1 else 0.3), y * (1 + d * 0.8), z(y)) for x, y in row])
    v = [p for r in rings for p in r]
    f = [[a * k + i, a * k + i + 1, (a + 1) * k + i + 1, (a + 1) * k + i] for a in range(5) for i in range(k - 1)]
    m.add(v, f, "chrome", closed=False)
    m.add([(x - 0.012, y * 0.99, z) for x, y, z in v], [q[::-1] for q in f], "frame", closed=False)
    if lod < 2:
        hi = lod == 0
        for s in (-1, 1):
            m.box((0.0, s * 0.43, 0.66), (0.012, 0.20, 0.085), "black", 0.004 if hi else 0)
            m.cyl((-0.02, s * 0.43, 0.66), (0.010, s * 0.43, 0.66), 0.022, 10 if hi else 6, "steel")
            m.box((-0.14, s * 0.43, 0.70), (0.26, 0.09, 0.16), "frame")
            if hi:
                for z in (0.44, 0.74):
                    m.cyl((-0.002, s * 0.28, z), (0.008, s * 0.28, z), 0.014, 8, "steel")
        m.box((0.002, 0, 0.50), (0.010, 0.305, 0.152), "white")
    else:
        m.box((-0.14, 0, 0.66), (0.2, 0.9, 0.2), "frame")


# ---------------- cab fittings ----------------
def fittings(m, xb, lod, cleaner=True, mirrors=True):
    hi = lod == 0
    c = 0.008 if hi else 0
    if lod < 2:
        for y in (-0.62, -0.31, 0.0, 0.31, 0.62):  # bullet lights
            x, z = xb + 0.90, 2.775
            m.cyl((x - 0.13, y, z), (x, y, z), 0.012, 10 if hi else 6, "chrome", r1=0.040)
            m.cyl((x, y, z), (x + 0.045, y, z), 0.036, 10 if hi else 6, "amber", r1=0.020)
        for s in (-1, 1):  # trumpet horns
            y, z, n = s * 0.46, 2.85, 14 if hi else 7
            m.cyl((xb + 0.20, y, z), (xb + 0.78, y, z), 0.022, n, "chrome", r1=0.036)
            m.cyl((xb + 0.78, y, z), (xb + 0.90, y, z), 0.036, n, "chrome", r1=0.082)
            for d in (0.28, 0.66):
                m.box((xb + d, y, 2.80), (0.05, 0.05, 0.08), "chrome")
    for s in (-1, 1):
        ys, yo, x = s * 0.84, s * 1.21, xb + 1.02
        if lod < 2 and mirrors:  # mirror frame, brace, spot mirror
            for z in (2.60, 1.99):
                m.tube([(xb + 1.02, ys * 0.98, z), (x, yo, z)], 0.013, 6 if hi else 4)
            m.tube([(x, yo, 1.99), (x, yo, 2.60)], 0.011, 6 if hi else 4)
            m.tube([(x, yo * 0.99, 2.58), (xb + 0.98, ys, 2.03)], 0.010, 5 if hi else 3)
            m.box((x - 0.022, yo, 2.31), (0.010, 0.15, 0.40), "lens")
            m.cyl((x - 0.02, yo, 1.93), (x + 0.03, yo, 1.93), 0.085, 14 if hi else 8, "chrome", r1=0.045)
        if mirrors:
            m.box((x + 0.01, yo, 2.31), (0.05, 0.18, 0.43), "chrome", 0.018 if hi else 0)
        if lod < 2:
            hw = 0.92 - 0.085 * 0.40
            m.box((xb + 0.40, s * (hw + 0.012), 1.45), (0.08, 0.03, 0.13), "chrome", c)                       # latch
            m.tube([(xb + 0.25, s * 0.90, 1.35), (xb + 0.25, s * 0.96, 1.40), (xb + 0.25, s * 0.96, 2.36), (xb + 0.25, s * 0.89, 2.40)], 0.014, 7 if hi else 4)
            for z in (1.40, 1.90, 2.48):
                m.cyl((xb + 1.155, s * 0.832, z - 0.045), (xb + 1.155, s * 0.832, z + 0.045), 0.013, 8 if hi else 5, "chrome")
            m.box((xb + 0.62, s * 0.88, 1.115), (0.98, 0.04, 0.10), "alu", c)                                   # skirt trim
            for i in range(4):
                P.marker(m, (xb + 0.24 + i * 0.27, s * 0.895, 1.115), lod, "amber", "y" if s > 0 else "-y")
        if not cleaner:
            continue
        # external air cleaner with bands, rain cap and rubber intake
        n = [24, 16, 8, 5][lod]
        ax, ay = xb + 1.40, s * 1.03
        m.cyl((ax, ay, 1.16), (ax, ay, 1.80), 0.185, n, "alu")
        if lod < 3:
            m.cyl((ax, ay, 1.80), (ax, ay, 1.86), 0.185, n, "chrome", r1=0.08)
            m.cyl((ax, ay, 1.90), (ax, ay, 1.96), 0.09, n, "chrome", r1=0.13)
            m.cyl((ax, ay, 1.96), (ax, ay, 2.00), 0.13, n, "chrome", r1=0.125)
        if lod < 2:
            m.cyl((ax, ay, 1.08), (ax, ay, 1.16), 0.10, n, "chrome", r1=0.185)
            m.cyl((ax, ay, 1.85), (ax, ay, 1.91), 0.07, n, "steel")
            for z in (1.27, 1.52, 1.72):
                m.cyl((ax, ay, z - 0.018), (ax, ay, z + 0.018), 0.190, n, "chrome")
            m.tube([(ax + 0.05, ay, 1.66), (ax + 0.24, ay - s * 0.02, 1.66), (ax + 0.33, s * 0.90, 1.66), (ax + 0.33, s * 0.72, 1.66)], 0.075, 12 if hi else 6, "black")


def interior(m, xb, lod):
    if lod > 1:
        return
    hi, c = lod == 0, 0.03 if lod == 0 else 0
    m.box((xb + 1.12, 0, 1.98), (0.16, 1.50, 0.26), "interior", c)
    m.box((xb + 1.10, 0, 2.115), (0.22, 1.52, 0.035), "black", 0.012 if hi else 0)
    m.box((xb + 0.05, 0, 1.95), (0.03, 1.62, 1.35), "interior")
    m.box((xb + 0.75, 0, 1.33), (0.7, 0.30, 0.26), "frame", c)
    for s in (-1, 1):
        m.box((xb + 0.48, s * 0.43, 1.66), (0.46, 0.48, 0.15), "interior", c)
        m.box((xb + 0.25, s * 0.43, 1.99), (0.12, 0.47, 0.60), "interior", c)
        m.box((xb + 0.24, s * 0.43, 2.36), (0.09, 0.27, 0.17), "interior", 0.03 if hi else 0)
        m.box((xb + 0.48, s * 0.43, 1.40), (0.34, 0.34, 0.40), "frame", 0.02 if hi else 0)
        m.box((xb + 0.68, s * 0.80, 1.72), (0.70, 0.03, 0.44), "interior", 0.01 if hi else 0)
    if hi:
        c0, r = (xb + 0.86, 0.43, 2.05), 0.24
        spin = lambda a: (c0[0] - 0.13 * math.cos(a), c0[1] + r * math.sin(a), c0[2] + r * 0.62 * math.cos(a))
        m.tube([spin(i * math.tau / 24) for i in range(25)], 0.014, 7, "black")
        for a in (0.5, 2.6, 4.7):
            m.tube([c0, spin(a)], 0.010, 5, "steel")
        m.tube([c0, (xb + 1.10, 0.43, 1.86)], 0.03, 8, "black")
        for i in range(12):
            y, z = 0.22 + (i % 6) * 0.085, 1.94 + (i // 6) * 0.085
            m.cyl((xb + 1.04, y, z), (xb + 1.034, y, z), 0.030, 12, "white")
        for i in range(9):
            m.box((xb + 1.036, -0.10 - i * 0.045, 1.97), (0.012, 0.014, 0.04), "chrome")
        m.tube([(xb + 0.72, 0.06, 1.45), (xb + 0.68, 0.10, 2.02)], 0.012, 6, "chrome")
        m.box((xb + 0.68, 0.10, 2.05), (0.05, 0.05, 0.07), "black", 0.012)


# ---------------- chassis ----------------
def chassis(m, lines, st, lod):
    hi = lod == 0
    xb, back = -st["bbc"], -st["bbc"] - st["sleeper"]
    AXLE, top = st.get("axle", globals()["AXLE"]), st.get("stack", STACK_TOP)
    rear_c = -AXLE - st["wb"]
    rears = [rear_c + SPREAD, rear_c - SPREAD]
    end = rears[-1] - st["tail"]
    fw_x = rear_c + 0.25
    P.frame_rails(m, -0.25, end, 0.90, lod)
    n = [22, 14, 8, 5][lod]
    sx, sy = xb + st.get("stack_c", 0.165), 1.045
    t0 = xb - st.get("tank_gap", 0.03) - st["tank"] / 2
    step_c, step_l = st.get("step", (0.64, 0.70)) or (0, 0)     # centre ahead of the back of the cab, length
    stacks = st.get("stacks", (-1, 1))
    for s in (-1, 1):
        P.fuel_tank(m, t0, s, lod, st["tank"], 0.31, 0.68, 0.86)
        if s in stacks:
            m.cyl((sx, s * sy, 1.11), (sx, s * sy, 2.40), 0.118, n, "chrome")
        if s not in stacks:
            pass
        elif st.get("turnout") and lod < 3:  # tip bent rearward
            m.cyl((sx, s * sy, 2.40), (sx, s * sy, top - 0.34), 0.064, n, "chrome")
            tip = [(sx, s * sy, top - 0.36), (sx - 0.01, s * sy, top - 0.22), (sx - 0.07, s * sy, top - 0.09), (sx - 0.18, s * sy, top - 0.045)]
            m.tube(smooth(tip, [4, 2, 1][lod]), 0.0645, n, "chrome")
        else:
            m.cyl((sx, s * sy, 2.40), (sx, s * sy, top), 0.064, n, "chrome")
        if not step_l:
            continue
        m.box((xb + step_c, s * 0.86, 0.63), (step_l, 0.46, 0.42), "alu", 0.012 if hi else 0)   # battery / tool box step
        if lod < 3:
            m.box((xb + step_c, s * 1.12, 0.43), (step_l, 0.12, 0.03), "alu", 0.006 if hi else 0)
    if lod == 3:
        return rears, fw_x, end
    P.axle_beam(m, -AXLE, lod)
    for x in rears:
        P.axle_beam(m, x, lod, drive=True)
    P.fifth_wheel(m, fw_x, COUPLING_Z, lod)
    for s in (-1, 1):
        y = s * sy
        P.mudflap(m, end + 0.06, s * 0.93, lod)
        if s in stacks:
            m.tube(smooth([(sx + 0.42, s * 0.45, 0.98), (sx + 0.22, s * 0.70, 0.95), (sx + 0.02, s * 0.98, 0.93), (sx, y, 1.12)], 5 if hi else 2), 0.062, 14 if hi else 7, "chrome")
        # quarter fender ahead of the drive wheels
        k = 8 if hi else 3
        arc = [math.radians(100 + 62 * i / k) for i in range(k + 1)]
        v = [(rears[0] + rr * abs(math.cos(a)), yy, 0.525 + rr * math.sin(a))
             for yy in (s * 0.64, s * 1.225) for rr in (0.600, 0.570) for a in arc]
        w, f = k + 1, []
        for i in range(k):
            f += [[i, i + 1, 2 * w + i + 1, 2 * w + i], [w + i, 3 * w + i, 3 * w + i + 1, w + i + 1],
                  [i, w + i, w + i + 1, i + 1], [2 * w + i, 2 * w + i + 1, 3 * w + i + 1, 3 * w + i]]
        f += [[0, 2 * w, 3 * w, w], [k, w + k, 3 * w + k, 2 * w + k]]
        m.add(v, f, "alu")
        m.box((rears[0] + 0.50, s * 0.54, 0.86), (0.06, 0.24, 0.05), "frame")
        P.marker(m, (end, s * 0.43, 0.9), lod, "red", "-x")
        if lod < 2 and st.get("tank_steps", True):
            for z in (0.40, 0.76):
                m.box((t0, s * 1.165, z), (0.34, 0.09, 0.03), "alu", 0.006 if hi else 0)
        if hi:
            for i in range(round(step_l / 0.08) - 1):  # tread ribs on the step
                rib = xb + step_c - step_l / 2 + 0.07 + i * 0.08
                m.box((rib, s * 0.86, 0.843), (0.022, 0.43, 0.008), "steel")
                m.box((rib, s * 1.12, 0.448), (0.022, 0.10, 0.008), "steel")
            for col in range(6 if s in stacks else 0):  # perforated heat shield
                a = math.radians(-62 + col * 25) if s > 0 else math.radians(180 + 62 - col * 25)
                a += math.radians(90 if s > 0 else 90)
                px, py = sx + 0.119 * math.cos(a), y + s * 0.119 * abs(math.sin(a))
                for i in range(17):
                    m.cyl((px, py, 1.19 + i * 0.07), (px, py, 1.225 + i * 0.07), 0.006, 4, "black")
            for z in (1.16, 2.35) if s in stacks else ():
                m.cyl((sx, y, z - 0.018), (sx, y, z + 0.018), 0.122, 22, "steel")
                m.box((sx, s * 0.93, z), (0.05, 0.16, 0.04), "frame")
            for i, l in enumerate((1.02, 0.86, 0.62)):  # steer leaf springs
                m.box((-AXLE - 0.04, s * 0.43, 0.66 - i * 0.022), (l, 0.09, 0.018), "frame")
            m.cyl((-AXLE + 0.12, s * 0.62, 0.62), (-AXLE + 0.10, s * 0.55, 1.0), 0.035, 10, "black")
            for i in range(3):
                P.marker(m, (end + 0.02, s * (0.62 + i * 0.12), 0.9), 0, "red", "-x")
            m.box((end + 0.03, s * 0.74, 0.9), (0.03, 0.42, 0.13), "frame", 0.006)
            for x in rears:
                m.cyl((x + 0.55, s * 0.2, 0.80), (x, s * 0.12, 0.72), 0.025, 8, "steel")
            for d in (-0.36, 0.36):
                m.box((t0 + d * st["tank"], s * 0.53, 0.74), (0.08, 0.24, 0.34), "frame", 0.01)
    if lod < 2:
        front_tyre = rears[0] + P.TIRE_R
        deck = min(0.9, back - front_tyre - 0.15)
        if deck > 0.2:
            m.box((back - 0.08 - deck / 2, 0, 1.055), (deck, 0.95, 0.03), "alu", 0.008 if hi else 0)
            for i in range(8 if hi else 0):
                m.box((back - 0.08 - deck * (i + 0.5) / 8, 0, 1.074), (0.02, 0.9, 0.01), "steel")
        for x in (rears[0] + 0.72, rears[0] + 1.02):
            m.cyl((x, -0.3, 0.70), (x, 0.3, 0.70), 0.13, 14 if hi else 8, "black")
        m.box((xb + 0.95, 0, 0.92), (1.0, 0.56, 0.5), "frame", 0.05 if hi else 0)       # gearbox
        m.cyl((xb + 0.4, 0, 0.85), (rears[0], 0, 0.62), 0.055, 12 if hi else 5, "steel")
        m.cyl((rears[0], 0, 0.60), (rears[1], 0, 0.60), 0.05, 10 if hi else 5, "steel")
        m.box((back - 0.03, 0, 1.62), (0.05, 0.52, 0.16), "frame", 0.006 if hi else 0)  # gladhand panel
    if hi:
        a = (back - 0.055, 0, 1.62)
        airline(lines, a, (a[0] - 0.08, 0, 1.94), 0.42)
        m.tube([(back - 0.055, 0.30, 1.5), (back - 0.10, 0.30, 1.6), (back - 0.10, 0.30, 2.2)], 0.012, 6, "chrome")
    return rears, fw_x, end


def build(lod=0, style="standard"):
    st = STYLES[style]
    xb = -st["bbc"]
    body, chas, lines, wheels = Body("cab_body", xb), Mesh("chassis"), Mesh("air_lines"), []
    cab(body, xb, lod)
    visor(body, xb, lod)
    if st["sleeper"]:
        sleeper(body, xb, st["sleeper"], lod)
    elif lod < 2:
        body.box((xb - 0.004, 0, 2.32), (0.02, 0.91, 0.46), "black", 0.006 if lod == 0 else 0)
        body.tube([(xb - 0.012, y, z) for y, z in ((-0.46, 2.09), (0.46, 2.09), (0.46, 2.55), (-0.46, 2.55), (-0.46, 2.09))], 0.014, 6, "black")
    hood(body, xb, lod)
    grille(body, lod)
    fenders(body, lod)
    lamps(body, lod)
    bumper(body, lod)
    fittings(body, xb, lod)
    interior(body, xb, lod)
    rears, fw_x, end = chassis(chas, lines, st, lod)
    P.axle_set(wheels, "steer", -AXLE, lod, False, 1.05)
    for i, x in enumerate(rears):
        P.axle_set(wheels, f"drive{i + 1}", x, lod, True, 1.08)
    back = xb - st["sleeper"]
    info = {"fifth_wheel_x": fw_x, "coupling_z": COUPLING_Z, "wheelbase_m": st["wb"], "cab_back_x": back, "frame_end_x": end,
            "axles_x": [-AXLE] + rears, "tandem": True, "cab": "day" if style == "daycab" else "sleeper",
            "bbc_m": round(st["bbc"], 3), "sleeper_m": round(st["sleeper"], 3), "air_socket": [back - 0.055, 0, 1.62]}
    return [body, chas] + ([lines] if lod == 0 else []) + wheels, info
