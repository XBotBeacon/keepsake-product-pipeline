"""Kit: visible-gear skeleton desk clock trophy ("25 YEARS OF SERVICE — R. PATEL"), concept round4 #26.

A layered walnut/maple drum clock on a lyre-shaped two-layer frame and a laminated base.
Front to back the drum is:
  brass hands + nut | walnut hub ring (glued to the acrylic) | maple numeral ring (engraved
  roman numerals) | clear acrylic face | maple centre gear + walnut movement cover (clamped on
  the movement shaft) | fixed decorative gears on brass pins (two depths + pinions) |
  three walnut/maple spacer rings | walnut gear bridge | maple + walnut frame.
Four M4 brass dome-head screws at 12/3/6/9 clamp the whole drum to the frame.

The time is kept by a bought-in quartz SHAFT movement (56 x 56 x 16 mm, AA) mounted behind the
acrylic: its threaded bushing passes through the cover disc, the centre gear and the acrylic.
The decorative gears are fixed (pinned), they do not turn.

Gears are true involutes made the same way as kit_gear_trophy (rack cutter rolled round the blank),
copied here so this module stays independent. Run this file directly for a clearance self-test.
"""
import math
from functools import lru_cache

from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

T6, T3, TA = 6.4, 3.2, 3.0
SC = SLOT_CLEARANCE
PIN_PRESS = 3.05          # 1/8 in (3.175 mm) brass dowel pin pressed into wood
SCREW_HOLE = 4.4          # M4 clearance
SHAFT_HOLE = 8.4          # movement bushing (5/16 in / 8 mm thread) clearance
ENGRAVE_TEXT = "25 YEARS OF SERVICE — R. PATEL"

# ------------------------------------------------------------------ gear maths (from kit_gear_trophy)
GEAR_M = 2.0
GEAR_PA = 20.0
GEAR_THIN = 0.15


def _cutter_sweep(z, m=GEAR_M, pa=GEAR_PA, thin=GEAR_THIN):
    r = m * z / 2
    ra = r + m
    t = math.tan(math.radians(pa))
    hw = math.pi * m / 4 + thin / 2
    y0, y1 = r - 1.25 * m, ra + 0.6
    tooth = Polygon([(-(hw - (r - y0) * t), y0), (hw - (r - y0) * t, y0),
                     (hw + (y1 - r) * t, y1), (-(hw + (y1 - r) * t), y1)])
    tooth = tooth.buffer(0.25 * m * 0.38, join_style="round").buffer(-0.25 * m * 0.38)
    span = (math.sqrt(ra ** 2 - y0 ** 2) + hw + 1.25 * m * t + 1.0) / r
    n = max(40, int(span * r / 0.15))
    prev, hulls = None, []
    for i in range(-n, n + 1):
        phi = span * i / n
        g = affinity.translate(tooth, -r * phi, 0)
        g = affinity.rotate(g, -phi, origin=(0, 0), use_radians=True)
        if prev is not None:
            hulls.append(unary_union([prev, g]).convex_hull)
        prev = g
    return unary_union(hulls)


@lru_cache(maxsize=None)
def gear_profile(z, m=GEAR_M):
    """Gear outline (no bore), centred on the origin, a tooth centred on angle 0."""
    r = m * z / 2
    sweep = _cutter_sweep(z, m)
    spaces = unary_union([affinity.rotate(sweep, 360.0 * k / z, origin=(0, 0)) for k in range(z)])
    g = Point(0, 0).buffer(r + m, quad_segs=96).difference(spaces)
    g = g.buffer(0.3, quad_segs=6).buffer(-0.3, quad_segs=6)
    g = g.buffer(-0.25, quad_segs=6).buffer(0.25, quad_segs=6)
    g = g.simplify(0.01)
    return affinity.rotate(g, -(90.0 + 180.0 / z), origin=(0, 0))


def pitch_r(z):
    return GEAR_M * z / 2


def spoke_windows(r_in, r_out, n, spoke_w, rot=0.0):
    ann = Point(0, 0).buffer(r_out, quad_segs=48).difference(Point(0, 0).buffer(r_in, quad_segs=48))
    spokes = [affinity.rotate(box(0, -spoke_w / 2, r_out + 2, spoke_w / 2), rot + 360.0 * k / n,
                              origin=(0, 0)) for k in range(n)]
    w = ann.difference(unary_union(spokes))
    return w.buffer(1.5, quad_segs=6).buffer(-1.5, quad_segs=6).buffer(-0.01).buffer(0.01)


