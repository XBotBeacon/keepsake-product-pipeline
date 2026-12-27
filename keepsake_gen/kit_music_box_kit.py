"""Advanced flat-pack kit: hand-crank music box (round-1 concept #4).

FIX 2026-10-29 (audit 1, #4): the case is now the LONG chest of the concept (240 mm),
the lid is a SLATTED BARREL (13 birch slats glued over two walnut end ribs; the
crown slat carries "OUR SONG — 06.14.2025", the slats either side the leafy
flourishes, engraved on the inside), and the 30-note paper-strip movement is
BUNDLED (drop-shipped catalog part). Maple -> birch, frosted acrylic -> Ponoko
white 3 mm.

A walnut finger-jointed case 240 mm long with:
  * a front panel with a cut-out treble clef / staff / notes pattern, backed by
    white acrylic,
  * a side hole for the crank shaft and a back slot for the punched paper strip,
  * a laser-cut mounting plate on two tabbed risers for the bundled 30-note
    paper-strip movement (shown as brass Components).
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T, finger_box
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# ---------------------------------------------------------------- materials
MATERIALS.setdefault("acrylic_white_3_ponoko", dict(
    t=3.0, label='Cast acrylic, white 3 mm (Ponoko stock colour)', render="cream", laser=True))
WHITE = "acrylic_white_3_ponoko"
BIR = "birch_3"

# ---------------------------------------------------------------- key sizes (mm)
L, W, H = 240.0, 108.0, 85.0          # case outer size (x, y, z), body only (long chest)
WAL = "walnut_6"
t6 = T(WAL)                           # 6.4
t3 = T(BIR)                           # 3.0
IN_X0, IN_X1 = -L / 2 + t6, L / 2 - t6   # interior x  (-82.6 .. 82.6)
IN_Y0, IN_Y1 = -W / 2 + t6, W / 2 - t6   # interior y  (-47.6 .. 47.6)
FLOOR = t6

# Bought-in 30-note paper-strip movement: ASSUMED footprint - verify against the
# purchased movement before cutting (hole spacing, shaft height, strip height).
MOV = dict(L=120.0, D=75.0, H=48.0,          # x (crank axis) x y (paper travel) x z
           holes=(110.0, 62.0), hole_d=3.4,  # M3 clearance holes, centre spacing x, y
           shaft_z=30.0, shaft_y=0.0,        # crank shaft above the movement base / from centre
           paper_z=22.0, strip_w=70.0)       # paper path above base; 30-note strip width
RISER_H = 22.0
PLATE_Z = FLOOR + RISER_H                 # underside of the mounting plate
MOV_Z = PLATE_Z + t3                      # movement base
MOV_X0 = IN_X0 + 3.0                      # movement sits against the LEFT (crank) wall
MOV_CX = MOV_X0 + MOV["L"] / 2
MOV_CY = 2.0
SHAFT_Z = MOV_Z + MOV["shaft_z"]
PAPER_Z = MOV_Z + MOV["paper_z"]

# Barrel lid profile (in the rib's own u = y + W/2, v = z - H plane): half ellipse
LID_RX, LID_RY = W / 2, 44.0
LID_H = LID_RY
N_SLATS = 13
SLAT_GAP = 1.0                            # glue gap between neighbouring slats
OPEN_DEG = -102.0                         # lid swung open about the back-top edge


def barrel_points(n=N_SLATS):
    """Chord end points on the outer half-ellipse, BACK (u = W) over the top to the
    FRONT (u = 0), equal chord lengths."""
    fine = [(W / 2 + LID_RX * math.cos(math.pi * i / 4000), LID_RY * math.sin(math.pi * i / 4000))
            for i in range(4001)]
    s = [0.0]
    for a, b in zip(fine, fine[1:]):
        s.append(s[-1] + math.dist(a, b))
    pts, k = [fine[0]], 1
    for i, si in enumerate(s):
        if si >= s[-1] * k / n - 1e-9 and k < n:
            pts.append(fine[i])
            k += 1
    pts.append(fine[-1])
    return pts


def lid_profile():
    """Outer polygon of the lid (chords), base on v = 0."""
    return Polygon(barrel_points() + [(W / 2, 0.0)]).buffer(0)

# ---------------------------------------------------------------- 3D pose maths
def _mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _rx(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [[1, 0, 0], [0, c, -s], [0, s, c]]


def _euler_xyz(R):
    """Blender XYZ euler (R = Rz @ Ry @ Rx) from a rotation matrix, degrees."""
    sy = -R[2][0]
    sy = max(-1.0, min(1.0, sy))
    ry = math.asin(sy)
    if abs(math.cos(ry)) > 1e-6:
        rx = math.atan2(R[2][1], R[2][2])
        rz = math.atan2(R[1][0], R[0][0])
    else:
        rx = math.atan2(-R[1][2], R[1][1])
        rz = 0.0
    return tuple(round(math.degrees(v), 5) for v in (rx, ry, rz))


AXIS = (0.0, W / 2, H)                   # hinge axis point (back-top outer edge)
R_OPEN = _rx(OPEN_DEG)


def lid_pose(loc, R):
    """Apply the lid opening rotation to a closed-lid pose (loc, rotation matrix)."""
    d = [loc[i] - AXIS[i] for i in range(3)]
    p = [sum(R_OPEN[i][k] * d[k] for k in range(3)) + AXIS[i] for i in range(3)]
    return Pose(tuple(round(v, 4) for v in p), _euler_xyz(_mat_mul(R_OPEN, R)))


def _R_from_euler(rx, ry, rz):
    def rot(axis, deg):
        a = math.radians(deg)
        c, s = math.cos(a), math.sin(a)
        if axis == "x":
            return [[1, 0, 0], [0, c, -s], [0, s, c]]
        if axis == "y":
            return [[c, 0, s], [0, 1, 0], [-s, 0, c]]
        return [[c, -s, 0], [s, c, 0], [0, 0, 1]]
    return _mat_mul(rot("z", rz), _mat_mul(rot("y", ry), rot("x", rx)))


def open_lid(pose):
    return lid_pose(pose.loc, _R_from_euler(*pose.rot))


# ---------------------------------------------------------------- 2D art
def vine(cx, cy, w, flip=1.0, leaves=9):
    """Leafy engraved flourish: two mirrored wavy stems with leaves + a centre bud."""
    out = []
    for side in (-1, 1):
        pts = []
        n = 60
        for i in range(n + 1):
            u = i / n
            x = cx + side * (4 + u * (w / 2 - 4))
            y = cy + flip * 1.6 * math.sin(u * math.pi * 2.2) * (1 - 0.3 * u)
            pts.append((x, y))
        out.append(LineString(pts).buffer(0.35, cap_style="round"))
        for k in range(leaves):
            u = (k + 0.7) / (leaves + 0.4)
            x = cx + side * (4 + u * (w / 2 - 4))
            y = cy + flip * 1.6 * math.sin(u * math.pi * 2.2) * (1 - 0.3 * u)
            up = 1 if k % 2 == 0 else -1
            size = 2.4 * (1 - 0.45 * u)
            ang = side * (35 if up > 0 else -35)
            leaf = G.ellipse(0, 0, size, size * 0.42, angle=0)
            leaf = affinity.rotate(affinity.translate(leaf, size * 0.9, 0), 90 * up - ang, origin=(0, 0))
            out.append(affinity.translate(leaf, x, y))
            if k % 3 == 1:
                out.append(G.circle(x + side * 1.6, y - up * 2.6, 0.55))
        out.append(G.circle(cx + side * (w / 2 + 0.6), cy, 0.7))
    bud = G.heart(cx, cy, 3.4) if flip > 0 else affinity.scale(G.heart(cx, cy, 3.4), 1, -1)
    out.append(bud)
    return unary_union(out)


def lid_engraving():
    """Lid-inside art in standard (reading) orientation, centred on (0, 0)."""
    # block <= 120 mm wide: >= 19 mm clear of the ledges each side (>= 10 mm required)
    txt = G.text("OUR SONG — 06.14.2025", "serif", 6.2, 0, -3.1, "center", 0.5, max_w=116)
    art = unary_union([
        txt,
        vine(0, 12.0, 112, 1.0),
        vine(0, -12.0, 112, -1.0),
    ])
    return G.fit_block_center(art, 0, 0)


def scroll(cx, cy, r0, turns=1.15, w=2.6, start=0.0, sense=1, tail=(0, 0)):
    """Spiral wood scroll (Archimedean), stroke width w, optional straight tail."""
    pts = []
    n = 70
    for i in range(n + 1):
        u = i / n
        a = start + sense * u * turns * 2 * math.pi
        r = r0 * (0.28 + 0.72 * u)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    if tail != (0, 0):
        pts.append((pts[-1][0] + tail[0], pts[-1][1] + tail[1]))
    return LineString(pts).buffer(w / 2, quad_segs=6)


def front_pattern(win):
    """Wood (kept) elements inside the front window: wavy staff, clef, notes, scrolls."""
    x0, y0, x1, y1 = win.bounds
    wood = []
    staff_y = []
    for i in range(5):
        pts = []
        for k in range(121):
            u = k / 120
            x = x0 - 4 + u * (x1 - x0 + 8)
            y = 31 + i * 6.4 + 7.0 * math.sin(u * math.pi * 1.6 + 0.4) - 4 * u
            pts.append((x, y))
        staff_y.append(pts)
        wood.append(LineString(pts).buffer(1.3, cap_style="flat"))

    def staff_at(x, line):
        pts = staff_y[line]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            if xa <= x <= xb:
                return ya + (yb - ya) * (x - xa) / (xb - xa)
        return pts[-1][1]

    # treble clef, thickened so every stroke is a >= 2 mm web
    clef = G.text("\U0001D11E", "symbol", 30.0, 0, 0, "left").buffer(0.45)
    bx = clef.bounds
    clef = affinity.translate(clef, x0 + 9 - bx[0], staff_at(x0 + 16, 0) - 9 - bx[1])
    wood.append(clef)
    # notes sitting on the staff
    k = (x1 - x0) / 146.0                 # FIX: window stretched for the long chest
    notes = [("♫", 52, 1, 15.0), ("♩", 72, 2, 15.0), ("♪", 88, 0, 15.0), ("♫", 104, 2, 15.0),
             ("♬", 120, 1, 15.0), ("♪", 138, 3, 14.0)]
    notes = [(ch, x0 + (x - 16) * k, line, cap) for ch, x, line, cap in notes]
    for ch, x, line, cap in notes:
        g = G.text(ch, "symbol", cap, 0, 0, "left").buffer(0.4)
        gb = g.bounds
        g = affinity.translate(g, x - (gb[0] + gb[2]) / 2, staff_at(x, line) - 2.2 - gb[1])
        wood.append(g)
    # scrolls along the bottom and top corners (all touch the frame or the staff)
    wood.append(scroll(x0 + 22, y0 + 7.5, 7.0, sense=1, start=math.pi, tail=(-30, -6)))
    wood.append(scroll(x0 + 62 * k, y0 + 8.0, 6.5, sense=-1, start=0, tail=(20, -8)))
    wood.append(scroll(x0 + 98 * k, y0 + 7.0, 6.0, sense=1, start=math.pi, tail=(-18, -6)))
    wood.append(scroll(x0 + 140 * k - 18, y0 + 7.5, 6.5, sense=-1, start=0, tail=(18, -8)))
    wood.append(scroll(x1 - 16, y0 + 9.0, 7.5, sense=-1, start=0.3, tail=(26, -10)))
    wood.append(scroll(x1 - 20, y1 - 7.0, 6.0, sense=1, start=math.pi * 0.5, tail=(20, 8)))
    wood.append(scroll(x0 + 44 * k, y1 - 6.5, 5.5, sense=-1, start=math.pi * 1.5, tail=(-14, 8)))
    wood.append(scroll(x0 + 82 * k, y1 - 5.5, 5.0, sense=1, start=math.pi * 0.5, tail=(10, 9)))
    wood.append(scroll(x0 + 118 * k, y1 - 5.5, 5.0, sense=1, start=math.pi * 0.5, tail=(10, 9)))
    return unary_union(wood)


def rosette(cx, cy, r_in, r_out, petals=12):
    """Engraved medallion ring around the crank hole."""
    ring = G.circle(cx, cy, r_out).difference(G.circle(cx, cy, r_out - 0.9))
    ring2 = G.circle(cx, cy, r_in + 0.9).difference(G.circle(cx, cy, r_in))
    pet = []
    rm = (r_in + r_out) / 2
    for i in range(petals):
        a = 360 * i / petals
        e = G.ellipse(rm, 0, (r_out - r_in) / 2 - 1.6, 1.5)
        pet.append(affinity.translate(affinity.rotate(e, a, origin=(0, 0)), cx, cy))
        d = G.circle(rm + (r_out - r_in) / 2 + 2.2, 0, 0.8)
        pet.append(affinity.translate(affinity.rotate(d, a + 180 / petals, origin=(0, 0)), cx, cy))
    return unary_union([ring, ring2] + pet)


def largest(g):
    ps = list(G.polys(g))
    return max(ps, key=lambda p: p.area)


# ---------------------------------------------------------------- barrel slats
def slat_poses():
    """(chord length, closed-lid world Pose, rotation matrix) per slat, back -> front.
    Slat local x = world x (box length), local y = chord direction (back -> front),
    local z = inward normal; outer face at local z = 0, inner (engraved) face on top."""
    pts = barrel_points()
    out = []
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        cl = math.dist((u0, v0), (u1, v1))
        ty, tz = (u1 - u0) / cl, (v1 - v0) / cl
        ex, ey = (1.0, 0.0, 0.0), (0.0, ty, tz)
        ez = (0.0, -tz, ty)
        R = [[ex[0], ey[0], ez[0]], [ex[1], ey[1], ez[1]], [ex[2], ey[2], ez[2]]]
        # shift by half the glue gap along the chord so neighbours don't touch
        g = SLAT_GAP / 2
        loc = (-L / 2, (u0 - W / 2) + ty * g, H + v0 + tz * g)
        out.append((cl - SLAT_GAP, loc, R))
    return out

# ---------------------------------------------------------------- the kit
MOVEMENT_COST = 18.0     # ESTIMATE: wholesale 30-note paper-strip movement + 3 blank strips + punch
FULFILMENT_TOUCH = (
    "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut + engrave everything (walnut 6.4 case, ribs, risers, cleats; birch 3 slats + mounting plate; "
    "white acrylic 3 backing); pack flat | Fabricator: Ponoko, one order | Cut the delicate front pattern last. "
    "No stain, paint or finish. |\n"
    "| 30-note paper-strip movement + 3 blank strips + strip punch | Hardware supplier, drop-shipped | BUNDLED "
    "in the kit now. One-time (Andrew): pick ONE movement SKU, measure it and lock MOV in the kit module; "
    "after that nothing per order |\n"
    "| Brass hinges + 2 mm screws, M3 screws/nuts, brass feet | Hardware supplier (catalog) | Pre-counted bag |\n"
    "| Assembly (about 1 h + glue time) | Customer | Printed assembly card / QR video in the box. Glue only "
    "(wood glue); no paint, stain, oil or solvent |\n"
    "| Per-order text: edit the personalised text, run `python run_kits.py music-box-kit`, proof and send the "
    "changed SVG (crown slat only) | Andrew | Remove it with the shared order form: it writes the text fields, "
    "runs the generator and emails the changed SVG + proof PNG to the fabricator; Andrew only answers yes/no "
    "on the proof (or the customer approves it) |\n"
    "| Pairing the movement + hardware bag with the Ponoko parcel | Andrew (until one party packs all) | "
    "Remove it: the supplier ships the movement and bag straight to the customer (two parcels), or to "
    "Ponoko in bulk |\n"
    "| First article / test cut (slat fit on the rib edges, front pattern, movement fit) | Andrew (once) | "
    "Fold it into the single batched test-cut order and re-run the kit |\n")


@product
def music_box_kit():
    parts = finger_box(L, W, H, WAL, name="case", lid=False, finger=13)
    P = {p.name: p for p in parts}

    # front panel: window with clef / staff / notes; small cut-outs filled
    win = G.rrect(L - 32, 58, 5, 16, 14)
    wood = front_pattern(win).intersection(win.buffer(6))
    holes = win.difference(wood)
    front = P["case_front"]
    shape = front.shape.difference(holes)
    # laser-safe (FIX: the longer pattern made hairline webs): inside the window zone only,
    # close hairline gaps and then open (shave) every web under ~2.2 mm
    zone = win.buffer(4.0)
    inner = shape.intersection(zone)
    inner = inner.buffer(0.5, join_style="mitre").buffer(-0.5, join_style="mitre")
    inner = inner.buffer(-1.1, quad_segs=6).buffer(1.1, quad_segs=6)
    shape = unary_union([shape.difference(zone), inner.intersection(zone)]).buffer(0)
    shape = G.drop_small_holes(largest(shape), min_area=3.0)
    front.shape = shape
    front.note = "Cut-out music pattern; white acrylic goes behind it"

    # left panel (crank side): shaft hole + engraved rosette. Local u = y + W/2, v = z.
    hole_u, hole_v = MOV_CY + MOV["shaft_y"] + W / 2, SHAFT_Z
    left = P["case_left"]
    left.shape = left.shape.difference(G.circle(hole_u, hole_v, 5.5))
    left.engrave = rosette(hole_u, hole_v, 11.0, 20.5)
    left.engrave_face = "bottom"            # the -X (outer) face of the left wall
    left.note = "11 mm crank-shaft hole; engraved rosette faces OUT"
    right = P["case_right"]
    right.engrave = rosette(W / 2, hole_v, 11.0, 20.5)
    right.note = "Engraved rosette faces OUT (decorative, no hole)"

    # back panel: paper-strip feed slot at the movement's paper path. Local u = x + L/2.
    back = P["case_back"]
    sw = MOV["strip_w"] + 6
    back.shape = back.shape.difference(G.rrect(sw, 4.0, 1.5, MOV_CX + L / 2 - sw / 2, PAPER_Z - 2.0))
    back.note = "76 x 4 mm slot feeds the punched paper strip into the movement"

    # bottom panel: riser slots. Local u = x + L/2, v = y + W/2.
    riser_x = (MOV_X0 + 10.0, MOV_X0 + MOV["L"] - 12.0)
    riser_len = 64.0
    tab_w = 12.0
    tab_off = (10.0, riser_len - 10.0 - tab_w)
    bottom = P["case_bottom"]
    sl = []
    for rx in riser_x:
        for to in tab_off:
            sl.append(G.rect(t6 + SLOT_CLEARANCE, tab_w + SLOT_CLEARANCE,
                             rx + L / 2 - SLOT_CLEARANCE / 2,
                             MOV_CY - riser_len / 2 + to + W / 2 - SLOT_CLEARANCE / 2))
    bottom.shape = bottom.shape.difference(unary_union(sl))

    # risers: tabs down into the bottom (6.4) and up into the mounting plate (3.0)
    rshape = unary_union([G.rect(riser_len, RISER_H, 0, t6)]
                         + [G.rect(tab_w, t6, to, 0) for to in tab_off]
                         + [G.rect(tab_w, t3, to, t6 + RISER_H) for to in tab_off])
    riser = Part("movement_riser", WAL, rshape,
                 poses=[Pose((rx, MOV_CY - riser_len / 2, 0.0), (90, 0, 90)) for rx in riser_x],
                 note="Tabs press into the floor slots and the mounting-plate slots")

    # mounting plate (birch 3 mm): movement screw holes + riser slots
    PW, PD = MOV["L"] + 4, MOV["D"] + 1
    px0, py0 = MOV_X0 - 2, MOV_CY - PD / 2
    plate = G.rrect(PW, PD, 3)
    hx, hy = MOV["holes"]
    cuts = [G.circle(PW / 2 + sx * hx / 2, PD / 2 + sy * hy / 2, MOV["hole_d"] / 2)
            for sx in (-1, 1) for sy in (-1, 1)]
    for rx in riser_x:
        for to in tab_off:
            cuts.append(G.rect(t6 + SLOT_CLEARANCE, tab_w + SLOT_CLEARANCE,
                               rx - px0 - SLOT_CLEARANCE / 2,
                               (MOV_CY - riser_len / 2 + to) - py0 - SLOT_CLEARANCE / 2))
    plate_eng = affinity.rotate(G.text("CRANK SIDE", "sans", 3.0, 0, 0, "center"), 90, origin=(0, 0))
    plate_eng = G.fit_block_center(plate_eng, 7.5, PD / 2)
    mount = Part("movement_mount_plate", BIR, plate.difference(unary_union(cuts)),
                 engrave=plate_eng, poses=[Pose((px0, py0, PLATE_Z))],
                 note="Hole pattern = ASSUMED 30-note movement; verify against the chosen movement SKU")

    # white acrylic behind the front pattern + two retaining cleats
    acr_w, acr_h = IN_X1 - IN_X0 - 0.6, H - FLOOR - 4.0
    acrylic = Part("front_white_backing", WHITE, G.rect(acr_w, acr_h),
                   poses=[Pose((IN_X0 + 0.3, IN_Y0 + 3.0, FLOOR), (90, 0, 0))],
                   note="White acrylic (Ponoko stock colour) glows behind the cut pattern; peel film first")
    cleat = Part("backing_cleat", WAL, G.rect(8.0, acr_h - 6),
                 poses=[Pose((x, IN_Y0 + 3.0 + t6, FLOOR), (90, 0, 0)) for x in (IN_X0, IN_X1 - 8.0)],
                 note="Glue into the front corners against the side walls to trap the acrylic")

    # ---------------------------------------------------------------- slatted barrel lid
    prof = lid_profile()
    rib_shape = prof.buffer(-t3, join_style="mitre").union(
        prof.intersection(G.rect(W - 2 * t3, t3 + 0.5, t3, 0))).buffer(0)
    rib = Part("lid_end_rib", WAL, rib_shape,
               note="Pair (left / right). The slats glue onto the curved edge, ends flush with the outer faces")
    rib_poses = [Pose((-L / 2, -W / 2, H), (90, 0, 90)), Pose((L / 2 - t6, -W / 2, H), (90, 0, 90))]
    rib.poses = [open_lid(q) for q in rib_poses]

    slats = slat_poses()
    crown = len(slats) // 2
    text = G.text("OUR SONG — 06.14.2025", "serif", 6.2, 0, 0, "center", 0.5, max_w=L - 60)
    slat_parts = []
    for i, (cw, loc, R) in enumerate(slats):
        eng = None
        name = "lid_slat"
        if i == crown:
            eng, name = text, "lid_slat_text"
        elif abs(i - crown) == 1:
            # the flourish above the text sits on the slat toward the hinge (back), below on the front one
            eng, name = vine(0, 0, L - 70, 1.0 if i > crown else -1.0), "lid_slat_vine"
        if eng is not None:
            # reading direction = +x; slat local y runs back -> front = UP on the open lid
            eng = G.fit_block_center(eng, L / 2, cw / 2)
        slat_parts.append((name, cw, eng, lid_pose(loc, R)))
    # merge identical plain slats into one part with several poses (widths are equal chords)
    plain = [s for s in slat_parts if s[0] == "lid_slat"]
    lid_parts = [Part("lid_slat", BIR, G.rect(L, plain[0][1]), poses=[s[3] for s in plain],
                      note="Plain barrel slat; glue onto the two rib edges, ends flush, 1 mm apart")]
    for name, cw, eng, pose in slat_parts:
        if name != "lid_slat":
            lid_parts.append(Part(name, BIR, G.rect(L, cw), engrave=eng, poses=[pose],
                                  note="Engraved face INSIDE the lid, text reading left to right with "
                                       "the hinge below it" if name == "lid_slat_text" else
                                  "Engraved flourish INSIDE; one goes each side of the text slat"))
    vine_parts = [p for p in lid_parts if p.name == "lid_slat_vine"]
    if len(vine_parts) == 2:
        vine_parts[0].name, vine_parts[1].name = "lid_slat_vine_back", "lid_slat_vine_front"

    # ---------------------------------------------------------------- bought-in / render-only
    mz, mx0, my0 = MOV_Z, MOV_X0, MOV_CY - MOV["D"] / 2
    ML, MD = MOV["L"], MOV["D"]
    comps = [
        Component("movement_base_frame", "box", (ML, MD, 3.0), "brass", [Pose((mx0, my0, mz))]),
        Component("movement_side_cheeks", "box", (5.0, MD - 10, 40.0), "brass",
                  [Pose((mx0 + 4, my0 + 5, mz + 3)), Pose((mx0 + ML - 9, my0 + 5, mz + 3))]),
        Component("movement_feed_rollers", "cyl", (7.5, ML - 18), "brass",
                  [Pose((mx0 + 9, my0 + 22, mz + MOV["paper_z"] - 7.5), (0, 90, 0)),
                   Pose((mx0 + 9, my0 + 22, mz + MOV["paper_z"] + 7.6), (0, 90, 0))]),
        Component("movement_pin_drum", "cyl", (8.0, ML - 30), "brass",
                  [Pose((mx0 + 15, my0 + MD - 22, mz + MOV["H"] - 10), (0, 90, 0))]),
        Component("movement_drum_pins", "box", (ML - 34, 1.2, 1.2), "brushed_alu",
                  [Pose((mx0 + 17, my0 + MD - 22 - 0.6 + 8 * math.sin(a), mz + MOV["H"] - 10 + 8 * math.cos(a) - 0.6))
                   for a in (-1.2, -0.6, 0.0, 0.6)]),
        Component("movement_steel_comb", "box", (ML - 34, 28.0, 1.6), "brushed_alu",
                  [Pose((mx0 + 17, my0 + MD - 52, mz + MOV["H"] - 12))]),
        Component("movement_comb_block", "box", (ML - 30, 10.0, 8.0), "brass",
                  [Pose((mx0 + 15, my0 + MD - 58, mz + MOV["H"] - 18))]),
        Component("movement_comb_screws", "cyl", (2.2, 2.0), "brass",
                  [Pose((mx0 + 22 + i * 19, my0 + MD - 53, mz + MOV["H"] - 10)) for i in range(5)]),
        Component("movement_gear", "cyl", (16.0, 3.0), "brass",
                  [Pose((mx0 + 9.5, MOV_CY, SHAFT_Z), (0, 90, 0))]),
        Component("movement_posts", "cyl", (2.6, MOV["H"] - 3), "brass",
                  [Pose((mx0 + 5 + dx, my0 + 5 + dy, mz + 3)) for dx in (0, ML - 10) for dy in (0, MD - 10)]),
        Component("crank_shaft", "cyl", (2.5, (mx0 + 9.5) - (-L / 2) + 9.0), "brass",
                  [Pose((-L / 2 - 9.0, MOV_CY, SHAFT_Z), (0, 90, 0))]),
        Component("crank_bushing_ring", "cyl", (10.0, 1.6), "brass",
                  [Pose((-L / 2 - 1.6, MOV_CY, SHAFT_Z), (0, 90, 0))]),
        Component("crank_arm", "box", (3.0, 6.0, 28.0), "brass",
                  [Pose((-L / 2 - 12.0, MOV_CY - 3.0, SHAFT_Z - 3.0))]),
        Component("crank_knob", "cyl", (4.5, 18.0), "walnut",
                  [Pose((-L / 2 - 12.0, MOV_CY, SHAFT_Z + 22.0), (0, -90, 0))]),
        Component("paper_strip", "box", (MOV["strip_w"], 105.0, 0.3), "paper",
                  [Pose((MOV_CX - MOV["strip_w"] / 2, my0 - 8, PAPER_Z))]),
        Component("paper_strip_tail", "box", (MOV["strip_w"], 0.3, 34.0), "paper",
                  [Pose((MOV_CX - MOV["strip_w"] / 2, W / 2 + 22, PAPER_Z - 34.0))]),
        Component("paper_strip_bend", "box", (MOV["strip_w"], 22.0, 0.3), "paper",
                  [Pose((MOV_CX - MOV["strip_w"] / 2, W / 2, PAPER_Z))]),
        # spare punched-strip roll (bundled blank strips) resting in the free right-hand bay
        Component("paper_strip_roll", "cyl", (24.0, MOV["strip_w"]), "paper",
                  [Pose((IN_X1 - 6 - MOV["strip_w"], 6.0, FLOOR + 24.0), (0, 90, 0))]),
        Component("hinge_barrels", "cyl", (2.0, 22.0), "brass",
                  [Pose((x, W / 2 + 1.0, H), (0, 90, 0)) for x in (-80.0, 58.0)]),
        Component("hinge_leaves", "box", (22.0, 1.0, 14.0), "brass",
                  [Pose((x, W / 2, H - 15.0)) for x in (-80.0, 58.0)]),
        Component("brass_feet", "cyl", (5.0, 3.0), "brass",
                  [Pose((sx * (L / 2 - 10), sy * (W / 2 - 10), -3.0)) for sx in (-1, 1) for sy in (-1, 1)]),
    ]

    all_parts = parts + [riser, mount, acrylic, cleat, rib] + lid_parts
    ow, od, oh = L, W, H + LID_H
    prod = Product(
        "music-box-kit", "Hand-Crank Music Box Kit", 109, "kit",
        f"Long walnut finger-jointed music-box chest {ow:.0f} x {od:.0f} x {oh + 3:.0f} mm closed "
        f"({ow / 25.4:.1f} x {od / 25.4:.2f} x {(oh + 3) / 25.4:.1f} in, incl. 3 mm feet) with a slatted barrel "
        f"lid ({N_SLATS} birch slats over walnut end ribs, engraved inside), a cut-out music-note front over white "
        "acrylic, crank-shaft hole and paper-strip slot. INCLUDES a 30-note paper-strip hand-crank movement, "
        "3 blank strips and a strip punch.",
        all_parts, components=comps, priority=1, camera="front_3q",
        hardware=[
            "30-note paper-strip hand-crank music movement - INCLUDED (drop-shipped catalog part, ESTIMATE "
            f"${MOVEMENT_COST:.0f} wholesale incl. strips + punch). Interior and mounting plate sized for an "
            f"ASSUMED footprint of {MOV['L']:.0f} x {MOV['D']:.0f} x {MOV['H']:.0f} mm, M3 holes at "
            f"{MOV['holes'][0]:.0f} x {MOV['holes'][1]:.0f} mm, crank shaft {MOV['shaft_z']:.0f} mm and paper "
            f"path {MOV['paper_z']:.0f} mm above its base, {MOV['strip_w']:.0f} mm strip - lock ONE SKU, "
            "measure it and adjust MOV in kit_music_box_kit.py before the first order.",
            "3 x blank 30-note punch strips + 1 strip hole punch (bundled with the movement)",
            "4 x M3 x 8 mm pan-head screws + nuts (movement to mounting plate), if the movement has no screws",
            "2 x small brass butt hinges about 22 x 14 mm (leaf) with 2 mm brass screws",
            "4 x brass dome feet, 10 mm (self-adhesive or pin-in)",
            "Wood glue (Titebond II)",
        ],
        assembly=[
            "Peel the masking from all parts. Find the walnut box panels: bottom, front (music pattern), "
            "back (long slot), left (round hole, rosette) and right (rosette).",
            "Press the two walnut movement risers into the four slots in the bottom panel, short tabs down. A drop of glue is optional.",
            "Dry-fit the four walls onto the bottom (finger joints). Engraved rosettes face out; the round crank hole "
            "is on the LEFT and the paper slot is on the back. When everything fits, glue the joints and hold with "
            "painter's tape for 30 minutes.",
            "Slide the white acrylic, film peeled, down behind the front panel until it rests on the floor. "
            "Glue the two narrow walnut cleats into the front corners against the side walls to hold it.",
            f"Lid: stand the two walnut end ribs upright {L - 2 * t6:.0f} mm apart (inside faces) on a flat table, "
            f"flat edge down. Glue the {N_SLATS} birch slats one by one onto the curved rib edges, ends flush "
            "with the outer faces of the ribs, starting at the back. The text slat goes on top in the middle, "
            "engraved face INSIDE, with the 'back' flourish slat on the hinge side and the 'front' one on the "
            "other. Leave a hair gap between slats. Tape round the barrel for 1 hour.",
            "Screw the two brass hinges across the back joint: one leaf on the back wall, one on the lid's back slat.",
            "Movement (included): remove its crank handle, screw the movement to the birch mounting plate "
            "(crank toward the engraved CRANK SIDE), drop the plate onto the riser tabs so the shaft passes "
            "through the left hole, then refit the crank outside.",
            "Punch your song into a blank strip, feed it through the back slot into the movement rollers and turn the crank to play.",
            "Stick or pin the four brass feet under the corners. No finish is needed: walnut and birch come off the laser finished.",
        ],
        sample_text="OUR SONG — 06.14.2025",
        personalization="Lid-inside line on the crown slat: title + date (e.g. OUR SONG — 06.14.2025); the song is "
                        "the customer's punched strip",
        process_notes=(
            "FIX 2026-10-29 (audit 1, #4): the hero movement is now BUNDLED (drop-shipped catalog part, about "
            f"${MOVEMENT_COST:.0f} wholesale ESTIMATE); the case is the long chest of the concept "
            f"({L:.0f} mm, was 178); the lid is a slatted barrel ({N_SLATS} birch slats on walnut end ribs, the "
            "text and flourishes engraved inside the crown slats) instead of the slab lid with a living hinge. "
            "Maple 3.2 -> birch 3.0; frosted acrylic -> Ponoko white 3 mm. No paint, stain, oil or solvent by "
            "anyone.\n\n"
            "Vendor split: everything laser goes to Ponoko in ONE order: walnut 6.4 (case, ribs, risers, cleats; "
            "Pololu has no walnut, largest part the 240 x 85 mm front, well inside 295 x 508 mm), birch 3 (slats, "
            "mounting plate; Ponoko stocks birch, so no second laser vendor) and white 3 mm acrylic (the only "
            "acrylic colour; frosted/opal is a specialist sheet). The movement, strips, punch, hinges, screws and "
            "feet are drop-shipped by the hardware supplier.\n\n"
            "Price $109 (was $89 for an empty case; the audit called that weak against $40-70 Etsy boxes that "
            "include a movement). It is a guess; at costing.py's unverified rates (cut $0.15-0.25/in, $1/sq in "
            "engraving, Ponoko assumed equal to Pololu) the batch-10 cost is about $186 per kit (-71% at $109; scratch cost_kit, incl. ~$30 movement + strips + hardware + box; the old empty case was ~$178, -100% at $89), mostly the "
            "front-pattern cut length and walnut sheet, so no price near $109 reaches a 50% margin. Get a "
            "real Ponoko quote before listing. "
            "Front pattern webs are >= 2 mm but delicate; cut the front last with air assist. Slats are plain "
            "rectangles (equal chords of a 108 x 44 mm half-ellipse) glued to the rib edges: no living hinge, "
            "no bending. The movement footprint "
            f"({MOV['L']:.0f} x {MOV['D']:.0f} x {MOV['H']:.0f} mm, holes, shaft and paper heights) is an assumption "
            "for a common 30-note paper-strip movement - verify against the chosen SKU before cutting."
            + FULFILMENT_TOUCH),
    )
    return prod
