"""Niche kit (military families): PCS duty-station signpost (MODEL_QUEUE row 101, build_priority_70 row 19).

Concept: 09_Ideabook/image_queue/out/concept/pcs-duty-station-signpost/main.png: a tall round-topped walnut post on
a wall, a keyhole near the top (screw head showing), the family name engraved down it in stacked capitals
(THE OKAFORS), and four birch arrows seated in notches in the post's edges, pointing left / right / left / right,
each engraved with a town and year (SAN ANTONIO 2014 / NORFOLK 2016 / TACOMA 2019 / HONOLULU 2024).
No branch insignia, unit crests or trademarked names anywhere.

Construction (laser only, no glue, nothing done by us after the laser):
  post   walnut 3.2, 66 wide, round top (R33), height from the arrow count (~350 mm for 4). Keyhole near the top,
         the family name engraved down it (stacked heavy capitals, 16 mm shrinking to 12 mm), and at each arrow
         row a shallow tail notch + dovetail mortise in the post edge (left edge for left arrows, right for right).
  arrow  birch 3 x 2-4, 208 x 92 (62 mm body, 92 mm head) + a notched tail (4 mm tongue, 6 mm narrower each
         side) and a 12 mm dovetail tenon. TOWN YEAR engraved in heavy condensed capitals (16 mm, shrinking to
         11 mm to fit 156 mm). The tenon presses into the post's mortise from the
         front, coplanar with the post (jigsaw-puzzle joint): it carries the arrow's weight in the plane and
         is a kerf-compensated press fit (tenon flanks +0.05 mm a side). Direction alternates automatically,
         the first (top) arrow pointing left as in the concept.
Bought: #6 pan-head screw + wall anchor (keyhole), clear felt dots (2 behind the post foot, 1 behind each arrow
head), flat mailer, printed assembly card.
Display: wall only. Hang the post's keyhole on the screw (head 6 mm proud of the wall, as in the concept); the felt
dots keep the whole sign flat and parallel to the wall. Indoor use.

Lettering engine (glyph / run / flat_line / candidates) and min_stroke / min_gap / min_web are imported from
award_plaque_common.py (read-only use). Cost method copied from kit_golden_spike_layout_plaque.py.
Billing note (costing.engrave_sqin): each engraved cluster (glyphs closer than 4 mm, i.e. touching after a 2 mm
buffer) is billed by its bounding box + 2 mm all round. So the stacked name letters are set 4.6 mm apart: each
letter is its own small box (an I or T is billed narrow, not the full column width); the arrow words are separated
by a >= 4.7 mm word space, so each word is its own box too. Heavy lettering: Outfit Bold, condensed (x0.62 arrows,
x0.86 name) and emboldened to 2.4 / 2.6 mm strokes; any glyph whose counters or crotches would close under
1.55 mm is widened in steps (A, K, M, N, R, V, W mostly) until they clear.

World: post centred on x = 0, bottom at z = 0, the wall plane at y = 0; parts stand on FELT mm felt dots, front
toward -Y, mm.
"""
import math
import os
import re
import sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from award_plaque_common import (candidates, glyph, line_width, flat_line, min_gap, min_stroke,  # noqa: E402,F401
                                 min_web, norm)
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "pcs-duty-station-signpost"
NAME = "The Okafors"                                                     # concept text
ARROWS = ("San Antonio 2014", "Norfolk 2016", "Tacoma 2019", "Honolulu 2024")
LONG = dict(name="The Montgomeries",
            arrows=("Kaiserslautern 2026", "Washington DC 2020", "Mountain Home 2022", "Virginia Beach 2028"))
LONG6 = dict(name=LONG["name"], arrows=LONG["arrows"] + ("Kaiserslautern 2028", "Colorado Spgs 2024"))
MIN_ARROWS, MAX_ARROWS = 2, 4           # 5 arrows needs $129+ (over the $124 ceiling) with the chunky arrows
NAME_MAX, TOWN_MAX = 16, 14            # characters (name incl. spaces; town before the year)
PRICES = {2: 109, 3: 109, 4: 109}
PRICE = PRICES[4]
CEILING = 124.0

