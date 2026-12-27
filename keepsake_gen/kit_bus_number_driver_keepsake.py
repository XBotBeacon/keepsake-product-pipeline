"""Niche kit (2026-12, school bus driver appreciation): bus number driver keepsake desk sign (MODEL_QUEUE row 69).

Concept: 09_Ideabook/image_queue/out/concept/bus-number-driver-keepsake/main.png: a landscape birch panel (about
300 x 150 mm) with a raised walnut school-bus silhouette (window cut-outs with yellow showing through, wheels, side
rules, two headlight dashes), "BUS 14" engraved on the bus side and "THANK YOU MR. HAYES" engraved large below.
Pre-screen: build_priority_43 rank 19 (NEEDS-SIMPLIFY; desk / dash sign $22-30 est.).

Distinct from drive-safe-keychain (key tag), dealer-delivery-keytag (car silhouette tag), car-trophy, callsign-
desk-sign and dispatcher-headset-desk-sign (other desk signs): no bus / school-transport kit exists.

Parts (3 laser parts, 4 pieces, 2 materials, 1 vendor: Ponoko, one order):
  panel  birch 3, 236 x 106 mm, R6. Thank-you line engraved (9.3 mm caps). Two 8 mm notches in the bottom edge
         take the feet (cross-halving). Per order.
  bus    walnut 3.2, 171 x 69 mm school bus: 5 side windows + a slanted front window cut through, hub holes cut
         through both wheels, "BUS <n>" (10.6 mm caps), two side rules and two headlight dashes engraved. Per order.
  foot   walnut 3.2, x2, 42 x 16 mm with a slot angled 8 deg: the panel leans back 8 deg on a desk or dash shelf.
Bought: yellow self-adhesive matte vinyl strip, die-cut ~137 x 26 mm (stuck on the birch under the window row, so every window
shows school-bus yellow - zero laser cost), wood-glue sachet, 4 felt dots. Customer sticks, glues, slots. No hand
work by us. Price $53 (the pre-screen's $31 / the $34 cap cannot reach 50%: see BUILD_NOTES Step 0).

Rules: engraved strokes >= 2 mm, text >= 6 mm, every inner gap >= 1.5 mm (glyph engine from
kit_drive_safe_keychain: letter-by-letter, own flat-topped A, thicken to 2.05 mm, raise if a gap closes), cut webs
>= 2 mm. "4" only opens to 1.5 mm at 10.6 mm caps, so the bus number line is 10.6 mm; the thank-you line is 9.3 mm
and does not offer 4 & ! ?.

World: panel centred on x = 0, back-bottom edge on y = 0, z = 0, leaning back 8 deg (top toward +Y), front -Y, mm.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from builders import T  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "bus-number-driver-keepsake"
BUS_NO = "14"
MESSAGE = "THANK YOU MR. HAYES"
PREFIX = "BUS"

MP, MB, MF = "birch_3", "walnut_3", "walnut_3"
tp, tb, tf = T(MP), T(MB), T(MF)
FONT = "clean_bold"             # Outfit SemiBold (OFL): the concept's round heavy grotesque
STROKE, GAP = 2.05, 1.5
MSG_CAP, NUM_CAP = 9.3, 10.6    # 9.3: G / S / E open to 1.5 mm; 10.6: the 4's counter opens to 1.5 mm
LETTER_GAP, SPACE = 1.55, 3.0   # word gap = 4.55 mm ink to ink
MSG_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ012356789 ,.'-"     # no 4 & ! ? at 9.3 mm
NUM_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-"
NUM_MAX = 4

# ------------------------------------------------------------------ panel (panel coords: x 0..PW, y 0 = bottom)
PW, PH, PR = 236.0, 106.0, 6.0
MSG_BASE = 11.0                 # thank-you baseline (glyph bottoms ~10.7: 2.7 mm above the notch tops)
MSG_MARGIN = 9.0                # side margin of the line -> 218 mm line ("THANK YOU MRS. KOWALCZYK" = 217.7)
MSG_W = PW - 2 * MSG_MARGIN
NOTCH_X, NOTCH_D = 14.0, 8.0    # notch centre in from each end, notch depth up from the bottom edge
NOTCH_W = tf + SLOT_CLEARANCE
BUS_Y = 28.0                    # wheel bottoms above the panel bottom

# ------------------------------------------------------------------ bus (bus coords: wheel bottoms y = 0, rear x = 0)
BL = 164.0                      # rear to front face
Y_BOT, Y_ROOF, Y_HOOD = 10.0, 69.0, 42.0
WS_TOP, WS_BOT = (129.6, 67.0), (145.6, Y_HOOD)          # windshield line (outer edge)
ROOF_END = 125.0
WHEEL_R, WHEEL_X, HUB_R = 12.5, (32.0, 128.0), 5.0
WIN_X0, WIN_W, WIN_GAP, WIN_Y0, WIN_Y1, WIN_R = 8.0, 18.0, 4.2, 44.0, 62.0, 3.0
N_WIN = 5
FRONT_WEB = 4.5                 # walnut between the front window and the windshield edge
NUM_BASE = 21.5                 # BUS 14 baseline
RULE_W = 2.2
RULE1 = (7.0, 142.0, 38.0)      # x0, x1, y: long rule under the windows
RULE2 = (48.0, 112.0, 15.0)     # short rule between the wheels
DASH = (154.0, 160.5, (30.0, 34.5))                     # headlight dashes on the front
NUM_ZONE = (46.0, 114.0)        # BUS <n> must stay between the wheels

# ------------------------------------------------------------------ feet
LEAN = 8.0
FOOT_L0, FOOT_L1, FOOT_H, FOOT_R = -15.0, 27.0, 16.0, 5.0   # foot spans y -15..+27 round the panel back edge

# yellow strip (bought self-adhesive vinyl): window row + 4 mm all round, hidden under the walnut frame
STRIP_PAD, STRIP_T = 4.0, 0.2

# ------------------------------------------------------------------ price / extras (ESTIMATES)
PRICE = 53
HW_COST = 0.60                  # wood-glue sachet 0.30, 4 felt dots 0.20, yellow vinyl strip 128 x 22 mm 0.10
BOX = 1.65                      # flat kraft mailer ~270 x 150 + stiffener + printed card / placement guide
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, yellow vinyl window strip, 4 felt dots, flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0
PACKS = ((10, 495.0, 4.50), (25, 1225.0, 8.75))           # (kits, price, shared carton $) - B2B appreciation packs


# ------------------------------------------------------------------ measuring (method of kit_drive_safe_keychain)
def min_stroke(g, lo=0.5, hi=4.0):
    """Thinnest engraved stroke (mm): widest morphological opening that wipes out no stroke (a 2.0 mm bar reads 2.0)."""
    if g is None or g.is_empty:
        return 99.0
    for _ in range(25):
        w = (lo + hi) / 2
        o = g.buffer(-w / 2, quad_segs=16).buffer(w / 2, quad_segs=16)
        if g.difference(o).buffer(-0.35).area < 0.3:
            lo = w
        else:
            hi = w
    return lo


def min_web(shape):
    """Narrowest solid material (mm) in a cut part, same opening method."""
    return min_stroke(shape, 0.5, 10.0)


def _gap_fails(g, d, band=2.5):
    """True if a counter cannot admit a d disc, or an opening of width d removes a band > `band` mm of the white
    round a glyph (a narrow slot); acute corners leave only short wedges and do not count."""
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
    """Narrowest unengraved gap (mm): counters / slots inside each letter and the clear distance between pieces."""
    if g is None or g.is_empty:
        return 99.0
    lo, hi = 0.2, 4.0
    for _ in range(12):
        m = (lo + hi) / 2
        if _gap_fails(g, m):
            hi = m
        else:
            lo = m
    ps = G.polys(g)
    sp = min([a.distance(b) for i, a in enumerate(ps) for b in ps[i + 1:]] or [99.0])
    return min(lo, sp)


# ------------------------------------------------------------------ lettering
def glyph_A(cap):
    """Flat-topped A (Outfit's pointed A closes its counter at 2 mm strokes), same as kit_drive_safe_keychain."""
    y0, y1 = -0.3, cap + 0.3
    w, top, yb, s = 9.2 * cap / 9.0, 3.8 * cap / 9.0, 2.0 * cap / 9.0, 2.1
    h, half = y1 - y0, (w - top) / 2
    m = half / h
    d = s / math.cos(math.atan2(half, h))
    xl = lambda y: m * (y - y0) + d                       # noqa: E731
    xr = lambda y: w - m * (y - y0) - d                   # noqa: E731
    lo = y0 - 5
    yc = (w - 2 * d) / (2 * m) + y0
    yt = min(yc, y1 + 20)
    inner = Polygon([(xl(lo), lo), (xr(lo), lo), (xr(yt), yt), (xl(yt), yt)]).buffer(0)
    outer = Polygon([(0, y0), (w, y0), (w - half, y1), (half, y1)])
    counter = inner.intersection(box(-50, yb + s, 50, y1 - s))
    notch = inner.intersection(box(-50, y0 - 1, 50, yb))
    return XA.smooth(outer.difference(counter).difference(notch).buffer(0), 0.3)


def _thick(g):
    for _ in range(4):
        need = (STROKE - min_stroke(g, 0.2, 4.0)) / 2
        if need <= 0.01:
            break
        g = g.buffer(need + 0.02, quad_segs=6)
    return g


_GLYPHS = {}


def glyph(ch, cap):
    """One capital thickened to >= STROKE; raises if a counter closes or a gap < GAP."""
    k = (ch, cap)
    if k not in _GLYPHS:
        if ch == "A":
            g = glyph_A(cap)
        else:
            g0 = G.text(ch, FONT, cap, 0.0, 0.0, "left")
            g = _thick(g0)
            if sum(len(p.interiors) for p in G.polys(g)) != sum(len(p.interiors) for p in G.polys(g0)):
                raise ValueError(f"'{ch}' closes a counter at {cap} mm caps")
        ps = G.polys(g)
        if any(a.distance(b) < GAP for i, a in enumerate(ps) for b in ps[i + 1:]):
            raise ValueError(f"'{ch}': its parts are under {GAP} mm apart at {cap} mm caps")
        if _gap_fails(g, GAP):
            raise ValueError(f"'{ch}' has a gap under {GAP} mm at {cap} mm caps")
        _GLYPHS[k] = g
    return _GLYPHS[k]


def text_line(s, cap, chars, max_w, what):
    """ALL CAPS line set letter by letter (LETTER_GAP clear between thickened glyphs). Returns (geom from x=0 on
    baseline 0, width). Raises (-> NEEDS_REVIEW) on a character not offered or a line wider than max_w."""
    s = " ".join((s or "").upper().split())
    if not s:
        raise ValueError(f"{what} is empty")
    bad = sorted({c for c in s if c not in chars})
    if bad:
        raise ValueError(f"{what}: character(s) {''.join(bad)!r} not offered (gaps would close at {cap} mm)")
    x, out, prev = 0.0, [], False
    for ch in s:
        if ch == " ":
            x += SPACE
            continue
        g = glyph(ch, cap)
        g = affinity.translate(g, x + (LETTER_GAP if prev else 0.0) - g.bounds[0], 0)
        out.append(g)
        x, prev = g.bounds[2], True
    if x > max_w + 1e-6:
        raise ValueError(f"{what} '{s}' is {x:.1f} mm wide; it allows {max_w:.1f} mm")
    return unary_union(out), x


# ------------------------------------------------------------------ shapes
def panel_shape():
    p = G.rrect(PW, PH, PR, res=16)
    notches = [G.rect(NOTCH_W, NOTCH_D + 1, x - NOTCH_W / 2, -1) for x in (NOTCH_X, PW - NOTCH_X)]
    return p.difference(unary_union(notches))


def panel_engraving(message=MESSAGE):
    g, w = text_line(message, MSG_CAP, MSG_CHARS, MSG_W, "thank-you line")
    return affinity.translate(g, PW / 2 - w / 2, MSG_BASE), w


def windows():
    """5 rounded side windows + the slanted front window (right edge parallel to the windshield)."""
    out = [G.rrect(WIN_W, WIN_Y1 - WIN_Y0, WIN_R, WIN_X0 + i * (WIN_W + WIN_GAP), WIN_Y0, res=8)
           for i in range(N_WIN)]
    x0 = WIN_X0 + N_WIN * (WIN_W + WIN_GAP)
    (xa, ya), (xb, yb) = WS_TOP, WS_BOT
    L = math.hypot(xb - xa, yb - ya)
    sh = FRONT_WEB * L / (ya - yb)                        # horizontal shift for a FRONT_WEB perpendicular web

    def xw(y):
        return xa + (ya - y) / (ya - yb) * (xb - xa) - sh
    fw = Polygon([(x0, WIN_Y0), (xw(WIN_Y0), WIN_Y0), (xw(WIN_Y1), WIN_Y1), (x0, WIN_Y1)])
    fw = fw.buffer(-WIN_R + 0.5, join_style=1).buffer(WIN_R - 0.5, join_style=1)
    out.append(fw)
    return out


def bus_outline():
    body = Polygon([(0, Y_BOT), (0, Y_ROOF), (ROOF_END, Y_ROOF), WS_TOP, WS_BOT, (BL, Y_HOOD), (BL, Y_BOT)])
    body = body.buffer(-6.0, join_style=1).buffer(6.0, join_style=1)            # round convex corners R6
    body = body.buffer(3.0, join_style=1).buffer(-3.0, join_style=1)            # fillet the windshield/hood corner
    bumpers = [G.rrect(14.0, 7.0, 2.0, -3.5, Y_BOT - 1.5), G.rrect(14.0, 7.0, 2.0, BL - 10.5, Y_BOT - 1.5)]
    wheels = [G.circle(x, WHEEL_R, WHEEL_R, 72) for x in WHEEL_X]
    out = unary_union([body] + bumpers + wheels)
    return out.buffer(1.5, join_style=1).buffer(-1.5, join_style=1)            # fillet inside corners


def bus_shape():
    holes = windows() + [G.circle(x, WHEEL_R, HUB_R, 48) for x in WHEEL_X]
    return bus_outline().difference(unary_union(holes)).simplify(0.02)


def bus_engraving(bus_no=BUS_NO):
    n = " ".join((bus_no or "").upper().split())
    if not n:
        raise ValueError("bus number is empty")
    if len(n.replace(" ", "")) > NUM_MAX:
        raise ValueError(f"bus number '{n}' is longer than {NUM_MAX} characters")
    zone = NUM_ZONE[1] - NUM_ZONE[0]
    g, w = text_line(f"{PREFIX} {n}", NUM_CAP, NUM_CHARS + " ", zone, "bus number line")
    cx = (WHEEL_X[0] + WHEEL_X[1]) / 2
    txt = affinity.translate(g, cx - w / 2, NUM_BASE)
    rules = [LineString([(x0, y), (x1, y)]).buffer(RULE_W / 2, cap_style=1) for x0, x1, y in (RULE1, RULE2)]
    dashes = [LineString([(DASH[0], y), (DASH[1], y)]).buffer(RULE_W / 2, cap_style=1) for y in DASH[2]]
    return unary_union([txt] + rules + dashes), w


def strip_poly():
    """Yellow vinyl strip (bus coords), a die-cut trapezoid: window row + STRIP_PAD, its front edge parallel to the
    windshield 2 mm in front of the front window, so it hides under the walnut everywhere but the windows."""
    x0, y0, x1, y1 = unary_union(windows()).bounds
    r = box(x0 - STRIP_PAD, y0 - STRIP_PAD, x1 + STRIP_PAD, y1 + STRIP_PAD)
    (xa, ya), (xb, yb) = WS_TOP, WS_BOT
    L = math.hypot(xb - xa, yb - ya)
    sh = (FRONT_WEB - 2.0) * L / (ya - yb)
    k = (xb - xa) / (yb - ya)                             # dx per dy along the windshield
    yl, yh = y0 - 10, y1 + 10
    half = Polygon([(-50, yl), (xa + (yl - ya) * k - sh, yl), (xa + (yh - ya) * k - sh, yh), (-50, yh)])
    return r.intersection(half)


# ------------------------------------------------------------------ feet (foot coords: fx = world y, z up)
_C, _S = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
V_AX = (_S, _C)                 # panel 'up' (local v) in (y, z)
W_AX = (-_C, _S)                # panel thickness toward the front (local w) in (y, z)


def foot_shape():
    """42 x 16 foot, top corners R5, a slot angled LEAN for the 3 mm panel from v = NOTCH_D upward."""
    f = G.rrect(FOOT_L1 - FOOT_L0, FOOT_H + FOOT_R, FOOT_R, FOOT_L0, -FOOT_R).intersection(
        G.rect(FOOT_L1 - FOOT_L0 + 2, FOOT_H, FOOT_L0 - 1, 0))
    c = SLOT_CLEARANCE / 2
    w0, w1, v0, v1 = -c, tp + c, NOTCH_D, NOTCH_D + 40
    pts = [(w * W_AX[0] + v * V_AX[0], w * W_AX[1] + v * V_AX[1]) for w, v in ((w0, v0), (w1, v0), (w1, v1), (w0, v1))]
    return f.difference(Polygon(pts)).simplify(0.01)


# ------------------------------------------------------------------ poses
ROT = (90.0 - LEAN, 0.0, 0.0)


def panel_pose(u, v, w):
    """World location of panel-local (u, v, w): u along x from the left edge, v up the panel, w toward the front."""
    return (-PW / 2 + u, v * V_AX[0] + w * W_AX[0], v * V_AX[1] + w * W_AX[1])


# ------------------------------------------------------------------ assembly
def build(bus_no=BUS_NO, message=MESSAGE):
    panel = panel_shape()
    eng_p, msg_w = panel_engraving(message)
    bus = bus_shape()
    eng_b, num_w = bus_engraving(bus_no)
    bx0 = (PW - (bus.bounds[2] - bus.bounds[0])) / 2 - bus.bounds[0]
    bus_on_panel = affinity.translate(bus, bx0, BUS_Y)
    if not panel.buffer(-6.0).contains(bus_on_panel):
        raise ValueError("bus too close to the panel edge")
    if bus_on_panel.buffer(4.0).intersects(eng_p):
        raise ValueError("thank-you line runs under the bus")
    lim = box(MSG_MARGIN - 0.5, 3.0, PW - MSG_MARGIN + 0.5, PH - 3.0)     # commas may dip toward the bottom edge
    if not lim.contains(eng_p) or eng_p.distance(panel.boundary) < 2.5:
        raise ValueError("thank-you line runs into the panel edge or the foot notches")
    if not bus.buffer(-2.0).contains(eng_b):
        raise ValueError("bus engraving runs within 2 mm of a cut edge")
    bxl, byl = bus.bounds[:2]
    foot = foot_shape()
    fx0, fz0 = foot.bounds[:2]
    parts = [
        Part("panel", MP, panel, engrave=eng_p, poses=[Pose(panel_pose(0, 0, 0), ROT)],
             note=f"Birch 3 panel {PW:.0f} x {PH:.0f} mm, R6, two 8 mm foot notches; thank-you line engraved."),
        Part("bus", MB, affinity.translate(bus, -bxl, -byl),
             engrave=affinity.translate(eng_b, -bxl, -byl),
             poses=[Pose(panel_pose(bx0 + bxl, BUS_Y + byl, tp + STRIP_T), ROT)],
             note="Walnut 3.2 school bus: windows + hub holes cut through; BUS number, rules, headlights engraved. "
                  "Glue on the panel over the yellow strip."),
        Part("foot", MF, affinity.translate(foot, -fx0, -fz0),
             poses=[Pose((-PW / 2 + x - tf / 2, fx0, fz0), (90.0, 0.0, 90.0)) for x in (NOTCH_X, PW - NOTCH_X)],
             note="Walnut 3.2 foot x2, 8 deg slot; cross-halves with the panel notch (panel leans back 8 deg)."),
    ]
    strip = strip_poly()
    if not bus_outline().buffer(-1.0).contains(strip) or not strip.buffer(-1.0).contains(unary_union(windows())):
        raise ValueError("yellow strip shows past the bus outline or does not cover the windows")
    sb = strip.bounds
    comps = [Component("felt_dot", "cyl", (4.0, 0.6), "rubber",
                       [Pose((-PW / 2 + x, y, -0.6)) for x in (NOTCH_X, PW - NOTCH_X) for y in (FOOT_L0 + 6, FOOT_L1 - 6)],
                       note="included: felt dots under the feet")]
    info = dict(msg_w=msg_w, num_w=num_w, bus_x=bx0, strip=(sb[2] - sb[0], sb[3] - sb[1]),
                strip_world=[[panel_pose(bx0 + x, BUS_Y + y, w) for x, y in list(strip.exterior.coords)[:-1]]
                             for w in (tp, tp + STRIP_T)])
    return parts, comps, info


# ------------------------------------------------------------------ cost (costing.py method, Ponoko only + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft * p.qty
        cut_in = p.shape.boundary.length / 25.4 * p.qty
        eng_sqin = costing.engrave_sqin(p.engrave) * p.qty
        rows.append(dict(part=p.name, qty=p.qty, material=p.material, mat=mat, cut_in=cut_in, cut=cut_in * cut_rate,
                         eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN, sqin=sqin))
    return rows


def fab(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def unit_cost(v, n, price, box_=BOX, hw=HW_COST):
    """Unit cost for n kits on one Ponoko order ($50 floor per order) at fab v per kit."""
    f = max(v * n, PONOKO_MIN) / n
    return f + hw + box_ + price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]


def margin(v, price, n=10, box_=BOX, hw=HW_COST):
    return (price - unit_cost(v, n, price, box_, hw)) / price


def price_for(v, m=0.50, box_=BOX, hw=HW_COST):
    """Lowest whole-dollar price with margin >= m at batch 10."""
    p = 10
    while margin(v, p, 10, box_, hw) < m:
        p += 1
    return p


def acrylic_inlay_extra(parts):
    """Alternative to the vinyl strip: a yellow 3 mm acrylic strip inlaid flush in a birch slot behind the windows
    (slot + strip both cut; Ponoko yellow priced at the 3 mm acrylic rate). Returns extra fab $ per kit."""
    x0, y0, x1, y1 = unary_union(windows()).bounds
    slot = G.rrect(x1 - x0 + 3.0, y1 - y0 + 3.0, 2.0)
    strip = G.rrect(x1 - x0 + 3.0 - SLOT_CLEARANCE, y1 - y0 + 3.0 - SLOT_CLEARANCE, 2.0)
    _, sq_b, cut_b = costing.RATES["birch_3"][:3]
    _, sq_a, cut_a = costing.RATES["acrylic_white_3"][:3]
    b = strip.bounds
    mat = (b[2] - b[0]) * (b[3] - b[1]) / 645.16 / 144 * costing.WASTE * sq_a
    return slot.length / 25.4 * cut_b + strip.length / 25.4 * cut_a + mat - 0.10     # minus the vinyl strip


LONG = dict(bus_no="1234", message="THANK YOU MRS. KOWALCZYK")


@product
def bus_number_driver_keepsake():
    parts, comps, info = build()
    panel, bus, foot = parts
    ms = min(min_stroke(panel.engrave), min_stroke(bus.engrave))
    mg = min(min_gap(panel.engrave), min_gap(bus.engrave))
    mw = min(min_web(panel.shape), min_web(bus.shape), min_web(foot.shape))
    assert ms >= 2.0, f"engraved stroke {ms:.2f} mm < 2 mm"
    assert mg >= GAP, f"inner gap {mg:.2f} mm < {GAP} mm"
    assert mw >= 2.0, f"cut web {mw:.2f} mm < 2 mm"
    bw, bh = bus.shape.bounds[2], bus.shape.bounds[3]
    v = fab(parts)
    vl = fab(build(**LONG)[0])
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    depth = FOOT_L1 - FOOT_L0
    prod = Product(
        SLUG, "Bus Number Driver Keepsake", PRICE, "gift",
        f"School bus driver thank-you desk sign, {PW:.0f} x {depth:.0f} x {PH:.0f} mm ({PW / 25.4:.1f} x "
        f"{depth / 25.4:.1f} x {PH / 25.4:.1f} in): birch panel with a raised walnut school bus ({bw:.0f} mm) "
        f"engraved \"{PREFIX} {BUS_NO}\", yellow showing through its windows, and \"{MESSAGE}\" engraved below. "
        f"Two walnut feet slot on; it leans back 8 deg on a desk or dash shelf.",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Yellow self-adhesive matte vinyl strip, die-cut, %.0f x %.0f mm (window backing)" % info["strip"],
                  "Wood glue sachet (~3 ml)",
                  "4 clear felt dots (under the feet)"],
        assembly=[
            "Lay the birch panel face up. Dry-fit the walnut bus centred left to right with its wheels 28 mm above "
            "the bottom edge; pencil a tick at each end of the window row.",
            "Peel the yellow strip and stick it on the birch between the ticks, so it covers every window "
            "opening with about 4 mm to spare all round.",
            "Spread a thin layer of glue on the back of the bus, 3 mm clear of the windows, the hub holes and the "
            "edges. Press it in place over the strip, wipe off any squeeze-out, and leave it under a book for 1 hour.",
            "Stick two felt dots under each foot. Slide each foot's slot up into a notch at the bottom of the "
            "panel, long end of the foot to the back. The panel leans back 8 deg. Indoor use only.",
        ],
        sample_text=f"{PREFIX} {BUS_NO} / {MESSAGE}",
        personalization=f"Bus number (up to {NUM_MAX} characters, digits / letters, engraved \"{PREFIX} n\" at "
                        f"{NUM_CAP} mm) and the thank-you line (one line, up to {MSG_W:.0f} mm at a fixed {MSG_CAP} "
                        f"mm: about 24 characters, e.g. \"THANK YOU MRS. KOWALCZYK\"; no 4 & ! ? in this line). "
                        f"Too-long lines go to review.",
    )
    prod._hw_cost = HW_COST
    # render-only: the die-cut yellow strip (blender_build has no polygon components); read by
    # bus_number_driver_keepsake_blender.py, which adds it to the .blend / GLB
    out = os.path.join(HERE, "..", "..", "05_3D_Models", SLUG)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "strip.json"), "w", encoding="utf-8") as fh:
        json.dump({"note": "yellow vinyl window strip, world mm (back ring, front ring)", "rings": info["strip_world"]},
                  fh, indent=1)
    c10 = unit_cost(v, 10, PRICE)
    lines = [f"Niche list: school bus driver appreciation (build_priority_43 rank 19; desk sign $22-30 est., web "
             f"wood bus plaque $24.99). Concept text {PREFIX} {BUS_NO} / {MESSAGE}.", "",
             f"Panel {PW:.0f} x {PH:.0f} mm birch 3; bus {bw:.0f} x {bh:.0f} mm walnut 3.2; 2 walnut feet. "
             f"Billed engraving {eng:.2f} sq in. Min stroke {ms:.2f} mm, min inner gap {mg:.2f} mm, min web "
             f"{mw:.2f} mm.", "",
             "## Cost (costing.py rates as the Ponoko proxy, one Ponoko order, $50 floor)", "",
             f"Fab ${v:.2f} per kit; batch 10 unit cost ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%** at "
             f"${PRICE}. Long ({LONG['bus_no']} / {LONG['message']}): fab ${vl:.2f}, "
             f"{margin(vl, PRICE) * 100:.1f}%. At $34: default {margin(v, 34) * 100:.1f}%, long "
             f"{margin(vl, 34) * 100:.1f}%. Acrylic-inlay windows instead of the vinyl strip: +$"
             f"{acrylic_inlay_extra(parts):.2f} fab. EXTRAS = {EXTRAS}."]
    for n, pp, carton in PACKS:
        hw_box = HW_COST + carton / n
        unit = max(vl * n, PONOKO_MIN) / n + hw_box + (pp * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) / n
        lines.append(f"{n}-pack ${pp:.0f} (${pp / n:.2f} each, worst-case long text): unit ${unit:.2f}, "
                     f"margin {(pp / n - unit) / (pp / n) * 100:.1f}%.")
    prod.process_notes = "\n".join(lines) + "\n"
    return prod
