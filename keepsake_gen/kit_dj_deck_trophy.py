"""Advanced flat-pack kit: DJ turntable trophy ("BEAT BATTLE 2026 — 1ST PLACE").

Concept: 09_Ideabook/concepts/round5/33-dj-deck.png (round5/PROMPT.md concept 33).

A layered walnut / birch / black-acrylic DJ deck on a walnut plinth with bracket feet.
FIX 2026-10-29 (audit 1 #31): the 6 mm black acrylic parts are now 2 x 3 mm Ponoko black layers, maple ->
birch, the Rowmark plate -> engraved birch plate. Old module: _replaced/kit_dj_deck_trophy_pre_fix.py.

Build (world Z up, -Y toward the viewer, mm, deck centred on the origin):

  PLINTH      walnut 6 top plate carried by 4 walnut 6 walls (front/back/2 sides) with bracket-foot
              cut-outs; the wall tabs come through slots in the top plate (real box-joint ends on
              top). Engraved birch name plate screwed to the front wall with 2 brass screws.
  DECK        gloss-black acrylic floor (2 x 3 mm, black stripe), 3 solid birch 6 plates (light band),
              walnut 6 top plate. The spindle and the tone-arm pivot pin pass through the birch
              plates down to the floor.
  PLATTER     a 176 mm (7 in single) black acrylic "record" with engraved grooves and a centre
              label, on a gold mirror acrylic stripe disc and a black acrylic base disc (each black disc = 2 x 3 mm). A 626 ball
              bearing pressed into the base disc lets it really spin on the fixed 6 mm brass spindle.
  TONE-ARM    flat birch 6 S-arm with headshell and finger lift, black cartridge block, swinging on a
              6 mm brass pin over a walnut / black / walnut / birch pivot stack, 3-disc counterweight
              on the rear stub, black cap glued on the pin.
  KNOBS       2 dials: walnut + black discs with a gold mirror cap, turning on 3 mm brass pins, with
              engraved dial ticks on the deck.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import geom as G
import model
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "dj-deck-trophy"
PRICE = 129        # old price kept (2026-10-29 policy: loses money at estimated rates); see process_notes

# ------------------------------------------------------------------ extra materials
# FIX 2026-10-29 (audit 1 #31): no 6 mm coloured sheet. Every black part is 3 mm Ponoko stock black
# cast acrylic; the 6 mm black parts of the old build are now two 3 mm layers glued together.
model.MATERIALS.setdefault("acrylic_black_3", dict(
    t=3.0, label='Cast acrylic, gloss black 3 mm (1/8"), Ponoko stock colour', render="black_metal", laser=True))
BLK = "acrylic_black_3"

tW6, tM6, tG3, tRM = T("walnut_6"), T("birch_6"), T("acrylic_gold_3"), T("birch_3")
tB6 = 2 * T(BLK)          # a black "6 mm" layer = 2 x 3 mm black acrylic

PLATE_TEXT = "BEAT BATTLE 2026 — 1ST PLACE"
LABEL_LINES = ("BEAT BATTLE", "2026")

# ------------------------------------------------------------------ key dimensions
PL_W, PL_D = 290.0, 240.0          # plinth top plate
OV = 4.0                           # top plate overhang past the walls
WALL_H = 40.0                      # plinth wall height (below the top plate)
FOOT_CUT = 8.0                     # bracket-foot recess height
FOOT_W = 30.0                      # foot width at the floor

DK_W, DK_D = 262.0, 214.0          # deck (birch band plates + walnut top)
FLOOR_INSET = 2.0                  # black floor inset (reveal) per side
FRAME = 22.0                       # (old hollow-frame width, unused since the FIX)
N_FRAMES = 3

REC_C = (-29.0, 4.0)               # platter centre
REC_R = 88.0                       # 176 mm = 7 in single
PIVOT = (95.0, 60.0)               # tone-arm pivot
KNOBS = [(100.0, -28.0), (88.0, -70.0)]
KNOB_R = (13.0, 12.5, 11.5)        # walnut, black, gold cap

PIN_D, PIN_PRESS, PIN_CLEAR = 6.0, 5.9, 6.4
KPIN_D, KPIN_PRESS, KPIN_CLEAR = 3.0, 2.9, 3.3
BEARING_OD, BEARING_ID, BEARING_W = 19.0, 6.0, 6.0      # 626ZZ
WASHER = (12.0, 1.6)                                     # M6 DIN 125: 6.4 x 12 x 1.6

# ------------------------------------------------------------------ z stack
Z_PL_TOP = WALL_H                  # plinth top plate bottom
Z_FLOOR = Z_PL_TOP + tW6           # black floor bottom
Z_FRAMES = [Z_FLOOR + tB6 + i * tM6 for i in range(N_FRAMES)]
Z_DTOP = Z_FRAMES[-1] + tM6        # walnut deck-top bottom
Z_DECK = Z_DTOP + tW6              # deck top surface
Z_PLAT = Z_DECK + WASHER[1]        # platter base disc bottom (rides on the bearing)
Z_GOLD = Z_PLAT + tB6
Z_REC = Z_GOLD + tG3
Z_REC_TOP = Z_REC + tB6
PIVOT_STACK = [("walnut_6", 22.0), (BLK + "#2", 19.0), ("walnut_6", 16.0), ("birch_6", 12.0)]
Z_ARM = Z_DECK + sum((tB6 if m.endswith("#2") else T(m)) for m, _ in PIVOT_STACK)
Z_ARM_TOP = Z_ARM + tM6
Z_CART = Z_ARM - tB6               # cartridge hangs under the headshell
SPINDLE_L = 50.0
PIVOT_PIN_L = 60.0

FULFILMENT = """
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave the birch parts (birch ply 6 x 2 sheets: 3 band plates, tone-arm, pivot ring, counterweight disc; birch 3 offcut: name plate) | Pololu | Send the birch `.svg` files. Laser edges are the finish: no sanding, stain, paint or glue at our end. |
| Cut + engrave the walnut and coloured acrylic (solid walnut 6.4 x 2 sheets, black cast acrylic 3 mm x 2 sheets, gold mirror acrylic 3 mm x 1 small) | Ponoko | Same files, Ponoko uploader colours. Engrave all faces as drawn (top face). Leave the acrylic masking film on. |
| Pack the boards + glue bag + printed QR assembly card | Fabricator | Leave parts tabbed in the sheets so the small discs don't get lost. |
| Hardware bag: 626ZZ bearing, M6 washer, 6 mm brass rod 50 + 60 mm, 2 x 3 mm brass rod 16 mm, 2 brass #4 x 3/8 in screws, 4 felt pads, wood glue, CA gel | Hardware supplier (drop-ship) or fabricator stock | All standard catalog items. The brass rods need cutting to length: order them cut-to-length (McMaster-type suppliers do this) or substitute stainless ISO 2338 dowel pins 6 x 50 / 6 x 60 / 3 x 16, which are stock lengths. |
| Personalised text (name plate, record label) | Andrew -> fabricator | Edit PLATE_TEXT / LABEL_LINES at the top of `kit_dj_deck_trophy.py`, run `python run_kits.py dj-deck-trophy`, send the 2 changed SVGs. Only per-order touch; remove it with an order form that fills the text and runs the generator. |
| Glue the layer stacks, press the bearing, set the pins | Customer | About 1 h plus clamp time; instructions below. |
| First article / test cut | Andrew (once) | Check the 19.0 mm bearing bore in the black acrylic (snug press, CA as backup), the 5.9 mm press holes for the brass pins in walnut, and the 6.55 mm plinth slots on real stock. After that no hands-on step remains. |
"""


# ------------------------------------------------------------------ helpers
def disc(cx, cy, r, res=128):
    return G.circle(cx, cy, r, res)


def ring_line(cx, cy, r, w, res=192):
    return disc(cx, cy, r + w / 2, res).difference(disc(cx, cy, r - w / 2, res))


def _tmat(mat):
    return tB6 if mat.endswith("#2") else T(mat)


def _shift(pose, d):
    """Pose moved d mm along the part's own +Z (thickness) axis (Blender XYZ euler, R = Rz Ry Rx)."""
    rx, ry, rz = (math.radians(a) for a in pose.rot)
    v = (0.0, -math.sin(rx), math.cos(rx))
    v = (v[0] * math.cos(ry) + v[2] * math.sin(ry), v[1], -v[0] * math.sin(ry) + v[2] * math.cos(ry))
    v = (v[0] * math.cos(rz) - v[1] * math.sin(rz), v[0] * math.sin(rz) + v[1] * math.cos(rz), v[2])
    x, y, z = pose.loc
    return Pose((x + v[0] * d, y + v[1] * d, z + v[2] * d), pose.rot)


