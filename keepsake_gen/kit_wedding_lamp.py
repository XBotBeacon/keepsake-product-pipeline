"""Kit: wedding first-dance silhouette lamp (concept round7 #56, `56-wedding-lamp.png`).

REBUILT 2026-10-28 (audit 2: fidelity 2/5, "rich layered art became sparse blobs").
The scene art is now TRACED LINE ART (trace_art.py) drawn by Codex from the concept,
not procedural circles: art/wedding-lamp/{tree,couple,shore,mountains}.png.
Old module: _replaced/kit_wedding_lamp_pre_rebuild.py.

A round layered lightbox (220 mm disc) standing in a laminated walnut base, with an
engraved birch name rail in front. Stack, front to back (every disc shares one outline:
a 220 mm circle with a flat chord at the bottom so it stands on the base):

  L1 front: rim + tree of hearts   walnut 3.2  dense canopy of heart-shaped light holes,
                                               hanging hearts, grassy bank (2 tabs into the base)
     5 mm brass spacer tubes on the 4 screws (the open seams glow, as in the concept)
  L2 the couple                    walnut 3.2  first-dance silhouette on a grassy bank  <- swappable
  L3 shore + mountains             birch 3     split-rail fence, bushes, mountain ridges (lake = open band)
  L4 sky / diffuser                white acrylic 3 (glows warm from the LED behind)
  LED chamber ring                 walnut 6.4  warm-white 5 mm COB USB strip round the inside
  back disc                        birch 3     2 tabs into the base, USB slot

  base: 1 x walnut 6.4 slotted, on bumper feet; name rail: birch 6 with 2 tabs.

World axes: X right, -Y toward the viewer, Z up, base on z = 0.
Disc parts use local coords with the bottom chord on y = 0 and the disc centre at (CX, CY).

Swapping the couple: `couple_art()` is the only place the dancers come from.
Pass `trace_path=` a GeoJSON polygon (any units, y-up) traced from the couple's own
first-dance photo; it is cleaned, scaled to the same height and dropped on the bank.
"""
import json
import math

from shapely import affinity
from shapely.geometry import MultiPolygon, Polygon, box, shape as read_shape
from shapely.ops import unary_union

import geom as G
from geom import polys
from builders import upright
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product
from trace_art import art

WAL6, WAL3, BIR3, BIR6, SKY = "walnut_6", "walnut_3", "birch_3", "birch_6", "acrylic_white_3"


def T(m):
    return MATERIALS[m]["t"]


# ---------------------------------------------------------------- dimensions (mm)
R = 110.0                   # disc radius (220 mm = 8.7 in)
CHORD = 7.0                 # flat cut off the bottom so the stack stands on the base
CX, CY = R, R - CHORD       # disc centre in part-local coords
WIN_R = 96.0                # window in the front layer (14 mm visible walnut rim)
ART_R = 99.5                # scene art of the back layers runs 3.5 mm past the window (hidden)
RING_IN = 99.0              # inner radius of the LED chamber ring
BOLT_R, BOLT_D = 103.5, 4.5  # M4 clearance holes on this radius (hidden behind the rim)
BOLT_ANG = (40, 140, 215, 325)
SPACE = 5.0                 # brass spacer tubes between the scene layers
TAB_W, TAB_X, TAB_DEPTH = 20.0, 34.0, 6.0    # base tabs on the front layer / back disc
BASE_L, BASE_D, BASE_N = 250.0, 80.0, 1
RAIL_WB, RAIL_WT, RAIL_H, RAIL_GAP = 186.0, 172.0, 30.0, 4.0
GAP = 0.05                  # render-only gap between touching parts (no z-fighting)
ENGRAVE_TEXT = "JAMES & SOFIA — 09.20.2026"
SHEET = (305.0, 508.0)
WEB = 1.05                  # opening radius: removes every neck under ~2.1 mm


def disc_outline():
    return G.circle(CX, CY, R, 256).intersection(box(-1, 0, 2 * R + 1, 2 * R + 1))