MP, MA = "walnut_3", "birch_3"         # both have costing.py rates (Pololu-route proxy for Ponoko)
tp, ta = T(MP), T(MA)

# ------------------------------------------------------------------ dimensions (mm)
POST_W, POST_R, POST_BR = 66.0, 33.0, 2.0
TOP = 56.0                             # post top -> first arrow head top
BOT = 22.0                             # last arrow head bottom -> post bottom
PITCH, PITCH_MAX = 54.0, 90.0          # arrow-to-arrow vertical step
SHAFT_H, HEAD_H, HEAD_L = 62.0, 92.0, 46.0     # chunky body, head ~1.5x the body (concept)
TXT_IN, TXT_W, TXT_OUT = 8.0, 156.0, 4.0
SHAFT_L = TXT_IN + TXT_W + TXT_OUT     # 170: tail shoulder -> head base
ARROW_L = SHAFT_L + HEAD_L             # 218 (+ tongue + tenon)
TONGUE_L, TONGUE_STEP = 4.0, 6.0       # notched tail: the last 4 mm is 6 mm narrower each side, seated in a
                                       # matching notch in the post edge
DT_D, DT_NECK, DT_TIP = 12.0, 18.0, 26.0     # dovetail depth, neck width, tip width (beyond the tongue)
PRESS = 0.05                            # tenon flanks oversize per side (kerf compensation, press fit)
EDGE_CLR = 3.0                          # name keeps this far from the notches / mortises
KH_Y, KH_R, KH_SLOT_W, KH_SLOT_TOP = 30.0, 5.2, 4.6, 18.0   # keyhole (from post top): circle centre, radius, slot
NAME_TOP = 44.0                         # post top -> top of the name column
NAME_BOT = 14.0                         # name column bottom -> post bottom
NAME_CAP, NAME_MIN, NAME_GROW = 16.0, 12.0, 12.0   # nominal / min caps; grow the post rather than go under GROW
STACK_GAP = 4.6                         # clear gap between stacked letters (> 4 mm: separate billing boxes)
WORD_GAP = 0.5                          # extra gap for a space in the name, x cap
COL_W = POST_W - 2 * (TONGUE_L + DT_D + EDGE_CLR)  # 30 mm name column
ARROW_CAP, ARROW_MIN, CAP_STEP_A = 16.0, 11.0, 0.5
FELT = 2.0                              # felt-dot standoff from the wall
SCREW_PROUD = 6.0

# heavy lettering: Outfit Bold (OFL, bundled), condensed per glyph and emboldened to these stroke widths
G.FONTS.setdefault("clean_heavy", os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))
HFONT = "clean_heavy"
ARROW_SX = 0.62
NAME_SX = 0.86                          # name: heavy, slightly condensed capitals
SX_NOTE = "heavy condensed arrow text; a glyph widens in steps until its counters and crotches keep >= GAP_TARGET"
SX_STEPS = (0.62, 0.70, 0.78, 0.86, 0.95, 1.0, 1.05, 1.12)   # and crotches keep >= GAP_TARGET
ARROW_STROKE, NAME_STROKE, GAP_TARGET = 2.4, 2.6, 1.55
BOLDS_H = tuple(round(0.05 * i, 2) for i in range(0, 17))
TRACK, WORD_A = 1.7, 0.28

MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 9.0

HW_COST = 0.65      # ESTIMATE: #6 pan-head screw + anchor 0.15, 6 clear felt dots 0.30, assembly card 0.20
BOX = 3.00          # ESTIMATE: 480 x 300 flat kraft mailer + stiffener (post ~350 mm, arrows 208 x 92)
EXTRAS = (round(HW_COST + BOX, 2), "screw + anchor, 6 felt dots, assembly card, 480 x 300 flat mailer")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0
TOWN_RE = re.compile(r"[A-Z][A-Z .'-]*[A-Z.] (19|20)\d\d")


# ------------------------------------------------------------------ helpers
def _opening(g, r):
    return g.buffer(-r, quad_segs=12).buffer(r, quad_segs=12)


