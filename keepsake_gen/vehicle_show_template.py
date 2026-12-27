"""Shared rich "vehicle / show award" plaque template (MODEL_QUEUE row 122; UPGRADE_TRIAGE "one rich vehicle/show
award template"). Pilot kit: kit_truck_championship_class_plaque.py.

A kit gives:
  * a VehicleArt: the vehicle as 4 layered outlines (L1 base silhouette .. L4 top), its gold mirror trim, glazing
    outlines, score-line details, the box the customer's name is engraved in, and ONE moving part: spinning wheels
    on brass Chicago-screw pins (`wheels`) or a pivoting blade on one pin (`blade`);
  * a scene kind: "road" (mountain horizon + verge + road with lane dashes), "field" (tree line + furrowed field
    rows) or "snow" (mountain horizon + white acrylic snowbank + road);
  * a PlaqueSpec: sizes, default text, price.
The template turns them into one rich plaque:
  back     walnut 3.2: the arched plaque outline with notched corners. Its 8 mm border and the header band
           above the panel are the WALNUT FRAME; the header title is engraved on the band's arc.
  panel    birch 3: sky + text field, raised 3.2 mm inside the frame. Class and event lines engraved below the road.
  scene    2 layers on the panel (far horizon + near ground), the road / rows / snowbank, lane dashes cut through.
  vehicle  L1..L4 stepped relief (alternating walnut / birch) floated 3 mm off the scene on hidden foam pads
           (shadow gap), clear acrylic panes seated in the L2 window holes on an L1 lip, gold mirror trim (the ONE
           light-catching accent), wheels (a disc, optionally + a rim disc) spinning on brass Chicago screws (cap = hub).
Lettering: Fraunces Medium (opsz 9, wght 500), fonts/Fraunces-Medium-Opsz9.ttf used as drawn (never thickened):
header in capitals, name / class / event as typed (mixed case). Raster serif floor at >= 9 mm caps: stem >= 1.7 mm,
hairline >= 0.5 mm, gap >= 0.7 mm; only a 0.35 mm inside-corner rounding is applied. Mixed-case lines stay >= 10 mm
caps (the a / e hairlines reach 0.50 mm at 10 mm), header capitals >= 9.5 mm.

World / part coordinates: x right (plaque centred on x = 0), z up from the plaque's bottom edge, the back's rear face
at y = 0 and the stack building toward the viewer (-Y). Every part is drawn in these coordinates and posed with
upright(0, y_back, 0); wheels are drawn about their centre and posed once per wheel.
"""
import math
import os
import re
import sys
from dataclasses import dataclass, field
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as A  # noqa: E402  (measuring helpers only: min_stroke / min_gap / min_web)
import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import upright  # noqa: E402
from model import MATERIALS, Component, Part, Pose  # noqa: E402

WAL, BIR, GOLD, CLEAR, WHITE = "walnut_3", "birch_3", "acrylic_gold_3", "acrylic_clear_3", "acrylic_white_3"

# ------------------------------------------------------------------ lettering
FONT = "fraunces_medium_opsz9"
G.FONTS.setdefault(FONT, os.path.join(HERE, "fonts", "Fraunces-Medium-Opsz9.ttf"))
MIN_STEM, MIN_HAIRLINE, MIN_GAP, MIN_WEB = 1.7, 0.5, 0.7, 2.0
CLOSE_R = 0.35                      # inside-corner rounding only, no thickening
TRACK = 0.35                        # extra letter spacing on top of the font's own advances (mm)
HEADER_TRACK = 0.6                  # capitals need a little more (G-R, A-M pairs close to 0.6 mm at 0.35)
WORD_GAP = 0.0                      # extra word space (the font's space advance is used as drawn)
CAP_STEP = 0.25
EDGE = 3.0                          # engraving stays this far inside its part's edge
# slide (art.slide): 3/16 in Chicago screw through a nylon spacer in a slot in the road layer
SLOT_W = 7.0                        # spacer 1/4 in (6.35) OD + 0.65 running clearance
CHAN_W = 12.0                       # panel channel the 9.5 mm barrel heads run in
PIN_HEAD_HOLE = 10.2                # front puck ring: houses the 9.5 mm screw head
SPACER_OD, SPACER_L = 6.35, 4.0


@lru_cache(maxsize=None)
def glyph(ch, cap):
    """One glyph at the given cap height, as drawn (no thickening). Returns (geom, advance)."""
    sc = cap / G._cap_height(FONT)
    g, adv = G._glyph_geom(FONT, ch)
    if g.is_empty:
        return g, adv * sc
    return affinity.scale(g, sc, sc, origin=(0, 0)), adv * sc


def run(s, cap):
    """Set a line on the font's advances (+TRACK). Returns (geom with baseline at y = 0, x from 0, width)."""
    out, x, last_ink = [], 0.0, 0.0
    for ch in s:
        g, adv = glyph(ch, round(cap, 3))
        if not g.is_empty:
            out.append(affinity.translate(g, x, 0.0))
            last_ink = x + g.bounds[2]
        x += adv + (TRACK if ch != " " else WORD_GAP)
    geo = unary_union(out)
    if geo.is_empty:
        return geo, 0.0
    x0 = geo.bounds[0]
    return affinity.translate(geo, -x0, 0.0), last_ink - x0


