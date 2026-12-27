"""Advanced flat-pack kit: billiards rack trophy (eight-ball champion).

Concept: 09_Ideabook/concepts/round6/50-billiards.png (round6/PROMPT.md concept #50).

A walnut triangle rack (front ring, two birch spacer rings, walnut back panel) stands on
a finger-jointed walnut base box with a green acrylic deck. Inside the rack, five birch
shelves (the slotted insert) hold 15 acrylic "balls": white acrylic discs UV-printed with
the ball art (solids, stripes, number spots), standing on edge, each with a tab that drops
into a shelf slot. Small birch pegs stand between the balls. A laminated birch/walnut cue
lies across the front on two birch cradles. Gold mirror plate on the base front: PLATE_TEXT.

World: X right, Y back (front faces -Y), Z up, mm. Base bottom at z = 0. Upright parts
are drawn directly in world (x, z) and posed with upright(0, y_back, 0).

AUDIT FIX 2026-10-29: the 15 balls are single white acrylic discs UV-printed with the ball art (colour,
stripe, white spot, number; one fixed layout, Pololu) instead of 8 colour acrylics + engraving plastic;
maple -> birch; the plate is gold mirror acrylic. Blender post-step (UV textures, re-render, GLB):
  blender -b --factory-startup --python fixkit_post.py -- --samples 64 billiards-rack
"""
import math
import os
import sys

SLUG = "billiards-rack"

# Ball print colours (sRGB), 1-8 solids, 9-15 stripes in the same order as 1-7
BALL_INK = [(245, 190, 20), (20, 50, 170), (200, 25, 30), (90, 30, 140), (240, 110, 20), (20, 120, 50),
            (120, 20, 30), (20, 20, 22)]
WHITE_INK = (246, 244, 238)
FELT_KEY = "acrylic_felt_green_3"
UVW = "acrylic_white_3_uv"

if __name__ == "__main__":
    print("Blender post-step: blender -b --factory-startup --python fixkit_post.py -- --samples 64 billiards-rack")
    raise SystemExit(0)

# ------------------------------------------------------------------ generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
from builders import T, finger_box, flat, upright  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

import fixkit_post  # noqa: E402

MATERIALS.setdefault(FELT_KEY, dict(
    t=3.0, label='Cast acrylic, green 3 mm (Ponoko stock colour; the "felt" deck)',
    render="forest_photo", laser=True))
MATERIALS.setdefault(UVW, dict(
    t=3.0, label='Cast acrylic, white 3 mm, UV colour printed (Pololu)', render="cream", laser=True))

# ------------------------------------------------------------------ parameters
PLATE_TEXT = "EIGHT BALL OPEN — CHAMPION 2026"     # exact text from round6/PROMPT.md
tW6, tM6, tM3, tA = T("walnut_6"), T("birch_6"), T("birch_3"), 3.0
tSPOT = T("acrylic_gold_3")
SC = SLOT_CLEARANCE
SHEET = (305.0, 508.0)

# ---- base
PLINTH = (412.0, 202.0, 6.0)        # birch 6, w, d, corner r
BOX = (400.0, 190.0, 40.0)          # walnut 6 finger box L, W, H
Z_BOX = tW6                          # box sits on the plinth
Z_DECK = Z_BOX + BOX[2]              # 46.4
Z_TOP = Z_DECK + tA                  # 49.4  (deck top = rack bottom)
Z_BOX_FLOOR = Z_BOX + tW6            # top of the box bottom panel (tabs rest here)
RACK_TAB = 21.0                      # rack tabs: through the deck into the support ribs
RIB_NOTCH = RACK_TAB - tA + 0.5

# ---- balls / rack
D = 44.0                             # ball diameter
R = D / 2
P = 51.0                             # horizontal pitch (7 mm gap for a 5 mm peg)
SHELF_T = tM3
V = D + SHELF_T + 1.6                # row pitch
CLEAR = 2.0                          # ball to rack wall clearance
BAND = 13.0                          # rack frame band width
RC_OUT, RC_IN = 24.0, 8.0            # corner radii
N_SPACER = 2
Y_RACK_BACK = 58.0                   # back face of the back panel
Y_BP_FRONT = Y_RACK_BACK - tW6       # front face of the back panel
Y_RING_BACK = Y_BP_FRONT - N_SPACER * tM6
Y_RACK_FRONT = Y_RING_BACK - tW6
Y_DISC = Y_BP_FRONT - 3.0            # back face of the ball back discs (and pegs)
BALL_TAB_W = 10.0
PEG = (5.0, 15.0, 3.0)               # w, h, tab w
SPOT_D = 22.0

