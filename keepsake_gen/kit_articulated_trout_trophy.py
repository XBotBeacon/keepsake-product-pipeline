"""HERO kit (2026-12, MODEL_QUEUE row 120, HERO + LITE tier): articulated trout trophy.

No concept image (image generation paused); built from the written spec: a premium angler's articulated trout. A
segmented birch-and-walnut brown trout in FIVE sections joined on hidden brass pins, so the head and tail swing
(real clevis-and-tongue pin joints with clearance, a stop pin in an arc slot, round seams so no gap opens when a
section swings); layered fin and scale relief on every section; a translucent green acrylic lateral line; standing
on a stacked river-stone base (topo-style contour stack of walnut / birch) with a birch plate engraved
"SAM HOLLIS" / "24 IN BROWN TROUT" / "JUNE 2027". 311 x 91 x 185 mm as posed (300 mm fish; the spec's ~360 x 200
was trimmed at Step 0 to clear 50% at $149).

Fish construction (per section, front = -Y, toward the viewer):
  L0 back cheek  birch 3     S2, S4, S5: cheek plate round the joint in front (lobe + glue pad); S3: full back + stem;
                             S1 (head) has none. Press holes for the pivot pin and the stop pin of the joint in front
  L1 core        walnut 3.2  section outline, cut back round the joint in front (room for the tongue), and a round
                             TONGUE at the back joint with the free pivot hole and the stop-pin arc slot
  L2 front skin  birch 3     section outline; NO pin holes (the pins are hidden from the front), brown-trout
                             spots and fin rays cut through it so the dark walnut core shows (stacked relief)
  L3 relief      walnut 3.2  dorsal saddle with a scalloped scale-row edge, dorsal-fin rays, head cap, eye ring
                 green 3     translucent lateral-line stripe (the one light-catching accent)
The two skins of each section form a clevis round the tongue of the section in front of it; a 1/8 in brass pin is
pushed in from the back through the back skin (press) and the tongue (free) and stops against the front skin, so
nothing shows on the front and the pin cannot fall out forward (a drop of CA glue on the back retains it).
Seams are arcs centred on the pins (convex on the rear section, concave + 0.5 mm on the front one), so a swung
section stays tight to its neighbour. The first seam reads as the gill cover.

Section 3 (middle) carries the stem: its three layers run down into a 22 x 9.4 mm stem whose tab sits in the
stone. Joint 2 and 3 swing the head and the tail ends off that fixed middle; every joint is limited to +-15 deg by
the stop pin. The preview shows the head lifted and the tail flicked (swung) so the articulation reads.

World: stone centred on x = 0, front toward -Y, z up, mm.
"""
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import polylabel  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from award_plaque_common import min_gap, min_stroke, min_web  # noqa: E402,F401
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "articulated-trout-trophy"
PRICE = 149          # HARD once reported (Step 0, see BUILD_NOTES.md)
PONOKO_MIN = 50.0

# ------------------------------------------------------------------ materials (runtime only, no shared edits)
GREEN = "acrylic_green_3"
model.MATERIALS.setdefault(GREEN, dict(t=3.0, label="Cast acrylic, translucent green 3 mm (Ponoko stock colour)",
                                       render="paint_green_photo", laser=True))
costing.RATES.setdefault(GREEN, ("Pololu", 6.0, 0.15, "ESTIMATE (FLAGGED: green acrylic rate set at runtime; Ponoko "
                                 "colour acrylic, Pololu-route proxy)", "https://www.ponoko.com/materials"))
WAL, BIR = "walnut_3", "birch_3"


def T(m):
    return model.MATERIALS[m]["t"]


# ------------------------------------------------------------------ the trout (generic shape, drawn in code)
BODY_TOP = [(0.000, -0.008), (0.012, 0.030), (0.045, 0.064), (0.115, 0.093), (0.200, 0.114), (0.300, 0.125),
            (0.400, 0.126), (0.500, 0.115), (0.600, 0.097), (0.700, 0.076), (0.790, 0.055), (0.850, 0.046)]
# caudal fin: two rounded lobes and a shallow rounded fork (QA 2026-12-17: no spiky points)
TAIL = [(0.880, 0.050), (0.915, 0.072), (0.950, 0.104), (0.974, 0.128), (0.990, 0.131), (0.997, 0.116),
        (0.990, 0.082), (0.976, 0.040), (0.968, 0.000), (0.976, -0.040), (0.990, -0.082), (0.997, -0.116),
        (0.990, -0.131), (0.974, -0.128), (0.950, -0.104), (0.915, -0.072), (0.880, -0.050)]
BODY_BOT = [(0.850, -0.045), (0.790, -0.053), (0.700, -0.071), (0.600, -0.090), (0.500, -0.102), (0.400, -0.108),
            (0.300, -0.105), (0.200, -0.094), (0.120, -0.074), (0.070, -0.058), (0.035, -0.046), (0.008, -0.030)]
# real trout fins (closed Catmull-Rom curves): rounded leading edge, swept-back concave trailing edge
FINS = {
    "dorsal": [(0.362, 0.110), (0.380, 0.140), (0.398, 0.168), (0.418, 0.186), (0.438, 0.190), (0.452, 0.182),
               (0.458, 0.166), (0.466, 0.146), (0.482, 0.126), (0.505, 0.106), (0.440, 0.100)],
    "adipose": [(0.750, 0.056), (0.762, 0.074), (0.778, 0.084), (0.792, 0.082), (0.800, 0.070), (0.808, 0.052),
                (0.780, 0.046)],
    "pelvic": [(0.530, -0.094), (0.552, -0.122), (0.576, -0.150), (0.596, -0.164), (0.608, -0.158),
               (0.606, -0.136), (0.608, -0.112), (0.622, -0.088), (0.575, -0.082)],
    "anal": [(0.708, -0.064), (0.728, -0.096), (0.752, -0.126), (0.774, -0.142), (0.788, -0.138),
             (0.789, -0.116), (0.794, -0.090), (0.808, -0.054), (0.760, -0.050)],
}
# fin-ray score lines: (fin, fan pivot u/v (inside the body), number of rays, inset from the fin edge mm)
RAYS = {"dorsal": ((0.455, 0.060), 6), "pelvic": ((0.560, -0.060), 4), "anal": ((0.742, -0.030), 5)}
PECTORAL = [(0.160, -0.046), (0.190, -0.058), (0.225, -0.074), (0.255, -0.092), (0.262, -0.100), (0.250, -0.101),
            (0.228, -0.094), (0.196, -0.080), (0.170, -0.066)]
SCORE_W = 0.6           # visible width of a vector-score line (engraved as a 0.6 mm line)
JOINTS_U = (0.25, 0.53, 0.70, 0.845)


def _catmull(pts, n=10, closed=True):
    out = []
    m = len(pts)
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0, p1, p2, p3 = (pts[(i - 1) % m], pts[i], pts[(i + 1) % m], pts[(i + 2) % m])
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    return out


def body(L):
    """Trout body without fins (mm, snout at x = 0, midline y ~ 0)."""
    pts = [(u * L, v * L) for u, v in BODY_TOP + TAIL + BODY_BOT]
    return Polygon(_catmull(pts, 12)).buffer(0)


