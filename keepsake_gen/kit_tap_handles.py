"""Advanced flat-pack kit: brewery tap-handle set in a slotted walnut display stand.
REBUILD 2026-10-28 (audit: "rich layered art became sparse blobs"; purple/magenta acrylic not sourceable).
Old module: _replaced/kit_tap_handles_pre_rebuild.py.

Concept: 09_Ideabook/concepts/round5/39-tap-handles.png (round5/PROMPT.md concept #39).
B2B product, sold to breweries / bars in sets of three (one handle per beer).

Each handle is a REAL, working beer tap handle, 5 plies glued face to face (front -> back):

  stencil      walnut 3.2 (Ponoko)   the illustrated front: traced line art cut as windows
                                     (sun window with walnut cactus + mountain ridges, skyline towers,
                                     stencil-cut gold letters, side stripes, neck stripes)
  art face     white cast acrylic 3 (Pololu) UV COLOUR PRINTED: sunset gradient, neon skyline,
                                     gold rims, red/gold stripes ... shows through every window
  core         walnut 6.4 (Ponoko) + birch 6 (Pololu, the light stripe on the edge)
  back plate   walnut 3.2, engraved for the bartender
  The art face + both cores carry a hex pocket for a bought 3/8"-16 brass coupling nut (the faucet
  thread), closed in front by the stencil and behind by the back plate.
  On top: engraved birch name panels set into stencil windows (desert, strip) and gold mirror
  acrylic overlays (moon + star, starburst).

Hero art is traced from Codex line drawings (art/tap-handles/*.png -> trace_art.py):
cactus, mountains, skyline, palms, starburst.

The UV print artwork (one PNG per handle, 600 dpi, exactly the face outline) is written to
06_Production_Files/tap-handles/uv_print/ and, as a texture, to 05_3D_Models/tap-handles/uv/.

World: X right, -Y toward the viewer, Z up, mm.

Blender post-step (puts the UV-print textures on the art faces, re-renders, re-exports the GLB):
  blender -b --factory-startup --python kit_tap_handles.py -- --samples 64
"""
import math
import os
import sys

SLUG = "tap-handles"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
UV_TEX = os.path.join(ROOT, "05_3D_Models", SLUG, "uv")
UV_PROD = os.path.join(ROOT, "06_Production_Files", SLUG, "uv_print")


# ------------------------------------------------------------------ Blender post-step
def _blender_uv():
    """Give each UV-printed art face its printed PNG (planar, mapped to the part's own outline),
    re-render the preview, save the .blend, re-export the GLB."""
    import json
    import bpy
    sys.path.insert(0, HERE)
    import blender_build as BB   # parses --samples / --res after "--"
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    meta = json.load(open(os.path.join(UV_TEX, "uv_meta.json"), encoding="utf-8"))
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = 0
    prints = []
    for o in objs:
        base = o.name.split(".")[0]
        if base not in meta:
            continue
        info = meta[base]
        x0, y0, x1, y1 = [v * 0.001 for v in info["bounds"]]
        me = o.data
        while me.uv_layers:
            me.uv_layers.remove(me.uv_layers[0])
        uv = me.uv_layers.new(name="UVMap")
        for li, loop in enumerate(me.loops):
            co = me.vertices[loop.vertex_index].co
            uv.data[li].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
        m = bpy.data.materials.new(f"uvprint_{base}")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(os.path.join(UV_TEX, info["file"]), check_existing=True)
        gam = nt.nodes.new("ShaderNodeGamma")      # render only: the studio light washes prints out
        gam.inputs["Gamma"].default_value = 1.7
        nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
        nt.links.new(gam.outputs["Color"], b.inputs["Base Color"])
        prints.append((nt, tex, b))
        b.inputs["Roughness"].default_value = 0.22
        b.inputs["Coat Weight"].default_value = 0.3
        m.diffuse_color = (0.7, 0.4, 0.3, 1)
        me.materials.clear()
        me.materials.append(m)
        n += 1
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    for nt, tex, b in prints:     # GLB: true print colours straight from the texture
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"UVPRINT {SLUG}: {n} printed faces, GLB "
          f"{os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_uv()
        raise SystemExit(0)

# ------------------------------------------------------------------ generator side
import json  # noqa: E402

from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
from geom import polys  # noqa: E402
from model import MATERIALS, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
from trace_art import art  # noqa: E402

# ---------------------------------------------------------------- materials
MATERIALS.setdefault("acrylic_white_3_uv", dict(
    t=3.0, label='Cast acrylic, white 3 mm, UV colour printed (Pololu)', render="cream", laser=True))
W6, W3, B6, B3, GOLD, UVW = "walnut_6", "walnut_3", "birch_6", "birch_3", "acrylic_gold_3", "acrylic_white_3_uv"
tW6, tW3, tB6, tB3, tA = (MATERIALS[m]["t"] for m in (W6, W3, B6, B3, UVW))   # 6.4 3.2 6.0 3.0 3.0

NAMES = ["DESERT HAZE IPA", "NEON STOUT", "STRIP LAGER"]
BREWERY = "SIN CITY BREWING CO."
STYLES = ["desert", "neon", "strip"]
FONT = "sans"            # geom.py FONTS key (condensed-looking bold sans after emboldening)