def black2(name, shape, poses, note, engrave=None):
    """A black '6 mm' part as two 3 mm black acrylic layers glued face to face. With engraving, the
    top layer is its own (engraved) part and the lower layer a plain twin."""
    t = T(BLK)
    if engrave is None:
        return [Part(name, BLK, shape, poses=[q for p in poses for q in (p, _shift(p, t))],
                     note=note + " Two identical 3 mm black layers: glue them face to face (CA gel dots).")]
    return [Part(name + "_under", BLK, shape, poses=list(poses),
                 note="Plain lower layer under '" + name + "' (glue face to face)."),
            Part(name, BLK, shape, engrave=engrave, poses=[_shift(p, t) for p in poses], note=note)]


# ------------------------------------------------------------------ plinth
def wall_shape(L, tab_centres):
    """Wall in its own frame: x 0..L, y 0..WALL_H, tabs up through the top plate,
    bracket-foot recess along the bottom."""
    body = G.rect(L, WALL_H)
    tabs = [G.rect(30.0, tW6, c - 15.0, WALL_H) for c in tab_centres]
    a, b = FOOT_W, L - FOOT_W
    recess = Polygon([(a, -1), (b, -1), (b, 0), (b - FOOT_CUT, FOOT_CUT), (a + FOOT_CUT, FOOT_CUT), (a, 0)])
    return unary_union([body] + tabs).difference(recess)


