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
from mathutils.bvhtree import BVHTree  # noqa: E402
from r8 import geo, tex, truck359, truck362, truck379, truck389, truck579, truck9670, truckflb, truckk100, trucksl, truckt680, truckw900, trailer  # noqa: E402

TEX = os.path.join(ROOT, "textures", "materials")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = next((a[5:].split(",") for a in ARGS if a.startswith("only=")), None)  # e.g. only=pete362,combos


def wanted(key):
    return ONLY is None or key in ONLY


COMBOS = (("pete362", "wilson53"), ("pete362", "merritt53"), ("pete359", "wilson53"), ("pete359_exhd", "merritt53"),
          ("pete379", "merritt53"), ("pete379_short", "wilson53"),
          ("kw900", "wilson53"), ("kw900_short", "merritt53"),
          ("kwk100", "wilson53"), ("kwk100_flat", "merritt53"),
          ("fflb", "wilson53"), ("fflb_flat", "merritt53"),
          ("macksl", "merritt53"), ("macksl_high", "wilson53"),
          ("ih9670", "wilson53"), ("ih9670_aero", "merritt53"),
          ("pete389", "merritt53"), ("pete389_flat", "wilson53"),
          ("pete579", "wilson53"), ("pete579_loft", "merritt53"),
          ("kwt680", "wilson53"), ("kwt680_mid", "merritt53"))
ASSETS = {
    "pete362": ("trucks", lambda lod: truck362.build(lod)),
    "pete359": ("trucks", lambda lod: truck359.build(lod)),
    "pete379": ("trucks", lambda lod: truck379.build(lod)),
    "kw900": ("trucks", lambda lod: truckw900.build(lod)),
    "kwk100": ("trucks", lambda lod: truckk100.build(lod)),
    "fflb": ("trucks", lambda lod: truckflb.build(lod)),
    "macksl": ("trucks", lambda lod: trucksl.build(lod)),
    "ih9670": ("trucks", lambda lod: truck9670.build(lod)),
    "pete389": ("trucks", lambda lod: truck389.build(lod)),
    "pete579": ("trucks", lambda lod: truck579.build(lod)),
    "kwt680": ("trucks", lambda lod: truckt680.build(lod)),
    "wilson53": ("trailers", lambda lod: trailer.build("wilson", lod)),
    "merritt53": ("trailers", lambda lod: trailer.build("merritt", lod)),
}
PAINTED = {"359": "pete359", "379": "pete379", "w900": "kw900", "k100": "kwk100", "flb": "fflb",
           "sl": "macksl", "9670": "ih9670", "389": "pete389", "579": "pete579", "t680": "kwt680"}   # livery sheets besides the 362
VARIANTS = {
    "pete359_exhd": ("trucks", lambda lod: truck359.build(lod, "exhd")),
    "pete359_daycab": ("trucks", lambda lod: truck359.build(lod, "daycab")),
    "pete379_short": ("trucks", lambda lod: truck379.build(lod, "short")),
    "pete379_daycab": ("trucks", lambda lod: truck379.build(lod, "daycab")),
    "kw900_short": ("trucks", lambda lod: truckw900.build(lod, "short")),
    "kw900_daycab": ("trucks", lambda lod: truckw900.build(lod, "daycab")),
    "kwk100_flat": ("trucks", lambda lod: truckk100.build(lod, "flat")),
    "kwk100_daycab": ("trucks", lambda lod: truckk100.build(lod, "daycab")),
    "fflb_flat": ("trucks", lambda lod: truckflb.build(lod, "flat")),
    "fflb_daycab": ("trucks", lambda lod: truckflb.build(lod, "daycab")),
    "macksl_high": ("trucks", lambda lod: trucksl.build(lod, "high")),
    "macksl_daycab": ("trucks", lambda lod: trucksl.build(lod, "daycab")),
    "ih9670_aero": ("trucks", lambda lod: truck9670.build(lod, "aero")),
    "ih9670_daycab": ("trucks", lambda lod: truck9670.build(lod, "daycab")),
    "pete389_flat": ("trucks", lambda lod: truck389.build(lod, "flat")),
    "pete389_daycab": ("trucks", lambda lod: truck389.build(lod, "daycab")),
    "pete579_loft": ("trucks", lambda lod: truck579.build(lod, "loft")),
    "pete579_daycab": ("trucks", lambda lod: truck579.build(lod, "daycab")),
    "kwt680_mid": ("trucks", lambda lod: truckt680.build(lod, "mid")),
    "kwt680_daycab": ("trucks", lambda lod: truckt680.build(lod, "daycab")),
    "pete362_flattop": ("trucks", lambda lod: truck362.build(lod, roof="flat")),
    "pete362_long": ("trucks", lambda lod: truck362.build(lod, wheelbase="long")),
    "pete362_short_single": ("trucks", lambda lod: truck362.build(lod, wheelbase="short", tandem=False, day=True)),
    "pete362_daycab": ("trucks", lambda lod: truck362.build(lod, wheelbase="short", day=True)),
    "merritt53_tandem": ("trailers", lambda lod: trailer.build("merritt", lod, spread=False)),
    "wilson53_spread": ("trailers", lambda lod: trailer.build("wilson", lod, spread=True)),
}


