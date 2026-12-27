"""Niche kit (2026-12, MODEL_QUEUE row 133, academic-team competitors): academic medal hanger "AVA PATEL".

Concept: 09_Ideabook/image_queue/out/concept/academic-medal-hanger/main.png (+ in-use.png): a walnut header with a
raised crown carrying an engraved open-book outline, the name / team / years engraved in a heavy geometric sans,
over a pale birch bar with a row of 7 small birch J-hooks standing out of its face; medals on coloured ribbons hang
from the hooks. Real size about 230 x 100 mm (backlog prompt).

Distinct from medal-hanger (600 mm runners skyline, brass cup hooks), gymnast-level-hanger (3 mm bar with ribbon
slots + walnut gymnast topper) and race-medal-bib-pr-hanger (one board + raised runner).

Wall mount: HIDDEN and flush (no ears, no tabs, no visible screws). Two keyholes are cut through the birch bar
behind the header; two 6 mm birch keyhole pads (with a head cavity) and a centre puck float the walnut header
6 mm in front of the bar, so the screw heads ride inside the pads' cavities, covered by the header.

Layer stack (back -> front, wall at y = 0, front toward -Y):
  bar            birch 6    y  0 .. -6     230 x 66, keyholes, 7 hook mortises (visible 20 mm under the header)
  pads + puck    birch 6    y -6 .. -12    hidden spacers (shadow gap behind the header)
  header         walnut 3.2 y -12 .. -15.2 crown + book + 3 engraved lines
  hooks x7       birch 6    stand out of the bar face to y = -19 (tabs pass through the mortises to the wall)
Medals and ribbons are the customer's own: 3D display props, NOT in the kit or the BOM.

Bar coordinates: x 0..230 left to right, y 0..100 bottom (bar bottom) to top (crown top), mm.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

ROOT = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
for _d in (os.path.join(ROOT, "06_Production_Files", "academic-medal-hanger"),
           os.path.join(ROOT, "05_3D_Models", "academic-medal-hanger")):
    assert os.path.normcase(os.path.abspath(_d)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"

SLUG = "academic-medal-hanger"
NAME, TEAM, YEARS = "AVA PATEL", "Academic Decathlon", "2024-2027"

MB, MW = "birch_6", "walnut_3"
tB, tW = T(MB), T(MW)
FONT = "clean_bold"            # Outfit SemiBold (OFL): the concept's heavy geometric sans (rule 14: concept font wins)

# ------------------------------------------------------------------ dimensions (mm)
W = 230.0
BAR_H = 56.0                   # bar top hidden behind the header (its ends step down to 59.5)
BAR_INSET = 2.0                # bar ends sit 2 mm inside the header's ends (no birch sliver past the header)
HDR_Y0, TOP = 27.0, 110.0      # 27 mm of bar shows under an 83 mm header (concept: about 1/3)
END_TOP = 64.5                 # header ends (concept: 39 of 86 mm header height)
CROWN_BASE_X, CROWN_BASE_Y = 76.0, 87.0   # where the sweep meets the crown's flare (left side)
CROWN_NECK = (84.0, 97.0)      # narrowest point of the crown's concave side (left)
CROWN_LOBE = (81.5, 105.0)     # the top lobe flares back out past the neck
CROWN_CX, CROWN_DIP = W / 2, 2.2
N_HOOK, HOOK_PITCH = 7, 32.0
MORT_Y0, MORT_H = 7.0, 8.0     # hook mortise in the bar (6 x 8 tab)
KEY_X, KEY_Y, KEY_D, KEY_SLOT_W, KEY_TRAVEL = (40.0, 190.0), 37.0, 10.0, 4.6, 10.0
PAD_W, PAD_H, PAD_Y0 = 24.0, 28.0, 28.0
PUCK_D, PUCK_C = 16.0, (W / 2, 42.0)
# text (caps mm, baseline y)
NAME_CAP, NAME_BASE, NAME_MAXW, NAME_TRK = 14.0, 63.3, 160.0, 0.8
TEAM_CAP, TEAM_BASE, TEAM_MAXW, TEAM_TRK = 10.5, 46.9, 196.0, 0.4
YEARS_CAP, YEARS_BASE, YEARS_MAXW, YEARS_TRK = 10.0, 31.8, 120.0, 0.7
MIN_CAP = 9.5                  # engraved-caps floor (brief 2026-12-24)
BOLD = 0.30                    # outward offset: the concept letters are heavier than Outfit SemiBold
MIN_STEM, MIN_GAP = 1.7, 0.7   # engraved >= 9 mm caps floor (MODEL_BUILD_BRIEF_NICHE)
BOOK_C = (W / 2, 84.8)
HOOK_LIP_TOP, HOOK_BACK_TOP, HOOK_OUT, HOOK_CH = 19.0, 15.0, 14.0, 6.0
BOOK_K = 0.95                  # book scale (49 mm wide; concept ~59, held by the crown neck)

PRICE = 87
HW_COST = 1.05        # ESTIMATE: 2 pan-head screws #8 x 1-1/4 in + 2 wall anchors 0.30, wood-glue sachet 0.30,
#                       7 spare-free hooks bag + printed card with screw-depth guide 0.15, felt bumper 0.30
BOX = 1.60            # ESTIMATE: 260 x 120 x 30 mm flat kraft mailer box with card insert
EXTRAS = (round(HW_COST + BOX, 2), "2 screws + anchors, glue sachet, 2 felt bumpers, card, 260x120x30 kraft mailer")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
BAND = (20.0, 44.0)   # 09_Ideabook/niche_batches/batch_44.csv row "Academic decathlon competitors": US$20-44

DENY = re.compile(r"\b(UNIVERSITY|UNIV|COLLEGE|STATE|INSTITUTE|ACADEMY|SCHOOL|HIGH|HS|PREP|ISD|USD|USAD|"
                  r"U OF|NAQT|LLC|INC)\b", re.I)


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
    neg = box.difference(geom)
    return min_stroke(neg, 0.1, 2.0)


def fit_cap(s, cap, max_w, trk=0.0):
    g = G.text(s, FONT, cap, 0, 0, "left", trk)
    w = 0 if g.is_empty else g.bounds[2] - g.bounds[0]
    return cap * min(1.0, max_w / w) if w > 0 else cap


# ------------------------------------------------------------------ geometry
def smooth(g, r_in, r_out):
    """Close concave corners with r_in, round convex corners with r_out."""
    g = g.buffer(r_in, quad_segs=12).buffer(-r_in, quad_segs=12)
    return g.buffer(-r_out, quad_segs=12).buffer(r_out, quad_segs=12)


def header_outline():
    """Concept outline (in-use.png, measured): a wide, low arch. The ends are END_H tall with a small rounded step,
    the top edge rises in a convex sweep to the crown's base, and the crown flares out of it (concave sides) to two
    soft lobes with a shallow dip over the book's spine."""
    def sweep(x):                                         # x from 4 to the crown base, left half
        f = min(1.0, max(0.0, (x - 4.0) / (CROWN_BASE_X - 4.0)))
        return END_TOP + (CROWN_BASE_Y - END_TOP) * (1 - (1 - f) ** 1.6)
    left = [(0.0, HDR_Y0), (0.0, END_TOP - 5.0), (4.0, END_TOP - 2.5)]
    left += [(x, sweep(x)) for x in [4.0 + i * (CROWN_BASE_X - 4.0) / 40 for i in range(41)]]
    cx = CROWN_CX
    (nx, ny), (lx, ly) = CROWN_NECK, CROWN_LOBE
    left += _bez((CROWN_BASE_X, CROWN_BASE_Y), (nx - 1.0, CROWN_BASE_Y + 0.6), (nx, ny))[1:]
    left += _bez((nx, ny), (nx + 0.6, (ny + ly) / 2 + 1.0), (lx, ly))[1:]
    left += _bez((lx, ly), (lx - 0.4, TOP), (lx + 8.0, TOP))[1:]
    left += _bez((lx + 8.0, TOP), (cx - 11.0, TOP + 0.4), (cx, TOP - CROWN_DIP))[1:]
    right = [(2 * cx - x, y) for (x, y) in reversed(left)]
    g = Polygon(left + right[1:]).buffer(0)
    g = smooth(g, 2.5, 2.0)
    return max(G.polys(g), key=lambda q: q.area)


