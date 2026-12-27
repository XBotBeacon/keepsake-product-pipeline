"""Niche kit (2026-12, evergreen; housewarming): family key and mail station.

Concept: 09_Ideabook/image_queue/out/concept/family-key-mail-station/main.png: a birch back panel (about
350 x 250 mm, rounded corners) with a walnut mail pocket (curved-down top edge) holding envelopes, "THE MORALES
FAMILY" in dark bold capitals on a birch strip across the pocket's lower front, and four black J-hooks below
holding keys.

Pre-screen (build_priority_43): NEEDS-SIMPLIFY -> 300 x 220, name engraved on the back panel (no separate name
strip). Built: 275 x 196 birch panel, name engraved on the panel in the band between the pocket and the hooks.

Distinct from closing-key-holder (walnut HOUSE-shaped panel with maple roof trim, slot-together maple shelf with
visible tabs, brass peg hooks, family + EST + address in serif; a realtor B2B gift) and key-holder-house (one
walnut house panel, HOME, not personalised): this is a modern rectangular birch board with a walnut pocket sized
for #10 envelopes, black utility hooks and the family name in a heavy sans.

Parts (laser: 4 files, 2 materials, 1 vendor: Ponoko, one order):
  panel   birch 3, 275 x 196, R12. Engraved family name; 2 tab slots for the pocket bottom, 8 x M3 hook holes,
          2 wall-screw holes (hidden behind the mail).
  front   walnut 3.2, pocket front, 254.4 x 60 (dips to 43 mm in the middle, like the concept).
  bottom  birch 3, pocket floor 248 x 16 + 2 tabs (20 mm) that lock into the panel slots.
  side    walnut 3.2, x 2: pocket ends 16 x 32.
Bought extra: 4 matte-black single-prong J-hooks (2-hole plate), 8 black M3 x 8 countersunk machine screws +
8 M3 nuts, 2 #8 x 1-1/4 in pan-head screws + 2 ribbed plastic anchors, 4 clear bumper dots 11 x 5 mm, glue sachet.

World: wall plane y = 0, front toward -Y, panel bottom edge at z = 0, panel centred on x = 0, mm.
The panel stands BUMP mm off the wall on the bumper dots (room for the M3 nut ends behind the hooks).
Envelopes, keys and fobs are render-only components (the customer's own).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "family-key-mail-station"
SURNAME = "MORALES"
LINE = f"THE {SURNAME} FAMILY"
LONG_LINE = "THE CHRISTENSEN FAMILY"          # long-name costing case (11-letter surname)
MAX_SURNAME = 12

MB, MW = "birch_3", "walnut_3"
tb, tw = T(MB), T(MW)
FONT = "clean_bold"                            # Outfit SemiBold (OFL), emboldened: the concept's heavy rounded sans

# ------------------------------------------------------------------ dimensions (mm)
W, H, R = 275.0, 196.0, 12.0                   # panel (panel-local: origin bottom-left)
BUMP = 5.0                                     # bumper dots: panel back 5 mm off the wall
Y_PB = -BUMP                                   # panel back face (world y)
Y_PF = Y_PB - tb                               # panel front face

# pocket (holds #10 envelopes, 241 x 105 mm)
ENV_W, ENV_H = 241.0, 105.0
IW = 248.0                                     # inner width: 7 mm clearance over a #10 envelope
D_IN = 16.0                                    # inner depth (front back face to panel face): ~20-30 letters
FW = IW + 2 * tw                               # front width (covers the side ends)
FH_END, FH_DIP = 60.0, 43.0                    # front height at the ends / in the middle dip
FLAT_END, RAMP = 26.0, 44.0                    # flat top at each end, then a smooth ramp down to the dip
F_R = 3.0                                      # front corner radius
Z_B = 77.0                                     # pocket floor underside (panel-local y = world z)
SIDE_H = 32.0                                  # pocket ends (close the bottom 32 mm: envelopes cannot slide out)
TAB_W, TAB_X = 20.0, 80.0                      # 2 floor tabs, centred at x = W/2 +- TAB_X
Y_FB = Y_PF - D_IN                             # front piece back face (world y)

# name (engraved on the panel between the pocket and the hooks)
NAME_CAP = 10.0                                # design cap; shrinks to fit NAME_W (never under MIN_CAP)
NAME_W = 250.0
NAME_TRACK = 1.5                               # extra letter spacing: keeps >= 1.5 mm between letters
NAME_BASE = 57.0
MIN_CAP = 9.8                                  # Outfit's A counter closes under 1.5 mm below ~10 mm caps
BOLDS = tuple(round(0.05 * i, 2) for i in range(1, 13))   # 0.05 .. 0.6 mm, smallest that reaches 2 mm strokes
MIN_STROKE, MIN_GAP, MIN_WEB = 2.0, 1.5, 2.0
ACCENT_LIFT = 1.1                              # mm an accent island is raised above its capital

# hooks (bought): matte-black single-prong J-hook, 13 x 45 mm plate, 2 holes 28 mm apart, ~24 mm projection
HOOK_PITCH = 62.0
HOOK_XS = [W / 2 + (i - 1.5) * HOOK_PITCH for i in range(4)]
HOOK_Z0, HOOK_PL_W, HOOK_PL_H, HOOK_PL_T = 6.0, 13.0, 45.0, 2.5
HOOK_HOLES = (14.5, 42.5)                      # hole centres (panel z), 28 mm apart
M3_HOLE = 3.4                                  # M3 clearance
WALL_HOLE, WALL_X = 4.6, 70.0                  # #8 clearance; holes at x = W/2 +- WALL_X
WALL_Z = Z_B + FH_DIP + 14.0                   # 14 mm above the dip: a screwdriver clears the front, mail hides it
BUMPERS = [(W / 2 + s * (W / 2 - 22.0), z) for s in (-1, 1) for z in (22.0, H - 30.0)]

# ------------------------------------------------------------------ price / extras (ESTIMATES)
PRICE = 62
HOOKS = 4 * 0.50          # matte-black single-prong J-hooks, 2-hole, bulk
M3 = 0.25                 # 8 black M3 x 8 countersunk machine screws + 8 M3 hex nuts
WALL = 0.30               # 2 #8 x 1-1/4 in pan-head screws + 2 ribbed plastic drywall anchors
BUMPS = 0.20              # 4 clear bumper dots 11 x 5 mm
GLUE = 0.30
BOX = 2.45                # 320 x 240 x 25 rigid flat mailer 2.30 + card 0.15
HW_COST = HOOKS + M3 + WALL + BUMPS + GLUE
EXTRAS = (round(HW_COST + BOX, 2),
          "4 black J-hooks + 8 M3x8 screws/nuts, 2 wall screws + anchors, 4 bumper dots, glue sachet, "
          "320 x 240 rigid flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0
FAB_BUDGET = round(PRICE * (0.5 - costing.PAYMENT_FEE[0]) - costing.PAYMENT_FEE[1] - EXTRAS[0], 2)


# ------------------------------------------------------------------ measuring
def min_stroke(geom, lo=0.4, hi=4.0):
    """Narrowest engraved stroke (mm): largest 2r such that an opening with radius r loses nothing but corner
    tips (< 0.6 mm^2 pieces). Same test as the other kits."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def min_web(shape):
    """Narrowest cut material (mm), per island."""
    out = 99.0
    for p in G.polys(shape):
        lo, hi = 0.0, 8.0
        for _ in range(14):
            mid = (lo + hi) / 2
            g = p.buffer(-mid / 2)
            ok = not g.is_empty and len(G.polys(g)) <= 1
            lo, hi = (mid, hi) if ok else (lo, mid)
        out = min(out, lo)
    return out


def _gap_fails(g, d, band=2.5):
    """True if some unengraved gap in g is narrower than d (kit_drive_safe_keychain's test): a counter a d-wide
    disc cannot enter, or a slot round a glyph that an opening of width d removes as a band longer than `band`."""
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
    """Narrowest unengraved gap (mm): letter counters / slots, and the clear distance between letters."""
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


# ------------------------------------------------------------------ geometry
def norm_line(line):
    return " ".join((line or LINE).upper().split())


def name_geom(line=LINE):
    """Engraved name (panel coords), centred at x = W/2 on NAME_BASE. Returns (geom, visible cap mm, bold)."""
    line = norm_line(line)
    if not line:
        raise ValueError("name is empty")
    w = G.text(line, FONT, NAME_CAP, 0, 0, "left", NAME_TRACK).bounds[2]
    cap = NAME_CAP * min(1.0, NAME_W / w) if w > 0 else NAME_CAP
    if cap < MIN_CAP - 1e-6:
        raise ValueError(f"'{line}' too long: letters would be {cap:.1f} mm (< {MIN_CAP} mm)")
    g0 = G.text(line, FONT, cap, W / 2, NAME_BASE, "center", NAME_TRACK * cap / NAME_CAP)
    # accents (Ñ, É, Ü ...) sit ~0.9 mm above the capitals: lift them so the gap stays >= 1.5 mm after emboldening
    top = NAME_BASE + cap
    g0 = unary_union([affinity.translate(q, 0.0, ACCENT_LIFT) if q.bounds[1] > top - 0.2 else q
                      for q in G.polys(g0)])
    for b in BOLDS:
        g = g0.buffer(b, join_style=1)
        # small marks (apostrophe, accents) get a little extra weight on their own
        g = unary_union([q.buffer(0.12, join_style=1) if q.area < 12.0 and min_stroke(q) < MIN_STROKE + 0.03
                         else q for q in G.polys(g)])
        if min_stroke(g) >= MIN_STROKE + 0.03:
            if min_gap(g) < MIN_GAP:
                raise ValueError(f"'{line}': letter gaps under {MIN_GAP} mm at {cap:.1f} mm caps")
            return g, cap + 2 * b, b
    raise ValueError(f"'{line}': strokes stay under {MIN_STROKE} mm")


def front_shape():
    """Pocket front, local: x 0..FW, y 0..FH_END; top edge flat at the ends, cosine ramp down to the dip."""
    n = 160
    top = [(FW * i / n, front_top_z(FW * i / n - FW / 2)) for i in range(n, -1, -1)]
    poly = Polygon([(0.0, 0.0), (FW, 0.0)] + top)
    return poly.buffer(-F_R, join_style=1).buffer(F_R, join_style=1)


def front_top_z(xw):
    """Height of the front's top edge above the pocket floor at world x."""
    u = abs(xw)
    a = FW / 2 - FLAT_END
    if u >= a:
        return FH_END
    if u <= a - RAMP:
        return FH_DIP
    t = (a - u) / RAMP
    return FH_DIP + (FH_END - FH_DIP) * (0.5 + 0.5 * math.cos(math.pi * t))


def bottom_shape():
    """Pocket floor, flat (local x = world x, local y = world y): spans the inner width from the front's back face
    to the panel face, plus 2 tabs through the panel (flush with its back)."""
    body = G.rect(IW, D_IN, -IW / 2, Y_FB)
    tabs = [G.rect(TAB_W, tb, s * TAB_X - TAB_W / 2, Y_PF) for s in (-1, 1)]
    return unary_union([body] + tabs)


def side_shape():
    """Pocket end, local x 0..D_IN forward from the panel face, y 0..SIDE_H up from the pocket floor underside."""
    return G.rect(D_IN, SIDE_H, 0.0, 0.0)


def panel_cutouts():
    c = []
    for s in (-1, 1):                            # floor-tab slots
        c.append(G.rect(TAB_W + SLOT_CLEARANCE, tb + SLOT_CLEARANCE,
                        W / 2 + s * TAB_X - (TAB_W + SLOT_CLEARANCE) / 2, Z_B - SLOT_CLEARANCE / 2))
    for x in HOOK_XS:
        for z in HOOK_HOLES:
            c.append(G.circle(x, z, M3_HOLE / 2, 24))
    for s in (-1, 1):
        c.append(G.circle(W / 2 + s * WALL_X, WALL_Z, WALL_HOLE / 2, 32))
    return unary_union(c)


def panel_shape():
    return G.rrect(W, H, R, 0.0, 0.0, res=16).difference(panel_cutouts())


# ------------------------------------------------------------------ cost (costing.py rates, Ponoko route + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = (p.shape.boundary.length + sum(ln.length for ln in p.open_cuts)) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        q = p.qty
        rows.append(dict(part=p.name, material=p.material, route="Ponoko", qty=q, mat=mat * q, cut_in=cut_in * q,
                         cut=cut_in * cut_rate * q, eng_sqin=eng_sqin * q, eng=eng_sqin * costing.ENGRAVE_PER_SQIN * q,
                         sqin=sqin * q, w=maxx - minx, h=maxy - miny))
    return rows