# ---------------------------------------------------------------- handle dimensions
NECK = 16.0              # half width of the straight neck (32 mm)
NECK_TOP = 62.0          # straight neck up to here (stand slot + insert)
STEP = 2.5               # front stencil + art face are inset this much from the core outline
RIM = 3.0                # stencil wood left round the outside of the windows
WEB = 2.5                # stencil wood between windows
BLEED = 2.0              # UV print bleeds this far under the stencil round each window
# ply stack, front -> back: (role, material)
STACK = [("stencil", W3), ("face", UVW), ("core", W6), ("core2", B6), ("back", W3)]
DEPTH = sum(MATERIALS[m]["t"] for _, m in STACK)          # 21.8

# threaded insert: 3/8"-16 UNC brass hex coupling nut, 9/16" hex, 1-1/8" long
NUT_AF, NUT_L = 14.29, 28.58
NUT_AC = NUT_AF * 2 / math.sqrt(3)                        # 16.50 across corners
NUT_Z = 3.5              # ledge under the nut (stud bore below it)
BORE_W = 10.0            # 3/8" stud is 9.5 mm
POCKET_CLR = 0.2

# ---------------------------------------------------------------- stand dimensions
PITCH = 108.0            # handle spacing
SD = 66.0                # stand depth
WALL_H = 40.0            # wall height under the top panel
FLOOR_T = tW3
SLOT_X, SLOT_Y = 2 * NECK + 0.4, DEPTH + 0.4
SIGN_W, SIGN_H = 252.0, 28.0
SCREW_X = SIGN_W / 2 - 8.0

# ---------------------------------------------------------------- UV print colours (sRGB)
C_BG = (48, 30, 20)          # dark walnut brown under the stencil wood (hides misregistration)
GOLDINK = [(0.0, (250, 214, 112)), (1.0, (205, 148, 40))]
SUN = [(0.0, (255, 214, 64)), (0.35, (255, 160, 20)), (0.75, (246, 92, 12)), (1.0, (214, 52, 14))]
AMBER = [(0.0, (255, 170, 30)), (1.0, (226, 70, 10))]
CREAM = [(0.0, (241, 222, 190)), (1.0, (226, 196, 150))]
NEON_A = [(0.0, (120, 40, 235)), (0.55, (176, 30, 210)), (1.0, (232, 22, 120))]   # violet -> magenta
NEON_B = [(0.0, (70, 50, 230)), (1.0, (150, 30, 230))]                             # blue -> violet
NEON_C = [(0.0, (225, 20, 140)), (1.0, (150, 20, 200))]                            # magenta -> purple
RED = [(0.0, (232, 30, 36)), (1.0, (150, 8, 20))]


# ================================================================ helpers
def mirror_profile(right, extra=()):
    """Symmetric outline from right-side points listed bottom -> top."""
    pts = list(right) + [(-x, y) for x, y in reversed(right)]
    g = unary_union([Polygon(pts)] + list(extra))
    return g.buffer(1.5, quad_segs=8).buffer(-1.5, quad_segs=8).buffer(-1.0, quad_segs=8).buffer(1.0, quad_segs=8)


def star4(cx, cy, r, r_in):
    pts = []
    for i in range(8):
        rr = r if i % 2 == 0 else r_in
        a = math.radians(90 + 45 * i)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return Polygon(pts)


def clean(g, k=0.6, min_area=6.0):
    """Remove slivers (opening) and tiny islands."""
    g = g.buffer(-k, quad_segs=6).buffer(k, quad_segs=6)
    return unary_union([p for p in polys(g) if p.area >= min_area])


def bold_text(s, cap, x, y, tracking=0.0, weight=0.3):
    return G.text(s, FONT, cap, x, y, "center", tracking).buffer(weight, quad_segs=4)


def split_name(name, max_lines=3):
    words = name.split()
    if len(words) <= max_lines:
        return words
    per = math.ceil(len(words) / max_lines)
    return [" ".join(words[i:i + per]) for i in range(0, len(words), per)]


def fit_lines(panel, lines, top, cap0, gap=0.36, pad=2.6, tracking=0.6, weight=0.3):
    """Stack text lines from `top` downward, shrinking the cap height until every line sits
    inside the panel with `pad` mm margin. Returns (geometry, bottom y)."""
    safe = panel.buffer(-pad)
    top = min(top, safe.bounds[3] - 0.7)
    cap = cap0
    while cap > 3.0:
        y, out = top, []
        for s in lines:
            y -= cap
            out.append(bold_text(s, cap, 0.0, y, tracking, weight))
            y -= cap * gap
        g = unary_union(out)
        if g.within(safe):
            return g, y
        cap *= 0.97
    raise ValueError(f"text {lines} does not fit")


def stencil_letters(g, bridge=2.2):
    """Through-cut letters: split every closed counter (O, A, R...) with a vertical bridge so no
    wood island falls out of the stencil."""
    bars = []
    for p in polys(g):
        for ring in p.interiors:
            h = Polygon(ring)
            cx = h.centroid.x
            x0, y0, x1, y1 = p.bounds
            # bridge from the counter down through the bottom stroke and up through the top stroke
            bars.append(box(cx - bridge / 2, y0 - 1, cx + bridge / 2, y1 + 1))
    return g.difference(unary_union(bars)) if bars else g


