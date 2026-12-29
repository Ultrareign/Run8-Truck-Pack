"""blender -b --factory-startup -P tools/catalog.py

Tiles the PNG renders into JPG contact sheets under renders/catalog/.
"""
import os
import bpy
import numpy as np

R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "renders")
VIEWS = ("front34", "rear34", "front", "rear", "left", "right", "top", "underside")


def read(path, step):
    img = bpy.data.images.load(path)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    a = a.reshape(h, w, 4)[: h // step * step, : w // step * step]
    return a.reshape(h // step, step, w // step, step, 4).mean(axis=(1, 3))


def sheet(name, files, cols, step=2):
    files = [os.path.join(R, f) for f in files]
    missing = [f for f in files if not os.path.exists(f)]
    if missing:
        print("SKIP", name, "missing", missing[0])
        return
    tiles = [read(f, step) for f in files]
    h, w = max(t.shape[0] for t in tiles), max(t.shape[1] for t in tiles)
    rows = -(-len(tiles) // cols)
    out = np.ones((rows * h, cols * w, 4), np.float32)
    for k, t in enumerate(tiles):  # Blender rows run bottom to top
        r = rows - 1 - k // cols
        out[r * h: r * h + t.shape[0], (k % cols) * w: (k % cols) * w + t.shape[1]] = t
    img = bpy.data.images.new(name, cols * w, rows * h)
    img.pixels.foreach_set(out.ravel())
    os.makedirs(os.path.join(R, "catalog"), exist_ok=True)
    img.filepath_raw, img.file_format = os.path.join(R, "catalog", name + ".jpg"), "JPEG"
    img.save()
    print("SHEET", name)


ASSETS = ("pete362", "pete359", "pete379", "kw900", "kwk100", "fflb", "macksl", "ih9670", "pete389", "pete579", "kwt680", "wilson53", "merritt53")
for a in ASSETS:
    sheet(a, [f"{a}/{v}.png" for v in VIEWS], 2)
sheet("lods", [f"lods/{a}_LOD{i}.png" for a in ASSETS for i in (1, 2, 3)], 3)
p = os.path.join(R, "trailer_liveries")
if os.path.isdir(p):
    names = ("bare", "white", "red", "blue", "co_windrow", "co_kestrel", "co_ochre")
    sheet("trailer_liveries", [f"trailer_liveries/{a}_{n}.png" for n in names for a in ("wilson53", "merritt53")], 4)
for d in ("liveries", "weathering", "liveries_359", "weathering_359", "liveries_379", "weathering_379", "liveries_w900", "weathering_w900",
          "liveries_k100", "weathering_k100", "liveries_flb", "weathering_flb", "liveries_sl", "weathering_sl", "liveries_9670", "weathering_9670", "liveries_389", "weathering_389", "liveries_579", "weathering_579", "liveries_t680", "weathering_t680"):
    p = os.path.join(R, d)
    if os.path.isdir(p):
        order = sorted(os.listdir(p)) if d.startswith("liveries") else [f"{w}.png" for w in ("clean", "light", "working", "grime", "aged")]
        sheet(d, [f"{d}/{f}" for f in order], 3)