def fab_unit(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def unit_cost(parts, n, price=PRICE):
    """Unit cost for an order of n kits, everything on one Ponoko order ($50 floor per order)."""
    v = fab_unit(parts)
    fab = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + HW_COST + BOX + fee, v


# ------------------------------------------------------------------ assembly
def build(line=LINE):
    """All laser parts (the panel is the only personalised one). Raises ValueError -> NEEDS_REVIEW."""
    name, cap, bold = name_geom(line)
    panel = panel_shape()
    if not G.rrect(W, H, R).buffer(-8.0).contains(name):
        raise ValueError("name runs within 8 mm of the panel edge")
    if name.buffer(2.0).intersects(panel_cutouts()):
        raise ValueError("name runs into a hole or slot")
    hook_top = HOOK_Z0 + HOOK_PL_H
    if name.bounds[1] < hook_top + 3.0 or name.bounds[3] > Z_B - 2.5:
        raise ValueError("name leaves its band between the hooks and the pocket")
    X0 = -W / 2
    parts = [
        Part("panel", MB, panel, engrave=name, poses=[upright(X0, Y_PB, 0.0)],
             note=f"Birch 3 back panel {W:.0f} x {H:.0f}: engraved family name; 2 floor-tab slots, 8 M3 hook holes, "
                  "2 wall-screw holes. The only part that changes per order."),
        Part("front", MW, front_shape(), poses=[upright(-FW / 2, Y_FB, Z_B)],
             note="Walnut 3.2 pocket front; glued over the front edges of the floor and both ends."),
        Part("bottom", MB, affinity.translate(bottom_shape(), IW / 2, -Y_FB),
             poses=[Pose((-IW / 2, Y_FB, Z_B))],
             note="Birch 3 pocket floor; its 2 tabs lock into the panel slots (glued)."),
        Part("side", MW, side_shape(),
             poses=[Pose((FW / 2, Y_PF, Z_B), (90, 0, -90)), Pose((-FW / 2 + tw, Y_PF, Z_B), (90, 0, -90))],
             note="Walnut 3.2 pocket end, qty 2: glued to the panel, the floor end and the front."),
    ]
    for p in parts[1:]:
        mw = min_web(p.shape)
        if mw < MIN_WEB:
            raise ValueError(f"{p.name}: web {mw:.2f} mm < {MIN_WEB} mm")
    v = fab_unit(parts)
    if v > FAB_BUDGET:
        raise ValueError(f"order fabrication ${v:.2f} > ${FAB_BUDGET} budget")
    return parts, (cap, bold)


# ------------------------------------------------------------------ components (hardware + render-only props)
def components():
    comps = []
    XW = [x - W / 2 for x in HOOK_XS]
    yp = Y_PF - HOOK_PL_T                       # hook plate front face
    comps.append(Component("hook_plate", "box", (HOOK_PL_W, HOOK_PL_T, HOOK_PL_H), "black_metal",
                           [Pose((x - HOOK_PL_W / 2, yp, HOOK_Z0)) for x in XW],
                           note="bought: matte-black single-prong J-hook, 2-hole plate"))
    comps.append(Component("hook_screw_head", "cyl", (2.8, 0.7), "black_metal",
                           [Pose((x, yp, z), (90, 0, 0)) for x in XW for z in HOOK_HOLES],
                           note="bought: M3 x 8 black countersunk machine screw"))
    ARM_L, ARM_W, ARM_T = 20.0, 7.0, 5.5
    za = HOOK_Z0 + 2.0
    comps.append(Component("hook_arm", "box", (ARM_W, ARM_L, ARM_T), "black_metal",
                           [Pose((x - ARM_W / 2, yp - ARM_L, za)) for x in XW]))
    comps.append(Component("hook_tip", "box", (ARM_W, ARM_T, 13.0), "black_metal",
                           [Pose((x - ARM_W / 2, yp - ARM_L - ARM_T + 0.01, za)) for x in XW]))
    comps.append(Component("hook_tip_cap", "cyl", (ARM_W / 2, ARM_T), "black_metal",
                           [Pose((x, yp - ARM_L + 0.01, za + 13.0), (90, 0, 0)) for x in XW]))
    comps.append(Component("hook_nut", "cyl", (3.1, 2.4), "brushed_alu",
                           [Pose((x, Y_PB, z), (-90, 0, 0)) for x in XW for z in HOOK_HOLES],
                           note="bought: M3 hex nut (behind the panel)"))
    comps.append(Component("wall_screw_head", "cyl", (4.2, 2.8), "brushed_alu",
                           [Pose((s * WALL_X, Y_PF, WALL_Z), (90, 0, 0)) for s in (-1, 1)],
                           note="bought: #8 x 1-1/4 in pan-head screw + anchor"))
    comps.append(Component("bumper_dot", "cyl", (5.5, BUMP), "acrylic_clear",
                           [Pose((x - W / 2, 0.0, z), (90, 0, 0)) for x, z in BUMPERS],
                           note="bought: clear bumper dot 11 x 5 mm"))

    # render-only: the customer's mail (a white #10, a kraft 9 x 12 folded, a small white card envelope)
    zf = Z_B + tb
    comps.append(Component("prop_envelope_back_not_included", "box", (ENV_W, 0.8, ENV_H), "paper",
                           [Pose((-ENV_W / 2 + 1.0, Y_PF - 2.5, zf))]))
    comps.append(Component("prop_envelope_kraft_not_included", "box", (226.0, 1.0, 98.0), "ivory_photo",
                           [Pose((-226.0 / 2 - 4.0, Y_PF - 6.5, zf))]))
    comps.append(Component("prop_envelope_front_not_included", "box", (190.0, 0.8, 80.0), "paper",
                           [Pose((-190.0 / 2 + 6.0, Y_PF - 10.5, zf))]))
    # keys on all 4 hooks, like the concept (customer's own)
    ry = yp - ARM_L + 6.0

    def key(tag, xc, y, top, mat, blade=34.0):
        """One key: square head hanging from the ring, blade below it."""
        hc = top - 7.5
        comps.append(Component(f"prop_keyhead_{tag}_not_included", "box", (13.0, 2.0, 13.0), mat,
                               [Pose((xc - 6.5, y - 2.0, hc - 6.0))]))
        comps.append(Component(f"prop_keyblade_{tag}_not_included", "box", (6.0, 2.0, blade), mat,
                               [Pose((xc - 3.0, y - 2.0, hc - 6.0 - blade))]))

    for i, x in enumerate(XW):
        rz = za + ARM_T - 1.1 - 11.0          # ring hangs over the arm
        comps.append(Component(f"prop_keyring_{i + 1}_not_included", "torus", (11.0, 1.1), "brushed_alu",
                               [Pose((x, ry, rz), (90, 0, 0))]))
        top = rz - 10.5
        if i in (0, 3):
            fx = x - 13.0 if i == 0 else x - 7.0
            comps.append(Component(f"prop_key_fob_{i + 1}_not_included", "box", (20.0, 9.0, 40.0), "rubber",
                                   [Pose((fx, ry - 3.0, top - 40.0))]))
            key(f"{i + 1}a", x + (9.0 if i == 0 else -11.0), ry + 3.0, top, "brass" if i == 3 else "brushed_alu")
        else:
            for j, dx in enumerate((-8.0, 1.0, 9.0)):
                key(f"{i + 1}{j}", x + dx, ry + 3.0 - j * 2.4, top - abs(dx) * 0.2,
                    "brass" if j == 1 else "brushed_alu", 34.0 + 3.0 * (j % 2))
    return comps


# ------------------------------------------------------------------ product
NOTES = """Niche list: entryway key and mail organisers, evergreen with a housewarming peak. Typical price $30-70: median **$50**, ceiling +25% = $62.50 (build_priority_43). Price ${price} (+{over:.0f}% over the median), an estimate.

**Design.** Birch 3 back panel {w:.0f} x {h:.0f} mm (R{r:.0f} corners). Walnut 3.2 mail pocket: front {fw:.1f} mm wide, {fe:.0f} mm tall at the ends and dipping to {fd:.0f} mm in the middle (the concept's curved top edge), two walnut ends and a birch floor whose two tabs lock into slots in the panel. Inside the pocket: {iw:.0f} x {di:.0f} mm, so #10 envelopes (241 x 105 mm) stand in it with 7 mm to spare. The family name is engraved on the panel between the pocket and the hooks (Outfit SemiBold emboldened {bold:.1f} mm, {cap:.1f} mm visible caps, {eng:.2f} sq in billed). Four bought matte-black J-hooks bolt through the panel with M3 machine screws and nuts; two #8 screws in wall anchors, hidden behind the mail, hold the station on the wall. Narrowest engraved stroke {ms:.2f} mm, narrowest letter gap {mg:.2f} mm, narrowest cut web {mw:.1f} mm.

**Vendor split.** Ponoko only, one order and one shipment: panel, pocket floor (birch 3), front and ends (walnut 3.2). Birch, cutting and engraving are costed at costing.py's Pololu-route rates as a stand-in for Ponoko's (Pololu is closed to new laser projects through 2026); walnut at costing.py's walnut_3 ESTIMATE. Parts cost ${pon:.2f} a unit, far above the $5 a unit at which the $50 floor binds at batch 10 (a single unit carries the whole $50).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> surname -> `personalize.py --csv` writes the personalised panel file + packing slip | Store automation (`personalize.py`) | Front, floor and ends never change. Surnames over 14 characters, letters under 6 mm or strokes / gaps under the limits go to NEEDS_REVIEW.csv |
| Cut + engrave the birch panel; cut the floor (birch) and the walnut front + 2 ends | Fabricator: Ponoko (one order) | Off the laser finished; no stain, no paint |
| 4 black J-hooks, 8 M3 screws + nuts, 2 wall screws + anchors, 4 bumper dots, glue, mailer + card | Hardware supplier, drop-shipped to the packer (or Ponoko packs) | Stock catalogue items; the hook's hole spacing must be 28 mm (panel holes are cut for it) |
| Glue the pocket, bolt on the hooks, stick the bumpers, screw to the wall | Customer (~20 min + 1 h glue) | Assembly steps below |
| Remaining Andrew touch | None in the routine flow | Hardware must reach the packer: have Ponoko pack it, or ship hardware separately to the customer |
"""


@product
def family_key_mail_station():
    parts, (cap, bold) = build()
    panel = parts[0]
    ms, mg = min_stroke(panel.engrave), min_gap(panel.engrave)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    assert mg >= MIN_GAP, f"letter gap {mg:.2f} mm < {MIN_GAP} mm"
    prod = Product(
        SLUG, "Family Key & Mail Station", PRICE, "home",
        f"Entryway key and mail station, {W:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in) birch back panel "
        f"with a walnut mail pocket that holds standard #10 envelopes, the family name (\"{LINE}\") engraved in bold "
        f"capitals and four matte-black hooks for keys. Personalised surname. Screws to the wall (screws and anchors "
        f"included).",
        parts, components=components(), camera="front_3q", stand="wall", lean=0.0, priority=1,
        hardware=["4 x matte-black single-prong J-hooks, 2-hole plate about 13 x 45 mm, holes 28 mm apart, "
                  "about 24 mm projection",
                  "8 x M3 x 8 mm black countersunk machine screws + 8 x M3 hex nuts",
                  "2 x #8 x 1-1/4 in pan-head screws + 2 x ribbed plastic wall anchors (drywall)",
                  "4 x clear bumper dots, 11 mm x 5 mm",
                  "Wood glue sachet (~3 ml)"],
        assembly=[
            "Lay the birch panel face down. Push the two tabs of the birch pocket floor into the two long slots from "
            "the front, glue in the slots, so the tabs sit flush with the back. Turn the panel face up.",
            "Glue the two walnut ends to the panel face, one at each end of the floor, standing on the panel and "
            "touching the floor's ends.",
            "Run glue along the front edges of the floor and both ends, press the walnut front on (curved edge up, "
            "flush with the floor underside and the outer faces of the ends). Lay the panel flat under a light "
            "weight for 1 hour.",
            "Put an M3 screw through each hole of a hook and through the panel, and tighten a nut on the back. Fit "
            "all 4 hooks, J pointing up.",
            "Stick the 4 bumper dots on the back, near the corners (they clear the nuts and hold the panel level).",
            "Hold the station level on the wall, mark the two holes above the pocket, drill and fit the anchors, "
            "and screw it on snugly (do not crush the bumpers). Mail in the pocket, keys on the hooks.",
        ],
        sample_text=LINE,
        personalization=f"Surname (up to {MAX_SURNAME} characters), engraved as \"THE <SURNAME> FAMILY\" in bold "
                        f"capitals, {NAME_CAP:.1f} mm caps, shrinks to fit {NAME_W:.0f} mm.",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    long_ = build(LONG_LINE)[0]
    cl, _ = unit_cost(long_, 10)
    mw = min(min_web(p.shape) for p in parts[1:])
    prod.process_notes = (
        NOTES.format(price=PRICE, over=(PRICE / 50.0 - 1) * 100, w=W, h=H, r=R, fw=FW, fe=FH_END, fd=FH_DIP,
                     iw=IW, di=D_IN, bold=bold, cap=cap, eng=eng, ms=ms, mg=mg, mw=mw, pon=v)
        + f"\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\nUnit cost batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}; single unit ${c1:.2f}. Long name (\"{LONG_LINE}\"): "
          f"batch 10 ${cl:.2f}, margin {(PRICE - cl) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod


if __name__ == "__main__":
    for line in (LINE, LONG_LINE, "THE LI FAMILY"):
        parts, caps = build(line)
        print(line, "caps %.2f bold %.1f" % caps)
        for r in cost_rows(parts):
            print(f"  {r['part']:7} {r['material']:9} qty {r['qty']}  {r['w']:.0f} x {r['h']:.0f}  sheet {r['sqin']:.1f} sqin"
                  f"  mat ${r['mat']:.2f}  cut {r['cut_in']:.1f} in ${r['cut']:.2f}  eng {r['eng_sqin']:.2f} sqin")
        c10, v = unit_cost(parts, 10)
        print(f"  fab ${v:.2f} (budget {FAB_BUDGET})  unit b10 ${c10:.2f}  margin {(PRICE - c10) / PRICE * 100:.1f}%")
        print("  stroke %.2f gap %.2f webs %s" % (min_stroke(parts[0].engrave), min_gap(parts[0].engrave),
                                               [round(min_web(p.shape), 1) for p in parts[1:]]))
