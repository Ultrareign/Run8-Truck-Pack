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
NOSE_X = -0.60
Z_FRONT, Z_BELLY, Z_REAR = 1.34, 0.56, 1.22
UV_Z = 4.2
NOSE_U, BOARD_U = 0.70, (0.72, 0.998)   # nose texture: wrap on the left, lettering panel on the right
AIR_Y = {"wilson": 0.58, "merritt": 0.0}
BIG = 0.24                     # height of the strip that holds the large slot
LEG = 0.14                     # landing legs stand just behind the drop
AIR_Z = 1.48                   # gladhand height on the nose

# cols across a bay, small hole (w, h), large hole (w, h), all metres
STYLES = {
    "wilson": dict(kind="wilson", board=(0.345, 1.28, 1.70, 3.99), tag="alu_w", bay=0.62, cols=2, row=0.165, small=(0.20, 0.085), large=(0.30, 0.13),
                   large_top=False, nose_r=0.52, nose_seg=(8, 5, 2, 1), crown=0.05, trim="trim_w", post=0.045, gap=1.245,
                   neck=-10 * FT, rear=-(L - 19 * FT), gusset=0.35, two_slots=False,
                   deck=dict(rails=(2.62,), tiers=((1.51, 2.57), (2.67, 3.83))),
                   belly=dict(rails=(1.44, 2.62), tiers=((0.78, 1.39), (1.49, 2.57), (2.67, 3.83)))),
    "merritt": dict(kind="merritt", board=(0.062, 1.50, 3.18, 3.62), tag="alu_m", bay=0.74, cols=3, row=0.165, small=(0.115, 0.115), large=(0.27, 0.15),
                    large_top=True, nose_r=0.34, nose_seg=(1, 1, 1, 1), crown=0.10, trim="trim_m", post=0.05, gap=1.37,
                    neck=-10.5 * FT, rear=-(L - 15 * FT), gusset=0.80, two_slots=True,
                    deck=dict(rails=(2.72,), tiers=((1.60, 2.67), (2.77, 3.83))),
                    belly=dict(rails=(2.42,), tiers=((0.95, 2.37), (2.47, 3.83)))),
}


def uvfn(p):
    return ((-p[0]) / L * 0.996 + 0.002, min(max(p[2] / UV_Z, 0.002), 0.998))


def segments(st):
    """(x_front, x_back, z_bottom, wall layout) for neck, belly and rear deck."""
    return [(NOSE_X, st["neck"], Z_FRONT, st["deck"]), (st["neck"], st["rear"], Z_BELLY, st["belly"]),
            (st["rear"], -L + 0.1, Z_REAR, st["deck"])]


def bays(xa, xb, st):
    n = max(1, round(abs(xb - xa) / st["bay"]))
    return [(xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n) for i in range(n)]


def cells(x0, x1, z0, z1, st):
    """(cx, cz, half_w, half_h, hole_w, hole_h) tiling one bay of one tier."""
    big = BIG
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
    for xa, xb, zb, wall in segments(st):
        for x0, x1 in bays(xa, xb, st):
            for z0, z1 in wall["tiers"]:
                if zb == Z_BELLY and st["two_slots"]:  # second slot half way down
                    mid = (z0 + z1) / 2
                    yield from cells(x0, x1, z0, mid, st)
                    yield from cells(x0, x1, mid, z1, st)
                else:
                    yield from cells(x0, x1, z0, z1, st)


def is_slot(cell, st):
    return tuple(cell[4:6]) == tuple(st["large"])


def small_hole_sheets(m, st, kind):
    """LOD1: the small-hole areas between the real slots, as textured sheets."""
    for xa, xb, zb, wall in segments(st):
        for z0, z1 in wall["tiers"]:
            mid = (z0 + z1) / 2
            for a, b in ((z0, mid), (mid, z1)) if zb == Z_BELLY and st["two_slots"] else ((z0, z1),):
                a, b = (a, b - BIG) if st["large_top"] else (a + BIG, b)
                for s in (-1, 1):
                    sheet(m, "punch_" + kind, s, xa, xb, a, b)


