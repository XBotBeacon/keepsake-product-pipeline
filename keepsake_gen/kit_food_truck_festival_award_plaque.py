"""Niche kit (2027, food / cook-off awards): food truck festival award plaque (MODEL_QUEUE row 117,
build_priority_70 row 35, CLUSTER award plaque).

Concept: 09_Ideabook/image_queue/out/concept/food-truck-festival-award-plaque/main.png: a rounded-rectangle walnut
plaque (about 200 x 150) engraved PEOPLE'S CHOICE / TRUCK RALLY 2027 in bold capitals, a raised birch generic food
truck (box body with a striped awning over a serving window and a counter ledge, a cab with a slanted windshield and
side window, two wheels with dark hubs, bumpers) engraved TACO LOCO in bold italic capitals, and a yellow acrylic
star beside the cab. Leans on a shelf / desk against the wall.

Cluster C2 (award plaque): award_plaque_common.py builds a birch board with a walnut header band on an arched
outline, which is not this concept (walnut back, birch silhouette, colour star). Like
kit_airline_captain_final_flight_plaque.py (read, not imported) this kit is standalone: it imports only the
lettering engine and the measuring functions from award_plaque_common (read-only, nothing there is changed).

Parts (3 laser parts, 3 materials, 1 vendor: Ponoko, one order, vendors {"*": "Ponoko"}):
  back   walnut 3.2, 200 x 150, R8 corners. Award line and event + year line engraved (per order).
  truck  birch 3, ~156 x 90 generic food truck, one piece: serving window, cab window, 5 awning stripes and 2 hub
         holes cut through (the walnut shows dark), detail lines (roof rail, counter, door, wheel rims and arches)
         as through kerf lines that never close a piece. Truck name engraved (per order), bold italic capitals.
  star   yellow cast acrylic 3, 36 mm five-point star, soft points. Standard file.
Bought: glue sachet, 4 felt dots, sawtooth hanger, placement card, flat mailer. The customer glues truck and star on.

Cost levers (price is fixed at $69): no engraved detail lines (the truck's details are kerf lines at the cut rate,
about 1/3 of the engraving rate per inch), every line has a width cap so long text shrinks / condenses instead of
growing the billed engraving box, and the awning stripes are cut slots, not engraved fills.

Generic truck only: no vehicle-maker, festival-brand or sponsor names / logos. DENY sends them to NEEDS_REVIEW.

World: back centred on x = 0, rear face at y = 0, front toward -Y, bottom edge at z = 0, mm.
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
import model  # noqa: E402
from award_plaque_common import (candidates, flat_line, line_width, min_gap, min_stroke,  # noqa: E402,F401
                                 min_web, norm)
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "food-truck-festival-award-plaque"
AWARDS = ("PEOPLE'S CHOICE", "BEST IN SHOW", "JUDGES' CHOICE", "CROWD FAVORITE", "GRAND CHAMPION", "1ST PLACE",
          "2ND PLACE", "3RD PLACE", "BEST TACO", "BEST BBQ", "BEST BURGER", "BEST DESSERT", "BEST NEW TRUCK",
          "BEST SAVORY", "BEST SWEET", "TOP TRUCK")
AWARD, EVENT, YEAR, TRUCK = "PEOPLE'S CHOICE", "Truck Rally", "2027", "Taco Loco"     # concept text
LONG = dict(award="PEOPLE'S CHOICE", event="Riverside Food Fest", year="2027", truck="SMOKIN BONES")
MAX_EVENT, MAX_TRUCK = 20, 12
PRICE = 69          # HARD: do not drift above it
PLAN, CEILING = 69.0, 86.0

# ------------------------------------------------------------------ materials
MB, MT, MS = "walnut_3", "birch_3", "acrylic_yellow_3"
model.MATERIALS.setdefault(MS, dict(t=3.0, label="Cast acrylic, yellow 3 mm (Ponoko stock colour)",
                                    render="yellow_photo", laser=True))
costing.RATES.setdefault(MS, ("Ponoko", 6.0, 0.15, "ESTIMATE (as acrylic_orange_3: COSTING.md coloured cast acrylic "
                                                   "3 mm; Pololu-route cut rate as proxy)",
                              "https://www.ponoko.com/laser-cutting/acrylic"))
tb, tt, ts = T(MB), T(MT), T(MS)

HW_COST = 0.65      # ESTIMATE: glue sachet 0.30, 4 felt dots 0.20, sawtooth hanger 0.15
BOX = 1.90          # ESTIMATE: 230 x 180 flat kraft mailer + stiffener 1.60, printed placement card 0.30
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 230 x 180 flat mailer + "
          "placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0

# ------------------------------------------------------------------ dimensions (mm, back lower-left = 0, 0)
BW, BH, BR = 200.0, 150.0, 8.0
EDGE = 7.0                           # engraving keeps this far inside the back edge
CLEAR = 4.0                          # back engraving keeps this far from the truck / star
TRUCK_X0, TRUCK_Y0 = 12.0, 8.0       # truck lower-left on the back
STAR_C, STAR_R, STAR_RI = (170.0, 85.5), 20.0, 8.4
HANGER_DROP = 25.0
LEAN = 10.0

MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0
KERF_CLEAR = 2.5                     # kerf lines stay this far from every edge / hole / other kerf (web)
TEXT_KERF_CLEAR = 3.0                # truck name stays this far from edges, holes and kerf lines

# back lines: key, nominal cap, min cap, baseline at nominal cap, fit modes, max width, centre x
LAYOUT = [("award", 13.0, 10.0, 126.0, ("wide", "cond"), 160.0, BW / 2),
          ("event", 11.0, 10.0, 108.0, ("wide", "cond"), 182.0, BW / 2)]
# truck name (truck local coords): nominal cap, min cap, baseline, max width, centre x, italic shear (deg)
NAME_CAP, NAME_MIN, NAME_BASE, NAME_W, NAME_CX, NAME_SLANT = 12.0, 10.0, 31.5, 100.5, 62.0, 12.0

# Vehicle makers, festival / event brands, sponsors and well-known restaurant chains / trademarks: any hit -> review.
DENY = re.compile(
    r"\b(FORD|CHEVY|CHEVROLET|GMC|DODGE|RAM|MERCEDES|BENZ|SPRINTER|FREIGHTLINER|ISUZU|HINO|INTERNATIONAL|NAVISTAR|"
    r"WORKHORSE|GRUMMAN|UTILIMASTER|VW|VOLKSWAGEN|TOYOTA|NISSAN|FIAT|IVECO|RIVIAN|TESLA|AIRSTREAM|WINNEBAGO|"
    r"STEP ?VAN|E-?SERIES|TRANSIT|PROMASTER|"
    r"COCA|COKE|PEPSI|SPRITE|FANTA|RED ?BULL|MONSTER|BUD|BUDWEISER|CORONA|MODELO|MICHELOB|COORS|MILLER|HEINEKEN|"
    r"DOS ?EQUIS|TECATE|PACIFICO|WHITE ?CLAW|TITO'?S|JACK ?DANIEL'?S|"
    r"TACO ?BELL|TACO ?JOHN'?S|TACO ?TUESDAY|DEL ?TACO|TACO ?CABANA|CHIPOTLE|QDOBA|MCDONALD'?S|BIG ?MAC|BURGER ?KING|"
    r"WENDY'?S|SUBWAY|KFC|POPEYES|CHICK-?FIL-?A|DOMINO'?S|PIZZA ?HUT|STARBUCKS|DUNKIN'?|SONIC|ARBY'?S|IN-?N-?OUT|"
    r"SHAKE ?SHACK|FIVE ?GUYS|WHATABURGER|DAIRY ?QUEEN|KOGI|"
    r"FOOD ?NETWORK|GREAT ?FOOD ?TRUCK ?RACE|ROAMING ?HUNGER|OFF ?THE ?GRID|SMORGASBURG|TASTE ?OF|"
    r"SPONSORED|SPONSOR|PRESENTED|POWERED|INC|LLC|CORP|CO|COMPANY|LTD|TM|R)\b")
LINE_RE = re.compile(r"^[A-Z0-9 &'\-]+$")


# ------------------------------------------------------------------ shapes
def back_shape():
    return G.rrect(BW, BH, BR, res=24)


def _arc(c, r, a0, a1, n=40):
    return LineString([(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                        c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)])


# generic box-body food truck, facing right (truck local coords: wheel bottoms at y = 0, rear bumper at x = 0).
# Studied from the concept (no maker features): box body with a rounded rear roof corner, lower cab with a raked
# windshield and a short sloped hood, rear and front bumpers, a headlight tab, two wheels with hub holes.
WHEELS = ((32.0, 12.0), (121.0, 12.0))
WHEEL_R, HUB_R, RIM_R, ARCH_R = 12.0, 4.6, 11.5, 15.5
BODY = dict(x0=3.0, x1=100.0, y0=16.0, y1=90.0, r=7.0)
CAB = [(98.0, 16.0), (98.0, 75.0), (122.0, 75.0), (139.0, 44.0), (151.0, 39.0), (153.0, 34.0), (153.0, 16.0)]
REAR_BUMPER = (0.0, 16.0, 11.0, 7.5)            # x, y, w, h
FRONT_BUMPER = (136.0, 11.0, 20.0, 8.0)
HEADLIGHT = (150.0, 26.0, 5.5, 7.0)
WINDOW = (25.0, 54.0, 89.0, 68.0)               # serving window hole x0, y0, x1, y1 (top edge scalloped)
AWNING = dict(x0b=18.0, x1b=96.0, x0t=26.0, x1t=88.0, yb=68.0, ys=70.5, yt=82.0, n=9)   # odd stripes cut (dark)
CAB_WIN = dict(x0=104.0, y0=54.0, y1=70.5, inset=4.2)


def _stripe(i, y0, y1):
    a = AWNING
    k0, k1 = (y0 - a["yb"]) / (a["yt"] - a["yb"]), (y1 - a["yb"]) / (a["yt"] - a["yb"])

    def x(j, k):
        return a["x0b"] + (a["x1b"] - a["x0b"]) * j / a["n"] + ((a["x0t"] - a["x0b"]) + ((a["x1t"] - a["x1b"])
                                                                - (a["x0t"] - a["x0b"])) * j / a["n"]) * k
    return Polygon([(x(i, k0), y0), (x(i + 1, k0), y0), (x(i + 1, k1), y1), (x(i, k1), y1)])


def _awning_slots():
    """Dark stripes: the odd stripes of the awning, cut through (flat lower ends above the scalloped valance)."""
    a = AWNING
    out = [_stripe(i, a["ys"], a["yt"]) for i in range(1, a["n"], 2)]
    return unary_union(out).buffer(-0.8, join_style=1).buffer(0.8, join_style=1)


def _valance():
    """Scallops of the awning's valance: one half-round per stripe hanging over the serving window."""
    a = AWNING
    w = (a["x1b"] - a["x0b"]) / a["n"]
    return unary_union([Point(a["x0b"] + w * (i + 0.5), a["yb"]).buffer(w / 2 - 0.3, quad_segs=16)
                        for i in range(a["n"])] + [box(a["x0b"], a["yb"], a["x1b"], a["yt"])])