# ================================================================ handle art
def outline(style):
    """Core outline (full size) for each style; the stencil + face are this inset by STEP."""
    if style == "desert":
        right = [(NECK, 0), (NECK, NECK_TOP), (20, 92), (28, 124), (33, 131), (33, 137), (36, 141),
                 (36, 176), (31, 184), (28, 194)]
        return mirror_profile(right, [G.circle(0, 222, 31.5, 96)]), None
    if style == "neon":
        right = [(NECK, 0), (NECK, NECK_TOP), (19, 96), (24, 114), (35, 132), (35, 160), (39, 164),
                 (39, 176), (33, 181), (31, 186)]
        arch = unary_union([G.rect(62, 40, -31, 186), G.circle(0, 223, 31, 96)])
        return mirror_profile(right, [arch]), None
    right = [(NECK, 0), (NECK, NECK_TOP), (21, 96), (29, 132), (36, 172), (37, 196), (31, 203),
             (24, 205)]
    body = mirror_profile(right)
    crest = art("tap-handles/starburst", height=70, cx=0, cy=226).buffer(1.2, join_style="mitre")
    return mirror_profile(right, [crest]), body


def handle_design(style, name):
    """Returns dict: core (+ body without crest), face outline, stencil windows, print layers,
    name panel, panel engraving, overlays [(name, material, geom)]."""
    core, body = outline(style)
    if body is None:
        body = core
    face = core.buffer(-STEP, quad_segs=8).buffer(-1.1, quad_segs=8).buffer(1.1, quad_segs=8)
    inner = face.buffer(-RIM, quad_segs=8)        # windows must stay inside this
    lines = split_name(name)
    win = []          # (geom, print layers [(geom, gradient, (ytop, ybot)) ...]) one per window group
    panel = None
    panel_eng = None
    over = []
    stencil_keep = []  # wood kept inside windows (cactus, mountains): subtracted from the windows

    def add(g, layers):
        g = g.intersection(inner)
        taken = unary_union([w for w, _ in win])
        if not taken.is_empty:
            g = g.difference(taken.buffer(WEB, quad_segs=6))
        g = clean(g, 0.6)
        if not g.is_empty:
            win.append((g, layers))
        return g

    if style == "desert":
        # sun window: the round top, down to the horizon; cactus + ridges stay as walnut
        sun_c = (0.0, 222.0)
        sunwin = unary_union([G.circle(*sun_c, 25.0, 96), box(-26, 178, 26, 222)])
        mtn = art("tap-handles/mountains", width=60, height=17, cx=0, cy=0)
        mtn = affinity.translate(mtn, 0, 175 - mtn.bounds[1])
        cactus = art("tap-handles/cactus", height=54, cx=-3, cy=0)
        cactus = affinity.translate(cactus, 0, 180 - cactus.bounds[1])
        keep = unary_union([mtn, cactus.buffer(0.3)])
        stencil_keep.append(keep)
        # printed: sunset gradient, then a cream far ridge (mountains shifted up) behind the walnut ridge
        far = affinity.translate(affinity.scale(mtn, -1.0, 1.0, origin=(0, 175)), 0, 7.0)
        bands = unary_union([box(-40, y, 40, y + 2.6) for y in (198, 204.5, 211, 217.5)])
        add(sunwin, [(None, SUN, (247, 186)), (bands, [(0, (236, 84, 8)), (1, (200, 40, 10))], (220, 198)),
                     (far, CREAM, (200, 176))])
        # name shield (birch, engraved)
        panel = add(Polygon([(-27, 172), (27, 172), (27, 130), (0, 100), (-27, 130)]), None)
        eng_name, bot = fit_lines(panel, lines, 169.0, 11.5)
        panel_eng = unary_union([eng_name, G.flourish(0, bot - 2.0, 30, 0.9)])
        # side diamonds (amber) + neck stripes (cream)
        for s in (-1, 1):
            add(Polygon([(s * 34, 140), (s * 34, 116), (s * 10, 78), (s * 10, 100)]), [(None, AMBER, (140, 78))])
        add(unary_union([box(-10, 30, -4.5, 74), box(4.5, 30, 10, 74)]), [(None, CREAM, (74, 30))])
        add(Polygon([(0, 76), (6, 85), (0, 94), (-6, 85)]).buffer(0), [(None, AMBER, (94, 76))])
    elif style == "neon":
        # skyline towers (each tower = one window) above the name
        sky = art("tap-handles/skyline", width=62, height=50, cx=0, cy=0)
        sky = affinity.translate(sky, 0, 172 - sky.bounds[1])
        grads = [NEON_A, NEON_B, NEON_C]
        towers = sorted(polys(sky.intersection(inner)), key=lambda p: p.centroid.x)
        for i, t in enumerate(towers):
            tb = t.bounds
            win.append((t, [(None, grads[i % 3], (tb[3], tb[1])), ("rim", GOLDINK, (tb[3], tb[1]))]))
        # gold arch line round the night sky (open at the skyline so the sky stays attached)
        arch_o = face.buffer(-RIM - 0.2).intersection(box(-60, 196, 60, 300))
        arch_line = arch_o.difference(arch_o.buffer(-2.6))
        add(arch_line, [(None, GOLDINK, (255, 196))])
        # sparkles: small 4-point star windows printed gold
        for x, y in [(-21, 233), (20, 205), (-10, 244), (23, 228), (2, 207), (-22, 206)]:
            add(star4(x, y, 4.2, 1.4), [(None, GOLDINK, (y + 5, y - 5))])
        # gold stencil letters on the walnut name field
        field = Polygon([(-33, 165), (33, 165), (33, 136), (17, 118), (-17, 118), (-33, 136)])
        letters, bot = fit_lines(field, lines, 162.0, 13.0, gap=0.28, pad=3.0, tracking=1.0, weight=0.55)
        letters = stencil_letters(letters)
        add(letters, [(None, GOLDINK, (165, 118))])
        add(unary_union([box(-15, bot - 3.6, 15, bot - 1.4), box(-9, bot - 7.6, 9, bot - 5.4)]),
            [(None, GOLDINK, (bot, bot - 8))])
        # neck: two long tapered neon stripes with gold rims
        for s in (-1, 1):
            add(Polygon([(s * 2.5, 26), (s * 10.5, 26), (s * 14, 98), (s * 2.5, 112)]),
                [(None, NEON_A if s < 0 else NEON_B, (112, 26)), ("rim", GOLDINK, (112, 26))])
        # moon + star: gold mirror overlays
        moon = G.circle(-6, 230, 13.5, 96).difference(G.circle(0.5, 234.5, 11.5, 96))
        over.append(("moon_star", GOLD, unary_union([clean(moon, 0.4), star4(13, 236, 7.5, 2.2)])))
    else:  # strip
        panel = add(Polygon([(-23, 193), (23, 193), (24, 166), (14, 98), (-14, 98), (-24, 166)]), None)
        eng_name, bot = fit_lines(panel.intersection(box(-60, 150, 60, 200)), lines, 189.0, 14.0,
                                  gap=0.26, pad=2.4)
        palms = art("tap-handles/palms", width=26, cx=0, cy=0)
        palms = affinity.translate(palms, 0, 110 - palms.bounds[1])
        panel_eng = unary_union([eng_name, G.flourish(0, bot - 1.5, 30, 0.9), palms])
        for s in (-1, 1):
            # upper red window by the shoulder, long red + gold stripe down to the neck
            free = inner.difference(panel.buffer(WEB)).intersection(
                box(min(0, s * 60), 30, max(0, s * 60), 198)).difference(box(-3, 0, 3, 300))
            free = free.intersection(face.buffer(-RIM).difference(face.buffer(-RIM - 7.5)).union(
                box(min(s * 3, s * 9), 30, max(s * 3, s * 9), 100)))
            add(free.intersection(box(-60, 166, 60, 198)), [(None, RED, (198, 166))])
            add(free.intersection(box(-60, 30, 60, 163)), [(None, RED, (163, 30)), ("stripe", GOLDINK, (163, 30))])
        star = art("tap-handles/starburst", height=52, cx=0, cy=226)
        over.append(("starburst", GOLD, star))

    windows = unary_union([w for w, _ in win])
    keep = unary_union(stencil_keep) if stencil_keep else None
    stencil = face.difference(windows)
    if keep is not None:
        stencil = unary_union([stencil, keep.intersection(face.buffer(-0.5))])
    stencil = G.drop_small_holes(stencil, 3.0)
    return dict(core=core, body=body, face=face, stencil=stencil, win=win, keep=keep, panel=panel,
                panel_eng=panel_eng, overlays=over)