def punched(m, st, n=8, slots_only=False):
    """Sheet metal with real openings on both sides (double-sided material)."""
    ang = [math.tau * (i + 0.5) / n for i in range(n)]
    for s in (-1, 1):
        verts, faces, uvs = [], [], []
        for cx, cz, ax, az, hw, hh in (c for c in all_cells(st) if not slots_only or is_slot(c, st)):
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


def side_ladders(m, st):
    """Climbing rungs set between posts at three stations (seen on the Wilson photos)."""
    neck, belly, rear = [bays(a, b, st) for a, b, _, _ in segments(st)]
    for s in (-1, 1):
        for (x0, x1), z in ((neck[0], 1.75), (belly[1], 0.95), (belly[-1], 0.95)):
            while z < 3.8:
                m.box(((x0 + x1) / 2, s * (HW + 0.045), z), (abs(x1 - x0) + 0.04, 0.026, 0.026), "alu")
                z += 0.36


def gussets(m, st, lod):
    """Angled plates closing the corner between neck floor and belly."""
    g = st["gusset"]
    for s in (-1, 1):
        poly = [(st["neck"] + g, Z_FRONT), (st["neck"], Z_FRONT), (st["neck"], Z_FRONT - 0.95 * g)]
        m.prism(poly, s * (HW - 0.03), s * HW, "alu")


