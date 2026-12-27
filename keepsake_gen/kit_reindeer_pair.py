"""Advanced flat-pack kit: a pair of slot-together walnut reindeer (about 12 in and 9 in tall).

Concept: 09_Ideabook/concepts/round8/73-reindeer.png (round8/PROMPT.md concept #73).

How each reindeer goes together (no glue in the frame, it packs flat again after the season)
-----------------------------------------------------------------------------------------
* body: a glued 3-layer side profile (torso, neck, head, ear, tail): two walnut 3.2 mm faces on a
  birch 3 mm core that is 1.6 mm larger all round, so a light edge line runs round the dark body
  (FIX 2026-10-29, the concept's maple edge line). Two slots from the BELLY up take the leg yokes;
  one slot from the HEAD TOP down takes the antler bar.
* leg yokes (2, identical): walnut cross pieces (YZ plane). Centre slot from the TOP takes the
  body; two slots from the BOTTOM take the legs, so the legs stand +-LEG_Y either side of the body.
* legs (2 front + 2 rear): walnut side profiles (shoulder / haunch + leg + hoof), slotted from the
  TOP. They hang on the yoke ends and overlap the body side like the layered legs in the concept.
* antler bar: small walnut cross piece on the head (slot from the bottom over the head slot),
  with two slots from the top that hold the two antlers either side of the head.
* antlers (2): each a glued pair of layers - a full walnut 3.2 back layer and a birch 3 front
  layer inset 2.6 mm, so a dark edge frames the light antler (the concept's double antler).
* larger reindeer only: birch collar bands on both sides of the neck, held by two 1/8 x 5/8 in
  brass pins (the "rivets"), and a gold mirror acrylic tag engraved TAG_TEXT on a 10 mm brass
  jump ring through the collar lug.

The small reindeer is the same design scaled by SMALL_SCALE (slot widths stay at the sheet
thickness + 0.15 mm, the antler bar spacing has a floor so its webs stay >= 2 mm).

World: x = the reindeer faces +X, -Y faces the camera, z up, table at z = 0. Side profiles are
drawn directly in world (x, z); cross pieces in world (y, z).
"""
import math

from shapely import affinity
from shapely.geometry import LineString, MultiPoint, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# ------------------------------------------------------------------ parameters
TAG_TEXT = "EST. 2026"            # exact text from round8/PROMPT.md #73 (parameter of the product)
SMALL_SCALE = 0.75                # 12 in -> 9 in
SMALL_OFFSET = (205.0, 55.0)      # where the small reindeer stands relative to the large one (x, y)

# FIX 2026-10-29 (audit 2 #72): no maple (Pololu has none; Ponoko birch instead). The body is now a
# 3-layer sandwich: two walnut 3.2 faces on a birch 3 core that stands 1.6 mm proud all round = the
# concept's light edge line. Antlers: dark walnut back layer + light birch front layer inset 2.6 mm.
W6, W3, B3, GOLD = "walnut_6", "walnut_3", "birch_3", "acrylic_gold_3"
M3 = B3                           # collar band stock (was maple)
tW, tM, tG = T(W6), T(M3), T(GOLD)
tF, tB = T(W3), T(B3)
BODY_T = 2 * tF + tB              # 9.4 mm body sandwich
CORE_PROUD = 1.6                  # birch core edge line beyond the walnut faces
ANT_T = tF + tB                   # 6.2 mm antler stem (walnut back + birch front)
SLOT = tW + SLOT_CLEARANCE        # 6.55 for every walnut 6.4 cross-lap (yokes, legs)
BSLOT = BODY_T + SLOT_CLEARANCE   # body sandwich slot in the yokes and the antler bar
ASLOT = ANT_T + SLOT_CLEARANCE    # antler stem slot in the antler bar

