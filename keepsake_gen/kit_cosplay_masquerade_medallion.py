"""Niche-list kit (2026-12): cosplay masquerade contest medallion, "BEST IN SHOW" / "MASQUERADE 2027".

Concept: 09_Ideabook/image_queue/out/concept/cosplay-masquerade-medallion/main.png - a round engraved birch disc
with a hanging tab and ribbon slot at the top, a raised gold mirror acrylic masquerade mask (swept wing curls,
fleur crest, almond eye holes) glued on its upper half, engraved scroll flourishes round the mask and under the
text, two bold lines of text below the mask, hung from a burgundy satin neck ribbon. MODEL_QUEUE row 73
(build_priority_61 rank 2). Buyers: convention masquerade organisers ordering category sets.

READABILITY RULES (same as drive-safe-keychain): engraved strokes >= 2 mm and every gap inside the text >= 1.5 mm
(counters, slots, letter / line spacing). Three stacked bars (E, B, S) then need ~9.2 mm of letter height, so the
text is ALL CAPS at 9.3 mm, set letter by letter 1.6 mm apart, using the drive-safe glyph set (Outfit SemiBold
thickened, own flat-topped A) plus our own open-top 4 here (Outfit's closed 4 cannot open to 1.5 mm). At that
size "MASQUERADE 2027" is 137 mm and "CRAFTSMANSHIP" 120 mm wide, so: each field wraps at a word break when it is
wider than its chord, and the disc is 128 mm (concept spec 85, planning 109-121). Lines sit 4.2 mm apart so
each is its own engraving block (costing.engrave_sqin merges blocks closer than 4 mm into one bounding box).

Two laser parts + bought ribbon:
  disc    Baltic birch 3 mm, 128 mm disc + top tab with a 25 x 4 mm ribbon slot. Engraved: text + a flourish
          under it (3-line layouts).
  mask    Gold mirror acrylic 3 mm, ~90 x 42 mm masquerade mask (70% of the disc width, >= 4 mm inside the rim),
          cut only; stuck on with 6 foam adhesive dots.
  ribbon  bought 7/8 in (22 mm) burgundy satin V-neck medal ribbon, ends factory-sewn into a loop; it goes on
          the slot with a lark's-head knot (no sewing by us or the customer).

Vendor: Ponoko only, both parts on one order (one $50 floor). costing.py has no Ponoko route; its Pololu-route
rates are the Ponoko proxy (gold mirror acrylic rate ESTIMATE).
World: the medallion standing on a table, front toward -Y, mm, disc centre at height R.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import costing
import geom as G
import kit_drive_safe_keychain as K
import r12_corp as RC
import r13_xmas_a as XA
import r14_xmas as X
from model import Component, Part, Pose, Product
from products import product

SLUG = "cosplay-masquerade-medallion"
AWARD, EVENT = "BEST IN SHOW", "MASQUERADE 2027"
LONG_AWARD = "BEST CRAFTSMANSHIP"
DISC_MAT, MASK_MAT = "birch_3", "acrylic_gold_3"
TD, TM = 3.0, 3.0
CAP = K.CAP                     # 9.3 mm ALL CAPS (E/B/S need it for 2 mm strokes + 1.5 mm gaps)
STROKE, GAP = 2.0, 1.5          # engraving rules
LETTER_GAP, SPACE = K.LETTER_GAP, K.SPACE
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ,.'-"   # no & ! ? (gaps cannot open to 1.5 mm at 9.3 mm)
MAX_LEN = 20

# ------------------------------------------------------------------ layout (disc-local mm, disc centre = origin)
R = 64.0                        # 128 mm disc
EDGE = 3.0                      # text / flourish clearance to the disc edge
TAB_W, TAB_H = 34.0, 13.0       # top tab: width, height above the disc
SLOT_W, SLOT_H = 25.0, 4.0      # ribbon slot (7/8 in = 22 mm ribbon, doubled through the slot)
SLOT_Y = R + 5.5                # slot centre
MASK_CLEAR = 4.2                # mask to first text line
BOTTOM_CLEAR = 14.0             # lowest engraving to the disc bottom (short layouts)
LINE_GAP = 4.2                  # between text lines (> 4 mm: each line its own engraving block)

# ------------------------------------------------------------------ price + extras (ESTIMATES)
PRICE = 34.0                    # single (research retail $29, ceiling $36)
RIBBON = 0.50                   # 7/8 in burgundy satin V-neck medal ribbon, sewn loop (100-pack ~$45-55)
DOTS = 0.08                     # 6 x 1/4 in double-sided foam adhesive dots
BOX_1 = 1.10                    # single: kraft medal box 5.5 x 6 x 1 in + insert card
SLEEVE = 0.25                   # pack: cello sleeve per medallion
CARTON_6, CARTON_12 = 1.60, 2.40   # pack carton + category card
FLOOR = 50.0                    # Ponoko per-order minimum
EXTRAS = (round(RIBBON + DOTS + BOX_1, 2),
          "7/8 in burgundy satin V-neck medal ribbon (sewn loop), 6 foam adhesive dots, kraft medal box + card")
PACK_6 = ["BEST IN SHOW", "BEST CRAFTSMANSHIP", "JUDGES' CHOICE", "1ST PLACE", "2ND PLACE", "3RD PLACE"]
PACK_12 = PACK_6 + ["BEST PRESENTATION", "PEOPLE'S CHOICE", "BEST NOVICE", "BEST JOURNEYMAN", "BEST MASTER",
                    "HONORABLE MENTION"]
PRICE_6, PRICE_12 = 195.0, 379.0   # $32.50 / $31.58 each
TWO_LINE = 2.0                  # single: +$2 when the award wraps to two lines (4-line layout)


min_stroke = K.min_stroke       # engraved strokes (mm)
min_gap = K.min_gap             # unengraved gaps inside the text (mm)
min_web = K.min_web             # cut material (mm)


# ------------------------------------------------------------------ smooth curve helpers
def chaikin(pts, n=4, closed=True):
    for _ in range(n):
        out, m = [], len(pts)
        if not closed:
            out.append(pts[0])
        for i in range(m if closed else m - 1):
            a, b = pts[i], pts[(i + 1) % m]
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        if not closed:
            out.append(pts[-1])
        pts = out
    return pts


def sm_poly(pts, n=4):
    return Polygon(chaikin(pts, n)).buffer(0)


def sm_stroke(pts, w0, w1=None, n=4):
    """Smooth open stroke, width tapering from w0 to w1."""
    p = chaikin(pts, n, closed=False)
    w1 = w0 if w1 is None else w1
    L = len(p)
    return unary_union([LineString([p[i], p[i + 1]]).buffer((w0 + (w1 - w0) * i / max(L - 2, 1)) / 2, quad_segs=6)
                        for i in range(L - 1)])


def mirror(g):
    return unary_union([g, affinity.scale(g, -1, 1, origin=(0, 0))])


# ------------------------------------------------------------------ mask (gold mirror acrylic)
TEARS = True                    # teardrop cut-outs in the wings (the concept's filigree holes)


def mask_raw():
    """Masquerade mask, own geometry, drawn at final size (88 mm wide, cheeks' lowest point at y = 0): a band with
    almond eye holes, a wing curl at each outer top corner that rolls inward, a feather scroll on each wing, a
    fleur crest (pointed centre leaf + two curled side leaves) and a teardrop cut-out in each wing. The
    silhouette is domed (crest highest, curls lower at the sides) so the whole mask fits inside the disc rim."""
    band = sm_poly([(0, 20.5), (10, 21.5), (22, 23.2), (32, 23.0), (38.5, 20.8), (43.4, 17.0), (44.2, 12.0), (41, 6.5),
                    (34, 1.8), (27, 0.2), (20, -0.4), (13, 1.0), (7, 4.0), (0, 5.8),
                    (-7, 4.0), (-13, 1.0), (-20, -0.4), (-27, 0.2), (-34, 1.8), (-41, 6.5), (-44.2, 13.5),
                    (-43.4, 17.0), (-38.5, 20.8), (-32, 23.0), (-22, 23.2), (-10, 21.5)])
    curl = sm_stroke([(42.8, 17.0), (41.4, 23.4), (37.8, 27.4), (33.2, 28.0), (30.4, 26.0), (31.6, 23.6)], 4.2, 2.8)
    feather = sm_stroke([(20, 22), (23.5, 27), (26.5, 31), (25.8, 34.5), (22.6, 35), (21.8, 32.6)], 3.6, 2.6)
    side = sm_stroke([(3, 21), (5.5, 28), (9.5, 34), (13.5, 36.5), (15.2, 33.6)], 3.6, 2.6)
    crest = sm_poly([(0, 18), (3.6, 26), (4.0, 33), (2.4, 38.5), (0, 42.5), (-2.4, 38.5), (-4.0, 33), (-3.6, 26)], 3)
    g = unary_union([band, mirror(curl), mirror(feather), mirror(side), crest])
    g = g.buffer(0.6, quad_segs=6).buffer(-0.6, quad_segs=6)
    eye = sm_poly([(6, 11), (11, 15.6), (19, 17.4), (27, 16.4), (32, 13.6), (26.5, 9.4), (17.5, 7.8), (10.5, 8.6)])
    tear = sm_poly([(36.2, 18.6), (39.6, 17.8), (40.4, 13.4), (38.4, 9.6), (35.8, 13.4)], 3)
    holes = mirror(eye).union(mirror(tear)) if TEARS else mirror(eye)
    return g.difference(holes).buffer(0)


MASK_BOTTOM = 16.5              # cheeks' lowest point above the disc centre (sized for the 4-line layout)
MASK_RIM_CLEAR = 4.0            # mask to the disc rim / tab


def mask_shape():
    """Placed on the disc, centred on x = 0, cheeks at MASK_BOTTOM; raises if it comes within
    MASK_RIM_CLEAR of the rim."""
    m = mask_raw()
    m = affinity.translate(m, 0, MASK_BOTTOM - m.bounds[1]).simplify(0.03).buffer(0)
    if not G.circle(0, 0, R - MASK_RIM_CLEAR, 180).contains(m):
        raise ValueError("mask comes within 4 mm of the disc rim")
    return m


# ------------------------------------------------------------------ disc (birch)
def disc_outline():
    disc = G.circle(0, 0, R, 180)
    tab = G.rrect(TAB_W, TAB_H + 8.0, 5.0, -TAB_W / 2, R - 8.0, res=10)
    g = unary_union([disc, tab]).buffer(2.0, quad_segs=8).buffer(-2.0, quad_segs=8)   # fillet the tab's neck
    return g


def slot_shape():
    return G.rrect(SLOT_W, SLOT_H, SLOT_H / 2 - 0.01, -SLOT_W / 2, SLOT_Y - SLOT_H / 2, res=8)


def disc_shape():
    return disc_outline().difference(slot_shape())


# ------------------------------------------------------------------ lettering
def glyph_4():
    """Our own open-top 4 (Outfit's closed triangle cannot open to 1.5 mm): a short left stroke from the top
    down to the crossbar, a full-height right stem, the crossbar; the gap between the strokes stays open."""
    s = 2.1
    y0, y1 = -0.3, CAP + 0.3
    yb = 0.28 * CAP
    left = Polygon([(0, yb), (s, yb), (s + 0.9, y1), (0.9, y1)])      # leans right a little toward the top
    stem = box(5.0, y0, 5.0 + s, y1)                                  # >= 2 mm clear of the left stroke
    bar = box(0, yb, 8.3, yb + s)
    return XA.smooth(unary_union([left, stem, bar]).buffer(0), 0.3)


_G4 = []


def glyph(ch):
    if ch == "4":
        if not _G4:
            g = glyph_4()
            if K._gap_fails(g, GAP):
                raise ValueError("'4' has a gap under 1.5 mm")
            _G4.append(g)
        return _G4[0]
    return K.glyph(ch)


def clean(s):
    return " ".join((s or "").upper().split())


def line_geom(s):
    """One ALL CAPS line set letter by letter from x = 0 on baseline 0. Returns (geometry, width)."""
    bad = sorted({c for c in s if c not in CHARS})
    if bad:
        raise ValueError(f"character(s) {''.join(bad)!r} not offered (gaps would close at {CAP} mm)")
    x, out, prev = 0.0, [], False
    for ch in s:
        if ch == " ":
            x += SPACE
            continue
        g = glyph(ch)
        g = affinity.translate(g, x + (LETTER_GAP if prev else 0.0) - g.bounds[0], 0)
        out.append(g)
        x, prev = g.bounds[2], True
    return unary_union(out), x


def chord(y_lo, y_hi):
    """Usable width of the disc between heights y_lo..y_hi, EDGE clear of the rim."""
    yy = max(abs(y_lo), abs(y_hi)) if y_lo * y_hi > 0 else 0.0
    r = R - EDGE
    return 2 * math.sqrt(max(r * r - yy * yy, 0.0))


def text_top():
    return mask_shape().bounds[1] - MASK_CLEAR


def split_lines(s, y_top):
    """The field on one line if it fits its chord, else wrapped at the word break that keeps both halves
    narrowest (2 lines). Returns [(text, geometry, width)]. Raises if it cannot fit."""
    s = clean(s)
    if not s:
        return []
    if len(s) > MAX_LEN:
        raise ValueError(f"'{s}' is longer than {MAX_LEN} characters")
    g, w = line_geom(s)
    if w <= chord(y_top - CAP - 1.0, y_top):
        return [(s, g, w)]
    words = s.split(" ")
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        ga, wa = line_geom(a)
        gb, wb = line_geom(b)
        if best is None or max(wa, wb) < best[0]:
            best = (max(wa, wb), [(a, ga, wa), (b, gb, wb)])
    if best is None:
        raise ValueError(f"'{s}' is {w:.1f} mm wide and has no word break")
    return best[1]


def text_block(award=AWARD, event=EVENT):
    """Award field, then event / year field, below the mask; each line centred, LINE_GAP apart. Every line
    must fit the disc's chord at its height (EDGE clear). Returns (geometry, [(text, width)], bottom y)."""
    y = text_top()
    out, info = [], []
    for field in (award, event):
        for s, g, w in split_lines(field, y):
            g = affinity.translate(g, -w / 2, y - g.bounds[3])       # line top (real glyph bounds) at y
            lo = g.bounds[1]
            if w > chord(lo, y) + 1e-6:
                raise ValueError(f"'{s}' is {w:.1f} mm wide; the disc allows {chord(lo, y):.1f} mm at that height")
            out.append(g)
            info.append((s, round(w, 1)))
            y = lo - LINE_GAP
    if not out:
        raise ValueError("no text")
    g = unary_union(out)
    # short layouts: move the block (and the flourish under it) down to share the free space evenly
    foot = (LINE_GAP + 10.0) if len(out) <= 3 else 0.0
    slack = (g.bounds[1] - foot) - (-(R - BOTTOM_CLEAR))
    for k in (0.5, 0.35, 0.2, 0.0):
        d = max(slack * k, 0.0)
        gg = affinity.translate(g, 0, -d)
        if all(G.polys(gl) and True for gl in [gg]) and all(
                (p.bounds[2] - p.bounds[0]) <= chord(p.bounds[1], p.bounds[3]) + 1e-6
                for p in [affinity.translate(o, 0, -d) for o in out]):
            return gg, info, gg.bounds[1]
    return g, info, g.bounds[1]


# ------------------------------------------------------------------ engraved flourishes (strokes 2.2 mm)
FW = 2.5


def bottom_flourish(cx, cy):
    """Bottom ornament: a centre drop with a swoosh either side ending in a dot (the concept's flourish under
    the text, kept compact: it bills as its bounding box)."""
    drop = sm_poly([(0, 3.6), (1.7, 0.8), (1.2, -2.0), (0, -3.6), (-1.2, -2.0), (-1.7, 0.8)], 3)
    arm = unary_union([sm_stroke([(5.0, 0.6), (8.2, -1.3), (11.5, -0.9), (13.0, 0.2)], FW + 0.3, FW),
                       G.circle(13.4, 0.9, 1.9, 24)])
    return affinity.translate(unary_union([drop, mirror(arm)]), cx, cy)


def flourishes(text_bottom, nlines=3):
    """The flourish under the text (3-line layouts only; a 4-line layout has no room for it). The concept's
    small scrolls beside the mask and the crest are left off: the 88 mm mask fills that space, and they read
    as squiggles at 2 mm strokes (~0.45 sq in each)."""
    m = mask_shape()
    out = []
    if nlines <= 3:
        out.append(bottom_flourish(0.0, text_bottom - LINE_GAP - 5.0))
    lim = G.circle(0, 0, R - EDGE, 180)
    keep = [p for p in out if lim.contains(p) and p.distance(m) >= 2.0]
    return unary_union(keep) if keep else Polygon()


def engraving(award=AWARD, event=EVENT):
    txt, info, yb = text_block(award, event)
    fl = flourishes(yb, len(info))
    m = mask_shape()
    if txt.distance(m) < 3.0 - 1e-6:
        raise ValueError("text comes within 3 mm of the mask")
    if not G.circle(0, 0, R - EDGE, 180).contains(txt):
        raise ValueError("text comes within 3 mm of the disc edge")
    if not fl.is_empty and fl.distance(txt) < LINE_GAP - 1e-6:
        fl = unary_union([p for p in G.polys(fl) if p.distance(txt) >= LINE_GAP])
    return unary_union([txt, fl]), info, txt


# ------------------------------------------------------------------ parts / 3D
CY = R                           # disc centre height (bottom of the disc on the table)
UP = (90, 0, 0)


def parts(award=AWARD, event=EVENT):
    eng, info, _ = engraving(award, event)
    disc = Part("disc", DISC_MAT, affinity.translate(disc_shape(), 0, CY),
                engrave=affinity.translate(eng, 0, CY), poses=[Pose((0.0, 0.0, 0.0), UP)],
                note=f"Baltic birch 3 mm disc {2 * R:.0f} mm with the top tab and a {SLOT_W:.0f} x {SLOT_H:.0f} mm "
                     "ribbon slot; award + event lines and scroll flourishes engraved.")
    mask = Part("mask", MASK_MAT, affinity.translate(mask_shape(), 0, CY), poses=[Pose((0.0, -TD, 0.0), UP)],
                note="Gold mirror acrylic 3 mm masquerade mask, ~90 x 42 mm (cut only); stuck on the disc with foam "
                     "adhesive dots, centred above the text, >= 4 mm inside the rim.")
    return [disc, mask], info


def build(award=AWARD, event=EVENT):
    """personalize.py builder: returns the parts (the disc carries the text)."""
    return parts(award, event)[0]


def ribbon():
    """Lark's-head through the slot: the sewn loop wraps the slot bar, both legs rise behind the tab and lean
    back, burgundy satin 22 mm."""
    zt = CY + SLOT_Y
    mat = "velvet"
    z0 = zt + SLOT_H / 2
    top = z0 + 70.0
    return [
        X.stick("ribbon_left", (-6.0, TD / 2, z0), (-14.0, 22.0, top), 22.0, 0.5, mat),
        X.stick("ribbon_right", (6.0, TD / 2, z0), (14.0, 22.0, top), 22.0, 0.5, mat),
        Component("ribbon_wrap_front", "box", (22.0, 0.5, R + TAB_H - SLOT_Y + 0.5), mat,
                  [Pose((-11.0, -0.6, CY + SLOT_Y - SLOT_H / 2))]),
        Component("ribbon_wrap_back", "box", (22.0, 0.5, R + TAB_H - SLOT_Y + 0.5), mat,
                  [Pose((-11.0, TD + 0.1, CY + SLOT_Y - SLOT_H / 2))]),
    ]


# ------------------------------------------------------------------ costing with the Ponoko floor
def laser_cost_parts(ps):
    """Variable laser $ per medallion (Pololu-route rates as the Ponoko proxy), parts list."""
    class _P:
        parts = ps
    return sum(v for _, v, _, _ in RC._part_rows(_P))


def detail(ps):
    rows = []
    for route, v, mat, p in RC._part_rows(type("P", (), {"parts": ps})):
        minx, miny, maxx, maxy = p.shape.bounds
        rows.append(dict(part=p.name, material=mat, w=maxx - minx, h=maxy - miny,
                         cut_in=p.shape.boundary.length / 25.4, eng=costing.engrave_sqin(p.engrave), cost=v))
    return rows


def unit_laser(award, event=EVENT):
    return laser_cost_parts(build(award, event))


def sku_rows():
    """[(name, price, medallions per sale, extras per sale, laser $ per sale)]"""
    v_def, v_long = unit_laser(AWARD), unit_laser(LONG_AWARD)
    v6 = sum(unit_laser(a) for a in PACK_6)
    v12 = sum(unit_laser(a) for a in PACK_12)
    return [("Single (BEST IN SHOW)", PRICE, 1, RIBBON + DOTS + BOX_1, v_def),
            ("Single (BEST CRAFTSMANSHIP) at $34", PRICE, 1, RIBBON + DOTS + BOX_1, v_long),
            ("Single (BEST CRAFTSMANSHIP) +$2 two-line award", PRICE + TWO_LINE, 1, RIBBON + DOTS + BOX_1, v_long),
            ("6-pack (category set)", PRICE_6, 6, 6 * (RIBBON + DOTS + SLEEVE) + CARTON_6, v6),
            ("12-pack (category set)", PRICE_12, 12, 12 * (RIBBON + DOTS + SLEEVE) + CARTON_12, v12)]


def margins(sales=10):
    out = []
    for name, price, n, ex, v in sku_rows():
        fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
        laser = max(v * sales, FLOOR) / sales
        cost = laser + ex + fee
        out.append(dict(name=name, price=price, n=n, extras=ex, laser=v, fee=fee, cost=cost,
                        margin=(price - cost) / price, floor=v * sales < FLOOR,
                        m1=(price - (max(v, FLOOR) + ex + fee)) / price))
    return out


def floor_notes():
    L = ["## Ponoko floor and SKU margins (ESTIMATE, Pololu-route rates as the Ponoko proxy)", "",
         "Batch = 10 sales on one Ponoko order. Laser $ is per sale (per medallion for singles, the whole set for "
         "packs, each medallion with its own category line).", "",
         "| SKU | Price | Medallions | Laser $ / sale | Extras | Card fee | Floor binds at 10? | Cost / sale | Margin @10 | qty 1 alone |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in margins(10):
        L.append(f"| {r['name']} | ${r['price']:.0f} | {r['n']} | ${r['laser']:.2f} | ${r['extras']:.2f} | "
                 f"${r['fee']:.2f} | {'YES' if r['floor'] else 'no'} | ${r['cost']:.2f} | **{r['margin'] * 100:.1f}%** | "
                 f"{r['m1'] * 100:.0f}% |")
    v = unit_laser(AWARD)
    L += ["", f"The $50 floor binds below {math.ceil(FLOOR / v)} medallions per order ({FLOOR:.0f} / {v:.2f}); a batch of 10 "
          "singles is well over it. A single cut alone pays the whole $50 (loss): batch singles weekly or ride a "
          "combined Ponoko order.", ""]
    return "\n".join(L)


HEAD = """Niche-list kit (2026-12): cosplay masquerade contest medallion (build_priority_61 rank 2; no direct comp - ribbons and stock trophies; research retail $29, ceiling $36). Buyers: convention masquerade organisers ordering category sets. Concept: `09_Ideabook/image_queue/out/concept/cosplay-masquerade-medallion/main.png`. MODEL_QUEUE row 73.

Design: a 128 mm Baltic birch disc with a top tab and a 25 x 4 mm ribbon slot; a 90 mm gold mirror acrylic masquerade mask (inward-rolling wing curls, feather scrolls, fleur crest, almond eyes, teardrop cut-outs) stuck on its upper half, at least 4 mm inside the rim; an engraved flourish under the text (3-line layouts); the concept's small side scrolls are left off (the bigger mask fills that space); the award line and the event / year line engraved below the mask; a burgundy 7/8 in satin V-neck medal ribbon on the slot with a lark's-head knot.

Engraving: ALL CAPS 9.3 mm, set letter by letter 1.6 mm apart (drive-safe glyph set: Outfit SemiBold thickened to >= 2 mm strokes, own flat-topped A; own open-top 4 here). Every gap in the text >= 1.5 mm (`min_gap()`). A field wider than its chord wraps at a word break ("MASQUERADE" / "2027", "BEST" / "CRAFTSMANSHIP"). The concept's mixed case and 85 mm disc cannot hold the text under these rules; the disc is 128 mm, sized for "CRAFTSMANSHIP" (120 mm). The concept's thin engraved rim circle is left off: a 2 mm ring bills as ~6.5 sq in under the bounding-box engraving rule (~$6.5), which the price cannot carry.

**Vendor: Ponoko only, one order.** Birch disc (cut + engrave) and gold mirror acrylic mask (cut) on a single Ponoko order. Pololu is closed to new laser projects through 2026; costing.py has no Ponoko route, so both parts use the Pololu-route rates as the Ponoko proxy (gold mirror acrylic ESTIMATE). The table below still applies costing.py's Pololu minimums; the Ponoko-floor table after it is the one to use."""

TOUCH = [
    ("Cut + engrave the birch discs; cut the gold mirror masks", "Fabricator (Ponoko, one order)",
     "Batch 10+ medallions (a pack counts its medallions) so the $50 floor never binds"),
    ("Pack: disc + mask + adhesive dots + ribbon (single: kraft medal box; packs: cello sleeve each in one carton)",
     "Ponoko (or a pack-out service)", "Ribbons and dots drop-shipped to the packer"),
    ("Per-order award + event lines -> disc file", "personalize.py (automatic)", "One CSV row per medallion"),
    ("Stick the mask on; lark's-head the ribbon onto the slot", "Customer (organiser)", "2 minutes per medallion"),
]


@product
def cosplay_masquerade_medallion():
    ps, info = parts()
    b = ps[0].shape.bounds
    Hh = b[3] - b[1]
    prod = Product(
        SLUG, "Cosplay Masquerade Medallion", PRICE, "award",
        f"Contest medallion {2 * R:.0f} x {Hh:.0f} x {TD + TM:.0f} mm: a birch disc with a ribbon tab, a raised gold mirror "
        f"acrylic masquerade mask, scroll flourishes and \"{AWARD}\" / \"{EVENT}\" engraved, on a burgundy satin neck "
        "ribbon. 2 laser parts; the organiser sticks the mask on and knots the ribbon.",
        ps, components=ribbon(), camera="front_3q", stand="table", priority=1,
        hardware=["1 x 7/8 in (22 mm) burgundy satin V-neck medal ribbon, ends factory-sewn into a loop (bought)",
                  "6 x 1/4 in double-sided foam adhesive dots (on a backing card)"],
        assembly=[
            "Peel the protective film off both sides of the gold mirror mask.",
            "Press the six adhesive dots onto the back of the mask: one on each cheek, one under each wing curl, one "
            "under the crest, one on the nose bridge.",
            "Lay the mask on the disc centred above the text, crest pointing at the ribbon tab, with an even ~4 mm of "
            "birch showing outside each wing curl; press firmly for 30 seconds.",
            "Ribbon: push the sewn loop of the ribbon through the slot from the front, pass the whole ribbon (the neck "
            "end) through that loop and pull it snug round the slot bar (a lark's-head knot). No sewing.",
        ],
        sample_text=f"{AWARD} / {EVENT}",
        personalization="ALL CAPS. Award line (e.g. BEST IN SHOW, BEST CRAFTSMANSHIP, JUDGES' CHOICE, 1ST PLACE) and "
                        "event / year line (e.g. MASQUERADE 2027), max 20 characters each; a line wider than the disc "
                        "wraps at a word break; a word too wide for the disc goes to review.",
    )
    prod._hw_cost = RIBBON + DOTS
    prod._lines = info
    prod = XA.finish(prod, PRICE, HEAD, TOUCH, box=BOX_1,
                     market="no direct comp; research retail $29, ceiling $36; singles $34 (+$2 two-line award), packs $195 / 6 and $379 / 12",
                     hw_note="(ribbon + adhesive dots) ")
    prod.process_notes = prod.process_notes.rstrip() + "\n\n" + floor_notes()
    return prod
