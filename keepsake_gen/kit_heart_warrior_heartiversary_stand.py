"""Niche kit (batch_65, heart-surgery anniversary / "heartiversary"): Heart Warrior Heartiversary Stand.

Concept: 09_Ideabook/image_queue/out/concept/heart-warrior-heartiversary-stand/main.png (+ in-use.png): a walnut
heart with a raised red acrylic heart glued on, a heartbeat (ECG) line cut right through the red heart so the walnut
shows in the line, standing in a birch block base whose front is engraved "HEART WARRIOR" / "LEO SINCE 2021".

C6 upright-trophy cluster (lead climbing-hold-comp-trophy). upright_trophy_common.py is imported READ-ONLY for the
lettering engine (via its award_plaque_common reuse), the stroke / gap / web measures and the Ponoko cost method
(cost_rows / fab / unit_cost with the $50 order floor). Its build() is NOT used: that layout engraves the text on
the upright and stands it in a laminated slab, while this concept engraves the text on the FRONT FACE of a hollow
block base, the upright is walnut (not birch) and the raised "icon" is two red pieces split by a cut ECG line
(drawn here, not an icons.json SVG). See BUILD_NOTES.md for the change the common module would need.

Parts (all 3 mm sheet, ONE Ponoko order, vendors {"*": "Ponoko"}):
  heart       walnut 3.2, 143 x 131 mm above the base + a 20 mm stem that drops through the deck to the table.
  red_top     red cast acrylic 3, upper half of the 108 x 109 mm red heart (above the ECG line).
  red_bottom  red cast acrylic 3, lower half. The 3 mm ECG channel between them shows the walnut.
  base_front  birch 3, 170 x 44 mm, engraved with the two lines (per order).
  base_back   birch 3, 170 x 44 mm, plain.
  base_end    birch 3, 38 x 44 mm + top tab (x2).
  base_deck   birch 3, 170 x 44 mm, R3 corners: heart slot + 2 end-tab slots.
Bought: wood-glue sachet, 4 felt dots, printed placement card (in the box). Customer glues everything.

World: base centred on the origin, bottom at z = 0, front toward -Y. Upright coords: x right (0 = heart centre),
y up (0 = deck top).
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
import upright_trophy_common as U  # noqa: E402  (read-only reuse)
from builders import T, flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
from upright_trophy_common import min_gap, min_stroke, min_web  # noqa: E402,F401

AP = U.AP
SLUG = "heart-warrior-heartiversary-stand"
TITLE, NAME, YEAR = "HEART WARRIOR", "LEO", "2021"                 # concept text (placeholder name)
LONG = dict(title="BRAVE HEART WARRIOR", name="MAXIMILIAN", year="2021")
PRICE = 67                  # $65 clears 50% only for the default text; long two-line text needs $67

# own material key (another kit's acrylic_red_3 may carry a different render colour)
MR, MH, MB = "acrylic_red_hw_3", "walnut_3", "birch_3"
model.MATERIALS.setdefault(MR, dict(t=3.0, label="Cast acrylic, red 3 mm (Ponoko stock colour)", render="red_photo",
                                    laser=True))
costing.RATES.setdefault(MR, ("Ponoko", 6.0, 0.15, "ESTIMATE (as acrylic_orange_3: COSTING.md coloured cast acrylic "
                                                   "3 mm; Pololu-route cut rate as proxy)",
                              "https://www.ponoko.com/laser-cutting/acrylic"))

# cost spec for U.unit_cost (only price / hw / box are read)
SPEC = U.TrophySpec(SLUG, price=PRICE, hw_cost=0.50, box_cost=1.90)
EXTRAS = (round(SPEC.hw_cost + SPEC.box_cost, 2),
          "wood-glue sachet, 4 felt dots, 200 x 120 x 60 kraft kit box + stiffener + placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

# ------------------------------------------------------------------ dimensions (mm)
tH, tR, tB = T(MH), T(MR), T(MB)
BL, BD = 170.0, 40.0             # base outer length / depth (deck plan)
WALL_H = 41.0                    # front / back / ends height under the deck
BH = WALL_H + tB                 # base height (deck top)
END_IN = 3.0                     # ends inset from the deck ends (slot web to the deck edge)
END_TAB = 14.0
DECK_R = 3.0
HEART_W, HEART_VIS = 143.0, 131.0      # walnut heart width, height above the deck
STEM_W = 20.0
RED_W, RED_H, RED_TIP = 110.0, 102.0, 6.0   # red heart size, tip height above the deck
ECG_W = 3.0                      # cut channel width (walnut shows through)
# ECG centre line, traced from the concept, in the red heart's box (u right 0..1, v up from the red tip 0..1)
ECG = [(-0.05, 0.541), (0.218, 0.541), (0.235, 0.591), (0.261, 0.517), (0.322, 0.647), (0.357, 0.547),
       (0.413, 0.543), (0.455, 0.405), (0.517, 0.772), (0.565, 0.496), (0.587, 0.543), (0.665, 0.543),
       (0.700, 0.621), (0.734, 0.547), (1.05, 0.547)]

# text on the front wall (local x 0..BL, y 0..WALL_H)
CAP1, CAP2, CMIN, LINE_GAP, EDGE = 11.0, 11.0, 10.0, 5.5, 7.0
MAX_TITLE, MAX_NAME = 20, 10
# hospital / institution / brand patterns: never engraved, the order goes to NEEDS_REVIEW
DENY = [r"HOSPITAL", r"MEDICAL", r"MED\b", r"CLINIC", r"HEALTH", r"CENTER", r"CENTRE", r"CHILDREN", r"CHILDRENS",
        r"KIDS\b", r"UNIVERSITY", r"COLLEGE", r"INSTITUTE", r"ACADEMY", r"\bSTATE\b", r"\bU OF\b", r"\bST\b",
        r"\bSAINT\b", r"MEMORIAL", r"MERCY", r"KAISER", r"MAYO", r"CLEVELAND", r"BOSTON", r"STANFORD", r"\bCHOP\b",
        r"\bCHLA\b", r"\bNICU\b", r"\bPICU\b", r"\bCICU\b", r"FOUNDATION", r"HEART CENTER", r"\bRN\b", r"\bMD\b",
        r"AMERICAN HEART", r"\bAHA\b"]
TITLE_CHARS = re.compile(r"^[A-Z0-9 .&+\-/!]+$")
NAME_CHARS = re.compile(r"^[A-Z][A-Z .\-]*$")


# ------------------------------------------------------------------ shapes
def _heart(w, h):
    """Parametric heart, width w, height h, tip at (0, 0). geom.heart's curve with softer cos terms: the cleft is
    ~15% of the height (the concept's hearts), not the classic 24%."""
    n = 360
    g = Polygon([(16 * math.sin(t) ** 3,
                  13 * math.cos(t) - 4 * math.cos(2 * t) - 1.5 * math.cos(3 * t) - 0.7 * math.cos(4 * t))
                 for t in (2 * math.pi * i / n for i in range(n))]).buffer(0)
    x0, y0, x1, y1 = g.bounds
    g = affinity.scale(g, w / (x1 - x0), h / (y1 - y0), origin=(0, 0))
    x0, y0, x1, y1 = g.bounds
    return affinity.translate(g, -(x0 + x1) / 2, -y0)


def _width_at(g, y):
    s = g.intersection(box(-500, y - 0.01, 500, y + 0.01))
    return 0.0 if s.is_empty else s.bounds[2] - s.bounds[0]


def heart_outline():
    """Walnut heart (upright coords): its tip sits below the deck where the heart is STEM_W wide, so the stem
    meets it flush at the deck top; the stem runs down to the table."""
    lo, hi = 0.0, 40.0
    for _ in range(40):                       # tip drop d: width at the deck top (y = 0) == STEM_W
        d = (lo + hi) / 2
        g = affinity.translate(_heart(HEART_W, HEART_VIS + d), 0.0, -d)
        if _width_at(g, 0.0) < STEM_W:
            lo = d
        else:
            hi = d
    g = affinity.translate(_heart(HEART_W, HEART_VIS + hi), 0.0, -hi)
    above = g.intersection(box(-200, 0.0, 200, 400))
    stem = Polygon([(-STEM_W / 2 + 0.8, -BH), (STEM_W / 2 - 0.8, -BH), (STEM_W / 2, -BH + 0.8), (STEM_W / 2, 0.5),
                    (-STEM_W / 2, 0.5), (-STEM_W / 2, -BH + 0.8)])
    return unary_union([above, stem]).buffer(0.4, join_style=1).buffer(-0.4, join_style=1).simplify(0.02), hi


def red_pieces():
    """(red heart, [top, bottom] pieces, ECG channel) in upright coords."""
    red = affinity.translate(_heart(RED_W, RED_H), 0.0, RED_TIP)
    x0, y0 = -RED_W / 2, RED_TIP
    line = LineString([(x0 + u * RED_W, y0 + v * RED_H) for u, v in ECG])
    chan = line.buffer(ECG_W / 2, cap_style=2, join_style=2, mitre_limit=3.0)
    parts = G.polys(red.difference(chan))
    parts = [p.buffer(-1.05, join_style=1).buffer(1.05, join_style=1) for p in parts if p.area > 50]   # 2 mm webs
    parts = [max(G.polys(p), key=lambda q: q.area).simplify(0.02) for p in parts]
    parts.sort(key=lambda p: -p.centroid.y)
    return red, parts, chan


def front_text(title, line2, k=1.0):
    """Two centred lines on the front wall. Raises ValueError -> NEEDS_REVIEW."""
    room = BL - 2 * EDGE
    out, caps = [], {}
    c1 = max(CMIN, round(CAP1 * k / AP.CAP_STEP) * AP.CAP_STEP)
    c2 = max(CMIN, round(CAP2 * k / AP.CAP_STEP) * AP.CAP_STEP)
    fit = {}
    for key, s, c in (("title", title, c1), ("line2", line2, c2)):
        for cap, mode in AP.candidates(c, CMIN, ("wide", "cond")):
            if AP.line_width(s, cap, mode) <= room:
                fit[key] = (cap, mode)
                break
        else:
            raise ValueError(f"'{s}' does not fit the base front ({room:.0f} mm) at >= {CMIN:.0f} mm caps "
                             "-> NEEDS_REVIEW")
    (ca, ma), (cb, mb) = fit["title"], fit["line2"]
    block = ca + LINE_GAP + cb
    top = WALL_H / 2 + block / 2
    b1 = top - ca
    b2 = b1 - LINE_GAP - cb
    out = unary_union([AP.flat_line(title, ca, ma, BL / 2, b1), AP.flat_line(line2, cb, mb, BL / 2, b2)])
    caps = dict(title=(ca, ma), line2=(cb, mb))
    return out, caps


def check_text(title, name, year):
    title, name, year = AP.norm(title), AP.norm(name), AP.norm(year)
    if not title:
        raise ValueError("title is required")
    if not name:
        raise ValueError("name is required")
    if not re.fullmatch(r"(19|20)\d\d", year or ""):
        raise ValueError(f"year '{year}' must be 4 digits (e.g. 2021) -> NEEDS_REVIEW")
    if len(title) > MAX_TITLE or not TITLE_CHARS.match(title):
        raise ValueError(f"title '{title}' is over {MAX_TITLE} characters or has an unsupported character "
                         "-> NEEDS_REVIEW")
    if len(name) > MAX_NAME or not NAME_CHARS.match(name):
        raise ValueError(f"name '{name}' must be a first name (letters, max {MAX_NAME}) -> NEEDS_REVIEW")
    for s in (title, name):
        for pat in DENY:
            if re.search(pat, s):
                raise ValueError(f"'{s}' looks like a hospital / institution / brand name ({pat}): name and "
                                 "generic lines only -> NEEDS_REVIEW")
    return title, name, year


def _walls():
    front = G.rrect(BL, WALL_H, 1.5, 0.0, 0.0, res=8)
    front = front.union(box(0, WALL_H / 2, BL, WALL_H))         # square top corners (the deck sits on them)
    endw = BD - 2 * tB
    end = unary_union([box(0, 0, endw, WALL_H),
                       Polygon([(endw / 2 - END_TAB / 2, WALL_H - 0.5), (endw / 2 + END_TAB / 2, WALL_H - 0.5),
                                (endw / 2 + END_TAB / 2, WALL_H + tB - 0.3 - 0.5),
                                (endw / 2 + END_TAB / 2 - 0.5, WALL_H + tB - 0.3),
                                (endw / 2 - END_TAB / 2 + 0.5, WALL_H + tB - 0.3),
                                (endw / 2 - END_TAB / 2, WALL_H + tB - 0.3 - 0.5)])])
    deck = G.rrect(BL, BD, DECK_R, 0.0, 0.0, res=8)
    sl, sw = STEM_W + 0.6, tH + SLOT_CLEARANCE
    deck = deck.difference(G.rect(sl, sw, BL / 2 - sl / 2, BD / 2 - sw / 2))
    el, ew = END_TAB + 0.6, tB + SLOT_CLEARANCE
    for xc in (END_IN + tB / 2, BL - END_IN - tB / 2):
        deck = deck.difference(G.rect(ew, el, xc - ew / 2, BD / 2 - el / 2))
    return front, end, deck


# ------------------------------------------------------------------ build
def build(title=TITLE, name=NAME, year=YEAR, price=PRICE):
    """Posed parts for one order. Raises ValueError (-> NEEDS_REVIEW)."""
    title, name, year = check_text(title, name, year)
    line2 = f"{name} SINCE {year}"
    hz, drop = heart_outline()
    red, reds, chan = red_pieces()
    if not hz.buffer(-1.5).contains(red):
        raise ValueError("red heart runs off the walnut heart")
    front, end, deck = _walls()
    fab_max = 0.5 * price - (price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - EXTRAS[0]
    for k in (1.0, 0.95, 0.9):
        text, caps = front_text(title, line2, k)
        parts = _assemble(hz, reds, front, end, deck, text)
        v = U.fab(parts)
        if v <= fab_max + 1e-9:
            break
    else:
        raise ValueError(f"parts cost ${v:.2f} > ${fab_max:.2f} budget (50% margin at ${price}) -> NEEDS_REVIEW")
    ms, mg = min_stroke(text), min_gap(text)
    if ms < U.MIN_STROKE - 1e-6 or mg < U.MIN_GAP - 1e-6:
        raise ValueError(f"engraving stroke {ms:.2f} / gap {mg:.2f} mm under 2 / 1.5 mm -> NEEDS_REVIEW")
    info = dict(stroke=ms, gap=mg, caps=caps, fab=v, k=k, drop=drop, line2=line2, stability=stability(parts))
    return parts, [], info


def _assemble(hz, reds, front, end, deck, text):
    hx0, hy0 = hz.bounds[:2]
    parts = [Part("heart", MH, affinity.translate(hz, -hx0, -hy0),
                  poses=[upright(hx0, tH / 2, BH + hy0)],
                  note=f"Walnut 3.2 heart {HEART_W:.0f} x {HEART_VIS:.0f} mm above the base, {STEM_W:.0f} mm stem "
                       "through the deck slot down to the table.")]
    for nm, g in zip(("red_top", "red_bottom"), reds):
        x0, y0 = g.bounds[:2]
        parts.append(Part(nm, MR, affinity.translate(g, -x0, -y0),
                          poses=[upright(x0, -tH / 2, BH + y0)],
                          note=f"Red cast acrylic 3, {'upper' if nm == 'red_top' else 'lower'} half of the red heart "
                               f"(the {ECG_W:.0f} mm heartbeat line between the halves shows the walnut). Glue on "
                               "with the placement card."))
    yf = -BD / 2 + tB
    parts.append(Part("base_front", MB, front, engrave=text, poses=[upright(-BL / 2, yf, 0.0)],
                      note=f"Birch 3 front wall {BL:.0f} x {WALL_H:.0f} mm, two text lines engraved (per order)."))
    parts.append(Part("base_back", MB, front, poses=[upright(-BL / 2, BD / 2, 0.0)],
                      note=f"Birch 3 back wall {BL:.0f} x {WALL_H:.0f} mm (plain)."))
    endw = BD - 2 * tB
    parts.append(Part("base_end", MB, end,
                      poses=[Pose((-BL / 2 + END_IN, -endw / 2, 0.0), (90, 0, 90)),
                             Pose((BL / 2 - END_IN - tB, -endw / 2, 0.0), (90, 0, 90))],
                      note=f"Birch 3 end wall {endw:.0f} x {WALL_H:.0f} mm + {END_TAB:.0f} mm top tab (x2)."))
    parts.append(Part("base_deck", MB, deck, poses=[flat(-BL / 2, -BD / 2, WALL_H)],
                      note=f"Birch 3 deck {BL:.0f} x {BD:.0f} mm, {STEM_W + 0.6:.1f} x {tH + SLOT_CLEARANCE:.2f} mm "
                           f"heart slot, two {END_TAB + 0.6:.1f} x {tB + SLOT_CLEARANCE:.2f} mm end-tab slots."))
    return parts


DENS = {"birch": 680.0, "walnut": 640.0, "acrylic": 1190.0}


def stability(parts):
    """Mass, centre of mass height, tip angles on a flat table (posed bounding-box centres)."""
    tot = mz = my = 0.0
    for p in parts:
        kind = "acrylic" if p.material.startswith("acrylic") else p.material.split("_")[0]
        for po in p.poses:
            m = p.shape.area * p.t * DENS[kind] * 1e-9
            if po.rot == (0, 0, 0) or tuple(po.rot) == (0.0, 0.0, 0.0):
                z = po.loc[2] + p.t / 2
                y = po.loc[1] + p.shape.centroid.y
            elif tuple(po.rot) == (90, 0, 90):
                z = po.loc[2] + p.shape.centroid.y
                y = po.loc[1] + p.shape.centroid.x
            else:
                z = po.loc[2] + p.shape.centroid.y
                y = po.loc[1] - p.t / 2
            tot += m
            mz += m * z
            my += m * y
    zc, yc = mz / tot, my / tot
    return dict(mass_g=round(tot * 1000), cog_z=round(zc, 1), cog_y=round(yc, 2),
                tip_front=round(math.degrees(math.atan2(BD / 2 + yc, zc)), 1),
                tip_back=round(math.degrees(math.atan2(BD / 2 - yc, zc)), 1))


def unit_cost(parts, n, price=PRICE):
    sp = U.TrophySpec(SLUG, price=price, hw_cost=SPEC.hw_cost, box_cost=SPEC.box_cost)
    return U.unit_cost(sp, parts, n, price)


def lowest_price(parts, ceiling=81):
    for p in range(40, ceiling + 1):
        c10, _, _ = unit_cost(parts, 10, p)
        if (p - c10) / p >= 0.5:
            return p
    return None


def measures(parts):
    fr = next(p for p in parts if p.name == "base_front")
    return dict(stroke=min_stroke(fr.engrave), gap=min_gap(fr.engrave),
                web=min(min_web(p.shape) for p in parts))


# ------------------------------------------------------------------ product
@product
def heart_warrior_heartiversary_stand():
    parts, comps, info = build()
    m = measures(parts)
    assert m["stroke"] >= U.MIN_STROKE, f"engraved stroke {m['stroke']:.2f} mm < 2 mm"
    assert m["gap"] >= U.MIN_GAP, f"inner gap {m['gap']:.2f} mm < 1.5 mm"
    assert m["web"] >= U.MIN_WEB, f"web {m['web']:.2f} mm < 2 mm"
    st, caps = info["stability"], info["caps"]
    H = BH + HEART_VIS
    prod = Product(
        SLUG, "Heart Warrior Heartiversary Stand", PRICE, "keepsake",
        f"Heart-surgery anniversary keepsake, {BL:.0f} x {BD:.0f} x {H:.0f} mm tall ({BL / 25.4:.1f} x "
        f"{BD / 25.4:.1f} x {H / 25.4:.1f} in): a walnut heart with a raised red acrylic heart, a heartbeat line cut "
        f"through the red so the walnut shows, standing in a birch block base engraved \"{TITLE}\" / "
        f"\"{info['line2']}\".",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt dots (under the base)",
                  "Printed placement card (generic) showing the red heart halves on the walnut heart, full size"],
        assembly=[
            "Base: stand the two end walls on the table and drop the deck onto their top tabs (the heart slot runs "
            "left-right in the middle). Dry-fit the front wall (engraved side out) and the back wall against the "
            "deck edges and the end walls, flush at the top. Take it apart.",
            "Glue the end-wall tabs into the deck, then run a thin bead of glue along the deck's front and back edges "
            "and the end walls' front and back edges, press the front and back walls on (flush at the top and the "
            "table), and hold them 2 minutes. Wipe off any squeeze-out with a damp cloth. Leave 30 minutes.",
            "Heart: lay the walnut heart flat on the placement card. Glue the lower red half on, then the upper red "
            "half, keeping the 3 mm heartbeat gap even (the card shows it). Use a thin film of glue kept 3 mm in "
            "from the edges; wipe off any squeeze-out at once. Leave it flat for 1 hour.",
            "Slide the heart's stem down through the deck slot (red side to the engraved front) until it stands on "
            "the table. A drop of glue in the slot makes it permanent.",
            "Stick the 4 felt dots under the base corners. Indoor use only.",
        ],
        sample_text=f"{TITLE} / {info['line2']}",
        personalization=f"Top line (default HEART WARRIOR, max {MAX_TITLE} characters, e.g. HEART HERO, BRAVE HEART) "
                        f"and the child's first name + surgery year (\"NAME SINCE 2021\", name max {MAX_NAME} letters), "
                        f"engraved in bold capitals on the base front, {CAP1:.1f} mm caps, condensed / shrinking to "
                        f"{CMIN:.0f} mm if needed. Names and generic lines only: hospital, clinic or brand names go "
                        f"to review, never to production.",
    )
    prod._hw_cost = SPEC.hw_cost
    c10, v, fl = unit_cost(parts, 10)
    c1, _, _ = unit_cost(parts, 1)
    rows = U.cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    cut = sum(r["cut_in"] for r in rows)
    lp, _, linfo = build(**LONG)
    cl10, vl, _ = unit_cost(lp, 10)
    leng = sum(r["eng_sqin"] for r in U.cost_rows(lp))
    lo = lowest_price(parts)
    lol = lowest_price(lp)
    prod.process_notes = (
        f"Niche list batch_65: heart-surgery anniversary (heartiversary). Plan price $65, set to ${PRICE} (ceiling $81): $65 clears 50% for the default text only. "
        f"Price is an estimate.\n\n"
        f"Walnut 3.2 heart {HEART_W:.0f} x {HEART_VIS:.0f} mm above the deck, {STEM_W:.0f} mm stem to the table; red "
        f"cast acrylic heart {RED_W:.0f} x {RED_H:.0f} mm in two halves split by a {ECG_W:.0f} mm heartbeat channel "
        f"(traced from the concept); hollow birch 3 block base {BL:.0f} x {BD:.0f} x {BH:.0f} mm (front, back, 2 "
        f"ends, deck). Engraving Outfit SemiBold capitals (OFL): title {caps['title'][0]} mm {caps['title'][1]}, "
        f"line 2 {caps['line2'][0]} mm {caps['line2'][1]}. Narrowest stroke {m['stroke']:.2f} mm, narrowest inner "
        f"gap {m['gap']:.2f} mm, narrowest cut web {m['web']:.2f} mm. Billed engraving {eng:.2f} sq in; total cut "
        f"{cut:.0f} in.\n\n"
        f"Vendor split: everything on ONE Ponoko order (walnut and red acrylic are Ponoko-only; the birch goes on "
        f"the same order to avoid a second vendor minimum).\n\n"
        f"Stability: {st['mass_g']} g, centre of mass {st['cog_z']} mm up; tips only past {st['tip_front']} deg "
        f"forward / {st['tip_back']} deg back.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%** (floor "
        f"{'binding' if fl else 'not binding'}); single unit ${c1:.2f}. Long ({LONG['title']} / {linfo['line2']}): "
        f"fab ${vl:.2f}, engraving {leng:.2f} sq in, batch 10 ${cl10:.2f}, {(PRICE - cl10) / PRICE * 100:.1f}%. "
        f"Lowest whole-dollar price clearing 50% at batch 10: ${lo} (default), ${lol} (long). EXTRAS = {EXTRAS}.\n\n"
        f"## Fulfilment / touch points\n\n"
        f"- Fabricator (Ponoko, one order): cuts all 8 pieces (walnut heart, 2 red acrylic halves, birch front / back "
        f"/ 2 ends / deck), engraves the per-order front wall from personalize.py's DXF, packs flat.\n"
        f"- Hardware / box supplier: glue sachet, felt dots, kraft kit box and the generic printed placement card "
        f"(same card for every order), shipped to the fabricator or a pack-out service.\n"
        f"- Customer: glues the base box, glues the two red halves on the heart (placement card), slides the heart "
        f"into the deck slot.\n"
        f"- Andrew: none per order. Orders run through personalize.py --csv; hospital / clinic / brand names and "
        f"text that does not fit go to NEEDS_REVIEW.csv (Andrew answers the customer). Remaining touch: getting "
        f"the box + card to Ponoko's pack-out (or a kitting service) - ask Ponoko to stock them.\n")
    return prod
