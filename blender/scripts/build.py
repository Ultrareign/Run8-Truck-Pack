"""blender -b --factory-startup -P build.py -- [textures] [preview] [export] [render]

preview: quick LOD0 renders for inspection. export: .blend, FBX per LOD, combinations, metadata.
render: eight standard views per asset, combinations, liveries, weathering, LOD sheet.
"""
import json
import math
import os
import sys
import bpy
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from r8 import tex, truck362, trailer  # noqa: E402

TEX = os.path.join(ROOT, "textures", "materials")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = next((a[5:].split(",") for a in ARGS if a.startswith("only=")), None)  # e.g. only=pete362,combos


def wanted(key):
    return ONLY is None or key in ONLY


ASSETS = {
    "pete362": ("trucks", lambda lod: truck362.build(lod)),
    "wilson53": ("trailers", lambda lod: trailer.build("wilson", lod)),
    "merritt53": ("trailers", lambda lod: trailer.build("merritt", lod)),
}
VARIANTS = {
    "pete362_flattop": ("trucks", lambda lod: truck362.build(lod, roof="flat")),
    "pete362_long": ("trucks", lambda lod: truck362.build(lod, wheelbase="long")),
    "pete362_short_single": ("trucks", lambda lod: truck362.build(lod, wheelbase="short", tandem=False, roof="flat")),
    "wilson53_spread": ("trailers", lambda lod: trailer.build("wilson", lod, spread=True)),
}