# ------------------------------------------------------------------ design dims (large, s = 1)
ZB = 95.0                         # belly line
XF, XR = 30.0, -48.0              # front / rear yoke x
LEG_Y = 30.0                      # legs stand at y = +-LEG_Y
YOKE_Z0, YOKE_Z1 = ZB - 18.0, ZB + 24.0
BODY_LAP = ZB + 12.0              # body slot from the belly up to here; yoke slot from top down to here
LEG_LAP = ZB + 3.0                # leg slot from the top down to here; yoke slot from bottom up to here
YOKE_EXT = 9.0                    # yoke reaches this far past the legs
XA = 66.0                         # antler bar x (on the flat of the head top)
HEAD_TOP = 215.0
ANT_BAR_Z0, ANT_BAR_Z1 = HEAD_TOP - 14.0, HEAD_TOP + 10.0
HEAD_LAP = HEAD_TOP - 7.0         # head slot from the top down to here
ANT_LAP = HEAD_TOP - 2.0          # antler bar slots from the top down to here
ANT_Y = 12.0                      # antlers at y = +-ANT_Y (floor ANT_Y_MIN when scaled)
ANT_Y_MIN = 11.0
ANT_SCALE = 0.90                  # antler drawing -> mm

# collar / tag (large reindeer only)
PIN_D, PIN_HOLE, PIN_L = 3.175, 3.05, 15.875        # 1/8 x 5/8 in brass pin, press fit (sandwich + 2 bands)
RING_R, RING_WIRE = 4.4, 0.6                         # 10 mm brass jump ring (centre radius, wire radius)
TAG_R, TAG_HOLE_R, TAG_HOLE_DROP = 14.0, 1.4, 3.6    # tag disc, hanging hole and its distance below the top edge
COLLAR_A, COLLAR_B = (28.0, 176.0), (68.0, 158.0)   # band centreline across the neck (back -> front)
COLLAR_W = 13.0
LUG_REACH = 8.0                                      # lug hole beyond the neck front edge


# ------------------------------------------------------------------ helpers
def chaikin(pts, n=3):
    """Corner-cutting smoothing of a closed polygon given as a point list."""
    for _ in range(n):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = out
    return Polygon(pts).buffer(0)


def stroke(pts, w0, w1, res=16):
    """Tapered stroke along a polyline: width w0 at the start, w1 at the end (round ends)."""
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.dist(a, b))
    circ = [G.circle(x, y, (w0 + (w1 - w0) * l / L[-1]) / 2, res) for (x, y), l in zip(pts, L)]
    return unary_union([MultiPoint(list(a.exterior.coords) + list(b.exterior.coords)).convex_hull
                        for a, b in zip(circ, circ[1:])])


def smooth(g, r):
    """Round convex tips and fill tight notches."""
    g = g.buffer(r, join_style="round").buffer(-r, join_style="round")
    return g.buffer(-r * 0.5, join_style="round").buffer(r * 0.5, join_style="round")


def vslot(x, z0, z1, w=SLOT):
    return box(x - w / 2, z0, x + w / 2, z1)


def sc(g, s):
    return affinity.scale(g, s, s, origin=(0, 0))


# ------------------------------------------------------------------ outlines (s = 1, world x/z)
BODY_CTRL = [
    (-66, 104), (-56, 95), (36, 95), (52, 102), (60, 118), (62, 135), (64, 160), (68, 182),
    (84, 190), (100, 192), (110, 193), (117, 198), (113, 206), (96, 210), (82, 215), (60, 215),
    (55, 214), (50, 220), (36, 231), (38, 222), (46, 210), (46, 204), (42, 190), (36, 170),
    (28, 155), (14, 150), (-40, 149), (-62, 147), (-72, 142), (-82, 153), (-89, 150), (-80, 134),
    (-78, 125), (-76, 110),
]


def body_outline():
    g = chaikin(BODY_CTRL, 3)
    # keep the belly and the head top flat where the slots are
    g = g.union(box(-50, ZB, 32, ZB + 8)).union(box(59, HEAD_TOP - 6, 75, HEAD_TOP))
    return g.difference(box(-200, -50, 200, ZB))


def leg_front():
    # FIX: a tapered shoulder blade flowing into the leg (was a round disc on a stick leg)
    thigh = stroke([(XF - 2, ZB + 34), (XF + 3, ZB + 12), (XF + 6, ZB - 14)], 30, 21)
    leg = stroke([(XF + 5, ZB), (XF + 6, 66), (XF + 2, 40), (XF + 3, 18), (XF + 4, 6)], 20, 12)
    hoof = G.rrect(19, 9, 2.5, XF - 4, 0)
    g = smooth(unary_union([thigh, leg, hoof]), 4)
    return g.intersection(box(-300, 0, 300, 300))


