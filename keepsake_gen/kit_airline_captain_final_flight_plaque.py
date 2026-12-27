"""Niche kit (batch_59, airline pilot retirement): airline captain final-flight plaque.

Concept: 09_Ideabook/image_queue/out/concept/airline-captain-final-flight-plaque/main.png (+ in-use.png): a
rounded-rectangle walnut plaque standing in two walnut slot feet on a desk. Engraved in bold capitals:
CAPT. DANA MORALES at the top, FINAL FLIGHT and 1993 - 2027 below a raised birch twin-jet airliner seen head-on
(generic: round fuselage with cockpit windows, swept-up wings with winglets, two ring engines, tail fin and
stabilisers), and a gold mirror four-bar captain's epaulette strip under the years.

Cluster C2 (shared award plaque, lead truck-championship-class-plaque): award_plaque_common.py builds a birch board
with a walnut header band on an arched outline, which is not this concept (walnut back, birch jet, gold bars). So this
kit is standalone: it imports only the lettering engine and the measuring functions from award_plaque_common
(read-only; nothing in that module is changed). Board / foot / lean pose follow kit_golden_spike_layout_plaque.py
(copied, not imported).

Parts (4 laser parts, 8 pieces, 3 materials, 1 vendor: Ponoko, one order):
  back  walnut 3.2, 240 x 170, R12 corners. Name, title and years engraved (per order).            (Ponoko)
  jet   birch 3, ~207 x 57 head-on twin-jet silhouette, engine inlets cut through, cockpit windows
        engraved. Standard file. Glued on.                                                            (Ponoko)
  bar   gold mirror acrylic 3, 60 x 6 x 4: the epaulette's four bars, glue dots. Standard file.      (Ponoko)
  foot  walnut 3.2 x 2, rounded slot-in desk feet, plaque leans back 10 deg. Standard file.          (Ponoko)
Bought: glue sachet (jet), 8 glue dots (bars), 4 felt dots, sawtooth hanger, placement card, flat mailer.

Customer text is a person's name plus generic lines only. Airline names, aircraft makers and model names, and
other organisation words are refused by DENY (-> NEEDS_REVIEW). The jet is a generic head-on twin-jet: no livery,
no logo, no type-specific features.

World: plaque centred on x = 0; it stands in the feet leaning back LEAN deg, its rear-bottom edge at y = 0,
z = SLOT_Z; front toward -Y, desk at z = 0, mm.
"""
import math
import os
import re
import sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from award_plaque_common import (candidates, flat_line, line_width, min_gap, min_stroke,  # noqa: E402,F401
                                 min_web, norm)
from builders import T  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "airline-captain-final-flight-plaque"
RANKS = ("CAPT.", "CAPTAIN", "NONE")
TITLES = ("FINAL FLIGHT", "LAST FLIGHT", "FINAL LANDING", "RETIRED")
RANK, NAME, TITLE, YEAR_FROM, YEAR_TO = "CAPT.", "Dana Morales", "FINAL FLIGHT", "1993", "2027"   # concept text
LONG = dict(rank="CAPT.", name="Alejandra Villanueva", title="FINAL LANDING", year_from="1988", year_to="2027")
PRICE = 89
PLAN, CEILING = 89.0, 111.0

MB, MJ, MG = "walnut_3", "birch_3", "acrylic_gold_3"   # all have costing.py rates (Pololu-route proxy for Ponoko)
tb, tj, tg = T(MB), T(MJ), T(MG)

# ------------------------------------------------------------------ dimensions (mm, board lower-left = 0, 0)
BW, BH, BR = 240.0, 170.0, 12.0
EDGE = 11.0                          # engraving keeps this far inside the board edge
CLEAR = 4.0                          # engraving keeps this far from the jet / bars
JET_CY = 103.6                       # fuselage centre height on the board
BAR_W, BAR_H, BAR_GAP, BAR_Z0, BAR_R = 60.0, 6.0, 2.6, 13.0, 0.8
HANGER_DROP = 22.0

LEAN = 10.0                          # deg the plaque leans back in the feet
SLOT_Z = 6.0                         # plaque bottom edge height in the feet
SLOT_CLR = 0.15                      # slot clearance each side (3.2 walnut -> 3.5 slot)
FOOT_X = 82.0                        # foot centre lines at x = +-FOOT_X
FOOT_H, FOOT_F, FOOT_B = 34.0, 22.0, 24.0   # foot height, reach in front of / behind the plaque's rear-bottom edge

MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0

# line layouts: key, nominal cap, min cap, baseline at nominal cap, fit modes
LAYOUT = [("name", 13.0, 10.0, 145.5, ("wide", "cond")),
          ("title", 13.0, 10.0, 67.0, ("wide", "cond")),
          ("years", 12.0, 10.0, 50.0, ("wide", "cond"))]
LINE_W = BW - 2 * EDGE

DENY = re.compile(
    r"\b(AIRLINES?|AIRWAYS|AIR ?LINES|AIRLIFT|AVIATION|AEROSPACE|AERO|AIR|JET|JETS|EXPRESS|CARGO|INTERNATIONAL|INTL|"
    r"REGIONAL|CONNECTION|SHUTTLE|INC|LLC|CORP|CO|COMPANY|GROUP|UNIVERSITY|COLLEGE|STATE|INSTITUTE|ACADEMY|U OF|"
    r"SCHOOL|CLUB|TEAM|NAVY|ARMY|MARINES?|USAF|USN|USMC|FORCE|GUARD|"
    r"DELTA|UNITED|AMERICAN|SOUTHWEST|ALASKA|JETBLUE|SPIRIT|FRONTIER|HAWAIIAN|ALLEGIANT|SUN ?COUNTRY|SKYWEST|ENVOY|"
    r"REPUBLIC|ENDEAVOR|PIEDMONT|PSA|HORIZON|BREEZE|AVELO|FEDEX|UPS|ATLAS|KALITTA|POLAR|NETJETS|"
    r"CONTINENTAL|NORTHWEST|TWA|PAN ?AM|US ?AIRWAYS|AIRTRAN|VIRGIN|LUFTHANSA|EMIRATES|QATAR|ETIHAD|QANTAS|"
    r"WESTJET|AIR ?CANADA|BRITISH|KLM|AIR ?FRANCE|IBERIA|RYANAIR|EASYJET|SINGAPORE|CATHAY|AEROMEXICO|LATAM|AVIANCA|"
    r"COPA|VOLARIS|JAL|KOREAN|TURKISH|SWISS|FINNAIR|SAS|AER ?LINGUS|ICELANDAIR|"
    r"BOEING|AIRBUS|EMBRAER|BOMBARDIER|CANADAIR|MCDONNELL|DOUGLAS|LOCKHEED|CESSNA|GULFSTREAM|PIPER|BEECHCRAFT|"
    r"DASSAULT|FALCON|LEARJET|ATR|DE ?HAVILLAND|DASH|CRJ|ERJ|DC|MD|B7\d7|A3\d\d|7\d7|CONCORDE|DREAMLINER|JUMBO)\b")

HW_COST = 0.77      # ESTIMATE: glue sachet 0.30, 8 glue dots 0.12, 4 felt dots 0.20, sawtooth hanger 0.15
BOX = 2.10          # ESTIMATE: 280 x 210 flat kraft mailer + stiffener 1.80, printed placement card 0.30
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 8 glue dots, 4 felt dots, sawtooth hanger, 280 x 210 flat "
          "mailer + placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0


# ------------------------------------------------------------------ shapes
def back_shape():
    return G.rrect(BW, BH, BR, res=24)


def _closing(g, r):
    return g.buffer(r, quad_segs=12).buffer(-r, quad_segs=12)


def _opening(g, r):
    return g.buffer(-r, quad_segs=12).buffer(r, quad_segs=12)


def _mirror(g):
    return unary_union([g, affinity.scale(g, -1.0, 1.0, origin=(0, 0))])