def fin(L, k):
    return Polygon(_catmull([(u * L, v * L) for u, v in FINS[k]], 10)).buffer(0)


def _rays(fin_shape, base_shape, n, inset=1.3, t0=0.08, t1=0.92):
    """n score lines across a fin: from points along its root (where it meets `base_shape`) to matching points
    along its free edge, leading edge first; stopped `inset` mm inside the fin outline."""
    edge = fin_shape.exterior.difference(base_shape.buffer(0.4))
    edge = max(getattr(edge, "geoms", [edge]), key=lambda g: g.length)
    root = fin_shape.exterior.intersection(base_shape.buffer(0.4))
    rp = [c for g in getattr(root, "geoms", [root]) for c in g.coords]
    if len(rp) < 2:
        return []
    e0, e1 = Point(edge.coords[0]), Point(edge.coords[-1])
    r0, r1 = min(rp, key=lambda c: e0.distance(Point(c))), min(rp, key=lambda c: e1.distance(Point(c)))
    inner = fin_shape.buffer(-inset)
    out = []
    for i in range(n):
        t = t0 + (t1 - t0) * i / max(n - 1, 1)
        a = (r0[0] + (r1[0] - r0[0]) * t, r0[1] + (r1[1] - r0[1]) * t)
        b = edge.interpolate(t, normalized=True)
        ln = LineString([(a[0] - (b.x - a[0]) * 0.3, a[1] - (b.y - a[1]) * 0.3), (b.x, b.y)]).intersection(inner)
        out += [g for g in getattr(ln, "geoms", [ln]) if not g.is_empty and g.length > 1.8]
    return out


def fin_scores(L, tail=True, pectoral=True, fins=None):
    """Fin rays as single vector-score lines (dorsal / pelvic / anal / adipose-free, caudal and pectoral)."""
    bd = body(L)
    lines = []
    for k, (_, n) in RAYS.items():
        if fins is not None and k not in fins:
            continue
        f = max(G.polys(fin(L, k).difference(bd)), key=lambda p: p.area)
        lines += _rays(f, bd, n)
    if tail:
        tl = max(G.polys(bd.intersection(box(0.905 * L, -L, 2 * L, L))), key=lambda p: p.area)
        for v in (-0.108, -0.072, -0.036, 0.0, 0.036, 0.072, 0.108):
            ray = LineString([(0.86 * L, 0.30 * v * L), (1.05 * L, 1.30 * v * L)])
            seg = ray.intersection(tl.buffer(-1.6))
            lines += [g for g in getattr(seg, "geoms", [seg]) if not g.is_empty and g.length > 2.5]
    if pectoral:
        pec = pectoral_shape(L)
        r = (PECTORAL[0][0] * L + 2.0, PECTORAL[0][1] * L - 1.0)
        for t in (0.30, 0.38, 0.46, 0.54, 0.62):
            q = pec.exterior.interpolate(t, normalized=True)
            ln = LineString([r, (q.x, q.y)]).intersection(pec.buffer(-1.4))
            lines += [g for g in getattr(ln, "geoms", [ln]) if not g.is_empty and g.length > 1.8]
    return lines


def pectoral_shape(L):
    return Polygon(_catmull([(u * L, v * L) for u, v in PECTORAL], 10)).buffer(0)


def score_geom(lines):
    return unary_union([ln.buffer(SCORE_W / 2, cap_style="round", quad_segs=4) for ln in lines]) if lines else None


def outline(L, mouth=True):
    """Full silhouette: body + dorsal / adipose / pelvic / anal fins, rounded, with the mouth line cut in."""
    fins = [fin(L, k) for k in FINS]
    g = unary_union([body(L)] + fins).buffer(L * 0.006, quad_segs=8).buffer(-L * 0.006, quad_segs=8)
    if mouth:
        mw = 2.4
        ln = LineString([(-2.0, -0.010 * L), (0.075 * L, -0.020 * L)])
        g = g.difference(ln.buffer(mw / 2, cap_style="flat")).difference(Point(0.075 * L, -0.020 * L).buffer(mw / 2 + 0.3))
        g = max(G.polys(g), key=lambda p: p.area)
    return g


def half_height(L, u):
    b = body(L)
    x = u * L
    seg = b.intersection(LineString([(x, -L), (x, L)]))
    y0, y1 = seg.bounds[1], seg.bounds[3]
    return (y0 + y1) / 2, (y1 - y0) / 2


def lat_y(L, x):
    """Lateral line (stripe centre) height at x: a gentle curve from the gill to the tail root."""
    u = x / L
    return L * (0.022 - 0.020 * (u - 0.15) - 0.010 * math.sin(math.pi * min(max(u, 0), 1)))


def stripe(L, x0, x1, w):
    pts = [(x, lat_y(L, x)) for x in [x0 + (x1 - x0) * k / 60 for k in range(61)]]
    return LineString(pts).buffer(w / 2, cap_style="round", quad_segs=8)


def spots(L, region, d=(4.6, 6.0), n=60, seed=11, keep=3.2):
    """Brown-trout spots (cut-through holes) scattered in `region`, >= 2.2 mm webs."""
    rnd = random.Random(seed)
    minx, miny, maxx, maxy = region.bounds
    out = []
    tries = 0
    while len(out) < n and tries < 4000:
        tries += 1
        r = rnd.uniform(*d) / 2
        c = Point(rnd.uniform(minx, maxx), rnd.uniform(miny, maxy))
        if not region.buffer(-(r + keep)).contains(c):
            continue
        if any(c.distance(o.centroid) < r + o_r + 2.6 for o, o_r in out):
            continue
        out.append((c.buffer(r, quad_segs=10), r))
    return [o for o, _ in out]


# ------------------------------------------------------------------ hero fish: joints and layers
L_FISH = 300.0
CLR = 0.5               # seam clearance (radial)
PIN_D = 3.175           # 1/8 in brass rod
PIN_PRESS = 3.05        # press fit in the back skin
PIN_FREE = 3.40         # free turning hole in the tongue (0.225 mm diametral clearance)
SWING = 15.0            # +- deg, limited by the stop pin in its arc slot
SLOT_W = PIN_D + 0.45


def joints(L=L_FISH, us=JOINTS_U):
    out = []
    for u in us:
        yc, h = half_height(L, u)
        R = 1.15 * h + 2.0
        out.append(dict(u=u, P=(u * L, yc), R=R, Rt=0.55 * R, rs=R - 7.0))
    return out


def _disc(P, r):
    return Point(P).buffer(r, quad_segs=32)


NECK = 55.0             # half-angle of the core neck joining the tongue to its section (clear of the swept zone)


def _sector(P, r, a_mid, half):
    pts = [P] + [(P[0] + r * math.cos(math.radians(a)), P[1] + r * math.sin(math.radians(a)))
                 for a in [a_mid - half + 2 * half * k / 40 for k in range(41)]]
    return Polygon(pts)


def _arc_slot(P, r, a_mid, half, w):
    pts = [(P[0] + r * math.cos(math.radians(a)), P[1] + r * math.sin(math.radians(a)))
           for a in [a_mid - half + 2 * half * k / 40 for k in range(41)]]
    return LineString(pts).buffer(w / 2, quad_segs=10)


