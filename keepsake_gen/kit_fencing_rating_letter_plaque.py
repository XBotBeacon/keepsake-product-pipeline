"""Niche kit (2027-03, fencing): fencing rating letter plaque (MODEL_QUEUE row 88, build_priority_70 rank 6).

Concept: 09_Ideabook/image_queue/out/concept/fencing-rating-letter-plaque/main.png: a plain walnut wall plaque with one
large raised gold mirror acrylic rating letter (the example is C) and, engraved below it in bold capitals, the
fencer's name, the weapon and the rating year (MAYA CHEN / EPEE / RATED 2026).

The letter is the customer's rating: A, B, C, D, E or U. It is the glyph of Outfit Bold (OFL, bundled in fonts/),
a generic geometric sans: no federation logo, mark or wording. All six letters are built and costed; the dearest
(longest cut) is the cost case. Weapon: FOIL, EPEE or SABRE. The accented EPEE (with acute accents) is NOT offered:
at the weapon line's 15 mm cap height the acute accent sits only ~1.3 mm above the E (rule 1.5 mm; measured in
accent_report()), so plain EPEE is engraved.

Parts (2 laser parts, 2 materials, 1 vendor: Ponoko, one order):
  back    walnut 3.2, 180 x 240, R4 corners. Name / weapon / RATED year engraved below the letter.         (Ponoko)
  letter  gold mirror acrylic 3 (acrylic_gold_3), the rating letter, 105 mm caps (A..U, 72-104 mm wide).   (Ponoko)
Bought: glue sachet, 4 felt dots, self-adhesive sawtooth hanger, printed placement card.
Hanging: a self-adhesive sawtooth hanger centred on the back 25 mm below the top edge (a keyhole would cut through a
single 3.2 mm board). Felt dots let it lean on a shelf like the concept.

Lettering engine (glyph / run / flat_line / fit) is copied from award_plaque_common.py (not imported: another kit
is being edited there); min_gap / min_stroke / min_web come from kit_drive_safe_keychain.py.

World: back centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math
import os
import sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from kit_drive_safe_keychain import min_gap, min_stroke, min_web  # noqa: E402,F401  (personalize hooks use these)
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "fencing-rating-letter-plaque"
LETTER, NAME, WEAPON, YEAR = "C", "Maya Chen", "EPEE", "2026"       # concept text
LETTERS = ("A", "B", "C", "D", "E", "U")
WEAPONS = ("FOIL", "EPEE", "SABRE")
LONG = dict(letter="A", name="Alexandra Okonkwo", weapon="SABRE", year="2027")
PRICE = 69
MEDIAN, CEILING = 59.0, 89.0

MB, ML = "walnut_3", "acrylic_gold_3"      # both have costing.py rates (Pololu-route proxy for Ponoko)
tb, tl = T(MB), T(ML)

# ------------------------------------------------------------------ fonts
G.FONTS.setdefault("clean_xbold", os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))   # runtime key, OFL
LETTER_FONT = "clean_xbold"
FONT = "clean_bold"                 # Outfit SemiBold, the award_plaque_common lettering

# ------------------------------------------------------------------ dimensions (mm)
BW, BH, BR = 180.0, 240.0, 4.0
L_CAP = 105.0                       # letter cap height
L_BOT = 112.0                       # letter baseline (cap glyphs sit on it; C / U overshoot ~1.5 mm each way)
EDGE = 9.0                          # engraving keeps this far inside the board edge
CLEAR = 6.0                         # engraving keeps this far from the letter
HANGER_DROP = 25.0

MIN_STROKE, MIN_GAP, MIN_WEB = 2.0, 1.5, 2.0
STROKE_TARGET = 2.03
BOLDS = tuple(round(0.05 * i, 2) for i in range(0, 13))
GAP = 1.7
WORD = 0.28
RIGHT_OPEN, LEFT_OPEN = set("TFPLYVWAKX7'"), set("TYVWAJX'")
COND_SX = 0.8
SX_FIX = {"A": 1.0, "M": 0.88, "W": 0.88, "8": 0.88, "&": 1.0, "4": 1.1}
CAP_STEP = 0.25

# lines: key, nominal cap, min cap, baseline at nominal cap, max width, fit modes
LINES = [("name", 18.0, 10.0, 79.0, BW - 2 * EDGE, ("wide", "cond")),
         ("weapon", 15.0, 15.0, 53.0, BW - 2 * EDGE, ("wide",)),
         ("year", 15.0, 15.0, 27.0, BW - 2 * EDGE, ("wide",))]

HW_COST = 0.65      # ESTIMATE: glue sachet 0.30, 4 felt dots 0.20, sawtooth hanger 0.15
BOX = 2.05          # ESTIMATE: 260 x 200 flat kraft mailer + stiffener 1.75, printed placement card 0.30
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 260 x 200 flat mailer + "
          "placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0


# ------------------------------------------------------------------ lettering (copied from award_plaque_common.py)
def norm(s):
    return " ".join((s or "").upper().split())


def glyph_sx(ch, mode):
    if mode == "cond":
        return SX_FIX.get(ch, COND_SX)
    return max(1.0, SX_FIX.get(ch, 1.0))


@lru_cache(maxsize=None)
def glyph(ch, cap, mode):
    sc = cap / G._cap_height(FONT)
    g, adv = G._glyph_geom(FONT, ch)
    sx = glyph_sx(ch, mode)
    if g.is_empty:
        return g, adv * sc * sx
    g = affinity.scale(g, sc * sx, sc, origin=(0, 0))
    for b in BOLDS:
        gb = g.buffer(b, join_style=1) if b else g
        if min_stroke(gb) >= STROKE_TARGET:
            return gb, adv * sc * sx
    raise ValueError(f"glyph {ch!r} stays under {MIN_STROKE} mm strokes at {cap} mm caps")


def run(s, cap, mode, track=GAP):
    out, right, prev, pend = [], None, None, 0.0
    for ch in s:
        if ch == " ":
            pend += WORD * cap
            continue
        g, _ = glyph(ch, round(cap, 3), mode)
        if g.is_empty:
            continue
        gx0, _, gx1, _ = g.bounds
        if right is None:
            pos = -gx0
        else:
            pos = right + track + pend - gx0
            if not pend and prev[0] in RIGHT_OPEN and ch in LEFT_OPEN:
                lo, hi = pos - 0.25 * cap, pos
                if prev[1].distance(affinity.translate(g, lo, 0.0)) >= track:
                    pos = lo
                else:
                    for _ in range(14):
                        m = (lo + hi) / 2
                        if prev[1].distance(affinity.translate(g, m, 0.0)) >= track:
                            hi = m
                        else:
                            lo = m
                    pos = hi
        gg = affinity.translate(g, pos, 0.0)
        out.append((ch, gg, pos + (gx0 + gx1) / 2))
        right = max(right if right is not None else -1e9, pos + gx1)
        prev, pend = (ch, gg), 0.0
    return out, (right or 0.0)


def line_width(s, cap, mode):
    return run(s, cap, mode)[1]


def flat_line(s, cap, mode, cx, base):
    pieces, w = run(s, cap, mode)
    return affinity.translate(unary_union([g for _, g, _ in pieces]), cx - w / 2, base)


def candidates(cap, cmin, modes):
    out = [(cap, m) for m in modes]
    c = cap - CAP_STEP
    while c >= cmin - 1e-6:
        out.append((round(c, 2), modes[-1]))
        c -= CAP_STEP
    return out


def fit_line(key, s, cap, cmin, width, modes):
    for c, m in candidates(cap, cmin, modes):
        if line_width(s, c, m) <= width + 1e-6:
            return c, m
    raise ValueError(f"{key} '{s}' too long for the {width:.0f} mm line at >= {cmin:g} mm caps -> NEEDS_REVIEW")


# ------------------------------------------------------------------ shapes
def back_shape():
    return G.rrect(BW, BH, BR)


@lru_cache(maxsize=None)
def letter_shape(ch):
    """Outfit Bold capital at L_CAP, lower-left of its ink box at (0, 0); y of the baseline returned too."""
    if ch not in LETTERS:
        raise ValueError(f"rating letter must be one of {', '.join(LETTERS)}")
    sc = L_CAP / G._cap_height(LETTER_FONT)
    g, _ = G._glyph_geom(LETTER_FONT, ch)
    g = affinity.scale(g, sc, sc, origin=(0, 0)).buffer(0).simplify(0.03)
    x0, y0 = g.bounds[:2]
    return affinity.translate(g, -x0, -y0), -y0


def letter_on_board(ch):
    g, base = letter_shape(ch)
    w = g.bounds[2]
    return affinity.translate(g, BW / 2 - w / 2, L_BOT - base)


def board_text(name, weapon, year):
    vals = dict(name=norm(name), weapon=norm(weapon), year="RATED " + norm(year))
    geo, caps = [], {}
    for key, cap, cmin, base, width, modes in LINES:
        s = vals[key]
        if not s or s == "RATED":
            raise ValueError(f"{key} is required")
        c, m = fit_line(key, s, cap, cmin, width, modes)
        geo.append(flat_line(s, c, m, BW / 2, base + (cap - c) / 2))
        caps[key] = (c, m)
    return unary_union(geo), caps, vals


# ------------------------------------------------------------------ build
def parts_for(letter=LETTER, name=NAME, weapon=WEAPON, year=YEAR):
    letter = norm(letter)
    weapon = norm(weapon)
    if weapon not in WEAPONS:
        raise ValueError(f"weapon must be one of {', '.join(WEAPONS)}")
    if not (len(norm(year)) == 4 and norm(year).isdigit() and norm(year)[:2] in ("19", "20")):
        raise ValueError("rating year must be a 4-digit year")
    board = back_shape()
    lt = letter_on_board(letter)
    eng, caps, vals = board_text(name, weapon, year)
    if not board.buffer(-EDGE + 1e-6).contains(eng):
        raise ValueError(f"engraving runs within {EDGE:g} mm of the board edge")
    if lt.buffer(CLEAR).intersects(eng):
        raise ValueError("text runs into the letter")
    if not board.buffer(-10.0).contains(lt):
        raise ValueError("letter runs off the board")
    ms, mg, mw = min_stroke(eng), min_gap(eng), min_web(lt)
    if ms < MIN_STROKE:
        raise ValueError(f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    if mg < MIN_GAP:
        raise ValueError(f"engraved gap {mg:.2f} mm < {MIN_GAP} mm")
    if mw < MIN_WEB:
        raise ValueError(f"letter web {mw:.2f} mm < {MIN_WEB} mm")
    return board, lt, eng, caps, vals, dict(stroke=ms, gap=mg, web=mw)


def build(letter=LETTER, name=NAME, weapon=WEAPON, year=YEAR):
    """Personalised parts (back, letter) + components + info. Raises ValueError -> NEEDS_REVIEW."""
    board, lt, eng, caps, vals, meas = parts_for(letter, name, weapon, year)
    x0 = -BW / 2
    lx0, lz0 = lt.bounds[:2]
    parts = [
        Part("back", MB, board, engrave=eng, poses=[upright(x0, 0.0, 0.0)],
             note="Walnut 3.2 back, R4 corners: name, weapon and RATED year engraved below the letter (per order)."),
        Part("letter", ML, affinity.translate(lt, -lx0, -lz0), poses=[upright(x0 + lx0, -tb, lz0)],
             note=f"Gold mirror acrylic 3: rating letter '{norm(letter)}', {L_CAP:.0f} mm caps. Glue centred above "
                  f"the name, its baseline {L_BOT:.0f} mm above the bottom edge (placement card)."),
    ]
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose((-20.0, 0.0, BH - HANGER_DROP - 4.0))], note="included: self-adhesive sawtooth hanger")]
    if fab(parts) > fab_max() + 1e-9:
        raise ValueError(f"parts cost ${fab(parts):.2f} > ${fab_max():.2f} budget (50% margin) -> NEEDS_REVIEW")
    return parts, comps, dict(caps=caps, vals=vals, **meas)


# ------------------------------------------------------------------ cost (costing.py method, Ponoko + $50 floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = p.shape.boundary.length / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, mat=mat, cut_in=cut_in, cut=cut_in * cut_rate,
                         eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN, sqin=sqin))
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


def letter_table():
    """Size, web, cut length and part cost of every rating letter."""
    out = []
    for ch in LETTERS:
        g, _ = letter_shape(ch)
        r = cost_rows([Part("letter", ML, g)])[0]
        out.append(dict(letter=ch, w=g.bounds[2], h=g.bounds[3], web=min_web(g), cut_mm=g.boundary.length,
                        cost=r["mat"] + r["cut"]))
    return out


def accent_report(cap=15.0):
    """Why the accented EPEE is not offered: stroke / gap of the E-acute glyph at the weapon cap height."""
    g, _ = glyph("É", cap, "wide")
    return dict(stroke=min_stroke(g), gap=min_gap(g))


NOTES = """Niche list: fencing (build_priority_70 rank 6, BUILD, $69 at ~60.1%, build by Mar 2027). Market: medal holders / rating plaques $29-89 (median ~${median:.0f}, ceiling ${ceil:.0f}). Price ${price}.

