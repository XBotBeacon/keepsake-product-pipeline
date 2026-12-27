"""Bulk wedding kit 123: wedding welcome sign - one full-size 18 x 24 in clear acrylic floor/easel sign with an
engraved peony line drawing in the upper-left corner and "WELCOME TO / THE WEDDING OF / SOFIA & JAMES /
09.20.2026", shown on a floor easel.

Concept: 09_Ideabook/concepts/round12/123-welcome-sign.png (round12/PROMPT.md concept 123).
Rebuilt 2026-10-29 (audit 4, #123): the old sign was a 290 x 420 mm tabletop sign with a clip-art daisy, nearly
invisible text and frosted acrylic that Pololu doesn't stock. Now:
  panel  clear cast acrylic 3 mm, 457 x 610 mm (18 x 24 in, portrait), ONE piece. Over our 305 x 508 mm nesting
         limit on purpose (Pololu's acrylic bed is 24 x 48 in; see process_notes). Engraved on the front face:
         a traced peony spray (art/wedding-welcome-sign/peony.png, drawn by Codex from the concept, traced with
         trace_art.py) and the text. Clear acrylic engraves frosted white.
Parameters: NAMES ("SOFIA & JAMES"), DATE ("09.20.2026").
"""
import math

from shapely import affinity
from shapely.ops import unary_union

import geom as G
import r12_wedding as R
from model import Part, Pose, Product
from products import product
from trace_art import art

SLUG = "wedding-welcome-sign"
NAMES = "SOFIA & JAMES"
DATE = "09.20.2026"
FONT = "serif_book"              # geom.FONTS key (Palatino-style book serif, like the concept)
FONT_SMALL = "serif_book_bold"   # small lines: bold cut, strokes fattened toward 2 mm

PW, PH = 457.0, 610.0            # 18 x 24 in portrait
FLORAL_W = 150.0                 # peony spray width (mm)
EDGE = 24.0                      # spray inset from the top and left edges
LEAN = 12.0
LEDGE_Z = 420.0                  # floor easel ledge height (render)

PRICE_TIERS = [(1, 239.0), (10, 239.0), (25, 239.0)]


def floral():
    """Traced peony spray, top-left corner. Lines are ~2.3 mm at this width; a 0.15 mm grow keeps every
    stroke >= 2 mm after the 0.08 mm simplify."""
    g = art("wedding-welcome-sign/peony", width=FLORAL_W)
    x0, y0, x1, y1 = g.bounds
    g = affinity.translate(g, EDGE - x0, PH - EDGE - y1)
    g = G.drop_small_holes(g.buffer(0.15, join_style="round"), 1.5)
    return g


def text_block(names, date):
    cx = PW / 2 + 18.0                         # a touch right of centre, clear of the stem (as in the concept)
    l1 = R.bold_text("WELCOME TO", FONT_SMALL, 12.0, cx, 0, "center", tracking=3.2)
    l2 = R.bold_text("THE WEDDING OF", FONT_SMALL, 12.0, cx, 0, "center", tracking=3.2)
    l3, f = R.fit_w(G.text(names.upper(), FONT, 34.0, cx, 0, "center", tracking=1.5), PW - 150.0)
    rule = R.rule(cx - 18.0, cx + 18.0, 0.0, 2.2)
    l5 = R.bold_text(date, FONT_SMALL, 12.0, cx, 0, "center", tracking=3.0)
    ys = [318.0, 290.0, 226.0, 196.0, 160.0]
    return unary_union([affinity.translate(g, 0, y) for g, y in zip((l1, l2, l3, rule, l5), ys)]), f


