"""Advanced flat-pack kit: Finish Line Route Trophy, "Your route, in walnut." (round 16 #209).

Concept (09_Ideabook/concepts/round16/PROMPT.md #209, written, no image): the runner's own race course, from
their GPX file (Strava / Garmin export), is cut as ONE continuous walnut line (>= 3.5 mm wide) and glued raised
on a portrait birch panel of about 9 x 12 in. Small engraved START and FINISH markers at the ends, engraved
ticks every 5 mi (or 5 km) along the line. A gold mirror acrylic plate under the route reads
"LAKE LAS VEGAS HALF MARATHON — 13.1 MI"; below it "ELENA RUIZ · 1:52:07 · 03.08.2026". The panel stands
in a slotted walnut foot, or hangs on the wall.

Build:
  * panel       birch 6 mm (Pololu), 229 x 305 mm (9 x 12 in), engraved START ring + label, FINISH label,
                distance ticks + labels and the name / time / date line; 2 tabs at the bottom edge.
  * route       walnut 3.2 mm (Ponoko): the course line, 4 mm wide, ONE piece (crossings and shared
                out-and-back stretches are merged, gaps under 2.4 mm closed), a 10 mm disc at the start and
                a 16 mm finish bar at the end. Glued raised on the panel.
  * plate       gold mirror acrylic 3 mm (Ponoko), REVERSE-engraved (text reads dark on gold), VHB tape.
  * foot        2 identical walnut 6.4 slabs (Ponoko) with 2 sockets; the panel's tabs go 12.4 mm deep.

Route pipeline (route_from_latlon): GPX / lat-lon list -> equirectangular projection (metres, about the
route's mean latitude) -> optional rotation -> scale-to-fit the route window -> Douglas-Peucker simplification
(0.45 mm at final scale, removes GPS jitter) -> Chaikin corner smoothing (3 passes, end points kept) -> refit
-> 4 mm round-capped buffer -> morphological close (2.4 mm) so near-parallel stretches and acute junctions
never leave a sliver of air or a thin web -> holes under 30 mm2 filled -> must be ONE polygon.

World: X right, -Y = front, Z up, mm. The panel is drawn with its lower-left corner at (0, 0) and posed
upright; the route and the plate use the same panel coordinates.

    python kit_finish_line_route_trophy.py --gpx run.gpx --name "ELENA RUIZ" --race "LAKE LAS VEGAS HALF
        MARATHON" --distance 13.1 --unit MI --time 1:52:07 --date 03.08.2026 [--order 1042]
    python kit_finish_line_route_trophy.py --points "36.11,-114.93;36.12,-114.92;..." --name ... (same)
    python kit_finish_line_route_trophy.py --csv orders.csv [--batch spring-2026]
        columns: name, race, distance, unit, time, date, gpx | points [, tick, rotate, order_id]
    python kit_finish_line_route_trophy.py --example-gpx     (writes the fictional sample course as GPX)
    python kit_finish_line_route_trophy.py --cost
"""
import math
import os
import sys
import xml.etree.ElementTree as ET

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import costing
import geom as G
import model
from builders import flat, upright
from model import SLOT_CLEARANCE, Part, Product
from products import product

SLUG = "finish-line-route-trophy"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PROD_DIR = os.path.join(ROOT, "06_Production_Files", SLUG)

# ---------------------------------------------------------------- customer data (exact concept text)
NAME = "ELENA RUIZ"
RACE = "LAKE LAS VEGAS HALF MARATHON"
DISTANCE = 13.1
UNIT = "MI"
TIME = "1:52:07"
DATE = "03.08.2026"
TICK = 5.0                      # a tick every 5 MI (or every 5 KM when unit = KM)

# ---------------------------------------------------------------- sizes (mm)
C = SLOT_CLEARANCE
PW, PH = 228.6, 304.8            # panel 9 x 12 in
TP = model.MATERIALS["birch_6"]["t"]       # 6.0
TR = model.MATERIALS["walnut_3"]["t"]      # 3.2
TF = model.MATERIALS["walnut_6"]["t"]      # 6.4
TG = 3.0
LINE_W = 4.0                     # walnut route line width (concept: >= 3.5 mm)
CLOSE = 2.4                      # gaps narrower than this between route stretches are filled
START_R, FIN_L, FIN_W = 5.0, 16.0, 3.5
WIN = (26.0, 102.0, PW - 26.0, PH - 16.0)     # route window (x0, y0, x1, y1) the line is fitted into
CONTENT = (12.0, 88.0, PW - 12.0, PH - 8.0)  # labels must stay inside this
PLATE_W, PLATE_H, PLATE_Y = 206.0, 20.0, 60.0  # gold plate (lower edge at PLATE_Y)
NAME_Y = 36.0                    # baseline of the name / time / date line
FOOT_W, FOOT_D = 200.0, 64.0
TAB_W, TAB_X = 40.0, 58.0        # 2 tabs, centred at PW/2 -/+ TAB_X
TAB_H = 2 * TF - 0.4             # 12.4: tabs stop 0.4 mm above the table
Y_SLOT = 0.0                     # panel centre line over the foot (world y)

