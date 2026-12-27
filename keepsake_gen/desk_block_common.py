"""Shared slot-in desk block (cluster C3 of build_priority_70; lead kit club-student-of-month-block).

One layout, many variants: an engraved 3 mm upright (birch or walnut) standing in a slotted 3 mm foot (two tabs
drop through two slots), with an optional raised 3 mm title band (an arched ribbon with swallowtail tails, title
engraved on an arc), centred engraved text lines, optional engraved ornaments (rounded stars, tapered rays) and an
optional engraved icon. A variant kit only builds a BlockSpec (sizes, outline, materials, lines, ornaments / icon,
price) and calls build(); it registers its own @product and personalization.json.

    outline "round_top": rounded top corners, square bottom (student-of-month)
    outline "notched":   boarding-pass outline, concave quarter-circle notches at all four corners (travel advisor)

Lettering: Outfit SemiBold capitals through award_plaque_common.py (glyph / run / flat_line / arc_line /
candidates / min_stroke / min_gap, read-only use). Each line is fitted to its max width (nominal cap in "wide" then
"cond", shrinking in 0.25 mm steps to cmin) and accepted only if the whole line measures >= 2 mm strokes and >= 1.5 mm
gaps (Outfit's E / F arms close under ~9 mm caps once bolded to 2 mm strokes, so lines with E / F stop at 9 mm).

Cost: costing.engrave_sqin bills every ink cluster (ink within 4 mm merges) at its bounding box grown 2 mm. So each
line is one tight block, lines sit >= 5 mm apart (separate blocks), ornaments sit >= 5 mm from text and from each
other, and there are no borders or rules (a thin border is billed at 6x its ink). Ponoko only, one order, $50 floor
per order; costing.py Pololu-route rates as the Ponoko proxy, parts x quantity.

Institution screen (MODEL_BUILD_BRIEF_NICHE "Trademarked names"): screen() raises ValueError (-> NEEDS_REVIEW) for
school / college / team / mascot words in any engraved field. Variants can add words via BlockSpec.deny_extra.

World: upright centred on x = 0, its back face at y = y_back, front toward -Y, desk at z = 0, mm.
"""
import math
import os
import re
import sys
from dataclasses import dataclass, field
from typing import Callable, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from award_plaque_common import (CAP_STEP, arc_line, candidates, flat_line, line_width, min_gap, min_stroke,  # noqa: E402
                                 min_web, norm)
from builders import T, flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose  # noqa: E402

MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0
PONOKO_MIN = 50.0

# ------------------------------------------------------------------ institution / trademark screen
DENY = [r"UNIVERSITY", r"UNIV\.?", r"COLLEGE", r"STATE", r"INSTITUTE", r"ACADEMY", r"SCHOOLS?", r"ELEMENTARY",
        r"MIDDLE", r"HIGH", r"JUNIOR HIGH", r"PREP(ARATORY)?", r"CHARTER", r"MONTESSORI", r"DISTRICT", r"ISD", r"USD",
        r"CUSD", r"U OF", r"PTA", r"PTO", r"HS", r"SAINT", r"CATHOLIC", r"CHRISTIAN",
        r"LUTHERAN", r"BAPTIST", r"COUNTY", r"CAMPUS", r"VARSITY", r"JV",
        # common mascots (team names go to review, never to production)
        r"EAGLES", r"TIGERS", r"PANTHERS", r"WILDCATS", r"BULLDOGS", r"LIONS", r"BEARS", r"HAWKS", r"KNIGHTS",
        r"MUSTANGS", r"COUGARS", r"FALCONS", r"WARRIORS", r"SPARTANS", r"TROJANS", r"RAMS", r"VIKINGS", r"PIRATES",
        r"CARDINALS", r"RAIDERS", r"BRONCOS", r"CHARGERS", r"HORNETS", r"JAGUARS", r"WOLVES", r"BOBCATS", r"TITANS",
        r"PATRIOTS", r"REBELS", r"DEVILS", r"GATORS", r"HUSKIES", r"OWLS", r"DRAGONS", r"STALLIONS", r"BUCCANEERS"]
_DENY_RE = re.compile(r"(?<![A-Z])(" + "|".join(DENY) + r")(?![A-Z])")


def screen(values, extra=()):
    """Raises ValueError (-> NEEDS_REVIEW) if any engraved field looks like an institution, team or mascot name."""
    rx = _DENY_RE if not extra else re.compile(r"(?<![A-Z])(" + "|".join(list(DENY) + list(extra)) + r")(?![A-Z])")
    for k, v in values.items():
        m = rx.search(norm(v))
        if m:
            raise ValueError(f"{k} '{v}' contains '{m.group(1)}': school / team / brand names are not engraved "
                             f"-> NEEDS_REVIEW")


# ------------------------------------------------------------------ spec
@dataclass
class Line:
    key: str                # build() keyword
    cap: float              # nominal cap height (mm)
    cmin: float             # smallest cap allowed
    base: float             # baseline at the nominal cap, face coords (0 = top of the foot); shrunk lines keep centre
    width: float            # max line width (mm)
    modes: tuple = ("wide", "cond")
    required: bool = True
    order: str = "look"     # look: nominal cap first, shrinking; cheap: smallest billed area first, growing to cap_max
    cap_max: float = 0.0    # cheap order only (0 = cap)


@dataclass
class Band:
    """Raised ribbon band: arched body (lower edge on a circle), swallowtail tails at both ends, title on an arc."""
    key: str = "title"
    material: str = "walnut_3"
    half: float = 76.0      # body half width (mm)
    height: float = 22.0    # body height (radial)
    y_low: float = 54.0     # lower edge at the centre, face coords
    rise: float = 4.0       # lower edge sagitta over the half width (0 = straight band)
    tail_len: float = 22.0  # tail length beyond the body end, along the tail
    tail_h: float = 15.0
    tail_drop: float = 7.0  # tail centre this far below the body end's mid height
    tail_tilt: float = 10.0  # deg, outer end down
    notch: float = 6.0      # swallowtail notch depth
    cap: float = 9.5
    cmin: float = 8.0
    modes: tuple = ("cond",)
    track: float = 1.6
    pad: float = 3.0        # title stays this far inside the band body
    order: str = "cheap"    # cheap: smallest cap that passes the gap / stroke checks (cmin .. cap)


@dataclass
class BlockSpec:
    slug: str
    W: float = 150.0        # upright face width
    H: float = 105.0        # upright face height above the foot
    outline: str = "round_top"   # round_top | notched
    R: float = 14.0         # top corner radius (round_top) / corner notch radius (notched)
    MU: str = "birch_3"     # upright
    MF: str = "birch_3"     # foot
    FW: float = 160.0       # foot width
    FD: float = 36.0        # foot depth
    FR: float = 6.0         # foot corner radius
    SLOT_OFF: float = 5.0   # slot centre behind the foot centre (wider front ledge, as the concept)
    TAB_W: float = 22.0
    TAB_X: float = 47.0     # tab centres at +-TAB_X from the upright centre
    EDGE: float = 6.0       # engraving keeps this far inside the upright outline
    CLEAR: float = 3.0      # upright engraving keeps this far from the band
    band: Optional[Band] = None
    lines: list = field(default_factory=list)
    ornaments: Optional[Callable] = None   # f(spec) -> engraved geometry, face coords (fixed per kit)
    icon: Optional[Callable] = None        # f(spec) -> engraved geometry, face coords (fixed per kit)
    deny_extra: tuple = ()
    price: float = 49.0
    hw_cost: float = 0.50   # glue sachet 0.30 + 4 felt dots 0.20 (ESTIMATES)
    box_cost: float = 1.90  # flat mailer + stiffener 1.60, printed placement card 0.30 (ESTIMATES)
    packs: tuple = ()       # ((units, pack box + card $), ...)

    @property
    def tu(self):
        return T(self.MU)

    @property
    def tf(self):
        return T(self.MF)


# ------------------------------------------------------------------ outlines (face coords: x 0..W, y 0..H)
def face_shape(sp):
    if sp.outline == "round_top":
        return G.rrect(sp.W, sp.H + sp.R, sp.R, 0.0, -sp.R).intersection(G.rect(sp.W, sp.H))
    if sp.outline == "notched":
        r = sp.R
        g = G.rect(sp.W, sp.H)
        cut = [Point(x, y).buffer(r, quad_segs=16) for x in (0.0, sp.W) for y in (0.0, sp.H)]
        return g.difference(unary_union(cut))
    raise ValueError(f"unknown outline {sp.outline}")


def upright_shape(sp):
    """Upright part outline in part coords: face shifted up by the foot thickness, two tabs below it."""
    face = affinity.translate(face_shape(sp), 0.0, sp.tf)
    if sp.outline == "notched":       # notched bottom corners: tabs must clear them
        assert sp.W / 2 - sp.TAB_X - sp.TAB_W / 2 > sp.R
    tabs = [G.rect(sp.TAB_W, sp.tf + 0.5, sp.W / 2 + s * sp.TAB_X - sp.TAB_W / 2, 0.0) for s in (-1, 1)]
    return unary_union([face] + tabs)


def foot_shape(sp):
    sw, sl = sp.tu + SLOT_CLEARANCE, sp.TAB_W + SLOT_CLEARANCE
    yc = sp.FD / 2 + sp.SLOT_OFF
    slots = [G.rect(sl, sw, sp.FW / 2 + s * sp.TAB_X - sl / 2, yc - sw / 2) for s in (-1, 1)]
    return G.rrect(sp.FW, sp.FD, sp.FR).difference(unary_union(slots))


def _arc(cx, cy, r, a0, a1, n=64):
    return [(cx + r * math.sin(a), cy + r * math.cos(a)) for a in [a0 + (a1 - a0) * i / n for i in range(n + 1)]]


def band_geom(sp):
    """(band outline, circle centre (cx, cy), lower radius) in face coords."""
    b = sp.band
    cx = sp.W / 2
    if b.rise > 0:
        r_lo = (b.half ** 2 + b.rise ** 2) / (2 * b.rise)
    else:
        r_lo = 1e6
    cy = b.y_low - r_lo
    r_hi = r_lo + b.height
    a_lo = math.asin(b.half / r_lo)
    a_hi = math.asin(b.half / r_hi)
    lower = _arc(cx, cy, r_lo, -a_lo, a_lo)
    upper = _arc(cx, cy, r_hi, a_hi, -a_hi)
    # body ends vertical: join upper end straight down to lower end
    body = Polygon(lower + [(cx + b.half, cy + math.sqrt(r_hi ** 2 - b.half ** 2))] + upper[1:-1]
                   + [(cx - b.half, cy + math.sqrt(r_hi ** 2 - b.half ** 2))]).buffer(0)
    body = body.intersection(box(cx - b.half, -1e3, cx + b.half, 1e3))
    tails = []
    end_mid = cy + math.sqrt(r_lo ** 2 - b.half ** 2) + b.height / 2
    for s in (-1, 1):
        L, h, n = b.tail_len + 8.0, b.tail_h, b.notch
        t = Polygon([(0, -h / 2), (L, -h / 2), (L - n, 0), (L, h / 2), (0, h / 2)])   # inner end at x = 0
        t = affinity.rotate(t, -b.tail_tilt, origin=(0, 0))
        if s < 0:
            t = affinity.scale(t, -1, 1, origin=(0, 0))
        tails.append(affinity.translate(t, cx + s * (b.half - 8.0), end_mid - b.tail_drop))
    shape = unary_union([body] + tails)
    shape = shape.buffer(1.0, join_style=1).buffer(-1.0, join_style=1)     # soften inside corners a hair
    return shape.simplify(0.02), (cx, cy), r_lo


def fit_order(cap, cmin, modes, order, cap_max=0.0, width_fn=None):
    """(cap, mode) candidates. look: award_plaque_common.candidates (nominal cap, shrinking). cheap: every cap from
    cmin to cap_max (or cap) in 0.25 mm steps and every mode, ordered by estimated billed area (width x height)."""
    if order == "look":
        return candidates(cap, cmin, modes)
    top = cap_max or cap
    out, c = [], cmin
    while c <= top + 1e-6:
        out += [(round(c, 2), m) for m in modes]
        c += CAP_STEP
    if width_fn is None:
        return out
    return sorted(out, key=lambda cm: (width_fn(*cm) + 4.0) * (cm[0] + 4.0))


def band_title(sp, title, shape, centre, r_lo):
    b = sp.band
    s = norm(title)
    if not s:
        raise ValueError(f"{b.key} is required")
    inner = shape.buffer(-b.pad)
    body = box(centre[0] - b.half + b.pad, -1e3, centre[0] + b.half - b.pad, 1e3)
    for cap, mode in fit_order(b.cap, b.cmin, b.modes, b.order, 0.0,
                               lambda c, m: line_width(s, c, m, b.track)):
        if line_width(s, cap, mode, b.track) > 2 * (b.half - b.pad):
            continue
        r_base = r_lo + (b.height - cap) / 2
        g = arc_line(s, cap, mode, centre[0], centre[1], r_base, b.track)
        if not (inner.contains(g) and body.contains(g)):
            continue
        if min_gap(g) >= MIN_GAP and min_stroke(g) >= MIN_STROKE:
            return g, (cap, mode)
    raise ValueError(f"{b.key} '{s}' does not fit the band at {b.cmin}-{b.cap} mm caps with >= {MIN_GAP} mm gaps "
                     f"-> NEEDS_REVIEW")


def fit_line(s, ls, cx):
    for cap, mode in fit_order(ls.cap, ls.cmin, ls.modes, ls.order, ls.cap_max, lambda c, m: line_width(s, c, m)):
        if line_width(s, cap, mode) > ls.width + 1e-6:
            continue
        g = flat_line(s, cap, mode, cx, ls.base + (ls.cap - cap) / 2)
        if min_gap(g) >= MIN_GAP and min_stroke(g) >= MIN_STROKE:
            return g, (cap, mode)
    raise ValueError(f"{ls.key} '{s}' does not fit {ls.width:.0f} mm at >= {ls.cmin} mm caps with >= {MIN_GAP} mm "
                     f"gaps -> NEEDS_REVIEW")


# ------------------------------------------------------------------ ornament helpers (engraved, >= 2 mm strokes)
def star(cx, cy, r, k=0.46, round_r=1.05):
    """Five-point star, tips rounded so the thinnest stroke is >= 2 mm."""
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * k
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return Polygon(pts).buffer(-round_r, join_style=1).buffer(round_r, join_style=1)


def ray(x0, y0, ang_deg, length, w0=2.4, w1=4.2):
    """Tapered ray from (x0, y0) outward along ang_deg: w0 wide at the inner end, w1 at the outer, round ends."""
    a = math.radians(ang_deg)
    ux, uy, nx, ny = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    x1, y1 = x0 + ux * length, y0 + uy * length
    p = Polygon([(x0 + nx * w0 / 2, y0 + ny * w0 / 2), (x1 + nx * w1 / 2, y1 + ny * w1 / 2),
                 (x1 - nx * w1 / 2, y1 - ny * w1 / 2), (x0 - nx * w0 / 2, y0 - ny * w0 / 2)])
    return unary_union([p, Point(x0, y0).buffer(w0 / 2, quad_segs=8), Point(x1, y1).buffer(w1 / 2, quad_segs=8)])


# ------------------------------------------------------------------ build
def layout(sp, values):
    """Face engraving, band outline + band engraving (or None), caps, measurements. Raises ValueError."""
    screen({k: v for k, v in values.items() if v}, sp.deny_extra)
    face = face_shape(sp)
    geo, caps = [], {}
    for ls in sp.lines:
        s = norm(values.get(ls.key))
        if not s:
            if ls.required:
                raise ValueError(f"{ls.key} is required")
            caps[ls.key] = None
            continue
        g, c = fit_line(s, ls, sp.W / 2)
        geo.append(g)
        caps[ls.key] = c
    fixed = []
    if sp.ornaments:
        fixed.append(sp.ornaments(sp))
    if sp.icon:
        fixed.append(sp.icon(sp))
    eng = unary_union(geo + fixed)
    band = band_eng = None
    if sp.band is not None:
        band, centre, r_lo = band_geom(sp)
        band_eng, caps[sp.band.key] = band_title(sp, values.get(sp.band.key), band, centre, r_lo)
        if band.buffer(sp.CLEAR).intersects(eng):
            raise ValueError("face engraving runs under the band")
    if not face.buffer(-sp.EDGE + 1e-6).contains(eng):
        raise ValueError(f"engraving runs within {sp.EDGE:g} mm of the upright edge")
    for i, a in enumerate(geo):                 # separate lines must stay separate billed blocks
        for b2 in geo[i + 1:] + fixed:
            if a.distance(b2) < 4.5:
                raise ValueError("lines / ornaments closer than 4.5 mm")
    allg = unary_union([eng] + ([band_eng] if band_eng is not None else []))
    meas = dict(stroke=min_stroke(allg), gap=min(min_gap(g) for g in geo + fixed + ([band_eng] if band_eng else [])),
                web=min(min_web(upright_shape(sp)), min_web(foot_shape(sp)), min_web(band) if band else 99.0),
                text=min(c[0] for c in caps.values() if c))
    if meas["stroke"] < MIN_STROKE:
        raise ValueError(f"engraved stroke {meas['stroke']:.2f} mm < {MIN_STROKE} mm")
    if meas["gap"] < MIN_GAP:
        raise ValueError(f"engraved gap {meas['gap']:.2f} mm < {MIN_GAP} mm")
    if meas["web"] < MIN_WEB:
        raise ValueError(f"cut web {meas['web']:.2f} mm < {MIN_WEB} mm")
    if meas["text"] < MIN_TEXT - 1e-6:
        raise ValueError(f"text {meas['text']:.1f} mm < {MIN_TEXT} mm")
    return eng, band, band_eng, caps, meas


