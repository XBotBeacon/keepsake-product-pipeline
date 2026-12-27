"""Advanced flat-pack kit: hole-in-one golf display (concept round5 #37, `37-hole-in-one.png`).

A finger-jointed walnut box. Its right two-thirds is a tray holding a layered
topographic "green": 10 stacked 3 mm clear cast acrylic contour layers, each UV
colour printed by Pololu with its own shade of green (dark green at the bottom
through mid green to fluorescent lime on top), with a cup hole in the top layer
(a 3 mm black felt pad sits in it and reads as the hole). A brass pin stands in the
cup and carries a tiny laser-cut birch flag. The left third is a walnut cradle (ring
seat, two swept uprights and a front lip) that holds the customer's own golf ball.
An engraved birch plate on the front carries the hole-in-one line.

FIX 2026-10-29 (audit 1 #35): the three green acrylics (dark transparent, transparent,
fluorescent: not stocked together anywhere) are replaced by ONE material, clear 3 mm
acrylic UV-printed in 10 shades (one Pololu UV layout per batch). Maple -> birch,
Rowmark plate -> engraved birch. Old module: _replaced/kit_hole_in_one_pre_fix.py.

The green contours are procedural: a gentle off-centre dome with domain-warped
value noise, cut at 9 evenly spaced heights with contourpy and cleaned for the laser
(no necks or slivers under ~4 mm, no islands, no holes, nested). Change SEED for a
different green; PLATE_TEXT is the engraved line.

World axes: X right, -Y toward the viewer, Z up, mm. Box centred on the origin, bottom at z = 0.

Blender post-step (after blender_build.py has built the model): tints the UV-printed
acrylic layers green (shade by layer number), swaps the golf-ball stand-in for a dimpled sphere, re-renders, saves
and re-exports the Draco GLB:
  blender -b --factory-startup --python kit_hole_in_one.py -- --samples 64
"""
import os
import sys

SLUG = "hole-in-one"
PRICE = 119        # old price kept (2026-10-29 policy: loses money at estimated rates); see process_notes

UV_MAT = "acrylic_clear_3_uvgreen"
SHADE_DARK, SHADE_MID, SHADE_LIME = (0.010, 0.16, 0.035), (0.06, 0.42, 0.10), (0.30, 0.78, 0.10)


def green_shade(f):
    """UV ink colour for a layer at height fraction f (0 = bottom, 1 = top): dark -> mid -> lime.
    Also used to write the print colours into the production notes."""
    a, b, u = (SHADE_DARK, SHADE_MID, f / 0.55) if f < 0.55 else (SHADE_MID, SHADE_LIME, (f - 0.55) / 0.45)
    return tuple(x + (y - x) * u for x, y in zip(a, b))


