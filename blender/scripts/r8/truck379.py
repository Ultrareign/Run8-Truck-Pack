"""Peterbilt 379 conventional, later trucks (about 1994-2007). Sources and confidence: research/trucks/peterbilt-379.md.

Shares the 359's coordinate system and the parts that carried over. What differs is here: the
larger windshield with flat-parked wipers, lamps with wrap-round turn signals, the round air
cleaners with a screened inlet, the taller cab roof and the high-roof sleeper.
"""
import math
from .geo import Mesh
from . import parts as P
from . import truck359 as C

IN = 0.0254
AXLE = 0.77                            # bumper face to steer axle
_COMMON = dict(axle=AXLE, stack=3.96, turnout=True, tail=0.77)
STYLES = {  # bumper to back of cab, sleeper length, high roof, wheelbase, tank length
    "standard": dict(bbc=127 * IN, sleeper=63 * IN, high=True, wb=6.35, tank=1.88, **_COMMON),
    "short": dict(bbc=119 * IN, sleeper=48 * IN, high=False, wb=5.72, tank=1.45, **_COMMON),
    "daycab": dict(bbc=127 * IN, sleeper=0.0, high=False, wb=5.55, tank=1.32, **_COMMON),
}
WY, WS = 0.765, (2.04, 2.58)           # windshield half width and heights
ROOF_LIFT = 0.08                       # cab roof above the 359's
GRILLE_K = 0.943                       # grille shell height relative to the 359's
ZH0, ZH1, CAP = 3.03, 3.41, 2.69       # high-roof sleeper: front, rear, cap joint
# paint layout, read by tex.py
C_MIN, C_MAX, V_LO, V_HI = C.C_MIN, C.C_MAX, C.V_LO, 3.50
DOOR, DOOR_Z = C.DOOR, C.DOOR_Z
WHEEL_C = 127 * IN - AXLE
WEDGE_TOP = 3.25
NAME = (-0.62, 2.575, 0.88, 0.115)
RIVETS = ((1.73, 1.30, 3.0), (1.17, -1.7, 1.2), (2.02, -0.05, 1.25), (CAP, -1.7, 0.95))