DISC = disc_outline()
WINDOW = G.circle(CX, CY, WIN_R, 256)
ART = G.circle(CX, CY, ART_R, 256)


def bolt_holes():
    return unary_union([G.circle(CX + BOLT_R * math.cos(math.radians(a)),
                                 CY + BOLT_R * math.sin(math.radians(a)), BOLT_D / 2, 32)
                        for a in BOLT_ANG])


def base_tabs():
    return unary_union([box(CX + s * TAB_X - TAB_W / 2, -TAB_DEPTH, CX + s * TAB_X + TAB_W / 2, 0.5)
                        for s in (-1, 1)])


# ================================================================ layer cleanup
def clean(g, min_hole=4.0):
    """Laser-safe: close white gaps under ~2 mm, open black necks under ~2.1 mm."""
    g = g.buffer(0)
    g = g.buffer(0.9, quad_segs=6).buffer(-0.9, quad_segs=6)     # closing: gaps < 1.8 mm filled
    g = g.buffer(-WEB, quad_segs=6).buffer(WEB, quad_segs=6)     # opening: webs >= 2.1 mm
    return G.drop_small_holes(g, min_hole)


def solid_layer(art_geom, rim_r=ART_R, tabs=False):
    """Layer art (disc coords) -> one laser-safe connected polygon held by its border."""
    border = DISC.difference(G.circle(CX, CY, rim_r, 256))
    g = unary_union([border, art_geom.intersection(G.circle(CX, CY, rim_r + 1, 256))])
    g = clean(g).intersection(DISC)
    if tabs:
        g = unary_union([g, base_tabs()])
    g = g.difference(bolt_holes())
    bits = sorted(polys(g), key=lambda p: -p.area)
    dropped = [p for p in bits[1:]]
    if dropped:
        big = [p for p in dropped if p.area > 12]
        assert not big, ("layer art must stay connected to the border; islands at "
                         + ", ".join(f"({p.centroid.x:.0f},{p.centroid.y:.0f}) {p.area:.0f}mm2" for p in big))
    return bits[0]


# ================================================================ the scene layers (traced art)
def layer_tree():
    """L1 (walnut): rim + tree of hearts. tree.png is drawn inside a ring whose outer edge
    is the disc edge; the drawn ring is replaced by the exact rim."""
    a = art("wedding-lamp/tree", width=2 * R, cx=CX, cy=CY)
    # the drawing's grassy bank is tall; drop its middle/right part so the couple's feet show
    cut = box(CX - TREE_GROUND_X, -10, 2 * R + 10, CY - 52.0)
    a = unary_union([a.difference(cut), affinity.translate(a.intersection(cut), 0, -TREE_GROUND_DROP)])
    inner = a.intersection(G.circle(CX, CY, WIN_R + 2.0, 256))
    return solid_layer(inner, rim_r=WIN_R, tabs=True)


TREE_GROUND_X, TREE_GROUND_DROP = 42.0, 14.0


# couple placement: centre x, feet line, couple height (groom's head)
COUPLE_CX, COUPLE_FEET, COUPLE_H = CX + 20.0, CY - 83.0, 68.0
GROUND_TOP = CY - 80.0


def couple_art(trace_path=None):
    if trace_path:
        with open(trace_path, encoding="utf-8") as f:
            gj = json.load(f)
        gj = gj.get("geometry", gj) if gj.get("type") == "Feature" else gj
        if gj.get("type") == "FeatureCollection":
            gj = gj["features"][0]["geometry"]
        sil = read_shape(gj).buffer(0)
        if isinstance(sil, MultiPolygon):
            sil = max(sil.geoms, key=lambda p: p.area)
        x0, y0, x1, y1 = sil.bounds
        s = COUPLE_H / (y1 - y0)
        sil = affinity.scale(sil, s, s, origin=(0, 0))
        x0, y0, x1, y1 = sil.bounds
        return affinity.translate(sil, COUPLE_CX - (x0 + x1) / 2, COUPLE_FEET - y0)
    a = art("wedding-lamp/couple", height=COUPLE_ART_H)
    x0, y0, x1, y1 = a.bounds
    a = a.buffer(0.35, quad_segs=6)        # thicken arms/hands slightly so every web stays >= 2 mm
    return affinity.translate(a, COUPLE_CX - (x0 + x1) / 2, COUPLE_FEET - COUPLE_GROUND_MM - y0)


