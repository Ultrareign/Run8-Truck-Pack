"""Mesh accumulation and primitives. Build space: +X forward, +Y left, +Z up, metres."""
import math
import bpy
from mathutils import Vector

# Atlas swatches: name, sRGB colour, metallic, roughness, emission
SWATCHES = [
    ("chrome", (0.82, 0.83, 0.85), 1.0, 0.16, 0), ("alu", (0.72, 0.73, 0.74), 1.0, 0.36, 0),
    ("black", (0.045, 0.045, 0.05), 0.0, 0.55, 0), ("rubber", (0.12, 0.12, 0.123), 0.0, 0.88, 0),
    ("frame", (0.13, 0.13, 0.135), 0.2, 0.6, 0), ("amber", (0.95, 0.48, 0.02), 0.0, 0.25, 1),
    ("red", (0.62, 0.02, 0.02), 0.0, 0.25, 0.6), ("lens", (0.9, 0.92, 0.95), 0.2, 0.08, 0.4),
    ("white", (0.86, 0.86, 0.84), 0.0, 0.4, 0), ("interior", (0.30, 0.17, 0.12), 0.0, 0.8, 0),
    ("redpaint", (0.5, 0.03, 0.035), 0.1, 0.3, 0), ("tread", (0.09, 0.09, 0.092), 0.0, 0.95, 0),
    ("trim_m", (0.72, 0.50, 0.12), 0.0, 0.35, 0), ("trim_w", (0.72, 0.73, 0.74), 1.0, 0.36, 0), ("steel", (0.36, 0.36, 0.37), 0.9, 0.45, 0),
    ("tape_r", (0.75, 0.04, 0.03), 0.3, 0.2, 0), ("tape_w", (0.92, 0.93, 0.93), 0.3, 0.2, 0),
]
SW = {s[0]: i for i, s in enumerate(SWATCHES)}
ATLAS_H = 4.5