def leg_rear():
    # FIX: a full haunch tapering into the hock (was a round disc on a stick leg)
    haunch = unary_union([G.ellipse(XR - 6, ZB + 20, 22, 25, 64),
                          stroke([(XR - 10, ZB + 22), (XR - 4, ZB - 4), (XR - 3, 74)], 40, 23)])
    leg = stroke([(XR - 4, ZB), (XR - 3, 72), (XR - 13, 44), (XR - 9, 20), (XR - 7, 6)], 22, 12)
    hoof = G.rrect(19, 9, 2.5, XR - 15, 0)
    g = smooth(unary_union([haunch, leg, hoof]), 4)
    return g.intersection(box(-300, 0, 300, 300))


def top_at(shape, x, half=SLOT / 2):
    """Lowest of the outline tops at x - half and x + half."""
    zs = []
    for xx in (x - half, x + half):
        seg = shape.intersection(box(xx - 0.01, -1, xx + 0.01, 1000))
        zs.append(seg.bounds[3])
    return min(zs)


def antler_full():
    """One antler, local coords: stem centred on x = 0, stem bottom y = 0 (drawing units)."""
    beam = stroke([(0, 14), (-10, 28), (-28, 40), (-50, 50), (-72, 60), (-90, 74), (-98, 90), (-96, 104)],
                  15, 8)
    tines = [
        stroke([(-2, 24), (12, 32), (24, 40), (32, 50)], 11, 7.5),
        stroke([(-18, 35), (-10, 52), (-2, 68), (6, 78)], 11, 7.5),
        stroke([(-40, 47), (-36, 66), (-28, 84), (-20, 96)], 11, 7.5),
        stroke([(-64, 57), (-64, 76), (-58, 94), (-50, 104)], 10, 7.5),
    ]
    stem = box(-11, 0, 11, 22)
    g = smooth(unary_union([beam, stem] + tines), 3)
    return g