FW_L = PL_W - 2 * OV                       # front/back wall length
SW_L = PL_D - 2 * OV - 2 * tW6             # side wall length (between front and back)
FW_TABS = (50.0, FW_L / 2, FW_L - 50.0)
SW_TABS = (55.0, SW_L - 55.0)

PLATE_W, PLATE_H = 214.0, 22.0
PLATE_Z = FOOT_CUT + (WALL_H - FOOT_CUT - PLATE_H) / 2
SCREW_DX = 7.5                             # screw centres from the plate ends


def plinth_parts():
    x0, y0 = -PL_W / 2, -PL_D / 2
    # front wall: occupies y = y0+OV .. y0+OV+t ; back wall mirrored
    yf_back = y0 + OV + tW6
    yb_back = -y0 - OV
    xw = x0 + OV
    sc = SLOT_CLEARANCE
    slots = []
    for c in FW_TABS:      # slots in plate-local coords (origin at the plate's lower-left)
        for ys in (OV, PL_D - OV - tW6):
            slots.append(G.rect(30.0 + sc, tW6 + sc, OV + c - 15.0 - sc / 2, ys - sc / 2))
    for c in SW_TABS:
        for xs in (OV, PL_W - OV - tW6):
            slots.append(G.rect(tW6 + sc, 30.0 + sc, xs - sc / 2, OV + tW6 + c - 15.0 - sc / 2))
    top = G.rrect(PL_W, PL_D, 3.0).difference(unary_union(slots))

    front = wall_shape(FW_L, FW_TABS)
    px0 = (FW_L - PLATE_W) / 2
    pilots = unary_union([G.circle(px0 + dx, PLATE_Z + PLATE_H / 2, 1.0, 24)
                          for dx in (SCREW_DX, PLATE_W - SCREW_DX)])
    front = front.difference(pilots)
    back = wall_shape(FW_L, FW_TABS)
    side = wall_shape(SW_L, SW_TABS)

    return [
        Part("plinth_top", "walnut_6", top, poses=[flat(x0, y0, Z_PL_TOP)],
             note="Plinth top. The 10 wall tabs come up through its slots flush with the top "
                  "(box-joint look). The deck is glued in the middle."),
        Part("plinth_front", "walnut_6", front, poses=[upright(xw, yf_back, 0)],
             note="Front wall with bracket feet; 2 x 2 mm pilot holes for the name-plate screws."),
        Part("plinth_back", "walnut_6", back, poses=[upright(xw, yb_back, 0)],
             note="Back wall with bracket feet."),
        Part("plinth_side", "walnut_6", side,
             poses=[Pose((xw, yf_back, 0), (90, 0, 90)), Pose((-xw - tW6, yf_back, 0), (90, 0, 90))],
             note="2 identical side walls; they fit between the front and back walls."),
    ]