COUPLE_ART_H = 82.0         # whole couple.png drawing (couple + its ground strip) height
COUPLE_GROUND_MM = 6.0      # how far the drawing's feet sit above its bottom edge


def layer_couple(trace_path=None):
    """L2 (walnut): the dancing couple on a grassy bank that spans the window."""
    bank = box(0, -5, 2 * R, GROUND_TOP - 2.0)
    bank = unary_union([bank] + [G.circle(x, GROUND_TOP - 2.5, r, 24)
                                 for x, r in ((30, 4), (48, 3.2), (170, 3.6), (186, 4.2), (200, 3))])
    return solid_layer(unary_union([bank, couple_art(trace_path)]))


SHORE_W, SHORE_H, SHORE_BOT = 2 * ART_R, 44.0, CY - 89.0


def shore_art():
    a = art("wedding-lamp/shore", width=SHORE_W)
    x0, y0, x1, y1 = a.bounds
    return affinity.translate(a, CX - (x0 + x1) / 2, SHORE_BOT - y0)


MTN_W, MTN_BOT = 2 * ART_R, CY - 43.0


def mountain_art():
    a = art("wedding-lamp/mountains", width=MTN_W)
    x0, y0, x1, y1 = a.bounds
    return affinity.translate(a, CX - (x0 + x1) / 2, MTN_BOT - y0)


def layer_shore_mountains():
    """L3 (birch): split-rail fence and bushes on the near shore, misty mountain ridges behind;
    the open band between them is the lake (glows from the white sky behind)."""
    return solid_layer(unary_union([shore_art(), mountain_art(), box(0, -5, 2 * R, SHORE_BOT + 2)]))


def layer_sky():
    """L4 (white acrylic): the glowing sky and lake; it also diffuses the LED."""
    return DISC.difference(bolt_holes())


def chamber_ring():
    return DISC.difference(G.circle(CX, CY, RING_IN, 256)).difference(bolt_holes())


def back_disc():
    usb = G.rrect(14, 7, 3.0, CX - 7, 12.0)
    return unary_union([DISC, base_tabs()]).difference(bolt_holes()).difference(usb)


def rail_shape():
    trap = Polygon([(0, 0), (RAIL_WB, 0), (RAIL_WB - (RAIL_WB - RAIL_WT) / 2, RAIL_H),
                    ((RAIL_WB - RAIL_WT) / 2, RAIL_H)])
    trap = trap.buffer(-1.5, join_style="mitre").buffer(1.5, quad_segs=6)
    tabs = unary_union([box(RAIL_WB / 2 + s * 66 - TAB_W / 2, -TAB_DEPTH, RAIL_WB / 2 + s * 66 + TAB_W / 2, 0.5)
                        for s in (-1, 1)])
    return unary_union([trap, tabs])


def rail_engraving(text):
    return G.text(text, "serif", 6.4, RAIL_WB / 2, RAIL_H / 2 - 3.2, "center", tracking=0.5,
                  max_w=RAIL_WT - 16)


def check_sheet(parts):
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        w, h = sorted((x1 - x0, y1 - y0))
        assert w <= SHEET[0] - 10 and h <= SHEET[1] - 10, f"{p.name} {w:.0f} x {h:.0f} mm exceeds the sheet"