# ================================================================ UV print artwork
def _grad_color(stops, f):
    f = min(1.0, max(0.0, f))
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if f <= b:
            t = (f - a) / (b - a) if b > a else 0
            return tuple(int(ca[k] + (cb[k] - ca[k]) * t) for k in range(3))
    return stops[-1][1]


def render_uv(d, path, px_mm):
    """Paint the face print: dark base, each window's layers (bled under the stencil), as RGB PNG.
    Image covers exactly the face bounds; y up in mm -> rows down."""
    import numpy as np
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = d["face"].bounds
    W, H = int(math.ceil((x1 - x0) * px_mm)), int(math.ceil((y1 - y0) * px_mm))
    img = np.zeros((H, W, 3), np.uint8)
    img[:] = C_BG
    rows_mm = y1 - (np.arange(H) + 0.5) / px_mm

    def mask(g):
        m = Image.new("L", (W, H), 0)
        dr = ImageDraw.Draw(m)
        for p in polys(g):
            dr.polygon([((x - x0) * px_mm, (y1 - y) * px_mm) for x, y in p.exterior.coords], fill=255)
            for r in p.interiors:
                dr.polygon([((x - x0) * px_mm, (y1 - y) * px_mm) for x, y in r.coords], fill=0)
        return np.array(m) > 127

    def paint(g, stops, ytop, ybot):
        mk = mask(g)
        cols = np.array([_grad_color(stops, (ytop - y) / max(1e-6, ytop - ybot)) for y in rows_mm], np.uint8)
        img[mk] = np.broadcast_to(cols[:, None, :], (H, W, 3))[mk]

    for wg, layers in d["win"]:
        if not layers:
            continue
        for p in polys(wg):
            for g, stops, (ytop, ybot) in layers:
                if g is None:
                    paint(p.buffer(BLEED, join_style="mitre"), stops, ytop, ybot)
                elif g == "rim":
                    paint(p.buffer(BLEED).difference(p.buffer(-1.1)), stops, ytop, ybot)
                elif g == "stripe":
                    # gold stripe along the outer long edge of the window
                    cx = p.centroid.x
                    side = 1 if cx > 0 else -1
                    band = affinity.translate(p, side * 2.6, 0).difference(p.buffer(-0.01))
                    paint(p.buffer(BLEED).difference(affinity.translate(p, -side * 2.6, 0)), stops, ytop, ybot)
                    del band
                else:
                    paint(g.intersection(p.buffer(BLEED)), stops, ytop, ybot)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(img).save(path, dpi=(px_mm * 25.4, px_mm * 25.4))
    return (x0, y0, x1, y1)


