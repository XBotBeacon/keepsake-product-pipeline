"""Niche kit (2027-02, build_priority_70 row 30, MODEL_QUEUE row 112): Lineworker Rodeo Event Trophy.

Concept: 09_Ideabook/image_queue/out/concept/lineworker-rodeo-event-trophy/main.png: an engraved birch upright shaped
like a generic wooden utility pole (pole, crossarm with two stacked-disc insulators, two diagonal braces, bolt holes),
a yellow acrylic generic hard hat set in front of the pole on top of the base, and a walnut base whose front is
engraved "HURT-MAN RESCUE" / "1ST PLACE" / "2027" / "VALLEY LINE RODEO".

C6 upright-trophy cluster (lead climbing-hold-comp-trophy). Reuses upright_trophy_common.py READ-ONLY by import: its
text engine (board_text with a TrophySpec / TLine = award_plaque_common's Outfit SemiBold capitals, >= 2 mm strokes,
>= 1.5 mm gaps, caps >= 10 mm), its measuring functions and its Ponoko cost method (cost_rows / fab / unit_cost with
the $50 order floor). Like kit_cocktail_competition_coupe_trophy (read, not imported) the text is on the FRONT of the
base, so the parts are drawn here: an engraved walnut fascia and a slotted walnut deck. The pole stands directly
behind the fascia (its hidden foot is glued to the fascia's back, its tab shares the fascia's slot), so the hard hat,
glued to the pole's front, sits on the fascia's top edge in front of the pole, as in the concept.

Parts (4 laser parts, 3 materials, ONE Ponoko order, vendors {"*": "Ponoko"}):
  pole     birch 3: generic utility pole 132 mm crossarm, 18 mm pole, braces, insulators; 4 engraved bolt holes;
           hidden 64 mm foot + one 14 mm tab.
  hard_hat yellow cast acrylic 3, generic full-crown hard hat with a front peak (side view), 3 engraved ridge lines.
  fascia   walnut 3.2, trapezoid 156 mm (bottom) / 140 mm (top) x 64 mm, one 70 mm tab; 4 text lines engraved
           (per order).
  deck     walnut 3.2, 164 x 70 mm R5, one T-shaped through-slot (fascia tab + pole tab side by side).
No logos, utility / union / equipment-maker names anywhere: the pole and hat are generic.

World: deck centred on the origin, bottom at z = 0, front toward -Y.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
import upright_trophy_common as U  # noqa: E402  (read-only reuse)
from builders import T, flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Product  # noqa: E402
from products import product  # noqa: E402
from upright_trophy_common import TLine, TrophySpec, min_gap, min_stroke, min_web  # noqa: E402,F401

SLUG = "lineworker-rodeo-event-trophy"
EVENT, PLACE, YEAR, RODEO = "HURT-MAN RESCUE", "1ST PLACE", "2027", "VALLEY LINE RODEO"     # concept text, exactly
LONG = dict(event="JOURNEYMAN CLIMB", place="GRAND CHAMPION", year="2027", rodeo="WESTERN LINE RODEO")  # widest that fit
PRICE = 69      # HARD (task 2027-02): do not drift above it

# ------------------------------------------------------------------ materials
PM, HM, FM, DM = "birch_3", "acrylic_yellow_3", "walnut_3", "walnut_3"
model.MATERIALS.setdefault(HM, dict(t=3.0, label="Cast acrylic, yellow 3 mm (Ponoko stock colour)",
                                    render="yellow_photo", laser=True))
costing.RATES.setdefault(HM, ("Ponoko", 6.0, 0.15, "ESTIMATE (as acrylic_orange_3: COSTING.md coloured cast acrylic "
                                                   "3 mm; Pololu-route cut rate as proxy)",
                              "https://www.ponoko.com/laser-cutting/acrylic"))

HW_COST, BOX_COST = 0.50, 2.10      # glue sachet 0.30 + 4 felt dots 0.20; 240 x 180 x 50 kraft box etc (ESTIMATES)
EXTRAS = (round(HW_COST + BOX_COST, 2), "wood-glue sachet, 4 felt dots, 240 x 180 x 50 kraft kit box + stiffener + "
          "printed placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

# ------------------------------------------------------------------ dimensions (mm)
TF, TD, TP, TH = T(FM), T(DM), T(PM), T(HM)
TAB_D = TD - 0.3                    # tabs stop 0.3 mm short of the table
DECK_L, DECK_D, DECK_R = 164.0, 70.0, 5.0
F_LIP = 8.0                         # deck lip in front of the fascia (plinth step; moves the weight back)
FB, FT, FH, F_R = 156.0, 140.0, 64.0, 2.0      # fascia bottom / top width, height above the deck, corner radius
F_TAB_W = 70.0
F_Y0 = -DECK_D / 2 + F_LIP          # fascia front face (world y)
P_Y0 = F_Y0 + TF                    # pole front face = fascia back face (glued)

# pole (pole coords: x = 0 on the centre line, y = 0 at the deck top)
PW, P_TAB_W = 18.0, 14.0
CA_W, CA_H = 132.0, 14.0            # crossarm
CA_T = 198.0                        # crossarm top
CA_B = CA_T - CA_H
P_TOP = CA_T + 22.0                 # pole top
INS_X = 52.0                        # insulator centre lines (+/-)
INS_NECK, INS_DISC, INS_DH, INS_PITCH = 7.0, 13.0, 4.0, 6.0
BR_W, BR_X, BR_DROP = 7.0, 47.0, 56.0     # brace width, top end x (+/-), pole end below the crossarm
DOT_D = 4.6
# hat (hat coords: lower-left of its box at 0, 0); posed with its bottom on the fascia top
HAT_W, HAT_DX = 72.0, 6.0           # hat width, hat centre right of the pole centre (brim points right, concept)

PSPEC = TrophySpec(SLUG, W=FB, H=FH, price=PRICE, hw_cost=HW_COST, box_cost=BOX_COST)     # cost helpers only

# text: the fascia as a TrophySpec trapezoid board (U.board_text lays out and fits the lines)
_IN = (FB - FT) / 2 / FB
FSPEC = TrophySpec(
    SLUG, W=FB, H=FH, points=[(0.0, 0.0), (1.0, 0.0), (1.0 - _IN, 1.0), (_IN, 1.0)], corner_r=F_R,
    lines=[TLine("event", 10.0, 10.0, base=FH - 3.75 - 10.0, modes=("wide", "cond"), max_chars=18),
           TLine("place", 10.0, 10.0, gap=5.5, modes=("wide", "cond"), max_chars=16),
           TLine("year", 10.0, 10.0, gap=5.5, modes=("wide", "cond"), max_chars=4),
           TLine("rodeo", 10.0, 10.0, gap=5.5, modes=("wide", "cond"), max_chars=20)],
    EDGE=3.0, CLEAR=0.0, LINE_CLEAR=3.0, MU=FM, price=PRICE, hw_cost=HW_COST, box_cost=BOX_COST)

# ------------------------------------------------------------------ text rules
PLACES = ["1ST PLACE", "2ND PLACE", "3RD PLACE", "4TH PLACE", "5TH PLACE", "CHAMPION", "GRAND CHAMPION",
          "RUNNER UP", "FASTEST TIME", "TOP ROOKIE", "BEST APPRENTICE", "OVERALL WINNER"]
MAX_EVENT, MAX_RODEO = 18, 20
LINE_RE = re.compile(r"^[A-Z0-9 &'\-]+$")
# Utility companies / co-ops, unions and trade bodies, line-equipment / PPE / tool makers, contractors, sponsor
# wording: any hit sends the order to NEEDS_REVIEW (generic event and rodeo names only).
DENY = [
    # unions / trade bodies / apprenticeship programmes
    "IBEW", "UNION", "LOCAL", "NECA", "JATC", "LINECO", "NJATC", "AFL", "CIO", "UWUA", "UTILITY WORKERS",
    "BROTHERHOOD", "ASSOCIATION", "ASSN", "ALLIANCE", "COUNCIL", "CHAPTER", "FEDERATION", "SOCIETY", "LEAGUE",
    "INTERNATIONAL", "AMERICAN PUBLIC POWER", "APPA", "NRECA", "EEI", "NWLINE", "NORTHWEST LINEMAN COLLEGE",
    # utility / co-op wording and well-known utilities
    "POWER", "ELECTRIC", "ELECTRICAL", "ENERGY", "ENERGIES", "UTILITY", "UTILITIES", "LIGHT", "GAS", "HYDRO",
    "EDISON", "COOP", "CO-OP", "COOPERATIVE", "EMC", "PUD", "REC", "MUNICIPAL", "TRANSMISSION", "GRID",
    "PG&E", "PGE", "SCE", "SDG&E", "DUKE", "DOMINION", "XCEL", "AMEREN", "ENTERGY", "EXELON", "CON ED", "CONED",
    "PSEG", "PSE&G", "PEPCO", "COMED", "ONCOR", "CENTERPOINT", "FPL", "EVERSOURCE", "AVISTA", "PACIFICORP", "AEP",
    "PPL", "TVA", "BPA", "SRP", "APS", "NIPSCO", "DTE", "CONSUMERS", "ALLIANT", "EVERGY", "OG&E", "NV ENERGY",
    "IDACORP", "NATIONAL GRID", "SOUTHERN COMPANY", "GEORGIA POWER", "ALABAMA POWER", "FIRSTENERGY", "LCRA",
    "CPS", "LADWP", "SMUD", "HAWAIIAN", "TOUCHSTONE",
    # line contractors / tree crews
    "QUANTA", "MYR", "PIKE", "MASTEC", "ASPLUNDH", "DAVEY", "MILLER BROS", "HENKELS", "MICHELS",
    "SUMMIT LINE", "PAR ELECTRICAL", "PRIMORIS", "DYCOM",
    # equipment / PPE / tool makers
    "KLEIN", "BUCKINGHAM", "BASHLIN", "SALISBURY", "HASTINGS", "MSA", "BULLARD", "FIBRE-METAL", "FIBRE METAL",
    "HONEYWELL", "3M", "CHANCE", "HUBBELL", "ALTEC", "TEREX", "VERSALIFT", "ELLIOTT", "WESCO", "GREENLEE",
    "MILWAUKEE", "DEWALT", "HUSKY", "CATERPILLAR", "CAT", "JOHN DEERE", "SHERMAN REILLY", "CONDUX", "WEAVER",
    "ESTEX", "OBERON", "NATIONAL SAFETY APPAREL", "CARHARTT", "DICKIES", "WOLF CREEK", "LINEMAN'S TESTING",
    # company / sponsor wording
    "INC", "LLC", "LTD", "CORP", "CORPORATION", "CO", "COMPANY", "COMPANIES", "CONSTRUCTION", "CONTRACTING",
    "CONTRACTORS", "SERVICES", "SOLUTIONS", "INDUSTRIES", "ENTERPRISES", "GROUP", "HOLDINGS", "PRESENTED",
    "SPONSORED", "POWERED", "BROUGHT", "BY",
    # schools / institutions
    "UNIVERSITY", "COLLEGE", "INSTITUTE", "ACADEMY", "SCHOOL", "STATE U", "U OF", "TECH",
]


def deny_hits(*texts):
    out = []
    for t in texts:
        s = " " + U.norm(t) + " "
        for w in DENY:
            if re.search(r"(?<![A-Z0-9])" + re.escape(w) + r"(?![A-Z0-9])", s):
                out.append(w)
    return sorted(set(out))


def check_text(event, place, year, rodeo):
    """Normalised (event, place, year, rodeo). Raises ValueError (-> NEEDS_REVIEW)."""
    event, place, year, rodeo = (U.norm(s) for s in (event, place, year, rodeo))
    if place not in PLACES:
        raise ValueError(f"place '{place}' is not one of {', '.join(PLACES)} -> NEEDS_REVIEW")
    if not re.fullmatch(r"(19|20)\d\d", year or ""):
        raise ValueError(f"year '{year}' must be 4 digits (e.g. 2027) -> NEEDS_REVIEW")
    for key, s, mx in (("event", event, MAX_EVENT), ("rodeo", rodeo, MAX_RODEO)):
        if not s:
            raise ValueError(f"{key} is required -> NEEDS_REVIEW")
        if len(s) > mx or not LINE_RE.match(s):
            raise ValueError(f"{key} '{s}' is over {mx} characters or has an unsupported character -> NEEDS_REVIEW")
    hits = deny_hits(event, rodeo)
    if hits:
        raise ValueError(f"utility / union / equipment-maker / company words ({', '.join(hits)}): generic event and "
                         f"rodeo names only -> NEEDS_REVIEW")
    return event, place, year, rodeo


# ------------------------------------------------------------------ shapes
def _tab(xc, w, top=0.5):
    """Centred tab under y = 0 (part coords with y = 0 at the deck top), 0.8 mm lead-in chamfers."""
    c, x0 = 0.8, xc - w / 2
    return Polygon([(x0 + c, -TAB_D), (x0 + w - c, -TAB_D), (x0 + w, -TAB_D + c), (x0 + w, top), (x0, top),
                    (x0, -TAB_D + c)])


def _insulator(xc):
    """Stacked-disc pin insulator standing on the crossarm: 7 mm neck, three 13 x 4 mm rounded discs, round cap."""
    y0 = CA_T - 1.0
    neck = box(xc - INS_NECK / 2, y0, xc + INS_NECK / 2, CA_T + 2.0 + 3 * INS_PITCH)
    discs = []
    for i in range(3):
        yc = CA_T + 3.5 + i * INS_PITCH
        discs.append(LineString([(xc - (INS_DISC - INS_DH) / 2, yc), (xc + (INS_DISC - INS_DH) / 2, yc)])
                     .buffer(INS_DH / 2, quad_segs=12))
    cap = Point(xc, CA_T + 2.0 + 3 * INS_PITCH).buffer(INS_NECK / 2, quad_segs=12)
    return unary_union([neck, cap] + discs)


def _brace(sx):
    """Diagonal brace (flat ends buried in the crossarm and the pole)."""
    x_top, y_top = sx * BR_X, CA_B + 4.0
    x_bot, y_bot = sx * (PW / 2 - 4.0), CA_B - BR_DROP
    return LineString([(x_top, y_top), (x_bot, y_bot)]).buffer(BR_W / 2, cap_style=2)


def pole_body():
    """Pole + crossarm + braces + insulators (pole coords, y = 0 at the deck top), without the tab."""
    pole = box(-PW / 2, 0.0, PW / 2, P_TOP)
    arm = G.rrect(CA_W, CA_H, 2.0, -CA_W / 2, CA_B, res=8)
    core = unary_union([pole, arm, _brace(-1), _brace(1)]).intersection(box(-CA_W, 0.0, CA_W, CA_T))
    core = unary_union([core, pole])
    core = core.buffer(1.5, join_style=1).buffer(-1.5, join_style=1)        # R1.5 fillets in the brace crotches
    top = G.rrect(PW, P_TOP - CA_B + 3.0, 2.0, -PW / 2, CA_B - 3.0, res=8)      # flat pole top, R2 corners
    g = unary_union([core, top,
                     _insulator(-INS_X), _insulator(INS_X)])
    return g.buffer(0)


def pole_shape():
    g = unary_union([pole_body(), _tab(0.0, P_TAB_W)]).buffer(0).simplify(0.02)
    return affinity.translate(g, CA_W / 2, TAB_D)          # part coords: lower-left at (0, 0)


def pole_engrave():
    """Four bolt holes (dark engraved dots): a pair through the crossarm, a pair where the braces meet the pole."""
    ys = (CA_B + CA_H / 2, CA_B - BR_DROP - 2.0)
    dots = [Point(sx * 4.6, y).buffer(DOT_D / 2, quad_segs=16) for y in ys for sx in (-1, 1)]
    return affinity.translate(unary_union(dots), CA_W / 2, TAB_D)


def hat_shape():
    """Generic hard hat, side view, peak to the right (hat coords, lower-left at 0, 0): elliptical crown on a
    brim strip with a short rear lip and a longer front peak."""
    cx, cb, a, b = 33.0, 6.0, 28.0, 36.0
    crown = Polygon([(cx + a * math.cos(math.radians(t)), cb + b * math.sin(math.radians(t)))
                     for t in range(0, 181, 3)]).buffer(0)
    crown = crown.union(box(cx - a, 0.0, cx + a, cb + 1.0))
    brim = Polygon([(1.5, 0.0), (66.0, 0.0), (71.0, 1.6), (HAT_W, 4.0), (70.2, 6.6), (63.0, 8.0), (8.0, 8.0),
                    (1.0, 6.2), (0.0, 3.0)]).buffer(0)
    g = unary_union([crown, brim]).buffer(1.2, join_style=1).buffer(-1.2, join_style=1)
    g = g.buffer(-0.6, join_style=1).buffer(0.6, join_style=1)
    minx, miny = g.bounds[:2]
    return affinity.translate(g, -minx, -miny).simplify(0.02)


def hat_engrave():
    """Brim line and two ridge lines over the crown (2.2 mm grooves), as the concept's moulded ribs."""
    cx, cb = 33.0, 6.0
    w = 1.1
    brim = LineString([(5.0, 9.6), (60.0, 9.6)]).buffer(w)

    def rib(a, b, t0, t1):
        pts = [(cx + a * math.cos(math.radians(t)), cb + b * math.sin(math.radians(t)))
               for t in range(t0, t1 + 1, 3)]
        return LineString(pts).buffer(w)
    ribs = unary_union([rib(7.0, 31.0, 22, 62), rib(16.0, 31.0, 22, 58)])     # >= 4 mm above the brim line
    g = unary_union([brim, ribs]).intersection(hat_shape().buffer(-3.0))
    return g.buffer(0)


