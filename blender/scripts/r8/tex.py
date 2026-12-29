"""Procedural PBR textures written as PNG, and the Blender materials that use them."""
import math
import os
import time
import numpy as np
import bpy
from .geo import SWATCHES, ATLAS_H
from . import truck362 as T
from . import truck359 as C
from . import truck379 as D
from . import truck389 as E
from . import truck579 as G
from . import truckw900 as K
from . import trucksl as S
from . import truckflb as FB
from . import truck9670 as IH
from . import truckk100 as KC
from . import truckt680 as KT
from . import trailer as TR

DIRT = np.array([0.40, 0.33, 0.25], np.float32)
WEATHER = {"clean": 0.0, "light": 0.2, "working": 0.42, "grime": 0.8, "aged": 0.55}

# base, stripe, accent (sRGB), style
SCHEMES = {
    "redwhite_sweep": ((0.86, 0.86, 0.83), (0.62, 0.03, 0.05), (0.10, 0.02, 0.02), "sweep"),
    "burgundy_cream": ((0.30, 0.03, 0.07), (0.86, 0.79, 0.60), (0.72, 0.55, 0.20), "sweep"),
    "blue_retro": ((0.04, 0.09, 0.27), (0.86, 0.86, 0.84), (0.90, 0.45, 0.05), "retro"),
    "green_twotone": ((0.04, 0.18, 0.10), (0.84, 0.78, 0.58), (0.70, 0.55, 0.18), "twotone"),
    "solid_white": ((0.86, 0.86, 0.84), None, None, "solid"),
    "solid_black": ((0.035, 0.035, 0.04), None, None, "solid"),
    "solid_red": ((0.55, 0.025, 0.03), None, None, "solid"),
    # invented companies, lettered on the doors and sleeper
    "co_windrow": ((0.86, 0.85, 0.80), (0.05, 0.22, 0.12), (0.72, 0.52, 0.12), "sweep"),
    "co_kestrel": ((0.05, 0.10, 0.24), (0.80, 0.82, 0.84), (0.78, 0.40, 0.06), "retro"),
    "co_ochre": ((0.70, 0.36, 0.06), (0.88, 0.84, 0.72), (0.25, 0.10, 0.04), "twotone"),
}
# trailer paint: nose, trim, lettering colour (None = maker's bare finish)
TRAILER_SCHEMES = {
    "bare": None,
    "white": ((0.86, 0.86, 0.84), (0.86, 0.86, 0.84), None),
    "red": ((0.55, 0.025, 0.03), (0.55, 0.025, 0.03), None),
    "blue": ((0.04, 0.09, 0.27), (0.04, 0.09, 0.27), None),
    "co_windrow": ((0.05, 0.22, 0.12), (0.05, 0.22, 0.12), (0.88, 0.85, 0.72)),
    "co_kestrel": ((0.05, 0.10, 0.24), (0.78, 0.40, 0.06), (0.88, 0.89, 0.90)),
    "co_ochre": ((0.70, 0.36, 0.06), (0.25, 0.10, 0.04), (0.97, 0.92, 0.78)),
}
LETTERING = {  # sleeper name, door lines, colour
    "co_windrow": ("WINDROW JUNCTION", ("WINDROW JCT", "CATTLE HAULERS", "UNIT 114"), (0.05, 0.22, 0.12)),
    "co_kestrel": ("KESTREL BUTTE", ("KESTREL BUTTE", "LIVESTOCK LINES", "UNIT 27"), (0.86, 0.87, 0.88)),
    "co_ochre": ("OCHRE CREEK", ("OCHRE CREEK", "FEED & CATTLE", "UNIT 8"), (0.22, 0.08, 0.03)),
}


def retry(write, tries=6):
    """Another program (indexer, viewer) can briefly hold an output file open on Windows."""
    for i in range(tries):
        try:
            return write()
        except RuntimeError:
            if i == tries - 1:
                raise
            time.sleep(0.5 * (i + 1))


def save(path, rgb, colorspace="sRGB"):
    if rgb.ndim == 2:
        rgb = np.dstack([rgb] * 3)
    h, w, _ = rgb.shape
    img = bpy.data.images.new(os.path.basename(path), w, h, alpha=False)
    img.colorspace_settings.name = colorspace
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = np.clip(rgb, 0, 1)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw, img.file_format = path, "PNG"
    retry(img.save)
    bpy.data.images.remove(img)


