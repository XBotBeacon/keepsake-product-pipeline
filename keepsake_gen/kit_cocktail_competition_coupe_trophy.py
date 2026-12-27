"""Niche kit (2027-02, batch_64, bartender / cocktail competitions): cocktail competition coupe trophy.

C6 upright-trophy cluster (lead climbing-hold-comp-trophy). Reuses upright_trophy_common.py READ-ONLY by import: its
text engine (board_text with a TrophySpec / TLine = award_plaque_common's Outfit SemiBold capitals, >= 2 mm strokes,
>= 1.5 mm gaps, caps >= 10 mm), its measuring functions and its Ponoko cost method (cost_rows / fab / unit_cost with
the $50 order floor). Its build() engraves the upright and makes a flat slab base; this concept engraves the FRONT of
the base, so the parts are drawn here (same fascia + slotted deck idea as kit_hearing_birthday_soundwave_block,
which was read, not imported or edited).

Concept: 09_Ideabook/image_queue/out/concept/cocktail-competition-coupe-trophy/main.png (+ in-use.png): a walnut
coupe-glass silhouette with a gold mirror "liquid" filling the bowl (seen through the walnut, which frames it with a
rim band that is deepest in the middle), standing in a birch block whose front is engraved
"BEST COCKTAIL" / "BAR WEEK 2027".

Parts (4 laser parts, 3 materials, ONE Ponoko order, vendors {"*": "Ponoko"}):
  coupe   walnut 3.2: coupe silhouette (bowl 136 mm wide, stem, flared foot) with the bowl window cut out, the foot
          continuing down behind the fascia to one centred 50 x 2.7 mm tab into the deck.
  liquid  gold mirror acrylic 3: the bowl window + 4 mm overlap, glued to the BACK of the coupe (recessed gold, as
          the concept).
  fascia  birch 3, 170 x 52 mm above the deck, R4 top corners, one centred 60 x 2.7 mm tab. Text engraved per order.
  deck    birch 3, 170 x 60 mm, R6 corners, 2 through-slots (fascia 4 mm from the front, coupe 14 mm behind it).
The coupe outline is procedural (an elliptical bowl, a 9-10 mm stem and a cubic flare into the foot: a lathe-type
profile drawn from the concept), so no traced art / Codex was needed.

World: deck centred on the origin, bottom at z = 0, front toward -Y.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import upright_trophy_common as U  # noqa: E402  (read-only reuse)
from builders import T, flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Product  # noqa: E402
from products import product  # noqa: E402
from upright_trophy_common import TLine, TrophySpec, min_gap, min_stroke, min_web  # noqa: E402,F401

SLUG = "cocktail-competition-coupe-trophy"
TITLE, EVENT = "BEST COCKTAIL", "BAR WEEK 2027"                         # concept text, exactly
LONG = dict(title="BEST SIGNATURE SERVE", event="BOSTON BAR WEEK 2027")   # longest allowed
PRICE = 65      # HARD (task): batch_64 plan $65

# ------------------------------------------------------------------ dimensions (mm)
CM, LM, FM, DM = "walnut_3", "acrylic_gold_3", "birch_3", "birch_3"
DECK_L, DECK_D, DECK_R = 170.0, 60.0, 6.0
FW, FH, F_R = 170.0, 52.0, 4.0           # fascia width, height above the deck top, top corner radius
TAB_D = T(DM) - 0.3                      # tabs stop 0.3 mm short of the table
C_TAB_W, F_TAB_W = 50.0, 60.0
F_LIP = 4.0                              # deck lip in front of the fascia
F_Y = -DECK_D / 2 + F_LIP + T(FM)        # fascia back face (world y)
C_GAP = 14.0                             # fascia back face -> coupe front face
C_YF = F_Y + C_GAP                       # coupe front face (world y)
C_Y = C_YF + T(CM)                       # coupe back face (world y) = liquid front face

# coupe profile (x from the centre line, y up from the deck top)
BOWL_A = 68.0                            # bowl half width (136 mm bowl)
RIM_TOP = FH + 154.0                     # rim top at the corners; the rim edge arcs up RIM_ARC in the middle
RIM_ARC = 2.0
BOWL_YC = RIM_TOP - 5.0                  # bowl ellipse centre (vertical walls just under the rim)
BOWL_B = 55.0                            # bowl depth below the centre -> bowl bottom 60 mm under the rim
STEM_TOP_HW, STEM_MID_HW = 5.0, 4.4      # stem half widths (10 mm under the bowl, 8.8 mm at the waist)
FOOT_HW, FLARE_H = 34.0, 34.0            # foot half width (68 mm foot), flare height above the fascia top
RIM_W = 5.5                              # walnut rim around the gold window (sides and bottom)
BAND_SIDE, BAND_MID = 7.0, 14.0          # walnut band above the gold: at the window ends / in the middle
OVERLAP = 4.0                            # gold behind the walnut past the window edge

HW_COST, BOX_COST = 0.50, 2.20           # glue sachet 0.30 + 4 felt dots 0.20; 240x80x230 kraft box etc (ESTIMATES)
EXTRAS = (round(HW_COST + BOX_COST, 2), "wood-glue sachet, 4 felt dots, 240 x 80 x 230 kraft kit box + stiffener + "
          "printed placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

# text: the fascia as a TrophySpec "rect" board (U.board_text lays out and fits the lines)
FSPEC = TrophySpec(
    SLUG, W=FW, H=FH, outline="rect", corner_r=0.0,
    lines=[TLine("title", 13.0, 10.0, base=FH - 10.0 - 13.0, modes=("wide", "cond"), max_chars=20),
           TLine("event", 13.0, 10.0, gap=6.0, modes=("wide", "cond"), max_chars=20)],
    EDGE=3.0, CLEAR=0.0, LINE_CLEAR=3.0, MU=FM, price=PRICE, hw_cost=HW_COST, box_cost=BOX_COST)

# ------------------------------------------------------------------ text rules
# Title: one of the generic contest lines. Event: a plain event name ending in a year, built from generic event words
# plus at most 2 place words (a city / region). Spirits, liquor / spirit brands, bar or venue names and sponsor wording
# go to NEEDS_REVIEW (never production).
TITLES = ["BEST COCKTAIL", "BEST NEW COCKTAIL", "BEST SIGNATURE SERVE", "BEST CLASSIC TWIST", "BEST ZERO PROOF",
          "BEST MOCKTAIL", "BEST GARNISH", "BEST PRESENTATION", "BEST IN SHOW", "PEOPLES CHOICE", "JUDGES CHOICE",
          "SPEED ROUND", "SPEED ROUND WINNER", "GRAND CHAMPION", "CHAMPION", "WINNER", "1ST PLACE", "2ND PLACE",
          "3RD PLACE", "RUNNER UP", "TOP BARTENDER"]
TITLE_RE = "(?:" + "|".join(re.escape(t) for t in TITLES) + ")"
EVENT_WORDS = {"BAR", "BARS", "WEEK", "COCKTAIL", "COCKTAILS", "CONTEST", "COMPETITION", "COMP", "THROWDOWN",
               "CHALLENGE", "CLASSIC", "FESTIVAL", "FEST", "SHOWDOWN", "INVITATIONAL", "BATTLE", "OF", "THE", "AND",
               "&", "BARTENDERS", "BARTENDER", "BARTENDING", "MIXOLOGY", "MIXOLOGIST", "MIXOLOGISTS", "SPRING",
               "SUMMER", "FALL", "AUTUMN", "WINTER", "ANNUAL", "OPEN", "CUP", "GAMES", "NIGHT", "SERIES", "FINAL",
               "FINALS", "ROUND", "CITY", "REGIONAL", "NATIONAL", "LOCAL", "SPIRIT", "ZERO", "PROOF", "SIGNATURE",
               "1ST", "2ND", "3RD", "4TH", "5TH", "6TH", "7TH", "8TH", "9TH", "10TH", "HOSPITALITY", "INDUSTRY", "TEAM"}
MAX_PLACE_WORDS = 2
EVENT_RE = r"[A-Z0-9&\- ]+ (?:19|20)[0-9]{2}"
DENY = [
    # spirits and drink categories that read as a liquor plug
    "VODKA", "GIN", "RUM", "TEQUILA", "MEZCAL", "WHISKEY", "WHISKY", "BOURBON", "SCOTCH", "RYE", "BRANDY",
    "COGNAC", "ARMAGNAC", "PISCO", "CACHACA", "SAKE", "SOJU", "LIQUEUR", "LIQUOR", "AMARO", "VERMOUTH", "ABSINTHE",
    "SCHNAPPS", "BITTERS", "CHAMPAGNE", "PROSECCO",
    # brands / houses (simple list)
    "BACARDI", "SMIRNOFF", "ABSOLUT", "GREY GOOSE", "TITOS", "KETEL", "BELVEDERE", "TANQUERAY", "BOMBAY",
    "HENDRICKS", "BEEFEATER", "GORDONS", "PATRON", "DON JULIO", "CASAMIGOS", "JOSE CUERVO", "CUERVO", "ESPOLON",
    "JACK DANIELS", "JAMESON", "JIM BEAM", "BEAM", "MAKERS MARK", "BULLEIT", "WOODFORD", "BUFFALO TRACE",
    "WILD TURKEY", "JOHNNIE WALKER", "GLENFIDDICH", "GLENLIVET", "MACALLAN", "HENNESSY", "REMY", "MARTELL",
    "COINTREAU", "GRAND MARNIER", "APEROL", "CAMPARI", "MARTINI", "ROSSI", "CINZANO", "ANGOSTURA", "KAHLUA",
    "BAILEYS", "DISARONNO", "CAPTAIN MORGAN", "MALIBU", "KRAKEN", "DIPLOMATICO", "PLANTATION", "APPLETON",
    "ST GERMAIN", "CHARTREUSE", "FERNET", "JAGERMEISTER", "JAGER", "MONKEY", "ROKU", "SUNTORY", "NIKKA", "DIAGEO",
    "PERNOD", "RICARD", "BROWN FORMAN", "CONSTELLATION", "SEEDLIP", "LYRES", "RED BULL", "COCA COLA", "COKE",
    "PEPSI", "FEVER TREE", "SCHWEPPES", "MONIN",
    # sponsor / organisation wording (guild and chapter names are marks)
    "PRESENTED", "SPONSORED", "POWERED", "BROUGHT", "BY", "GUILD", "USBG", "CHAPTER", "ASSOCIATION", "SOCIETY",
    "INC", "LLC", "LTD", "CO", "COMPANY", "BRANDS", "DISTILLERY", "DISTILLERS", "DISTILLING", "BREWERY", "WINERY",
    # bar / venue names
    "LOUNGE", "TAVERN", "PUB", "SALOON", "TAPROOM", "TAP ROOM", "SPEAKEASY", "CLUB", "INN", "HOTEL", "GRILL",
    "KITCHEN", "CANTINA", "BISTRO", "BRASSERIE", "RESTAURANT", "CAFE", "ROOFTOP", "HOUSE", "ROOM", "HALL",
    # schools / institutions (brief: trademarked names)
    "UNIVERSITY", "COLLEGE", "STATE", "INSTITUTE", "ACADEMY", "U OF"]


def deny_hits(*texts):
    out = []
    for t in texts:
        s = " " + U.norm(t).replace("'", "") + " "
        for w in DENY:
            if re.search(r"(?<![A-Z0-9])" + re.escape(w) + r"(?![A-Z0-9])", s):
                out.append(w)
    return sorted(set(out))


def check_text(title, event):
    """Raises ValueError (-> NEEDS_REVIEW) unless the title is a generic contest line and the event a plain name."""
    t, e = U.norm(title), U.norm(event)
    if not re.fullmatch(TITLE_RE, t):
        raise ValueError(f"title '{title}' is not one of the generic contest lines -> NEEDS_REVIEW")
    if not re.fullmatch(EVENT_RE, e):
        raise ValueError(f"event '{event}' must be a plain event name ending in a 4-digit year (e.g. BAR WEEK 2027) "
                         f"-> NEEDS_REVIEW")
    hits = deny_hits(t, e)
    if hits:
        raise ValueError(f"spirit / brand / bar / sponsor words ({', '.join(hits)}): generic lines only "
                         f"-> NEEDS_REVIEW")
    words = e.split(" ")[:-1]
    place = [w for w in words if w not in EVENT_WORDS]
    if len(place) > MAX_PLACE_WORDS:
        raise ValueError(f"event '{event}' has {len(place)} non-generic words ({' '.join(place)}); a city plus "
                         f"generic event words only (could be a bar or sponsor name) -> NEEDS_REVIEW")
    if not any(w in EVENT_WORDS for w in words):
        raise ValueError(f"event '{event}' has no generic event word (BAR WEEK, COCKTAIL CONTEST ...) -> NEEDS_REVIEW")


# ------------------------------------------------------------------ shapes (part coordinates, y = 0 at tab bottom)
def _tab(xc, w, top=0.5):
    c, x0 = 0.8, xc - w / 2
    return Polygon([(x0 + c, 0), (x0 + w - c, 0), (x0 + w, c), (x0 + w, TAB_D + top), (x0, TAB_D + top), (x0, c)])


def _bowl_outer():
    """Bowl region (deck-top coords, centred on x = 0): half ellipse under BOWL_YC + vertical wall up to the rim,
    rim top a shallow arc."""
    n = 90
    pts = [(BOWL_A * math.cos(math.radians(-a)), BOWL_YC + BOWL_B * math.sin(math.radians(-a)))
           for a in [i * 180 / n for i in range(n + 1)]]          # right -> bottom -> left
    top = [(x, RIM_TOP + RIM_ARC * (1 - (x / BOWL_A) ** 2)) for x in [-BOWL_A + i * 2 * BOWL_A / 40
                                                                        for i in range(41)]]
    return Polygon(pts + top).buffer(0)


def _window():
    """Gold window: the bowl inset by RIM_W, under a 'smile' line (walnut band BAND_SIDE at the ends, BAND_MID mid)."""
    a2, b2 = BOWL_A - RIM_W, BOWL_B - RIM_W
    ell = affinity.scale(Polygon([(math.cos(math.radians(i * 4)), math.sin(math.radians(i * 4))) for i in range(90)]),
                         a2, b2, origin=(0, 0))
    ell = affinity.translate(ell, 0, BOWL_YC)
    xs = [-BOWL_A + i * 2 * BOWL_A / 60 for i in range(61)]
    cap = Polygon([(x, RIM_TOP - BAND_SIDE - (BAND_MID - BAND_SIDE) * (1 - (x / a2) ** 2) if abs(x) <= a2
                    else RIM_TOP - BAND_SIDE) for x in xs] + [(BOWL_A, 0), (-BOWL_A, 0)])
    w = ell.intersection(cap).buffer(0)
    return w.buffer(-2.0, join_style=1).buffer(2.0, join_style=1).simplify(0.02)       # R2 corners


def _stem_foot():
    """Stem + cubic flare into the foot + the hidden foot block behind the fascia (deck-top coords)."""
    y_bowl = BOWL_YC - BOWL_B + 2.0            # stem runs 2 mm into the bowl
    y0 = FH - 1.0                              # flare starts 1 mm under the fascia top (hidden)
    right = []
    for i in range(41):                        # flare: x = stem + (foot - stem) (1 - u)^2.6
        u = i / 40
        right.append((STEM_MID_HW + (FOOT_HW - STEM_MID_HW) * (1 - u) ** 2.6, y0 + FLARE_H * u))
    ys, ye = y0 + FLARE_H, y_bowl
    for i in range(1, 21):                     # stem: waist to the top width, gentle taper
        u = i / 20
        right.append((STEM_MID_HW + (STEM_TOP_HW - STEM_MID_HW) * u ** 2, ys + (ye - ys) * u))
    left = [(-x, y) for x, y in reversed(right)]
    prof = Polygon(right + left).buffer(0)
    block = box(-FOOT_HW, 0.0, FOOT_HW, y0 + 0.2)
    return unary_union([prof, block])


def coupe_shape():
    g = unary_union([_bowl_outer(), _stem_foot()]).buffer(0)
    g = g.buffer(4.0, join_style=1).buffer(-4.0, join_style=1)          # R4 fillets where stem meets bowl / foot
    g = g.buffer(-1.0, join_style=1).buffer(1.0, join_style=1)          # soften convex corners (R1)
    g = g.intersection(box(-BOWL_A - 1, 0.0, BOWL_A + 1, RIM_TOP + RIM_ARC + 1))
    g = g.difference(_window())
    g = unary_union([affinity.translate(g, BOWL_A, TAB_D), _tab(BOWL_A, C_TAB_W)]).buffer(0)
    return g.simplify(0.02)


def liquid_shape():
    """Gold liquid (own coords, lower-left at 0, 0): window + OVERLAP, kept 1.5 mm inside the bowl outline."""
    g = _window().buffer(OVERLAP, join_style=1).intersection(_bowl_outer().buffer(-1.5, join_style=1))
    g = g.buffer(0).simplify(0.02)
    minx, miny = g.bounds[:2]
    return affinity.translate(g, -minx, -miny), (minx, miny)


def fascia_shape():
    body = G.rrect(FW, FH + 2.0 * F_R, F_R, 0, TAB_D - 2.0 * F_R, res=12).intersection(
        box(-1, TAB_D, FW + 1, TAB_D + FH + 1))
    return unary_union([body, _tab(FW / 2, F_TAB_W)]).buffer(0).simplify(0.02)


def deck_shape():
    g = G.rrect(DECK_L, DECK_D, DECK_R, 0, 0, res=16)
    cx, cy = DECK_L / 2, DECK_D / 2
    tc, tf = T(CM) + SLOT_CLEARANCE, T(FM) + SLOT_CLEARANCE
    slots = [G.rect(C_TAB_W + 0.6, tc, cx - (C_TAB_W + 0.6) / 2, cy + C_Y - T(CM) - SLOT_CLEARANCE / 2),
             G.rect(F_TAB_W + 0.6, tf, cx - (F_TAB_W + 0.6) / 2, cy + F_Y - T(FM) - SLOT_CLEARANCE / 2)]
    return g.difference(unary_union(slots)).simplify(0.02)


# ------------------------------------------------------------------ text
def fascia_text(title, event, k=1.0):
    check_text(title, event)
    txt, caps = U.board_text(FSPEC, dict(title=title, event=event), Polygon(), k)
    return affinity.translate(txt, 0.0, TAB_D), caps


# ------------------------------------------------------------------ build
def build(title=TITLE, event=EVENT):
    """Posed parts for one order. Raises ValueError -> NEEDS_REVIEW (non-generic title, event not a plain name +
    year, deny-list word, a line that does not fit at 10 mm caps, stroke / gap under the rule, or parts over the 50%
    margin budget at $65)."""
    for k in U.BUDGET_STEPS:
        parts, caps, eng = _assemble(title, event, k)
        v = U.fab(parts)
        if v <= FSPEC.fab_max + 1e-9:
            break
    else:
        raise ValueError(f"parts cost ${v:.2f} > ${FSPEC.fab_max:.2f} budget (50% margin at ${PRICE}) even with the "
                         f"text at x{U.BUDGET_STEPS[-1]} -> NEEDS_REVIEW")
    ms, mg = min_stroke(eng), min_gap(eng)
    if ms < U.MIN_STROKE - 1e-6 or mg < U.MIN_GAP - 1e-6:
        raise ValueError(f"engraving stroke {ms:.2f} / gap {mg:.2f} mm under 2 / 1.5 mm -> NEEDS_REVIEW")
    return parts, [], dict(stroke=ms, gap=mg, caps=caps, fab=v, k=k)


def _assemble(title, event, k):
    eng, caps = fascia_text(title, event, k)
    dt = T(DM)
    z_tab = dt - TAB_D
    liq, (lx, ly) = liquid_shape()
    parts = [
        Part("fascia", FM, fascia_shape(), engrave=eng, poses=[upright(-FW / 2, F_Y, z_tab)],
             note=f"Birch 3 front, {FW:.0f} x {FH:.0f} mm above the deck, R{F_R:.0f} top corners, one centred "
                  f"{F_TAB_W:.0f} x {TAB_D:.1f} mm tab. Text engraved (per order)."),
        Part("coupe", CM, coupe_shape(), poses=[upright(-BOWL_A, C_Y, z_tab)],
             note=f"Walnut 3.2 coupe silhouette, bowl {2 * BOWL_A:.0f} mm wide, {RIM_TOP - FH:.0f} mm tall above the "
                  f"fascia, bowl window cut out, one centred {C_TAB_W:.0f} x {TAB_D:.1f} mm tab."),
        Part("liquid", LM, liq, poses=[upright(lx, C_Y + T(LM), dt + ly)],
             note=f"Gold mirror acrylic 3 liquid {liq.bounds[2]:.0f} x {liq.bounds[3]:.0f} mm, glued to the BACK of "
                  f"the coupe over the bowl window ({OVERLAP:.0f} mm overlap all round; mirror face forward)."),
        Part("deck", DM, deck_shape(), poses=[flat(-DECK_L / 2, -DECK_D / 2, 0.0)],
             note=f"Birch 3 deck {DECK_L:.0f} x {DECK_D:.0f} mm, R{DECK_R:.0f}, 2 through-slots. Fascia slot "
                  f"{F_LIP:.0f} mm behind the front edge, coupe slot {C_GAP:.0f} mm behind the fascia."),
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
    rows = U.cost_rows(parts)
    return dict(stroke=min_stroke(fa.engrave), gap=min_gap(fa.engrave), web=min(min_web(p.shape) for p in parts),
                eng_sqin=sum(r["eng_sqin"] for r in rows), cut_in=sum(r["cut_in"] for r in rows), rows=rows)


@product
def cocktail_competition_coupe_trophy():
    parts, comps, info = build()
    m = measures(parts)
    assert m["stroke"] >= U.MIN_STROKE, f"engraved stroke {m['stroke']:.2f} mm < 2 mm"
    assert m["gap"] >= U.MIN_GAP, f"inner gap {m['gap']:.2f} mm < 1.5 mm"
    assert m["web"] >= U.MIN_WEB, f"web {m['web']:.2f} mm < 2 mm"
    st = stability(parts)
    caps = info["caps"]
    tall = T(DM) + RIM_TOP + RIM_ARC
    prod = Product(
        SLUG, "Cocktail Competition Coupe Trophy", PRICE, "award",
        f"Cocktail competition trophy, {DECK_L:.0f} x {DECK_D:.0f} x {tall:.0f} mm tall ({DECK_L / 25.4:.1f} x "
        f"{DECK_D / 25.4:.1f} x {tall / 25.4:.1f} in): a walnut coupe-glass silhouette with a gold mirror acrylic "
        f"'liquid' filling the bowl, standing in a birch base whose front is engraved \"{TITLE}\" / \"{EVENT}\". "
        f"For bar weeks, bartender throwdowns and cocktail contests.",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt dots (under the deck)",
                  "Printed placement card (generic): the gold liquid's outline full size"],
        assembly=[
            "Peel the protective film off both faces of the gold liquid. The wood parts come off the laser finished.",
            "Lay the walnut coupe face down on the placement card. Spread small dots of glue on the back of the coupe "
            "round the bowl window, 2 mm in from the window edge. Lay the gold liquid on it, mirror side DOWN (so it "
            "shows through the window), lined up with the card's outline. Weight it with a book for 1 hour.",
            "Dry-fit: push the engraved birch front's tab into the front slot of the birch deck and the coupe's tab "
            "into the back slot (gold side to the back). Both stand square with their shoulders on the deck. Take "
            "them out again.",
            "Run a thin bead of glue along both tabs, push them back into their slots and wipe off any squeeze-out "
            "with a damp cloth. Check both stand square; leave 30 minutes.",
            "Stick the 4 felt dots under the deck corners. Indoor use only.",
        ],
        sample_text=f"{TITLE} / {EVENT}",
        personalization=f"Contest line (generic list, default BEST COCKTAIL) and an event line ending in the year "
                        f"(default BAR WEEK 2027), engraved in bold capitals on the birch front at "
                        f"{FSPEC.lines[0].cap:.0f} mm, condensing / shrinking to 10 mm. Spirit, liquor brand, bar or "
                        f"sponsor names are not engraved (order goes to review).",
    )
    prod._hw_cost = HW_COST
    c10, v, fl = unit_cost(parts, 10)
    c1, _, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    ml = measures(lp)
    cl10, vl, _ = unit_cost(lp, 10)
    liq = next(p for p in parts if p.name == "liquid")
    prod.process_notes = (
        f"Niche list batch_64: bartender / cocktail competitions (bar weeks, guild chapter throwdowns, bar-group "
        f"contests). C6 upright trophy cluster; reuses upright_trophy_common.py (text engine, measures, Ponoko cost) "
        f"read-only. Price ${PRICE} (HARD; batch_64 plan $65). Price is an estimate.\n\n"
        f"Walnut 3.2 coupe {2 * BOWL_A:.0f} mm bowl, {RIM_TOP - FH:.0f} mm above the fascia, bowl window cut out; gold "
        f"mirror acrylic liquid {liq.shape.bounds[2]:.0f} x {liq.shape.bounds[3]:.0f} mm glued behind it (recessed "
        f"gold, as the concept); birch 3 front {FW:.0f} x {FH:.0f} mm and deck {DECK_L:.0f} x {DECK_D:.0f} mm. "
        f"Engraving Outfit SemiBold capitals (OFL): title {caps['title'][0]} mm {caps['title'][1]}, event "
        f"{caps['event'][0]} mm {caps['event'][1]}. Narrowest stroke {m['stroke']:.2f} mm, narrowest inner gap "
        f"{m['gap']:.2f} mm, narrowest cut web {m['web']:.2f} mm. Billed engraving {m['eng_sqin']:.2f} sq in; cut "
        f"length {m['cut_in']:.0f} in.\n\n"
        f"Vendor split: everything on ONE Ponoko order (walnut and gold mirror acrylic are Ponoko-only; the two birch "
        f"parts go on the same order rather than adding a Pololu minimum). 1 acrylic colour. No paint or stain.\n\n"
        f"Stability: {st['mass_g']} g, centre of mass {st['cog_z']} mm up, {st['cog_y']} mm from the deck centre; "
        f"tips only past {st['tip_front']} deg forward / {st['tip_back']} deg back.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%** (floor "
        f"{'binding' if fl else 'not binding'}); single unit ${c1:.2f}. Long text ({LONG['title']} / {LONG['event']}): "
        f"fab ${vl:.2f}, engraving {ml['eng_sqin']:.2f} sq in, batch 10 ${cl10:.2f}, "
        f"{(PRICE - cl10) / PRICE * 100:.1f}%. build() refuses orders over ${FSPEC.fab_max:.2f} fab. "
        f"EXTRAS = {EXTRAS}.\n\n"
        f"## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
        f"| Order text checked, personalised fascia DXF/SVG + packing slip written (personalize.py --csv; spirit, "
        f"brand, bar and sponsor names go to NEEDS_REVIEW.csv) | Automated |\n"
        f"| Cut + engrave the 4 parts (walnut, gold mirror acrylic, birch x2) on one order, pack flat with the glue "
        f"sachet, felt dots and placement card | Ponoko (fabricator) |\n"
        f"| Glue sachets, felt dots, kit boxes, printed placement cards | Stocked at / drop-shipped to the fabricator |\n"
        f"| Peel the film, glue the liquid and the tabs | Customer |\n\n"
        f"Still needs Andrew's hands: uploading the order folder to Ponoko and approving NEEDS_REVIEW rows. Remove "
        f"it with a scripted upload once Ponoko API access is set up.\n")
    return prod


if __name__ == "__main__":
    parts, _, info = build()
    m = measures(parts)
    for r in m["rows"]:
        print(f"{r['part']:8} {r['material']:15} {r['sqin']:6.1f} sqin  mat ${r['mat']:.2f}  cut {r['cut_in']:6.1f} in "
              f"${r['cut']:.2f}  eng {r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
    print("fab", round(info["fab"], 2), "budget", round(FSPEC.fab_max, 2), "caps", info["caps"], "k", info["k"])
    print("stroke %.2f gap %.2f web %.2f cut %.1f in eng %.2f sqin" % (m["stroke"], m["gap"], m["web"], m["cut_in"],
                                                                     m["eng_sqin"]))
    for kw in ({}, LONG):
        p, _, i = build(**kw)
        mm = measures(p)
        c10, v, fl = unit_cost(p, 10)
        c1, _, _ = unit_cost(p, 1)
        print(f"[{kw.get('event', 'default')}] ${PRICE}: fab ${v:.2f} eng {mm['eng_sqin']:.2f} k {i['k']} caps "
              f"{i['caps']} batch10 ${c10:.2f} -> {(PRICE - c10) / PRICE * 100:.1f}%  single ${c1:.2f} -> "
              f"{(PRICE - c1) / PRICE * 100:.1f}%  lowest 50% price ${lowest_price(p)}")
    print(stability(parts))
