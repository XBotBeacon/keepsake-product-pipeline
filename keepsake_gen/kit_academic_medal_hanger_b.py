"""Price-policy-B (simplified) version of the held academic-medal-hanger (MODEL_QUEUE row 133): academic medal
hanger B, "AVA PATEL" / "Academic Team" / "2024-2027".

Design: 09_Ideabook/reshoot_b/RESHOOT_B_academic-medal-hanger.md. Look target: the held concept
09_Ideabook/image_queue/out/concept/academic-medal-hanger/main.png as changed by the B brief (no B concept yet):
  - 200 x 100 mm (held 230 x 110), 5 hooks (held 7), no centre puck, smaller type (12 / 9.5 / 9.5 mm caps);
  - the engraved open book becomes a RAISED pale birch 3 book piece glued on the crown (a third visible layer),
    with a few engraved page lines;
  - line 2 reads "Academic Team" (no programme names).
Kept from the held kit's mid-build review: crisp char edge, recessed charred engraving, slim J-hooks on the bar face,
V ribbons with no poke-through, relief medal props (not included), the flared crown and symmetric ends.

The held kit's files are never imported or edited: what this kit needs is copied here.

Wall mount: HIDDEN and flush (no ears, no tabs, no visible screws). Two keyholes are cut through the birch bar
behind the header; two small 6 mm birch spacers near the bar's ends float the walnut header 6 mm in front of the
bar, so the screw heads ride in that hidden shadow gap, covered by the header (no centre puck).

Layer stack (back -> front, wall at y = 0, front toward -Y):
  bar            birch 6    y  0 .. -6      196 x 50, keyholes, 5 hook mortises (25 mm visible under the header)
  spacers x2     birch 6    y -6 .. -12     hidden spacers (shadow gap behind the header)
  header         walnut 3.2 y -12 .. -15.2  arch + crown, 3 engraved lines
  book           birch 3    y -15.2 .. -18.2 raised open book on the crown, engraved page lines
  hooks x5       birch 6    stand out of the bar face to y = -20 (tabs pass through the mortises to the wall)
Medals and ribbons are the customer's own: 3D display props, NOT in the kit or the BOM.

Coordinates: x 0..200 left to right, y 0..100 bottom (bar bottom) to top (crown top), mm.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

ROOT_RAW = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
ROOT = os.path.normcase(os.path.abspath(ROOT_RAW))
SLUG = "academic-medal-hanger-b"
for _d in (os.path.join(ROOT_RAW, "06_Production_Files", SLUG), os.path.join(ROOT_RAW, "05_3D_Models", SLUG)):
    assert os.path.normcase(os.path.abspath(_d)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"

NAME, TEAM, YEARS = "AVA PATEL", "Academic Team", "2024-2027"

MB, MW, MK = "birch_6", "walnut_3", "birch_3"
tB, tW, tK = T(MB), T(MW), T(MK)
FONT = "clean_bold"            # Outfit SemiBold (OFL): the concept's heavy geometric sans (rule 14: concept font wins)

# ------------------------------------------------------------------ dimensions (mm)
W = 200.0
BAR_H = 50.0                   # bar top hidden behind the header
BAR_INSET = 2.0                # bar ends sit 2 mm inside the header's ends (no birch sliver past the header)
HDR_Y0, TOP = 25.0, 100.0      # 25 mm of bar shows under a 75 mm header (concept: about 1/3)
END_TOP = 58.9                 # header ends (held 64.5 of 27..110, scaled)
CROWN_BASE_X, CROWN_BASE_Y = 64.0, 79.2   # where the sweep meets the crown's flare (left side)
CROWN_NECK = (72.6, 88.0)      # narrowest point of the crown's concave side (left)
CROWN_LOBE = (66.6, 95.6)      # the top lobe flares 6 mm back out past the neck (B midcheck fix 3)
CROWN_CX, CROWN_DIP = W / 2, 1.4
N_HOOK, HOOK_PITCH = 5, 38.0
MORT_Y0, MORT_H = 7.0, 8.0     # hook mortise in the bar (6 x 8 tab)
KEY_X, KEY_Y, KEY_D, KEY_SLOT_W, KEY_TRAVEL = (44.0, 156.0), 33.0, 10.0, 4.6, 8.0
PAD_W, PAD_H, PAD_Y0, PAD_CX = 12.0, 16.0, 30.0, (20.0, 180.0)   # plain spacers outboard of the keyholes
# text (caps mm, baseline y)
NAME_CAP, NAME_BASE, NAME_MAXW, NAME_TRK = 12.0, 59.2, 120.0, 0.55
TEAM_CAP, TEAM_BASE, TEAM_MAXW, TEAM_TRK = 9.5, 44.4, 170.0, 0.3
YEARS_CAP, YEARS_BASE, YEARS_MAXW, YEARS_TRK = 9.5, 29.5, 110.0, 0.65
MIN_CAP = 9.5                  # engraved-caps floor (brief 2026-12-24)
BOLD = 0.30                    # outward offset: the concept letters are heavier than Outfit SemiBold
MIN_STEM, MIN_GAP = 1.7, 0.7   # engraved >= 9 mm caps floor (MODEL_BUILD_BRIEF_NICHE)
BOOK_K = 1.0                   # raised book scale (46 x 22 mm)
BOOK_C = (W / 2, 76.4)         # book local origin (spine bottom) on the header
BOOK_LINE = 0.85               # thin engraved page lines on the raised book (B midcheck: 0.8-1 mm scored look)
HOOK_LIP_TOP, HOOK_BACK_TOP, HOOK_OUT, HOOK_CH = 19.0, 15.0, 14.0, 6.0

PRICE = 66
HW_COST = 0.95        # ESTIMATE: 2 pan-head screws #8 x 1-1/4 in + 2 wall anchors 0.30, wood-glue sachet 0.30,
#                       printed card with drilling template 0.05, 2 felt bumpers 0.30
BOX = 1.50            # ESTIMATE: 230 x 110 x 30 mm flat kraft mailer box with card insert
EXTRAS = (round(HW_COST + BOX, 2), "2 screws + anchors, glue sachet, 2 felt bumpers, card, 230x110x30 kraft mailer")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
BAND = (20.0, 44.0)   # 09_Ideabook/niche_batches/batch_44.csv row "Academic decathlon competitors": US$20-44

DENY = re.compile(r"\b(UNIVERSITY|UNIV|COLLEGE|STATE|INSTITUTE|ACADEMY|SCHOOL|HIGH|HS|PREP|ISD|USD|USAD|"
                  r"DECATHLON|U OF|NAQT|LLC|INC)\b", re.I)


# ------------------------------------------------------------------ measuring
def min_stroke(geom, lo=0.3, hi=2.4):
    """Narrowest stroke (mm): largest 2r such that an opening with radius r loses nothing but corner tips."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def min_gap(geom, box):
    """Narrowest unengraved gap (mm) inside the text block's box."""
    return min_stroke(box.difference(geom), 0.1, 2.0)