def web_clean(g, w=2.15):
    """Laser clean-up: open the shape at w so no web or tip is thinner than 2 mm."""
    return g.buffer(0).buffer(-w / 2, quad_segs=8).buffer(w / 2, quad_segs=8)


def sections(L=L_FISH, us=JOINTS_U, stem=None):
    """Five sections: dict(skin, core, back) shapes in fish coordinates + joint list.
    stem = (x_centre, width, y_bottom) adds the stem to section 3 (index 2)."""
    fish = outline(L)
    J = joints(L, us)
    xs = [-1e3] + [j["P"][0] for j in J] + [1e4]
    out = []
    for i in range(len(J) + 1):
        band = fish.intersection(box(xs[i], -L, xs[i + 1], L))
        skin, core = band, band
        if i > 0:                      # front joint: this section is the clevis (lobe) round the tongue in front
            jp = J[i - 1]
            skin = unary_union([skin, fish.intersection(_disc(jp["P"], jp["R"]))])
        if i < len(J):                 # back joint: the core carries the tongue + neck
            jn = J[i]
            core = core.difference(_disc(jn["P"], jn["R"] + CLR))
            tongue = unary_union([_disc(jn["P"], jn["Rt"]), _sector(jn["P"], jn["R"] + 6.0, 180.0, NECK)])
            core = unary_union([core, tongue.intersection(fish)])
        if stem is not None and i == 2:
            xc, w, yb = stem
            st = box(xc - w / 2, yb, xc + w / 2, fish.intersection(box(xc - 1, -L, xc + 1, L)).bounds[1] + 6)
            skin = unary_union([skin, st])
            core = unary_union([core, st])
        # clearances last, so nothing added above can reach into a neighbour's swept zone
        if i > 0:
            jp = J[i - 1]
            core = core.difference(_disc(jp["P"], jp["Rt"] + CLR))
        if i < len(J):
            jn = J[i]
            skin = skin.difference(_disc(jn["P"], jn["R"] + CLR))
            core = core.difference(_disc(jn["P"], jn["R"] + CLR).difference(
                unary_union([_disc(jn["P"], jn["Rt"]), _sector(jn["P"], jn["R"] + 6.0, 180.0, NECK)])))
            core = core.difference(_disc(jn["P"], PIN_FREE / 2))
            core = core.difference(_arc_slot(jn["P"], jn["rs"], 180.0, SWING + math.degrees(SLOT_W / 2 / jn["rs"]),
                                             SLOT_W))
        back = skin
        if i == 0:
            back = None                # head: no back skin (it is not a clevis); its core shows from behind
        elif i != 2:                   # cheek plate only: lobe + a rounded glue pad behind it (pins + clevis)
            jp = J[i - 1]
            pad = unary_union([_disc(jp["P"], jp["R"]), _disc((jp["P"][0] + 0.45 * jp["R"], jp["P"][1]), jp["R"])])
            back = skin.intersection(pad)
            if i < len(J):
                back = back.difference(_disc(J[i]["P"], J[i]["R"] + CLR))
        if i > 0:
            jp = J[i - 1]
            sp = (jp["P"][0] - jp["rs"], jp["P"][1])
            back = back.difference(_disc(jp["P"], PIN_PRESS / 2)).difference(_disc(sp, PIN_PRESS / 2))
        clean = lambda g: max(G.polys(web_clean(g)), key=lambda p: p.area)   # noqa: E731
        out.append(dict(skin=clean(skin), core=clean(core), back=None if back is None else clean(back)))
    return out, J


def swing_check(secs, J, angle=SWING):
    """Largest overlap (mm^2) between neighbouring sections' layers when one is swung +-angle about its pin."""
    worst = 0.0
    for i, j in enumerate(J):
        for a in (-angle, -angle / 2, angle / 2, angle):
            for key in ("skin", "core"):
                moved = affinity.rotate(secs[i + 1][key], a, origin=j["P"])
                worst = max(worst, moved.intersection(secs[i][key]).area if key == "skin" else 0.0)
            # tongue (front section's core) vs rear section's core
            mc = affinity.rotate(secs[i + 1]["core"], a, origin=j["P"])
            worst = max(worst, mc.intersection(secs[i]["core"]).area)
    return worst


def relief(L, secs, J, front_skin_spots=True, single=False, n_spots=None, skin_rays=False, line=(0.12, 0.775),
           pectoral=True, scallops=True, fin_rays=False, spot_d=(4.6, 6.0), spot_low=-0.075, spot_keep=3.2,
           spot_seed=7, scores=True, tail_scores=True, score_fins=None):
    """Per section: front skin (spots + eye cut through; fin rays as vector-score lines), L3 walnut relief (scalloped
    saddle that stops at the dorsal fin, eye ring, pectoral fin with score rays), L3 green lateral line.
    skin_rays / fin_rays are kept for old callers and ignored (rays are score lines now, not slots)."""
    fish = outline(L)
    # dorsal saddle: everything above a scalloped line ~ 0.04 L above the lateral line
    sc_r = 0.030 * L
    xs = [0.10 * L + k * sc_r * 1.6 for k in range(int(0.84 * L / (sc_r * 1.6)) + 1)]
    sad_line = [(x, lat_y(L, x) + 0.040 * L) for x in xs]
    saddle = Polygon([(-5, L)] + [(-5, sad_line[0][1])] + sad_line + [(sad_line[-1][0], L)])
    if scallops:                       # scale-row edge
        saddle = saddle.difference(unary_union([Point(x + sc_r * 0.8, y).buffer(sc_r * 0.62, quad_segs=10)
                                                for x, y in sad_line]))
    bd = body(L)
    dorsal = fin(L, "dorsal").difference(bd)
    saddle = saddle.difference(dorsal.buffer(1.6))           # the dorsal fin stays birch, with its score rays
    sc_lines = fin_scores(L, tail=tail_scores, pectoral=pectoral, fins=score_fins) if scores else []
    pec = pectoral_shape(L)
    eye_c = (0.085 * L, 0.035 * L)
    out = []
    for i, s in enumerate(secs):
        skin = s["skin"]
        inner = skin.buffer(-2.2)
        cut = []
        # spots: on the birch flank between the saddle and the belly, not under the stripe or the relief
        if front_skin_spots and (0 < i < 4 or single):
            band = inner.difference(saddle.buffer(1.5)).difference(stripe(L, -10, L, 9.0)).intersection(
                box(-1e3, spot_low * L, 1e4, L)).difference(pec.buffer(2.5))
            if single:
                band = band.intersection(box(0.28 * L, -L, 0.78 * L, L))
            cut += spots(L, band, d=spot_d, n=n_spots or (6 if i == 1 else 4), seed=spot_seed + i, keep=spot_keep)
        if i == 0:
            cut.append(Point(eye_c).buffer(3.2, quad_segs=16))
        front = skin.intersection(fish.buffer(0.3)).difference(unary_union(cut))   # stem: core + back only
        front = max(G.polys(web_clean(front)), key=lambda p: p.area)
        # L3 walnut relief: saddle, eye ring on the head, pectoral fin
        wal = saddle.intersection(skin.buffer(-1.6))
        if i == 0:
            wal = unary_union([wal.difference(Point(eye_c).buffer(9.5)),
                               Point(eye_c).buffer(6.4, quad_segs=24).difference(Point(eye_c).buffer(3.5, quad_segs=16))])
        pec_here = pectoral and (i == 1 or single)
        if pec_here:
            wal = unary_union([wal, pec.intersection(skin.buffer(-2.0))])
        wal = unary_union([p for p in G.polys(wal.buffer(-1.0).buffer(1.0)) if p.area > 30])
        # L3 green lateral line (from the gill seam to the tail root)
        gr = stripe(L, line[0] * L, line[1] * L, 5.0).intersection(skin.buffer(-1.6))
        gr = unary_union([p for p in G.polys(gr.buffer(-0.3).buffer(0.3)) if p.area > 25])
        wal = web_clean(wal) if not wal.is_empty else wal
        gr = web_clean(gr) if not gr.is_empty else gr
        # score lines: fin rays on this section's birch front (not under the walnut / green), pectoral rays on
        # the walnut pectoral fin
        f_sc = w_sc = None
        if sc_lines:
            ln_f = [g for g in sc_lines if not g.intersection(pec).length > 0.5 * g.length]
            ln_w = [g for g in sc_lines if g.intersection(pec).length > 0.5 * g.length]
            keep_f = front.buffer(-1.0).difference(unary_union([wal, gr]).buffer(0.8)) if not wal.is_empty or \
                not gr.is_empty else front.buffer(-1.0)
            f_sc = score_geom(ln_f)
            f_sc = f_sc.intersection(keep_f) if f_sc is not None else None
            if pec_here and ln_w and not wal.is_empty:
                w_sc = score_geom(ln_w).intersection(wal.buffer(-0.8))
            f_sc = None if f_sc is None or f_sc.area < 1.0 else f_sc
            w_sc = None if w_sc is None or w_sc.area < 1.0 else w_sc
        out.append(dict(front=front, walnut=wal, green=gr, score_front=f_sc, score_walnut=w_sc))
    return out


# ------------------------------------------------------------------ river-stone base (contour stack, topo idea)
STONE_A, STONE_B = 108.0, 44.0
STONE_MATS = [WAL, BIR, WAL, BIR]
STONE_SCALE = [1.00, 0.86, 0.70, 0.54]
STONE_SHIFT = [(0, 0), (-5, 1.5), (-8, 3.0), (-11, 6.0)]


def stone_layer(k, a=STONE_A, b=STONE_B, scale=STONE_SCALE, shift=STONE_SHIFT, seed=5):
    """Smooth river-stone contour: superellipse with low-frequency wobble that drifts a little from layer to layer."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 2 * math.pi) for _ in range(4)]
    s = scale[k]
    pts = []
    for n in range(240):
        t = 2 * math.pi * n / 240
        c, si = math.cos(t), math.sin(t)
        e = 2.6
        r = 1.0 / ((abs(c) ** e + abs(si) ** e) ** (1 / e))
        w = 1 + 0.035 * math.sin(2 * t + ph[0] + 0.4 * k) + 0.025 * math.sin(3 * t + ph[1] - 0.3 * k) \
            + 0.015 * math.sin(5 * t + ph[2] + 0.7 * k)
        pts.append((shift[k][0] + a * s * r * c * w, shift[k][1] + b * (0.55 + 0.45 * s) * r * si * w))
    return Polygon(pts).buffer(0)


# ------------------------------------------------------------------ lettering (Fraunces Medium opsz 9, unthickened)
# MODEL_BUILD_BRIEF_NICHE.md (2026-12-17): clean classic serif at normal weight, Fraunces Medium at the small-text
# optical size (static instance bundled as fonts/Fraunces-Medium-Opsz9.ttf), never thickened. The plate text is
# ENGRAVED (raster), so its floor is: caps >= 9.5 mm, stem >= 1.7, hairline >= 0.5, gap >= 0.7 mm; tight crotches
# get 0.35 mm inside-corner rounding only. Name is the big line (13.5 mm, open tracking), catch + date 9.5 mm.
FONT = "display_medium9"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
MIN_CAP, MIN_STEM, MIN_HAIR, MIN_GAP = 9.5, 1.7, 0.5, 0.7
CROTCH_R = 0.35
TRACK = dict(name=0.12, catch=0.095, date=0.13)   # tracking, x cap (mm per letter gap)


def _track(cap, key):
    return TRACK.get(key, 0.11) * cap


def _run(s, cap, key):
    g = G.text(s, FONT, cap, 0.0, 0.0, "left", _track(cap, key))
    return g.buffer(CROTCH_R, join_style=1).buffer(-CROTCH_R, join_style=1)      # inside-corner rounding only


def serif_line(s, cap, cx, base, key="catch"):
    g = _run(s, cap, key)
    if g.is_empty:
        return None, 0.0
    minx, _, maxx, _ = g.bounds
    return affinity.translate(g, cx - (minx + maxx) / 2, base), maxx - minx


def line_width(s, cap, key="catch"):
    return G.text_width(s, FONT, cap) + _track(cap, key) * max(len(s) - 1, 0)


def stem_width(cap):
    """Main stem (mm): horizontal section through 'I' at half cap height."""
    g = G.text("I", FONT, cap, 0.0, 0.0, "left")
    bb = g.bounds
    return g.intersection(LineString([(bb[0] - 1, cap / 2), (bb[2] + 1, cap / 2)])).length


def min_stem(g):
    """Thinnest main stem (mm) among the engraved letters (each letter's widest inscribed circle)."""
    ps = [p for p in G.polys(g) if p.area > 0]
    if not ps:
        return 99.0
    tall = max(p.bounds[3] - p.bounds[1] for p in ps)
    ws = [2 * polylabel(p, tolerance=0.02).distance(p.exterior) for p in ps
          if p.bounds[3] - p.bounds[1] >= 0.5 * tall]
    return min(ws) if ws else 99.0


def fit_cap(s, cap, cmin, wmax, key="catch"):
    c = cap
    while c >= cmin - 1e-9:
        if line_width(s, c, key) <= wmax:
            return c
        c = round(c - 0.25, 2)
    return None


# ------------------------------------------------------------------ plate + text checks
PLATE_W, PLATE_H, PLATE_R = 180.0, 56.0, 5.0
PLATE_TAB_W = 60.0
LINES = [("name", 13.5, 9.5), ("catch", 9.5, 9.5), ("date", 9.5, 9.5)]
NAME, CATCH, DATE = "SAM HOLLIS", "24 IN BROWN TROUT", "JUNE 2027"
LONG = dict(name="MAXIMILIAN OKAFO", catch="29 IN GOLDEN TROUT", date="DECEMBER 31 2027")
MAX_LEN = dict(name=16, catch=18, date=16)
DENY = [
    # tackle / outdoor brands
    "BASS PRO", "BASSPRO", "CABELAS", "SHIMANO", "DAIWA", "PENN", "ABU GARCIA", "RAPALA", "BERKLEY", "ORVIS", "SIMMS",
    "SAGE", "REDINGTON", "TEMPLE FORK", "TFO", "ST CROIX", "UGLY STIK", "PFLUEGER", "ZEBCO", "LEW", "LEWS", "YETI",
    "COSTA", "HUK", "COLUMBIA", "PATAGONIA", "GARMIN", "LOWRANCE", "HUMMINBIRD", "MINN KOTA", "RANGER", "TRACKER",
    "LUND", "YAMAHA", "MERCURY", "EVINRUDE", "STRIKE KING", "ZOOM", "YUM", "MEPPS", "DAIICHI", "GAMAKATSU",
    "FLY SHOP", "OUTFITTERS",
    # tournaments, clubs, organisations, sponsors (trademark-like names)
    "BASSMASTER", "BASSMASTERS", "B.A.S.S", "BASS NATION", "MLF", "MAJOR LEAGUE FISHING", "FLW", "IGFA",
    "TROUT UNLIMITED", "TU CHAPTER", "FFI", "FLY FISHERS INTERNATIONAL", "DUCKS UNLIMITED", "KVD", "TOURNAMENT",
    "TOURNEY", "CLASSIC", "CHAMPIONSHIP", "INVITATIONAL", "OPEN", "DERBY", "SERIES", "TOUR", "CLUB", "ASSOCIATION",
    "SOCIETY", "CHAPTER", "LEAGUE", "FEDERATION", "FOUNDATION", "SPONSORED", "PRESENTED", "POWERED", "INC", "LLC",
    "LTD", "CO", "COMPANY", "TEAM",
    # schools / institutions (brief: trademarked names)
    "UNIVERSITY", "COLLEGE", "STATE", "INSTITUTE", "ACADEMY", "U OF", "HIGH SCHOOL", "SCHOOL"]
NAME_RE = r"[A-Z][A-Z .'\-&]*"
CATCH_RE = r"[A-Z0-9][A-Z0-9 .'\-/]*"
DATE_RE = r"(?:(?:JAN|JANUARY|FEB|FEBRUARY|MAR|MARCH|APR|APRIL|MAY|JUN|JUNE|JUL|JULY|AUG|AUGUST|SEP|SEPT|SEPTEMBER|" \
          r"OCT|OCTOBER|NOV|NOVEMBER|DEC|DECEMBER)(?: [0-9]{1,2},?)? )?(?:19|20)[0-9]{2}|[0-9]{1,2}[./-][0-9]{1,2}[./-]" \
          r"(?:19|20)?[0-9]{2}"


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().upper().replace("’", "'"))


