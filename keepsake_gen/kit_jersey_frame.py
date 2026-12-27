"""Advanced flat-pack kit: esports team jersey display frame ("NEON VIPERS — SEASON MVP").

Concept: 09_Ideabook/concepts/round7/64-jersey-frame.png (round7/PROMPT.md concept 64).

A layered walnut wall frame (box-jointed walnut sides with through tabs, back panel, face ring)
holding a layered "jersey" UV printed in team colours (FIX 2026-10-29) with the player name and number
engraved on the torso, a walnut medal cradle (the customer's own medal slides in from the top), a birch
header plate and two birch corner chevrons. Front view coordinates (mm): x across (0 = left edge), z up
(0 = bottom edge). The frame hangs on the wall facing -Y; its back (sawtooth hanger) is at y = 0.

  hanger      bought brass sawtooth hanger + 2 felt bumpers (were 4 keyhole/spacer rails).
  back panel  walnut 3.2, 300 x 360, mortises for the side-board tabs, pilot holes as locators.
  sides       4 walnut 6 boards, 32 mm deep, box-jointed at the corners, 2 through tabs into the
              back panel and 2 into the face ring on each board (tab ends show, as in the concept).
  face ring   walnut 3, 20 mm border, overhangs the sides by 3 mm (shadow line).
  jersey      birch 6 riser (hidden) / birch 3 trim (shows as a 5 mm light outline and through the
              side + cuff stripe slots) / clear acrylic UV printed translucent PRIMARY (sleeves + sides,
              stripe slots) / white acrylic UV printed SECONDARY torso with the name and number
              engraved through the ink / birch 3 collar. 4 brass round-head screws.
  medal       walnut 6 riser x3 + walnut 6 channel (U, open at the top) + walnut 3 lip: the medal
              drops into the channel from the top and the lip holds it in.
  header      birch 6 riser (hidden) + walnut 3 backer (dark rim) + birch 3 plate, engraved.
  corners     birch 3 chevrons on birch 6 risers, bottom corners, 1 brass screw each.

Personalisation: PLAYER, NUMBER, HEADER, PRIMARY, SECONDARY below (or build(...)). Team colours are
UV printed (any colour); PALETTE holds render tints for the presets.

Blender post-step (colours the UV-printed jersey layers, re-renders, re-exports the GLB), after blender_build.py:
  blender -b --factory-startup --python kit_jersey_frame.py -- --samples 64
"""
import math
import os
import sys

SLUG = "jersey-frame"

# ------------------------------------------------------------------ personalisation
PLAYER = "M. NGUYEN"
NUMBER = "07"
HEADER = "NEON VIPERS — SEASON MVP"
PRIMARY = "red"          # sleeves / side panels (translucent)
SECONDARY = "black"      # torso panel carrying the name and number

# Team colours are UV PRINTED (FIX 2026-10-29), so any colour works (hex / Pantone from the team's kit);
# these named colourways are only render tints and the order-form presets: name -> (Blender RGB, transmission).
PALETTE = {
    "red": ((0.42, 0.004, 0.012), 0.35),
    "black": ((0.008, 0.008, 0.009), 0.0),
    "blue": ((0.06, 0.38, 0.92), 0.35),
    "purple": ((0.22, 0.02, 0.75), 0.25),
    "orange": ((1.00, 0.22, 0.005), 0.25),
    "pink": ((0.85, 0.01, 0.25), 0.25),
    "green": ((0.06, 0.42, 0.10), 0.35),
    "white": ((0.86, 0.85, 0.80), 0.0),
}
# Printed parts: jersey_colour = CLEAR acrylic with translucent ink (no white underbase), so the birch trim
# glows through like the concept's translucent red; jersey_torso = WHITE acrylic with opaque ink, and the
# name/number engraved through the ink (white letters).
UV_CLEAR, UV_WHITE = "acrylic_clear_uv_3", "acrylic_white_uv_3"