# ================================================================ product
FULFILMENT_TOUCH = (
    "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut the walnut parts (front tree layer, couple, LED ring, base), pack flat | "
    "Ponoko | Solid walnut 3.2 / 6.4 mm; no engraving on these parts, all come off the laser finished |\n"
    "| Cut the birch shore/mountain layer, birch back disc, white acrylic sky; cut + engrave the birch name rail; pack flat | "
    "Pololu (Las Vegas) | Only the rail changes per order |\n"
    "| COB LED strip with USB switch, 4 x M4 x 40 brass screws + cap nuts, 12 brass spacer tubes | "
    "Hardware supplier (catalog) | Standard catalog items in a pre-counted bag |\n"
    "| Assembly (about 20 min, no glue) | Customer | Printed assembly card / QR video |\n"
    "| Per-order text: edit the names/date, run `python run_kits.py wedding-lamp`, proof, send the rail SVG | "
    "Andrew | Remove it with the shared order form that fills `wedding_lamp(names=...)` and emails the rail SVG "
    "+ proof to Pololu; Andrew only says yes/no on the proof. The 7 scene/frame parts are cut in batches ahead |\n"
    "| Optional: trace the couple's own first-dance photo (upsell) | Andrew (real labour today) | "
    "Remove it with the rembg + trace_art.py pipeline that writes the GeoJSON for `trace_path`; Andrew approves |\n"
    "| Combining the two vendors' sheets + the hardware bag into one box | Andrew (today) | Remove it: have Ponoko "
    "ship the walnut to Pololu, which packs the kit with the hardware bag |\n"
    "| First article / test cut (tab fit in the base slots, screw length vs the real stack, glow through the "
    "white acrylic) | Andrew (once) | Fold into the single batched test-cut order for all kits |\n\n"
    "No stain or paint. Optional finish (customer): one wipe of Danish oil or paste wax on the walnut.")