# ---- cue
CUE_L = 360.0
CUE_TIP_H, CUE_BUTT_H = 8.0, 15.0
CUE_JOINT = (240.0, 226.0)           # front / back layer shaft-butt joints (staggered)
CUE_TIP_XY = (-188.0, -30.0)
CUE_RZ = -6.0                        # plan angle: tip left-back, butt right-front
CUE_ZC = Z_TOP + 18.0                # cue axis height
CRADLE_AT = (62.0, 292.0)            # along the cue from the tip
CRADLE_W = 32.0


# ------------------------------------------------------------------ helpers
def tri(S, zb):
    h = S * math.sqrt(3) / 2
    return Polygon([(-S / 2, zb), (S / 2, zb), (0, zb + h)])


def rounded(g, r):
    return g.buffer(-r, join_style="mitre").buffer(r, quad_segs=12)


def width_at(poly, z0, z1, n=9):
    """Smallest horizontal span of poly over z in [z0, z1] (x0, x1)."""
    best = None
    for i in range(n):
        z = z0 + (z1 - z0) * i / (n - 1)
        seg = poly.intersection(LineString([(-1000, z), (1000, z)]))
        x0, _, x1, _ = seg.bounds
        if best is None or x1 - x0 < best[1] - best[0]:
            best = (x0, x1)
    return best


def ball_layout():
    """Ball centres in world (x, z), numbered 1 (apex) .. 15, rows top to bottom."""
    # rack geometry from the three support distances of an equilateral triangle
    rp = R + CLEAR
    pts = [((j - (4 - k) / 2) * P, k * V) for k in range(5) for j in range(5 - k)]
    c30, s30 = math.sqrt(3) / 2, 0.5
    h_b = R + SHELF_T
    h_l = max(-c30 * x + s30 * z for x, z in pts) + rp
    h_r = max(c30 * x + s30 * z for x, z in pts) + rp
    H_in = h_b + h_l + h_r
    S_in = 2 * H_in / math.sqrt(3)
    dz = Z_TOP + BAND + h_b                    # local row-0 z -> world
    zb_in = Z_TOP + BAND
    balls = []
    n = 1
    for k in range(4, -1, -1):                  # apex row first
        for j in range(5 - k):
            x = (j - (4 - k) / 2) * P
            balls.append((n, x, k * V + dz, k))
            n += 1
    inner = tri(S_in, zb_in)
    S_out = S_in + 2 * math.sqrt(3) * BAND
    outer = tri(S_out, Z_TOP)
    # the inner triangle shares the incentre with the outer one
    return balls, rounded(inner, RC_IN), rounded(outer, RC_OUT), S_out, dz


def foot_xy(x0, x1, y_back, t):
    """Slot footprint (world xy) for an upright tab x0..x1, thickness t in front of y_back."""
    return G.rect(x1 - x0 + SC, t + SC, x0 - SC / 2, y_back - t - SC / 2)


def rz_map(loc, rz):
    """local (u, w) of a pose (90, 0, rz) -> world (x, y)."""
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    return lambda u, w: (loc[0] + u * c + w * s, loc[1] + u * s - w * c)