def fascia_shape():
    body = U.outline(FSPEC)
    return unary_union([affinity.translate(body, 0.0, TAB_D), affinity.translate(_tab(FB / 2, F_TAB_W), 0.0, TAB_D)]
                       ).buffer(0).simplify(0.02)


def deck_shape():
    g = G.rrect(DECK_L, DECK_D, DECK_R, 0, 0, res=16)
    cx, cy = DECK_L / 2, DECK_D / 2
    c = SLOT_CLEARANCE
    yf = cy + F_Y0 - c / 2
    fs = G.rect(F_TAB_W + 0.6, TF + c, cx - (F_TAB_W + 0.6) / 2, yf)
    ps = G.rect(P_TAB_W + 0.6, TF + TP + c, cx - (P_TAB_W + 0.6) / 2, yf)     # pole tab behind the fascia tab
    return g.difference(unary_union([fs, ps])).simplify(0.02)


# ------------------------------------------------------------------ text
def fascia_text(event, place, year, rodeo, k=1.0):
    vals = dict(event=event, place=place, year=year, rodeo=rodeo)
    txt, caps = U.board_text(FSPEC, vals, Polygon(), k)
    return affinity.translate(txt, 0.0, TAB_D), caps


# ------------------------------------------------------------------ build
def build(event=EVENT, place=PLACE, year=YEAR, rodeo=RODEO):
    """Posed parts for one order. Raises ValueError -> NEEDS_REVIEW (place not on the list, bad year, deny-list
    word, a line that does not fit at 10 mm caps, stroke / gap under the rule, or parts over the 50% margin budget
    at $69)."""
    event, place, year, rodeo = check_text(event, place, year, rodeo)
    parts, caps, eng = _assemble(event, place, year, rodeo)
    v = U.fab(parts)
    if v > FSPEC.fab_max + 1e-9:
        raise ValueError(f"parts cost ${v:.2f} > ${FSPEC.fab_max:.2f} budget (50% margin at ${PRICE}) "
                         f"-> NEEDS_REVIEW")
    ms, mg = min_stroke(eng), min_gap(eng)
    if ms < U.MIN_STROKE - 1e-6 or mg < U.MIN_GAP - 1e-6:
        raise ValueError(f"engraving stroke {ms:.2f} / gap {mg:.2f} mm under 2 / 1.5 mm -> NEEDS_REVIEW")
    return parts, [], dict(stroke=ms, gap=mg, caps=caps, fab=v)