def deny_hits(*texts):
    out = []
    for t in texts:
        s = " " + norm(t).replace("'", "") + " "
        for w in DENY:
            if re.search(r"(?<![A-Z0-9])" + re.escape(w) + r"(?![A-Z0-9])", s):
                out.append(w)
    return sorted(set(out))


def check_text(name, catch, date):
    vals = dict(name=norm(name), catch=norm(catch), date=norm(date))
    for k, v in vals.items():
        if not v and k != "date":
            raise ValueError(f"{k} is required -> NEEDS_REVIEW")
        if len(v) > MAX_LEN[k]:
            raise ValueError(f"{k} '{v}' is {len(v)} characters, max {MAX_LEN[k]} -> NEEDS_REVIEW")
    if not re.fullmatch(NAME_RE, vals["name"]):
        raise ValueError(f"name '{name}' may only hold letters, spaces, . ' - & -> NEEDS_REVIEW")
    if not re.fullmatch(CATCH_RE, vals["catch"]):
        raise ValueError(f"catch line '{catch}' may only hold letters, digits, spaces, . ' - / -> NEEDS_REVIEW")
    if vals["date"] and not re.fullmatch(DATE_RE, vals["date"]):
        raise ValueError(f"date '{date}' must be a month + year (JUNE 2027), a year or a numeric date -> NEEDS_REVIEW")
    hits = deny_hits(*vals.values())
    if hits:
        raise ValueError(f"brand / tournament / club / institution words ({', '.join(hits)}): angler name, catch and "
                         f"date only -> NEEDS_REVIEW")
    return vals


def plate_shape():
    pl = G.rrect(PLATE_W, PLATE_H, PLATE_R)
    tab = box(PLATE_W / 2 - PLATE_TAB_W / 2, -T(BIR) + 0.3, PLATE_W / 2 + PLATE_TAB_W / 2, 1.0)
    return unary_union([pl, tab])


def plate_text(name, catch, date, k=1.0, w_max=PLATE_W - 12.0):
    """Three centred serif lines on the plate (design caps x k, never under the minimum). Raises ValueError
    (-> NEEDS_REVIEW) if a line won't fit at its minimum."""
    vals = check_text(name, catch, date)
    caps = {}
    for key, cap, cmin in LINES:
        if not vals[key]:
            caps[key] = None
            continue
        c = fit_cap(vals[key], max(round(cap * k * 4) / 4, cmin), cmin, w_max, key)
        if c is None:
            raise ValueError(f"{key} '{vals[key]}' does not fit the {w_max:.0f} mm plate at {cmin} mm letters "
                             f"-> NEEDS_REVIEW")
        caps[key] = c
    present = [k for k, _, _ in LINES if caps[k]]
    gaps = 6.2
    total = sum(caps[k] for k in present) + gaps * (len(present) - 1)
    top = PLATE_H / 2 + total / 2
    geo, y = [], top
    for k in present:
        y -= caps[k]
        g, _ = serif_line(vals[k], caps[k], PLATE_W / 2, y, k)
        geo.append(g)
        y -= gaps
    eng = unary_union(geo)
    if not G.rrect(PLATE_W, PLATE_H, PLATE_R).buffer(-4.0).contains(eng):
        raise ValueError("plate text runs within 4 mm of the plate edge -> NEEDS_REVIEW")
    return eng, caps


# ------------------------------------------------------------------ assembly / poses
STEM_X_U = 0.62
STEM_W = 22.0
FISH_X0 = -0.48 * L_FISH           # snout x in world
Z_MID = 128.0                      # pin-line height of section 3 in world
POSE_REL = [7.0, 4.0, 0.0, 6.0, 9.0]   # displayed swing (deg): S1 vs S2, S2 vs S3, fixed, S4 vs S3, S5 vs S4
PLATE_DX = -92.0                   # plate centre left of the stem, over P2 (the right stones show beside it)
PLATE_Y = -24.0                    # plate back face (world y)


def layer_y():
    """Back face (world y) of each fish layer: thickness runs toward -Y from it."""
    t0, t1, t2, t3 = T(BIR), T(WAL), T(BIR), T(WAL)
    yb_core = t1 / 2
    return dict(back=yb_core + t0, core=yb_core, front=yb_core - t1, relief=yb_core - t1 - t2,
                relief_t=(t3, T(GREEN)))


def _pose(P_local, W, a_deg, yb):
    """Pose for a fish-coordinate part rotated a_deg (CCW in the profile) about local point P_local, which lands on
    world (x, z) = W. Thickness runs toward -Y from yb."""
    b = math.radians(-a_deg)
    px, pz = P_local
    rx = px * math.cos(b) + pz * math.sin(b)
    rz = -px * math.sin(b) + pz * math.cos(b)
    return Pose((W[0] - rx, yb, W[1] - rz), (90.0, -a_deg, 0.0))