# ------------------------------------------------------------------ rack
def rack_parts():
    balls, inner, outer, S_out, dz = ball_layout()
    # check inner contains the balls with clearance (sanity)
    for n, x, z, k in balls:
        assert inner.buffer(-CLEAR + 0.01).contains(G.circle(x, z, R, 48)), n

    # tabs into the base (front ring + back panel), down to the box floor
    tab_xs = (-S_out * 0.27, S_out * 0.27)
    tab_w = 24.0
    tabs = unary_union([G.rect(tab_w, RACK_TAB, x - tab_w / 2, Z_TOP - RACK_TAB) for x in tab_xs])
    ring = outer.difference(inner)
    front = unary_union([ring, tabs])
    spacer = ring

    # shelves: one per row, top at the row's ball bottoms
    shelves, bp_slots, peg_poses = [], [], []
    shelf_rows = {}
    for k in range(5):
        zt = k * V + dz - R
        zb = zt - SHELF_T
        x0, x1 = width_at(inner, zb + 0.05, zt)
        x0, x1 = x0 + 0.6, x1 - 0.6
        L = x1 - x0
        y0, y1 = Y_RACK_FRONT + 1.0, Y_BP_FRONT
        g = G.rect(L, y1 - y0, x0, y0)
        txs = [(x0 + x1) / 2] if L < 120 else [x0 + L * 0.25, x0 + L * 0.75]
        tw = 14.0
        for tx in txs:
            g = g.union(G.rect(tw, tW6, tx - tw / 2, y1))
            bp_slots.append(G.rect(tw + SC, SHELF_T + SC, tx - (tw + SC) / 2, zb - SC / 2))
        row_x = [x for n, x, z, kk in balls if kk == k]
        slots = [G.rect(BALL_TAB_W + SC, tA + SC, x - (BALL_TAB_W + SC) / 2, Y_DISC - tA - SC / 2)
                 for x in row_x]
        pegx = [(a + b) / 2 for a, b in zip(row_x, row_x[1:])]
        slots += [G.rect(PEG[2] + SC, tM3 + SC, x - (PEG[2] + SC) / 2, Y_DISC - tM3 - SC / 2)
                  for x in pegx]
        g = g.difference(unary_union(slots))
        shelf_rows[k] = (zb, pegx)
        shelves.append(Part(f"rack_shelf_{k + 1}", "birch_3", g, poses=[flat(0, 0, zb)],
                            note=f"Shelf row {k + 1} (bottom = 1). Tabs go into the back panel; the ball "
                                 f"and peg tabs drop into its slots."))
        for x in pegx:
            peg_poses.append(upright(x - PEG[0] / 2, Y_DISC, zt - SHELF_T))
    back = outer.difference(unary_union(bp_slots)).union(tabs)
    parts = [
        Part("rack_front_ring", "walnut_6", front, poses=[upright(0, Y_RING_BACK, 0)],
             note="Front of the rack. Its two tabs go through the deck to the base floor."),
        Part("rack_spacer_ring", "birch_6", spacer,
             poses=[upright(0, Y_BP_FRONT - i * tM6, 0) for i in range(N_SPACER)],
             note=f"{N_SPACER} identical birch rings between front and back (the light side band)."),
        Part("rack_back_panel", "walnut_6", back, poses=[upright(0, Y_RACK_BACK, 0)],
             note="Back of the rack with the shelf slots and two base tabs."),
    ] + shelves
    # pegs (local x 0..w, drawn with the tab below z=0, posed with z at the shelf bottom)
    peg = unary_union([G.rect(PEG[0], PEG[1], 0, SHELF_T),
                       G.rect(PEG[2], SHELF_T + 0.01, (PEG[0] - PEG[2]) / 2, 0)])
    parts.append(Part("rack_peg", "birch_3", peg, poses=peg_poses,
                      note="Small separators between the balls; tab into the shelf slot."))
    return parts, balls, S_out, outer, tab_xs, tab_w


# ------------------------------------------------------------------ balls
def ball_parts(balls):
    """One white acrylic disc per ball (tab into the shelf), UV-printed: colour (solids) or white with a
    coloured band (stripes), white number spot, black number."""
    parts = []
    spot_r = SPOT_D / 2
    for n, x, z, k in balls:
        solid = n <= 8
        ink = BALL_INK[n - 1] if solid else BALL_INK[n - 9]
        disc = G.circle(0, 0, R, 72)
        tab = G.rect(BALL_TAB_W, SHELF_T + 2.0, -BALL_TAB_W / 2, -R - SHELF_T)
        shape = unary_union([disc, tab])
        # print layers in the part's own (posed) frame: upright pose maps local (x, y) -> world (x, z)
        hb = 0.29 * D
        layers = [(disc, ink if solid else WHITE_INK)]
        if not solid:
            layers.append((disc.intersection(box(-R, -hb, R, hb)), ink))
        layers.append((G.circle(0, 0, spot_r, 64), WHITE_INK))
        sn = str(n)
        cap = 10.5 if len(sn) == 1 else 9.0
        layers.append((G.text(sn, "serif_bold", cap, 0, -cap / 2, "center", 0.0, SPOT_D - 7), (18, 18, 18)))
        nm = f"ball_{n:02d}"
        fixkit_post.uv_print(SLUG, nm, shape, layers, bg=WHITE_INK)
        parts.append(Part(nm, UVW, shape, photo=disc.buffer(-0.01), poses=[Pose((x, Y_DISC, z), (90, 0, 0))],
                          note=f"Ball {n} ({'solid' if solid else 'stripe'}): white acrylic disc UV-printed "
                               f"with the ball art (uv_print/{nm}_600dpi.png; all 15 on one fixed layout). The "
                               "tab drops into the shelf slot."))
    return parts