def reset(scheme="redwhite_sweep", weather="clean"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return tex.materials(TEX, scheme, weather)


def make(name, lod, mats, coll=None):
    """Build an asset under an empty at its origin (ground, below the coupling point).
    Final orientation: forward -Y, up +Z; FBX export converts to Y-up."""
    meshes, info = {**ASSETS, **VARIANTS}[name][1](lod)
    cx = info.get("fifth_wheel_x", info.get("kingpin_x"))
    coll = coll or bpy.context.scene.collection
    root = bpy.data.objects.new(f"{name}_LOD{lod}", None)
    coll.objects.link(root)
    turn = Matrix.Rotation(-math.pi / 2, 4, "Z")
    for m in meshes:
        ob = m.to_object(mats, coll)
        ob.name = ob.data.name = f"{name}_{m.name}_LOD{lod}"
        ob.data.transform(turn)
        ob.location = turn @ (ob.location - Vector((cx, 0, 0)))
        ob.parent = root
    kind = "fifthwheel" if "fifth_wheel_x" in info else "kingpin"
    pivot = bpy.data.objects.new(f"{name}_{kind}_pivot_LOD{lod}", None)
    pivot.location = (0, 0, info["coupling_z"])
    coll.objects.link(pivot)
    pivot.parent = root
    return root, info


def combo(truck, trl, mats, lod=0, angle=0.0):
    top = bpy.data.objects.new(f"{truck}_{trl}", None)
    bpy.context.scene.collection.objects.link(top)
    a, _ = make(truck, lod, mats)
    b, _ = make(trl, lod, mats)
    a.parent = b.parent = top
    b.rotation_euler.z = math.radians(angle)
    for o in b.children:  # legs are wound up when coupled
        if "landing_gear" in o.name:
            o.location.z += 0.26
    return top


def tree(root):
    return [root] + list(root.children_recursive)


def triangles(root):
    return sum(len(p.vertices) - 2 for o in tree(root) if o.type == "MESH" for p in o.data.polygons)


def bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    return Vector(map(min, zip(*pts))), Vector(map(max, zip(*pts)))


def export_fbx(root, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in tree(root):
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_scale_options="FBX_SCALE_UNITS",
                             axis_forward="-Z", axis_up="Y", object_types={"MESH", "EMPTY"},
                             mesh_smooth_type="FACE", path_mode="RELATIVE", add_leaf_bones=False)


# ---------------- rendering ----------------
def studio(samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "HIP"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "HIP" and "6800S" in d.name
        if any(d.use for d in prefs.devices):
            sc.cycles.device = "GPU"
    except Exception as e:  # CPU is the fallback
        print("GPU unavailable:", e)
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    co, sep, ramp = (nt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB"))
    nt.links.new(co.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (0.16, 0.145, 0.12, 1)
    els[1].position, els[1].color = 0.6, (0.22, 0.38, 0.66, 1)
    els.new(0.03).color = (0.70, 0.76, 0.82, 1)
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 2.4, math.radians(3)
    sun.rotation_euler = (math.radians(50), 0, math.radians(40))
    sc.collection.objects.link(sun)
    me = bpy.data.meshes.new("ground")
    s = 5000
    me.from_pydata([(-s, -s, -0.002), (s, -s, -0.002), (s, s, -0.002), (-s, s, -0.002)], [], [[0, 1, 2, 3]])
    g = tex.material("ground", TEX, color=(0.17, 0.16, 0.145), r=0.95)
    me.materials.append(g)
    ground = bpy.data.objects.new("ground", me)
    sc.collection.objects.link(ground)
    return ground


VIEWS = {  # camera direction from the asset centre, orthographic?
    "front": ((0, -1, 0), True), "rear": ((0, 1, 0), True), "left": ((1, 0, 0), True), "right": ((-1, 0, 0), True),
    "front34": ((0.62, -0.76, 0.12), False), "rear34": ((-0.62, 0.76, 0.16), False),
    "top": ((0, 0, 1), True), "underside": ((0, 0, -1), True),
}


def shoot(root, path, view, ground, res=(1400, 900)):
    bpy.context.view_layer.update()
    lo, hi = bounds(tree(root))
    c = (lo + hi) / 2
    direction, ortho = VIEWS[view]
    d = Vector(direction).normalized()
    cam = bpy.data.cameras.new(view)
    ob = bpy.data.objects.new(view, cam)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.scene.camera = ob
    if abs(d.z) > 0.9:  # plan views: long axis across the frame
        q = Matrix.Rotation(math.pi / 2, 3, "Z").to_quaternion()
        if d.z < 0:
            q = Matrix.Rotation(math.pi, 3, "Y").to_quaternion() @ q
    else:
        q = d.to_track_quat("Z", "Y")
    ob.rotation_euler = q.to_euler()
    right, up = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
    corners = [Vector((x, y, z)) - c for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    aspect = res[0] / res[1]
    if ortho:
        cam.type = "ORTHO"
        cam.ortho_scale = 2.12 * max(max(abs(v.dot(right)) for v in corners), aspect * max(abs(v.dot(up)) for v in corners))
        ob.location = c + d * 60
    else:
        cam.lens = 60
        tx = 18 / cam.lens
        ob.location = c + d * 1.05 * max(max(abs(v.dot(right)) / tx, abs(v.dot(up)) / tx * aspect) + v.dot(d) for v in corners)
    ground.hide_render = view == "underside"
    r = bpy.context.scene.render
    r.resolution_x, r.resolution_y = res
    r.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob)


def preview():
    out = os.path.join(ROOT, "renders", "preview")
    for name in filter(wanted, ASSETS):
        mats = reset()
        ground = studio(32)
        root, _ = make(name, 0, mats)
        print(name, "LOD0 tris", triangles(root))
        for view in (("front34", "front", "left") if name == "pete362" else ("front34", "right")):
            shoot(root, os.path.join(out, f"{name}_{view}.png"), view, ground, (1100, 750))


def export():
    for name, (cat, _) in {**ASSETS, **VARIANTS}.items():
        mats = reset()
        entry, roots = {"lods": {}}, []
        for lod in range(4):
            coll = bpy.data.collections.new(f"LOD{lod}")
            bpy.context.scene.collection.children.link(coll)
            root, info = make(name, lod, mats, coll)
            roots.append(root)
            entry["lods"][lod] = triangles(root)
        bpy.context.view_layer.update()
        lo, hi = bounds(tree(roots[0]))
        entry["size_m"] = dict(zip(("width", "length", "height"), (round(v, 3) for v in hi - lo)))
        export_fbx(roots[0], os.path.join(ROOT, "exports", "fbx", f"{name}.fbx"))
        for lod in range(4):
            export_fbx(roots[lod], os.path.join(ROOT, "exports", "lods", f"{name}_LOD{lod}.fbx"))
        for lod in range(1, 4):
            bpy.context.view_layer.layer_collection.children[f"LOD{lod}"].hide_viewport = True
        for m in list(bpy.data.materials):
            if not m.users:
                bpy.data.materials.remove(m)
        src = os.path.join(ROOT, "blender", "source")
        os.makedirs(src, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(src, f"{name}.blend"), relative_remap=True, compress=True)
        os.makedirs(os.path.join(ROOT, "assets", cat), exist_ok=True)
        with open(os.path.join(ROOT, "assets", cat, f"{name}.json"), "w") as f:
            json.dump({"name": name, "category": cat, "units": "metres", "forward": "-Y in Blender; FBX is Y-up",
                       "origin": "ground, directly below the coupling point", **entry, "info": info}, f, indent=2)
        print("EXPORTED", name, entry["lods"], entry["size_m"])
    for trl in ("wilson53", "merritt53"):
        for suffix, angle in (("", 0), ("_articulated", 32)):
            top = combo("pete362", trl, reset(), 0, angle)
            export_fbx(top, os.path.join(ROOT, "exports", "combinations", f"pete362_{trl}{suffix}.fbx"))


def render():
    out = os.path.join(ROOT, "renders")
    for name in filter(wanted, ASSETS):
        mats = reset()
        ground = studio(32)
        root, _ = make(name, 0, mats)
        for view in VIEWS:
            shoot(root, os.path.join(out, name, f"{view}.png"), view, ground)
    for trl in ("wilson53", "merritt53") if wanted("combos") else ():
        mats = reset()
        ground = studio(48)
        top = combo("pete362", trl, mats)
        for view in ("front34", "left"):
            shoot(top, os.path.join(out, "combinations", f"pete362_{trl}_{view}.png"), view, ground, (1800, 900))
    jobs = [("liveries", s, "clean") for s in tex.SCHEMES] + [("weathering", "redwhite_sweep", w) for w in tex.WEATHER]
    for folder, scheme, weather in jobs if wanted("paint") else ():
        mats = reset(scheme, weather)
        ground = studio(24)
        root, _ = make("pete362", 0, mats)
        shoot(root, os.path.join(out, folder, f"{scheme if folder == 'liveries' else weather}.png"), "front34", ground, (800, 600))
    for name in ASSETS if wanted("lods") else ():
        for lod in range(1, 4):
            mats = reset()
            ground = studio(24)
            root, _ = make(name, lod, mats)
            shoot(root, os.path.join(out, "lods", f"{name}_LOD{lod}.png"), "front34", ground, (800, 600))


for step in ("textures", "preview", "export", "render"):
    if step in ARGS:
        tex.generate(TEX) if step == "textures" else globals()[step]()