def _window():
    win = box(*WINDOW).difference(_valance())
    return win.buffer(-0.9, join_style=1).buffer(0.9, join_style=1)     # no slivers in the scallop cusps


def _cab_window():
    c = CAB_WIN
    inner = Polygon(CAB).buffer(-c["inset"], join_style=2)
    return inner.intersection(box(c["x0"], c["y0"], 200.0, c["y1"])).buffer(-1.0, join_style=1).buffer(1.0)


@lru_cache(maxsize=None)
def truck_local():
    """(outline with holes, kerf lines) of the truck, truck local coords."""
    b = BODY
    body = G.rrect(b["x1"] - b["x0"] + b["r"], b["y1"] - b["y0"], b["r"], b["x0"], b["y0"], res=16)
    body = body.intersection(box(0.0, 0.0, b["x1"], 200.0))          # only the rear top corner is rounded
    pieces = [body, Polygon(CAB),
              G.rrect(REAR_BUMPER[2], REAR_BUMPER[3], 1.5, *REAR_BUMPER[:2], res=8),
              G.rrect(FRONT_BUMPER[2], FRONT_BUMPER[3], 2.0, *FRONT_BUMPER[:2], res=8),
              G.rrect(HEADLIGHT[2], HEADLIGHT[3], 1.5, *HEADLIGHT[:2], res=8)]
    pieces += [Point(c).buffer(WHEEL_R, quad_segs=32) for c in WHEELS]
    out = unary_union(pieces)
    out = out.buffer(1.2, join_style=1).buffer(-1.2, join_style=1)     # small fillets where pieces meet
    holes = [_window(), _awning_slots(), _cab_window()]
    holes += [Point(c).buffer(HUB_R, quad_segs=24) for c in WHEELS]
    shape = out.difference(unary_union(holes)).simplify(0.02)
    kerf = [
        # roof rail: down the rear, round the rear roof corner, along under the roof to the cab
        LineString([(6.5, 26.0), (6.5, 79.2)]).union(_arc((14.5, 79.2), 8.0, 180.0, 90.0, 12))
        .union(LineString([(14.5, 87.2), (95.0, 87.2)])),
        LineString([(19.0, 50.5), (95.0, 50.5)]),                    # counter ledge under the serving window
        LineString([(101.0, 49.0), (101.0, 71.5)]),                  # cab door line
    ]
    for c in WHEELS:
        kerf.append(_arc(c, RIM_R + 0.0, 40.0, 140.0))              # wheel rim (inside the body)
        kerf.append(_arc(c, ARCH_R, 32.0, 148.0))                   # wheel arch
    kerf = [k if isinstance(k, LineString) else LineString(_merge(k)) for k in kerf]
    return shape, kerf