@lru_cache(maxsize=None)
def stem_mm(cap, lower=True):
    """Narrowest vertical stem of the face at this cap height: the I (and the l if the text has lower case) cut at
    30 % height."""
    w = 99.0
    for ch in ("Il" if lower else "I"):
        g, _ = glyph(ch, round(cap, 3))
        x0, _, x1, _ = g.bounds
        w = min(w, g.intersection(LineString([(x0 - 1, cap * 0.3), (x1 + 1, cap * 0.3)])).length)
    return w


def min_hairline(g):
    """Thinnest engraved stroke counting hairlines, glyph by glyph (the sliver allowance is per glyph, so a long
    line is not judged stricter than a short one)."""
    if g is None or g.is_empty:
        return 99.0
    return min(_hairline(p) for p in G.polys(g))


def _hairline(g, lo=0.1, hi=3.0):
    """Widest morphological opening that removes nothing but slivers < 0.3 mm."""
    for _ in range(14):
        w = (lo + hi) / 2
        o = g.buffer(-w / 2, quad_segs=8).buffer(w / 2, quad_segs=8)
        if g.difference(o).buffer(-0.15).area < 0.05:
            lo = w
        else:
            hi = w
    return lo


def min_gap(g):
    return A.min_gap(g)


_STEM = {}


def min_stem(g):
    if g is None or g.is_empty:
        return 99.0
    return _STEM.get(g.wkb, stem_mm(10.0))


def finish(g, cap, lower=True):
    """Inside-corner rounding, then the serif floor checks. Raises ValueError (-> NEEDS_REVIEW)."""
    g = g.buffer(CLOSE_R, quad_segs=8).buffer(-CLOSE_R, quad_segs=8)
    st, hl, mg = stem_mm(round(cap, 3), lower), min_hairline(g), min_gap(g)
    if st < MIN_STEM - 1e-3:
        raise ValueError(f"stem {st:.2f} mm < {MIN_STEM} mm at {cap} mm caps")
    if hl < MIN_HAIRLINE - 1e-3:
        raise ValueError(f"hairline {hl:.2f} mm < {MIN_HAIRLINE} mm at {cap} mm caps")
    if mg < MIN_GAP - 1e-3:
        raise ValueError(f"letter gap {mg:.2f} mm < {MIN_GAP} mm at {cap} mm caps")
    _STEM[g.wkb] = st
    return g


def fit(s, cap_max, cap_min, max_w):
    """Largest cap (in CAP_STEP steps) at which s fits max_w. Returns (geom at x 0 / baseline 0, cap, width)."""
    cap = cap_max
    while cap >= cap_min - 1e-6:
        g, w = run(s, cap)
        if w <= max_w + 1e-6:
            return g, cap, w
        cap = round(cap - CAP_STEP, 3)
    raise ValueError(f"'{s}' does not fit {max_w:.0f} mm at >= {cap_min} mm caps -> NEEDS_REVIEW")


def flat_line(s, cap_max, cap_min, max_w, cx, base):
    g, cap, w = fit(s, cap_max, cap_min, max_w)
    return affinity.translate(g, cx - w / 2, base), cap, w


def arc_line(s, cap, cx, cy, r_base, track=HEADER_TRACK):
    """Capitals along an upward arc (centre cx, cy), baseline radius r_base, centred on the top."""
    items, x = [], 0.0
    for ch in s:
        g, adv = glyph(ch, round(cap, 3))
        items.append((g, x, adv))
        x += adv + (track if ch != " " else WORD_GAP)
    total = x - track
    out = []
    for g, x0, adv in items:
        if g.is_empty:
            continue
        mid = x0 + adv / 2
        th = math.pi / 2 + (total / 2 - mid) / r_base
        gg = affinity.translate(g, -adv / 2, 0.0)
        gg = affinity.rotate(gg, math.degrees(th - math.pi / 2), origin=(0, 0))
        out.append(affinity.translate(gg, cx + r_base * math.cos(th), cy + r_base * math.sin(th)))
    return unary_union(out), total


# ------------------------------------------------------------------ customer text screening
DENY = re.compile(
    r"\b(INC|LLC|L\.L\.C|CORP|CORPORATION|COMPANY|CO\.|LTD|TRUCKING|FREIGHT|LOGISTICS|TRANSPORT|TRANSPORTATION|"
    r"EXPRESS|CARRIERS?|LINES|MOTORS?|ASSOCIATION|ASSN|FEDERATION|FOUNDATION|UNIVERSITY|COLLEGE|INSTITUTE|ACADEMY|"
    r"PETERBILT|KENWORTH|FREIGHTLINER|MACK|VOLVO|NAVISTAR|INTERNATIONAL|WESTERN STAR|PACCAR|CUMMINS|DETROIT|"
    r"JOHN DEERE|DEERE|CASE IH|FARMALL|KUBOTA|NEW HOLLAND|MASSEY|FORD|CHEVY|CHEVROLET|GMC|DODGE|RAM|TOYOTA|ISUZU|"
    r"HINO|WALMART|AMAZON|UPS|FEDEX|USPS|SYSCO|PEPSI|PEPSICO|COCA[- ]?COLA|COKE|ATA|NTDC|TMC|LOGO|EMBLEM|BADGE)\b")


