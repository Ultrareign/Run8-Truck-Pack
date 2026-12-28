"""Shared components: wheels, axles, tanks, fifth wheel, lights, flaps, frame."""
import math
from .geo import Mesh

TIRE_R, TIRE_W = 0.525, 0.275


def wheel(name, x, y, lod, inner=False):
    """One tyre and rim as its own object, pivot on the axle centre."""
    s = 1 if y > 0 else -1
    c, hw, R = (x, y, TIRE_R), TIRE_W / 2, TIRE_R
    m = Mesh(name, c)
    n = [28, 24, 16, 8][lod]
    if lod == 3:
        m.lathe([(0, -hw * 0.6), (R, -hw * 0.8), (R, hw * 0.8), (0.29, hw), (0, hw * 0.4)], c, n, s,
                ["rubber", "tread", "rubber", "chrome"])
        return m
    prof = [(0.29, -hw * 0.82), (0.37, -hw * 1.05), (0.47, -hw * 1.0), (R, -hw * 0.74)]
    sws = ["rubber"] * 3
    for g in ((-0.35, 0.0, 0.35) if lod == 0 and not inner else ()):
        prof += [(R, (g - 0.07) * hw), (R - 0.018, (g - 0.02) * hw), (R - 0.018, (g + 0.02) * hw), (R, (g + 0.07) * hw)]
        sws += ["tread", "black", "black", "black"]
    prof += [(R, hw * 0.74), (0.47, hw * 1.0), (0.37, hw * 1.05), (0.29, hw * 0.82)]
    sws += ["tread", "rubber", "rubber", "rubber"]
    m.lathe(prof, c, n, s, sws)
    m.lathe([(0.0, -hw * 0.3), (0.262, -hw * 0.7), (0.29, -hw * 0.82)], c, n, s, "steel")
    if inner:
        m.lathe([(0.29, hw * 0.82), (0.0, hw * 0.3)], c, n, s, "steel")
        return m
    # dished aluminium disc wheel
    m.lathe([(0.29, hw * 0.82), (0.278, hw * 0.98), (0.262, hw * 0.75), (0.245, hw * 0.3), (0.17, hw * 0.5),
             (0.125, hw * 0.78), (0.0, hw * 0.78)], c, n, s, "chrome")
    z = TIRE_R
    m.cyl((x, y + s * hw * 0.75, z), (x, y + s * (hw * 0.75 + 0.04), z), 0.07, [12, 10, 6, 6][lod], "chrome", r1=0.055)
    if lod == 1:  # hand holes only
        for i in range(10):
            a = (i + 0.5) * math.tau / 10
            px, pz = x + 0.205 * math.cos(a), z + 0.205 * math.sin(a)
            m.cyl((px, y + s * hw * 0.36, pz), (px, y + s * hw * 0.46, pz), 0.03, 4, "black")
    if lod == 0:
        for i in range(10):
            a = i * math.tau / 10
            px, pz = x + 0.105 * math.cos(a), z + 0.105 * math.sin(a)
            m.cyl((px, y + s * hw * 0.76, pz), (px, y + s * (hw * 0.76 + 0.04), pz), 0.016, 5, "steel")
            a += math.tau / 20  # hand holes, set into the dish
            px, pz = x + 0.205 * math.cos(a), z + 0.205 * math.sin(a)
            m.cyl((px, y + s * hw * 0.36, pz), (px, y + s * hw * 0.46, pz), 0.03, 7, "black")
    return m


def axle_set(out, prefix, x, lod, dual, track):
    """Wheels at one axle station. track = centreline of the outer tyre."""
    for s, side in ((1, "L"), (-1, "R")):
        out.append(wheel(f"{prefix}_wheel_{side}", x, s * track, lod))
        if dual and lod < 3:
            out.append(wheel(f"{prefix}_wheel_{side}_in", x, s * (track - 0.31), lod, True))


