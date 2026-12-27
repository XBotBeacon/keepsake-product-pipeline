"""Niche-list kit (2026-12, batch 20 / build_priority_43 #5): baby dedication ornament, "EZRA JAMES" /
"DEDICATED 5.10.2027" / "1 SAM 1:27".

Concept: 09_Ideabook/image_queue/out/concept/dedication-sunday-ornament/main.png - a 90 mm round birch ornament
with a walnut olive-branch overlay across its upper half (7 slender leaves, 3 olives on short stalks, the branch
entering from the lower left), three lines of bold rounded engraved caps below, and a white satin ribbon through
a slot at the top.

TWO laser parts (2 layers), glued by the customer:
  disc    Baltic birch 3 mm, 90 mm round, 11 x 4 mm ribbon slot at the top; engraved name / date / verse.
  branch  Walnut 3.2 mm, ~84 x 42 mm olive branch, cut only (the walnut is the colour); glued on the disc.
Bought: 30 cm white satin ribbon 3/8 in, wood-glue sachet; kraft ornament box + card with a placement guide.

Vendor: Ponoko only (Pololu is closed to new laser projects through the end of 2026): Ponoko stocks walnut and
birch, so both parts go in one order and the $50 order floor is spread over the whole kit, not just the walnut.

The olive branch is hand-built geometry (spline stem, lanceolate leaves, elliptical olives) measured off the
concept image (8.5 px/mm, disc centre at (767, 507) px). No Codex / image API (task rule).
World: the ornament standing on a shelf, front toward -Y, mm.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import costing
import geom as G
import r13_home as H
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "dedication-sunday-ornament"
NAME, DATE_LINE, VERSE = "EZRA JAMES", "DEDICATED 5.10.2027", "1 SAM 1:27"
PRICE = 27.0
PACK10_PRICE, PACK25_PRICE = 239.0, 575.0      # church packs (see BUILD_NOTES)
FONT = "clean_bold"                            # Outfit SemiBold (OFL): the concept's rounded geometric caps
DISC, BRANCH = "birch_3", "walnut_3"
td, tb = T(DISC), T(BRANCH)

R = 50.0                                       # 100 mm disc (see BUILD_NOTES: the date line needs it), centre (0, 0)
BS = 1.06                                      # branch scale vs the concept's 90 mm disc
BRANCH_DY = 3.0                                # branch shift up (mm) after scaling
SLOT_W, SLOT_H, SLOT_X, SLOT_Y = 11.0, 4.0, 3.0, 44.0    # ribbon slot (3/8 in ribbon)
STROKE = 2.10                                  # target engraved stroke (>= 2 mm rule, with margin)
STEM_RATIO = 0.1935                            # Outfit SemiBold 'I' stem / cap height (measured)
MIN_K = 0.72                                   # narrowest horizontal condensing allowed
MIN_KS = {"date": 0.64}                       # the date line may condense further (12.31.2027 is 20 characters)
EDGE = 3.0                                     # text clearance from the disc edge

LINES = {"name": 9.0, "date": 6.5, "verse": 6.5}   # design cap heights (mm)
NAME_TOP = 2.6                                 # top of the thickened name line (branch clears above)
LINE_GAP = 4.3                                 # clear gap between lines (> 4 mm: separate engraving boxes)

# olive branch, disc coordinates (mm), measured off the concept
STEM_PTS = [(-41.0, 1.5), (-33.0, 12.5), (-22.0, 19.2), (-10.0, 22.6), (0.0, 23.4), (10.0, 22.0), (17.0, 18.2)]
LEAVES = [  # (base, tip, max width, bend) - base is snapped onto the stem; bend bows the midrib (+ = left)
    ((-35.0, 10.5), (-27.2, 31.6), 5.2, 1.0),    # far-left leaf, pointing up
    ((-24.0, 18.6), (-6.0, 40.4), 6.5, 1.6),     # big upper leaf toward the ribbon
    ((-9.5, 22.6), (22.0, 37.0), 6.4, 1.8),      # big leaf, up and right
    ((8.0, 22.4), (35.8, 20.0), 5.9, 1.4),       # right leaf
    ((15.5, 19.0), (37.2, 2.2), 6.2, 1.2),       # right leaf hanging down
    ((-6.5, 22.8), (4.4, 2.6), 6.0, -1.2),       # middle leaf hanging down
]
OLIVES = [  # (centre, rx, ry, tilt deg, stalk top on the stem)
    ((-21.5, 10.5), 3.2, 4.2, 8.0, (-24.5, 18.4)),
    ((-14.0, 11.6), 3.1, 3.5, -10.0, (-17.0, 20.8)),
    ((10.0, 12.6), 3.5, 4.5, 0.0, (7.8, 22.2)),
]

RIBBON_COST = 0.10        # ESTIMATE: 30 cm of 3/8 in white satin ribbon off a 100 yd roll (~$9)
GLUE_COST = 0.15          # ESTIMATE: wood-glue sachet (2 ml)
PACK = 0.95               # ESTIMATE: kraft ornament box 4 x 4.5 x 1 in + printed card with placement guide
EXTRAS = (round(RIBBON_COST + GLUE_COST + PACK, 2),
          "white satin ribbon 3/8 in x 30 cm, wood-glue sachet, kraft ornament box + card with placement guide")
# church packs: one shared carton + a glassine sleeve per ornament instead of a box each
PACK_EXTRA_EACH = round(RIBBON_COST + GLUE_COST + 0.20 + 2.50 / 10, 2)     # 10-pack: sleeve $0.20, carton $2.50
PACK25_EXTRA_EACH = round(RIBBON_COST + GLUE_COST + 0.20 + 3.50 / 25, 2)   # 25-pack: carton $3.50
costing.EXTRAS.setdefault(SLUG, EXTRAS)       # runtime only; the coordinator adds the line to costing.py
PONOKO_FLOOR = 50.0


# ------------------------------------------------------------------ olive branch
def _stem_line():
    return LineString(H.open_spline(STEM_PTS, 12))


def _leaf(base, tip, wmax, bend, n=48):
    """Slender olive leaf: a 2.4 mm petiole from the stem, widest about halfway, tapering to a point; the midrib is
    bowed sideways by `bend` mm. The base is snapped onto the stem so every leaf is attached."""
    stem = _stem_line()
    bp = stem.interpolate(stem.project(_pt(base)))
    x0, y0 = bp.x, bp.y
    x1, y1 = tip
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        hw = wmax / 2 * math.sin(math.pi * min(1.0, t ** 1.08)) ** 0.9
        if t < 0.15:
            hw = max(hw, 1.2)                   # petiole >= 2.4 mm
        off = bend * math.sin(math.pi * t)
        cx, cy = x0 + ux * L * t + nx * off, y0 + uy * L * t + ny * off
        left.append((cx + nx * hw, cy + ny * hw))
        right.append((cx - nx * hw, cy - ny * hw))
    return Polygon(left + right[::-1]).buffer(0)


def _pt(xy):
    from shapely.geometry import Point
    return Point(xy)


def _stem():
    pts = list(_stem_line().coords)
    n = len(pts)
    segs = []
    for i in range(n - 1):        # taper 3.0 mm (old wood, lower left) -> 2.4 mm
        w = 3.0 - 0.6 * i / (n - 2)
        segs.append(LineString([pts[i], pts[i + 1]]).buffer(w / 2, quad_segs=6))
    # the stem ends in a small pointed leaf at the lower left, as in the concept
    return unary_union(segs + [_leaf((-33.0, 12.5), (-43.0, -0.5), 5.0, -0.6)])


def branch_parts():
    g = [_stem()]
    g += [_leaf(*lf) for lf in LEAVES]
    for (cx, cy), rx, ry, tilt, top in OLIVES:
        g.append(G.ellipse(cx, cy, rx, ry, res=64, angle=tilt))
        g.append(LineString([(cx, cy + ry * 0.6), top]).buffer(1.1, quad_segs=6))     # 2.2 mm stalk
    return g


def branch_shape():
    shape = unary_union(branch_parts())
    shape = shape.buffer(-1.05, quad_segs=6).buffer(1.05, quad_segs=6)   # drop webs / tips < 2.1 mm
    ps = G.polys(shape)
    shape = max(ps, key=lambda p: p.area)                                 # one piece
    shape = affinity.scale(shape, BS, BS, origin=(0, 0))
    shape = affinity.translate(shape, 0.0, BRANCH_DY)
    return G.drop_small_holes(shape, 6.0).simplify(0.03).buffer(0)


def narrow_gaps(shape, gap=2.0):
    """Area (mm^2) of spaces narrower than `gap` between parts of the branch (closing minus shape)."""
    c = shape.buffer(gap / 2, quad_segs=6).buffer(-gap / 2, quad_segs=6)
    return [q for q in G.polys(c.difference(shape)) if q.area > 0.3]


# ------------------------------------------------------------------ disc + text
def slot():
    return G.rrect(SLOT_W, SLOT_H, SLOT_H / 2 - 0.01, SLOT_X - SLOT_W / 2, SLOT_Y - SLOT_H / 2)


def disc_shape():
    return G.circle(0, 0, R, 180).difference(slot()).buffer(0)


def _chord(y):
    return 2 * math.sqrt(max(R * R - y * y, 0.0))


GAP_MIN = 0.5                                  # smallest clear gap between two thickened letters (mm)
WORD_GAP = 2.4                                 # smallest clear gap between words (mm)
_GLYPHS = {}


def _glyph(ch, cap):
    """(outline at cap height, advance mm) for one character, origin on the baseline at the pen position."""
    key = (ch, round(cap, 3))
    if key not in _GLYPHS:
        g, adv = G._glyph_geom(FONT, ch)
        sc = cap / G._cap_height(FONT)
        g = affinity.scale(g, sc, sc, origin=(0, 0)).buffer(0) if not g.is_empty else g
        _GLYPHS[key] = (g, adv * sc)
    return _GLYPHS[key]


def _layout(s, cap, k, grow):
    """Lay the letters out one by one, condensed by k and thickened by grow, each pushed right just enough to
    keep GAP_MIN of clear space to the previous letter (WORD_GAP after a space), so thickening never fuses
    letters or words."""
    out, pen, prev, need = [], 0.0, None, GAP_MIN
    for ch in s:
        g, adv = _glyph(ch, cap)
        if g.is_empty:
            pen += adv * k
            need = WORD_GAP
            continue
        gg = affinity.translate(affinity.scale(g, k, 1.0, origin=(0, 0)), pen, 0.0)
        bg = gg.buffer(grow, join_style="mitre", mitre_limit=2.0) if grow else gg
        shift = 0.0
        if prev is not None:
            for _ in range(4):
                d = prev.distance(affinity.translate(bg, shift, 0.0))
                if d >= need - 1e-3:
                    break
                shift += need - d + 0.02
        bg = affinity.translate(bg, shift, 0.0)
        out.append(bg)
        pen += adv * k + shift
        prev, need = bg, GAP_MIN
    return unary_union(out)


_GROW = {}


def _grow(s, cap, k):
    """Outward buffer that brings the thinnest stroke of this font at (cap, k) up to STROKE (measured once on a
    reference string with round, diagonal and condensed strokes)."""
    key = (round(cap, 3), round(k, 3))
    if key not in _GROW:
        ref = _layout("DEMAS 0123456789:.", cap, k, 0.0)
        _GROW[key] = max(0.0, (STROKE - min_stroke(ref, 0.2, 3.0)) / 2 + 0.02)
    return _GROW[key]


def fit_line(s, cap0, base_y, max_w, min_cap=6.0, min_k=MIN_K):
    """Bold centred line. Candidates (cap from cap0 down to min_cap, horizontal condensing k from 1 down to
    MIN_K) are tried in order of how far they move from the design (shrinking counts a little less than
    condensing); the first that fits max_w wins. Strokes are thickened to >= STROKE. Returns (geometry, cap, k)."""
    s = " ".join(s.split())
    if not s:
        raise ValueError("empty line")
    cands = []
    cap = cap0
    while cap >= min_cap - 1e-9:
        k = 1.0
        while k >= min_k - 1e-9:
            cands.append(((cap0 - cap) / cap0 + 0.8 * (1.0 - k), cap, k))
            k = round(k - 0.02, 3)
        cap = round(cap - 0.25, 3)
    for _, cap, k in sorted(cands):
        g = _layout(s, cap, k, _grow(s, cap, k))
        minx, _, maxx, _ = g.bounds
        if maxx - minx <= max_w:
            return affinity.translate(g, -(minx + maxx) / 2, base_y), cap, k
    raise ValueError(f"'{s}' does not fit {max_w:.0f} mm at {min_cap} mm caps")


def _width_between(top, bottom):
    return min(_chord(top), _chord(bottom)) - 2 * EDGE


def engraving(name=NAME, date=DATE_LINE, verse=VERSE):
    """Returns (geometry, caps dict, k dict). The name's top edge sits at NAME_TOP; each following line hangs
    LINE_GAP below the one above (> 4 mm, so each line is billed as its own engraving box) and is fitted to the
    disc chord where it actually lands. verse may be empty: that line is then left off."""
    out, caps, ks = [], {}, {}
    top = NAME_TOP
    for key, s in (("name", name), ("date", date), ("verse", verse)):
        if not s or not s.strip():
            continue
        cap0 = LINES[key]
        bottom = top - cap0 - 1.4
        shave = 0.0
        for _ in range(8):
            g, c, k = fit_line(s.upper(), cap0, 0.0, _width_between(top, bottom) - shave, min_k=MIN_KS.get(key, MIN_K))
            g = affinity.translate(g, 0.0, top - g.bounds[3])
            if g.bounds[1] < bottom - 1e-6:
                bottom = g.bounds[1]
                continue
            clear = R - max(math.hypot(x, y) for q in G.polys(g) for x, y in q.exterior.coords)
            if clear >= EDGE - 1e-6:
                break
            shave += 2 * (EDGE - clear) + 0.2          # letter corners reach past the chord: narrow and refit
        else:
            raise ValueError(f"'{s}' does not fit the disc")
        if top < -R + 6:
            raise ValueError("text runs off the disc")
        out.append(g)
        caps[key], ks[key] = c, k
        top = g.bounds[1] - LINE_GAP
    return unary_union(out), caps, ks


def min_stroke(geom, lo=0.5, hi=3.0):
    """Narrowest engraved stroke (mm): largest 2r such that an opening with radius r loses nothing but corner
    tips (< 0.6 mm^2). Same method as kit_ramadan_crescent_countdown / kit_tail_hair_memorial."""
    if geom is None or geom.is_empty:
        return 0.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(14):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


# ------------------------------------------------------------------ parts
def parts(name=NAME, date=DATE_LINE, verse=VERSE):
    eng, caps, ks = engraving(name, date, verse)
    up = (90, 0, 0)
    br = branch_shape()
    disc = Part("disc", DISC, disc_shape(), engrave=eng, poses=[Pose((0.0, td, R), up)],
                note="Birch 3 mm disc, 90 mm round, 11 x 4 mm ribbon slot; engrave the three lines on the top face "
                     "(solid fill). The walnut branch is glued on its upper half.")
    branch = Part("branch", BRANCH, br, poses=[Pose((0.0, 0.0, R), up)],
                  note="Walnut 3.2 mm olive branch (7 leaves, 3 olives), cut only; glued onto the disc.")
    return [disc, branch]


def build(name=NAME, date=DATE_LINE, verse=VERSE):
    """Personalisation builder: the disc (the only part that changes per order)."""
    return [parts(name, date, verse)[0]]


def ribbon():
    """3/8 in satin ribbon: both legs rise from the slot (one in front of the disc, one behind) and meet above."""
    top = R + SLOT_Y + SLOT_H / 2 - 0.5
    zt = top + 70.0
    mat = "paper"
    import r14_xmas as X
    return [
        X.stick("ribbon_front", (SLOT_X, -0.6, top), (SLOT_X - 1.0, td / 2 - 0.6, zt), 9.5, 0.4, mat),
        X.stick("ribbon_back", (SLOT_X, td + 0.6, top), (SLOT_X - 1.0, td / 2 + 0.6, zt), 9.5, 0.4, mat),
        Component("ribbon_thru", "box", (9.5, td + 1.6, 0.5), mat, [Pose((SLOT_X - 4.75 - 1.0 + 1.0, -0.8, top - 0.3))]),
    ]


# ------------------------------------------------------------------ costing (Ponoko-only, $50 floor)
def variable_cost(prod):
    v = 0.0
    det = {}
    for p in prod.parts:
        _, sqft, cut_rate, *_ = costing.RATES[p.material]
        minx, miny, maxx, maxy = p.shape.bounds
        mat = (maxx - minx) * (maxy - miny) / 645.16 / 144 * costing.WASTE * sqft
        cut = p.shape.boundary.length / 25.4 * cut_rate
        eng = costing.engrave_sqin(p.engrave) * costing.ENGRAVE_PER_SQIN
        det[p.name] = dict(mat=mat, cut=cut, eng=eng, cut_in=p.shape.boundary.length / 25.4,
                           sqin=(maxx - minx) * (maxy - miny) / 645.16, eng_sqin=costing.engrave_sqin(p.engrave))
        v += p.qty * (mat + cut + eng)
    return v, det


def ponoko_unit(var, price, n, extras, fee_units=1):
    """Unit cost when n ornaments go to Ponoko in one order ($50 floor), card fee on `price` per payment
    spread over fee_units ornaments."""
    fab = max(var * n, PONOKO_FLOOR) / n
    fee = (price * fee_units * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) / fee_units
    unit = fab + extras + fee
    return fab, fee, unit, (price - unit) / price


HEAD = """Niche-list kit (2026-12, batch 20: baby dedication for non-liturgical churches; build_priority_43 #5, build by 14 Feb 2027 for spring dedication Sundays). Concept: `09_Ideabook/image_queue/out/concept/dedication-sunday-ornament/main.png`.

Design: two layers. A 90 mm birch disc carries the engraving (name 10 mm caps, date and verse 6.5 mm caps, Outfit SemiBold thickened to >= 2.15 mm strokes) and an 11 x 4 mm slot for a 3/8 in white satin ribbon. A walnut olive branch (cut only, 3.2 mm) is glued over the upper half: the stem enters at the lower left, seven slender leaves and three olives on 2.2 mm stalks, measured off the concept. The branch is hand-built geometry (spline stem, lanceolate leaves, elliptical olives); gaps and webs under 2.1 mm are closed / removed so it cuts as one clean piece.

**Vendor split: Ponoko only.** Pololu is closed to new laser projects through the end of 2026, and Ponoko stocks both walnut and birch, so both parts go in one Ponoko order. That is also what keeps the $50 Ponoko order floor from binding: the whole kit (~$9-10 of fabrication) x 10 is well over $50, where the walnut alone (~$4) x 10 would not be. costing.py has no Ponoko route, so it prices both parts on its Pololu-route rates; those rates stand in for Ponoko pricing (ESTIMATE until a real Ponoko quote).

Personalisation: NAME (up to 14 characters, shrinks / condenses, never below 6 mm caps), the dedication date (`DEDICATED {date}`) and an optional, swappable verse reference (e.g. 1 SAM 1:27, PSALM 127:3, JER 1:5; leave it blank to omit the line). No denominational marks."""

TOUCH = [
    ("Per-order name / date / verse -> disc file", "`personalize.py --csv` (automatic)",
     "Failed or too-long text goes to NEEDS_REVIEW.csv; no hand edits"),
    ("Cut + engrave the birch discs, cut the walnut branches", "**Ponoko** (one order per daily batch)",
     "Both parts in one order, so one $50 floor; parts come off the laser finished (no sanding, stain or paint)"),
    ("Ribbon (pre-cut 30 cm), glue sachets, kraft boxes + placement card", "Hardware supplier, drop-shipped",
     "Stock items; to Ponoko if it will insert, otherwise straight to the customer"),
    ("Pack the laser parts", "Ponoko", "Ships flat; church packs ship as one carton"),
    ("Glue the branch on, thread the ribbon", "Customer", "5 minutes + 30 minutes under a book"),
]


def touch_md():
    L = ["## Fulfilment / touch points", "", "| Step | Who | Notes |", "|---|---|---|"]
    L += [f"| {a} | {b} | {c} |" for a, b, c in TOUCH]
    L += ["", "Andrew's hands: none. Orders must be batched (a qty-1 Ponoko order pays the whole $50 floor)."]
    return "\n".join(L) + "\n"


@product
def dedication_sunday_ornament(name=NAME, date=DATE_LINE, verse=VERSE):
    ps = parts(name, date, verse)
    disc, br = ps
    eng, caps, ks = engraving(name, date, verse)
    ms = min_stroke(disc.engrave)
    bw = br.shape.bounds
    H_total = 2 * R
    summary = (f"Baby dedication ornament, 90 mm round x {td + tb:.1f} mm ({90 / 25.4:.1f} in): a birch disc engraved "
               f"\"{name}\" / \"{date}\" / \"{verse}\" with a {bw[2] - bw[0]:.0f} x {bw[3] - bw[1]:.0f} mm walnut "
               f"olive-branch overlay, on a white satin ribbon. 2 laser parts, glued by the customer.")
    prod = Product(
        SLUG, "Dedication Sunday Ornament", PRICE, "family", summary, ps, components=ribbon(),
        camera="front_3q", stand="table", priority=1,
        hardware=["1 x 30 cm white satin ribbon 3/8 in (10 mm), pre-cut (bought by the roll), per ornament",
                  "1 x wood-glue sachet, ~2 ml (Titebond II or similar)",
                  "1 x printed card with a 1:1 placement guide for the branch"],
        assembly=[
            "Lay the birch disc face up on the printed card's placement guide (the disc's outline is printed 1:1).",
            "Turn the walnut olive branch over and put small dots of glue on the stem and the middle of each leaf and "
            "olive (keep 2 mm away from the edges so nothing squeezes out).",
            "Place the branch on the disc where the guide shows it: the stem enters at the lower left, the leaves "
            "fan across the top, and the ribbon slot stays clear. Press for a minute, wipe any squeeze-out with a "
            "damp cloth, and leave it flat under a book for 30 minutes.",
            "Push the ribbon through the slot, bring the ends together and tie a knot or a bow about 8 cm up.",
            "Hang it on the nursery wall or the tree, or stand it on a shelf.",
        ],
        sample_text=f"{name} / {date} / {verse}",
        personalization=("NAME (up to 14 characters), dedication date (DEDICATED M.D.YYYY) and an optional verse "
                         "reference (up to 14 characters, e.g. 1 SAM 1:27, PSALM 127:3; blank = no verse line)."),
    )
    var, det = variable_cost(prod)
    fee1 = PRICE * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    rows = []
    for n in (1, 6, 10, 25):
        fab, fee, unit, m = ponoko_unit(var, PRICE, n, EXTRAS[0])
        rows.append(f"| {n} | ${fab:.2f} | ${unit:.2f} | {'**' if n == 10 else ''}{m * 100:.1f}%{'**' if n == 10 else ''} |")
    p50 = (var + EXTRAS[0] + costing.PAYMENT_FEE[1]) / (0.5 - costing.PAYMENT_FEE[0])
    pk = []
    for n, price, ex in ((10, PACK10_PRICE, PACK_EXTRA_EACH), (25, PACK25_PRICE, PACK25_EXTRA_EACH)):
        each = price / n
        fab, fee, unit, m = ponoko_unit(var, each, n, ex, fee_units=n)
        pk.append(f"| {n}-pack | ${price:.0f} (${each:.2f} each) | ${fab:.2f} | ${ex:.2f} | ${unit:.2f} | **{m * 100:.1f}%** |")
    d, b = det["disc"], det["branch"]
    cost_md = "\n".join([
        "## Price and margin (ESTIMATE, Ponoko-only with the $50 order floor)", "",
        f"Retail ${PRICE:.0f} (niche $20-35, median $27.50; Etsy/Walmart dedication pieces $20-32).", "",
        f"Variable fabrication per ornament ${var:.2f}: disc ${d['mat'] + d['cut'] + d['eng']:.2f} (sheet "
        f"{d['sqin']:.1f} sq in ${d['mat']:.2f}, cut {d['cut_in']:.1f} in ${d['cut']:.2f}, engraving {d['eng_sqin']:.2f} "
        f"sq in ${d['eng']:.2f}); branch ${b['mat'] + b['cut']:.2f} (sheet {b['sqin']:.1f} sq in ${b['mat']:.2f}, cut "
        f"{b['cut_in']:.1f} in ${b['cut']:.2f}). Extras ${EXTRAS[0]:.2f}, card fee ${fee1:.2f}.", "",
        "| Ornaments per Ponoko order | Fabrication per ornament (floor applied) | Unit cost | Margin |",
        "|---|---|---|---|", *rows, "",
        f"Price for exactly 50% at batch 10: ${p50:.2f}. The floor stops binding at "
        f"{math.ceil(PONOKO_FLOOR / var)} ornaments per order.", "",
        "### Church packs (one payment, one carton, glassine sleeve per ornament)", "",
        "| Pack | Price | Fab each | Extras each | Unit cost | Margin |", "|---|---|---|---|---|---|", *pk, "",
        "The niche's church-bulk band ($8-12 each) is NOT reachable at these rates: fabrication alone is "
        f"${var:.2f} per ornament.",
    ])
    lettering = (f"**Lettering:** Outfit SemiBold through geom.FONTS. Name {caps.get('name', 0):.2f} mm caps "
                 f"(x{ks.get('name', 1):.2f}), date {caps.get('date', 0):.2f} mm (x{ks.get('date', 1):.2f}), verse "
                 f"{caps.get('verse', 0):.2f} mm (x{ks.get('verse', 1):.2f}). Thinnest engraved stroke measured: "
                 f"{ms:.2f} mm.")
    prod.process_notes = HEAD + "\n\n" + lettering + "\n\n" + cost_md + "\n\n" + touch_md()
    prod._var, prod._det, prod._min_stroke, prod._caps = var, det, ms, (caps, ks)
    return prod