def screen(field_name, s, max_len):
    s = " ".join((s or "").split())
    if not s:
        raise ValueError(f"{field_name} is required")
    if len(s) > max_len:
        raise ValueError(f"{field_name} '{s}' is over {max_len} characters -> NEEDS_REVIEW")
    hit = DENY.search(s.upper())
    if hit:
        raise ValueError(f"{field_name} contains '{hit.group(0)}': company, brand, association or school names are "
                         "not engraved without review -> NEEDS_REVIEW")
    return s


# ------------------------------------------------------------------ plaque outline
def plaque_outline(W, H, rise, notch):
    """Arched top (rise over the shoulders), concave quarter-round notches at the shoulders and bottom corners."""
    ra = (W * W / 4 + rise * rise) / (2 * rise)
    zc = H - ra
    g = box(-W / 2, 0, W / 2, H).intersection(Point(0, zc).buffer(ra, quad_segs=256))
    for x, z in ((-W / 2, 0), (W / 2, 0), (-W / 2, H - rise), (W / 2, H - rise)):
        g = g.difference(Point(x, z).buffer(notch, quad_segs=32))
    g = g.buffer(-0.8, quad_segs=8).buffer(0.8, quad_segs=8)       # soften the notch points
    return g, ra, zc


# ------------------------------------------------------------------ scenes (all in plaque coords)
def _ridge(x0, x1, base, pts, round_r=1.2):
    """Closed polygon from base up to a mountain ridge through pts [(x, z)], peaks slightly rounded."""
    ring = [(x0, base)] + [(x0, pts[0][1])] + list(pts) + [(x1, pts[-1][1]), (x1, base)]
    return Polygon(ring).buffer(0).buffer(-round_r, join_style=1).buffer(round_r, join_style=1)


def _wave(x0, x1, base, top, amp, n_waves, phase=0.0, n=120):
    xs = np.linspace(x0, x1, n)
    zs = top + amp * np.sin(2 * math.pi * n_waves * (xs - x0) / (x1 - x0) + phase) \
        + 0.45 * amp * np.sin(2 * math.pi * 2.3 * n_waves * (xs - x0) / (x1 - x0) + 1.7 + phase)
    return Polygon([(x0, base)] + list(zip(xs, zs)) + [(x1, base)]).buffer(0)


def dashes(x0, x1, zc, length=12.0, h=2.4, pitch=27.0, off=0.0):
    out, x = [], x0 + off
    while x + length <= x1 - 4.0:
        if x >= x0 + 4.0:
            out.append(box(x, zc - h / 2, x + length, zc + h / 2))
        x += pitch
    return unary_union(out)


def scene_road(clip, road0, road1, ridge_pts, verge_top, verge_amp=3.0, dash=True, verge=True):
    """Mountain horizon (walnut: ridge above, road band below with lane-dash slots that show the birch panel) and a
    birch verge whose rolling top hides behind the vehicle and whose straight lower edge is the road's far edge."""
    x0, _, x1, _ = clip.bounds
    far = _ridge(x0 - 5, x1 + 5, road0, ridge_pts).intersection(clip)
    if dash:
        far = far.difference(dashes(x0, x1, (road0 + road1) / 2 - 0.6))
    if not verge:                      # one walnut piece: road (with the text band) + mountain horizon
        return [dict(name="scene_far", mat=WAL, geom=far, note="Walnut road and horizon in one piece: the road "
                     "below, the mountain ridge above, on the birch sky.")]
    near = _wave(x0 - 5, x1 + 5, road1, verge_top, verge_amp, 1.3).intersection(clip)
    return [dict(name="scene_far", mat=WAL, geom=far, note="Walnut horizon: mountain ridge above, the road band "
                 "below it with the lane dashes cut through (the birch panel shows in them)."),
            dict(name="scene_near", mat=BIR, geom=near, note="Birch verge: its lower edge is the far edge of the "
                 "road; the rolling top hides behind the vehicle.")]


def scene_field(clip, ground0, rows_top, treeline_pts, n_rows=4, row_gap=2.4):
    """Tree line (walnut, bumpy crowns) and a birch field with furrow slots (walnut shows in them)."""
    x0, _, x1, _ = clip.bounds
    far = _ridge(x0 - 5, x1 + 5, ground0, treeline_pts, round_r=2.5).intersection(clip)
    near = _wave(x0 - 5, x1 + 5, ground0, rows_top, 1.5, 0.8).intersection(clip)
    pitch = (rows_top - 3 - ground0 - 4) / n_rows
    slots = unary_union([box(x0 + 4, ground0 + 4 + i * pitch, x1 - 4, ground0 + 4 + i * pitch + row_gap)
                         for i in range(n_rows)])
    return [dict(name="scene_far", mat=WAL, geom=far, note="Walnut tree line / far ground."),
            dict(name="scene_near", mat=BIR, geom=near.difference(slots), note="Birch field with furrow slots.")]