def fit_cap(s, cap, max_w, trk=0.0):
    g = G.text(s, FONT, cap, 0, 0, "left", trk)
    w = 0 if g.is_empty else g.bounds[2] - g.bounds[0]
    return cap * min(1.0, max_w / w) if w > 0 else cap


# ------------------------------------------------------------------ geometry
def smooth(g, r_in, r_out):
    """Close concave corners with r_in, round convex corners with r_out."""
    g = g.buffer(r_in, quad_segs=12).buffer(-r_in, quad_segs=12)
    return g.buffer(-r_out, quad_segs=12).buffer(r_out, quad_segs=12)


def _bez(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def header_outline():
    """Held concept outline, scaled to 200 x 75: a wide, low arch with a small rounded step at each end, a convex
    sweep to the crown's base, and a crown that flares out of it (concave sides) to two lobes with a shallow dip
    over the book's spine. Built from the left half and mirrored, so both ends are identical."""
    def sweep(x):
        f = min(1.0, max(0.0, (x - 4.0) / (CROWN_BASE_X - 4.0)))
        return END_TOP + (CROWN_BASE_Y - END_TOP) * (1 - (1 - f) ** 1.6)
    left = [(0.0, HDR_Y0), (0.0, END_TOP - 4.5), (4.0, END_TOP - 2.2)]
    left += [(x, sweep(x)) for x in [4.0 + i * (CROWN_BASE_X - 4.0) / 40 for i in range(41)]]
    cx = CROWN_CX
    (nx, ny), (lx, ly) = CROWN_NECK, CROWN_LOBE
    left += _bez((CROWN_BASE_X, CROWN_BASE_Y), (nx - 0.9, CROWN_BASE_Y + 0.5), (nx, ny))[1:]
    left += _bez((nx, ny), (nx + 0.5, (ny + ly) / 2 + 0.9), (lx, ly))[1:]
    left += _bez((lx, ly), (lx - 0.35, TOP), (lx + 7.0, TOP))[1:]
    left += _bez((lx + 7.0, TOP), (cx - 9.5, TOP + 0.35), (cx, TOP - CROWN_DIP))[1:]
    right = [(2 * cx - x, y) for (x, y) in reversed(left)]
    g = Polygon(left + right[1:]).buffer(0)
    g = smooth(g, 2.2, 1.8)
    return max(G.polys(g), key=lambda q: q.area)


def _book_local():
    """Open book (local, spine bottom at the origin, ~46 x 23 mm unscaled), recut after the B mid-build review:
    two page tops that arch up and dip to the centre spine, a shallow V bottom, and a 1.2 mm cover lip stepping out
    at the bottom corners. Crisp outline (0.3 mm corner rounding only). Engraved lines are thin (BOOK_LINE):
    2 page lines per page that follow the page-top curve, 2 page-stack lines along the bottom, and the spine."""
    top = _bez((0, 17.0), (-5.5, 22.0), (-12.5, 21.0), 20)[:-1] + _bez((-12.5, 21.0), (-18.5, 20.2), (-21.8, 18.6), 16)
    bot = _bez((-23.0, 2.0), (-11.0, 1.4), (0, -0.8), 24)
    half = Polygon(top + [(-21.8, 5.2), (-23.0, 4.6)] + bot).buffer(0)
    solid = unary_union([half, affinity.scale(half, -1, 1, origin=(0, 0))]).buffer(0)
    solid = solid.buffer(0.3, join_style="mitre").buffer(-0.6, quad_segs=6).buffer(0.3, quad_segs=6)
    hw = BOOK_LINE / 2 / BOOK_K
    lines = []
    for d in (4.0, 7.8):                                        # page lines: the page top shifted down
        pts = [(x, y - d) for (x, y) in top if -19.6 <= x <= -2.6]
        lines.append(LineString(pts).buffer(hw, quad_segs=6))
    for d in (1.8, 3.4):                                        # page stack along the bottom
        pts = [(x, y + d) for (x, y) in bot if -20.8 <= x <= -1.6]
        lines.append(LineString(pts).buffer(hw, quad_segs=6))
    half_l = unary_union(lines)
    spine = LineString([(0, 1.6), (0, 15.4)]).buffer(hw, quad_segs=6)
    lines = unary_union([half_l, affinity.scale(half_l, -1, 1, origin=(0, 0)), spine]).intersection(
        solid.buffer(-0.9))
    return solid, lines


def book():
    solid, lines = _book_local()
    f = lambda g: affinity.translate(affinity.scale(g, BOOK_K, BOOK_K, origin=(0, 0)), BOOK_C[0], BOOK_C[1])
    return f(solid).buffer(0), f(lines).buffer(0)


def hook_xs():
    return [W / 2 + (i - (N_HOOK - 1) / 2) * HOOK_PITCH for i in range(N_HOOK)]


def bar_shape():
    out = G.rrect(W - 2 * BAR_INSET, BAR_H, 4.0, BAR_INSET, 0.0)
    cl = SLOT_CLEARANCE
    morts = [G.rect(tB + cl, MORT_H + cl, x - (tB + cl) / 2, MORT_Y0 - cl / 2) for x in hook_xs()]
    keys = []
    for x in KEY_X:
        keys += [G.circle(x, KEY_Y, KEY_D / 2, 48),
                 G.rrect(KEY_SLOT_W, KEY_TRAVEL + KEY_SLOT_W / 2, KEY_SLOT_W / 2 - 0.01,
                         x - KEY_SLOT_W / 2, KEY_Y)]
    return out.difference(unary_union(morts + keys))


def pad_shape():
    """6 mm birch spacer (local 0..PAD_W, 0..PAD_H). The screw heads ride in the 6 mm shadow gap behind the
    header, so the spacers need no cavity; they sit outboard of the keyholes, near the header's ends."""
    return G.rrect(PAD_W, PAD_H, 3.0)


def hook_shape():
    """Side profile of one J-hook, (u, v): u = distance out from the wall (bar back), v = bar y.
    A tab in the bar's mortise, a back leg on the bar face, a round-bottomed J whose curl just clears the bar's
    bottom edge, and a slim upright front lip with a rounded top (same laminated shape as the held kit)."""
    tab = G.rect(tB, MORT_H, 0, MORT_Y0)
    body = G.rect(HOOK_OUT, HOOK_LIP_TOP + 1.5, tB, -1.5)
    c0 = tB + HOOK_OUT - 4.0 - HOOK_CH
    chan = unary_union([G.rect(HOOK_CH, 40.0, c0, 7.0), G.circle(c0 + HOOK_CH / 2, 7.0, HOOK_CH / 2, 48)])
    back_cut = G.rect(c0 - tB, 40.0, tB, HOOK_BACK_TOP)
    g = unary_union([tab, body]).difference(chan).difference(back_cut)
    g = g.buffer(-1.8, quad_segs=12).buffer(1.8, quad_segs=12)
    curl = G.rect(6.0, 6.0, tB + HOOK_OUT - 6.0, -1.5).difference(G.circle(tB + HOOK_OUT - 6.0, 4.5, 6.0, 64))
    g = unary_union([g.difference(curl), tab])
    return max(G.polys(g.buffer(0)), key=lambda q: q.area)


def _line(s, cap, base, max_w, trk):
    c = fit_cap(s, cap, max_w, trk)
    if c < MIN_CAP - 1e-6:
        raise ValueError(f"'{s}' too long: letters would be {c:.1f} mm (< {MIN_CAP} mm)")
    g = G.text(s, FONT, c, W / 2, base, "center", trk * c / cap).buffer(BOLD, join_style=1)
    return g, c


def text_geom(name=NAME, team=TEAM, years=YEARS):
    name, team, years = name.strip().upper(), team.strip(), years.strip()
    for s in (name, team):
        if DENY.search(s):
            raise ValueError(f"'{s}': school / organisation / programme names go to review (trade-dress rule)")
    if not re.fullmatch(r"[0-9]{4}([-\u2013][0-9]{4})?|[A-Za-z0-9 .'&-]{1,14}", years):
        raise ValueError(f"years line '{years}' not allowed")
    a, c1 = _line(name, NAME_CAP, NAME_BASE, NAME_MAXW, NAME_TRK)
    b, c2 = _line(team, TEAM_CAP, TEAM_BASE, TEAM_MAXW, TEAM_TRK)
    c, c3 = _line(years, YEARS_CAP, YEARS_BASE, YEARS_MAXW, YEARS_TRK)
    return unary_union([a, b, c]), (c1, c2, c3), (a, b, c)


def build(name=NAME, team=TEAM, years=YEARS):
    """All laser parts (header personalised). Raises ValueError when a layout rule fails (-> NEEDS_REVIEW)."""
    hdr = header_outline()
    txt, caps, lines = text_geom(name, team, years)
    bk, bk_lines = book()
    if not hdr.buffer(-4.0).contains(txt):
        raise ValueError("engraving runs within 4 mm of the header edge")
    if not hdr.buffer(-2.0).contains(bk):
        raise ValueError("raised book runs within 2 mm of the crown edge")
    if txt.distance(bk) < 4.0:
        raise ValueError("name runs into the raised book")
    for ln in lines:
        if min_stroke(ln) < MIN_STEM:
            raise ValueError(f"engraved stem {min_stroke(ln):.2f} mm < {MIN_STEM}")
    X0 = -W / 2
    bx0, by0 = bk.bounds[0], bk.bounds[1]
    bk_local = affinity.translate(bk, -bx0, -by0)
    bl_local = affinity.translate(bk_lines, -bx0, -by0)
    parts = [
        Part("bar", MB, bar_shape(), poses=[upright(X0, 0.0, 0.0)],
             note="Birch 6 mm bar: outline, 5 hook mortises, 2 keyholes (hidden behind the header)."),
        Part("spacer", MB, pad_shape(),
             poses=[upright(X0 + x - PAD_W / 2, -tB, PAD_Y0) for x in PAD_CX],
             note="Birch 6 mm spacer; one near each end of the bar, outboard of the keyholes."),
        Part("header", MW, hdr, engrave=txt, poses=[upright(X0, -2 * tB, 0.0)],
             note="Walnut 3.2 header: arch + crown outline; engrave the name, team and years."),
        Part("book", MK, bk_local, engrave=bl_local, poses=[upright(X0 + bx0, -2 * tB - tW, by0)],
             note="Birch 3 mm raised open book: engrave the spine and page lines; glued on the header's crown."),
        Part("hook", MB, hook_shape(),
             poses=[Pose((X0 + x + tB / 2, 0.0, 0.0), (90, 0, -90)) for x in hook_xs()],
             note="Birch 6 mm J-hook (side profile); its tab presses into a mortise in the bar."),
    ]
    return parts, dict(caps=caps, book_xy=(bx0, by0))


def components():
    X0 = -W / 2
    comps = []
    for x in KEY_X:
        comps.append(Component(f"screw_head_{int(x)}", "cyl", (4.0, 2.4), "brushed_alu",
                               [Pose((X0 + x, -tB - 0.3, KEY_Y + KEY_TRAVEL), (90, 0, 0))],
                               note="included: #8 pan-head screw (hidden)"))
    # display props (the customer's own medals + ribbons: NOT included, NOT in the BOM) are built with relief faces
    # and V-loop ribbons by academic_medal_hanger_b_blender.py, from props_relief.json
    return comps


# ------------------------------------------------------------------ cost (costing.py method, mirrored per part)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        mat = (maxx - minx) / 25.4 * (maxy - miny) / 25.4 / 144 * costing.WASTE * sqft
        cut_in = (p.shape.boundary.length + sum(ln.length for ln in p.open_cuts)) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        q = p.qty
        rows.append(dict(part=p.name, material=p.material, qty=q, mat=mat * q, cut_in=cut_in * q,
                         cut=cut_in * cut_rate * q, eng_sqin=eng_sqin * q,
                         eng=eng_sqin * costing.ENGRAVE_PER_SQIN * q,
                         sqin=(maxx - minx) * (maxy - miny) / 645.16 * q))
    return rows


def unit_cost(parts, price=PRICE, n=10):
    fab = sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    mats = {p.material for p in parts}
    floor = costing.ROUTE_MIN["Pololu"] + costing.ROUTE_MIN_EXTRA_MAT["Pololu"] * (len(mats) - 1)
    return max(fab * n, floor) / n + EXTRAS[0] + fee, fab


TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> name / team / years -> `personalize.py --csv` writes the personalised header file + packing slip | Store automation | Only the header changes per order. School, college, academy, state, programme or organisation names, lines that would drop under 9.5 mm caps, or strokes under 1.7 mm go to NEEDS_REVIEW.csv |
| Cut the birch bar, 2 spacers and 5 hooks; cut + engrave the walnut header and the birch book; pack flat with the hardware bag | Fabricator (one laser order: birch 6, birch 3, walnut 3) | Off the laser finished: no stain, no paint |
| Screws + anchors, glue sachet, felt bumpers, mailer + card | Hardware supplier, drop-shipped to the fabricator | Stock catalogue items |
| Glue the 2 spacers to the bar, glue the header on, glue the book on the crown, press in the hooks, hang on 2 screws | Customer (~10 min + 1 h glue) | The card has a 1:1 drilling template for the two keyholes and a book placement outline |
| Remaining Andrew touch | None in the routine flow | If the fabricator will not pack third-party hardware, ship the hardware bag separately |
"""


@product
def academic_medal_hanger_b():
    parts, info = build()
    c1, c2, c3 = info["caps"]
    rows = cost_rows(parts)
    c10, fab = unit_cost(parts)
    c1u, _ = unit_cost(parts, n=1)
    m10 = (PRICE - c10) / PRICE * 100
    m1 = (PRICE - c1u) / PRICE * 100
    eng_lines = text_geom()[2]
    stems = [min_stroke(g) for g in eng_lines]
    gaps = [min_gap(g, G.rect(g.bounds[2] - g.bounds[0] + 2, g.bounds[3] - g.bounds[1] + 2,
                              g.bounds[0] - 1, g.bounds[1] - 1)) for g in eng_lines]
    table = "\n".join(f"| {r['part']} | {r['material']} | {r['qty']} | {r['sqin']:.1f} | {r['cut_in']:.1f} | "
                      f"{r['eng_sqin']:.2f} | ${r['mat'] + r['cut'] + r['eng']:.2f} |" for r in rows)
    bk = next(p for p in parts if p.name == "book")
    bw, bh = bk.shape.bounds[2] - bk.shape.bounds[0], bk.shape.bounds[3] - bk.shape.bounds[1]
    prod = Product(
        SLUG, "Academic Medal Hanger (5 hooks)", PRICE, "award",
        f"Academic-team medal hanger, {W:.0f} x {TOP:.0f} mm ({W / 25.4:.1f} x {TOP / 25.4:.1f} in), 18 mm deep at "
        f"the book (hooks stand out 20 mm): a walnut header with a raised birch open book on its crown and the "
        f"student's name, team and years engraved (\"{NAME}\" / \"{TEAM}\" / \"{YEARS}\") floats on a birch bar "
        f"with 5 birch J-hooks. Hangs flush on 2 hidden keyhole screws. Medals not included.",
        parts, components=components(), camera="wall", stand="wall", priority=1,
        hardware=["2 x pan-head screws #8 x 1-1/4 in + 2 plastic wall anchors",
                  "1 x wood-glue sachet (~3 ml)",
                  "2 x felt bumper dots 10 mm x 1 mm (behind the bar's lower corners)",
                  "Printed card: 1:1 keyhole drilling template, book placement outline + assembly steps"],
        assembly=[
            "Lay the birch bar face up (mortises at the bottom). Glue a spacer on each end of the bar, outboard of "
            "the keyholes, on the marks shown on the card (12 mm in from each end, 30 mm up).",
            "Spread glue on the spacers, lay the walnut header on them, its bottom edge 25 mm above the bar's bottom "
            "edge and centred (2 mm of header overhangs each end of the bar). Weigh it down flat for 1 hour.",
            "Glue the birch book on the crown, centred, its bottom edge 2 mm above the name (the card's outline "
            "shows the spot). Press it flat for a few minutes.",
            "Press a J-hook into each of the 5 mortises from the front, lip up and facing out, until its tab is "
            "flush with the bar's back. A drop of glue makes it permanent.",
            "Tape the card's template to the wall, level, and drill the two marks; fit the anchors. Drive each "
            "screw until its head stands 7-9 mm off the wall (about a pencil's width).",
            "Stick the felt dots on the back of the bar's lower corners. Slip the bar's keyholes over the two "
            "screw heads and push down 8 mm: the heads lock in the slots, hidden behind the header.",
            "Hang a medal ribbon over each hook (standard 5/8 in to 1 in ribbons fit).",
        ],
        sample_text=f"{NAME} / {TEAM} / {YEARS}",
        personalization=(f"Name (up to 14 characters, {NAME_CAP} mm caps, shrinks to fit {NAME_MAXW:.0f} mm, "
                         f"never under {MIN_CAP} mm); team or event line in mixed case (generic wording only, e.g. "
                         f"'Academic Team', 'Quiz Bowl': no school, programme or organisation names); years."),
    )
    prod._hw_cost = HW_COST
    prod.process_notes = (
        f"Price-policy-B version of the held academic-medal-hanger (MODEL_QUEUE row 133). Band "
        f"US${BAND[0]:.0f}-{BAND[1]:.0f} (09_Ideabook/niche_batches/batch_44.csv, 'Academic decathlon "
        f"competitors'; generic medal hangers). Price ${PRICE} = {PRICE / BAND[1]:.2f}x the band top (the 1.5x "
        f"target of 09_Ideabook/reshoot_b/RESHOOT_B_academic-medal-hanger.md). Price is an estimate.\n\n"
        f"**Design.** Walnut 3.2 header {W:.0f} x {TOP - HDR_Y0:.0f} mm with a flared two-lobe crown; a raised "
        f"birch 3 open book ({bw:.0f} x {bh:.0f} mm) with engraved spine and page lines ({BOOK_LINE} mm strokes) "
        f"is glued on the crown. Name {c1:.1f} mm caps, team {c2:.1f} mm, years {c3:.1f} mm, Outfit SemiBold "
        f"(geom.FONTS 'clean_bold') emboldened {BOLD} mm. Measured stems {', '.join(f'{s:.2f}' for s in stems)} mm "
        f"(floor {MIN_STEM}); gaps {', '.join(f'{g:.2f}' for g in gaps)} mm (floor {MIN_GAP}). The header floats "
        f"6 mm in front of a birch 6 bar on two hidden spacers (T2 shadow gap); 5 birch J-hooks press into mortises "
        f"({HOOK_PITCH:.0f} mm pitch). Overall {W:.0f} x {TOP:.0f} x 20 mm.\n\n"
        f"**Vendor split.** One laser order: birch 6 (bar, spacers, hooks), birch 3 (book) + walnut 3.2 (header). "
        f"costing.py routes all three via Pololu; if Pololu cannot take walnut, Ponoko cuts all of it (one order).\n\n"
        f"## Cost (costing.py rates)\n\n"
        f"| Part | Material | Qty | Sheet sq in | Cut in | Engrave sq in | $ |\n|---|---|---|---|---|---|---|\n"
        + table
        + f"\n\nFabrication ${fab:.2f}/unit + EXTRAS ${EXTRAS[0]:.2f} + card fee. Batch 10: unit ${c10:.2f}, "
          f"margin **{m10:.1f}%** at ${PRICE}. Single unit (route minimum): ${c1u:.2f}, {m1:.1f}%. "
          f"EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod
