"""Shared parametric award plaque (cluster C2 of build_priority_61; lead kit truck-championship-class-plaque).

One layout, many variants: an arched birch board with concave notched shoulders and bottom corners, a curved walnut
header band concentric with the arch (a birch lip showing outside it) with the title engraved on an arc, a raised
colour-acrylic icon loaded from award_icons/, and engraved capital lines above / below the icon. A variant kit
only sets a PlaqueSpec (sizes, line positions, default text, price) and picks an icon file.

Board / band outlines, the measuring functions (min_stroke / min_web / min_gap) and the Ponoko cost model follow
kit_century_farm_heritage_plaque.py (copied, not imported: that kit is left untouched so its outputs cannot change)
and kit_drive_safe_keychain.py (min_gap).

Lettering: Outfit SemiBold capitals (OFL), set glyph by glyph. Each glyph gets its own emboldening (the smallest that
gives >= 2 mm strokes) and, in "cond" mode, a horizontal scale (0.8 for most letters; A, M, W, 4, 8, & are kept
wider because their counters / crotches close below 1.5 mm when condensed; table measured at 10 mm caps). "wide"
mode keeps natural widths (4 at 1.1). Every line is still measured as a whole by min_stroke / min_gap at build time
(personalization hooks), so an unforeseen character that closes a gap goes to NEEDS_REVIEW.

Icons: award_icons/icons.json lists each icon: its SVG file (mm units, filled paths, even-odd, M/L/H/V/C/Q/Z only,
no transforms), acrylic material key, Ponoko rate and render colour. See load_icon(). `python award_plaque_common.py
--icon <name>` prints an icon's size, narrowest web, cut length and part cost.
"""
import json
import math
import os
import re
import sys
from dataclasses import dataclass, field
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose  # noqa: E402

ICON_DIR = os.path.join(HERE, "award_icons")
FONT = "clean_bold"                 # Outfit SemiBold (OFL, bundled)
MIN_STROKE, MIN_GAP, MIN_WEB = 2.0, 1.5, 2.0
STROKE_TARGET = 2.03                # per-glyph emboldening aims a little over 2 mm
BOLDS = tuple(round(0.05 * i, 2) for i in range(0, 13))
GAP = 1.7                           # clear space between neighbouring glyphs (mm, after bolding; rule >= 1.5)
WORD = 0.28                         # word space, x cap height, on top of GAP
RIGHT_OPEN, LEFT_OPEN = set("TFPLYVWAKX7'"), set("TYVWAJX'")
COND_SX = 0.8
# glyphs whose counters / crotches close under 1.5 mm when condensed to 0.8 (measured at 10 mm caps, per-glyph bold)
SX_FIX = {"A": 1.0, "M": 0.88, "W": 0.88, "8": 0.88, "&": 1.0, "4": 1.1}
CAP_STEP = 0.25                     # shrink-to-fit steps


# ------------------------------------------------------------------ measuring (kit_drive_safe_keychain method)
def polys(g):
    return G.polys(g)


def min_stroke(g, lo=0.5, hi=4.0):
    """Thinnest engraved stroke (mm): widest morphological opening that wipes out no stroke."""
    if g is None or g.is_empty:
        return 99.0
    for _ in range(18):
        w = (lo + hi) / 2
        o = g.buffer(-w / 2, quad_segs=8).buffer(w / 2, quad_segs=8)
        if g.difference(o).buffer(-0.35).area < 0.3:
            lo = w
        else:
            hi = w
    return lo


def min_web(shape):
    """Narrowest solid material (mm) in a cut part, same opening method."""
    return min_stroke(shape, 0.5, 10.0)


