"""Round 14 (concepts 168-173: baby, family, faith and home) - shared helpers.

Not a kit module (no @product); imported by kit_nursery_name_cutout.py, kit_baby_milestone_discs.py,
kit_birth_stat_plaque.py, kit_baptism_cross.py, kit_monogram_door_hanger.py and kit_key_holder_house.py.
Other builders may import `cutout_word` (e.g. for the family-name sign); its signature will not change.

* cutout_word(text, font_key, height): a script (or any) word as ONE connected laser part, letters fused by
  overlap and, where they still do not touch, joined by bridges or a baseline bar; every web checked >= 2 mm.
* check_cutout(geom): the same checks on any cut-out part (pieces, minimum web, slivers).
* baby_foot / footprint_pair, dove, leaf_wreath, heart: own geometry for cutting (never font glyphs).
* walnut / maple round blanks for engrave-only parts, and `finish` = r13_xmas_a.finish (COSTING.md margins).
"""
import math

from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Polygon, box
from shapely.ops import nearest_points, unary_union

import geom as G
import model
import r13_home as H
import r13_xmas_a as XA

MIN_WEB = 2.0
finish = XA.finish            # finish(prod, price, head, touch, box, market, hw_note) -> prod (+ _margin10)
touch_table = XA.touch_table

model.MATERIALS.setdefault("maple_round_3in_blank", dict(
    t=6.4, label='Unfinished maple wood round 3 in (76 mm) x 1/4 in, sanded (bought blank; one face engraved only)',
    render="maple", laser=False))


# ------------------------------------------------------------------ checks
def min_web(g):
    """Narrowest material width of a cut part (mm), same idea as export.min_web but finer: the largest
    erosion that does not split a piece or delete one."""
    n = len(G.polys(g))
    lo, hi = 0.0, 8.0
    for _ in range(16):
        mid = (lo + hi) / 2
        e = g.buffer(-mid / 2, quad_segs=8)
        ok = (not e.is_empty) and len(G.polys(e)) == n
        lo, hi = (mid, hi) if ok else (lo, mid)
    return lo


def thin_spots(g, web=MIN_WEB):
    """Area of the part that a `web`-mm 'opening' removes, i.e. strokes / spurs / tips thinner than web.
    Small values (sharp tips) are harmless; large values mean thin strokes."""
    o = g.buffer(-web / 2, quad_segs=8).buffer(web / 2, quad_segs=8)
    return g.difference(o).area


def check_cutout(g, web=MIN_WEB):
    """Checks for a positive cut-out part. Returns dict(pieces, min_web, ok, problems)."""
    probs = []
    pieces = len(G.polys(g))
    if pieces != 1:
        probs.append(f"{pieces} separate pieces (must be 1)")
    w = min_web(g)
    if w < web:
        probs.append(f"thin web ~{w:.2f} mm (< {web} mm)")
    small = [Polygon(r).area for p in G.polys(g) for r in p.interiors if Polygon(r).area < 4 * web * web]
    if small:
        probs.append(f"{len(small)} counter(s) under {4 * web * web:.0f} mm2 (would char)")
    return dict(pieces=pieces, min_web=w, ok=not probs, problems=probs)


# ------------------------------------------------------------------ cut-out word
def _bridge(a, b, w):
    """Straight bar of width w between the nearest points of two polygons (overlapping both by w/2)."""
    p, q = nearest_points(a, b)
    v = (q.x - p.x, q.y - p.y)
    d = math.hypot(*v) or 1.0
    ext = w * 0.6
    ux, uy = v[0] / d, v[1] / d
    line = LineString([(p.x - ux * ext, p.y - uy * ext), (q.x + ux * ext, q.y + uy * ext)])
    return line.buffer(w / 2, cap_style="round", quad_segs=6)


