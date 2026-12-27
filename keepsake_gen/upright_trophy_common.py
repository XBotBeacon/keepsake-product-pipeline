"""Shared parametric UPRIGHT TROPHY (lead kit climbing-hold-comp-trophy, MODEL_QUEUE row 84).

One layout, many variants (tattoo convention, lineworker rodeo, latte art, cocktail coupe, stair climb, hex nut,
heart-warrior stand ...): an engraved birch 3 upright with ONE raised colour-acrylic icon glued on, standing in a
slotted laminated walnut base. A variant kit only sets a TrophySpec (outline, sizes, text lines, icon position,
price) and picks an icon from upright_icons/icons.json. Everything is cut by Ponoko on one order.

  upright   birch 3: outline (named in OUTLINES or own points) + a centred tab under it. Text lines, optional
            "bolt-hole" dot grid and the bolt head under the icon's bolt hole are engraved (per order).
  icon      colour cast acrylic 3 (1 layer, or 2 with the top layer inset = a stepped, sculpted look).
  base      laminated walnut: bottom layer(s) solid, top layer(s) carry a snug through-slot for the tab
            (slot width = upright thickness + model.SLOT_CLEARANCE, tab 0.3 mm shorter than the slot depth so the
            shoulders bear on the base top). The customer glues the stack, the tab and the icon.

Reused READ-ONLY from award_plaque_common.py (not modified): the measuring functions (min_stroke, min_web and
min_gap, which is the kit_drive_safe_keychain.py method), the per-glyph lettering engine (Outfit SemiBold capitals,
per-glyph emboldening to >= 2 mm strokes, "cond" 0.8 width, ink spacing with 1.7 mm gaps), and the SVG icon parser.
Caps stay >= 10 mm: that is where the glyph table is calibrated (gaps >= 1.5 mm).

Frames: upright coordinates x right (0 = left edge of the outline box), y up (0 = base top / the shoulders).
World: base centred on the origin, bottom at z = 0, front toward -Y; the upright stands at y = 0.
"""
import json
import math
import os
import sys
from dataclasses import dataclass, field
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as AP  # noqa: E402  (read-only reuse, see docstring)
import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from builders import T, flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part  # noqa: E402

min_stroke, min_web, min_gap, norm = AP.min_stroke, AP.min_web, AP.min_gap, AP.norm
MIN_STROKE, MIN_GAP, MIN_WEB = 2.0, 1.5, 2.0
ICON_DIR = os.path.join(HERE, "upright_icons")
PONOKO_MIN = 50.0
BUDGET_STEPS = (1.0, 0.94, 0.88, 0.82, 0.76)     # text scale tried, in order, when an order is over the budget
DENSITY = {"birch": 680.0, "walnut": 640.0, "acrylic": 1190.0}     # kg/m3, for the stability check

# Outlines as fractions of (W, H), counter-clockwise from the lower-left corner; y = 0 is the base top.
OUTLINES = {
    # climbing "wall": vertical left side, a facet up to a long sloping top that ends in a peak at the top
    # right, and a notch on the right edge (traced by eye from the climbing-hold-comp-trophy concept)
    "facet": [(0.0, 0.0), (1.0, 0.0), (1.0, 0.46), (0.875, 0.61), (1.0, 1.0), (0.27, 0.80), (0.0, 0.57)],
    "rect": [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)],
    "shield": [(0.0, 0.0), (1.0, 0.0), (1.0, 0.82), (0.5, 1.0), (0.0, 0.82)],
}


# ------------------------------------------------------------------ spec
@dataclass
class TLine:
    key: str                # build() keyword
    cap: float              # nominal cap height (mm)
    cmin: float = 10.0      # smallest cap (shrink-to-fit); never under 10 with this glyph table
    base: float = 0.0       # baseline at the nominal cap (upright y) when gap is None; a shrunk line keeps its centre
    gap: float = None       # flow: this line's cap top sits `gap` mm under the lowest baseline above it
    modes: tuple = ("wide", "cond")
    wrap: bool = False      # may break into 2 lines (second line below, `lead` mm clear) if it does not fit
    lead: float = 5.5               # > 4 mm keeps the two lines separate engraving blocks (billed apart)
    required: bool = True
    max_chars: int = 26