def name_plate():
    w, h = PLATE_W, PLATE_H
    txt = G.text(PLATE_TEXT, "sans_bold", 7.0, w / 2, h / 2 - 3.5, "center", 0.6, w - 2 * 17)
    holes = unary_union([G.circle(dx, h / 2, 1.7, 24) for dx in (SCREW_DX, w - SCREW_DX)])
    border = G.border_line(w, h, 1.4, 0.4, r=1.0)
    shape = G.rrect(w, h, 1.5).difference(holes)
    return Part("name_plate", "birch_3", shape, engrave=unary_union([txt, border]),
                poses=[upright(-w / 2, -PL_D / 2 + OV, PLATE_Z)],
                note="Light birch plate, engraved dark (reads clearly on the walnut wall). "
                     "Screw to the plinth front with the 2 brass round-head screws.")


# ------------------------------------------------------------------ deck
def deck_top_engrave():
    hw, hd = DK_W / 2, DK_D / 2
    marks = []
    # box-joint style end marks along the edges near each corner
    for sx in (-1, 1):
        for sy in (-1, 1):
            for off in (8.0, 26.0):
                # along the front/back edge: 6 x 2.8 mark, 1.2 mm in from the edge
                x = sx * (hw - off) - (6.0 if sx > 0 else 0.0)
                y = (hd - 4.0) if sy > 0 else (-hd + 1.2)
                marks.append(G.rect(6.0, 2.8, x, y))
                # along the side edge
                yy = sy * (hd - off) - (6.0 if sy > 0 else 0.0)
                xx = (hw - 4.0) if sx > 0 else (-hw + 1.2)
                marks.append(G.rect(2.8, 6.0, xx, yy))
    # dial ticks around each knob (-135..+135 deg, 7 ticks) + an arc
    for kx, ky in KNOBS:
        for i in range(7):
            a = math.radians(90 + 135 - i * 45)
            r0, r1 = KNOB_R[0] + 2.5, KNOB_R[0] + (6.5 if i in (0, 3, 6) else 5.0)
            marks.append(G.line_rect(kx + r0 * math.cos(a), ky + r0 * math.sin(a),
                                     kx + r1 * math.cos(a), ky + r1 * math.sin(a), 0.7))
    # tone-arm rest ring on the deck around the pivot base
    marks.append(ring_line(*PIVOT, 25.0, 0.5))
    return unary_union(marks)


def deck_parts():
    outer = G.rrect(DK_W, DK_D, 3.0, -DK_W / 2, -DK_D / 2)
    fw, fd = DK_W - 2 * FLOOR_INSET, DK_D - 2 * FLOOR_INSET
    floor = G.rrect(fw, fd, 2.0, -fw / 2, -fd / 2)
    # FIX: the band layers are solid plates (the hidden centre opening and the separate pin posts cost
    # more laser time than the birch they saved); the pins pass through 6.4 mm clearance holes.
    pin_clear = unary_union([G.circle(*REC_C, PIN_CLEAR / 2, 32), G.circle(*PIVOT, PIN_CLEAR / 2, 32)])
    frame = outer.difference(pin_clear)
    top_holes = unary_union([G.circle(*REC_C, PIN_PRESS / 2, 32), G.circle(*PIVOT, PIN_PRESS / 2, 32)]
                            + [G.circle(x, y, KPIN_PRESS / 2, 24) for x, y in KNOBS])
    top = outer.difference(top_holes)
    return black2("deck_floor_black", floor, [flat(0, 0, Z_FLOOR)],
                  "Gloss-black floor: the black stripe under the birch band. The two brass pins stand on it.") + [
        Part("deck_band_birch", "birch_6", frame, poses=[flat(0, 0, z) for z in Z_FRAMES],
             note="3 identical birch plates = the light band. The two brass pins pass through their holes."),
        Part("deck_top", "walnut_6", top, engrave=deck_top_engrave(), poses=[flat(0, 0, Z_DTOP)],
             note="Walnut deck top: 5.9 mm press holes for the spindle and the arm pin, 2.9 mm for the "
                  "knob pins. Engraved corner marks and knob dial ticks."),
    ]


# ------------------------------------------------------------------ platter / record
def record_engrave():
    cx, cy = REC_C
    rings = []
    r = 31.0
    i = 0
    while r < REC_R - 3.0:
        if i % 9 != 8:                      # every 9th groove left out = track gap
            rings.append(ring_line(cx, cy, r, 0.4))
        r += 1.7
        i += 1
    rings.append(ring_line(cx, cy, REC_R - 1.6, 0.5))       # lead-in edge
    rings.append(ring_line(cx, cy, 27.0, 0.7))              # label edge
    lab = [G.text(LABEL_LINES[0], "sans_bold", 4.2, cx, cy + 9.0, "center", 0.3, 40.0),
           G.text(LABEL_LINES[1], "sans_bold", 4.2, cx, cy - 13.2, "center", 0.6, 40.0),
           G.line_rect(cx - 14, cy + 6.2, cx + 14, cy + 6.2, 0.4),
           G.line_rect(cx - 14, cy - 6.2, cx + 14, cy - 6.2, 0.4)]
    return unary_union(rings + lab)