def _bez(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def book():
    """Open-book line art (concept crown motif): two page outlines + a cover line, 2.2 / 2.0 mm strokes."""
    page = (_bez((0, 18.5), (-8, 22.5), (-21, 21.0)) + [(-21, 3.5)] +
            _bez((-21, 3.5), (-9, 5.0), (0, 2.0))[1:])
    pl = LineString(page + [page[0]]).buffer(1.2, quad_segs=8)
    cover = LineString([(-24.5, 19.0), (-24.5, 1.2)] + _bez((-24.5, 1.2), (-10, 2.2), (0, -1.6))[1:])
    cv = cover.buffer(1.1, quad_segs=8)
    left = unary_union([pl, cv])
    right = affinity.scale(left, -1, 1, origin=(0, 0))
    g = unary_union([left, right])
    g = affinity.scale(g, BOOK_K, BOOK_K, origin=(0, 0))
    return affinity.translate(g, BOOK_C[0], BOOK_C[1]).buffer(0)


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
    """6 mm birch keyhole pad (local 0..PAD_W, 0..PAD_H): a stadium cavity for the screw head's travel."""
    out = G.rrect(PAD_W, PAD_H, 4.0)
    cav_w = KEY_D + 2.0
    cy0 = KEY_Y - KEY_D / 2 - 1.0 - PAD_Y0
    cav = G.rrect(cav_w, KEY_TRAVEL + KEY_D + 2.0, cav_w / 2 - 0.01, (PAD_W - cav_w) / 2, cy0)
    return out.difference(cav)


def hook_shape():
    """Side profile of one J-hook, (u, v): u = distance out from the wall (bar back), v = bar y.
    A tab in the bar's mortise, a back leg on the bar face, a round-bottomed J whose curl just clears the bar's
    bottom edge, and a slim upright front lip with a rounded top (what the concept shows from the front)."""
    tab = G.rect(tB, MORT_H, 0, MORT_Y0)
    body = G.rect(HOOK_OUT, HOOK_LIP_TOP + 1.5, tB, -1.5)           # u 6..19, v -1.5 .. lip top
    c0 = tB + HOOK_OUT - 4.0 - HOOK_CH                               # channel: 6 wide, round floor at v 4
    chan = unary_union([G.rect(HOOK_CH, 40.0, c0, 7.0), G.circle(c0 + HOOK_CH / 2, 7.0, HOOK_CH / 2, 48)])
    back_cut = G.rect(c0 - tB, 40.0, tB, HOOK_BACK_TOP)              # back leg stops lower than the lip
    g = unary_union([tab, body]).difference(chan).difference(back_cut)
    g = g.buffer(-1.8, quad_segs=12).buffer(1.8, quad_segs=12)       # rounded tops + rounded outer corners
    curl = G.rect(6.0, 6.0, tB + HOOK_OUT - 6.0, -1.5).difference(G.circle(tB + HOOK_OUT - 6.0, 4.5, 6.0, 64))
    g = unary_union([g.difference(curl), tab])                       # round J-curl; square tab fills the mortise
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
            raise ValueError(f"'{s}': school / organisation names go to review (trade-dress rule)")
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
    bk = book()
    if not hdr.buffer(-4.0).contains(txt):
        raise ValueError("engraving runs within 4 mm of the header edge")
    if not hdr.buffer(-3.0).contains(bk):
        raise ValueError("book motif runs within 3 mm of the crown edge")
    if txt.distance(bk) < 4.0:
        raise ValueError("name runs into the book motif")
    for ln in lines:
        if min_stroke(ln) < MIN_STEM:
            raise ValueError(f"engraved stem {min_stroke(ln):.2f} mm < {MIN_STEM}")
    eng = unary_union([txt, bk])
    X0 = -W / 2
    pad = pad_shape()
    puck = G.circle(PUCK_D / 2, PUCK_D / 2, PUCK_D / 2, 64)
    hook = hook_shape()
    parts = [
        Part("bar", MB, bar_shape(), poses=[upright(X0, 0.0, 0.0)],
             note="Birch 6 mm bar: outline, 7 hook mortises, 2 keyholes (hidden behind the header)."),
        Part("keyhole_pad", MB, pad,
             poses=[upright(X0 + x - PAD_W / 2, -tB, PAD_Y0) for x in KEY_X],
             note="Birch 6 mm spacer with a screw-head cavity; glued over each keyhole."),
        Part("centre_puck", MB, puck,
             poses=[upright(X0 + PUCK_C[0] - PUCK_D / 2, -tB, PUCK_C[1] - PUCK_D / 2)],
             note="Birch 6 mm round spacer at the header's centre."),
        Part("header", MW, hdr, engrave=eng, poses=[upright(X0, -2 * tB, 0.0)],
             note="Walnut 3.2 header: crown outline; engrave the book, name, team and years."),
        Part("hook", MB, hook,
             poses=[Pose((X0 + x + tB / 2, 0.0, 0.0), (90, 0, -90)) for x in hook_xs()],
             note="Birch 6 mm J-hook (side profile); its tab presses into a mortise in the bar."),
    ]
    return parts, dict(caps=caps)


def components():
    X0 = -W / 2
    comps = []
    # included hardware (3D, hidden): screw heads inside the pad cavities, felt bumpers behind the bar's lower corners
    for x in KEY_X:
        comps.append(Component(f"screw_head_{int(x)}", "cyl", (4.0, 2.4), "brushed_alu",
                               [Pose((X0 + x, -tB - 0.3, KEY_Y + KEY_TRAVEL), (90, 0, 0))],
                               note="included: #8 pan-head screw (hidden)"))
    # display props (the customer's own medals + ribbons: NOT included, NOT in the BOM) are built with relief
    # faces and V-loop ribbons by academic_medal_hanger_blender.py, from props_relief.json
    return comps


# ------------------------------------------------------------------ cost (costing.py method)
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
| Paid order -> name / team / years -> `personalize.py --csv` writes the personalised header file + packing slip | Store automation | Only the header changes per order. School, college, academy, state or organisation names, lines that would drop under 9.5 mm caps, or strokes under 1.7 mm go to NEEDS_REVIEW.csv |
| Cut the birch bar, pads, puck and 7 hooks; cut + engrave the walnut header; pack flat with the hardware bag | Fabricator (one laser order, birch 6 + walnut 3) | Off the laser finished: no stain, no paint |
| Screws + anchors, glue sachet, felt bumpers, mailer + card | Hardware supplier, drop-shipped to the fabricator | Stock catalogue items |
| Glue the pads + puck to the bar, glue the header on, press in the hooks, hang on 2 screws | Customer (~10 min + 1 h glue) | The card has a 1:1 drilling template for the two keyholes |
| Remaining Andrew touch | None in the routine flow | If the fabricator will not pack third-party hardware, ship the hardware bag separately |
"""


@product
def academic_medal_hanger():
    parts, info = build()
    bar, pad, puck, hdr, hook = parts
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
    depth = tB + tB + tW
    prod = Product(
        SLUG, "Academic Medal Hanger", PRICE, "award",
        f"Academic-team medal hanger, {W:.0f} x {TOP:.0f} mm ({W / 25.4:.1f} x {TOP / 25.4:.1f} in), "
        f"{depth:.0f} mm deep at the header (hooks stand out 20 mm): a walnut header with an engraved open-book "
        f"crown and the student's name, team and years (\"{NAME}\" / \"{TEAM}\" / \"{YEARS}\") floats on a "
        f"birch bar with 7 birch J-hooks. Hangs flush on 2 hidden keyhole screws. Medals not included.",
        parts, components=components(), camera="wall", stand="wall", priority=1,
        hardware=["2 x pan-head screws #8 x 1-1/4 in + 2 plastic wall anchors",
                  "1 x wood-glue sachet (~3 ml)",
                  "2 x felt bumper dots 10 mm x 1 mm (behind the bar's lower corners)",
                  "Printed card: 1:1 keyhole drilling template + assembly steps"],
        assembly=[
            "Lay the birch bar face up (mortises at the bottom). Glue a keyhole pad over each keyhole: the pad's "
            "round cavity sits over the keyhole's big hole and runs up past its slot. Glue the round puck in the "
            "middle, 28 mm up from the bar's bottom edge (the card shows all three).",
            "Spread glue on the pads and puck, lay the walnut header on them, its bottom edge 20 mm above the "
            "bar's bottom edge and its ends flush with the bar's ends. Weigh it down flat for 1 hour.",
            "Press a J-hook into each of the 7 mortises from the front, lip up and facing out, until its tab is "
            "flush with the bar's back. A drop of glue makes it permanent.",
            "Tape the card's template to the wall, level, and drill the two marks; fit the anchors. Drive each "
            "screw until its head stands 7-9 mm off the wall (about a pencil's width).",
            "Stick the felt dots on the back of the bar's lower corners. Slip the bar's keyholes over the two "
            "screw heads and push down 10 mm: the heads lock in the slots, hidden behind the header.",
            "Hang a medal ribbon over each hook (standard 5/8 in to 1 in ribbons fit).",
        ],
        sample_text=f"{NAME} / {TEAM} / {YEARS}",
        personalization=(f"Name (up to 14 characters, {NAME_CAP} mm caps, shrinks to fit {NAME_MAXW:.0f} mm, "
                         f"never under {MIN_CAP} mm); team or event line in mixed case (generic wording only, e.g. "
                         f"'Science Olympiad', 'Quiz Bowl': no school or organisation names); years."),
    )
    prod._hw_cost = HW_COST
    prod.process_notes = (
        f"Niche kit (MODEL_QUEUE row 133). Band US${BAND[0]:.0f}-{BAND[1]:.0f} "
        f"(09_Ideabook/niche_batches/batch_44.csv, 'Academic decathlon competitors'; generic medal hangers). "
        f"Price ${PRICE} = {PRICE / BAND[1]:.2f}x the band top (under the 2x gate). Price is an estimate.\n\n"
        f"**Design.** Walnut 3.2 header {W:.0f} x {TOP - HDR_Y0:.0f} mm with a flared two-lobe crown carrying the "
        f"engraved open book; name {c1:.1f} mm caps, team {c2:.1f} mm, years {c3:.1f} mm, Outfit SemiBold "
        f"(geom.FONTS 'clean_bold') emboldened {BOLD} mm. Measured stems {', '.join(f'{s:.2f}' for s in stems)} mm "
        f"(floor {MIN_STEM}); gaps {', '.join(f'{g:.2f}' for g in gaps)} mm (floor {MIN_GAP}). The header floats "
        f"6 mm in front of a birch 6 bar on two keyhole pads and a puck (T2 shadow gap); 7 birch J-hooks "
        f"press into mortises ({HOOK_PITCH:.0f} mm pitch). Overall {W:.0f} x {TOP:.0f} x 20 mm.\n\n"
        f"**Vendor split.** One laser order: birch 6 (bar, pads, puck, hooks) + walnut 3.2 (header). costing.py "
        f"routes both via Pololu; if Pololu cannot take walnut, Ponoko cuts both (one order).\n\n"
        f"## Cost (costing.py rates)\n\n"
        f"| Part | Material | Qty | Sheet sq in | Cut in | Engrave sq in | $ |\n|---|---|---|---|---|---|---|\n"
        + table
        + f"\n\nFabrication ${fab:.2f}/unit + EXTRAS ${EXTRAS[0]:.2f} + card fee. Batch 10: unit ${c10:.2f}, "
          f"margin **{m10:.1f}%** at ${PRICE}. Single unit (route minimum): ${c1u:.2f}, {m1:.1f}%. "
          f"EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod
