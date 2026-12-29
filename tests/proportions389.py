"""blender -b --factory-startup -P tests/proportions389.py

Checks the exported 389s against the dimensions printed in Peterbilt's 2021 heavy duty body builder
manual (figures 3-5 and 3-19, table 3-2). The manual measures heights from the bottom of the frame
rail, so they are compared the same way. Rows starting with "scaled" were measured off figure 3-5,
where only the overall sizes are printed, so they are looser.
"""
import json
import os
import sys
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN, FRAME, report, failed = 0.0254, 0.754, {}, 0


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
    v = [p.y for n, q in pts.items() if key in n for p in q]
    return (max(v) + min(v)) / 2


def check(key, got, want, tol):
    global failed
    got, want = got / IN, want
    bad = abs(got / want - 1) > tol
    failed += bad
    report[key] = {"model_in": round(got, 2), "reference_in": want, "error": round(got / want - 1, 4)}
    print("CHECK", "FAIL" if bad else "ok  ", key, report[key])


pts, front = load("pete389_daycab")
rails = [p.z for n, q in pts.items() if "chassis" in n for p in q if abs(abs(p.x) - 0.465) < 0.03 and p.y > front + 6.0 and p.z > 0.70]
check("frame_underside_above_ground", min(rails), round(FRAME / IN, 2), 0.01)
steer = centre(pts, "steer_wheel_L")
body = [p for n, q in pts.items() if "cab_body" in n for p in q]
check("bumper_to_back_of_cab", ray((0.7, front + 4.5, 1.5), (0, -1, 0)).y - front, 131.6, 0.01)
check("bumper_to_steer_axle", steer - front, 31.0, 0.01)
check("width_over_fenders", 2 * max(abs(p.x) for p in body if p.y < front + 1.5), 94.8, 0.01)
check("width_over_mirrors", 2 * max(abs(p.x) for p in body), 116.7, 0.01)
check("cab_roof_above_frame", ray((0.2, front + 2.75, 9), (0, 0, -1)).z - FRAME, 79.4, 0.01)
check("scaled_hood_top_above_frame", ray((0.0, front + 1.0, 9), (0, 0, -1)).z - FRAME, 48.2, 0.03)
check("scaled_shell_top_above_frame", ray((0.3, front + 0.08, 9), (0, 0, -1)).z - FRAME, 48.2, 0.03)
check("scaled_bumper_top_to_shell_top", ray((0.3, front + 0.08, 9), (0, 0, -1)).z - 0.85, 45.0, 0.04)

pts, front = load("pete389")
check("72_high_back_of_sleeper", (ray((0.9, front + 6.4, 1.5), (0, -1, 0)).y - front), 131.6 + 2.3 + 63.0, 0.01)
check("72_high_roof_above_frame", max(ray((0.0, front + y, 9), (0, 0, -1)).z for y in (4.3, 4.5, 4.7, 4.85)) - FRAME, 99.4, 0.01)
check("72_high_sleeper_width", ray((3, front + 4.0, 1.9), (-1, 0, 0)).x - ray((-3, front + 4.0, 1.9), (1, 0, 0)).x, 94.5, 0.01)

pts, front = load("pete389_flat")
check("58_low_back_of_sleeper", (ray((0.9, front + 6.0, 1.5), (0, -1, 0)).y - front), 131.6 + 2.3 + 48.0, 0.01)
check("58_low_roof_above_frame", ray((0.0, front + 4.1, 9), (0, 0, -1)).z - FRAME, 83.5, 0.01)
print("CHECK proportions389 failures:", failed)
with open(os.path.join(ROOT, "tests", "report_proportions389.json"), "w") as f:
    json.dump(report, f, indent=1)
sys.stdout.flush()
os._exit(1 if failed else 0)