# ------------------------------------------------------------------ Blender post-step
def _blender_tint():
    """blender_build.py has no UV-print colours; the two printed jersey parts are built clear / white.
    Swap in the printed team colours per part name, re-render, save, re-export the GLB
    (same step as kit_tap_handles.py / kit_swim_waves.py)."""
    import bpy
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import blender_build as BB   # parses --samples / --res after "--"
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    mats = {}
    for part, colour in (("jersey_colour", PRIMARY), ("jersey_torso", SECONDARY)):
        col, tr = PALETTE[colour]
        if part == "jersey_torso":
            tr = 0.0                      # opaque ink on white acrylic
        m = BB.plain(f"uvprint_{part}_{colour}", col, rough=0.06, trans=tr, coat=0.3)
        m.diffuse_color = (*col, 1)
        mats[part] = m
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = 0
    for o in objs:
        m = mats.get(o.name.split(".")[0])
        if m is None:
            continue
        for slot in o.material_slots:
            if slot.material and not slot.material.name.startswith("engrave"):
                slot.material = m
        n += 1
    for o in objs:                      # flat-shade the medal disc (smooth caps read as a ball)
        if o.name.startswith("medal_customer"):
            for f in o.data.polygons:
                f.use_smooth = False
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"TINTED {SLUG}: {n} acrylic parts, GLB "
          f"{os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_tint()
        raise SystemExit(0)

# ------------------------------------------------------------------ generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
import model  # noqa: E402
from builders import T  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

model.MATERIALS.setdefault(UV_CLEAR, dict(
    t=3.0, label="Cast acrylic, clear 3 mm, UV colour printed (Pololu)", render="acrylic_clear", laser=True))
model.MATERIALS.setdefault(UV_WHITE, dict(
    t=3.0, label="Cast acrylic, white 3 mm, UV colour printed (Pololu)", render="cream", laser=True))

# FIX 2026-10-29: maple -> birch (Pololu has no maple); hidden risers and wall rails -> birch.
W6, W3, M3, B6 = "walnut_6", "walnut_3", "birch_3", "birch_6"
tW6, tW3, tM3, tB6 = T(W6), T(W3), T(M3), T(B6)
C = SLOT_CLEARANCE
FONT = "sans"                  # Bahnschrift (geom.FONTS), emboldened slightly below
SHEET = (305.0, 508.0)

# ------------------------------------------------------------------ key dimensions
W, H = 300.0, 360.0            # back panel / face ring
CX = W / 2
INSET = 3.0                    # sides sit 3 mm in from the panel edges (mortise web)
D = 32.0                       # inside depth (side boards), 5 joint segments of 6.4
NSEG = 5
FB = 20.0                      # face ring border
TAB = 30.0                     # tab length along the board
LX, LZ = W - 2 * INSET, H - 2 * INSET   # board lengths: top/bottom, sides

JZ0 = 56.0                     # jersey hem
TRIM = 5.0                     # birch rim around the coloured layer
MEDAL_D = 60.0                 # largest medal (customer's own), up to 5 mm thick
MR = MEDAL_D / 2
MEDAL_C = (CX, 24.0 + 8.0 + MR + 0.6)
CRADLE = (CX - 42.0, 24.0, 84.0, MEDAL_C[1] + 6.0 - 24.0)   # x, z, w, h: a low cup, medal top half shows
PLATE = (CX - 118.0, 304.0, 236.0, 30.0)  # header plate x, z, w, h
BR_LEG, BR_W = 54.0, 10.0      # corner chevrons
BR_O = 22.0
SCREW_R, PILOT_R = 1.9, 1.0     # #6 clearance 3.8 mm, 2 mm pilot
HEAD_R, HEAD_H = 3.4, 2.4

# y stack (toward the viewer = -y)
# FIX 2026-10-29: the 4 keyhole/spacer rails are replaced by a bought sawtooth hanger + 2 felt bumpers,
# and the back panel is walnut 3.2 (its face looks the same; the board back tabs are 3.2 long).
Y_PANEL = 0.0
TP = tW3                       # back panel thickness
Y0 = Y_PANEL - TP              # front face of the back panel
Y_RING = Y0 - D


# ------------------------------------------------------------------ helpers
def up(y_back, dz=0.0):
    return Pose((-W / 2, y_back, dz), (90, 0, 0))


def up_flip(y_back, t):
    """Turned over: mirror about the frame centre line."""
    return Pose((W / 2, y_back - t, 0.0), (90, 0, 180))