def cutout_word(text, font_key="script_bold", height=100.0, overlap=None, join="auto", bar_h=None,
                web=MIN_WEB, max_w=None):
    """One-piece laser cut-out of `text` (script names, words, monograms).

    text      the word, exactly as it is cut ("Olivia").
    font_key  a geom.FONTS key ("script_bold" = Segoe Script Bold; any key works).
    height    CAP height in mm (the height of a capital letter; lower-case x-height is ~0.6 of it and
              descenders add ~0.3 below the baseline). The whole word is about 1.4 x height tall.
    overlap   how far each letter is pulled into the previous one (mm, default 0.07 x height) so that
              joining strokes overlap instead of just kissing.
    join      "auto": i-dots are dropped onto their stem; letters that still do not touch get a short
              bridge (bar width max(1.6 x web, 0.045 x height)) to their nearest neighbour, or the word gets
              a baseline bar if any gap is wider than 0.35 x height; "bar": always add the baseline bar;
              "bridge": bridges only.
    bar_h     baseline bar height (default max(4 mm, 0.06 x height)).
    web       minimum material width (mm). Gaps and necks narrower than this are filled, strokes thinner
              than this are thickened, and the result is checked.
    max_w     optional maximum width (mm): the word is scaled down to fit (cap height shrinks with it).

    Returns a single shapely Polygon (holes = letter counters) with its left end at x = 0 and the
    baseline at y = 0. Raises ValueError if it cannot make one piece with webs >= `web`.
    """
    overlap = 0.07 * height if overlap is None else overlap
    bar_h = max(4.0, 0.06 * height) if bar_h is None else bar_h
    g = G.text(text, font_key, height, 0.0, 0.0, "left", tracking=-overlap)
    if max_w and g.bounds[2] - g.bounds[0] > max_w:
        k = max_w / (g.bounds[2] - g.bounds[0])
        g = affinity.scale(g, k, k, origin=(0, 0))
        height *= k
    # thicken strokes thinner than the web rule (script hairlines)
    if thin_spots(g, web) > 0.02 * g.area:
        g = g.buffer(web * 0.35, quad_segs=6)
    # close gaps and kissing necks narrower than the web (a closing: grow then shrink)
    g = g.buffer(web * 0.75, quad_segs=6).buffer(-web * 0.75, quad_segs=6)
    g = G.drop_small_holes(g, 4 * web * web)
    pieces = sorted(G.polys(g), key=lambda p: -p.area)
    if len(pieces) > 1:
        bw = max(web * 1.6, 0.045 * height)            # bridge / bar width
        main = pieces[0]
        avg = sum(p.area for p in pieces) / max(len(text), 1)
        # 1) dots (i, j, umlauts): drop each toward the stroke under it, leaving a small visible gap
        #    (0.06 x height), and hold it with a short neck of 1.6 x web so it still reads as a dot
        keep, necks = [], []
        gap = max(web * 1.5, 0.06 * height)
        for p in pieces[1:]:
            if p.area < 0.25 * avg:
                body = unary_union([q for q in pieces if q is not p])
                a, b = nearest_points(p, body)
                d = math.hypot(b.x - a.x, b.y - a.y) or 1.0
                if d > gap:
                    k = (d - gap) / d
                    p = affinity.translate(p, (b.x - a.x) * k, (b.y - a.y) * k)
                necks.append(_bridge(p, body, web * 1.6))
            keep.append(p)
        g = unary_union([main] + keep + necks)
        # 2) letters that still do not touch: bridges, or a baseline bar if a bridge would be long
        loose = sorted(G.polys(g), key=lambda p: -p.area)
        far = any(loose[0].distance(p) > 0.35 * height for p in loose[1:]) if len(loose) > 1 else False
        if join == "bar" or (join == "auto" and far):
            letters = sorted(G.polys(g), key=lambda p: p.bounds[0])
            x0, x1 = letters[0].centroid.x, letters[-1].centroid.x
            g = unary_union([g, G.rrect(x1 - x0, bar_h, bar_h / 2, x0, -bar_h * 0.35)])
        for _ in range(len(text) + 4):
            ps = sorted(G.polys(g), key=lambda p: -p.area)
            if len(ps) == 1:
                break
            isl = ps[-1]
            g = unary_union([g, _bridge(isl, unary_union(ps[:-1]), bw)])
        g = g.buffer(web * 0.5, quad_segs=6).buffer(-web * 0.5, quad_segs=6)   # fillet the joins
    g = G.drop_small_holes(g, 4 * web * web)
    g = g.buffer(0)
    if isinstance(g, MultiPolygon):
        g = max(g.geoms, key=lambda p: p.area) if len(g.geoms) else g
    minx = g.bounds[0]
    g = affinity.translate(g, -minx, 0.0)
    rep = check_cutout(g, web)
    if not rep["ok"]:
        raise ValueError(f"cutout_word({text!r}): " + "; ".join(rep["problems"]))
    return g


# ------------------------------------------------------------------ own icon geometry (for CUTTING)
def _smooth_poly(pts, n=12):
    return Polygon(H.catmull_rom(pts, n)).buffer(0)