def core_ply(core, role):
    """Pocket plies get the hex pocket for the coupling nut + the stud bore from the bottom.
    Hex corners point +-X, flats face front/back; each ply's pocket is the hex chord width at its
    face nearest the centre plane."""
    if role not in ("face", "core", "core2"):
        return core
    y = 0.0
    spans = {}
    for r, m in STACK:
        spans[r] = (y, y + MATERIALS[m]["t"])
        y += MATERIALS[m]["t"]
    lo, hi = spans["face"][0], spans["core2"][1]
    mid = (lo + hi) / 2
    a, b = spans[role]
    near = 0.0 if a <= mid <= b else min(abs(a - mid), abs(b - mid))
    w = NUT_AC - 2 * near / math.sqrt(3) + 2 * POCKET_CLR
    pocket = box(-w / 2, NUT_Z, w / 2, NUT_Z + NUT_L + 0.6)
    bore = box(-BORE_W / 2, -1, BORE_W / 2, NUT_Z + 0.5)
    return core.difference(unary_union([pocket, bore]))


# ================================================================ stand
def stand_parts(n):
    L = PITCH * n + 6
    t = tW6
    ox, oy = -L / 2, -SD / 2
    zf = FLOOR_T                       # walls stand on the floor plate
    rank = {"front": 1, "back": 2, "left": 3, "right": 4}
    spec = {
        "front": (L, WALL_H, {"u0": "left", "u1": "right"}),
        "back": (L, WALL_H, {"u0": "left", "u1": "right"}),
        "left": (SD, WALL_H, {"u0": "front", "u1": "back"}),
        "right": (SD, WALL_H, {"u0": "front", "u1": "back"}),
    }
    poses = {
        "front": Pose((ox, oy + t, zf), (90, 0, 0)),
        "back": Pose((ox, oy + SD, zf), (90, 0, 0)),
        "left": Pose((ox, oy, zf), (90, 0, 90)),
        "right": Pose((ox + L - t, oy, zf), (90, 0, 90)),
    }
    xs = [(i - (n - 1) / 2) * PITCH for i in range(n)]
    sign_zc = WALL_H / 2
    pilots = unary_union([G.circle(L / 2 + s * SCREW_X, sign_zc, 1.0, 16) for s in (-1, 1)])
    parts = []
    for pname, (A, B, nb) in spec.items():
        edges = {"u0": rank[pname] < rank[nb["u0"]], "u1": rank[pname] < rank[nb["u1"]],
                 "v0": None, "v1": None}
        corners = {(cu, cv): rank[pname] < rank[nb[cu]] for cu in ("u0", "u1") for cv in ("v0", "v1")}
        shape = G.finger_panel(A, B, t, edges, corners, finger=10.0)
        note = "Finger-jointed corner wall"
        if pname == "front":
            shape = shape.difference(pilots)
            note += "; 2 x 2 mm pilot holes for the sign screws"
        parts.append(Part(f"stand_{pname}", W6, shape, poses=[poses[pname]], note=note))
    top = G.rect(L, SD).difference(unary_union(
        [G.rect(SLOT_X, SLOT_Y, L / 2 + x - SLOT_X / 2, SD / 2 - SLOT_Y / 2) for x in xs]))
    parts.append(Part("stand_top", W6, top, poses=[Pose((ox, oy, zf + WALL_H))],
                      note="Slotted top, glued flush on the walls; the handles drop through the slots"))
    parts.append(Part("stand_floor", W3, G.rect(L, SD), poses=[Pose((ox, oy, 0.0))],
                      note="Floor plate under the walls; bumper feet underneath"))
    # sign: clipped-corner birch plate, engraved, 2 brass round-head screws
    c = 4.0
    sw, sh = SIGN_W, SIGN_H
    sign_shape = Polygon([(-sw / 2 + c, 0), (sw / 2 - c, 0), (sw / 2, c), (sw / 2, sh - c), (sw / 2 - c, sh),
                          (-sw / 2 + c, sh), (-sw / 2, sh - c), (-sw / 2, c)])
    holes = unary_union([G.circle(s * SCREW_X, sh / 2, 1.7, 16) for s in (-1, 1)])
    txt = bold_text(BREWERY, 10.0, 0.0, sh / 2 - 5.0, tracking=1.4, weight=0.35)
    tx0, _, tx1, _ = txt.bounds
    rules = unary_union([G.line_rect(tx1 + 4, sh / 2, SCREW_X - 6, sh / 2, 1.6),
                         G.line_rect(-SCREW_X + 6, sh / 2, tx0 - 4, sh / 2, 1.6)])
    parts.append(Part("stand_sign", B3, sign_shape.difference(holes), engrave=unary_union([txt, rules]),
                      poses=[Pose((0.0, oy, zf + sign_zc - sh / 2), (90, 0, 0))],
                      note="Glue to the front wall, then fit the 2 brass screws into the pilot holes"))
    comps = [Component("brass_sign_screw", "cyl", (3.4, 1.8), "brass",
                       [Pose((s * SCREW_X, oy - tB3, zf + sign_zc), (90, 0, 0)) for s in (-1, 1)])]
    comps.append(Component("bumper_foot", "cyl", (6.35, 3.0), "rubber",
                           [Pose((sx * (L / 2 - 14), sy * (SD / 2 - 12), -3.0)) for sx in (-1, 1)
                            for sy in (-1, 1)]))
    return parts, comps, L, xs, zf + WALL_H + tW6, zf


