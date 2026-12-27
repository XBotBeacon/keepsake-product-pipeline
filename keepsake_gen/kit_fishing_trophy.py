"""Advanced flat-pack kit: leaping-bass fishing trophy with a swinging lure.
REBUILT 2026-10-28 (REBUILD_BRIEF): traced Codex line art instead of procedural shapes.

Concept: 09_Ideabook/concepts/round3/15-fishing.png (round3/PROMPT.md concept #15).
Old module: _replaced/kit_fishing_trophy_pre_rebuild.py.

Fish (art/fishing-trophy/bass.png, traced with trace_art.py): a long, arched largemouth bass
leaping head-up-right with a wide-open mouth. The traced drawing is a layered design:
  - the big black shape -> walnut 6.4 body (spiny + soft dorsal, tail, anal fin), its white
    marks (scales, fin rays) are engraved;
  - every black island sitting in a white gap -> a birch 3 mm plate glued on the front
    (belly band, gill cover, upper and lower jaw, pectoral and pelvic fin, eye), its white
    lines engraved. The 2 mm gap round each plate shows the walnut as a dark seam.
Splash (art/fishing-trophy/splash_*.png): three traced crown layers, clear behind the fish,
translucent blue and clear in front, pinned to the fish tail tab with brass dowels and tabbed
into a two-layer walnut base. A walnut rod at the back right carries a birch lure on line.

World: X right, Y back (front faces -Y), Z up, mm. Base bottom at z = 0.

Run inside Blender (after blender_build.py) to tint the blue acrylic, re-render, re-export:
  blender -b --factory-startup --python kit_fishing_trophy.py -- --samples 64
"""
import math
import os
import sys

SLUG = "fishing-trophy"


# ------------------------------------------------------------------ Blender post-step
def _blender_tint():
    import bpy
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import blender_build as BB   # parses --samples / --res after "--"
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    blue = BB.plain("acrylic_blue", (0.05, 0.36, 0.90), rough=0.04, trans=0.88)
    blue.diffuse_color = (0.10, 0.40, 0.90, 1)
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = 0
    for o in objs:
        if o.get("material") == "acrylic_blue_3":
            for slot in o.material_slots:
                if slot.material and slot.material.name.startswith("acrylic_clear"):
                    slot.material = blue
            n += 1
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"TINTED {SLUG}: {n} blue parts, GLB "
          f"{os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_tint()
        raise SystemExit(0)

# ------------------------------------------------------------------ generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
from builders import T, flat, upright  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
from trace_art import art  # noqa: E402

# ------------------------------------------------------------------ materials (sourcing)
# All one Ponoko order: solid walnut 3.2/6.4, birch ply 3, clear + translucent-blue acrylic 3.
MATERIALS.setdefault("acrylic_blue_3", dict(
    t=3.0, label="Cast acrylic, translucent blue 3 mm (Ponoko stock colour)",
    render="acrylic_clear", laser=True))

W6, B3, C3, BL3 = "walnut_6", "birch_3", "acrylic_clear_3", "acrylic_blue_3"
tW6, tB3, tA3 = T(W6), T(B3), T(C3)
SC = SLOT_CLEARANCE

ENGRAVING = "LAKE MEAD BASS CLASSIC — 7.4 LB"

# ------------------------------------------------------------------ key dimensions (mm)
FISH_ART = "fishing-trophy/bass"
FISH_H = 268.0           # traced bass height (Ponoko walnut limit 295 mm)
FISH_CX = -40.0          # bass bbox centre x
FISH_LIFT = 26.0         # lowest tail point this far above the deck top
GAP_CLOSE = 2.6          # closes the ~2 mm white plate gaps for the walnut outline

# base: two walnut 6.4 layers (stepped), centred on the origin
PLINTH = (384.0, 180.0, 46.0)
DECK = (368.0, 164.0, 40.0)
DECK_TOP = 2 * tW6                    # 12.8

