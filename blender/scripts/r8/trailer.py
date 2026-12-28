"""53 ft drop-centre livestock trailers: Wilson Silverstar pattern and Merritt pattern.

x = 0 at the nose, trailer extends toward -X, +Z up. The two makes differ in hole layout,
nose shape, roof crown, trim, rear door and axle spacing; see research/trailers/.
"""
import math
from .geo import Mesh
from . import parts as P

FT, IN = 0.3048, 0.0254
L = 53 * FT
HW = 51 * IN
ZTOP = 4.05
KINGPIN_X = -30 * IN
COUPLING_Z = 49 * IN
NOSE_X, NECK_END, REAR_START = -0.60, -3.45, -(L - 18.5 * FT)
Z_FRONT, Z_BELLY, Z_REAR = 1.34, 0.56, 1.22
RAILS = (1.44, 2.62)           # continuous side rails that split the punched tiers
UV_Z = 4.2

# cols across a bay, small hole (w, h), large hole (w, h), all metres
STYLES = {
    "wilson": dict(tag="alu_w", bay=0.62, cols=2, row=0.165, small=(0.20, 0.085), large=(0.30, 0.13),
                   large_top=False, nose_r=0.52, nose_seg=(8, 5, 2, 1), crown=0.05, trim="alu", post=0.045, gap=1.245),
    "merritt": dict(tag="alu_m", bay=0.76, cols=3, row=0.175, small=(0.115, 0.115), large=(0.27, 0.15),
                    large_top=True, nose_r=0.34, nose_seg=(1, 1, 1, 1), crown=0.10, trim="gold", post=0.07, gap=1.37),
}


def uvfn(p):
    return ((-p[0]) / L * 0.996 + 0.002, min(max(p[2] / UV_Z, 0.002), 0.998))


def segments():
    """(x_front, x_back, z_bottom) for neck, belly and rear deck."""
    return [(NOSE_X, NECK_END, Z_FRONT), (NECK_END, REAR_START, Z_BELLY), (REAR_START, -L + 0.1, Z_REAR)]


def tiers(zb):
    """Punched height ranges above a floor level."""
    edges = [zb + 0.17]
    for r in RAILS:
        if r > zb + 0.5:
            edges += [r - 0.05, r + 0.05]
    edges.append(ZTOP - 0.22)
    return list(zip(edges[0::2], edges[1::2]))


def bays(xa, xb, st):
    n = max(1, round(abs(xb - xa) / st["bay"]))
    return [(xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n) for i in range(n)]


def cells(x0, x1, z0, z1, st):
    """(cx, cz, half_w, half_h, hole_w, hole_h) tiling one bay of one tier."""
    big = 0.24
    out = []
    zl = (z1 - big, z1) if st["large_top"] else (z0, z0 + big)
    zs = (z0, z1 - big) if st["large_top"] else (z0 + big, z1)
    out.append(((x0 + x1) / 2, sum(zl) / 2, abs(x1 - x0) / 2, big / 2, *st["large"]))
    rows = max(1, round((zs[1] - zs[0]) / st["row"]))
    dz, dx = (zs[1] - zs[0]) / rows, (x1 - x0) / st["cols"]
    for c in range(st["cols"]):
        for r in range(rows):
            out.append((x0 + dx * (c + 0.5), zs[0] + dz * (r + 0.5), abs(dx) / 2, dz / 2, *st["small"]))
    return out


def all_cells(st):
    for xa, xb, zb in segments():
        for x0, x1 in bays(xa, xb, st):
            for z0, z1 in tiers(zb):
                yield from cells(x0, x1, z0, z1, st)


def punched(m, st, n=8):
    """Sheet metal with real openings on both sides (double-sided material)."""
    ang = [math.tau * (i + 0.5) / n for i in range(n)]
    for s in (-1, 1):
        verts, faces, uvs = [], [], []
        for cx, cz, ax, az, hw, hh in all_cells(st):
            rx, rz = hw / 2, hh / 2
            inner = [(cx + math.copysign(rx - rz, math.cos(a)) + rz * math.cos(a), cz + rz * math.sin(a)) for a in ang]
            outer = []
            for a in ang:
                k = 1 / max(abs(math.cos(a)) / 1, abs(math.sin(a)) / 1)
                outer.append((cx + ax * math.cos(a) * k, cz + az * math.sin(a) * k))
            for i, (ux, uz) in ((0, (1, 1)), (3, (-1, 1)), (4, (-1, -1)), (7, (1, -1))):  # snap to cell corners
                outer[i] = (cx + ux * ax, cz + uz * az)
            o = len(verts)
            verts += [(x, s * HW, z) for x, z in outer + inner]
            for i in range(n):
                j = (i + 1) % n
                f = [o + i, o + n + i, o + n + j, o + j]
                f = f if s > 0 else f[::-1]
                faces.append(f)
                uvs.append([uvfn(verts[q]) for q in f])
        m.add(verts, faces, mat=st["tag"], uvs=uvs, closed=False)