@product
def wedding_lamp(names=ENGRAVE_TEXT, trace_path=None):
    x0 = -CX                      # world x of the disc parts' local origin
    zb = BASE_N * T(WAL6)         # base top
    # (name, material, gap after it)
    stack = [("layer_1_tree_of_hearts", WAL3, SPACE), ("layer_2_couple", WAL3, SPACE),
             ("layer_3_shore_mountains", BIR3, SPACE),
             ("layer_4_sky_diffuser", SKY, GAP), ("led_chamber_ring", WAL6, GAP), ("back_disc", BIR3, 0)]
    depth = sum(T(m) + g for _, m, g in stack)
    y_front = -depth / 2
    geo = {"layer_1_tree_of_hearts": layer_tree(), "layer_2_couple": layer_couple(trace_path),
           "layer_3_shore_mountains": layer_shore_mountains(),
           "layer_4_sky_diffuser": layer_sky(), "led_chamber_ring": chamber_ring(), "back_disc": back_disc()}
    notes = {"layer_1_tree_of_hearts": "Front layer and visible rim; heart holes glow; tabs into the front base slots",
             "layer_2_couple": "Couple silhouette (traced art); swap for the couple's own traced photo (trace_path)",
             "layer_3_shore_mountains": "Fence and bushes on the near shore, mountains behind; the open band is the lake",
             "layer_4_sky_diffuser": "Peel film; glows warm and evens out the LED",
             "led_chamber_ring": "COB LED strip runs round the inside face",
             "back_disc": "USB cable leaves through the slot; tabs into the rear base slots"}
    parts, ys = [], {}
    y = y_front
    for name, mat, g in stack:
        t = T(mat)
        ys[name] = (y, y + t)
        parts.append(Part(name, mat, geo[name], note=notes[name], poses=[upright(x0, y + t, zb)]))
        y += t + g
    front_y0 = ys["layer_1_tree_of_hearts"][0]
    back_y0, back_y1 = ys["back_disc"]

    # ---- name rail (birch 6) standing in front of the disc
    rail_back = front_y0 - RAIL_GAP
    rail_front = rail_back - T(BIR6)
    parts.append(Part("name_rail", BIR6, rail_shape(), engrave=rail_engraving(names),
                      poses=[upright(-RAIL_WB / 2, rail_back, zb)],
                      note="Engraved face toward the viewer; tabs into the front-most base slots"))

    # ---- laminated base: bottom layer solid, top layer slotted
    by0 = rail_front - 11.0
    bx0 = -BASE_L / 2
    sc = SLOT_CLEARANCE
    slots = []
    for (ya, yb) in (ys["layer_1_tree_of_hearts"], (back_y0, back_y1)):
        for s in (-1, 1):
            slots.append(box(s * TAB_X - TAB_W / 2 - sc / 2 - bx0, ya - sc / 2 - by0,
                             s * TAB_X + TAB_W / 2 + sc / 2 - bx0, yb + sc / 2 - by0))
    for s in (-1, 1):
        slots.append(box(s * 66 - TAB_W / 2 - sc / 2 - bx0, rail_front - sc / 2 - by0,
                         s * 66 + TAB_W / 2 + sc / 2 - bx0, rail_back + sc / 2 - by0))
    base_solid = G.rrect(BASE_L, BASE_D, 12.0)
    assert by0 + BASE_D > back_y1 + 8, f"base too shallow for the stack ({by0 + BASE_D:.1f} vs {back_y1:.1f})"
    parts.append(Part("base", WAL6, base_solid.difference(unary_union(slots)), poses=[Pose((bx0, by0, 0.0))],
                      note="Slotted walnut base; the tabs of the lamp and the rail drop into the slots"))
    check_sheet(parts)

    # ---- bought-in hardware (3D only)
    comps = []
    heads, nuts, tubes = [], [], []
    for a in BOLT_ANG:
        bx = x0 + CX + BOLT_R * math.cos(math.radians(a))
        bz = zb + CY + BOLT_R * math.sin(math.radians(a))
        heads.append(Pose((bx, front_y0, bz), (90, 0, 0)))
        nuts.append(Pose((bx, back_y1, bz), (-90, 0, 0)))
        for name in ("layer_1_tree_of_hearts", "layer_2_couple", "layer_3_shore_mountains"):
            tubes.append(Pose((bx, ys[name][1] + SPACE, bz), (90, 0, 0)))
    comps.append(Component("m4_brass_button_heads", "cyl", (3.8, 2.2), "brass", heads))
    comps.append(Component("m4_brass_cap_nuts", "cyl", (3.6, 6.5), "brass", nuts))
    comps.append(Component("brass_spacer_tubes", "cyl", (3.0, SPACE - 0.1), "brass", tubes))
    led_y = sum(ys["led_chamber_ring"]) / 2
    comps.append(Component("led_strip", "torus", (RING_IN - 0.8, 0.8), "cream",
                           [Pose((0, led_y, zb + CY), (90, 0, 0))]))
    comps.append(Component("usb_cable", "cyl", (1.8, 80), "rubber", [Pose((0, back_y1, zb + 15.5), (-90, 0, 0))]))
    comps.append(Component("usb_plug", "box", (12, 22, 5), "black_metal", [Pose((-6, back_y1 + 80, zb + 13.0))]))

    W_all, D_all, H_all = BASE_L, BASE_D, zb + 2 * R - CHORD
    size_in = f"{W_all / 25.4:.1f} x {D_all / 25.4:.1f} x {H_all / 25.4:.1f} in"
    return Product(
        "wedding-lamp", "Wedding First-Dance Silhouette Lamp", PRICE, "wedding",
        f"Round layered LED lamp, {W_all:.0f} x {D_all:.0f} x {H_all:.0f} mm overall (W x D x H, {size_in}). "
        f"A {2 * R:.0f} mm walnut-rimmed disc ({depth:.0f} mm deep) holds four cut scene layers spaced apart on "
        f"brass tubes: a walnut tree of hearts with a dense canopy of glowing heart cut-outs, the couple's first "
        f"dance in walnut, a birch fence on the lake shore and birch mountains, in front of a white acrylic sky. "
        f"A warm-white COB LED strip in a walnut rear chamber lights it from behind. It stands in a laminated "
        f"walnut base with a birch rail engraved \"{names}\".",
        parts, components=comps, priority=1, camera="front_3q", stand="table",
        hardware=[
            "1 x warm-white (2700-3000 K) 5 V USB COB LED strip, 5 mm wide, adhesive-backed, 0.65 m "
            "(one loop round a 198 mm ring), with 1.5 m USB cable and inline on/off switch",
            "4 x M4 x 40 mm button-head screws, brass (or brass-plated)",
            "4 x M4 brass cap (acorn) nuts",
            "12 x brass spacer tubes / unthreaded spacers, 6 mm OD x 5 mm, for M4",
            "4 x self-adhesive clear bumper feet, 10 mm",
        ],
        assembly=[
            "Peel the protective film off both sides of the white acrylic sky. Handle it by its edges.",
            "Stick the 4 bumper feet under the corners of the walnut base (slots go right through it).",
            "Lay the front layer (walnut rim with the tree of hearts) face down on a towel and push the 4 brass "
            "screws through its 4 holes from the front.",
            "On each screw, slide one brass spacer tube, then the couple layer (walnut). Repeat: 4 tubes, the "
            "fence-and-mountains layer (birch); 4 tubes, then the white acrylic sky. Keep every flat edge at the "
            "bottom.",
            "Put the walnut LED ring on next. Stick the COB LED strip round its inside face, lit side pointing to "
            "the middle, starting and ending at the bottom centre.",
            "Feed the USB plug out through the slot in the back disc, put the back disc on the screws and spin "
            "the 4 brass cap nuts on finger-tight. They come off again if the strip ever needs replacing.",
            "Stand the lamp in the base: the tabs of the front layer and back disc drop into the middle slots. "
            "Push the engraved name rail into the front slots, writing facing out.",
            "Plug in, switch on, dim the lights.",
        ],
        sample_text=names,
        personalization="Names and wedding date on the name rail (up to ~30 characters). Optional upsell: "
                        "the couple's own first-dance photo traced into layer 2 (couple_art trace_path)",
        process_notes=PROCESS_NOTES + FULFILMENT_TOUCH,
    )


