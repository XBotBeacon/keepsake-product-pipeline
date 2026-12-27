"""Round-10 niche kit 102: national-parks adventure plaque ("OUR ADVENTURES — 12 PARKS AND COUNTING").

Concept: 09_Ideabook/concepts/round10/102-national-park-plaque.png (round10/PROMPT.md concept 102).
REBUILT 2026-10-29 (audit 102: "stacked zigzag chevrons with 7 tiny trees; the park names are tiny").
Old module: _replaced/kit_national_parks_plaque_pre_rebuild.py.

ONE laser part: a solid walnut 3.2 plaque, 12 x 8 in, engraved on its top (front) face with
  - the concept's mountain panorama as a traced line drawing (Codex drew it from the concept:
    art/national-parks-plaque/landscape.png -> trace_art.py): jagged back range, overlapping ridges
    with crease lines, contour-style hill lines, a lake, pine groups and a dashed trail; ~2 mm lines;
  - the headline (serif, 7 mm caps), whose number is the length of the PARKS list;
  - one checkbox per park with the park name under it (bold sans, long names on two lines);
    visited parks get a tick.
PARKS is the parameter: [(name, visited), ...]. SEED is kept for call compatibility (unused).
It leans on a shelf (as in the picture) or hangs from a bought sawtooth hanger.
World: plaque upright facing -Y, back face at y = 0, bottom at z = 0, mm.
"""
from shapely.geometry import LineString
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product
from trace_art import art

SLUG = "national-parks-plaque"

# ------------------------------------------------------------------ personalisation
PARKS = [("YOSEMITE", True), ("ZION", True), ("ARCHES", True), ("GRAND CANYON", False),
         ("YELLOWSTONE", False), ("GLACIER", False), ("BRYCE CANYON", False), ("ACADIA", False),
         ("OLYMPIC", False), ("DENALI", False), ("SEQUOIA", False), ("JOSHUA TREE", False)]
HEADLINE = "OUR ADVENTURES — {n} PARKS AND COUNTING"
SEED = 12
FONT = "serif"
PRICE = 129

# ------------------------------------------------------------------ sizes (mm)
MAT = "walnut_3"
W, H, R = 305.0, 203.0, 4.0          # 12 x 8 in (Ponoko walnut: fits 295 x 508 as 203 x 305)
ART_W, ART_CX, ART_TOP = 215.0, W / 2, H - 12.0   # landscape width, centre x, top edge
HEAD_CAP, HEAD_Y = 7.0, 77.0
BOX, BOX_Y, BOX_LW = 9.0, 50.0, 1.0   # checkbox size, bottom edge, outline width
NAME_CAP, NAME_Y = 3.2, 43.5          # park names (second line 4.6 mm lower)
HW_COST = 1.20   # ESTIMATE: self-adhesive sawtooth hanger $0.40, 4 bumper dots $0.10, bag + card $0.30


def landscape():
    """Traced Codex drawing of the concept's panorama, top edge at ART_TOP."""
    g = art("national-parks-plaque/landscape", width=ART_W, cx=ART_CX, cy=0.0)
    b = g.bounds
    from shapely import affinity
    g = affinity.translate(g, 0, ART_TOP - b[3])
    return G.drop_small_holes(g.buffer(0.15).buffer(-0.15), 1.0)


def tick(cx, cy, s):
    return LineString([(cx - s * 0.30, cy + s * 0.02), (cx - s * 0.06, cy - s * 0.26), (cx + s * 0.40, cy + s * 0.42)]
                      ).buffer(1.0, cap_style="round", join_style="round")


def _name(name, x, pitch):
    """Park name under its box: one line if it fits, else split at the space onto two lines."""
    full = G.text(name, "sans", NAME_CAP, x, NAME_Y, "center", 0.25)
    if full.bounds[2] - full.bounds[0] <= pitch - 0.3:
        return full
    if " " in name:
        a, b = name.split(" ", 1)
    else:                                   # long single word (YELLOWSTONE): hyphenate near the middle
        k = (len(name) + 1) // 2
        a, b = name[:k] + "-", name[k:]
    return unary_union([G.text(a, "sans", NAME_CAP, x, NAME_Y, "center", 0.25, max_w=pitch - 1.5),
                        G.text(b, "sans", NAME_CAP, x, NAME_Y - 4.6, "center", 0.25, max_w=pitch - 1.5)])


def checklist(parks):
    n = len(parks)
    pitch = min(23.0, (W - 28) / n)
    xs = [W / 2 + (i - (n - 1) / 2) * pitch for i in range(n)]
    out = []
    for x, (name, done) in zip(xs, parks):
        out.append(G.rect(BOX, BOX, x - BOX / 2, BOX_Y).difference(
            G.rect(BOX - 2 * BOX_LW, BOX - 2 * BOX_LW, x - BOX / 2 + BOX_LW, BOX_Y + BOX_LW)))
        if done:
            out.append(tick(x, BOX_Y + BOX / 2, BOX))
        out.append(_name(name, x, pitch))
    return unary_union(out)


def plaque_engrave(parks=PARKS, seed=SEED):
    head = G.text(HEADLINE.format(n=len(parks)), FONT, HEAD_CAP, W / 2, HEAD_Y, "center", 0.5, max_w=W - 34)
    land = landscape().intersection(G.rect(W - 16, H - 16, 8, 8))
    return unary_union([land, head, checklist(parks)])