# ================================================================ product
def build(names=NAMES, brewery=BREWERY, write_art=True):
    names = list(names)
    n = len(names)
    parts, comps, L, xs, z_top, zb = stand_parts(n)
    uv_meta = {}
    hp = []
    for i, (name, cx) in enumerate(zip(names, xs)):
        style = STYLES[i % len(STYLES)]
        d = handle_design(style, name)
        h = f"h{i + 1}"

        def up(yb):
            return Pose((cx, yb, zb), (90, 0, 0))
        y_front = -DEPTH / 2
        # front -> back; each part's back face sits at y_back (thickness toward -Y)
        y = y_front
        y_backs = {}
        for role, mat in STACK:
            y += MATERIALS[mat]["t"]
            y_backs[role] = y
        crest = d["body"] is not d["core"]
        hp.append(Part(f"{h}_stencil", W3, d["stencil"], poses=[up(y_backs["stencil"])],
                       note=f"{style} front stencil: traced art windows; glue on the printed face, "
                            "outlines matching"))
        face = core_ply(d["face"], "face")
        if write_art:
            fn = f"{h}_art_face.png"
            bnds = render_uv(d, os.path.join(UV_TEX, fn), 8.0)
            uv_meta[f"{h}_art_face"] = dict(file=fn, bounds=[bnds[0], bnds[1], bnds[2], bnds[3]])
            render_uv(d, os.path.join(UV_PROD, f"{h}_art_face_600dpi.png"), 600 / 25.4)
        hp.append(Part(f"{h}_art_face", UVW, face, photo=d["face"], poses=[up(y_backs["face"])],
                       note=f"White acrylic, UV colour printed with uv_print/{h}_art_face_600dpi.png "
                            "(same outline, print face up); hex pocket for the nut"))
        hp.append(Part(f"{h}_core", W6, core_ply(d["core"] if crest else d["core"], "core"),
                       poses=[up(y_backs["core"])], note="Walnut core: hex pocket for the brass coupling nut"))
        hp.append(Part(f"{h}_core_inner", B6, core_ply(d["body"], "core2"), poses=[up(y_backs["core2"])],
                       note="Birch inner core (light stripe on the edge): hex pocket for the nut"))
        # back plate: engraved beer name for the bartender
        back = d["body"]
        bsafe = back.buffer(-5.0)
        lines = split_name(name)
        bl, bb = fit_lines(bsafe.intersection(box(-60, 120, 60, 185)), lines, 182.0, 9.0, gap=0.35, pad=0.5)
        hp.append(Part(f"{h}_back_plate", W3, back, engrave=bl,
                       poses=[Pose((cx, y_backs["core2"], zb), (90, 0, 180))],
                       note="Engraved face points backwards (bartender side)"))
        if d["panel"] is not None:
            hp.append(Part(f"{h}_name_panel", B3, d["panel"].buffer(-0.12, join_style="mitre"),
                           engrave=d["panel_eng"], poses=[up(y_backs["stencil"] - (tW3 - tB3))],
                           note="Engraved birch name panel: glue into its stencil window, on the printed face"))
        for nm, mat, g in d["overlays"]:
            k = len(polys(g))
            hp.append(Part(f"{h}_{nm}", mat, g, poses=[up(y_front)],
                           note=(f"{k} pieces; " if k > 1 else "") + "gold mirror, glued proud on the stencil"))
        comps.append(Component(f"{h}_brass_coupling_nut", "cyl", (7.0, NUT_L), "brass",
                               [Pose((cx, 0.0, zb + NUT_Z))]))
    if write_art:
        os.makedirs(UV_TEX, exist_ok=True)
        with open(os.path.join(UV_TEX, "uv_meta.json"), "w", encoding="utf-8") as f:
            json.dump(uv_meta, f, indent=1)
    parts = hp + parts

    hh = max(p.shape.bounds[3] for p in hp)
    hw = max(p.shape.bounds[2] - p.shape.bounds[0] for p in hp)
    total_h = zb + hh
    big = max(parts, key=lambda p: max(p.shape.bounds[2] - p.shape.bounds[0], p.shape.bounds[3] - p.shape.bounds[1]))
    bw_, bh_ = big.shape.bounds[2] - big.shape.bounds[0], big.shape.bounds[3] - big.shape.bounds[1]
    neck_S = 2 * NECK * DEPTH ** 2 / 6
    stress = 50.0 * hh / neck_S

    summary = (f"Set of {n} working beer tap handles (up to {hh:.0f} mm / {hh / 25.4:.1f} in tall, {hw:.0f} mm "
               f"wide, {DEPTH:.1f} mm thick layered walnut with a UV-printed illustrated face, gold mirror "
               f"accents and a 3/8\"-16 brass threaded insert) in a slotted walnut display stand "
               f"{L:.0f} x {SD:.0f} x {z_top:.0f} mm; overall {L:.0f} x {SD:.0f} x {total_h:.0f} mm "
               f"(plus 3 mm feet). Sold to breweries and bars in sets.")
    hardware = [
        f"{n} x brass hex coupling nut, 3/8\"-16 UNC, 9/16\" hex, 1-1/8\" long (the threaded insert; 3/8\"-16 "
        "is the standard US beer-faucet lever thread). Catalog item (McMaster-Carr, Grainger, Fastenal, "
        "Bolt Depot)",
        "2-part 5-minute epoxy, one 25 ml double syringe (sets the inserts)",
        "Wood glue (Titebond II or III), about 40 ml, plus a small bottle of thin CA glue for the acrylic",
        "2 x #4 x 3/8\" brass slotted round-head wood screws (sign)",
        "4 x clear self-adhesive rubber bumper feet, 1/2\" (12.7 mm) x 1/8\"",
    ]
    assembly = [
        "Lay out the parts for one handle at a time (h1 = first beer, h2 = second, h3 = third) using the "
        "proof sheet. Peel the film off the gold acrylic; the printed art face has no film on the print.",
        "Stack dry, front to back: walnut stencil - printed acrylic art face (print facing the stencil) - "
        "walnut core - birch inner core - back plate (engraving facing out). The three middle plies have a "
        "hex pocket at the bottom with a 10 mm bore below it; check they line up.",
        "Mix a pea-sized amount of 5-minute epoxy, coat the outside of the brass coupling nut (keep it out "
        "of the thread) and drop it into the hex pocket of the art face + two cores (hex corners sideways). "
        "It rests on the 3.5 mm ledge above the bottom.",
        "Glue the back plate onto the birch core, then the walnut core and the art face (thin even coat of "
        "wood glue on the wood; a few dots of CA glue + wood glue on the acrylic back). Use the neck and the "
        "bottom edge to align. Clamp or weight evenly for 30 minutes.",
        "Front: glue the walnut stencil onto the printed face with its outline exactly on the face outline "
        "(the art lines up by itself). Glue the engraved birch name panel into its window (desert and strip "
        "handles), then the gold mirror moon + star or starburst on top where shown on the proof sheet. "
        "Weight flat for 1 hour; let it cure overnight before use.",
        "Repeat for the other handles.",
        "Stand: glue the four walls into each other at the finger-jointed corners, glue them onto the walnut "
        "floor (flush all round), then glue the slotted top on flush.",
        "Glue the birch sign centred on the front wall and drive the 2 brass screws through its holes into "
        "the pilot holes. Stick the 4 bumper feet under the corners.",
        "Display: drop each handle through its slot so it stands on the floor (the slot 46 mm up keeps it upright). To use on a faucet: lift it out and "
        "screw it hand-tight onto any standard US 3/8\"-16 faucet lever.",
    ]
    process = (
        "**Price is a guess** (B2B, set of 3 + stand); see the costing note at the end.\n\n"
        "**Rebuild 2026-10-28.** The audit found the art had become flat blobs (orange disc + cactus blob, five "
        "bars, a small star) and the kit needed purple/magenta acrylic nobody stocks. Now: (1) the hero art is "
        "traced from Codex line drawings (art/tap-handles: cactus, mountains, skyline, palms, starburst) and "
        "cut as a walnut stencil over (2) one UV colour-printed white acrylic face per handle, which carries "
        "every colour: the sunset gradient behind the cactus and a cream far ridge, the neon violet/magenta "
        "towers with gold rims, gold stencil letters NEON STOUT, the red + gold Strip stripes. No coloured "
        "acrylic at all; gold mirror acrylic is the only Ponoko colour.\n\n"
        "**Vendor split.** Pololu (Las Vegas): the 3 UV-printed white acrylic art faces (one UV layout, $50 "
        "setup, reused for every brewery because the faces carry no names), birch 6 mm inner cores, birch 3 "
        "mm name panels + stand sign (all engraving on birch is Pololu). Ponoko: walnut 3.2 "
        "(stencils, back plates, floor) and walnut 6.4 (cores, stand walls + top), plus the gold mirror "
        "acrylic overlays. Two vendors because Pololu has no walnut and Ponoko does no UV print; walnut "
        "stays only where it shows.\n\n"
        "**UV print files** (`uv_print/hN_art_face_600dpi.png`, 600 dpi, sized exactly to the art face "
        "outline, print side = the face that goes under the stencil). Colours bleed 2 mm under the stencil "
        "round every window, and the rest is printed dark walnut brown so any misregistration reads as "
        "shadow. Ask Pololu for a white ink underbase is not needed (white acrylic). The printed colours do "
        "not glow (the concept only suggests it).\n\n"
        f"**Working tap handle.** Thread 3/8\"-16 UNC (standard US faucet lever). Insert: brass hex coupling "
        f"nut 9/16\" AF x 1-1/8\", captured in a hex pocket through the art face + both cores (15.4 mm deep, "
        "hex flats front/back, corners sideways; the pocket width follows the hex chord in each ply so it "
        "cannot turn), epoxied on a 3.5 mm ledge; front and back walls are the stencil and the back plate. "
        f"Neck {2 * NECK:.0f} x {DEPTH:.1f} mm laminated hardwood: a 50 N pull at the top gives about "
        f"{stress:.1f} MPa at the collar, far below walnut ply's ~60 MPa. **Needs a test fit on a real "
        "faucet** (stud length varies; `NUT_Z` sets the ledge).\n\n"
        "**Engraving** only on birch (name panels, palms, sign) and the back plates; the neon handle's "
        "name is through-cut stencil letters over gold print (bridged O/counters, no loose islands). Font: "
        "geom.py `sans` key (emboldened), no other font files; palms, moon, stars are drawn geometry.\n\n"
        f"**Sheets** (12 x 20 in; largest part {big.name} {bw_:.0f} x {bh_:.0f} mm, under Ponoko's walnut "
        "limit of 295 x 508).\n\n"
        "**Differences from the concept.** Gold outlines and gold letters on the neon handle are printed gold "
        "ink (not mirror); the moon, star and starburst are real gold mirror. The concept's colour panels look "
        "like translucent inlays; here they are printed, so they are opaque and do not glow. The handles are "
        f"{DEPTH:.0f} mm thick (needed for the threaded insert). The sign is a birch plate with engraved rules "
        "instead of a separate walnut frame.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| UV-print + cut the 3 white acrylic art faces; cut + engrave birch cores, name panels, sign "
        "| Pololu | One UV layout reused for every order (no names on the faces); names only on the "
        "engraved birch + back plates |\n"
        "| Cut + engrave walnut (stencils, cores, back plates, stand) and cut the gold mirror overlays | Ponoko | "
        "Ships direct to the customer or to Pololu for one packed box |\n"
        "| Coupling nuts, epoxy, glues, brass screws, bumper feet | Hardware supplier (McMaster-Carr / Bolt "
        "Depot / Amazon) | Pre-counted bag drop-shipped |\n"
        "| Laminating the handles, setting the inserts, building the stand (about 1.5 h + overnight cure) | "
        "Customer (brewery) | Assembly steps + video. Optional upsell: assembled sets |\n"
        "| Finish (optional): wipe-on oil on the walnut/birch, never on the print | Customer | Thin coat of "
        "Danish oil, wipe off after 15 min, dry 24 h |\n"
        "| Order intake: beer + brewery names into `build()`, run the generator, send the files to both vendors "
        "| Andrew | ~10 min per order. Remove with a web order form that runs the generator and emails the files |\n"
        "| First-batch test: print registration under the stencil, nut pocket, faucet thread-on | Andrew (once) "
        "| One sample set |\n"
        "\n## Costing (costing.py rates, 2026-10-28)\n\n"
        "Old build: $189, fab ~$273, margin -55%. Cut first: 5 plies per handle instead of 7-10 (no colour "
        "inlays, no separate frame + inlays: one stencil over one printed face), birch for the hidden inner "
        "core, thin walnut floor, no floor lip, fingers only at the stand corners, smaller back-plate "
        "engraving. Fab now ~$195 per set (+$50 UV setup per layout, reused across orders). Five plies is the "
        "minimum that captures the 9/16 in hex insert (15.4 mm pocket + front/back walls), so the price had to "
        "rise: $459 per set gives ~50% at batch 10 (~41% on a single first order because of the UV setup and "
        "vendor minimums). Andrew to decide: a handles-only set (no stand) would price at about $350 for 3.\n"
    )
    return Product(
        SLUG, "Brewery Tap Handle Set (3 handles + stand)", PRICE, "b2b", summary, parts,
        components=comps, hardware=hardware, assembly=assembly,
        sample_text=" / ".join(names) + f" / {brewery}",
        personalization="Beer names (one handle each, up to about 3 short words), brewery name on the sign and "
                        "handle backs. Art style per handle: desert, neon, strip (fixed UV layout).",
        camera="front_3q", stand="table", priority=1, process_notes=process,
    )


PRICE = 459


@product
def tap_handles():
    return build(NAMES, BREWERY)
