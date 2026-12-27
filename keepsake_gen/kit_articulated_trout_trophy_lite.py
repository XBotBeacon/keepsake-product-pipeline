"""LITE kit of the articulated trout trophy (HERO + LITE tier, MODEL_QUEUE row 120): articulated-trout-trophy-lite.

The same trout, drawn by the hero's own code (kit_articulated_trout_trophy: outline, spots, scalloped saddle,
green lateral line, river-stone contours, serif plate lettering) at 2/3 size, as ONE stacked fish with no
mechanism:
  core     walnut 3.2  full silhouette, runs down into the stem (tab into the stone)
  front    birch 3     silhouette with brown-trout spots, fin rays, eye and mouth cut through (walnut shows)
  relief   walnut 3.2  scalloped dorsal saddle + dorsal fin with rays, eye ring, pectoral fin
  line     green 3     translucent lateral line (the one light-catching accent)
on a 3-layer walnut / birch river-stone base with a birch plate engraved with the angler's name and the catch line.
World: stone centred on x = 0, front toward -Y, z up, mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import kit_articulated_trout_trophy as H  # noqa: E402  (shared art; read-only reuse)
from award_plaque_common import min_gap, min_stroke  # noqa: E402,F401  (personalize.py geometry checks)
from kit_articulated_trout_trophy import min_stem  # noqa: E402,F401
from model import SLOT_CLEARANCE, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "articulated-trout-trophy-lite"
PRICE = 59           # HARD once reported (Step 0, see BUILD_NOTES.md)
WAL, BIR, GREEN = H.WAL, H.BIR, H.GREEN
T = H.T

L_FISH = 150.0
STEM_U, STEM_W = 0.56, 16.0
Z_MID = 80.0
STEM_X_W = 30.0                                     # stem world x: fish right, plate left (stones show)
# river-stone stack: three irregular pebbles, offset and overlapping (hero's pebble code), birch / walnut / birch
STONE_MATS = [BIR, WAL, BIR]
PEBBLES = [(-9.0, -2.0, 80.0, 25.0, 0.0, 9),     # bed, carries the plate slot
           (31.0, 6.0, 33.0, 16.5, -8.0, 14),    # walnut stone, stem slot (shows right of the plate)
           (34.0, 3.0, 15.0, 10.0, 12.0, 23)]    # birch cap stone round the stem
PLATE_LAYER = 0
PLATE_W, PLATE_R = 124.0, 4.0
PLATE_TAB_W = 30.0
PLATE_Y = -17.0
PLATE_DX = -50.0
LINES = [("name", 11.0, 9.5), ("catch", 9.5, 9.5)]   # engraved serif floor: caps >= 9.5 mm
LINE_GAP = 6.2                                       # keeps each line its own engraving box
NAME, CATCH = H.NAME, H.CATCH
MAX_LEN = dict(name=12, catch=18)
LONG = dict(name="JOHN OKAFOR", catch="29 IN GOLDEN TROUT")
EXTRAS = (2.25, "wood-glue sachet, 2 clear glue dots, 4 felt dots, 230 x 110 x 60 kraft kit box + stiffener, "
                "printed placement card")
BUDGET_STEPS = (1.0, 0.9, 0.8)


def check_text(name, catch):
    vals = dict(name=H.norm(name), catch=H.norm(catch))
    for k, v in vals.items():
        if not v:
            raise ValueError(f"{k} is required -> NEEDS_REVIEW")
        if len(v) > MAX_LEN[k]:
            raise ValueError(f"{k} '{v}' is {len(v)} characters, max {MAX_LEN[k]} -> NEEDS_REVIEW")
    H.check_text(vals["name"], vals["catch"], "")      # same charset / deny-list rules as the hero
    return vals


def wrap(s, cap, w_max):
    """The catch line as one line, or split at the EARLIEST space that lets both lines fit (so a length / weight
    lead-in such as "24 IN" sits over the species name)."""
    if H.line_width(s, cap, "catch") <= w_max:
        return [s]
    words = s.split(" ")
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        w = max(H.line_width(a, cap, "catch"), H.line_width(b, cap, "catch"))
        if w <= w_max:
            return [a, b]
    return None


def plate_lines(name, catch, k=1.0, w_max=PLATE_W - 10.0):
    vals = check_text(name, catch)
    cap_n = H.fit_cap(vals["name"], max(round(LINES[0][1] * k * 4) / 4, LINES[0][2]), LINES[0][2], w_max, "name")
    if cap_n is None:
        raise ValueError(f"name '{vals['name']}' does not fit the {w_max:.0f} mm plate at {LINES[0][2]} mm serif "
                         f"caps -> NEEDS_REVIEW")
    cl = wrap(vals["catch"], LINES[1][1], w_max)
    if cl is None:
        raise ValueError(f"catch '{vals['catch']}' does not fit two {w_max:.0f} mm lines at {LINES[1][1]} mm serif "
                         f"caps -> NEEDS_REVIEW")
    return [(vals["name"], cap_n, "name")] + [(t, LINES[1][1], "catch") for t in cl]


def plate_h(lines):
    return sum(c for _, c, _ in lines) + LINE_GAP * (len(lines) - 1) + 2 * 5.5


def plate_shape(h):
    pl = G.rrect(PLATE_W, h, PLATE_R)
    tab = box(PLATE_W / 2 - PLATE_TAB_W / 2, -T(BIR) + 0.3, PLATE_W / 2 + PLATE_TAB_W / 2, 1.0)
    return unary_union([pl, tab])


def plate_text(name, catch, k=1.0):
    """Name (11 mm, shrinks to 9.5) over the catch line (9.5 mm, wrapped onto two lines when long), Fraunces
    Medium opsz 9, unthickened. Plate height follows the line count."""
    lines = plate_lines(name, catch, k)
    h = plate_h(lines)
    y = h - 5.5
    geo = []
    for t, c, key in lines:
        y -= c
        geo.append(H.serif_line(t, c, PLATE_W / 2, y, key)[0])
        y -= LINE_GAP
    eng = unary_union(geo)
    if not G.rrect(PLATE_W, h, PLATE_R).buffer(-3.5).contains(eng):
        raise ValueError("plate text runs within 3.5 mm of the plate edge -> NEEDS_REVIEW")
    return eng, dict(name=lines[0][1], catch=lines[1][1], catch_lines=len(lines) - 1), h


_GEO = {}


def _fixed():
    if _GEO:
        return _GEO
    L = L_FISH
    fish = H.outline(L)
    st_top = sum(T(m) for m in STONE_MATS)
    tab_d = T(STONE_MATS[-1]) + T(STONE_MATS[-2]) - 0.3
    yb = Z_MID                                            # fish y = 0 -> world z
    xc = STEM_U * L
    st = box(xc - STEM_W / 2, (st_top - tab_d) - yb, xc + STEM_W / 2,
             fish.intersection(box(xc - 1, -L, xc + 1, L)).bounds[1] + 5)
    core = H.web_clean(unary_union([H.outline(L, mouth=False), st]))   # mouth cut in the front only
    sec = [dict(skin=fish, core=core, back=None)]
    rel = H.relief(L, sec, [], single=True, n_spots=5, line=(0.23, 0.65), pectoral=False, scallops=False,
                   spot_d=(3.6, 4.8), spot_low=-0.105, spot_keep=2.4, spot_seed=21,
                   score_fins=("dorsal", "anal"))[0]
    # stepped dorsal: a second, narrower walnut layer on top of the saddle (gently waved lower edge), so the
    # back reads in two steps under the raking light
    xs = [0.21 * L + i * 0.01 * L for i in range(35)]
    ln = [(x, H.lat_y(L, x) + 0.060 * L + 0.006 * L * math.sin(x / L * 38.0)) for x in xs]
    top = Polygon([(xs[0], L)] + ln + [(xs[-1], L)])
    step = top.intersection(rel["walnut"].buffer(-2.4)).difference(H.fin(L, "dorsal").difference(H.body(L)).buffer(1.6))
    step = H.web_clean(max(G.polys(step), key=lambda p: p.area))
    x_off = STEM_X_W - xc                                  # stem lands at world x = STEM_X_W
    W = (xc + x_off, yb)
    ly = H.layer_y()

    def pose(y):
        return [H._pose((xc, 0.0), W, 0.0, y)]
    parts = [
        Part("fish_core", WAL, core, poses=pose(ly["core"]),
             note="Walnut 3.2 trout silhouette + stem (tab into the stone)."),
        Part("fish_front", BIR, rel["front"], engrave=rel["score_front"], poses=pose(ly["front"]),
             note="Birch 3 front: spots, eye and mouth cut through (walnut shows); fin rays vector-scored. Glue on "
                  "the core."),
        Part("fish_relief", WAL, rel["walnut"], poses=pose(ly["relief"]),
             note="Walnut 3.2 dorsal saddle (stops at the dorsal fin) + eye ring. Glue on the front."),
        Part("fish_relief_step", WAL, step, poses=pose(ly["relief"] - T(WAL)),
             note="Walnut 3.2 second dorsal step, scalloped lower edge. Glue on the saddle on the card's guide line."),
        Part("fish_line", GREEN, rel["green"], poses=pose(ly["relief"]),
             note="Translucent green acrylic 3 lateral line. Clear glue dots, film off."),
    ]
    stem_world_x = W[0]
    px0 = stem_world_x + PLATE_DX - PLATE_W / 2
    slot = box(px0 + PLATE_W / 2 - (PLATE_TAB_W + 0.4) / 2, PLATE_Y - T(BIR) - SLOT_CLEARANCE,
               px0 + PLATE_W / 2 + (PLATE_TAB_W + 0.4) / 2, PLATE_Y + SLOT_CLEARANCE)
    t_fish = T(BIR) + T(WAL)
    stem_slot = box(stem_world_x - (STEM_W + 2 * SLOT_CLEARANCE) / 2, ly["core"] - T(WAL) - SLOT_CLEARANCE,
                    stem_world_x + (STEM_W + 2 * SLOT_CLEARANCE) / 2, ly["core"] + SLOT_CLEARANCE)
    sparts, _ = H.pebble_parts(PEBBLES, STONE_MATS, stem_slot, slot, PLATE_LAYER)
    parts += sparts
    _GEO.update(parts=parts, px0=px0, z_plate=sum(T(m) for m in STONE_MATS[:PLATE_LAYER + 1]),
                fixed_fab=H.fab(parts), t_fish=t_fish)
    return _GEO


def fab_max(price=None):
    price = PRICE if price is None else price
    return price * 0.5 - (price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - EXTRAS[0]


def build(name=NAME, catch=CATCH):
    """Posed parts for one order. Raises ValueError -> NEEDS_REVIEW on text that breaks the rules or the budget."""
    g = _fixed()
    for k in BUDGET_STEPS:
        eng, caps, h = plate_text(name, catch, k)
        plate = Part("plate", BIR, plate_shape(h), engrave=eng, poses=[Pose((g["px0"], PLATE_Y, g["z_plate"]),
                                                                           (90, 0, 0))],
                     note=f"Birch 3 name plate {PLATE_W:.0f} x {h:.0f} mm + tab, serif lines engraved (per order).")
        v = g["fixed_fab"] + H.fab([plate])
        if v <= fab_max() + 1e-9:
            break
    else:
        raise ValueError(f"parts cost ${v:.2f} > ${fab_max():.2f} budget (50% margin at ${PRICE}) -> NEEDS_REVIEW")
    ms, mg, mst = H.min_stroke(eng), H.min_gap(eng), H.min_stem(eng)
    if ms < H.MIN_HAIR - 1e-6 or mg < H.MIN_GAP - 1e-6 or mst < H.MIN_STEM - 1e-6:
        raise ValueError(f"engraving hairline {ms:.2f} / gap {mg:.2f} / stem {mst:.2f} mm under the engraved serif "
                         f"floor {H.MIN_HAIR} / {H.MIN_GAP} / {H.MIN_STEM} mm -> NEEDS_REVIEW")
    return g["parts"] + [plate], [], dict(caps=caps, eng=eng, fab=v, k=k, stroke=ms, gap=mg, stem=mst, plate_h=h)


def unit_cost(parts, n, price=PRICE):
    return H.unit_cost(parts, n, price, EXTRAS[0])


def lowest_price(parts, n=10):
    return H.lowest_price(parts, n, extras=EXTRAS[0])


@product
def articulated_trout_trophy_lite():
    parts, comps, info = build()
    dims = H.overall(parts)
    c10, v, fl = unit_cost(parts, 10)
    caps = info["caps"]
    prod = Product(
        SLUG, "Trout Trophy (Lite)", PRICE, "award",
        f"Stacked brown-trout trophy, about {dims[0]:.0f} x {dims[1]:.0f} x {dims[2]:.0f} mm "
        f"({dims[0] / 25.4:.1f} x {dims[1] / 25.4:.1f} x {dims[2] / 25.4:.1f} in): the articulated trout's art as "
        f"one walnut / birch fish with cut-through spots, a two-step walnut dorsal saddle, vector-scored fin rays and "
        f"a translucent green lateral line, on three stacked river-stone pebbles with a birch plate engraved in "
        f"Fraunces serif \"{NAME}\" / \"{CATCH}\".",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Wood-glue sachet (~3 ml), 2 clear glue dots (green line)", "4 felt dots (under the stone)",
                  "Printed placement card (full-size layer outlines)"],
        assembly=[
            "Peel the film off the green lateral line. The wood parts come off the laser finished.",
            "Glue the spotted birch front on the walnut core (edges flush; the core's stem hangs below). Clamp "
            "under a book for 20 minutes.",
            "Glue the walnut saddle (and eye ring) on the front, then the second walnut step on the saddle, edges on "
            "the card's guide lines; stick the green line on with the clear glue dots.",
            "Glue the three pebbles (birch bed, walnut stone, birch cap) on the card's outlines. Push the stem into "
            "the stem slot and the plate's tab into the plate slot, with a little glue. Felt dots under the stone.",
        ],
        sample_text=f"{NAME} / {CATCH}",
        personalization=f"Angler name (max {MAX_LEN['name']}) and catch line (free text, max {MAX_LEN['catch']}) "
                        f"engraved on the birch plate in Fraunces Medium serif capitals (unthickened) at {caps['name']} / "
                        f"{caps['catch']} mm (never under 9.5 mm; a long catch line wraps onto two lines). Brand, tournament, club and school names go to review.",
    )
    prod.process_notes = (
        f"LITE of articulated-trout-trophy (HERO + LITE tier). Price ${PRICE} (Step 0, HARD). Price is an estimate. "
        f"Same art code as the hero (kit_articulated_trout_trophy), fish at {L_FISH:.0f} mm, no mechanism.\n\n"
        f"Vendor split: ONE Ponoko order (vendors {{\"*\": \"Ponoko\"}}), costing.py Pololu-route rates as the "
        f"proxy, $50 Ponoko floor. 2 woods + 1 acrylic colour. No paint or stain.\n\n"
        f"Cost batch 10: fab ${v:.2f}, unit ${c10:.2f}, margin {(PRICE - c10) / PRICE * 100:.1f}%. "
        f"EXTRAS = {EXTRAS}.\n\n"
        f"## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
        f"| Order text checked, personalised plate DXF/SVG + packing slip (personalize.py --csv; brands, tournaments, "
        f"clubs, schools -> NEEDS_REVIEW.csv) | Automated |\n"
        f"| Cut + engrave all parts on one order, pack flat with glue, felt and card | Ponoko (fabricator) |\n"
        f"| Glue, felt, boxes, printed cards | Supplier -> fabricator, in bulk |\n"
        f"| Glue the fish layers, stack the stone | Customer |\n\n"
        f"Still needs Andrew's hands: uploading the order folder to Ponoko and approving NEEDS_REVIEW rows.\n")
    return prod


if __name__ == "__main__":
    parts, _, info = build()
    print("dims", H.overall(parts), "parts", len(parts))
    rows = H.cost_rows(parts)
    for r in rows:
        print(f"{r['part']:12} {r['material']:15} {r['sqin']:6.1f} sqin mat ${r['mat']:.2f} cut {r['cut_in']:6.1f} in "
              f"${r['cut']:.2f} eng {r['eng_sqin']:.2f}")
    print("min web", round(min(H.min_web(p.shape) for p in parts), 2), "hair", round(info["stroke"], 2), "stem", round(info["stem"], 2),
          "gap", round(info["gap"], 2), "caps", info["caps"])
    for kw in ({}, LONG):
        p_, _, i_ = build(**kw)
        rr = H.cost_rows(p_)
        c10, v, fl = unit_cost(p_, 10)
        c1, _, _ = unit_cost(p_, 1)
        print(f"[{kw.get('name', 'default')}] ${PRICE}: fab ${v:.2f} (max ${fab_max():.2f}) k {i_['k']} caps "
              f"{i_['caps']} eng {sum(r['eng_sqin'] for r in rr):.2f} sqin cut {sum(r['cut_in'] for r in rr):.0f} in "
              f"batch10 ${c10:.2f} -> {(PRICE - c10) / PRICE * 100:.1f}% (floor {'binding' if fl else 'not binding'}) "
              f"single ${c1:.2f} -> {(PRICE - c1) / PRICE * 100:.1f}%  lowest 50% ${lowest_price(p_)}")