def section_frames(J, rel=POSE_REL):
    """World transform of each section: (abs angle, pivot local, pivot world). Section 3 (index 2) is fixed."""
    xoff, zoff = FISH_X0, Z_MID - J[1]["P"][1]
    fx = lambda p: (p[0] + xoff, p[1] + zoff)   # noqa: E731  fish -> world for the fixed section
    frames = [None] * 5
    frames[2] = (0.0, (0.0, 0.0), fx((0.0, 0.0)))
    # forward: S2 about J[1], S1 about J[0]
    ang = 0.0
    prev_tf = lambda p: fx(p)   # noqa: E731
    tfs = {2: prev_tf}
    for i, jidx in ((1, 1), (0, 0)):
        ang += rel[i]
        P = J[jidx]["P"]
        Wp = tfs[i + 1](P)
        a = math.radians(ang)
        tfs[i] = (lambda P=P, Wp=Wp, a=a: (lambda q: (Wp[0] + (q[0] - P[0]) * math.cos(a) - (q[1] - P[1]) * math.sin(a),
                                                      Wp[1] + (q[0] - P[0]) * math.sin(a) + (q[1] - P[1]) * math.cos(a))))()
        frames[i] = (ang, P, Wp)
    ang = 0.0
    for i, jidx in ((3, 2), (4, 3)):
        ang += rel[i]
        P = J[jidx]["P"]
        Wp = tfs[i - 1](P)
        a = math.radians(ang)
        tfs[i] = (lambda P=P, Wp=Wp, a=a: (lambda q: (Wp[0] + (q[0] - P[0]) * math.cos(a) - (q[1] - P[1]) * math.sin(a),
                                                      Wp[1] + (q[0] - P[0]) * math.sin(a) + (q[1] - P[1]) * math.cos(a))))()
        frames[i] = (ang, P, Wp)
    return frames, tfs


def fish_parts(L=L_FISH):
    stem_x = STEM_X_U * L
    st_top = sum(T(m) for m in STONE_MATS)
    tab_d = T(STONE_MATS[-1]) + T(STONE_MATS[-2]) - 0.3
    J0 = joints(L)
    yb = Z_MID - J0[1]["P"][1]                           # fish y=0 -> world z
    stem_bottom_local = (st_top - tab_d) - yb
    secs, J = sections(L, stem=(stem_x, STEM_W, stem_bottom_local))
    rel = relief(L, secs, J)
    frames, tfs = section_frames(J)
    ly = layer_y()
    parts, names = [], ["head", "shoulder", "mid", "body", "tail"]
    for i, (s, r) in enumerate(zip(secs, rel)):
        ang, P, Wp = frames[i]
        nm = f"s{i + 1}_{names[i]}"
        def pose(yb_):
            return [_pose(P, Wp, ang, yb_)]
        if s["back"] is not None:
            parts.append(Part(f"{nm}_back", BIR, s["back"], poses=pose(ly["back"]),
                              note=f"Section {i + 1} back " + ("skin + stem" if i == 2 else "cheek plate")
                                   + ", birch 3: press holes for the pivot + stop pins of the joint in front."))
        parts.append(Part(f"{nm}_core", WAL, s["core"], poses=pose(ly["core"]),
                          note=f"Section {i + 1} core, walnut 3.2" + (": round tongue, free pivot hole and stop-pin "
                                                                      "arc slot at the back joint" if i < 4 else "")
                          + (". Runs down into the stem." if i == 2 else ".")))
        parts.append(Part(f"{nm}_front", BIR, r["front"], engrave=r["score_front"], poses=pose(ly["front"]),
                          note=f"Section {i + 1} front skin, birch 3: spots cut through (walnut core shows), fin rays "
                               f"vector-scored. No pin holes (pins hidden)."))
        if not r["walnut"].is_empty:
            parts.append(Part(f"{nm}_relief", WAL, r["walnut"], engrave=r["score_walnut"], poses=pose(ly["relief"]),
                              note=f"Section {i + 1} relief, walnut 3.2: dorsal saddle with scalloped scale-row edge"
                                   + (", eye ring" if i == 0 else "") + (", pectoral fin with score rays" if i == 1 else "")
                                   + ". Glue on the front skin, edges on the guide lines of the card."))
        if not r["green"].is_empty:
            parts.append(Part(f"{nm}_line", GREEN, r["green"], poses=pose(ly["relief"]),
                              note=f"Section {i + 1} lateral line, translucent green acrylic 3. Glue with clear glue "
                                   f"dots, film off."))
    return parts, secs, J, frames, tfs


# River-stone stack (QA 2026-12-17: not stacked ovals): four irregular pebbles of different sizes, offset and
# overlapping like stones in a creek bed, alternating walnut / birch. (cx, cy, half-length, half-width, rot deg,
# seed) in world mm; layer k sits on the ones below (P3 over-reaches P2 and floats 3 mm over the bed: a shadow gap).
PEBBLES = [(-16.0, -3.0, 124.0, 38.0, 0.0, 5),    # P1: the creek bed
           (-48.0, -8.0, 62.0, 24.0, 3.0, 8),      # P2: left stone under the plate, carries the plate slot
           (46.0, 7.0, 56.0, 27.0, -9.0, 13),      # P3: right stone, stem slot (shows beside the plate)
           (53.0, 2.0, 28.0, 16.0, 12.0, 21)]      # P4: cap stone round the stem
PLATE_LAYER = 1                                    # plate tab goes into P2


