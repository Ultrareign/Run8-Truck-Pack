"""blender -b --factory-startup -P tests/proportions579.py

Checks the exported 579s against the dimensions printed in Peterbilt's 2021 heavy duty body builder
manual (figure 3-17, tables 3-1 and 3-2). The manual measures heights from the bottom of the frame
rail, so they are compared the same way. Rows starting with "scaled" were measured off figure 3-17,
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


pts, front = load("pete579_daycab")
rails = [p.z for n, q in pts.items() if "chassis" in n for p in q if abs(abs(p.x) - 0.465) < 0.03 and p.y > front + 5.0 and p.z > 0.70]
check("frame_underside_above_ground", min(rails), round(FRAME / IN, 2), 0.01)
steer = centre(pts, "steer_wheel_L")
body = [p for n, q in pts.items() if "cab_body" in n for p in q]
back = ray((0.7, front + 4.5, 1.5), (0, -1, 0)).y
check("bumper_to_back_of_cab", back - front, 124.0, 0.01)
check("derived_bumper_to_steer_axle", steer - front, 124.0 - 74.1, 0.01)   # printed as 48.6, but 48.6 + 74.1 is 122.7, not the printed 124
check("steer_axle_to_back_of_cab", back - steer, 74.1, 0.01)
check("width_over_fenders", 2 * max(abs(p.x) for p in body if p.y < front + 1.0), 94.0, 0.01)
check("width_over_mirrors", 2 * max(abs(p.x) for p in body), 120.6, 0.01)
check("cab_roof_above_frame", ray((0.0, front + 2.75, 9), (0, 0, -1)).z - FRAME, 80.8, 0.01)
check("scaled_hood_top_at_grille", ray((0.0, front + 0.14, 9), (0, 0, -1)).z - FRAME, 35.5, 0.03)
check("scaled_hood_top_at_axle", ray((0.0, front + 1.20, 9), (0, 0, -1)).z - FRAME, 47.8, 0.03)
check("scaled_fender_top_above_frame", ray((1.0, steer, 1.7), (0, 0, -1)).z - FRAME, 25.2, 0.03)

pts, front = load("pete579")
check("72_high_back_of_sleeper", ray((0.9, front + 6.4, 1.5), (0, -1, 0)).y - front, 124.0 + 1.8 + 63.0, 0.01)
check("72_high_roof_above_frame", max(ray((0.0, front + y, 9), (0, 0, -1)).z for y in (4.2, 4.4, 4.6, 4.7)) - FRAME, 101.8, 0.01)
check("72_high_sleeper_width", ray((3, front + 4.0, 1.9), (-1, 0, 0)).x - ray((-3, front + 4.0, 1.9), (1, 0, 0)).x, 94.5, 0.01)

pts, front = load("pete579_loft")
check("80_high_back_of_sleeper", ray((0.9, front + 6.4, 1.5), (0, -1, 0)).y - front, 124.0 + 1.8 + 70.0, 0.01)
check("80_high_roof_above_frame", max(ray((0.0, front + y, 9), (0, 0, -1)).z for y in (4.4, 4.6, 4.8, 4.88)) - FRAME, 106.3, 0.01)
print("CHECK proportions579 failures:", failed)
with open(os.path.join(ROOT, "tests", "report_proportions579.json"), "w") as f:
    json.dump(report, f, indent=1)
sys.stdout.flush()
os._exit(1 if failed else 0)