def platter_parts():
    cx, cy = REC_C
    rec = disc(cx, cy, REC_R, 192)
    return black2("platter_base", rec.difference(G.circle(cx, cy, BEARING_OD / 2, 64)), [flat(0, 0, Z_PLAT)],
                  "Platter base: the 626 bearing presses into the 19 mm bore of both layers (CA if loose).") + [
        Part("platter_gold", "acrylic_gold_3", rec.difference(G.circle(cx, cy, 6.0, 48)),
             poses=[flat(0, 0, Z_GOLD)],
             note="Gold mirror stripe disc. The 12 mm hole clears the bearing's inner race."),
    ] + black2("record", rec.difference(G.circle(cx, cy, 3.5, 32)), [flat(0, 0, Z_REC)],
               "The 'record': engraved grooves and centre label on the top face. "
               "Glue the platter discs together with CA dots, holes aligned.", engrave=record_engrave())


# ------------------------------------------------------------------ tone-arm
def _unit(dx, dy):
    n = math.hypot(dx, dy)
    return dx / n, dy / n


ARM_PTS = [PIVOT, (89.0, 33.0), (68.0, 2.0), (38.0, -20.0)]
U0 = _unit(ARM_PTS[0][0] - ARM_PTS[1][0], ARM_PTS[0][1] - ARM_PTS[1][1])   # pivot -> rear
STUB_L = 44.0
CW_DIST = [24.0, 24.0 + tB6, 24.0 + tB6 + tM6]                            # counterweight faces
CW_MATS = [BLK + "#2", "birch_6", "walnut_6"]
CW_R = 12.0
STUB_W = 8.0


def headshell():
    (x2, y2), (x3, y3) = ARM_PTS[-2], ARM_PTS[-1]
    d = math.degrees(math.atan2(y3 - y2, x3 - x2)) - 18.0          # headshell offset angle
    hs = G.rrect(24.0, 13.0, 2.0, -2.0, -6.5)
    lift = Polygon([(8, 6), (16, 6), (19, 13), (14, 13)])          # finger lift
    hs = unary_union([hs, lift]).buffer(0.6).buffer(-0.6)
    cart = G.rrect(14.0, 9.0, 1.0, 6.0, -4.5)
    hs = affinity.translate(affinity.rotate(hs, d, origin=(0, 0)), x3, y3)
    cart = affinity.translate(affinity.rotate(cart, d, origin=(0, 0)), x3, y3)
    return hs, cart