def _gap_fails(g, d, band=2.5):
    for p in G.polys(g):
        for r in p.interiors:
            if Polygon(r).buffer(-d / 2).is_empty:
                return True
        white = p.envelope.buffer(d + 1.0).difference(p).buffer(0)
        lost = white.difference(white.buffer(-d / 2).buffer(d / 2)).buffer(-0.05)
        for q in G.polys(lost):
            xs, ys = q.minimum_rotated_rectangle.exterior.coords.xy
            L = max(math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]) for i in range(4))
            if L > band and q.area > 0.3:
                return True
    return False


def min_gap(g):
    """Narrowest unengraved gap (mm): counters / slots inside each glyph and the clear distance between glyphs."""
    if g is None or g.is_empty:
        return 99.0
    lo, hi = 0.2, 4.0
    for _ in range(10):
        m = (lo + hi) / 2
        if _gap_fails(g, m):
            hi = m
        else:
            lo = m
    ps = G.polys(g)
    sp = min([a.distance(b) for i, a in enumerate(ps) for b in ps[i + 1:]] or [99.0])
    return min(lo, sp)


# ------------------------------------------------------------------ glyphs
def norm(s):
    return " ".join((s or "").upper().split())


def glyph_sx(ch, mode):
    if mode == "cond":
        return SX_FIX.get(ch, COND_SX)
    return max(1.0, SX_FIX.get(ch, 1.0))


def _comma(cap):
    """Drawn bold comma (round head, 2.2 mm round-ended tail), as kit_century_farm_heritage_plaque."""
    r = max(0.15 * cap, 1.4)
    cx, cy = 0.08 * cap + r, r
    head = Point(cx, cy).buffer(r, quad_segs=12)
    tail = LineString([(cx + 0.35 * r, cy), (cx - 0.55 * r, cy - 1.9 * r)]).buffer(1.1, quad_segs=8)
    return unary_union([head, tail]).buffer(0.3, join_style=1).buffer(-0.3, join_style=1)


@lru_cache(maxsize=None)
def glyph(ch, cap, mode):
    """(bolded glyph geometry at pen 0 / baseline 0, advance mm) for one character."""
    sc = cap / G._cap_height(FONT)
    g, adv = G._glyph_geom(FONT, ch)
    sx = glyph_sx(ch, mode)
    if ch == ",":
        return _comma(cap), adv * sc * sx
    if g.is_empty:
        return g, adv * sc * sx
    g = affinity.scale(g, sc * sx, sc, origin=(0, 0))
    for b in BOLDS:
        gb = g.buffer(b, join_style=1) if b else g
        if min_stroke(gb) >= STROKE_TARGET:
            return gb, adv * sc * sx
    raise ValueError(f"glyph {ch!r} stays under {MIN_STROKE} mm strokes at {cap} mm caps")


def run(s, cap, mode, track=GAP):
    """Ink-spaced line: [(ch, glyph geometry in place, ink centre x)], line width (ink extent, starting at x = 0,
    baseline 0). Each glyph sits `track` mm (>= 1.5 after bolding) clear of the previous glyph's ink box; open
    pairs (T-A, A-V, L-Y ...) are tucked in until their true clear distance is `track`, by at most 0.25 cap.
    A space adds WORD * cap."""
    out, right, prev, pend = [], None, None, 0.0
    for ch in s:
        if ch == " ":
            pend += WORD * cap
            continue
        g, _ = glyph(ch, round(cap, 3), mode)
        if g.is_empty:
            continue
        gx0, _, gx1, _ = g.bounds
        if right is None:
            pos = -gx0
        else:
            pos = right + track + pend - gx0
            if not pend and prev[0] in RIGHT_OPEN and ch in LEFT_OPEN:
                lo, hi = pos - 0.25 * cap, pos
                if prev[1].distance(affinity.translate(g, lo, 0.0)) >= track:
                    pos = lo
                else:
                    for _ in range(14):
                        m = (lo + hi) / 2
                        if prev[1].distance(affinity.translate(g, m, 0.0)) >= track:
                            hi = m
                        else:
                            lo = m
                    pos = hi
        gg = affinity.translate(g, pos, 0.0)
        out.append((ch, gg, pos + (gx0 + gx1) / 2))
        right = max(right if right is not None else -1e9, pos + gx1)
        prev, pend = (ch, gg), 0.0
    return out, (right or 0.0)