def high_sleeper(m, xb, length, lod):
    """Lofted front to rear: the roof climbs from just above the cab to full height at the back."""
    x0, x1 = xb - 0.015, xb - length
    k, na = [5, 3, 2, 1][lod], [6, 4, 2, 1][lod]
    rf, rr, rs = 0.16, 0.11, 0.24       # front edge, rear edge and shoulder radii
    ends = [i / k * math.pi / 2 for i in range(k + 1)]
    stations = [(x0 - rf * (1 - math.cos(a)), rf * (1 - math.sin(a))) for a in ends]
    mid = [9, 6, 3, 1][lod]
    a0, a1 = x0 - rf, x1 + rr
    stations += [(a0 + (a1 - a0) * i / mid, 0.0) for i in range(1, mid)]
    stations += [(x1 + rr * (1 - math.sin(a)), rr * (1 - math.cos(a))) for a in ends]
    rings = []
    for x, d in stations:
        t = min(max((x0 - x) / (length * 0.80), 0), 1)
        h = ZH0 + (ZH1 - 0.03 - ZH0) * math.sin(t * math.pi / 2) - d
        w = C.HWS - d
        half = [(w, min(z, h - rs - 0.01)) for z in ([C.ZS0, 1.3, 1.6, 1.9, 2.2, 2.45, CAP] if lod < 2 else [C.ZS0, CAP])]
        half += [(w - rs + rs * math.cos(a), h - rs + rs * math.sin(a)) for a in [i / na * math.pi / 2 for i in range(na + 1)]]
        half += [(0.45, h + 0.02)] if lod < 3 else []
        rings.append([(x, y, z) for y, z in half] + [(x, 0.0, h + 0.03)] + [(x, -y, z) for y, z in reversed(half)])
    inside = lambda c: (min(max(c[0], x1 + 0.4), x0 - 0.4), max(min(c[1], 0.7), -0.7), min(max(c[2], 1.2), 2.6))
    m.skin(C.grid(rings), inside)
    n = len(rings[0]) // 2
    caps = []
    for r in (rings[0], rings[-1]):
        foot = (r[0][0], 0.0, C.ZS0)
        caps += [r[:n + 1] + [foot], [foot] + r[n:]]
    m.skin(caps, lambda c: ((x0 + x1) / 2, c[1], c[2]))
    floor = [r[0] for r in rings] + [r[-1] for r in reversed(rings)]
    m.add(floor, [list(range(len(floor))), list(range(len(floor)))[::-1]], "black", closed=False)
    if lod > 1:
        return
    hi, c = lod == 0, 0.006 if lod == 0 else 0
    a, b = x1 + 0.16, x1 + 0.86          # bunk door towards the rear, 0.70 m wide
    for s in (-1, 1):
        y, r, pts = s * (C.HWS + 0.002), 0.09, []
        for cx, cz, q in ((b - r, 2.45 - r, 0), (a + r, 2.45 - r, 90), (a + r, 1.18 + r, 180), (b - r, 1.18 + r, 270)):
            pts += [(cx + r * math.cos(math.radians(q + i * 30)), y, cz + r * math.sin(math.radians(q + i * 30))) for i in range(4)]
        m.tube(pts + pts[:1], 0.010, 5 if hi else 3, "black")
        for x, z in ((a + 0.24, 2.18), (a + 0.24, 2.98)):                                       # vents, door and roof cap
            m.box((x, s * (C.HWS + 0.012), z), (0.12, 0.03, 0.26), "chrome", 0.012 if hi else 0)
        m.box((a + 0.17, s * (C.HWS + 0.012), 1.38), (0.13, 0.03, 0.17), "chrome", 0.012 if hi else 0)   # latch
        if hi:
            m.box((a + 0.17, s * (C.HWS + 0.026), 1.38), (0.08, 0.012, 0.11), "black", 0.003)
        m.box((b + 0.012, s * (C.HWS + 0.008), 1.80), (0.018, 0.018, 0.70), "chrome", c)         # hinge
        o = s * (C.HWS + 0.065)
        m.tube([(x1 + 0.09, s * C.HWS, 1.38), (x1 + 0.09, o, 1.42), (x1 + 0.09, o, 2.16), (x1 + 0.09, s * C.HWS, 2.20)], 0.015, 7 if hi else 4)
        for i in range(5):
            P.marker(m, (x1 + 0.16 + i * 0.30, s * C.HWS, 1.045), lod, "amber", "y" if s > 0 else "-y")
    m.box((x1 - 0.004, 0, 2.30), (0.02, 0.92, 0.46), "black", c)                                 # rear window


def lamps(m, lod):
    """Paired rectangular lamps in a bright housing with the turn signal wrapped round the outer end."""
    if lod == 3:
        return
    hi, c = lod == 0, 0.018 if lod == 0 else 0
    z, h = 1.17, 0.20
    for s in (-1, 1):
        y = s * 0.90
        m.box((-0.13, y, z), (0.20, 0.44, h), "chrome", c)
        v = []
        for yy, xa, xb, hh in ((1.115, -0.034, -0.226, h - 0.03), (1.165, -0.050, -0.215, h - 0.04), (1.205, -0.100, -0.190, h - 0.07)):
            v += [(xa, s * yy, z - hh / 2), (xb, s * yy, z - hh / 2), (xb, s * yy, z + hh / 2), (xa, s * yy, z + hh / 2)]
        f = [[0, 1, 2, 3], [8, 9, 10, 11]] + [[j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i] for j in (0, 1) for i in range(4)]
        m.add(v, f, "amber")
        if lod < 2:
            m.box((-0.029, y, z), (0.012, 0.39, 0.145), "black")
            for d in (-0.096, 0.096):
                m.box((-0.021, y + d, z), (0.014, 0.172, 0.112), "lens", 0.006 if hi else 0)
            m.box((-0.13, s * 0.82, 1.045), (0.15, 0.34, 0.05), "chrome", 0.010 if hi else 0)      # arm to the grille shell