# depth stack (y of each layer's BACK face; thickness goes toward -y)
Y_FISH = tW6 / 2                       # fish body occupies [-3.2, 3.2]
Y_PLATE = -Y_FISH                      # birch plates on the fish front
SPLASH_LAYERS = [  # name, art, material, y_back, width, x centre
    ("splash_back", "fishing-trophy/splash_back", BL3, Y_FISH + tA3, 290.0, -36.0),
    ("splash_mid", "fishing-trophy/splash_mid", BL3, -Y_FISH, 264.0, -46.0),
    ("splash_front", "fishing-trophy/splash_front", C3, -Y_FISH - tA3, 244.0, -52.0),
]

# rod (two laminated walnut halves) and lure
ROD_X = 166.0
ROD_W = 14.0
ROD_Y = 46.0             # front face of the rod (back face at ROD_Y + 6.4)
ROD_TOP = 352.0
ARM_TIP_X = 116.0
LINE_HOLE = (122.0, ROD_TOP - 8.0)
LINE_LEN = 46.0


# ------------------------------------------------------------------ helpers
def opening(g, r):
    """Remove features narrower than 2r (keeps the 2 mm minimum web)."""
    return g.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)


def closing(g, r):
    return g.buffer(r, quad_segs=8).buffer(-r, quad_segs=8)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def filled(p):
    return Polygon(p.exterior)


def min_web(g, r=1.0):
    """Drop slivers under 2r and holes too small to cut cleanly."""
    return G.drop_small_holes(opening(g, r), 3.0)


# ------------------------------------------------------------------ THE FISH (traced)
def fish_parts():
    """Classify the traced layered drawing:
    body  = largest black shape; its outline (holes filled) is the walnut body;
    plates = black islands inside the body outline (each sits in a white gap);
    body holes that hold a plate are seats; the rest (scales, rays) are engraved."""
    g = art(FISH_ART, height=FISH_H, cx=0.0, cy=0.0, min_area=0.3)
    ps = sorted(G.polys(g), key=lambda p: -p.area)
    body = ps[0]
    islands = ps[1:]
    # walnut outline: everything, with the ~2 mm white gaps closed and all holes filled
    # (the open mouth is a notch in the outline, not a hole, so it stays open)
    allg = closing(unary_union(ps), GAP_CLOSE)
    outline = filled(largest(allg))
    marks = []
    for r in body.interiors:
        h = Polygon(r)
        if not any(i.representative_point().within(h) for i in islands):
            marks.append(h)
    # plates: top-level islands (not inside another island's hole)
    tops = [i for i in islands if not any(i is not j and i.within(filled(j)) for j in islands)]
    plates, used = [], set()
    for p in tops:
        if p.area < 40:          # stray specks
            continue
        cut = filled(p)
        inner = [q for q in islands if q is not p and q.within(cut)]
        eng = unary_union([Polygon(r) for r in p.interiors])
        if inner:                # eye: birch disc, engraved dark pupil
            eng = unary_union(inner).buffer(0.6)
        plates.append(dict(cut=cut, eng=eng, name=plate_name(cut, used)))
    body_eng = unary_union(marks)
    return dict(outline=outline, body_eng=body_eng, plates=plates)


# plate names for bass.png: reference centroid (mm, bass centred on 0,0 at FISH_H) -> name
PLATE_REFS = [((20, 0), "fish_belly"), ((40, 74), "fish_gill_cover"), ((111, 101), "fish_upper_lip"),
              ((54, -15), "fish_pelvic_fin"), ((60, 45), "fish_throat"), ((-20, -45), "fish_anal_fin"),
              ((22, 26), "fish_pectoral_fin"), ((104, 66), "fish_lower_jaw"), ((89, 87), "fish_mouth"),
              ((103, 52), "fish_chin"), ((16, -19), "fish_belly_line"), ((68, 55), "fish_jaw_hinge"),
              ((43, 99), "fish_cheek"), ((70, 106), "fish_eye")]