def build(names=NAMES, date=DATE, slug=SLUG):
    panel = G.rrect(PW, PH, 4.0)
    flor = floral()
    txt, fit = text_block(names, date)
    eng = unary_union([flor, txt]).simplify(0.08, preserve_topology=True)
    if not eng.within(panel.buffer(-15.0)):
        raise RuntimeError("engraving runs off the panel")
    if flor.intersects(txt.buffer(8.0)):
        raise RuntimeError("peony runs into the text")
    y0 = 60.0
    a = math.radians(LEAN)
    parts = [Part("panel", "acrylic_clear_3", panel, engrave=eng,
                  poses=[Pose((-PW / 2, y0 + LEDGE_Z * math.tan(a), LEDGE_Z), (90 - LEAN, 0, 0))],
                  note="ONE-PIECE clear sign 457 x 610 mm (18 x 24 in): over our 305 x 508 nest limit on purpose "
                       "(Pololu acrylic bed 24 x 48 in). Engraved on the front (top) face; back paper left on.")]
    comps = R.easel(0.0, y0, LEDGE_Z, PW, leg_h=1000.0, lean=LEAN, spread_k=0.40)
    table, rows, worst = R.tier_table(Product(slug, "", 0, "", "", parts), PRICE_TIERS, units_in_model=1,
                                      hardware=0.0, pack_unit=9.0, unit_word="sign")
    summary = (f"Wedding welcome sign: one clear acrylic floor/easel sign {PW:.0f} x {PH:.0f} mm "
               f"({PW / 25.4:.0f} x {PH / 25.4:.0f} in), engraved frosted-white with a peony line drawing and "
               f"\"WELCOME TO THE WEDDING OF {names.upper()} - {date}\". Stands on a standard floor easel (easel "
               "not included).")
    hardware = ["None in the kit. Shown in the render only: a floor display easel (venues and planners have one; "
                "Andrew could stock one as a ~$35 add-on)."]
    asm = ["Peel the protective paper off both faces of the acrylic; hold it by the edges.",
           "Stand the sign on a floor easel's ledge, engraved side facing the guests, and lean it against the legs.",
           "Wipe fingerprints with a microfibre cloth; no glass cleaner with ammonia."]
    notes = (
        f"PRICE: a guess, ${PRICE_TIERS[0][1]:.0f} (old tabletop version: $144-169). MARKET: Etsy acrylic wedding "
        "welcome signs sell for about $60-150 (18 x 24 in clear/frosted mostly $80-150), so $239 is well ABOVE "
        "the market. The sign is now 2.3 x the old area and carries a real peony drawing: at costing.py's $1/sq in "
        "the engraving is ~$71 (peony ~$45 at 6 x its inked area, text ~$26) of the ~$117 cost; acrylic $17 and "
        "the 84 in outline cut $13 are the floor. Levers: (1) a real Pololu engraving quote (at $0.50/sq in the "
        "sign reaches 50% at about $169); (2) vector-score the peony as fine single lines (~110 in at $0.10/in = "
        "~$11, and closer to the concept's hairline drawing, but it breaks our 2 mm stroke rule and needs a "
        "centre-line trace) -> about $169; (3) both -> about $129.\n\n"
        f"QUANTITY TIERS (per sign, easel not included):\n\n{table}\n\n"
        "OVERSIZE PART (deliberate): the panel is 457 x 610 mm, over our generator's 305 x 508 mm nesting limit. "
        "That limit is ours, not Pololu's: their acrylic bed is 24 x 48 in and clear 3 mm cast acrylic is stocked. "
        "The exception applies ONLY to this one clear acrylic part (the kit has no other parts).\n\n"
        "VENDOR SPLIT: Pololu only (clear 3 mm acrylic, cut + engraved). No Ponoko part, no hardware.\n\n"
        "ART: the peony spray is traced line art (Codex drew art/wedding-welcome-sign/peony.png from the concept; "
        f"trace_art.py traced it), {FLORAL_W:.0f} mm wide, lines ~2.3 mm, raster-engraved. Text in "
        "`geom.FONTS['serif_book']` (names, 34 mm caps, auto-fit) and `serif_book_bold` (12 mm caps, wide-tracked, "
        "strokes fattened toward 2 mm). Cut = one plain rounded rectangle (no cut detail).\n\n"
        "CONCEPT DIFFERENCES: the concept panel is frosted; Pololu stocks only clear, so this is clear acrylic with "
        "frosted-white engraving (the classic clear welcome sign). If Andrew wants the frosted look, Pololu accepts "
        "customer-supplied sheet: buy matte/P95 frosted 18 x 24 in acrylic (~$25) and ship it to them (adds a "
        "touch point and ~$10). The easel in the render is a prop, not in the kit.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Set NAMES / DATE, run the kit | Andrew | Two fields. Idea to remove it: the shared wedding order form. |\n"
        "| Cut + engrave | Fabricator (Pololu) | Clear cast 3 mm on the 24 x 48 bed, engrave the front face, paper "
        "left on the back. |\n"
        "| Pack | Fabricator | Flat 20 x 26 in box, card both sides. |\n"
        "| Set-up | Customer / venue | No tools, on the venue's easel. |\n"
        "| First article | Andrew (once) | Photograph the peony engraving at full size; check the 2.3 mm lines. |\n"
    )
    if fit < 0.999:
        notes += f"\nNOTE: names shrunk to {fit:.0%} to fit.\n"
    prod = Product(slug, "Wedding Welcome Sign (clear acrylic, 18 x 24 in)", PRICE_TIERS[0][1], "wedding", summary,
                   parts, components=comps, camera="front_3q", stand="table", priority=1, hardware=hardware,
                   assembly=asm, sample_text=f"WELCOME TO THE WEDDING OF {names.upper()} - {date}",
                   personalization="NAMES (e.g. SOFIA & JAMES), DATE (MM.DD.YYYY).", process_notes=notes)
    prod._margin = worst
    prod._tiers = rows
    return prod


@product
def wedding_welcome_sign():
    return build()