@dataclass
class TrophySpec:
    slug: str
    W: float = 120.0                # upright width (outline box)
    H: float = 160.0                # upright height above the base top
    outline: str = "facet"
    points: list = None             # own outline (fractions of W, H) instead of OUTLINES[outline]
    corner_r: float = 1.5           # outline corner rounding (convex and concave)
    lines: list = field(default_factory=list)
    icon_xy: tuple = (66.0, 118.0)  # icon bounding-box centre (upright coords)
    icon_rot: float = 0.0           # degrees counter-clockwise about the icon's bounding-box centre
    icon_max: tuple = (60.0, 50.0)  # after rotation
    icon_layers: int = 1            # 2 = second, inset acrylic layer on top (stepped / sculpted look)
    icon_inset: float = 3.0
    dots: bool = True               # engraved "bolt-hole" grid (climbing wall T-nuts; others may set False)
    dot_d: float = 3.0
    dot_pitch: tuple = (24.0, 22.0)
    dot_origin: tuple = (12.0, 8.0)
    dot_stagger: bool = True
    dot_edge: float = 5.0           # dot edge to outline edge
    dot_clear: float = 4.0          # dot edge to text / icon
    EDGE: float = 4.0               # text stays this far inside the outline
    CLEAR: float = 4.0              # text stays this far from the icon
    LINE_CLEAR: float = 3.0         # clear space between text lines
    MU: str = "birch_3"
    tab_w: float = 70.0
    base_L: float = 136.0
    base_D: float = 52.0
    base_R: float = 6.0
    base_layers: tuple = (("walnut_3", False), ("walnut_6", True))   # bottom -> top, (material, slotted)
    slot_y: float = 0.0             # slot centre line (base frame, + = toward the back)
    price: float = 49.0
    hw_cost: float = 0.50           # glue sachet 0.30, 4 felt dots 0.20 (ESTIMATES)
    box_cost: float = 1.90          # small kraft kit box + stiffener + printed placement card (ESTIMATE)

    @property
    def fab_max(self):
        """Largest laser cost per unit (batch 10, floor not binding) that keeps >= 50% margin at the price."""
        return (0.5 * self.price - (self.price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1])
                - (self.hw_cost + self.box_cost))

    @property
    def base_h(self):
        return sum(T(m) for m, _ in self.base_layers)

    @property
    def slot_depth(self):
        d = 0.0
        for m, s in reversed(self.base_layers):
            if not s:
                break
            d += T(m)
        return d

    @property
    def tab_d(self):
        return self.slot_depth - 0.3


# ------------------------------------------------------------------ outlines
def outline(sp):
    pts = sp.points or OUTLINES[sp.outline]
    g = Polygon([(x * sp.W, y * sp.H) for x, y in pts]).buffer(0)
    r = sp.corner_r
    if r > 0:
        g = g.buffer(-r, join_style=1).buffer(2 * r, join_style=1).buffer(-r, join_style=1)
        g = g.intersection(box(-1, 0.0, sp.W + 1, sp.H + 1))          # keep the bottom edge square and flat
    return g.simplify(0.02)


def tab(sp):
    """Centred tab under the shoulders, 0.8 mm x 45 deg lead-in chamfers on its lower corners."""
    x0, d, c = (sp.W - sp.tab_w) / 2, sp.tab_d, 0.8
    return Polygon([(x0 + c, -d), (x0 + sp.tab_w - c, -d), (x0 + sp.tab_w, -d + c), (x0 + sp.tab_w, 0.5),
                    (x0, 0.5), (x0, -d + c)])


def upright_shape(sp):
    return unary_union([outline(sp), tab(sp)]).buffer(0).simplify(0.02)


def base_layer_shape(sp, slotted):
    g = G.rrect(sp.base_L, sp.base_D, sp.base_R, -sp.base_L / 2, -sp.base_D / 2, res=16)
    if slotted:
        t = T(sp.MU)
        sl, sw = sp.tab_w + 0.6, t + SLOT_CLEARANCE
        g = g.difference(G.rect(sl, sw, -sl / 2, sp.slot_y - sw / 2))
    return g


# ------------------------------------------------------------------ icons
def icon_names():
    with open(os.path.join(ICON_DIR, "icons.json"), encoding="utf-8") as f:
        return sorted(json.load(f)["icons"])


def icon_meta(name):
    with open(os.path.join(ICON_DIR, "icons.json"), encoding="utf-8") as f:
        return json.load(f)["icons"][name]


def register_material(m):
    """The icon's acrylic into model.MATERIALS / costing.RATES with setdefault (costing.py is not edited)."""
    model.MATERIALS.setdefault(m["material"], dict(t=3.0, label=m["label"], render=m["render"], laser=True))
    costing.RATES.setdefault(m["material"], tuple(m["rate"]))