def reset(scheme="redwhite_sweep", weather="clean", ao=False, trailer="bare"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return tex.materials(TEX, scheme, weather, ao, trailer)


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
    bake_ao([o for o in root.children if o.type == "MESH"])
    return root, info


def bake_ao(objs, rays=14, reach=0.6):
    """Store short-range ambient occlusion as an "ao" vertex-colour layer."""
    verts, polys = [], []
    for o in objs:
        k, mat = len(verts), Matrix.Translation(o.location)
        verts += [mat @ v.co for v in o.data.vertices]
        polys += [[i + k for i in p.vertices] for p in o.data.polygons]
    bvh = BVHTree.FromPolygons(verts, polys)
    golden = math.pi * (3 - math.sqrt(5))
    dirs = [(math.sqrt(u) * math.cos(i * golden), math.sqrt(u) * math.sin(i * golden), math.sqrt(1 - u))
            for i, u in ((i, (i + 0.5) / rays) for i in range(rays))]
    for o in objs:
        me, cache = o.data, {}
        col = me.color_attributes.new("ao", "BYTE_COLOR", "CORNER")
        out = []
        for p in me.polygons:
            n = p.normal
            t = n.orthogonal().normalized()
            b = n.cross(t)
            key_n = tuple(round(c, 1) for c in n)
            for vi in p.vertices:
                key = (vi, key_n)
                if key not in cache:
                    co = me.vertices[vi].co
                    q = co + (p.center - co) * 0.06 + n * 0.006 + o.location
                    open_ = 0.0
                    for dx, dy, dz in dirs:
                        hit = bvh.ray_cast(q, t * dx + b * dy + n * dz, reach)
                        open_ += 1 if hit[0] is None else (hit[3] / reach) * 0.7
                    cache[key] = 0.45 + 0.55 * open_ / rays
                a = cache[key]
                out += (a, a, a, 1.0)
        col.data.foreach_set("color", out)


def combo(truck, trl, mats, lod=0, angle=0.0):
    top = bpy.data.objects.new(f"{truck}_{trl}", None)
    bpy.context.scene.collection.objects.link(top)
    a, ta = make(truck, lod, mats)
    b, tb = make(trl, lod, mats)
    a.parent = b.parent = top
    b.rotation_euler.z = math.radians(angle)
    for o in b.children:  # legs are wound up when coupled
        if "landing_gear" in o.name:
            o.location.z += 0.26
    for o in list(a.children):  # parked air lines give way to connected ones
        if "air_lines" in o.name:
            bpy.data.objects.remove(o)
    p, q = Vector(ta["air_socket"]), Vector(tb["air_socket"])
    p.x -= ta["fifth_wheel_x"]
    q.x -= tb["kingpin_x"]
    q = Matrix.Rotation(math.radians(angle), 3, "Z") @ q
    lines = geo.Mesh("air_lines_connected")
    truck362.airline(lines, p, q, 0.30)
    ob = lines.to_object(mats, bpy.context.scene.collection)
    ob.data.transform(Matrix.Rotation(-math.pi / 2, 4, "Z"))
    ob.parent = top
    bake_ao([ob])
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
    els[0].position, els[0].color = 0.0, (0.42, 0.44, 0.45, 1)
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
    tex.retry(lambda: bpy.ops.render.render(write_still=True))
    bpy.data.objects.remove(ob)


def preview():
    out = os.path.join(ROOT, "renders", "preview")
    for name in filter(wanted, (*ASSETS, "pete362_daycab", "pete359_exhd", "pete359_daycab", "pete379_short", "pete379_daycab",
                                 "kw900_short", "kw900_daycab", "kwk100_flat", "kwk100_daycab", "fflb_flat", "fflb_daycab", "macksl_high", "macksl_daycab", "ih9670_aero", "ih9670_daycab",
                                 "pete389_flat", "pete389_daycab", "pete579_loft", "pete579_daycab", "kwt680_mid", "kwt680_daycab")):
        mats = reset(ao=True)
        ground = studio(32)
        root, _ = make(name, 0, mats)
        print(name, "LOD0 tris", triangles(root))
        for view in (("front34", "rear34", "front", "left") if {**ASSETS, **VARIANTS}[name][0] == "trucks" else ("front34", "right")):
            shoot(root, os.path.join(out, f"{name}_{view}.png"), view, ground, (1100, 750))


def export():
    for name, (cat, _) in {**ASSETS, **VARIANTS}.items():
        if not wanted(name):
            continue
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
    for trk, trl in [c for c in COMBOS if wanted("combos") or wanted("combos_" + c[0])]:
        for suffix, angle in (("", 0), ("_articulated", 32)):
            top = combo(trk, trl, reset(), 0, angle)
            export_fbx(top, os.path.join(ROOT, "exports", "combinations", f"{trk}_{trl}{suffix}.fbx"))


def render():
    out = os.path.join(ROOT, "renders")
    for name in filter(wanted, ASSETS):
        mats = reset(ao=True)
        ground = studio(32)
        root, _ = make(name, 0, mats)
        for view in VIEWS:
            shoot(root, os.path.join(out, name, f"{view}.png"), view, ground)
    for trk, trl in [c for c in COMBOS if wanted("combos") or wanted("combos_" + c[0])]:
        mats = reset(ao=True)
        ground = studio(48)
        top = combo(trk, trl, mats)
        for view in ("front34", "left"):
            shoot(top, os.path.join(out, "combinations", f"{trk}_{trl}_{view}.png"), view, ground, (1800, 900))
    jobs = [("liveries", s, "clean") for s in tex.SCHEMES] + [("weathering", "redwhite_sweep", w) for w in tex.WEATHER]
    for num, folder, scheme, weather in [(n, *j) for n in PAINTED if wanted("paint" + n) for j in jobs]:
        mats = reset(scheme, weather, True)
        ground = studio(24)
        root, _ = make(PAINTED[num], 0, mats)
        shoot(root, os.path.join(out, f"{folder}_{num}", f"{scheme if folder == 'liveries' else weather}.png"), "front34", ground, (800, 600))
    for folder, scheme, weather in jobs if wanted("paint") else ():
        mats = reset(scheme, weather, True)
        ground = studio(24)
        root, _ = make("pete362", 0, mats)
        shoot(root, os.path.join(out, folder, f"{scheme if folder == 'liveries' else weather}.png"), "front34", ground, (800, 600))
    for paint in tex.TRAILER_SCHEMES if wanted("trailerpaint") else ():
        for name in ("wilson53", "merritt53"):
            mats = reset(ao=True, trailer=paint)
            ground = studio(24)
            root, _ = make(name, 0, mats)
            shoot(root, os.path.join(out, "trailer_liveries", f"{name}_{paint}.png"), "front34", ground, (800, 600))
    for co in tex.LETTERING if wanted("rigs") else ():
        mats = reset(co, "clean", True, co)
        ground = studio(48)
        top = combo("pete362", "merritt53" if co == "co_kestrel" else "wilson53", mats)
        shoot(top, os.path.join(out, "combinations", f"rig_{co}.png"), "front34", ground, (1800, 900))
    for name in [n for n in ASSETS if wanted("lods") or wanted("lods_" + n)]:
        for lod in range(1, 4):
            mats = reset(ao=True)
            ground = studio(24)
            root, _ = make(name, lod, mats)
            shoot(root, os.path.join(out, "lods", f"{name}_LOD{lod}.png"), "front34", ground, (800, 600))


for step in ("textures", "preview", "export", "render"):
    if step in ARGS:
        if step == "textures":
            for group, write in ((tex.CABOVERS, tex.cab_textures), (tex.CONVENTIONAL, tex.conventional_textures)):
                for module, key in group if ONLY else ():
                    if key in ONLY:
                        write(TEX, module, key)
            if not ONLY:
                tex.generate(TEX)
        else:
            globals()[step]()
