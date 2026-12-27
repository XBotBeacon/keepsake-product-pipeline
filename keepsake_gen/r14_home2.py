"""Round 14 (concepts 174-179: family name cut-out, chore chart, garden markers, deer camp sign, bike
silhouette sign, checkers board) - shared helpers. Not a kit module (no @product); imported by
kit_family_name_cutout.py ... kit_checkers_board.py.

* connected_word: a cut-out script word as ONE connected piece (fused letters, a baseline bar, struts for
  any letter that misses the bar), with every stroke and web at least 2 mm.
* web / pieces: the export validator's minimum-web measure and a piece count, for asserts in the kits.
* road_bike: a classic steel road bike (56 cm frame, 73/73 deg, 700c, ~985 mm wheelbase) drawn from real
  frame geometry as one connected cut-out silhouette standing on a ground bar.
* antlers: a whitetail-style antler rack (own geometry) for a cut silhouette.
* finish(): attaches the COSTING.md batch-of-10 margin table (r13_xmas_a.retail_notes) + touch table.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

import geom as G
import model
import r12_corp as R
import r13_home as HM
import r13_xmas_a as XA
import r13_xmas_b as XB
from export import min_web

MIN_WEB = 2.0

# black cast acrylic 3 mm (same definition as r13_home; registered there too)
model.MATERIALS.setdefault("acrylic_black_3", dict(
    t=3.0, label='Cast acrylic, gloss black 3 mm (1/8")', render="black_metal", laser=True))
R.RATE_ALIAS.setdefault("acrylic_black_3", "acrylic_white_3")


def web(shape):
    """Minimum material width (mm) as run_kits measures it."""
    return min_web(shape)


def pieces(shape):
    return len(G.polys(shape))


def closing(g, r):
    """Fill gaps / slivers narrower than 2r (morphological closing)."""
    return g.buffer(r, quad_segs=8).buffer(-r, quad_segs=8)


def opening(g, r):
    """Remove material narrower than 2r (morphological opening)."""
    return g.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)


# ------------------------------------------------------------------ connected script word
def connected_word(s, font="script_bold", cap=80.0, x=0.0, y=0.0, tracking=-1.0, min_stroke=3.0,
                   fuse=1.6, bar_h=6.0, bar_drop=1.5, bar_ext=0.0, strut_w=4.0, min_hole=6.0):
    """A cut-out script word as ONE connected piece. Our own routine (round 14), not geom.connected_cutout.

    1. glyphs come from geom.FONTS[font] with `tracking` (negative pulls letters into each other);
    2. a closing of `fuse` mm welds strokes that nearly touch (gaps under 2*fuse mm become joins), so no
       hairline slit is left between two letters;
    3. strokes thinner than `min_stroke` are thickened (outward buffer) - the laser then never leaves a web
       under 2 mm inside a letter;
    4. a baseline bar `bar_h` tall runs under the word, its top `bar_drop` mm above the baseline so every
       letter that sits on the line is welded to it; any letter piece still separate gets a vertical strut
       (`strut_w` wide) from its lowest point down into the bar;
    5. holes smaller than `min_hole` mm2 (they would only char) are filled.
    Returns (geometry, info) with info = dict(pieces, web, bar=(x0, x1, y0, y1)). (x, y) = left end of the
    baseline."""
    g = G.text(s, font, cap, x, y, "left", tracking)
    g = closing(g, fuse)
    # thicken thin strokes: the thinnest stroke survives an opening of min_stroke/2 only if wide enough
    thin = g.difference(opening(g, min_stroke / 2 - 0.05))
    if not thin.is_empty and thin.area > 0.5:
        g = unary_union([g, thin.buffer((min_stroke - 1.0) / 2, quad_segs=8)])
        g = closing(g, fuse)
    minx, miny, maxx, maxy = g.bounds
    ps = sorted(G.polys(g), key=lambda p: p.bounds[0])
    x0 = min(p.bounds[0] for p in ps) - bar_ext
    x1 = max(p.bounds[2] for p in ps) + bar_ext
    top = y + bar_drop
    bar = G.rrect(x1 - x0, bar_h, bar_h / 2 - 0.01, x0, top - bar_h)
    parts = [g, bar]
    for p in ps:
        if p.intersects(bar.buffer(-0.5)):
            continue
        # strut from the piece's lowest region down into the bar
        lo = p.bounds[1]
        band = p.intersection(G.rect(maxx - minx + 20, 3.0, minx - 10, lo))
        cx = band.centroid.x if not band.is_empty else p.centroid.x
        parts.append(G.rect(strut_w, max(lo + 3.0 - (top - bar_h / 2), 1.0), cx - strut_w / 2, top - bar_h / 2))
    g = unary_union(parts)
    g = closing(g, fuse)
    g = G.drop_small_holes(g, min_hole)
    g = g.buffer(0)
    return g, dict(pieces=pieces(g), web=web(g), bar=(x0, x1, top - bar_h, top))


def stencil_cut(text_geom, bridge=2.6, slim=0.0):
    """Cut-through lettering whose counters stay in the panel (r13_xmas_b.stencil). `slim` mm is taken off
    every letter edge first, which widens the panel tongues inside tight apertures (the S of a bold sans
    at 10-13 mm caps leaves a ~1.5 mm tongue otherwise)."""
    if slim:
        text_geom = text_geom.buffer(-slim, join_style="mitre")
    return XB.stencil(G.drop_small_holes(text_geom, 6.0), bridge)


TIGHT_SLIM = {"S": 0.45, "G": 0.35, "$": 0.45, "5": 0.4, "3": 0.35, "2": 0.35}   # sans_bold apertures


def cut_text(s, font="sans_bold", cap=10.0, x=0.0, y=0.0, align="center", tracking=0.0, max_w=None,
             slim=0.3, tight=TIGHT_SLIM, bridge=2.4):
    """Cut-through (stencil) lettering laid out exactly like geom.text, but each glyph is slimmed by its own
    amount: `slim` mm for most letters, more for the glyphs in `tight` whose apertures leave a panel tongue
    under 2 mm (the S of Arial Bold at 10 mm caps). Returns (geometry to subtract, scale applied)."""
    sc = cap / G._cap_height(font)
    pen, pieces = 0.0, []
    for ch in s:
        g, adv = G._glyph_geom(font, ch)
        if not g.is_empty:
            pieces.append((ch, affinity.translate(g, pen, 0)))
        pen += adv + tracking / sc
    width = pen * sc - tracking
    k = min(1.0, max_w / width) if max_w and width > 0 else 1.0
    dx = {"left": 0, "center": -width * k / 2, "right": -width * k}[align]
    out = []
    for ch, g in pieces:
        g = affinity.scale(g, sc * k, sc * k, origin=(0, 0))
        g = affinity.translate(g, x + dx, y).buffer(0)
        sl = tight.get(ch, slim)
        if sl:
            g = g.buffer(-sl, join_style="mitre")
        out.append(XB.stencil(G.drop_small_holes(g, 6.0), bridge))
    return unary_union(out), k


def clean_web(shape, w=MIN_WEB):
    """Remove panel material narrower than `w` (e.g. the tongue that reaches into a small S) by a morphological
    opening, keeping the largest piece. The cut letter just loses that sliver."""
    o = opening(shape, w / 2 + 0.03)
    ps = G.polys(o)
    return max(ps, key=lambda p: p.area) if ps else shape


# ------------------------------------------------------------------ smooth strokes
def stroke(pts, w, smooth=False, cap="round"):
    if smooth:
        pts = HM.open_spline(pts, 10)
    return LineString(pts).buffer(w / 2, cap_style=cap, join_style="round", quad_segs=8)


def tapered(pts, w0, w1, n=10):
    """Smooth tapered stroke from width w0 to w1 along a spline through pts (union of discs + hulls)."""
    path = HM.open_spline(pts, n)
    out = []
    L = LineString(path)
    tot = L.length
    acc = 0.0
    prev = None
    for i, p in enumerate(path):
        if i:
            acc += math.dist(path[i - 1], p)
        w = w0 + (w1 - w0) * (acc / tot if tot else 0)
        c = Point(p).buffer(w / 2, quad_segs=8)
        if prev is not None:
            out.append(unary_union([prev, c]).convex_hull)
        prev = c
    return unary_union(out)


# ------------------------------------------------------------------ road bike (real geometry)
# Classic steel road bike, 56 cm (centre-to-top) frame; numbers are typical of 1970s-90s lugged frames.
BIKE = dict(
    seat_tube=560.0,         # BB centre to top of seat tube (c-t)
    seat_angle=73.0,         # deg from horizontal
    head_angle=73.0,
    top_tube=555.0,          # effective, level (horizontal)
    head_tube=150.0,
    chainstay=410.0,
    bb_drop=70.0,
    fork_rake=45.0,          # offset
    wheel_bsd=622.0,         # 700c bead-seat diameter
    tyre=25.0,               # 700x25c
    rim_h=20.0,              # box-section rim height
    crank=170.0,
    chainring_teeth=52, cog_teeth=15,
    saddle_height=735.0,     # BB centre to saddle top along the seat-tube line (rider ~ 1.78 m)
    stem_len=100.0, stem_rise=60.0,
    bar_reach=80.0, bar_drop=130.0,
    tube_dia=dict(top=25.4, down=28.6, seat=28.6, head=32.0, cstay=19.0, sstay=16.0, fork=24.0, post=26.8),
)


def bike_points(b=BIKE):
    """Key points (mm) of the bike in side view, drive side, rear axle at (0, 0), front to the right."""
    ra = math.radians(b["seat_angle"])
    ha = math.radians(b["head_angle"])
    bbx = math.sqrt(b["chainstay"] ** 2 - b["bb_drop"] ** 2)
    BB = (bbx, -b["bb_drop"])
    sdir = (-math.cos(ra), math.sin(ra))                 # up the seat tube
    ST = (BB[0] + sdir[0] * b["seat_tube"], BB[1] + sdir[1] * b["seat_tube"])
    TT_y = ST[1] - 18.0                                  # top-tube centreline just under the seat lug top
    seat_lug = (BB[0] + sdir[0] * (TT_y - BB[1]) / sdir[1], TT_y)
    HTJ = (seat_lug[0] + b["top_tube"], TT_y)            # top tube meets the head-tube axis
    hdir = (math.cos(ha), -math.sin(ha))                 # down the steering axis
    HT_top = (HTJ[0] - hdir[0] * 22.0, HTJ[1] - hdir[1] * 22.0)
    HT_bot = (HT_top[0] + hdir[0] * b["head_tube"], HT_top[1] + hdir[1] * b["head_tube"])
    # front axle: on y = 0, `rake` perpendicular in front of the steering axis
    t0 = (HT_top[1] - 0.0) / math.sin(ha)
    ax0 = HT_top[0] + math.cos(ha) * t0
    FA = (ax0 + b["fork_rake"] / math.sin(ha), 0.0)
    R_out = b["wheel_bsd"] / 2 + b["tyre"]
    R_in = b["wheel_bsd"] / 2 - 8.0                     # inner edge of the rim (rim drawn as one band with the tyre)
    SADDLE = (BB[0] + sdir[0] * b["saddle_height"], BB[1] + sdir[1] * b["saddle_height"])
    STEER_TOP = (HT_top[0] - hdir[0] * 35.0, HT_top[1] - hdir[1] * 35.0)     # headset + quill
    QUILL = (STEER_TOP[0] - hdir[0] * b["stem_rise"], STEER_TOP[1] - hdir[1] * b["stem_rise"])
    CLAMP = (QUILL[0] + b["stem_len"] * math.cos(math.radians(-8)), QUILL[1] + b["stem_len"] * math.sin(math.radians(-8)))
    return dict(RA=(0.0, 0.0), FA=FA, BB=BB, ST=ST, seat_lug=seat_lug, HTJ=HTJ, HT_top=HT_top, HT_bot=HT_bot,
                SADDLE=SADDLE, STEER_TOP=STEER_TOP, QUILL=QUILL, CLAMP=CLAMP, R_out=R_out, R_in=R_in,
                wheelbase=FA[0], hdir=hdir, sdir=sdir)


def road_bike(width=440.0, bar_h=26.0, bar_ext=14.0, min_w=2.6, spokes=0):
    """One connected cut-out silhouette of the classic road bike, standing on a ground bar.

    Scaled so the bike (tyre to tyre) is `width` mm long. Drawn as cut-through material: tyre + rim ring,
    hub, double-diamond frame tubes at their real diameters (scaled), fork with rake, rim-brake calipers
    (they tie the rims to the frame, as real side-pull calipers sit on the rim), chainring with 5 spider
    arms, crank + pedal, chain runs, saddle on its post, quill stem and drop bar with hoods.
    The tyres flatten onto the ground bar (a 6 mm contact patch scaled) so the bike stands on it.
    Returns (geometry with the bar's bottom at y = 0, info dict)."""
    b = BIKE
    P = bike_points(b)
    Ro, Ri = P["R_out"], P["R_in"]
    L = P["wheelbase"] + 2 * Ro
    s = width / L
    td = b["tube_dia"]

    def W(d):                                   # scaled stroke width, never under min_w
        return max(d * s, min_w) / s

    parts = []
    RA, FA, BB = P["RA"], P["FA"], P["BB"]
    # wheels: tyre + rim as one ring, hub, optional spokes
    for c in (RA, FA):
        ring = Point(c).buffer(Ro, quad_segs=48).difference(Point(c).buffer(Ri, quad_segs=48))
        parts.append(ring)
        parts.append(Point(c).buffer(W(36.0) / 2 + 8, quad_segs=16))            # hub flange
        for k in range(spokes):
            a = 2 * math.pi * k / spokes
            parts.append(stroke([c, (c[0] + Ri * 1.01 * math.cos(a), c[1] + Ri * 1.01 * math.sin(a))], W(4.0)))
    # frame (centrelines between lug points)
    sl, HTJ, HT_top, HT_bot = P["seat_lug"], P["HTJ"], P["HT_top"], P["HT_bot"]
    ST = P["ST"]
    dt_end = (HT_bot[0] - P["hdir"][0] * 25.0, HT_bot[1] - P["hdir"][1] * 25.0)
    parts += [
        stroke([BB, ST], W(td["seat"])),
        stroke([sl, HTJ], W(td["top"])),
        stroke([BB, dt_end], W(td["down"])),
        stroke([HT_top, HT_bot], W(td["head"]), cap="flat"),
        stroke([BB, RA], W(td["cstay"])),
        stroke([(sl[0] + 6, sl[1] - 8), RA], W(td["sstay"])),
        Point(BB).buffer(W(40.0) / 2, quad_segs=16),                                # BB shell
    ]
    # fork: straight blade along the steering axis, curving forward to the axle (the rake)
    ha = math.radians(b["head_angle"])
    crown = HT_bot

    def axis_x(yy):
        return HT_top[0] + (HT_top[1] - yy) / math.tan(ha)
    blade = [crown, (axis_x(crown[1] - 60), crown[1] - 60), (axis_x(150.0), 150.0), (axis_x(75.0) + 10.0, 75.0),
             (FA[0] - 6.0, FA[1] + 22.0), FA]
    parts.append(tapered(blade, W(td["fork"]), W(14.0)))
    parts.append(stroke([crown, (crown[0] + 6, crown[1] - 10)], W(40.0)))           # crown
    # seat post + saddle (classic leather-style profile: long nose, rounded tail)
    SAD = P["SADDLE"]
    parts.append(stroke([ST, SAD], W(td["post"])))
    sx, sy = SAD
    saddle = Polygon(XB.A.chaikin([(sx - 125, sy + 4), (sx - 120, sy + 26), (sx - 70, sy + 34), (sx + 20, sy + 26),
                                   (sx + 120, sy + 18), (sx + 150, sy + 10), (sx + 135, sy + 2), (sx + 30, sy - 2),
                                   (sx - 60, sy - 10), (sx - 115, sy - 8)], 3, closed=True)).buffer(0)
    parts.append(saddle)
    parts.append(stroke([(sx - 40, sy - 4), (sx - 30, sy - 22), (sx + 40, sy - 22), (sx + 60, sy - 2)], W(9.0)))   # rails/clamp
    # headset, quill stem, drop bar (side view: reach forward, curve down and back) + brake hood
    ST_TOP, Q, C = P["STEER_TOP"], P["QUILL"], P["CLAMP"]
    parts.append(stroke([HT_top, ST_TOP], W(34.0), cap="flat"))
    parts.append(stroke([ST_TOP, Q], W(22.2)))
    parts.append(stroke([Q, C], W(25.0)))
    cx, cy = C
    r = b["bar_drop"] / 2 * 0.62
    drop = [(cx - 6, cy), (cx + b["bar_reach"] * 0.7, cy + 6), (cx + b["bar_reach"], cy - 10),
            (cx + b["bar_reach"] + r * 0.55, cy - b["bar_drop"] * 0.45), (cx + b["bar_reach"] + 2, cy - b["bar_drop"] * 0.82),
            (cx + b["bar_reach"] - 40, cy - b["bar_drop"]), (cx + b["bar_reach"] - 85, cy - b["bar_drop"] + 4)]
    parts.append(stroke(drop, W(24.0), smooth=True))
    hood = Polygon([(cx + b["bar_reach"] - 6, cy + 2), (cx + b["bar_reach"] + 30, cy + 14),
                    (cx + b["bar_reach"] + 44, cy - 6), (cx + b["bar_reach"] + 36, cy - 70),
                    (cx + b["bar_reach"] + 22, cy - 72), (cx + b["bar_reach"] + 14, cy - 20)]).buffer(4)
    parts.append(hood)
    # rim-brake calipers: from the fork crown / seat-stay bridge down onto the rim (tie rim to frame)
    def caliper(top, axle, w):
        ang = math.atan2(top[1] - axle[1], top[0] - axle[0])
        rim_pt = (axle[0] + (Ri + 6) * math.cos(ang), axle[1] + (Ri + 6) * math.sin(ang))
        arm = stroke([top, rim_pt], w)
        pad = Point(rim_pt).buffer(w * 0.9, quad_segs=10)
        return unary_union([arm, pad])
    parts.append(caliper((crown[0] + 4, crown[1] - 18), FA, W(18.0)))
    bridge = (RA[0] + 0.72 * (sl[0] - RA[0]), RA[1] + 0.72 * (sl[1] - RA[1]))
    parts.append(caliper(bridge, RA, W(18.0)))
    # drivetrain: chainring (ring + 5 spider arms), crank arm + pedal, chain runs, rear cog
    rc = 12.7 / (2 * math.sin(math.pi / b["chainring_teeth"]))
    rg = 12.7 / (2 * math.sin(math.pi / b["cog_teeth"]))
    ring = Point(BB).buffer(rc + 5, quad_segs=48).difference(Point(BB).buffer(rc - W(14.0) + 5, quad_segs=48))
    teeth = [Point(BB[0] + (rc + 5) * math.cos(2 * math.pi * k / 26), BB[1] + (rc + 5) * math.sin(2 * math.pi * k / 26))
             .buffer(W(7.0) / 2, quad_segs=6) for k in range(26)]
    parts.append(unary_union([ring] + teeth))
    for k in range(5):
        a = math.radians(90 + 72 * k)
        parts.append(stroke([BB, (BB[0] + (rc - 4) * math.cos(a), BB[1] + (rc - 4) * math.sin(a))], W(16.0)))
    ca = math.radians(-60)                                                     # crank at ~4 o'clock
    pedal_c = (BB[0] + b["crank"] * math.cos(ca), BB[1] + b["crank"] * math.sin(ca))
    parts.append(tapered([BB, pedal_c], W(30.0), W(20.0), 4))
    parts.append(G.rrect(W(90.0), W(22.0), 4, pedal_c[0] - W(90.0) / 2, pedal_c[1] - W(22.0) / 2))
    parts.append(Point(RA).buffer(rg + 5, quad_segs=24))
    # chain: tangent runs top and bottom between ring and cog
    d = math.dist(BB, RA)
    base = math.atan2(RA[1] - BB[1], RA[0] - BB[0])
    off = math.asin(((rc + 5) - (rg + 5)) / d)
    for sgn in (1, -1):
        a = base + sgn * (math.pi / 2 + off)
        t1 = (BB[0] + (rc + 5) * math.cos(a), BB[1] + (rc + 5) * math.sin(a))
        t2 = (RA[0] + (rg + 5) * math.cos(a), RA[1] + (rg + 5) * math.sin(a))
        parts.append(stroke([t1, t2], W(9.0)))
    bike = unary_union(parts)
    # ground bar under both tyres; tyres flatten a little onto it
    ground_y = -Ro + 6.0
    gb = G.rrect(L + 2 * bar_ext / s, bar_h / s, 6.0 / s,
                 -Ro - bar_ext / s, ground_y - bar_h / s)
    bike = bike.difference(G.rect(L + 400, 200, -Ro - 200, ground_y - 200))    # flat contact patches
    g = unary_union([bike, gb])
    g = affinity.scale(g, s, s, origin=(0, 0))
    g = closing(g, 1.2)
    g = opening(g, min_w / 2 * 0.98)
    g = G.drop_small_holes(g, 8.0)
    minx, miny, _, _ = g.bounds
    g = affinity.translate(g, -minx, -miny).buffer(0)
    info = dict(scale=s, wheelbase=P["wheelbase"], length=L, pieces=pieces(g), web=web(g),
                bar=(0.0, bar_h), bbox=g.bounds, points=P)
    return g, info


# ------------------------------------------------------------------ antlers
def antlers(span=250.0, height=140.0, beam_w=12.0, tine_w=9.0):
    """Whitetail-style 8-point rack seen from the front (own geometry): each main beam leaves the burr
    sideways, sweeps up and out, then curves forward/inward to its tip; a short brow tine and two tall
    tines (G2, G3) rise from the top of the beam. Base centre at (0, 0), rack opening upward.
    Every stroke tapers to a rounded tip no narrower than ~4 mm."""
    sx, sy = span / 250.0, height / 140.0
    P = lambda pts: [(x * sx, y * sy) for x, y in pts]
    half = [tapered(P([(10, 4), (34, 10), (66, 26), (94, 52), (113, 86), (121, 116), (116, 134), (100, 140)]),
                    beam_w, beam_w * 0.42, 12)]
    for root, tip, w in (((30, 9), (26, 44), 0.85), ((64, 25), (60, 118), 1.0), ((95, 54), (96, 132), 0.95)):
        mid = ((root[0] + tip[0]) / 2 + 3, (root[1] + tip[1]) / 2)
        half.append(tapered(P([root, mid, tip]), tine_w * w, tine_w * 0.45, 10))
    half.append(G.ellipse(12 * sx, 4.0, 11 * sx, 9.0, 32))               # burr / pedicle
    right = unary_union(half)
    left = affinity.scale(right, -1, 1, origin=(0, 0))
    skull = G.rrect(44 * sx, 14.0, 6.0, -22 * sx, -8.0)                  # skull-plate bar joining the burrs
    return closing(unary_union([right, left, skull]), 1.5).buffer(0)


# ------------------------------------------------------------------ notes
def finish(prod, price, head, touch, box=4.0, market="", hw_note=""):
    """COSTING.md batch-of-10 margin table + touch table into process_notes (and so the README)."""
    return XA.finish(prod, price, head, touch, box=box, market=market, hw_note=hw_note)


def price_for(prod, margin=0.5, box=4.0):
    return XA.price_for(prod, margin, 10, box)
