"""Profit kit (round 10, #90): bought maple serving tray, engraved "MOM'S GARDEN" flower garden.
REBUILD 2026-10-29 (audit 90: stick-figure flowers). Old module: _replaced/kit_mothers_day_tray_pre_rebuild.py.

Concept: 09_Ideabook/concepts/round10/90-mothers-day-tray.png (round10/PROMPT.md concept 90).

NO laser-cut parts. The tray is a BOUGHT solid maple serving tray with cut-out handles (wholesale blank);
the fabricator (or trophy shop) engraves the inside floor only: the title, one traced botanical line drawing per child
and each child's name or initial under its flower.

Parameters: TITLE and FLOWERS, a list of (name, flower) with 1-5 entries; flower is one of
daisy, hydrangea, tulip, rose, cosmos (traced Codex drawings, art/mothers-day-tray/<flower>.png).
World: tray on a table, centred on the origin, long axis along X, bottom at z = 0, mm.
"""
from shapely.ops import unary_union

import geom as G
import model
from model import Component, Part, Pose, Product
from products import product
from trace_art import art

SLUG = "mothers-day-tray"
TITLE = "MOM'S GARDEN"
FLOWERS = [("A", "daisy"), ("J", "hydrangea")]
FONT_T, FONT_N = "serif_bold", "serif"

# bought tray (ESTIMATE sizes of a common 16 x 11 in wholesale maple tray with hand-hold slots)
TL, TW, TH = 406.0, 280.0, 45.0          # outside
WALL, FLOOR = 10.0, 9.0
FL, FW = TL - 2 * WALL, TW - 2 * WALL    # engravable floor 386 x 260
BLANK_COST = 17.00   # ESTIMATE: solid maple/hardwood serving tray 16 x 11 in with handles, wholesale case price
HW_COST = 0.30       # ESTIMATE: care card + tissue
model.MATERIALS.setdefault("maple_tray_blank", dict(
    t=FLOOR, label="Solid maple serving tray 16 x 11 x 1-3/4 in with hand-hold slots (bought blank; inside "
                   "floor engraved only)", render="maple", laser=False))


FLOWER_KINDS = ("daisy", "hydrangea", "tulip", "rose", "cosmos")
FLOWER_H = {1: 105.0, 2: 82.0, 3: 74.0, 4: 66.0, 5: 60.0}     # flower height (mm) by number of children
TITLE_CAP = 13.0
TOP = 184.0                     # title baseline above the floor's bottom edge


def flower(kind, x, base, h):
    """Traced Codex botanical line drawing art/mothers-day-tray/<kind>.png (bold ~2 mm outline art),
    bottom-centred on (x, base), h mm tall."""
    if kind not in FLOWER_KINDS:
        raise ValueError(f"flower must be one of {FLOWER_KINDS}")
    g = art(f"mothers-day-tray/{kind}", height=h)
    b = g.bounds
    g = art(f"mothers-day-tray/{kind}", height=h, cx=x, cy=base + (b[3] - b[1]) / 2)
    return G.drop_small_holes(g, 0.8)


def engrave(title=TITLE, flowers=FLOWERS):
    if not 1 <= len(flowers) <= 5:
        raise ValueError("FLOWERS needs 1-5 entries")
    cx = FL / 2
    out = [G.text(title, FONT_T, TITLE_CAP, cx, TOP, "center", 1.0, max_w=FL - 90)]
    n = len(flowers)
    slot = min((FL - 60) / n, 150.0)
    h = FLOWER_H[n]
    top = TOP - 16.0
    base = top - h
    for i, (name, kind) in enumerate(flowers):
        x = cx + (i - (n - 1) / 2) * slot
        out.append(flower(kind, x, base, h))
        out.append(G.text(name, FONT_N, 12.0 if len(name) <= 2 else 8.0, x, base - 22.0, "center", 0.4,
                          max_w=slot - 12))
    return unary_union(out)


