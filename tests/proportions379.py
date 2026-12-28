"""blender -b --factory-startup -P tests/proportions379.py

Checks the exported 379s against the catalogue hood lengths, a third-party 1:50 drawing of the
long-hood day cab (read at its own scale bar) and a side-on photo (in tyre diameters). The model
was built from the same figures, so this catches drift; it is not independent proof.
"""
import json
import os
import sys
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN, report, failed = 0.0254, {}, 0


def load(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, "exports", "fbx", f"{name}.fbx"))
    bpy.context.view_layer.update()
    pts = {o.name: [o.matrix_world @ v.co for v in o.data.vertices] for o in bpy.data.objects if o.type == "MESH"}
    return pts, min(p.y for v in pts.values() for p in v)


def ray(o, d):
    ok, loc, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector(o), Vector(d))
    assert ok, (o, d)
    return loc


def centre(pts, key):
    v = [p for n, q in pts.items() if key in n for p in q]
    return (max(p.y for p in v) + min(p.y for p in v)) / 2, max(p.z for p in v) - min(p.z for p in v)


def check(key, got, want, tol):
    global failed
    bad = abs(got / want - 1) > tol
    failed += bad
    report[key] = {"model": round(got, 3), "reference": round(want, 3), "error": round(got / want - 1, 4)}
    print("CHECK", "FAIL" if bad else "ok  ", key, report[key])


pts, front = load("pete379_daycab")
check("long_hood_bumper_to_back_of_cab_in", (ray((0.7, front + 4.5, 1.5), (0, -1, 0)).y - front) / IN, 127, 0.01)
steer, D = centre(pts, "steer_wheel_L")
drives = [centre(pts, f"drive{i}_wheel_L")[0] for i in (1, 2)]
check("drawing_bumper_to_steer_axle", steer - front, 0.77, 0.03)
check("drawing_wheelbase", sum(drives) / 2 - steer, 5.55, 0.02)
check("drawing_overall_length", max(p.y for v in pts.values() for p in v) - front, 7.75, 0.02)
check("drawing_cab_roof", ray((0.2, front + 2.7, 9), (0, 0, -1)).z, 2.855, 0.03)
check("drawing_grille_shell_top", ray((0, front + 0.05, 9), (0, 0, -1)).z, 1.92, 0.03)
check("drawing_stack_top", max(p.z for v in pts.values() for p in v), 3.99, 0.03)

pts, front = load("pete379")
check("sleeper_back_in", (ray((0.9, front + 6.2, 1.5), (0, -1, 0)).y - front) / IN, 127 + 63, 0.01)
check("photo_high_roof", ray((0.2, front + 4.4, 9), (0, 0, -1)).z / D, 3.276, 0.03)

pts, front = load("pete379_short")
check("short_sleeper_back_in", (ray((0.9, front + 5.6, 1.5), (0, -1, 0)).y - front) / IN, 119 + 48, 0.01)
print("CHECK proportions379 failures:", failed)
with open(os.path.join(ROOT, "tests", "report_proportions379.json"), "w") as f:
    json.dump(report, f, indent=1)
sys.stdout.flush()
os._exit(1 if failed else 0)