@lru_cache(maxsize=None)
def load_icon(name):
    """Icon silhouette (mm, y up, lower-left at 0, 0): even-odd union of the SVG's path rings (award_plaque parser)."""
    import re
    m = icon_meta(name)
    with open(os.path.join(ICON_DIR, m["file"]), encoding="utf-8") as f:
        svg = f.read()
    vb = re.search(r'viewBox="([^"]+)"', svg)
    H = float(vb.group(1).split()[3]) if vb else 0.0
    g = Polygon()
    for d in re.findall(r'\sd="([^"]+)"', svg):
        for ring in AP._svg_rings(d):
            g = g.symmetric_difference(Polygon([(px, H - py) for px, py in ring]).buffer(0))
    g = g.buffer(0)
    minx, miny = g.bounds[:2]
    return affinity.translate(g, -minx, -miny), m


def place_icon(sp, name):
    """(layers [bottom, top...] in upright coords, bolt (x, y, d) or None, meta)."""
    g0, m = load_icon(name)
    c0 = ((g0.bounds[0] + g0.bounds[2]) / 2, (g0.bounds[1] + g0.bounds[3]) / 2)
    g = affinity.rotate(g0, sp.icon_rot, origin=c0)
    gx, gy = g.bounds[:2]
    g = affinity.translate(g, -gx, -gy)
    w, h = g.bounds[2], g.bounds[3]
    if w > sp.icon_max[0] + 1e-6 or h > sp.icon_max[1] + 1e-6:
        raise ValueError(f"icon {name} is {w:.0f} x {h:.0f} mm; this trophy takes at most {sp.icon_max[0]:.0f} x "
                         f"{sp.icon_max[1]:.0f} mm")
    dx, dy = sp.icon_xy[0] - w / 2, sp.icon_xy[1] - h / 2
    base = affinity.translate(g, dx, dy)
    layers = [base]
    if sp.icon_layers >= 2:
        top = base.buffer(-sp.icon_inset, join_style=1)
        top = max(G.polys(top), key=lambda q: q.area).simplify(0.02)
        layers.append(top)
    bolt = None
    if m.get("bolt"):
        bx, by, bd = m["bolt"]
        bp = affinity.rotate(Point(bx, by), sp.icon_rot, origin=c0)
        bolt = (bp.x - gx + dx, bp.y - gy + dy, bd)
    return layers, bolt, m


def bolt_head(x, y, d):
    """Engraved bolt head seen through the icon's bolt hole: dark disc 0.8 mm wider than the hole (alignment
    tolerance), light hex socket (across flats 0.4 d) left unengraved in the middle."""
    disc = Point(x, y).buffer(d / 2 + 0.4, quad_segs=24)
    af = 0.4 * d
    rr = af / math.sqrt(3)
    hexa = Polygon([(x + rr * math.cos(math.radians(30 + 60 * k)), y + rr * math.sin(math.radians(30 + 60 * k)))
                    for k in range(6)])
    return disc.difference(hexa)


# ------------------------------------------------------------------ text
def _split2(s):
    words = s.split(" ")
    out = []
    for i in range(1, len(words)):
        out.append((" ".join(words[:i]), " ".join(words[i:])))
    return out


def _fits(g, room, placed, sp):
    if not room.contains(g):
        return False
    return all(g.distance(p) >= sp.LINE_CLEAR for p in placed)