def smooth(pts, k=4):
    """Catmull-Rom resample for hoses and bent pipe."""
    p = [Vector(q) for q in pts]
    p = [p[0]] + p + [p[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for j in range(k):
            t = j / k
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]


class Mesh:
    def __init__(self, name, pivot=(0, 0, 0)):
        self.name, self.pivot = name, Vector(pivot)
        self.v, self.f, self.uv, self.m, self.mats = [], [], [], [], []

    def add(self, verts, faces, swatch="black", mat=None, uvs=None, closed=True):
        """Append a primitive. mat None -> shared atlas. Closed shells are oriented outward."""
        verts = [Vector(p) for p in verts]
        if closed:
            c = sum(verts, Vector()) / len(verts)
            vol = 0.0
            for f in faces:
                a = verts[f[0]] - c
                for i in range(1, len(f) - 1):
                    vol += a.dot((verts[f[i]] - c).cross(verts[f[i + 1]] - c))
            if vol < 0:
                faces = [f[::-1] for f in faces]
                uvs = [u[::-1] for u in uvs] if uvs else None
        o = len(self.v)
        self.v += verts
        key = mat or "atlas"
        if key not in self.mats:
            self.mats.append(key)
        mi = self.mats.index(key)
        for k, f in enumerate(faces):
            self.f.append([i + o for i in f])
            self.m.append(mi)
            if uvs:
                self.uv.append(uvs[k])
                continue
            s = SW[swatch]
            loop = []
            for j, i in enumerate(f):
                p = verts[i]
                fr = (p.x * 0.37 + p.y * 0.53 + j * 0.11) % 1.0
                loop.append(((s + 0.2 + 0.6 * fr) / len(SWATCHES), min(max(p.z / ATLAS_H, 0.002), 0.998)))
            self.uv.append(loop)

    def box(self, c, size, sw="black", ch=0.0):
        """Axis-aligned box; ch > 0 chamfers every edge."""
        h = [s / 2 for s in size]
        c = Vector(c)
        ch = min([ch] + [x * 0.9 for x in h])
        S = (-1, 1)
        if ch <= 0:
            verts = [(x * h[0], y * h[1], z * h[2]) for x in S for y in S for z in S]
            faces = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
        else:
            idx, verts, faces = {}, [], []
            for k in ((x, y, z) for x in S for y in S for z in S):
                for a in range(3):
                    p = [k[i] * (h[i] - ch) for i in range(3)]
                    p[a] = k[a] * h[a]
                    idx[(k, a)] = len(verts)
                    verts.append(tuple(p))
            for a in range(3):
                b, d = [i for i in range(3) if i != a]

                def key(va, vb, vd):
                    k = [0, 0, 0]
                    k[a], k[b], k[d] = va, vb, vd
                    return tuple(k)
                for s in S:
                    faces.append([idx[(key(s, i, j), a)] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                for i in S:
                    for j in S:
                        k0, k1 = key(-1, i, j), key(1, i, j)
                        faces.append([idx[(k0, b)], idx[(k1, b)], idx[(k1, d)], idx[(k0, d)]])
            faces += [[idx[((x, y, z), a)] for a in range(3)] for x in S for y in S for z in S]
        fixed = []
        for f in faces:  # convex solid: orient each face away from the centre
            p = [Vector(verts[i]) for i in f]
            n = (p[1] - p[0]).cross(p[2] - p[0])
            fixed.append(f if n.dot(sum(p, Vector())) > 0 else f[::-1])
        self.add([Vector(p) + c for p in verts], fixed, sw, closed=False)

    def cyl(self, p0, p1, r, n=12, sw="black", r1=None, caps=True):
        p0, p1 = Vector(p0), Vector(p1)
        ax = (p1 - p0).normalized()
        t = ax.orthogonal().normalized()
        b = ax.cross(t)
        r1 = r if r1 is None else r1
        verts = [p + (t * math.cos(i * math.tau / n) + b * math.sin(i * math.tau / n)) * rr
                 for p, rr in ((p0, r), (p1, r1)) for i in range(n)]
        faces = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        if caps:
            faces += [list(range(n))[::-1], list(range(n, 2 * n))]
        self.add(verts, faces, sw, closed=False)

    def tube(self, pts, r, n=6, sw="chrome"):
        pts = [Vector(p) for p in pts]
        verts, faces, t = [], [], None
        for k, p in enumerate(pts):
            d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
            t = d.orthogonal().normalized() if t is None else (t - d * t.dot(d))
            t = t.normalized() if t.length > 1e-6 else d.orthogonal().normalized()
            b = d.cross(t)
            verts += [p + (t * math.cos(i * math.tau / n) + b * math.sin(i * math.tau / n)) * r for i in range(n)]
        for k in range(len(pts) - 1):
            for i in range(n):
                j = (i + 1) % n
                faces.append([k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i])
        faces.append(list(range(n))[::-1])
        faces.append([(len(pts) - 1) * n + i for i in range(n)])
        self.add(verts, faces, sw, closed=False)

    def lathe(self, profile, center, n=24, side=1, sw="black"):
        """Revolve (radius, offset) pairs about Y; offset scales by side. sw may list one swatch per band.
        The profile runs inboard -> tread -> outboard so faces point outward."""
        c = Vector(center)
        for k in range(len(profile) - 1):
            (r0, y0), (r1, y1) = profile[k], profile[k + 1]
            verts = [c + Vector((math.cos(i * math.tau / n) * rr, yy * side, math.sin(i * math.tau / n) * rr))
                     for rr, yy in ((r0, y0), (r1, y1)) for i in range(n)]
            faces = []
            for i in range(n):
                j = (i + 1) % n
                f = [0, n + j, n + i] if r0 < 1e-6 else ([i, j, n] if r1 < 1e-6 else [i, j, n + j, n + i])
                faces.append(f if side < 0 else f[::-1])
            self.add(verts, faces, sw[k] if isinstance(sw, list) else sw, closed=False)

    def prism(self, poly_xz, y0, y1, sw="black"):
        n = len(poly_xz)
        verts = [(x, y, z) for y in (y0, y1) for x, z in poly_xz]
        faces = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        self.add(verts, faces + [list(range(n))[::-1], list(range(n, 2 * n))], sw)

    def to_object(self, materials, coll, smooth_angle=38):
        # weld coincident vertices inside each material so shading is continuous
        key_of, verts, faces, uvs, mids = {}, [], [], [], []
        for f, uv, mi in zip(self.f, self.uv, self.m):
            nf, nu = [], []
            for i, t in zip(f, uv):
                p = self.v[i]
                k = (mi, round(p.x, 5), round(p.y, 5), round(p.z, 5))
                if k not in key_of:
                    key_of[k] = len(verts)
                    verts.append(p - self.pivot)
                if key_of[k] not in nf:
                    nf.append(key_of[k])
                    nu.append(t)
            if len(nf) > 2:
                faces.append(nf)
                uvs.append(nu)
                mids.append(mi)
        # faces sharing every vertex are hidden contacts between solids: drop them
        count = {}
        for f in faces:
            k = tuple(sorted(f))
            count[k] = count.get(k, 0) + 1
        keep = [i for i, f in enumerate(faces) if count[tuple(sorted(f))] == 1]
        faces, uvs, mids = ([a[i] for i in keep] for a in (faces, uvs, mids))
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(verts, [], faces)
        for k in self.mats:
            me.materials.append(materials[k])
        layer = me.uv_layers.new(name="UVMap")
        li = 0
        for p, poly in enumerate(me.polygons):
            poly.material_index = mids[p]
            poly.use_smooth = True
            for t in uvs[p]:
                layer.data[li].uv = t
                li += 1
        me.set_sharp_from_angle(angle=math.radians(smooth_angle))
        ob = bpy.data.objects.new(self.name, me)
        ob.location = self.pivot
        coll.objects.link(ob)
        return ob
