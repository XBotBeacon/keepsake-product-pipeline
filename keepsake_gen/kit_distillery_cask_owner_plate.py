"""Niche kit (craft distilleries, private-barrel programmes): cask owner name plate (MODEL_QUEUE row 103,
build_priority_70 row 21: BUILD-AT-PRICE, packs only).

Concept: 09_Ideabook/image_queue/out/concept/distillery-cask-owner-plate/main.png (+ in-use.png): a single walnut
plate with rounded corners, engraved dark in a bold geometric sans: "CASK 112" on top, a small outline barrel in the
middle, "MORALES FAMILY" below, and a screw hole at each end beside the barrel, at mid height. In use it is screwed
to the head of a private barrel.

One laser part per plate (a pack = N plates, each with its own cask number and owner; one pack = one Ponoko order):
  plate  walnut 3 mm (walnut_3), 140 x 64 mm, R8 corners, two 4.0 mm through holes (clearance for #6 screws) on the
         centre line 10 mm in from each end. Engraved: CASK line (Outfit SemiBold, 11 mm caps), barrel icon
         (own outline geometry, 2.1 mm strokes, 3 staves + 1 hoop), owner line (10 mm caps, condenses for long names; never under 9.75 mm because
         Outfit's E / A / 4 counters close below 1.5 mm at smaller bold caps). Concept said ~130 x 60: widened to 140
         so MORALES FAMILY fits at 10 mm caps, and to 64 tall for a 24 mm barrel (aspect 2.2:1, concept ~2.1:1).
Screws: 2 brass #6 x 5/8 in round-head slotted wood screws per plate (included). The concept's countersinks cannot be
laser-cut as cones and a 2-layer counterbore would double the walnut and cut cost, so the holes are plain through
holes and the round heads sit on the face.

Engraving is billed (costing.engrave_sqin) as the bounding box of each cluster of ink after a 2 mm buffer, so every
word and the barrel are kept > 4 mm apart (separate small boxes, never one plate-sized box).

Lettering engine (glyph / run / flat_line / candidates) and min_stroke / min_gap / min_web are imported from
award_plaque_common.py (read-only use; it registers no product).
World: mm, z up; the plate stands on a desk leaning back LEAN deg, engraved face toward -Y (as the concept photo).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from award_plaque_common import (candidates, flat_line, line_width, min_gap, min_stroke,  # noqa: E402,F401
                                 min_web)
from builders import T  # noqa: E402
from model import Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "distillery-cask-owner-plate"
CASK, OWNER = "112", "MORALES FAMILY"                       # concept text: "CASK 112" / "MORALES FAMILY"
LONG = dict(cask="99999", owner="ABERNATHY FAMILY")         # longest: 5 digits, 16 characters
SAMPLE_CASKS = ["112", "113", "114", "115", "116", "117", "118", "119", "120", "121"]
SAMPLE_OWNERS = ["MORALES FAMILY", "J. OKAFOR", "THE BRENNANS", "LINDQVIST", "R & T PATEL", "DUBOIS FAMILY",
                 "HARTMANN", "THE NGUYENS", "K. ABERNATHY", "CASTILLO FAMILY"]
PACK_SIZES = (10, 25)
CASK_MAX, OWNER_MAX = 5, 16

MAT = "walnut_3"
tM = T(MAT)
W, H, RC = 140.0, 64.0, 8.0
HOLE_D = 4.0                     # #6 wood screw (3.5 mm shank): 4.0 mm clearance
HOLE_X = W / 2 - 10.0            # hole centres +-55 mm, on the centre line
EDGE = 4.5                       # engraving stays 4.5 mm inside the outline
HOLE_CLEAR = 6.0                 # engraving stays 6 mm from a hole (room for a 9.5 mm screw head + 1 mm)
SPLIT = 4.3                      # min clear space between the barrel and the text lines (> 4 mm: separate bill boxes)
MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0

# lines: nominal cap, min cap, top of caps / bottom of caps, fit modes
CASK_CAP, CASK_MIN = 10.5, 10.0
OWNER_CAP, OWNER_MIN = 10.0, 9.75
TOP_Y = H / 2 - EDGE - 0.8       # cap top of the CASK line (plate centred on 0, 0)
BOT_Y = -H / 2 + EDGE + 0.8      # baseline of the owner line
STROKE_ICON = 2.1
HOOP_F = 0.28

# ------------------------------------------------------------------ price / cost (packs; one pack = one order)
PACKS = {10: 249.0, 25: 624.0}   # $24.90 and $24.96 a plate (kept inside the $24.90-36 band)
PRICE = PACKS[10] / 10
CEILING = 36.0
PONOKO_MIN = 50.0
SCREWS = 0.24                    # ESTIMATE: 2 brass #6 x 5/8 in round-head slotted wood screws (~$0.12 each in 100s)
BOX = {10: 2.60, 25: 3.40}       # ESTIMATE: kraft pack box + printed fitting / care card + cask list, per pack
EXTRAS = (round(SCREWS + BOX[10] / 10, 2), "2 brass #6 x 5/8 in round-head wood screws per plate + share of a kraft "
          "10-pack box and printed fitting / care card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)   # run time only; costing.py not edited


def norm(s):
    return " ".join(str(s or "").upper().split())


# Owner lines carry a person / family name only. Distillery, spirits-brand, company, school or team names go to
# NEEDS_REVIEW (trademark rule, MODEL_BUILD_BRIEF_NICHE 2026-12-16). Whole-word patterns.
DENY = ("DISTILLERY", "DISTILLERIES", "DISTILLING", "DISTILLERS", "WHISKEY", "WHISKY", "BOURBON", "SPIRITS", "RYE",
        "BREWING", "BREWERY", "WINERY", "CELLARS", "RESERVE", "CO", "COMPANY", "INC", "LLC", "LTD", "CORP",
        "UNIVERSITY", "COLLEGE", "STATE", "INSTITUTE", "ACADEMY", "SCHOOL", "U OF", "TEAM", "CLUB", "FC")


def denied(s):
    w = " " + "".join(c if c.isalnum() else " " for c in norm(s)) + " "
    w = " ".join(w.split())
    return [d for d in DENY if f" {d} " in f" {w} "]


# ------------------------------------------------------------------ shapes
def holes():
    return [Point(x, 0.0).buffer(HOLE_D / 2, quad_segs=16) for x in (-HOLE_X, HOLE_X)]


def outline():
    return G.rrect(W, H, RC, -W / 2, -H / 2, res=16)


def plate_shape():
    return outline().difference(unary_union(holes()))


def text_area():
    a = outline().buffer(-EDGE)
    return a.difference(unary_union([h.buffer(HOLE_CLEAR) for h in holes()]))


def _stroke(pts, w=STROKE_ICON):
    return LineString(pts).buffer(w / 2, quad_segs=8)


def barrel(h=20.0):
    """Generic outline barrel seen slightly from above (concept): bulged silhouette, top rim ellipse, one hoop near the
    bottom, two curved staves. Own geometry, centred on (0, 0); strokes STROKE_ICON wide."""
    wt, wm = 0.62 * h, 0.82 * h          # top / bottom width and belly width
    ry = 0.13 * h                        # rim ellipse semi-minor
    yt, yb = h / 2 - ry, -h / 2 + 0.06 * h
    n = 24

    def side(sgn):                       # bulged side from bottom to top
        return [(sgn * (wt / 2 + (wm - wt) / 2 * math.cos(math.pi * (k / n - 0.5))), yb + (yt - yb) * k / n)
                for k in range(n + 1)]
    rim = [(wt / 2 * math.cos(math.radians(a)), yt + ry * math.sin(math.radians(a))) for a in range(0, 361, 10)]
    bottom = [(wt / 2 * math.cos(math.radians(a)), yb + 0.35 * ry * math.sin(math.radians(a)))
              for a in range(180, 361, 10)]
    parts = [_stroke(side(-1)), _stroke(side(1)), _stroke(rim), _stroke(bottom)]
    # hoop near the bottom, following the barrel's curve
    yh = yb + HOOP_F * (yt - yb)
    xh = wt / 2 + (wm - wt) / 2 * math.cos(math.pi * (HOOP_F - 0.5))
    parts.append(_stroke([(xh * math.cos(math.radians(a)), yh + 0.3 * ry * math.sin(math.radians(a)))
                          for a in range(180, 361, 10)]))
    # staves from the rim's front arc down to the hoop (3 when the barrel is >= 21 mm, else 2)
    for sgn in ((-1, 0, 1) if h >= 20.5 else (-1, 1)):
        x0 = sgn * (0.30 if h >= 20.5 else 0.27) * wt
        pts = []
        for k in range(n + 1):
            f = k / n
            y = (yt - ry * math.sqrt(1 - (x0 / (wt / 2)) ** 2)) * (1 - f) + yh * f
            bul = (wm - wt) / (wt) * 0.5 * math.cos(math.pi * (f - 0.5))
            pts.append((x0 * (1 + bul), y))
        parts.append(_stroke(pts))
    g = unary_union(parts)
    g = g.buffer(0.4, quad_segs=8).buffer(-0.4, quad_segs=8)     # round off joints
    return g


# ------------------------------------------------------------------ engraving
def _line(s, cap_lo, cap_hi, modes, y, top):
    """Fit one centred line in the text area; returns (geometry, cap, mode)."""
    area = text_area()
    for c, m in candidates(cap_hi, cap_lo, modes):
        base = (y - c) if top else y
        g = flat_line(s, c, m, 0.0, base)
        if not top and g.bounds[1] < base - 0.6:        # descender (Q tail): lift the line, the barrel shrinks
            g = affinity.translate(g, 0.0, base - 0.6 - g.bounds[1])
        if g.within(area):
            return g, c, m
    raise ValueError(f"'{s}' does not fit the plate at >= {cap_lo:g} mm capitals -> NEEDS_REVIEW")


def engraving(cask, owner):
    """CASK line on top, barrel in the middle, owner line below. Returns (geometry, info); raises ValueError."""
    cask, owner = norm(cask), norm(owner)
    if cask.startswith("CASK "):
        cask = cask[5:].strip()
    if not cask:
        raise ValueError("cask number is empty")
    if not owner:
        raise ValueError("owner line is empty")
    if not (cask.isdigit() and len(cask) <= CASK_MAX):
        raise ValueError(f"cask number must be 1-{CASK_MAX} digits")
    if denied(owner):
        raise ValueError(f"owner line '{owner}' looks like a brand / company / school name "
                         f"({', '.join(denied(owner))}): person or family names only -> NEEDS_REVIEW")
    if len(owner) > OWNER_MAX:
        raise ValueError(f"owner line longer than {OWNER_MAX} characters")
    top = f"CASK {cask}"
    tg, tc, tmode = _line(top, CASK_MIN, CASK_CAP, ("wide", "cond"), TOP_Y, True)
    og, oc, omode = _line(owner, OWNER_MIN, OWNER_CAP, ("wide", "cond"), BOT_Y, False)
    y0, y1 = og.bounds[3] + SPLIT, tg.bounds[1] - SPLIT
    bh = min(22.0, y1 - y0)
    bg = barrel(bh)
    while bg.bounds[3] - bg.bounds[1] > y1 - y0 + 1e-6:      # stroke ends add ~0.6 mm to the nominal height
        bh -= 0.1
        bg = barrel(bh)
    if bh < 15.0:                                            # min_gap below re-measures the barrel
        raise ValueError("no room for the barrel")
    bb = bg.bounds
    bg = affinity.translate(bg, -(bb[0] + bb[2]) / 2, (y0 + y1) / 2 - (bb[1] + bb[3]) / 2)
    g = unary_union([tg, bg, og])
    if not g.within(text_area()):
        raise ValueError("engraving runs into the edge margin or a screw head")
    ms = min(min_stroke(tg), min_stroke(og), min_stroke(bg))     # per block: the residual-area test sums over a block
    mg = min(min_gap(tg), min_gap(og), min_gap(bg))
    if ms < MIN_STROKE:
        raise ValueError(f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    if mg < MIN_GAP:
        raise ValueError(f"engraved gap {mg:.2f} mm < {MIN_GAP} mm")
    sep = min(bg.distance(tg), bg.distance(og))
    info = dict(cask=top, owner=owner, cask_cap=tc, cask_mode=tmode, owner_cap=oc, owner_mode=omode,
                barrel_h=round(bg.bounds[3] - bg.bounds[1], 1), barrel_w=round(bg.bounds[2] - bg.bounds[0], 1),
                stroke=round(ms, 2), inner_gap=round(mg, 2), icon_sep=round(sep, 1),
                eng_sqin=round(costing.engrave_sqin(g), 2))
    return g, info


# ------------------------------------------------------------------ cost (costing.py method, Ponoko + $50 floor)
def cut_inches():
    s = plate_shape()
    return (s.exterior.length + sum(r.length for r in s.interiors)) / 25.4


def fab(eng):
    """Laser cost of one plate at walnut_3 rates (Ponoko priced at the Pololu-route proxy)."""
    _, sqft, cut_rate = costing.RATES[MAT][:3]
    mat = (W / 25.4) * (H / 25.4) / 144 * costing.WASTE * sqft
    cut_in = cut_inches()
    eng_sq = costing.engrave_sqin(eng)
    return dict(mat=mat, cut=cut_in * cut_rate, cut_in=cut_in, eng_sqin=eng_sq, eng=eng_sq * costing.ENGRAVE_PER_SQIN,
                total=mat + cut_in * cut_rate + eng_sq * costing.ENGRAVE_PER_SQIN)


def order(n, price_order, fab_total):
    """One pack order of n plates: laser (with the $50 Ponoko floor), screws, box/card, one card fee."""
    laser = max(fab_total, PONOKO_MIN)
    box_ = BOX[10] if n <= 10 else BOX[25]
    fee = price_order * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    cost = laser + SCREWS * n + box_ + fee
    return dict(n=n, price=price_order, laser=laser, floor=fab_total < PONOKO_MIN, cost=cost, unit=cost / n,
                margin=(price_order - cost) / price_order)


def lowest_unit_price(n, fab_plate):
    """Lowest per-plate price (whole cents, 10-cent steps) that clears 50% for a pack of n."""
    p = 10.0
    while p < 100:
        if order(n, round(p * n, 2), fab_plate * n)["margin"] >= 0.5:
            return round(p, 2)
        p = round(p + 0.1, 2)
    return None


def parse_list(v):
    if v is None:
        return []
    if isinstance(v, (list, tuple)):
        items = v
    else:
        items = str(v).replace(";", ",").split(",")
    return [norm(x) for x in items if norm(x)]


def plate_part(i, cask, owner, poses=None):
    eng, info = engraving(cask, owner)
    shape = plate_shape()
    if not eng.within(shape.buffer(-EDGE + 0.01)):
        raise ValueError("engraving outside the plate margin")
    return Part(f"plate_{i:02d}", MAT, shape, engrave=eng, poses=poses if poses is not None else [], count=1,
                note=f"Walnut 3 mm cask plate {W:.0f} x {H:.0f} mm, R{RC:g} corners, 2 x {HOLE_D:g} mm holes "
                     f"(#6 screws); \"{info['cask']}\" / barrel / \"{info['owner']}\" engraved."), info


def build(casks=None, owners=None, pack="10"):
    """personalize.py builder: one plate part per cask (plate_01 ...). casks / owners: lists (or comma / semicolon
    strings), one owner per cask, count = pack size (10 or 25)."""
    casks = parse_list(casks) or list(SAMPLE_CASKS)
    owners = parse_list(owners) or list(SAMPLE_OWNERS)
    n = int(pack)
    if n not in PACK_SIZES:
        raise ValueError(f"pack must be one of {PACK_SIZES}")
    if len(casks) != n:
        raise ValueError(f"{len(casks)} cask numbers given for a pack of {n}")
    if len(owners) != n:
        raise ValueError(f"{len(owners)} owner lines given for {n} casks")
    parts, total = [], 0.0
    for i, (c, o) in enumerate(zip(casks, owners), start=1):
        p, _ = plate_part(i, c, o)
        total += fab(p.engrave)["total"]
        parts.append(p)
    od = order(n, PACKS[n], total)
    if od["margin"] < 0.50:
        raise ValueError(f"pack engraving bills too much: margin {od['margin'] * 100:.1f}% < 50% -> review")
    return parts


def budget_rows():
    rows = []
    for label, c, o in (("default", CASK, OWNER), ("long", LONG["cask"], LONG["owner"])):
        eng, info = engraving(c, o)
        f = fab(eng)
        for n, p in PACKS.items():
            rows.append((label, n, p, f, order(n, p, f["total"] * n), info))
    return rows


# ------------------------------------------------------------------ 3D: plate standing on a desk, leaning back
LEAN = 9.0


def plate_pose():
    a = 90.0 - LEAN
    z = H / 2 * math.sin(math.radians(a)) + tM * math.cos(math.radians(a)) * 0.0
    return Pose((0.0, 0.0, z + 0.2), (a, 0.0, 0.0))


@product
def distillery_cask_owner_plate():
    eng, info = engraving(CASK, OWNER)
    leng, linfo = engraving(LONG["cask"], LONG["owner"])
    f, lf = fab(eng), fab(leng)
    plate, _ = plate_part(1, CASK, OWNER, poses=[plate_pose()])
    web = min_web(plate.shape)
    tab = ["| Case | Order | Price | Laser (floor?) | Cost / plate | Margin |", "|---|---|---|---|---|---|"]
    for label, n, p, ff, o, _ in budget_rows():
        tab.append(f"| {label} | {n} plates | ${p:.0f} (${p / n:.2f} ea) | ${o['laser']:.2f}"
                   f"{' (FLOOR)' if o['floor'] else ''} | ${o['unit']:.2f} | **{o['margin'] * 100:.1f}%** |")
    summary = (f"Private-barrel cask owner plate, walnut {W:.0f} x {H:.0f} x {tM:g} mm ({W / 25.4:.1f} x "
               f"{H / 25.4:.1f} in) with rounded corners and two screw holes, engraved with the cask number, a small "
               f"barrel and the owner's name (\"CASK {CASK}\" / \"{OWNER}\"). Screws to the barrel head with 2 brass "
               f"round-head screws (included). Sold to distilleries in packs of 10 (${PACKS[10]:.0f}) and 25 "
               f"(${PACKS[25]:.0f}), each plate with its own cask number and owner.")
    notes = (
        f"Niche: craft distilleries running private-barrel / cask-ownership programmes (build_priority_70 row 21, "
        f"BUILD-AT-PRICE). Packs only: 10 for ${PACKS[10]:.0f} (${PACKS[10] / 10:.2f} each), 25 for ${PACKS[25]:.0f} "
        f"(${PACKS[25] / 25:.2f} each). One pack = one Ponoko order = one file per plate. Retail price is an estimate "
        f"from the pre-screen.\n\n"
        f"## Plate\n\nWalnut 3 mm, {W:.0f} x {H:.0f} mm, R{RC:g} corners. Two {HOLE_D:g} mm plain through holes on "
        f"the centre line, {W / 2 - HOLE_X:g} mm in from each end (clearance for #6 wood screws, 3.5 mm shank). The "
        f"concept's countersinks can't be laser-cut as cones, and a 2-layer counterbore would need a second walnut "
        f"layer (about +$3 a plate), so the brass round heads (9.5 mm) sit on the face; engraving keeps "
        f"{HOLE_CLEAR:g} mm clear of each hole. Narrowest web {web:.1f} mm. Cut {f['cut_in']:.1f} in.\n\n"
        f"## Engraving\n\nOutfit SemiBold capitals (award-plaque engine, per-glyph bolding to >= 2 mm strokes). "
        f"CASK line {info['cask_cap']:g} mm caps ({info['cask_mode']}), owner line {info['owner_cap']:g} mm "
        f"({info['owner_mode']}); long \"{linfo['owner']}\" {linfo['owner_cap']:g} mm ({linfo['owner_mode']}). "
        f"Barrel icon: own outline geometry, {info['barrel_w']} x {info['barrel_h']} mm, {STROKE_ICON:g} mm strokes, "
        f"kept {SPLIT:g} mm from both lines so each word and the barrel bill as separate small boxes. Narrowest "
        f"stroke {info['stroke']} mm, narrowest inner gap {info['inner_gap']} mm (long {linfo['inner_gap']}). Billed "
        f"{f['eng_sqin']:.2f} sq in (long {lf['eng_sqin']:.2f}).\n\n"
        f"## Cost (Ponoko only, costing.py Pololu-route walnut_3 rates as proxy, $50 order floor)\n\n"
        f"Per plate: walnut ${f['mat']:.2f} + cut {f['cut_in']:.1f} in ${f['cut']:.2f} + engraving ${f['eng']:.2f} = "
        f"**${f['total']:.2f}** (long ${lf['total']:.2f}). Screws ${SCREWS:.2f}/plate, box + card ${BOX[10]:.2f} (10) / "
        f"${BOX[25]:.2f} (25) per pack, card fee 2.9% + $0.30 per order.\n\n" + "\n".join(tab) + "\n\n"
        "build() raises (-> NEEDS_REVIEW) if a pack's engraving pushes it under 50%.\n\n"
        "FINISH: nothing applied by us; parts come off the laser finished (masked). Barrel rooms are indoor but humid "
        "(60-80% RH) and plates get splashed: the care card suggests one wipe-on coat of Danish oil or spar urethane "
        "front and back before fitting (customer, optional), and brass or stainless screws only (plain steel rusts "
        "and stains oak). Pre-drill the barrel head 2 mm, 10 mm deep max; never drill through a head.\n\n"
        "Vendor split: ONE vendor, Ponoko (walnut 3 mm cut + engrave), all plates on one order.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Order -> pack size + list of cask numbers + owner lines -> `personalize.py --csv` writes one plate file per "
        "cask + packing slip | Store automation | Owners that need < 9.75 mm caps, strokes < 2 mm, gaps < 1.5 mm or a pack "
        "under 50% go to NEEDS_REVIEW.csv |\n"
        "| Cut + engrave the N plate files | Fabricator (Ponoko) | One order per pack |\n"
        "| Screws (2 per plate), kraft box, care card | Hardware supplier / pack-out | Stock items |\n"
        "| Pre-drill and screw each plate to its barrel head | Customer (distillery staff) | ~2 min a plate |\n"
        "| Andrew touch | None in the routine flow | |\n"
    )
    prod = Product(
        SLUG, "Distillery Cask Owner Plate (10-pack)", PRICE, "business", summary, [plate], components=[],
        camera="front_3q", stand="table", priority=1,
        hardware=["2 brass #6 x 5/8 in round-head slotted wood screws per plate (stainless also fine)",
                  "Kraft pack box (10 or 25) + printed fitting / care card"],
        assembly=["Hold the plate on the barrel head where you want it, name upright, and mark the two holes.",
                  "Pre-drill each mark 2 mm wide and no more than 10 mm deep (never through the head).",
                  "Fit the plate with the 2 brass screws; snug them by hand, don't crush the walnut.",
                  "Optional, for humid barrel rooms: one wipe-on coat of Danish oil or spar urethane on both faces "
                  "before fitting."],
        sample_text=f"CASK {CASK} / {OWNER}",
        personalization=f"A pack (10 or 25) is a list of cask numbers (1-{CASK_MAX} digits, engraved as CASK n) and a "
                        f"list of owner lines (up to {OWNER_MAX} characters, e.g. MORALES FAMILY), one per plate. "
                        f"Owner lines are 10 mm caps, condensed if needed; ones that still don't fit (very wide letters) go to review.",
        process_notes=notes)
    return prod


if __name__ == "__main__":
    s = plate_shape()
    print("web", round(min_web(s), 2), "cut in", round(cut_inches(), 2))
    for label, n, p, f, o, info in budget_rows():
        print(f"{label:8} n={n:2} price ${p:7.2f} fab/plate ${f['total']:5.2f} (mat {f['mat']:.2f} cut {f['cut']:.2f} "
              f"eng {f['eng_sqin']:.2f} sqin) laser ${o['laser']:6.2f}{' FLOOR' if o['floor'] else '      '} "
              f"unit ${o['unit']:6.2f} margin {o['margin'] * 100:5.1f}%  lowest/plate "
              f"${lowest_unit_price(n, f['total'])}")
    for c, o in ((CASK, OWNER), (LONG["cask"], LONG["owner"]), ("7", "R & T PATEL"), ("48210", "CASTILLO FAMILY")):
        print(engraving(c, o)[1])