FONT_LABEL, FONT_PLATE, FONT_NAME = "engrave_sans", "engrave_sans", "display"


# ================================================================ route input
def parse_gpx(path):
    """[(lat, lon), ...] from a GPX file: track points, else route points, else waypoints (any namespace)."""
    root = ET.parse(path).getroot()
    for tag in ("trkpt", "rtept", "wpt"):
        pts = [(float(e.get("lat")), float(e.get("lon"))) for e in root.iter() if e.tag.split("}")[-1] == tag]
        if len(pts) >= 2:
            return pts
    raise ValueError(f"{path}: no track / route points found")


def parse_points(spec):
    """'lat,lon;lat,lon;...' or a text / CSV file with one 'lat,lon' per line (a header line is skipped)."""
    if os.path.exists(spec):
        rows = open(spec, encoding="utf-8-sig").read().splitlines()
    else:
        rows = spec.replace("\n", ";").split(";")
    pts = []
    for r in rows:
        a = [v.strip() for v in r.replace("\t", ",").split(",") if v.strip()]
        if len(a) < 2:
            continue
        try:
            pts.append((float(a[0]), float(a[1])))
        except ValueError:
            continue               # header
    if len(pts) < 2:
        raise ValueError("need at least 2 lat,lon points")
    return pts


def load_route(gpx=None, points=None):
    if gpx:
        return parse_gpx(gpx)
    if points:
        return parse_points(points)
    return example_route()


def haversine_cum(latlon):
    """Cumulative great-circle distance (metres) at each point."""
    R, out = 6371008.8, [0.0]
    for (a1, o1), (a2, o2) in zip(latlon, latlon[1:]):
        p1, p2 = math.radians(a1), math.radians(a2)
        dp, dl = p2 - p1, math.radians(o2 - o1)
        h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
        out.append(out[-1] + 2 * R * math.asin(min(1.0, math.sqrt(h))))
    return out


def equirect(latlon):
    """Equirectangular projection about the mean latitude: x east, y north, metres."""
    R = 6371008.8
    lat0 = sum(a for a, _ in latlon) / len(latlon)
    lon0 = sum(o for _, o in latlon) / len(latlon)
    k = math.cos(math.radians(lat0))
    return [(R * math.radians(o - lon0) * k, R * math.radians(a - lat0)) for a, o in latlon]


# ================================================================ fictional sample course
def _catmull(ctrl, per=40):
    P = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(per):
            t = k / per
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    return out


# fictional sample course, km (x east, y north): "road" legs are straight streets with corners, "shore" legs
# follow a curving lakeside path (Catmull-Rom). Consecutive legs share their end point.
EXAMPLE_LEGS = [
    ("road",  [(0.90, 0.00), (0.30, 0.00), (0.30, 0.55)]),                                  # village street
    ("shore", [(0.30, 0.55), (0.48, 1.10), (0.22, 1.70), (0.52, 2.30), (0.32, 2.90), (0.62, 3.50)]),
    ("road",  [(0.62, 3.50), (1.40, 4.30), (2.55, 4.38), (2.62, 5.00)]),                    # up to the bay road
    ("shore", [(2.62, 5.00), (3.05, 5.32), (3.65, 5.22), (4.05, 4.75), (4.02, 4.20), (3.78, 3.70),
               (3.98, 3.15), (3.70, 2.88)]),                                                # round the north bay
    ("road",  [(3.70, 2.88), (2.55, 2.88), (1.50, 3.80), (0.40, 4.22)]),                    # dam road, crosses
    ("shore", [(0.40, 4.22), (-0.08, 3.70), (-0.22, 3.00), (-0.02, 2.35), (-0.22, 1.65), (0.02, 1.05),
               (0.30, 0.55)]),                                                              # promenade back
    ("road",  [(0.30, 0.55), (0.30, 0.42), (1.45, 0.42)]),                                  # finish street
]


def example_route(seed=209, step_km=0.012):
    """A plausible FICTIONAL lakeside course (not a real race): from a resort-village plaza west along a street,
    north on the lakeside path, out along a straight road to the north bay, round the bay shore, back across
    the dam road (crossing the outbound road once), south on the promenade beside the outbound path, and along
    a parallel street to the finish 450 m from the start. Scaled to 21.1 km, sampled every ~12 m with 3 m of
    GPS jitter, returned as lat/lon."""
    import random
    pts = []
    for kind, cps in EXAMPLE_LEGS:
        seg = _catmull(cps, 40) + [cps[-1]] if kind == "shore" else list(cps)
        pts += seg if not pts else seg[1:]
    L = LineString(pts).length
    k = 21.0975 / L
    dense = LineString(pts)
    n = int(dense.length / (step_km / k))
    rnd = random.Random(seed)
    lat0, lon0 = 36.1035, -114.9420            # somewhere over the Lake Las Vegas area (fictional course)
    out = []
    for i in range(n + 1):
        q = dense.interpolate(i / n, normalized=True)
        xm, ym = q.x * k * 1000 + rnd.gauss(0, 3), q.y * k * 1000 + rnd.gauss(0, 3)
        out.append((lat0 + ym / 111132.0, lon0 + xm / (111320.0 * math.cos(math.radians(lat0)))))
    return out