def line_width(s, cap, mode, track=GAP):
    return run(s, cap, mode, track)[1]


def flat_line(s, cap, mode, cx, base, track=GAP):
    pieces, w = run(s, cap, mode, track)
    return affinity.translate(unary_union([g for _, g, _ in pieces]), cx - w / 2, base)


def arc_line(s, cap, mode, cx, cy, r_base, track):
    """Line on a circle (centre cx, cy; baseline radius r_base), glyphs upright to the radius, centred at the top.
    Spacing is set on the baseline; letters fan out slightly above it, so gaps only grow."""
    pieces, w = run(s, cap, mode, track)
    out = []
    for ch, g, mid in pieces:
        th = (mid - w / 2) / r_base
        gg = affinity.translate(g, -mid, 0.0)
        gg = affinity.rotate(gg, -math.degrees(th), origin=(0, 0))
        out.append(affinity.translate(gg, cx + r_base * math.sin(th), cy + r_base * math.cos(th)))
    return unary_union(out)


def candidates(cap, cmin, modes):
    """Fit order: the nominal cap in each mode (wide first if allowed), then condensed, shrinking in 0.25 mm steps."""
    out = [(cap, m) for m in modes]
    c = cap - CAP_STEP
    while c >= cmin - 1e-6:
        out.append((round(c, 2), modes[-1]))
        c -= CAP_STEP
    return out


# ------------------------------------------------------------------ spec
@dataclass
class Line:
    key: str                # build() keyword
    cap: float              # nominal cap height (mm)
    cmin: float             # smallest cap allowed (shrink-to-fit), never under 10 mm with these fonts
    base: float             # baseline at the nominal cap (mm from the board bottom); a shrunk line keeps its centre
    width: float            # max line width (mm)
    modes: tuple = ("cond",)  # ("wide", "cond") = natural width if it fits at the nominal cap, else condensed
    required: bool = True


@dataclass
class PlaqueSpec:
    slug: str
    BW: float = 190.0
    BH: float = 160.0
    RISE: float = 14.0      # arch rise above the shoulders
    RN_TOP: float = 10.0    # concave notch radius at the shoulders
    RN_BOT: float = 10.0    # concave notch radius at the bottom corners
    LIP: float = 4.0        # birch showing outside the header band
    BAND_T: float = 32.0    # header band radial thickness
    BAND_X0: float = 6.0    # band ends this far in from the board sides
    BAND_R: float = 2.0     # band corner rounding
    BAND_IN_K: float = 1.0  # lower edge radius / concentric radius (1 = concentric; > 1 flatter, band thinner at the ends)
    H_CAP: float = 14.0     # header caps
    H_MIN: float = 10.0
    H_MODES: tuple = ("wide", "cond")
    H_W: float = 999.0      # max header width on the arc (mm); longer titles condense / shrink (less billed area)
    H_TRACK: float = 1.9     # header letter gap (wider: the band is the headline)
    H_ARC_K: float = 1.35   # header baseline radius / concentric radius (flatter arc, less billed area)
    lines: list = field(default_factory=list)
    icon_zone: tuple = (45.0, 97.5)   # free band (z0, z1) the icon is centred in
    rules: list = field(default_factory=list)   # engraved divider bars (y_centre, length, thickness) mm, centred
    icon_max_w: float = 166.0
    EDGE: float = 3.5       # engraving stays this far inside the board edge
    CLEAR: float = 4.0      # board engraving stays this far from the icon
    MB: str = "birch_3"
    MW: str = "walnut_3"
    price: float = 74.0
    hw_cost: float = 0.65   # glue sachet 0.30, 4 felt dots 0.20, sawtooth hanger 0.15 (ESTIMATES)
    box_cost: float = 1.90  # flat kraft mailer + stiffener + printed placement card (ESTIMATE)

    @property
    def arch_r(self):
        return ((self.BW / 2) ** 2 + self.RISE ** 2) / (2 * self.RISE)

    @property
    def arch_c(self):
        return (self.BW / 2, self.BH - self.arch_r)

    @property
    def fab_max(self):
        """Largest laser cost per unit (batch 10, floor not binding) that keeps >= 50% margin at the price."""
        return (0.5 * self.price - (self.price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1])
                - (self.hw_cost + self.box_cost))