def _assemble(event, place, year, rodeo):
    eng, caps = fascia_text(event, place, year, rodeo)
    z_tab = TD - TAB_D
    hat = hat_shape()
    hx0 = HAT_DX - hat.bounds[2] / 2                       # hat left edge, pole coords
    parts = [
        Part("fascia", FM, fascia_shape(), engrave=eng, poses=[upright(-FB / 2, F_Y0 + TF, z_tab)],
             note=f"Walnut 3.2 front, trapezoid {FB:.0f} mm (bottom) / {FT:.0f} mm (top) x {FH:.0f} mm above the "
                  f"deck, R{F_R:.0f} corners, one centred {F_TAB_W:.0f} x {TAB_D:.1f} mm tab. Four text lines "
                  f"engraved (per order)."),
        Part("pole", PM, pole_shape(), engrave=pole_engrave(), poses=[upright(-CA_W / 2, P_Y0 + TP, z_tab)],
             note=f"Birch 3 utility pole: {PW:.0f} mm pole, {CA_W:.0f} x {CA_H:.0f} mm crossarm, two braces, two "
                  f"insulators, {P_TOP:.0f} mm above the deck; 4 engraved bolt holes; the lower {FH:.0f} mm is glued "
                  f"to the back of the fascia; one centred {P_TAB_W:.0f} x {TAB_D:.1f} mm tab."),
        Part("hard_hat", HM, hat, engrave=hat_engrave(), engrave_render="eng_frost",
             poses=[upright(hx0, P_Y0, TD + FH)],
             note=f"Yellow cast acrylic 3 generic hard hat {hat.bounds[2]:.0f} x {hat.bounds[3]:.0f} mm, brim and "
                  f"ridge lines engraved. Glue to the FRONT of the pole, resting on the fascia's top edge, peak to "
                  f"the right (placement card)."),
        Part("deck", DM, deck_shape(), poses=[flat(-DECK_L / 2, -DECK_D / 2, 0.0)],
             note=f"Walnut 3.2 deck {DECK_L:.0f} x {DECK_D:.0f} mm, R{DECK_R:.0f}, one T-shaped through-slot "
                  f"{F_LIP:.0f} mm behind the front edge (fascia tab in front, pole tab behind it)."),
    ]
    return parts, caps, eng