def gear_shape(z, bore=PIN_PRESS, spokes=0, hub_r=7.0, spoke_w=4.5):
    g = gear_profile(z)
    holes = [Point(0, 0).buffer(bore / 2, quad_segs=24)]
    rf = pitch_r(z) - 1.25 * GEAR_M
    if spokes:
        holes.append(spoke_windows(hub_r, rf - 4.0, spokes, spoke_w))
    return g.difference(unary_union(holes))


# ------------------------------------------------------------------ drum geometry (drum centre = 0, 0)
R_NUM_IN, R_NUM_OUT = 68.0, 102.0     # maple numeral ring
R_ACR = 99.5                          # acrylic face
R_BEZ_IN, R_DRUM = 100.0, 110.0       # walnut bezel / drum outer radius
R_SPACER_IN = 97.0                    # spacer rings (acrylic rests on the 2.5 mm lip)
R_LUG, LUG_W = 120.0, 22.0            # screw lugs at 12/3/6/9
R_SCREW = 114.0
R_COVER = 41.0                        # walnut movement cover (hides the 56 mm square movement)
Z_CENTRE = 40                         # centre gear teeth (pitch r 40)
MOVE = 56.0                           # movement body 56 x 56 x 16 mm
MOVE_D = 16.0

# fixed decorative gears: (name, teeth, layer, angle deg, spokes, material)
#   layer "M" = maple 6.4 mm gears on a walnut spacer, with a walnut pinion in front
#   layer "R" = walnut 3.2 mm gears straight on the bridge, with a maple hub cap
GEARS = [
    ("gear_a", 24, "M", 155.0, 5, "maple_6"),
    ("gear_b", 20, "M", 340.0, 5, "maple_6"),
    ("gear_c", 16, "M", 80.0, 4, "maple_6"),
    ("gear_f", 18, "M", 268.0, 4, "maple_6"),
    ("gear_d", 22, "R", 30.0, 5, "walnut_3"),
    ("gear_e", 26, "R", 195.0, 6, "walnut_3"),
]
PINION_Z = 12


def gear_pos(z, ang):
    d = pitch_r(Z_CENTRE) + pitch_r(z) + 0.25      # meshes with the centre gear in projection
    return d * math.cos(math.radians(ang)), d * math.sin(math.radians(ang))


def lugs(r_from):
    out = []
    for a in (0, 90, 180, 270):
        b = box(r_from, -LUG_W / 2, R_LUG, LUG_W / 2)
        out.append(affinity.rotate(b, a, origin=(0, 0)))
    return unary_union(out).buffer(2.0, quad_segs=6).buffer(-2.0, quad_segs=6)


SCREWS = [(R_SCREW * math.cos(math.radians(a)), R_SCREW * math.sin(math.radians(a))) for a in (0, 90, 180, 270)]


def screw_holes(cx=0.0, cy=0.0):
    return unary_union([Point(x + cx, y + cy).buffer(SCREW_HOLE / 2, quad_segs=16) for x, y in SCREWS])


def drum_ring(r_in, r_out=R_DRUM):
    outer = unary_union([Point(0, 0).buffer(r_out, quad_segs=96), lugs(r_out - 6)])
    return outer.difference(Point(0, 0).buffer(r_in, quad_segs=96)).difference(screw_holes())


ROMAN = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]


def numeral_ring():
    shape = unary_union([Point(0, 0).buffer(R_NUM_OUT, quad_segs=96), lugs(R_NUM_OUT - 6)])
    shape = shape.difference(Point(0, 0).buffer(R_NUM_IN, quad_segs=96)).difference(screw_holes())
    rc = (R_NUM_IN + R_NUM_OUT) / 2
    eng = []
    for k, s in enumerate(ROMAN):
        a = math.radians(90 - 30 * k)
        g = G.text(s, "serif_bold", 10.5, 0, 0, "center", 0.3)
        g = G.fit_block_center(g, 0, 0)
        # the wide numerals near 3/9 o'clock lie across the ring: keep them inside it
        w = g.bounds[2] - g.bounds[0]
        lim = 21.0 + 8.0 * abs(math.sin(a))
        if w > lim:
            g = affinity.scale(g, lim / w, lim / w, origin=(0, 0))
        eng.append(affinity.translate(g, rc * math.cos(a), rc * math.sin(a)))
    # thin engraved rules just inside both edges, and minute dots between the numerals
    eng.append(G.ring(Point(0, 0).buffer(R_NUM_OUT - 2.5, quad_segs=96), Point(0, 0).buffer(R_NUM_OUT - 3.2, quad_segs=96)))
    eng.append(G.ring(Point(0, 0).buffer(R_NUM_IN + 3.2, quad_segs=96), Point(0, 0).buffer(R_NUM_IN + 2.5, quad_segs=96)))
    for m in range(60):
        if m % 5 == 0:
            continue
        a = math.radians(90 - 6 * m)
        eng.append(Point((R_NUM_OUT - 6.0) * math.cos(a), (R_NUM_OUT - 6.0) * math.sin(a)).buffer(0.75, quad_segs=8))
    eng = unary_union(eng)
    assert eng.within(shape.buffer(-0.5)), "numeral engraving too close to the ring edge"
    return shape, eng