def side_walls(m, st, kind, lod):
    if lod < 2:
        punched(m, st, slots_only=lod == 1)
    if lod == 1:
        small_hole_sheets(m, st, kind)
    c = 0.008 if lod == 0 else 0
    for s in (-1, 1):
        for xa, xb, zb, wall in segments(st):
            if lod >= 2:
                sheet(m, "punch_" + kind, s, xa, xb, zb, ZTOP)
                mid, ln = (xa + xb) / 2, abs(xb - xa)
                m.box((mid, s * (HW + 0.01), ZTOP - 0.09), (ln, 0.03, 0.18), st["trim"])
                if lod == 2:
                    for z, h in [(zb + 0.07, 0.14)] + [(q, 0.09) for q in wall["rails"]]:
                        m.box((mid, s * (HW + 0.016), z), (ln, 0.032, h), "alu")
                    for x0, _ in bays(xa, xb, st)[0 if zb == Z_BELLY or xa == NOSE_X else 1:]:
                        m.box((x0, s * (HW + 0.012), (zb + ZTOP) / 2), (st["post"], 0.024, ZTOP - zb - 0.06), "alu")
                    for i in range(int(ln / 1.2)):
                        m.box((xa - (i + 0.5) * 1.2, s * (HW + 0.033), zb + 0.07), (0.6, 0.004, 0.05), "tape_r")
                continue
            ts = wall["tiers"]
            for z0, z1 in [(zb, ts[0][0]), (ts[-1][1], ZTOP)] + [(a[1], b[0]) for a, b in zip(ts, ts[1:])]:
                sheet(m, st["tag"], s, xa, xb, z0, z1)
            mid, ln = (xa + xb) / 2, abs(xb - xa)
            if lod < 2:
                bs = bays(xa, xb, st)
                own = zb == Z_BELLY  # the belly section owns the posts at both drop joints
                xs = [b[0] for b in bs[0 if own or xa == NOSE_X else 1:]] + ([xb] if own or xa == st["rear"] else [])
                for x in xs:
                    m.box((x, s * (HW + 0.014), (zb + ZTOP) / 2), (st["post"], 0.028, ZTOP - zb - 0.06), "alu", c)
                if kind == "wilson":  # extra slim horizontal stiffeners, a Silverstar cue
                    for z0, z1 in ts:
                        m.box((mid, s * (HW + 0.01), z0 + 0.24), (ln, 0.02, 0.022), "alu")
            for z, h, out in [(zb + 0.07, 0.14, 0.032)] + [(r, 0.09, 0.034) for r in wall["rails"]]:
                m.box((mid, s * (HW + out / 2), z), (ln, out, h), "alu", c)
            m.box((mid, s * (HW + 0.016), ZTOP - 0.09), (ln, 0.036, 0.18), st["trim"], c)
            step = 0.30
            for i in range(int(ln / step)):  # DOT conspicuity tape
                m.box((xa - (i + 0.5) * step, s * (HW + 0.034), zb + 0.07), (step * 0.97, 0.004, 0.05),
                      "tape_r" if i % 2 else "tape_w")
            for x in (xa - 0.15, mid, xb + 0.15):
                P.marker(m, (x, s * (HW + 0.032), zb + 0.12), lod, "amber", "y" if s > 0 else "-y")
                P.marker(m, (x, s * (HW + 0.032), ZTOP - 0.09), lod, "amber", "y" if s > 0 else "-y")
    # bulkheads closing the drop frame
    m.box((st["neck"], 0, (Z_BELLY + Z_FRONT) / 2), (0.05, 2 * HW, Z_FRONT - Z_BELLY), "alu")
    m.box((st["rear"], 0, (Z_BELLY + Z_REAR) / 2), (0.05, 2 * HW, Z_REAR - Z_BELLY), "alu")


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
    span, top = s[-1], ZTOP + st["crown"]
    m.add(verts, faces, mat="nose_" + kind, uvs=[[(NOSE_U * s[i % k] / span, (verts[i][2] - Z_FRONT) / (top - Z_FRONT)) for i in f] for f in faces], closed=False)
    m.add(verts[:k], [list(range(k))], "alu", closed=False)
    m.add(verts[-k:], [list(range(k))[::-1]], "alu", closed=False)
    c = 0.006 if lod == 0 else 0
    zc, h = (Z_FRONT + ZTOP) / 2, ZTOP - Z_FRONT - 0.12
    if kind == "wilson":
        wilson_nose(m, plan, lod, c)
    else:
        for sy in (-1, 1):  # painted corner posts
            m.box((0.004, sy * (HW - r), zc), (0.04, 0.07, h), st["trim"], c)
        if lod < 3:
            for y in (-0.62, -0.31, 0.0, 0.31, 0.62):  # formed ribs on a flat face
                m.box((0.012, y, zc), (0.03, 0.06, h), "alu", c)
        if lod < 2:
            for sy in (-1, 1):
                m.box((-r - 0.02, sy * (HW + 0.004), zc), (0.08, 0.04, h), st["trim"], c)
            m.box((-0.03, 0, ZTOP - 0.03), (0.09, 2 * (HW - r), 0.09), st["trim"], c)
    board(m, st, lod)
    if lod >= 2:
        return
    y0 = AIR_Y[kind]
    if kind == "merritt":
        m.box((0.014, y0, AIR_Z), (0.03, 0.5, 0.12), "frame", c)  # gladhand panel
    else:
        m.box((0.03, y0 - 0.16, AIR_Z), (0.05, 0.10, 0.10), "steel", 0.012 if lod == 0 else 0)
        for dy, sw in ((0.0, "black"), (0.16, "redpaint")):
            m.cyl((0.0, y0 + dy, AIR_Z), (0.055, y0 + dy, AIR_Z), 0.03, 10 if lod == 0 else 6, sw)
    for y in (-0.72, 0.72) if kind == "wilson" else (-0.7, -0.15, 0.0, 0.15, 0.7):
        P.marker(m, (0.0, y, ZTOP - 0.10), lod, "amber", "x")


def board(m, st, lod):
    """Flat lettering panel with its own strip of the nose texture."""
    x, w, z0, z1 = st["board"]
    v = [(x, -w / 2, z0), (x, w / 2, z0), (x, w / 2, z1), (x, -w / 2, z1)]
    m.add(v, [[0, 1, 2, 3]], mat="nose_" + st["kind"], uvs=[[(BOARD_U[0], 0), (BOARD_U[1], 0), (BOARD_U[1], 1), (BOARD_U[0], 1)]], closed=False)
    if st["kind"] == "merritt":  # the panel needs a body; the Wilson panel is the box lid
        m.box((x - 0.016, 0, (z0 + z1) / 2), (0.028, w + 0.03, z1 - z0 + 0.03), "alu", 0.006 if lod == 0 else 0)


