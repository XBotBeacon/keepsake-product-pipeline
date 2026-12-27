"""Procedural sample town for kit_engraved_map_plaque.py (HERO) and kit_engraved_map_plaque_lite.py.

A generic, invented town drawn in code: no real place, no map data, no download, no tracing. Pieces:
  river      a meandering band across the window (two sine terms, varying width)
  pond       a wobbly ellipse in a park (park = no streets)
  boulevard  a gentle S-curve diagonal that splits the town into a west and an east grid
  old town   a ring road round a small central plaza with radial spokes (the "star" of an old centre)
  grids      west / east street grids (angle, spacing x / y), every k-th line an avenue; the grids run across the
             river, so the avenues get walnut bridges and the plain streets stop at the embankment
  lanes      optional half-spacing lines (ENGRAVED in the kits, not cut)
Street classes: boulevard / avenue / street are CUT through the walnut (the gold shows), cut length = cost, so a kit
budgets the town by its spacings. Only used by the two map kits; not a shared generator file.

city(MW, MH, params) returns shapely geometry in window coordinates (0..MW, 0..MH):
  water (river + pond), decks (bridges), cut (street slots, stopped short of the water), lanes (centre lines).
"""
import math
import random

from shapely import affinity
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box
from shapely.ops import split, unary_union

WIDTH = {"boulevard": 4.6, "avenue": 3.4, "street": 2.5}


def _band(pts, widths):
    left, right = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        x0, y0 = pts[max(i - 1, 0)]
        x1, y1 = pts[min(i + 1, n - 1)]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = widths[i] / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return Polygon(left + right[::-1]).buffer(0)


def river(MW, MH, p):
    pts, ws = [], []
    y0, y1 = p.get("river_y", (0.58, 0.44))
    amp, ph = p.get("river_amp", 0.09), p.get("river_phase", 0.4)
    n = 140
    for i in range(n + 1):
        t = i / n
        x = -12 + t * (MW + 24)
        y = MH * (y0 + (y1 - y0) * t + amp * math.sin(2 * math.pi * 0.95 * t + ph)
                  + 0.03 * math.sin(2 * math.pi * 2.3 * t + 1.1))
        ws.append(p.get("river_w", 12.0) * (1 + 0.2 * math.sin(2 * math.pi * 1.6 * t + 0.4)))
        pts.append((x, y))
    return _band(pts, ws), LineString(pts)


def pond(cx, cy, a, b, rot=0.0, seed=5):
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 2 * math.pi) for _ in range(3)]
    pts = []
    for k in range(96):
        t = 2 * math.pi * k / 96
        w = 1 + 0.08 * math.sin(2 * t + ph[0]) + 0.06 * math.sin(3 * t + ph[1]) + 0.03 * math.sin(5 * t + ph[2])
        pts.append((a * math.cos(t) * w, b * math.sin(t) * w))
    return affinity.translate(affinity.rotate(Polygon(pts), rot, origin=(0, 0)), cx, cy)


def _lines(g):
    if g is None or g.is_empty:
        return []
    if g.geom_type == "LineString":
        return [g]
    out = []
    for x in getattr(g, "geoms", []):
        out += _lines(x)
    return out


def grid(region, angle, sx, sy, origin, every=3, lanes=False):
    """Two perpendicular families clipped to `region`: (avenues, streets, lanes) LineString lists."""
    minx, miny, maxx, maxy = region.bounds
    R = math.hypot(maxx - minx, maxy - miny) + 40
    ox, oy = origin
    av, st, ln = [], [], []
    for fam, sp in ((0, sy), (90, sx)):
        a = math.radians(angle + fam)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        kmax = int(R / sp) + 2
        for k in range(-kmax, kmax + 1):
            for d, kind in ((k * sp, "line"), (k * sp + sp / 2, "lane")):
                # lanes: True = both families, "h" = only the family along `angle`, "v" = only the other one
                if kind == "lane" and not (lanes is True or (lanes == "h" and fam == 0) or (lanes == "v" and fam == 90)):
                    continue
                cx, cy = ox + nx * d, oy + ny * d
                seg = LineString([(cx - ux * R, cy - uy * R), (cx + ux * R, cy + uy * R)]).intersection(region)
                if seg.is_empty:
                    continue
                if kind == "lane":
                    ln += _lines(seg)
                elif k % every == 0:
                    av += _lines(seg)
                else:
                    st += _lines(seg)
    return av, st, ln


