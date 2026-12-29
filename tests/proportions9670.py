"""blender -b --factory-startup -P tests/proportions9670.py

Compares the exported 9670 with one third-party drawing and a near straight-on photo, in cab
widths. No factory dimension was found, so this shows agreement with those pictures, not factory
accuracy. The model was built from the same pictures. Writes tests/report_proportions9670.json.
"""
import json
import os
import sys
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
report, failed = {}, 0


def load(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, "exports", "fbx", f"{name}.fbx"))
    bpy.context.view_layer.update()
    objs = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
    return next(o for n, o in objs.items() if "cab_body" in n), next(o for n, o in objs.items() if "steer_wheel_L" in n)


def ray(o, d):
    ok, loc, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector(o), Vector(d))
    assert ok, (o, d)
    return loc


def points(cab, key):  # vertices of the faces whose material name contains key
    ids = [i for i, m in enumerate(cab.data.materials) if key in m.name]
    return [cab.matrix_world @ cab.data.vertices[i].co for p in cab.data.polygons if p.material_index in ids for i in p.vertices]


def check(key, got, refs, tol=0.05):
    global failed
    err = got / (sum(refs) / len(refs)) - 1
    failed += abs(err) > tol
    report[key] = {"model": round(got, 3), "references": refs, "error": round(err, 4)}
    print("CHECK", "FAIL" if abs(err) > tol else "ok  ", key, report[key])


cab, steer = load("ih9670")
paint, glass = points(cab, "cab9670"), points(cab, "glass")
front = ray((0, -30, 0.80), (0, 1, 0)).y                      # bumper face
W = 2 * max(abs(p.x) for p in paint if 1.45 < p.z < 1.9)
back = max(p.y for p in paint)
shield = [p for p in glass if p.y < front + 0.45]
check("bumper_to_back_of_cab", (back - front) / W, [1.180])
check("bumper_to_steer_axle", (steer.matrix_world.translation.y - front) / W, [0.311])
check("roof_height", max(p.z for p in paint) / W, [1.238])
check("windshield_bottom", min(p.z for p in shield) / W, [0.913])
check("windshield_top", max(p.z for p in shield) / W, [1.174])


def bright(z):                                                # width of what is not painted at height z
    xs = []
    for i in range(-220, 221):
        ok, loc, n, face, ob, _ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((i * 0.005, -30, z)), Vector((0, 1, 0)))
        if ok and "cab9670" not in ob.data.materials[ob.data.polygons[face].material_index].name:
            xs.append(loc.x)
    return [x for x in xs if abs(x) < 1.08]


mid = [x for x in bright(1.70) if abs(x) < 0.70]              # leaves out the louvred intake
check("upper_grille_width", (max(mid) - min(mid)) / W, [0.498, 0.537])
low = bright(1.08)
check("lamp_panel_width", (max(low) - min(low)) / W, [0.802, 0.885])
print("cab width, metres:", round(W, 3), "drawing 2.37, licence-plate estimate 2.40")
report["cab_width_m"] = round(W, 3)
print("CHECK proportions9670 failures:", failed)
with open(os.path.join(ROOT, "tests", "report_proportions9670.json"), "w") as f:
    json.dump(report, f, indent=1)
sys.stdout.flush()
os._exit(1 if failed else 0)