def _merge(g):
    from shapely.ops import linemerge
    m = linemerge(g)
    return list(m.coords)


@lru_cache(maxsize=None)
def star_local():
    pts = []
    for i in range(10):
        r = STAR_R if i % 2 == 0 else STAR_RI
        a = math.radians(90.0 + 36.0 * i)
        pts.append((r * math.cos(a), r * math.sin(a)))
    s = Polygon(pts).buffer(-1.0, join_style=1).buffer(1.0, join_style=1)   # soft points, as the concept
    return s


# ------------------------------------------------------------------ text
def check_line(key, s, max_len):
    if not s:
        raise ValueError(f"{key} is required")
    if len(s) > max_len:
        raise ValueError(f"{key} '{s}' longer than {max_len} characters -> NEEDS_REVIEW")
    if not LINE_RE.match(s):
        raise ValueError(f"{key} '{s}' has characters that cannot be engraved (A-Z 0-9 space & ' -)")
    hit = DENY.search(s)
    if hit:
        raise ValueError(f"{key} contains '{hit.group(0)}': vehicle-maker, festival-brand, sponsor and chain / "
                         f"trademark words are not engraved -> NEEDS_REVIEW")
    return s


def text_values(award, event, year, truck):
    a = norm(award)
    if a not in AWARDS:
        raise ValueError(f"award must be one of {', '.join(AWARDS)}")
    e = check_line("event", norm(event), MAX_EVENT)
    y = norm(year)
    if not re.fullmatch(r"20\d\d", y):
        raise ValueError(f"year '{y}' must be a 4-digit year 2000-2099")
    t = check_line("truck", norm(truck), MAX_TRUCK)
    return dict(award=a, event=f"{e} {y}", truck=t)


def _fit(key, s, cap, cmin, modes, width):
    for c, m in candidates(cap, cmin, modes):
        if line_width(s, c, m) <= width + 1e-6:
            return c, m
    raise ValueError(f"{key} '{s}' too long for its line at >= {cmin:g} mm caps -> NEEDS_REVIEW")


def back_text(vals):
    geo, caps = [], {}
    for key, cap, cmin, base, modes, width, cx in LAYOUT:
        c, m = _fit(key, vals[key], cap, cmin, modes, width)
        geo.append(flat_line(vals[key], c, m, cx, base + (cap - c) / 2))
        caps[key] = (c, m)
    return unary_union(geo), caps


def italic(g, deg=NAME_SLANT):
    """Shear a bold line into italics, then re-bolden in small steps until every stroke is back to >= 2 mm (the
    shear thins slanted stems by cos(deg)). The gap check in parts_for() still measures the result."""
    sk = affinity.skew(g, xs=deg, origin=(0, 0))
    for k in (0.03, 0.05, 0.07, 0.09, 0.11, 0.13):
        out = sk.buffer(k, join_style=1)
        if min_stroke(out) >= MIN_STROKE + 0.01:
            return out
    return out


def _name_candidates():
    """Bold italics at natural width (as the concept), shrinking to the minimum cap; then upright condensed (the
    shear would close condensed counters under 1.5 mm), shrinking likewise."""
    out, c = [], NAME_CAP
    while c >= NAME_MIN - 1e-6:
        out.append((round(c, 2), "wide", NAME_SLANT))
        c -= 0.5
    c = NAME_CAP
    while c >= NAME_MIN - 1e-6:
        out.append((round(c, 2), "cond", 0.0))
        c -= 0.5
    return out


def truck_text(vals):
    s = vals["truck"]
    for c, m, sl in _name_candidates():
        if line_width(s, c, m) > NAME_W + 1e-6:
            continue
        g = flat_line(s, c, m, 0.0, 0.0)
        if sl:
            g = italic(g, sl)
            if min_gap(g) < MIN_GAP:
                continue
        x0, _, x1, _ = g.bounds
        base = NAME_BASE + (NAME_CAP - c) / 2
        return affinity.translate(g, NAME_CX - (x0 + x1) / 2, base), (c, m + (" italic" if sl else ""))
    raise ValueError(f"truck name '{s}' too long for the truck side at >= {NAME_MIN:g} mm caps -> NEEDS_REVIEW")


# ------------------------------------------------------------------ build
def parts_for(award=AWARD, event=EVENT, year=YEAR, truck=TRUCK):
    vals = text_values(award, event, year, truck)
    board = back_shape()
    tr, kerf = truck_local()
    st = star_local()
    eng, caps = back_text(vals)
    teng, tcap = truck_text(vals)
    caps["truck"] = tcap
    tr_b = affinity.translate(tr, TRUCK_X0, TRUCK_Y0)
    st_b = affinity.translate(st, *STAR_C)
    raised = unary_union([tr_b, st_b])
    if not board.buffer(-EDGE + 1e-6).contains(eng):
        raise ValueError(f"engraving runs within {EDGE:g} mm of the back edge")
    if raised.buffer(CLEAR).intersects(eng):
        raise ValueError("engraved text runs into the truck or the star")
    if not board.buffer(-5.0).contains(raised):
        raise ValueError("truck / star run off the back")
    if tr_b.buffer(CLEAR).intersects(st_b):
        raise ValueError("star runs into the truck")
    # truck name: inside the solid truck, clear of holes, edges and kerf lines
    solid = Polygon(tr.exterior).buffer(0) if tr.geom_type == "Polygon" else tr
    keep_out = unary_union([tr.boundary.buffer(TEXT_KERF_CLEAR)] + [k.buffer(TEXT_KERF_CLEAR) for k in kerf])
    if not solid.contains(teng) or teng.intersects(keep_out):
        raise ValueError("truck name runs into the truck's edge, a window or a detail line -> NEEDS_REVIEW")
    ms = min(min_stroke(eng), min_stroke(teng))
    mg = min(min_gap(eng), min_gap(teng))
    mw = min(min_web(tr), min_web(st))
    mc = min(c for c, _ in caps.values())
    if ms < MIN_STROKE:
        raise ValueError(f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    if mg < MIN_GAP:
        raise ValueError(f"engraved gap {mg:.2f} mm < {MIN_GAP} mm")
    if mw < MIN_WEB:
        raise ValueError(f"cut web {mw:.2f} mm < {MIN_WEB} mm")
    if mc < MIN_TEXT - 1e-6:
        raise ValueError(f"text {mc:.1f} mm < {MIN_TEXT} mm")
    return board, tr, kerf, st, eng, teng, caps, vals, dict(stroke=ms, gap=mg, web=mw, text=mc,
                                                            kerf_web=kerf_web(tr, kerf))


def kerf_web(tr, kerf):
    """Smallest distance from a kerf line to the part edge / a hole / another kerf line (mm)."""
    d = 99.0
    for i, k in enumerate(kerf):
        d = min(d, k.distance(tr.boundary))
        for k2 in kerf[i + 1:]:
            d = min(d, k.distance(k2))
    return d


def build(award=AWARD, event=EVENT, year=YEAR, truck=TRUCK):
    """Personalised parts (back, truck) + standard part (star) + components + info. Raises ValueError ->
    NEEDS_REVIEW."""
    board, tr, kerf, st, eng, teng, caps, vals, meas = parts_for(award, event, year, truck)
    if meas["kerf_web"] < KERF_CLEAR - 1e-6:
        raise ValueError(f"kerf line {meas['kerf_web']:.2f} mm from an edge (< {KERF_CLEAR} mm)")
    x0 = -BW / 2
    sx0, sy0 = STAR_C[0] - STAR_R, STAR_C[1] + st.bounds[1]
    parts = [
        Part("back", MB, board, engrave=eng, poses=[upright(x0, 0.0, 0.0)],
             note=f"Walnut 3.2 back, {BW:.0f} x {BH:.0f}, R{BR:.0f} corners: award line and event + year line "
                  f"engraved (per order)."),
        Part("truck", MT, tr, engrave=teng, open_cuts=kerf, poses=[upright(x0 + TRUCK_X0, -tb, TRUCK_Y0)],
             note=f"Birch 3 food truck, {tr.bounds[2]:.0f} x {tr.bounds[3]:.0f} mm, one piece: windows, awning "
                  f"stripes and hubs cut through, detail lines kerf-cut (open, never closing a piece), truck name "
                  f"engraved in bold italics (per order). Glue on (placement card)."),
        Part("star", MS, affinity.translate(st, STAR_R, -st.bounds[1]),
             poses=[upright(x0 + sx0, -tb, sy0)],
             note=f"Yellow cast acrylic 3 star, {2 * STAR_R:.0f} mm. Glue beside the cab (placement card)."),
    ]
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose((-20.0, 0.0, BH - HANGER_DROP))], note="included: self-adhesive sawtooth hanger")]
    v = fab(parts)
    if v > fab_max() + 1e-9:
        raise ValueError(f"parts cost ${v:.2f} > ${fab_max():.2f} budget (50% margin at ${PRICE}) -> NEEDS_REVIEW")
    return parts, comps, dict(caps=caps, vals=vals, fab=v, **meas)


# ------------------------------------------------------------------ cost (costing.py method incl. kerf lines, Ponoko floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = (p.shape.boundary.length + sum(k.length for k in p.open_cuts)) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, mat=mat, cut_in=cut_in, cut=cut_in * cut_rate,
                         eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN, sqin=sqin,
                         pierces=sum(1 + len(q.interiors) for q in G.polys(p.shape)) + len(p.open_cuts)))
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
    for p in range(30, 200):
        c, _ = unit_cost(parts, n, p)
        if (p - c) / p >= 0.5:
            return p
    return None


NOTES = """Niche list: food truck festivals (build_priority_70 row 35, CLUSTER award plaque; pre-screen ${plan:.0f} at about 50.6%, ceiling ${ceil:.0f}). Price **${price}** (hard).

**Design.** A walnut 3.2 back ({bw:.0f} x {bh:.0f} mm, R{br:.0f} corners) engraved with the award line ({acap}) and the event + year line ({ecap}) in Outfit SemiBold capitals (award-plaque lettering engine, per-glyph bolding to >= 2 mm strokes). A raised birch generic food truck ({tw:.0f} x {th:.0f} mm, one piece) carries the truck name in bold italic capitals ({tcap}, sheared {slant:g} deg and re-bolded). Serving window, cab window, 5 awning stripes and both hubs are cut through so the walnut shows dark; roof rail, counter ledge, door line, wheel rims and wheel arches are open kerf lines (never closing a piece, >= {kc:g} mm from any edge). A {sd:.0f} mm yellow cast acrylic star sits beside the cab, as in the concept.

**Display.** Shelf / desk, leaning against the wall as in the concept (4 felt dots on the back's bottom corners). Wall: self-adhesive sawtooth hanger centred on the back, {hd:.0f} mm below the top edge. Indoor use only.

**Vendor.** Ponoko only, one order (walnut back, birch truck, yellow acrylic star), vendors {{"*": "Ponoko"}}. Costed at costing.py's Pololu-route rates as the Ponoko proxy (walnut_3 $8/sq ft, birch_3 $3/sq ft, $0.15/in cut incl. kerf lines, $1/sq in engraving); yellow acrylic has no costing.py rate and is added at runtime with setdefault at the orange / coloured cast acrylic rate ($6/sq ft, $0.15/in). $50 Ponoko floor per order.

**Trademarks.** Award is a fixed generic list; event and truck name are screened by DENY (vehicle makers, festival / TV brands, drink and food-chain trademarks, sponsor and company words) -> NEEDS_REVIEW. The truck is generic: no maker shape, badge or grille.
"""


@product
def food_truck_festival_award_plaque():
    parts, comps, info = build()
    back, truck, star = parts
    assert info["stroke"] >= MIN_STROKE and info["gap"] >= MIN_GAP and info["web"] >= MIN_WEB
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    vals, caps = info["vals"], info["caps"]
    prod = Product(
        SLUG, "Food Truck Festival Award Plaque", PRICE, "corporate",
        f"Food truck festival award plaque, {BW:.0f} x {BH:.0f} x {tb + tt:.1f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): walnut plaque engraved \"{vals['award']}\" / \"{vals['event']}\", a raised birch "
        f"food truck with a striped awning, serving window and the truck name \"{vals['truck']}\" engraved on its "
        f"side, and a yellow acrylic star. Leans on a shelf or hangs on the wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Printed placement card (generic): truck and star outlines in position, full size"],
        assembly=[
            "Lay the walnut back face up and lay the placement card on it, edges together.",
            "Spread a thin film of glue on the back of the birch truck, 3 mm in from its edges and clear of the "
            "windows, stripes and hub holes. Slide the card out and press the truck in place, wheels level, "
            f"{TRUCK_X0:.0f} mm from the left edge and {TRUCK_Y0:.0f} mm from the bottom. Wipe off any squeeze-out.",
            "Peel the film off the yellow star, put a thin film of glue on its back (3 mm in from the edges) and "
            "press it on beside the cab, under the end of the event line (the card shows where).",
            "Put a book on top for 1 hour. Shelf: stick the felt dots on the back corners and lean it against the "
            f"wall. Wall: stick the sawtooth hanger centred on the back, {HANGER_DROP:.0f} mm below the top. Indoor "
            "use only.",
        ],
        sample_text=f"{vals['award']} / {vals['event']} / {vals['truck']}",
        personalization=f"Award (fixed list: {', '.join(AWARDS[:6])} ...), event name (up to {MAX_EVENT} "
                        f"characters) + year, and the truck name (up to {MAX_TRUCK} characters, engraved on the "
                        f"truck in bold italics). Bold capitals; lines condense and shrink to 10 mm to fit. "
                        f"Vehicle-maker, festival-brand, sponsor and chain names go to review.",
    )
    prod._hw_cost = HW_COST
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    eng_l = sum(r["eng_sqin"] for r in cost_rows(lp))
    cut = sum(r["cut_in"] for r in rows)

    def cs(k, cc=caps):
        return f"{cc[k][0]:g} mm {cc[k][1]}"
    tab = "\n".join(f"| {r['part']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.1f} in ${r['cut']:.2f} | "
                    f"{r['eng_sqin']:.2f} sq in ${r['eng']:.2f} |" for r in rows)
    prod.process_notes = (
        NOTES.format(plan=PLAN, ceil=CEILING, price=PRICE, bw=BW, bh=BH, br=BR, acap=cs("award"), ecap=cs("event"),
                     tcap=cs("truck"), tw=truck.shape.bounds[2], th=truck.shape.bounds[3], slant=NAME_SLANT,
                     kc=KERF_CLEAR, sd=2 * STAR_R, hd=HANGER_DROP)
        + "\n## Parts cost (default)\n\n| Part | Material | Material | Cut | Engrave |\n|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates, Ponoko + $50 floor)\n\nDefault ({vals['award']} / {vals['event']} / "
          f"{vals['truck']}): fab ${v:.2f}, unit batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; "
          f"single unit ${c1:.2f} ({(PRICE - c1) / PRICE * 100:.1f}%). Long ({linfo['vals']['award']} / "
          f"{linfo['vals']['event']} ({cs('event', linfo['caps'])}) / {linfo['vals']['truck']} "
          f"({cs('truck', linfo['caps'])})): fab ${vl:.2f}, unit ${cl10:.2f}, margin "
          f"**{(PRICE - cl10) / PRICE * 100:.1f}%**. Lowest price clearing 50% at batch 10: ${lowest_price(parts)} "
          f"default, ${lowest_price(lp)} long. Cut {cut:.0f} in. Engraved {eng:.2f} sq in (long {eng_l:.2f}). "
          f"EXTRAS = {EXTRAS}.\n")
    return prod


