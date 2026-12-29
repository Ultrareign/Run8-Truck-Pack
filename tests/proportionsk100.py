"""blender -b --factory-startup -P tests/proportionsk100.py

Compares the exported K100s with two third-party 1986 drawings and a straight-on photo, in cab
widths. No factory dimension was found, so this shows agreement with those pictures, not factory
accuracy. The model was built from the same pictures. Writes tests/report_proportionsk100.json.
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


cab, steer = load("kwk100_flat")
paint, glass = points(cab, "cabk100"), points(cab, "glass")
front = ray((0, -30, 0.55), (0, 1, 0)).y                      # bumper plate
side = [abs(p.x) for p in paint if 1.4 < p.z < 1.6]
W = 2 * max(side)
back = max(p.y for p in paint)
check("bumper_to_back_of_cab", (back - front) / W, [1.00])
check("bumper_to_steer_axle", (steer.matrix_world.translation.y - front) / W, [0.309])
check("roof_height", ray((0.5, front + 1.6, 9), (0, 0, -1)).z / W, [1.236])
check("windshield_bottom", min(p.z for p in glass) / W, [0.880])
check("windshield_top", max(p.z for p in glass) / W, [1.152])
check("body_edge_behind_wheel", min(p.z for p in paint if p.y > front + 1.3) / W, [0.445])
shell = [ray((s * 5, front + 0.02, 1.3), (-s, 0, 0)).x for s in (1, -1)]
check("grille_shell_width", (shell[0] - shell[1]) / W, [0.408, 0.367])
print("cab width, metres:", round(W, 3), "licence-plate estimate 2.35, drawing at its own scale 2.29")
report["cab_width_m"] = round(W, 3)
cab, steer = load("kwk100_daycab")
paint = points(cab, "cabk100")
front = ray((0, -30, 0.55), (0, 1, 0)).y
check("daycab_bumper_to_back", (max(p.y for p in paint) - front) / W, [0.528])
print("CHECK proportionsk100 failures:", failed)
with open(os.path.join(ROOT, "tests", "report_proportionsk100.json"), "w") as f:
    json.dump(report, f, indent=1)
sys.stdout.flush()
os._exit(1 if failed else 0)