def arm_parts():
    px, py = PIVOT
    path = LineString(ARM_PTS).buffer(3.5, quad_segs=8)
    stub_end = (px + U0[0] * STUB_L, py + U0[1] * STUB_L)
    stub = LineString([PIVOT, stub_end]).buffer(STUB_W / 2, cap_style="flat")
    hub = disc(px, py, 9.0, 64)
    hs, cart = headshell()
    arm = unary_union([path, stub, hub, hs]).difference(G.circle(px, py, PIN_CLEAR / 2, 32))
    arm = arm.buffer(0.5).buffer(-0.5)
    arm = arm.difference(G.circle(px, py, PIN_CLEAR / 2, 32))
    eng = LineString(ARM_PTS[1:]).buffer(0.35)          # centre line on the arm
    parts = [Part("tone_arm", "birch_6", arm, engrave=eng.intersection(arm.buffer(-1.0)),
                  poses=[flat(0, 0, Z_ARM)],
                  note="Birch tone-arm, swings on the 6 mm pin (6.4 mm hole). Do not glue it.")]
    parts += black2("cartridge", cart, [flat(0, 0, Z_CART)],
                    "Black cartridge block: glue under the headshell. It clears the record by 2.6 mm.")
    z = Z_DECK
    for i, (mat, r) in enumerate(PIVOT_STACK):
        shp = disc(px, py, r, 96).difference(G.circle(px, py, PIN_CLEAR / 2, 32))
        nt = "Tone-arm pivot base layer, glued to the deck (bottom to top 1-4)."
        if mat.endswith("#2"):
            parts += black2(f"pivot_ring_{i + 1}", shp, [flat(0, 0, z)], nt)
        else:
            parts.append(Part(f"pivot_ring_{i + 1}", mat, shp, poses=[flat(0, 0, z)], note=nt))
        z += _tmat(mat)
    parts.append(Part("pivot_cap", BLK, disc(px, py, 7.0, 48).difference(G.circle(px, py, 3.05, 32)),
                      poses=[flat(0, 0, Z_ARM_TOP)],
                      note="Glue to the top of the pin only (CA), not to the arm."))
    # counterweight discs (upright, perpendicular to the stub)
    slot = G.rect(STUB_W + SLOT_CLEARANCE, tM6 + SLOT_CLEARANCE,
                  -(STUB_W + SLOT_CLEARANCE) / 2, -(tM6 + SLOT_CLEARANCE) / 2)
    th = math.degrees(math.atan2(U0[0], -U0[1]))
    zc = Z_ARM + tM6 / 2
    for i, (mat, dist) in enumerate(zip(CW_MATS, CW_DIST)):
        loc = (px + U0[0] * dist, py + U0[1] * dist, zc)
        shp = disc(0, 0, CW_R, 96).difference(slot)
        nt = "Counterweight disc: slides onto the arm's rear stub (1 black, 2 birch, 3 walnut from the pivot). Glue."
        if mat.endswith("#2"):
            parts += black2(f"counterweight_{i + 1}", shp, [Pose(loc, (90, 0, th))], nt)
        else:
            parts.append(Part(f"counterweight_{i + 1}", mat, shp, poses=[Pose(loc, (90, 0, th))], note=nt))
    return parts


# ------------------------------------------------------------------ knobs
def knob_parts():
    out = []
    z = Z_DECK
    for i, (mat, r) in enumerate(zip(("walnut_6", BLK + "#2"), KNOB_R[:2])):
        shp = disc(0, 0, r, 96).difference(G.circle(0, 0, KPIN_CLEAR / 2, 24))
        poses = [flat(x, y, z) for x, y in KNOBS]
        if mat.endswith("#2"):
            out += black2("knob_black", shp, poses, "Knob layer (one per knob): turns on the 3 mm brass pin.")
        else:
            out.append(Part("knob_walnut", mat, shp, poses=poses, note="Knob layer (x2): turns on the 3 mm brass pin."))
        z += _tmat(mat)
    cap_eng = G.line_rect(0, 1.5, 0, KNOB_R[2] - 2.0, 1.0)
    out.append(Part("knob_cap_gold", "acrylic_gold_3", disc(0, 0, KNOB_R[2], 96), engrave=cap_eng,
                    poses=[flat(x, y, z) for x, y in KNOBS],
                    note="Gold mirror cap (x2) with the pointer line; glue on the black knob layer."))
    return out


# ------------------------------------------------------------------ hardware (3D)
def components():
    cx, cy = REC_C
    px, py = PIVOT
    c = [
        Component("spindle_pin_6x50", "cyl", (PIN_D / 2, SPINDLE_L), "brass",
                  [Pose((cx, cy, Z_FLOOR + tB6))]),
        Component("pivot_pin_6x60", "cyl", (PIN_D / 2, PIVOT_PIN_L), "brass",
                  [Pose((px, py, Z_FLOOR + tB6))]),
        Component("m6_washer", "cyl", (WASHER[0] / 2, WASHER[1]), "brushed_alu",
                  [Pose((cx, cy, Z_DECK))]),
        Component("bearing_626zz", "cyl", (BEARING_OD / 2 - 0.05, BEARING_W - 0.1), "brushed_alu",
                  [Pose((cx, cy, Z_PLAT + 0.05))]),
        Component("knob_pin_3x16", "cyl", (KPIN_D / 2, 16.0), "brass",
                  [Pose((x, y, Z_DTOP)) for x, y in KNOBS]),
    ]
    px0 = -PLATE_W / 2
    yfront = -PL_D / 2 + OV - tRM
    c.append(Component("plate_screw_head", "cyl", (3.0, 1.6), "brass",
                       [Pose((px0 + dx, yfront, PLATE_Z + PLATE_H / 2), (90, 0, 0))
                        for dx in (SCREW_DX, PLATE_W - SCREW_DX)]))
    c.append(Component("felt_pad", "cyl", (5.0, 1.0), "rubber",
                       [Pose((sx * (PL_W / 2 - OV - 15), sy * (PL_D / 2 - OV - 4), -1.0))
                        for sx in (-1, 1) for sy in (-1, 1)]))
    return c


