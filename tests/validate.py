"""blender -b --factory-startup -P tests/validate.py -- trucks|trailers|combos

Reimports exported FBX files into an empty scene and checks them against their metadata.
The three groups are independent and can run in parallel. Writes tests/report_<group>.json
and exits 1 if any check fails.

The files of one group can also be split: add part=0/4, part=1/4 and so on, run those side by side,
then run once more with merge to write the report.
"""
import glob
import json
import math
import os
import sys
import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
GROUP = ARGS[0]
PART, PARTS = next((tuple(map(int, a[5:].split("/"))) for a in ARGS if a.startswith("part=")), (0, 1))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUDGET = {"trucks": [(30000, 50000), (12000, 20000), (4000, 8000), (500, 1500)],
          "trailers": [(25000, 45000), (10000, 18000), (3000, 6000), (500, 1200)]}
META = {}
for p in glob.glob(os.path.join(ROOT, "assets", "*", "*.json")):
    with open(p) as f:
        META[os.path.basename(p)[:-5]] = json.load(f)


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o.type == "MESH"]


def backface_ratio(lo, hi):
    """Share of outside rays whose first hit is the back of a face (inverted normals)."""
    dg = bpy.context.evaluated_depsgraph_get()
    hits = back = 0
    for axis, sign in ((0, 1), (0, -1), (1, 1), (1, -1), (2, 1)):
        a, b = [i for i in range(3) if i != axis]
        d = Vector((0, 0, 0))
        d[axis] = -sign
        for i in range(50):
            for j in range(50):
                o = Vector((0, 0, 0))
                o[axis] = (hi if sign > 0 else lo)[axis] + sign
                o[a] = lo[a] + (hi[a] - lo[a]) * (i + 0.5) / 50
                o[b] = lo[b] + (hi[b] - lo[b]) * (j + 0.5) / 50
                ok, _, n, *_ = bpy.context.scene.ray_cast(dg, o, d)
                if ok:
                    hits += 1
                    back += n.dot(d) > 0.01
    return back / max(hits, 1)


def check(path, name, lod, cat):
    r, fails, warns = {}, [], []
    objs = load(path)
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo, hi = [min(c) for c in zip(*pts)], [max(c) for c in zip(*pts)]
    size = [b - a for a, b in zip(lo, hi)]
    r["tris"] = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    r["size_m"] = [round(v, 3) for v in size]
    r["materials"] = sorted({m.name for o in objs for m in o.data.materials if m})
    r["draw_calls"] = sum(len(o.data.materials) for o in objs)
    degenerate = dup = 0
    for o in objs:
        seen = set()
        keys = [tuple(round(c, 4) for c in v.co) for v in o.data.vertices]
        for p in o.data.polygons:
            degenerate += p.area < 1e-9
            k = (p.material_index, tuple(sorted(keys[i] for i in p.vertices)))
            dup += k in seen
            seen.add(k)
        scale = o.matrix_world.to_scale()
        if any(abs(s - 1) > 1e-3 for s in scale):
            fails.append(f"{o.name}: scale {tuple(round(s, 4) for s in scale)}")
        if not o.data.uv_layers:
            fails.append(f"{o.name}: no UV map")
        if "ao" not in o.data.color_attributes:
            fails.append(f"{o.name}: no ao vertex colours")
        if not o.data.materials or any(m is None for m in o.data.materials):
            fails.append(f"{o.name}: missing material")
    r["degenerate_faces"], r["duplicate_faces"] = degenerate, dup
    if degenerate:
        fails.append(f"{degenerate} degenerate faces")
    if dup:
        fails.append(f"{dup} duplicate faces")
    images = [i for i in bpy.data.images if i.source == "FILE"]
    r["textures"] = {os.path.basename(i.filepath): list(i.size) for i in images}
    if not images:
        fails.append("no textures referenced")
    for i in images:
        if not os.path.exists(bpy.path.abspath(i.filepath)) or not i.size[0]:
            fails.append(f"missing texture {i.filepath}")
    r["lowest_z"] = round(lo[2], 4)
    if abs(lo[2]) > 0.02:
        fails.append(f"ground contact: lowest point at {lo[2]:.3f} m")
    wheels = [o for o in objs if "wheel_" in o.name]
    r["wheels"] = len(wheels)
    for o in wheels:
        if abs(o.matrix_world.translation.z - 0.525) > 0.002:
            fails.append(f"{o.name}: pivot height {o.matrix_world.translation.z:.3f}")
    r["backface_ratio"] = round(backface_ratio(lo, hi), 3)
    if cat:
        m = META[name]
        if r["tris"] != m["lods"][str(lod)]:
            fails.append(f"triangle count {r['tris']} != {m['lods'][str(lod)]} at export")
        b0, b1 = BUDGET[cat][lod]
        if r["tris"] > b1:
            fails.append(f"over budget: {r['tris']} > {b1}")
        elif r["tris"] < b0:
            warns.append(f"under the target range: {r['tris']} < {b0}")
        for a, b in zip(sorted(size), sorted(m["size_m"].values())):
            if lod == 0 and abs(a - b) > 0.01:
                fails.append(f"size {a:.3f} vs {b:.3f}")
        if any(f"_LOD{lod}" not in o.name for o in objs):
            fails.append("LOD suffix missing from an object name")
        piv = [o for o in bpy.data.objects if "_pivot" in o.name]
        if not piv or abs(piv[0].matrix_world.translation.z - 1.2446) > 0.002:
            fails.append("coupling pivot missing or not at 49 in")
        limit = 0.02 if cat == "trucks" else 0.35  # open livestock sides show far-side backs
        if r["backface_ratio"] > limit:
            fails.append(f"{r['backface_ratio']:.1%} of outside rays hit a back face")
    r["fails"], r["warnings"] = fails, warns
    return r