# ------------------------------------------------------------------ base
def base_parts(slots, tab_xs, tab_w):
    pw, pd, pr = PLINTH
    L, W, H = BOX
    plinth = G.rrect(pw, pd, pr, -pw / 2, -pd / 2)
    parts = [Part("base_plinth", "birch_6", plinth, poses=[flat(0, 0, 0)],
                  note="Bottom plate; the box is glued centred on it.")]
    box_parts = finger_box(L, W, H, "walnut_6", name="base_box", lid=False)
    for p in box_parts:
        p.poses = [Pose((q.loc[0], q.loc[1], q.loc[2] + Z_BOX), q.rot) for q in p.poses]
        p.note = "Finger-jointed base box; glue the five panels together."
    # two support ribs inside the box, under the rack front ring and back panel: the rack tabs
    # drop into notches in their top edge; their own feet sit in slots in the box floor
    t = tW6
    rx0, rx1 = -L / 2 + t + 0.4, L / 2 - t - 0.4
    rib = G.rect(rx1 - rx0, Z_DECK - Z_BOX_FLOOR, rx0, Z_BOX_FLOOR)
    rib = rib.difference(unary_union([G.rect(tab_w + SC, RIB_NOTCH + 5, x - (tab_w + SC) / 2, Z_DECK - RIB_NOTCH)
                                      for x in tab_xs]))
    feet_x = (-150.0, 0.0, 150.0)
    rib = unary_union([rib] + [G.rect(20.0, t, x - 10.0, Z_BOX) for x in feet_x])
    rib_y = (Y_RING_BACK, Y_RACK_BACK)
    floor_slots = [foot_xy(x - 10.0, x + 10.0, y, t) for x in feet_x for y in rib_y]
    for p in box_parts:
        if p.name == "base_box_bottom":
            q = p.poses[0]
            p.shape = p.shape.difference(unary_union(
                [affinity.translate(g, -q.loc[0], -q.loc[1]) for g in floor_slots]))
    parts += box_parts
    parts.append(Part("base_rib", "walnut_6", rib, poses=[upright(0, y, 0) for y in rib_y],
                      note="2 identical ribs inside the box: feet in the floor slots, the rack tabs drop into "
                           "the notches on top. They also support the middle of the deck."))
    deck = G.rrect(L, W, 2.0, -L / 2, -W / 2).difference(unary_union(slots))
    parts.append(Part("base_deck_felt", FELT_KEY, deck, poses=[flat(0, 0, Z_DECK)],
                      note="Felt-green top; glue on the box. Slots for the rack and cue-cradle tabs."))
    return parts


def name_plate():
    W, Hh = 250.0, 26.0
    plate = G.rrect(W, Hh, 3.0)
    holes = unary_union([G.circle(7.0, Hh / 2, 1.0, 20), G.circle(W - 7.0, Hh / 2, 1.0, 20)])
    txt = G.text(PLATE_TEXT, "serif_bold", 7.5, W / 2, Hh / 2 - 3.75, "center", 0.6, W - 36)
    eng = unary_union([txt, G.border_line(W, Hh, 2.0, 0.5, r=2.0)])
    y_front = -BOX[1] / 2
    z0 = Z_BOX + (BOX[2] - Hh) / 2
    p = Part("name_plate", "acrylic_gold_3", plate.difference(holes), engrave=eng, engrave_render="eng_dark",
             poses=[upright(-W / 2, y_front, z0)],
             note="Gold mirror acrylic (Ponoko), REVERSE-engraved: engrave the mirror backing on the BACK face "
                  "(mirror the engraving layer) so the text shows the dark walnut. Stick centred on the base "
                  "front with the VHB strip, then press the 2 brass escutcheon pins through the end holes.")
    pins = Component("plate_pin_head", "cyl", (1.7, 1.4), "brass",
                     [Pose((x, y_front - tSPOT, z0 + Hh / 2), (90, 0, 0)) for x in (-W / 2 + 7, W / 2 - 7)])
    return p, pins