def wilson_nose(m, plan, lod, c):
    """Storage box, seam bands and skirt, proportions read from a straight-on photo."""
    x, w, z0, z1 = STYLES["wilson"]["board"]
    d = x - 0.004
    m.box((d / 2, 0, (z0 + z1) / 2), (d, w + 0.05, z1 - z0 + 0.05), "alu", 0.012 if lod == 0 else 0)

    def wrap(z, h, out, ylim):
        """Strip that follows the nose from the side wall to |y| = ylim."""
        for sy in (-1, 1):
            row = [(px, py) for px, py in plan if py * sy > ylim] + [(0.0, sy * ylim)]
            if sy < 0:
                row = [(0.0, sy * ylim)] + row[:-1]
            v = []
            for px, py in row:
                nx, ny = px + STYLES["wilson"]["nose_r"], abs(py) - (HW - STYLES["wilson"]["nose_r"])
                q = math.hypot(max(nx, 0), max(ny, 0)) or 1
                ox, oy = (max(nx, 0) / q * out, max(ny, 0) / q * out * sy) if ny > 0 else (out, 0)
                v += [(px + ox, py + oy, z - h / 2), (px + ox, py + oy, z + h / 2)]
            m.add(v, [[2 * i + 2, 2 * i, 2 * i + 1, 2 * i + 3] for i in range(len(row) - 1)], "alu" if h > 0.1 else "chrome", closed=False)
    if lod < 3:
        wrap(Z_FRONT + 0.105, 0.21, 0.012, 0.0)
    if lod < 2:
        for z in (1.97, 2.24, 3.635, 3.86):
            wrap(z, 0.045, 0.010, w / 2 + 0.03)
        for sy in (-1, 1):
            m.box((d * 0.55, sy * (w / 2 + 0.045), (z0 + z1) / 2), (d * 0.75, 0.03, z1 - z0), "steel", c)   # tread-plate edge
            m.tube([(d * 0.45, sy * (w / 2 + 0.085), z0 - 0.02), (d * 0.45, sy * (w / 2 + 0.085), z1 - 0.05)], 0.014, 6 if lod == 0 else 4, "chrome")
        m.box((x + 0.012, 0, z0 + 0.63 * (z1 - z0)), (0.022, 0.28, 0.035), "chrome", c)
    if lod == 0:
        for sy in (-1, 1):
            for z in (z0 + 0.18, z0 + 0.9, z1 - 0.3):
                m.box((d * 0.45, sy * (w / 2 + 0.075), z), (0.07, 0.05, 0.05), "alu", 0.006)
        for y in (-0.30, 0.0, 0.30):
            m.box((0.05, y, z0 - 0.09), (0.10, 0.10, 0.05), "alu", 0.006)
        m.cyl((0.06, -0.60, z0 - 0.07), (0.06, -0.36, z0 - 0.07), 0.035, 10, "black")


def roof(m, st, lod):
    h = st["crown"]
    prof = [(-HW, 0), (-HW + 0.1, h * 0.6), (-HW + 0.45, h), (HW - 0.45, h), (HW - 0.1, h * 0.6), (HW, 0)]
    verts = [(x, y, ZTOP - 0.002 + z) for x in (NOSE_X, -L + 0.02) for y, z in prof]
    faces = [[i, i + 1, 7 + i, 6 + i] for i in range(5)] + [[5, 4, 3, 2, 1, 0], [6, 7, 8, 9, 10, 11]]
    uvs = [[((-verts[i][0]) / L * 0.99 + 0.004, 0.975 + 0.02 * (verts[i][1] + HW) / (2 * HW)) for i in f] for f in faces]
    m.add(verts, faces, mat=st["tag"], uvs=uvs, closed=False)
    if lod == 0:
        for i in range(24 if st["kind"] == "wilson" else 20):
            m.box((NOSE_X - 0.1 - i * (L - 0.9) / (23 if st["kind"] == "wilson" else 19), 0, ZTOP + h), (0.05, 2 * HW - 0.95, 0.012), "alu")