def baby_foot(length=70.0, left=False, web=3.0):
    """Baby footprint as separate holes: a sole plus 5 toes (big toe largest), at least `web` mm apart
    (length >= 70 mm for the default 3 mm web; raises ValueError otherwise).
    Right foot by default (big toe on the left in a front view of the print), heel at y = 0, centred on x = 0."""
    L = length
    s = L / 100.0
    sole = _smooth_poly([(x * s, y * s) for x, y in
                         [(0, 0), (11, 2), (15, 14), (15, 32), (22, 55), (24, 68), (15, 78), (-3, 81), (-18, 77),
                          (-22, 63), (-17, 40), (-13, 20), (-11, 6)]])
    toes_spec = [(-14, 94, 7.6), (3.5, 99.5, 5.4), (17.5, 96.5, 4.6), (28, 89, 3.9), (34.5, 78.5, 3.4)]
    toes = [G.circle(x * s, y * s, r * s, 32) for x, y, r in toes_spec]
    parts = [sole] + toes
    for i, a in enumerate(parts):
        for b in parts[i + 1:]:
            if a.distance(b) < web:
                raise ValueError(f"baby_foot: parts {a.distance(b):.2f} mm apart (< {web}) at length {L}")
    g = unary_union(parts)
    if left:
        g = affinity.scale(g, -1, 1, origin=(0, 0))
    return g


def footprint_pair(cx, cy, length=70.0, gap=10.0, tilt=8.0):
    """Left + right baby footprints side by side, heels slightly in, centred on (cx, cy)."""
    r = affinity.rotate(baby_foot(length), -tilt, origin=(0, 0))
    l = affinity.rotate(baby_foot(length, left=True), tilt, origin=(0, 0))
    wr = r.bounds[2] - r.bounds[0]
    r = affinity.translate(r, -r.bounds[0] + gap / 2, 0.0)
    l = affinity.translate(l, -l.bounds[2] - gap / 2, length * 0.06)
    g = unary_union([l, r])
    del wr
    return G.fit_block_center(g, cx, cy)


def dove(width=60.0):
    """Flying dove silhouette (one solid shape for cutting), facing left, both wings raised with feathered
    trailing edges, fanned tail; `width` overall, centred at (0, 0)."""
    body = G.ellipse(0, 0, 22, 8.5, angle=-8)
    head = G.circle(-21, 6, 7.0)
    beak = Polygon([(-27, 8), (-35, 5.5), (-27, 3)])
    tail = Polygon([(14, 3), (38, 10), (41, 4), (40, -3), (37, -9), (14, -6)])
    near = Polygon(H.catmull_rom([(-12, 4), (-17, 18), (-16, 32), (-8, 46), (-4, 44), (-1, 38), (3, 38),
                                  (4, 31), (9, 30), (9, 23), (14, 21), (12, 13), (16, 9), (6, 2)], 8)).buffer(0)
    far = Polygon(H.catmull_rom([(2, 6), (4, 20), (10, 32), (20, 41), (22, 37), (24, 33), (27, 31), (26, 25),
                                 (30, 22), (27, 16), (30, 11), (16, 4)], 8)).buffer(0)
    near = affinity.scale(near, 1.0, 1.35, origin=(0, 4))
    far = affinity.scale(far, 1.05, 1.3, origin=(0, 4))
    g = unary_union([body, head, beak, tail, near, far]).buffer(1.0).buffer(-1.0)
    minx, miny, maxx, maxy = g.bounds
    k = width / (maxx - minx)
    g = affinity.scale(g, k, k, origin=(0, 0))
    return G.fit_block_center(g, 0.0, 0.0)


def leaf(length, width_ratio=0.42):
    """Pointed leaf (lens) along +x from (0, 0) to (length, 0)."""
    w = length * width_ratio
    pts = [(0, 0), (length * 0.25, w * 0.42), (length * 0.6, w * 0.5), (length, 0), (length * 0.6, -w * 0.5),
           (length * 0.25, -w * 0.42)]
    return _smooth_poly(pts, 10)


def leaf_wreath(cx, cy, r, band=7.0, leaves=22, leaf_len=None, gap_deg=0.0, start_deg=90.0, inside=True, tilt=34.0):
    """Leafy wreath for CUTTING as one piece: a round band (width `band`) with leaves along it, each leaf's base
    overlapping the band. inside=True alternates leaves outside / inside the band; inside=False puts every leaf
    outside (a laurel look, and much less cut length). Optional open gap of `gap_deg` centred on start_deg."""
    leaf_len = leaf_len or r * 0.36
    ring = G.ring(G.circle(cx, cy, r + band / 2, 180), G.circle(cx, cy, r - band / 2, 180))
    out = [ring]
    for i in range(leaves):
        a = start_deg + gap_deg / 2 + (360 - gap_deg) * (i + 0.5) / leaves
        out_side = (i % 2 == 0) or not inside
        tl = tilt if out_side else -tilt
        lf = leaf(leaf_len)
        # leaf base sits on the band centreline, pointing along the ring (counter-clockwise), tilted out / in
        lf = affinity.rotate(lf, a - 90 + tl, origin=(0, 0))
        bx, by = cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
        out.append(affinity.translate(lf, bx, by))
    return unary_union(out).buffer(0)


def heart(cx, cy, size):
    return G.heart(cx, cy, size)
