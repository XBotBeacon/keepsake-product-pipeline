"""Niche kit (2026-12, board-game night groups: perpetual family / group champion trophy; evergreen, Christmas peak).

Concept: 09_Ideabook/image_queue/out/concept/game-night-champion-trophy/main.png: a family game-night champion
trophy about 150 x 280 mm. A walnut block base carries a light birch name plate engraved "GAME NIGHT CHAMPION" /
"THE PARKS" (the second line flanked by two short rules). On the base stands a chunky birch upright shaped as a
stack of game pieces: three meeple figures and two dice (a five face and a three face, dark pips), with a small
walnut crown on the top figure's head.

"Meeple" is used as the generic word for a little wooden person-shaped game piece. The figures are drawn by hand
here (no specific game's art, names or colours).

Parts (6 distinct laser parts, 7 pieces, 3 materials, 1 vendor: Ponoko, one order):
  upright   birch 6, 112 x 164 mm (incl. tabs): one piece, the 3 figures + 2 dice merged into one silhouette, pips
            and 2.1 mm seams engraved, two tabs into the base top, a notch in the top figure's head for the crown.
  crown     walnut 3.2, 51 x 40 mm: three ball-tipped points on a band, tab into the head notch.
  base_top  walnut 3.2, 128 x 35 mm with two mortises for the upright tabs.
  base_front walnut 3.2, 128 x 37.8 mm.
  base_end  walnut 3.2, 31.8 x 37.8 mm (x2).
  plate     birch 3, 114 x 29 mm: title + family name engraved; glued on the base front.
Sized at ~0.92 of the concept's "about 150 x 280" (128 x 234 mm) to hold the 50% margin (Step 0 budget).
The base is an open-backed walnut box (front, top, 2 ends; the back is open and faces the wall), glued by the
customer. Nothing is assembled by us.

World: centred on x = 0, upright centred on y = 0, front toward -Y, table at z = 0, mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "game-night-champion-trophy"
TITLE = "GAME NIGHT CHAMPION"      # concept text, line 1
NAME = "THE PARKS"                 # concept text, line 2 (placeholder family name)

MU, MC, MB, MP = "birch_6", "walnut_3", "walnut_3", "birch_3"
tu, tc, tb, tp = T(MU), T(MC), T(MB), T(MP)
FONT = "sans"                  # geom.FONTS "sans" (Bahnschrift, DIN-style): matches the concept's bold condensed caps

# ------------------------------------------------------------------ dimensions (mm)
BW, BD, BH = 128.0, 35.0, 41.0          # base box: width, depth, height (top surface at z = BH)
FH = BH - tb                            # front / end panel height under the top
PW, PH, PR = 114.0, 29.0, 3.0           # birch name plate
TITLE_CAP, NAME_CAP = 6.6, 6.4
TEXT_W = PW - 10.0                      # 5 mm margin each side
TITLE_BASE, NAME_BASE = 17.2, 5.0       # baselines in plate coords (block centred on the plate)
RULE_W, RULE_GAP, RULE_MIN, RULE_MAX = 2.2, 4.5, 10.0, 20.0
MIN_CAP, MIN_STROKE = 6.0, 2.0
BOLDS = (0.40, 0.48, 0.56, 0.64, 0.72, 0.80)
TAB_D = 3.0                             # upright tabs reach 3.0 mm into the 3.2 mm top
PIP_D = 7.2
PIP_S = 0.25            # pip offset from the die centre, x side

PRICE = 62
MEDIAN = 50.0                           # build_priority_43: US$40-60 band midpoint
HW_COST = 0.50          # ESTIMATE: wood-glue sachet 0.30, 4 felt dots 0.20
BOX = 1.75              # ESTIMATE: 260 x 210 x 30 kraft kit mailer 1.60 + printed card 0.15
EXTRAS = (round(HW_COST + BOX, 2), "wood-glue sachet, 4 felt dots, 260 x 210 x 30 kraft kit mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0       # Ponoko per-order floor (task rule 2026-12-15)


# ------------------------------------------------------------------ game-piece shapes (hand-drawn, generic)
def meeple(cx, by, w, h, rot=0.0):
    """Generic chunky meeple: round head, short arms, splayed legs with a notch. Bottom centre at (cx, by)."""
    head = Point(0, 0.78).buffer(0.22, 64)
    half = [(0.16, 0.70), (0.33, 0.70), (0.47, 0.67), (0.51, 0.585), (0.48, 0.49), (0.33, 0.445), (0.315, 0.37),
            (0.485, 0.07), (0.465, 0.0), (0.125, 0.0), (0.0, 0.18)]
    body = Polygon(half + [(-x, y) for x, y in half[::-1][1:]])
    g = unary_union([head, body]).buffer(0.04, join_style=1).buffer(-0.09, join_style=1).buffer(0.05, join_style=1)
    g = affinity.scale(g, w, h, origin=(0, 0))
    g = affinity.rotate(g, rot, origin=(0, h / 2))
    return affinity.translate(g, cx, by)


def die(cx, cy, a, rot=0.0, r=8.0):
    g = G.rrect(a, a, r, -a / 2, -a / 2)
    return affinity.translate(affinity.rotate(g, rot, origin=(0, 0)), cx, cy)


PIPS = {3: [(-1, -1), (0, 0), (1, 1)], 5: [(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)]}


def pips(cx, cy, a, rot, n, d=None):
    d = d or PIP_D
    s = a * PIP_S
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return unary_union([Point(cx + u * s * c - v * s * sn, cy + u * s * sn + v * s * c).buffer(d / 2, 48)
                        for u, v in PIPS[n]])


def crown_shape(cx, by, w, h):
    """Three ball-tipped points on a band; band bottom at by, tips flare slightly wider than the band."""
    band_h = 0.32 * h
    pts = [(-0.40 * w, 0), (0.40 * w, 0), (0.41 * w, band_h), (0.47 * w, 0.80 * h), (0.21 * w, 0.47 * h),
           (0.0, 0.86 * h), (-0.21 * w, 0.47 * h), (-0.47 * w, 0.80 * h), (-0.41 * w, band_h)]
    g = Polygon(pts).buffer(1.0, join_style=1).buffer(-2.0, join_style=1).buffer(1.0, join_style=1)
    tips = [(-0.47 * w, 0.84 * h), (0, 0.90 * h), (0.47 * w, 0.84 * h)]
    roots = [(-0.43 * w, 0.55 * h), (0, 0.60 * h), (0.43 * w, 0.55 * h)]
    balls = [Point(x, y).buffer(0.085 * w, 48) for x, y in tips]
    stems = [LineString([a, b]).buffer(2.6, cap_style=1) for a, b in zip(tips, roots)]     # >= 5 mm necks
    return affinity.translate(unary_union([g] + balls + stems), cx, by)


# stack layout in upright-local mm (y = 0 is the base's top surface), drawn at full concept scale then scaled by S
S = 0.92
D1 = tuple(v * S for v in (89.0, 27.0, 52.0)) + (-4.0, 3)       # bottom die: cx, cy, side, rotation, face
D2 = tuple(v * S for v in (32.0, 83.0, 52.0)) + (4.0, 5)        # middle die
MEEPLES = [tuple(v * S for v in m[:4]) + (m[4],) for m in
           [(33.0, 0.0, 64.0, 62.0, 0.0), (87.0, 50.0, 62.0, 62.0, -3.0), (67.0, 106.5, 70.0, 70.0, 0.0)]]
# contacts are shallow (2-5 mm) so the gaps between pieces show as real cut-outs, and every pip clears every seam
# by >= 4 mm (separate engraving clusters)
TABS = [(8.0 * S, 20.5 * S), (78.0 * S, 100.0 * S)]   # x ranges of the two base tabs (left foot, bottom die)
CROWN_W, CROWN_H, CROWN_SINK = 50.0 * S, 38.0 * S, 4.0     # crown band sits CROWN_SINK below the head top
NOTCH_W, NOTCH_D = 14.0, 5.0


def _head_top():
    m = MEEPLES[2]
    return m[1] + m[3]


def stack_raw():
    """Upright silhouette (with tabs and the crown notch) and the crown, in the same local coordinates."""
    # bottom die: tilted, its low corner on the base; the thin wedge under its bottom edge is filled (a flat seat)
    cx1, cy1, a1, r1 = D1[0], D1[1], D1[2], D1[3]
    k, sn = math.cos(math.radians(r1)), math.sin(math.radians(r1))
    ends = [(cx1 + u * k + a1 / 2 * sn, cy1 + u * sn - a1 / 2 * k) for u in (-(a1 / 2 - 8.0), a1 / 2 - 8.0)]
    seat = box(min(e[0] for e in ends), -1.0, max(e[0] for e in ends), max(e[1] for e in ends) + 0.6)
    d1 = unary_union([die(*D1[:4]), seat])
    g = [meeple(*m) for m in MEEPLES] + [d1, die(*D2[:4])]
    u = unary_union([p.buffer(0.01) for p in g]).buffer(0).intersection(box(-50, 0, 300, 400))
    u = Polygon(u.exterior, [r for r in u.interiors if Polygon(r).area >= HOLE_MIN])   # slivers between pieces: solid
    u = unary_union([u] + [box(x0, -TAB_D, x1, 1.5) for x0, x1 in TABS])
    cx = MEEPLES[2][0]
    yb = _head_top() - CROWN_SINK
    u = u.difference(box(-50, yb, 300, 400))                                   # flat seat for the crown band
    u = u.difference(box(cx - NOTCH_W / 2 - 0.05, yb - NOTCH_D, cx + NOTCH_W / 2 + 0.05, yb + 1))
    c = unary_union([crown_shape(cx, yb, CROWN_W, CROWN_H), box(cx - NOTCH_W / 2, yb - NOTCH_D, cx + NOTCH_W / 2, yb + 0.5)])
    sm = seams(g, u)
    p = unary_union([pips(*D1[:4], D1[4]), pips(*D2[:4], D2[4]), sm])
    return u.buffer(0), c.buffer(0), p


SEAM_W = 2.1
HOLE_MIN = 60.0          # holes between pieces smaller than this (mm^2) are left solid (a seam crosses them)


def seams(pieces, u):
    """Continuous engraved 2.1 mm seam along every shared edge, so each piece reads as its own silhouette.
    Stacking order back -> front: bottom die, bottom figure, middle die, middle figure, top figure. Each piece's
    whole outline is engraved wherever it lies over the pieces behind it, running out to the silhouette edge or a
    gap: the figures' full outlines where their arms and feet meet a die, the middle die's straight bottom edge
    where it rests on the bottom figure's head, the top figure's feet where it stands on the middle figure."""
    m1, m2, m3, d1, d2 = pieces
    order = [d1, m1, d2, m2, m3]
    ln = unary_union([a.exterior.intersection(unary_union(order[:i]).buffer(0.3)) for i, a in enumerate(order) if i])
    sm = ln.buffer(SEAM_W / 2, cap_style=1).intersection(u.buffer(-0.6))
    return sm.buffer(-SEAM_W / 2 + 0.02).buffer(SEAM_W / 2 - 0.02)          # drop tapered tips under 2 mm


def seam_report():
    """(seam length mm, min gap seam -> pip mm, any pip covered by a figure)."""
    g = [meeple(*m) for m in MEEPLES] + [die(*D1[:4]), die(*D2[:4])]
    u, _, _ = stack_raw()
    sm = seams(g, u)
    pp = unary_union([pips(*D1[:4], D1[4]), pips(*D2[:4], D2[4])])
    front = unary_union([g[1], g[2]])
    return sm.area / SEAM_W, sm.distance(pp), front.intersects(pp)


# ------------------------------------------------------------------ text
def min_stroke(geom, lo=0.5, hi=2.6):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses nothing
    but corner tips (< 0.6 mm^2 pieces). Same test as kit_k9_retirement_plaque / kit_mezuzah_layered_kit."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        o = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(o)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def _fit(s, cap, max_w):
    w = G.text_width(s, FONT, cap)
    return cap * min(1.0, max_w / w) if w > 0 else cap


def plate_engrave(name=NAME, title=TITLE):
    """Title + family name (+ the two rules when they fit) on the plate. Returns (geom, title cap, name cap)."""
    title = (title or TITLE).strip().upper()
    name = (name or "").strip().upper()
    if not name:
        raise ValueError("family name is empty")
    ct = _fit(title, TITLE_CAP, TEXT_W - 1.2)
    cn = _fit(name, NAME_CAP, TEXT_W - 1.2)
    for s, c in ((title, ct), (name, cn)):
        if c < MIN_CAP - 1e-6:
            raise ValueError(f"'{s}' too long: letters would be {c:.1f} mm (< {MIN_CAP} mm)")
    cx = PW / 2
    t1 = G.text(title, FONT, ct, x=cx, y=TITLE_BASE + (TITLE_CAP - ct) / 2, align="center")
    t2 = G.text(name, FONT, cn, x=cx, y=NAME_BASE + (NAME_CAP - cn) / 2, align="center")
    for b in BOLDS:
        g = unary_union([t1, t2]).buffer(b, join_style=1)
        if min_stroke(g) >= MIN_STROKE + 0.03:
            break
    else:
        raise ValueError("text strokes stay under 2 mm")
    x0, _, x1, _ = t2.buffer(b).bounds
    ym = NAME_BASE + NAME_CAP / 2
    rules = []
    ln = min(RULE_MAX, x0 - RULE_GAP - 6.0)
    if ln >= RULE_MIN:
        rules = [G.line_rect(x0 - RULE_GAP - ln, ym, x0 - RULE_GAP, ym, RULE_W),
                 G.line_rect(x1 + RULE_GAP, ym, x1 + RULE_GAP + ln, ym, RULE_W)]
    return unary_union([g] + rules), ct, cn


# ------------------------------------------------------------------ parts
def _norm(g, dx, dy):
    return affinity.translate(g, -dx, -dy)


def build(name=NAME, title=TITLE, check=True):
    u, c, p = stack_raw()
    ux0, uy0, ux1, _ = u.bounds
    ucx = (ux0 + ux1) / 2
    # local shapes normalised so each part's lower-left bound is (0, 0)
    up_shape, up_eng = _norm(u, ux0, uy0), _norm(p, ux0, uy0)
    cx0, cy0, _, _ = c.bounds
    cr_shape = _norm(c, cx0, cy0)
    eng, ct, cn = plate_engrave(name, title)
    plate = G.rrect(PW, PH, PR)
    if check and not plate.buffer(-3.0).contains(eng):
        raise ValueError("engraving runs within 3 mm of the plate edge")
    # base top with mortises under the two tabs (upright centred on x = 0, y = 0)
    top = G.rrect(BW, BD, 2.0)
    morts = [box(BW / 2 + (x0 - ucx) - 0.15, BD / 2 - (tu + SLOT_CLEARANCE) / 2,
                 BW / 2 + (x1 - ucx) + 0.15, BD / 2 + (tu + SLOT_CLEARANCE) / 2) for x0, x1 in TABS]
    top = top.difference(unary_union(morts))
    front = G.rect(BW, FH)
    end = G.rect(BD - tb, FH)
    zb = BH + uy0           # world z of the upright's lowest point (tab bottoms)
    parts = [
        Part("upright", MU, up_shape, engrave=up_eng, poses=[upright(ux0 - ucx, tu / 2, zb)],
             note="Birch 6: three figures + two dice in one piece; pips engraved on the front face. "
                  "Tabs drop into the base top; the crown tab drops into the head notch."),
        Part("crown", MC, cr_shape, poses=[upright(cx0 - ucx, tc / 2, BH + cy0)],
             note="Walnut 3.2 crown; glue its tab, centred, into the notch in the top figure's head."),
        Part("base_top", MB, top, poses=[Pose((-BW / 2, -BD / 2, FH), (0, 0, 0))],
             note="Walnut 3.2 base top with two mortises for the upright tabs."),
        Part("base_front", MB, front, poses=[upright(-BW / 2, -BD / 2 + tb, 0.0)],
             note="Walnut 3.2 base front; the birch plate is glued on it."),
        Part("base_end", MB, end, poses=[Pose((x, -BD / 2 + tb, 0.0), (90, 0, 90)) for x in (-BW / 2, BW / 2 - tb)],
             note="Walnut 3.2 base ends (x2), glued behind the front and under the top. The back stays open."),
        Part("plate", MP, plate, engrave=eng, poses=[upright(-PW / 2, -BD / 2, BH / 2 - PH / 2)],
             note="Birch 3 name plate: title + family name engraved; glue centred on the base front."),
    ]
    return parts, (ct, cn)


# ------------------------------------------------------------------ cost (costing.py method, Ponoko route + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        mat = (maxx - minx) / 25.4 * (maxy - miny) / 25.4 / 144 * costing.WASTE * sqft
        cut_in = (p.shape.boundary.length + sum(ln.length for ln in p.open_cuts)) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, qty=p.qty, mat=mat, cut_in=cut_in, cut=cut_in * cut_rate,
                         eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN,
                         size=f"{maxx - minx:.0f} x {maxy - miny:.0f}",
                         each=mat + cut_in * cut_rate + eng_sqin * costing.ENGRAVE_PER_SQIN))
    return rows


def unit_cost(parts, n, price=PRICE):
    v = sum(r["qty"] * r["each"] for r in cost_rows(parts))
    fab = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + EXTRAS[0] + fee, v


NOTES = """Niche list: board-game night groups, perpetual group / family champion trophy (build_priority_43 row 12). Comparables: champion cup trophies US$43.50-59 (trophycentral web check in the pre-screen). Typical US$40-60 (estimate), median used **$50** (ceiling +25% = $62.50). Price ${price} (+{over:.0f}%), an estimate.

