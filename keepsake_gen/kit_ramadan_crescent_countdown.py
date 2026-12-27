"""Niche kit (2026-12, niche list batch 03: Ramadan countdown calendars): Ramadan crescent countdown.

Concept: 09_Ideabook/image_queue/out/concept/ramadan-crescent-countdown/main.png (+ in-use.png).

FOUR laser files, customer-assembled (two tabs glued, one split ring):
  crescent  Walnut 3.2 mm (Ponoko), engraved RAMADAN KAREEM / The Hassan Family, two tabs, hanging hole at the tip.
  base      Birch 3 mm (Ponoko while Pololu is closed; Pololu later): 30 engraved day numbers (3 rows of 10), a peg hole above each, two tab slots.
  star      Birch 3 mm (Ponoko; Pololu later): the hanging star, with an eye at its top point.
  marker    Gold mirror acrylic 3 mm (Ponoko): the day marker, a small star with a peg that drops in any day's hole.
Bought: one 15 mm gold-tone split ring (star -> crescent tip), glue sachet, felt dots.

Step 0 (cost budget before modelling, see BUILD_NOTES.md): the concept as specified (about 300 mm wide, layered
6 mm base, engraved rings round every number) costs about $37 to make and would need about $84. Simplified up front
to a 184 mm base / 140 mm crescent, a single 3 mm birch base, and numbers without the engraved rings.

World: base flat on the table (z = 0 .. 3), front edge toward the camera (-Y). Crescent upright in the base's slots.
"""
import math

from shapely.geometry import Polygon
from shapely.ops import unary_union

import costing
import geom as G
import r13_home as H
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "ramadan-crescent-countdown"
GREETING, FAMILY = "RAMADAN KAREEM", "The Hassan Family"
WAL, BIR, GOLD = "walnut_3", "birch_3", "acrylic_gold_3"
FONT = "clean_bold"            # Outfit SemiBold (OFL), rounded geometric sans like the concept
NUM_FONT = "engrave_sans"      # day numbers: Josefin Sans SemiBold, narrow numerals bill the least engraving box
PRICE = 52

# ---- crescent (centre coordinates: outer circle centre at the origin, mm)
R = 68.0                                       # outer radius -> crescent 136 mm wide
HOLLOW = (0.24 * R, 0.28 * R, 0.66 * R, 0.56 * R)   # inner ellipse cx, cy, rx, ry (measured off the concept)
A_LOW, A_TOP = -3.0, 72.0                      # blunt tip ends (polar angle of the cut, degrees)
FLAT = -0.84 * R                               # flat bottom that stands on the base
TAB_W, TAB_IN = 14.0, 11.0                     # tab width; tab centre this far in from the flat's ends
HOLE_D, HOLE_A = 3.0, 76.5                     # split-ring hole at the top tip
CAP1, CAP2 = 6.3, 6.0                          # RAMADAN KAREEM / family line, caps (mm)
Y1, Y2 = -0.475 * R, -0.475 * R - 12.4         # baselines (centre coordinates)
TEXT_CX = -2.0
LINE1_W, LINE2_W = 112.0, 96.0                 # boxes the lines must fit (shrink-to-fit, never below 6 mm)

# ---- base (local coordinates, origin at the front-left corner, +y away from the viewer)
BW, BD, BR = 178.0, 70.0, 6.0
MARGIN_X = 7.0
ROW_PITCH, ROW0 = 19.0, 7.0                    # number baselines 7 / 26 / 45 (front row 21-30)
NCAP = 6.0                                     # day numbers, 6 mm digits
PEG_D = 3.6                                    # peg hole: takes the 1.8 x 3 mm marker peg (diagonal 3.50)
PEG_UP = NCAP + 4.2                            # hole centre above the number's baseline
SLOT_Y0 = 60.0                                 # front edge of the tab slots

# ---- star + marker
STAR_RO, STAR_RI, EYE_R, EYE_HOLE = 15.5, 7.3, 3.8, 2.4
MK_RO, MK_RI, PEG_W, PEG_LEN = 8.0, 3.8, 1.8, 3.0
RING_R, RING_TUBE = 6.9, 0.6                   # 15 mm split ring (wire 1.2 mm)
MARK_DAY = 12