def post_height(n, name_len_mm=0.0):
    h = TOP + (n - 1) * PITCH + HEAD_H + BOT
    return max(h, name_len_mm + NAME_TOP + NAME_BOT)


def row_centres(n, h):
    """Shaft centre heights (from the post bottom), top arrow first."""
    pitch = PITCH if n == 1 else min(PITCH_MAX, (h - TOP - BOT - HEAD_H) / (n - 1))
    pitch = max(pitch, PITCH)
    span = (n - 1) * pitch + HEAD_H
    top = h - TOP - max(0.0, (h - TOP - BOT - span) / 2)
    return [top - HEAD_H / 2 - i * pitch for i in range(n)], pitch


def dovetail(press=0.0):
    """Tenon / mortise trapezoid, mouth on x = 0, tip at x = -DT_D (centred on y = 0)."""
    n, t = DT_NECK / 2 + press, DT_TIP / 2 + press
    return Polygon([(0.6, -n), (0.0, -n), (-DT_D, -t), (-DT_D, t), (0.0, n), (0.6, n)])


# ------------------------------------------------------------------ heavy lettering
def _bold(g, tgt):
    for b in BOLDS_H:
        gb = g.buffer(b, join_style=1) if b else g
        if min_stroke(gb) >= tgt:
            return gb
    raise ValueError(f"glyph stays under {tgt} mm strokes")


@lru_cache(maxsize=None)
def hglyph_fast(ch, cap, sx, tgt):
    """Emboldened glyph at the base condensing only (for fitting)."""
    sc = cap / G._cap_height(HFONT)
    g, _ = G._glyph_geom(HFONT, ch)
    return _bold(affinity.scale(g, sc * sx, sc, origin=(0, 0)), tgt)


@lru_cache(maxsize=None)
def hglyph(ch, cap, sx, tgt):
    """Emboldened glyph, widened from sx in steps until its counters / crotches keep >= GAP_TARGET."""
    sc = cap / G._cap_height(HFONT)
    g, _ = G._glyph_geom(HFONT, ch)
    for k in [x for x in SX_STEPS if x >= sx - 1e-9]:
        gb = _bold(affinity.scale(g, sc * k, sc, origin=(0, 0)), tgt)
        if min_gap(gb) >= GAP_TARGET:
            return gb
    raise ValueError(f"glyph {ch!r} cannot keep {GAP_TARGET} mm gaps at {cap} mm caps")


def hrun(s, cap, sx, tgt, fast=False):
    fn = hglyph_fast if fast else hglyph
    out, right, pend = [], None, 0.0
    for ch in s:
        if ch == " ":
            pend += WORD_A * cap
            continue
        g = fn(ch, round(cap, 3), sx, tgt)
        gx0, _, gx1, _ = g.bounds
        pos = -gx0 if right is None else right + TRACK + pend - gx0
        out.append(affinity.translate(g, pos, 0.0))
        right = pos + gx1
        pend = 0.0
    return out, (right or 0.0)


# ------------------------------------------------------------------ name (stacked capitals)
def _name_glyphs(name, cap, fast=False):
    fn = hglyph_fast if fast else hglyph
    return [None if ch == " " else fn(ch, round(cap, 3), NAME_SX, NAME_STROKE) for ch in name]


def name_len(name, cap):
    gl = _name_glyphs(name, cap, fast=True)
    n = sum(1 for g in gl if g is not None)
    spaces = sum(1 for g in gl if g is None)
    hs = sum(g.bounds[3] - g.bounds[1] for g in gl if g is not None)
    return hs + (n - 1) * STACK_GAP + spaces * WORD_GAP * cap


def name_stack(name, cap, cx, ytop):
    out, y = [], ytop
    for g in _name_glyphs(name, cap):
        if g is None:
            y -= WORD_GAP * cap
            continue
        x0, y0, x1, y1 = g.bounds
        if x1 - x0 > COL_W + 1e-6:
            raise ValueError(f"name letter wider than the {COL_W:.0f} mm column")
        out.append(affinity.translate(g, cx - (x0 + x1) / 2, y - y1))
        y -= (y1 - y0) + STACK_GAP
    return unary_union(out)


