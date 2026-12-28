"""blender -b --factory-startup -P tests/proportionsw900.py

Checks the exported W900s against the dimensions printed on Kenworth's own drawings (2012 heavy
duty body builder manual, pages 3-11 and 3-12). The model was built from the same figures, so this
catches drift; it is not independent proof.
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


def width(pts, key):
    v = [p for n, q in pts.items() if key in n for p in q]
    return (max(p.x for p in v) - min(p.x for p in v)) / IN


def side_width(y, z):
    return (ray((3, y, z), (-1, 0, 0)).x - ray((-3, y, z), (1, 0, 0)).x) / IN


def bumper_face(front):  # the tow pins stand 1 cm proud, so measure the plate itself
    return ray((0.6, front - 1, 0.5), (0, 1, 0)).y


pts, front = load("kw900_daycab")
front = bumper_face(front)
steer, D = centre(pts, "steer_wheel_L")
back = ray((0.7, front + 4.5, 1.5), (0, -1, 0)).y
frame = ray((0.45, front + 4.95, 0.2), (0, 0, 1)).z
check("W900L_bumper_to_back_of_cab_in", (back - front) / IN, 130.1, 0.01)
check("W900L_bumper_to_steer_axle_in", (steer - front) / IN, 30.0, 0.01)
check("W900L_roof_above_frame_bottom_in", (ray((0.1, front + 2.95, 9), (0, 0, -1)).z - frame) / IN, 82.0, 0.01)
cab = [p.x for n, q in pts.items() if "cab_body" in n for p in q if abs(p.z - 1.25) < 0.01 and 0 <= back - p.y < 0.5]
check("W900L_cab_width_in", (max(cab) - min(cab)) / IN, 72.2, 0.01)        # by vertices: the exhaust shields block a ray
check("W900L_width_over_mirrors_in", width(pts, "cab_body"), 113.0, 0.01)
v = [p for n, q in pts.items() if "cab_body" in n for p in q if p.y < front + 0.12 and p.z < 0.74]
check("W900L_bumper_width_in", (max(p.x for p in v) - min(p.x for p in v)) / IN, 95.0, 0.01)
check("W900L_drive_tyres_width_in", width(pts, "drive1_wheel"), 98.5, 0.01)

pts, front = load("kw900")
check("W900L_sleeper_width_in", side_width(front + 4.3, 1.82), 90.4, 0.01)

pts, front = load("kw900_short")
front = bumper_face(front)
steer, D = centre(pts, "steer_wheel_L")
shell = ray((0.51, front - 1, 1.5), (0, 1, 0)).y
check("W900B_bumper_to_steer_axle_in", (steer - front) / IN, 35.0, 0.01)
check("W900B_shell_to_steer_axle_in", (steer - shell) / IN, 31.5, 0.02)
back = max(p.y for n, q in pts.items() if "cab_body" in n for p in q if p.z > 0.9)
check("W900B_axle_to_back_of_62in_sleeper_in", (back - steer) / IN, 90.0 + 52.0, 0.01)
print("CHECK proportionsw900 failures:", failed)
with open(os.path.join(ROOT, "tests", "report_proportionsw900.json"), "w") as f:
    json.dump(report, f, indent=1)
sys.stdout.flush()
os._exit(1 if failed else 0)