# ------------------------------------------------------------------ outlines
def _arc_pts(cx, cy, r, a0, a1, n=96):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n))
            for i in range(n + 1)]


def board_shape(sp):
    """Arched top (circle through both shoulders and the top centre), concave quarter-round notches at the
    shoulders and the bottom corners."""
    ys = sp.BH - sp.RISE
    (cx, cy), R = sp.arch_c, sp.arch_r
    a0 = math.atan2(ys - cy, sp.BW - cx)
    a1 = math.atan2(ys - cy, 0.0 - cx)
    g = Polygon([(0.0, 0.0), (sp.BW, 0.0)] + _arc_pts(cx, cy, R, a0, a1, 160)).buffer(0)
    for c, r in (((0.0, ys), sp.RN_TOP), ((sp.BW, ys), sp.RN_TOP), ((0.0, 0.0), sp.RN_BOT), ((sp.BW, 0.0), sp.RN_BOT)):
        g = g.difference(Point(c).buffer(r, quad_segs=24))
    return g.simplify(0.02)


def band_radii(sp):
    r_out = sp.arch_r - sp.LIP
    return r_out - sp.BAND_T, r_out


def band_shape(sp):
    """Walnut header: band between the arch (less the lip) and a lower arc (concentric, or flatter by BAND_IN_K
    through the same centre point), ends BAND_X0 in from the sides and LIP clear of the shoulder notches, corners
    rounded."""
    r_in, r_out = band_radii(sp)
    c = sp.arch_c
    ri = r_in * sp.BAND_IN_K
    lower = Point(c[0], c[1] + r_in - ri).buffer(ri, quad_segs=int(96 * sp.BAND_IN_K))
    ring = Point(c).buffer(r_out, quad_segs=96).difference(lower)
    g = ring.intersection(box(sp.BAND_X0, 0.0, sp.BW - sp.BAND_X0, sp.BH))
    ys = sp.BH - sp.RISE
    for p in ((0.0, ys), (sp.BW, ys)):
        g = g.difference(Point(p).buffer(sp.RN_TOP + sp.LIP, quad_segs=24))
    g = g.buffer(-sp.BAND_R, join_style=1).buffer(sp.BAND_R, join_style=1)
    return max(G.polys(g), key=lambda q: q.area).simplify(0.02)


def band_low(sp):
    return sp.arch_c[1] + band_radii(sp)[0]


# ------------------------------------------------------------------ icons
VARIANT_ICONS = "icons_variants.json"   # variant-kit icons, looked up by name only (see icons_variants.json note)


def _icon_lib(fname):
    path = os.path.join(ICON_DIR, fname)
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)["icons"]


def icon_meta(name=None):
    with open(os.path.join(ICON_DIR, "icons.json"), encoding="utf-8") as f:
        meta = json.load(f)["icons"]
    if name is not None and name not in meta:
        meta = _icon_lib(VARIANT_ICONS)
    return meta if name is None else meta[name]


def all_icon_names():
    """icons.json plus icons_variants.json (icon_names() stays icons.json only)."""
    return sorted(set(icon_meta()) | set(_icon_lib(VARIANT_ICONS)))


def icon_names():
    return sorted(icon_meta())