def fit_name(name, col):
    c = NAME_CAP
    while c >= NAME_MIN - 1e-6:
        if name_len(name, c) <= col + 1e-6:
            return c
        c = round(c - 0.5, 2)
    return None


# ------------------------------------------------------------------ arrows
@lru_cache(maxsize=None)
def arrow_right():
    """Right-pointing arrow, tail shoulder on x = 0, shaft centred on y = 0; a narrower tongue (notched tail) and
    the dovetail tenon go toward -x into the post."""
    sh = box(0.0, -SHAFT_H / 2, SHAFT_L + 0.5, SHAFT_H / 2)
    head = Polygon([(SHAFT_L, -HEAD_H / 2), (ARROW_L, 0.0), (SHAFT_L, HEAD_H / 2)])
    a = _opening(unary_union([sh, head]), 2.0)
    th = SHAFT_H / 2 - TONGUE_STEP
    tongue = box(-TONGUE_L, -th, 0.5, th)
    ten = affinity.translate(dovetail(PRESS), -TONGUE_L + 0.1, 0.0)   # 0.1 mm short so the shoulder seats
    a = unary_union([a, tongue, ten])
    a = a.buffer(0.8, quad_segs=8).buffer(-0.8, quad_segs=8)   # small fillets in the inside corners
    return _opening(a, 0.8).simplify(0.01)                       # round the outside corners


def arrow_text(s):
    s = norm(s)
    c = ARROW_CAP
    while c >= ARROW_MIN - 1e-6:
        if hrun(s, c, ARROW_SX, ARROW_STROKE, fast=True)[1] <= TXT_W - 2.0:   # quick fit (2 mm reserve)
            if hrun(s, c, ARROW_SX, ARROW_STROKE)[1] <= TXT_W + 1e-6:
                return c, "heavy"
        c = round(c - CAP_STEP_A, 2)
    raise ValueError(f"arrow '{s}' too long for the {TXT_W:.0f} mm arrow at >= {ARROW_MIN:g} mm caps "
                     f"-> NEEDS_REVIEW")


def arrow_part_geom(s, left):
    """(shape, engraving, cap, mode) in part coords (lower-left at 0, 0); left = arrow points left."""
    a = arrow_right()
    c, m = arrow_text(s)
    cx = TXT_IN + TXT_W / 2
    pieces, w = hrun(norm(s), c, ARROW_SX, ARROW_STROKE)
    eng = affinity.translate(unary_union(pieces), cx - w / 2, -c / 2)
    if left:
        a = affinity.scale(a, -1.0, 1.0, origin=(0, 0))
        eng = affinity.translate(eng, -2 * cx, 0.0)   # same text, mirrored position only
    x0, y0 = a.bounds[:2]
    return affinity.translate(a, -x0, -y0), affinity.translate(eng, -x0, -y0), c, m, (x0, y0)


# ------------------------------------------------------------------ validation
def check_inputs(name, arrows):
    name = norm(name)
    arrows = [norm(a) for a in arrows if norm(a)]
    if not name:
        raise ValueError("family name is required")
    if len(name) > NAME_MAX:
        raise ValueError(f"family name over {NAME_MAX} characters")
    if not re.fullmatch(r"[A-Z][A-Z .'&-]*", name):
        raise ValueError("family name: letters, spaces, . ' & - only")
    if not MIN_ARROWS <= len(arrows) <= MAX_ARROWS:
        raise ValueError(f"{MIN_ARROWS}-{MAX_ARROWS} arrows required, got {len(arrows)}")
    for a in arrows:
        if not TOWN_RE.fullmatch(a):
            raise ValueError(f"arrow '{a}' must be TOWN YEAR (e.g. NORFOLK 2016)")
        if len(a) - 5 > TOWN_MAX:
            raise ValueError(f"arrow '{a}': town over {TOWN_MAX} characters")
    return name, arrows