def plate_name(cut, used):
    c = cut.centroid
    best = min(PLATE_REFS, key=lambda r: (r[0][0] - c.x) ** 2 + (r[0][1] - c.y) ** 2)[1]
    name, k = best, 2
    while name in used:
        name, k = f"{best}_{k}", k + 1
    used.add(name)
    return name


# ------------------------------------------------------------------ splash
def splash_shape(art_name, width, cx):
    g = art(art_name, width=width, cx=cx, cy=0.0, min_area=2.0)
    g = largest(unary_union(G.polys(g)).buffer(0.01))
    x0, y0, x1, y1 = g.bounds
    g = affinity.translate(g, 0, DECK_TOP - y0)        # flat bottom on the deck
    g = min_web(g, 1.0)
    return largest(g)


# ------------------------------------------------------------------ base
def base_parts(slots_deck, slots_plinth):
    pw, pd, pr = PLINTH
    dw, dd, dr = DECK
    plinth = G.rrect(pw, pd, pr, -pw / 2, -pd / 2, res=16).difference(slots_plinth)
    deck = G.rrect(dw, dd, dr, -dw / 2, -dd / 2, res=16).difference(slots_deck)
    return [
        Part("base_plinth", W6, plinth, poses=[flat(0, 0, 0)],
             note="Bottom layer (the 8 mm step). The fish and rod tabs go through it (flush underneath)."),
        Part("base_deck", W6, deck, poses=[flat(0, 0, tW6)],
             note="Top layer with all the slots. Glue onto the plinth with the fish and rod tabs "
                  "dry-fitted through both so the slots line up."),
    ]


def name_plate():
    """Upright birch sign at the front of the deck, two tabs into deck slots."""
    W, H = 236.0, 24.0
    tab_w, tab_h = 16.0, tW6
    body = G.rrect(W, H, 3.0, -W / 2, 0)
    tabs = unary_union([G.rect(tab_w, tab_h, x - tab_w / 2, -tab_h) for x in (-80.0, 80.0)])
    txt = G.text(ENGRAVING, "serif_bold", 7.0, 0, H / 2 - 3.5, "center", 0.4, W - 20)
    eng = txt
    shape = unary_union([body, tabs])
    y_back = -DECK[1] / 2 + 14.0
    z0 = DECK_TOP
    shape = affinity.translate(shape, 0, z0)
    eng = affinity.translate(eng, 0, z0)
    slots = unary_union([G.rect(tab_w + SC, tB3 + SC, x - (tab_w + SC) / 2, y_back - tB3 - SC / 2)
                         for x in (-80.0, 80.0)])
    p = Part("name_plate", B3, shape, engrave=eng, poses=[upright(0, y_back, 0)],
             note="Engraved plate: its two tabs push into the front deck slots (dab of glue).")
    return p, slots


# ------------------------------------------------------------------ rod + lure
def rod_shape():
    x0, x1 = ROD_X - ROD_W / 2, ROD_X + ROD_W / 2
    post = Polygon([(x0 - 3, DECK_TOP), (x1 + 3, DECK_TOP), (x1, DECK_TOP + 40), (x1, ROD_TOP),
                    (x0, ROD_TOP), (x0, DECK_TOP + 40)])
    tab = G.rect(ROD_W - 2.0, DECK_TOP, x0 + 1.0, 0.0)
    # arm rises slightly toward the tip, rounded knob with the line hole
    arm = Polygon([(x1, ROD_TOP), (x1, ROD_TOP - 11), (ARM_TIP_X + 4, ROD_TOP - 8.5),
                   (ARM_TIP_X + 4, ROD_TOP + 0.5)])
    knob = G.circle(ARM_TIP_X + 3, ROD_TOP - 4.5, 6.0, 32)
    gusset = Polygon([(x0, ROD_TOP - 10), (x0 - 26, ROD_TOP - 10), (x0, ROD_TOP - 40)])
    cap = G.circle(ROD_X, ROD_TOP - 4, ROD_W / 2 + 1.5, 32)
    g = unary_union([post, arm, knob, gusset, cap])
    g = closing(g, 3.0)
    g = unary_union([g, tab])
    hole = G.circle(*LINE_HOLE, 1.2, 20)
    gus_hole = G.circle(x0 - 7, ROD_TOP - 16, 2.6, 24)
    return g.difference(hole).difference(gus_hole), tab