**Design.** A plain walnut 3.2 back ({bw:.0f} x {bh:.0f} mm, R{br:.0f}) carries one raised gold mirror acrylic rating letter, {lcap:.0f} mm caps (Outfit Bold, OFL; A {aw:.0f} mm wide down to E {ew:.0f} mm), centred with its baseline {lbot:.0f} mm above the bottom edge. Below it, engraved in Outfit SemiBold capitals (award-plaque engine, per-glyph bolding to >= 2 mm strokes): the name ({ncap}), the weapon (15 mm) and RATED + year (15 mm). Generic: no federation marks or wording. Weapon is FOIL / EPEE / SABRE; the accented form is not offered (E-acute at 15 mm: accent stroke {acs:.2f} mm, gap {acg:.2f} mm, against the 2.0 / 1.5 mm rules).

**Hanging.** Self-adhesive sawtooth hanger centred on the back, {hd:.0f} mm below the top edge (single 3.2 mm board: no room for a keyhole). Four felt dots on the back corners for leaning on a shelf as in the concept.

**Vendor.** Ponoko only, one order (walnut back + gold mirror letter), vendors {{"*": "Ponoko"}}. Costed at costing.py's Pololu-route rates as the Ponoko proxy (walnut_3 $8/sq ft, acrylic_gold_3 $9/sq ft, $0.15/in cut, $1/sq in engraving).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> letter, name, weapon, year -> `personalize.py --csv` writes the back + letter files and the packing slip | Store automation | Anything that fails the fit / stroke / gap / web / cost checks goes to NEEDS_REVIEW.csv |
| Cut + engrave walnut back; cut gold mirror letter | Ponoko (one order) | Per-order files, finished off the laser |
| Glue sachet, felt dots, sawtooth hanger, mailer, placement card | Hardware supplier, drop-shipped | Stock items; the card is generic (centre line + letter baseline) |
| Glue the letter on, stick the hanger / dots | Customer (~5 min + 1 h glue) | |
| Andrew touch | None in the routine flow | |
"""


@product
def fencing_rating_letter_plaque():
    parts, comps, info = build()
    back, lt = parts
    assert info["stroke"] >= MIN_STROKE and info["gap"] >= MIN_GAP and info["web"] >= MIN_WEB
    lt_tab = letter_table()
    by = {r["letter"]: r for r in lt_tab}
    worst = max(lt_tab, key=lambda r: r["cost"])
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    lw, _, _ = build(**dict(LONG, letter=worst["letter"]))
    cl10, vl = unit_cost(lw, 10)
    acc = accent_report()
    vals = info["vals"]
    ncap = f"{info['caps']['name'][0]:g} mm {info['caps']['name'][1]}"
    prod = Product(
        SLUG, "Fencing Rating Letter Plaque", PRICE, "sport",
        f"Fencing rating milestone wall plaque, {BW:.0f} x {BH:.0f} x {tb + tl:.1f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): walnut back with a large raised gold mirror acrylic rating letter "
        f"(\"{LETTER}\"; A, B, C, D, E or U) and \"{vals['name']}\" / \"{vals['weapon']}\" / \"{vals['year']}\" "
        f"engraved below. Hangs on the wall or leans on a shelf.",
        parts, components=comps, camera="front_3q", stand="table", lean=10.0, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Printed placement card (generic): centre line and letter baseline, full size"],
        assembly=[
            "Peel the protective film off the back of the gold letter only (keep the front film on until the end).",
            "Lay the walnut back face up. Lay the placement card on it, top edges together: the letter's bottom "
            f"sits on the printed baseline ({L_BOT:.0f} mm above the bottom edge), centred on the centre line.",
            "Spread a thin film of glue on the back of the letter, 3 mm in from its edges, slide the card out and "
            "press the letter in place. Put a book on it for 1 hour, then peel the front film off the gold.",
            f"Wall: stick the sawtooth hanger centred on the back, {HANGER_DROP:.0f} mm below the top edge. Shelf: "
            "stick the felt dots on the back corners and lean it against the wall. Indoor use only.",
        ],
        sample_text=f"{LETTER} / {vals['name']} / {vals['weapon']} / {vals['year']}",
        personalization="Rating letter (A, B, C, D, E or U; the raised gold letter), name, weapon (FOIL, EPEE or "
                        "SABRE) and rating year (engraved as RATED YYYY), all bold capitals. Name 18 mm caps, "
                        "condensing / shrinking to 10 mm for long names.",
    )
    prod._hw_cost = HW_COST
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    eng_l = sum(r["eng_sqin"] for r in cost_rows(lw))
    tab = "\n".join(f"| {r['letter']} | {r['w']:.1f} x {r['h']:.1f} | {r['web']:.1f} | {r['cut_mm']:.0f} | "
                    f"${r['cost']:.2f} |" for r in lt_tab)
    prod.process_notes = (
        NOTES.format(median=MEDIAN, ceil=CEILING, price=PRICE, bw=BW, bh=BH, br=BR, lcap=L_CAP, aw=by["A"]["w"],
                     ew=by["E"]["w"], lbot=L_BOT, ncap=ncap, acs=acc["stroke"], acg=acc["gap"], hd=HANGER_DROP)
        + "\n## Letters (gold mirror acrylic 3)\n\n| Letter | Size mm | Min web | Cut mm | Part cost |\n|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates, Ponoko + $50 floor)\n\nDefault (C / MAYA CHEN / EPEE / RATED 2026): fab "
          f"${v:.2f}, unit batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit "
          f"${c1:.2f} ({(PRICE - c1) / PRICE * 100:.1f}%). Long (letter {worst['letter']} = dearest / "
          f"ALEXANDRA OKONKWO / SABRE / RATED 2027): fab ${vl:.2f}, unit ${cl10:.2f}, margin "
          f"**{(PRICE - cl10) / PRICE * 100:.1f}%**. Floor at batch 10: ${v * 10:.0f} / ${vl * 10:.0f} of parts "
          f"per order vs $50 (not binding). Engraved {eng:.2f} sq in (long {eng_l:.2f}). EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod


if __name__ == "__main__":
    for r in letter_table():
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
    print("accent", accent_report())
    for case in (dict(), LONG, dict(LONG, letter="D"), dict(LONG, letter="B")):
        p, _, info = build(**case)
        c10, v = unit_cost(p, 10)
        rows = cost_rows(p)
        print(case or "default", {k: (round(x, 2) if isinstance(x, float) else x) for k, x in info.items()
                                  if k in ("stroke", "gap", "web")}, info["caps"])
        for r in rows:
            print("   ", r["part"], f"mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} eng "
                  f"{r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
        print(f"   fab ${v:.2f}  unit10 ${c10:.2f}  margin {(PRICE - c10) / PRICE * 100:.1f}%  fab_max "
              f"${fab_max():.2f}  floor binding: {v * 10 < PONOKO_MIN}")
