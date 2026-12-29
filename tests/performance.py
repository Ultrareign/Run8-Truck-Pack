"""blender -b --factory-startup -P tests/performance.py

Convoys of 10/25/50/100 coupled vehicles built from the exported LOD files, one lane, LOD by
distance. Reports triangles, draw calls and EEVEE frame time at 1920x1080. EEVEE is not the
Run 8 renderer: compare the rows with each other, not with an in-game frame rate.
"""
import json
import os
import time
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RANGES = (40, 120, 300)   # metres: LOD0 | LOD1 | LOD2 | LOD3
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
colls, stats = {}, {}
TRUCKS = ("pete362", "pete359", "pete379", "kw900", "kwk100", "fflb", "macksl", "ih9670", "pete389", "pete579", "kwt680")
for name in (*TRUCKS, "wilson53", "merritt53"):
    for lod in range(4):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, "exports", "lods", f"{name}_LOD{lod}.fbx"))
        new = [o for o in bpy.data.objects if o not in before]
        c = bpy.data.collections.new(f"{name}{lod}")
        for o in new:
            for u in list(o.users_collection):
                u.objects.unlink(o)
            c.objects.link(o)
        meshes = [o.data for o in new if o.type == "MESH"]
        colls[name, lod] = c
        stats[name, lod] = (sum(len(p.vertices) - 2 for m in meshes for p in m.polygons), sum(len(m.materials) for m in meshes))
tex = {os.path.basename(i.filepath): i.size[0] * i.size[1] * 4 * 4 / 3 for i in bpy.data.images if i.size[0]}
world = bpy.data.worlds.new("w")
sc.world = world
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.rotation_euler = 3, (0.8, 0, 0.6)
sc.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.location = (9, -14, 4.5)
cam.rotation_euler = (Vector((0, 30, 1.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.clip_end = 5000
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 1
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
out = os.path.join(ROOT, "renders", "performance")
report, placed = {"texture_MB_uncompressed": round(sum(tex.values()) / 1e6)}, 0
for count in (10, 25, 50, 100):
    while placed < count:
        y = placed * 26.0
        for n in (TRUCKS[placed % len(TRUCKS)], ("wilson53", "merritt53")[placed % 2]):
            d = (Vector((0, y, 0)) - cam.location).length
            lod = sum(d > r for r in RANGES)
            e = bpy.data.objects.new(f"{n}_{placed}", None)
            e.instance_type, e.instance_collection, e.location = "COLLECTION", colls[n, lod], (0, y, 0)
            e["lod"], e["asset"] = lod, n
            sc.collection.objects.link(e)
        placed += 1
    inst = [(o["asset"], o["lod"]) for o in sc.objects if "lod" in o]
    sc.render.filepath = os.path.join(out, f"convoy_{count}.png")
    times = []
    for i in range(4):
        t = time.perf_counter()
        bpy.ops.render.render(write_still=i == 3)
        times.append(time.perf_counter() - t)
    row = {"triangles": sum(stats[k][0] for k in inst), "all_LOD0_triangles": sum(stats[k[0], 0][0] for k in inst),
           "draw_calls_unbatched": sum(stats[k][1] for k in inst),
           "vehicles_per_lod": [sum(k[1] == l for k in inst) // 2 for l in range(4)], "eevee_seconds": round(min(times[:3]), 3)}
    report[count] = row
    print("PERF", count, row)
print("PERF textures MB", report["texture_MB_uncompressed"])
with open(os.path.join(ROOT, "tests", "report_performance.json"), "w") as f:
    json.dump(report, f, indent=1)