def unit_cost(parts, n, price=PRICE):
    return U.unit_cost(FSPEC, parts, n, price)


def lowest_price(parts, n=10, lo=30, hi=120):
    for p in range(lo, hi + 1):
        c, _, _ = unit_cost(parts, n, p)
        if (p - c) / p >= 0.5:
            return p
    return None


def stability(parts):
    dens = {"birch": 680.0, "walnut": 640.0, "acrylic": 1190.0}
    tot = mz = my = 0.0
    for p in parts:
        kind = "acrylic" if p.material.startswith("acrylic") else p.material.split("_")[0]
        m = p.shape.area * p.t * dens[kind] * 1e-9
        loc = p.poses[0].loc
        if p.name == "deck":
            z, y = loc[2] + p.t / 2, 0.0
        else:
            z, y = loc[2] + p.shape.centroid.y, loc[1] - p.t / 2
        tot, mz, my = tot + m, mz + m * z, my + m * y
    zc, yc = mz / tot, my / tot
    return dict(mass_g=round(tot * 1000), cog_z=round(zc, 1), cog_y=round(yc, 1),
                tip_front=round(math.degrees(math.atan2(DECK_D / 2 + yc, zc)), 1),
                tip_back=round(math.degrees(math.atan2(DECK_D / 2 - yc, zc)), 1))


