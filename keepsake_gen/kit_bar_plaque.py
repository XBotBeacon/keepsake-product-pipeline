"""Advanced flat-pack kit: paddle-shaped bar plaque with a bottle opener and a cap-catcher window.

Concept: 09_Ideabook/concepts/round7/63-bar-plaque.png (round7/PROMPT.md concept 63).

A wall-mounted walnut plaque shaped like a pickleball paddle. A bought-in stainless wall-mount bottle
opener is bolted through the paddle face; below it a maple box with a clear acrylic front window catches
the caps. The box floor slides out to the front so the caps can be tipped into a bin. The face is engraved
(top face only) with TEXT, an inset border line and the grip wrap on the handle.

The outline is swappable: OUTLINE = "pickleball" (the concept), "tennis" (racket) or "guitar" (body +
neck). Each outline function returns the shape plus its own layout (text zone, opener, box, hangers).

Front view coordinates: x = 0 on the centre line, z up from the bottom edge, mm. World axes: X right,
-Y toward the viewer, Z up. Wall plane at y = 0. Layers from the wall forward:

  wall layer  birch 3.0: keyhole strip at the top + small pads lower down (hidden, hold it plumb).
  spacer      birch 6.0: the outline inset 8 mm (hidden). Hex pockets hold the opener's lock nuts,
              pockets give the keyhole screw heads room, slots take the box-side tabs.
  face        walnut 6.4: the paddle, engraved on its front (top) face, slots for the box sides,
              clearance holes for the opener bolts.
  cap box     maple 6.4 sides (2) tabbed through face + spacer, clear 3 mm acrylic window captured in
              slots near the sides' front edge, maple 6.4 floor sliding in open-front slots (removable).
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "bar-plaque"

# ------------------------------------------------------------------ parameters
TEXT = "THE KITCHEN — NO VOLLEYS AFTER 9PM"   # split into 2 lines after the dash
OUTLINE = "pickleball"          # pickleball | tennis | guitar
FONT = "sans"                   # geom.FONTS key (never a font file directly)

# bought-in opener: standard stainless wall-mount opener, 2 holes on the centre line
OPENER_W, OPENER_H, OPENER_T = 62.0, 80.0, 3.0
OPENER_HOLE_PITCH = 57.0        # hole centre to centre, vertical. CHECK against the supplier drawing.
BOLT_CLEAR_R = 2.3              # 4.6 mm clearance hole for a #8-32 machine screw
NUT_FLATS = 8.9                 # hex pocket for a #8-32 nylon-insert lock nut (11/32 in = 8.7 mm across flats)

SHEET_W, SHEET_L, SHEET_MARGIN = 305.0, 508.0, 8.0
C = SLOT_CLEARANCE
tF, tS, tW, tM, tA = T("walnut_6"), T("birch_6"), T("birch_3"), T("maple_6"), T("acrylic_clear_3")

BORDER_IN, BORDER_W = 6.0, 1.4  # engraved inset border line
SPACER_IN = 8.0                 # spacer inset from the outline (hidden)

BOX_D = 50.0                    # box depth, face front to side front edge
RUN = 8.0                       # runner under the floor slot
FLOOR_BACK = 8.0                # bridge at the back of the floor slot
PULL_D, PULL_W = 12.0, 70.0     # floor pull tab in front of the box
AC_FRONT_WEB = 4.0              # wood in front of the acrylic slot

# depth stack: y of each layer's back face; thickness goes toward -Y
Y_WALL = 0.0
Y_SPACER = -tW
Y_FACE = Y_SPACER - tS
Y_FF = Y_FACE - tF              # face front


# ------------------------------------------------------------------ helpers
def fillet(g, r):
    """Round convex and concave corners by r."""
    return g.buffer(-r, quad_segs=8).buffer(r, quad_segs=8).buffer(r, quad_segs=8).buffer(-r, quad_segs=8)


def concave(g, r):
    return g.buffer(r, quad_segs=8).buffer(-r, quad_segs=8)


def fits_sheet(g):
    minx, miny, maxx, maxy = g.bounds
    a, b = sorted((maxx - minx, maxy - miny))
    return a <= SHEET_W - 2 * SHEET_MARGIN and b <= SHEET_L - 2 * SHEET_MARGIN


def hexagon(cx, cy, flats):
    r = flats / math.sqrt(3)
    return Polygon([(cx + r * math.cos(math.radians(60 * i)), cy + r * math.sin(math.radians(60 * i)))
                    for i in range(6)])


def slanted_lines(zs, half_w, slope, width):
    """Engraved wrap lines across a handle (clipped later)."""
    return unary_union([G.line_rect(-half_w, z - slope * half_w, half_w, z + slope * half_w, width) for z in zs])


# ------------------------------------------------------------------ outlines (swappable)
def outline_pickleball():
    W, H, Z0 = 240.0, 480.0, 150.0
    hh = H - Z0
    mid = Z0 + hh / 2
    head = unary_union([G.rrect(W, hh, 45.0, -W / 2, Z0).intersection(box(-200, 0, 200, mid)),
                        G.rrect(W, hh, 75.0, -W / 2, Z0).intersection(box(-200, mid, 200, 600))])
    handle = Polygon([(-31, 0), (31, 0), (28, Z0 + 4), (-28, Z0 + 4)])
    butt = G.rrect(68.0, 14.0, 5.0, -34.0, 0.0)
    throat = Polygon([(-28, 118), (28, 118), (62, Z0 + 2), (-62, Z0 + 2)])
    out = concave(unary_union([head, handle, butt, throat]), 24.0)
    out = out.buffer(-2, quad_segs=8).buffer(2, quad_segs=8)
    deco = slanted_lines([22 + 15 * i for i in range(7)], 40, 0.12, 2.0).intersection(
        out.buffer(-(BORDER_IN + BORDER_W + 2.0)).intersection(box(-60, 14, 60, 128)))
    return dict(outline=out, deco=deco, text_top=440.0, cap=13.0, opener_z=330.0,
                box_z0=180.0, box_h=94.0, box_in=170.0, kh_z=430.0, kh_x=60.0,
                pads=[(-60, 190, 30, 34), (60, 190, 30, 34), (0, 14, 24, 34)])


def outline_tennis():
    out = unary_union([G.ellipse(0, 315, 125, 165, 96),
                       Polygon([(-17, 0), (17, 0), (17, 128), (-17, 128)]),
                       G.rrect(40, 14, 4, -20, 0),
                       Polygon([(-17, 118), (17, 118), (62, 180), (-62, 180)])])
    out = concave(out, 14.0)
    deco = slanted_lines([20 + 13 * i for i in range(7)], 30, 0.18, 1.6).intersection(
        out.buffer(-(BORDER_IN + BORDER_W + 1.5)).intersection(box(-40, 12, 40, 112)))
    return dict(outline=out, deco=deco, text_top=448.0, cap=13.0, opener_z=352.0,
                box_z0=205.0, box_h=85.0, box_in=150.0, kh_z=420.0, kh_x=45.0,
                pads=[(-50, 215, 30, 34), (50, 215, 30, 34), (0, 14, 14, 34)])


def outline_guitar():
    body = concave(unary_union([G.circle(0, 120, 120, 96), G.circle(0, 300, 92, 96)]), 40.0)
    neck = G.rect(46, 70, -23, 370)
    head = Polygon([(-23, 432), (23, 432), (32, 480), (-32, 480)])
    out = concave(unary_union([body, neck, head]), 6.0).buffer(-2, quad_segs=8).buffer(2, quad_segs=8)
    frets = unary_union([G.line_rect(-30, z, 30, z, 1.2) for z in (398, 412, 425)])
    deco = frets.intersection(out.buffer(-(BORDER_IN + BORDER_W + 1.5)))
    return dict(outline=out, deco=deco, text_top=352.0, cap=12.0, opener_z=215.0,
                box_z0=70.0, box_h=88.0, box_in=170.0, kh_z=330.0, kh_x=45.0,
                pads=[(-40, 30, 30, 34), (40, 30, 30, 34)])


OUTLINES = {"pickleball": outline_pickleball, "tennis": outline_tennis, "guitar": outline_guitar}


# ------------------------------------------------------------------ text
def split_text(s):
    if "—" in s:
        a, b = s.split("—", 1)
        return [a.strip() + " —", b.strip()]
    words = s.split()
    best = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))),
               default=1)
    return [" ".join(words[:best]), " ".join(words[best:])] if len(words) > 1 else [s]


def engraving_text(s, L, zone, floor_z):
    """Two centred lines from L['text_top'] down, shrunk until they sit inside `zone`
    and above floor_z. Returns (geometry, scale)."""
    lines = split_text(s.upper())
    k = 1.0
    for _ in range(60):
        cap = L["cap"] * k
        gap = cap * 0.62
        out, z = [], L["text_top"]
        for ln in lines:
            z -= cap
            out.append(G.text(ln, FONT, cap, 0.0, z, "center", 0.4 * k))
            z -= gap
        g = unary_union(out)
        if g.within(zone) and g.bounds[1] >= floor_z:
            return g, k
        k *= 0.97
    raise RuntimeError("text does not fit; shorten TEXT")


# ------------------------------------------------------------------ the build
def build(text=TEXT, outline=OUTLINE, slug=SLUG):
    L = OUTLINES[outline]()
    out = L["outline"]
    minx, miny, maxx, maxy = out.bounds
    W, H = maxx - minx, maxy - miny

    # ---- box geometry
    Z0, BH, BIN = L["box_z0"], L["box_h"], L["box_in"]
    Z1 = Z0 + BH
    XI = BIN / 2                                   # inner face of each side
    side_x = [(-XI - tM, -XI), (XI, XI + tM)]
    back_tabs = [(Z0 + 1.0, Z0 + RUN - 1.0), (Z0 + 28.0, Z0 + 46.0), (Z1 - 30.0, Z1 - 12.0)]
    ac_tabs = [(Z0 + 26.0, Z0 + 42.0), (Z1 - 28.0, Z1 - 12.0)]
    floor_z = Z0 + RUN + C / 2                     # underside of the floor
    floor_top = floor_z + tM
    ac_z0, ac_z1 = floor_top + 0.6, Z1 - 4.0
    ac_u0 = BOX_D - AC_FRONT_WEB - (tA + C)        # back face of the acrylic slot (depth from face front)

    side_slots = unary_union([G.rect(tM + C, (z1 - z0) + C, x0 - C / 2, z0 - C / 2)
                              for x0, _ in side_x for z0, z1 in back_tabs])

    # ---- opener
    oz = L["opener_z"]
    holes_z = (oz - OPENER_HOLE_PITCH / 2, oz + OPENER_HOLE_PITCH / 2)
    bolt_holes = unary_union([G.circle(0.0, z, BOLT_CLEAR_R, 24) for z in holes_z])
    nut_pockets = unary_union([hexagon(0.0, z, NUT_FLATS) for z in holes_z])
    opener_plate = G.rect(OPENER_W, OPENER_H, -OPENER_W / 2, oz - OPENER_H / 2)
    if opener_plate.bounds[1] < Z1 + 12.0:
        raise RuntimeError("opener too close to the box top")

    # ---- engraving (front / top face only)
    border = out.buffer(-BORDER_IN, quad_segs=8).difference(out.buffer(-BORDER_IN - BORDER_W, quad_segs=8))
    zone = out.buffer(-(BORDER_IN + BORDER_W + 5.0), quad_segs=8)
    words, fit = engraving_text(text, L, zone, opener_plate.bounds[3] + 9.0)
    eng = unary_union([border, L["deco"], words])
    if eng.intersects(side_slots.buffer(1.5)) or eng.intersects(bolt_holes.buffer(1.5)):
        raise RuntimeError("engraving runs into the box slots or opener holes")

    face = out.difference(unary_union([side_slots, bolt_holes]))

    # ---- spacer + wall layer (hidden)
    spacer_out = out.buffer(-SPACER_IN, quad_segs=8)
    spacer_out = max(G.polys(spacer_out), key=lambda p: p.area)
    kx, kz = L["kh_x"], L["kh_z"]
    keyholes = unary_union([G.circle(s * kx, kz, 5.0, 32).union(G.rrect(5.2, 16.0, 2.6, s * kx - 2.6, kz))
                            for s in (-1, 1)])
    kh_pockets = unary_union([G.rrect(13.0, 30.0, 6.5, s * kx - 6.5, kz - 7.0) for s in (-1, 1)])
    spacer = spacer_out.difference(unary_union([side_slots, nut_pockets, kh_pockets]))
    kh_strip = G.rrect(2 * kx + 40.0, 34.0, 3.0, -kx - 20.0, kz - 13.0)
    pads = [G.rrect(w, h, 3.0, x - w / 2, z) for x, z, w, h in L["pads"]]
    for g in [kh_strip] + pads:
        if not g.within(spacer_out):
            raise RuntimeError("a wall-layer piece sticks out past the spacer")
        if g.intersects(nut_pockets.buffer(3.0)) or g.intersects(side_slots.buffer(1.0)):
            raise RuntimeError("a wall-layer piece covers a nut pocket or a box tab")
    if not spacer_out.contains(nut_pockets.buffer(3.0)):
        raise RuntimeError("nut pockets too close to the spacer edge")
    # all pads share one shape (the narrowest), so they are one part with several poses
    pad_w = min(w for _, _, w, _ in L["pads"])
    pad_h = L["pads"][0][3]
    pad_shape = G.rrect(pad_w, pad_h, 3.0, -pad_w / 2, 0.0)

    # ---- box side profile: local x = u (forward from the face front), local y = z
    side = G.rect(BOX_D, BH, 0.0, Z0)
    side = side.difference(G.rect(5.0, 5.0, BOX_D - 5.0, Z1 - 5.0)).union(G.circle(BOX_D - 5.0, Z1 - 5.0, 5.0, 16))
    side = side.difference(G.rect(BOX_D - FLOOR_BACK + 1.0, tM + C, FLOOR_BACK, Z0 + RUN))      # open floor slot
    side = side.difference(unary_union([G.rect(tA + C, (z1 - z0) + C, ac_u0, z0 - C / 2) for z0, z1 in ac_tabs]))
    side = unary_union([side] + [G.rect(tF + tS, z1 - z0, -(tF + tS), z0) for z0, z1 in back_tabs])

    # ---- acrylic window (front view)
    ac = G.rect(2 * XI - 0.4, ac_z1 - ac_z0, -XI + 0.2, ac_z0)
    ac = unary_union([ac] + [G.rect(tM + 1.0, z1 - z0, -XI - tM if sx < 0 else XI - 1.0, z0)
                             for sx in (-1, 1) for z0, z1 in ac_tabs])

    # ---- floor (flat; local x = world x, local y = world y)
    fx = XI + tM - 0.15
    floor = unary_union([
        G.rect(2 * fx, BOX_D - FLOOR_BACK - 0.3, -fx, Y_FF - BOX_D),                    # in the side slots
        G.rect(2 * (XI - 0.3), FLOOR_BACK + 0.7, -(XI - 0.3), Y_FF - FLOOR_BACK - 1.0),  # back, between the sides
        G.rrect(PULL_W, PULL_D + 6.0, 6.0, -PULL_W / 2, Y_FF - BOX_D - PULL_D),        # pull tab
    ])
    floor = floor.difference(G.circle(0.0, Y_FF - BOX_D - PULL_D + 1.0, 9.0, 24)).buffer(0)  # finger notch
    floor = max(G.polys(floor), key=lambda p: p.area)

    up = lambda y_back: Pose((0.0, y_back, 0.0), (90, 0, 0))
    parts = [
        Part("paddle_face", "walnut_6", face, engrave=eng, engrave_render="birch", poses=[up(Y_FACE)],
             note="Walnut paddle face, engraved on the front (top) face only: text, border, grip wrap. "
                  "Engrave about 0.8 mm deep so it goes through the walnut face veneer into the pale core "
                  "(light letters, as in the concept)."),
        Part("rear_spacer", "birch_6", spacer, poses=[up(Y_SPACER)],
             note="Hidden spacer, outline inset 8 mm: hex pockets for the opener lock nuts, keyhole pockets, "
                  "box-tab slots."),
        Part("rear_keyhole_strip", "birch_3", kh_strip.difference(keyholes), poses=[up(Y_WALL)],
             note="Wall-side strip with 2 keyhole hangers (round end down)."),
        Part("rear_pad", "birch_3", pad_shape,
             poses=[Pose((x, Y_WALL, z), (90, 0, 0)) for x, z, _, _ in L["pads"]],
             note="Wall-side pads that keep the plaque plumb."),
        Part("box_side", "maple_6", side,
             poses=[Pose((x1, Y_FF, 0.0), (90, 0, -90)) for _, x1 in side_x],
             note="Cap-box side (2): 3 tabs through the face and spacer, open slot for the sliding floor, "
                  "2 slots for the acrylic window tabs."),
        Part("cap_window", "acrylic_clear_3", ac, poses=[up(Y_FF - ac_u0 - C / 2)],
             note="Clear cast acrylic window, tabs captured in the box sides. Leave the film on until assembled."),
        Part("box_floor", "maple_6", floor, poses=[Pose((0.0, 0.0, floor_z))],
             note="Removable floor: slides out to the front to empty the caps."),
    ]
    for p in parts:
        if not fits_sheet(p.shape):
            raise RuntimeError(f"{p.name} does not fit the {SHEET_W:.0f} x {SHEET_L:.0f} mm sheet")

    # ---- bought-in hardware (3D)
    yP = Y_FF                                      # opener back on the face front
    comps = [
        # stadium-shaped stainless plate (46 wide, 80 tall) + hood with a rolled lip
        Component("opener_plate", "box", (46.0, OPENER_T, OPENER_H - 46.0), "brushed_alu",
                  [Pose((-23.0, yP - OPENER_T, oz - (OPENER_H - 46.0) / 2))]),
        Component("opener_plate_end", "cyl", (23.0, OPENER_T), "brushed_alu",
                  [Pose((0.0, yP, oz + sz * (OPENER_H - 46.0) / 2), (90, 0, 0)) for sz in (-1, 1)]),
        Component("opener_hood", "box", (40.0, 16.0, 26.0), "brushed_alu",
                  [Pose((-20.0, yP - OPENER_T - 16.0, oz - 12.0))]),
        Component("opener_hood_lip", "cyl", (5.0, 40.0), "brushed_alu",
                  [Pose((-20.0, yP - OPENER_T - 13.0, oz - 12.0), (0, 90, 0))]),
        Component("opener_hood_cap", "box", (40.0, 10.0, 5.0), "brushed_alu",
                  [Pose((-20.0, yP - OPENER_T - 10.0, oz + 14.0))]),
        Component("opener_screw_head", "cyl", (4.2, 2.6), "brushed_alu",
                  [Pose((0.0, yP - OPENER_T, z), (90, 0, 0)) for z in holes_z]),
        Component("lock_nut", "cyl", (4.6, 4.0), "brushed_alu",
                  [Pose((0.0, Y_FACE, z), (-90, 0, 0)) for z in holes_z]),
        Component("wall_screw_head", "cyl", (4.2, 2.8), "brushed_alu",
                  [Pose((s * kx, Y_SPACER - 2.8, kz + 13.5), (-90, 0, 0)) for s in (-1, 1)]),
    ]
    # display props (NOT in the kit): bottle caps in the box
    caps = []
    import random
    rnd = random.Random(63)
    inner_y0, inner_y1 = Y_FF - ac_u0 + 1.0, Y_FF - 1.0       # y range inside the box (front, back)
    n_x = int((2 * XI - 8) // 27)
    mid_y = (inner_y0 + inner_y1) / 2
    # (height of the cap centre above the floor, depth rows, chance to skip, tilt range)
    layers = [(3.0, [0.0], 0.0, (0, 12)), (17.0, [-9.0, 9.0], 0.1, (55, 80)),
              (33.0, [-9.0, 9.0], 0.3, (40, 80)), (48.0, [0.0], 0.55, (30, 75))]
    for li, (dz, rows, skip, (t0, t1)) in enumerate(layers):
        for dy in rows:
            for i in range(n_x - (li % 2)):
                if rnd.random() < skip:
                    continue
                x = -XI + 15 + i * 27 + (13 if li % 2 else 0) + (6 if dy > 0 else 0) + rnd.uniform(-3, 3)
                x = max(-XI + 14, min(XI - 14, x))
                y = mid_y + dy + rnd.uniform(-2, 2)
                tilt = rnd.uniform(t0, t1) * (1 if rnd.random() < 0.6 else -1)
                caps.append((x, y, floor_top + dz - 1.6, tilt, rnd.uniform(-30, 30),
                             "brass" if rnd.random() < 0.7 else "brushed_alu"))
    for j, (x, y, z, tx, ty, mat) in enumerate(caps):
        # crimped rim (torus) + top disc, so the cap reads as a cap and not a smooth puck
        a, b = math.radians(tx), math.radians(ty)
        off = (1.6 * math.sin(b) * math.cos(a), -1.6 * math.sin(a), 1.6 * math.cos(a) * math.cos(b))
        zc = z + 1.6
        comps.append(Component(f"prop_cap_rim_{j:02d}", "torus", (11.6, 2.4), mat, [Pose((x, y, zc), (tx, ty, 0))]))
        comps.append(Component(f"prop_cap_top_{j:02d}", "cyl", (12.4, 0.8), mat,
                               [Pose((x + off[0], y + off[1], zc + off[2]), (tx, ty, 0))]))

    depth = -(Y_FF - BOX_D - PULL_D)
    shape_name = {"pickleball": "pickleball paddle", "tennis": "tennis racket", "guitar": "guitar"}[outline]
    summary = (f"Wall bar plaque shaped like a {shape_name}, {W:.0f} W x {H:.0f} H mm "
               f"({W / 25.4:.1f} x {H / 25.4:.1f} in), {depth:.0f} mm deep at the cap box "
               f"({depth / 25.4:.1f} in) plus the opener. Engraved walnut face, stainless wall-mount bottle opener, "
               f"a {2 * XI + 2 * tM:.0f} mm maple cap box with a clear acrylic window and a slide-out floor for "
               f"emptying, 2 hidden keyhole hangers. Engraved \"{text.upper()}\".")

    hardware = [
        "1 x stainless steel wall-mount bottle opener (standard 'cast/stamped wall mount' type, about 62 x 80 mm "
        f"plate, 2 screw holes on the centre line {OPENER_HOLE_PITCH:.0f} mm apart; e.g. Starr X style). "
        "CHECK the supplier's hole spacing and set OPENER_HOLE_PITCH before the first cut",
        "2 x #8-32 x 5/8 in pan-head stainless machine screws + 2 x #8-32 nylon-insert lock nuts "
        "(replace the opener's wood screws: bolts through the face are much stronger)",
        "2 x #8 x 1-1/4 in pan-head wood screws + 2 drywall anchors, for the keyhole hangers",
        "Wood glue (Titebond II), about 15 ml",
    ]
    asm = [
        "Lay out the parts: the engraved walnut paddle, the hidden birch spacer (same shape, smaller, with hex "
        "pockets), the birch keyhole strip and pads, 2 maple box sides, the maple box floor and the clear "
        "acrylic window. Peel the film off the acrylic.",
        "Glue the birch spacer on the BACK of the paddle (engraving face down on a towel), edges evenly inset all "
        "round and its slots lined up with the paddle slots (push a box side tab through to check). Weight it flat "
        "for 30 minutes.",
        "Glue the keyhole strip on the spacer at the top with the keyholes over the 2 pockets, round ends DOWN, "
        "and the 3 small pads: one at the end of the handle and two behind the cap box, about "
        f"{abs(L['pads'][0][0]):.0f} mm either side of the centre line and {L['pads'][0][1]:.0f} mm up from the "
        "bottom of the plaque. Do not cover the 2 hex pockets. Weight for 1 hour."
        if len(L["pads"]) == 3 else
        "and the small pads lower down (behind the cap box). Do not cover the 2 hex pockets. Weight for 1 hour.",
        "Push a #8-32 lock nut into each hex pocket from the back. Turn the paddle over, hold the bottle opener "
        "on the face over the 2 holes and drive the 2 machine screws through into the nuts. Snug, do not crush the wood.",
        "Build the cap box: slide the 2 box sides onto the acrylic window's tabs (one side from each end), then "
        "push the 3 back tabs of both sides into the paddle slots together until they are flush with the back. "
        "Take it apart again, put a little glue on the back tabs only (not on the acrylic) and reassemble.",
        "Slide the maple floor into the open slots at the bottom of the box from the front until it stops "
        "against the paddle. The finger pull sticks out in front.",
        f"Hang it: drive 2 screws (with anchors in drywall) {2 * kx:.0f} mm apart and level, heads 3 mm out from "
        "the wall. Hook the keyholes over the heads and slide the plaque down.",
        "To empty: hold a bin under the box and slide the floor out by its pull; the caps drop out. Slide it back.",
    ]
    notes = (
        "PRICE $69 retail is a guess (walnut/maple plaque + stainless opener + acrylic window, personalised text). "
        "It needs a costing pass in costing.py / cost_model.xlsx.\n\n"
        f"MATERIALS / SHEETS (305 x 508 mm): walnut ply 6.4 mm, 1 sheet (paddle face {W:.0f} x {H:.0f}); "
        "Baltic birch 6 mm, 1 sheet (hidden spacer); maple ply 6.4 mm, about 1/2 sheet (2 box sides + floor); "
        "Baltic birch 3 mm, small offcut (keyhole strip + 3 pads); clear cast acrylic 3 mm, small offcut "
        "(window). Every part fits 305 x 508 mm with an 8 mm margin.\n\n"
        "ENGRAVING: top (front) face of the paddle only, no flipping. Text from `geom.FONTS['sans']`, two lines "
        "split after the dash, shrinking automatically to fit (TEXT is a parameter at the top of the module). The "
        "concept's light letters come from engraving through the 0.6 mm walnut face veneer into the pale core of "
        "walnut ply: ask the fabricator for about 0.8 mm depth (or 2 passes) and check it in the test cut. Same "
        "for the border line and grip wrap. No paint fill needed.\n\n"
        "SWAPPABLE OUTLINE: set OUTLINE = 'pickleball' (default, the concept), 'tennis' (racket) or 'guitar' "
        "(body + neck, frets instead of grip wrap). Each outline carries its own layout (text zone, opener, box "
        "size, hangers, pads) and the build checks that everything still fits.\n\n"
        "OPENER BOLTS: the opener is bolted through the face with #8-32 machine screws into lock nuts captured in "
        "the hidden spacer, so a hard yank cannot strip it out of plywood. The 5/8 in screw ends in the 3 mm air "
        "gap behind the spacer.\n\n"
        "CONCEPT DIFFERENCES: the concept's box has finger joints at all 4 corners; here the acrylic window's tabs "
        "show through the maple sides (2 per side), which gives the same look without a wooden front frame. The "
        "box floor slides out to the front (the concept does not show how it empties). The opener in the 3D model "
        "is a simplified stand-in. Bottle caps in the model are display props, NOT in the kit. Test cut first: "
        "tab/slot fit in 6.4 mm maple and the floor slide (it should run free but not drop out), engraving depth "
        "on walnut ply, the hex pocket fit of the lock nut, and the opener's real hole spacing.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut + engrave the walnut paddle, cut the birch spacer/strips, maple box parts and acrylic window | "
        "Fabricator (Pololu) | Send the `.svg` files. Engrave the paddle front only, about 0.8 mm deep. No stain or "
        "paint. Mask the walnut with transfer tape so the engraving smoke wipes off. Acrylic ships with its film on. "
        "Only the paddle face changes per order; everything else can be cut in bulk ahead. |\n"
        "| Hardware bag: opener, 2 machine screws + 2 lock nuts, 2 wall screws + anchors, glue | Hardware supplier / "
        "fabricator stock | All standard catalog items. The opener is the only special one: buy one model in bulk "
        "so the hole spacing never changes. |\n"
        "| Pack: all parts + hardware bag + QR assembly card in a flat box about 510 x 260 x 45 mm | Fabricator | "
        "The paddle is the largest part (one full sheet length). |\n"
        "| Personalised text, proof approval | Andrew -> customer -> fabricator | Change TEXT, run "
        "`python run_kits.py bar-plaque`, send the proof PNG. Idea to remove it: a web form that fills TEXT and "
        "auto-makes the proof; on approval the paddle file goes straight to the fabricator. |\n"
        "| Assembly (glue spacer + strips, bolt the opener, build the box, hang) | Customer | About 30 minutes plus "
        "glue time. Optional: Danish oil on the walnut, by the customer. |\n"
        "| First article / test cut | Andrew (once) | Check engraving depth/colour, tab fit, floor slide, nut "
        "pockets and the opener's hole spacing. After that only the per-order proof needs him. |\n"
    )
    if fit < 0.999:
        notes += f"\nNOTE: the text was shrunk to {fit:.0%} of its design size to fit.\n"

    prod = Product(
        slug, "Kitchen Rules Bar Plaque", 69, "home",
        summary, parts, components=comps, camera="front_3q", stand="wall", priority=1,
        hardware=hardware, assembly=asm, sample_text=text.upper(),
        personalization="TEXT (one or two short lines; a dash splits the lines). OUTLINE: pickleball, tennis "
                        "or guitar.",
        process_notes=notes,
    )
    prod._text_fit = fit
    return prod


@product
def bar_plaque():
    return build()