def write_gpx(latlon, path, name="Fictional lakeside half marathon (sample course)"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="keepsake_gen" '
                'xmlns="http://www.topografix.com/GPX/1/1">\n'
                f' <trk><name>{name}</name><trkseg>\n')
        for a, o in latlon:
            f.write(f'  <trkpt lat="{a:.6f}" lon="{o:.6f}"/>\n')
        f.write(' </trkseg></trk>\n</gpx>\n')
    return path


# ================================================================ geometry pipeline
def _chaikin(pts, passes=3):
    for _ in range(passes):
        out = [pts[0]]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            out += [(0.75 * x1 + 0.25 * x2, 0.75 * y1 + 0.25 * y2), (0.25 * x1 + 0.75 * x2, 0.25 * y1 + 0.75 * y2)]
        out.append(pts[-1])
        pts = out
    return pts


def _fit(pts, win, pad):
    x0, y0, x1, y1 = win
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    s = min((x1 - x0 - 2 * pad) / max(w, 1e-9), (y1 - y0 - 2 * pad) / max(h, 1e-9))
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    return [((x - cx) * s + mx, (y - cy) * s + my) for x, y in pts], s


def route_from_latlon(latlon, rotate=0.0, win=WIN, width=LINE_W):
    """-> dict(line=centreline LineString (panel mm), shape=walnut polygon, cum=cumulative metres per raw point,
    raw=raw projected+fitted points, scale=mm per metre, metres=measured length)."""
    if len(latlon) < 2:
        raise ValueError("route needs at least 2 points")
    cum = haversine_cum(latlon)
    xy = equirect(latlon)
    if rotate:
        a = math.radians(rotate)
        xy = [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in xy]
    pad = START_R + 1.0
    raw, _ = _fit(xy, win, pad)
    line = LineString(raw).simplify(0.45, preserve_topology=False)
    line = LineString([line.interpolate(i * 2.0) for i in range(int(line.length / 2.0) + 1)]
                      + [line.coords[-1]])                  # densify so smoothing only rounds corners ~2 mm
    sm = _chaikin(list(line.coords), 3)
    # refit the smoothed line (smoothing pulls corners in a hair); raw points get the same transform
    sm2, s2 = _fit(sm, win, pad)
    xs, ys = [p[0] for p in sm], [p[1] for p in sm]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    mx, my = (win[0] + win[2]) / 2, (win[1] + win[3]) / 2
    raw = [((x - cx) * s2 + mx, (y - cy) * s2 + my) for x, y in raw]
    cl = LineString(sm2)
    mm_per_m = cl.length / max(cum[-1], 1e-9)
    return dict(line=cl, raw=raw, cum=cum, scale=mm_per_m, metres=cum[-1])


def route_shape(r, width=LINE_W):
    """ONE connected walnut polygon: round-capped line + start disc + finish bar, closed at CLOSE."""
    cl = r["line"]
    body = cl.buffer(width / 2, 24)
    sx, sy = cl.coords[0]
    disc = G.circle(sx, sy, START_R, 48)
    fbar = finish_bar(cl)
    g = unary_union([body, disc, fbar])
    g = g.buffer(CLOSE / 2, 24).buffer(-CLOSE / 2, 24)     # close slivers between near stretches
    g = unary_union([g, body, disc, fbar]).buffer(0)       # never thinner than the drawn line
    g = G.drop_small_holes(g, 30.0)
    if g.geom_type != "Polygon":
        raise ValueError(f"route is not one piece ({len(G.polys(g))} pieces)")
    return g


def _dir_at(cl, d, eps=1.5):
    L = cl.length
    a, b = cl.interpolate(max(0.0, d - eps)), cl.interpolate(min(L, d + eps))
    dx, dy = b.x - a.x, b.y - a.y
    n = math.hypot(dx, dy) or 1.0
    return dx / n, dy / n


def finish_bar(cl):
    ex, ey = cl.coords[-1]
    tx, ty = _dir_at(cl, cl.length - 1.6)
    nx, ny = -ty, tx
    bar = LineString([(ex - nx * FIN_L / 2, ey - ny * FIN_L / 2), (ex + nx * FIN_L / 2, ey + ny * FIN_L / 2)])
    return bar.buffer(FIN_W / 2, 8, cap_style=2)


def tick_points(r, distance, unit, tick):
    """[(label, distance along the centreline in mm)] for every `tick` units before the finish.
    Ticks use the measured GPS distance scaled to the official distance (so 5 MI is 5/13.1 of the way)."""
    per = 1609.344 if unit.upper() in ("MI", "MILE", "MILES") else 1000.0
    official = distance * per if distance else r["metres"]
    k = r["metres"] / official
    out, d = [], tick
    while d < (distance or r["metres"] / per) - tick * 0.25:
        m = d * per * k
        i = min(range(len(r["cum"])), key=lambda j: abs(r["cum"][j] - m))
        p = Point(r["raw"][i])
        out.append((f"{d:g} {unit.upper()}", r["line"].project(p)))
        d += tick
    return out