def measures(parts):
    fa = next(p for p in parts if p.name == "fascia")
    eng_all = [p.engrave for p in parts if p.engrave is not None]
    rows = U.cost_rows(parts)
    return dict(stroke=min(min_stroke(e) for e in eng_all), gap=min(min_gap(e) for e in eng_all),
                text_stroke=min_stroke(fa.engrave), text_gap=min_gap(fa.engrave),
                web=min(min_web(p.shape) for p in parts),
                eng_sqin=sum(r["eng_sqin"] for r in rows), cut_in=sum(r["cut_in"] for r in rows), rows=rows)


@product
def lineworker_rodeo_event_trophy():
    parts, comps, info = build()
    m = measures(parts)
    assert m["stroke"] >= U.MIN_STROKE, f"engraved stroke {m['stroke']:.2f} mm < 2 mm"
    assert m["gap"] >= U.MIN_GAP, f"inner gap {m['gap']:.2f} mm < 1.5 mm"
    assert m["web"] >= U.MIN_WEB, f"web {m['web']:.2f} mm < 2 mm"
    st = stability(parts)
    caps = info["caps"]
    tall = TD + pole_body().bounds[3]
    prod = Product(
        SLUG, "Lineworker Rodeo Event Trophy", PRICE, "award",
        f"Lineworker rodeo event trophy, {DECK_L:.0f} x {DECK_D:.0f} x {tall:.0f} mm tall ({DECK_L / 25.4:.1f} x "
        f"{DECK_D / 25.4:.1f} x {tall / 25.4:.1f} in): an engraved birch utility pole with crossarm, braces and "
        f"insulators, a yellow acrylic hard hat sitting in front of it, and a walnut base whose front is engraved "
        f"\"{EVENT}\" / \"{PLACE}\" / \"{YEAR}\" / \"{RODEO}\". For lineworker / lineman rodeo events and "
        f"apprentice competitions. Generic pole and hat: no company, union or maker names.",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt dots (under the deck)",
                  "Printed placement card (generic): the hat's outline on the pole, full size"],
        assembly=[
            "Peel the protective paper off the yellow hard hat.",
            "Dry-fit: push the engraved walnut front's tab into the front half of the T-shaped slot in the walnut "
            "deck, then the birch pole's tab into the back half, so the pole stands against the back of the front "
            "panel. Both stand square with their shoulders on the deck. Take them out again.",
            "Run a thin bead of glue along both tabs and a thin film on the pole's lower 60 mm (the part hidden "
            "behind the front panel, 3 mm in from its edges). Push the front, then the pole, back into the slot and "
            "press the pole against the front panel. Wipe off any squeeze-out with a damp cloth; leave 30 minutes.",
            "Glue the hard hat to the front of the pole with a few small dots of glue on the pole only: the hat "
            "rests on the front panel's top edge, peak to the right, lined up with the placement card. Leave 1 hour.",
            "Stick the 4 felt dots under the deck corners. Indoor use only.",
        ],
        sample_text=f"{EVENT} / {PLACE} / {YEAR} / {RODEO}",
        personalization=f"Event name (max {MAX_EVENT} characters, e.g. HURT-MAN RESCUE, POLE CLIMB, EGG CLIMB), "
                        f"place (fixed list: {', '.join(PLACES)}), year and rodeo name (max {MAX_RODEO} "
                        f"characters, e.g. VALLEY LINE RODEO), engraved in bold capitals on the walnut front at "
                        f"10 mm (wide, else condensed). The fit decides: about 130 mm per line (top) to 145 mm "
                        f"(bottom). Utility company, co-op, union, contractor or equipment-maker names are not "
                        f"engraved (order goes to review).",
    )
    prod._hw_cost = HW_COST
    c10, v, fl = unit_cost(parts, 10)
    c1, _, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    ml = measures(lp)
    cl10, vl, _ = unit_cost(lp, 10)
    capt = ", ".join(f"{k} {c[0]:g} mm {c[1]}" for k, c in caps.items() if c)
    prod.process_notes = (
        f"build_priority_70 row 30: lineworker rodeo events (C6 upright trophy cluster; reuses "
        f"upright_trophy_common.py text engine, measures and Ponoko cost read-only). Price ${PRICE} (HARD). Price "
        f"is an estimate.\n\n"
        f"Birch 3 pole {CA_W:.0f} mm crossarm, {P_TOP:.0f} mm above the deck; yellow cast acrylic hard hat; walnut "
        f"3.2 front {FB:.0f}/{FT:.0f} x {FH:.0f} mm and deck {DECK_L:.0f} x {DECK_D:.0f} mm. Engraving Outfit "
        f"SemiBold capitals (OFL): {capt}. Narrowest stroke {m['stroke']:.2f} mm, narrowest inner gap "
        f"{m['gap']:.2f} mm, narrowest cut web {m['web']:.2f} mm. Billed engraving {m['eng_sqin']:.2f} sq in; cut "
        f"length {m['cut_in']:.0f} in.\n\n"
        f"Vendor split: everything on ONE Ponoko order (walnut and yellow acrylic are Ponoko-only; the birch pole "
        f"goes on the same order rather than adding a second vendor minimum). No paint or stain.\n\n"
        f"Stability: {st['mass_g']} g, centre of mass {st['cog_z']} mm up, {st['cog_y']} mm from the deck centre; "
        f"tips only past {st['tip_front']} deg forward / {st['tip_back']} deg back.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%** (floor "
        f"{'binding' if fl else 'not binding'}); single unit ${c1:.2f}. Long text ({' / '.join(LONG.values())}): "
        f"fab ${vl:.2f}, engraving {ml['eng_sqin']:.2f} sq in, batch 10 ${cl10:.2f}, "
        f"{(PRICE - cl10) / PRICE * 100:.1f}%. build() refuses orders over ${FSPEC.fab_max:.2f} fab. "
        f"EXTRAS = {EXTRAS}.\n\n"
        f"## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
        f"| Order text checked, personalised fascia DXF/SVG + packing slip written (personalize.py --csv; utility, "
        f"co-op, union, contractor and maker names go to NEEDS_REVIEW.csv) | Automated |\n"
        f"| Cut + engrave the 4 parts (walnut x2, birch, yellow acrylic) on one order, pack flat with the glue "
        f"sachet, felt dots and placement card | Ponoko (fabricator) |\n"
        f"| Glue sachets, felt dots, kit boxes, printed placement cards | Stocked at / drop-shipped to the fabricator |\n"
        f"| Peel the film, glue the tabs, the pole and the hat | Customer |\n\n"
        f"Still needs Andrew's hands: uploading the order folder to Ponoko and approving NEEDS_REVIEW rows.\n")
    return prod