def lure_shape():
    """Small minnow lure hanging nose-up. Local coords: tie loop centre at (0, 0)."""
    def chaikin(pts, n=3):
        for _ in range(n):
            new = []
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                        (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
            pts = new
        return Polygon(pts).buffer(0)
    s = 1.25
    body = chaikin([(0, -5), (6, -10), (8, -22), (6, -36), (2, -44), (0, -46), (-2, -44),
                    (-6, -36), (-7, -22), (-5, -10)], 3)
    tailf = chaikin([(0, -42), (7, -54), (3, -52), (0, -49), (-4, -53), (-6, -55), (0, -42)], 2)
    loop = G.circle(0, 0, 3.4, 24)
    neck = G.rect(3.0, 4.0, -1.5, -6.0)

    def jhook(x, y, d):
        return LineString([(x, y), (x, y - 7), (x + 1.5 * d, y - 10), (x + 4.5 * d, y - 10),
                           (x + 6 * d, y - 8), (x + 6 * d, y - 5.5)]).buffer(1.2, quad_segs=6)
    hooks = unary_union([jhook(4.5, -24, 1.0), jhook(-4.5, -40, -1.0)])
    g = closing(unary_union([body, tailf, loop, neck, hooks]), 0.8)
    g = g.difference(G.circle(0, 0, 1.2, 20))
    eng = unary_union([
        G.circle(0.2, -11.5, 1.6, 20),
        LineString([(-5.5, -16), (0, -18.5), (5.5, -16)]).buffer(0.5),
    ] + [G.line_rect(-6, -22 - 3.6 * k, 6, -25 - 3.6 * k, 0.6) for k in range(5)])
    eng = eng.intersection(body.buffer(-1.0))
    return (affinity.scale(largest(g), s, s, origin=(0, 0)),
            affinity.scale(eng, s, s, origin=(0, 0)))


# ------------------------------------------------------------------ product
@product
def fishing_trophy():
    fish = fish_parts()
    # place: lowest tail point dips 14 mm below the deck top level of the splash band
    x0, y0, x1, y1 = fish["outline"].bounds

    def place(g):
        return affinity.translate(g, FISH_CX - (x0 + x1) / 2, DECK_TOP + FISH_LIFT - y0)
    outline = place(fish["outline"])
    body_eng = place(fish["body_eng"])
    plates = [dict(cut=place(p["cut"]), eng=place(p["eng"]), name=p["name"]) for p in fish["plates"]]
    fb = outline.bounds

    # fish tab: under the lowest tail point, down through deck and plinth
    low = min(outline.exterior.coords, key=lambda c: c[1])
    tab_x0 = low[0] - 16.0
    tab = G.rect(32.0, low[1] - 0.0 + 8.0, tab_x0, 0.0)
    fish_body = closing(unary_union([outline, tab]), 3.0)

    # splash layers
    splash = []
    for name, art_name, mat, yb, w, cx in SPLASH_LAYERS:
        shp = splash_shape(art_name, w, cx)
        sx0, _, sx1, _ = shp.bounds
        tabs_x = (sx0 + 30.0, sx1 - 30.0)
        tabs = unary_union([G.rect(16.0, tW6, x - 8.0, DECK_TOP - tW6) for x in tabs_x])
        shp = unary_union([shp, tabs])
        splash.append([name, mat, yb, shp, tabs_x])

    # brass pins through the splash band + fish tab
    pz = DECK_TOP + 7.0
    pin_xs = [tab_x0 + 16.0]
    sx0 = max(s[3].bounds[0] for s in splash) + 14
    sx1 = min(s[3].bounds[2] for s in splash) - 14
    for x in (sx0, (sx0 + pin_xs[0]) / 2, sx1):
        if abs(x - pin_xs[0]) > 20:
            pin_xs.append(x)
    holes = unary_union([G.circle(x, pz, 1.525, 24) for x in pin_xs])
    pins = []
    for x in pin_xs:
        ys = [(s[2], s[2] - tA3) for s in splash if s[3].buffer(-3.0).contains(Point(x, pz))]
        if fish_body.buffer(-3.0).contains(Point(x, pz)):
            ys.append((Y_FISH, -Y_FISH))
        pins.append((x, max(a for a, b in ys), min(b for a, b in ys)))

    parts = []
    parts.append(Part("fish_body", W6, fish_body.difference(holes),
                      engrave=body_eng.intersection(fish_body.buffer(-0.5)),
                      poses=[upright(0, Y_FISH, 0)],
                      note="Walnut body with engraved scales and fin rays. The bare (unscaled) patches "
                           "are the seats for the birch plates. The tab under the tail goes through "
                           "the deck and plinth."))
    front_splash = unary_union([sp[3] for sp in splash if sp[2] < 0]).buffer(0.8)
    for i, p in enumerate(sorted(plates, key=lambda p: -p["cut"].area)):
        cut = largest(min_web(p["cut"].difference(front_splash), 1.0))
        nm = p["name"]
        if nm == "fish_belly":       # concept: fine dark spotting along the pale belly
            bx0, bz0, bx1, bz1 = cut.bounds
            dots, k, z = [], 0, bz0
            while z < bz1:
                x = bx0 + (k % 2) * 3.6
                while x < bx1:
                    dots.append(G.circle(x, z, 1.1, 12))
                    x += 7.2
                z += 5.6
                k += 1
            p["eng"] = unary_union([p["eng"], unary_union(dots).intersection(cut.buffer(-3.0))])
        eng = p["eng"].intersection(cut.buffer(-0.6))
        parts.append(Part(nm, B3, cut, engrave=eng if not eng.is_empty else None,
                          poses=[upright(0, Y_PLATE, 0)],
                          note="Birch plate: glue on the walnut body in its bare seat (the 2 mm dark "
                               "seam all round shows where)."))
    for name, mat, yb, shp, tabs_x in splash:
        shp = shp.difference(holes)
        eng = None
        if False:   # frosted edge line dropped in the cost pass (raster $)
            inner = shp.difference(box(-400, -10, 400, DECK_TOP + 3))
            eng = G.ring(inner.buffer(-2.0), inner.buffer(-3.2))
            eng = unary_union([p for p in G.polys(eng) if p.area > 4]).intersection(shp.buffer(-1.0))
        parts.append(Part(name, mat, shp, engrave=eng, poses=[upright(0, yb, 0)],
                          note="Splash layer, two tabs into the deck; frosted edge line on the clear layers."
                          if eng is not None else "Translucent blue splash layer, two tabs into the deck."))

    rod, rod_tab_xz = rod_shape()
    parts.append(Part("rod", W6, rod, poses=[upright(0, ROD_Y + tW6, 0)],
                      note="One walnut 6.4 mm piece; the tab goes through the deck and plinth."))
    lure, lure_eng = lure_shape()
    lz = LINE_HOLE[1] - 1.2 - LINE_LEN - 3.4 * 1.25
    lure_rot = -20.0
    parts.append(Part("lure", B3, lure, engrave=lure_eng,
                      poses=[Pose((LINE_HOLE[0], ROD_Y + tW6 / 2, lz), (90, 0, lure_rot))],
                      note="Hangs on the fishing line from the rod tip; swings freely."))

    plate, plate_slots = name_plate()
    parts.append(plate)

    # base slots (xy footprints of the tabs, with clearance)
    def foot(xz, y_back, t):
        a, _, b, _ = xz.bounds
        return G.rect(b - a + SC, t + SC, a - SC / 2, y_back - t - SC / 2)
    fish_slot = foot(tab, Y_FISH, tW6)
    rod_slot = foot(rod_tab_xz, ROD_Y + tW6, tW6)
    s_slots = [G.rect(16.0 + SC, tA3 + SC, x - (16.0 + SC) / 2, yb - tA3 - SC / 2)
               for name, mat, yb, shp, tabs_x in splash for x in tabs_x]
    parts += base_parts(unary_union([fish_slot, rod_slot, plate_slots] + s_slots),
                        unary_union([fish_slot, rod_slot]))

    comps = [
        Component("brass_dowel_pin", "cyl", (1.5, 16.0), "brass",
                  [Pose((x, (yt + yb2) / 2, pz), (90, 0, 0)) for x, yt, yb2 in pins]),
        Component("fishing_line", "cyl", (0.3, LINE_LEN + 2.0), "brushed_alu",
                  [Pose((LINE_HOLE[0], ROD_Y + tW6 / 2, lz + 3.4 * 1.25 + 0.6), (0, 0, 0))]),
    ]

    top_z = max(fish_body.bounds[3], ROD_TOP + 2)
    pw, pd, _ = PLINTH
    n_pl = sum(1 for p in parts if p.material == B3 and p.name.startswith("fish_"))
    summary = (f"Leaping-bass fishing trophy, {pw:.0f} x {pd:.0f} mm footprint, {top_z:.0f} mm tall "
               f"({pw / 25.4:.1f} x {pd / 25.4:.1f} x {top_z / 25.4:.1f} in). A {fb[3] - fb[1]:.0f} mm "
               f"largemouth bass in solid walnut with engraved scales and fin rays and {n_pl} layered birch "
               f"plates (belly, gill cover, open jaws, fins, eye) leaps from a three-layer translucent-blue and "
               f"clear acrylic splash on a stepped walnut base. A walnut rod holds a birch "
               f"lure on fishing line that swings. Front plate: {ENGRAVING}.")
    fulfil = """

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave all laser parts (solid walnut 6.4, birch ply 3, clear acrylic 3, translucent blue acrylic 3) | Ponoko (one order) | Everything comes off the laser finished: no stain, paint, sanding or gluing. Leave the masking film on the acrylic. |
| Pack the sheets / loose parts with the printed assembly card | Ponoko (or Andrew, see below) | Small birch plates and the lure in a zip bag. |
| Hardware bag: brass dowel pins 3 x 16 mm, 1 m clear monofilament, 4 felt bumpers, 10 ml wood glue | Hardware supplier (McMaster-Carr / Amazon) drop-ships | All catalogue items in standard sizes. |
| Glue the base and the birch plates; pin the splash sandwich; tie the lure | Customer | Wood glue, about 1.5 h including clamp time. Scissors only. |
| Personalise the plate text, re-run the generator, send files | Andrew | ~5 min per order (edit ENGRAVING, `python run_kits.py fishing-trophy`, upload SVGs). |

**Still needs Andrew's hands:** (1) the per-order text edit + file upload, and (2) pairing the hardware bag with the Ponoko box.
Ideas to remove them: (1) a website form that writes the plate text into the generator and sends the SVGs; (2) ship a pre-packed hardware bag to Ponoko in bulk, or use a kitting service.
"""
    return Product(
        SLUG, "Fishing Trophy (Leaping Bass)", PRICE, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=[
            f"{len(pins)} x brass dowel pin, 3 mm dia x 16 mm (ISO 2338), press-fit through the splash "
            "layers and the fish tail tab",
            "1 m clear nylon monofilament fishing line, 0.35-0.4 mm (10-12 lb test); about 15 cm is used",
            "Wood glue (Titebond II), about 10 ml",
            "4 x 10 mm self-adhesive felt bumpers under the base",
        ],
        assembly=[
            "Peel the masking film off the three acrylic splash layers.",
            "Base: glue the walnut deck onto the plinth, edges evenly stepped all round. Before the glue "
            "sets, push the fish tab and the rod tab dry through the deck slots into the plinth slots so the "
            "slots line up, then pull them out. Weigh the base down flat for 1 hour.",
            "Fish: each birch plate has a bare (unscaled) seat on the walnut body with the same outline. "
            "Glue the plates on one at a time, largest first (belly band, gill cover, jaws, fins, eye), "
            "leaving the narrow dark seam even all round. Weigh down for 30 minutes.",
            "Splash sandwich: lay the clear back splash flat, put the fish body on it (face up), then the "
            "blue splash and the front clear splash, lining up the pin holes. Press a brass dowel pin "
            "through each hole (a few taps with a spoon handle).",
            "Stand the sandwich up and lower it into the base: the splash tabs drop into the deck slots and "
            "the fish tab goes down through the plinth. Press until every layer sits on the deck.",
            "Push the rod tab into its slot at the back right until the shoulders sit on the deck.",
            "Lure: thread the fishing line through the hole in the rod tip, tie it off with two knots, tie "
            "the lure's nose loop about 4 cm below the tip so it hangs in front of the open mouth. Trim.",
            "Push the engraved name plate's two tabs into the front deck slots (a dab of glue). Stick the "
            "felt bumpers under the base.",
        ],
        sample_text=ENGRAVING,
        personalization="Name plate: event, angler and weight (one line, up to ~34 characters). Species: "
                        "trace another layered fish drawing to art/fishing-trophy/<name>.png and set FISH_ART.",
        process_notes=PROCESS_NOTES + fulfil,
    )


PRICE = 379   # was $129 (costing.py: $286 unit, -122%); see PROCESS_NOTES
PROCESS_NOTES = (
    "REBUILT 2026-10-28 from traced Codex line art (art/fishing-trophy/: bass.png, splash_back/mid/front.png "
    "-> trace_art.py). The bass is a long arched body leaping head-up with a wide-open mouth; the drawing's "
    "white gaps split it into a walnut body (scales + fin rays engraved) and 14 birch plates (belly with "
    "spotting, gill cover with lines, upper lip, lower jaw, mouth, chin, throat, jaw hinge, cheek, pectoral / "
    "pelvic / anal fins with engraved rays, eye with engraved pupil). The 2 mm seam round each plate shows "
    "the walnut as a dark outline, like the concept's layered head. Splash: 3 traced crown layers with "
    "curling crests and drop holes (blue behind the fish, blue and clear in front). "
    "Vendor split: ONE Ponoko order: solid walnut 6.4 (body, rod, base; Pololu has no walnut; largest part "
    "the base plinth 384 x 180 mm, inside Ponoko's 295 x 508 mm walnut limit; fish 276 x 301 mm also fits), "
    "birch ply 3 (plates, lure, name plate), clear acrylic 3 and translucent blue acrylic 3 (a Ponoko stock "
    "colour; 2 acrylic colours). The gold-mirror eye is gone (engraved birch eye instead), so no second "
    "vendor and no tiny mirror part. Pololu could cut only the birch and clear parts, so it isn't used. "
    "PRICE: costing.py rates (batch 10; unverified $0.15-0.25/in cut + $1/sq in raster, Ponoko assumed "
    "equal) give about $168 of fabrication + $7 hardware/box + card fee. Cost pass already done: the 3 "
    "walnut base rings became a 2-layer stepped base, the 2-piece rod is one 6.4 mm piece, the frosted edge "
    "lines on the acrylic and the plate border were dropped (raster $), the spacer layer was removed. "
    "At $129 the margin is -39%; 50% needs $379 (Andrew's call; the largest remaining items are the "
    "engraved scales/rays on the body, about $31, and the walnut base, about $41). Get a real Ponoko quote. "
    "Test-cut: the splash drop holes and crest tips (blue), the 3.05 mm pin holes for 3 mm dowels, and "
    "two of the small birch plates (cheek, jaw hinge, ~15 mm) for clean edges."
)