def _place_label(text, anchor, pref, avoid, placed, cap=4.2, radii=(9, 12, 15, 19, 24, 30)):
    """Engraved label near `anchor`, as close as possible, clear of the walnut (avoid) by 2.5 mm and of other
    labels by 3 mm, inside CONTENT. pref = preferred direction (unit vector)."""
    g0 = G.text(text, FONT_LABEL, cap, 0, 0, "center", tracking=0.7)
    bx0, by0, bx1, by1 = g0.bounds
    gcx, gcy = (bx0 + bx1) / 2, (by0 + by1) / 2
    hw, hh = (bx1 - bx0) / 2, (by1 - by0) / 2
    cbox = box(*CONTENT)
    best = None
    for r in radii:
        for k in range(36):
            a = 2 * math.pi * k / 36
            ux, uy = math.cos(a), math.sin(a)
            # distance from the anchor to the label centre so the label box clears the anchor by r
            rr = r + abs(ux) * hw + abs(uy) * hh
            cx, cy = anchor[0] + ux * rr, anchor[1] + uy * rr
            lb = box(cx - hw, cy - hh, cx + hw, cy + hh)
            if not cbox.contains(lb) or lb.distance(avoid) < 2.5:
                continue
            if any(lb.distance(q) < 3.0 for q in placed):
                continue
            cost = r - 4.0 * (ux * pref[0] + uy * pref[1])
            if best is None or cost < best[0]:
                best = (cost, cx, cy, lb)
        if best is not None:
            break
    if best is None:
        return None, None
    _, cx, cy, lb = best
    return affinity.translate(g0, cx - gcx, cy - gcy), lb


def markers(r, shape, distance, unit, tick):
    """Engraving on the birch: START ring + label, FINISH label, distance ticks + labels."""
    cl = r["line"]
    eng, placed = [], []
    keep_off = shape.buffer(0.6, 16)
    sx, sy = cl.coords[0]
    ring = G.ring(G.circle(sx, sy, START_R + 4.6, 64), G.circle(sx, sy, START_R + 2.6, 64))
    eng.append(ring.difference(keep_off))
    avoid = unary_union([shape, ring])
    tx, ty = _dir_at(cl, 1.5)
    lab, lb = _place_label("START", (sx, sy), (-tx, -ty), avoid, placed, cap=5.2,
                           radii=(START_R + 5, START_R + 8, START_R + 12, START_R + 17, 26))
    if lab is not None:
        eng.append(lab)
        placed.append(lb)
    ex, ey = cl.coords[-1]
    tx, ty = _dir_at(cl, cl.length - 1.5)
    lab, lb = _place_label("FINISH", (ex, ey), (tx, ty), unary_union([avoid] + placed), placed, cap=5.2,
                           radii=(FIN_L / 2 + 3, FIN_L / 2 + 6, FIN_L / 2 + 10, 20, 26))
    if lab is not None:
        eng.append(lab)
        placed.append(lb)
    for text, d in tick_points(r, distance, unit, tick):
        p = cl.interpolate(d)
        tx, ty = _dir_at(cl, d)
        nx, ny = -ty, tx
        best = None
        for sgn in (1, -1):     # try the tick on both sides of the line; keep the side whose label sits closest
            a = (p.x + sgn * nx * (LINE_W / 2 + 0.2), p.y + sgn * ny * (LINE_W / 2 + 0.2))
            b = (p.x + sgn * nx * (LINE_W / 2 + 8.5), p.y + sgn * ny * (LINE_W / 2 + 8.5))
            bar = LineString([a, b]).buffer(1.2, 8, cap_style=2)
            if bar.difference(keep_off).distance(shape.difference(Point(p.x, p.y).buffer(LINE_W))) < 1.5:
                continue        # the tick would run into another stretch of the route
            lab, lb = _place_label(text, b, (sgn * nx, sgn * ny), unary_union([shape, bar] + placed), placed,
                                   cap=4.6, radii=(2.0, 3.5, 5.5, 8.0, 12.0, 17.0))
            if lab is None:
                continue
            dist = lb.distance(Point(b))
            if best is None or dist < best[0] - 0.5:
                best = (dist, bar, lab, lb)
        if best is None:
            continue
        _, bar, lab, lb = best
        eng += [bar.difference(keep_off), lab]
        placed.append(lb)
    return unary_union(eng).difference(keep_off)


# ================================================================ parts
def panel_part(r, shape, name, time, date, distance, unit, tick):
    outline = G.rrect(PW, PH, 5.0, 0, 0)
    tabs = unary_union([G.rect(TAB_W, TAB_H + 1.0, PW / 2 + s * TAB_X - TAB_W / 2, -TAB_H) for s in (-1, 1)])
    outline = unary_union([outline, tabs]).buffer(0)
    name_line = " · ".join(v for v in (name, time, date) if v)
    nm = G.text(name_line, FONT_NAME, 7.0, PW / 2, NAME_Y, "center", tracking=0.9, max_w=PW - 40)
    eng = unary_union([markers(r, shape, distance, unit, tick), nm])
    return Part("panel", "birch_6", outline, engrave=eng, poses=[upright(-PW / 2, Y_SLOT + TP / 2, 2 * TF)],
                note="Birch panel 9 x 12 in, engraved (START ring and label, FINISH label, distance ticks, "
                     f"\"{name_line}\"). 2 tabs at the bottom edge go into the walnut foot."), name_line