def sheet(m, mat, s, x0, x1, z0, z1):
    v = [(x0, s * HW, z0), (x1, s * HW, z0), (x1, s * HW, z1), (x0, s * HW, z1)]
    f = [0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]
    m.add(v, [f], mat=mat, uvs=[[uvfn(v[i]) for i in f]], closed=False)


def side_walls(m, st, kind, lod):
    if lod == 0:
        punched(m, st)
    c = 0.008 if lod == 0 else 0
    for s in (-1, 1):
        for xa, xb, zb in segments():
            if lod >= 2:
                sheet(m, "punch_" + kind, s, xa, xb, zb, ZTOP)
                if st["trim"] != "alu":  # coloured trim identifies the make at distance
                    m.box(((xa + xb) / 2, s * (HW + 0.01), ZTOP - 0.09), (abs(xb - xa), 0.03, 0.18), st["trim"])
                continue
            ts = tiers(zb)
            for z0, z1 in ts if lod else []:
                sheet(m, "punch_" + kind, s, xa, xb, z0, z1)
            for z0, z1 in [(zb, ts[0][0]), (ts[-1][1], ZTOP)] + [(a[1], b[0]) for a, b in zip(ts, ts[1:])]:
                sheet(m, st["tag"], s, xa, xb, z0, z1)
            mid, ln = (xa + xb) / 2, abs(xb - xa)
            if lod == 0:
                bs = bays(xa, xb, st)
                own = zb == Z_BELLY  # the belly section owns the posts at both drop joints
                xs = [b[0] for b in bs[0 if own or xa == NOSE_X else 1:]] + ([xb] if own or xa == REAR_START else [])
                for x in xs:
                    m.box((x, s * (HW + 0.014), (zb + ZTOP) / 2), (st["post"], 0.028, ZTOP - zb - 0.06), "alu", 0.008)
                if kind == "wilson":  # extra slim horizontal stiffeners, a Silverstar cue
                    for z0, z1 in ts:
                        for z in (z0 + 0.24, z0 + 0.24 + (z1 - z0 - 0.24) / 2):
                            m.box((mid, s * (HW + 0.01), z), (ln, 0.02, 0.022), "alu")
            for z, h, out in [(zb + 0.07, 0.14, 0.032)] + [(r, 0.09, 0.034) for r in RAILS if r > zb + 0.5]:
                m.box((mid, s * (HW + out / 2), z), (ln, out, h), "alu", c)
            m.box((mid, s * (HW + 0.016), ZTOP - 0.09), (ln, 0.036, 0.18), st["trim"], c)
            step = 0.30 if lod == 0 else 0.60
            for i in range(int(ln / step)):  # DOT conspicuity tape
                m.box((xa - (i + 0.5) * step, s * (HW + 0.034), zb + 0.07), (step * 0.97, 0.004, 0.05),
                      "tape_r" if i % 2 else "tape_w")
            for x in (xa - 0.15, mid, xb + 0.15):
                P.marker(m, (x, s * (HW + 0.032), zb + 0.12), lod, "amber", "y" if s > 0 else "-y")
                P.marker(m, (x, s * (HW + 0.032), ZTOP - 0.09), lod, "amber", "y" if s > 0 else "-y")
    # bulkheads closing the drop frame
    m.box((NECK_END, 0, (Z_BELLY + Z_FRONT) / 2), (0.05, 2 * HW, Z_FRONT - Z_BELLY), "alu")
    m.box((REAR_START, 0, (Z_BELLY + Z_REAR) / 2), (0.05, 2 * HW, Z_REAR - Z_BELLY), "alu")


