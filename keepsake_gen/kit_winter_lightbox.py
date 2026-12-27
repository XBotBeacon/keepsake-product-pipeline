"""Kit: layered winter-village lightbox (concept round8 #66, `66-winter-lightbox.png`).

REBUILT 2026-10-29 (audit 2: "dense layered village became ~4 chunky silhouettes; navy opaque
acrylic is not stocked; ~10 sheets"). The old module is `_replaced/kit_winter_lightbox_pre_rebuild.py`.

A 305 x 203 mm (12 x 8 in) finger-jointed box, about 72 mm deep: solid walnut 3.2 mm front frame
with 4 brass corner pins, birch 3 mm walls and back (cost pass: no 6 mm stock). Inside, from the front:

  bezel             birch 3: snow-drift window edge, bottom rail engraved "MERRY CHRISTMAS — 2026"
  L1 foreground     birch 3, UV printed: big snowy firs both sides, split-rail fence, reeds, snow bank
  L2 village        birch 3, UV printed: two cottages (windows cut through), stone arched bridge, pond
  L3 church         birch 3: church with a tall steeple, row of houses, snowy firs (windows cut through)
  L4 backdrop       white acrylic 3 (LED diffuser), UV printed: navy starry sky with the big star,
                    snowy mountains, far pine forest, warm glow low down (seen through windows/pond)
  LED chamber       20 mm deep; warm-white USB strip round the inside of the walls
  back              birch 3, finger press-fit, removable, USB slot

All scene art is traced line art (art/winter-lightbox/*.png, drawn by Codex from the concept, traced
with trace_art.py). The layers stand in through-slots in the bottom and top walls (no spacer rings).
"Light wells": every window and the pond are also cut out of the layers behind them (hidden behind
the house walls), so the backdrop's warm glow really shows through them.

World axes: X right, -Y toward the viewer, Z up; box back face at y = 0, bottom at z = 0.
Scene art is drawn in FRONT-PANEL coordinates (0..W, 0..H, origin lower-left of the front face).

Generator:          python run_kits.py winter-lightbox
UV print files:     python kit_winter_lightbox.py --prints      (PNG print layouts -> 06_Production_Files)
Blender post-step:  blender -b --factory-startup --python kit_winter_lightbox.py -- --samples 64
                    (after blender_build.py: print textures, LED glow, lit preview, GLB re-export)
Personalise: winter_lightbox(text="...") - only the bezel changes per order.
"""
import os
import sys

SLUG = "winter-lightbox"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PROD_DIR = os.path.join(ROOT, "06_Production_Files", SLUG)
PRINT_PX_MM = 8.0          # print layout resolution (203 dpi; preview / layout master)
PRINT_FILES = {"layer_1_foreground": f"{SLUG}__layer_1_foreground__UV-PRINT.png",
               "layer_2_village": f"{SLUG}__layer_2_village__UV-PRINT.png",
               "layer_4_backdrop": f"{SLUG}__layer_4_backdrop__UV-PRINT.png"}