def axle_beam(m, x, lod, drive=False):
    m.cyl((x, -0.95, TIRE_R), (x, 0.95, TIRE_R), 0.075, 10 if lod == 0 else 6, "frame")
    if drive and lod < 2:
        m.lathe([(0, -0.2), (0.19, -0.14), (0.23, 0), (0.19, 0.14), (0, 0.2)], (x, 0, TIRE_R), 14 if lod == 0 else 8, 1, "frame")
    if lod == 0:
        for s in (-1, 1):  # brake chambers, air springs, suspension arms
            m.cyl((x + 0.22, s * 0.3, TIRE_R), (x + 0.36, s * 0.3, TIRE_R), 0.09, 10, "black")
            m.cyl((x - 0.34, s * 0.43, TIRE_R - 0.02), (x - 0.34, s * 0.43, 0.8), 0.12, 12, "rubber")
            m.box((x - 0.05, s * 0.43, TIRE_R - 0.1), (0.8, 0.09, 0.07), "frame", 0.01)


def frame_rails(m, x0, x1, z, lod, half=0.43):
    L, xc = abs(x1 - x0), (x0 + x1) / 2
    for s in (-1, 1):
        if lod == 0:  # C channel
            for dz in (-0.135, 0.135):
                m.box((xc, s * half, z + dz), (L, 0.09, 0.022), "frame")
            m.box((xc, s * (half + 0.035), z), (L, 0.02, 0.27), "frame")
        else:
            m.box((xc, s * half, z), (L, 0.08, 0.28), "frame")
    if lod < 2:
        n = int(L / 1.1) + 1
        for i in range(n):
            m.box((x0 + (x1 - x0) * (i + 0.5) / n, 0, z), (0.11, 2 * half, 0.14), "frame")


def fifth_wheel(m, x, top, lod):
    """Plate with a rearward throat; top = coupling height."""
    z = top - 0.04
    n = 16 if lod == 0 else 8
    pts = [(x - 0.1, 0.07), (x + 0.05, 0.0), (x - 0.1, -0.07)]
    pts += [(x + 0.48 * math.cos(a), 0.45 * math.sin(a)) for a in [(-0.86 + 1.72 * i / n) * math.pi for i in range(n + 1)]]
    k = len(pts)
    verts = [(p[0], p[1], h) for h in (z, top) for p in pts]
    faces = [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)]
    m.add(verts, faces + [list(range(k))[::-1], list(range(k, 2 * k))], "steel")
    for s in (-1, 1):
        m.box((x, s * 0.33, z - 0.07), (0.34, 0.08, 0.13), "frame", 0.015)
        if lod == 0:
            m.cyl((x, s * 0.3, z - 0.07), (x, s * 0.47, z - 0.07), 0.04, 8, "steel")
    m.box((x, 0, z - 0.14), (0.75, 1.0, 0.05), "frame", 0.01)


def mudflap(m, x, y, lod, top=1.05):
    m.box((x, y, (top + 0.28) / 2), (0.022, 0.6, top - 0.28), "rubber", 0.006 if lod == 0 else 0)
    if lod < 2:
        m.box((x, y, top + 0.02), (0.05, 0.64, 0.05), "chrome", 0.01 if lod == 0 else 0)
        m.box((x - 0.016, y, 0.38), (0.008, 0.56, 0.1), "chrome")


FACING = {"x": (1, 0, 0), "-x": (-1, 0, 0), "y": (0, 1, 0), "-y": (0, -1, 0), "z": (0, 0, 1)}


def marker(m, p, lod, sw="amber", facing="x"):
    if lod >= 2:
        return
    d = FACING[facing]
    q = [p[i] + d[i] * 0.02 for i in range(3)]
    if lod == 0:
        m.cyl(p, q, 0.04, 8, "chrome")
        m.cyl(q, [q[i] + d[i] * 0.03 for i in range(3)], 0.033, 8, sw, r1=0.018)
    else:
        m.box(q, (0.05, 0.05, 0.05), sw)


def fuel_tank(m, x, s, lod, length, r, z, y):
    n = [32, 24, 14, 8][lod]
    m.cyl((x - length / 2, s * y, z), (x + length / 2, s * y, z), r, n, "chrome")
    if lod == 0:
        for k in (-1, 1):  # domed heads and straps
            a, b = (x + k * length / 2, s * y, z), (x + k * (length / 2 + 0.035), s * y, z)
            m.cyl(a, b, r * 0.97, n, "alu", r1=r * 0.8)
            xs = x + k * length * 0.3
            m.cyl((xs - 0.03, s * y, z), (xs + 0.03, s * y, z), r + 0.01, n, "black")
        m.cyl((x + 0.2, s * (y + 0.1), z + r - 0.04), (x + 0.2, s * (y + 0.1), z + r + 0.03), 0.055, 10, "steel")