def _euler_for(cols):
    """Blender XYZ euler (deg, multiples of 90) whose rotation maps local x, y, z to cols."""
    def rx(a):
        c, s = round(math.cos(a)), round(math.sin(a))
        return [[1, 0, 0], [0, c, -s], [0, s, c]]

    def ry(a):
        c, s = round(math.cos(a)), round(math.sin(a))
        return [[c, 0, s], [0, 1, 0], [-s, 0, c]]

    def rz(a):
        c, s = round(math.cos(a)), round(math.sin(a))
        return [[c, -s, 0], [s, c, 0], [0, 0, 1]]

    def mul(a, b):
        return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    for ax in range(4):
        for ay in range(4):
            for az in range(4):
                r = mul(rz(az * math.pi / 2), mul(ry(ay * math.pi / 2), rx(ax * math.pi / 2)))
                if all(tuple(r[i][j] for i in range(3)) == tuple(cols[j]) for j in range(3)):
                    return (ax * 90.0, ay * 90.0, az * 90.0)
    raise ValueError("no euler")


ROT_TB = (180.0, 0.0, 0.0)                                   # u->x, v->-y, t->-z
ROT_SIDE = _euler_for([(0, 0, 1), (0, -1, 0), (1, 0, 0)])    # u->z, v->-y, t->+x


def smooth(g, r=1.0):
    return g.buffer(r, quad_segs=6).buffer(-2 * r, quad_segs=6).buffer(r, quad_segs=6)


def locator(fp, inset=2.0, w=0.5):
    return fp.buffer(-inset).difference(fp.buffer(-inset - w))


def holes(pts, r):
    return unary_union([G.circle(x, z, r, 32) for x, z in pts])


def biggest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def clean(g, w=1.5):
    """Drop slivers thinner than 2*w and keep the main piece."""
    return biggest(g.buffer(-w, join_style="mitre").buffer(w, join_style="mitre").intersection(g.buffer(0.01)))


def mirror_x(g):
    return affinity.scale(g, -1, 1, origin=(CX, 0))


# ------------------------------------------------------------------ frame boards
def tab_centres(L):
    return (L * 0.25, L * 0.75)


def board(L, own_even):
    """Side board, local u along its length (0..L), v = depth (0 back .. D front).
    Box joints in the end t x D regions; through tabs on the back (into the back panel) and
    front (into the face ring) edges."""
    t = tW6
    g = G.rect(L, D)
    seg = D / NSEG
    cut = []
    for i in range(NSEG):
        mine = (i % 2 == 0) == own_even
        if mine:
            continue
        for u0 in (0.0, L - t):
            cut.append(G.rect(t, seg, u0, i * seg))
    tabs = []
    for uc in tab_centres(L):
        tabs.append(G.rect(TAB, TP, uc - TAB / 2, -TP))
        tabs.append(G.rect(TAB, tW3, uc - TAB / 2, D))
    g = unary_union([g.difference(unary_union(cut))] + tabs)
    import shapely
    return shapely.set_precision(g.buffer(0), 0.001)


def mortises():
    """Through mortises (front view) for all board tabs: same layout in back panel and face ring."""
    m, h = [], C / 2
    for uc in tab_centres(LX):
        x = INSET + uc
        for z0 in (INSET, H - INSET - tW6):
            m.append(G.rect(TAB + C, tW6 + C, x - TAB / 2 - h, z0 - h))
    for uc in tab_centres(LZ):
        z = INSET + uc
        for x0 in (INSET, W - INSET - tW6):
            m.append(G.rect(tW6 + C, TAB + C, x0 - h, z - TAB / 2 - h))
    return unary_union(m)


# ------------------------------------------------------------------ jersey
NECK = (0.0, 230.0, 27.0, 18.0)   # ellipse dx, dz, rx, ry (relative to CX, JZ0)


def jersey_outline():
    half = [(62, 226), (112, 186), (95, 150), (75, 166), (74, 8), (70, 0)]
    # right half top -> hem, then the left half hem -> top (closes across the shoulders)
    pts =[(CX + x, JZ0 + z) for x, z in half] + [(CX - x, JZ0 + z) for x, z in reversed(half)]
    g = Polygon(pts).buffer(0)
    neck = G.ellipse(CX + NECK[0], JZ0 + NECK[1], NECK[2], NECK[3], 64)
    return smooth(g.difference(neck), 2.0), neck


def torso_poly():
    pts = [(-46, 8), (46, 8), (52, 30), (52, 170), (34, 226), (-34, 226), (-52, 170), (-52, 30)]
    return Polygon([(CX + x, JZ0 + z) for x, z in pts])