# ------------------------------------------------------------------ cue
def cue_h(u):
    return CUE_TIP_H + (CUE_BUTT_H - CUE_TIP_H) * u / CUE_L


def cue_profile(u0, u1, n=24):
    us = [u0 + (u1 - u0) * i / n for i in range(n + 1)]
    top = [(u, cue_h(u) / 2) for u in us]
    bot = [(u, -cue_h(u) / 2) for u in reversed(us)]
    return Polygon(top + bot)


def cue_parts():
    rz = CUE_RZ
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    # back layer origin so the 2-layer cue is centred on the tip point line
    loc_back = (CUE_TIP_XY[0] - tM6 * s, CUE_TIP_XY[1] + tM6 * c)
    loc_front = CUE_TIP_XY
    parts = []
    for tag, loc, j in (("front", loc_front, CUE_JOINT[0]), ("back", loc_back, CUE_JOINT[1])):
        pose = Pose((loc[0], loc[1], CUE_ZC), (90, 0, rz))
        # shaft with a rounded tip
        h0 = cue_h(0)
        shaft = cue_profile(h0 / 2, j).union(G.circle(h0 / 2, 0, h0 / 2, 24))
        butt = cue_profile(j, CUE_L)
        eng = None
        if tag == "front":
            rings = [G.rect(1.2, 30, j + 3, -15), G.rect(1.2, 30, j + 6, -15),
                     G.rect(1.6, 30, CUE_L - 14, -15)]
            # long point inlay line (classic cue "points")
            pts = Polygon([(j + 14, 0), (j + 70, cue_h(j + 70) / 2 - 2.2), (j + 70, -cue_h(j + 70) / 2 + 2.2)])
            pts = G.ring(pts, pts.buffer(-0.7, join_style="mitre"))
            eng = unary_union(rings + [pts]).intersection(butt.buffer(-1.0))
        parts.append(Part(f"cue_shaft_{tag}", "birch_6", shaft, poses=[pose],
                          note=f"Cue shaft, {tag} layer. Glue to the matching butt piece and to the other layer."))
        parts.append(Part(f"cue_butt_{tag}", "walnut_6", butt, engrave=eng, poses=[pose],
                          note=f"Cue butt, {tag} layer" + (" (engraved rings face out)." if eng else ".")
                               + " The two layers' joints are staggered so the glued cue is stiff."))
    # cradles
    cradle_parts_, slots, cr_poses = [], [], []
    for i, u in enumerate(CRADLE_AT):
        # the two layers meet on the plane through CUE_TIP_XY: that is the cue centre line
        mx, my = CUE_TIP_XY[0] + u * c, CUE_TIP_XY[1] + u * s
        z_notch = CUE_ZC - cue_h(u) / 2
        nw = 2 * tM6 + 0.6
        top = z_notch + 7.0
        body = G.rrect(CRADLE_W, top - Z_TOP, 4.0, -CRADLE_W / 2, Z_TOP)
        body = body.union(G.rect(CRADLE_W, 6, -CRADLE_W / 2, Z_TOP))
        notch = G.rect(nw, 40, -nw / 2, z_notch)
        tab = G.rect(14.0, Z_TOP - Z_BOX_FLOOR, -7.0, Z_BOX_FLOOR)
        g = unary_union([body.difference(notch), tab])
        # pose: rot (90, 0, rz + 90): local u -> (-s, c), thickness -> (c, s)
        loc = (mx - tM6 / 2 * c, my - tM6 / 2 * s)
        cr_poses.append(Pose((loc[0], loc[1], 0), (90, 0, rz + 90)))
        m = rz_map(loc, rz + 90)
        quad = Polygon([m(-7 - SC / 2, -SC / 2), m(7 + SC / 2, -SC / 2),
                        m(7 + SC / 2, tM6 + SC / 2), m(-7 - SC / 2, tM6 + SC / 2)])
        slots.append(quad)
        cradle_parts_.append(Part(f"cue_cradle_{i + 1}", "birch_6", g, poses=[cr_poses[-1]],
                                  note="Cue rest; tab through the deck to the base floor."))
    parts += cradle_parts_
    butt_end = (CUE_TIP_XY[0] + CUE_L * c, CUE_TIP_XY[1] + CUE_L * s)
    bumper = Component("cue_bumper", "cyl", (6.0, 3.0), "rubber",
                       [Pose((butt_end[0], butt_end[1], CUE_ZC), (0, 90, rz))])
    return parts, slots, bumper