def plate_part(race, distance, unit):
    dist = f"{distance:g} {unit.upper()}" if distance else ""
    text = f"{race} — {dist}" if dist else race
    x0 = (PW - PLATE_W) / 2
    pl = G.rrect(PLATE_W, PLATE_H, 2.0, x0, PLATE_Y)
    t = G.text(text, FONT_PLATE, 6.0, 0, 0, "center", tracking=0.45, max_w=PLATE_W - 14)
    t = G.fit_block_center(t, PW / 2, PLATE_Y + PLATE_H / 2)
    return Part("plate", "acrylic_gold_3", pl, engrave=t, engrave_render="eng_dark",
                poses=[upright(-PW / 2, Y_SLOT - TP / 2, 2 * TF)],
                note="Gold mirror acrylic (Ponoko), REVERSE-engraved: engrave the mirror backing on the BACK face "
                     "(mirror the engraving layer; the per-order files in batch/ are already mirrored) so the "
                     "text reads dark on gold. Stuck on the panel with VHB tape, under the route."), text


def foot_parts():
    sock = unary_union([G.rect(TAB_W + C, TP + C, s * TAB_X - (TAB_W + C) / 2, Y_SLOT - (TP + C) / 2)
                        for s in (-1, 1)])
    slab = G.rrect(FOOT_W, FOOT_D, 7.0, -FOOT_W / 2, -FOOT_D / 2).difference(sock)
    return [Part("foot", "walnut_6", slab, poses=[flat(0, 0, 0), flat(0, 0, TF)],
                 note="2 identical walnut slabs glued into a 12.8 mm foot, sockets lined up (push the panel tabs "
                      "through both while the glue grabs). 4 felt pads underneath.")]


# ================================================================ costing (costing.py rates)
HW_COST, BOX_COST = 2.20, 3.80
PRICE = 129
MARKET = "Etsy custom race-route signs / marathon map plaques: $45-95 for one-layer engraved or UV prints, " \
         "$95-160 for layered hardwood routes with a stand or frame"


def cost(parts, price=PRICE, n=10):
    """costing.py method per part: bounding-box material x waste, cut length x rate, engraving $/sq in.
    Two orders (Pololu birch; Ponoko walnut + gold, priced at the costing.py rates like the round 15 kits),
    each route minimum spread over a batch of n; hardware, box and card fee per unit."""
    tot, vend = 0.0, {}
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        x0, y0, x1, y1 = p.shape.bounds
        mat = (x1 - x0) / 25.4 * (y1 - y0) / 25.4 / 144 * costing.WASTE * sqft
        cut = p.shape.boundary.length / 25.4 * cut_rate
        eng = costing.engrave_sqin(p.engrave) * costing.ENGRAVE_PER_SQIN
        c = p.qty * (mat + cut + eng)
        tot += c
        v = "Pololu" if p.material.startswith("birch") else "Ponoko"
        vend.setdefault(v, [0.0, set()])
        vend[v][0] += c
        vend[v][1].add(p.material)
    fab = 0.0
    for v, (c, mats) in vend.items():
        mn = costing.ROUTE_MIN["Pololu"] + costing.ROUTE_MIN_EXTRA_MAT["Pololu"] * (len(mats) - 1)
        fab += max(c * n, mn) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    unit = fab + HW_COST + BOX_COST + fee
    return unit, (price - unit) / price, tot, {v: round(c, 2) for v, (c, _) in vend.items()}


def price_for(parts, margin=0.5):
    p = 30.0
    while cost(parts, p)[1] < margin and p < 600:
        p += 1.0
    return p