def board_text(sp, values, icon_zone, k=1.0):
    """Lays the lines top-down: the first line (or any line with gap=None) at its own baseline, each following line
    `gap` mm under the lowest baseline above it (so a shrunk or wrapped line moves the rest down). Each line: its
    nominal cap (x k, the budget fit, never under cmin) if it fits (outline inset by EDGE, minus the icon's CLEAR
    zone, LINE_CLEAR from earlier lines), else condensed, then shrinking in 0.25 mm steps to cmin, then (wrap lines
    only) broken into 2 lines. Raises ValueError -> NEEDS_REVIEW."""
    room = outline(sp).buffer(-sp.EDGE).difference(icon_zone.buffer(sp.CLEAR))
    geo, caps, low = [], {}, None
    for ls in sp.lines:
        s = norm(values.get(ls.key))
        if not s:
            if ls.required:
                raise ValueError(f"{ls.key} is required")
            caps[ls.key] = None
            continue
        if len(s) > ls.max_chars:
            raise ValueError(f"{ls.key} '{s}' is over {ls.max_chars} characters -> NEEDS_REVIEW")
        cap0 = max(ls.cmin, round(ls.cap * k / AP.CAP_STEP) * AP.CAP_STEP)
        flow = ls.gap is not None and low is not None

        def b0(cap):
            return low - ls.gap - cap if flow else ls.base + (ls.cap - cap) / 2
        done = None
        for cap, mode in AP.candidates(cap0, ls.cmin, ls.modes):
            g = AP.flat_line(s, cap, mode, sp.W / 2, b0(cap))
            if _fits(g, room, geo, sp):
                done = (g, (cap, mode, 1), b0(cap))
                break
        if done is None and ls.wrap and " " in s:
            for cap, mode in AP.candidates(cap0, ls.cmin, ls.modes):
                for a, b in sorted(_split2(s), key=lambda ab: max(AP.line_width(ab[0], cap, mode),
                                                                    AP.line_width(ab[1], cap, mode))):
                    y1, y2 = b0(cap), b0(cap) - cap - ls.lead
                    g = unary_union([AP.flat_line(a, cap, mode, sp.W / 2, y1),
                                     AP.flat_line(b, cap, mode, sp.W / 2, y2)])
                    if _fits(g, room, geo, sp):
                        done = (g, (cap, mode, 2), y2)
                        break
                if done:
                    break
        if done is None:
            raise ValueError(f"{ls.key} '{s}' does not fit the upright at >= {ls.cmin} mm caps"
                             f"{' on 2 lines' if ls.wrap else ''} -> NEEDS_REVIEW")
        geo.append(done[0])
        caps[ls.key] = done[1]
        low = done[2] if low is None else min(low, done[2])
    return unary_union(geo), caps


def dot_grid(sp, keep_out):
    """Engraved bolt-hole dots on a staggered grid, dropped near the outline, the text and the icon."""
    if not sp.dots:
        return Polygon()
    r = sp.dot_d / 2
    room = outline(sp).buffer(-(sp.dot_edge + r))
    ko = keep_out.buffer(sp.dot_clear + r) if keep_out is not None and not keep_out.is_empty else Polygon()
    px, py = sp.dot_pitch
    x0, y0 = sp.dot_origin
    out, j = [], 0
    while y0 + j * py < sp.H:
        y = y0 + j * py
        off = px / 2 if (sp.dot_stagger and j % 2) else 0.0
        i = -1
        while x0 + off + i * px < sp.W + px:
            x = x0 + off + i * px
            p = Point(x, y)
            if room.contains(p) and not ko.contains(p):
                out.append(p.buffer(r, quad_segs=16))
            i += 1
        j += 1
    return unary_union(out)


# ------------------------------------------------------------------ cost (costing.py method, Ponoko + floor)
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
        rows.append(dict(part=p.name, material=p.material, qty=q, mat=mat * q, cut_in=cut_in * q,
                         cut=cut_in * cut_rate * q, eng_sqin=eng_sqin * q, eng=eng_sqin * costing.ENGRAVE_PER_SQIN * q,
                         sqin=sqin))
    return rows