# ------------------------------------------------------------------ parts per reindeer
def reindeer(prefix, s, dx, dy, collar_text=None):
    """Parts + components for one reindeer at scale s, standing at (dx, dy)."""
    leg_y = LEG_Y * s
    ant_y = max(ANT_Y * s, ANT_Y_MIN)
    xf, xr, xa = XF * s, XR * s, XA * s
    zb, ylap_body, ylap_leg = ZB * s, BODY_LAP * s, LEG_LAP * s
    yz0, yz1 = YOKE_Z0 * s, YOKE_Z1 * s
    head_top, head_lap, ant_lap = HEAD_TOP * s, HEAD_LAP * s, ANT_LAP * s
    az0, az1 = ANT_BAR_Z0 * s, ANT_BAR_Z1 * s
    parts, comps = [], []

    # body
    body = sc(body_outline(), s)
    slots = unary_union([vslot(xf, zb - 5, ylap_body), vslot(xr, zb - 5, ylap_body),
                         vslot(xa, head_lap, head_top + 20)])
    core = body.buffer(CORE_PROUD, join_style="round").difference(slots)
    body = body.difference(slots)
    collar_holes = []
    if collar_text is not None:
        band, lug_hole, pins = collar_band(body)
        collar_holes = pins
        holes = unary_union([G.circle(x, z, PIN_HOLE / 2, 24) for x, z in pins])
        body, core = body.difference(holes), core.difference(holes)
    yb = dy + BODY_T / 2
    parts.append(Part(f"{prefix}_body_face", W3, body, poses=[upright(dx, yb, 0), upright(dx, yb - tF - tB, 0)],
                      note="Qty 2: the walnut faces of the body sandwich (body, head, neck). Glue one on each side "
                           "of the birch core, slots aligned."))
    parts.append(Part(f"{prefix}_body_core", B3, core, poses=[upright(dx, yb - tF, 0)],
                      note=f"Birch core of the body sandwich: {CORE_PROUD} mm larger all round, so a light edge "
                           f"line shows between the walnut faces. Two slots from the belly, one from the head top."))

    # legs
    for name, shape, x in (("leg_front", leg_front(), xf), ("leg_rear", leg_rear(), xr)):
        g = sc(shape, s).difference(vslot(x, ylap_leg, 400))
        parts.append(Part(f"{prefix}_{name}", W6, g,
                          poses=[upright(dx, dy - leg_y + tW / 2, 0), upright(dx, dy + leg_y + tW / 2, 0)],
                          note="Qty 2 (left + right, same file). Slot from the top drops over the end of a leg "
                               "yoke."))

    # leg yokes (YZ plane): local x = world y, local y = world z
    yw = leg_y + YOKE_EXT * s
    post_top = min(top_at(sc(leg_front(), s), xf), top_at(sc(leg_rear(), s), xr)) - 1.5 * s
    posts = [G.rrect(yw - (leg_y - 7 * s), post_top - yz0, 3 * s, sgn * (leg_y - 7 * s) - (yw - (leg_y - 7 * s)) * (sgn < 0), yz0)
             for sgn in (-1, 1)]
    yoke = unary_union([G.rrect(2 * yw, yz1 - yz0, 5 * s, -yw, yz0)] + posts)
    yoke = smooth(yoke, 2 * s)
    yoke = yoke.difference(unary_union([vslot(0, ylap_body, yz1 + 5, BSLOT),
                                        vslot(-leg_y, yz0 - 5, ylap_leg), vslot(leg_y, yz0 - 5, ylap_leg)]))
    parts.append(Part(f"{prefix}_leg_yoke", W6, yoke,
                      poses=[Pose((dx + x - tW / 2, dy, 0), (90, 0, 90)) for x in (xf, xr)],
                      note="Qty 2 (front + rear, identical). Centre slot from the top takes the body; the two "
                           "slots from the bottom take the legs."))

    # antler bar (YZ plane)
    aw = ant_y + 9 * s
    bar = G.rrect(2 * aw, az1 - az0, 3 * s, -aw, az0)
    bar = bar.difference(unary_union([vslot(0, az0 - 5, head_lap, BSLOT),
                                      vslot(-ant_y, ant_lap, az1 + 5, ASLOT), vslot(ant_y, ant_lap, az1 + 5, ASLOT)]))
    parts.append(Part(f"{prefix}_antler_bar", W6, bar, poses=[Pose((dx + xa - tW / 2, dy, 0), (90, 0, 90))],
                      note="Slot from the bottom drops onto the head slot; the antlers drop into the two top "
                           "slots."))

    # antlers: walnut back layer (full) + birch front layer inset 2.6 mm, so a dark edge frames the
    # light antler (the concept's double antler)
    a = sc(antler_full(), ANT_SCALE * s)
    a = affinity.translate(a, xa, az0)
    stem_zone = box(xa - 11 * ANT_SCALE * s, az0 - 1, xa + 11 * ANT_SCALE * s, az0 + 15 * ANT_SCALE * s)
    a_slot = vslot(xa, az0 - 5, ant_lap)
    full = a.difference(a_slot)
    inset = 2.6 * s
    front = unary_union([a.buffer(-inset, join_style="round"), a.intersection(stem_zone)])
    front = smooth(front, 2.5 * s).intersection(a).difference(a_slot)
    h = ANT_T / 2
    parts.append(Part(f"{prefix}_antler_back_layer", W3, full,
                      poses=[upright(dx, dy - ant_y + h, 0), upright(dx, dy + ant_y - h + tF, 0)],
                      note="Qty 2. Walnut inner layer of each antler (faces the other antler)."))
    parts.append(Part(f"{prefix}_antler_front_layer", B3, front,
                      poses=[upright(dx, dy - ant_y + h - tF, 0), upright(dx, dy + ant_y + h, 0)],
                      note="Qty 2. Glue on the outside of a back layer, stems and slots aligned: the smaller "
                           "outline leaves the layered step."))

    if collar_text is not None:
        parts.append(Part(f"{prefix}_collar_band", M3, band,
                          poses=[upright(dx, dy - BODY_T / 2, 0), upright(dx, dy + BODY_T / 2 + tM, 0)],
                          note="Qty 2, one each side of the neck, lug to the front. Two brass pins go through "
                               "band, neck and band."))
        tag, tag_eng, tag_pose_xy = collar_tag(lug_hole, collar_text)
        tx, tz = tag_pose_xy
        tag_y_back = -(BODY_T / 2 + 0.1)
        parts.append(Part(f"{prefix}_collar_tag", GOLD, tag, engrave=tag_eng,
                          poses=[upright(dx, dy + tag_y_back, 0)],
                          note=f"Gold mirror acrylic tag, engraved \"{collar_text}\" on its top face. Hangs on "
                               f"the brass jump ring through the near-side collar lug."))
        lx, lz = lug_hole
        ring_y = dy - BODY_T / 2 - tM / 2
        comps.append(Component(f"{prefix}_jump_ring", "torus", (RING_R, RING_WIRE), "brass",
                               [Pose((dx + lx, ring_y, lz - RING_R), (0, 90, 0))]))
        for x, z in collar_holes:
            comps.append(Component(f"{prefix}_collar_pin", "cyl", (PIN_D / 2, PIN_L), "brass",
                                   [Pose((dx + x, dy + PIN_L / 2, z), (90, 0, 0))]))
    return parts, comps