def nose(m, st, kind, lod):
    r, n = st["nose_r"], st["nose_seg"][lod]
    q = math.pi / 2
    arc = [q - i / n * q for i in range(n + 1)]
    plan = [(NOSE_X, HW)] + [(-r + r * math.cos(a), HW - r + r * math.sin(a)) for a in arc]
    plan += [(x, -y) for x, y in reversed(plan)]
    levels = [(Z_FRONT, 0), (ZTOP - 0.06, 0), (ZTOP, 0.03), (ZTOP + st["crown"], 0.42)]
    # upper rings shrink toward the roof line, never past it
    verts = [(NOSE_X + (x - NOSE_X) * (1 - 1.2 * d), y * (1 - d / HW), z) for z, d in levels for x, y in plan]
    k = len(plan)
    faces = [[l * k + i + 1, l * k + i, (l + 1) * k + i, (l + 1) * k + i + 1] for l in range(len(levels) - 1) for i in range(k - 1)]
    s = [0.0]
    for a, b in zip(plan, plan[1:]):
        s.append(s[-1] + math.dist(a, b))
    m.add(verts, faces, mat=st["tag"], uvs=[[(0.3 + s[i % k] / L, verts[i][2] / UV_Z) for i in f] for f in faces], closed=False)
    m.add(verts[:k], [list(range(k))], "alu", closed=False)
    m.add(verts[-k:], [list(range(k))[::-1]], "alu", closed=False)
    if lod >= 2:
        if st["trim"] != "alu":
            for sy in (-1, 1):
                m.box((0.004, sy * (HW - r), (Z_FRONT + ZTOP) / 2), (0.04, 0.07, ZTOP - Z_FRONT - 0.12), st["trim"])
        return
    c = 0.006 if lod == 0 else 0
    zc, h = (Z_FRONT + ZTOP) / 2, ZTOP - Z_FRONT - 0.12
    if kind == "wilson":
        for a in (arc[1:-1] if lod == 0 else []):  # riveted vertical strips round the corner
            for sy in (-1, 1):
                x, y = -r + (r + 0.004) * math.cos(a), HW - r + (r + 0.004) * math.sin(a)
                m.cyl((x, sy * y, zc - h / 2), (x, sy * y, zc + h / 2), 0.012, 5, "alu")
        m.box((0.006, 0, 3.55), (0.012, 0.78, 0.22), "redpaint", c)
        m.box((0.010, 0, 3.55), (0.012, 0.70, 0.15), "white")
    else:
        for y in (-0.62, -0.31, 0.0, 0.31, 0.62):  # formed ribs on a flat face
            m.box((0.012, y, zc), (0.03, 0.06, h), "alu", c)
        for sy in (-1, 1):  # painted corner posts and header
            m.box((0.004, sy * (HW - r), zc), (0.04, 0.07, h), "gold", c)
            m.box((-r - 0.02, sy * (HW + 0.004), zc), (0.08, 0.04, h), "gold", c)
        m.box((-0.03, 0, ZTOP - 0.03), (0.09, 2 * (HW - r), 0.09), "gold", c)
    for y in (-0.7, -0.15, 0.0, 0.15, 0.7):
        P.marker(m, (0.0, y, ZTOP - 0.15), lod, "amber", "x")


def roof(m, st, lod):
    h = st["crown"]
    prof = [(-HW, 0), (-HW + 0.1, h * 0.6), (-HW + 0.45, h), (HW - 0.45, h), (HW - 0.1, h * 0.6), (HW, 0)]
    verts = [(x, y, ZTOP - 0.002 + z) for x in (NOSE_X, -L + 0.02) for y, z in prof]
    faces = [[i, i + 1, 7 + i, 6 + i] for i in range(5)] + [[5, 4, 3, 2, 1, 0], [6, 7, 8, 9, 10, 11]]
    uvs = [[((-verts[i][0]) / L * 0.99 + 0.004, 0.975 + 0.02 * (verts[i][1] + HW) / (2 * HW)) for i in f] for f in faces]
    m.add(verts, faces, mat=st["tag"], uvs=uvs, closed=False)
    if lod == 0:
        for i in range(24):
            m.box((NOSE_X - 0.1 - i * (L - 0.9) / 23, 0, ZTOP + h), (0.05, 2 * HW - 0.95, 0.012), "alu")