**Design.** Walnut 3.2 open-backed box base {bw:.0f} x {bd:.0f} x {bh:.0f} mm (front, top, 2 ends), birch 3 name plate {pw:.0f} x {ph:.0f} mm glued on the front. Birch 6 upright {uw:.0f} x {uh:.0f} mm: 3 generic meeple figures + 2 dice (five and three faces) merged into one silhouette, pips ({pd:.1f} mm) and 2.1 mm seams between touching pieces engraved. Walnut 3.2 crown {cw:.0f} x {ch:.0f} mm in a notch on the top figure's head. Overall {bw:.0f} x {bd:.0f} x {oh:.0f} mm. Text in Bahnschrift (geom.FONTS "sans"), emboldened until every stroke is >= 2 mm: title caps {ct:.1f} mm, name caps {cn:.1f} mm. Measured narrowest engraved stroke on the plate: **{ms:.2f} mm**; pips are {pd:.1f} mm discs.

**Vendor split.** Ponoko only, one order (Pololu closed to new laser projects through the end of 2026). Birch, walnut and engraving are costed at costing.py's RATES (Pololu-route rates / walnut ESTIMATE) as a stand-in for Ponoko's own prices, which are not verified. Ponoko parts cost ${v:.2f} a unit, above the $5 at which the $50 floor binds at batch 10.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> family name (+ optional title) -> `personalize.py --csv` writes the personalised plate file + packing slip | Store automation (`personalize.py`) | Only the birch plate changes per order. Long names shrink to fit; under 6 mm letters or a stroke under 2 mm goes to NEEDS_REVIEW.csv |
| Cut + engrave the upright (pips) and plate; cut the crown and the 4 walnut base pieces | Fabricator: Ponoko (one order, all 7 pieces) | Off the laser finished; no stain or paint |
| Glue sachet, 4 felt dots, kraft kit mailer + card | Hardware supplier, drop-shipped to the packer (or Ponoko packs) | Stock catalogue items |
| Glue the base box, the plate, the upright and the crown | Customer (~15 min + 1 h glue) | Tab-and-mortise upright and crown; butt-glued base |
| Remaining Andrew touch | None in the routine flow | Hardware must reach the packer: have Ponoko pack it, or ship hardware separately |
"""


@product
def game_night_champion_trophy():
    parts, (ct, cn) = build()
    up, cr, plate = parts[0], parts[1], parts[5]
    ms = min_stroke(plate.engrave)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    uw, uh = up.shape.bounds[2], up.shape.bounds[3] - TAB_D
    cw, ch = cr.shape.bounds[2], cr.shape.bounds[3]
    oh = cr.poses[0].loc[2] + ch
    prod = Product(
        SLUG, "Game Night Champion Trophy", PRICE, "awards",
        f"Family game-night champion trophy, {BW:.0f} x {BD:.0f} x {oh:.0f} mm ({BW / 25.4:.1f} x {oh / 25.4:.1f} in "
        f"tall): walnut block base with a birch name plate engraved \"{TITLE}\" / \"{NAME}\", and a birch stack of "
        f"three game-piece figures and two dice topped with a walnut crown. Flat-pack, glued together at home.",
        parts, components=[],
        camera="front_3q", stand="table", priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 self-adhesive felt dots (10 mm) for the base",
                  "Kraft kit mailer ~260 x 210 x 30 mm + printed card"],
        assembly=[
            "Base: glue the two walnut end pieces to the back of the walnut front, one flush with each end, "
            "standing upright (the front covers their front edges). Check they are square.",
            "Glue the walnut top on, mortises toward the back half and flush with the front and ends. Weight it "
            "with a book for 30 minutes. The back stays open; it faces the wall.",
            "Glue the engraved birch name plate centred on the base front (equal walnut border all round).",
            "Put a little glue in the two mortises and press the birch upright's tabs in, figures facing the "
            "front, until its feet sit flat on the top.",
            "Glue the walnut crown's tab into the notch in the top figure's head, centred front to back. Let "
            "everything dry 1 hour, then "
            "stick the 4 felt dots under the base corners.",
        ],
        sample_text=f"{TITLE} / {NAME}",
        personalization="Family or group name (e.g. THE PARKS), engraved on the name plate under the title; up to "
                        "18 characters, long names shrink to fit (never under 6 mm letters). The title line "
                        "(default GAME NIGHT CHAMPION) can be changed, up to 20 characters.",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    rows = cost_rows(parts)
    tbl = "| Part | Material | Qty | Size (mm) | Cut (in) | Engrave (sq in) | $ each |\n|---|---|---|---|---|---|---|\n" + "".join(
        f"| {r['part']} | {r['material']} | {r['qty']} | {r['size']} | {r['cut_in']:.1f} | {r['eng_sqin']:.2f} | "
        f"{r['each']:.2f} |\n" for r in rows)
    prod.process_notes = (
        NOTES.format(price=PRICE, over=(PRICE / MEDIAN - 1) * 100, bw=BW, bd=BD, bh=BH, pw=PW, ph=PH, uw=uw, uh=uh,
                     pd=PIP_D, cw=cw, ch=ch, oh=oh, ct=ct, cn=cn, ms=ms, v=v)
        + f"\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\n{tbl}\nUnit cost batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}; single unit ${c1:.2f} (the $50 floor). "
          f"EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod
