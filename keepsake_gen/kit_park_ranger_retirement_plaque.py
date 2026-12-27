"""Niche kit (build_priority_70 row 32, park ranger retirement): park ranger retirement plaque (MODEL_QUEUE row 114).

Concept: 09_Ideabook/image_queue/out/concept/park-ranger-retirement-plaque/main.png: a walnut plaque (about
220 x 180 mm) with a wide lower body and a narrower rounded top section joined by concave shoulders, standing on a
desk. A raised birch flat-brim ranger hat (generic campaign hat: pinched peak crown with two dents, a band, a wide
flat brim with a concave underside and turned-down tips; no badge or emblem) sits in the top section, a raised green
acrylic strip of three pines on a ground mound under it, and three engraved lines below:
"THANK YOU FOR 32 YEARS" / "ELLEN BROOKS" / "PINE RIDGE STATE PARK 1993 - 2025".

Cluster: build_priority_70 groups it with truck-championship-class-plaque (award_plaque_common.py). That module draws a
birch arched board with a walnut header band, which is not this concept (walnut back, birch hat, green pines), so this
kit is standalone like kit_airline_captain_final_flight_plaque.py: it imports only the lettering engine and the
measuring functions from award_plaque_common (read-only, nothing there changes). Foot / lean pose / cost model
copied from the airline kit (not imported, so that kit cannot change).

Text: the concept's third line (park + years, 33 characters) is 226 mm at the 10 mm condensed minimum, wider than the
196 mm the board allows (at 9 mm caps letter gaps close to 1.29 mm). So the park line and the years are two lines:
4 engraved lines in the concept's order and wording.

Parts (4 laser parts, 5 pieces, 3 materials, 1 vendor: Ponoko, one order):
  back   walnut 3.2, 220 x 186, shouldered outline. Four lines engraved (per order).             (Ponoko)
  hat    birch 3, ~156 x 72 campaign-hat silhouette, band and two crown dents cut through.        (Ponoko, standard)
  pines  green cast acrylic 3, ~120 x 40 strip of three pines on a ground mound.                 (Ponoko, standard)
  foot   walnut 3.2 x 2, rounded slot-in desk feet, plaque leans back 10 deg.                    (Ponoko, standard)
Bought: glue sachet, 4 felt dots, sawtooth hanger (wall option), placement card, flat mailer.

Customer text is a person's name, a years count, a place line and two years. DENY sends agency / service / system
names (NPS, NATIONAL PARK SERVICE, FOREST SERVICE, BLM, STATE PARKS, DEPARTMENT ...) and emblem words (BADGE,
ARROWHEAD, SEAL, LOGO, SMOKEY ...) to NEEDS_REVIEW. "NATIONAL PARK / FOREST / MONUMENT" place names also go to review.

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
import model  # noqa: E402
from award_plaque_common import (candidates, flat_line, line_width, min_gap, min_stroke,  # noqa: E402,F401
                                 min_web, norm)
from builders import T  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "park-ranger-retirement-plaque"
YEARS, NAME, PARK, YEAR_FROM, YEAR_TO = "32", "Ellen Brooks", "Pine Ridge State Park", "1993", "2025"  # concept
LONG = dict(years="38", name="Christopher Washington", park="Eagle Mountain State Park", year_from="1987",
            year_to="2025")
PRICE = 94
CEILING = 99.0

MB, MH, MP = "walnut_3", "birch_3", "acrylic_green_3"
# green cast acrylic: Ponoko stock colour, rate as the other colour acrylics (setdefault, costing.py not edited)
model.MATERIALS.setdefault(MP, dict(t=3.0, label="Cast acrylic, green 3 mm (Ponoko stock colour)",
                                    render="paint_green_photo", laser=True))
costing.RATES.setdefault(MP, ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm)",
                              "https://www.ponoko.com/laser-cutting/acrylic"))
tb, th, tp = T(MB), T(MH), T(MP)

# ------------------------------------------------------------------ dimensions (mm, board lower-left = 0, 0)
BW, BH = 220.0, 186.0
UW = 152.0                           # top section width
SH = 134.0                           # height of the wide lower body (shoulder line)
R_BOT, R_TOP, R_SH = 12.0, 34.0, 14.0   # bottom corners, top-section corners, concave shoulder fillet
EDGE = 11.5                          # engraving keeps this far inside the board edge (sides)
CLEAR = 4.0                          # engraving keeps this far from the pines / hat
HANGER_DROP = 26.0

LEAN = 10.0                          # deg the plaque leans back in the feet
SLOT_Z = 6.0                         # plaque bottom edge height in the feet
SLOT_CLR = 0.15                      # slot clearance each side (3.2 walnut -> 3.5 slot)
FOOT_X = 72.0                        # foot centre lines at x = +-FOOT_X
FOOT_H, FOOT_F, FOOT_B = 34.0, 22.0, 24.0

PINES_Z = 80.0                       # pines strip bottom on the board
HAT_Z = 108.0                        # hat local origin (brim tip bottoms) on the board

MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 10.0

# line layouts: key, nominal cap, min cap, baseline at nominal cap, fit modes (top to bottom as engraved)
LAYOUT = [("thanks", 10.0, 10.0, 65.0, ("wide", "cond")),
          ("name", 13.0, 10.0, 46.0, ("wide", "cond")),
          ("park", 10.0, 10.0, 30.0, ("wide", "cond")),
          ("dates", 10.0, 10.0, 14.0, ("wide", "cond"))]
LINE_W = BW - 2 * EDGE

DENY = re.compile(
    r"\b(NPS|N\.?P\.?S\.?|NATIONAL PARKS?( SERVICE)?|NATIONAL FORESTS?|NATIONAL MONUMENT|NATIONAL RECREATION|"
    r"NATIONAL WILDLIFE|NATIONAL SEASHORE|NATIONAL LAKESHORE|NATIONAL PRESERVE|NATIONAL HISTORIC|"
    r"PARKS? SERVICE|FOREST SERVICE|USFS|US ?FS|BLM|BUREAU|LAND MANAGEMENT|FISH (AND|&) WILDLIFE|USFWS|FWS|"
    r"WILDLIFE SERVICE|PARKS (AND|&) (WILDLIFE|RECREATION)|STATE PARKS|PARKS CANADA|PARKS DEPARTMENT|PARK SYSTEM|"
    r"PARKS SYSTEM|DEPARTMENT|DEPT|DNR|DCNR|DEC|DIVISION|AGENCY|COMMISSION|AUTHORITY|MINISTRY|INTERIOR|USDA|DOI|"
    r"NOAA|CORPS|ARMY|NAVY|USA|U\.?S\.?A?\.?|UNITED STATES|FEDERAL|GOVERNMENT|GOV|CAL ?FIRE|"
    r"BADGE|ARROWHEAD|EMBLEM|LOGO|SEAL|SHIELD|PATCH|INSIGNIA|SMOKEY|WOODSY|RANGER RICK|"
    r"INC|LLC|CORP|COMPANY|FOUNDATION|ASSOCIATION|CONSERVANCY|TRUST)\b")

HW_COST = 0.65      # ESTIMATE: glue sachet 0.30, 4 felt dots 0.20, sawtooth hanger 0.15
BOX = 2.20          # ESTIMATE: 260 x 220 flat kraft mailer + stiffener 1.90, printed placement card 0.30
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 260 x 220 flat mailer + "
          "placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0


# ------------------------------------------------------------------ shapes
def _closing(g, r):
    return g.buffer(r, quad_segs=12).buffer(-r, quad_segs=12)


def _opening(g, r):
    return g.buffer(-r, quad_segs=12).buffer(r, quad_segs=12)


def _mirror(g, cx=0.0):
    return unary_union([g, affinity.scale(g, -1.0, 1.0, origin=(cx, 0))])


@lru_cache(maxsize=None)
def back_shape():
    """Wide lower body (R_BOT bottom corners) and a narrower top section (R_TOP corners), joined by concave
    R_SH shoulder fillets, as the concept."""
    lower = G.rrect(BW, SH + 30.0, R_BOT, res=16).intersection(box(0.0, 0.0, BW, SH))
    lower = unary_union([lower, box(R_BOT, 0.0, BW - R_BOT, SH)])
    top = G.rrect(UW, BH, R_TOP, (BW - UW) / 2, 0.0, res=24)
    g = unary_union([lower, top])
    g = _closing(g, R_SH)
    # the outer upper corners of the lower body are rounded too (concept: soft shoulders)
    g = _opening(g, 6.0)
    return g.simplify(0.02)


def _ellipse(cx, cy, a, b, n=96):
    return Polygon([(cx + a * math.cos(2 * math.pi * i / n), cy + b * math.sin(2 * math.pi * i / n))
                    for i in range(n)])


def _taper_stroke(pts, w0, w1, n=40):
    """Crescent-like slot along a polyline: width w0 at the ends swelling to w1 in the middle."""
    ln = LineString(pts)
    out = []
    for i in range(n + 1):
        t = i / n
        p = ln.interpolate(t, normalized=True)
        w = w0 + (w1 - w0) * math.sin(math.pi * t)
        out.append(Point(p.x, p.y).buffer(w / 2, quad_segs=10))
    return unary_union(out)


# hat (local coords: centre x = 0, brim-tip bottoms at y = 0). Generic campaign hat studied from the concept.
BRIM_A, BRIM_B, BRIM_CY = 78.0, 20.0, 9.0       # brim top ellipse (top edge at y = 29)
UNDER_A, UNDER_B = 64.0, 15.0                     # concave underside (apex at y = 15)
CROWN = [(-38.0, 22.0), (-34.5, 38.0), (-29.5, 51.0), (-25.0, 58.5), (-21.0, 61.0), (-12.0, 65.0),
         (-4.0, 70.0), (0.0, 72.0)]
BAND_Y0, BAND_H, BAND_X = 31.0, 6.5, 29.5          # band slot (walnut shows through)
DENT = [(-8.5, 61.0), (-15.5, 56.5), (-21.5, 50.0), (-25.0, 43.5)]   # left crown dent centre line


@lru_cache(maxsize=None)
def hat_local():
    brim = _ellipse(0.0, BRIM_CY, BRIM_A, BRIM_B, 160).intersection(box(-200, 0.0, 200, 200))
    brim = brim.difference(_ellipse(0.0, 0.0, UNDER_A, UNDER_B, 160))
    crown = Polygon(CROWN + [(-x, y) for x, y in reversed(CROWN[:-1])])
    body = unary_union([brim, crown.buffer(0)])
    body = _closing(body, 2.5)
    body = _opening(body, 1.1)
    band = G.rrect(2 * BAND_X, BAND_H, 1.5, -BAND_X, BAND_Y0, res=8)
    dent = _taper_stroke(DENT, 1.0, 4.2)
    holes = unary_union([band, _mirror(dent)])
    return body.difference(holes).simplify(0.02)


def _tree(cx, y0, h, w, tiers=4):
    """Tiered pine: stacked triangles, each tier narrower, with slightly drooping branch tips that stick out past
    the tier above (the concept's stepped outline)."""
    out = []
    step = 0.58
    tier_h = h / ((tiers - 1) * step + 1.0)
    for i in range(tiers):
        yb = y0 + i * tier_h * step
        hw = w / 2 * (1.0 - i * 0.62 / tiers)
        out.append(Polygon([(cx - hw, yb), (cx, yb + tier_h), (cx + hw, yb), (cx + hw * 0.45, yb + tier_h * 0.12),
                            (cx - hw * 0.45, yb + tier_h * 0.12)]))
    return unary_union(out)


@lru_cache(maxsize=None)
def pines_local():
    """Three pines on a ground mound (local: centre x = 0, ground bottom y = 0)."""
    gx0, gx1 = -64.0, 60.0
    top = []
    for i in range(61):
        x = gx0 + (gx1 - gx0) * i / 60
        t = (x - gx0) / (gx1 - gx0)
        env = min(1.0, t / 0.25, (1 - t) / 0.2) ** 0.7
        top.append((x, 0.8 + env * (7.5 + 1.2 * math.sin(t * math.pi * 2.0 + 0.4))))
    ground = Polygon([(gx0, 0.0)] + top[1:-1] + [(gx1, 0.0)])
    trees = [_tree(-31.0, 6.0, 30.0, 34.0), _tree(-3.0, 5.0, 35.0, 40.0, 5), _tree(25.0, 6.0, 29.0, 31.0)]
    g = unary_union([ground] + trees)
    g = _closing(g, 1.0)
    g = _opening(g, 1.1)
    return max(G.polys(g), key=lambda q: q.area).simplify(0.02)


@lru_cache(maxsize=None)
def hat_on_board():
    return affinity.translate(hat_local(), BW / 2, HAT_Z)


@lru_cache(maxsize=None)
def pines_on_board():
    return affinity.translate(pines_local(), BW / 2, PINES_Z)


# ------------------------------------------------------------------ text
def check_text(key, s):
    hit = DENY.search(s)
    if hit:
        raise ValueError(f"{key} contains '{hit.group(0)}': agency, service, park-system and emblem words are not "
                         f"engraved -> NEEDS_REVIEW")
    return s


def text_lines(years, name, park, year_from, year_to):
    y = norm(str(years))
    if not re.fullmatch(r"[1-9]\d?", y):
        raise ValueError("years must be a whole number 1-99")
    n = check_text("name", norm(name))
    if not n:
        raise ValueError("name is required")
    if re.search(r"\d", n):
        raise ValueError("name contains digits -> NEEDS_REVIEW")
    p = check_text("park", norm(park))
    if not p:
        raise ValueError("park line is required")
    yf, yt = norm(str(year_from)), norm(str(year_to))
    for v in (yf, yt):
        if not re.fullmatch(r"(19|20)\d\d", v):
            raise ValueError(f"year '{v}' must be a 4-digit year 1900-2099")
    if int(yf) >= int(yt):
        raise ValueError("first year must be before the final year")
    if abs((int(yt) - int(yf)) - int(y)) > 1:
        raise ValueError(f"{y} years does not match {yf} - {yt} -> NEEDS_REVIEW (check with the customer)")
    thanks = f"THANK YOU FOR {y} YEAR" + ("" if y == "1" else "S")
    return dict(thanks=thanks, name=n, park=p, dates=f"{yf} - {yt}")


def _fit(key, s, cap, cmin, base, modes, width):
    for c, m in candidates(cap, cmin, modes):
        if line_width(s, c, m) <= width + 1e-6:
            return c, m, base + (cap - c) / 2
    raise ValueError(f"{key} '{s}' too long for its line at >= {cmin:g} mm caps ({width:.0f} mm) -> NEEDS_REVIEW")


def board_text(vals):
    geo, caps = [], {}
    for key, cap, cmin, base, modes in LAYOUT:
        c, m, b = _fit(key, vals[key], cap, cmin, base, modes, LINE_W)
        geo.append(flat_line(vals[key], c, m, BW / 2, b))
        caps[key] = (c, m)
    return unary_union(geo), caps


@lru_cache(maxsize=None)
def foot_shape():
    """Rounded slot-in desk foot (side profile, local x = depth from the front, local y = height); copied from
    kit_airline_captain_final_flight_plaque.py. Returns (shape, x offset of the plaque's rear-bottom edge)."""
    s, c = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))

    def board_local(w0, w1, v0, v1):
        pts = [(w0, v0), (w1, v0), (w1, v1), (w0, v1)]
        return Polygon([(-w * c + v * s, SLOT_Z + w * s + v * c) for w, v in pts])

    r = 15.0
    body = unary_union([box(-FOOT_F, 0.0, FOOT_B, FOOT_H - r),
                        G.rrect(FOOT_F + FOOT_B, 2 * r, r, -FOOT_F, FOOT_H - 2 * r, res=16)])
    slot = board_local(-SLOT_CLR, tb + SLOT_CLR, 0.0, 80.0)
    f = body.difference(slot).simplify(0.02)
    x0 = f.bounds[0]
    return affinity.translate(f, -x0, 0.0), -x0