def noise(h, w, cell, seed):
    rng = np.random.default_rng(seed)
    g = rng.random((h // cell + 2, w // cell + 2)).astype(np.float32)
    y, x = np.arange(h) / cell, np.arange(w) / cell
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = (y - yi)[:, None], (x - xi)[None, :]
    a = g[yi][:, xi] * (1 - fx) + g[yi][:, xi + 1] * fx
    b = g[yi + 1][:, xi] * (1 - fx) + g[yi + 1][:, xi + 1] * fx
    return (a * (1 - fy) + b * fy).astype(np.float32)


def normal_from_height(height, strength):
    gy, gx = np.gradient(height)
    n = np.dstack((-gx * strength, -gy * strength, np.ones_like(height)))
    return n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5


def grime(rgb, rough, amount, z, extra, seed, aged=False):
    """Road film builds from the bottom and behind the wheels; faint streaks run downward."""
    h, w = z.shape
    low = np.clip((2.3 - z) / 1.7, 0, 1) ** 1.5
    d = (low + extra) * (0.5 + 0.8 * noise(h, w, 48, seed)) * amount * 1.1 + amount * 0.10
    d += np.repeat((noise(1, w, 6, seed + 2) - 0.6).clip(0), h, 0) * amount * 0.4
    d = np.clip(d, 0, 0.9)
    rgb = rgb * (1 - d[..., None]) + DIRT * d[..., None]
    rough = rough + (0.92 - rough) * d
    if aged:  # chalked paint, plus rust bleeding along the lower edges
        fade = (0.28 * noise(h, w, 90, seed + 3))[..., None]
        rgb = rgb * (1 - fade) + (rgb.mean(axis=2, keepdims=True) * 0.6 + 0.3) * fade
        rust = np.clip((noise(h, w, 9, seed + 4) - 0.68) * 4, 0, 1) * np.clip((1.7 - z) / 0.7, 0, 1)
        rgb = rgb * (1 - rust[..., None]) + np.array([0.28, 0.12, 0.04], np.float32) * rust[..., None]
        rough = np.maximum(rough, 0.45)
    return rgb, rough


def band(d, half):
    return np.clip((half - np.abs(d)) / 0.005 + 0.5, 0, 1).astype(np.float32)


def mix(rgb, col, mask):
    return rgb * (1 - mask[..., None]) + np.array(col, np.float32) * mask[..., None]


# ---------------- cab livery: u follows the cab perimeter, v is height ----------------
def text_mask(text, width, max_h, cx, cz, xx, zz):
    """Coverage of a line of lettering centred on (cx, cz), fitted to width and max_h metres."""
    cu = bpy.data.curves.new("lettering", "FONT")
    cu.body, cu.align_x, cu.align_y, cu.offset = text, "CENTER", "CENTER", 0.028
    ob = bpy.data.objects.new("lettering", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    me.calc_loop_triangles()
    v = np.array([p.co[:2] for p in me.vertices], np.float32)
    tris = [tuple(t.vertices) for t in me.loop_triangles]
    v -= (v.min(0) + v.max(0)) / 2
    v *= min(width / np.ptp(v[:, 0]), max_h / np.ptp(v[:, 1]))
    out = np.zeros(xx.shape, bool)
    for t in tris:
        (ax, ay), (bx, by), (dx, dy) = v[list(t)] + (cx, cz)
        i0, i1 = np.searchsorted(xx[0], (min(ax, bx, dx), max(ax, bx, dx)))
        j0, j1 = np.searchsorted(zz[:, 0], (min(ay, by, dy), max(ay, by, dy)))
        X, Z = xx[j0:j1, i0:i1], zz[j0:j1, i0:i1]
        e = [(bx - ax) * (Z - ay) - (by - ay) * (X - ax), (dx - bx) * (Z - by) - (dy - by) * (X - bx),
             (ax - dx) * (Z - dy) - (ay - dy) * (X - dx)]
        out[j0:j1, i0:i1] |= (np.minimum.reduce(e) >= 0) | (np.maximum.reduce(e) <= 0)
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    return out


def lettering(rgb, scheme, x, y, z, T):
    """Both sides read left to right: along -x on the left side, along +x on the right."""
    if scheme not in LETTERING:
        return rgb
    name, door, col = LETTERING[scheme]
    for s in (1, -1):
        cols = np.where(y[0] * s > T.HW - 1e-4)[0]
        a, b = cols[0], cols[-1] + 1
        xx, zz = -s * x[:, a:b], z[:, a:b]  # increases with the column on either side
        assert np.all(np.diff(xx[0]) >= 0) or np.all(np.diff(xx[0]) <= 0)
        flip = xx[0, 0] > xx[0, -1]
        if flip:
            xx = xx[:, ::-1]
        nx, nz, nw = T.NAME
        dx, dz = T.DOOR_TEXT
        m = text_mask(name, nw, 0.16, -s * nx, nz, xx, zz)
        for line, cz, hh in zip(door, (2.005, 1.93, 1.87), (0.07, 0.05, 0.035)):
            m |= text_mask(line, 0.56, hh, -s * dx, cz + dz, xx, zz)
        if flip:
            m = m[:, ::-1]
        part = rgb[:, a:b]
        part[m] = col
    return rgb


def cab_fields(T, w=4096, h=1024):
    o = T.cab_outline(0)
    s = np.array(T.outline_s(o))
    u = (np.arange(w) + 0.5) / w * s[-1]
    x, y = np.interp(u, s, [p[0] for p in o]), np.interp(u, s, [p[1] for p in o])
    z = T.Z0 + (np.arange(h) + 0.5) / h * (T.VTOP - T.Z0)
    return [a.astype(np.float32) for a in (np.tile(x, (h, 1)), np.tile(y, (h, 1)), np.tile(z[:, None], (1, w)))]


def cab_seams(x, y, z, T):
    side = (np.abs(y) > T.HW - 0.01).astype(np.float32)
    front = (x > T.CAB_FRONT - 0.005).astype(np.float32)
    seam = np.zeros_like(x)

    def rect(x0, x1, z0, z1, t):
        inx = ((x > x0 - t) & (x < x1 + t)).astype(np.float32)
        inz = ((z > z0 - t) & (z < z1 + t)).astype(np.float32)
        v = np.maximum(band(x - x0, t), band(x - x1, t)) * inz
        return np.maximum(v, np.maximum(band(z - z0, t), band(z - z1, t)) * inx) * side

    clear = np.hypot(x - T.ARCH_C[0], z - T.ARCH_C[1]) > T.ARCH_R + 0.03
    seam = np.maximum(seam, rect(T.DOOR_X[0], T.DOOR_X[1], *T.DOOR_Z, 0.007) * clear)
    seam = np.maximum(seam, rect(*T.BAGGAGE, 0.006))                 # baggage door
    seam = np.maximum(seam, band(x - T.JOINT_X, 0.006) * side * (z > T.SIDE_SEAM_Z))                 # cab / sleeper joint
    py, pz, lz, ly = T.FACE_SEAMS
    seam = np.maximum(seam, band(np.abs(y) - py, 0.005) * front * (z < pz))
    seam = np.maximum(seam, band(z - lz, 0.005) * front * (np.abs(y) > ly))
    seam = np.maximum(seam, band(z - T.SIDE_SEAM_Z, 0.005) * side)
    rivet = np.zeros_like(x)
    along = np.where(front > 0, y, x)
    for zr in T.RIVET_Z:
        rivet = np.maximum(rivet, np.clip((0.009 - np.hypot(np.mod(along, 0.08) - 0.04, z - zr)) / 0.004, 0, 1))
    for xr in T.RIVET_X:
        rivet = np.maximum(rivet, np.clip((0.009 - np.hypot(x - xr, np.mod(z, 0.08) - 0.04)) / 0.004, 0, 1) * side)
    return seam, rivet


def paint(scheme, x, y, z, T):
    z, g = z + T.PAINT_DZ, T.PAINT_GRILLE
    base, stripe, accent, style = SCHEMES[scheme]
    rgb = np.ones((*x.shape, 3), np.float32) * np.array(base, np.float32)
    front, ay = x > T.CAB_FRONT - T.RF, np.abs(y)
    if style == "sweep":  # level on the sides, diving toward the grille on the face
        t = np.clip((ay - round(g + 0.01, 4)) / 0.6, 0, 1)
        zc = np.where(front, 0.98 + 0.70 * np.sin(t * np.pi / 2) ** 1.3, 1.68)
        show = np.where(front & (ay < g), 0, 1)
        # the band is measured across its slope so it keeps its width on the steep part
        slope = np.where(front, 1.9 * np.cos(t * np.pi / 2), 0)
        d = (z - zc) / np.sqrt(1 + slope ** 2)
        rgb = mix(rgb, stripe, band(d, 0.095) * show)
        rgb = mix(rgb, accent, band(d - 0.135, 0.010) * show)
        rgb = mix(rgb, stripe, band(z - 2.15, 0.035))
        wedge = (~front) & (ay > T.HW - 0.03) & (z > 2.19) & (z < T.WEDGE_TOP) & (x > -2.12 + (z - 2.19) * 0.35) & (x < -1.32)
        wedge &= scheme not in LETTERING
        rgb = mix(rgb, stripe, wedge.astype(np.float32))
    elif style == "retro":
        rise = np.clip((-x - 1.28) * 0.9, 0, 0 if scheme in LETTERING else 0.7)
        for zc, hh, col in ((1.66, 0.085, stripe), (1.49, 0.05, accent), (1.39, 0.025, stripe)):
            rgb = mix(rgb, col, band(z - zc - rise, hh))
    elif style == "twotone":
        rgb = mix(rgb, stripe, np.clip((z - 2.10) / 0.005 + 0.5, 0, 1))
        rgb = mix(rgb, accent, band(z - 2.07, 0.025))
        rgb = mix(rgb, stripe, band(z - 1.40, 0.04))
    return rgb


def cab_textures(out, T, key):
    """Paint wrapped round a cabover. T is the truck module, key the file prefix."""
    x, y, z = cab_fields(T)
    seam, rivet = cab_seams(x, y, z, T)
    save(os.path.join(out, f"{key}_normal.png"), normal_from_height(rivet * 1.3 - seam * 2.0, 1.0), "Non-Color")
    extra = 0.7 * np.exp(-((np.hypot(x - T.ARCH_C[0], z - T.ARCH_C[1]) - T.ARCH_R) / 0.28) ** 2)
    extra = extra + np.clip((T.CAB_BACK + 0.9 - x) / 0.9, 0, 1) * np.clip((2.2 - z) / 1.2, 0, 1) * 0.35
    jobs = [(s, "clean") for s in SCHEMES] + [("redwhite_sweep", w) for w in WEATHER if w != "clean"]
    jobs += [(s, "working") for s in LETTERING]
    for scheme, weather in jobs:
        rgb = lettering(paint(scheme, x, y, z, T), scheme, x, y, z, T) * (1 - seam * 0.65)[..., None]
        rough = np.full(x.shape, 0.24, np.float32)
        if weather != "clean":
            rgb, rough = grime(rgb, rough, WEATHER[weather], z, extra, 11, weather == "aged")
        save(os.path.join(out, f"{key}_{scheme}_{weather}.png"), rgb)
        save(os.path.join(out, f"{key}_{scheme}_{weather}_rough.png"), rough, "Non-Color")


# ---------------- swatch atlas: u = material, v = height above ground ----------------
def atlas_textures(out):
    w, h = 512, 512
    z = np.tile(((np.arange(h) + 0.5) / h * ATLAS_H)[:, None], (1, w)).astype(np.float32)
    jobs = [("", None, wt) for wt in WEATHER] + [("trim_%s_" % k, v[1], "clean") for k, v in TRAILER_SCHEMES.items() if v]
    for tag, trim, weather in jobs:
        sw = [(q[0], trim, 0.0, 0.3, 0) if trim and q[0].startswith("trim_") else q for q in SWATCHES]
        idx = np.arange(w) * len(sw) // w
        col = lambda k: np.tile(np.array([np.atleast_1d(q[k]) for q in sw], np.float32)[idx][None], (h, 1, 1))
        base, rough, a = col(1), col(3)[..., 0], WEATHER[weather]
        rgb, r = base * (0.96 + 0.08 * noise(h, w, 2, 3))[..., None], rough
        if a:
            rgb, r = grime(rgb, r, a, z, 0.0, 23)
        save(os.path.join(out, f"atlas_{tag}{weather}.png"), rgb)
        save(os.path.join(out, f"atlas_{tag}{weather}_rough.png"), r, "Non-Color")
        if weather == "clean":
            save(os.path.join(out, f"atlas_{tag}metal.png"), col(2)[..., 0], "Non-Color")
            if not tag:
                save(os.path.join(out, "atlas_emit.png"), base * col(4) * 0.35)


# ---------------- trailer nose: wrap (left 70 %) and lettering panel (right) ----------------
def nose_textures(out, kind, w=2048, h=1024):
    st = TR.STYLES[kind]
    top = TR.ZTOP + st["crown"]
    span = 2 * (TR.HW - st["nose_r"]) + 2 * (-TR.NOSE_X - st["nose_r"])
    span += math.pi * st["nose_r"] if kind == "wilson" else 2 * math.sqrt(2) * st["nose_r"]
    u = (np.arange(w) + 0.5) / w
    v = (np.arange(h) + 0.5) / h
    on_board = np.tile(u > (TR.NOSE_U + TR.BOARD_U[0]) / 2, (h, 1))
    _, bw, z0, z1 = st["board"]
    xx = np.tile((u - TR.BOARD_U[0]) / (TR.BOARD_U[1] - TR.BOARD_U[0]) * bw - bw / 2, (h, 1)).astype(np.float32)
    zb = np.tile((z0 + v * (z1 - z0))[:, None], (1, w)).astype(np.float32)
    zw = np.tile((TR.Z_FRONT + v * (top - TR.Z_FRONT))[:, None], (1, w)).astype(np.float32)
    z = np.where(on_board, zb, zw)
    s = np.tile(u / TR.NOSE_U * span, (h, 1)).astype(np.float32)
    rivet = np.zeros((h, w), np.float32)
    rows = (1.57, 1.93, 2.01, 2.20, 2.28, 2.74, 2.80, 3.60, 3.67, 3.82, 3.90) if kind == "wilson" else (1.40, 2.68, 2.76, 3.96)
    for zr in rows:
        rivet = np.maximum(rivet, np.clip((0.011 - np.hypot(np.mod(s, 0.07) - 0.035, zw - zr)) / 0.005, 0, 1))
    rivet *= ~on_board
    seam = band(zw - 2.77, 0.004) * ~on_board if kind == "wilson" else np.zeros_like(rivet)
    save(os.path.join(out, f"nose_{kind}_normal.png"), normal_from_height(rivet * 1.4 - seam * 1.5, 1.0), "Non-Color")
    tone = (0.80 if kind == "wilson" else 0.72) + 0.07 * (noise(h, w, 170, 51) - 0.5) + 0.02 * (noise(h, w, 3, 52) - 0.5)
    bare = np.dstack([tone * 0.995, tone, tone * 1.012]).astype(np.float32) * (1 + 0.08 * rivet - 0.4 * seam)[..., None]
    for scheme, spec in TRAILER_SCHEMES.items():
        rgb, metal, rough = bare, np.full((h, w), 0.9, np.float32), np.full((h, w), 0.24 if kind == "wilson" else 0.34, np.float32)
        if spec:
            main, trim, text = spec
            rgb = np.ones((h, w, 3), np.float32) * np.array(main, np.float32) * (1 - 0.35 * seam)[..., None]
            metal, rough = np.zeros((h, w), np.float32), np.full((h, w), 0.26, np.float32)
            if text:
                name, door, _ = LETTERING[scheme]
                words, lines = name.split(), []
                if kind == "wilson":
                    lines = [(words[0], 1.05, 0.20, 3.60), (words[1], 1.05, 0.17, 3.34), (door[1], 0.95, 0.09, 2.90)]
                    for q in (2.62, 2.58):
                        rgb = mix(rgb, trim if q > 2.6 and trim != main else text, band(z - q, 0.012) * on_board * (np.abs(xx) < 0.5))
                else:
                    lines = [(name, 1.36, 0.17, 3.44), (door[1], 0.90, 0.08, 3.27)]
                for line, ww, hh, cz in lines:
                    m = np.zeros((h, w), bool)
                    c0 = int(np.argmax(on_board[0]))
                    m[:, c0:] = text_mask(line, ww, hh, 0.0, cz, xx[:, c0:], zb[:, c0:])
                    rgb[m] = text
        for weather, a in WEATHER.items() if scheme == "bare" else (("clean", 0.0),):
            c, r = rgb, rough
            if a:
                c, r = grime(c, r, a, z, 0.0, 61)
            save(os.path.join(out, f"nose_{kind}_{scheme}_{weather}.png"), c)
            save(os.path.join(out, f"nose_{kind}_{scheme}_{weather}_rough.png"), r, "Non-Color")
        save(os.path.join(out, f"nose_{kind}_{scheme}_metal.png"), metal[:8, :8] if metal.std() == 0 else metal, "Non-Color")


# ---------------- long-nose livery (359, 379, W900): side projection, left side in the upper half ----------------
def paint_conventional(scheme, c, z, wedge_top):
    base, stripe, accent, style = SCHEMES[scheme]
    rgb = np.ones((*c.shape, 3), np.float32) * np.array(base, np.float32)
    lettered = scheme in LETTERING
    if style == "sweep":  # two level panels, cut off at an angle behind the grille shell
        nose = c < 2.62 + (z - 1.5) * 0.5
        rgb = mix(rgb, stripe, band(z - 1.49, 0.085) * nose)
        rgb = mix(rgb, accent, band(np.abs(z - 1.49) - 0.108, 0.007) * (c < 2.66 + (z - 1.5) * 0.5))
        if not lettered:
            rgb = mix(rgb, stripe, band(z - 1.70, 0.055) * nose)
            wedge = (z > 1.75) & (z < wedge_top) & (c < -0.10 - (z - 1.75) * 0.32) & (c > -0.50 - (z - 1.75) * 0.32)
            rgb = mix(rgb, stripe, wedge.astype(np.float32))
    elif style == "retro":
        rise = np.clip((-c - 0.05) * 1.1, 0, 0 if lettered else 0.62)
        for zc, hh, col in ((1.53, 0.065, stripe), (1.40, 0.04, accent), (1.32, 0.018, stripe)):
            rgb = mix(rgb, col, band(z - zc - rise, hh))
    elif style == "twotone":
        rgb = mix(rgb, stripe, np.clip((z - 1.66) / 0.005 + 0.5, 0, 1))
        rgb = mix(rgb, accent, band(z - 1.63, 0.018))
        rgb = mix(rgb, stripe, band(z - 1.36, 0.03))
    return rgb


def conventional_textures(out, C, key, w=4096, h=1024):
    """Paint for a long-nose cab. C is the truck module that defines the layout, key the file prefix."""
    c1 = C.C_MAX - (np.arange(w) + 0.5) / w * (C.C_MAX - C.C_MIN)
    z1 = C.V_LO + (np.arange(h) + 0.5) / h * (C.V_HI - C.V_LO)
    c, z = np.tile(c1, (h, 1)).astype(np.float32), np.tile(z1[:, None], (1, w)).astype(np.float32)
    dz = getattr(C, "PAINT_DZ", 0.0)                                         # stripes sit higher on tall-fendered trucks
    seam, rivet = np.zeros_like(c), np.zeros_like(c)
    t, (d0, d1), (e0, e1) = 0.007, C.DOOR, C.DOOR_Z
    inc, inz = (c > d0 - t) & (c < d1 + t), (z > e0 - t) & (z < e1 + t)
    seam = np.maximum(np.maximum(band(c - d0, t), band(c - d1, t)) * inz, np.maximum(band(z - e0, t), band(z - e1, t)) * inc)
    seam = np.maximum(seam, band(c - getattr(C, "COWL", 1.27), 0.006) * (z > 1.1) * (z < 2.04))
    dot = lambda a, b: np.clip((0.009 - np.hypot(np.mod(a, 0.08) - 0.04, b)) / 0.004, 0, 1)
    for zr, a, b in C.RIVETS:
        rivet = np.maximum(rivet, dot(c, z - zr) * (c > a) * (c < b))
    for cr in getattr(C, "RIVET_COLS", (1.33, 0.22, -0.05)):
        rivet = np.maximum(rivet, dot(z, c - cr) * (z > 1.2) * (z < 2.0))
    n = normal_from_height(rivet * 1.3 - seam * 2.0, 1.0)
    # the right half runs the other way along the truck, so rebuild its slopes from the flipped relief
    nr = normal_from_height((rivet * 1.3 - seam * 2.0)[:, ::-1], 1.0)
    save(os.path.join(out, f"{key}_normal.png"), np.concatenate((nr, n)), "Non-Color")
    extra = 0.6 * np.exp(-((np.hypot(c - C.WHEEL_C, z - 0.54) - 0.62) / 0.25) ** 2) + np.clip((-c - 0.2) / 1.4, 0, 1) * np.clip((2.0 - z) / 1.0, 0, 1) * 0.3
    jobs = [(s, "clean") for s in SCHEMES] + [("redwhite_sweep", q) for q in WEATHER if q != "clean"] + [(s, "working") for s in LETTERING]
    for scheme, weather in jobs:
        tone = 0.975 + 0.05 * noise(h, w, 60, 31)
        clean = paint_conventional(scheme, c, z - dz, C.WEDGE_TOP - dz) * tone[..., None] * (1 - 0.45 * seam)[..., None]
        halves = []
        for left in (False, True):  # lower half first: image rows run bottom to top
            rgb = clean.copy() if left else clean[:, ::-1].copy()
            if scheme in LETTERING:
                name, door, col = LETTERING[scheme]
                xx = (-c if left else c[:, ::-1])
                k = -1 if left else 1
                nc, nz, nw, nh = C.NAME
                mask = text_mask(name, nw, nh, k * nc, nz, xx, z)
                for line, cz, hh in zip(door, (1.90, 1.815, 1.75), (0.075, 0.05, 0.035)):
                    mask |= text_mask(line, 0.58, hh, k * getattr(C, "DOOR_TEXT_C", 0.72), cz, xx, z)
                rgb[mask] = col
            halves.append(rgb)
        rgb = np.concatenate(halves)
        rough = np.full(rgb.shape[:2], 0.24, np.float32)
        a = WEATHER[weather]
        if a:
            rgb, rough = grime(rgb, rough, a, np.concatenate((z, z)), np.concatenate((extra[:, ::-1], extra)), 41, weather == "aged")
        save(os.path.join(out, f"{key}_{scheme}_{weather}.png"), rgb)
        save(os.path.join(out, f"{key}_{scheme}_{weather}_rough.png"), rough[::2, ::2], "Non-Color")


# ---------------- trailer aluminium: u = length, v = height ----------------
def alu_textures(out, kind, w=4096, h=1024):
    st = TR.STYLES[kind]
    x = np.tile(-((np.arange(w) + 0.5) / w - 0.002) / 0.996 * TR.L, (h, 1)).astype(np.float32)
    z = np.tile(((np.arange(h) + 0.5) / h * TR.UV_Z)[:, None], (1, w)).astype(np.float32)
    tone = (0.76 if kind == "wilson" else 0.68) + 0.08 * (noise(h, w, 160, 31) - 0.5) + 0.03 * (noise(h, w, 3, 32) - 0.5)
    rivet = np.zeros_like(x)
    for zr in (0.60, 0.70, 1.28, 1.40, 1.48, 2.58, 2.66, 3.86, 3.96):
        rivet = np.maximum(rivet, np.clip((0.014 - np.hypot(np.mod(x, 0.08) - 0.04, z - zr)) / 0.007, 0, 1))
    # opening mask from the same layout the LOD0 mesh uses, plus an embossed rim
    hole = np.zeros((h, w), bool)
    for cx, cz, _, _, hw, hh in TR.all_cells(st):
        i0, i1 = (int((-(cx + k * hw) / TR.L * 0.996 + 0.002) * w) for k in (1, -1))
        j0, j1 = int((cz - hh) / TR.UV_Z * h), int((cz + hh) / TR.UV_Z * h)
        sx, sz = x[j0:j1, i0:i1] - cx, z[j0:j1, i0:i1] - cz
        hole[j0:j1, i0:i1] |= np.hypot(np.maximum(np.abs(sx) - (hw - hh) / 2, 0), sz) < hh / 2
    rgb0 = np.dstack([tone * 0.995, tone, tone * 1.012]).astype(np.float32) * (1 + 0.1 * rivet)[..., None]
    save(os.path.join(out, f"alu_{kind}_normal.png"), normal_from_height(rivet * 1.5, 1.0), "Non-Color")
    save(os.path.join(out, f"alu_{kind}_metal.png"), np.full((8, 8), 0.9, np.float32), "Non-Color")
    extra = np.clip((-TR.L + 4.4 - x) / 1.0, 0, 1) * np.clip((2.6 - z) / 1.2, 0, 1) * 0.5
    for weather, a in WEATHER.items():
        c, r = rgb0, np.full(x.shape, 0.36, np.float32)
        if a:
            c, r = grime(c, r, a, z, extra, 41)
        save(os.path.join(out, f"alu_{kind}_{weather}.png"), c)
        save(os.path.join(out, f"alu_{kind}_{weather}_rough.png"), r, "Non-Color")
        save(os.path.join(out, f"punch_{kind}_{weather}.png"), c * np.where(hole, 0.12, 1.0)[..., None])


CABOVERS = ((T, "cab"), (KC, "cabk100"), (FB, "cabflb"), (IH, "cab9670"))   # paint wraps round the cab
CONVENTIONAL = ((C, "cab359"), (D, "cab379"), (K, "cabw900"), (S, "cabsl"), (E, "cab389"), (G, "cab579"), (KT, "cabt680"))


def generate(out):
    os.makedirs(out, exist_ok=True)
    for module, key in CABOVERS:
        cab_textures(out, module, key)
    for module, key in CONVENTIONAL:
        conventional_textures(out, module, key)
    atlas_textures(out)
    for kind in ("wilson", "merritt"):
        alu_textures(out, kind)
        nose_textures(out, kind)


# ---------------- materials ----------------
def material(name, tex_dir, base=None, rough=None, metal=None, normal=None, emit=None, color=(0.8, 0.8, 0.8), r=0.5, alpha=1.0, ao=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = r
    bsdf.inputs["Alpha"].default_value = alpha

    def tex(file, cs):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(os.path.join(tex_dir, file), check_existing=True)
        node.image.colorspace_settings.name = cs
        return node.outputs["Color"]

    for file, socket, cs in ((base, "Base Color", "sRGB"), (rough, "Roughness", "Non-Color"),
                             (metal, "Metallic", "Non-Color"), (emit, "Emission Color", "sRGB")):
        if file:
            nt.links.new(tex(file, cs), bsdf.inputs[socket])
    if ao and base:  # render preview only: FBX keeps the plain texture link plus the "ao" vertex colours
        attr, mul = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeVectorMath")
        attr.layer_name, mul.operation = "ao", "MULTIPLY"
        nt.links.new(bsdf.inputs["Base Color"].links[0].from_socket, mul.inputs[0])
        nt.links.new(attr.outputs["Color"], mul.inputs[1])
        nt.links.new(mul.outputs[0], bsdf.inputs["Base Color"])
    if emit:
        bsdf.inputs["Emission Strength"].default_value = 1.0
    if normal:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(tex(normal, "Non-Color"), nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def materials(tex_dir, scheme="redwhite_sweep", weather="clean", ao=False, trailer="bare"):
    """Trailer paint exists clean only; bare trailers have every weathering level."""
    trim = "" if trailer == "bare" else f"trim_{trailer}_"
    tw = weather if trailer == "bare" else "clean"
    out = {
        "atlas": material("R8_atlas", tex_dir, f"atlas_{trim}{tw}.png", f"atlas_{trim}{tw}_rough.png", f"atlas_{trim}metal.png", emit="atlas_emit.png", ao=ao),
        **{k: material(f"R8_{k}_paint", tex_dir, f"{k}_{scheme}_{weather}.png", f"{k}_{scheme}_{weather}_rough.png", normal=f"{k}_normal.png", ao=ao) for _, k in CABOVERS + CONVENTIONAL},
        "glass": material("R8_glass", tex_dir, color=(0.02, 0.03, 0.035), r=0.04, alpha=0.5),
    }
    for kind, tag in (("wilson", "alu_w"), ("merritt", "alu_m")):
        a = f"alu_{kind}"
        out[tag] = material(f"R8_{kind}_alu", tex_dir, f"{a}_{weather}.png", f"{a}_{weather}_rough.png", f"{a}_metal.png", f"{a}_normal.png", ao=ao)
        q = f"nose_{kind}_{trailer}"
        out["nose_" + kind] = material(f"R8_{kind}_nose", tex_dir, f"{q}_{tw}.png", f"{q}_{tw}_rough.png", f"{q}_metal.png", f"nose_{kind}_normal.png", ao=ao)
        out["punch_" + kind] = material(f"R8_{kind}_punch", tex_dir, f"punch_{kind}_{weather}.png", f"{a}_{weather}_rough.png", f"{a}_metal.png", ao=ao)
    return out