def decks(m, lod):
    if lod > 1:
        return
    for (xa, xb, zb), up in zip(segments(), (2.62, 2.30, 2.62)):
        for z, t in ((zb + 0.04, 0.08), (up, 0.05)):
            m.box(((xa + xb) / 2, 0, z), (abs(xb - xa) - 0.02, 2 * HW - 0.06, t), "steel")
    if lod == 0:  # ramps and divide gates seen through the openings
        for x0, x1 in ((NECK_END - 0.1, NECK_END - 1.9), (REAR_START + 0.1, REAR_START + 1.9)):
            m.prism([(x0, 2.3), (x1, 0.62), (x1, 0.57), (x0, 2.25)], -0.5, 0.3, "steel")
        for x, zb in ((-2.2, Z_FRONT), (-6.1, Z_BELLY), (-8.3, Z_BELLY), (-12.9, Z_REAR)):
            for i in range(4):
                m.box((x, 0, zb + 0.3 + i * 0.27), (0.04, 2 * HW - 0.1, 0.05), "alu")


def rear_end(m, door, st, kind, lod):
    x, c = -L + 0.07, 0.015 if lod == 0 else 0
    for s in (-1, 1):
        m.box((x, s * (HW - 0.06), (Z_REAR + ZTOP) / 2), (0.156, 0.14, ZTOP - Z_REAR + 0.01), "alu", c)  # proud of the headers
    m.box((x, 0, ZTOP - 0.09), (0.14, 2 * HW - 0.02, 0.18), st["trim"], c)
    m.box((x, 0, Z_REAR + 0.08), (0.14, 2 * HW - 0.02, 0.16), "alu", c)
    z0, z1, w = Z_REAR + 0.16, ZTOP - 0.18, HW - 0.13
    if kind == "wilson":  # slatted roll-up door
        n = 18 if lod == 0 else 1
        dz = (z1 - z0) / n
        for i in range(n):
            door.box((x, 0, z0 + (i + 0.5) * dz), (0.03, 2 * w, dz - (0.01 if lod == 0 else 0)), "alu", 0.01 if lod == 0 else 0)
        if lod == 0:
            door.box((x - 0.03, 0, z0 + 0.12), (0.03, 0.35, 0.04), "chrome", 0.008)
    else:  # ribbed double swing doors with lock rods
        for s in (-1, 1):
            door.box((x, s * w / 2, (z0 + z1) / 2), (0.035, w - 0.012, z1 - z0), "alu", 0.01 if lod == 0 else 0)
            if lod == 0:
                for i in range(6):
                    door.box((x - 0.025, s * w / 2, z0 + 0.15 + i * (z1 - z0 - 0.3) / 5), (0.02, w - 0.08, 0.05), "alu", 0.006)
                for dy in (0.12, w - 0.14):
                    door.tube([(x - 0.05, s * dy, z0), (x - 0.05, s * dy, z1)], 0.017, 6, "chrome")
    b = -L
    if lod < 2:
        for y in (-0.15, 0.0, 0.15, HW - 0.1, -HW + 0.1):
            P.marker(m, (b, y, ZTOP - 0.09), lod, "red", "-x")
        for s in (-1, 1):
            for i in range(3):
                P.marker(m, (b, s * (0.72 + i * 0.13), Z_REAR + 0.08), lod, "red", "-x")
        for i in range(8):
            m.box((b + 0.046, -1.0 + i * 0.2857, 0.55), (0.004, 0.28, 0.07), "tape_r" if i % 2 else "tape_w")
    m.box((b + 0.1, 0, 0.55), (0.1, 2.3, 0.11), "alu", c)  # underride guard
    for s in (-1, 1):
        m.box((b + 0.14, s * 0.6, 0.9), (0.09, 0.09, 0.66), "alu", c)


def side_door(m, kind, lod):
    if lod > 1:
        return
    s, hi = -1, lod == 0
    xc, w = (-6.55, 0.80) if kind == "wilson" else (-2.4, 0.72)
    z0, z1 = (Z_BELLY + 0.16, 2.55) if kind == "wilson" else (Z_FRONT + 0.16, 2.55)
    y = s * (HW + 0.03)
    for x in (xc - w / 2, xc + w / 2):
        m.box((x, y, (z0 + z1) / 2), (0.06, 0.05, z1 - z0), "alu", 0.008 if hi else 0)
    for z in (z0, z1, (z0 + z1) / 2):
        m.box((xc, y, z), (w, 0.05, 0.06), "alu", 0.008 if hi else 0)
    if hi:
        zc = (z0 + z1) / 2
        m.tube([(xc + 0.28, y - 0.035, zc - 0.35), (xc + 0.28, y - 0.035, zc + 0.35)], 0.015, 6, "chrome")
        lx, yo = REAR_START + 0.5, s * (HW + 0.08)  # climbing ladder
        for dx in (0, 0.36):
            m.tube([(lx + dx, yo, Z_BELLY + 0.1), (lx + dx, yo, ZTOP - 0.05)], 0.016, 5, "alu")
        for i in range(11):
            m.tube([(lx, yo, Z_BELLY + 0.2 + i * 0.31), (lx + 0.36, yo, Z_BELLY + 0.2 + i * 0.31)], 0.014, 5, "alu")