# ================================================================ product
def build(name=NAME, race=RACE, distance=DISTANCE, unit=UNIT, time=TIME, date=DATE, latlon=None, tick=TICK,
          rotate=0.0, source="the fictional sample course (procedural, example_route())"):
    latlon = latlon or example_route()
    r = route_from_latlon(latlon, rotate)
    shape = route_shape(r)
    panel, name_line = panel_part(r, shape, name, time, date, distance, unit, tick)
    plate, plate_text = plate_part(race, distance, unit)
    route = Part("route", "walnut_3", shape, poses=[upright(-PW / 2, Y_SLOT - TP / 2, 2 * TF)],
                 note=f"Walnut route line, ONE piece, {LINE_W:.0f} mm wide, start disc + finish bar; glued raised "
                      "on the panel (the engraved START ring and tick bars locate it).")
    parts = [panel, route, plate] + foot_parts()
    unit_c, margin, fab, vend = cost(parts)
    p50 = price_for(parts)
    rb = shape.bounds
    km = r["metres"] / 1000
    summary = (f"Race-route trophy, {PW:.0f} x {PH:.0f} mm panel (9 x 12 in) standing in a {FOOT_W:.0f} x "
               f"{FOOT_D:.0f} mm walnut foot, {PH + 2 * TF - TAB_H + 0.0:.0f} mm tall overall (or hung on the wall). "
               f"The runner's own course from their GPX file ({km:.1f} km measured, drawn {rb[2] - rb[0]:.0f} x "
               f"{rb[3] - rb[1]:.0f} mm) is cut as one continuous {LINE_W:.0f} mm walnut line and glued raised on "
               f"birch, with engraved START and FINISH markers and a tick every {tick:g} {unit.upper()}; a gold "
               f"mirror plate reads \"{plate_text}\" and the panel is engraved \"{name_line}\".")
    hardware = [
        "Wood glue (Titebond II), 5 ml sachet + 1 cotton swab - route line onto the panel, the 2 foot slabs",
        "1 x 3M VHB double-sided tape 190 x 12 mm (gold plate)",
        "4 x self-adhesive felt pads 10 mm (under the foot)",
        "2 pairs of medium picture-hanging strips (wall option)",
    ]
    assembly = [
        "Peel the film off the gold plate. Wipe the birch panel with a dry cloth.",
        "Dry-fit the walnut route on the panel: the round start disc sits in the middle of the engraved START "
        "ring, the finish bar at FINISH, and the line edge touches each engraved distance tick. Mark one or "
        "two spots with a pencil if it helps.",
        "Lift the route off, run a THIN bead of wood glue along its back with the swab (keep 1 mm from the "
        "edges so nothing squeezes out), lay it back on the marks and press it down along its whole length. "
        "Put a book on it for 30 minutes. Wipe any squeeze-out at once with a damp cloth.",
        "Stick the VHB tape on the back of the gold plate and press it on the panel under the route, centred "
        "in the space above your name line.",
        "Glue the two walnut foot slabs together with the sockets lined up: push the panel tabs through both to "
        "align them, pull the panel out again and let the foot dry 30 minutes under a weight. Stick on the 4 "
        "felt pads.",
        "Stand the panel in the foot (tabs down into the sockets). To hang it instead, use the picture-hanging "
        "strips on the back and leave the foot off.",
    ]
    order_howto = (
        "\n\n## How an order is made\n\n"
        "**What the customer sends:** the GPX file of the run (Strava: activity > ... > Export GPX; Garmin "
        "Connect: activity > gear icon > Export to GPX), or a list of lat,lon points; the name, race name, "
        "distance + unit (MI or KM), finish time and date exactly as they want them engraved; optionally a "
        "rotation (north is up by default) and the tick spacing (default 5 of their unit).\n\n"
        "**The command** (from 08_Tools/keepsake_gen):\n\n"
        "```\npython kit_finish_line_route_trophy.py --gpx order.gpx --name \"ELENA RUIZ\" "
        "--race \"LAKE LAS VEGAS HALF MARATHON\" --distance 13.1 --unit MI --time 1:52:07 --date 03.08.2026 "
        "--order 1042\n```\n\n"
        "or for many orders `python kit_finish_line_route_trophy.py --csv orders.csv` (columns name, race, "
        "distance, unit, time, date, gpx or points [, tick, rotate, order_id]; gpx paths are relative to the "
        "CSV). Each order gets a folder in 06_Production_Files/finish-line-route-trophy/batch/<batch>/ with "
        "`route` (walnut 3.2, cut), `panel` (birch 6, cut + engrave), `plate` (gold mirror 3, cut + engrave, "
        "ALREADY MIRRORED for back-face engraving) as DXF + SVG, a `<order>_proof.png` to send the customer, and "
        "a line in batch_manifest.csv with the measured distance and status. A route that cannot be made one "
        "piece, or a GPX with no points, is reported as ERROR on its row.\n\n"
        "**What goes to the fabricator:** Pololu gets the panel file (birch 6 mm, cut + engrave). Ponoko gets "
        "the route (walnut 3.2 mm) and the plate (gold mirror 3 mm, engrave the back) plus the stock foot file "
        "`finish-line-route-trophy__foot.dxf` x 2 (walnut 6.4 mm; the same for every order, can be cut ahead "
        "in 20s). Only route, panel and plate change per order.")
    fulfil = (
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who |\n|---|---|\n"
        "| Cut + engrave the birch panel | Pololu |\n"
        "| Cut the walnut route and the 2 foot slabs, cut + back-engrave the gold plate | Ponoko (one order, 3 "
        "materials) |\n"
        "| Glue sachet, swab, VHB strip, felt pads, hanging strips (pre-counted bag) | Hardware supplier, "
        "drop-shipped to the packer |\n"
        "| Run the order command, look at the proof PNG, send it to the customer, upload the 3 files | Andrew "
        "(about 5 minutes per order) |\n"
        "| Combine the Pololu panel and the Ponoko parts into one box | Andrew or a packer (the one real touch "
        "point) |\n"
        "| Glue the route and the foot, stick the plate (about 15 minutes + 30 min drying) | Customer |\n\n"
        "Still needs Andrew's hands: the proof check and putting two vendors' parts in one box. Remove the "
        "second by moving the birch panel to Ponoko too (Ponoko stocks birch ply; one order, one box, a few "
        "dollars more), and the first with an upload form that runs this command and emails the proof.")
    notes = (
        f"Built 2026-11-03 from the written concept (round 16 #209; no concept image, no Codex, no image API). "
        f"Default route: {source}; the sample is written out as sample_course.gpx (python "
        f"kit_finish_line_route_trophy.py --example-gpx) so the GPX path is exercised end to end. "
        "ROUTE PIPELINE: GPX trkpt / rtept / wpt (or lat,lon list) -> equirectangular projection about the "
        "mean latitude -> optional rotation -> scale to fit the "
        f"{WIN[2] - WIN[0]:.0f} x {WIN[3] - WIN[1]:.0f} mm route window (north up, aspect kept) -> Douglas-"
        "Peucker 0.45 mm (strips GPS jitter) -> 3 Chaikin passes (no needle corners) -> refit -> 4 mm round-"
        f"capped line + {2 * START_R:.0f} mm start disc + {FIN_L:.0f} mm finish bar -> close at {CLOSE} mm "
        "(where two stretches run closer than 2.4 mm the air between them is filled, so there is never a "
        "sliver or a thin web) -> holes < 30 mm2 filled -> must be ONE polygon, else the order errors. Crossings "
        "and shared out-and-back roads merge into one connected piece by construction (union of one buffered "
        "path). Ticks are placed by measured GPS distance scaled to the official distance; labels are placed "
        "by a search for the nearest spot clear of the walnut and of each other. "
        "DESIGN: one walnut line, one gold accent, the birch left bare: no map, no clip art; Josefin Sans "
        "SemiBold for the tracked caps (plate, markers), Fraunces SemiBold for the name line. "
        "VENDOR SPLIT: Pololu - the birch panel (birch is Pololu stock). Ponoko - walnut route, walnut foot "
        "(Pololu has no walnut) and the gold mirror plate (Pololu has no colour acrylic): 1 acrylic colour. No "
        "UV print. "
        f"PRICE ${PRICE} is a guess at the market ({MARKET}). COST (costing.py rates, Ponoko priced at the "
        f"same rates, batch 10, ${HW_COST:.2f} hardware, ${BOX_COST:.2f} 13 x 10 in flat mailer, card fee): "
        f"fabrication ${fab:.2f} (Pololu ${vend.get('Pololu', 0):.2f}, Ponoko ${vend.get('Ponoko', 0):.2f}), "
        f"unit ${unit_c:.2f}, margin {margin * 100:.1f}% at ${PRICE}; 50% needs ${p50:.0f}. Most of the cost "
        "is cut length (the route outline is twice the course length, plus the 9 x 12 panel perimeter). "
        "NEEDS A TEST CUT: a 4 mm x 3.2 mm walnut line about 1 m long survives unpacking (ship it in its "
        "sheet skeleton or between card), the glue line, and tab fit (6.0 mm birch in 6.15 mm sockets through "
        "2 slabs)." + order_howto + fulfil)
    return Product(
        SLUG, "Finish Line Route Trophy", PRICE, "award", summary, parts,
        camera="front_3q", priority=1, hardware=hardware, assembly=assembly,
        sample_text=f"{plate_text} / {name_line}",
        personalization=(
            "The runner's GPX file (or lat,lon points) - the course; name, race name, distance + unit (MI / "
            "KM), finish time, date; optional tick spacing and rotation. Customer uploads: ONE GPX export from "
            "Strava / Garmin / any watch app. CSV batch: python kit_finish_line_route_trophy.py --csv "
            "orders.csv (columns name, race, distance, unit, time, date, gpx | points [, tick, rotate, "
            "order_id])."),
        process_notes=notes,
    )