# ====================================================================== Blender post-step
def _blender_post():
    """Swap the print-area placeholders for the real UV-print layouts, make the backdrop a warm
    back-lit emitter (the LED chamber), dim the room, render the lit preview, save, re-export GLB."""
    import bpy
    sys.path.insert(0, HERE)
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    sc = bpy.context.scene
    MM = 0.001
    sizes = {}
    import json
    geo = json.load(open(os.path.join(out, f"{SLUG}.geometry.json"), encoding="utf-8"))
    for p in geo["parts"]:
        vs = p["shape"]["v"]
        sizes[p["name"]] = (min(v[0] for v in vs), min(v[1] for v in vs),
                            max(v[0] for v in vs), max(v[1] for v in vs))

    def print_uvs(o, name):
        """UV map: front-face (print) loops get 0..1 over the part's bounding box, others box UVs."""
        me = o.data
        if me.uv_layers:
            return
        x0, y0, x1, y1 = sizes[name]
        uv = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            n = poly.normal
            ax = max(range(3), key=lambda k: abs(n[k]))
            for li in poly.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                if ax == 2:
                    uv.data[li].uv = ((co.x / MM - x0) / (x1 - x0), (co.y / MM - y0) / (y1 - y0))
                else:
                    a, b = (co.x, co.z) if ax == 1 else (co.y, co.z)
                    uv.data[li].uv = (a / BB.TILE_M, b / BB.TILE_M)

    def print_mat(name, png, emit=0.0, base_from=None):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(png, check_existing=True)
        uvn = nt.nodes.new("ShaderNodeUVMap")
        uvn.uv_map = "UVMap"
        nt.links.new(uvn.outputs["UV"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.55
        if emit:
            nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = emit
        m.diffuse_color = (0.3, 0.3, 0.35, 1)
        return m

    mats = {}
    for key, fn in PRINT_FILES.items():
        png = os.path.join(PROD_DIR, fn.replace(".png", "__render.png"))
        mats[key] = print_mat(f"wl_print_{key}", png, emit=(1.3 if key == "layer_4_backdrop" else 0.0))
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    glow_edge = BB.plain("wl_led_glow", (1.0, 0.72, 0.38), rough=0.5)
    gb = glow_edge.node_tree.nodes.get("Principled BSDF")
    gb.inputs["Emission Color"].default_value = (1.0, 0.70, 0.36, 1)
    gb.inputs["Emission Strength"].default_value = 2.0
    for o in objs:
        name = o.name.split(".")[0]
        if name in PRINT_FILES:
            print_uvs(o, name)
            for slot in o.material_slots:
                if slot.material and slot.material.name.startswith("photo"):
                    slot.material = mats[name]
            if name == "layer_4_backdrop":
                for slot in o.material_slots:
                    if slot.material and not slot.material.name.startswith("wl_print"):
                        slot.material = glow_edge
        if name.startswith("led_strip"):
            o.data.materials.clear()
            o.data.materials.append(glow_edge)
    # a warm point light inside the LED chamber so the light spill on the layers is physical
    bpy.context.view_layer.update()
    bk = [o for o in objs if o.name.split(".")[0] == "layer_4_backdrop"][0]
    c = bk.matrix_world.translation
    ld = bpy.data.lights.new("wl_scene_spill", "AREA")
    ld.energy = 0.8
    ld.color = (1.0, 0.75, 0.45)
    ld.size = 0.25
    lo = bpy.data.objects.new("wl_scene_spill", ld)
    sc.collection.objects.link(lo)
    bpy.context.view_layer.update()
    xs = [(bk.matrix_world @ v.co) for v in bk.data.vertices]
    cx = sum(v.x for v in xs) / len(xs)
    cz = sum(v.z for v in xs) / len(xs)
    ymin = min(v.y for v in xs)
    lo.location = (cx, ymin - 0.004, cz - 0.03)
    lo.rotation_euler = (-1.5708, 0, 0)       # emits toward -Y (onto the layers)
    # dim evening room
    for o in bpy.data.objects:
        if o.type == "LIGHT" and not o.name.startswith("wl_"):
            o.data.energy *= 0.12
    if sc.world and sc.world.node_tree:
        bg = sc.world.node_tree.nodes.get("Background")
        bg.inputs["Color"].default_value = (0.30, 0.22, 0.16, 1)
        bg.inputs["Strength"].default_value = 0.08
    sc.view_settings.exposure = 0.0
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    # web model: glTF takes the print image as base colour (+ emissive on the backdrop)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"POST {SLUG}: GLB {os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_post()
        raise SystemExit(0)

# ====================================================================== generator side
import math  # noqa: E402
import random  # noqa: E402

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
from geom import polys  # noqa: E402
from builders import upright  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
from trace_art import _load  # noqa: E402

# ---------------------------------------------------------------- materials
MATERIALS.setdefault("birch_3_uv", dict(
    t=3.0, label='Baltic birch ply 3 mm (1/8"), UV colour printed on the front face (Pololu)',
    render="birch", laser=True))
MATERIALS.setdefault("acrylic_white_3_uv", dict(
    t=3.0, label='Cast acrylic, white 3 mm (LED-diffusing), UV colour printed on the front face (Pololu)',
    render="cream", laser=True))
WAL3, BIR3, BIR3UV, WHUV = "walnut_3", "birch_3", "birch_3_uv", "acrylic_white_3_uv"
T = lambda m: MATERIALS[m]["t"]
SHEET = (304.8, 508.0)           # Pololu 12 x 20 in
PONOKO_WALNUT = (295.0, 508.0)   # Ponoko solid walnut max part

# ---------------------------------------------------------------- dimensions
W, H = 304.8, 203.2              # 12 x 8 in front
TF, TWL, TB = T(WAL3), T(BIR3), T(BIR3)   # front frame, walls, back
BORDER = 16.0                    # visible walnut border of the front frame
CLR = 0.3                        # side clearance between layers and the side walls
LX0, LX1 = TWL + CLR, W - TWL - CLR          # layer extent in X (front-panel coords)
LZ0, LZ1 = TWL, H - TWL - 0.5                # layer body: rests on the bottom wall, 0.5 mm under the top
LSW, LSH = LX1 - LX0, LZ1 - LZ0
OPEN = (BORDER, BORDER, W - BORDER, H - BORDER)     # window in the front frame
RAIL_TOP = 46.0                  # top of the engraved rail (bottom of the visible scene)
SCENE = (20.0, RAIL_TOP, W - 20.0, 183.0)
ART = (17.0, 43.0, 287.8, 186.0)                    # art canvas (2000 x 1056 px) in front coords
LAYER = box(LX0, LZ0, LX1, LZ1)
WIN = box(*ART)
BORDER_RING = LAYER.difference(WIN)
PIN_R, PIN_IN, PIN_L = 2.0, 11.0, 6.0                # 4 mm x 6 mm brass dowel pins
PINS = [(PIN_IN, PIN_IN), (W - PIN_IN, PIN_IN), (PIN_IN, H - PIN_IN), (W - PIN_IN, H - PIN_IN)]
TAB_W, TAB_X = 22.0, 92.0        # layer tabs (bottom + top), centred at W/2 +- TAB_X
CHAMBER = 20.0                   # LED chamber depth behind the backdrop

# depth stack: (name, material, front face offset behind the front frame's inner face)
STACK = [("bezel", BIR3, 0.0), ("layer_1_foreground", BIR3UV, 4.0), ("layer_2_village", BIR3UV, 17.0),
         ("layer_3_church", BIR3, 30.0), ("layer_4_backdrop", WHUV, 43.0)]
INNER_DEPTH = STACK[-1][2] + T(WHUV) + CHAMBER
D = TF + INNER_DEPTH + TB

ENGRAVE_TEXT = "MERRY CHRISTMAS — 2026"


# ================================================================ traced art
def scene_art(name):
    """Traced drawing art/winter-lightbox/<name>.png in front-panel mm. The drawings share one
    2000 x 1056 px canvas that covers ART, so the canvas (not the ink bounds) is mapped."""
    data = _load(f"{SLUG}/{name}")
    wpx, hpx = data["size_px"]
    sx, sz = (ART[2] - ART[0]) / wpx, (ART[3] - ART[1]) / hpx
    out = []
    for item in data["shapes"]:
        p = Polygon(item["outer"], item.get("holes", []))
        out.append(p if p.is_valid else p.buffer(0))
    g = unary_union(out)
    g = affinity.scale(g, sx, sz, origin=(0, 0))
    g = affinity.translate(g, ART[0], ART[1])
    return g.simplify(0.08, preserve_topology=True).buffer(0)


def clean(g, web=2.1, hole=4.0):
    """Laser-safe: fill tiny holes, shave webs under `web` mm, open slivers of white too."""
    g = G.drop_small_holes(g.buffer(0), hole)
    r = web / 2
    g = g.buffer(r, quad_segs=6).buffer(-r, quad_segs=6)      # gaps >= web
    g = g.buffer(-r, quad_segs=6).buffer(r, quad_segs=6)      # webs >= web
    return G.drop_small_holes(g, hole)


def solid_layer(art, holes=None, hidden=None):
    """Layer art -> one connected laser-safe polygon (front-panel coords), held by its hidden border.
    Islands lying inside `hidden` (behind an opaque layer in front) are dropped silently."""
    g = unary_union([BORDER_RING, art.intersection(LAYER)]).buffer(0)
    if holes is not None and not holes.is_empty:
        g = g.difference(holes.buffer(0))
    g = clean(g).intersection(LAYER)
    # drop anything hanging on by a neck under 2.1 mm: grow back only the eroded main body
    core = max(polys(g.buffer(-1.05, quad_segs=6)), key=lambda p: p.area)
    g = G.drop_small_holes(core.buffer(1.05, quad_segs=6).intersection(g).buffer(0), 4.0)
    g = g.buffer(-0.05, join_style=2).buffer(0.05, join_style=2)       # split zero-width pinches
    bits = sorted(polys(g), key=lambda p: -p.area)
    big = [p for p in bits[1:] if p.area > 15 and not (hidden is not None and hidden.buffer(0.5).contains(p))]
    assert not big, ("layer art must stay connected to the border; islands at "
                     + ", ".join(f"({p.centroid.x:.0f},{p.centroid.y:.0f}) {p.area:.0f}mm2" for p in big))
    return bits[0]


def filled(g):
    return unary_union([Polygon(p.exterior) for p in polys(g)])


def snow_bands(g, d):
    """Upward-facing edge bands of depth d: where the snow lies on a silhouette."""
    return g.difference(affinity.translate(g, 0, -d)).buffer(0)


def bank_curve(pts, bottom=0.0):
    """Smooth ground polygon through control points (Catmull-Rom)."""
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(12):
            t = k / 12
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(pts[-1])
    return Polygon([(pts[0][0], bottom)] + out + [(pts[-1][0], bottom)]).buffer(0)


# ================================================================ the scene layers
# snow bank in front of L1 (front coords); it dips in the middle so the pond shows
BANK = [(0, 64), (30, 66), (60, 62), (95, 57), (120, 51), (150, 49.5), (185, 50), (210, 53), (240, 58),
        (270, 61), (W, 60)]


def _layer_1():
    a = scene_art("foreground")
    bank = bank_curve(BANK)
    return a, bank


def layer_1():
    a, bank = _layer_1()
    return solid_layer(unary_union([a, bank]))


def layer_1_print():
    """Print colours for L1 as [(geom, rgb)] painted in order (front coords)."""
    a, bank = _layer_1()
    shape = layer_1()
    trees = a.difference(bank)
    snow = snow_bands(trees, 2.4).intersection(shape)
    return [(shape.intersection(WIN), (52, 46, 38)), (bank.intersection(shape), (246, 244, 238)),
            (snow, (242, 242, 236))]


def _village_holes(a):
    """Window holes and the pond: white regions enclosed by the drawing."""
    f = filled(a)
    return f.difference(a)


POND_BOX = box(110, 44, 210, 70)


def layer_2():
    a = scene_art("village")
    return solid_layer(a)


def layer_2_print():
    a = scene_art("village")
    shape = layer_2()
    snow = snow_bands(shape, 3.0).intersection(WIN)
    ground = shape.intersection(box(0, 0, W, 58)).difference(box(150, 0, 200, 75))
    return [(shape.intersection(WIN), (92, 70, 52)), (ground, (238, 236, 230)),
            (snow, (244, 243, 238))]


def layer_3():
    a = scene_art("church")
    l2 = layer_2()
    rings = [Polygon(r) for r in l2.interiors]
    sky = max(rings, key=lambda p: p.area)                   # the open scene window
    front = LAYER.difference(sky)                            # what layer 2 hides
    small = unary_union([p for p in rings if p is not sky])  # windows, bridge arch, pond
    wells = small.buffer(2.5).intersection(front.buffer(-1.5)).union(small)
    return solid_layer(a, wells, hidden=front)


# ---------------------------------------------------------------- backdrop print
BIG_STAR = (222.0, 160.0)


def big_star(x, z, s=1.0):
    return unary_union([G.star(x, z, 17 * s, 2.4 * s, n=4, rot=90),
                        G.star(x, z, 9 * s, 2.0 * s, n=4, rot=45), G.circle(x, z, 2.6 * s, 24)])


def sparkle(x, z, r):
    return G.star(x, z, r, r * 0.28, n=4, rot=90)


def stars():
    rnd = random.Random(66)
    out = []
    big = [(48, 172, 4.6), (103, 175, 3.4), (150, 166, 3.8), (178, 150, 3.4), (255, 170, 3.2),
           (70, 155, 2.6), (128, 182, 2.4), (270, 150, 2.4), (200, 182, 2.8)]
    out += [sparkle(x, z, r) for x, z, r in big]
    for _ in range(140):
        x, z = rnd.uniform(22, 283), rnd.uniform(128, 185)
        out.append(G.circle(x, z, rnd.choice((0.45, 0.6, 0.8, 1.0)), 10))
    return unary_union(out)


def backdrop_print():
    """[(geom, rgb or gradient spec)] for the backdrop (front coords)."""
    mtn = scene_art("mountains")
    forest = scene_art("forest")
    return dict(mountains=mtn, forest=forest, stars=stars(), big_star=big_star(*BIG_STAR))


def backdrop():
    return LAYER


# ================================================================ bezel / name rail
def bezel(text):
    rnd = random.Random(5)
    x0, z0, x1, z1 = SCENE
    drift = [G.circle(x, z1 + rnd.uniform(-1.5, 1.5), rnd.uniform(4.5, 8.0), 24)
             for x in [x0 + i * 10.5 for i in range(int((x1 - x0) / 10.5) + 2)]]
    side = [G.circle(x, z, rnd.uniform(3.0, 5.0), 20) for z in range(int(z0) + 40, int(z1), 11)
            for x in (x0 + rnd.uniform(-1.5, 0.5), x1 + rnd.uniform(-0.5, 1.5))]
    window = box(x0, z0, x1, z1 + 4).difference(unary_union(drift + side))
    window = window.buffer(-1.5, quad_segs=6).buffer(1.5, quad_segs=6)
    shape = LAYER.difference(window).difference(unary_union([G.circle(x, z, PIN_R, 32) for x, z in PINS]))
    eng = G.text(text, "serif", 7.2, W / 2, (BORDER + RAIL_TOP) / 2 - 3.6, "center", tracking=1.6,
                 max_w=x1 - x0 - 30)
    return max(polys(clean(shape)), key=lambda p: p.area), eng


# ================================================================ frame (finger-jointed box)
RANK = {"front": 0, "back": 1, "bottom": 2, "top": 3, "left": 4, "right": 5}
NEIGH = {
    "front":  {"v0": "bottom", "v1": "top", "u0": "left", "u1": "right"},
    "back":   {"v0": "bottom", "v1": "top", "u0": "left", "u1": "right"},
    "bottom": {"v0": "front", "v1": "back", "u0": "left", "u1": "right"},
    "top":    {"v0": "front", "v1": "back", "u0": "left", "u1": "right"},
    "left":   {"v0": "bottom", "v1": "top", "u0": "front", "u1": "back"},
    "right":  {"v0": "bottom", "v1": "top", "u0": "front", "u1": "back"},
}
PT = {"front": TF, "back": TB, "bottom": TWL, "top": TWL, "left": TWL, "right": TWL}
SIZE = {"front": (W, H), "back": (W, H), "bottom": (W, D), "top": (W, D), "left": (D, H), "right": (D, H)}
FINGER = 30.0


def frame_panel(name):
    """Finger-jointed panel whose notch depths follow each neighbour's own thickness (walnut 3.2
    front, birch 3.0 walls and back)."""
    import shapely
    A, B = SIZE[name]
    nb = NEIGH[name]
    t = {e: PT[n] for e, n in nb.items()}
    cut = []

    def segs(m0, m1, length):
        span = length - m0 - m1
        n = max(3, int(span // FINGER))
        n -= (n % 2 == 0)
        return [(m0 + span * i / n, m0 + span * (i + 1) / n) for i in range(n)]

    for e, n in nb.items():
        own_even = RANK[name] < RANK[n]
        if e in ("v0", "v1"):
            ss = segs(t["u0"], t["u1"], A)
        else:
            ss = segs(t["v0"], t["v1"], B)
        for i, (a, b) in enumerate(ss):
            if (i % 2 == 0) == own_even:
                continue
            d = t[e]
            cut.append({"v0": box(a, 0, b, d), "v1": box(a, B - d, b, B),
                        "u0": box(0, a, d, b), "u1": box(A - d, a, A, b)}[e])
    for cu in ("u0", "u1"):
        for cv in ("v0", "v1"):
            if min((name, nb[cu], nb[cv]), key=RANK.get) == name:
                continue
            x0 = 0 if cu == "u0" else A - t[cu]
            y0 = 0 if cv == "v0" else B - t[cv]
            cut.append(box(x0, y0, x0 + t[cu], y0 + t[cv]))
    return shapely.set_precision(box(0, 0, A, B).difference(unary_union(cut)).buffer(0), 0.001)


def layer_slots():
    """Through-slots in the bottom/top walls for the scene-layer tabs (wall-local coords: x along W,
    y from the front edge)."""
    out = []
    for name, mat, off in STACK[1:]:
        y0 = TF + off - SLOT_CLEARANCE / 2
        y1 = TF + off + T(mat) + SLOT_CLEARANCE / 2
        for cx in (W / 2 - TAB_X, W / 2 + TAB_X):
            out.append(box(cx - TAB_W / 2 - 0.15, y0, cx + TAB_W / 2 + 0.15, y1))
    return unary_union(out)


def with_tabs(g):
    """Add bottom and top tabs (front coords) that pass through the wall slots."""
    tabs = []
    for cx in (W / 2 - TAB_X, W / 2 + TAB_X):
        tabs.append(box(cx - TAB_W / 2, 0.0, cx + TAB_W / 2, LZ0 + 1))
        tabs.append(box(cx - TAB_W / 2, LZ1 - 1, cx + TAB_W / 2, H - 0.5))
    return unary_union([g] + tabs).buffer(0)


def frame_parts():
    x0 = -W / 2
    pins = unary_union([G.circle(x, z, PIN_R, 32) for x, z in PINS])
    front = frame_panel("front").difference(box(*OPEN)).difference(pins)
    back = frame_panel("back").difference(G.rrect(15, 8, 2.0, W / 2 - 7.5, TWL + 4))
    slots = layer_slots()
    bottom = frame_panel("bottom").difference(slots)
    top = frame_panel("top").difference(slots)
    return [
        Part("frame_front", WAL3, front, poses=[upright(x0, -D + TF, 0)],
             note="Walnut window frame; 4 brass pins press through its corner holes into the bezel"),
        Part("frame_back", BIR3, back, poses=[upright(x0, 0, 0)],
             note="Press-fit last, removable for LED access; USB plug passes through the slot"),
        Part("frame_bottom", BIR3, bottom, poses=[Pose((x0, -D, 0), (0, 0, 0))],
             note="Slots hold the bottom tabs of layers 1-4"),
        Part("frame_top", BIR3, top, poses=[Pose((x0, -D, H - TWL), (0, 0, 0))],
             note="Slots catch the top tabs of layers 1-4"),
        Part("frame_left", BIR3, frame_panel("left"), poses=[Pose((x0, -D, 0), (90, 0, 90))]),
        Part("frame_right", BIR3, frame_panel("right"), poses=[Pose((W / 2 - TWL, -D, 0), (90, 0, 90))]),
    ]


def check_sheet(parts):
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        w, h = sorted((x1 - x0, y1 - y0))
        lim = PONOKO_WALNUT if p.material.startswith("walnut") else SHEET
        assert w <= lim[0] and h <= lim[1], f"{p.name} {w:.0f} x {h:.0f} mm exceeds the {lim} sheet"


# ================================================================ UV print layouts
def _raster(size_mm, layers, px=PRINT_PX_MM, base=None):
    """Paint [(geom, rgb)] (local mm, y up) into an RGBA image; unpainted = transparent."""
    from PIL import Image, ImageDraw
    w, h = int(round(size_mm[0] * px)), int(round(size_mm[1] * px))
    im = base if base is not None else Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for g, rgb in layers:
        mask = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(mask)
        for p in polys(g):
            d.polygon([(x * px, h - y * px) for x, y in p.exterior.coords], fill=255)
            for r in p.interiors:
                d.polygon([(x * px, h - y * px) for x, y in r.coords], fill=0)
        im.paste(Image.new("RGBA", (w, h), (*rgb, 255)), (0, 0), mask)
    return im


def _local(g):
    return affinity.translate(g, -LX0, 0.0)


def write_prints():
    """UV-print layouts (front face, as seen from the front) at PRINT_PX_MM, plus `__render` copies
    (unprinted birch filled with a birch tone) that the Blender post-step uses as textures."""
    from PIL import Image, ImageDraw, ImageFilter
    os.makedirs(PROD_DIR, exist_ok=True)
    px = PRINT_PX_MM
    size = (LSW, LZ1)                # local part coords: x 0..LSW, y 0..LZ1 (tabs below LZ0 unprinted)
    birch = (214, 186, 140)

    def save(key, im, render_bg):
        im.save(os.path.join(PROD_DIR, PRINT_FILES[key]))
        bg = Image.new("RGBA", im.size, (*render_bg, 255))
        bg.alpha_composite(im)
        bg.convert("RGB").save(os.path.join(PROD_DIR, PRINT_FILES[key].replace(".png", "__render.png")))

    # local coords for layers: x - LX0, y = z (the part's own y equals front z: layers keep z)
    def loc(layers):
        return [(_local(g), c) for g, c in layers]

    save("layer_1_foreground", _raster(size, loc(layer_1_print())), birch)
    save("layer_2_village", _raster(size, loc(layer_2_print())), birch)

    # backdrop: navy gradient sky, stars + big star left unprinted (they glow), mountains, forest,
    # warm golden glow below the forest (seen through the windows / pond light wells)
    bp = backdrop_print()
    w, h = int(round(LSW * px)), int(round(LZ1 * px))
    sky = Image.new("RGBA", (w, h))
    top, low = (10, 18, 52), (44, 66, 120)
    hz0, hz1 = h - 186 * px, h - 110 * px
    d = ImageDraw.Draw(sky)
    for y in range(h):
        f = min(1.0, max(0.0, (y - hz0) / (hz1 - hz0)))
        d.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * f) for a, b in zip(top, low)) + (255,))
    im = sky
    im = _raster(size, [(_local(bp["mountains"]), (196, 206, 222))], base=im)
    # mountain shading: a slightly darker lower ridge band
    im = _raster(size, [(_local(bp["mountains"].intersection(box(0, 0, W, 118))), (172, 184, 204))], base=im)
    im = _raster(size, [(_local(bp["forest"]), (104, 112, 128))], base=im)
    im = _raster(size, [(_local(box(0, 0, W, 86).difference(bp["forest"].buffer(0)).union(box(0, 0, W, 78))),
                         (255, 214, 140))], base=im)
    lit = []
    for lay in (layer_2(), layer_3()):
        rings = sorted((Polygon(r) for r in lay.interiors), key=lambda p: -p.area)
        lit += [p.buffer(4.0) for p in rings[1:]]
    im = _raster(size, [(_local(unary_union(lit)), (255, 206, 120))], base=im)
    # pond: darker amber water with bright horizontal reflection streaks
    rnd = random.Random(7)
    water = box(110, 40, 215, 72)
    streaks = unary_union([box(x, z, x + rnd.uniform(8, 30), z + rnd.uniform(0.8, 1.6))
                           for x, z in [(rnd.uniform(112, 195), rnd.uniform(44, 68)) for _ in range(26)]])
    im = _raster(size, [(_local(water), (236, 168, 84)), (_local(streaks.intersection(water)), (255, 236, 190))],
                 base=im)
    im = _raster(size, [(_local(bp["stars"]), (255, 236, 170)),
                        (_local(bp["big_star"]), (255, 246, 214))], base=im)
    halo = _raster(size, [(_local(G.circle(*BIG_STAR, 9)), (255, 230, 160))]).filter(ImageFilter.GaussianBlur(px * 5))
    im.alpha_composite(halo)
    im = _raster(size, [(_local(bp["big_star"]), (255, 250, 230))], base=im)
    save("layer_4_backdrop", im, (255, 255, 255))
    return [os.path.join(PROD_DIR, f) for f in PRINT_FILES.values()]


# ================================================================ product
FULFILMENT_TOUCH = (
    "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut the walnut front frame (solid walnut 3.2 mm) | Ponoko | the only Ponoko part (Pololu has no walnut); "
    "ships flat to the packer |\n"
    "| Cut + engrave the birch parts, cut the white acrylic backdrop, UV print layers 1, 2 and the "
    "backdrop (2 print layouts: one birch sheet, one acrylic) | Pololu | Print files: "
    "`*__UV-PRINT.png` (front face, as seen from the front, 8 px/mm, transparent = no ink). Only the "
    "bezel rail is engraved |\n"
    "| USB LED strip, 4 brass pins, bumper feet | Hardware supplier (catalog) | pre-counted bag |\n"
    "| Assembly (about 25 min, no glue) | Customer | printed card / QR video |\n"
    "| Per-order text: run the generator, proof, send the bezel SVG | Andrew | Remove it with the shared "
    "order form (fills `winter_lightbox(text=...)`, emails the bezel SVG + proof). Everything else is "
    "cut in seasonal batches |\n"
    "| Packing the Ponoko frame with the Pololu parts and the hardware bag | Andrew (until one vendor "
    "packs all) | Remove it: have Ponoko ship the frames to Pololu in bulk, or switch the frame to "
    "birch with a UV-printed walnut tone (one vendor, loses real walnut) |\n"
    "| First article / test cut (finger fit with mixed 3.2/3.0 mm stock, tab-slot fit, pin fit, print "
    "colour when backlit) | Andrew (once) | batch test-cut order |\n\n"
    "No stain, paint or glue by anyone. Optional finish (customer): a wipe of paste wax on the walnut.")


@product
def winter_lightbox(text=ENGRAVE_TEXT):
    bz_shape, bz_eng = bezel(text)
    l1, l2, l3 = layer_1(), layer_2(), layer_3()
    shapes = {"bezel": bz_shape, "layer_1_foreground": with_tabs(l1), "layer_2_village": with_tabs(l2),
              "layer_3_church": with_tabs(l3), "layer_4_backdrop": with_tabs(backdrop())}
    photos = {"layer_1_foreground": l1.intersection(WIN), "layer_2_village": l2.intersection(WIN),
              "layer_4_backdrop": LAYER}
    notes = {"bezel": "Name rail + snow-drift window; engraved face toward the front frame; held by the 4 pins",
             "layer_1_foreground": "UV printed: dark firs with white snow, fence, white snow bank",
             "layer_2_village": "UV printed: cottages, stone bridge, snowy ground; windows + pond cut through",
             "layer_3_church": "Plain birch; church/house windows cut through; hidden light wells behind "
                               "layer 2's windows and pond",
             "layer_4_backdrop": "White acrylic, UV printed sky/stars/mountains/forest; it is also the LED "
                                 "diffuser. Peel film both sides; printed face toward the front"}
    parts = frame_parts()
    x0 = -W / 2
    for name, mat, off in STACK:
        y_back = -D + TF + off + T(mat)        # back face of this part (upright: thickness toward -Y)
        shape = shapes[name]
        local = affinity.translate(shape, -LX0, 0.0)
        photo = affinity.translate(photos[name], -LX0, 0.0) if name in photos else None
        eng = affinity.translate(bz_eng, -LX0, 0.0) if name == "bezel" else None
        parts.append(Part(name, mat, local, engrave=eng, photo=photo,
                          poses=[upright(x0 + LX0, y_back, 0.0)], note=notes[name]))
    check_sheet(parts)

    # ---- bought-in: LED strip round the chamber walls, brass pins, USB cable
    y_ch0 = -D + TF + STACK[-1][2] + T(WHUV)       # chamber front (back face of the backdrop)
    yc = y_ch0 + 4.0
    iw, ih = W - 2 * TWL, H - 2 * TWL
    xi, zi = -W / 2 + TWL, TWL
    comps = [
        Component("led_strip_bottom", "box", (iw, 8, 1.6), "cream", [Pose((xi, yc, zi))]),
        Component("led_strip_top", "box", (iw, 8, 1.6), "cream", [Pose((xi, yc, zi + ih - 1.6))]),
        Component("led_strip_left", "box", (1.6, 8, ih - 3.2), "cream", [Pose((xi, yc, zi + 1.6))]),
        Component("led_strip_right", "box", (1.6, 8, ih - 3.2), "cream", [Pose((xi + iw - 1.6, yc, zi + 1.6))]),
        Component("brass_pins", "cyl", (PIN_R, PIN_L), "brass",
                  [Pose((-W / 2 + px, -D - 0.4, pz), (-90, 0, 0)) for px, pz in PINS]),
        Component("usb_cable", "cyl", (1.8, 70), "rubber", [Pose((0, 0, TWL + 8), (-90, 0, 0))]),
        Component("usb_plug", "box", (12, 22, 5), "black_metal", [Pose((-6, 70, TWL + 5.5))]),
    ]

    size_in = f"{W / 25.4:.0f} x {H / 25.4:.0f} x {D / 25.4:.1f} in"
    return Product(
        SLUG, "Layered Winter Village Lightbox", PRICE, "holiday",
        f"Layered LED lightbox, {W:.0f} x {H:.0f} x {D:.0f} mm overall (W x H x D, {size_in}). A finger-jointed "
        f"box (walnut front frame with brass corner pins, birch sides) with a {OPEN[2] - OPEN[0]:.0f} x "
        f"{OPEN[3] - OPEN[1]:.0f} mm window and a birch bezel whose bottom rail is engraved \"{text}\". Behind "
        f"it a dense winter village in four layers about 13 mm apart: towering snowy firs, a split-rail "
        f"fence and a snow bank; cottages with lit windows and a stone arched bridge over a glowing pond; a "
        f"church with a tall steeple among snowy firs; and a back-lit print of a navy starry sky with a large "
        f"Christmas star, snowy mountains and a far pine forest. A warm-white USB LED strip behind it lights "
        f"the sky, the stars, the windows and the pond.",
        parts, components=comps, priority=1, camera="wall", stand="table",
        hardware=[
            "1 x warm-white (2700-3000 K) 5 V USB LED strip, 8 mm wide, adhesive-backed, cut to ~0.95 m "
            "(2 x 290 mm + 2 x 185 mm runs), with a 1.5 m USB cable and inline on/off switch",
            "4 x brass dowel pins, 4 mm dia x 6 mm (solid brass rod, standard catalog size)",
            "4 x self-adhesive clear bumper feet, 10 mm (optional)",
        ],
        assembly=[
            "Peel the protective film off both sides of the white acrylic backdrop. Handle it by its edges.",
            "Lay the walnut front frame face down on a towel. Push the birch bottom, left and right walls into "
            "its finger joints and into each other at the corners (the slotted wall is the bottom: slots "
            "nearest the front). Tap home with a wooden block; the joints are a press fit.",
            "Drop the birch bezel in from the open top, engraved rail at the bottom, engraved face toward the "
            "window. Line up its 4 corner holes with the frame's and tap the 4 brass pins in from the front "
            "until they sit flush with the walnut.",
            "Stand the scene layers in the bottom-wall slots, front to back: 1 (big firs and fence), 2 "
            "(cottages and bridge), 3 (church), 4 (printed sky, printed face forward). Each drops in on its two "
            "bottom tabs.",
            "Lower the top wall on: guide the two top tabs of every layer into its slots, then press it into "
            "the finger joints of the front frame and the side walls.",
            "Stick the LED strip round the inside faces of the four walls in the 20 mm chamber behind the "
            "backdrop, LEDs pointing into the middle, starting and ending at the bottom centre. Cut the strip "
            "only at its marked cut lines.",
            "Feed the USB plug out through the slot in the back panel and press the back onto the wall "
            "fingers. It holds by friction and lifts off again if the strip ever needs replacing.",
            "Optional: stick the 4 bumper feet under the box. Set it on the mantel, plug in and switch on.",
        ],
        sample_text=text,
        personalization="Bottom-rail greeting and year (up to ~30 characters), e.g. a family name: "
                        "\"THE MILLERS — CHRISTMAS 2026\". Only the bezel changes.",
        process_notes=PROCESS_NOTES + FULFILMENT_TOUCH,
    )


PRICE = 379
PROCESS_NOTES = (
    "REBUILT 2026-10-29 from traced Codex line art (art/winter-lightbox: foreground, village, church, "
    "forest, mountains; traced with trace_art.py). Light path: the white acrylic backdrop is the LED "
    "diffuser; its UV print is dense navy in the sky (dim blue glow), unprinted/pale at the stars and the "
    "big star (bright), pale at the mountains and warm gold low down. Every window, the bridge arch and "
    "the pond are cut through layers 2/3 and out of the layer behind (light wells hidden behind the "
    "house walls), so they really glow. Vendor split: Ponoko cuts only the solid walnut 3.2 mm front "
    "frame (Pololu has no walnut; 305 x 203 mm is inside Ponoko's 295 x 508 limit on the short side: "
    "203 <= 295). Pololu does everything else: birch 3 mm walls/back/bezel/layers, the white acrylic "
    "backdrop, the bezel engraving and two UV-print layouts (layers 1+2 nest on one birch sheet; the "
    "backdrop). One acrylic colour (white), no coloured sheet, no paint/stain/glue. No spacer or LED "
    "rings: the layers sit in through-slots in the bottom and top walls. Sheets (12 x 20 in): birch 3 mm "
    "4 (2 layers per sheet + walls/back), white acrylic 1 (half), walnut 3.2 1 frame. "
    "PRICE (costing.py rates, batch 10, $14 LED/pins/box extras, 2 x $50 UV setups): the old design cost "
    "~$425 against $139 (-206%: 5 maple spacer rings and 2 walnut LED rings alone were $175). The rebuild "
    "costs ~$186 (old frame 6.4 mm stock cut to 3 mm, rings dropped, forest + mountains printed instead "
    "of cut); 50% margin needs $379. At $139 it would still lose ~29%. The three detailed cut layers "
    "(~$65 of laser time at $0.15/in) are what makes it look like the concept; get a real Pololu quote "
    "before listing. Price is Andrew's call. Needs a test cut: finger fit, tab-slot fit, 4 mm pin fit, "
    "and the print colours when back-lit."
)


if __name__ == "__main__":
    if "--prints" in sys.argv:
        for f in write_prints():
            print("wrote", f)