def build(sp, values, names=("upright", "band", "foot")):
    """Parts (posed), components, info for one order. Raises ValueError (-> NEEDS_REVIEW) on any failed check or if
    the parts cost more than the 50% margin budget at sp.price."""
    eng, band, band_eng, caps, meas = layout(sp, values)
    tu, tf = sp.tu, sp.tf
    xl = -sp.W / 2
    y_back = sp.SLOT_OFF + tu / 2
    parts = [Part(names[0], sp.MU, upright_shape(sp), engrave=affinity.translate(eng, 0.0, tf),
                  poses=[upright(xl, y_back, 0.0)],
                  note=f"{sp.MU} upright, {sp.W:.0f} x {sp.H:.0f} mm face, two {sp.TAB_W:.0f} mm tabs: engraved "
                       f"(per order).")]
    if band is not None:
        bx0, by0 = band.bounds[:2]
        parts.append(Part(names[1], sp.band.material, affinity.translate(band, -bx0, -by0),
                          engrave=affinity.translate(band_eng, -bx0, -by0),
                          poses=[upright(xl + bx0, y_back - tu, tf + by0)],
                          note=f"{sp.band.material} title band (ribbon), {band.bounds[2] - bx0:.0f} x "
                               f"{band.bounds[3] - by0:.0f} mm: title engraved (per order). Glued on the upright."))
    parts.append(Part(names[2], sp.MF, foot_shape(sp), poses=[flat(-sp.FW / 2, -sp.FD / 2, 0.0)],
                      note=f"{sp.MF} foot, {sp.FW:.0f} x {sp.FD:.0f} mm, two through-slots for the upright tabs."))
    comps = [Component("felt_dot", "cyl", (4.0, 0.01), "rubber",
                       [Pose((sx * (sp.FW / 2 - 12), sy * (sp.FD / 2 - 8), 0.0)) for sx in (-1, 1) for sy in (-1, 1)],
                       note="included: felt dots under the foot")]
    f = fab(parts)
    if f > fab_max(sp) + 1e-9:
        raise ValueError(f"parts cost ${f:.2f} > ${fab_max(sp):.2f} budget (50% margin at ${sp.price:g}) "
                         f"-> NEEDS_REVIEW")
    return parts, comps, dict(caps=caps, **meas)


# ------------------------------------------------------------------ cost (costing.py method x quantity, Ponoko floor)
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


def fee(price):
    return price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]


def fab_max(sp, price=None):
    price = sp.price if price is None else price
    return 0.5 * price - fee(price) - (sp.hw_cost + sp.box_cost)


def unit_cost(sp, parts, n, price=None):
    """Unit cost when n single kits ride one Ponoko order ($50 floor per order)."""
    price = sp.price if price is None else price
    v = fab(parts)
    return max(v * n, PONOKO_MIN) / n + sp.hw_cost + sp.box_cost + fee(price), v


def lowest_price(sp, parts, n=10, lo=30, hi=200):
    for p in range(lo, hi):
        c, _ = unit_cost(sp, parts, n, p)
        if (p - c) / p >= 0.5:
            return p
    return None


def pack_cost(sp, parts, units, pack_box, pack_price):
    """One pack = `units` awards on one Ponoko order, one pack box + card, glue / felt per award, one card fee."""
    v = fab(parts)
    return max(v * units, PONOKO_MIN) + units * sp.hw_cost + pack_box + fee(pack_price)


def lowest_pack_price(sp, parts, units, pack_box, step=1):
    for p in range(units * 20, units * 80, step):
        if (p - pack_cost(sp, parts, units, pack_box, p)) / p >= 0.5:
            return p
    return None