GOLD_TINT = ([0.62, 0.38, 0.07], 0.10, 0.9)   # render-only: richer gold than the stock metal in a grey studio


@product
def finish_line_route_trophy():
    import fixkit_post
    fixkit_post.reset(SLUG)
    fixkit_post.tints(SLUG, {"acrylic_gold_3": GOLD_TINT})
    return build()


# ================================================================ per-order output
def proof_png(prod, path, px=4.0):
    """Customer proof: the panel as it will look (birch, walnut line, gold plate, engraving)."""
    from PIL import Image, ImageDraw
    parts = {p.name: p for p in prod.parts}
    pan = parts["panel"]
    x0, y0, x1, y1 = pan.shape.bounds
    y0 = 0.0
    W, H = int((x1 - x0) * px) + 40, int((y1 - y0) * px) + 40
    im = Image.new("RGB", (W, H), (236, 233, 227))
    d = ImageDraw.Draw(im)

    def f(cs):
        return [((x - x0) * px + 20, (y1 - y) * px + 20) for x, y in cs]

    def fill(g, col, bg):
        for p in sorted(G.polys(g), key=lambda q: -q.area):
            d.polygon(f(p.exterior.coords), fill=col)
            for r in p.interiors:
                d.polygon(f(r.coords), fill=bg)
    birch, walnut, gold, burn, dark = (226, 205, 168), (92, 58, 36), (205, 170, 86), (128, 92, 58), (60, 42, 20)
    fill(pan.shape.intersection(box(x0, 0, x1, y1)), birch, (236, 233, 227))
    fill(pan.engrave, burn, birch)
    fill(parts["plate"].shape, gold, birch)
    fill(parts["plate"].engrave, dark, gold)
    fill(parts["route"].shape, walnut, birch)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    return path