# ------------------------------------------------------------------ build
def layout(name=NAME, arrows=ARROWS):
    name, arrows = check_inputs(name, arrows)
    n = len(arrows)
    h = post_height(n)
    cap = fit_name(name, h - NAME_TOP - NAME_BOT)
    if cap is None or cap < NAME_GROW:              # short post (2-3 arrows) + long name: grow the post
        h = post_height(n, name_len(name, NAME_GROW) + 0.5)
        cap = fit_name(name, h - NAME_TOP - NAME_BOT)
    if cap is None:
        raise ValueError("family name does not fit the post -> NEEDS_REVIEW")
    centres, pitch = row_centres(n, h)
    # post outline: round top, small bottom corners, mortises, keyhole
    body = unary_union([G.rrect(POST_W, h - POST_R, POST_BR), box(0, POST_R, POST_W, h - POST_R),
                        G.circle(POST_W / 2, h - POST_R, POST_R, 64)])
    body = _opening(body, 0.5)
    morts = []
    th = SHAFT_H / 2 - TONGUE_STEP
    for i, zc in enumerate(centres):
        d = unary_union([affinity.translate(dovetail(), -TONGUE_L, 0.0), box(-TONGUE_L - 0.1, -th, 0.6, th)])
        if i % 2 == 0:                                   # left arrow: enters from the post's left edge (+x)
            morts.append(affinity.translate(affinity.scale(d, -1.0, 1.0, origin=(0, 0)), 0.0, zc))
        else:                                            # right arrow: enters from the right edge (-x)
            morts.append(affinity.translate(d, POST_W, zc))
    kh = unary_union([G.circle(POST_W / 2, h - KH_Y, KH_R, 48),
                      box(POST_W / 2 - KH_SLOT_W / 2, h - KH_Y, POST_W / 2 + KH_SLOT_W / 2, h - KH_SLOT_TOP),
                      G.circle(POST_W / 2, h - KH_SLOT_TOP, KH_SLOT_W / 2, 32)])
    post = body.difference(unary_union(morts + [kh])).simplify(0.01)
    col = h - NAME_TOP - NAME_BOT
    ytop = h - NAME_TOP - max(0.0, (col - name_len(name, cap)) / 2)
    eng = name_stack(name, cap, POST_W / 2, ytop)
    arrows_g = []
    for i, (s, zc) in enumerate(zip(arrows, centres)):
        left = i % 2 == 0
        shape, aeng, c, m, (ox, oy) = arrow_part_geom(s, left)
        # shoulder of the arrow sits on the post edge: x = 0 (left) or POST_W (right) in post coords
        xw = (0.0 if left else POST_W) + ox
        arrows_g.append(dict(text=s, left=left, shape=shape, eng=aeng, cap=c, mode=m, x=xw, z=zc + oy))
    return dict(name=name, arrows=arrows, n=n, h=h, cap=cap, pitch=pitch, centres=centres, post=post,
                eng=eng, kh=kh, morts=morts, arrows_g=arrows_g)


