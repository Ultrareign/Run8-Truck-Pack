"""blender -b --factory-startup -P tests/proportions359.py

Checks the exported 359s against the Smithsonian's measurements of its 1984 truck, the
catalogue lengths, and ratios read off one third-party drawing (in tyre diameters). The model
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
    return {o.name: [o.matrix_world @ v.co for v in o.data.vertices] for o in bpy.data.objects if o.type == "MESH"}


def ray(o, d):
    ok, loc, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector(o), Vector(d))
    assert ok, (o, d)
    return loc


def check(key, got, want, tol):
    global failed
    bad = abs(got / want - 1) > tol
    failed += bad
    report[key] = {"model": round(got, 3), "reference": round(want, 3), "error": round(got / want - 1, 4)}
    print("CHECK", "FAIL" if bad else "ok  ", key, report[key])


allp = [p for v in load("pete359").values() for p in v]
low = [p for p in allp if p.z < 1.1]                       # mirrors stand outside the measured width
check("museum_length_m", max(p.y for p in allp) - min(p.y for p in allp), 7.64438, 0.01)
check("museum_height_m", max(p.z for p in allp), 3.7338, 0.01)
check("museum_width_m", max(p.x for p in low) - min(p.x for p in low), 2.4384, 0.03)
front = min(p.y for p in allp)
check("standard_bumper_to_sleeper_back_in", (ray((0.9, front + 5.3, 1.5), (0, -1, 0)).y - front) / IN, 119 + 36, 0.01)

pts = load("pete359_daycab")
front = min(p.y for v in pts.values() for p in v)
check("bumper_to_back_of_cab_in", (ray((0.7, front + 4.2, 1.5), (0, -1, 0)).y - front) / IN, 119, 0.01)

pts = load("pete359_exhd")
front = min(p.y for v in pts.values() for p in v)
check("long_hood_bumper_to_sleeper_back_in", (ray((0.9, front + 6.0, 1.5), (0, -1, 0)).y - front) / IN, 127 + 63, 0.01)
steer = next(v for n, v in pts.items() if "steer_wheel_L" in n)
D = max(p.z for p in steer) - min(p.z for p in steer)
axle = (max(p.y for p in steer) + min(p.y for p in steer)) / 2
drives = [(max(p.y for p in v) + min(p.y for p in v)) / 2 for n, v in pts.items() if "drive" in n and "_L_LOD" in n]
for key, got, want in (
        ("bumper_to_steer_axle", axle - front, 0.64), ("wheelbase", sum(drives) / len(drives) - axle, 6.076),
        ("grille_shell_top", ray((0, front + 0.05, 9), (0, 0, -1)).z, 1.891),
        ("cab_roof", ray((0.2, front + 2.7, 9), (0, 0, -1)).z, 2.587), ("sleeper_roof", ray((0.2, front + 4.0, 9), (0, 0, -1)).z, 2.696)):
    check("drawing_" + key, got / D, want, 0.05)
print("CHECK proportions359 failures:", failed)
with open(os.path.join(ROOT, "tests", "report_proportions359.json"), "w") as f:
    json.dump(report, f, indent=1)
sys.stdout.flush()
os._exit(1 if failed else 0)