def collar_band(body):
    """Band across the neck (+1.2 mm proud of its edges) with a jump-ring lug at the front."""
    (x0, z0), (x1, z1) = COLLAR_A, COLLAR_B
    ang = math.atan2(z1 - z0, x1 - x0)
    ux, uz = math.cos(ang), math.sin(ang)
    far = 60
    strip = G.line_rect(x0 - ux * far, z0 - uz * far, x1 + ux * far, z1 + uz * far, COLLAR_W)
    neck_zone = box(0, 140, 100, 195)
    band = body.intersection(neck_zone).buffer(1.2).intersection(strip)
    band = max(G.polys(band), key=lambda p: p.area)
    # where the band centreline crosses the neck (back edge -> front edge)
    line = LineString([(x0 - ux * far, z0 - uz * far), (x1 + ux * far, z1 + uz * far)])
    seg = line.intersection(body.intersection(neck_zone))
    segs = [seg] if seg.geom_type == "LineString" else list(seg.geoms)
    seg = max(segs, key=lambda g: g.length)
    (ax, az), (bx, bz) = seg.coords[0], seg.coords[-1]
    if ax > bx:
        ax, az, bx, bz = bx, bz, ax, az
    hx, hz = bx + ux * LUG_REACH, bz + uz * LUG_REACH          # lug hole beyond the front edge
    lug = unary_union([G.circle(hx, hz, 4.6, 32),
                       G.line_rect(bx - ux * 4, bz - uz * 4, hx, hz, 9.2)])
    band = unary_union([band, lug]).buffer(0.8).buffer(-0.8)
    band = band.difference(G.circle(hx, hz, 1.5, 24))
    pins = [(ax + (bx - ax) * f, az + (bz - az) * f) for f in (0.3, 0.7)]
    band = band.difference(unary_union([G.circle(x, z, PIN_HOLE / 2, 24) for x, z in pins]))
    return band, (hx, hz), pins


def tag_lines(text):
    head, _, tail = text.rpartition(" ")
    return [head, tail] if head else [text]


def collar_tag(lug_hole, text):
    """Round tag hanging from the jump ring; returns shape, engraving, and its hole (x, z)."""
    lx, lz = lug_hole
    hole_z = lz - 2 * RING_R
    cx, cz = lx, hole_z - (TAG_R - TAG_HOLE_DROP)
    disc = G.circle(cx, cz, TAG_R, 96)
    shape = disc.difference(G.circle(cx, hole_z, TAG_HOLE_R, 24))
    ls = tag_lines(text)
    if len(ls) == 2:
        eng = unary_union([G.text(ls[0], "serif", 3.6, cx, cz + 1.2, "center", 0.2, 2 * TAG_R - 9),
                           G.text(ls[1], "serif", 4.6, cx, cz - 6.4, "center", 0.3, 2 * TAG_R - 9)])
    else:
        eng = G.text(ls[0], "serif", 4.2, cx, cz - 2.1, "center", 0.2, 2 * TAG_R - 8)
    eng = unary_union([eng, G.ring(G.circle(cx, cz, TAG_R - 1.6, 96), G.circle(cx, cz, TAG_R - 2.2, 96))])
    return shape, eng, (cx, cz)