# head-on twin-jet (local coords: fuselage centre at 0, 0; y up). Generic airliner, studied from the concept:
# round fuselage, low wings with dihedral and upswept winglets, under-wing ring engines on short pylons, two
# flap-track fairings under each wing, a tall fin and small stabilisers with dihedral.
FUS_R = 15.0
WING = [(6.0, -2.5), (93.5, 8.6), (96.5, 8.4), (96.5, 4.2), (6.0, -10.5)]     # right wing: root top, tip, root bottom
WINGLET = ((95.0, 5.8), (101.4, 19.5), 3.8)                                    # centreline ends, width
STAB = [(5.0, 14.5), (33.0, 19.6), (34.0, 18.4), (33.0, 16.2), (5.0, 10.0)]
FIN = [(-4.4, 12.0), (4.4, 12.0), (1.8, 37.0), (-1.8, 37.0)]
ENG_X, ENG_Y, ENG_R, ENG_HOLE = 43.0, -11.0, 8.2, 4.3
PYLON_W = 5.0
FAIRINGS = (63.0, 81.0)              # flap-track fairing x positions (under the wing)
FAIR_W, FAIR_H = 3.6, 4.2
WINDOWS = [(-9.35, -5.95), (-4.25, -0.85), (0.85, 4.25), (5.95, 9.35)]   # cockpit window x spans (engraved)
WIN_Y0, WIN_Y1 = 3.6, 7.8


def _wing_lower_y(x):
    (x0, y0), (x1, y1) = WING[4], WING[3]
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)


@lru_cache(maxsize=None)
def jet_local():
    """(outline, engraving) of the jet, local coords (fuselage centre 0, 0)."""
    right = [Polygon(WING), LineString(WINGLET[:2]).buffer(WINGLET[2] / 2, cap_style=2, join_style=2),
             Polygon(STAB)]
    wl = _wing_lower_y(ENG_X)
    right.append(box(ENG_X - PYLON_W / 2, ENG_Y, ENG_X + PYLON_W / 2, wl + 1.0))
    right.append(Point(ENG_X, ENG_Y).buffer(ENG_R, quad_segs=24))
    for fx in FAIRINGS:
        ly = _wing_lower_y(fx)
        right.append(G.rrect(FAIR_W, FAIR_H + 1.5, 1.4, fx - FAIR_W / 2, ly - FAIR_H))
    body = unary_union([_mirror(unary_union(right)), Point(0, 0).buffer(FUS_R, quad_segs=32), Polygon(FIN)])
    body = _closing(body, 1.6)                                    # small fillets where pieces meet
    holes = _mirror(Point(ENG_X, ENG_Y).buffer(ENG_HOLE, quad_segs=24))
    shape = body.difference(holes).simplify(0.02)
    win = unary_union([Polygon([(a, WIN_Y0), (b, WIN_Y0), (b - 0.3, WIN_Y1), (a + 0.3, WIN_Y1)])
                       for a, b in WINDOWS])
    return shape, win


@lru_cache(maxsize=None)
def jet_on_board():
    s, w = jet_local()
    return affinity.translate(s, BW / 2, JET_CY), affinity.translate(w, BW / 2, JET_CY)


@lru_cache(maxsize=None)
def bar_shapes():
    """The epaulette's four bars on the board (board coords), top bar first."""
    out = []
    for i in range(4):
        z = BAR_Z0 + (3 - i) * (BAR_H + BAR_GAP)
        out.append(G.rrect(BAR_W, BAR_H, BAR_R, BW / 2 - BAR_W / 2, z, res=6))
    return out


def check_name(name):
    n = norm(name)
    if not n:
        raise ValueError("name is required")
    hit = DENY.search(n)
    if hit:
        raise ValueError(f"name contains '{hit.group(0)}': airline, aircraft maker / model and organisation names are "
                         f"not engraved -> NEEDS_REVIEW")
    if re.search(r"\d", n):
        raise ValueError("name contains digits (flight / aircraft numbers are not engraved) -> NEEDS_REVIEW")
    return n


def text_lines(rank, name, title, year_from, year_to):
    r = norm(rank) or "NONE"
    if r not in RANKS:
        raise ValueError(f"rank must be one of {', '.join(RANKS)}")
    n = check_name(name)
    t = norm(title)
    if t not in TITLES:
        raise ValueError(f"title must be one of {', '.join(TITLES)}")
    yf, yt = norm(year_from), norm(year_to)
    for y in (yf, yt):
        if not re.fullmatch(r"(19|20)\d\d", y):
            raise ValueError(f"year '{y}' must be a 4-digit year 1900-2099")
    if int(yf) >= int(yt):
        raise ValueError("first year must be before the final year")
    line1 = n if r == "NONE" else f"{r} {n}"
    return dict(name=line1, title=t, years=f"{yf} - {yt}")