def city(MW, MH, p=None):
    p = dict(p or {})
    bleed = p.get("bleed", 3.0)
    frame = box(-bleed, -bleed, MW + bleed, MH + bleed)
    riv, rc = river(MW, MH, p)
    water = [riv]
    keep_out = []
    if p.get("pond", True):
        pc = p.get("pond_at", (0.84, 0.82))
        pnd = pond(MW * pc[0], MH * pc[1], p.get("pond_a", 14.0), p.get("pond_b", 8.0), rot=-12)
        water.append(pnd)
        keep_out.append(pnd.buffer(p.get("park_r", 8.0), quad_segs=12))
    water = unary_union(water).intersection(frame)

    # boulevard: S-curve diagonal
    (bu0, bv0), (bu1, bv1) = p.get("blvd", ((0.10, -0.05), (0.74, 1.05)))
    bpts = []
    for i in range(61):
        t = i / 60
        bpts.append((MW * (bu0 + (bu1 - bu0) * t) + p.get("blvd_bow", 9.0) * math.sin(math.pi * t),
                     MH * (bv0 + (bv1 - bv0) * t)))
    blvd = LineString(bpts)

    # old town: ring + plaza + spokes
    oc = p.get("oldtown", (0.30, 0.78))
    ocx, ocy = MW * oc[0], MH * oc[1]
    rr, pr = p.get("ring_r", 25.0), p.get("plaza_r", 4.5)
    ring = Point(ocx, ocy).buffer(rr, quad_segs=32).exterior
    spokes = []
    for a in p.get("spokes", (15, 105, 195, 285)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        spokes.append(LineString([(ocx + ca * pr, ocy + sa * pr), (ocx + ca * rr, ocy + sa * rr)]))
    disc = Point(ocx, ocy).buffer(rr, quad_segs=32)
    keep_out.append(disc)

    # districts: west / east of the boulevard (the grids run across the river)
    land = frame
    for k in keep_out:
        land = land.difference(k)
    halves = []
    for q in (land.geoms if hasattr(land, "geoms") else [land]):
        try:
            halves += [g for g in split(q, blvd).geoms]
        except Exception:
            halves.append(q)

    def side(g):
        c = g.representative_point()
        return c.x - blvd.interpolate(blvd.project(c)).x

    west = unary_union([g for g in halves if side(g) < 0])
    east = unary_union([g for g in halves if side(g) >= 0])
    av, st, ln = [], [], []
    for reg, key in ((west, "west"), (east, "east")):
        if reg.is_empty or key not in p:
            continue
        ang, sx, sy, every, lanes, org = p[key]
        a_, s_, l_ = grid(reg, ang, sx, sy, (MW * org[0], MH * org[1]), every, lanes)
        av += a_
        st += s_
        ln += l_

    def buf(lines, w):
        return unary_union([g.buffer(w / 2, cap_style=2, quad_segs=4) for g in lines])

    slots = unary_union([buf([blvd], WIDTH["boulevard"]), ring.buffer(WIDTH["avenue"] / 2, quad_segs=8),
                         buf(av, WIDTH["avenue"]), buf(st, WIDTH["street"]), buf(spokes, WIDTH["street"]),
                         Point(ocx, ocy).buffer(pr, quad_segs=16)]).intersection(frame)
    # bridges: boulevard + avenues crossing the river get a walnut deck
    decks = []
    for ls in [blvd] + av:
        for seg in _lines(ls.intersection(riv)):
            if seg.length < 3 or seg.length > p.get("deck_max", 2.4 * p.get("river_w", 12.0)):
                continue                  # too short, or a road running ALONG the river (no bridge there)
            (x0, y0), (x1, y1) = seg.coords[0], seg.coords[-1]
            mid = seg.interpolate(0.5, normalized=True)
            d = rc.project(mid)
            t0, t1 = rc.interpolate(max(d - 2, 0)), rc.interpolate(d + 2)
            ang = abs(math.degrees(math.atan2(y1 - y0, x1 - x0) - math.atan2(t1.y - t0.y, t1.x - t0.x))) % 180
            if min(ang, 180 - ang) < 40:
                continue                  # a road grazing the river at a shallow angle: no bridge
            k = 1.0 + 5.0 / seg.length
            decks.append(affinity.scale(seg, k, k).buffer(p.get("deck_w", 6.5) / 2, cap_style=2))
    decks = unary_union(decks).intersection(water.buffer(1.5)) if decks else Polygon()
    if p.get("pond", True):
        pcx, pcy = MW * p.get("pond_at", (0.84, 0.82))[0], MH * p.get("pond_at", (0.84, 0.82))[1]
        a, b = p.get("pond_a", 14.0) + 3.6, p.get("pond_b", 8.0) + 3.6
        path = LineString([(pcx + a * math.cos(math.radians(t)), pcy + b * math.sin(math.radians(t)))
                           for t in range(0, 361, 6)])
        ln.append(affinity.rotate(path, -12, origin=(pcx, pcy)))
    emb = p.get("embankment", 2.6)        # streets stop short of the water: a walnut embankment joins the blocks
    cut = slots.difference(water.buffer(emb, quad_segs=8))
    return dict(water=water, river=riv, decks=decks, cut=cut, lanes=MultiLineString(ln), blvd=blvd, ring=ring,
                plaza=(ocx, ocy, pr))