def decks(m, st, lod):
    if lod > 1:
        return
    for (xa, xb, zb, wall), up in zip(segments(st), (2.62, 2.42, 2.62)):
        for z, t in ((zb + 0.04, 0.08), (up, 0.05)):
            m.box(((xa + xb) / 2, 0, z), (abs(xb - xa) - 0.02, 2 * HW - 0.06, t), "steel")
    if lod == 0:  # ramps and divide gates seen through the openings
        for x0, x1 in ((st["neck"] - 0.1, st["neck"] - 1.9), (st["rear"] + 0.1, st["rear"] + 1.9)):
            m.prism([(x0, 2.3), (x1, 0.62), (x1, 0.57), (x0, 2.25)], -0.5, 0.3, "steel")
        for x, zb in ((-2.2, Z_FRONT), (-6.1, Z_BELLY), (-8.3, Z_BELLY), (-13.4, Z_REAR)):
            for i in range(4):
                m.box((x, 0, zb + 0.3 + i * 0.27), (0.04, 2 * HW - 0.1, 0.05), "alu")


def rear_end(m, door, st, kind, lod):
    x, c = -L + 0.07, 0.015 if lod == 0 else 0
    for s in (-1, 1):
        m.box((x, s * (HW - 0.06), (Z_REAR + ZTOP) / 2), (0.156, 0.14, ZTOP - Z_REAR + 0.01), "alu", c)  # proud of the headers
    m.box((x, 0, ZTOP - 0.09), (0.14, 2 * HW - 0.02, 0.18), st["trim"], c)
    m.box((x, 0, Z_REAR + 0.08), (0.14, 2 * HW - 0.02, 0.16), "alu", c)
    z0, z1, w = Z_REAR + 0.16, ZTOP - 0.18, HW - 0.13
    if kind == "wilson":  # corrugated roll-up door on the left, swing door on the right
        n = 20 if lod == 0 else 1
        dz = (z1 - z0) / n
        for i in range(n):
            door.box((x, w * 0.56, z0 + (i + 0.5) * dz), (0.03, w * 0.86, dz - (0.012 if lod == 0 else 0)), "alu", 0.012 if lod == 0 else 0)
        m.box((x, w * 0.085, (z0 + z1) / 2), (0.08, w * 0.09, z1 - z0), "alu", c)
        m.box((x, -w * 0.48, (z0 + z1) / 2), (0.03, w * 1.04, z1 - z0), "alu", c)
        if lod < 2:
            for y0, yw in ((-w * 0.16, 0.16), (-w * 0.62, 0.42)):  # ventilated panels, shown closed
                m.box((x - 0.018, y0, z0 + 0.72 * (z1 - z0) - 0.1), (0.012, yw, 0.5 * (z1 - z0)), "black", 0)
                m.box((x - 0.018, y0, z0 + 0.28 * (z1 - z0)), (0.012, yw, 0.26 * (z1 - z0)), "black", 0)
        if lod == 0:
            for y0 in (-w * 0.045, -w * 0.30, -w * 0.96):
                m.box((x - 0.024, y0, (z0 + z1) / 2), (0.02, 0.07, z1 - z0), "alu", 0.006)
            m.tube([(x - 0.03, -w * 0.06, z0 + 0.62), (x - 0.07, -w * 0.06, z0 + 0.64), (x - 0.07, -w * 0.06, z0 + 0.80), (x - 0.03, -w * 0.06, z0 + 0.82)], 0.010, 5, "chrome")
            for y0, y1 in ((w * 0.16, w * 0.56), (w * 0.96, w * 0.56)):  # lift ropes
                m.tube([(x - 0.03, y0, z1 - 0.05), (x - 0.045, y1, z0 + 0.12)], 0.008, 4, "black")
            for sy in (-1, 1):
                m.box((-L - 0.01, sy * (HW - 0.05), Z_REAR + 0.08), (0.06, 0.07, 0.34), "rubber", 0.01)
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