def _fit(key, s, cap, cmin, base, modes, width):
    for c, m in candidates(cap, cmin, modes):
        if line_width(s, c, m) <= width + 1e-6:
            return c, m, base + (cap - c) / 2
    raise ValueError(f"{key} '{s}' too long for its line at >= {cmin:g} mm caps -> NEEDS_REVIEW")


def board_text(vals):
    geo, caps = [], {}
    for key, cap, cmin, base, modes in LAYOUT:
        c, m, b = _fit(key, vals[key], cap, cmin, base, modes, LINE_W)
        geo.append(flat_line(vals[key], c, m, BW / 2, b))
        caps[key] = (c, m)
    return unary_union(geo), caps


@lru_cache(maxsize=None)
def foot_shape():
    """Rounded slot-in desk foot (side profile, local x = depth from the front, local y = height). The plaque's
    bottom edge drops into the angled slot; returns (shape, x offset of the plaque's rear-bottom edge in local x).
    Slot geometry copied from kit_golden_spike_layout_plaque.py; outline rounded on top like the concept's feet."""
    s, c = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))

    def board_local(w0, w1, v0, v1):      # rectangle in plaque coords (w = thickness toward front, v = up the plaque)
        pts = [(w0, v0), (w1, v0), (w1, v1), (w0, v1)]
        return Polygon([(-w * c + v * s, SLOT_Z + w * s + v * c) for w, v in pts])   # world (Y, Z)

    r = 15.0
    body = unary_union([box(-FOOT_F, 0.0, FOOT_B, FOOT_H - r),
                        G.rrect(FOOT_F + FOOT_B, 2 * r, r, -FOOT_F, FOOT_H - 2 * r, res=16)])
    slot = board_local(-SLOT_CLR, tb + SLOT_CLR, 0.0, 80.0)
    f = body.difference(slot).simplify(0.02)
    x0 = f.bounds[0]
    return affinity.translate(f, -x0, 0.0), -x0


