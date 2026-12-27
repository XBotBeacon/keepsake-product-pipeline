"""Niche kit (spring 2027 homebrew competitions): homebrew judge thank-you coaster (MODEL_QUEUE row 80).

Variant of the favor-coasters kit (build_priority_61 rank 8, cluster lead favor-coasters): same one-part laser
coaster, same "one identical file cut N times" production, same customer care (wipe clean, no finish applied by
us). Reused from kit_favor_coasters: nest_count() logic for a round disc (re-run here with this kit's diameter,
favor-coasters' module globals are never changed) and its care text. favor-coasters' outputs are untouched.

Concept: 09_Ideabook/image_queue/out/concept/homebrew-judge-coaster/main.png: a round walnut(-faced ply) coaster
standing on edge, bold sans "JUDGE" across the upper half and "Valley Cup 2027" under it, a stack of plain
coasters behind, a pint of beer to the left.

One part: walnut hardwood ply 3.2 mm disc, 102 mm (4.0 in, the standard coaster size), engraved on the top face:
  ROLE   JUDGE / STEWARD / ORGANIZER, Outfit ExtraBold-Black (OFL), 13 mm caps (condenses / steps to 11 mm)
  EVENT  e.g. VALLEY CUP, Outfit ExtraBold, 11 mm caps (condenses / steps to 10 mm), one line
  YEAR   e.g. 2027, same style as the event line
All caps (accepted at planning). The bold rules (strokes >= 2 mm, inner gaps >= 1.5 mm) need ~10 mm caps for
letters like E / B / S, so the concept's one "Valley Cup 2027" line (~8 mm, lower case) cannot be kept on an 85 mm
disc: the year moves to its own line and the disc grows to 102 mm (see BUILD_NOTES.md).

Sold in packs (competitions thank 10-40 judges): one order = one pack = one Ponoko order. Vendor: Ponoko only
(vendors {"*": "Ponoko"}), costed at costing.py's Pololu-route rates as the proxy (walnut_3 ESTIMATE).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import r12_wedding as R  # noqa: E402
from builders import T  # noqa: E402
from kit_drive_safe_keychain import min_gap, min_stroke  # noqa: E402,F401  (personalize hooks use these)
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "homebrew-judge-coaster"
ROLES = ("JUDGE", "STEWARD", "ORGANIZER")
ROLE, EVENT, YEAR = "JUDGE", "VALLEY CUP", "2027"
LONG = dict(role="ORGANIZER", event="HOMEBREW OPEN", year="2027")   # widest role, event broken over 2 lines

MAT = "walnut_3"
tM = T(MAT)
D = 102.0                      # 4.0 in
EDGE = 6.0                     # engraving kept >= 6 mm inside the edge (as favor-coasters)
LINE_GAP = 5.0                 # > 4 mm so each line bills as its own small box (costing.engrave_sqin buffers 2 mm)
SLOTS = (13.0, 11.0, 11.0)     # role / event / year slot heights (mm)
MIN_STROKE, MIN_GAP, MIN_CAP = 2.0, 1.5, 6.0

# Outfit (OFL, bundled VF) static instances: 800 for event / year, 900 for the role word
_ART = os.path.join(HERE, "art", SLUG)
FONT_XB, FONT_BK = "hb_outfit_800", "hb_outfit_900"
for _key, _w in ((FONT_XB, 800), (FONT_BK, 900)):
    _f = os.path.join(_ART, f"Outfit-{_w}.ttf")
    if not os.path.exists(_f):
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer
        os.makedirs(_ART, exist_ok=True)
        instancer.instantiateVariableFont(TTFont(os.path.join(HERE, "fonts", "Outfit-VF.ttf")), {"wght": _w}).save(_f)
    G.FONTS.setdefault(_key, _f)

# style ladders (font, cap mm, horizontal scale, stroke grow mm, tracking mm): first that fits and passes wins
ROLE_LADDER = [(FONT_BK, 13.0, 0.92, 0.0, 1.2), (FONT_BK, 13.0, 0.85, 0.05, 1.4), (FONT_BK, 12.0, 0.85, 0.05, 1.4),
               (FONT_XB, 11.0, 0.85, 0.05, 1.4), (FONT_XB, 11.0, 0.80, 0.0, 1.2)]
TEXT_LADDER = [(FONT_XB, 11.0, 0.85, 0.05, 1.4), (FONT_XB, 11.0, 0.80, 0.0, 1.2), (FONT_XB, 10.5, 0.85, 0.05, 1.4),
               (FONT_XB, 10.5, 0.80, 0.0, 1.2), (FONT_XB, 10.0, 0.85, 0.08, 1.4)]

# ------------------------------------------------------------------ price / cost (packs; one pack = one order)
PACKS = {10: 209.0, 20: 409.0}          # $20.90 and $20.45 a coaster
PRICE = PACKS[10] / 10                  # catalogue price per coaster (10-pack)
PONOKO_MIN = 50.0
FELT = 0.12                             # 4 self-adhesive cork dots per coaster
BOX = {10: 3.00, 20: 4.20}              # kraft pack box + printed thank-you / care card, per pack
EXTRAS = (round(FELT + BOX[10] / 10, 2), "4 self-adhesive cork dots per coaster + share of a kraft 10-pack box and "
          "printed thank-you / care card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)       # run time only; costing.py not edited


def norm(s):
    return " ".join((s or "").upper().split())


def disc():
    return G.circle(D / 2, D / 2, D / 2, 128)


def _line(s, style, y0, slot):
    f, cap, sx, grow, tr = style
    g = G.text(s, f, cap, 0, 0, "left", tr)
    g = affinity.scale(g, sx, 1.0, origin=(0, 0))
    if grow:
        g = g.buffer(grow, join_style="round", quad_segs=4)
    minx, _, maxx, _ = g.bounds
    return affinity.translate(g, D / 2 - (minx + maxx) / 2, y0 + (slot - cap) / 2)


def _fit(s, ladder, y0, slot, inner, what):
    tried = []
    for st in ladder:
        g = _line(s, st, y0, slot)
        if not g.within(inner):
            tried.append(f"{st[1]:g}mm x{st[2]:g}: too wide")
            continue
        ms = min_stroke(g)
        if ms < MIN_STROKE:
            tried.append(f"{st[1]:g}mm: stroke {ms:.2f}")
            continue
        mg = min_gap(g)
        if mg < MIN_GAP:
            tried.append(f"{st[1]:g}mm: gap {mg:.2f}")
            continue
        return g, dict(cap=st[1], sx=st[2], font=st[0], stroke=round(ms, 2), gap=round(mg, 2),
                       w=round(g.bounds[2] - g.bounds[0], 1))
    raise ValueError(f"{what} '{s}' does not fit the coaster in bold >= 10 mm capitals ({'; '.join(tried)})")


def splits(event, year):
    """Candidate (line 2, line 3) pairs, best first: the event on one line and the year under it (the default
    look), then the event broken at a space with the year joining the end of the second line ("QUEEN OF" /
    "BEER 2027"), longest first line first."""
    w = event.split()
    out = [(event, year)]
    for k in range(len(w) - 1, 0, -1):
        out.append((" ".join(w[:k]), " ".join(w[k:] + ([year] if year else []))))
    return out


def engraving(role, event, year):
    """Three centred lines; the block starts centred on the disc and steps down (up to 8 mm) when the role word is
    too wide for the upper chord. Raises ValueError (-> NEEDS_REVIEW) if no layout fits."""
    role, event, year = norm(role), norm(event), norm(year)
    if role not in ROLES:
        raise ValueError(f"role must be one of {', '.join(ROLES)}")
    if not event:
        raise ValueError("event name is empty")
    inner = disc().buffer(-EDGE)
    total = sum(SLOTS) + LINE_GAP * 2
    last = None
    for l2, l3 in splits(event, year):
        for shift in range(0, 9, 2):
            top = D / 2 + total / 2 - shift
            ys = [top - SLOTS[0], top - SLOTS[0] - LINE_GAP - SLOTS[1],
                  top - SLOTS[0] - SLOTS[1] - SLOTS[2] - 2 * LINE_GAP]
            try:
                gr, ir = _fit(role, ROLE_LADDER, ys[0], SLOTS[0], inner, "role")
                ge, ie = _fit(l2, TEXT_LADDER, ys[1], SLOTS[1], inner, "event line")
                gy, iy = (_fit(l3, TEXT_LADDER, ys[2], SLOTS[2], inner, "last line") if l3 else (None, None))
            except ValueError as e:
                last = e
                continue
            eng = unary_union([g for g in (gr, ge, gy) if g is not None])
            info = dict(role=ir, event=ie, year=iy, lines=(role, l2, l3), shift=shift,
                        stroke=round(min_stroke(eng), 2), gap=round(min_gap(eng), 2),
                        eng_sqin=round(costing.engrave_sqin(eng), 2))
            return eng, info
    raise last


# ------------------------------------------------------------------ cost (costing.py method, Ponoko + $50 floor)
def fab(eng):
    """Laser cost of one coaster: walnut_3 rates (Ponoko priced at the Pololu-route proxy)."""
    _, sqft, cut_rate = costing.RATES[MAT][:3]
    mat = (D / 25.4) ** 2 / 144 * costing.WASTE * sqft
    cut = math.pi * D / 25.4 * cut_rate
    eng_sq = costing.engrave_sqin(eng)
    return dict(mat=mat, cut=cut, cut_in=math.pi * D / 25.4, eng_sqin=eng_sq, eng=eng_sq * costing.ENGRAVE_PER_SQIN,
                total=mat + cut + eng_sq * costing.ENGRAVE_PER_SQIN)


def order(n, price_order, f):
    """One order of n identical coasters: laser (with the $50 Ponoko floor), dots, box/card, card fee."""
    laser = max(f * n, PONOKO_MIN)
    box = BOX.get(n, BOX[10] if n <= 10 else BOX[20])
    fee = price_order * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    cost = laser + FELT * n + box + fee
    return dict(n=n, price=price_order, laser=laser, floor=f * n < PONOKO_MIN, cost=cost, unit=cost / n,
                margin=(price_order - cost) / price_order)


def build(role=ROLE, event=EVENT, year=YEAR):
    """(parts, components, info) for one order. The personalised part is 'coaster'."""
    eng, info = engraving(role, event, year)
    d = disc()
    if not eng.within(d.buffer(-EDGE + 0.01)):
        raise ValueError("engraving runs within 6 mm of the coaster edge")
    f = fab(eng)
    if order(10, PACKS[10], f["total"])["margin"] < 0.50:
        raise ValueError(f"engraving bills {f['eng_sqin']:.2f} sq in: 10-pack margin under 50% -> review")
    # 3D scene as the concept: one coaster on edge leaning back 12 deg against a pint glass, a stack of 3 behind
    a = 78.0
    poses = [Pose((14.0 + 1.5 * i, 8.0 + 1.2 * i, i * tM), (0, 0, 9.0 * i)) for i in range(3)]
    poses.append(Pose((-D / 2, -40.0, 0.0), (a, 0, 0)))
    parts = [Part("coaster", MAT, d, engrave=eng, poses=poses, count=1,
                  note=f"Walnut ply coaster, engraved on the top face. Identical for the whole pack: cut the same "
                       f"file N times ({nest_count()} per 305 x 508 sheet).")]
    R.check_parts(parts)
    # glass (left, behind): its front touches the back face of the leaning coaster ~62 mm up
    sa, ca = math.sin(math.radians(a)), math.cos(math.radians(a))
    yb = -40.0 + 62.0 / sa * ca + tM / sa
    gx, gr = -44.0, 38.0
    comps = [Component("pint_glass", "cyl", (gr, 135.0), "glass", [Pose((gx, yb + gr + 0.5, 0.0))],
                       note="render prop"),
             Component("beer", "cyl", (gr - 2.5, 110.0), "ochre_photo", [Pose((gx, yb + gr + 0.5, 2.5))],
                       note="render prop (amber fill)"),
             Component("foam", "cyl", (gr - 2.5, 14.0), "cream", [Pose((gx, yb + gr + 0.5, 112.5))],
                       note="render prop")]
    info["fab"] = f
    return parts, comps, info


def nest_count():
    """Hex nesting of round discs on a 305 x 508 sheet (favor-coasters' round-shape method, this diameter)."""
    m = R.SHEET_MARGIN
    aw, ah = R.SHEET_W - 2 * m, R.SHEET_L - 2 * m
    gap = 2.0
    px, py = D + gap, (D + gap) * math.sqrt(3) / 2
    best = 0
    for w, h in ((aw, ah), (ah, aw)):
        rows = int((h - D) // py) + 1
        n = sum(int((w - D - ((px / 2) if r % 2 else 0.0)) // px) + 1 for r in range(rows))
        best = max(best, n)
    return best


def budget_table():
    rows = []
    for label, kw in (("default", dict(role=ROLE, event=EVENT, year=YEAR)), ("long", LONG)):
        _, _, info = build(**kw)
        f = info["fab"]["total"]
        for n, p in PACKS.items():
            o = order(n, p, f)
            rows.append((label, n, p, f, o))
        rows.append((label, 1, PRICE, f, order(1, PRICE, f)))
    return rows


@product
def homebrew_judge_coaster():
    parts, comps, info = build()
    c = parts[0]
    f = info["fab"]
    lp, _, linfo = build(**LONG)
    lf = linfo["fab"]
    tab = ["| Case | Order | Price | Laser (floor?) | Cost / coaster | Margin |", "|---|---|---|---|---|---|"]
    for label, ff in (("default", f["total"]), ("long", lf["total"])):
        for n, p in list(PACKS.items()) + [(1, PRICE)]:
            o = order(n, p, ff)
            tab.append(f"| {label} | {n} coaster{'s' if n > 1 else ''} | ${p:.2f} | ${o['laser']:.2f}"
                       f"{' (FLOOR)' if o['floor'] else ''} | ${o['unit']:.2f} | {o['margin'] * 100:.1f}% |")
    r, e, y = info["role"], info["event"], info["year"]
    summary = (f"Homebrew competition thank-you coaster, walnut hardwood ply {D:.0f} mm ({D / 25.4:.1f} in) round x "
               f"{tM} mm, engraved in bold capitals \"{ROLE}\" / \"{EVENT}\" / \"{YEAR}\". One design per competition "
               f"and role (JUDGE, STEWARD or ORGANIZER), sold in packs of 10 and 20.")
    notes = (
        f"Niche: homebrew competition judges / stewards (build_priority_61 rank 8, CLUSTER variant of favor-coasters). "
        f"Packs: 10 for ${PACKS[10]:.0f} (${PACKS[10] / 10:.2f} each), 20 for ${PACKS[20]:.0f} "
        f"(${PACKS[20] / 20:.2f} each). No single-coaster SKU: one coaster on its own Ponoko order carries the whole "
        f"$50 floor.\n\n"
        f"## Engraving\n\nOutfit (OFL) static 900 / 800 instances. Role {r['cap']:g} mm caps x{r['sx']:g} "
        f"({r['w']} mm wide), event {e['cap']:g} mm x{e['sx']:g} ({e['w']} mm), year {y['cap']:g} mm x{y['sx']:g} "
        f"({y['w']} mm). Narrowest stroke {info['stroke']} mm, narrowest inner gap {info['gap']} mm. Lines {LINE_GAP:g} "
        f"mm apart so each bills as its own box: {f['eng_sqin']:.2f} sq in billed (long case "
        f"{lf['eng_sqin']:.2f}). Kept {EDGE:g} mm inside the edge.\n\n"
        f"## Cost (Ponoko only, costing.py Pololu-route rates as proxy, walnut_3 ESTIMATE, $50 order floor)\n\n"
        f"Per coaster: walnut ${f['mat']:.2f} + cut {f['cut_in']:.1f} in ${f['cut']:.2f} + engraving "
        f"${f['eng']:.2f} = **${f['total']:.2f}** (long ${lf['total']:.2f}). Dots ${FELT:.2f}/coaster, box + card "
        f"${BOX[10]:.2f} (10) / ${BOX[20]:.2f} (20) per pack, card fee 2.9% + $0.30 per order.\n\n"
        + "\n".join(tab) + "\n\n"
        f"NESTING: one identical file, {nest_count()} discs per 305 x 508 mm sheet (hex nest, 2 mm gaps).\n\n"
        "FINISH: as favor-coasters - nothing applied by us; comes off the laser finished (transfer-tape mask). "
        "Coasters hold glasses, not food. Care card: wipe clean, not dishwasher-safe, do not soak; an optional coat "
        "of food-safe oil or wax (customer's choice) protects the face from condensation rings and darkens the "
        "engraving contrast. Raw ply edges can swell if left wet.\n\n"
        "Vendor split: ONE vendor, Ponoko (walnut hardwood ply 3.2 mm cut + engrave). No other part.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Order -> role + event + year -> `personalize.py --csv` writes the coaster file + packing slip | Store "
        "automation | Lines that need < 10 mm caps, < 2 mm strokes, < 1.5 mm gaps or bust the 50% budget go to "
        "NEEDS_REVIEW.csv |\n"
        "| Cut + engrave N coasters (one file, quantity = pack size) | Fabricator (Ponoko) | Mixed-role packs = one "
        "order line per role |\n"
        "| Pack coasters, dots and card in the kraft box | Ponoko / pack-out service | No assembly |\n"
        "| Stick 4 cork dots under each coaster (optional) | Customer | |\n"
    )
    prod = Product(
        SLUG, "Homebrew Judge Coaster", PRICE, "corporate", summary, parts, components=comps, camera="front_3q",
        stand="table", priority=1,
        hardware=["4 self-adhesive cork dots (10 mm) per coaster",
                  "Kraft pack box (10 or 20) + printed thank-you / care card"],
        assembly=["Optional: stick 4 cork dots under each coaster, near the edge.",
                  "Care: wipe clean; not dishwasher-safe; do not soak. A coat of food-safe oil or wax (optional) "
                  "protects the face and darkens the engraving."],
        sample_text=f"{ROLE} / {EVENT} / {YEAR}",
        personalization="Role (JUDGE, STEWARD or ORGANIZER), event name (one line, up to ~13 characters in bold "
                        "10-11 mm capitals) and year. Longer names go to review.",
        process_notes=notes)
    prod._margin = order(10, PACKS[10], lf["total"])["margin"]
    return prod


if __name__ == "__main__":
    for label, n, p, f, o in budget_table():
        print(f"{label:8} n={n:2} price ${p:7.2f} fab/coaster ${f:5.2f} laser ${o['laser']:6.2f}"
              f"{' FLOOR' if o['floor'] else '      '} unit ${o['unit']:6.2f} margin {o['margin'] * 100:5.1f}%")