def side_door(m, st, kind, lod):
    if lod > 1:
        return
    hi = lod == 0
    # Wilson: two doors on the left side, as photographed. Merritt: one, position assumed.
    doors = [(1, -1.35, 0.62, 1.52, 2.55), (1, st["neck"] - 2.2, 0.80, 0.74, 2.57)] if kind == "wilson" else [(-1, -2.4, 0.66, 1.56, 2.67)]
    for s, xc, w, z0, z1 in doors:
        y, zc = s * (HW + 0.03), (z0 + z1) / 2
        for x in (xc - w / 2, xc + w / 2):
            m.box((x, y, zc), (0.06, 0.05, z1 - z0), "alu", 0.008 if hi else 0)
        for z in (z0, z1, zc):
            m.box((xc, y, z), (w, 0.05, 0.06), "alu", 0.008 if hi else 0)
        if hi:
            m.tube([(xc + w * 0.35, y + s * 0.035, zc - 0.3), (xc + w * 0.35, y + s * 0.035, zc + 0.3)], 0.015, 6, "chrome")


def underbody(m, gear, st, lod, spread):
    c = 0.012 if lod == 0 else 0
    rear = -L + (0.90 if spread else 1.55)
    axles = [rear + (3.07 if spread else st["gap"]), rear]
    for s in (-1, 1):
        m.box(((st["rear"] - L) / 2, s * 0.43, Z_REAR - 0.1), (L + st["rear"] - 0.2, 0.09, 0.2), "alu", c)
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
    if lod == 0:  # floor crossmembers, air tanks
        for xa, xb, zb, _ in segments(st):
            k = max(3, round(abs(xb - xa) / 0.85))
            for i in range(k):
                x = xa + (xb - xa) * (i + 0.5) / k
                if zb != Z_FRONT or x < KINGPIN_X - 1.5:
                    m.box((x, 0, zb - 0.03), (0.06, 2 * HW - 0.12, 0.07), "alu")
        for x in (st["rear"] - 0.35, axles[1] + 0.68):
            m.cyl((x, -0.32, 0.93), (x, 0.32, 0.93), 0.12, 12, "black")
    gx = st["neck"] - LEG
    for s in (-1, 1):
        y = s * 0.82
        gear.box((gx, y, 0.50), (0.13, 0.13, 0.24), "alu", c)
        gear.box((gx, y, 0.23), (0.09, 0.09, 0.34), "steel")
        gear.box((gx, y, 0.035), (0.34, 0.32, 0.05), "frame", c)
        if lod == 0:
            gear.tube([(gx, y, 0.38), (gx - 0.5, y, Z_BELLY - 0.05)], 0.028, 6, "steel")
    if lod == 0:
        gear.tube([(gx, -0.82, 0.48), (gx, 0.82, 0.48)], 0.03, 6, "steel")
        gear.tube([(gx, 0.88, 0.5), (gx, 1.15, 0.5), (gx, 1.15, 0.38), (gx, 1.25, 0.38)], 0.012, 5, "steel")
    return axles


def build(kind="wilson", lod=0, spread=None):
    st = STYLES[kind]
    spread = kind == "merritt" if spread is None else spread
    body = Mesh("body")
    door = Mesh("rear_door", (-L + 0.07, 0, ZTOP - 0.18))
    gear = Mesh("landing_gear", (st["neck"] - LEG, 0, Z_BELLY))
    side_walls(body, st, kind, lod)
    nose(body, st, kind, lod)
    roof(body, st, lod)
    decks(body, st, lod)
    gussets(body, st, lod)
    if kind == "wilson" and lod < 2:
        side_ladders(body, st)
    rear_end(body, door, st, kind, lod)
    side_door(body, st, kind, lod)
    axles = underbody(body, gear, st, lod, spread)
    wheels = []
    for i, x in enumerate(axles):
        P.axle_set(wheels, f"axle{i + 1}", x, lod, True, 1.15)
    info = {"kingpin_x": KINGPIN_X, "coupling_z": COUPLING_Z, "neck_end_x": st["neck"], "axles_x": axles, "spread": spread,
            "air_socket": [0.05, AIR_Y[kind], AIR_Z]}
    return [body, door, gear] + wheels, info