if __name__ == "__main__":
    parts, _, info = build()
    m = measures(parts)
    for r in m["rows"]:
        print(f"{r['part']:9} {r['material']:17} {r['sqin']:6.1f} sqin  mat ${r['mat']:.2f}  cut {r['cut_in']:6.1f} in "
              f"${r['cut']:.2f}  eng {r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
    print("fab", round(info["fab"], 2), "budget", round(FSPEC.fab_max, 2), "caps", info["caps"])
    print("stroke %.2f gap %.2f web %.2f (text stroke %.2f gap %.2f) cut %.1f in eng %.2f sqin"
          % (m["stroke"], m["gap"], m["web"], m["text_stroke"], m["text_gap"], m["cut_in"], m["eng_sqin"]))
    for kw in ({}, LONG):
        p, _, i = build(**kw)
        mm = measures(p)
        c10, v, fl = unit_cost(p, 10)
        c1, _, _ = unit_cost(p, 1)
        print(f"[{kw.get('rodeo', 'default')}] ${PRICE}: fab ${v:.2f} eng {mm['eng_sqin']:.2f} caps {i['caps']} "
              f"batch10 ${c10:.2f} -> {(PRICE - c10) / PRICE * 100:.1f}% (floor {'BINDING' if fl else 'ok'})  "
              f"single ${c1:.2f} -> {(PRICE - c1) / PRICE * 100:.1f}%  lowest 50% price ${lowest_price(p)}")
    print(stability(parts))