# ------------------------------------------------------------------ build
def parts_for(rank=RANK, name=NAME, title=TITLE, year_from=YEAR_FROM, year_to=YEAR_TO):
    vals = text_lines(rank, name, title, year_from, year_to)
    board = back_shape()
    jet, win = jet_on_board()
    bars = bar_shapes()
    eng, caps = board_text(vals)
    raised = unary_union([jet] + bars)
    if not board.buffer(-EDGE + 1e-6).contains(eng):
        raise ValueError(f"engraving runs within {EDGE:g} mm of the board edge")
    if raised.buffer(CLEAR).intersects(eng):
        raise ValueError("engraved text runs into the jet or the epaulette bars")
    if not board.buffer(-8.0).contains(raised):
        raise ValueError("jet / bars run off the board")
    ms = min(min_stroke(eng), min_stroke(win))
    mg = min(min_gap(eng), min_gap(win))
    mw = min(min_web(jet), min_web(bars[0]))
    mc = min(c for c, _ in caps.values())
    if ms < MIN_STROKE:
        raise ValueError(f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    if mg < MIN_GAP:
        raise ValueError(f"engraved gap {mg:.2f} mm < {MIN_GAP} mm")
    if mw < MIN_WEB:
        raise ValueError(f"cut web {mw:.2f} mm < {MIN_WEB} mm")
    if mc < MIN_TEXT - 1e-6:
        raise ValueError(f"text {mc:.1f} mm < {MIN_TEXT} mm")
    return board, jet, win, bars, eng, caps, vals, dict(stroke=ms, gap=mg, web=mw, text=mc)


def _lean_pose(x_left, u, v, w):
    """Pose of a part lying on the plaque at plaque coords (u, v) on the face at depth w (0 = rear face)."""
    a = math.radians(90.0 - LEAN)
    return Pose((x_left + u, v * math.cos(a) - w * math.sin(a), SLOT_Z + v * math.sin(a) + w * math.cos(a)),
                (90.0 - LEAN, 0.0, 0.0))


def build(rank=RANK, name=NAME, title=TITLE, year_from=YEAR_FROM, year_to=YEAR_TO):
    """Personalised part (back) + standard parts (jet, bar x 4, foot x 2) + components + info.
    Raises ValueError -> NEEDS_REVIEW."""
    board, jet, win, bars, eng, caps, vals, meas = parts_for(rank, name, title, year_from, year_to)
    x0 = -BW / 2
    jx0, jy0 = jet.bounds[:2]
    fs, fy = foot_shape()
    parts = [
        Part("back", MB, board, engrave=eng, poses=[_lean_pose(x0, 0.0, 0.0, 0.0)],
             note=f"Walnut 3.2 back, {BW:.0f} x {BH:.0f}, R{BR:.0f} corners: name, title and years engraved "
                  f"(per order)."),
        Part("jet", MJ, affinity.translate(jet, -jx0, -jy0), engrave=affinity.translate(win, -jx0, -jy0),
             poses=[_lean_pose(x0 + jx0, 0.0, jy0, tb)],
             note=f"Birch 3 head-on twin-jet, {jet.bounds[2] - jx0:.0f} x {jet.bounds[3] - jy0:.0f} mm, engine "
                  f"inlets cut through, cockpit windows engraved. Glue on centred (placement card)."),
        Part("bar", MG, G.rrect(BAR_W, BAR_H, BAR_R, res=6),
             poses=[_lean_pose(x0 + b.bounds[0], 0.0, b.bounds[1], tb) for b in bars],
             note=f"Gold mirror acrylic 3 epaulette bar x 4, {BAR_W:.0f} x {BAR_H:.0f} mm. Glue dots, "
                  f"{BAR_GAP:g} mm apart, centred under the years (placement card)."),
        Part("foot", MB, fs, poses=[Pose((xc + tb / 2, -fy, 0.0), (90.0, 0.0, 90.0)) for xc in (-FOOT_X, FOOT_X)],
             note=f"Walnut 3.2 rounded slot-in desk foot x 2: the plaque's bottom edge drops into the slot, "
                  f"{FOOT_X:.0f} mm either side of centre, and leans back {LEAN:.0f} deg."),
    ]
    hz = BH - HANGER_DROP - 4.0
    hp = _lean_pose(-20.0, 0.0, hz, -1.0)
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose(hp.loc, (-LEAN, 0.0, 0.0))], note="included: self-adhesive sawtooth hanger (wall)")]
    if fab(parts) > fab_max() + 1e-9:
        raise ValueError(f"parts cost ${fab(parts):.2f} > ${fab_max():.2f} budget (50% margin) -> NEEDS_REVIEW")
    return parts, comps, dict(caps=caps, vals=vals, **meas)


# ------------------------------------------------------------------ cost (costing.py method x part quantity, Ponoko floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = p.shape.boundary.length / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        q = p.qty
        rows.append(dict(part=p.name, qty=q, material=p.material, mat=mat * q, cut_in=cut_in * q,
                         cut=cut_in * cut_rate * q, eng_sqin=eng_sqin * q,
                         eng=eng_sqin * costing.ENGRAVE_PER_SQIN * q, sqin=sqin * q))
    return rows