def fab(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def unit_cost(sp, parts, n, price=None):
    """Unit cost for an order of n kits on ONE Ponoko order ($50 floor per order): (unit, fab, floor_binding)."""
    price = sp.price if price is None else price
    v = fab(parts)
    f = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return f + sp.hw_cost + sp.box_cost + fee, v, v * n < PONOKO_MIN


# ------------------------------------------------------------------ stability
def stability(sp, parts):
    """Centre of mass of the assembled trophy and the tip angle forward / back (degrees) on a flat table.
    The mass of each part = area x thickness x density; posed parts are placed at their world position."""
    tot, mz, my = 0.0, 0.0, 0.0
    tu, base_top = T(sp.MU), sp.base_h
    for p in parts:
        kind = "acrylic" if p.material.startswith("acrylic") else p.material.split("_")[0]
        m = p.shape.area * p.t * DENSITY.get(kind, 700.0) * 1e-9 * p.qty      # kg
        if p.name.startswith("base"):
            z = p.poses[0].loc[2] + p.t / 2
            y = 0.0
        else:
            cz = p.shape.centroid.y
            z = p.poses[0].loc[2] + cz
            y = p.poses[0].loc[1] - p.t / 2
        tot += m
        mz += m * z
        my += m * y
    zc, yc = mz / tot, my / tot
    front = math.degrees(math.atan2(sp.base_D / 2 + yc, zc))   # yc < 0 = toward the front
    back = math.degrees(math.atan2(sp.base_D / 2 - yc, zc))
    return dict(mass_g=round(tot * 1000, 0), cog_z=round(zc, 1), cog_y=round(yc, 2), tip_front=round(front, 1),
                tip_back=round(back, 1), depth_to_height=round(sp.base_D / (sp.H + base_top), 2))


# ------------------------------------------------------------------ build
def build(sp, values, icon):
    """Posed parts, components and info for one order. Raises ValueError (-> NEEDS_REVIEW) if a line does not fit,
    or the parts cost more than the 50% margin budget at the kit price even after the budget fit."""
    out_ = outline(sp)
    layers, bolt, meta = place_icon(sp, icon)
    register_material(meta)
    icon_zone = layers[0]
    if not out_.buffer(-3.0).contains(icon_zone):
        raise ValueError("icon runs within 3 mm of the upright edge")
    shape = upright_shape(sp)
    for k in BUDGET_STEPS:          # budget fit: all caps x k (never under cmin) until the parts fit the budget
        parts, caps, dots = _assemble(sp, values, layers, bolt, meta, shape, icon_zone, k)
        v = fab(parts)
        if v <= sp.fab_max + 1e-9:
            break
    else:
        raise ValueError(f"parts cost ${v:.2f} > ${sp.fab_max:.2f} budget (50% margin at ${sp.price:.0f}) even with "
                         f"the text at x{BUDGET_STEPS[-1]} -> NEEDS_REVIEW")
    eng = parts[0].engrave
    ms, mg = min_stroke(eng), min_gap(eng)
    if ms < MIN_STROKE - 1e-6 or mg < MIN_GAP - 1e-6:     # an unforeseen character (e.g. # or ') closes a gap
        raise ValueError(f"engraving stroke {ms:.2f} mm / gap {mg:.2f} mm under {MIN_STROKE} / {MIN_GAP} mm "
                         f"-> NEEDS_REVIEW")
    info = dict(stroke=ms, gap=mg, caps=caps, fab=v, k=k, n_dots=len(G.polys(dots)), bolt=bolt, stability=stability(sp, parts))
    return parts, [], info


def _assemble(sp, values, layers, bolt, meta, shape, icon_zone, k):
    tu = T(sp.MU)
    text, caps = board_text(sp, values, Polygon(icon_zone.exterior), k)
    dots = dot_grid(sp, unary_union([text, Polygon(icon_zone.exterior)]))
    eng = [text, dots]
    if bolt:
        eng.append(bolt_head(*bolt))
    eng = unary_union([e for e in eng if not e.is_empty])
    d = sp.tab_d
    up = Part("upright", sp.MU, affinity.translate(shape, 0.0, d), engrave=affinity.translate(eng, 0.0, d),
              poses=[upright(-sp.W / 2, sp.slot_y + tu / 2, sp.base_h - d)],
              note=f"Birch 3 upright, {sp.W:.0f} x {sp.H:.0f} mm above the base, {sp.tab_w:.0f} x {d:.1f} mm tab. "
                   "Text, bolt-hole dots and the bolt head engraved (per order).")
    parts = [up]
    yb = sp.slot_y - tu / 2
    for j, g in enumerate(layers):
        x0, y0 = g.bounds[:2]
        ti = T(meta["material"])
        nm = "icon" if j == 0 else f"icon_top{'' if j == 1 else j}"
        parts.append(Part(nm, meta["material"], affinity.translate(g, -x0, -y0),
                          poses=[upright(-sp.W / 2 + x0, yb - j * ti, sp.base_h + y0)],
                          note=f"{meta['label']}: {meta['desc']}" + (" (bottom layer)" if j == 0 and len(layers) > 1
                                                                     else " (top layer, inset)" if j else "")
                               + ". Glue on with the hole over the engraved bolt head (placement card)."))
    z = 0.0
    nlay = len(sp.base_layers)
    for j, (mat, slotted) in enumerate(sp.base_layers):
        g = base_layer_shape(sp, slotted)
        nm = "base_top" if j == nlay - 1 else ("base_bottom" if j == 0 else f"base_mid{j}")
        parts.append(Part(nm, mat, affinity.translate(g, sp.base_L / 2, sp.base_D / 2),
                          poses=[flat(-sp.base_L / 2, -sp.base_D / 2, z)],
                          note=f"{model.MATERIALS[mat]['label']} base layer"
                               + (f", {sp.tab_w + 0.6:.1f} x {tu + SLOT_CLEARANCE:.2f} mm slot for the tab"
                                  if slotted else " (solid, closes the slot)")))
        z += T(mat)
    return parts, caps, dots


def measures(parts):
    up = next(p for p in parts if p.name == "upright")
    return dict(stroke=min_stroke(up.engrave), gap=min_gap(up.engrave),
                web=min(min_web(p.shape) for p in parts))