def stripes(red_base):
    """Side stripes and sleeve-cuff stripes (slots in the coloured layer, birch shows through)."""
    side = G.rect(6.0, 128.0, CX + 58.0, JZ0 + 22.0)
    a, b = (112.0, 186.0), (95.0, 150.0)      # cuff edge (dx, dz)
    ux, uz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(ux, uz)
    nx, nz = -uz / L, ux / L                  # normal; make it point into the sleeve (toward -x)
    if nx > 0:
        nx, nz = -nx, -nz
    off = 11.0
    p0 = (CX + a[0] + nx * off - ux / L * 20, JZ0 + a[1] + nz * off - uz / L * 20)
    p1 = (CX + b[0] + nx * off + ux / L * 20, JZ0 + b[1] + nz * off + uz / L * 20)
    cuff = LineString([p0, p1]).buffer(2.5, cap_style="flat").intersection(red_base.buffer(-5.0))
    right = unary_union([side, cuff])
    return unary_union([right, mirror_x(right)])


# ------------------------------------------------------------------ build
def build(player=PLAYER, number=NUMBER, header=HEADER, primary=PRIMARY, secondary=SECONDARY):
    pkey, skey, seng = UV_CLEAR, UV_WHITE, "eng_frost"
    parts, comps, bad = [], [], []
    mort = mortises()

    # ---- frame

    S, neck = jersey_outline()
    cr = G.rrect(CRADLE[2], CRADLE[3], 6.0, CRADLE[0], CRADLE[1])
    notch = cr.buffer(1.5, join_style="mitre")
    header_plate = G.rrect(PLATE[2], PLATE[3], 2.0, PLATE[0], PLATE[1])
    header_back = header_plate.buffer(2.5, join_style="round")
    header_riser = header_plate.buffer(-3.0)
    br_outer = Polygon([(BR_O, BR_O), (BR_O + BR_LEG, BR_O), (BR_O, BR_O + BR_LEG)])
    chevron = smooth(br_outer.difference(affinity.translate(br_outer, BR_W, BR_W)), 0.8)
    br_screw = (BR_O + 5.0, BR_O + 5.0)
    jersey_riser = clean(S.buffer(-6.0).difference(notch))

    jersey_screws = [(CX + 60.0, JZ0 + 13.0), (CX - 60.0, JZ0 + 13.0),
                     (CX + 80.0, JZ0 + 190.0), (CX - 80.0, JZ0 + 190.0)]
    header_screws = [(PLATE[0] + 10.0, PLATE[1] + PLATE[3] / 2), (PLATE[0] + PLATE[2] - 10.0, PLATE[1] + PLATE[3] / 2)]
    corner_screws = [br_screw, (W - br_screw[0], br_screw[1])]

    panel_pilots = holes(jersey_screws + header_screws + corner_screws, PILOT_R)
    panel = G.rect(W, H).difference(mort).difference(panel_pilots)
    ring = G.rect(W, H).difference(G.rrect(W - 2 * FB, H - 2 * FB, 2.0, FB, FB)).difference(mort)

    parts += [
        Part("back_panel", W3, panel, poses=[up(Y_PANEL)],
             note="Back panel, walnut 3.2: 8 through mortises for the side-board tabs and 2 mm pilot holes for "
                  "the brass screws (they double as locators for the risers; no engraved locator lines)."),
        Part("face_ring", W3, ring, poses=[up(Y_RING)],
             note="Front face ring, 20 mm border; the side-board tabs show through its 8 mortises."),
    ]
    tb = board(LX, True)
    sd = board(LZ, False)
    parts += [
        Part("side_top_bottom", W6, tb,
             poses=[Pose((INSET - W / 2, Y0, H - INSET), ROT_TB), Pose((INSET - W / 2, Y0, INSET + tW6), ROT_TB)],
             note="Top and bottom boards (box joints at the ends, tabs on both long edges). Cut 2."),
        Part("side_left_right", W6, sd,
             poses=[Pose((INSET - W / 2, Y0, INSET), ROT_SIDE),
                    Pose((W - INSET - tW6 - W / 2, Y0, INSET), ROT_SIDE)],
             note="Left and right boards. Cut 2."),
    ]

    # ---- jersey
    red_base = S.buffer(-TRIM)
    strp = stripes(red_base)
    jh = holes(jersey_screws, SCREW_R)
    red = clean(red_base.difference(strp).difference(notch)).difference(jh)
    for x, z in jersey_screws:
        if not G.circle(x, z, SCREW_R + 2.2).within(red_base.difference(strp).difference(notch)):
            bad.append(f"jersey screw at ({x:.0f},{z:.0f}) too close to an edge")
    torso = clean(torso_poly().intersection(red_base).difference(neck).difference(notch.buffer(3.0)))
    if torso.intersection(jh.buffer(2.0)).area > 0:
        bad.append("torso covers a jersey screw")
    tc = torso.bounds
    tw = (tc[2] - tc[0]) - 14.0
    name_g = G.text(player, FONT, 13.0, CX, 0, "center", 0.6, max_w=78.0).buffer(0.25)
    name_g = G.fit_block_center(name_g, CX, JZ0 + 180.0)
    num_g = G.text(number, FONT, 74.0, CX, 0, "center", 2.0, max_w=tw - 4).buffer(0.4)
    num_g = G.fit_block_center(num_g, CX, JZ0 + 116.0)
    torso_eng = unary_union([name_g, num_g])
    if not torso_eng.within(torso.buffer(-3.0)):
        bad.append("name / number runs off the torso panel")
    collar = (G.ellipse(CX + NECK[0], JZ0 + NECK[1], NECK[2] + 9.0, NECK[3] + 9.0, 64)
              .difference(neck.buffer(0.01)).intersection(red_base))
    collar = smooth(biggest(collar), 0.8)
    maple = S.difference(notch).difference(jh)
    parts += [
        Part("jersey_riser", B6, jersey_riser.difference(holes(jersey_screws, PILOT_R)), poses=[up(Y0)],
             note="Hidden walnut riser: lifts the jersey 6 mm off the back panel (shadow). 2 mm pilot holes."),
        Part("jersey_trim", M3, maple, poses=[up(Y0 - tB6)],
             note="Birch jersey outline; shows as a 5 mm rim and through the stripe slots of the colour layer."),
        Part("jersey_colour", pkey, red, poses=[up(Y0 - tB6 - tM3)],
             note=f"Clear acrylic, UV printed on the top face in team colour 1 ({primary}) with translucent ink "
                  "(no white underbase), so the birch trim glows through; side and cuff stripe slots cut through."),
        Part("jersey_torso", skey, torso, engrave=torso_eng, engrave_render=seng,
             poses=[up(Y0 - tB6 - tM3 - T(pkey))],
             note=f"White acrylic, UV printed on the top face in team colour 2 ({secondary}), opaque ink; then the "
                  "player name and number are ENGRAVED through the ink on the same face (they read white)."),
        Part("jersey_collar", M3, collar, poses=[up(Y0 - tB6 - tM3 - T(pkey) - T(skey))],
             note="Birch collar band, glued on the torso at the neckline."),
    ]
    y_screw_j = Y0 - tB6 - tM3 - T(pkey)

    # ---- medal cradle
    mc = MEDAL_C
    chan = cr.difference(unary_union([G.circle(*mc, MR + 0.6, 96),
                                      G.rect(2 * (MR + 0.6), 200, mc[0] - MR - 0.6, mc[1])]))
    lip = cr.difference(unary_union([G.circle(*mc, MR - 4.0, 96),
                                     G.rect(2 * (MR - 4.0), 200, mc[0] - MR + 4.0, mc[1])]))
    y_cr = Y0
    parts += [
        Part("cradle_riser", W6, cr, poses=[up(y_cr - i * tW6) for i in range(3)],
             note="Medal cradle riser. Cut 3, glued in a stack (brings the medal in front of the jersey)."),
        Part("cradle_channel", W6, smooth(chan, 0.6), poses=[up(y_cr - 3 * tW6)],
             note=f"U channel, open at the top: takes a medal up to {MEDAL_D:.0f} mm across, 5 mm thick."),
        Part("cradle_lip", W3, smooth(lip, 0.6), poses=[up(y_cr - 4 * tW6)],
             note="Front lip; holds the medal in the channel."),
    ]
    if Y0 - (y_cr - 4 * tW6 - tW3) > D - 1.0:
        bad.append("cradle hits the face ring")

    # ---- header
    htxt = G.text(header, FONT, 12.5, 0, 0, "center", 0.8, max_w=PLATE[2] - 2 * 20.0 - 6.0).buffer(0.2)
    htxt = G.fit_block_center(htxt, CX, PLATE[1] + PLATE[3] / 2)
    heng = unary_union([htxt, G.border_line(PLATE[2], PLATE[3], 2.5, 0.5, PLATE[0], PLATE[1], 1.0)])
    hh = holes(header_screws, SCREW_R)
    parts += [
        Part("header_riser", B6, header_riser.difference(holes(header_screws, PILOT_R)), poses=[up(Y0)],
             note="Hidden riser under the header."),
        Part("header_backer", W3, header_back.difference(hh), poses=[up(Y0 - tB6)],
             note="Walnut backer: shows as a dark 2.5 mm rim round the header plate."),
        Part("header_plate", M3, header_plate.difference(hh), engrave=heng, poses=[up(Y0 - tB6 - tW3)],
             note="Birch header plate, team / title engraved on the top face."),
    ]
    y_screw_h = Y0 - tB6 - tW3 - tM3

    # ---- corner chevrons (left set; the right one is the same part turned over)
    bh = holes([br_screw], SCREW_R)
    parts += [
        Part("corner_riser", B6, chevron.difference(holes([br_screw], PILOT_R)),
             poses=[up(Y0), up_flip(Y0, tB6)], note="Birch riser under each corner chevron. Cut 2."),
        Part("corner_chevron", M3, chevron.difference(bh), poses=[up(Y0 - tB6), up_flip(Y0 - tB6, tM3)],
             note="Birch corner chevron. Cut 2; turn one over for the right-hand corner."),
    ]
    y_screw_c = Y0 - tB6 - tM3

    # ---- layout checks
    opening = G.rect(W - 2 * FB, H - 2 * FB, FB, FB)
    for nm, g in [("jersey", S), ("header", header_back), ("cradle", cr), ("chevron", chevron),
                  ("chevron R", mirror_x(chevron))]:
        if not g.within(opening):
            bad.append(f"{nm} is outside the face-ring opening")
    for a, b, nm in [(S, header_back, "jersey/header"), (S, chevron, "jersey/chevron"),
                     (S, mirror_x(chevron), "jersey/chevron R"), (cr, chevron, "cradle/chevron")]:
        if a.distance(b) < 2.0:
            bad.append(f"{nm} too close")
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        a, b = sorted((x1 - x0, y1 - y0))
        if a > SHEET[0] or b > SHEET[1]:
            bad.append(f"{p.name} {x1 - x0:.0f} x {y1 - y0:.0f} exceeds the sheet")
    if bad:
        raise ValueError("; ".join(bad))

    # ---- 3D components
    def sp(pts, y):
        return [Pose((x - W / 2, y, z), (90, 0, 0)) for x, z in pts]
    comps += [
        Component("brass_screw_jersey", "cyl", (HEAD_R, HEAD_H), "brass", sp(jersey_screws, y_screw_j)),
        Component("brass_screw_header", "cyl", (HEAD_R, HEAD_H), "brass", sp(header_screws, y_screw_h)),
        Component("brass_screw_corner", "cyl", (HEAD_R, HEAD_H), "brass", sp(corner_screws, y_screw_c)),
        Component("sawtooth_hanger", "box", (64.0, 1.0, 9.0), "brass",
                  [Pose((-32.0, Y_PANEL, H - 40.0))]),
        Component("felt_bumper", "cyl", (6.0, 3.0), "rubber",
                  [Pose((x - W / 2, Y_PANEL, 20.0), (-90, 0, 0)) for x in (30.0, W - 30.0)]),
        Component("medal_customer", "cyl", (MR - 0.5, 4.0), "gold_mirror",
                  sp([mc], y_cr - 3 * tW6 - 0.3)),
    ]
    return parts, comps