def reach(name, category):
    """Measured on the exported LOD0, whose origin is the coupling point and whose front faces -Y.

    Trailer: largest radius swept by anything ahead of the kingpin. Truck: distance from the
    fifth wheel forward to the nearest thing above deck height (cab, stacks), hoses excluded."""
    objs = [o for o in load(os.path.join(ROOT, "exports", "lods", f"{name}_LOD0.fbx")) if "air_lines" not in o.name]
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    if category == "trailers":
        return max(math.hypot(p.x, p.y) for p in pts if p.y < 0 and p.z > 1.0)
    return min(-p.y for p in pts if p.y < -0.6 and p.z > 1.45)


def clearances():
    """Planar swing checks about the coupling point, in metres."""
    out = {}
    size = {n: reach(n, m["category"]) for n, m in META.items()}
    print("CHECK reach", {k: round(v, 3) for k, v in size.items()})
    for tn, t in META.items():
        for rn, r in META.items():
            if t["category"] != "trucks" or r["category"] != "trailers":
                continue
            ti, ri = t["info"], r["info"]
            frame = math.hypot(ti["fifth_wheel_x"] - ti["frame_end_x"], 1.25)
            out[f"{tn}+{rn}"] = {"nose_to_cab": round(size[tn] - size[rn], 2),
                                 "frame_to_neck": round(ri["kingpin_x"] - ri["neck_end_x"] - frame, 2),
                                 "coupling_gap": round(abs(ti["coupling_z"] - ri["coupling_z"]), 4)}
    return out


report, failed = {}, 0
OUT = os.path.join(ROOT, "tests", f"report_{GROUP}")
if "merge" in ARGS:                       # order and content are the same as in a single run
    parts = sorted(glob.glob(OUT + ".part*.json"))
    todo = {int(p.rsplit("_", 1)[1][:-5]) for p in parts}
    assert todo == {len(parts)}, "parts missing or left over: " + str(parts)
    for p in parts:
        with open(p) as f:
            report.update(json.load(f))
    clear = report.pop("clearance", None)
    report = dict(sorted(report.items()))
    if clear:
        report["clearance"] = clear
    with open(OUT + ".json", "w") as f:
        json.dump(report, f, indent=1)
    for p in parts:
        os.remove(p)
    print("CHECK merged", GROUP, len(report), "entries")
    os._exit(0)
if GROUP == "combos":
    for path in sorted(glob.glob(os.path.join(ROOT, "exports", "combinations", "*.fbx")))[PART::PARTS]:
        report[os.path.basename(path)[:-4]] = check(path, None, 0, None)
else:
    mine = [p for p in sorted(glob.glob(os.path.join(ROOT, "exports", "lods", "*.fbx")))
            if META[os.path.basename(p)[:-4].rsplit("_LOD", 1)[0]]["category"] == GROUP]
    for path in mine[PART::PARTS]:
        stem = os.path.basename(path)[:-4]
        name, lod = stem.rsplit("_LOD", 1)
        report[stem] = check(path, name, int(lod), GROUP)
for k, r in report.items():
    failed += bool(r["fails"])
    print("CHECK", "FAIL" if r["fails"] else "ok  ", k, r["tris"], r["size_m"], "low", r["lowest_z"], "back", r["backface_ratio"],
          "dc", r["draw_calls"], r["fails"][:4], r["warnings"])
if GROUP == "combos" and PART == 0:
    report["clearance"] = clearances()
    for k, c in report["clearance"].items():
        bad = min(c["nose_to_cab"], c["frame_to_neck"]) < 0.05 or c["coupling_gap"] > 0.005
        failed += bad
        print("CHECK", "FAIL" if bad else "ok  ", k, c)
print("CHECK", GROUP, "failures:", failed)
with open(OUT + (f".part{PART}_{PARTS}" if PARTS > 1 else "") + ".json", "w") as f:
    json.dump(report, f, indent=1)
sys.stdout.flush()
os._exit(1 if failed else 0)