def _mirrored(part):
    """Copy of the plate with the engraving on the BACK face (export mirrors it for back engraving)."""
    import copy
    q = copy.copy(part)
    q.engrave_face = "bottom"
    return q


def write_order(prod, out_dir, tag_):
    from r12_corp import write_part_files
    os.makedirs(out_dir, exist_ok=True)
    for p in prod.parts:
        if p.name == "foot":
            continue
        q = _mirrored(p) if p.name == "plate" else p
        suffix = "__engrave-back-MIRRORED" if p.name == "plate" else ""
        write_part_files(q, out_dir, f"{tag_}__{p.name}{suffix}",
                         f"{SLUG} - {p.name} - {tag_} - {model.MATERIALS[p.material]['label']}")
    return proof_png(prod, os.path.join(out_dir, f"{tag_}_proof.png"))


def make_order(args_or_row, base_dir=None):
    g = args_or_row.get
    gpx, pts = g("gpx") or None, g("points") or None
    if gpx and base_dir and not os.path.isabs(gpx):
        gpx = os.path.join(base_dir, gpx)
    latlon = load_route(gpx, pts) if (gpx or pts) else None
    dist = float(g("distance") or DISTANCE)
    unit = (g("unit") or UNIT).upper()
    src = f"customer GPX {os.path.basename(gpx)}" if gpx else ("customer lat,lon list" if pts else
                                                              "the fictional sample course")
    prod = build(name=(g("name") or NAME).upper(), race=(g("race") or RACE).upper(), distance=dist, unit=unit,
                 time=g("time") or "", date=g("date") or "", latlon=latlon, tick=float(g("tick") or TICK),
                 rotate=float(g("rotate") or 0.0), source=src)
    return prod


def run_csv(path, batch=None):
    import csv
    import r12_corp as R
    rows = R.read_csv(path)
    bname = batch or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(PROD_DIR, "batch", bname)
    os.makedirs(out, exist_ok=True)
    man = []
    for i, r in enumerate(rows, 1):
        rec = {"row": i, "order": R.tag(r.get("order_id", "")) or f"{i:03d}", "name": r.get("name", ""),
               "race": r.get("race", ""), "measured_km": "", "folder": "", "status": ""}
        try:
            if not (r.get("gpx") or r.get("points")):
                raise ValueError("no gpx or points for this order")
            prod = make_order(r, os.path.dirname(os.path.abspath(path)))
            tg = f"{rec['order']}_{R.tag(rec['name'])[:24]}"
            write_order(prod, os.path.join(out, tg), tg)
            km = [s for s in prod.summary.split("(") if "km measured" in s]
            rec.update(folder=tg, measured_km=km[0].split(" km")[0] if km else "", status="OK")
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:5]:6} {rec['folder'] or '-':36} {rec['name']}")
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    print("->", out)
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Finish Line Route Trophy: production files for one order or a CSV")
    ap.add_argument("--gpx")
    ap.add_argument("--points", help="'lat,lon;lat,lon;...' or a file with one lat,lon per line")
    ap.add_argument("--name")
    ap.add_argument("--race")
    ap.add_argument("--distance")
    ap.add_argument("--unit", help="MI or KM")
    ap.add_argument("--time")
    ap.add_argument("--date")
    ap.add_argument("--tick", help="tick spacing in the race unit (default 5)")
    ap.add_argument("--rotate", help="degrees counter-clockwise (default 0 = north up)")
    ap.add_argument("--order", default="order", help="order id (folder name)")
    ap.add_argument("--csv")
    ap.add_argument("--batch", help="batch folder name for --csv")
    ap.add_argument("--example-gpx", action="store_true", help="write the fictional sample course as GPX")
    ap.add_argument("--cost", action="store_true")
    a = ap.parse_args()
    if a.example_gpx:
        print("->", write_gpx(example_route(), os.path.join(PROD_DIR, "sample_course.gpx")))
    elif a.cost:
        p = build()
        u, m, fab, vend = cost(p.parts)
        print(f"fab ${fab:.2f} {vend} unit ${u:.2f} margin {m * 100:.1f}% at ${PRICE}; 50% needs "
              f"${price_for(p.parts):.0f}")
        for q in p.parts:
            print(f"  {q.name:7} x{q.qty} cut {q.shape.boundary.length:6.0f} mm  eng "
                  f"{costing.engrave_sqin(q.engrave):5.2f} sqin  bbox {q.shape.bounds[2] - q.shape.bounds[0]:.0f} x "
                  f"{q.shape.bounds[3] - q.shape.bounds[1]:.0f}")
    elif a.csv:
        man = run_csv(a.csv, a.batch)
        sys.exit(0 if all(m["status"] == "OK" for m in man) else 1)
    elif a.gpx or a.points or a.name:
        import r12_corp as R
        prod = make_order(vars(a))
        tg = R.tag(a.order) or "order"
        out = os.path.join(PROD_DIR, "batch", "single", tg)
        print("->", write_order(prod, out, tg))
        print(prod.summary)
    else:
        ap.print_help()