# ------------------------------------------------------------------ stability
DENSITY = {W6: 0.66, W3: 0.66, B3: 0.68, GOLD: 1.19}          # g/cm3 (walnut, birch ply, acrylic)


def stability(parts, comps_mass=0.0):
    """Centre of mass and the tilt (deg) needed to tip it over each support edge."""
    m = mx = my = mz = 0.0
    for p in parts:
        c = p.shape.centroid
        for q in p.poses:
            w = p.shape.area * p.t * DENSITY.get(p.material, 0.7) / 1000.0     # grams
            if tuple(q.rot) == (90, 0, 0):        # XZ plane, thickness towards -y
                x, y, z = q.loc[0] + c.x, q.loc[1] - p.t / 2, c.y
            else:                                  # (90, 0, 90): YZ plane, thickness towards +x
                x, y, z = q.loc[0] + p.t / 2, q.loc[1] + c.x, c.y
            m += w
            mx, my, mz = mx + w * x, my + w * y, mz + w * z
    return m, (mx / m, my / m, mz / m)


def tip_angles(parts, dx, dy, s):
    feet = [p for p in parts if "_leg_" in p.name and "yoke" not in p.name]
    xs = []
    for p in feet:
        foot = p.shape.intersection(box(-1e4, -1, 1e4, 0.5))
        xs += [foot.bounds[0], foot.bounds[2]]
    x0, x1 = dx + min(xs), dx + max(xs)
    y0, y1 = dy - LEG_Y * s - tW / 2, dy + LEG_Y * s + tW / 2
    m, (cx, cy, cz) = stability(parts)
    ang = {k: math.degrees(math.atan2(d, cz)) for k, d in
           (("forward", x1 - cx), ("backward", cx - x0), ("sideways", min(cy - y0, y1 - cy)))}
    return m, (cx - dx, cy - dy, cz), (x1 - x0, y1 - y0), ang


# ------------------------------------------------------------------ fulfilment
def touch_points(per_order):
    return f"""

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut all parts + engrave the tag | Fabricator (Ponoko, one order) | Send the `.svg` files. Laser edges are the finish: no sanding, stain, oil or paint by anyone. Solid walnut 6.4 mm (legs, yokes, antler bars), walnut 3.2 mm (body faces, antler backs), birch 3 mm ply (body cores, antler fronts, collar), gold mirror acrylic 3 mm (one 30 mm tag from an offcut). The only engraving is the tag, on its top face; nothing is flipped. |
| Pack | Fabricator | Flat parts in one box with a QR assembly card. Tag, pins and jump ring go in a small zip bag. |
| Hardware: 2 brass pins 1/8 x 5/8 in, 1 brass jump ring 10 mm, a 5 ml tube of wood glue | Hardware supplier, drop-ship to the fabricator | Standard catalog items (McMaster / Amazon / jewellery-findings suppliers). |
| Personalised tag text | Andrew -> fabricator | {per_order} The only per-order touch; remove it with an order form that writes the text and runs the generator. |
| Gluing the body and antler layers, pressing in the collar pins, slotting the reindeer together | Customer | About 30 min + glue time. Only the layered body and antlers are glued; legs and yokes are dry slot-fit so the pair packs flat after Christmas. |
| First article / test cut | Andrew (once) | Check the 6.55 mm cross-laps on the real walnut ply (snug, not loose), that the 9.4 mm body sandwich and the 6.2 mm antler stems (walnut 3.2 + birch 3) slide into their slots, the 3.05 mm pin press-fit, and stand both reindeer on a slightly sloped board. Afterwards no hands-on step remains. |
"""