PROCESS_NOTES = (
    "Round-10 kit. REBUILT 2026-10-29 (audit 102: zigzag chevrons + 7 tiny trees, tiny park names). The "
    "landscape is now a traced Codex line drawing of the concept's panorama (art/national-parks-plaque/"
    "landscape.png -> trace_art.py): a jagged back range with crease lines, overlapping ridges, contour-"
    "style hill lines, a lake, pine groups and a dashed trail winding up the valley, bold 1.5-2 mm lines, "
    "215 mm wide. Headline 7 mm caps (was 5.8), checkboxes 9 mm (was 7), park names 3.2 mm bold-weight "
    "sans (was 2.3 mm; long names wrap onto two lines).\n\n"
    "DIFFERS FROM THE CONCEPT: the picture's dense pen-and-ink hatching and hairline contours are drawn here "
    "as fewer, bolder 1.5-2 mm lines (hairlines vanish on walnut and would double the engraving). The park names "
    "under the boxes are an addition (the picture has boxes only). New parks are ticked by the customer with "
    "a paint pen (or a re-engraved plaque).\n\n"
    "{COST}\n\n"
    "**Vendor split.** Everything at Ponoko (solid walnut 3.2 mm, cut + engrave): Pololu has no walnut. One "
    "part, one vendor; the hanger bag comes from a hardware supplier.\n\n"
    "## Fulfilment / touch points\n\n"
    "| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut and engrave the plaque (walnut 3.2), pack with the hanger bag | Fabricator (Ponoko) | No "
    "finishing: raw walnut |\n"
    "| Sawtooth hanger + bumper dots (pre-counted bag) | Hardware supplier, drop-shipped to the fabricator | |\n"
    "| Per-order park list: edit PARKS, run `python run_kits.py national-parks-plaque`, send the SVG | Andrew "
    "(about 5 min) | A web form (pick parks from a list, tick the visited ones) that writes PARKS and runs "
    "the script removes it |\n"
    "| Hanger and dots on, hang or lean; tick new parks with a paint pen | Customer | |\n")

COST_NOTE = (
    "Price $129 (was $89) is a guess: personalised national-park checklist plaques sell about $45-120 on Etsy "
    "and large engraved walnut landscape panels $100-180; this sits at the top of the first range. Cost "
    "(ESTIMATE, COSTING.md method via r12_corp.cost_per_unit, batch of 10): walnut 3.2 plaque material + 40 in "
    "of cut $12.09 + engraving 42.2 sq in $42.19 (landscape 31.6 sq in, billed by its bounding box; headline "
    "4.2; boxes and names 6.4) + hanger bag $1.20 + kit box $4 + card fee $4.04 = $63.52 per kit, **50.8% "
    "margin at $129** (old $89 with hairline chevrons: 51.9%; the new art at $89 would be ~30%). The art pass "
    "is the cost: any landscape of the concept's size is billed on its bounding box, however airy. Cost pass "
    "first: walnut 6.4 -> 3.2 (-$6) and the drawing 262 -> 215 mm wide (-$15); then the price rise. If the "
    "real Ponoko quote bills engraving by time rather than bounding box, re-price toward $99-109.")


@product
def national_parks_plaque(parks=None):
    parks = parks or PARKS
    t = T(MAT)
    plaque = Part("parks_plaque", MAT, G.rrect(W, H, R), engrave=plaque_engrave(parks),
                  poses=[upright(-W / 2, 0.0, 0.0)],
                  note="The whole product: walnut plaque, traced landscape, headline and park checklist engraved "
                       "on the top (front) face.")
    comps = [
        Component("bumper_dots", "cyl", (4.0, 1.0), "rubber",
                  [Pose((x, 0.0, z), (-90, 0, 0)) for x in (-W / 2 + 15, W / 2 - 15) for z in (15.0, H - 15)]),
    ]
    summary = (f"National-parks adventure plaque, {W:.0f} x {H:.0f} x {t:.1f} mm (12 x 8 in): one solid walnut "
               f"plaque engraved with a mountain panorama (peaks, lake, pines and a dashed trail), "
               f"\"{HEADLINE.format(n=len(parks))}\" and {len(parks)} named park checkboxes to tick off.")
    prod = Product(
        SLUG, "National Parks Adventure Plaque", PRICE, "plaque", summary, [plaque], components=comps,
        camera="front_3q", stand="table", lean=12.0, priority=1,
        hardware=[
            "1 x self-adhesive sawtooth picture hanger (about 45 mm), centred 12 mm below the top edge",
            "4 x clear self-adhesive bumper dots 8 mm",
        ],
        assembly=[
            "Wipe the plaque with a dry cloth.",
            "To hang it: press the sawtooth hanger on the back, centred and 12 mm below the top edge, teeth "
            "down, and hold for 30 seconds. Stick a bumper dot on each back corner. To stand it on a shelf, "
            "just lean it against the wall.",
            "Tick off each new park: fill its box with a fine black or brown paint pen (or ask us for an "
            "updated plaque with more boxes ticked).",
        ],
        sample_text=HEADLINE.format(n=len(parks)),
        personalization="PARKS = [(name, visited), ...] up to 12 (names up to ~12 characters; two-word names "
                        "wrap onto two lines). The headline count follows the list.",
        process_notes=PROCESS_NOTES.replace("{COST}", COST_NOTE),
    )
    prod._hw_cost = HW_COST
    prod._max_mm = W
    return prod