def register_material(m):
    """Adds the icon's acrylic to model.MATERIALS / costing.RATES with setdefault (costing.py is not edited)."""
    model.MATERIALS.setdefault(m["material"], dict(t=3.0, label=m["label"], render=m["render"], laser=True))
    route, sqft, cut, status, src = m["rate"]
    costing.RATES.setdefault(m["material"], (route, sqft, cut, status, src))


_TOK = re.compile(r"[MmLlHhVvCcQqZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")


def _svg_rings(d, step=0.25):
    """Path data -> list of closed rings (SVG coordinates). Supports M L H V C Q Z, absolute and relative."""
    toks = _TOK.findall(d)
    rings, cur, i, cmd = [], [], 0, None
    x = y = sx = sy = 0.0

    def num():
        nonlocal i
        v = float(toks[i])
        i += 1
        return v

    def bez(pts):
        n = max(4, int(sum(math.dist(pts[k], pts[k + 1]) for k in range(len(pts) - 1)) / step))
        out = []
        for k in range(1, n + 1):
            t = k / n
            if len(pts) == 3:
                a, b, c = pts
                out.append(((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * b[0] + t * t * c[0],
                            (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * b[1] + t * t * c[1]))
            else:
                a, b, c, e = pts
                out.append(((1 - t) ** 3 * a[0] + 3 * (1 - t) ** 2 * t * b[0] + 3 * (1 - t) * t * t * c[0] + t ** 3 * e[0],
                            (1 - t) ** 3 * a[1] + 3 * (1 - t) ** 2 * t * b[1] + 3 * (1 - t) * t * t * c[1] + t ** 3 * e[1]))
        return out

    while i < len(toks):
        if re.match(r"[A-Za-z]", toks[i]):
            cmd = toks[i]
            i += 1
            if cmd in "Zz":
                if len(cur) >= 3:
                    rings.append(cur)
                cur, x, y = [], sx, sy
                continue
        rel = cmd.islower()
        c = cmd.upper()
        ox, oy = (x, y) if rel else (0.0, 0.0)
        if c == "M":
            if len(cur) >= 3:
                rings.append(cur)
            x, y = ox + num(), oy + num()
            sx, sy, cur = x, y, [(x, y)]
            cmd = "l" if rel else "L"
        elif c == "L":
            x, y = ox + num(), oy + num()
            cur.append((x, y))
        elif c == "H":
            x = (x if rel else 0.0) + num()
            cur.append((x, y))
        elif c == "V":
            y = (y if rel else 0.0) + num()
            cur.append((x, y))
        elif c == "C":
            p1 = (ox + num(), oy + num())
            p2 = (ox + num(), oy + num())
            p3 = (ox + num(), oy + num())
            cur += bez([(x, y), p1, p2, p3])
            x, y = p3
        elif c == "Q":
            p1 = (ox + num(), oy + num())
            p2 = (ox + num(), oy + num())
            cur += bez([(x, y), p1, p2])
            x, y = p2
        else:
            raise ValueError(f"unsupported SVG path command {cmd!r}")
    if len(cur) >= 3:
        rings.append(cur)
    return rings


@lru_cache(maxsize=None)
def load_icon(name):
    """Icon silhouette (shapely, mm, y up, lower-left at 0,0) and its icons.json entry. The SVG is read in mm
    (viewBox units = mm); all <path d="..."> rings are combined even-odd."""
    m = icon_meta(name)
    with open(os.path.join(ICON_DIR, m["file"]), encoding="utf-8") as f:
        svg = f.read()
    vb = re.search(r'viewBox="([^"]+)"', svg)
    H = float(vb.group(1).split()[3]) if vb else 0.0
    g = Polygon()
    for d in re.findall(r'\sd="([^"]+)"', svg):
        for ring in _svg_rings(d):
            g = g.symmetric_difference(Polygon([(px, H - py) for px, py in ring]).buffer(0))
    g = g.buffer(0)
    minx, miny = g.bounds[:2]
    return affinity.translate(g, -minx, -miny), m


def write_icon_svg(g, path, title=""):
    """Writes a shapely silhouette (mm, y up) as an SVG icon file that load_icon() reads back."""
    minx, miny, maxx, maxy = g.bounds
    W, H = maxx - minx, maxy - miny

    def ring_d(coords):
        pts = [(x - minx, H - (y - miny)) for x, y in coords]
        return "M " + " L ".join(f"{x:.3f} {y:.3f}" for x, y in pts[:-1]) + " Z"
    ds = []
    for p in G.polys(g):
        ds.append(" ".join([ring_d(p.exterior.coords)] + [ring_d(r.coords) for r in p.interiors]))
    body = "\n".join(f'  <path fill="#000" fill-rule="evenodd" d="{d}"/>' for d in ds)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.3f}mm" height="{H:.3f}mm" '
                f'viewBox="0 0 {W:.3f} {H:.3f}">\n  <title>{title}</title>\n{body}\n</svg>\n')