HW_COST = 0.25 + 0.08 + 0.10                   # ESTIMATE: glue sachet, 15 mm split ring, 4 felt dots
BOX = 2.05                                     # flat kit mailer + printed card
EXTRAS = (round(HW_COST + BOX, 2), "15 mm gold-tone split ring, wood-glue sachet, 4 felt dots, flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)       # runtime only; the coordinator adds the line to costing.py


# ------------------------------------------------------------------ helpers
def min_stroke(geom, lo=0.5, hi=3.0):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses
    nothing but corner tips (< 0.6 mm^2 pieces). Same method as kit_tail_hair_memorial."""
    if geom is None or geom.is_empty:
        return 0.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(14):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def _sector(a0, a1, rad=3 * R, n=40):
    pts = [(0.0, 0.0)] + [(rad * math.cos(math.radians(a0 + k * (a1 - a0) / n)),
                           rad * math.sin(math.radians(a0 + k * (a1 - a0) / n))) for k in range(n + 1)]
    return Polygon(pts)


def _hollow():
    cx, cy, rx, ry = HOLLOW
    return G.ellipse(cx, cy, rx, ry, res=256)


def _ray_exit(theta):
    """Radius at which a ray from the origin leaves the hollow ellipse (the origin is inside it)."""
    cx, cy, rx, ry = HOLLOW
    c, s = math.cos(math.radians(theta)), math.sin(math.radians(theta))
    a = (c / rx) ** 2 + (s / ry) ** 2
    b = -2 * (cx * c / rx ** 2 + cy * s / ry ** 2)
    k = (cx / rx) ** 2 + (cy / ry) ** 2 - 1
    return (-b + math.sqrt(b * b - 4 * a * k)) / (2 * a)


def hole_centre():
    """Centre of the split-ring hole, midway across the strip just inside the top tip's end."""
    r = (_ray_exit(HOLE_A) + R) / 2
    return r * math.cos(math.radians(HOLE_A)), r * math.sin(math.radians(HOLE_A))


def tab_centres():
    half = R * math.sqrt(1 - (FLAT / R) ** 2)
    return [-(half - TAB_IN), half - TAB_IN]


# crescent local frame: x' = x + R, y' = y - FLAT + base thickness (tab bottom at y' = 0)
def to_local(g):
    from shapely import affinity
    return affinity.translate(g, R, -FLAT + T(BIR))


def crescent_body():
    """Crescent in centre coordinates, without tabs and hole."""
    c = G.circle(0, 0, R, res=256).difference(_hollow())
    c = c.difference(_sector(A_LOW, A_TOP))                       # blunt ends on both tips
    c = c.difference(G.rect(4 * R, 2 * R, -2 * R, FLAT - 2 * R))  # flat bottom
    c = c.buffer(-1.5, join_style="round").buffer(1.5, join_style="round")   # soften the tip corners
    return max(G.polys(c), key=lambda p: p.area)


def crescent_shape():
    tb = T(BIR)
    tabs = [G.rect(TAB_W, tb + 0.6, x - TAB_W / 2, FLAT - tb) for x in tab_centres()]
    hx, hy = hole_centre()
    c = unary_union([crescent_body()] + tabs).difference(G.circle(hx, hy, HOLE_D / 2, res=32))
    return to_local(c.buffer(0))


def crescent_text(greeting=GREETING, family=FAMILY):
    """Two centred lines, shrunk to their boxes; returns (geometry in local coords, caps)."""
    def line(s, cap, y, w):
        g, gw = H.bold_text(s, FONT, cap, TEXT_CX, y)
        c = cap
        while gw > w and c > 6.0:
            c = max(6.0, c - 0.1)
            g, gw = H.bold_text(s, FONT, c, TEXT_CX, y)
        if gw > w + 0.01:
            raise ValueError(f"'{s}' does not fit its {w:.0f} mm line at 6 mm letters")
        return g, c
    g1, c1 = line(greeting, CAP1, Y1, LINE1_W)
    g2, c2 = line(family, CAP2, Y2, LINE2_W)
    g = unary_union([g1, g2])
    if not crescent_body().buffer(-3.0).contains(g):
        raise ValueError("engraving runs closer than 3 mm to the crescent's edge")
    return to_local(g), {"greeting": c1, "family": c2}


# ------------------------------------------------------------------ base
def grid():
    """(day, number centre x, baseline y, hole centre) for days 1..30; row of 1-10 at the back."""
    pitch = (BW - 2 * MARGIN_X) / 10
    out = []
    for i in range(30):
        col, row = i % 10, i // 10
        cx = MARGIN_X + pitch * (col + 0.5)
        y = ROW0 + ROW_PITCH * (2 - row)
        out.append((i + 1, cx, y, (cx, y + PEG_UP)))
    return out


def slot_rects():
    w = TAB_W + SLOT_CLEARANCE
    d = T(WAL) + SLOT_CLEARANCE
    return [G.rect(w, d, BW / 2 + x - w / 2, SLOT_Y0) for x in tab_centres()]


def base_shape():
    holes = [G.circle(hx, hy, PEG_D / 2, res=32) for _, _, _, (hx, hy) in grid()]
    return G.rrect(BW, BD, BR).difference(unary_union(holes + slot_rects())).buffer(0)


def base_engraving():
    return unary_union([H.bold_text(str(d), NUM_FONT, NCAP, cx, y, min_stroke=2.1)[0] for d, cx, y, _ in grid()])


# ------------------------------------------------------------------ star + marker
def _soft_star(ro, ri, soften):
    s = G.star(0, 0, ro, ri)
    return s.buffer(-soften, join_style="round").buffer(soften, join_style="round") \
            .buffer(soften * 0.6, join_style="round").buffer(-soften * 0.6, join_style="round")


def star_shape():
    """Hanging star, local origin at its centre (shifted later); eye lug at the top point."""
    s = unary_union([_soft_star(STAR_RO, STAR_RI, 1.6), G.circle(0, STAR_RO - 1.0, EYE_R, res=48)])
    s = s.difference(G.circle(0, STAR_RO - 1.0, EYE_HOLE / 2, res=32))
    from shapely import affinity
    return affinity.translate(s.buffer(0), STAR_RO, STAR_RO)          # lower-left near (0, 0)


def marker_shape():
    """Gold day marker: soft star with a peg under it. Legs rest on the base, the peg sits in the hole."""
    s = _soft_star(MK_RO, MK_RI, 0.8)
    leg = s.bounds[1]
    peg = G.rect(PEG_W, PEG_LEN + (-leg - MK_RI) + 1.0, -PEG_W / 2, leg - PEG_LEN)
    from shapely import affinity
    return affinity.translate(unary_union([s, peg]).buffer(0), MK_RO, PEG_LEN - leg)   # peg bottom at y=0


# ------------------------------------------------------------------ notes
TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Per-order text -> files | `personalize.py --csv` | greeting + family line on the crescent; failures go to NEEDS_REVIEW.csv |
| Cut + engrave all four parts | **Ponoko** (Ponoko-only route) | Walnut 3.2 mm crescent (personalised), birch 3 mm base + star, gold mirror acrylic 3 mm marker; one order, one $50 floor. Pololu is closed to new laser work through end of 2026, so the Pololu split (birch at Pololu) is the 2027+ fallback only |
| Split ring, glue sachet, felt dots, mailer + card | Hardware supplier, drop-shipped to the customer (or to Ponoko if it will insert) | Catalog items |
| Pack the laser parts | Ponoko | Ships flat to the customer; the hardware bag arrives separately unless Ponoko inserts it |
| Glue the crescent into the base, hang the star, place the marker | Customer (5 minutes + 30 min glue) | No tools |

Andrew's hands: none.
"""


def cost_split(prod, price, n=10):
    """Two-vendor unit cost: Ponoko (walnut + gold acrylic) with its $50 order floor, Pololu birch with $25."""
    rows = {"Ponoko": 0.0, "Pololu": 0.0}
    for p in prod.parts:
        _, sqft, cut_rate, *_ = costing.RATES[p.material]
        minx, miny, maxx, maxy = p.shape.bounds
        mat = (maxx - minx) * (maxy - miny) / 645.16 / 144 * costing.WASTE * sqft
        cut = p.shape.boundary.length / 25.4 * cut_rate
        eng = costing.engrave_sqin(p.engrave) * costing.ENGRAVE_PER_SQIN
        rows["Pololu" if p.material.startswith("birch") else "Ponoko"] += p.qty * (mat + cut + eng)
    floors = {"Ponoko": 50.0, "Pololu": 25.0}
    fab = sum(max(v * n, floors[r]) for r, v in rows.items()) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    unit = fab + EXTRAS[0] + fee
    # Ponoko-only route (Pololu closed to new laser work through end 2026): every part at costing.py's rates
    # (ESTIMATE: Ponoko's own birch / engraving prices are not in costing.py), one $50 floor for the order
    var_all = sum(rows.values())
    fab_p = max(var_all * n, 50.0) / n
    unit_p = fab_p + EXTRAS[0] + fee
    return dict(var=rows, fab=fab, fee=fee, unit=unit, margin=(price - unit) / price,
                fab_ponoko_only=fab_p, unit_ponoko_only=unit_p, margin_ponoko_only=(price - unit_p) / price)


# ------------------------------------------------------------------ build
Y0 = -45.0          # world y of the base's front edge


def build(greeting=GREETING, family=FAMILY):
    tb, tw, tg = T(BIR), T(WAL), T(GOLD)
    eng, caps = crescent_text(greeting, family)
    y_cres_back = Y0 + SLOT_Y0 + SLOT_CLEARANCE / 2 + tw
    cres = Part("crescent", WAL, crescent_shape(), engrave=eng,
                poses=[upright(-R, y_cres_back, 0.0)],
                note=f"Walnut 3.2 mm crescent, engrave \"{greeting}\" / \"{family}\" on the front face (solid fill). "
                     f"Two tabs drop through the base; 3 mm hole at the top tip for the split ring.")
    base = Part("base", BIR, base_shape(), engrave=base_engraving(), poses=[flat(-BW / 2, Y0, 0.0)],
                note="Birch 3 mm base: 30 engraved day numbers (6 mm, solid fill), 30 x 3.6 mm peg holes, "
                     "two 14.15 x 3.35 mm tab slots.")
    # hanging star on the split ring (ring in the y-z plane, through the tip hole and the star's eye)
    hx, hy = hole_centre()
    z_hole = hy - FLAT + tb
    ring_cz = z_hole + HOLE_D / 2 - RING_TUBE - RING_R
    eye_z = ring_cz - RING_R + RING_TUBE - EYE_HOLE / 2
    y_mid = y_cres_back - tw / 2
    star_x0, star_z0 = hx - STAR_RO, eye_z - (STAR_RO - 1.0) - STAR_RO
    star = Part("star", BIR, star_shape(), poses=[upright(star_x0, y_mid + tb / 2, star_z0)],
                note="Birch 3 mm hanging star with a 2.4 mm eye hole; hangs from the crescent tip on the split ring.")
    # marker in the hole above the chosen day (its legs rest on the base, peg in the hole)
    d, cx, y, (px, py) = grid()[MARK_DAY - 1]
    mk = marker_shape()
    mk_cx = (mk.bounds[0] + mk.bounds[2]) / 2
    marker = Part("marker", GOLD, mk, poses=[upright(-BW / 2 + px - mk_cx, Y0 + py + tg / 2, 0.0)],
                  note="Gold mirror acrylic 3 mm day marker: a 16 mm star with a 1.8 x 3 mm peg that drops into "
                       "any day's hole.")
    comps = [Component("split_ring_15mm", "torus", (RING_R, RING_TUBE), "brass",
                       [Pose((hx, y_mid, ring_cz), (0, 90, 0))],
                       note="bought 15 mm gold-tone split ring")]
    for i, (x, yy) in enumerate([(-BW / 2 + 10, Y0 + 10), (BW / 2 - 10, Y0 + 10),
                                 (-BW / 2 + 10, Y0 + BD - 10), (BW / 2 - 10, Y0 + BD - 10)]):
        comps.append(Component(f"felt_dot_{i}", "cyl", (4.5, 1.0), "black_metal", [Pose((x, yy, -1.0))],
                               note="felt dot under the base, bought part"))
    return [cres, base, star, marker], comps, caps


NOTES = """Niche-list kit (batch 03, Ramadan countdown calendars, score 9). Four laser files: walnut crescent, birch
base, birch hanging star, gold-acrylic day marker. One bought split ring hangs the star.

**Vendor split:** launch route is **Ponoko only** (all four parts): Pololu is closed to new laser projects through
the end of 2026 and this kit must ship by early January 2027 (Ramadan starts ~8 Feb 2027). Ponoko stocks walnut,
birch and gold mirror acrylic. Later fallback: birch base + star at Pololu, walnut + marker at Ponoko. The
personalised part is the crescent. costing.py prices all parts on its Pololu-route rates (it has no Ponoko route);
the tables below add Ponoko's $50 order floor.

**Simplified up front (Step 0):** about 184 x 74 x 132 mm instead of about 300 x 280 mm; one 3 mm birch base instead
of a layered base; the day numbers are engraved without the concept's engraved circles (30 rings would bill
~15 sq in of engraving, about +$15); the marker is a laser-cut gold-acrylic star rather than a bought brass star.
Raw walnut and raw birch, no stain or paint.
"""


@product
def ramadan_crescent_countdown(greeting=GREETING, family=FAMILY):
    parts, comps, caps = build(greeting, family)
    cres = parts[0]
    ms = min(min_stroke(cres.engrave), min_stroke(parts[1].engrave))
    height = cres.shape.bounds[3]
    summary = (f"Ramadan crescent countdown, {BW:.0f} W x {BD:.0f} D x {height:.0f} H mm ({BW / 25.4:.1f} x "
               f"{BD / 25.4:.1f} x {height / 25.4:.1f} in): a {2 * R:.0f} mm walnut crescent engraved "
               f"\"{greeting}\" / \"{family}\" standing on a birch base with 30 engraved day numbers and peg holes, a "
               f"birch star hanging from the crescent tip and a gold star marker that moves from day to day.")
    prod = Product(
        SLUG, "Ramadan Crescent Countdown", PRICE, "seasonal", summary, parts, components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=["1 x 15 mm gold-tone split ring (hangs the star)",
                  "1 x wood-glue sachet (5 ml)",
                  "4 x self-adhesive felt dot, 9 mm",
                  "1 x printed card: assembly + how to use the countdown"],
        assembly=[
            "Put a drop of glue in each of the two slots at the back of the birch base.",
            "Push the walnut crescent's two tabs down into the slots, engraved side facing the numbers, until the "
            "crescent sits flat on the base. Wipe off any glue and leave it 30 minutes.",
            "Thread the split ring through the hole at the crescent's top tip, then through the eye of the birch "
            "star, and turn it until the star hangs free inside the crescent.",
            "Stick the four felt dots under the corners of the base.",
            "Each evening of Ramadan, move the gold star marker to the next day's hole (its peg drops into the "
            "hole above the number).",
        ],
        sample_text=f"{greeting} / {family}",
        personalization=("Greeting (up to 16 capitals, default RAMADAN KAREEM) and family line (up to 18 "
                         "characters, e.g. The Hassan Family); both shrink to fit the crescent, never below 6 mm."),
    )
    prod._hw_cost = HW_COST
    notes, _, _ = H.profit_notes(prod, PRICE, "niche list: Ramadan countdown calendars US$22-82; Etsy engraved "
                                 "calendar boxes $31-36, lantern calendar $50, LED mosque calendar $82; median of the "
                                 "four listings ~$42, ceiling +25% = $52.50", box=BOX,
                                 hw_note="(glue, split ring, felt dots) ")
    c = cost_split(prod, PRICE)
    pon = (f"\n### Two-vendor check with the Ponoko floor (batch of 10)\n\n"
           f"| Vendor | Variable per kit | Order floor | Per kit at 10 |\n|---|---|---|---|\n"
           f"| Ponoko (walnut + gold acrylic) | ${c['var']['Ponoko']:.2f} | $50 | "
           f"${max(c['var']['Ponoko'] * 10, 50) / 10:.2f} |\n"
           f"| Pololu (birch) | ${c['var']['Pololu']:.2f} | $25 | ${max(c['var']['Pololu'] * 10, 25) / 10:.2f} |\n\n"
           f"Fabrication ${c['fab']:.2f} + extras ${EXTRAS[0]:.2f} + card fee ${c['fee']:.2f} = unit cost "
           f"**${c['unit']:.2f}**, margin **{c['margin'] * 100:.1f}%** at ${PRICE}.\n\n"
           f"**Ponoko-only route (used while Pololu is closed):** all parts ${c['var']['Ponoko'] + c['var']['Pololu']:.2f} "
           f"variable, x10 above the single $50 floor -> fabrication ${c['fab_ponoko_only']:.2f}, unit "
           f"**${c['unit_ponoko_only']:.2f}**, margin **{c['margin_ponoko_only'] * 100:.1f}%** (birch and engraving at "
           f"costing.py's Pololu-route rates as a proxy; get one real Ponoko quote).\n")
    lettering = (f"\n**Lettering:** Outfit SemiBold (OFL) through geom.FONTS, stems thickened to >= 2 mm; greeting "
                 f"{caps['greeting']:.1f} mm caps, family line {caps['family']:.1f} mm caps, day numbers {NCAP:.1f} mm. "
                 f"Thinnest engraved stroke measured: {ms:.2f} mm.\n")
    prod.process_notes = NOTES + lettering + "\n" + notes + pon + "\n" + TOUCH
    return prod
