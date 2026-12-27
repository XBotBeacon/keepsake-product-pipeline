"""Niche kit (2027-02, camera clubs): Image of the Year plaque (MODEL_QUEUE row 92).

Variant of the shared award plaque family (award_plaque_common.py, cluster C2 of build_priority_61; lead kit
truck-championship-class-plaque). The concept has no raised icon and a different top: a birch board whose top
rises from notched shoulders into a broad centre dome, a walnut header that fills the top (lip showing) with the
title engraved straight across, a raised birch title tab (pill) carrying the image title, then the maker, an
engraved rule and the club. So this kit lays out its own parts here and reuses only the common module's lettering,
measuring and cost functions (A.build and the other variants are not touched).

Concept: 09_Ideabook/image_queue/out/concept/camera-club-image-plaque/main.png: walnut header "IMAGE OF THE YEAR",
birch tab "Heron at First Light", then "Thomas E. Kwan", a rule, "Riverside Camera Club". No camera-maker marks.

Parts (3 laser parts, 2 materials, 1 vendor: Ponoko, one order):
  board    birch 3, 190 x 150, domed top, notched shoulders and bottom corners. Maker, rule, club engraved.
  header   walnut 3.2, fills the top 4 mm inside the edge, title engraved straight across (per order).
  tab      birch 3, 178 x 32 pill, image title engraved (per order).
Bought: glue sachet, 4 felt dots, sawtooth hanger. The customer glues the header and tab on.

All lines are bold capitals (ALL CAPS accepted at planning, build_priority_61 rank 9; the concept's italic title is
set in the same capitals). Header 13 mm, image title 12 mm, maker and club 11 mm natural width, each condensing /
shrinking to 10 mm.

World: board centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as A  # noqa: E402
import costing  # noqa: E402
import geom as G  # noqa: E402
from award_plaque_common import Line, PlaqueSpec, min_gap, min_stroke, min_web  # noqa: E402,F401
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "camera-club-image-plaque"
HEADER = "IMAGE OF THE YEAR"
HEADERS = ("IMAGE OF THE YEAR", "PRINT OF THE YEAR", "BEST IN SHOW", "MOST IMPROVED")
TITLE, NAME, CLUB = "Heron at First Light", "Thomas E. Kwan", "Riverside Camera Club"     # concept text
PRICE = 74

BW, BH = 190.0, 150.0
SHOULDER = 18.0                 # dome rise above the shoulders
DOME_HALF = 0.30 * BW           # dome half-span at the shoulder line
FILLET = 6.0                    # concave fillet where the dome meets the shoulders
RN = 8.0                        # concave notches at the shoulders and bottom corners
LIP = 4.0                       # birch showing outside the walnut header
BAND_Y0 = 106.5                 # header lower edge
TAB = (6.0, 64.0, BW - 6.0, 96.0)   # title tab x0, y0, x1, y1 on the board
H_LINE = Line("header", 13.0, 10.0, BAND_Y0 + 6.0, 999.0, ("wide", "cond"))
T_LINE = Line("title", 12.0, 10.0, 10.0, 160.0, ("wide", "cond"))                 # base in the tab's own frame
LINES = [Line("name", 11.0, 10.0, 45.0, 176.0, ("wide", "cond")),
         Line("club", 11.0, 10.0, 20.0, 176.0, ("wide", "cond"))]
RULE = (37.5, 140.0, 2.5)       # engraved divider: y centre, length, thickness
EDGE = 3.5

# PlaqueSpec only carries the materials, price, extras and margin budget (A.build is not used by this kit)
SPEC = PlaqueSpec(SLUG, BW=BW, BH=BH, price=PRICE)

HW_COST, BOX = SPEC.hw_cost, SPEC.box_cost
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 220 x 190 flat mailer + "
          "placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
FAB_MAX = SPEC.fab_max
MB, MW = SPEC.MB, SPEC.MW
tb = T(MB)

# long case: 21-character header, 21-character image title, 20-character maker, 22-character club
LONG = dict(header="BEST IN SHOW - NATURE", title="Fog Over the Old Pier", name="Alejandro Villanueva",
            club="North Shore Photo Club")


def board_shape():
    ys = BH - SHOULDER
    r = (DOME_HALF ** 2 + SHOULDER ** 2) / (2 * SHOULDER)
    cy = BH - r
    a = math.atan2(ys - cy, DOME_HALF)
    pts = [(BW / 2 + r * math.cos(t), cy + r * math.sin(t))
           for t in (a + (math.pi - 2 * a) * i / 120 for i in range(121))]
    g = unary_union([box(0.0, 0.0, BW, ys), Polygon(pts + [(BW / 2 - DOME_HALF, ys - 1.0), (BW / 2 + DOME_HALF, ys - 1.0)])
                     .buffer(0)])
    g = g.buffer(FILLET, join_style=1).buffer(-FILLET, join_style=1).intersection(box(0.0, 0.0, BW, BH))
    for c in ((0.0, ys), (BW, ys), (0.0, 0.0), (BW, 0.0)):
        g = g.difference(Point(c).buffer(RN, quad_segs=24))
    return max(G.polys(g), key=lambda q: q.area).simplify(0.02)


def band_shape():
    g = board_shape().buffer(-LIP, join_style=1).intersection(box(0.0, BAND_Y0, BW, BH))
    g = g.buffer(-2.0, join_style=1).buffer(2.0, join_style=1)
    return max(G.polys(g), key=lambda q: q.area).simplify(0.02)


def tab_shape():
    x0, y0, x1, y1 = TAB
    r = (y1 - y0) / 2
    return LineString([(r, r), (x1 - x0 - r, r)]).buffer(r, quad_segs=24).simplify(0.02)


def _fit_in(ls, s, region, cx):
    """First candidate (nominal, then condensed / shrinking) whose line sits inside region (centred at cx)."""
    s = A.norm(s)
    if not s:
        raise ValueError(f"{ls.key} is required")
    for cap, mode in A.candidates(ls.cap, ls.cmin, ls.modes):
        if A.line_width(s, cap, mode) > ls.width + 1e-6:
            continue
        g = A.flat_line(s, cap, mode, cx, ls.base + (ls.cap - cap) / 2)
        if region.contains(g):
            return g, (cap, mode)
    raise ValueError(f"{ls.key} '{s}' does not fit at >= {ls.cmin} mm caps -> NEEDS_REVIEW")


def build(header=HEADER, title=TITLE, name=NAME, club=CLUB):
    """Personalised parts (board, header, tab). Raises ValueError -> NEEDS_REVIEW."""
    board, band, tab = board_shape(), band_shape(), tab_shape()
    caps, geo = {}, []
    for ls, s in zip(LINES, (name, club)):
        g, caps[ls.key] = _fit_in(ls, s, board.buffer(-EDGE), BW / 2)
        geo.append(g)
    y, length, t = RULE
    geo.append(LineString([(BW / 2 - length / 2 + t / 2, y), (BW / 2 + length / 2 - t / 2, y)]).buffer(t / 2, quad_segs=8))
    eng = unary_union(geo)
    heng, caps["header"] = _fit_in(H_LINE, header, band.buffer(-2.5), BW / 2)
    teng, caps["title"] = _fit_in(T_LINE, title, tab.buffer(-2.5), (TAB[2] - TAB[0]) / 2)
    tab_on = affinity.translate(tab, TAB[0], TAB[1])
    if eng.intersects(tab_on.buffer(4.0)) or eng.intersects(band.buffer(2.0)) or tab_on.buffer(4.0).intersects(band):
        raise ValueError("text runs under the tab / header")
    if not board.buffer(-EDGE).contains(eng):
        raise ValueError(f"engraving runs within {EDGE} mm of the board edge")
    hx0, hz0 = band.bounds[:2]
    lband, lheng = affinity.translate(band, -hx0, -hz0), affinity.translate(heng, -hx0, -hz0)
    v = A.fab([Part("board", MB, board, engrave=eng), Part("header", MW, lband, engrave=lheng),
               Part("tab", MB, tab, engrave=teng)])
    if v > FAB_MAX + 1e-9:
        raise ValueError(f"parts cost ${v:.2f} > ${FAB_MAX:.2f} budget (50% margin at ${PRICE:.0f}) -> NEEDS_REVIEW")
    x0 = -BW / 2
    out = [
        Part("board", MB, board, engrave=eng, poses=[upright(x0, 0.0, 0.0)],
             note="Birch 3 board: maker, rule and club engraved (per order)."),
        Part("header", MW, lband, engrave=lheng, poses=[upright(x0 + hx0, -tb, hz0)],
             note=f"Walnut 3.2 header, title engraved (per order). Glue to the top, a {LIP:.0f} mm birch lip showing "
                  f"outside it."),
        Part("tab", MB, tab, engrave=teng, poses=[upright(x0 + TAB[0], -tb, TAB[1])],
             note="Birch 3 title tab, image title engraved (per order). Glue centred under the header (placement "
                  "card)."),
    ]
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose((-20.0, 0.0, BH - 40.0))], note="included: self-adhesive sawtooth hanger")]
    return out, comps, dict(caps=caps, fab=v)


def unit_cost(parts, n, price=PRICE):
    return A.unit_cost(SPEC, parts, n, price)


def cost_rows(parts):
    return A.cost_rows(parts)


@product
def camera_club_image_plaque():
    parts, comps, info = build()
    board, band, tab = parts
    ms = min(min_stroke(p.engrave) for p in parts)
    mg = min(min_gap(p.engrave) for p in parts)
    mw = min(min_web(p.shape) for p in parts)
    assert ms >= A.MIN_STROKE, f"engraved stroke {ms:.2f} mm < {A.MIN_STROKE} mm"
    assert mg >= A.MIN_GAP, f"inner gap {mg:.2f} mm < {A.MIN_GAP} mm"
    assert mw >= A.MIN_WEB, f"web {mw:.2f} mm < 2 mm"
    tt, nm, cl = (A.norm(x) for x in (TITLE, NAME, CLUB))
    caps = info["caps"]
    prod = Product(
        SLUG, "Camera Club Image of the Year Plaque", PRICE, "corporate",
        f"Camera club award plaque, {BW:.0f} x {BH:.0f} x {tb * 2 + 0.2:.0f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): birch plaque with a domed top and notched corners, a walnut header engraved "
        f"\"{HEADER}\", a raised birch title tab with the image title (\"{tt}\"), and the maker, a rule and the club "
        f"engraved below (\"{nm}\" / \"{cl}\"). Hangs on a wall or stands on a shelf.",
        parts, components=comps, camera="front_3q", stand="table", lean=10.0, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Printed placement card (generic) showing the header and title tab positions full size"],
        assembly=[
            f"Lay the birch board face up. Dry-fit the walnut header on the top: its edge {LIP:.0f} mm inside the "
            "board edge all round the dome and shoulders.",
            "Spread a thin layer of glue on the back of the header 3 mm clear of its edges, press it in place and "
            "wipe off any squeeze-out with a damp cloth.",
            "Lay the placement card over the board and glue the birch title tab centred under the header the same "
            "way, level with the rule.",
            "Put a book on top for 1 hour. Wall: stick the sawtooth hanger centred on the back, about 40 mm below "
            "the top. Shelf: stick the felt dots on the back corners and lean it against the wall. Indoor use only.",
        ],
        sample_text=f"{HEADER} / {tt} / {nm} / {cl}",
        personalization="Header title (e.g. IMAGE OF THE YEAR), the image title, the maker's name and the club, all "
                        "engraved in bold capitals. Header 13 mm caps, image title 12 mm, maker and club 11 mm, each "
                        "condensing and shrinking to 10 mm; image title up to 160 mm (about 21 characters), maker and "
                        "club up to 176 mm (about 22 characters). Longer lines go to review.",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    prod.process_notes = (
        f"Niche list: camera clubs (build_priority_61 rank 9; variant of the shared award plaque, "
        f"award_plaque_common.py lettering / measuring / cost, own layout). Price ${PRICE}.\n\n"
        f"Birch 3 board {BW:.0f} x {BH:.0f} mm; walnut 3.2 header ({HEADER}, {caps['header'][0]} mm "
        f"{caps['header'][1]}); birch 3 title tab {TAB[2] - TAB[0]:.0f} x {TAB[3] - TAB[1]:.0f} mm. Engraving Outfit "
        f"SemiBold capitals (OFL): title {caps['title'][0]} mm {caps['title'][1]}, maker {caps['name'][0]} mm "
        f"{caps['name'][1]}, club {caps['club'][0]} mm {caps['club'][1]}, rule {RULE[1]:.0f} x {RULE[2]} mm. Narrowest "
        f"engraved stroke {ms:.2f} mm, narrowest inner gap {mg:.2f} mm, narrowest cut web {mw:.2f} mm. Billed "
        f"engraving {eng:.2f} sq in.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit "
        f"${c1:.2f}. Long ({LONG['header']} / {A.norm(LONG['title'])} / {A.norm(LONG['name'])} / "
        f"{A.norm(LONG['club'])}): fab ${vl:.2f}, batch 10 ${cl10:.2f}, {(PRICE - cl10) / PRICE * 100:.1f}%. "
        f"EXTRAS = {EXTRAS}.\n")
    return prod