def scene_snow(clip, road0, road1, ridge_pts, bank_top, bank_amp=4.0, dash=True):
    """Like road, but the near layer is a white acrylic snowbank with soft drifts."""
    s = scene_road(clip, road0, road1, ridge_pts, bank_top, bank_amp, dash)
    s[1].update(mat=WHITE, note="White acrylic snowbank: soft drift top, lower edge = far edge of the road.")
    return s


SCENES = {"road": scene_road, "field": scene_field, "snow": scene_snow}


# ------------------------------------------------------------------ vehicle art + spec
@dataclass
class VehicleArt:
    """Vehicle in art coords: x from the front bumper (facing left), z = 0 at the wheel bottoms (road contact)."""
    name: str
    layers: list                    # [(geom, material)] L1 (base silhouette) .. L4, each sits on the one before
    accent: object                  # gold mirror trim, sits on L1 (same plane as L2), never overlapping L2
    windows: list = field(default_factory=list)   # glazing outlines (holes in L2; L1 keeps a `lip` to seat them)
    lip: float = 1.6
    score: dict = field(default_factory=dict)      # {layer index: thin engraved detail lines}
    name_box: tuple = None          # (layer index, box geom): the customer's name is engraved there
    name_cap: tuple = (14.0, 10.0)  # (max, min) caps for the name
    name_cap2: float = None         # largest cap for a two-line name (None: name_cap max)
    wheels: list = field(default_factory=list)     # [(cx, cz)]
    r_tyre: float = 10.0
    tyre_mat: str = WAL
    r_rim: float = 7.0              # 0 / None: no separate rim disc
    rim_mat: str = BIR
    post_hole: float = 5.2          # 3/16 in (4.8 mm) Chicago-screw barrel + clearance
    cap_d: float = 9.5              # Chicago-screw head (hub cap)
    blade: dict = None              # {"pivot": (x, z), "shape": geom, "mat": str, "swing": (a0, a1)}
    pad_avoid: object = None
    keyline: object = None          # thin gold mirror ring on L2 (L3 plane), e.g. round the name panel
    slide: dict = None              # {"pucks": [(x, z)], "travel": mm, "r": puck radius}: the whole vehicle slides
                                    # along a hidden slot in the road layer on brass-pin pucks (replaces foam pads)


@dataclass
class PlaqueSpec:
    slug: str
    W: float = 228.0
    H: float = 176.0
    RISE: float = 14.0
    NOTCH: float = 10.0
    BORDER: float = 8.0             # walnut frame showing round the birch panel
    HB: float = 26.0                # header band depth (walnut) at the centre
    header_cap: tuple = (11.5, 9.5)
    header_w: float = 150.0         # longest title (mm, along the arc) before it shrinks
    ARC_K: float = 2.0              # header text arc this many times flatter than the band
    line_cap: tuple = (10.5, 10.0)
    line_w: float = 200.0
    base_event: float = 15.0        # baselines (plaque z)
    base_class: float = 31.0
    road0: float = 46.0
    road1: float = 59.0
    lift: float = 3.0               # wheel bottoms above the road's near edge
    vehicle_x: float = 0.0          # vehicle centre x
    scene: str = "road"
    scene_kw: dict = field(default_factory=dict)
    pads: int = 5
    pad: float = 9.0                # foam pad (square), 3 mm thick
    price: float = 129.0
    extras: tuple = (0.0, "")
    one_line: bool = False          # ONE engraved line (class line) cut into the road layer (scene_far) at base_line
    base_line: float = 16.5
    ground: float = None            # wheel-bottom z (default road0 + lift)
    shift: float = 0.0              # vehicle x shift as posed in the model / render (within +- travel / 2)


def _largest(g):
    ps = [p for p in G.polys(g) if p.area > 0]
    return max(ps, key=lambda p: p.area) if ps else Polygon()


def _clean_holes(g, min_area):
    return G.drop_small_holes(g, min_area)


# ------------------------------------------------------------------ geometry
def frame_geoms(sp):
    outline, ra, zc = plaque_outline(sp.W, sp.H, sp.RISE, sp.NOTCH)
    panel = outline.buffer(-sp.BORDER, quad_segs=16).intersection(Point(0, zc).buffer(ra - sp.HB, quad_segs=256))
    panel = _largest(panel)
    return outline, panel, ra, zc


def header_engrave(sp, header):
    """Title in capitals on an arc through the middle of the walnut header band. The text arc is ARC_K times flatter
    than the band (centre lowered to match at the top), which keeps the engraved boxes shallow; long titles shrink
    so they span at most header_w (min header_cap[1])."""
    _, _, ra, zc = frame_geoms(sp)
    txt = screen("header", header, 22).upper()
    band_mid = ra - sp.HB / 2
    cap = sp.header_cap[0]
    while cap >= sp.header_cap[1] - 1e-6:
        r = (band_mid - cap / 2) * sp.ARC_K
        cy = zc + band_mid - cap / 2 - r
        g, total = arc_line(txt, cap, 0.0, cy, r)
        if total <= sp.header_w:
            return finish(g, cap, lower=False), cap
        cap = round(cap - CAP_STEP, 3)
    raise ValueError(f"header '{txt}' is wider than {sp.header_w:.0f} mm at {sp.header_cap[1]} mm caps -> NEEDS_REVIEW")