def air_cleaners(m, xb, lod):
    hi, n = lod == 0, [26, 16, 8, 5][lod]
    ax, r = xb + 1.40, 0.19
    for s in (-1, 1):
        y = s * 1.035
        if lod > 1:
            m.cyl((ax, y, 1.12), (ax, y, 1.93), r, n, "alu")
            continue
        m.cyl((ax, y, 1.06), (ax, y, 1.13), 0.10, n, "chrome", r1=r)
        m.cyl((ax, y, 1.13), (ax, y, 1.72), r, n, "alu")
        m.cyl((ax, y, 1.72), (ax, y, 1.88), r - 0.012, n, "steel")                                 # screened inlet
        m.cyl((ax, y, 1.88), (ax, y, 1.91), r + 0.003, n, "chrome")
        m.cyl((ax, y, 1.91), (ax, y, 1.935), r, n, "chrome", r1=r - 0.05)
        for z in (1.19, 1.45, 1.70):
            m.cyl((ax, y, z - 0.016), (ax, y, z + 0.016), r + 0.005, n, "chrome")
        m.cyl((ax, s * 0.76, 1.58), (ax, s * 0.90, 1.58), 0.085, 14 if hi else 7, "black")          # duct through the cowl
        m.box((ax + 0.05, s * 0.85, 1.30), (0.05, 0.14, 0.05), "frame")
        if hi:
            for row in range(3):
                for i in range(15):
                    a = math.radians(s * (-70 + i * 17.5))
                    px, py = ax + (r - 0.011) * math.sin(a), y + s * (r - 0.011) * math.cos(a)
                    m.cyl((px, py, 1.745 + row * 0.045), (px, py, 1.770 + row * 0.045), 0.010, 4, "black")


def build(lod=0, style="standard"):
    st = STYLES[style]
    xb = -st["bbc"]
    body, chas, lines, wheels = C.Body("cab_body", xb, "cab379", V_HI), Mesh("chassis"), Mesh("air_lines"), []
    C.cab(body, xb, lod, WY, WS, True)
    C.visor(body, xb, lod, WY)
    if st["sleeper"] and not st["high"]:
        C.sleeper(body, xb, st["sleeper"], lod)
    elif lod < 2 and not st["sleeper"]:
        body.box((xb - 0.004, 0, 2.32), (0.02, 1.03, 0.46), "black", 0.006 if lod == 0 else 0)
        body.tube([(xb - 0.012, y, z) for y, z in ((-0.52, 2.09), (0.52, 2.09), (0.52, 2.55), (-0.52, 2.55), (-0.52, 2.09))], 0.014, 6, "black")
    C.fittings(body, xb, lod, cleaner=False)
    for v in body.v:                     # taller roof: everything above the glass moves up
        if v.z > 2.60:
            v.z += ROOF_LIFT * min(1.0, (v.z - 2.60) / 0.14)
    if st["high"]:
        high_sleeper(body, xb, st["sleeper"], lod)
    air_cleaners(body, xb, lod)
    C.hood(body, xb, lod, 1.885, 1.975)
    n0 = len(body.v)
    C.grille(body, lod)
    for v in body.v[n0:]:
        v.z = 0.80 + (v.z - 0.80) * GRILLE_K
    C.fenders(body, lod, AXLE, turn_lamps=False)
    lamps(body, lod)
    C.bumper(body, lod)
    C.interior(body, xb, lod)
    rears, fw_x, end = C.chassis(chas, lines, st, lod)
    P.axle_set(wheels, "steer", -AXLE, lod, False, 1.05)
    for i, x in enumerate(rears):
        P.axle_set(wheels, f"drive{i + 1}", x, lod, True, 1.08)
    back = xb - st["sleeper"]
    info = {"fifth_wheel_x": fw_x, "coupling_z": C.COUPLING_Z, "wheelbase_m": st["wb"], "cab_back_x": back, "frame_end_x": end,
            "axles_x": [-AXLE] + rears, "tandem": True, "cab": "day" if style == "daycab" else "sleeper",
            "bbc_m": round(st["bbc"], 3), "sleeper_m": round(st["sleeper"], 3), "air_socket": [back - 0.055, 0, 1.62]}
    return [body, chas] + ([lines] if lod == 0 else []) + wheels, info