# ------------------------------------------------------------------ build
def parts_for(years=YEARS, name=NAME, park=PARK, year_from=YEAR_FROM, year_to=YEAR_TO):
    vals = text_lines(years, name, park, year_from, year_to)
    board = back_shape()
    hat, pines = hat_on_board(), pines_on_board()
    eng, caps = board_text(vals)
    raised = unary_union([hat, pines])
    if not board.buffer(-EDGE + 1e-6).contains(eng):
        raise ValueError(f"engraving runs within {EDGE:g} mm of the board edge")
    if raised.buffer(CLEAR).intersects(eng):
        raise ValueError("engraved text runs into the pines or the hat")
    if hat.buffer(3.0).intersects(pines):
        raise ValueError("hat and pines overlap")
    if not board.buffer(-5.0).contains(raised):
        raise ValueError("hat / pines run off the board")
    ms, mg = min_stroke(eng), min_gap(eng)
    mw = min(min_web(hat), min_web(pines))
    mc = min(c for c, _ in caps.values())
    if ms < MIN_STROKE:
        raise ValueError(f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    if mg < MIN_GAP:
        raise ValueError(f"engraved gap {mg:.2f} mm < {MIN_GAP} mm")
    if mw < MIN_WEB:
        raise ValueError(f"cut web {mw:.2f} mm < {MIN_WEB} mm")
    if mc < MIN_TEXT - 1e-6:
        raise ValueError(f"text {mc:.1f} mm < {MIN_TEXT} mm")
    return board, hat, pines, eng, caps, vals, dict(stroke=ms, gap=mg, web=mw, text=mc)


def _lean_pose(x_left, u, v, w):
    """Pose of a part lying on the plaque at plaque coords (u, v) on the face at depth w (0 = rear face)."""
    a = math.radians(90.0 - LEAN)
    return Pose((x_left + u, v * math.cos(a) - w * math.sin(a), SLOT_Z + v * math.sin(a) + w * math.cos(a)),
                (90.0 - LEAN, 0.0, 0.0))


def build(years=YEARS, name=NAME, park=PARK, year_from=YEAR_FROM, year_to=YEAR_TO):
    """Personalised part (back) + standard parts (hat, pines, foot x 2) + components + info.
    Raises ValueError -> NEEDS_REVIEW."""
    board, hat, pines, eng, caps, vals, meas = parts_for(years, name, park, year_from, year_to)
    x0 = -BW / 2
    hx0, hy0 = hat.bounds[:2]
    px0, py0 = pines.bounds[:2]
    fs, fy = foot_shape()
    parts = [
        Part("back", MB, board, engrave=eng, poses=[_lean_pose(x0, 0.0, 0.0, 0.0)],
             note=f"Walnut 3.2 back, {BW:.0f} x {BH:.0f}, shouldered outline: thank-you line, name, park line and "
                  f"years engraved (per order)."),
        Part("hat", MH, affinity.translate(hat, -hx0, -hy0), poses=[_lean_pose(x0 + hx0, 0.0, hy0, tb)],
             note=f"Birch 3 campaign-hat silhouette, {hat.bounds[2] - hx0:.0f} x {hat.bounds[3] - hy0:.0f} mm, band "
                  f"and two crown dents cut through (walnut shows). Glue on centred in the top section."),
        Part("pines", MP, affinity.translate(pines, -px0, -py0), poses=[_lean_pose(x0 + px0, 0.0, py0, tb)],
             note=f"Green cast acrylic 3 three-pine strip, {pines.bounds[2] - px0:.0f} x {pines.bounds[3] - py0:.0f} "
                  f"mm. Glue under the hat brim, above the thank-you line (placement card)."),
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


# ------------------------------------------------------------------ cost (costing.py method x quantity, Ponoko floor)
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


@product
def park_ranger_retirement_plaque():
    parts, comps, info = build()
    back, hat, pines, foot = parts
    assert info["stroke"] >= MIN_STROKE and info["gap"] >= MIN_GAP and info["web"] >= MIN_WEB
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    vals, caps = info["vals"], info["caps"]
    prod = Product(
        SLUG, "Park Ranger Retirement Plaque", PRICE, "corporate",
        f"Park ranger retirement plaque, {BW:.0f} x {BH:.0f} x {tb + th:.1f} mm ({BW / 25.4:.1f} x {BH / 25.4:.1f} "
        f"in): shouldered walnut plaque with a raised birch flat-brim ranger hat and a green acrylic strip of three "
        f"pines; \"{vals['thanks']}\", \"{vals['name']}\", \"{vals['park']}\" and \"{vals['dates']}\" engraved "
        f"below. Stands on a desk in two slot-in walnut feet or hangs on the wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (under the feet)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Printed placement card (generic): hat and pines outlines in position, full size"],
        assembly=[
            "Lay the walnut back face up and lay the placement card on it, edges together.",
            "Spread a thin film of glue on the back of the birch hat, 3 mm in from its edges and clear of the band "
            "and dent slots. Slide the card out and press the hat in place, centred in the top section, brim level.",
            "Peel the film off the green pines, spread a thin film of glue 3 mm in from the edges and press the "
            "strip on centred under the brim, the middle tree's tip just under the brim's curve. Wipe off any "
            "squeeze-out at once. Put a book on top for 1 hour.",
            "Desk: stick two felt dots under each foot, stand the feet up and drop the plaque's bottom edge into "
            f"their slots, {FOOT_X:.0f} mm either side of the centre; it leans back {LEAN:.0f} deg.",
            f"Wall: leave the feet off and stick the sawtooth hanger centred on the back, {HANGER_DROP:.0f} mm below "
            "the top edge. Indoor use only.",
        ],
        sample_text=f"{vals['thanks']} / {vals['name']} / {vals['park']} / {vals['dates']}",
        personalization="Years of service (a number), the ranger's name, the park / place line (up to 25 "
                        "characters; no agency, service or emblem names) and first / final year. Bold capitals, "
                        "10 mm (name 13 mm), condensing and shrinking to 10 mm for long lines.",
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
    prod.process_notes = (
        f"Niche list: park ranger retirement (build_priority_70 row 32, cluster lead truck-championship-class-plaque). "
        f"Price ${PRICE} (hard; ceiling ${CEILING:.0f} not used).\n\n"
        f"**Design.** Walnut 3.2 back {BW:.0f} x {BH:.0f} mm (wide lower body, {UW:.0f} mm top section, concave "
        f"shoulders); raised birch campaign hat {hat.shape.bounds[2]:.0f} x {hat.shape.bounds[3]:.0f} mm (band and two "
        f"crown dents cut through); green acrylic three-pine strip {pines.shape.bounds[2]:.0f} x "
        f"{pines.shape.bounds[3]:.0f} mm. Lines: thanks {cs('thanks')}, name {cs('name')}, park {cs('park')}, years "
        f"{cs('dates')}.\n\n"
        "## Parts cost (default)\n\n| Part | Qty | Material | Material | Cut | Engrave |\n|---|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates x quantity, Ponoko + $50 floor)\n\nDefault: fab ${v:.2f}, unit batch 10 "
          f"${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit ${c1:.2f} "
          f"({(PRICE - c1) / PRICE * 100:.1f}%). Long ({linfo['vals']['name']} / {linfo['vals']['park']}): fab "
          f"${vl:.2f}, unit ${cl10:.2f}, margin **{(PRICE - cl10) / PRICE * 100:.1f}%**. Lowest price clearing 50% "
          f"at batch 10: ${lowest_price(parts)} default, ${lowest_price(lp)} long. Cut {cut:.0f} in. Engraved "
          f"{eng:.2f} sq in (long {eng_l:.2f}). EXTRAS = {EXTRAS}.\n")
    return prod


if __name__ == "__main__":
    h, p = hat_local(), pines_local()
    print("hat", [round(x, 1) for x in h.bounds], "web", round(min_web(h), 2), "cut mm", round(h.boundary.length))
    print("pines", [round(x, 1) for x in p.bounds], "web", round(min_web(p), 2), "cut mm", round(p.boundary.length))
    fs, fy = foot_shape()
    print("foot", [round(x, 1) for x in fs.bounds], "web", round(min_web(fs), 2), "cut mm", round(fs.boundary.length))
    b = back_shape()
    print("back", [round(x, 1) for x in b.bounds], "cut mm", round(b.boundary.length))
    print("fab_max", round(fab_max(), 2))
    for case in (dict(), LONG, dict(years="1", name="Jo Li", park="Bear Lake", year_from="2024", year_to="2025")):
        pp, _, info = build(**case)
        c10, v = unit_cost(pp, 10)
        print(case or "default", {k: round(x, 2) for k, x in info.items() if k in ("stroke", "gap", "web", "text")},
              info["caps"])
        for r in cost_rows(pp):
            print("   ", r["part"], r["qty"], f"mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} eng "
                  f"{r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
        print(f"   fab ${v:.2f}  unit10 ${c10:.2f}  margin {(PRICE - c10) / PRICE * 100:.1f}%  floor binding: "
              f"{v * 10 < PONOKO_MIN}  lowest price {lowest_price(pp)}")
    for bad in ("Yellowstone National Park", "US Forest Service", "NPS Pine Ridge", "Pine Ridge State Park",
                "Texas Parks and Wildlife", "Smokey Bear Camp"):
        try:
            check_text("park", norm(bad))
            print("ok  ", bad)
        except ValueError as e:
            print("deny", bad, "->", e)