def panel_engrave(sp, class_line, event):
    if sp.one_line:
        c = screen("class line", class_line, 30)
        gc, capc, _ = flat_line(c, *sp.line_cap, sp.line_w, 0.0, sp.base_line)
        gc = finish(gc, capc)
        _STEM[gc.wkb] = stem_mm(capc)
        return gc, dict(class_line=capc)
    c = screen("class line", class_line, 28)
    e = screen("event line", event, 30)
    gc, capc, _ = flat_line(c, *sp.line_cap, sp.line_w, 0.0, sp.base_class)
    ge, cape, _ = flat_line(e, *sp.line_cap, sp.line_w, 0.0, sp.base_event)
    gc, ge = finish(gc, capc), finish(ge, cape)
    g = unary_union([gc, ge])
    _STEM[g.wkb] = min(stem_mm(capc), stem_mm(cape))
    return g, dict(class_line=capc, event=cape)


def name_engrave(art, name):
    """Name engraved in the vehicle's name box (art coords): one line, or two lines split at a space."""
    n = screen("name", name, 30)
    k, nb = art.name_box
    bx0, bz0, bx1, bz1 = nb.bounds
    w, h = bx1 - bx0, bz1 - bz0
    cmax, cmin = art.name_cap
    try:
        g, cap, lw = fit(n, cmax, cmin, w)
        if cap * 1.0 <= h:
            g = affinity.translate(g, (bx0 + bx1) / 2 - lw / 2, (bz0 + bz1) / 2 - cap / 2)
            return finish(g, cap), cap, 1, k
    except ValueError:
        pass
    words = n.split(" ")
    if len(words) < 2:
        raise ValueError(f"name '{n}' does not fit the {w:.0f} mm name box -> NEEDS_REVIEW")
    best = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
    a, b = " ".join(words[:best]), " ".join(words[best:])
    lead = 1.45
    cap = min(cmax, (h / (1 + lead)), art.name_cap2 or cmax)   # two-line names: own (smaller) cap, keeps cost down
    cap = math.floor(cap / CAP_STEP) * CAP_STEP
    while cap >= cmin - 1e-6:
        ga, wa = run(a, cap)
        gb, wb = run(b, cap)
        if max(wa, wb) <= w:
            zc = (bz0 + bz1) / 2
            ga = affinity.translate(ga, (bx0 + bx1) / 2 - wa / 2, zc + lead * cap / 2 - cap / 2)
            gb = affinity.translate(gb, (bx0 + bx1) / 2 - wb / 2, zc - lead * cap / 2 - cap / 2)
            return finish(unary_union([ga, gb]), cap), cap, 2, k
        cap = round(cap - CAP_STEP, 3)
    raise ValueError(f"name '{n}' does not fit the name box on two lines at >= {cmin} mm caps -> NEEDS_REVIEW")


def place(sp, g, art_off):
    return affinity.translate(g, *art_off)


def art_offset(sp, art, shift=0.0):
    x0, _, x1, _ = art.layers[0][0].bounds
    return (sp.vehicle_x - (x0 + x1) / 2 + shift, sp.ground if sp.ground is not None else sp.road0 + sp.lift)


def pad_points(sp, zone, avoid, n):
    zone = zone.buffer(-(sp.pad / 2 + 1.5))
    if avoid is not None:
        zone = zone.difference(avoid)
    if zone.is_empty:
        raise ValueError("no room for the foam pads behind the vehicle")
    cand = [Point(x, z) for x in np.arange(zone.bounds[0], zone.bounds[2], 1.0)
            for z in np.arange(zone.bounds[1], zone.bounds[3], 1.0)]
    cand = [p for p in cand if zone.contains(p)]
    pts = [min(cand, key=lambda p: p.x)]
    while len(pts) < n and cand:
        pts.append(max(cand, key=lambda q: min(q.distance(r) for r in pts)))
    return sorted([(p.x, p.y) for p in pts])