# ------------------------------------------------------------------ frame (local: x centred, y up from base top)
ZC = 125.0          # drum centre height above the base top
FW = 136.0          # frame half-width


def frame_outline():
    disc = Point(0, ZC).buffer(104.0, quad_segs=96)
    top_lug = box(-LUG_W / 2, ZC + 96, LUG_W / 2, ZC + R_LUG).buffer(2.0, quad_segs=6).buffer(-2.0, quad_segs=6)
    bar = box(-FW, 0, FW, 22)
    pillars = []
    for s in (1, -1):
        pts = [(80, 0), (FW, 0), (FW, 10)]
        for k in range(1, 21):                     # concave outer edge sweeping in to the block
            t = k / 20
            x = 126 + (FW - 126) * (1 - t) ** 2.2
            pts.append((x, 10 + (ZC - 18 - 10) * t))
        pts += [(130, ZC - 18), (130, ZC + 18), (98, ZC + 18), (98, ZC - 18), (80, 24)]
        p = Polygon(pts).buffer(2.0, quad_segs=6).buffer(-2.0, quad_segs=6)
        pillars.append(p if s > 0 else affinity.scale(p, -1, 1, origin=(0, 0)))
    return unary_union([disc, top_lug, bar] + pillars).buffer(1.5, quad_segs=6).buffer(-1.5, quad_segs=6)


FRAME_TABS = [(-120, -96), (-70, -40), (40, 70), (96, 120)]
GUSSET_X = 113.0           # inner face of the right gusset (left gusset mirrored)
GUSSET_SLOT_Z = (26.0, 56.0)
GUSSET_D, GUSSET_H = 46.0, 78.0
GUSSET_TAB = (12.0, 32.0)


def pillar_windows(outline):
    feats = []
    for s in (1, -1):
        tri = Polygon([(104, 30), (124, 30), (116, 74)])
        slot = box(106, 84, 114, 100).buffer(4, quad_segs=8)
        for f in (tri.buffer(3, quad_segs=6).buffer(-3, quad_segs=6), slot):
            feats.append(f if s > 0 else affinity.scale(f, -1, 1, origin=(0, 0)))
    safe = outline.buffer(-4.0)
    keep = [f for f in feats if f.within(safe)]
    assert len(keep) == len(feats), "a pillar window is too close to the frame edge"
    return unary_union(keep)


# ------------------------------------------------------------------ product
@product
def gear_clock():
    Z0 = 6 * T6                       # base height (bottom + 4 rings + top)
    ZD = Z0 + ZC                      # world height of the drum centre
    parts, comps = [], []

    # world y (front = -y). Every part: pose y = its back face, it extends T toward -y.
    Y_FR_REAR = 0.0                   # frame rear walnut  [-6.4, 0]
    Y_FR_FRONT = -T6                  # frame front maple  [-12.8, -6.4]
    Y_BRIDGE = -2 * T6                # gear bridge walnut3 [-16.0, -12.8]
    Y_R = Y_BRIDGE - T3               # R-layer gears      [-19.2, -16.0]
    Y_RCAP = Y_R - T3                 # R hub caps         [-22.4, -19.2]
    Y_MSP = Y_R                       # M spacers walnut6  [-22.4, -16.0]
    Y_M = Y_MSP - T6                  # M gears maple6     [-28.8, -22.4]
    Y_PIN = Y_M - T6                  # pinions walnut3    [-32.0, -28.8]
    Y_COVER = Y_M - T6                # cover walnut3      [-32.0, -28.8]
    Y_CG = Y_COVER - T3               # centre gear maple3 [-35.2, -32.0]
    Y_RING = [Y_BRIDGE, Y_BRIDGE - T6, Y_BRIDGE - 2 * T6]   # spacer rings [-22.4,-16] [-28.8,-22.4] [-35.2,-28.8]
    Y_ACR = Y_CG - T3                 # acrylic (3.0)      [-38.2, -35.2]
    Y_BEZ = Y_ACR                     # bezel walnut3      [-38.4, -35.2]
    Y_NUM = Y_BEZ - T3                # numeral ring       [-41.6, -38.4]
    Y_HUB = Y_ACR - TA                # hub ring walnut3   [-41.4, -38.2]
    Y_FRONT = Y_NUM - T3              # -41.6

    # ---------------- frame (two layers glued) with tabs into the base top
    fo = frame_outline()
    tabs = unary_union([box(a, -T6, b, 0.5) for a, b in FRAME_TABS])
    window = Point(0, ZC).buffer(70.0, quad_segs=64)
    fholes = unary_union([window, screw_holes(0, ZC)])
    frame_full = unary_union([fo, tabs])
    g_slots = unary_union([box(x0 - SC / 2, GUSSET_SLOT_Z[0], x0 + T6 + SC / 2, GUSSET_SLOT_Z[1])
                           for x0 in (GUSSET_X, -GUSSET_X - T6)])
    parts.append(Part("frame_rear", "walnut_6", frame_full.difference(unary_union([fholes, g_slots])),
                      poses=[upright(0, Y_FR_REAR, Z0)],
                      note="Back layer. Glue the maple frame front onto it, outlines and tabs flush"))
    parts.append(Part("frame_front", "maple_6", frame_full.difference(unary_union([fholes, pillar_windows(fo)])),
                      poses=[upright(0, Y_FR_FRONT, Z0)],
                      note="Pillar windows show the walnut rear layer"))

    # ---------------- gussets behind the pillars
    gpts = [(0, 0), (GUSSET_D, 0)]
    for k in range(1, 17):
        t = k / 16
        gpts.append((10 + (GUSSET_D - 10) * (1 - t) ** 1.8, GUSSET_H * t))
    gpts.append((0, GUSSET_H))
    gus = Polygon(gpts).buffer(3, quad_segs=6).buffer(-3, quad_segs=6)
    gus = unary_union([gus, box(-T6, GUSSET_SLOT_Z[0], 0.5, GUSSET_SLOT_Z[1]),
                       box(GUSSET_TAB[0], -T6, GUSSET_TAB[1], 0.5)])
    parts.append(Part("gusset", "walnut_6", gus,
                      poses=[Pose((GUSSET_X, Y_FR_REAR, Z0), (90, 0, 90)),
                             Pose((-GUSSET_X - T6, Y_FR_REAR, Z0), (90, 0, 90))],
                      note="Two identical braces: tab into the frame rear slot and the base top"))

    # ---------------- gear bridge: outer ring + inner ring + struts under every gear pin
    posd = {n: gear_pos(z, a) for n, z, _, a, _, _ in GEARS}
    struts = []
    for n, z, lay, a, _, _ in GEARS:
        struts.append(affinity.rotate(box(48, -4.5, 90, 4.5), a, origin=(0, 0)))
        struts.append(Point(*posd[n]).buffer(7.0, quad_segs=24))
    for a in (0, 180):
        struts.append(affinity.rotate(box(48, -4.0, 90, 4.0), a, origin=(0, 0)))
    bridge = unary_union([drum_ring(85.0), Point(0, 0).buffer(54.0, quad_segs=96)] + struts)
    bridge = bridge.buffer(2.0, quad_segs=6).buffer(-2.0, quad_segs=6)
    bridge = bridge.difference(Point(0, 0).buffer(45.0, quad_segs=96)).difference(screw_holes())
    bridge = bridge.difference(unary_union([Point(*posd[n]).buffer(PIN_PRESS / 2, quad_segs=16) for n in posd]))
    parts.append(Part("gear_bridge", "walnut_3", bridge, poses=[upright(0, Y_BRIDGE, ZD)],
                      note="Gear pins press into the small holes; the 90 mm centre opening gives battery access"))

    # ---------------- spacer rings (walnut, maple, walnut)
    sp = drum_ring(R_SPACER_IN)
    parts.append(Part("spacer_ring_walnut", "walnut_6", sp,
                      poses=[upright(0, Y_RING[0], ZD), upright(0, Y_RING[2], ZD)],
                      note="Two identical; the front one carries the acrylic on its inner lip"))
    parts.append(Part("spacer_ring_maple", "maple_6", sp, poses=[upright(0, Y_RING[1], ZD)]))

    # ---------------- decorative gears + spacers + pinions + caps + pins
    rng_sp = Point(0, 0).buffer(9.0, quad_segs=24).difference(Point(0, 0).buffer(PIN_PRESS / 2, quad_segs=16))
    cap = Point(0, 0).buffer(6.5, quad_segs=24).difference(Point(0, 0).buffer(PIN_PRESS / 2, quad_segs=16))
    pin_sp, pin_cap, pin_pin = [], [], []
    for n, z, lay, a, spokes, mat in GEARS:
        x, y = posd[n]
        # rotate each gear so a tooth points at the centre gear's tooth space (looks meshed)
        rot = a + 180.0 + 180.0 / z
        shp = affinity.rotate(gear_shape(z, spokes=spokes, hub_r=7.5 if z < 20 else 8.5), rot, origin=(0, 0))
        yb = Y_M if lay == "M" else Y_R
        parts.append(Part(n, mat, shp, poses=[upright(x, yb, ZD + y)],
                          note=f"{z} teeth, module {GEAR_M}; fixed on a 1/8 in brass pin"))
        if lay == "M":
            pin_sp.append(upright(x, Y_MSP, ZD + y))
            pin_pin.append(upright(x, Y_PIN, ZD + y))
            comps.append(Component(f"pin_{n}_3-4in", "cyl", (1.5875, 19.05), "brass",
                                   [Pose((x, Y_BRIDGE, ZD + y), (90, 0, 0))]))
        else:
            pin_cap.append(upright(x, Y_RCAP, ZD + y))
            comps.append(Component(f"pin_{n}_3-8in", "cyl", (1.5875, 9.5), "brass",
                                   [Pose((x, Y_BRIDGE, ZD + y), (90, 0, 0))]))
    parts.append(Part("gear_spacer", "walnut_6", rng_sp, poses=pin_sp,
                      note="Sits between the bridge and each maple gear"))
    parts.append(Part("pinion", "walnut_3", gear_shape(PINION_Z), poses=pin_pin,
                      note=f"{PINION_Z}-tooth pinion glued on the front of each maple gear"))
    parts.append(Part("hub_cap", "maple_3", cap, poses=pin_cap, note="Caps the pin on each walnut gear"))

    # ---------------- centre gear (maple, spoked) + walnut movement cover, both on the movement shaft
    shaft = Point(0, 0).buffer(SHAFT_HOLE / 2, quad_segs=24)
    cg = gear_profile(Z_CENTRE).difference(unary_union([shaft, spoke_windows(14.0, pitch_r(Z_CENTRE) - 2.5 - 4.5, 6, 5.0, 90)]))
    parts.append(Part("centre_gear", "maple_3", cg, poses=[upright(0, Y_CG, ZD)],
                      note="On the movement shaft directly behind the acrylic"))
    cover = Point(0, 0).buffer(R_COVER, quad_segs=96).difference(shaft)
    parts.append(Part("movement_cover", "walnut_3", cover, poses=[upright(0, Y_COVER, ZD)],
                      note="Hides the movement; shows through the centre-gear windows"))

    # ---------------- acrylic face, bezel, numeral ring, hub ring
    acr = Point(0, 0).buffer(R_ACR, quad_segs=128).difference(shaft)
    parts.append(Part("acrylic_face", "acrylic_clear_3", acr, poses=[upright(0, Y_ACR, ZD)],
                      note="Clear cast acrylic; peel both films before assembly"))
    parts.append(Part("bezel_ring", "walnut_3", drum_ring(R_BEZ_IN), poses=[upright(0, Y_BEZ, ZD)],
                      note="Surrounds the acrylic edge"))
    nr, ne = numeral_ring()
    parts.append(Part("numeral_ring", "maple_3", nr, engrave=ne, poses=[upright(0, Y_NUM, ZD)],
                      note="Roman numerals engraved on the front face"))
    hub = Point(0, 0).buffer(20.0, quad_segs=64).difference(Point(0, 0).buffer(7.5, quad_segs=32))
    parts.append(Part("hub_ring", "walnut_3", hub, poses=[upright(0, Y_HUB, ZD)],
                      note="Glued centred on the acrylic front, round the movement nut"))

    # ---------------- base: bottom, 4 hollow rings, maple top with slots, engraved name plate
    BW, BD = 292.0, 114.0
    BY0 = -62.0                                   # base front edge (y)
    bcy = BY0 + BD / 2
    bottom = G.rrect(BW, BD, 5, -BW / 2, BY0)
    ringb = bottom.difference(G.rrect(BW - 44, BD - 44, 4, -BW / 2 + 22, BY0 + 22))
    topb = G.rrect(BW - 8, BD - 8, 4, -BW / 2 + 4, BY0 + 4)
    sl = [box(a - SC / 2, -2 * T6 - SC / 2, b + SC / 2, SC / 2) for a, b in FRAME_TABS]
    for x0 in (GUSSET_X, -GUSSET_X - T6):
        sl.append(box(x0 - SC / 2, GUSSET_TAB[0] - SC / 2, x0 + T6 + SC / 2, GUSSET_TAB[1] + SC / 2))
    topb = topb.difference(unary_union(sl))
    parts.append(Part("base_bottom", "walnut_6", bottom, poses=[flat(0, 0, 0)]))
    parts.append(Part("base_ring", "walnut_6", ringb, poses=[flat(0, 0, T6 * k) for k in range(1, 5)],
                      note="Four identical hollow layers; small parts nest in the cut-out centres"))
    parts.append(Part("base_top", "maple_6", topb, poses=[flat(0, 0, 5 * T6)],
                      note="Slots take the frame and gusset tabs"))
    PW, PH = 250.0, 19.0
    peng = unary_union([
        G.border_line(PW, PH, 1.6, 0.6, r=1.0),
        G.text(ENGRAVE_TEXT, "serif_bold", 8.0, PW / 2, PH / 2 - 4.0, "center", 0.6, max_w=PW - 16),
    ])
    parts.append(Part("name_plate", "maple_3", G.rrect(PW, PH, 1.5), engrave=peng,
                      poses=[upright(-PW / 2, BY0, T6 + (4 * T6 - PH) / 2)],
                      note="Glue centred on the front of the base rings"))

    # ---------------- bought-in hardware (3D)
    comps.append(Component("quartz_movement_56x56x16", "box", (MOVE, MOVE_D, MOVE), "black_metal",
                           [Pose((-MOVE / 2, Y_COVER, ZD - MOVE / 2))]))   # body [-28.8, -12.8]
    comps.append(Component("movement_bushing", "cyl", (3.9, 11.6), "brass",
                           [Pose((0, Y_COVER, ZD), (90, 0, 0))]))
    comps.append(Component("hex_nut", "cyl", (5.5, 1.8), "brass", [Pose((0, Y_ACR - TA, ZD), (90, 0, 0))]))
    # hands at 10:08:40 (hour, minute, second), brass
    def hand(name, length, tail, w, ang, yb, thick=0.6):
        th = math.radians(-ang)
        dx, dz = math.cos(th), -math.sin(th)          # hand direction in x/z
        nx, nz = math.sin(th), math.cos(th)           # width direction
        loc = (-tail * dx - w / 2 * nx, yb - thick, ZD - tail * dz - w / 2 * nz)
        return Component(name, "box", (length + tail, thick, w), "brass", [Pose(loc, (0, -ang, 0))])
    hr, mn, sec = 10 + 8.67 / 60, 8.67, 40
    comps.append(hand("hour_hand", 64.0, 12.0, 5.0, 90 - hr * 30, Y_HUB - 3.0))
    comps.append(hand("minute_hand", 89.0, 14.0, 3.6, 90 - mn * 6, Y_HUB - 3.8))
    comps.append(hand("second_hand", 92.0, 22.0, 1.3, 90 - sec * 6, Y_HUB - 4.6, 0.4))
    comps.append(Component("hand_nut", "cyl", (3.6, 3.2), "brass", [Pose((0, Y_HUB - 5.0, ZD), (90, 0, 0))]))
    # screws (front dome heads) + acorn nuts (back)
    for k, (sx, sz) in enumerate(SCREWS):
        comps.append(Component(f"screw_head_{k + 1}", "cyl", (4.0, 2.8), "brass",
                               [Pose((sx, Y_FRONT, ZD + sz), (90, 0, 0))]))
        comps.append(Component(f"acorn_nut_{k + 1}", "cyl", (3.6, 5.0), "brass",
                               [Pose((sx, Y_FR_REAR + 5.0, ZD + sz), (90, 0, 0))]))

    total_h = Z0 + ZC + R_LUG
    summary = (f"Visible-gear skeleton desk clock trophy, {BW:.0f} mm wide x {BD:.0f} mm deep x {total_h:.0f} mm tall "
               f"({BW / 25.4:.1f} x {BD / 25.4:.1f} x {total_h / 25.4:.1f} in). A 220 mm layered walnut/maple clock drum "
               "with a clear acrylic face, an engraved maple roman-numeral ring and eleven fixed wooden gears and pinions inside, "
               "on a lyre-shaped maple/walnut frame and a laminated walnut base engraved "
               f"\"{ENGRAVE_TEXT}\". Runs on a standard AA quartz shaft movement with brass hands.")

    hardware = [
        "1 x quartz clock SHAFT movement, mini size 56 x 56 x 16 mm, AA battery, LONG shaft for a dial up to "
        "1/2 in (12.7 mm) thick (our stack is 9.4 mm: acrylic 3.0 + centre gear 3.2 + cover 3.2; use the "
        "supplied spacer washer), 5/16 in (8 mm) threaded bushing with brass hex nut; hole cut 8.4 mm. "
        "Catalog examples: Takane/Klockit 'mini quartz movement, 1/2 in max dial thickness', or the "
        "clockparts.com / Walnut Hollow long-shaft equivalents (about $6-9). Quiet 'sweep' version preferred",
        "1 x set of brass (gold) clock hands to suit that movement: hour about 2-1/2 in (64 mm), minute "
        "about 3-1/2 in (89 mm), second hand about 3-5/8 in (92 mm, optional). Spade or serpentine style",
        "1 x AA battery",
        "4 x M4 x 45 mm brass slotted round (dome) head machine screw (DIN 86 type) + 4 x M4 brass acorn "
        "(dome) nut",
        "4 x brass dowel pin 1/8 in x 3/4 in (maple gears) + 2 x brass dowel pin 1/8 in x 3/8 in (walnut gears)",
        "Wood glue (Titebond II) for the frame, base and gear stacks; a few drops of clear glue that bonds "
        "acrylic (e.g. E6000 or 5-minute epoxy) for the hub ring",
    ]
    assembly = [
        "Base: glue the four hollow walnut base rings onto the base bottom, edges flush; glue the maple base "
        "top on (inset 4 mm all round, slots toward the back). Glue the engraved name plate centred on the "
        "front of the rings. Clamp 1 hour.",
        "Frame: glue the maple frame front onto the walnut frame rear so the outlines, the tabs and the four "
        "screw holes line up (push two M4 screws through as guides). Clamp flat 1 hour.",
        "Push the two gussets into the slots in the back of the frame, then plug the frame tabs and the "
        "gusset tabs into the base top. Check the frame stands square, then glue the joints.",
        "Gear stacks: press a 3/4 in brass pin into each of the four maple gears (it should stick out "
        "3.2 mm at the front). Glue a walnut pinion on the front of each, threaded on the pin. Press a "
        "3/8 in pin through each walnut gear and its maple hub cap.",
        "Lay the walnut gear bridge flat. Press each gear stack's pin into its small hole in the bridge: "
        "the walnut gears sit straight on the bridge; the maple gears sit on a walnut gear spacer. Line "
        "the teeth up as in the picture (the gears are fixed and only look meshed).",
        "Movement: peel the acrylic films. Put the walnut cover disc, then the maple centre gear on the "
        "movement's threaded shaft (battery side toward you is the BACK), then the acrylic face. Fit the "
        "brass nut on the front and tighten with the movement square (12 o'clock up). Glue the walnut hub "
        "ring centred round the nut with a few drops of clear glue.",
        "Drum stack on the frame front, from the back: gear bridge (gears facing you), walnut spacer, maple "
        "spacer, walnut spacer, then the acrylic + movement unit dropped into the front spacer's lip "
        "(movement body goes into the bridge opening), walnut bezel ring round it, maple numeral ring on top "
        "with XII at the top lug.",
        "Push the four brass screws through the lugs at 12, 3, 6 and 9 and the frame, and fit the acorn nuts "
        "at the back. Tighten evenly, finger tight plus a quarter turn.",
        "Press on the hour hand, then the minute hand, both pointing at XII, then the second hand. Fit the AA "
        "battery from the back (through the frame window) and set the time with the wheel on the movement.",
    ]
    process = (
        "Price $229 is a guess (about 8 hardwood/acrylic sheets of 12 x 20 in, ~45 laser parts and ~$15 of "
        "hardware); confirm against cost_model.xlsx and a Pololu quote. Every part fits a 305 x 508 mm "
        "(12 x 20 in) sheet: the largest are the frame layers (272 x 245 mm) and the base layers "
        "(292 x 114 mm). Estimated sheets: walnut 6 mm x3 (frame rear + 2 base layers; 3 base layers + "
        "gussets + gear spacers; 2 spacer rings), maple 6 mm x2 (frame front + maple spacer ring; base top "
        "+ 4 maple gears), walnut 3 mm x1 (bridge + bezel, with gears, pinions, cover and hub in their "
        "centres), maple 3 mm x1 (numeral ring, name plate, centre gear, hub caps), clear acrylic 3 mm x1 "
        "(199 mm face, a part sheet). Gears are module 2 involutes with a 20 deg pressure angle; they are "
        "fixed, so backlash does not matter, but each is placed at the meshing centre distance to the "
        "centre gear so the teeth look engaged. Press fits: 1/8 in pins in 3.05 mm holes - TEST CUT a "
        "3.0/3.05/3.1 mm strip in walnut and maple first. The movement hole (8.4 mm) and dial stack "
        "(9.4 mm) must be checked against the exact movement SKU bought; if the bushing is M7 or 3/8 in, "
        "change SHAFT_HOLE in kit_gear_clock.py and re-run. Engraving is on the top (front) face of the "
        "numeral ring and name plate only, so nothing needs mirroring. No finish needed: all parts come "
        "off the laser finished (optional: customer wipes on Danish oil before gluing, never on the "
        "acrylic)."
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut + engrave all sheets, leave parts tabbed in the sheets, leave film on the acrylic, pack the "
        "boards + printed assembly sheet/QR | Fabricator (e.g. Pololu) | Personalization is only the name "
        "plate (one SVG per order) |\n"
        "| Quartz movement + brass hands + AA battery | Hardware supplier (e.g. Klockit or clockparts.com) "
        "| Order as one kit SKU (movement + matching hands) so they always fit; drop-ship to the "
        "fabricator or the customer |\n"
        "| M4 brass screws + acorn nuts, 1/8 in brass dowel pins, glue sachets | Hardware supplier (e.g. "
        "McMaster-Carr / Bolt Depot) | Pre-counted bag; the fabricator stocks bags or the supplier "
        "ships them |\n"
        "| Assembly (about 60 min + glue time) | Customer | Video via QR |\n"
        "| Order intake: put the service years and name on the plate and send the SVG | Andrew | Remove it "
        "with a web form that fills the plate text and emails the file to the fabricator |\n"
        "| Combining the movement/hardware with the boards | Andrew (only if the fabricator will not stock "
        "hardware) | Ask Pololu to stock movement kits + bags, or ship hardware separately from the "
        "supplier |\n"
        "| First article: test cut + check the movement fit and dial stack | Andrew, once | Then never "
        "again for this design |\n"
    )
    return Product(
        "gear-clock", "Visible-Gear Skeleton Clock Trophy", 229, "award", summary,
        parts, components=comps, hardware=hardware, assembly=assembly,
        sample_text=ENGRAVE_TEXT,
        personalization="Name plate text (years of service, name; up to ~34 characters)",
        camera="front_3q", stand="table", priority=1, process_notes=process,
    )