NOTES = "Profit-designed round 10 kit. REBUILT 2026-10-29 (audit 90: stick-figure flowers, a hydrangea made of a grid of clovers). The five flowers (daisy/coneflower bunch, hydrangea mophead, tulips, garden rose, cosmos) are now traced Codex botanical line drawings (art/mothers-day-tray/<flower>.png -> trace_art.py), bold ~2 mm outline art in the concept's vintage-botanical style, without its hatching (hatching would double the engraving and turn to mush at 2 mm).\n\nPrice $99 (was $69) is a guess; personalised engraved serving trays sell ~$45-95 on Etsy, birth-flower trays at the top of that. Cost (ESTIMATE, COSTING.md method, batch of 10): tray blank $17.00 + engraving 24.1 sq in $24.14 (two 82 mm flowers + 13 mm title, billed by bounding box) + care card $0.30 + box $4 + card fee $3.17 = $48.61, **50.9% margin at $99** (at the old $69: 25%). The old $69 relied on 0.4 mm hairline flowers that engrave cheaply but look like a child's drawing; proper botanicals cost ~$14 more of engraving. Nothing to cut on the material side (the bought tray is the material), so the flowers were sized down (82 mm for 2 children; 105 mm for 1) and then the price raised. **Extra children: +$10 each** (3 = $109, 4 = $119, 5 = $129; all stay at 52-55%).\n\n**Bought tray vs a laser-cut tray (checked 2026-10-29).** Keep the bought solid-wood tray. A flat-pack birch 6 mm tray (floor + 4 finger-jointed walls with hand-hold slots) costs ~$71 of material and cutting at the costing.py rates (the finger-joint cut length dominates) against $17 for a blank, would need the customer to glue a food-serving tray, and looks like ply, not the concept's solid maple with curved handles. The audit's own action is to keep it and find the supplier.\n\n**Vendor split.** No Pololu/Ponoko parts. Tray blanks from a wholesale supplier (to find: solid maple or beech ~16 x 11 in with hand-hold slots and a flat floor; set FL/FW to its inside floor), engraved by a shop that takes customer-supplied blanks (ask Pololu first; Abbott Trophies engraves blanks). The inside floor sits ~36 mm below the wall tops: the engraver must refocus (most CO2 beds can).\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Trays | Hardware supplier (wholesale blank) | Drop-ship to the engraver in cases |\n| Engrave the floor, wrap, ship | Fabricator or trophy shop (must accept customer-supplied blanks) | |\n| Per-order personalisation into the SVG | Andrew | A web order form that fills the parameters and re-runs `python run_kits.py mothers-day-tray` removes it |\n"


@product
def mothers_day_tray(title=TITLE, flowers=None):
    flowers = flowers or FLOWERS
    x0, y0 = -TL / 2, -TW / 2
    floor = Part("tray_floor_engraving", "maple_tray_blank", G.rrect(FL, FW, 6.0), engrave=engrave(title, flowers),
                 cut=False, thickness=FLOOR, poses=[Pose((x0 + WALL, y0 + WALL, 0.0))],
                 note="BOUGHT maple tray: engrave the inside floor only (the green outline is the floor inside the "
                      "walls, for alignment). Raise the laser focus by the floor height; the walls are 45 mm.")
    hh, hl, hz = 22.0, 96.0, 14.0            # hand-hold slot in each end wall
    comps = [Component("tray_side_wall", "box", (TL, WALL, TH), "maple",
                       [Pose((x0, y0, 0.0)), Pose((x0, -y0 - WALL, 0.0))])]
    for xe in (x0, -x0 - WALL):
        comps += [Component("tray_end_wall_low", "box", (WALL, FW, hz), "maple", [Pose((xe, y0 + WALL, 0.0))]),
                  Component("tray_end_wall_top", "box", (WALL, FW, TH - hz - hh), "maple",
                            [Pose((xe, y0 + WALL, hz + hh))]),
                  Component("tray_end_wall_side", "box", (WALL, (FW - hl) / 2, hh), "maple",
                            [Pose((xe, y0 + WALL, hz)), Pose((xe, y0 + WALL + (FW + hl) / 2, hz))])]
    names = ", ".join(f"{n} ({k})" for n, k in flowers)
    summary = (f"Mother's Day serving tray, {TL:.0f} x {TW:.0f} x {TH:.0f} mm ({TL / 25.4:.0f} x {TW / 25.4:.0f} in): a "
               f"bought solid maple tray with hand-hold slots, the inside floor engraved \"{title}\" over a botanical "
               f"line-art flower garden labelled {names}.")
    prod = Product(
        SLUG, "Mother's Day Garden Tray", 99, "gift", summary, [floor], components=comps,
        camera="top_3q", priority=1,
        hardware=[f"1 x solid maple serving tray about {TL / 25.4:.0f} x {TW / 25.4:.0f} x {TH / 25.4:.2f} in with "
                  "hand-hold slots (wholesale engraving blank), engraved inside"],
        assembly=["Nothing to assemble: unwrap the tray. Wipe with a damp cloth; hand wash only, no dishwasher. "
                  "A food-safe board oil now and then keeps the maple fresh."],
        sample_text=f"{title} / " + " / ".join(n for n, _ in flowers),
        personalization="TITLE (up to ~16 characters) and FLOWERS: 1-5 children, each a name or initial (names up "
                        "to ~10 characters) and a flower (daisy, hydrangea, tulip, rose or cosmos). +$10 per child beyond two.",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"maple_tray_blank": BLANK_COST}
    prod._max_mm = TL
    return prod