# ------------------------------------------------------------------ Blender post-step
def _blender_post():
    import bpy
    from mathutils import Vector
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import blender_build as BB   # parses --samples / --res after "--"
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    slug = argv[argv.index("--slug") + 1] if "--slug" in argv else SLUG   # e.g. --slug hole-in-one-lite
    out = os.path.join(BB.MODELS, slug)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
    BB.setup_render()
    root = bpy.data.objects[slug]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    nums = [int(o.name[6:8]) for o in objs if o.name.startswith("green_") and o.name[6:8].isdigit()]
    top_n = max(nums) if nums else 1
    mats = {}

    def tint(f):
        key = round(f, 2)
        if key not in mats:
            col = green_shade(f)
            m = BB.plain(f"uv_green_{int(key * 100):03d}", col, rough=0.03, trans=0.86 - 0.08 * f)
            m.diffuse_color = (*col, 1)
            mats[key] = m
        return mats[key]
    n = 0
    for o in objs:
        if o.get("material") != UV_MAT:
            continue
        if o.name.startswith("green_") and o.name[6:8].isdigit():
            f = (int(o.name[6:8]) - 1) / max(1, top_n - 1)
        elif o.name.startswith("flag"):
            f = 1.0
        else:
            f = 0.0
        m = tint(f)
        for slot in o.material_slots:
            if slot.material and (slot.material.name.startswith("acrylic_clear")
                                  or slot.material.name.startswith("photo")):
                slot.material = m
        n += 1

    # golf ball: replace the cylinder stand-in with a dimpled white sphere
    ball = BB.plain("golf_ball_white", (0.92, 0.92, 0.90), rough=0.32, coat=0.4)
    nt = ball.node_tree
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 16.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.0008
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    for o in list(objs):
        if not o.name.startswith("golf_ball"):
            continue
        r = o.dimensions.x / 2
        c = o.matrix_world @ Vector((0, 0, r / o.matrix_world.to_scale().z))
        bpy.data.objects.remove(o)
        objs.remove(o)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=c)
        s = bpy.context.active_object
        s.name = "golf_ball_customer"
        s.data.materials.append(ball)
        for f in s.data.polygons:
            f.use_smooth = True
        mw = s.matrix_world.copy()
        s.parent = root
        s.matrix_world = mw
        s["component"] = True
        objs.append(s)
    dark = BB.plain("cup_black_felt", (0.008, 0.008, 0.008), rough=1.0)
    for o in objs:
        if o.name.startswith("cup_liner"):
            o.material_slots[0].material = dark
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
    print(f"TINTED {slug}: {n} green parts, GLB "
          f"{os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_post()
        raise SystemExit(0)

# ------------------------------------------------------------------ generator side
import math  # noqa: E402

import contourpy  # noqa: E402
import numpy as np  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.ops import polylabel, unary_union  # noqa: E402

import geom as G  # noqa: E402
from builders import T, finger_box, flat, upright  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# One printed material instead of three green acrylics (render key acrylic_clear; the post-step tints it).
MATERIALS.setdefault(UV_MAT, dict(
    t=3.0, label='Cast acrylic, clear 3 mm, UV colour printed green on the top face (Pololu)',
    render="acrylic_clear", laser=True))

# ------------------------------------------------------------------ parameters
PLATE_TEXT = "HOLE IN ONE — #7 — 162 YDS — 06.21.2026"   # exact text from round5/PROMPT.md
SEED = 21

W6 = T("walnut_6")            # 6.4
A3 = 3.0
SC = SLOT_CLEARANCE
L, W, H = 250.0, 170.0, 60.0  # walnut box outer size
OX, OY = -L / 2, -W / 2
IX0, IX1 = OX + W6, -OX - W6  # interior
IY0, IY1 = OY + W6, -OY - W6
CLR = 0.4                     # loose-fit clearance inside the box
FILL_W = 70.0                 # left (cradle) bay width
X_DIV = IX0 + FILL_W
Z_DECK = H - W6               # deck top; the green tray is one sheet deep
N_LAYERS = 10
CUP_LAYERS = 1                # top layers with the cup hole
CUP_D = 16.0
PIN_D, PIN_HOLE = 3.0, 3.15   # 3 mm brass rod
PIN_LEN = 100.0
HID_PIN_LEN = 24.0            # 3 x 24 mm brass dowel pin (hidden under layer 9)
BALL_R = 42.67 / 2
WEB = 2.0
SMOOTH_R = 2.2
SNAP = 1.0
MIN_ISLAND = 150.0
LAYER_MAT = [UV_MAT] * N_LAYERS

GX0, GX1 = X_DIV + CLR / 2, IX1 - CLR       # green footprint
GY0, GY1 = IY0 + CLR, IY1 - CLR


# ------------------------------------------------------------------ noise / terrain
def _value_noise(u, v, freq, rng):
    n = int(freq) + 2
    lat = rng.random((n + 1, n + 1))
    x, y = u * freq, v * freq
    i, j = np.clip(np.floor(x).astype(int), 0, n - 1), np.clip(np.floor(y).astype(int), 0, n - 1)
    fx, fy = x - i, y - j
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = lat[i, j], lat[i + 1, j], lat[i, j + 1], lat[i + 1, j + 1]
    top = a + (b - a) * sx
    return top + ((c + (d - c) * sx) - top) * sy


def fbm(u, v, seed, octaves=3, base_freq=2.0):
    rng = np.random.default_rng(seed)
    out, amp, tot = np.zeros_like(u), 1.0, 0.0
    for _ in range(octaves):
        out += amp * (_value_noise(u, v, base_freq, rng) - 0.5)
        tot += amp
        amp *= 0.5
        base_freq *= 2.0
    return out / tot


def _gauss(u, v, cu, cv, su, sv, ang=0.0):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    du, dv = u - cu, v - cv
    a, b = du * ca + dv * sa, -du * sa + dv * ca
    return np.exp(-((a / su) ** 2 + (b / sv) ** 2))


def green_height(X, Y, seed=SEED):
    """Putting green on a gentle tilt: the ground rises from the front-left corner toward the
    back right, a broad irregular putting surface swells right of centre, and two octaves of
    domain warp make every contour wander. Because the tilt dominates the low levels, the
    lower layers run to the back and right walls and end in wavy fronts, not closed rings."""
    u = (X - GX0) / (GX1 - GX0)
    v = (Y - GY0) / (GY1 - GY0)
    wu = u + 0.16 * fbm(u, v, seed + 1, 3, 1.6) + 0.035 * fbm(u, v, seed + 5, 3, 6.0)
    wv = v + 0.16 * fbm(u, v, seed + 2, 3, 1.6) + 0.035 * fbm(u, v, seed + 6, 3, 6.0)
    h = 0.55 * (0.62 * wu + 0.38 * wv)                               # tilt up toward the back right
    h += 0.55 * _gauss(wu, wv, 0.60, 0.58, 0.30, 0.24, 25)         # the putting surface
    h += 0.18 * _gauss(wu, wv, 0.86, 0.86, 0.18, 0.16, 0)          # back-right shoulder
    h -= 0.12 * _gauss(wu, wv, 0.36, 0.30, 0.10, 0.18, -30)        # swale cutting into the front
    h += 0.10 * _gauss(wu, wv, 0.22, 0.78, 0.14, 0.10, 15)         # back-left mound
    h += 0.04 * fbm(u, v, seed + 3, 3, 5.0)
    return h


# area each layer keeps, as a fraction of the tray (layer 1 = full tray). Uneven steps
# give wide terraces at the front and tight bunches at the back like the concept.
LAYER_FRACS = [1.0, 0.95, 0.88, 0.80, 0.70, 0.58, 0.45, 0.33, 0.24, 0.17]


def _largest(g):
    ps = [p for p in G.polys(g) if p.area > 0]
    return max(ps, key=lambda p: p.area) if ps else Polygon()


def _filled(gen, level):
    pts_list, offs_list = gen.filled(level, np.inf)
    out = []
    for pts, offs in zip(pts_list, offs_list):
        rings = [pts[offs[i]:offs[i + 1]] for i in range(len(offs) - 1)]
        if len(rings[0]) >= 4:
            out.append(Polygon(rings[0], [r for r in rings[1:] if len(r) >= 4]).buffer(0))
    return unary_union(out)


def laser_clean(g, prev):
    g = g.intersection(prev)
    g = g.buffer(SMOOTH_R, quad_segs=8).buffer(-SMOOTH_R, quad_segs=8)
    g = g.buffer(SNAP, quad_segs=8).intersection(prev)
    g = g.buffer(-SMOOTH_R, quad_segs=8).buffer(SMOOTH_R, quad_segs=8)
    g = g.intersection(prev)
    g = unary_union([Polygon(p.exterior) for p in G.polys(g) if p.area >= MIN_ISLAND])
    g = _largest(g).simplify(0.12, preserve_topology=True)
    return _largest(g.intersection(prev).buffer(0))


def green_layers():
    xs = np.arange(GX0, GX1 + 1e-6, 1.0)
    ys = np.arange(GY0, GY1 + 1e-6, 1.0)
    X, Y = np.meshgrid(xs, ys)
    Z = green_height(X, Y)
    gen = contourpy.contour_generator(X, Y, Z, fill_type="OuterOffset")
    zs = np.sort(Z.ravel())[::-1]
    layers = [G.rrect(GX1 - GX0, GY1 - GY0, 2.0, GX0, GY0)]
    for f in LAYER_FRACS[1:]:
        lv = zs[min(int(f * zs.size), zs.size - 1)]
        layers.append(laser_clean(_filled(gen, lv), layers[-1]))
    return layers


# ------------------------------------------------------------------ parts
def build():
    layers = green_layers()
    top = layers[-1]
    cup = polylabel(top.buffer(-(CUP_D / 2 + WEB + 1.0)), tolerance=0.2)
    if cup.is_empty:
        cup = polylabel(top, tolerance=0.2)
    px, py = cup.x, cup.y
    # hidden second alignment pin: inside layer 9 (under the top layer (a 3 mm black felt pad sits in it and reads as the hole)), far from the cup
    zone = layers[N_LAYERS - 2].buffer(-(PIN_HOLE / 2 + WEB + 2.0)).difference(
        Point(px, py).buffer(CUP_D / 2 + 8.0))
    cand = [Point(x, y) for x in np.arange(GX0, GX1, 1.0) for y in np.arange(GY0, GY1, 1.0)]
    cand = [p for p in cand if zone.contains(p)]
    hp = max(cand, key=lambda p: p.distance(Point(px, py)) - 0.3 * abs(p.y - py))
    hx, hy = hp.x, hp.y

    parts = []
    z0 = Z_DECK
    for k, lay in enumerate(layers):
        holes = []
        if k >= N_LAYERS - CUP_LAYERS:
            holes.append(G.circle(px, py, CUP_D / 2, 64))
        else:
            holes.append(G.circle(px, py, PIN_HOLE / 2, 24))
        if k * A3 + A3 <= HID_PIN_LEN + 0.01:
            holes.append(G.circle(hx, hy, PIN_HOLE / 2, 24))
        shape = lay.difference(unary_union(holes))
        role = ("tray layer (full rectangle, sits in the walnut tray)" if k == 0 else
                "cup layer (16 mm cup hole)" if k >= N_LAYERS - CUP_LAYERS else "contour layer")
        # UV print: the band of this layer left visible by the layer above (+ 1.5 mm under its edge)
        above = layers[k + 1].buffer(-1.5) if k + 1 < N_LAYERS else None
        band = shape if above is None else shape.difference(above)
        r, g, b = (int(255 * c ** (1 / 2.2)) for c in green_shade(k / (N_LAYERS - 1)))
        parts.append(Part(f"green_{k + 1:02d}", LAYER_MAT[k], shape, photo=band,
                          poses=[flat(0, 0, z0 + k * A3)],
                          note=f"Green layer {k + 1} of {N_LAYERS}, {role}. UV print the photo area on the top "
                               f"face in green #{r:02X}{g:02X}{b:02X}. Peel both films. Stacks dry on the pins."))
    green_top = z0 + N_LAYERS * A3

    # ---- walnut box: open-top finger box + deck with tabs through the side walls
    box = finger_box(L, W, H, "walnut_6", name="box", lid=False)
    TAB_W = 30.0
    tab_ys = (-40.0, 40.0)
    plate_w, plate_h = 180.0, 28.0
    plate_x0, plate_z0 = -plate_w / 2 - 10.0, H / 2 - plate_h / 2 - 3.0
    pin_xs = (plate_x0 + 6.0, plate_x0 + plate_w - 6.0)
    for p in box:
        if p.name in ("box_left", "box_right"):
            slots = unary_union([G.rect(TAB_W + SC, W6 + SC, (ty - OY) - (TAB_W + SC) / 2, Z_DECK - W6 - SC / 2)
                                 for ty in tab_ys])
            p.shape = p.shape.difference(slots)
            p.note = "Deck tabs pass through the two slots (they finish flush, as walnut keys)."
        if p.name == "box_front":
            pil = unary_union([G.circle(x - OX, plate_z0 + plate_h / 2, 0.6, 16) for x in pin_xs])
            p.shape = p.shape.difference(pil)
            p.note = "Two 1.2 mm pilot holes for the plate's escutcheon pins."
    deck = G.rect(IX1 - IX0, GY1 - GY0 + 2 * CLR - 2 * CLR, IX0, GY0)
    deck = unary_union([deck] + [G.rect(L, TAB_W, OX, ty - TAB_W / 2) for ty in tab_ys])
    parts += box
    parts.append(Part("box_deck", "walnut_6", deck, poses=[flat(0, 0, Z_DECK - W6)],
                      note="Floor of the green tray and the cradle bay; tabs lock into both side walls."))
    fill = G.rect(X_DIV - CLR / 2 - (IX0 + CLR), GY1 - GY0, IX0 + CLR, GY0)
    parts.append(Part("cradle_bay_filler", "walnut_6", fill, poses=[flat(0, 0, Z_DECK)],
                      note="Glued on the deck in the left bay; tops out flush with the box rim."))

    # ---- ball cradle (on the filler, left bay)
    CX, CY = (IX0 + X_DIV) / 2, 8.0
    GAP = 2 * BALL_R + 3.3                    # between the upright inner faces
    BW, BY0, BY1 = 64.0, CY - 32.0, CY + 28.0
    RING_D = 30.0
    zb = H                                    # cradle base bottom
    zbt = zb + W6
    UD, UT = 50.0, (8.0, 32.0)                # upright depth, tab starts (local u)
    TABU = 10.0
    lip_y0, lip_y1 = CY - 22.0 - W6, CY - 22.0
    LIP_TAB = 20.0
    cb = G.rrect(BW, BY1 - BY0, 3.0, CX - BW / 2, BY0)
    cut = [G.circle(CX, CY, RING_D / 2, 64)]
    for sx in (-1, 1):
        xin = CX + sx * GAP / 2
        x0 = xin if sx > 0 else xin - W6
        for u0 in UT:
            cut.append(G.rect(W6 + SC, TABU + SC, x0 - SC / 2, CY - UD / 2 + u0 - SC / 2))
    cut.append(G.rect(LIP_TAB + SC, W6 + SC, CX - (LIP_TAB + SC) / 2, lip_y0 - SC / 2))
    cb = cb.difference(unary_union(cut))
    parts.append(Part("cradle_base", "walnut_6", cb, poses=[flat(0, 0, zb)],
                      note="Ring seat for the ball; slots take the two uprights and the front lip. Glue to the filler."))

    # upright profile: local u = y (front->back), v = z above the cradle base top
    us = np.linspace(0, UD, 41)
    prof = [(0, 0)] + [(u, 22.0 + 22.0 * (u / UD) ** 2.2) for u in us] + [(UD, 0)]
    up = Polygon(prof).buffer(-4, quad_segs=8).buffer(4, quad_segs=8)
    up = unary_union([up] + [G.rect(TABU, W6, u0, -W6) for u0 in UT])
    up = affinity_translate(up, 0, W6)        # local v=0 at the bottom of the tabs
    for sx, nm in ((-1, "cradle_upright_left"), (1, "cradle_upright_right")):
        xin = CX + sx * GAP / 2
        x0 = xin if sx > 0 else xin - W6
        parts.append(Part(nm, "walnut_6", up,
                          poses=[Pose((x0, CY - UD / 2, zb), (90, 0, 90))],
                          note="Swept cradle cheek; two tabs drop into the cradle base."))
    lip_w = GAP - 0.4
    lip = unary_union([G.rrect(lip_w, 14.0, 2.0, 0, W6),
                       G.rect(LIP_TAB, W6 + 1.0, (lip_w - LIP_TAB) / 2, 0)])
    parts.append(Part("cradle_front_lip", "walnut_6", lip,
                      poses=[upright(CX - lip_w / 2, lip_y1, zb)],
                      note="Front face of the cradle between the cheeks; tab drops into the base."))

    # ---- flag (birch 3 mm), CA-glued to the top of the brass pin
    pin_top = Z_DECK + PIN_LEN
    fl = Polygon([(0, 0), (0, 22.0), (34.0, 11.0)]).buffer(-0.8, join_style="round").buffer(0.8)
    fl = fl.difference(Polygon([(-1, -1), (0, -1), (0, 24), (-1, 24)]))
    flag_z = pin_top - 4.0 - 22.0
    parts.append(Part("flag", "birch_3", fl,
                      poses=[upright(px + PIN_D / 2, py + A3 / 2, flag_z)],
                      note="Pennant; its straight edge is CA-glued along the pin, 4 mm below the top."))

    # ---- name plate (engraved birch 3 mm) on the front wall
    eng = G.text(PLATE_TEXT, "serif_bold", 7.0, plate_w / 2, plate_h / 2 - 3.5, "center", 0.25,
                 max_w=plate_w - 2 * 14.0)
    pshape = G.rrect(plate_w, plate_h, 2.0).difference(
        unary_union([G.circle(x - plate_x0, plate_h / 2, 0.85, 16) for x in pin_xs]))
    parts.append(Part("name_plate", "birch_3", pshape, engrave=eng,
                      poses=[upright(plate_x0, OY, plate_z0)],
                      note="Engraved birch plate (dark text on light birch). Wood glue + 2 escutcheon pins."))

    # ---- components
    comps = [
        Component("flag_pin_brass_rod", "cyl", (PIN_D / 2, PIN_LEN), "brass", [Pose((px, py, Z_DECK))]),
        Component("cup_liner_black_felt_dot", "cyl", (CUP_D / 2 - 0.5, 2.6), "rubber",
                  [Pose((px, py, Z_DECK + (N_LAYERS - CUP_LAYERS) * A3))]),
        Component("hidden_pin_brass_dowel", "cyl", (PIN_D / 2, HID_PIN_LEN), "brass", [Pose((hx, hy, Z_DECK))]),
        Component("plate_escutcheon_pins", "cyl", (1.1, 0.8), "brass",
                  [Pose((x, OY - T("birch_3"), plate_z0 + plate_h / 2), (90, 0, 0)) for x in pin_xs]),
        Component("felt_pads", "cyl", (6.0, 1.5), "rubber",
                  [Pose((sx * (L / 2 - 14), sy * (W / 2 - 14), -1.5)) for sx in (-1, 1) for sy in (-1, 1)]),
    ]
    zc = zbt + math.sqrt(BALL_R ** 2 - (RING_D / 2) ** 2)
    comps.append(Component("golf_ball_customer", "cyl", (BALL_R, 2 * BALL_R), "paper",
                           [Pose((CX, CY, zc - BALL_R))]))
    info = dict(green_top=green_top, pin_top=pin_top, cup=(px, py), hid=(hx, hy), ball_z=zc)
    return parts, comps, info


def affinity_translate(g, dx, dy):
    from shapely import affinity
    return affinity.translate(g, dx, dy)


FULFIL = """

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut all walnut 6.4 mm parts (box, deck, filler, cradle) | Ponoko | Off the laser finished; no stain, oil or sanding. |
| UV print + cut the 10 green layers (clear 3 mm cast acrylic, one UV layout per batch), cut the birch flag, cut + engrave the birch name plate | Pololu | Print each layer's photo area in the green given in its part note, top face; leave the bottom film on. The layers never change (fixed SEED), so print a batch of 10+ sets per $50 setup. |
| Pack sheets/parts flat in a kit box with the printed assembly card | Pololu (receives the Ponoko walnut, or Andrew pairs them) | Flag, plate and cradle parts in a zip bag. |
| Hardware bag: 1 brass rod 3 x 100 mm, 1 brass dowel pin 3 x 24 mm, 2 brass escutcheon pins #18 x 1/4 in, 4 felt pads 12 mm, 1 black felt pad 15 x 3 mm, 10 ml wood glue, 2 g CA gel | Hardware supplier drop-ships, or the fabricator stocks pre-made bags | All catalogue items in standard sizes; nothing is cut to length. |
| Golf ball | Customer | Their hole-in-one ball. |
| Assemble (box, deck, cradle glued; green stacked dry on the pins; flag CA-glued) | Customer | About 45 min plus 30 min glue set. |
| Edit PLATE_TEXT, re-run the generator, send the plate file | Andrew | ~5 min per order (`python run_kits.py hole-in-one`). Only the name plate changes per order. |

**Still needs Andrew's hands:** (1) the per-order plate text edit and upload; (2) pairing the Ponoko walnut, the Pololu acrylic/birch and the hardware bag if they ship from three places.
Ideas to remove them: (1) a web order form that writes PLATE_TEXT and sends only `hole-in-one__name_plate.svg` to the fabricator (the other 20 part files never change, so the fabricator can pre-cut them in batches); (2) have the fabricator hold pre-packed hardware bags so one box ships.
"""


@product
def hole_in_one():
    parts, comps, info = build()
    top = info["pin_top"]
    n_pieces = sum(p.qty for p in parts)
    summary = (f"Hole-in-one golf display, {L:.0f} x {W:.0f} mm footprint, {top:.0f} mm tall to the flag "
               f"({L / 25.4:.1f} x {W / 25.4:.1f} x {top / 25.4:.1f} in). A finger-jointed walnut box ({H:.0f} mm "
               f"high) holds a {N_LAYERS}-layer topographic green of stacked 3 mm acrylic contours UV printed in "
               f"shades from dark green to fluorescent lime, with a 16 mm cup, a brass flag pin with a birch "
               f"pennant, and a walnut cradle for the customer's own golf ball. Engraved birch front plate: "
               f"{PLATE_TEXT}.")
    return Product(
        SLUG, "Hole-in-One Golf Display", PRICE, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=[
            "1 x brass round rod 3 mm dia x 100 mm (flag pin; sold in 100 mm lengths) - file the top end round",
            "1 x brass dowel pin 3 mm dia x 24 mm (hidden alignment pin for the green layers)",
            "2 x brass escutcheon pin #18 x 1/4 in, round head (name plate)",
            "4 x 12 mm self-adhesive felt pads",
            "1 x 15 mm x 3 mm black self-adhesive felt pad (cup liner; pierce the centre for the pin)",
            "Wood glue (Titebond II), about 10 ml",
            "Clear CA gel, 2 g (flag to pin)",
            "Customer supplies: one standard golf ball (42.7 mm)",
        ],
        assembly=[
            "Peel the masking film off the bottom face of all ten printed green layers (the print is on the top "
            "face; don't scratch it).",
            "Box: dry-fit, then glue the finger joints of the bottom, front and back panels. Glue the left side "
            "on, slide the two tabs of the deck into its slots (deck flat, slots at the deck's ends), then fit "
            "the right side over the bottom fingers and the other two deck tabs. Check the box is square and "
            "let it set 30 minutes. The deck tabs finish flush on the sides as walnut keys.",
            "Glue the cradle-bay filler onto the deck in the left bay (the narrow end); it finishes flush with "
            "the rim.",
            "Cradle: push the two swept uprights (tall end at the back, curved faces inward) and the front lip "
            "into the slots of the cradle base, with a little glue in each slot. Glue the cradle base onto the "
            "filler, its ring centred in the bay. Let it set 30 minutes.",
            "Green: press the 3 x 24 mm brass dowel pin into the small hole of layer 1 (the full rectangle) so "
            "it stands on the deck, and drop layer 1 into the tray. Push the 100 mm brass rod through the "
            "other hole until it rests on the deck.",
            "Stack layers 2 to 10 over the two pins in size order (they nest: each one is smaller than the one "
            "below, shading from dark green to fluorescent lime). Layer 10 has the cup hole round the "
            "flag pin: before adding layer 10, press the black felt pad onto layer 9 over the pin (pierce it with the rod) so the cup reads dark. No glue is needed; the pins hold the stack.",
            "Flag: put a small dab of CA gel on the straight edge of the birch flag and hold it against the rod, "
            "pointing right, its top 4 mm below the rod tip, for 30 seconds.",
            "Name plate: put a few small dots of wood glue on the back of the birch plate, line its two holes up "
            "with the pilot holes in the front, press it on and tap in the two brass escutcheon pins.",
            "Stick the felt pads under the corners and set the golf ball in the cradle.",
        ],
        sample_text=PLATE_TEXT,
        personalization="Name plate line (PLATE_TEXT): hole number, yardage and date, up to ~44 characters; "
                        "optionally a course name. SEED changes the green's contours.",
        process_notes=(
            "FIX 2026-10-29 (audit 1 #35: 3 green acrylics, dark transparent green is not a stock colour; "
            "Rowmark plate). The 10 contour layers are now ONE material, clear 3 mm cast acrylic UV colour "
            "printed by Pololu (new key acrylic_clear_3_uvgreen): each layer's visible band is printed in its own "
            "shade, a 10-step ramp from dark green to fluorescent lime (hex in each part note), so the stack reads "
            "as the same dark-to-lime green with finer steps. The contours never change, so one $50 UV layout "
            "covers a batch. Maple -> birch (flag). The Rowmark gold/black plate is now an engraved birch plate "
            "(glued + pinned). The optional Danish oil and the optional acrylic cement were removed (no finish or "
            "solvent work by the customer).\n\n"
            "Vendor split: Pololu UV prints and cuts the 10 clear acrylic layers and cuts/engraves the birch flag "
            "and plate (clear acrylic, birch and UV print are all Pololu stock services). Ponoko cuts the solid "
            "walnut box, deck, filler and cradle (Pololu has no walnut). No coloured acrylic is bought at all.\n\n"
            "Loses money at estimated rates; needs a real Ponoko/Pololu quote before repricing (50% would need $309). "
            "PRICE (costing.py rates, batch 10, Ponoko assumed equal to the Pololu rates, $8 hardware/box): "
            "old build about $137 at $119 (margin -16 %). New build about $143 + card fee (UV ink about $5 + $5 "
            "setup share; the walnut box is most of the cost). A 50 % margin would need $309; the price stays $119 (the walnut box cut length at the unverified 6.4 mm rate is about $85). "
            "FLAG for Andrew: $309 would be 2.6x the current $119; get real Ponoko + Pololu quotes, or sell the LITE (bought block, ~63 % margin at $119) as the main SKU.\n\n"
            f"{n_pieces} pieces. Materials: solid walnut 6.4 mm (box, deck, filler, cradle), birch ply 3 mm "
            "(flag and name plate), clear 3 mm cast acrylic UV printed green (10 layers). The green contours are procedural (domain-warped "
            "dome, contourpy, laser-cleaned so every web >= 2 mm, nested, no islands); cup 16 mm through the "
            "top layer (a 3 mm black felt pad sits in it and reads as the hole); pin holes 3.15 mm for 3 mm brass. The Blender post-step in this module tints the "
            "printed layers by layer number and swaps in a dimpled golf ball. A test cut of one acrylic layer and the cradle (ball fit "
            "in the 30 mm ring) is advised." + FULFIL),
    )


# ================================================================== LITE variant
# hole-in-one-lite: the same layered acrylic green, flag and ball seat, on a BOUGHT solid walnut block
# that the trophy shop engraves with the hole-in-one line (replaces the 9-part finger-jointed walnut box,
# the cradle and the plate). 7 green layers instead of 10; the ball sits in a
# 2-ring acrylic "tee box" seat. Laser parts: 10 pieces of UV-printed clear acrylic (FIX 2026-10-29).
LITE_SLUG = "hole-in-one-lite"
LB_W, LB_D, LB_H = 230.0, 130.0, 38.0          # bought walnut block, 9 x 5 x 1-1/2 in
LITE_LAYERS = (1, 2, 4, 5, 7, 8, 9)             # which of the full kit's 10 contours to keep
LITE_MAT = [UV_MAT] * len(LITE_LAYERS)
LITE_SCALE = 0.78
LITE_HW_COST = 2.2     # ESTIMATE: brass rod, black felt dot, 4 felt pads, VHB squares, glue


def _lite_green():
    """The full kit's contour stack, scaled to sit on the block's back-right corner."""
    from shapely import affinity
    layers = green_layers()
    keep = [layers[i] for i in LITE_LAYERS]
    tx, ty = LB_W / 2 - 4.0 - LITE_SCALE * (GX1 - GX0), LB_D / 2 - 4.0 - LITE_SCALE * (GY1 - GY0)
    out = []
    for g in keep:
        g = affinity.translate(g, -GX0, -GY0)
        g = affinity.scale(g, LITE_SCALE, LITE_SCALE, origin=(0, 0))
        out.append(affinity.translate(g, tx, ty))
    return out


@product
def hole_in_one_lite():
    from shapely import affinity
    layers = _lite_green()
    top = layers[-1]
    cup = polylabel(top.buffer(-(CUP_D / 2 + WEB + 1.0)), tolerance=0.2)
    px, py = cup.x, cup.y
    n = len(layers)
    parts = []
    for k, lay in enumerate(layers):
        hole = G.circle(px, py, CUP_D / 2, 64) if k == n - 1 else G.circle(px, py, PIN_HOLE / 2, 24)
        shape = lay.difference(hole)
        band = shape if k == n - 1 else shape.difference(layers[k + 1].buffer(-1.5))
        r, g, b = (int(255 * c ** (1 / 2.2)) for c in green_shade(k / (n - 1)))
        parts.append(Part(f"green_{k + 1:02d}", LITE_MAT[k], shape, photo=band,
                          poses=[flat(0, 0, LB_H + k * A3)],
                          note=f"Green layer {k + 1} of {n}; UV print the photo area (top face) in green "
                               f"#{r:02X}{g:02X}{b:02X}. Peel the bottom film; stack on the flag pin with "
                               "a few dots of CA gel." + (" Cup layer (16 mm hole)." if k == n - 1 else "")))
    # ball seat: two stacked dark-green rings on the left of the block top
    bx, by = -LB_W / 2 + (layers[0].bounds[0] + LB_W / 2) / 2, -6.0
    ring = G.circle(bx, by, 24.0, 96).difference(G.circle(bx, by, 15.0, 96))
    parts.append(Part("ball_seat_ring", UV_MAT, ring, photo=ring,
                      poses=[flat(0, 0, LB_H), flat(0, 0, LB_H + A3)],
                      note="2 rings, glued together and onto the block: the seat for the customer's ball."))
    # flag (UV-printed lime acrylic) on the brass pin
    pin_top = LB_H + PIN_LEN
    fl = Polygon([(0, 0), (0, 22.0), (34.0, 11.0)]).buffer(-0.8, join_style="round").buffer(0.8)
    fl = fl.difference(Polygon([(-1, -1), (0, -1), (0, 24), (-1, 24)]))
    parts.append(Part("flag", UV_MAT, fl, photo=fl,
                      poses=[upright(px + PIN_D / 2, py + A3 / 2, pin_top - 4.0 - 22.0)],
                      note="Pennant; CA-glued along the pin, 4 mm below the top."))
    # bought block, engraved on its front face by the trophy shop
    eng = G.text(PLATE_TEXT, "serif_bold", 6.0, LB_W / 2, LB_H / 2 - 3.0, "center", 0.25, max_w=LB_W - 30.0)
    parts.append(Part("walnut_block_base", "walnut_block_38", G.rect(LB_W, LB_H), engrave=eng,
                      thickness=LB_D, cut=False, poses=[upright(-LB_W / 2, LB_D / 2, 0)],
                      note="BOUGHT solid walnut block 9 x 5 x 1-1/2 in; the trophy shop engraves the front "
                           "face (outline = reference only, not cut)."))
    zc = LB_H + 2 * A3 + math.sqrt(BALL_R ** 2 - 15.0 ** 2)
    comps = [
        Component("flag_pin_brass_rod", "cyl", (PIN_D / 2, PIN_LEN), "brass", [Pose((px, py, LB_H))]),
        Component("cup_liner_black_felt_dot", "cyl", (CUP_D / 2 - 0.5, 2.6), "rubber",
                  [Pose((px, py, LB_H + (n - 1) * A3))]),
        Component("felt_pads", "cyl", (6.0, 1.5), "rubber",
                  [Pose((sx * (LB_W / 2 - 14), sy * (LB_D / 2 - 14), -1.5)) for sx in (-1, 1) for sy in (-1, 1)]),
        Component("golf_ball_customer", "cyl", (BALL_R, 2 * BALL_R), "paper", [Pose((bx, by, zc - BALL_R))]),
    ]
    summary = (f"LITE hole-in-one golf display, {LB_W:.0f} x {LB_D:.0f} mm, {pin_top:.0f} mm tall to the flag "
               f"({LB_W / 25.4:.1f} x {LB_D / 25.4:.1f} x {pin_top / 25.4:.1f} in): a bought solid walnut block "
               f"engraved on the front \"{PLATE_TEXT}\", a {n}-layer topographic green of acrylic contours UV "
               "printed from dark green to fluorescent lime with a 16 mm cup, a brass flag pin with an acrylic pennant, and "
               "a ring seat for the customer's own golf ball.")
    prod = Product(
        LITE_SLUG, "Hole-in-One Golf Display LITE", 119, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=[
            "1 x solid walnut block 9 x 5 x 1-1/2 in (bought blank, front engraved by the trophy shop)",
            "1 x brass round rod 3 mm dia x 100 mm (flag pin)",
            "1 x 15 mm black self-adhesive felt dot (cup liner)",
            "4 x 12 mm self-adhesive felt pads; 4 x 20 mm clear VHB squares (green stack to block)",
            "Clear CA gel, 3 g (layers, ring seat, flag)",
            "Customer supplies: one standard golf ball (42.7 mm)",
        ],
        assembly=[
            "Peel the film off both faces of every acrylic part.",
            f"Push the brass rod through the pin hole of layers 1 to {n - 1}, stacking them in order (each one "
            "is smaller than the one below) with 3-4 dots of CA gel between layers, printed face up. Press the black felt dot onto "
            f"layer {n - 1} round the rod, then add layer {n} (the cup hole) on top.",
            "Stick the VHB squares under layer 1 and press the stack onto the block's back-right corner, 4 mm in "
            "from the back and right edges. Put a drop of CA where the rod meets the block.",
            "Glue the two rings together and onto the left of the block top. Glue the flag along the rod, 4 mm "
            "below the top. Stick the felt pads underneath and set the golf ball in the seat.",
        ],
        sample_text=PLATE_TEXT,
        personalization="Engraved line on the block front (PLATE_TEXT, up to ~44 characters), done by the trophy "
                        "shop; SEED changes the green's contours.",
        process_notes=(
            "FIX 2026-10-29: the three green acrylics are now clear 3 mm acrylic UV printed by Pololu in 7 shades "
            "(one material, one $50 layout per batch); flag and seat rings are printed too. Vendor split: Pololu "
            "prints and cuts all 10 acrylic parts; the trophy shop supplies and engraves the walnut block (no "
            "Ponoko order). LITE variant of hole-in-one for outsourced production (see 09_Ideabook/LITE_VARIANTS.md). Price $119 "
            "as the full version (a guess). Changes: the finger-jointed walnut box, deck, filler and 4-part cradle "
            "(9 walnut 6.4 mm parts, ~$90 of cutting) become ONE bought solid walnut block; the gold/black "
            "plate is replaced by engraving the block front; 7 of the 10 contour layers are kept (scaled to 78%) "
            "(UV-printed shades); the ball cradle is 2 acrylic rings; the flag is cut from the same printed "
            "acrylic. Sheets: clear 3 mm cast acrylic only, UV printed (part sheet). The Blender post-step "
            "(`blender -b --factory-startup --python kit_hole_in_one.py -- --slug hole-in-one-lite --samples 64`) "
            "tints the printed acrylic and swaps in a dimpled ball.\n\n"
            "## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
            "| UV print + cut the 10 clear acrylic parts, pack flat | Pololu |\n"
            "| Supply the walnut block and engrave the front line | Trophy shop (e.g. Abbott Trophies) |\n"
            "| Brass rod, felt, VHB, glue (pre-counted bag) | Hardware supplier |\n"
            "| Assembly (about 20 min) | Customer |\n"
            "| Per-order line to the trophy shop | Andrew, until a web order form sends it |\n"),
    )
    prod._hw_cost = LITE_HW_COST
    return prod