def self_test():
    """Check the fixed gears do not collide with each other, the movement, the rings or the pins."""
    movebox = box(-MOVE / 2, -MOVE / 2, MOVE / 2, MOVE / 2)
    blanks = {}
    for n, z, lay, a, _, _ in GEARS:
        x, y = gear_pos(z, a)
        blanks[n] = (lay, Point(x, y).buffer(pitch_r(z) + GEAR_M), (x, y), z)
    for n, (lay, b, c, z) in blanks.items():
        print(f"{n}: layer {lay} centre ({c[0]:6.1f},{c[1]:6.1f}) gap to movement {b.distance(movebox):5.2f} "
              f"reach {math.hypot(*c) + pitch_r(z) + GEAR_M:5.1f} (spacer ring {R_SPACER_IN}) "
              f"pinion inner {math.hypot(*c) - pitch_r(PINION_Z) - GEAR_M:5.1f} (cover {R_COVER})")
    names = list(blanks)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = blanks[names[i]], blanks[names[j]]
            if a[0] == b[0]:
                print(f"  same layer {names[i]}-{names[j]} gap {a[1].distance(b[1]):5.1f}")
            else:
                # spacer (r 9) or cap (r 6.5) of one vs the gear of the other
                print(f"  cross {names[i]}-{names[j]} centre gap {Point(a[2]).distance(b[1]):5.1f} / "
                      f"{Point(b[2]).distance(a[1]):5.1f}")


if __name__ == "__main__":
    self_test()
