"""blender -b --factory-startup -P tests/proportionssl.py

Compares the exported Super-Liner with one third-party drawing, in bumper widths, and with two looser
checks in metres. No factory dimension was found, so this shows agreement with those sources, not
factory accuracy. The model was built from the same drawing. Writes tests/report_proportionssl.json.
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


cab, steer = load("macksl")
D = 439.0                                                     # bumper width on the enlarged drawing, pixels
paint, glass = points(cab, "cabsl"), points(cab, "glass")
allv = [cab.matrix_world @ v.co for v in cab.data.vertices]
front = ray((0.25, -30, 0.70), (0, 1, 0)).y                   # bumper face beside the number plate
low = [p.x for p in allv if p.y < front + 0.10 and p.z < 0.93]
W = max(low) - min(low)
cabin = [p for p in paint if front + 2.0 < p.y < front + 2.90]
glassy = [p for p in glass if p.y < front + 1.95]
sleeper_back = max(p.y for p in paint if p.z > 1.3)
fender = [p.z for p in paint if abs(p.x) > 1.0 and p.y < front + 1.2]
check("bumper_to_steer_axle", (steer.matrix_world.translation.y - front) / W, [130 / D])
check("bumper_to_back_of_sleeper", (sleeper_back - front) / W, [812 / D])
door_back = max(p.y for p in glass if 1.0 > abs(p.x) > 0.8)
check("bumper_to_rear_of_door_glass", (door_back - front) / W, [479 / D])
check("cab_roof_height", max(p.z for p in cabin) / W, [488 / D])
check("hood_height_at_grille", ray((0.4, front + 0.35, 9), (0, 0, -1)).z / W, [348 / D])
check("windshield_bottom", min(p.z for p in glassy) / W, [365 / D])
check("windshield_top", max(p.z for p in glassy) / W, [467 / D])
check("fender_height", max(fender) / W, [268 / D])
check("sleeper_roof_height", max(p.z for p in paint) / W, [499 / D])
mesh = []                                                     # the grille opening is where a level ray goes past the bright frame
for i in range(-140, 141):
    loc = ray((i * 0.005, -30, 1.405), (0, 1, 0))
    if loc.y - front > 0.036:
        mesh.append(loc.x)
mesh = [x for x in mesh if abs(x) < 0.62]
check("grille_opening_width", (max(mesh) - min(mesh)) / W, [213 / D])
check("roof_height_m_forum_105_to_106_in", max(p.z for p in cabin), [2.667, 2.692])
report["bumper_width_m"] = round(W, 3)
print("CHECK proportionssl failures:", failed)
with open(os.path.join(ROOT, "tests", "report_proportionssl.json"), "w") as f:
    json.dump(report, f, indent=1)
sys.stdout.flush()
os._exit(1 if failed else 0)
