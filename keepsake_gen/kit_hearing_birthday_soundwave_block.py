"""Niche kit (2027-01, batch_65, hearing birthday / "hearing-iversary"): hearing birthday soundwave block.

Marks the day a child or adult first heard with a cochlear implant or hearing aids. Proposed C6 upright-trophy
cluster (lead climbing-hold-comp-trophy). Reuses upright_trophy_common.py READ-ONLY by import: its text engine
(board_text with a TrophySpec / TLine, i.e. award_plaque_common's Outfit SemiBold lettering, >= 2 mm strokes,
>= 1.5 mm gaps, caps >= 10 mm), its measuring functions and its Ponoko cost method (cost_rows / fab / unit_cost with
the $50 order floor). Its build() does not fit this kit (it engraves the text on the upright and makes a flat slotted
base); here the text is on a vertical birch fascia in front of the upright, so the parts are drawn in this module.

Concept: 09_Ideabook/image_queue/out/concept/hearing-birthday-soundwave-block/main.png (+ in-use.png): a walnut
upright whose top edge is cut into rounded soundwave bars with slits between them, a raised gold mirror acrylic
soundwave (bars joined by a centre spine) across its face, standing in a birch base whose front is engraved
"HEARING BIRTHDAY" / "AVA" / "FEB 14 2026".

Parts (4 laser parts, 3 materials, ONE Ponoko order, vendors {"*": "Ponoko"}):
  upright  walnut 3.2, 180 x 140 mm above the deck (body 107 mm + 18 rounded bars up to 33 mm with 2.2 mm slits),
           one centred 50 x 2.7 mm tab into the deck.
  wave     gold mirror acrylic 3, 142 x 50 mm soundwave: 16 round-ended bars (6 mm wide, 3.4 mm apart) on a 3.2 mm
           spine. Glued on the upright face (placement card).
  fascia   birch 3, 190 x 52 mm above the deck, R3 top corners, one centred 50 x 2.7 mm tab. Text engraved
           (per order).
  deck     birch 3, 190 x 50 mm, R6 corners, 2 through-slots (upright, fascia 4 mm behind the front edge).
Bought: wood-glue sachet, 4 felt dots. Customer glues the tabs into the deck and the wave on the upright.
Overall 190 x 50 x 143 mm.

Costing: costing.py Pololu-route rates as the Ponoko proxy (walnut_3 $8/sqft, acrylic_gold_3 $9/sqft, birch_3
$3/sqft, $0.15/in cut, $1/sq in engraving), Ponoko $50 order floor.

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
import upright_trophy_common as U  # noqa: E402  (read-only reuse)
from builders import T, flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Product  # noqa: E402
from products import product  # noqa: E402
from upright_trophy_common import TLine, TrophySpec, min_gap, min_stroke, min_web  # noqa: E402,F401

SLUG = "hearing-birthday-soundwave-block"
TITLE, NAME, DATE = "HEARING BIRTHDAY", "AVA", "FEB 14 2026"          # concept text, exactly
LONG = dict(title="HEARING ANNIVERSARY", name="CHRISTOPHERS", date="DEC 30 2026")   # longest allowed
PRICE = 78      # plan $72 clears 50% only for the 3-letter default; $78 clears every allowed text (see notes)

# ------------------------------------------------------------------ dimensions (mm)
UM, FM, DM, WM = "walnut_3", "birch_3", "birch_3", "acrylic_gold_3"
DECK_L, DECK_D, DECK_R = 190.0, 50.0, 6.0
UW, HB = 180.0, 107.0                    # upright width, body height above the deck top
BAR_N, BAR_SLIT = 18, 2.2                # skyline bars along the upright's top edge
BAR_H = [10, 17, 24, 15, 21, 29, 16, 33, 22, 12, 27, 31, 18, 11, 24, 16, 21, 13]
FW, FH, F_R = 190.0, 52.0, 3.0           # fascia, height above the deck top
TAB_D = T(DM) - 0.3                      # tabs stop 0.3 mm short of the table
UP_TAB_W, UP_TAB_X = 50.0, 0.0           # upright tab: one centred tab
F_TAB_W, F_TAB_X = 50.0, 0.0
UP_Y = 4.0                               # upright back face (world y)
F_LIP = 4.0                              # deck lip in front of the fascia (and the web in front of its slot)
F_Y = -DECK_D / 2 + F_LIP + T(FM)        # fascia back face (world y)
WAVE_W, WAVE_CZ = 150.0, 81.0            # wave width, centre height above the deck top
WAVE_BW, WAVE_GAP, WAVE_SPINE = 6.0, 3.4, 3.2
WAVE_H = [7, 15, 26, 16, 33, 22, 40, 28, 50, 34, 20, 42, 26, 31, 12, 7]

HW_COST, BOX_COST = 0.50, 2.20           # glue sachet 0.30 + 4 felt dots 0.20; 230x80x160 kraft box etc (ESTIMATES)
EXTRAS = (round(HW_COST + BOX_COST, 2), "wood-glue sachet, 4 felt dots, 230 x 80 x 160 kraft kit box + stiffener + "
          "printed placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

# text: the fascia as a TrophySpec "rect" board (U.board_text lays out and fits the lines)
FSPEC = TrophySpec(
    SLUG, W=FW, H=FH, outline="rect", corner_r=0.0,
    lines=[TLine("title", 10.0, 10.0, base=FH - 3.5 - 10.0, modes=("wide", "cond"), max_chars=22),
           TLine("name", 15.0, 10.0, gap=4.5, modes=("wide", "cond"), max_chars=12),
           TLine("date", 11.0, 10.0, gap=4.5, modes=("wide", "cond"), max_chars=11)],
    EDGE=3.0, CLEAR=0.0, LINE_CLEAR=3.0, MU=FM, price=PRICE, hw_cost=HW_COST, box_cost=BOX_COST)

# Text rule: a person's name + generic lines only. Hearing-device makers / product lines and clinic or hospital names
# go to NEEDS_REVIEW (never production). Simple pattern list, checked on every engraved field.
DENY = ["COCHLEAR", "NUCLEUS", "KANSO", "OSIA", "BAHA", "ADVANCED BIONICS", "NAIDA", "HIRES", "MED-EL", "MED EL",
        "MEDEL", "SYNCHRONY", "SONNET", "RONDO", "OTICON", "PONTO", "PHONAK", "SONOVA", "SIGNIA", "SIEMENS",
        "RESOUND", "GN HEARING", "WIDEX", "STARKEY", "UNITRON", "BERNAFON", "REXTON", "BELTONE", "AUDIBEL",
        "MIRACLE EAR", "MIRACLE-EAR", "HEARUSA", "AMPLIFON", "COSTCO", "EARGO", "LEXIE", "JABRA", "BOSE", "SONY",
        "APPLE", "AIRPODS", "SAMSUNG", "OTOFONIX", "ORTICON",
        "CLINIC", "HOSPITAL", "AUDIOLOGY", "AUDIOLOGIST", "MEDICAL", "HEALTH", "CENTER", "CENTRE", "INSTITUTE",
        "UNIVERSITY", "COLLEGE", "ACADEMY", "CHILDRENS", "CHILDREN'S", "MAYO", "KAISER", "ENT ", " ENT", "DR ",
        "DR.", "DOCTOR", "SURGEON", "U OF ", "STATE"]


# Generic title lines only (also the personalization.json pattern) and a "MON D(D) YYYY" date, as the concept.
TITLE_RE = r"(?:HEARING BIRTHDAY|HEARING ANNIVERSARY|HEARIVERSARY|ACTIVATION DAY|FIRST SOUNDS)"
DATE_RE = r"(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC) (?:[1-9]|[12][0-9]|3[01]) (?:19|20)[0-9]{2}"


def deny_hits(*texts):
    out = []
    for t in texts:
        s = " " + U.norm(t) + " "
        for w in DENY:
            if w.strip() and re.search(r"(?<![A-Z])" + re.escape(w.strip()) + r"(?![A-Z])", s):
                out.append(w.strip())
    return sorted(set(out))


# ------------------------------------------------------------------ shapes (part coordinates, y = 0 at tab bottom)
def _tabs(xc_list, w, top=0.5):
    c = 0.8
    out = []
    for xc in xc_list:
        x0 = xc - w / 2
        out.append(Polygon([(x0 + c, 0), (x0 + w - c, 0), (x0 + w, c), (x0 + w, TAB_D + top), (x0, TAB_D + top),
                            (x0, c)]))
    return out


def upright_shape():
    pitch = UW / BAR_N
    bw, r = pitch - BAR_SLIT, (pitch - BAR_SLIT) / 2
    y0 = TAB_D
    g = [box(0, y0, UW, y0 + HB)]
    for i, h in enumerate(BAR_H):
        x = i * pitch + BAR_SLIT / 2
        top = y0 + HB + h
        g.append(box(x, y0, x + bw, top - r))
        g.append(Point(x + r, top - r).buffer(r, quad_segs=12))
    g += _tabs([UW / 2], UP_TAB_W)
    return unary_union(g).buffer(0).simplify(0.02)


def wave_shape():
    n = len(WAVE_H)
    pitch = WAVE_BW + WAVE_GAP
    span = (n - 1) * pitch
    x0 = (WAVE_W - span) / 2
    cy = max(WAVE_H) / 2
    r = WAVE_BW / 2
    g = [LineString([(x0 - 6.0 + WAVE_SPINE / 2, cy), (x0 + span + 6.0 - WAVE_SPINE / 2, cy)])
         .buffer(WAVE_SPINE / 2, quad_segs=10)]
    for i, h in enumerate(WAVE_H):
        x = x0 + i * pitch
        hh = max(h / 2 - r, 0.01)
        g.append(LineString([(x, cy - hh), (x, cy + hh)]).buffer(r, quad_segs=10))
    g.append(Point(x0 - 6.0 - 1.0, cy).buffer(2.6, quad_segs=10))       # round end nubs (concept)
    g.append(Point(x0 + span + 6.0 + 1.0, cy).buffer(2.6, quad_segs=10))
    w = unary_union(g).buffer(0)
    minx, miny = w.bounds[:2]
    return affinity.translate(w, -minx, -miny).simplify(0.02)


def fascia_shape():
    body = G.rrect(FW, FH + 2.0, F_R, 0, TAB_D - 2.0, res=12).intersection(box(-1, TAB_D, FW + 1, TAB_D + FH + 1))
    return unary_union([body] + _tabs([FW / 2], F_TAB_W)).buffer(0).simplify(0.02)


def deck_shape():
    g = G.rrect(DECK_L, DECK_D, DECK_R, 0, 0, res=16)
    cx, cy = DECK_L / 2, DECK_D / 2
    slots = []
    tu, tf = T(UM) + SLOT_CLEARANCE, T(FM) + SLOT_CLEARANCE
    for dx in (0.0,):          # upright slot (back face at world y = UP_Y)
        slots.append(G.rect(UP_TAB_W + 0.6, tu, cx + dx - (UP_TAB_W + 0.6) / 2, cy + UP_Y - T(UM) - SLOT_CLEARANCE / 2))
    for dx in (0.0,):          # fascia slot
        slots.append(G.rect(F_TAB_W + 0.6, tf, cx + dx - (F_TAB_W + 0.6) / 2, cy + F_Y - T(FM) - SLOT_CLEARANCE / 2))
    return g.difference(unary_union(slots)).simplify(0.02)


# ------------------------------------------------------------------ text
def fascia_text(title, name, date, k=1.0):
    if not re.fullmatch(TITLE_RE, U.norm(title)):
        raise ValueError(f"title '{title}' is not one of the generic title lines -> NEEDS_REVIEW")
    if not re.fullmatch(DATE_RE, U.norm(date)):
        raise ValueError(f"date '{date}' is not MON D YYYY (e.g. FEB 14 2026) -> NEEDS_REVIEW")
    hits = deny_hits(title, name, date)
    if hits:
        raise ValueError(f"brand / clinic / institution words ({', '.join(hits)}): name + generic lines only "
                         f"-> NEEDS_REVIEW")
    txt, caps = U.board_text(FSPEC, dict(title=title, name=name, date=date), Polygon(), k)
    return affinity.translate(txt, 0.0, TAB_D), caps


# ------------------------------------------------------------------ build
def build(title=TITLE, name=NAME, date=DATE):
    """Posed parts for one order. Raises ValueError -> NEEDS_REVIEW (deny-list word, a line that does not fit at
    10 mm caps, stroke / gap under the rule, or parts over the 50% margin budget at the kit price)."""
    for k in U.BUDGET_STEPS:        # budget fit: all caps x k (never under 10 mm) until the parts fit the budget
        parts, caps, eng = _assemble(title, name, date, k)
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


def _assemble(title, name, date, k):
    eng, caps = fascia_text(title, name, date, k)
    dt = T(DM)
    z_tab = dt - TAB_D
    wave = wave_shape()
    ww, wh = wave.bounds[2], wave.bounds[3]
    parts = [
        Part("fascia", FM, fascia_shape(), engrave=eng,
             poses=[upright(-FW / 2, F_Y, z_tab)],
             note=f"Birch 3 front, {FW:.0f} x {FH:.0f} mm above the deck, one centred {F_TAB_W:.0f} x {TAB_D:.1f} mm tab. "
                  "Text engraved (per order)."),
        Part("upright", UM, upright_shape(),
             poses=[upright(-UW / 2, UP_Y, z_tab)],
             note=f"Walnut 3.2 upright, {UW:.0f} mm wide, body {HB:.0f} mm + soundwave bars up to {max(BAR_H)} mm, "
                  f"one centred {UP_TAB_W:.0f} x {TAB_D:.1f} mm tab."),
        Part("wave", WM, wave,
             poses=[upright(-ww / 2, UP_Y - T(UM), dt + WAVE_CZ - wh / 2)],
             note=f"Gold mirror acrylic 3 soundwave {ww:.0f} x {wh:.0f} mm, glued on the upright face "
                  "(placement card)."),
        Part("deck", DM, deck_shape(), poses=[flat(-DECK_L / 2, -DECK_D / 2, 0.0)],
             note=f"Birch 3 deck {DECK_L:.0f} x {DECK_D:.0f} mm, R{DECK_R:.0f}, 2 through-slots."
                  f" Fascia slot {F_LIP:.0f} mm behind the front edge."),
    ]
    return parts, caps, eng


def unit_cost(parts, n, price=PRICE):
    return U.unit_cost(FSPEC, parts, n, price)


def lowest_price(parts, n=10, lo=40, hi=120):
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
                eng_sqin=sum(r["eng_sqin"] for r in rows), cut_in=sum(r["cut_in"] for r in rows),
                rows=rows)


@product
def hearing_birthday_soundwave_block():
    parts, comps, info = build()
    m = measures(parts)
    assert m["stroke"] >= U.MIN_STROKE, f"engraved stroke {m['stroke']:.2f} mm < 2 mm"
    assert m["gap"] >= U.MIN_GAP, f"inner gap {m['gap']:.2f} mm < 1.5 mm"
    assert m["web"] >= U.MIN_WEB, f"web {m['web']:.2f} mm < 2 mm"
    st = stability(parts)
    caps = info["caps"]
    tall = T(DM) + HB + max(BAR_H)
    prod = Product(
        SLUG, "Hearing Birthday Soundwave Block", PRICE, "keepsake",
        f"Hearing birthday keepsake, {DECK_L:.0f} x {DECK_D:.0f} x {tall:.0f} mm tall ({DECK_L / 25.4:.1f} x "
        f"{DECK_D / 25.4:.1f} x {tall / 25.4:.1f} in): a walnut upright with soundwave bars cut along its top edge "
        f"and a raised gold mirror acrylic soundwave across its face, standing in a birch base whose front is "
        f"engraved \"{TITLE}\" / \"{NAME}\" / \"{DATE}\". Marks the day someone first heard with a cochlear implant "
        f"or hearing aids.",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt dots (under the deck)",
                  "Printed placement card (generic) showing the soundwave position full size"],
        assembly=[
            "Dry-fit: push the walnut upright's tab into the back slot of the birch deck and the engraved "
            "birch front's tab into the front slot. Both stand square with their shoulders on the deck. "
            "Take them out again.",
            "Run a thin bead of glue along the tabs, push them back into their slots and wipe off any squeeze-out "
            "with a damp cloth. Check both stand square; leave 30 minutes.",
            "Peel the film off the gold soundwave. Lay the placement card against the upright's face (its bottom "
            "edge on the deck) and glue the soundwave in the marked spot with small dots of glue kept 2 mm in from "
            "the edges. Wipe off any squeeze-out at once; leave it 1 hour.",
            "Stick the 4 felt dots under the deck corners. Indoor use only.",
        ],
        sample_text=f"{TITLE} / {NAME} / {DATE}",
        personalization=f"Title line (default HEARING BIRTHDAY; generic words only), the name, and the date, engraved "
                        f"in bold capitals on the birch front: title {FSPEC.lines[0].cap:.0f} mm, name "
                        f"{FSPEC.lines[1].cap:.0f} mm, date {FSPEC.lines[2].cap:.0f} mm, each condensing / shrinking "
                        f"to 10 mm. Device brand names and clinic / hospital names are not engraved (order goes to "
                        f"review).",
    )
    prod._hw_cost = HW_COST
    c10, v, fl = unit_cost(parts, 10)
    c1, _, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    ml = measures(lp)
    cl10, vl, _ = unit_cost(lp, 10)
    wave = next(p for p in parts if p.name == "wave")
    prod.process_notes = (
        f"Niche list batch_65: hearing birthday (cochlear implant / hearing aid activation day). Proposed C6 upright "
        f"trophy cluster; reuses upright_trophy_common.py (text engine, measures, Ponoko cost) read-only. Price "
        f"${PRICE} (plan $72, research 56.6%, ceiling $90; $72 clears 50% only for the 3-letter default, $78 "
        f"for every allowed text). Price is an estimate.\n\n"
        f"Walnut 3.2 upright {UW:.0f} x {HB + max(BAR_H):.0f} mm above the deck with {BAR_N} rounded soundwave bars "
        f"({BAR_SLIT} mm slits); gold mirror acrylic soundwave {wave.shape.bounds[2]:.0f} x "
        f"{wave.shape.bounds[3]:.0f} mm ({len(WAVE_H)} bars on a {WAVE_SPINE:.0f} mm spine), procedural (a soundwave "
        f"is bar data, no traced art needed); birch 3 front {FW:.0f} x {FH:.0f} mm and deck {DECK_L:.0f} x "
        f"{DECK_D:.0f} mm. Engraving Outfit SemiBold capitals (OFL): title {caps['title'][0]} mm {caps['title'][1]}, "
        f"name {caps['name'][0]} mm {caps['name'][1]}, date {caps['date'][0]} mm {caps['date'][1]}. Narrowest stroke "
        f"{m['stroke']:.2f} mm, narrowest inner gap {m['gap']:.2f} mm, narrowest cut web {m['web']:.2f} mm. Billed "
        f"engraving {m['eng_sqin']:.2f} sq in; cut length {m['cut_in']:.0f} in.\n\n"
        f"Vendor split: everything on ONE Ponoko order (walnut and gold mirror acrylic are Ponoko-only; the two birch "
        f"parts go on the same order rather than adding a Pololu minimum).\n\n"
        f"Stability: {st['mass_g']} g, centre of mass {st['cog_z']} mm up, {st['cog_y']} mm from the deck centre; "
        f"tips only past {st['tip_front']} deg forward / {st['tip_back']} deg back.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%** (floor "
        f"{'binding' if fl else 'not binding'}); single unit ${c1:.2f}. Long text ({LONG['name']} / {LONG['date']}): "
        f"fab ${vl:.2f}, engraving {ml['eng_sqin']:.2f} sq in, batch 10 ${cl10:.2f}, "
        f"{(PRICE - cl10) / PRICE * 100:.1f}%. build() refuses orders over ${FSPEC.fab_max:.2f} fab. "
        f"EXTRAS = {EXTRAS}.\n\n"
        f"## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
        f"| Order text checked, personalised fascia DXF/SVG + packing slip written (personalize.py --csv; brand / "
        f"clinic names and bad dates go to NEEDS_REVIEW.csv) | Automated |\n"
        f"| Cut + engrave the 4 parts (walnut, gold mirror acrylic, birch x2) on one order, pack flat with the glue "
        f"sachet, felt dots and placement card | Ponoko (fabricator) |\n"
        f"| Glue sachets, felt dots, kit boxes, printed placement cards | Stocked at / drop-shipped to the fabricator |\n"
        f"| Peel the film, glue the tabs and the soundwave | Customer |\n\n"
        f"Still needs Andrew's hands: uploading the order folder to Ponoko and approving NEEDS_REVIEW rows. Remove "
        f"it with a scripted upload once Ponoko API access is set up.\n")
    return prod


if __name__ == "__main__":
    parts, _, info = build()
    m = measures(parts)
    for r in m["rows"]:
        print(f"{r['part']:8} {r['material']:15} {r['sqin']:6.1f} sqin  mat ${r['mat']:.2f}  cut {r['cut_in']:6.1f} in "
              f"${r['cut']:.2f}  eng {r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
    print("fab", round(info["fab"], 2), "budget", round(FSPEC.fab_max, 2), "caps", info["caps"])
    print("stroke %.2f gap %.2f web %.2f cut %.1f in eng %.2f sqin" % (m["stroke"], m["gap"], m["web"], m["cut_in"],
                                                                     m["eng_sqin"]))
    for kw in ({}, LONG):
        p, _, i = build(**kw)
        for price in (PRICE,):
            c10, v, fl = unit_cost(p, 10, price)
            c1, _, _ = unit_cost(p, 1, price)
            print(f"[{kw.get('name', 'default')}] ${price}: fab ${v:.2f} batch10 ${c10:.2f} -> "
                  f"{(price - c10) / price * 100:.1f}%  single ${c1:.2f} -> {(price - c1) / price * 100:.1f}%  "
                  f"lowest 50% price ${lowest_price(p)}")
    print(stability(parts))