def pebble(cx, cy, a, b, rot, seed):
    """Irregular rounded pebble: superellipse with seeded low-frequency wobble, slightly flattened on one flank."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 2 * math.pi) for _ in range(4)]
    amp = [rnd.uniform(0.035, 0.06), rnd.uniform(0.025, 0.04), rnd.uniform(0.01, 0.02)]
    flat = rnd.uniform(0.0, 2 * math.pi)
    pts = []
    for n in range(200):
        t = 2 * math.pi * n / 200
        c, si = math.cos(t), math.sin(t)
        e = 2.35
        r = 1.0 / ((abs(c) ** e + abs(si) ** e) ** (1 / e))
        w = 1 + amp[0] * math.sin(2 * t + ph[0]) + amp[1] * math.sin(3 * t + ph[1]) + amp[2] * math.sin(5 * t + ph[2])
        w *= 1 - 0.06 * max(0.0, math.cos(t - flat)) ** 3
        pts.append((a * r * c * w, b * r * si * w))
    g = affinity.rotate(Polygon(pts).buffer(0), rot, origin=(0, 0))
    return affinity.translate(g, cx, cy)


def pebble_parts(pebbles, mats, stem_slot, plate_slot, plate_layer, label="River-stone"):
    """Stacked pebble parts; stem slot through the top two, plate slot in `plate_layer`."""
    parts, z, n = [], 0.0, len(mats)
    for k, m in enumerate(mats):
        g = pebble(*pebbles[k])
        if k >= n - 2:
            g = g.difference(stem_slot)
        if k == plate_layer:
            g = g.difference(plate_slot)
        g = max(G.polys(web_clean(g)), key=lambda p: p.area)
        minx, miny = g.bounds[:2]
        parts.append(Part(f"stone_{k + 1}", m, affinity.translate(g, -minx, -miny),
                          poses=[Pose((minx, miny, z), (0, 0, 0))],
                          note=f"{label} pebble {k + 1} of {n} ({'walnut 3.2' if m == WAL else 'birch 3'})"
                               + ("; stem slot" if k >= n - 2 else "") + ("; plate slot" if k == plate_layer else "")))
        z += T(m)
    return parts, z


def stone_parts(stem_world_x, plate_slot):
    stem_slot = box(stem_world_x - (STEM_W + SLOT_CLEARANCE * 2) / 2, -4.75,
                    stem_world_x + (STEM_W + SLOT_CLEARANCE * 2) / 2, 4.75)
    return pebble_parts(PEBBLES, STONE_MATS, stem_slot, plate_slot, PLATE_LAYER)


_GEO = {}


def _fixed():
    """Fish + stone parts (the same for every order), computed once."""
    if not _GEO:
        fparts, secs, J, frames, tfs = fish_parts()
        stem_world_x = tfs[2]((STEM_X_U * L_FISH, 0))[0]
        px0 = stem_world_x + PLATE_DX - PLATE_W / 2
        slot = box(px0 + PLATE_W / 2 - (PLATE_TAB_W + 0.4) / 2, PLATE_Y - T(BIR) - SLOT_CLEARANCE,
                   px0 + PLATE_W / 2 + (PLATE_TAB_W + 0.4) / 2, PLATE_Y + SLOT_CLEARANCE)
        sparts, _ = stone_parts(stem_world_x, slot)
        _GEO.update(fparts=fparts, secs=secs, J=J, frames=frames, tfs=tfs, px0=px0, sparts=sparts,
                    fixed_fab=fab(sparts + fparts))
    return _GEO


BUDGET_STEPS = (1.0, 0.94, 0.88, 0.84)


def fab_max(price=None):
    price = PRICE if price is None else price
    return price * 0.5 - (price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - EXTRAS[0]


def build(name=NAME, catch=CATCH, date=DATE):
    """All posed parts for one order. Raises ValueError -> NEEDS_REVIEW on text that breaks the rules, or if the
    order's parts would cost more than the 50% margin budget even with the lettering stepped down."""
    g = _fixed()
    fparts, secs, J, frames, tfs, px0, sparts = (g[k] for k in ("fparts", "secs", "J", "frames", "tfs", "px0",
                                                                 "sparts"))
    z_l4 = sum(T(m) for m in STONE_MATS[:PLATE_LAYER + 1])
    for k in BUDGET_STEPS:
        eng, caps = plate_text(name, catch, date, k)
        plate = Part("plate", BIR, plate_shape(), engrave=eng, poses=[Pose((px0, PLATE_Y, z_l4),
                                                                           (90, 0, 0))],
                     note=f"Birch 3 name plate, {PLATE_W:.0f} x {PLATE_H:.0f} mm + tab, three serif lines engraved "
                          f"(per order). Tab into the slot of stone pebble {PLATE_LAYER + 1}.")
        v = g["fixed_fab"] + fab([plate])
        if v <= fab_max() + 1e-9:
            break
    else:
        raise ValueError(f"parts cost ${v:.2f} > ${fab_max():.2f} budget (50% margin at ${PRICE}) -> NEEDS_REVIEW")
    ms, mg, mst = min_stroke(eng), min_gap(eng), min_stem(eng)
    if ms < MIN_HAIR - 1e-6 or mg < MIN_GAP - 1e-6 or mst < MIN_STEM - 1e-6 or min(c for c in caps.values() if c) < MIN_CAP - 1e-6:
        raise ValueError(f"engraving hairline {ms:.2f} / gap {mg:.2f} / stem {mst:.2f} mm under the engraved serif "
                         f"floor {MIN_HAIR} / {MIN_GAP} / {MIN_STEM} mm -> NEEDS_REVIEW")
    parts = sparts + fparts + [plate]
    comps = []
    for i, j in enumerate(J):           # brass pins (rendered): pivot + stop per joint, pushed in from the back
        ang, P, Wp = frames[i + 1]
        tf = tfs[i + 1]
        ly = layer_y()
        for nm, q in (("pivot", j["P"]), ("stop", (j["P"][0] - j["rs"], j["P"][1]))):
            w = tf(q)
            comps.append(Component(f"pin_{nm}_{i + 1}", "cyl", (PIN_D / 2, T(BIR) + T(WAL) - 0.2), "brass",
                                   [Pose((w[0], ly["back"] - 0.1, w[1]), (90, 0, 0))],
                                   note="1/8 in brass rod pin, pushed in from the back"))
    return parts, comps, dict(caps=caps, secs=secs, J=J, eng=eng, fab=v, k=k, stroke=ms, gap=mg, stem=mst)


# ------------------------------------------------------------------ cost (costing.py rates, Ponoko only + $50 floor)
EXTRAS = (3.85, "8 brass pins 1/8 in x 6 mm (cut from rod, ~$0.40), wood-glue sachet, 6 clear glue dots, 3 g CA glue "
                "tube, 4 felt dots, 380 x 140 x 110 kraft kit box + padding, printed placement / assembly card")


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


def unit_cost(parts, n, price=PRICE, extras=EXTRAS[0]):
    v = fab(parts)
    f = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return f + extras + fee, v, v * n < PONOKO_MIN


def lowest_price(parts, n=10, lo=30, hi=400, extras=EXTRAS[0]):
    for p in range(lo, hi + 1):
        c, _, _ = unit_cost(parts, n, p, extras)
        if (p - c) / p >= 0.5:
            return p
    return None


def measures(parts):
    rows = cost_rows(parts)
    pl = next(p for p in parts if p.name == "plate")
    return dict(stroke=min_stroke(pl.engrave), gap=min_gap(pl.engrave), web=min(min_web(p.shape) for p in parts),
                eng_sqin=sum(r["eng_sqin"] for r in rows), cut_in=sum(r["cut_in"] for r in rows), rows=rows)


def overall(parts):
    pts = []
    for p in parts:
        minx, miny, maxx, maxy = p.shape.bounds
        ps = p.poses[0]
        rx, ry, rz = ps.rot
        for (x, y) in ((minx, miny), (minx, maxy), (maxx, miny), (maxx, maxy)):
            if rx == 90:
                b = math.radians(ry)
                X = x * math.cos(b) + y * math.sin(b)
                Z = -x * math.sin(b) + y * math.cos(b)
                pts.append((ps.loc[0] + X, ps.loc[1], ps.loc[2] + Z))
                pts.append((ps.loc[0] + X, ps.loc[1] - p.t, ps.loc[2] + Z))
            else:
                pts.append((ps.loc[0] + x, ps.loc[1] + y, ps.loc[2]))
                pts.append((ps.loc[0] + x, ps.loc[1] + y, ps.loc[2] + p.t))
    return [round(max(q[i] for q in pts) - min(q[i] for q in pts), 1) for i in range(3)]


