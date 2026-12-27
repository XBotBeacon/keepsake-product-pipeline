"""Round-9 profit kit 80: edge-lit acrylic pet portrait block ("BISCUIT").

Concept: 09_Ideabook/concepts/round9/80-acrylic-photo-block.png (round9/PROMPT.md concept 80).

No laser cutting: a BOUGHT clear cast-acrylic block, 5 x 7 x 3/4 in with polished edges, is
photo-engraved on its front face with the customer's pet and the name, and stands in a BOUGHT walnut
LED base (warm-white USB LED under a 3/4 in slot) that lights the engraving from the edge.

The pet portrait is a raster photo engrave in production. The customer's photo is processed per order
(background removed, converted to a dithered greyscale engraving map, sized to the PORTRAIT box). In
these files it is modelled as an engraved PLACEHOLDER of the same footprint (a hatched dog head and
shoulders), so the 3D model, the proof and the cost all use the real engraved area.

Personalisation: NAME (and the photo, per order).
"""
from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import geom as G
import model
from builders import upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "acrylic-pet-block"

# ------------------------------------------------------------------ personalisation
NAME = "BISCUIT"
FONT = "serif_bold"

# ------------------------------------------------------------------ bought items (mm)
model.MATERIALS.setdefault("acrylic_block_19", dict(
    t=19.05, label='Clear cast acrylic block 5 x 7 x 3/4 in, all edges polished (bought blank, engraved only; '
                   'photo-block wholesale stock)', render="acrylic_clear", laser=False))
BW, BH, BT = 127.0, 177.8, 19.05
BLOCK_COST = 12.0                    # ESTIMATE: 5x7x3/4 in clear block, case price
PORTRAIT = (98.0, 106.0)             # raster photo-engrave box (w, h), centred, above the name
PORTRAIT_Y0 = 46.0                   # bottom of the portrait box above the block's bottom edge
NAME_Y, NAME_CAP = 27.0, 9.0         # name baseline (above the block bottom) and cap height
# bought walnut LED base: 6 x 1-3/4 x 1-1/4 in, 3/4 in slot, warm-white LED + USB cable
LB_L, LB_W, LB_H, LB_SLOT, LB_SLOT_D = 152.0, 46.0, 32.0, 19.6, 10.0
LED_BASE_COST = 12.0                 # ESTIMATE (wholesale wooden LED display base with a wide slot)
HW_COST = LED_BASE_COST + 0.30       # + 4 felt dots


def placeholder_portrait(w, h):
    """Hatched dog head + shoulders filling a w x h box (lower-left at 0, 0). Stands in for the customer's
    processed photo: same footprint, engraved (frosted) like a photo engrave on clear acrylic."""
    s = w / 98.0
    k = h / 106.0
    P = lambda x, y: (x * s, y * k)
    skull = G.ellipse(49, 74, 20, 21)
    jaw = G.ellipse(49, 55, 21, 17)
    muzzle = G.ellipse(49, 45, 12.5, 11)
    ears = [G.ellipse(26, 56, 10.5, 24, angle=-16), G.ellipse(72, 56, 10.5, 24, angle=16)]
    chest = unary_union([G.ellipse(49, 4, 47, 34), Polygon([(32, 46), (66, 46), (80, 20), (18, 20)])])
    sil = unary_union([skull, jaw, muzzle, chest] + ears).buffer(2.0).buffer(-2.0)
    sil = affinity.scale(sil, s, k, origin=(0, 0)).intersection(G.rect(w, h))
    # features stay clear (dark): eyes, nose, mouth, ear edges, chest fur parting
    clear = unary_union([
        G.ellipse(*P(41, 67), 3.2, 2.6), G.ellipse(*P(57, 67), 3.2, 2.6),
        G.ellipse(*P(49, 50), 5.2, 3.8),
        LineString([P(49, 46), P(49, 41)]).buffer(0.7),
        LineString([P(40, 41), P(44.5, 38.5), P(49, 41), P(53.5, 38.5), P(58, 41)]).buffer(0.7),
        LineString([P(33, 82), P(31, 62), P(34, 42)]).buffer(1.1),
        LineString([P(65, 82), P(67, 62), P(64, 42)]).buffer(1.1),
        LineString([P(49, 30), P(46, 20), P(49, 8)]).buffer(0.6),
    ])
    outline = sil.boundary.buffer(0.45)
    hatch = unary_union([G.line_rect(0, y, w, y, 0.5) for y in [0.6 + 1.1 * k for k in range(int(h / 1.1))]])
    return unary_union([hatch.intersection(sil), outline.intersection(G.rect(w, h))]).difference(clear)