# ------------------------------------------------------------------ product
@product
def billiards_rack():
    fixkit_post.reset(SLUG)
    fixkit_post.tints(SLUG, {FELT_KEY: ((0.004, 0.07, 0.02), 0.75, 0.0)})
    rack, balls, S_out, outer, tab_xs, tab_w = rack_parts()
    cue, cradle_slots, bumper = cue_parts()
    slots = []
    for x in tab_xs:
        slots.append(foot_xy(x - tab_w / 2, x + tab_w / 2, Y_RING_BACK, tW6))
        slots.append(foot_xy(x - tab_w / 2, x + tab_w / 2, Y_RACK_BACK, tW6))
    slots += cradle_slots
    parts = base_parts(slots, tab_xs, tab_w) + rack + ball_parts(balls) + cue
    plate, pins = name_plate()
    parts.append(plate)
    comps = [pins, bumper]

    # sheet-size check (305 x 508 mm, either orientation)
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        a, b = sorted((x1 - x0, y1 - y0))
        if a > SHEET[0] or b > SHEET[1]:
            raise ValueError(f"{p.name} {x1 - x0:.0f} x {y1 - y0:.0f} mm exceeds the {SHEET} sheet")

    top_z = outer.bounds[3]
    pw, pd, _ = PLINTH
    rack_w = outer.bounds[2] - outer.bounds[0]
    summary = (f"Billiards rack trophy, {pw:.0f} x {pd:.0f} mm footprint, {top_z:.0f} mm tall "
               f"({pw / 25.4:.1f} x {pd / 25.4:.1f} x {top_z / 25.4:.1f} in). A {rack_w:.0f} mm walnut and "
               f"birch triangle rack holds 15 UV-printed acrylic balls ({D:.0f} mm discs, solids and stripes "
               f"with number spots) standing on edge in slotted birch shelves. A laminated "
               f"birch/walnut cue lies on two cradles in front, all on a finger-jointed walnut base with a "
               f"green acrylic deck. Gold mirror front plate: {PLATE_TEXT}.")
    fulfil = """

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| UV-print + cut the 15 white acrylic balls (one fixed layout, $50 setup once) | Pololu | The ball sheet never changes, so it can be printed in batches. |
| Cut + engrave walnut 6 mm, birch 6 / 3 mm, the green deck and the gold mirror plate | Ponoko | Pololu has no walnut or colour acrylic. Off the laser finished: no stain, paint or sanding. |
| Hardware bag: 2 brass escutcheon pins, 1 black rubber bumper 12 mm, 4 felt pads, wood glue 10 ml, VHB strip for the plate | Hardware supplier (McMaster-Carr / Amazon) drop-ships, or the fabricator stocks pre-made bags | All standard catalogue items. |
| Glue the base box, rack rings, cue layers and ball layers; slot everything together | Customer | About 2 h including clamp time. Wood glue + CA gel; clamps or heavy books. |
| Personalise the plate text, re-run the generator, send files | Andrew | ~5 min per order (edit PLATE_TEXT, `python run_kits.py billiards-rack`, upload SVGs). |

**Still needs Andrew's hands:** (1) the per-order text edit + upload, (2) pairing the hardware bag and the two vendors' parcels.
Ideas to remove them: (1) a website form that writes PLATE_TEXT into the generator and emails the SVGs to the fabricator; (2) have Pololu print a batch of ball sheets ahead and ship them to Ponoko (or to a packer) so one box ships.
"""
    n_pieces = sum(p.qty for p in parts)
    return Product(
        SLUG, "Billiards Rack Trophy (Eight Ball)", 139, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=[
            "2 x brass escutcheon pin #18 x 1/2 in (round head) for the name plate",
            "1 x black rubber bumper, 12 mm dia x 3 mm, self-adhesive (cue butt cap)",
            "4 x 10 mm self-adhesive felt pads under the base",
            "Wood glue (Titebond II), about 10 ml, for the base box, rack rings and cue layers",
            "1 x 3M VHB strip 15 x 200 mm for the name plate",
        ],
        assembly=[
            "Peel the masking film off the green deck and the back of the 15 printed balls.",
            "Base: glue the five walnut panels into a box (the fingers interlock; the bottom panel goes inside "
            "the walls). Glue the box centred on the birch plinth. Weigh down for 30 minutes.",
            "Glue the green deck on top of the box, flush all round. Before the glue sets, push the rack and "
            "cradle tabs dry through the deck slots so everything lines up; pull them out again.",
            "Rack: glue the two birch spacer rings onto the back of the walnut front ring, then the walnut back "
            "panel behind them, all edges flush and the base tabs of front and back panel lined up. Clamp or "
            "weigh down for 1 hour.",
            "Shelves: push shelf 1 (longest) through the opening and its tabs into the lowest slots in the back "
            "panel; it rests on the bottom of the frame. Fit shelves 2 to 5 the same way, longest to shortest. "
            "A drop of wood glue in each back slot keeps them square.",
            "Pegs: press the small birch pegs into the narrow slots between the ball slots on every shelf.",
            "Stand the balls in the rack, tab down in the shelf slots, in order: 1 at the top, 2-3, 4-6, 7-10 "
            "and 11-15 on the bottom shelf.",
            "Push the rack's four tabs down through the deck slots at the back until the rack sits on the deck.",
            "Cue: glue the birch shaft and walnut butt of each layer end to end, then glue the two layers face "
            "to face (engraved rings out, joints staggered). Stick the rubber bumper on the butt end.",
            "Push the two cue cradles into their deck slots and lay the cue in the notches, tip to the left.",
            "Stick the gold name plate centred on the base front with the VHB strip and press the two brass pins through its end "
            "holes. Stick the felt pads under the plinth.",
        ],
        sample_text=PLATE_TEXT,
        personalization="Name plate: event, title and year (one line, up to ~34 characters; edit PLATE_TEXT). "
                        "Ball colours are a table (BALL_INK) if a league uses other colours (new UV layout).",
        process_notes=(
            "AUDIT FIX 2026-10-29 (audit 2 #48): the balls were 45 pieces in 8 colour acrylics (incl. maroon, "
            "not stocked) + white + white/black engraving plastic. Each ball is now ONE white acrylic 3 mm disc "
            "UV-printed with its colour, stripe, white spot and number: all 15 on one fixed layout ($50 setup "
            "once, Pololu). The balls are 3 mm thick instead of 7.6 mm (flatter in the rack). Maple -> birch "
            "(spacer rings, shelves, pegs, plinth, cue shaft, cradles); the gold/black plastic plate -> gold mirror "
            "acrylic, reverse-engraved; the felt-green deck is Ponoko stock green. Ponoko acrylic colours: green "
            "and gold mirror (2). Vendor split: Pololu UV-prints and cuts the 15 white balls (UV print is only "
            "at Pololu). Ponoko cuts the walnut (Pololu has no walnut), the birch (same order), the green deck "
            "and the gold mirror plate. No paint, stain or solvent work. "
            f"Price ${139} is a retail guess. "
            f"{n_pieces} laser pieces in total, 15 of them balls; the pegs "
            "(5 x 15 mm) are small, so a test cut of one shelf + one ball + one peg is worth doing to "
            "confirm the 3 mm acrylic tab fits the 3.15 mm shelf slot snugly. The balls are flat 44 mm "
            "discs (a real ball is 57 mm) so the rack fits Pololu's 305 x 508 mm sheet; the rack front ring "
            "is the largest part." + fulfil),
    )