if __name__ == "__main__":
    tr, kerf = truck_local()
    print("truck", [round(x, 1) for x in tr.bounds], tr.geom_type, "web", round(min_web(tr), 2), "outline mm",
          round(tr.boundary.length), "kerf mm", round(sum(k.length for k in kerf)), "kerf web",
          round(kerf_web(tr, kerf), 2))
    st = star_local()
    print("star", [round(x, 1) for x in st.bounds], "web", round(min_web(st), 2), "cut mm", round(st.boundary.length))
    print("fab_max", round(fab_max(), 2))
    cases = [dict(), LONG,
             dict(award="BEST NEW TRUCK", event="Valley Food Truck Fest", year="2027", truck="Wok N Roll"),
             dict(award="JUDGES' CHOICE", event="Downtown Truck Rally", year="2028", truck="MAMA'S GRILL"),
             dict(award="GRAND CHAMPION", event="Harbor Street Eats", year="2027", truck="WWWWWWWWWWWW"),
             dict(award="CROWD FAVORITE", event="Northside Street Eats", year="2027", truck="BIG BAD WOLF"),
             dict(award="BEST BBQ", event="Fall Fest", year="2027", truck="BBQ & BREW")]
    for case in cases:
        try:
            p, _, info = build(**case)
        except ValueError as e:
            print(case, "->", e)
            continue
        c10, v = unit_cost(p, 10)
        print(case or "default", {k: round(x, 2) for k, x in info.items() if k in ("stroke", "gap", "web", "text",
                                                                                   "kerf_web")}, info["caps"])
        for r in cost_rows(p):
            print("   ", r["part"], f"mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} eng "
                  f"{r['eng_sqin']:.2f} sqin ${r['eng']:.2f} pierces {r['pierces']}")
        print(f"   fab ${v:.2f}  unit10 ${c10:.2f}  margin {(PRICE - c10) / PRICE * 100:.1f}%  floor binding: "
              f"{v * 10 < PONOKO_MIN}  lowest price {lowest_price(p)}")
    for bad in ("Ford Fest", "Taco Bell", "Coca Cola Rally", "Taco Loco", "Sponsored by X", "Big Rig Eats"):
        try:
            check_line("t", norm(bad), 30)
            print("ok  ", bad)
        except ValueError as e:
            print("deny", bad, "->", str(e)[:60])