def traced_portrait(w, h):
    """Audit FIX 2026-10-30 (AUDIT_3 #80): the procedural 'blob dog' placeholder is replaced by a traced Codex
    scratchboard drawing of a golden retriever (art/acrylic-pet-block/dog.png -> dog.json), filling the same
    PORTRAIT box, so the demo render shows a believable photo-engrave. Black in the drawing = frosted engraving.
    Real orders still use the customer's photo (dithered raster, same box)."""
    from trace_art import art
    g = art("acrylic-pet-block/dog", height=h, cx=w / 2, cy=h / 2).buffer(0)
    return g.intersection(G.rect(w, h))


def build(name=NAME):
    pw, ph = PORTRAIT
    px0 = (BW - pw) / 2
    art = affinity.translate(traced_portrait(pw, ph), px0, PORTRAIT_Y0)
    nm = G.text(name, FONT, NAME_CAP, BW / 2, NAME_Y, "center", 1.4, max_w=BW - 24)
    photo_box = G.rect(pw, ph, px0, PORTRAIT_Y0)
    return dict(block=G.rrect(BW, BH, 1.5), eng=unary_union([art, nm]).buffer(0), photo_box=photo_box)


@product
def acrylic_pet_block():
    g = build()
    z_seat = LB_H - LB_SLOT_D + 1.0              # block stands on the 1 mm LED strip at the slot bottom
    parts = [
        Part("portrait_block", "acrylic_block_19", g["block"], engrave=g["eng"], thickness=BT, cut=False,
             poses=[upright(-BW / 2, BT / 2, z_seat)],
             note="BOUGHT clear acrylic block. Raster photo-engrave the customer's pet in the PORTRAIT box "
                  f"({PORTRAIT[0]:.0f} x {PORTRAIT[1]:.0f} mm) and the name below it, on the top (front) face. "
                  "The traced dog in these files is a demo of the same footprint."),
    ]
    cheek = (LB_W - LB_SLOT) / 2
    zb = LB_H - LB_SLOT_D
    comps = [
        Component("led_base_body", "box", (LB_L, LB_W, zb), "walnut", [Pose((-LB_L / 2, -LB_W / 2, 0.0))]),
        Component("led_base_front", "box", (LB_L, cheek, LB_SLOT_D), "walnut", [Pose((-LB_L / 2, -LB_W / 2, zb))]),
        Component("led_base_back", "box", (LB_L, cheek, LB_SLOT_D), "walnut", [Pose((-LB_L / 2, LB_SLOT / 2, zb))]),
        Component("led_strip_warm", "box", (LB_L - 16, LB_SLOT - 2, 1.0), "cream",
                  [Pose((-(LB_L - 16) / 2, -(LB_SLOT - 2) / 2, zb))]),
    ]
    summary = (f"Edge-lit acrylic pet portrait, {LB_L:.0f} x {LB_W:.0f} x {z_seat + BH:.0f} mm overall: a "
               f"{BW:.0f} x {BH:.0f} x {BT:.0f} mm (5 x 7 x 3/4 in) clear acrylic block photo-engraved with the "
               f"pet and \"{NAME}\", standing in a walnut LED base.")
    prod = Product(
        SLUG, "Edge-Lit Acrylic Pet Portrait Block", 109, "pet", summary, parts, components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=[
            "1 x walnut LED display base about 6 x 1-3/4 x 1-1/4 in with a 3/4 in (19-20 mm) slot, warm-white "
            "LED, USB cable (5 V); wholesale display-base stock",
            "4 x self-adhesive felt dots 10 mm (if the base has none)",
        ],
        assembly=[
            "Peel the protective film from both faces of the acrylic block (start at a corner; do not touch the "
            "engraving with fingers).",
            "Stand the block in the base's slot with the name at the bottom, engraved side facing you.",
            "Plug the USB cable into the base and a USB charger. The light comes up through the block's bottom "
            "edge and lights the engraving.",
            "Clean with a soft dry or damp microfibre cloth only (no glass cleaner: it can craze acrylic).",
        ],
        sample_text=NAME,
        personalization="Pet name, and the customer's pet photo (processed per order into the portrait box).",
        process_notes=(
            "Price $109 is a guess (thick acrylic photo blocks on lit wooden bases retail about $79-149). Nothing "
            "is laser-cut: a bought 5 x 7 x 3/4 in block (ESTIMATE $12) and a bought walnut LED base (ESTIMATE "
            "$12). The cost is the raster engraving, billed here on the whole portrait box "
            f"({PORTRAIT[0]:.0f} x {PORTRAIT[1]:.0f} mm, about 16 sq in) at COSTING.md's $1/sq in; keep the "
            "portrait box this size to hold the margin. The customer photo is processed PER ORDER: remove the "
            "background, crop to head and shoulders, convert to greyscale, boost contrast, invert (engraved = "
            "light on clear acrylic), dither (e.g. Jarvis) at 300-340 dpi, place in the PORTRAIT box. Check that "
            "the wide-slot base is stocked (most LED bases have 4-8 mm slots; a 3/4 in slot is a photo-block "
            "base). If only narrow slots are available, switch to a 3/8 in block (cheaper) and the matching base.\n\n"
            "Cost ESTIMATE (COSTING.md method, batch of 10): acrylic block $12 (guess) + engraving $18.59 (portrait box + name) + LED base $12 (guess) + felt $0.30 + kit box $4 + card fee $3.46 = $50.35 per unit; at $109 that is a 53.8% margin (was 55.5%).\n\nAUDIT FIX 2026-10-30 (AUDIT_3 #80): the blob-dog placeholder is replaced by a traced Codex scratchboard golden retriever (art/acrylic-pet-block/dog.png) in the same portrait box. STILL REQUIRED before listing: one real photo-engrave sample of a customer photo (the dither quality is the product), and real suppliers for the 5 x 7 x 3/4 in block and the 3/4 in-slot LED base (both prices are still guesses).\n\nVendor split: no Ponoko or Pololu sheet parts. The clear acrylic block and the walnut LED base are bought items; Pololu (clear acrylic raster engraving) or an acrylic/trophy shop photo-engraves the block. One engraver, one blank supplier, no colour acrylic, no paint.\n\n## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
            "| Supply acrylic blocks and LED bases | Blank / display-base supplier, shipped to the engraver |\n"
            "| Photo-engrave the block and name, pack block + base | Fabricator / trophy shop (e.g. Pololu or "
            "Welch Plastics) |\n"
            "| Per-order photo processing (cut-out, greyscale, dither) and name edit, send the files | Andrew "
            "(about 10-15 min per order) |\n"
            "| Peel the film, stand the block in the base, plug in | Customer |\n\n"
            "Still needs Andrew's hands: the photo processing. Remove it with an automated step (background-"
            "removal + dither script fed by the order form) or by paying the engraver's art fee for photo prep "
            "(many acrylic shops include it). No finishing by us."),
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"acrylic_block_19": BLOCK_COST}
    return prod