PRICE = 259
PROCESS_NOTES = (
    "Price $259 (was $149). The old $149 build cost ~$355 at the costing.py rates (10 walnut rings, "
    "-138% margin). The rebuild cuts material first: no spacer/rim rings (brass spacer tubes instead), the "
    "front frame and tree are one part, fence + mountains share one birch layer, a single-layer base, a birch back disc. "
    "costing.py now estimates ~$129 per unit incl. ~$14 hardware/box, ~50% margin at $259. That is above "
    "Etsy layered night-lights ($45-95): Andrew to decide; a 200 mm version would save ~$9. "
    "Scene art is traced line art (art/wedding-lamp/{tree,couple,shore,mountains}.png drawn by Codex from "
    "the concept, traced with trace_art.py). Every scene layer is one connected piece held by its hidden "
    "border behind the rim; the open 5 mm seams between layers glow at the edge as in the concept. "
    "Vendor split: Ponoko cuts the walnut (front tree layer, couple, LED ring, base): Pololu has "
    "no hardwood. Pololu cuts the birch shore/mountain layer, the birch back disc, the white acrylic sky and the engraved birch "
    "name rail (the only per-order part), so personalisation stays local and fast. "
    "Sheets: walnut 3.2 x 1 (2 discs), walnut 6.4 x 1 (ring + base), birch 3 x 1 (2 discs), white acrylic 3 x 1, "
    "birch 6 offcut (rail). "
    "Needs a test cut: tab fit in the base slots, screw length against the real stack (nominal 37 mm "
    "clamp; M4 x 40 leaves ~3 mm of thread in the cap nut), glow evenness through the white acrylic.")