def check(L):
    post, eng = L["post"], L["eng"]
    if not post.buffer(-EDGE_CLR + 1e-6).contains(eng):
        raise ValueError("name runs within 3 mm of the post edge / mortises")
    if L["kh"].buffer(6.0).intersects(eng):
        raise ValueError("name runs into the keyhole")
    allg = [eng] + [a["eng"] for a in L["arrows_g"]]
    ms = min(min_stroke(g) for g in allg)
    mg = min(min_gap(g) for g in allg)
    mw = min([min_web(post)] + [min_web(a["shape"]) for a in L["arrows_g"]])
    mc = min([L["cap"]] + [a["cap"] for a in L["arrows_g"]])
    for a in L["arrows_g"]:
        if not a["shape"].buffer(-3.0 + 1e-6).contains(a["eng"]):
            raise ValueError(f"arrow text '{a['text']}' runs within 3 mm of the arrow edge")
    # arrows on the same side must not overlap each other (world coords)
    for i in range(L["n"] - 2):
        a, b = L["arrows_g"][i], L["arrows_g"][i + 2]
        if affinity.translate(a["shape"], a["x"], a["z"]).buffer(2.0).intersects(
                affinity.translate(b["shape"], b["x"], b["z"])):
            raise ValueError("arrows on the same side overlap")
    if ms < MIN_STROKE:
        raise ValueError(f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    if mg < MIN_GAP:
        raise ValueError(f"engraved gap {mg:.2f} mm < {MIN_GAP} mm")
    if mw < MIN_WEB:
        raise ValueError(f"cut web {mw:.2f} mm < {MIN_WEB} mm")
    if mc < MIN_TEXT - 1e-6:
        raise ValueError(f"text {mc:.1f} mm < {MIN_TEXT} mm")
    return dict(stroke=ms, gap=mg, web=mw, text=mc)


def _up(x_left, z_bottom, t_front_offset=0.0):
    return upright(x_left, -FELT - t_front_offset, z_bottom)


def build(name=NAME, arrows=ARROWS):
    """Personalised parts (post, arrow_1..arrow_n) + components + info. Raises ValueError -> NEEDS_REVIEW."""
    if isinstance(arrows, str):
        arrows = [a for a in re.split(r"\s*[;|/,]\s*", arrows) if a]
    L = layout(name, arrows)
    meas = check(L)
    x0 = -POST_W / 2
    parts = [Part("post", MP, L["post"], engrave=L["eng"], poses=[_up(x0, 0.0)],
                  note=f"Walnut 3.2 post, {POST_W:.0f} x {L['h']:.0f}, round top: keyhole, {L['n']} dovetail "
                       f"mortises (alternating edges), family name engraved down it (per order).")]
    for i, a in enumerate(L["arrows_g"]):
        w = a["shape"].bounds[2]
        side = "left" if a["left"] else "right"
        parts.append(Part(f"arrow_{i + 1}", MA, a["shape"], engrave=a["eng"], poses=[_up(x0 + a["x"], a["z"])],
                          note=f"Birch 3 arrow {i + 1} of {L['n']} (points {side}), {w:.0f} x "
                               f"{a['shape'].bounds[3]:.0f} incl. tenon: '{a['text']}' (per order). Press its "
                               f"dovetail into mortise {i + 1} ({side} edge of the post, row {i + 1} from the top)."))
    sx, sz = 0.0, L["h"] - KH_SLOT_TOP
    comps = [Component("keyhole_screw_head", "cyl", (4.0, 2.4), "brass",
                       [Pose((sx, -FELT - tp, sz), (90.0, 0.0, 0.0))], note="included: #6 pan-head screw"),
             Component("keyhole_screw_shank", "cyl", (1.75, FELT + tp + 1.0), "brass",
                       [Pose((sx, 0.0, sz), (90.0, 0.0, 0.0))], note="screw shank in the keyhole slot")]
    dots = [(x0 + 8.0, 12.0), (x0 + POST_W - 8.0, 12.0)]
    for a in L["arrows_g"]:
        bx = (a["x"] + 18.0) if a["left"] else (a["x"] + a["shape"].bounds[2] - 40.0)
        dots.append((x0 + bx + 0.0, a["z"] + a["shape"].bounds[3] / 2))
    for k, (dx, dz) in enumerate(dots):
        comps.append(Component(f"felt_dot_{k + 1}", "cyl", (4.5, FELT), "rubber",
                               [Pose((dx, 0.0, dz), (90.0, 0.0, 0.0))], note="included: clear felt dot"))
    price = PRICES[L["n"]]
    if fab(parts) > fab_max(price) + 1e-9:
        raise ValueError(f"parts cost ${fab(parts):.2f} > ${fab_max(price):.2f} budget (50% margin at ${price}) "
                         f"-> NEEDS_REVIEW")
    return parts, comps, dict(L=L, price=price, **meas)


# ------------------------------------------------------------------ cost (costing.py method x part quantity, Ponoko floor)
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
    for p in range(40, 200):
        c, _ = unit_cost(parts, n, p)
        if (p - c) / p >= 0.5:
            return p
    return None


NOTES = """Niche list: military families / PCS moves (build_priority_70 row 19, BUILD-AT-PRICE, TEXT-HEAVY; research retail $99 fails at 45.9%, $109 ~50.6%, ceiling ${ceil:.0f}). Price ${price} for 2-4 arrows (5+ needs $129, over the ceiling).

**Design.** A walnut 3.2 post ({pw:.0f} x {ph:.0f} mm for 4 arrows, round top) with a keyhole near the top and the family name engraved down it in stacked heavy Outfit Bold capitals ({ncap:g} mm, 4.6 mm apart). {n} chunky birch 3 arrows ({al:.0f} x {ah:.0f} mm incl. tail tongue and tenon, 62 mm body, 92 mm head) alternate left / right down the post, each engraved TOWN YEAR in heavy condensed capitals (16 mm, shrinking to 11 mm to fit 156 mm). No insignia, crests or trademarks.

**Joint (glue-free, laser-only).** Each arrow's tail steps down to a 50 mm tongue (4 mm long) that seats in a matching notch in the post edge, then a 12 mm dovetail tenon (18 mm neck, 26 mm tip); the post has the matching notch + open dovetail mortise at each row. The arrow lies in the same plane as the post and its tenon presses in from the front like a jigsaw-puzzle piece: it holds the arrow's weight in the plane. Tenon flanks are drawn 0.05 mm oversize a side to take up the laser kerf (press fit); the tenon is 0.1 mm short so the shoulder seats on the post edge.

**Hanging.** Keyhole in the post (10.4 mm hole, 4.6 mm slot, shank rests {khs:.0f} mm below the top) on the included #6 pan-head screw + anchor, head left {sp:.0f} mm proud (it shows in the keyhole, as the concept). Clear felt dots: 2 behind the post foot, 1 behind each arrow head, so the sign sits flat {felt:.0f} mm off the wall. Indoor use.

**Vendor.** Ponoko only, one order (walnut post, birch arrows), vendors {{"*": "Ponoko"}}. Costed at costing.py's Pololu-route rates as the Ponoko proxy (walnut_3 $8/sq ft, birch_3 $3/sq ft, $0.15/in cut, $1/sq in engraving).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> family name + 2-4 TOWN YEAR arrows -> `personalize.py --csv` writes the post and arrow files and the packing slip | Store automation | Anything that fails the fit / stroke / gap / web / cost checks goes to NEEDS_REVIEW.csv |
| Cut + engrave the walnut post and the birch arrows | Ponoko (one order) | Finished off the laser |
| Screw + anchor, felt dots, assembly card, mailer | Hardware supplier, drop-shipped | Stock items; the card is generic |
| Press the arrows into the post, felt dots, screw, hang | Customer (~5 min) | No glue, no tools beyond a screwdriver / drill for the anchor |
| Andrew touch | None in the routine flow | |
"""


@product
def pcs_duty_station_signpost():
    parts, comps, info = build()
    L = info["L"]
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    a1 = parts[1].shape.bounds
    prod = Product(
        SLUG, "PCS Duty Station Signpost", PRICE, "decor",
        f"Military family duty-station wall signpost, about {2 * ARROW_L + POST_W:.0f} x {L['h']:.0f} x "
        f"{tp + FELT:.1f} mm: a round-topped walnut post with \"{L['name']}\" engraved down it in stacked capitals "
        f"and {L['n']} birch arrows pressed into dovetail notches in its edges, pointing left and right in turn, "
        f"engraved " + " / ".join(f"\"{a}\"" for a in L["arrows"]) + ". Hangs on one screw by its keyhole.",
        parts, components=comps, camera="wall", stand="wall", priority=1,
        hardware=["#6 x 1-1/4 in pan-head screw + plastic wall anchor (keyhole)",
                  "6 clear felt bumper dots (2 behind the post foot, 1 behind each arrow head)",
                  "Printed assembly card (generic)"],
        assembly=[
            "Lay the post face up on a table. Arrow 1 goes in the top notch (left edge), arrow 2 in the next notch "
            "(right edge) and so on down: the arrow numbers are on the packing slip and the arrows point away "
            "from the post.",
            "Line each arrow's dovetail up over its notch, flat on the table, and press it straight down into the "
            "notch with your thumbs until it is flush with the post (a tight fit by design; no glue needed).",
            "Stick 2 felt dots behind the foot of the post and 1 behind the head of each arrow.",
            f"Fit the anchor and drive the screw in, leaving the head {SCREW_PROUD:.0f} mm out from the wall. Hang "
            "the post's keyhole over the screw head and let it drop onto the shank. Indoor use only.",
        ],
        sample_text=f"{L['name']} / " + " / ".join(L["arrows"]),
        personalization=f"Family name (up to {NAME_MAX} characters, engraved down the post in stacked capitals, "
                        f"16 mm shrinking to 12 mm) and 2-4 arrows, each TOWN YEAR (town up to {TOWN_MAX} "
                        f"characters, heavy condensed 16 mm capitals shrinking to 11 mm). Arrow directions "
                        f"alternate automatically, top arrow left. $109.",
    )
    prod._hw_cost = HW_COST
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    eng_l = sum(r["eng_sqin"] for r in cost_rows(lp))
    cut = sum(r["cut_in"] for r in rows)
    tab = "\n".join(f"| {r['part']} | {r['qty']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.0f} in "
                    f"${r['cut']:.2f} | {r['eng_sqin']:.2f} sq in ${r['eng']:.2f} |" for r in rows)
    prod.process_notes = (
        NOTES.format(ceil=CEILING, price=PRICE, pw=POST_W, ph=L["h"], ncap=L["cap"], n=L["n"],
                     al=a1[2], ah=a1[3], khs=KH_SLOT_TOP, sp=SCREW_PROUD, felt=FELT)
        + "\n## Parts cost (default)\n\n| Part | Qty | Material | Material | Cut | Engrave |\n|---|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates x quantity, Ponoko + $50 floor)\n\nDefault ({L['name']} / 4 arrows): fab "
          f"${v:.2f}, unit batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit "
          f"${c1:.2f} ({(PRICE - c1) / PRICE * 100:.1f}%). Long ({linfo['L']['name']} / "
          + " / ".join(linfo["L"]["arrows"]) + f"): fab ${vl:.2f}, unit ${cl10:.2f}, margin "
          f"**{(PRICE - cl10) / PRICE * 100:.1f}%**. Floor at batch 10: ${v * 10:.0f} / ${vl * 10:.0f} of parts per "
          f"order vs $50 (not binding). Engraved {eng:.2f} sq in (long {eng_l:.2f}); cut {cut:.0f} in. "
          f"EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod


if __name__ == "__main__":
    a = arrow_right()
    print("arrow", [round(x, 1) for x in a.bounds], "web", round(min_web(a), 2), "cut mm", round(a.boundary.length))
    for case in (dict(), LONG,
                 dict(arrows=ARROWS[:2]), dict(arrows=ARROWS[:3]), dict(arrows=ARROWS + ("Fort Bragg 2026",)),
                 dict(arrows=ARROWS + ("Fort Bragg 2026", "El Paso 2028")),
                 dict(name=LONG["name"], arrows=LONG["arrows"][:2]),
                 dict(name=LONG["name"], arrows=LONG6["arrows"][:5]), LONG6):
        try:
            p, _, info = build(**case)
        except ValueError as e:
            print(case, "->", e)
            continue
        L = info["L"]
        pr = info["price"]
        c10, v = unit_cost(p, 10, pr)
        rows = cost_rows(p)
        print(f"n={L['n']} h={L['h']:.0f} name cap {L['cap']} pitch {L['pitch']:.0f}",
              {k: round(x, 2) for k, x in info.items() if k in ("stroke", "gap", "web", "text")},
              [(a['cap'], a['mode']) for a in L["arrows_g"]])
        print(f"   mat {sum(r['mat'] for r in rows):.2f} cut {sum(r['cut_in'] for r in rows):.0f} in "
              f"${sum(r['cut'] for r in rows):.2f} eng {sum(r['eng_sqin'] for r in rows):.2f} sqin  fab ${v:.2f} "
              f"unit10 ${c10:.2f} @${pr} margin {(pr - c10) / pr * 100:.1f}%  floor binding {v * 10 < PONOKO_MIN}"
              f"  lowest price {lowest_price(p)}")
