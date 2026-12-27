"""Bulk wedding kit 125: favor coasters - rounded-square birch-ply coasters (round maple in the concept) engraved "S & J", "09.20.2026" and a heart.

Concept: 09_Ideabook/concepts/round12/125-favor-coasters.png (round12/PROMPT.md concept 125).

FIX 2026-10-30 (AUDIT_4 #125): the render read as one thick "cheese-wheel" puck. The stack is now 4 thin discs,
each offset a little so every 3 mm layer shows, tied with tan jute twine. Redesigned for low cost: a ROUNDED-
SQUARE coaster cut common-line (shared edges, ~8.1 in of cut instead of an 11 in circle), smaller engraving
blocks (initials 10 mm, date 6 mm, a 6 mm heart, the rule dropped). Repriced $10 -> $7.75 per coaster at 25.
SHAPE = "round" restores the concept's disc (+~$0.45 per coaster). Previous version: _replaced/kit_favor_coasters_pre_fix.py.

One part: Baltic birch ply 3 mm rounded square, 89 mm (3.5 in), engraved on the top face. Every coaster in a wedding is
identical, so one file is cut N times (nested 15 per 305 x 508 sheet). The 3D model shows a twine-tied
stack of 6 as in the concept (twine is a render prop; a roll ships with the order).

Parameters: INITIALS ("S & J"), DATE ("09.20.2026").
"""
import math

from shapely.ops import unary_union

import geom as G
import r12_wedding as R
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "favor-coasters"
INITIALS = "S & J"
DATE = "09.20.2026"
FONT = "serif_bold"              # geom.FONTS key (Georgia bold, like the concept's serif)
FONT_DATE = "serif_book_bold"    # lining figures: a shorter engraved box than Georgia's old-style digits

D = 89.0
STACK = 4                        # FIX: a 4-stack (was 6, rendered as one puck)
SHAPE = "rounded_square"         # FIX: low-cost default, common-line cut; "round" = the concept disc
RC = 12.0                        # corner radius of the rounded square
OFFS = [(0.0, 0.0), (1.6, -1.1), (-1.3, -1.7), (0.9, 1.5)]   # per-disc offset so the layers read
tM = T("birch_3")

PRICE_TIERS = [(10, 8.75), (25, 7.75), (50, 7.50), (100, 7.50), (200, 7.50)]   # FIX: was $10.50-9.50


def engraving(initials, date):
    """Initials 10 mm + date 6 mm + a 6 mm heart: three small filled blocks, each > 4 mm from the next so each
    bills as its own small box. The concept's rule is dropped (it added ~$0.16 a coaster)."""
    c = D / 2
    ini = R.bold_text(initials.upper(), FONT, 10.0, c, 0, "center", tracking=0.0)
    ini, f1 = R.fit_w(ini, 50.0)
    ini = R.centre(ini, c, c + 9.0)
    dt = R.bold_text(date, FONT_DATE, 6.0, c, 0, "center", tracking=0.0)
    dt, f2 = R.fit_w(dt, 56.0)
    dt = R.centre(dt, c, c - 6.0)
    heart = G.heart(c, c - 19.0, 6.0)
    return unary_union([ini, dt, heart]), min(f1, f2)


def coaster_shape():
    return G.circle(D / 2, D / 2, D / 2, 128) if SHAPE == "round" else G.rrect(D, D, RC, res=16)


def cut_in():
    """Cut per coaster. Rounded squares nest edge to edge and share their straight edges (common-line):
    2 straight edges + 4 corner arcs each. Circles cannot share lines."""
    if SHAPE == "round":
        return math.pi * D / 25.4
    return (2 * (D - 2 * RC) + 2 * math.pi * RC) / 25.4