def fab(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def fab_max(price=PRICE):
    return 0.5 * price - (price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - (HW_COST + BOX)


def unit_cost(parts, n, price=PRICE):
    v = fab(parts)
    f = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return f + HW_COST + BOX + fee, v


def lowest_price(parts, n=10):
    """Lowest whole-dollar price that clears 50% at batch n."""
    for p in range(30, 200):
        c, _ = unit_cost(parts, n, p)
        if (p - c) / p >= 0.5:
            return p
    return None


NOTES = """Niche list: airline pilot retirement (batch_59; plan ${plan:.0f} at 59.8% research margin, ceiling ${ceil:.0f}, build by Feb 2027). Price ${price}.

**Design.** A walnut 3.2 back ({bw:.0f} x {bh:.0f} mm, R{br:.0f} corners) carries a raised birch head-on twin-jet ({jw:.0f} x {jh:.0f} mm: round fuselage with four engraved cockpit windows, low wings with dihedral and upswept winglets, two ring engines whose inlets are cut through so the walnut shows, flap-track fairings, tall fin and stabilisers) and the gold mirror four-bar epaulette ({barw:.0f} x {barh:.0f} mm bars, {gap:g} mm apart). Engraved in Outfit SemiBold capitals (award-plaque lettering engine, per-glyph bolding to >= 2 mm strokes): the name line above the jet ({ncap}), the title ({tcap}) and the years ({ycap}) below it. Lines condense and shrink to fit, never under 10 mm. Standalone build (not award_plaque_common's board / header layout): this concept is a walnut back with a birch silhouette and gold bars, not a birch board with a walnut header.

**Jet art.** Built by hand in shapely from a careful study of the concept (front elevation of circles and tapered straight-edged planforms, so tracing adds nothing), not traced. Generic: no livery, logo or type-specific shape.

**Display.** Desk (default, as the concept): two rounded walnut slot-in feet {fx:.0f} mm either side of centre; the plaque's bottom edge drops into their {slot:.1f} mm angled slots and leans back {lean:.0f} deg. Wall: pull the feet off; self-adhesive sawtooth hanger centred on the back, {hd:.0f} mm below the top edge.

**Vendor split.** Ponoko only, one order (walnut back + 2 feet, birch jet, 4 gold mirror bars), vendors {{"*": "Ponoko"}}. Costed at costing.py's Pololu-route rates as the Ponoko proxy (walnut_3 $8/sq ft, birch_3 $3/sq ft, acrylic_gold_3 $9/sq ft, $0.15/in cut, $1/sq in engraving), quantities counted, $50 Ponoko floor per order.

**Trademarks.** The name field takes a person's name only; DENY sends airline names (DELTA, UNITED, AMERICAN, SOUTHWEST ...), aircraft makers / models (BOEING, AIRBUS, EMBRAER, 737, A320 ...) and organisation words (AIRLINES, AIRWAYS, AVIATION, INC, AIR FORCE ...) to NEEDS_REVIEW; title and rank are fixed generic choices; years are digits only.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> rank, name, title, years -> `personalize.py --csv` writes the back file (jet, bars and feet are standard files) and the packing slip | Store automation | Anything that fails the name screen / fit / stroke / gap / web / cost checks goes to NEEDS_REVIEW.csv |
| Cut + engrave the walnut back, cut + engrave the birch jet, cut 4 gold mirror bars and 2 walnut feet | Ponoko (one order) | Finished off the laser |
| Glue sachet, glue dots, felt dots, sawtooth hanger, mailer, placement card | Hardware supplier, drop-shipped | Stock items; the card is generic (jet + bar outlines in position) |
| Glue the jet on, stick the bars on with glue dots, felt dots / hanger, slot the feet on | Customer (~5 min + 1 h glue) | |
| Andrew touch | None in the routine flow | |
"""


@product
def airline_captain_final_flight_plaque():
    parts, comps, info = build()
    back, jet, bar, foot = parts
    assert info["stroke"] >= MIN_STROKE and info["gap"] >= MIN_GAP and info["web"] >= MIN_WEB
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    vals, caps = info["vals"], info["caps"]
    prod = Product(
        SLUG, "Airline Captain Final Flight Plaque", PRICE, "corporate",
        f"Airline captain retirement plaque, {BW:.0f} x {BH:.0f} x {tb + tj:.1f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): walnut plaque with a raised birch twin-jet seen head-on and a gold mirror four-bar "
        f"captain's epaulette; \"{vals['name']}\" engraved above the jet, \"{vals['title']}\" and \"{vals['years']}\" "
        f"below. Stands on a desk in two slot-in walnut feet or hangs on the wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=["Wood glue sachet (~3 ml, jet to back)",
                  "8 ultra-clear permanent glue dots, 8 mm (2 per epaulette bar)",
                  "4 clear felt bumper dots (under the feet)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Printed placement card (generic): jet and bar outlines in position, full size"],
        assembly=[
            "Lay the walnut back face up and lay the placement card on it, edges together.",
            "Spread a thin film of glue on the back of the birch jet, 3 mm in from its edges and clear of the engine "
            "holes. Slide the card out and press the jet in place, centred between the name and FINAL FLIGHT, wings "
            "level. Put a book on it for 1 hour.",
            "Peel the protective film off the back of each gold bar, put 2 glue dots on it and press the four bars "
            f"on in a stack under the years, centred, {BAR_GAP:g} mm apart (the card shows where). Peel the front "
            "film off the gold.",
            "Desk: stick two felt dots under each foot, stand the feet up and drop the plaque's bottom edge into "
            f"their slots, {FOOT_X:.0f} mm either side of the centre; it leans back {LEAN:.0f} deg.",
            f"Wall: leave the feet off and stick the sawtooth hanger centred on the back, {HANGER_DROP:.0f} mm below "
            "the top edge. Indoor use only.",
        ],
        sample_text=f"{vals['name']} / {vals['title']} / {vals['years']}",
        personalization="Rank (CAPT., CAPTAIN or none), the pilot's name (a person's name only: no airline, aircraft "
                        "or company names), title (FINAL FLIGHT, LAST FLIGHT, FINAL LANDING or RETIRED) and first / "
                        "final year. Bold capitals; the name line condenses and shrinks to 10 mm for long names.",
    )
    prod._hw_cost = HW_COST
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    eng_l = sum(r["eng_sqin"] for r in cost_rows(lp))
    cut = sum(r["cut_in"] for r in rows)

    def cs(k, cc=caps):
        return f"{cc[k][0]:g} mm {cc[k][1]}"
    tab = "\n".join(f"| {r['part']} | {r['qty']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.0f} in "
                    f"${r['cut']:.2f} | {r['eng_sqin']:.2f} sq in ${r['eng']:.2f} |" for r in rows)
    jw, jh = jet.shape.bounds[2], jet.shape.bounds[3]
    prod.process_notes = (
        NOTES.format(plan=PLAN, ceil=CEILING, price=PRICE, bw=BW, bh=BH, br=BR, jw=jw, jh=jh, barw=BAR_W, barh=BAR_H,
                     gap=BAR_GAP, ncap=cs("name"), tcap=cs("title"), ycap=cs("years"), fx=FOOT_X,
                     slot=tb + 2 * SLOT_CLR, lean=LEAN, hd=HANGER_DROP)
        + "\n## Parts cost (default)\n\n| Part | Qty | Material | Material | Cut | Engrave |\n|---|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates x quantity, Ponoko + $50 floor)\n\nDefault ({vals['name']} / "
          f"{vals['title']} / {vals['years']}): fab ${v:.2f}, unit batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%**; single unit ${c1:.2f} ({(PRICE - c1) / PRICE * 100:.1f}%). "
          f"Long ({linfo['vals']['name']} ({cs('name', linfo['caps'])}) / {linfo['vals']['title']} / "
          f"{linfo['vals']['years']}): fab ${vl:.2f}, unit ${cl10:.2f}, margin "
          f"**{(PRICE - cl10) / PRICE * 100:.1f}%**. Lowest price clearing 50% at batch 10: ${lowest_price(parts)} "
          f"default, ${lowest_price(lp)} long. Cut {cut:.0f} in. Engraved {eng:.2f} sq in (long {eng_l:.2f}). "
          f"EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod


if __name__ == "__main__":
    s, w = jet_local()
    print("jet", [round(x, 1) for x in s.bounds], "web", round(min_web(s), 2), "cut mm", round(s.boundary.length),
          "win stroke", round(min_stroke(w), 2), "win gap", round(min_gap(w), 2))
    fs, fy = foot_shape()
    print("foot", [round(x, 1) for x in fs.bounds], "web", round(min_web(fs), 2), "cut mm", round(fs.boundary.length))
    print("fab_max", round(fab_max(), 2))
    for case in (dict(), LONG, dict(rank="NONE", name="Jo Li", title="RETIRED", year_from="2001", year_to="2027")):
        p, _, info = build(**case)
        c10, v = unit_cost(p, 10)
        print(case or "default", {k: round(x, 2) for k, x in info.items() if k in ("stroke", "gap", "web", "text")},
              info["caps"])
        for r in cost_rows(p):
            print("   ", r["part"], r["qty"], f"mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} eng "
                  f"{r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
        print(f"   fab ${v:.2f}  unit10 ${c10:.2f}  margin {(PRICE - c10) / PRICE * 100:.1f}%  floor binding: "
              f"{v * 10 < PONOKO_MIN}  lowest price {lowest_price(p)}")
    for bad in ("Delta Smith", "Boeing Joe", "J. United", "Dana Morales"):
        try:
            check_name(bad)
            print("ok  ", bad)
        except ValueError as e:
            print("deny", bad, "->", e)