# ------------------------------------------------------------------ text layout
def fit_line(s, ls):
    for cap, mode in candidates(ls.cap, ls.cmin, ls.modes):
        if line_width(s, cap, mode) <= ls.width + 1e-6:
            return cap, mode
    w = line_width(s, ls.cmin, "cond")
    raise ValueError(f"{ls.key} '{s}' too long: {w:.0f} mm at {ls.cmin} mm condensed caps (max {ls.width:.0f} mm; "
                     f"letters under {ls.cmin} mm would close their gaps) -> NEEDS_REVIEW")


def header_text(sp, header):
    s = norm(header)
    if not s:
        raise ValueError("header title is required")
    band = band_shape(sp).buffer(-2.5)
    r_in, _ = band_radii(sp)
    for cap, mode in candidates(sp.H_CAP, sp.H_MIN, sp.H_MODES):
        if line_width(s, cap, mode, sp.H_TRACK) > sp.H_W + 1e-6:
            continue
        r_mid = r_in + (sp.BAND_T - cap) / 2 - 0.4
        r_base = r_mid * sp.H_ARC_K
        ccy = sp.arch_c[1] + r_mid - r_base
        g = arc_line(s, cap, mode, sp.arch_c[0], ccy, r_base, sp.H_TRACK)
        if band.contains(g):
            return g, (cap, mode)
    raise ValueError(f"header '{s}' does not fit the walnut band at >= {sp.H_MIN} mm caps -> NEEDS_REVIEW")


def board_text(sp, values):
    geo, caps = [], {}
    for ls in sp.lines:
        s = norm(values.get(ls.key))
        if not s:
            if ls.required:
                raise ValueError(f"{ls.key} is required")
            caps[ls.key] = None
            continue
        cap, mode = fit_line(s, ls)
        geo.append(flat_line(s, cap, mode, sp.BW / 2, ls.base + (ls.cap - cap) / 2))
        caps[ls.key] = (cap, mode)
    for y, length, t in sp.rules:      # engraved divider bars, round ends (none unless a spec asks for them)
        geo.append(LineString([(sp.BW / 2 - length / 2 + t / 2, y), (sp.BW / 2 + length / 2 - t / 2, y)])
                   .buffer(t / 2, quad_segs=8))
    return unary_union(geo), caps


def place_icon(sp, icon):
    g, m = load_icon(icon)
    w, h = g.bounds[2], g.bounds[3]
    z0, z1 = sp.icon_zone
    if w > sp.icon_max_w + 1e-6 or h > (z1 - z0) + 1e-6:
        raise ValueError(f"icon {icon} is {w:.0f} x {h:.0f} mm; this plaque takes at most {sp.icon_max_w:.0f} x "
                         f"{z1 - z0:.0f} mm")
    return affinity.translate(g, sp.BW / 2 - w / 2 + m.get("dx", 0.0), (z0 + z1) / 2 - h / 2), m


