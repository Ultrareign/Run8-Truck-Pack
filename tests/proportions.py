"""blender -b --factory-startup -P tests/proportions.py

Measures the exported flat-top 362 and compares it with two independent third-party side
drawings, in tyre diameters. The drawings disagree with each other by up to 7 %, so this
shows consistency with them, not factory accuracy. Writes tests/report_proportions.json.
"""
import json
import os
import sys
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, "exports", "fbx", "pete362_flattop.fbx"))
bpy.context.view_layer.update()
dg, sc = bpy.context.evaluated_depsgraph_get(), bpy.context.scene
objs = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
steer = next(o for n, o in objs.items() if "steer_wheel_L" in n)
cab = next(o for n, o in objs.items() if "cab_body" in n)
zs = [(steer.matrix_world @ v.co).z for v in steer.data.vertices]
D = max(zs) - min(zs)
axle = steer.matrix_world.translation.y          # forward is -Y
pts = [cab.matrix_world @ v.co for v in cab.data.vertices]
bumper = min(p.y for p in pts)


def ray(o, d):
    ok, loc, *_ = sc.ray_cast(dg, Vector(o), Vector(d))
    assert ok, (o, d)
    return loc


glass = [i for i, m in enumerate(cab.data.materials) if "glass" in m.name]
gz = [(cab.matrix_world @ cab.data.vertices[i].co).z for p in cab.data.polygons if p.material_index in glass for i in p.vertices]
back = ray((0.95, bumper + 4.0, 2.4), (0, -1, 0)).y
got = {
    "bumper_to_steer_axle": (axle - bumper) / D,
    "cab_roof_height": ray((0.4, bumper + 1.8, 9), (0, 0, -1)).z / D,
    "windshield_bottom": min(gz) / D,
    "windshield_top": max(gz) / D,
    "cab_floor_edge": min(
        p.z for p in pts if abs(abs(p.x) - 1.2192) < 1e-3 and p.y > bumper + 2.2) / D,
}
REF = {  # (110 in cab drawing, shorter-cab drawing) at the-blueprints.com, read off the previews
    "bumper_to_steer_axle": (0.645, 0.683), "cab_roof_height": (2.75, 2.80), "windshield_bottom": (2.09, 2.09),
    "windshield_top": (2.64, 2.65), "cab_floor_edge": (0.895, 0.834),
}
failed, report = 0, {}
for k, ref in REF.items():
    mean = sum(ref) / 2
    err = got[k] / mean - 1
    failed += abs(err) > 0.05
    report[k] = {"model": round(got[k], 3), "drawings": ref, "error": round(err, 4)}
    print("CHECK", "FAIL" if abs(err) > 0.05 else "ok  ", k, report[k])
bbc = (back - bumper) / 0.0254
failed += abs(bbc - 110) > 1
report["bbc_in"] = round(bbc, 1)
print("CHECK", "FAIL" if abs(bbc - 110) > 1 else "ok  ", "bumper to back of cab, inches:", round(bbc, 1))
print("CHECK proportions failures:", failed)
with open(os.path.join(ROOT, "tests", "report_proportions.json"), "w") as f:
    json.dump(report, f, indent=1)
sys.stdout.flush()
os._exit(1 if failed else 0)
