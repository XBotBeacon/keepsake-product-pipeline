"""Kit: desk Ferris wheel photo display ("THE MARTINEZ FAMILY - 25 YEARS"),
concept round3 #18 (09_Ideabook/concepts/round3/18-ferris-wheel.png).

How it works (front = -Y, everything stands in the XZ plane):

    back A-frame | spacer disc | back face ==== 8 dowels ==== front face | spacer discs |
    front A-frame | hub backing + engraved hub plate | brass collar

* Two identical 300 mm (11.8 in) filigree wheel faces are held 25 mm apart by
  8 hardwood dowel pins (press fit) and by the 8 brass gondola pins.
* The wheel turns freely on a fixed 1/4 in brass axle that is press-fitted in
  both walnut A-frames. Laser-cut spacer discs keep it centred.
* The 8 gondola pins pass through both faces and stick out 25 mm in front of
  the wheel. Each gondola hangs from its pin by one hole above its centre of
  mass, so gravity keeps it upright as the wheel turns. An O-ring keeps it on.
* The hub plate is press-fitted on the (non-turning) axle in front of the
  front A-frame, so the engraving always reads level. A brass shaft collar
  locks it on and is the "brass knob" of the concept picture.
* Each gondola is a little 3D cabin: walnut back panel (hangs on the pin),
  two birch side walls + birch floor (tab-and-slot), a clear acrylic front
  (also on the pin) and a birch window frame on the front. The 1.5 in photo
  drops in through the open roof, stands on the floor against the back panel
  (one glue dot) and is seen through the clear front, 14 mm deep.

FIX 2026-10-29 (audit 1 #13): flat square photo tags replaced by box cabins;
maple replaced by Baltic birch (thicknesses now come from MATERIALS); the
front A-frame / hub stack moved 6 mm forward and the gondola pins and axle
lengthened to make room for the deeper cabins.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import finger_box, upright
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# ------------------------------------------------------------------ constants
TW6, TW3 = MATERIALS["walnut_6"]["t"], MATERIALS["walnut_3"]["t"]   # 6.4 / 3.2 (Ponoko walnut)
TB6, TB3 = MATERIALS["birch_6"]["t"], MATERIALS["birch_3"]["t"]     # 6.0 / 3.0 (Baltic birch)
TA = MATERIALS["acrylic_clear_3"]["t"]                              # 3.0
T6 = TW6                                                            # walnut parts (spacers, frames, base)
AXLE_PRESS, AXLE_FREE = 6.20, 6.60  # 1/4 in (6.35 mm) brass rod
DOWEL_PRESS = 6.20                  # 1/4 in hardwood dowel pin
PIN_PRESS, PIN_FREE = 3.05, 3.60    # 1/8 in (3.175 mm) brass rod

R_FACE = 150.0                      # 300 mm (11.8 in) overall face: fits Pololu's 305 x 508 mm sheet
# (was 178 / 356 mm; every radius below is scaled by about 150/178)
R_RIM_O, R_RIM_I = 140.5, 130.5     # outer rim band
R_PIN = R_FACE - 6.5                # gondola pin circle (143.5)
LUG_R = 6.5                         # lug round each pin -> 143.5 + 6.5 = 150
R_INNER_O, R_INNER_I = 90.0, 84.0   # inner ring
R_HUB = 30.0
R_DOWEL = 67.0                      # spacer dowel circle
N = 8
PIN_ANG = [90.0 + 45.0 * k for k in range(N)]           # top gondola at the top
DOWEL_ANG = [90.0 + 22.5 + 45.0 * k for k in range(N)]  # between the pins

HC = 262.0                          # axle height above the table (bottom gondola ~57 mm above the table)
FACE_GAP = 38.1 - 2 * TB6            # 1-1/2 in dowel = 2 birch faces + gap

# Y stack (front surface -> back surface), mm. Front of the front face is y = 0.
Y_FACE_F = (0.0, TB6)
Y_FACE_B = (TB6 + FACE_GAP, 2 * TB6 + FACE_GAP)        # 32.1 .. 38.1
Y_ACCENT = (-TW3, 0.0)
Y_GOND_BACK = -TW3 - 2.0                                 # 2 mm clear of the accent ring
CAB_DEPTH = 14.0                                         # inside depth of the cabin (side walls)
Y_BACK_IN = Y_GOND_BACK - TW3                            # inside face of the walnut back panel
Y_ACR = Y_BACK_IN - CAB_DEPTH                            # back face of the clear front
GOND_T = TW3 + CAB_DEPTH + TA + TB3                      # back + cabin + clear front + frame = 23.2
Y_GOND_FRONT = Y_GOND_BACK - GOND_T                      # -28.4
PIN_LEN = 69.85                                          # 2-3/4 in
Y_PIN_FRONT = Y_FACE_B[1] - PIN_LEN                      # -31.75
Y_FRAME_F = (-33.5 - T6, -33.5)                          # front A-frame (was -27.5: moved 6 mm forward)
Y_FRAME_B = (Y_FACE_B[1] + T6 + 2.5, Y_FACE_B[1] + 2 * T6 + 2.5)   # back A-frame 47.0 .. 53.4
Y_HUBBACK = (Y_FRAME_F[0] - TW3, Y_FRAME_F[0])
Y_HUBPLATE = (Y_HUBBACK[0] - TB6, Y_HUBBACK[0])
COLLAR_W, COLLAR_R = 7.9, 6.35                           # 1/4 in bore collar, 1/2 OD x 5/16
AXLE_LEN = 114.3                                         # 4-1/2 in

# Base (finger-jointed walnut box with a birch top)
BASE_L, BASE_W, BASE_H = 380.0, 130.0, 40.0
BASE_YC = (Y_FRAME_F[0] + Y_FRAME_B[1]) / 2
BASE_TOP = BASE_H + TB3
TAB_LEN = TB3 + T6                                       # through lid top (birch) + lid lip (walnut)
FOOT_X, FOOT_BAR_H, TAB_W, TAB_X = 150.0, 14.0, 40.0, 112.0
LEG_W = 24.0

# Gondola (pin-hole origin; cabin hangs below)
CAB_W, CAB_H = 56.0, 54.0
PIN_Z = 61.0                        # pin hole above the cabin bottom
PHOTO = 38.1                        # 1.5 in print
POCKET = (39.0, 39.0)
POCKET_Z0 = 6.5
WINDOW = 36.0


def polar(r, a):
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


def bar(p0, p1, w):
    return LineString([p0, p1]).buffer(w / 2, cap_style="round", quad_segs=8)


# ------------------------------------------------------------------ curved text
def arc_text(s, font, cap, radius, center_deg=90.0, tracking=0.4):
    """Text along the top of a circle (baseline radius `radius`), reading left to right."""
    from geom import _cap_height, _font, _glyph_geom
    sc = cap / _cap_height(font)
    advs = [(_glyph_geom(font, ch)[1] * sc + tracking) for ch in s]
    total = sum(advs) - tracking
    span = math.degrees(total / radius)
    a = center_deg + span / 2
    out = []
    for ch, adv in zip(s, advs):
        mid = a - math.degrees(adv / 2 / radius)
        if ch != " ":
            g = G.text(ch, font, cap, 0, 0, "center")
            g = affinity.rotate(g, mid - 90, origin=(0, 0))
            x, y = polar(radius, mid)
            out.append(affinity.translate(g, x, y))
        a -= math.degrees(adv / radius)
    return unary_union(out)


# ------------------------------------------------------------------ wheel face
def wheel_face_shape():
    parts = [
        G.circle(0, 0, R_RIM_O, 180).difference(G.circle(0, 0, R_RIM_I, 180)),
        G.circle(0, 0, R_INNER_O, 120).difference(G.circle(0, 0, R_INNER_I, 120)),
        G.circle(0, 0, R_HUB, 64),
    ]
    parts += [G.circle(*polar(R_PIN, a), LUG_R, 24) for a in PIN_ANG]
    # filigree rosette: 8 circles through the centre, clipped to the inner ring
    ros = []
    for k in range(N):
        cx, cy = polar(44.0, 22.5 + 45.0 * k)
        ros.append(G.circle(cx, cy, 44.0 + 2.25, 64).difference(G.circle(cx, cy, 44.0 - 2.25, 64)))
    parts.append(unary_union(ros).intersection(G.circle(0, 0, R_INNER_I + 1, 120)))
    # outer zone: radial spokes at the pins + a lattice of diagonals
    for a in PIN_ANG:
        parts.append(bar(polar(R_INNER_O - 2, a), polar(R_RIM_I + 2, a), 6.0))
        parts.append(bar(polar(R_INNER_O - 2, a + 22.5), polar(R_RIM_I + 2, a), 4.5))
        parts.append(bar(polar(R_INNER_O - 2, a - 22.5), polar(R_RIM_I + 2, a), 4.5))
    # dowel bosses
    parts += [G.circle(*polar(R_DOWEL, a), 7.5, 24) for a in DOWEL_ANG]
    face = unary_union(parts)
    face = face.buffer(1.5, quad_segs=6).buffer(-1.5, quad_segs=6)     # fillet the joints
    face = G.drop_small_holes(face, 25.0)
    holes = [G.circle(0, 0, AXLE_FREE / 2, 24)]
    holes += [G.circle(*polar(R_PIN, a), PIN_PRESS / 2, 16) for a in PIN_ANG]
    holes += [G.circle(*polar(R_DOWEL, a), DOWEL_PRESS / 2, 20) for a in DOWEL_ANG]
    return face.difference(unary_union(holes))


def accent_ring_shape():
    ring = G.circle(0, 0, R_RIM_O, 180).difference(G.circle(0, 0, R_RIM_I, 180))
    # engraved dots between the gondolas, like rivets on a real wheel
    dots = unary_union([G.circle(*polar((R_RIM_O + R_RIM_I) / 2, a + d), 1.4, 12)
                        for a in PIN_ANG for d in (-15.0, -7.5, 0.0, 7.5, 15.0)])
    return ring, dots


# ------------------------------------------------------------------ hub plate
def hub_plate():
    R = 47.0
    shape = G.circle(0, 0, R, 96)
    rays = []
    for k in range(24):     # sunburst windows (cut through: the walnut backing shows)
        a = 90.0 + 15.0 * k
        p1, p2 = polar(36.0, a), polar(43.0, a - 4.6),
        p3 = polar(43.0, a + 4.6)
        rays.append(Polygon([p1, p2, p3]))
    shape = shape.difference(unary_union(rays)).difference(G.circle(0, 0, AXLE_PRESS / 2, 24))
    eng = unary_union([
        arc_text("THE MARTINEZ FAMILY", "serif_bold", 5.0, 25.5, 90.0, 0.5),
        G.text("— 25 YEARS", "serif_bold", 4.8, 0, -19.5, "center", 0.4),
        G.circle(0, 0, 34.2, 96).difference(G.circle(0, 0, 33.4, 96)),     # fine rule inside the rays
    ])
    back = G.circle(0, 0, 51.0, 96).difference(G.circle(0, 0, AXLE_PRESS / 2, 24))
    return shape, eng, back


# ------------------------------------------------------------------ A-frame
def a_frame_shape():
    zf = BASE_TOP - HC                         # feet (top of the base) in axle coordinates
    legs = []
    for s in (-1, 1):
        legs.append(LineString([(0, 0), (s * (FOOT_X - 15), zf + FOOT_BAR_H / 2)]).buffer(
            LEG_W / 2, cap_style="flat"))
    apex = G.circle(0, 0, 18.0, 48)
    foot = box(-FOOT_X, zf, FOOT_X, zf + FOOT_BAR_H)
    tabs = [box(s * TAB_X - TAB_W / 2, zf - TAB_LEN, s * TAB_X + TAB_W / 2, zf + 1) for s in (-1, 1)]
    shape = unary_union(legs + [apex, foot] + tabs)
    shape = shape.intersection(box(-FOOT_X, zf - TAB_LEN, FOOT_X, 30))
    shape = shape.buffer(2.0, quad_segs=6).buffer(-2.0, quad_segs=6)
    # decorative slots along each leg (as in the concept picture)
    slots = []
    for s in (-1, 1):
        x1, z1 = s * (FOOT_X - 15), zf + FOOT_BAR_H / 2
        L = math.hypot(x1, z1)
        ux, uz = x1 / L, z1 / L
        for t0, t1 in ((0.36, 0.50), (0.56, 0.70), (0.76, 0.90)):
            slots.append(LineString([(ux * L * t0, uz * L * t0), (ux * L * t1, uz * L * t1)]).buffer(
                2.6, cap_style="round"))
    shape = shape.difference(unary_union(slots)).difference(G.circle(0, 0, AXLE_PRESS / 2, 24))
    return shape


# ------------------------------------------------------------------ gondola
SIDE_INSET = 4.0                    # side walls sit 4 mm in from the panel edge
FLOOR_Z = 4.0                       # floor bottom above the cabin bottom
TAB_W = 9.0                         # tabs of the walls / floor into the panels


def gondola_shapes():
    """Cabin panels in pin-hole coordinates (pin at 0,0; cabin below), plus the
    side walls / floor in their own (depth u, height v) coordinates."""
    z0 = -PIN_Z
    cabin = G.rrect(CAB_W, CAB_H, 9.0, -CAB_W / 2, z0)
    roof = Polygon([(-CAB_W / 2 + 2, z0 + CAB_H - 4), (CAB_W / 2 - 2, z0 + CAB_H - 4),
                    (8.0, 6.2), (-8.0, 6.2)]).buffer(1.5, quad_segs=6).buffer(-1.5, quad_segs=6)
    outline = unary_union([cabin, roof]).buffer(2.0, quad_segs=6).buffer(-2.0, quad_segs=6)
    pin_hole = G.circle(0, 0, PIN_FREE / 2, 16)
    full = outline.difference(pin_hole)
    # walls and floor (x spans in pin coordinates)
    xs_o = CAB_W / 2 - SIDE_INSET                      # outer face of a side wall
    xs_i = xs_o - TB3                                  # inner face
    zf0, zf1 = z0 + FLOOR_Z, z0 + FLOOR_Z + TB3        # floor bottom / top
    zs1 = z0 + CAB_H - 12.0                            # side wall top
    # tab slots in the back panel and the clear front (same pattern)
    sl = SLOT_CLEARANCE
    side_tab_z = [zf1 + 6.0, zs1 - 6.0 - TAB_W]
    slots = []
    for sx in (-1, 1):
        x0 = xs_i if sx > 0 else -xs_o
        for zt in side_tab_z:
            slots.append(G.rect(TB3 + sl, TAB_W + sl, x0 - sl / 2, zt - sl / 2))
    for xt in (-14.0 - TAB_W / 2, 14.0 - TAB_W / 2):
        slots.append(G.rect(TAB_W + sl, TB3 + sl, xt - sl / 2, zf0 - sl / 2))
    slots = unary_union(slots)
    pz = zf1 + PHOTO / 2                               # photo stands on the floor
    window = G.rrect(WINDOW, WINDOW, 2.5, -WINDOW / 2, pz - WINDOW / 2)
    frame = full.difference(window)
    trim = G.border_line(CAB_W, CAB_H, 2.2, 0.6, -CAB_W / 2, z0, 7.0).difference(window.buffer(1.2))
    trim = trim.intersection(frame.buffer(-0.3))
    back = full.difference(slots)
    front = full.difference(slots)
    # side wall: u = depth from the back panel's inside face (0 .. CAB_DEPTH), v = height (z)
    side = G.rect(CAB_DEPTH, zs1 - zf0, 0, zf0)
    tabs = []
    for zt in side_tab_z:
        tabs.append(G.rect(TW3, TAB_W, -TW3, zt))           # into the back panel
        tabs.append(G.rect(TA, TAB_W, CAB_DEPTH, zt))       # into the clear front
    side = unary_union([side] + tabs)
    # floor: x across, u = depth
    floor = G.rect(2 * xs_i - 0.2, CAB_DEPTH, -xs_i + 0.1, 0)
    ftabs = []
    for xt in (-14.0 - TAB_W / 2, 14.0 - TAB_W / 2):
        ftabs.append(G.rect(TAB_W, TW3, xt, -TW3))
        ftabs.append(G.rect(TAB_W, TA, xt, CAB_DEPTH))
    floor = unary_union([floor] + ftabs)
    return dict(back=back, front=front, frame=frame, frame_eng=trim, side=side, floor=floor,
                xs_o=xs_o, xs_i=xs_i, zf0=zf0, photo_c=pz)


def pins_xz(theta=0.0):
    return [polar(R_PIN, a + theta) for a in PIN_ANG]


# ------------------------------------------------------------------ product
@product
def ferris_wheel():
    face = wheel_face_shape()
    ring, dots = accent_ring_shape()
    hub, hub_eng, hub_back = hub_plate()
    frame = a_frame_shape()
    gd = gondola_shapes()

    def up(y_back, x=0.0, z=HC):
        return Pose((x, y_back, z), (90, 0, 0))

    parts = [
        Part("wheel_face", "birch_6", face,
             poses=[up(Y_FACE_F[1]), up(Y_FACE_B[1])],
             note="Front and back faces are identical. Axle hole is a free fit (the wheel turns)."),
        Part("wheel_accent_ring", "walnut_3", ring, engrave=dots, poses=[up(Y_ACCENT[1])],
             note="Glued by the customer onto the rim of the FRONT face, engraved dots facing out"),
        Part("hub_spacer_disc", "walnut_6", G.circle(0, 0, 14.0, 48).difference(
            G.circle(0, 0, AXLE_FREE / 2, 24)),
             poses=[up(-i * T6) for i in range(5)] + [up(Y_FACE_B[1] + T6)],
             note="5 between the front face and the front A-frame, 1 behind the back face"),
        Part("a_frame", "walnut_6", frame, poses=[up(Y_FRAME_F[1]), up(Y_FRAME_B[1])],
             note="Front and back stand frames are identical; axle hole is a press fit"),
        Part("hub_backing", "walnut_3", hub_back, poses=[up(Y_HUBBACK[1])],
             note="Glued behind the hub plate; shows through the sunburst windows"),
        Part("hub_plate", "birch_6", hub, engrave=hub_eng, poses=[up(Y_HUBPLATE[1])],
             note="Engraved. Press fit on the axle so the text always reads level"),
    ]

    # gondolas: one pose per pin, hanging straight down (no in-plane rotation)
    gx = pins_xz()
    gl = [("gondola_back", "walnut_3", gd["back"], None, Y_GOND_BACK,
           "Back panel: hangs on the pin. Slots take the wall and floor tabs"),
          ("gondola_front_clear", "acrylic_clear_3", gd["front"], None, Y_ACR,
           "Clear front: peel both films. Hangs on the pin too; slots take the tabs"),
          ("gondola_frame", "birch_3", gd["frame"], gd["frame_eng"], Y_ACR - TA,
           "Window frame: glue on the clear front (a few dots of glue at the edges)")]
    for name, mat, shp, eng, yb, note in gl:
        parts.append(Part(name, mat, shp, engrave=eng,
                          poses=[up(yb, x, HC + z) for x, z in gx], note=note))
    # side walls stand in the YZ plane: local x = depth (toward -Y), local y = height
    side_poses = []
    for x, z in gx:
        for sx in (-1, 1):
            xw = x + (gd["xs_o"] if sx > 0 else -gd["xs_i"])   # thickness runs toward -X
            side_poses.append(Pose((xw, Y_BACK_IN, HC + z), (90, 0, -90)))
    parts.append(Part("gondola_side", "birch_3", gd["side"], poses=side_poses,
                      note="2 per cabin. Tabs: the 3.2 mm pair goes into the walnut back, the 3.0 mm pair "
                           "into the clear front"))
    parts.append(Part("gondola_floor", "birch_3", gd["floor"],
                      poses=[Pose((x, Y_BACK_IN, HC + z + gd["zf0"]), (0, 0, 180)) for x, z in gx],
                      note="Cabin floor; the photo stands on it against the back panel"))

    # base: finger-jointed walnut box, birch top with slots for the A-frame tabs
    base = finger_box(BASE_L, BASE_W, BASE_H, "walnut_6", name="base", lid=True, lid_mat="birch_3",
                      finger=24.0)
    sw = T6 + SLOT_CLEARANCE
    for p in base:
        p.poses = [Pose((q.loc[0], q.loc[1] + BASE_YC, q.loc[2]), q.rot) for q in p.poses]
        if p.name in ("base_lid_top", "base_lid_lip"):
            q = p.poses[0]
            slots = []
            for yb in (Y_FRAME_F[1], Y_FRAME_B[1]):
                ly = (yb - T6) - q.loc[1] - SLOT_CLEARANCE / 2
                for s in (-1, 1):
                    lx = s * TAB_X - (TAB_W + SLOT_CLEARANCE) / 2 - q.loc[0]
                    slots.append(G.rect(TAB_W + SLOT_CLEARANCE, sw, lx, ly))
            p.shape = p.shape.difference(unary_union(slots))
            if p.name == "base_lid_top":
                p.note = "Birch top. The A-frame tabs pass through it and lock it on"
                p.engrave = None
            else:
                # hidden inside the box: birch 6 instead of walnut (cheaper, same job)
                p.material = "birch_6"
                p.poses = [Pose((q.loc[0], q.loc[1], q.loc[2] + T6 - TB6), q.rot)]
                p.note = "Glue centred under the birch top (slots aligned) - it locates the top (hidden)"
    parts += base

    # ------------------------------------------------------------ components
    def cyl_y(y_back, length, x=0.0, z=HC):
        """Cylinder along Y occupying [y_back - length, y_back]."""
        return Pose((x, y_back, z), (90, 0, 0))

    comps = [
        Component("axle_brass_1_4in", "cyl", (3.175, AXLE_LEN), "brass",
                  [cyl_y(Y_FRAME_B[1] + 4.0, AXLE_LEN)]),
        Component("shaft_collar_brass", "cyl", (COLLAR_R, COLLAR_W), "brass",
                  [cyl_y(Y_HUBPLATE[0], COLLAR_W)]),
        Component("dowel_pin_1_4x1_5", "cyl", (3.175, 2 * TB6 + FACE_GAP), "birch",
                  [cyl_y(Y_FACE_B[1], 0, polar(R_DOWEL, a)[0], HC + polar(R_DOWEL, a)[1])
                   for a in DOWEL_ANG]),
        Component("gondola_pin_brass_1_8in", "cyl", (1.5875, PIN_LEN), "brass",
                  [cyl_y(Y_FACE_B[1], PIN_LEN, x, HC + z) for x, z in gx]),
        Component("o_ring_006", "torus", (2.5, 0.85), "rubber",
                  [Pose((x, Y_GOND_FRONT - 1.0, HC + z), (90, 0, 0)) for x, z in gx]),
        Component("photo_print_1_5in", "photo", (PHOTO, PHOTO), "photo",
                  [Pose((x - PHOTO / 2, Y_BACK_IN - 0.4, HC + z + gd["photo_c"] - PHOTO / 2),
                        (90, 0, 0)) for x, z in gx]),
    ]

    width = 2 * (R_PIN + CAB_W / 2)
    height = HC + R_PIN + 6.2 + 1.5
    summary = (f"Desk Ferris wheel photo display, about {width / 25.4:.1f} in wide x "
               f"{height / 25.4:.1f} in tall x {BASE_W / 25.4:.1f} in deep "
               f"({width:.0f} x {height:.0f} x {BASE_W:.0f} mm). A {2 * R_FACE / 25.4:.1f} in ({2 * R_FACE:.0f} mm) birch filigree wheel "
               "(two faces joined by dowels) turns on a brass axle between two walnut A-frames on a "
               "finger-jointed walnut base. 8 hanging box cabins (walnut back, birch walls and floor, clear "
               "front, birch window frame) each show a 1.5 x 1.5 in photo 14 mm deep and stay upright as the "
               "wheel turns. Engraved hub plate.")

    hardware = [
        "1 x brass rod 1/4 in (6.35 mm) dia, 4-1/2 in (114.3 mm) long - axle (metal supplier cut-to-length, "
        "e.g. OnlineMetals / McMaster 360 brass rod)",
        "8 x brass rod 1/8 in (3.175 mm) dia, 2-3/4 in (69.85 mm) long - gondola pins (same supplier, cut-to-length)",
        "8 x hardwood dowel pin 1/4 x 1-1/2 in, smooth (not fluted) - join the two wheel faces",
        "1 x shaft collar, 1/4 in bore, 1/2 in OD, 5/16 in wide, set screw, brass (or zinc-plated) + its hex key",
        "8 x O-ring AS568-006 (1/8 in ID x 1/4 in OD), black Buna-N - keep the gondolas on their pins",
        "8 x photo prints 1.5 x 1.5 in (38 x 38 mm) - customer prints at home or at any photo kiosk "
        "(print 4x6 with a 1.5 in grid template and cut out); optional print-vendor add-on",
        "Small bottle of wood glue (e.g. Titebond, 1 oz) for the gondolas, hub plate, accent ring and base",
        "8 x removable glue dots (photo-safe) - hold each photo against its cabin's back panel",
    ]
    assembly = [
        "Lay out the boards and pop all parts out. Peel the protective film off the 8 clear acrylic "
        "gondola fronts.",
        "Base: fit the 4 walnut walls into the walnut bottom (finger joints), with a little wood glue in "
        "each joint. Glue the birch lid lip centred under the birch top so their 4 slots line up. Do not "
        "glue the top onto the box yet.",
        "Wheel: press the 8 dowel pins into the 8 dowel holes of one wheel face (tap with a mallet over a "
        "block of scrap wood). Press the second face onto the other ends until both faces are flush with "
        "the dowel ends. Make sure the gondola-pin holes of both faces line up.",
        "Push the 8 brass gondola pins through the two faces from the back, until the back ends are flush "
        "with the back face. About 1 in of each pin sticks out in front.",
        "Glue the walnut accent ring onto the rim of the front face (engraved dots facing out), between the "
        "pins. Clamp with clothes pegs for 30 min.",
        "Cabins (x8): push the 3.2 mm tabs of two side walls and of the floor into the slots of a walnut "
        "back panel (floor between the walls) with a dab of glue. Press the clear front onto the other ends "
        "of the tabs, pin holes lined up (check with a spare pin). Glue the birch window frame on the clear "
        "front with a few dots of glue at its edges. Let dry 30 min.",
        "Stand: push the brass axle through the back A-frame (press fit; tap gently) until about 4 mm "
        "sticks out of the back. Slide on 1 walnut spacer disc, then the wheel (back face first), then the "
        "other 4 spacer discs.",
        "Press the front A-frame onto the front of the axle. Stand both A-frames in the 4 slots of the "
        "birch top, then set the top on the base box and press the tabs fully home. The wheel should spin "
        "freely; if it rubs, slide the frames apart slightly on the axle.",
        "Glue the walnut hub backing behind the birch hub plate, then press the hub plate onto the axle in "
        "front of the front A-frame with the text level. Slide on the brass collar and tighten its set screw.",
        "Photos: cut your 8 photos to 1.5 x 1.5 in. Put a glue dot on the back of each, drop it in through "
        "the open roof of a cabin so it stands on the floor, and press it against the back panel.",
        "Hang a gondola on each brass pin (the hole at the top of the roof) and roll an O-ring onto the pin "
        "end to keep it on. Turn the wheel slowly: every gondola swings and stays upright.",
    ]
    process = (
        "Retail price $169 kept (a guess based on the parts count and comparable laser-cut kinetic kits). Cost "
        "(cost_kit.py, costing.py method, unverified Pololu-type rates, Ponoko assumed equal, batch of 10, "
        "$14 hardware + box): before this fix $427.54 per unit (-153% margin); after it $422.30 (-149.9%). "
        "The cost is the cut length of the two 300 mm filigree wheel faces (~$143 at $0.25/in) and of the "
        "walnut A-frames; the box cabins add ~16 small parts but the old photo-pocket layer and the walnut "
        "lid lip (now hidden birch) pay for them. Halving the filigree would change the look, so it is left "
        "for Andrew: get a real Ponoko quote before pricing.\n\n"
        "FIX 2026-10-29 (audit 1 #13): the flat 4-layer square tags are now 3D box cabins: walnut back "
        "panel and clear acrylic front both hang on the brass pin, two birch side walls and a birch floor "
        "join them by tab-and-slot (3.2 mm tabs into the walnut, 3.0 mm into the acrylic), and the birch "
        "window frame sits on the clear front. The photo stands 14 mm behind the window on the floor, "
        "held by a glue dot, and drops in through the open roof (no side pocket). The front is flat: a "
        "curved front would need a living hinge in acrylic, which cracks, or a bought PETG film. To make "
        "room, the front A-frame and hub moved 6 mm forward (5 spacer discs instead of 4), the gondola pins "
        "are 2-3/4 in and the axle 4-1/2 in. Maple is replaced by Baltic birch ply (wheel faces, hub plate, "
        "base top, frames, walls, floors); the dowel gap follows from the 6.0 mm birch. Every part fits "
        "305 x 508 mm; the largest walnut part (A-frame, about 300 x 250 mm) and the base walls fit "
        "Ponoko's 295 x 508 mm walnut limit if turned. All parts come off the laser finished: no sanding, "
        "paint, stain, oil or solvent by anyone. Needs one test cut: the press fits (axle 6.20 mm, dowels "
        "6.20 mm, 1/8 in pins 3.05 mm), the free fits (wheel bore 6.60 mm, gondola hole 3.60 mm) and the "
        "cabin tabs depend on the vendor's kerf and sheet thickness.\n\n"
        "Vendor split: one order at Ponoko. The walnut (A-frames, base walls and bottom, accent ring, hub "
        "backing, spacer discs, gondola backs) can only come from Ponoko (Pololu has no walnut), and "
        "Ponoko also stocks the birch ply and the clear acrylic, so the whole kit ships from one vendor "
        "with the hardware bag. Fallback: birch + clear acrylic at Pololu (wheel faces, hub plate, base "
        "top + lip, cabin walls/floors/frames/fronts) and walnut at Ponoko, at the cost of pairing two "
        "parcels."
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut + engrave all sheets (walnut 6.4/3.2, birch 6/3, clear acrylic 3), leave parts tabbed in the "
        "sheets, leave film on acrylic, pack boards + printed assembly sheet/QR | Fabricator (Ponoko, one order) | Personalization is only the hub plate "
        "(one SVG per order) |\n"
        "| Brass axle + 8 pins (cut to length), 8 dowel pins, shaft collar, O-rings, glue, glue dots | Hardware supplier "
        "(e.g. OnlineMetals for cut brass, McMaster for collar/O-rings/dowels) | Ship a pre-counted "
        "hardware bag to the fabricator to drop in the box, or straight to the customer |\n"
        "| Photo prints 1.5 x 1.5 in | Customer (preferred) | Customer prints their own 8 photos from a "
        "free 4x6 template (8 squares) at home or a drugstore kiosk and slides them in. Optional upsell: a "
        "print vendor (e.g. a Prodigi/Printful-type API) drop-ships a pre-cut set; nobody at Keepsake "
        "handles photos |\n"
        "| Assembly (about 60-90 min) | Customer | Video via QR |\n"
        "| Order intake: put the names/years on the hub plate and send the SVG | Andrew | Remove it with a "
        "web form that fills the hub-plate text and emails the file to the fabricator |\n"
        "| Combining the hardware bag with the boards | Andrew (only if the fabricator will not stock "
        "hardware) | Ask Pololu to stock the bags, or ship hardware separately from the supplier |\n"
    )
    return Product(
        "ferris-wheel", "Desk Ferris Wheel Photo Display", 169, "kit", summary,
        parts, components=comps, hardware=hardware, assembly=assembly,
        sample_text="Hub plate: \"THE MARTINEZ FAMILY\" (curved) / \"— 25 YEARS\"",
        personalization="Hub plate: family name (curved, up to ~22 characters) and a line such as "
                        "'25 YEARS' or a year; customer supplies 8 photos",
        camera="front_3q", stand="table", priority=1, process_notes=process,
    )