def _sheet_estimate(parts):
    """Rough sheet count per material: bounding-box area / (usable 85% of a 305 x 508 sheet)."""
    out = {}
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        out[p.material] = out.get(p.material, 0.0) + (x1 - x0) * (y1 - y0) * p.qty
    return {k: max(1, math.ceil(v / (SHEET[0] * SHEET[1] * 0.85))) for k, v in out.items()}


@product
def jersey_frame():
    parts, comps = build()
    n_pieces = sum(p.qty for p in parts)
    depth = -Y_RING + tW3
    sheets = _sheet_estimate(parts)
    sheet_txt = ", ".join(f"{model.MATERIALS[k]['label'].split(',')[0].split(' 1/')[0]} ({k}) x{v}"
                          for k, v in sheets.items())
    summary = (f"Esports team jersey display frame, {W:.0f} x {H:.0f} x {depth:.0f} mm "
               f"({W / 25.4:.1f} x {H / 25.4:.1f} x {depth / 25.4:.1f} in). A box-jointed walnut wall frame "
               f"with a 20 mm face ring holds a layered jersey (birch trim, UV-printed {PRIMARY} translucent "
               f"sleeves with birch stripes showing through, UV-printed {SECONDARY} torso engraved \"{PLAYER}\" "
               f"and \"{NUMBER}\", birch collar), a walnut medal cradle for the winner's own medal (up to "
               f"{MEDAL_D:.0f} mm), a birch header engraved \"{HEADER}\" and birch corner chevrons. Sawtooth "
               f"hanger. {n_pieces} laser pieces, {len(parts)} distinct parts, 8 brass screws.")
    return Product(
        SLUG, "Esports Jersey Display Frame", 139, "plaque", summary, parts,
        components=comps, camera="wall", stand="wall", priority=1,
        hardware=[
            "6 x #6 x 5/8 in brass slotted round-head wood screws (jersey 4, header 2)",
            "2 x #6 x 1/2 in brass slotted round-head wood screws (corner chevrons)",
            "1 x brass sawtooth picture hanger 64 mm with 2 nails + 2 felt bumpers 12 mm (back panel)",
            "Wood glue (Titebond II), 30 ml - wood-to-wood joints and layers",
            "Clear 5-minute epoxy (2 x 4 ml syringe) or clear gel CA - acrylic-to-wood layers",
            "Medal: the customer's own (not supplied); the slot takes up to 60 mm across and 5 mm thick",
        ],
        assembly=[
            "Peel the masking film from the two printed acrylic parts (the print side faces you). Lay all parts "
            "out on the parts sheet.",
            "Frame box: dry-fit the four walnut side boards at the box-jointed corners (top and bottom boards "
            "take the outer fingers). Push the back tabs of all four boards into the 8 mortises of the back "
            "panel. When it fits, glue the corners and the back tabs, check it is square and leave it 30 minutes.",
            "Hanger: nail the brass sawtooth hanger centred on the back, 40 mm below the top edge, and stick the "
            "two felt bumpers near the bottom corners.",
            "Jersey: glue the birch jersey riser on the back panel so its 4 screw holes line up with the pilot "
            "holes in the panel (push a screw through to locate it). Glue the birch jersey trim on it (edges 6 mm "
            "proud all round, notch at the hem), then the printed team-colour layer centred on the trim (an even "
            "5 mm birch rim), lining up the 4 screw holes. Epoxy the printed torso on top and the birch collar "
            "round its neckline.",
            "Screws: drive the 4 long (5/8 in) brass screws through the jersey into the pilot holes. Snug only; "
            "acrylic cracks if over-tightened.",
            "Medal cradle: glue the 3 cradle risers in a stack in the jersey's hem notch, then the U channel and "
            "the front lip on top, all edges flush, U opening at the top.",
            "Header: glue the hidden birch header riser over its 2 pilot holes, then the walnut backer and the "
            "birch plate (2.5 mm walnut rim all round). Drive the 2 long brass screws through the plate ends.",
            "Corners: glue a birch riser and a birch chevron in each bottom corner (turn one set over for the "
            "right corner) and fix each with a short (1/2 in) brass screw.",
            "Face ring: glue the face ring onto the front tabs of the side boards (the tab ends sit flush in "
            "its mortises). Weight it evenly and leave it 1 hour.",
            "Medal: slide the medal (ribbon removed or folded flat behind it) down into the cradle from the top.",
            "Hang it on one nail or picture hook through the sawtooth hanger.",
        ],
        sample_text=f"{HEADER} / {PLAYER} / {NUMBER} / colours {PRIMARY} + {SECONDARY}",
        personalization="Header line (team + title, up to ~28 characters), player name (up to ~12 characters), "
                        "number (1-2 digits) and two team colours (UV printed, so any colour: give a hex or "
                        "Pantone; presets red, black, blue, purple, orange, pink, green, white). No real team or "
                        "org logos. Change HEADER, PLAYER, NUMBER, PRIMARY and SECONDARY in kit_jersey_frame.py and "
                        "re-run `python run_kits.py jersey-frame`.",
        process_notes=(
            "FIX 2026-10-29/30 (audit 2 #62: flat cartoon jersey, the concept's translucent layered red and maple "
            "trim depth lost; an 8-colour team palette means stocking 8 acrylic colours). The two jersey layers "
            "are now UV PRINTED at Pololu: the sleeves/sides layer is CLEAR acrylic printed with translucent team "
            "colour (no white underbase), so the birch trim and stripe slots glow through like the concept's "
            "translucent red; the torso is WHITE acrylic printed opaque, with the name and number engraved "
            "through the ink (they read white). Any team colours, no colour stock, and no real team or org logos. "
            "Maple became birch (trim, collar, header plate, chevrons); the hidden risers are birch 6; the 4 "
            "keyhole/spacer rails became a bought sawtooth hanger; the back panel is walnut 3.2 with pilot holes "
            "as locators (no engraved locator lines). Old module: _replaced/kit_jersey_frame_pre_fix.py.\n\n"
            "Vendor split: Ponoko cuts the solid walnut (side boards, back panel, face ring, cradle, header "
            "backer; Pololu has no walnut). Pololu cuts the birch and both acrylic jersey layers, UV prints "
            "the two jersey layers (only Pololu offers UV print) and engraves the torso and header plate, so "
            "every per-order part comes from one vendor and the walnut frame is stock that Ponoko batch-cuts. "
            "No coloured acrylic sheet is stocked at all; no paint, stain or solvent by anyone.\n\n"
            "PRICE (a guess; cost_kit.py at costing.py rates, batch of 10, 2026-10-30): $139 kept. Pre-fix about "
            "$238 per unit (-72% margin); now about $200 (-44%): ~$106 Ponoko walnut, ~$78 Pololu birch + "
            "acrylic + UV print, $5 UV setup share (one $50 layout per colourway, reused for every order in "
            "those colours), ~$7 hardware/box, card fee. 50% would need ~$400 at these unverified per-inch "
            "rates; the walnut frame (box joints + face ring, ~$90) is the cost driver. Get a real quote before "
            "pricing; next cut if needed: a birch frame box with only the face ring in walnut.\n\n"
            f"Estimated sheets (305 x 508 mm, bounding-box nesting at 85%): {sheet_txt}. Fonts: geom FONTS 'sans' "
            "(slightly emboldened) for the name, number and header. The printed colours render through a Blender "
            "post-step in this module; blender_build alone shows clear / white. All engraving is on the top face "
            "of each part. The medal is the customer's own and is shown as a plain gold disc. NEEDS A TEST CUT: "
            "the box joints and through tabs (slots are thickness + 0.15 mm), the print-then-engrave order on the "
            "torso, and screw torque on the 3 mm acrylic.\n\n"
            "## Fulfilment / touch points\n\n"
            "| Step | Who |\n|---|---|\n"
            "| Cut the walnut frame parts (stock, batch-cut) | Ponoko |\n"
            "| Cut the birch parts and the two acrylic jersey layers, UV print the jersey layers in the order's "
            "colours, engrave torso + header, bag per kit with a printed parts sheet | Pololu |\n"
            "| Hardware bag: 8 brass round-head screws (2 lengths), sawtooth hanger, felt bumpers, glue, epoxy "
            "(standard catalog items) | Hardware supplier, drop-shipped to the packer |\n"
            "| Personalisation: edit HEADER / PLAYER / NUMBER / colours, re-run `python run_kits.py jersey-frame`, "
            "send the torso, header plate and print files | Andrew (about 3 minutes per order) |\n"
            "| Pairing the Ponoko walnut pack with the Pololu pack | Andrew until Ponoko ships stock frames to "
            "Pololu in bulk |\n"
            "| All gluing, screwing, inserting the medal and hanging | Customer |\n\n"
            "Still needs Andrew's hands: the per-order text and colour edit - remove it with a web order form "
            "that writes the five parameters and runs the generator automatically. Nothing is stained, sanded, "
            "painted or pre-glued by anyone; every part comes off the laser (or printer) finished."),
    )