COST_NOTE = ("PRICE (a guess; cost_kit.py at costing.py rates, batch of 10, 2026-10-30): $98 for the pair, kept. "
             "Pre-fix about $111 per unit (-14% margin); the layered bodies and double antlers add cut line, so now "
             "about $122 (-25%): ~$93 walnut, ~$22 birch, ~$4 pins/ring/glue/box + card fee. 50% at these unverified "
             "per-inch rates would need ~$245, too high for a seasonal pair. The rates are the problem (every kit "
             "in the batch loses money at them): get a real Ponoko quote. If it confirms, sell the large reindeer "
             "alone (~60% of the cost) at $69.")


# ------------------------------------------------------------------ product
@product
def reindeer_pair(tag_text=TAG_TEXT):
    big, big_c = reindeer("big", 1.0, 0.0, 0.0, collar_text=tag_text)
    small, small_c = reindeer("small", SMALL_SCALE, SMALL_OFFSET[0], SMALL_OFFSET[1])
    parts, comps = big + small, big_c + small_c
    pieces = sum(p.qty for p in parts)
    hb = max(p.shape.bounds[3] for p in big)
    hs = max(p.shape.bounds[3] for p in small)
    lb = max(p.shape.bounds[2] for p in big) - min(p.shape.bounds[0] for p in big)
    ls_ = max(p.shape.bounds[2] for p in small) - min(p.shape.bounds[0] for p in small)
    wb, ws = 2 * (LEG_Y + YOKE_EXT), 2 * (LEG_Y + YOKE_EXT) * SMALL_SCALE
    stab = []
    for name, ps, (dx, dy), s in (("large", big, (0, 0), 1.0), ("small", small, SMALL_OFFSET, SMALL_SCALE)):
        m, com, foot, ang = tip_angles(ps, dx, dy, s)
        stab.append(f"{name}: {m:.0f} g, centre of mass {com[2]:.0f} mm up, footprint {foot[0]:.0f} x "
                    f"{foot[1]:.0f} mm, tips over only past {ang['sideways']:.0f} deg sideways / "
                    f"{min(ang['forward'], ang['backward']):.0f} deg fore-aft")
    summary = (f"Pair of slot-together walnut reindeer: large {hb:.0f} mm ({hb / 25.4:.1f} in) tall x {lb:.0f} mm "
               f"long x {wb:.0f} mm wide, small {hs:.0f} mm ({hs / 25.4:.1f} in) tall x {ls_:.0f} x {ws:.0f} mm. "
               f"Layered walnut bodies with a light birch edge line, cross-slotted walnut legs and yokes stand them "
               f"in 3D; double walnut + birch antlers; the large one wears a birch collar with brass rivets and a gold tag engraved \"{tag_text}\". "
               f"{len(parts)} distinct parts, {pieces} pieces.")
    return Product(
        "reindeer-pair", "Slot-Together Walnut Reindeer Pair", 98, "seasonal", summary, parts,
        components=comps, camera="wall", priority=1,
        hardware=[
            "2 x brass dowel pin 1/8 in (3.175 mm) dia x 5/8 in (15.9 mm) - collar rivets (large reindeer)",
            "1 x brass jump ring, 10 mm OD, 1.2 mm wire - hangs the tag on the collar lug",
            "Wood glue, 10 ml - body and antler layers only",
        ],
        assembly=[
            "Sort the parts into the large and the small reindeer (file names start big_ / small_). "
            "Peel the film off the gold tag.",
            "Bodies (2): glue a walnut body face on each side of the birch core, slots and outlines aligned (the "
            "birch shows as an even light rim). Weight them flat 30 min.",
            "Antlers (4 in all): glue each smaller birch front layer onto a walnut back layer, stems and slots "
            "exactly aligned. Clamp or weight 30 min. They make mirror pairs: for each reindeer, glue one with the "
            "front layer on the left and one with it on the right.",
            "Legs: hold a leg yoke slot-side down. Push a front leg (slot at the top) up into each of its two "
            "bottom slots, so the legs stand either side, hooves pointing the same way. Do the same with the "
            "second yoke and the two rear legs (the larger haunch).",
            "Body: stand both leg sets up, a hand-width apart. Lower the body onto them so its two belly slots "
            "drop into the yoke centre slots (front legs under the chest). Push down until the belly sits flush.",
            "Antler bar: press the antler bar's bottom slot down onto the slot in the head top.",
            "Antlers: drop one antler into each top slot of the antler bar, front layers facing outwards, tines "
            "pointing forwards.",
            "Collar (large reindeer): put a collar band on each side of the neck, lugs to the front, and press "
            "the two brass pins through band, neck and band until flush (tap with a small block). Open the "
            "jump ring sideways with two pliers, thread it through the tag and the near lug, close it.",
            "Stand them on a flat shelf. To store, lift the antlers and body off and slide the legs out: "
            "everything packs flat.",
        ],
        sample_text=tag_text,
        personalization="Collar tag: 2 short lines (the last word goes on line 2), about 8 + 6 characters, "
                        "e.g. EST. 2026, a family name + year, or a pet name.",
        process_notes=(
            "FIX 2026-10-29 (audit 2 #72: plain walnut slabs with round slot-discs on the side, stick legs, "
            "single-layer antlers, the concept's layered walnut with maple edge lines lost): each body is now a "
            "glued sandwich of two walnut 3.2 faces on a birch 3 core that stands 1.6 mm proud all round (the light "
            "edge line); the round shoulder/haunch discs became a tapered shoulder blade and a full haunch flowing "
            "into thicker legs; each antler is a walnut back layer with a birch front layer inset 2.6 mm (double "
            "antler, dark edge). Maple is gone (birch instead). Old module: _replaced/kit_reindeer_pair_pre_fix.py.\n\n"
            "Vendor split: everything is one Ponoko order: solid walnut 6.4 and 3.2 mm (Pololu has no walnut), "
            "birch ply 3 mm (Ponoko stocks it, so the light layers ride in the same order instead of a second "
            "Pololu minimum) and gold mirror acrylic 3 mm (the tag; one acrylic colour). No paint, stain, oil or "
            "solvent by anyone. Hardware (pins, jump ring, glue) is drop-shipped.\n\n"
            + COST_NOTE + "\n\n"
            "Stability (computed from part areas, walnut 0.66 / birch 0.68 / acrylic 1.19 g/cm3): "
            + "; ".join(stab) + ". The legs stand on 4 hooves at the corners of that footprint.\n\n"
            "Every part fits the 305 x 508 mm sheet; the largest is the big body (203 x 134 mm). "
            "Walnut 6.4: all walnut parts of both reindeer come to about 60% of one sheet by bounding-box "
            "area, so plan 1 sheet. Walnut 3.2: 4 body faces + 4 antler backs, about half a sheet. Birch 3: 2 "
            "body cores, 4 antler fronts and 2 collar bands, about half a sheet. Gold mirror acrylic: the 28 mm tag from an offcut.\n\n"
            "Construction: every walnut 6.4 joint is a cross-lap at 6.4 mm + 0.15 mm; the body sandwich (9.4 mm) "
            "and the antler stems (6.2 mm) get their own slot widths (+0.15 mm). The yokes and the antler bar "
            "are cross pieces (YZ plane); body, legs and antlers are side profiles. The small reindeer is the "
            f"same design scaled {SMALL_SCALE}; slot widths stay the same and the antler bar keeps its antlers at "
            f">= {ANT_Y_MIN:.0f} mm from the centre so every web stays >= 2 mm. The antler stems are a glued "
            "walnut 3.2 + birch 3 pair. Engraving is on the "
            "tag's top face only (font: geom.py 'serif'). All shapes (reindeer, antlers, tag border) are own "
            "geometry.\n\n"
            "Differences from the concept: the light edge line runs round the whole body outline (the concept "
            "also shows a light line inside the neck); the collar is two flat birch bands on the neck sides held by brass "
            "pins, not a wrapped strap; the tag is gold mirror acrylic instead of brass (a laser part, so no "
            "bought engraved blank); the legs stand 60 mm apart on yokes so they are a little more spread "
            "than in the picture; there is no brass pin at the antler base. Test cut first (see touch points)."
            + touch_points("Edit TAG_TEXT at the top of `kit_reindeer_pair.py` (or call reindeer_pair(tag_text=...)), "
                           "run `python run_kits.py reindeer-pair`, send the changed `big_collar_tag` SVG.")),
    )