# ------------------------------------------------------------------ cost (costing.py method, Ponoko + floor)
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
        rows.append(dict(part=p.name, material=p.material, mat=mat, cut_in=cut_in, cut=cut_in * cut_rate,
                         eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN, sqin=sqin))
    return rows


def fab(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def unit_cost(sp, parts, n, price=None):
    """Unit cost for an order of n kits, everything on one Ponoko order ($50 floor per order)."""
    price = sp.price if price is None else price
    v = fab(parts)
    f = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return f + sp.hw_cost + sp.box_cost + fee, v


# ------------------------------------------------------------------ build
def build(sp, header, values, icon):
    """Parts (posed for the 3D model), components and info for one order. Raises ValueError (-> NEEDS_REVIEW) if a
    line does not fit, text runs into the icon / edge, or the parts cost more than the 50% margin budget."""
    tb = T(sp.MB)
    board, band = board_shape(sp), band_shape(sp)
    eng, caps = board_text(sp, values)
    heng, hcap = header_text(sp, header)
    ic, meta = place_icon(sp, icon)
    register_material(meta)
    if not board.buffer(-sp.EDGE).contains(eng):
        raise ValueError(f"engraving runs within {sp.EDGE} mm of the board edge")
    if ic.buffer(sp.CLEAR).intersects(eng):
        raise ValueError("text runs into the icon")
    if ic.buffer(3.0).intersects(band) or not board.buffer(-3.0).contains(ic):
        raise ValueError("icon runs into the header band or the board edge")
    if eng.intersects(band.buffer(2.0)):
        raise ValueError("board text runs under the header band")
    v = fab([Part("board", sp.MB, board, engrave=eng), Part("header", sp.MW, band, engrave=heng),
             Part("icon", meta["material"], ic)])
    if v > sp.fab_max + 1e-9:
        raise ValueError(f"parts cost ${v:.2f} > ${sp.fab_max:.2f} budget (50% margin at ${sp.price:.0f}) "
                         f"-> NEEDS_REVIEW")
    x0 = -sp.BW / 2
    hx0, hz0 = band.bounds[:2]
    ix0, iz0 = ic.bounds[:2]
    out = [
        Part("board", sp.MB, board, engrave=eng, poses=[upright(x0, 0.0, 0.0)],
             note="Birch 3 board: the lines above and below the icon engraved (per order)."),
        Part("header", sp.MW, affinity.translate(band, -hx0, -hz0), engrave=affinity.translate(heng, -hx0, -hz0),
             poses=[upright(x0 + hx0, -tb, hz0)],
             note=f"Walnut 3.2 header band, title engraved on the arc (per order). Glue along the arch, a "
                  f"{sp.LIP:.0f} mm birch lip showing outside it."),
        Part("icon", meta["material"], affinity.translate(ic, -ix0, -iz0), poses=[upright(x0 + ix0, -tb, iz0)],
             note=f"{meta['label']}: {meta['desc']}. Glue centred between the lines (placement card)."),
    ]
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose((-20.0, 0.0, sp.BH - 30.0))], note="included: self-adhesive sawtooth hanger")]
    return out, comps, dict(caps=caps, header=hcap, fab=v, icon_pos=(ix0, iz0))


def icon_report(name):
    g, m = load_icon(name)
    register_material(m)
    r = cost_rows([Part("icon", m["material"], g)])[0]
    return dict(icon=name, size=(round(g.bounds[2], 1), round(g.bounds[3], 1)), min_web=round(min_web(g), 2),
                cut_mm=round(g.boundary.length), cost=round(r["mat"] + r["cut"], 2))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--icon":
        print(icon_report(sys.argv[2]))
    else:
        print("usage: python award_plaque_common.py --icon <name>   (icons:", ", ".join(icon_names()), ")")