def underbody(m, gear, st, lod, spread):
    c = 0.012 if lod == 0 else 0
    rear = -L + (1.35 if spread else 1.55)
    axles = [rear + (3.07 if spread else st["gap"]), rear]
    for s in (-1, 1):
        m.box(((REAR_START - L) / 2, s * 0.43, Z_REAR - 0.1), (L + REAR_START - 0.2, 0.09, 0.2), "alu", c)
    for x in axles if lod < 3 else []:
        P.axle_beam(m, x, lod)
        if lod == 0:
            for s in (-1, 1):
                m.box((x + 0.1, s * 0.43, 0.86), (0.16, 0.11, 0.5), "frame", 0.02)
    m.box((KINGPIN_X - 0.45, 0, COUPLING_Z + 0.048), (2.0, 2.2, 0.092), "frame", c)
    if lod < 3:
        for s in (-1, 1):
            P.mudflap(m, rear - 0.72, s * 0.95, lod)
        m.cyl((KINGPIN_X, 0, COUPLING_Z + 0.01), (KINGPIN_X, 0, COUPLING_Z - 0.085), 0.045, 12 if lod == 0 else 6, "steel")
    gx = NECK_END - 0.5
    for s in (-1, 1):
        y = s * 0.82
        gear.box((gx, y, 0.50), (0.13, 0.13, 0.24), "alu", c)
        gear.box((gx, y, 0.23), (0.09, 0.09, 0.34), "steel")
        gear.box((gx, y, 0.035), (0.34, 0.32, 0.05), "frame", c)
        if lod == 0:
            gear.tube([(gx, y, 0.38), (gx - 0.5, y, Z_BELLY)], 0.028, 6, "steel")
    if lod == 0:
        gear.tube([(gx, -0.82, 0.48), (gx, 0.82, 0.48)], 0.03, 6, "steel")
        gear.tube([(gx, 0.88, 0.5), (gx, 1.15, 0.5), (gx, 1.15, 0.38), (gx, 1.25, 0.38)], 0.012, 5, "steel")
    return axles


def spare_tire(m, lod):
    """Wilson photo shows the spare carried flat against the nose."""
    if lod > 1:
        return
    cx, cz, R, n = 0.17, 2.15, P.TIRE_R, 24 if lod == 0 else 12
    prof = [(0.28, -0.11), (0.37, -0.145), (0.47, -0.135), (R, -0.1), (R, 0.1), (0.47, 0.135), (0.37, 0.145), (0.28, 0.11)]
    for (r0, a0), (r1, a1) in zip(prof, prof[1:]):
        v = [(cx + a, r * math.cos(i * math.tau / n), cz + r * math.sin(i * math.tau / n)) for r, a in ((r0, a0), (r1, a1)) for i in range(n)]
        m.add(v, [[n + i, i, (i + 1) % n, n + (i + 1) % n][::-1] for i in range(n)], "rubber", closed=False)
    m.cyl((cx - 0.17, 0, cz), (cx + 0.05, 0, cz), 0.28, n, "chrome")
    m.cyl((cx + 0.05, 0, cz), (cx + 0.12, 0, cz), 0.075, 10, "steel")


def build(kind="wilson", lod=0, spread=False):
    st = STYLES[kind]
    body = Mesh("body")
    door = Mesh("rear_door", (-L + 0.07, 0, ZTOP - 0.18))
    gear = Mesh("landing_gear", (NECK_END - 0.5, 0, Z_BELLY))
    side_walls(body, st, kind, lod)
    nose(body, st, kind, lod)
    roof(body, st, lod)
    decks(body, lod)
    rear_end(body, door, st, kind, lod)
    side_door(body, kind, lod)
    axles = underbody(body, gear, st, lod, spread)
    if kind == "wilson":
        spare_tire(body, lod)
    wheels = []
    for i, x in enumerate(axles):
        P.axle_set(wheels, f"axle{i + 1}", x, lod, True, 1.15)
    info = {"kingpin_x": KINGPIN_X, "coupling_z": COUPLING_Z, "neck_end_x": NECK_END, "axles_x": axles, "spread": spread}
    return [body, door, gear] + wheels, info