def build(sp, art, header, name, class_line, event):
    """All parts (posed), components and info for one order. Raises ValueError -> NEEDS_REVIEW."""
    t = {m: MATERIALS[m]["t"] for m in (WAL, BIR, GOLD, CLEAR, WHITE)}
    outline, panel, ra, zc = frame_geoms(sp)
    heng, hcap = header_engrave(sp, header)
    peng, pcaps = panel_engrave(sp, class_line, event)
    if not outline.buffer(-EDGE).contains(heng) or heng.intersects(panel.buffer(2.0)):
        raise ValueError("header runs off the walnut band -> NEEDS_REVIEW")
    if not sp.one_line and (not panel.buffer(-EDGE).contains(peng)
                            or peng.intersects(box(-999, sp.road0 - 2.0, 999, 999))):
        raise ValueError("class / event lines run off the panel or into the road -> NEEDS_REVIEW")

    # vehicle layers in plaque coords (posed at sp.shift along its slide; the slot is fixed to the centre position)
    off0 = art_offset(sp, art)
    off = art_offset(sp, art, sp.shift if art.slide else 0.0)
    hubs = [(x + off[0], z + off[1]) for x, z in art.wheels]
    cover = unary_union([place(sp, art.layers[0][0], off)] + [Point(x, z).buffer(art.r_tyre) for x, z in hubs])

    # scene (lane dashes hidden behind the vehicle are not cut: no cost for what nobody sees)
    clip = panel.buffer(-2.0, quad_segs=8).intersection(box(-999, sp.road0, 999, 999))
    scene = SCENES[sp.scene](clip, sp.road0, sp.road1, **sp.scene_kw)
    full = SCENES[sp.scene](clip, sp.road0, sp.road1, **dict(sp.scene_kw, **({"dash": False} if sp.scene != "field" else {})))
    if sp.scene != "field":
        holes = full[0]["geom"].difference(scene[0]["geom"])
        keep = [h for h in G.polys(holes) if h.difference(cover).area > 0.35 * h.area]
        scene[0]["geom"] = full[0]["geom"].difference(unary_union(keep)) if keep else full[0]["geom"]
    Lg = [place(sp, g, off) for g, _ in art.layers]
    Lm = [m for _, m in art.layers]
    wins = [place(sp, w, off) for w in art.windows]
    if wins:
        Lg[0] = Lg[0].difference(unary_union([w.buffer(-art.lip, join_style=1) for w in wins]))
        Lg[1] = Lg[1].difference(unary_union(wins))
    acc = place(sp, art.accent, off) if art.accent is not None else None
    post = unary_union([Point(x, z).buffer(art.post_hole / 2, quad_segs=24) for x, z in hubs]) if hubs else None
    if post is not None:
        Lg[0] = Lg[0].difference(post)
    neng, ncap, nlines, nk = name_engrave(art, name)
    neng = place(sp, neng, off)
    if not Lg[nk].buffer(-1.5).contains(neng):
        raise ValueError("name runs off its panel on the vehicle -> NEEDS_REVIEW")
    engr = {k: place(sp, g, off) for k, g in art.score.items()}
    engr[nk] = unary_union([engr[nk], neng]) if nk in engr else neng
    if not panel.contains(Lg[0].buffer(-3.0)):
        pass                                   # the vehicle may overhang the panel (break the frame); allowed
    if sp.one_line:
        if not scene[0]["geom"].buffer(-EDGE).contains(peng):
            raise ValueError("class line runs off the road layer -> NEEDS_REVIEW")
        scene[0]["engrave"] = peng
        peng = None

    # slide: hidden slot in the road layer (scene_far), wide channel behind it in the panel; pucks on brass pins
    slide = None
    if art.slide:
        sl = art.slide
        trav, pr = sl["travel"], sl.get("r", 7.0)
        pk0 = [(x + off0[0], z + off0[1]) for x, z in sl["pucks"]]
        zs = {round(z, 3) for _, z in pk0}
        if len(zs) != 1:
            raise ValueError("slide pucks must share one z (one straight slot)")
        zsl = pk0[0][1]
        xa, xb = min(x for x, _ in pk0) - trav / 2, max(x for x, _ in pk0) + trav / 2
        line = LineString([(xa, zsl), (xb, zsl)])
        slot = line.buffer(SLOT_W / 2, quad_segs=16)
        chan = line.buffer(CHAN_W / 2, quad_segs=16)
        cover0 = unary_union([place(sp, art.layers[0][0], off0)]
                             + [Point(x + off0[0], z + off0[1]).buffer(art.r_tyre) for x, z in art.wheels])
        for u in np.linspace(-trav / 2, trav / 2, 11):
            if not affinity.translate(cover0, u, 0).buffer(-0.8).contains(slot):
                raise ValueError(f"slide slot shows past the vehicle at {u:+.0f} mm travel")
            for x, z in pk0:
                if not affinity.translate(cover0, u, 0).buffer(-1.0).contains(Point(x + u, z).buffer(pr)):
                    raise ValueError("slide puck shows past the vehicle")
        near0 = scene[1]["geom"] if len(scene) > 1 else Polygon()
        if near0.intersects(box(xa - pr, zsl - pr - 0.5, xb + pr, zsl + pr + 0.5)):
            raise ValueError("slide pucks would run into the near scene layer (raise road1)")
        if not scene[0]["geom"].buffer(-MIN_WEB).contains(slot) or not panel.buffer(-MIN_WEB).contains(chan):
            raise ValueError("slide slot / channel too close to an edge")
        scene[0]["geom"] = scene[0]["geom"].difference(slot)
        panel = panel.difference(chan)
        slide = dict(pucks=[(x + sp.shift, z) for x, z in pk0], slot=slot, chan=chan, travel=trav, r=pr, z=zsl,
                     span=(xa, xb))

    # depths (y of each part's rear face)
    y = 0.0
    Y = {"back": y}
    y -= t[WAL]
    Y["panel"] = y
    y -= t[BIR]
    Y["scene_far"] = y
    y -= t[scene[0]["mat"]]
    y_far_front = y
    if len(scene) > 1:
        Y["scene_near"] = y
        y -= t[scene[1]["mat"]]
    y_front_scene = y
    if slide:
        nl = art.slide.get("layers", 2)
        y = y_far_front - nl * t[WAL]          # walnut puck layers on the road layer = the shadow gap
        if y > y_front_scene - 2.0 and len(scene) > 1:
            raise ValueError("slide pucks too thin: layer 1 would rub the near scene layer")
    else:
        y -= 3.0                               # foam pads: the shadow gap
    YL = []
    for m in Lm:
        YL.append(y)
        y -= t[m]
    y_front = y

    P = lambda yy: [upright(0.0, yy, 0.0)]  # noqa: E731
    parts = [
        Part("back", WAL, outline, engrave=heng, poses=P(Y["back"]),
             note=f"Walnut 3.2 back and frame: {sp.W:.0f} x {sp.H:.0f} mm arched plaque with notched corners; its "
                  f"{sp.BORDER:.0f} mm border and the header band are the frame. Title engraved on the arc."),
        Part("panel", BIR, panel, engrave=peng, poses=P(Y["panel"]),
             note="Birch 3 panel (sky and text field)" + (": class and event lines engraved" if peng is not None
                                                           else "") + (". The long hole behind the road is the "
                  "slide channel (the brass pin heads run in it)" if slide else "") + ". Glue inside the walnut "
                  "frame with an even border."),
    ]
    for s in scene:
        parts.append(Part(s["name"], s["mat"], s["geom"], engrave=s.get("engrave"), poses=P(Y[s["name"]]),
                          note=s["note"] + (" The class line is engraved along its lower (road) band."
                                            if s.get("engrave") is not None else "")
                          + (" A hidden 7 mm slot runs behind the vehicle: the slide track."
                             if slide and s is scene[0] else "")))
    names = ["relief_1", "relief_2", "relief_3", "relief_4"]
    what = {0: "base silhouette (the keyline round everything; pane seats and hub-pin holes)",
            1: "the body panels (window holes hold the clear panes)",
            2: "the raised trim / panels", 3: "the top panels"}
    for k, (g, m) in enumerate(zip(Lg, Lm)):
        parts.append(Part(names[k], m, g, engrave=engr.get(k), poses=P(YL[k]),
                          note=f"Vehicle relief layer {k + 1} of {len(Lg)} ({'walnut' if m == WAL else 'birch'}): "
                               f"{what[k]}."))
    if acc is not None and not acc.is_empty:
        parts.append(Part("gold_trim", GOLD, acc, poses=P(YL[1]),
                          note="Gold mirror acrylic trim (the one light-catching accent): sits on layer 1 beside "
                               "the layer-2 body. Peel the film before gluing."))
    if art.keyline is not None:
        kl = place(sp, art.keyline, off)
        if not Lg[1].buffer(-0.4).contains(kl) or (len(Lg) > 2 and kl.intersects(Lg[2])):
            raise ValueError("gold keyline must sit on layer 2 clear of layer 3")
        if neng.intersects(kl.buffer(1.0)):
            raise ValueError("name touches the gold keyline -> NEEDS_REVIEW")
        parts.append(Part("gold_keyline", GOLD, kl, poses=P(YL[2]),
                          note="Gold mirror keyline: a thin frame round the name panel, glued on layer 2 so the "
                               "name reads as livery, not a label."))
    if wins:
        panes = unary_union([w.buffer(-0.15, join_style=1) for w in wins])
        parts.append(Part("glazing", CLEAR, panes, poses=P(YL[1]),
                          note="Clear acrylic window panes: press into the layer-2 window holes, seated on the "
                               "layer-1 lip. Peel the film."))
    comps = []
    if hubs:
        hole = Point(0, 0).buffer(art.post_hole / 2, quad_segs=24)
        yt = YL[0] - t[Lm[0]]
        tm = art.tyre_mat
        parts.append(Part("wheel", tm, Point(0, 0).buffer(art.r_tyre, quad_segs=48).difference(hole),
                          poses=[upright(x, yt, z) for x, z in hubs],
                          note=f"{'Birch' if tm == BIR else 'Walnut'} wheel discs: spin on the brass Chicago screws."))
        y_cap = yt - t[tm]
        if art.r_rim:
            parts.append(Part("wheel_rim", art.rim_mat, Point(0, 0).buffer(art.r_rim, quad_segs=48).difference(hole),
                              poses=[upright(x, y_cap, z) for x, z in hubs],
                              note="Rim discs: glue centred on each wheel (a screw through both holes lines them up)."))
            y_cap -= t[art.rim_mat]
        comps += [
            Component("chicago_screw_cap", "cyl", (art.cap_d / 2, 1.6), "brass",
                      [Pose((x, y_cap, z), (90, 0, 0)) for x, z in hubs],
                      note="included: 3/16 in solid brass Chicago screw, the screw head = hub cap"),
            Component("chicago_screw_barrel", "cyl", (art.cap_d / 2, 1.5), "brass",
                      [Pose((x, YL[0] + 1.5, z), (90, 0, 0)) for x, z in hubs],
                      note="the barrel head sits hidden in the shadow gap behind layer 1"),
        ]
    if art.blade:
        b = art.blade
        px, pz = b["pivot"][0] + off[0], b["pivot"][1] + off[1]
        bs = place(sp, b["shape"], off).difference(Point(px, pz).buffer(art.post_hole / 2, quad_segs=24))
        parts.append(Part("blade", b["mat"], affinity.translate(bs, -px, -pz),
                          poses=[upright(px, YL[0] - t[Lm[0]], pz)],
                          note="Pivoting blade on a brass Chicago screw (the moving part)."))
        hubs.append((px, pz))

    if slide:
        pts = slide["pucks"]
        pr = slide["r"]
        for x, z in pts:
            if not Lg[0].buffer(-1.0).contains(Point(x, z).buffer(pr)):
                raise ValueError("slide puck not hidden behind layer 1")
        if art.slide.get("layers", 2) == 1:       # one puck layer: the screw heads sit in layer-1 holes under L2
            heads = unary_union([Point(x, z).buffer(PIN_HEAD_HOLE / 2, quad_segs=32) for x, z in pts])
            if not Lg[1].buffer(-1.0).contains(heads):
                raise ValueError("slide screw heads not covered by layer 2")
            Lg[0] = Lg[0].difference(heads)
            for p_ in parts:
                if p_.name == "relief_1":
                    p_.shape = Lg[0]
        if hubs and unary_union([Point(x, z).buffer(art.cap_d / 2 + 0.8) for x, z in hubs]).intersects(
                unary_union([Point(x, z).buffer(pr) for x, z in pts])):
            raise ValueError("slide puck hits a wheel pin head")
        y0 = y_far_front
        parts.append(Part("puck_back", WAL, Point(0, 0).buffer(pr, quad_segs=32).difference(
            Point(0, 0).buffer(art.post_hole / 2, quad_segs=24)), poses=[upright(x, y0, z) for x, z in pts],
            note="Slide pucks, back disc (walnut): rides on the road layer, the brass pin + nylon spacer through it."))
        if art.slide.get("layers", 2) == 2:
            parts.append(Part("puck_front", WAL, Point(0, 0).buffer(pr, quad_segs=32).difference(
                Point(0, 0).buffer(PIN_HEAD_HOLE / 2, quad_segs=32)),
                poses=[upright(x, y0 - t[WAL], z) for x, z in pts],
                note="Slide pucks, front ring (walnut): its hole houses the screw head; layer 1 of the vehicle is "
                     "glued on it."))
        ych = Y["panel"]
        comps += [
            Component("slide_pin_barrel", "cyl", (art.cap_d / 2, 1.6), "brass",
                      [Pose((x, ych - 0.4, z), (90, 0, 0)) for x, z in pts],
                      note="included: 3/16 x 1/4 in solid brass Chicago screw; the barrel head runs in the panel "
                           "channel behind the road layer (it cannot pass the 7 mm slot: the vehicle is captive)"),
            Component("slide_spacer", "cyl", (SPACER_OD / 2, SPACER_L), "cream",
                      [Pose((x, ych - 0.4 - 1.6, z), (90, 0, 0)) for x, z in pts],
                      note=f"included: nylon round spacer #10 x 1/4 in OD x 5/32 in ({SPACER_L} mm) in the slot: "
                           f"{SPACER_L - t[WAL]:.1f} mm running clearance over the 3.2 mm road layer"),
            Component("slide_pin_screw", "cyl", (art.cap_d / 2, 1.6), "brass",
                      [Pose((x, y0 - t[WAL] - 0.1, z), (90, 0, 0)) for x, z in pts],
                      note="the screw head sits in the front puck ring (or a layer-1 hole), under layer 2"),
        ]
    else:
        near = scene[1]["geom"]
        avoid = unary_union([Point(x, z).buffer(art.r_tyre + 2) for x, z in hubs]) if hubs else None
        pts = pad_points(sp, Lg[0].intersection(near), avoid, sp.pads)
        comps.append(Component("foam_pad_3mm", "box", (sp.pad, 3.0, sp.pad), "rubber",
                               [Pose((x - sp.pad / 2, y_front_scene - 3.0, z - sp.pad / 2)) for x, z in pts],
                               note="included: 3 mm double-sided foam pads (the shadow gap)"))
    comps.append(Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                           [Pose((-20.0, 1.0, sp.H - 30.0))], note="included: self-adhesive sawtooth hanger"))
    info = dict(header_cap=hcap, line_caps=pcaps, name_cap=ncap, name_lines=nlines, pads=pts, depth=-y_front,
                hubs=hubs, panel=panel, outline=outline, scene=scene, slide=slide)
    return parts, comps, info


# ------------------------------------------------------------------ cost (costing.py rates; one Ponoko order)
PONOKO_MIN = 50.0


def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = p.shape.boundary.length / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, qty=p.qty, sqin=sqin * p.qty, mat=mat * p.qty,
                         cut_in=cut_in * p.qty, cut=cut_in * cut_rate * p.qty, eng_sqin=eng_sqin * p.qty,
                         eng=eng_sqin * costing.ENGRAVE_PER_SQIN * p.qty))
    return rows


def fab(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def unit_cost(sp, parts, n=10, price=None):
    """Batch-of-n unit cost: fabrication (Ponoko $50 floor per order; Pololu-route rates as the proxy, as costing.py)
    + EXTRAS + card fee."""
    price = sp.price if price is None else price
    v = fab(parts)
    f = max(v * n, PONOKO_MIN) / n
    return f + sp.extras[0] + price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1], v


def fab_max(sp, margin=0.50):
    return sp.price * (1 - margin) - sp.extras[0] - (sp.price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1])