@product
def dj_deck_trophy():
    parts = plinth_parts() + [name_plate()] + deck_parts() + platter_parts() + arm_parts() + knob_parts()
    pieces = sum(p.qty for p in parts)
    total_h = Z_ARM_TOP + tB6
    summary = (f"Layered DJ turntable trophy, {PL_W:.0f} x {PL_D:.0f} mm footprint, {total_h:.0f} mm tall to the "
               f"tone-arm cap ({Z_REC_TOP:.0f} mm to the record). Walnut plinth with bracket feet and a "
               f"birch name plate reading {PLATE_TEXT}; black acrylic, birch and walnut deck "
               f"{DK_W:.0f} x {DK_D:.0f} mm; a {2 * REC_R:.0f} mm black acrylic record with engraved grooves "
               f"and label on a gold stripe really spins on a ball bearing and brass spindle; swinging birch "
               f"tone-arm; two turning dial knobs. {len(parts)} distinct parts, {pieces} pieces.")
    return Product(
        SLUG, "DJ Deck Trophy (Beat Battle)", PRICE, "award", summary, parts,
        components=components(), camera="front_3q", priority=1,
        hardware=[
            "1 x 626ZZ ball bearing, 6 x 19 x 6 mm (platter)",
            "1 x M6 flat washer DIN 125, 6.4 x 12 x 1.6 mm (under the bearing's inner race)",
            "1 x 6 mm brass round rod, 50 mm long (spindle) - or stainless dowel pin ISO 2338 6 x 50",
            "1 x 6 mm brass round rod, 60 mm long (tone-arm pivot) - or stainless dowel pin 6 x 60",
            "2 x 3 mm brass round rod, 16 mm long (knob axles) - or stainless dowel pins 3 x 16",
            "2 x #4 x 3/8 in brass round-head wood screws (name plate)",
            "4 x 10 mm self-adhesive felt pads under the plinth feet",
            "Wood glue (Titebond II), about 20 ml; medium CA gel, 5 g (acrylic-to-wood, platter discs, pin cap)",
        ],
        assembly=[
            "Peel the masking film from every acrylic part (black and gold). Each black '6 mm' part comes as two "
            "identical 3 mm discs or plates: glue each pair face to face with CA gel dots, edges flush (the record's "
            "engraved disc goes on top of its plain twin).",
            "Plinth: stand the front and back walls up and slot their top tabs into the plinth top's long-edge "
            "slots, then fit the two side walls between them (tabs into the short-edge slots). Glue the tabs and "
            "the four wall corners with wood glue; the tab ends finish flush with the top. Let it set 30 min.",
            "Screw the birch BEAT BATTLE plate onto the front wall with the 2 brass screws (the pilot holes line up "
            "with the plate holes).",
            "Deck: turn the walnut deck top face down and glue the three birch band plates onto it, edges flush. "
            "Push the spindle and pivot pins through the holes while the glue sets so the holes stay lined up, "
            "then pull them out.",
            "Glue the black acrylic floor onto the birch plates with CA gel dots, centred (2 mm black reveal all round). "
            "Turn the deck over.",
            "Tap the 50 mm brass spindle down through the deck top hole until it stops on the black floor, and the "
            "60 mm pin through the pivot hole the same way. Tap the two 3 mm pins into the small knob holes.",
            "Glue the deck onto the middle of the plinth top with CA gel dots, front edge parallel to the plate.",
            "Platter: press the 626 bearing into the black base disc's bore (a drop of CA on its outside if it is "
            "loose; keep glue out of the bearing). Glue the gold disc and then the engraved record on top, holes "
            "centred, with CA dots or acrylic cement.",
            "Drop the M6 washer over the spindle, then lower the platter onto it. Give it a spin.",
            "Tone-arm: glue the four pivot rings over the arm pin, largest (walnut) at the bottom, then black, "
            "walnut, birch. Slide the three counterweight discs onto the arm's rear stub (black next to the pivot, "
            "then birch, then walnut) and glue them. Glue the black cartridge under the headshell.",
            "Drop the arm over the pin onto the birch pivot ring and glue the small black cap to the top of the pin "
            "only (not to the arm), so the arm still swings on and off the record.",
            "Knobs: slide a walnut disc and a black disc over each knob pin and glue a gold cap on top of the black "
            "disc (not to the pin). Stick the 4 felt pads under the feet.",
        ],
        sample_text=f"Plate: {PLATE_TEXT} / record label: {' '.join(LABEL_LINES)}",
        personalization=("Name plate: event + place, one line up to ~32 characters (e.g. a DJ's name instead). "
                         "Record label: 2 short lines (event / year or name)."),
        process_notes=(
            "FIX 2026-10-29 (audit 1 #31: 8 parts of 6 mm black acrylic + Rowmark + gold mirror, none at "
            "Pololu). Every 6 mm black part (deck floor, platter base, record, cartridge, pivot ring, counterweight, "
            "knob discs) is now two 3 mm Ponoko stock black acrylic layers glued face to face (same 6 mm look; only "
            "the record's top layer is engraved). Maple -> birch (band plates, tone-arm, pivot ring, counterweight). "
            "The Rowmark gold/black plate is now an engraved birch plate (dark text on light birch, legible; the "
            "audit found gold mirror engraves pale). Cost cut without changing the look: the three hidden-centre "
            "band frames are solid birch plates now and the 6 separate pin-post discs are gone (less laser time). "
            "No paint, stain or solvent: all acrylic joints are CA gel dots.\n\n"
            "Vendor split: Pololu cuts and engraves the birch (band plates, tone-arm, pivot ring, counterweight "
            "disc, name plate), the only material it stocks for this kit. Ponoko cuts the solid walnut (plinth, "
            "deck top, pivot ring, counterweight, knobs) and the two acrylic colours, black 3 mm and gold mirror "
            "3 mm (record, platter, floor, caps), which Pololu does not stock. Hardware drop-ships from a catalog "
            "supplier. Two cut vendors are unavoidable unless the walnut becomes birch (that would change the look).\n\n"
            "Loses money at estimated rates; needs a real Ponoko/Pololu quote before repricing (50% would need $519). "
            "PRICE (costing.py rates, batch 10, Ponoko assumed equal to the Pololu rates, $10 hardware/box): the "
            "old build cost about $283 at $129 (margin -120 %). After the fix it costs about $244 + card fee: the plinth "
            "(about $57, mostly 6.4 mm cut length), the engraved record grooves (about $43 of raster) and the deck "
            "plates dominate. A 50 % margin at these unverified rates would need $519; the price stays $129. "
            "FLAG for Andrew: that is about 4x the current $129; get a real Ponoko + Pololu quote before "
            "launch (the 6.4 mm cut rate is an estimate), or decide on a simpler SKU.\n\n"
            "Every part fits the 305 x 508 mm sheet "
            "(largest: plinth top 290 x 240 mm). Sheets: walnut 6.4 x 2 (plinth top + front/back walls; deck "
            "top + side walls + small discs), birch ply 6 x 2 (3 band plates, tone-arm, pivot ring, counterweight), "
            "birch 3 offcut (plate), black cast acrylic 3 x 2 (two layers each of the deck floor, platter base, "
            "record, cartridge, knob and pivot discs), gold mirror acrylic 3 x 1 small piece (stripe disc + "
            "knob caps, ~185 x 210 mm).\n\n"
            "How it spins: the 6 mm brass spindle is pressed into the walnut deck top and passes through the "
            "birch band plates to stand on the black floor, so it cannot tilt. A 626ZZ bearing pressed into the platter's base disc "
            "rides on an M6 washer over the spindle, so the platter floats 1.6 mm above the deck and spins freely. "
            "The tone-arm swings on its own 6 mm pin and is held down by a cap glued to the pin.\n\n"
            "Engraving is all on the TOP face as drawn (no mirrored back-face files). Black acrylic engraves to a "
            "frosted grey: the record grooves are 0.4 mm lines at 1.7 mm pitch with a gap every 9th groove for "
            "'tracks'; run them as vector-engrave or high-dpi raster.\n\n"
            "Differences from the concept: the plinth face is a flat wall with bracket-foot cut-outs instead of a "
            "moulded, flared foot; the 'brass' plate is engraved birch; the deck's box-joint marks on the walnut top are engraved, while the plinth's are real "
            "tab ends; the tone-arm is a flat birch profile with a stacked counterweight instead of a turned "
            "gimbal; the record is a 7 in single (176 mm) so the deck stays within one sheet. NEEDS A TEST CUT: "
            "the 19.0 mm bearing bore and the 5.9 mm press holes.\n" + FULFILMENT),
    )