def nest_count():
    if SHAPE != "round":
        cols, rows, _ = R.grid_fit(D, D)
        return cols * rows
    m = R.SHEET_MARGIN
    aw, ah = R.SHEET_W - 2 * m, R.SHEET_L - 2 * m
    gap = 2.0
    pitch_x = D + gap
    pitch_y = (D + gap) * math.sqrt(3) / 2
    best = 0
    for w, h in ((aw, ah), (ah, aw)):
        rows = int((h - D) // pitch_y) + 1
        n = 0
        for r in range(rows):
            off = (pitch_x / 2) if r % 2 else 0.0
            n += int((w - D - off) // pitch_x) + 1
        best = max(best, n)
    return best


def build(initials=INITIALS, date=DATE, slug=SLUG):
    disc = coaster_shape()
    eng, fit = engraving(initials, date)
    if not eng.within(disc.buffer(-6.0)):
        raise RuntimeError("engraving runs too close to the coaster edge")
    parts = [Part("coaster", "birch_3", disc, engrave=eng,
                  poses=[Pose((-D / 2, -D / 2, i * tM), (0, 0, (i * 37) % 360 if i < STACK - 1 else 0))
                         for i in range(STACK)],
                  note=f"Birch-ply coaster, engraved on the top face. Identical for the whole wedding: cut the same file N "
                       f"times ({nest_count()} per sheet).")]
    R.check_parts(parts)
    # rotate each lower disc about its own centre (poses rotate about the local origin = lower-left), so
    # re-centre: a disc rotated by a about (0,0) moves its centre; offset the location to put it back
    poses = []
    for i in range(STACK):
        a = math.radians(0 if i == STACK - 1 else (i * 5 - 7))
        cx = D / 2 * math.cos(a) - D / 2 * math.sin(a)
        cy = D / 2 * math.sin(a) + D / 2 * math.cos(a)
        ox, oy = OFFS[(STACK - 1 - i) % len(OFFS)]
        poses.append(Pose((-cx + ox, -cy + oy, i * tM), (0, 0, math.degrees(a))))
    parts[0].poses = poses

    # twine (render prop): two crossing bands over the stack, tied on top
    H = STACK * tM
    BY, BX = 30.0, -31.0                          # band positions: above the initials, left of the text
    hx = math.sqrt((D / 2) ** 2 - BY ** 2) if SHAPE == "round" else D / 2 + 1.5   # half length of each band
    hy = math.sqrt((D / 2) ** 2 - BX ** 2) if SHAPE == "round" else D / 2 + 1.5
    comps = [
        Component("twine_band_x", "box", (2 * hx + 2.0, 2.2, 1.6), "ochre_photo", [Pose((-hx - 1.0, BY - 1.1, H))]),
        Component("twine_band_y", "box", (2.2, 2 * hy + 2.0, 1.6), "ochre_photo", [Pose((BX - 1.1, -hy - 1.0, H))]),
        Component("twine_side_l", "box", (1.6, 2.2, H), "ochre_photo", [Pose((-hx - 1.0, BY - 1.1, 0.0))]),
        Component("twine_side_r", "box", (1.6, 2.2, H), "ochre_photo", [Pose((hx - 0.6, BY - 1.1, 0.0))]),
        Component("twine_side_f", "box", (2.2, 1.6, H), "ochre_photo", [Pose((BX - 1.1, -hy - 1.0, 0.0))]),
        Component("twine_side_b", "box", (2.2, 1.6, H), "ochre_photo", [Pose((BX - 1.1, hy - 0.6, 0.0))]),
        Component("twine_knot", "torus", (3.0, 1.3), "ochre_photo", [Pose((BX, BY, H + 1.6))]),
        Component("twine_loop_1", "torus", (6.5, 1.0), "ochre_photo", [Pose((BX - 8.0, BY + 5.0, H + 1.8))]),
        Component("twine_loop_2", "torus", (6.0, 1.0), "ochre_photo", [Pose((BX + 1.0, BY + 9.0, H + 1.8))]),
        Component("twine_tail_1", "box", (16.0, 1.8, 1.4), "ochre_photo", [Pose((BX - 2.0, BY - 1.0, H + 1.6), (0, 0, -125))]),
        Component("twine_tail_2", "box", (14.0, 1.8, 1.4), "ochre_photo", [Pose((BX + 1.0, BY - 1.0, H + 1.6), (0, 0, -60))]),
    ]

    table, rows, worst = R.tier_table(
        Product(slug, "", 0, "", "", parts), PRICE_TIERS, units_in_model=STACK, hardware=0.06, pack_unit=0.05,
        pack_order=4.0, cut_in_override={"coaster": cut_in()}, unit_word="coaster")
    shape_w = "diameter" if SHAPE == "round" else "rounded square"
    summary = (f"Wedding favour coaster, Baltic birch ply {D:.0f} mm {shape_w} x {tM} mm ({D / 25.4:.1f} in), engraved "
               f"\"{initials}\", \"{date}\" and a small heart. One design per wedding, sold per coaster in 10+; "
               f"shown as a twine-tied stack of {STACK}.")
    hardware = ["Natural jute twine, 2-ply, about 0.5 m per stack of 4 (one 50 m roll per 100 stacks, ~$4)",
                "Optional (not costed): 4 x 10 mm self-adhesive cork or felt bumpers per coaster"]
    asm = [f"Stack the coasters in fours (or any number) with the engraved faces up.",
           "Wrap the twine around the stack twice, crossing on top, and tie a bow - or hand them out loose.",
           "Care: wipe clean; not dishwasher-safe. A coat of food-safe oil (optional) darkens the engraving contrast."]
    notes = (
        "FIX 2026-10-30 (AUDIT_4 #125, action 're-render as a stack of 4-6 x 3 mm discs; reprice or sell as a "
        "4-pack'; $10/coaster was double the usual favour price). Changes: (1) the 3D model is a stack of 4 thin "
        "coasters, each offset 1-2 mm and turned a few degrees so the layers read, tied with tan jute (it no longer "
        "looks like one puck); (2) redesigned for low cost: the 11 in circle cut ($1.65) becomes a rounded square "
        "(12 mm corners) cut common-line, edge to edge, so neighbours share their straight edges (~8.1 in, ~$1.21); "
        "initials 12 -> 10 mm caps, the date stays 6 mm, the heart shrinks to 6 mm and the 2 mm rule is dropped; "
        "each block sits > 4 mm from the next so it bills as its own small box (engraving 2.28 -> ~1.8 sq in). One "
        "part per coaster, as before. Old price $10.00 at 25 (52%); new $7.75 at 25, $7.50 from 50 (50%+). Text "
        "stays raster-filled: at 6-10 mm a vector-scored outline is harder to read and, billed by its box, no "
        "cheaper. `SHAPE = \"round\"` restores the concept's disc at about +$0.45 a coaster (+$0.90 price).\n\n"
        "PRICE: a guess per coaster (tier table below). Engraved wood favour coasters sell for about $3-6 each on "
        "Etsy; $7.50-7.75 is the floor at 50% with the $1/sq in engraving estimate (engraving is ~half the cost), so "
        "a real Pololu engraving quote decides whether $5-6 is possible. Suggested listing: a 4-pack at $30.\n\n"
        f"QUANTITY TIERS (per coaster):\n\n{table}\n\n"
        f"NESTING: one identical file; {nest_count()} coasters fit a 305 x 508 mm sheet edge to edge (common-line: "
        "shared straight edges cut once; the four corner arcs at each junction leave a small waste diamond). Ask "
        "Pololu to confirm common-line cutting on 3 mm birch.\n\n"
        "ENGRAVING: top face only. Initials 10 mm caps (`geom.FONTS['serif_bold']`) and date 6 mm caps "
        "(`serif_book_bold`), strokes fattened toward 2 mm, raster-filled; the 6 mm heart is "
        "drawn geometry (not a font glyph). Text is kept 6 mm inside the edge.\n\n"
        "Vendor split: ONE vendor, Pololu: Baltic birch 3 mm cut + engraved (stock material). No Ponoko part, no "
        "colour acrylic, no paint or stain (the optional oil coat is the customer's choice, not ours).\n\n"
        "CONCEPT DIFFERENCES: rounded square instead of a disc, no rule, smaller heart, birch instead of maple. The "
        "twine bow in the 3D model is a simple prop.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Make the file (initials + date) | Andrew | Two parameters; edit INITIALS / DATE and run `run_kits.py "
        "favor-coasters`. Idea to remove it: same web form as the other wedding kits writes the two fields. |\n"
        "| Cut + engrave N coasters | Fabricator (Pololu) | Baltic birch ply 3 mm (B/BB face), transfer-tape mask, comes off finished. |\n"
        "| Pack: coasters in stacks of 10 with paper bands + a twine roll | Fabricator | No tying by us. |\n"
        "| Tie twine bows | Customer (couple / planner) | Optional. Paid option: the fabricator ties them (their "
        "price), never Andrew. |\n"
        "| First article | Andrew (once) | Check the 6 mm date reads on birch. |\n"
    )
    if fit < 0.999:
        notes += f"\nNOTE: text shrunk to {fit:.0%} to fit.\n"
    prod = Product(slug, "Wedding Favor Coasters (birch)", PRICE_TIERS[1][1], "wedding", summary, parts,
                   components=comps, camera="top_3q", stand="table", priority=1, hardware=hardware, assembly=asm,
                   sample_text=f"{initials} / {date}", personalization="INITIALS (e.g. S & J), DATE (MM.DD.YYYY).",
                   process_notes=notes)
    prod._margin = worst
    prod._tiers = rows
    return prod


@product
def favor_coasters():
    return build()