@product
def articulated_trout_trophy():
    parts, comps, info = build()
    pl = next(p for p in parts if p.name == "plate")
    ms, mg = min_stroke(pl.engrave), min_gap(pl.engrave)
    assert ms >= MIN_HAIR - 1e-6, f"engraved hairline {ms:.2f} < {MIN_HAIR} mm"
    assert mg >= MIN_GAP - 1e-6, f"engraved gap {mg:.2f} < {MIN_GAP} mm"
    assert min_stem(pl.engrave) >= MIN_STEM - 1e-6
    dims = overall(parts)
    J = info["J"]
    c10, v, fl = unit_cost(parts, 10)
    caps = info["caps"]
    prod = Product(
        SLUG, "Articulated Trout Trophy", PRICE, "award",
        f"Articulated brown-trout trophy, about {dims[0]:.0f} x {dims[1]:.0f} x {dims[2]:.0f} mm "
        f"({dims[0] / 25.4:.1f} x {dims[1] / 25.4:.1f} x {dims[2] / 25.4:.1f} in): a birch-and-walnut trout in five "
        f"sections on hidden brass pins (head and tail swing +-{SWING:.0f} deg per joint), layered scale relief, "
        f"cut-through spots and vector-scored fin rays, a translucent green lateral line, on a stack of four "
        f"overlapping walnut / birch river-stone pebbles with a birch plate engraved in Fraunces serif \"{NAME}\" / \"{CATCH}\" / \"{DATE}\".",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["8 brass pins, 1/8 in (3.175 mm) x 6 mm, cut from rod (4 pivots + 4 stops)",
                  "Wood-glue sachet (~5 ml), 6 clear glue dots (green lateral line), 3 g CA glue tube (pin backs)",
                  "4 felt dots (under the stone)",
                  "Printed placement / assembly card (full-size section layouts)"],
        assembly=[
            "Peel the film off the green lateral-line pieces. The wood parts come off the laser finished; the "
            "sections are numbered S1 (head) to S5 (tail) on the card.",
            "Build each section as a sandwich, back skin (birch, with pin holes) - walnut core - front skin (birch, "
            "spotted): glue the faces together EXCEPT the round tongue at the back of the core and the round lobe at "
            "the front of the skins. Keep glue 5 mm away from those circles (they must turn). Line the edges up on "
            "the card and clamp under a book for 30 minutes.",
            "Glue the walnut relief (saddle, eye ring) on each front skin, edges on the card's guide lines, and stick "
            "the green lateral-line pieces on with the clear glue dots.",
            "Join the sections from the middle out: slide the tongue of S2 between the lobe skins of S3, line up the "
            "holes and push a brass pin in from the BACK through the pivot hole until it stops against the front "
            "skin; push the second pin through the stop hole (it runs in the curved slot). Repeat for S1, S4 and S5. "
            "One drop of CA glue on each pin end at the back keeps it in. Swing each joint: about 15 deg each way.",
            "Glue the four pebbles in order on the card's outlines (1 walnut creek bed, 2 birch on its left, 3 walnut "
            "over-reaching to the right, 4 birch cap stone). Push the stem of S3 into the stem slot (glue) and the "
            "plate's tab into the slot in pebble 2 (glue). Felt dots under the stone. Indoor use; pose the head and tail by hand.",
        ],
        sample_text=f"{NAME} / {CATCH} / {DATE}",
        personalization=f"Angler name (max {MAX_LEN['name']}), catch line (free text, max {MAX_LEN['catch']}, e.g. "
                        f"species + length) and date (optional, max {MAX_LEN['date']}) engraved on the birch plate in "
                        f"Fraunces Medium serif capitals (unthickened) at {caps['name']} / {caps['catch']} / {caps['date']} mm "
                        f"(name shrinks to 9.5 mm; nothing under 9.5 mm). Brand, tournament, club and school names go to review.",
    )
    prod.process_notes = (
        f"HERO tier (hero + lite). Price ${PRICE} (Step 0, HARD). Price is an estimate.\n\n"
        f"Joints at u = {', '.join(str(j['u']) for j in J)} of the {L_FISH:.0f} mm fish; seam radii "
        f"{', '.join(f'{j['R']:.1f}' for j in J)} mm; pins 1/8 in brass (3.175), press {PIN_PRESS} / free "
        f"{PIN_FREE} mm; swing +-{SWING:.0f} deg per joint (stop pin in arc slot); seam clearance {CLR} mm.\n\n"
        f"Vendor split: everything on ONE Ponoko order (vendors {{\"*\": \"Ponoko\"}}): walnut and green acrylic are "
        f"Ponoko-only, the birch rides the same order. Costed at costing.py Pololu-route rates as the Ponoko proxy, "
        f"$50 Ponoko floor per order. 1 acrylic colour, 2 woods. No paint or stain.\n\n"
        f"Cost batch 10: fab ${v:.2f}, unit ${c10:.2f}, margin {(PRICE - c10) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n\n"
        f"## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
        f"| Order text checked, personalised plate DXF/SVG + packing slip (personalize.py --csv; brands, tournaments, "
        f"clubs, schools -> NEEDS_REVIEW.csv) | Automated |\n"
        f"| Cut + engrave every part on one order, pack flat with the hardware bag and card | Ponoko (fabricator) |\n"
        f"| Brass pins (cut 1/8 in rod), glue, felt, boxes, printed cards | Hardware supplier -> fabricator, in bulk |\n"
        f"| Glue sections, pin the joints, stack the stone | Customer |\n\n"
        f"Still needs Andrew's hands: uploading the order folder to Ponoko, a first-article test of the pin fits "
        f"(3.05 press / 3.40 free in birch / walnut) and approving NEEDS_REVIEW rows.\n")
    return prod


if __name__ == "__main__":
    parts, comps, info = build()
    print("swing overlap mm2:", round(swing_check(info["secs"], info["J"]), 2))
    print("dims", overall(parts), "parts", len(parts), "pins", len(comps))
    for j in info["J"]:
        print("joint", j["u"], "P", tuple(round(c, 1) for c in j["P"]), "R", round(j["R"], 1), "Rt", round(j["Rt"], 1))
    rows = cost_rows(parts)
    for r in rows:
        print(f"{r['part']:20} {r['material']:15} {r['sqin']:6.1f} sqin mat ${r['mat']:.2f} cut {r['cut_in']:6.1f} in "
              f"${r['cut']:.2f} eng {r['eng_sqin']:.2f}")
    print("min web", round(min(min_web(p.shape) for p in parts), 2), "hair", round(info["stroke"], 2), "stem", round(info["stem"], 2),
          "gap", round(info["gap"], 2), "caps", info["caps"])
    for kw in ({}, LONG):
        p_, _, i_ = build(**kw)
        rr = cost_rows(p_)
        c10, v, fl = unit_cost(p_, 10)
        c1, _, _ = unit_cost(p_, 1)
        print(f"[{kw.get('name', 'default')}] ${PRICE}: fab ${v:.2f} (max ${fab_max():.2f}) k {i_['k']} caps {i_['caps']} "
              f"eng {sum(r['eng_sqin'] for r in rr):.2f} sqin cut {sum(r['cut_in'] for r in rr):.0f} in batch10 "
              f"${c10:.2f} -> {(PRICE - c10) / PRICE * 100:.1f}% (floor {'binding' if fl else 'not binding'}) "
              f"single ${c1:.2f} -> {(PRICE - c1) / PRICE * 100:.1f}%  lowest 50% ${lowest_price(p_)}")
