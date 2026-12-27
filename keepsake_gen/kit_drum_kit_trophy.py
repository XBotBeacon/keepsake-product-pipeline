"""Advanced flat-pack kit: layered drum-kit trophy on a walnut riser base.

Concept: 09_Ideabook/concepts/round4/29-drum-kit.png (round4/PROMPT.md concept #29).

Construction choice: every drum is a real 3D cylinder built from STACKED RINGS
(walnut 6.4 mm shell rings with thin birch 3 mm stripe rings, birch hoops top and
bottom, a frosted white acrylic head dropped into the hoop recess). Flat side-profiles
only read from straight in front; rings read as drums from every angle in the 3D view
and match the concept's striped shells. Part count is kept down by:
  * lug columns are tabs on the shell rings themselves (they line up when stacked),
    hoop claws are tabs on the hoop rings: no separate lug/claw pieces;
  * the two toms are identical (same files, 2 poses each);
  * every ring of one drum shell is the same file, only material alternates.
Stands are two cross-lapped birch plates (4 legs + post) with foot tenons into slots in
the top base layer; the toms sit on a cross-lapped post + arm that drops into a notch
channel on top of the bass drum. The cymbal is a gold mirror acrylic disc.

FIX 2026-10-29 (audit 1 #28): slimmer stands (5 mm legs, 8 mm posts) with dark engraved feet;
birch lug plates with engraved screw heads on every lug column (the concept's lug plates); the
cymbal renders gold; maple -> Baltic birch (Pololu has no maple); the shell layers are solid
discs (the inside of every drum is hidden by its heads), which cuts their cutting time. Previous
version: _replaced/kit_drum_kit_trophy_pre_fix.py.

World: x to the right, -Y faces the camera, z up, base bottom at z = 0.
"""
import math

import numpy as np

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T, flat, upright
import model
from model import SLOT_CLEARANCE, Part, Pose, Product
from products import product

# Cymbal: the same gold mirror acrylic (Ponoko), with its own key only so the render shows the
# ring-engraved brushed look instead of mirroring the pale studio wall.
model.MATERIALS.setdefault("acrylic_gold_3_cymbal", dict(
    t=3.0, label="Mirror acrylic, gold 3 mm (Ponoko stock colour), ring-engraved top face",
    render="brass", laser=True))

tW6, tM6, tM3 = T("walnut_6"), T("birch_6"), T("birch_3")      # tM* = Baltic birch (was maple)
tH = T("acrylic_white_3")
tG = T("acrylic_gold_3_cymbal")
SLOT6 = tM6 + SLOT_CLEARANCE           # slot for a 6 mm birch plate (stands, tom holder, cradles)

# ------------------------------------------------------------------ base
BASE_W, BASE_D, BASE_R = 380.0, 210.0, 12.0
TOP_W, TOP_D = 368.0, 198.0             # stepped top layer
FRAME_WALL = 22.0
PRICE = 149        # old price kept (2026-10-29 policy: loses money at estimated rates); see process_notes
ZB = 3 * tW6                            # base top (19.2 mm; FIX: 3 riser layers, was 4)

# ------------------------------------------------------------------ drums
SHELL_SEQ = ["W", "M", "W", "M", "W"]   # vertical drums: walnut 6.4 / birch 3 stripes
BASS_SEQ = ["W", "M", "W", "M", "W", "M", "W", "M", "W", "M", "W"]
LAYER_T = {"W": tW6, "M": tM3}
LAYER_MAT = {"W": "walnut_6", "M": "birch_3"}


def axes_pose(loc, ex, ey):
    """Pose whose local x/y axes point along ex/ey (local z = ex x ey = thickness direction)."""
    ez = np.cross(ex, ey)
    R = np.column_stack([ex, ey, ez])
    b = math.asin(max(-1.0, min(1.0, -R[2, 0])))
    a = math.atan2(R[2, 1], R[2, 2])
    c = math.atan2(R[1, 0], R[0, 0])
    return Pose(tuple(float(v) for v in loc), tuple(math.degrees(v) for v in (a, b, c)))


def lug_strip(L, w=7.0):
    """Lug plate (local x along the drum axis, 0..L)."""
    return G.rrect(L, w, 1.2, 0.0, -w / 2)


def lug_eng(L):
    """Two engraved screw heads (dark dots) near the ends of a lug plate."""
    return unary_union([G.circle(x, 0.0, 1.8, 32) for x in (5.0, L - 5.0)])


def seq_h(seq):
    return sum(LAYER_T[s] for s in seq)


# bass drum: axis along Y, front head faces the camera
BASS_R, BASS_WALL = 65.0, 8.0
BASS_X, BASS_YF = 0.0, -60.0
BASS_HOOP_R = BASS_R + 4.0
BASS_ZC = ZB + BASS_HOOP_R              # hoops stand on the base
BASS_SHELL_Y0 = BASS_YF + tM6
BASS_SHELL_Y1 = BASS_SHELL_Y0 + seq_h(BASS_SEQ)
NOTCH_D = 4.0                           # tom-mount channel cut in the top of the bass rings

# snare (left, on its own stand) and two identical toms (on the bass drum)
SNARE = dict(R=46.0, wall=7.0, cx=-125.0, cy=-30.0, z0=ZB + 68.0)
TOM = dict(R=40.0, wall=7.0, z0=ZB + 165.0)
TOM_Y = -5.0
TOMS_X = (-48.0, 48.0)
DRUM_H = 2 * tM6 + seq_h(SHELL_SEQ)     # 38.4 mm

# cymbal
CYM_X, CYM_Y, CYM_R = 140.0, 25.0, 55.0
CYM_Z = ZB + 232.0                      # underside of the cymbal disc

TENON_W = 8.0                           # stand / arm tenons into the drum bottom discs


def ring(ro, ri, res=72):
    return G.ring(G.circle(0, 0, ro, res), G.circle(0, 0, ri, res))


def radial_tabs(r0, r1, w, angles):
    tabs = []
    for a in angles:
        tabs.append(affinity.rotate(box(r0, -w / 2, r1, w / 2), a, origin=(0, 0)))
    return unary_union(tabs)


def drum_dims(R, wall, hoop_extra=3.5):
    head_r = R - wall / 2
    return dict(R=R, ri=R - wall, head_r=head_r, hoop_ri=head_r + 0.5, hoop_ro=R + hoop_extra)


def shell_ring(d, lug_angles, notch=False, tenon=False):
    """Solid shell layer (the drum's inside is hidden by its heads) with the lug tabs."""
    g = G.circle(0, 0, d["R"], 72).union(radial_tabs(d["R"] - 1.0, d["R"] + 3.5, 7.0, lug_angles))
    if tenon:
        g = g.difference(tenon_slot())          # the stand / arm tenon reaches into the first layer
    if notch:
        g = g.difference(box(-SLOT6 / 2, d["R"] - NOTCH_D, SLOT6 / 2, d["R"] + 5))
    return g


def hoop_ring(d, claw_angles):
    return ring(d["hoop_ro"], d["hoop_ri"]).union(
        radial_tabs(d["hoop_ro"] - 1.0, d["hoop_ro"] + 3.0, 5.5, claw_angles))


def tenon_slot():
    return G.rect(TENON_W + SLOT_CLEARANCE, SLOT6, -(TENON_W + SLOT_CLEARANCE) / 2, -SLOT6 / 2)


def vertical_drum(name, centers, z0, R, wall, note):
    """Snare / tom: rings stacked flat. Returns parts."""
    d = drum_dims(R, wall)
    lugs = [30 + 60 * k for k in range(6)]
    claws = [22.5 + 45 * k for k in range(8)]
    sr = shell_ring(d, lugs, tenon=True)
    hp = hoop_ring(d, claws)
    head = G.circle(0, 0, d["head_r"], 72)
    bottom = head.difference(tenon_slot())
    hoop_poses, w_poses, m_poses, head_poses, bot_poses = [], [], [], [], []
    for cx, cy in centers:
        z = z0
        hoop_poses.append(flat(cx, cy, z))
        bot_poses.append(flat(cx, cy, z + tM6 - tM3))
        z += tM6
        for s in SHELL_SEQ:
            (w_poses if s == "W" else m_poses).append(flat(cx, cy, z))
            z += LAYER_T[s]
        head_poses.append(flat(cx, cy, z))
        hoop_poses.append(flat(cx, cy, z))
    lug_poses = []
    for cx, cy in centers:
        for a in lugs:
            th = math.radians(a)
            n = np.array([math.cos(th), math.sin(th), 0.0])
            t_ = np.array([-math.sin(th), math.cos(th), 0.0])
            lug_poses.append(axes_pose(np.array([cx, cy, z0 + tM6]) + (R + 3.5) * n,
                                       np.array([0, 0, 1.0]), -t_))
    return [
        Part(f"{name}_lug", "birch_3", lug_strip(seq_h(SHELL_SEQ)), engrave=lug_eng(seq_h(SHELL_SEQ)),
             poses=lug_poses, note="Lug plate: glue on the end of each lug column, screw heads out."),
        Part(f"{name}_hoop", "birch_6", hp, poses=hoop_poses,
             note=f"{note} Top and bottom hoop (same part). The little tabs are the tension claws."),
        Part(f"{name}_shell_walnut", "walnut_6", sr, poses=w_poses,
             note="Shell layer. Line up the lug tabs of every layer so they form straight lug columns."),
        Part(f"{name}_shell_stripe", "birch_3", sr, poses=m_poses,
             note="Birch stripe layer between the walnut layers (same outline)."),
        Part(f"{name}_head", "acrylic_white_3", head, poses=head_poses,
             note="Batter head: drops into the top hoop and rests on the shell."),
        Part(f"{name}_bottom", "birch_3", bottom, poses=bot_poses,
             note="Bottom disc inside the bottom hoop; the stand / tom-arm tenon goes through its slot."),
    ]


def bass_drum():
    d = drum_dims(BASS_R, BASS_WALL, hoop_extra=4.0)
    lugs = [0, 40, 140, 180, 220, 320]          # none at the top (mount channel) or bottom
    claws = [22.5 + 45 * k for k in range(8)]    # lowest claws clear the base by ~2.5 mm
    sr = shell_ring(d, lugs, notch=True)
    hp = hoop_ring(d, claws)
    head_r = d["head_r"]
    txt = unary_union([
        G.text("JAZZ", "serif_bold", 20.0, 0, 13.0, "center", 0.8),
        G.text("BAND", "serif_bold", 20.0, 0, -13.0, "center", 0.8),
        G.text("2026", "serif_bold", 12.0, 0, -34.0, "center", 0.8),
    ])
    txt = G.fit_block_center(txt, 0, 1.0)
    eng = unary_union([txt, G.ring(G.circle(0, 0, head_r - 3.0, 96), G.circle(0, 0, head_r - 4.2, 96))])
    head = G.circle(0, 0, head_r, 96)
    lug_poses = []
    L = seq_h(BASS_SEQ)
    for a in lugs:
        th = math.radians(a)
        n = np.array([math.cos(th), 0.0, math.sin(th)])
        lug_poses.append(axes_pose(np.array([BASS_X, BASS_SHELL_Y0, BASS_ZC]) + (BASS_R + 3.5) * n,
                                   np.array([0, 1.0, 0]), np.array([-math.sin(th), 0.0, math.cos(th)])))
    w_poses, m_poses = [], []
    y = BASS_SHELL_Y0
    for s in BASS_SEQ:
        (w_poses if s == "W" else m_poses).append(upright(BASS_X, y + LAYER_T[s], BASS_ZC))
        y += LAYER_T[s]
    return [
        Part("bass_lug", "birch_3", lug_strip(L), engrave=lug_eng(L), poses=lug_poses,
             note="Bass lug plate: glue along each lug column, screw heads out."),
        Part("bass_hoop", "birch_6", hp,
             poses=[upright(BASS_X, BASS_YF + tM6, BASS_ZC), upright(BASS_X, BASS_SHELL_Y1 + tM6, BASS_ZC)],
             note="Front and back hoop of the bass drum (same part); they stand on the base."),
        Part("bass_shell_walnut", "walnut_6", sr, poses=w_poses,
             note="Bass shell layer. Keep the top notch of every ring aligned: it forms the tom-mount channel."),
        Part("bass_shell_stripe", "birch_3", sr, poses=m_poses,
             note="Birch stripe layer of the bass shell (same outline)."),
        Part("bass_front_head", "acrylic_white_3", head, engrave=eng,
             poses=[upright(BASS_X, BASS_SHELL_Y0, BASS_ZC)],
             note="Front head, engraved JAZZ BAND 2026 on the face that shows. Drops into the front hoop."),
        Part("bass_back_head", "acrylic_white_3", head,
             poses=[upright(BASS_X, BASS_SHELL_Y1 + tH, BASS_ZC)],
             note="Plain back head inside the back hoop."),
    ]


# ------------------------------------------------------------------ stands
def leg_shape(spread, hub_w, hub_z0, foot_tenon=True):
    """Two splayed legs with foot pads (+ tenons below v=0), local u centred on 0."""
    g = []
    for s in (-1, 1):
        g.append(G.line_rect(s * spread, 3.0, s * (hub_w / 2 - 2.5), hub_z0 + 3.0, 5.0))
        g.append(G.rrect(14.0, 5.0, 1.0, s * spread - 7.0, 0.0))
        if foot_tenon:
            g.append(G.rect(6.0, 6.0, s * spread - 3.0, -6.0))
    return unary_union(g)


def stand_pair(name, cx, cy, spread, hub_z0, hub_z1, post_top=None, tenon_h=0.0, collars=(),
               mat="birch_6", note=""):
    """Cross-lapped stand: plate A (XZ plane) carries the post and top tenon, plate B (YZ
    plane) is legs + hub. Local v = height above the base top. Returns parts and foot slots."""
    hub_w = 12.0
    post_w = 8.0
    mid = (hub_z0 + hub_z1) / 2
    hub = G.rect(hub_w, hub_z1 - hub_z0, -hub_w / 2, hub_z0)
    legs = leg_shape(spread, hub_w, hub_z0)
    a = [legs, hub]
    if post_top is not None:
        a.append(G.rect(post_w, post_top - hub_z1 + 1, -post_w / 2, hub_z1 - 1))
        a.append(G.rect(TENON_W, tenon_h, -TENON_W / 2, post_top))
        for cz in collars:
            a.append(G.rrect(hub_w, 7.0, 1.0, -hub_w / 2, cz))
    A = unary_union(a).difference(G.rect(SLOT6, mid - hub_z0 + 20, -SLOT6 / 2, hub_z0 - 20))
    A = A.buffer(0.4, join_style="round").buffer(-0.4, join_style="round")
    B = unary_union([legs, hub]).difference(G.rect(SLOT6, hub_z1 - mid + 1, -SLOT6 / 2, mid))
    feet = unary_union([G.rrect(14.0, 5.0, 1.0, s * spread - 7.0, 0.0) for s in (-1, 1)]).buffer(-0.6)
    parts = [
        Part(f"{name}_A", mat, A, engrave=feet, poses=[upright(cx, cy + tM6 / 2, ZB)],
             note=f"{note} Front-to-back legs plate with the post; slot from below. Feet engraved dark."),
        Part(f"{name}_B", mat, B, engrave=feet, poses=[Pose((cx - tM6 / 2, cy, ZB), (90, 0, 90))],
             note="Side legs plate; slot from above. Cross-lap it onto plate A. Feet engraved dark."),
    ]
    tw = 6.0 + SLOT_CLEARANCE
    slots = []
    for s in (-1, 1):
        slots.append(G.rect(tw, SLOT6, cx + s * spread - tw / 2, cy - SLOT6 / 2))   # A feet
        slots.append(G.rect(SLOT6, tw, cx - SLOT6 / 2, cy + s * spread - tw / 2))   # B feet
    return parts, slots


def tom_mount():
    """Post (YZ plane) in the bass-drum channel + arm (XZ plane) under the two toms."""
    z_ch = BASS_ZC + BASS_R - NOTCH_D            # channel floor
    z_top = TOM["z0"]                            # tom hoop bottoms
    arm_h = 10.0
    mid = z_top - arm_h / 2
    y0, y1 = BASS_SHELL_Y0 + 0.5, BASS_SHELL_Y1 - 0.5
    foot = G.rect(y1 - y0, NOTCH_D + 5.0, y0, z_ch)                     # key in the channel + saddle
    col = G.rect(10.0, z_top - (z_ch + 2), TOM_Y - 5.0, z_ch + 2)
    brace = Polygon([(y0 + 6, z_ch + 8), (TOM_Y - 4, z_ch + 8), (TOM_Y - 4, z_ch + 30)])
    post = unary_union([foot, col, brace]).difference(
        G.rect(SLOT6, arm_h / 2 + 1, TOM_Y - SLOT6 / 2, mid))
    post = post.buffer(0.4, join_style="round").buffer(-0.4, join_style="round")
    post = affinity.translate(post, 0, -ZB)      # local v measured from the base top like the stands
    arm = [G.rect(2 * (TOMS_X[1] + 12), arm_h, -(TOMS_X[1] + 12), z_top - arm_h)]
    for x in TOMS_X:
        arm.append(G.rect(12.0, tM6 - tM3 + 0.01, x - 6.0, z_top - 0.01))         # shoulder inside hoop
        arm.append(G.rect(TENON_W, tM3 + 6.0, x - TENON_W / 2, z_top + tM6 - tM3))  # tenon
    arm = unary_union(arm).difference(G.rect(SLOT6, arm_h / 2 + 1, -SLOT6 / 2, z_top - arm_h - 1))
    arm = arm.buffer(0.4, join_style="round").buffer(-0.4, join_style="round")
    arm = affinity.translate(arm, 0, -ZB)
    return [
        Part("tom_post", "birch_6", post, poses=[Pose((BASS_X - tM6 / 2, 0, ZB), (90, 0, 90))],
             note="Tom holder post: its foot drops into the channel on top of the bass drum. Slot from above."),
        Part("tom_arm", "birch_6", arm, poses=[upright(0, TOM_Y + tM6 / 2, ZB)],
             note="Tom arm: cross-laps onto the post; its two tenons go into the tom bottom discs."),
    ]


def cradles():
    """Two blocks under the bass drum (stop it rolling), tenons into the base top."""
    x_in = 35.0
    h = BASS_ZC - math.sqrt(BASS_R ** 2 - x_in ** 2) - ZB
    y0, y1 = BASS_SHELL_Y0 + 1.0, BASS_SHELL_Y1 - 1.0
    L = y1 - y0
    g = unary_union([G.rect(L, h, y0, 0.0),
                     G.rect(8.0, 6.0, y0 + 8, -6.0), G.rect(8.0, 6.0, y1 - 16, -6.0)])
    poses = [Pose((BASS_X + x_in, 0, ZB), (90, 0, 90)), Pose((BASS_X - x_in - tM6, 0, ZB), (90, 0, 90))]
    tw = 8.0 + SLOT_CLEARANCE
    slots = []
    for x in (BASS_X + x_in, BASS_X - x_in - tM6):
        for yy in (y0 + 8, y1 - 16):
            slots.append(G.rect(SLOT6, tw, x + tM6 / 2 - SLOT6 / 2, yy + 4 - tw / 2))
    return [Part("bass_cradle", "birch_6", g, poses=poses,
                 note="Hidden under the bass drum, left and right; glue the drum onto them.")], slots


def cymbal():
    disc = G.circle(0, 0, CYM_R, 120).difference(tenon_slot())
    eng = [G.ring(G.circle(0, 0, r + 0.25, 120), G.circle(0, 0, r - 0.25, 120))
           for r in (24, 36, 48)]
    eng.append(G.ring(G.circle(0, 0, 13.0, 72), G.circle(0, 0, 11.0, 72)))
    cap = G.circle(0, 0, 9.5, 48).difference(tenon_slot())
    return [
        Part("cymbal", "acrylic_gold_3_cymbal", disc, engrave=unary_union(eng), engrave_render="eng_frost",
             poses=[flat(CYM_X, CYM_Y, CYM_Z)],
             note="Gold mirror acrylic, engraved lathe rings on the top face. Slides over the post tenon."),
        Part("cymbal_cap", "birch_3", cap, poses=[flat(CYM_X, CYM_Y, CYM_Z + tG)],
             note="Cymbal nut: glue on the tenon above the cymbal."),
    ]


def stick():
    L = 150.0
    body = Polygon([(0, -3.5), (L - 14, -2.2), (L - 6, -2.0), (L - 6, 2.0), (L - 14, 2.2), (0, 3.5)])
    tip = G.ellipse(L - 4.5, 0, 4.5, 3.2, res=24)
    g = unary_union([body, tip, G.circle(1.5, 0, 3.5, 24)])
    return g.buffer(0.5, join_style="round").buffer(-0.5, join_style="round")


FULFILMENT = """
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave the walnut 6.4 parts and the white + gold mirror acrylic 3 parts (Ponoko) and the Baltic birch 6 and 3 parts (Pololu) | Fabricators (Ponoko + Pololu) | Send the `.svg` files. Laser edges are the finish: no sanding, stain or paint. Nest the small rings inside the big ring and base-frame drop-outs (see Process notes). Engrave the acrylic with the film on. |
| Pack sheets + glue/pad bag + QR assembly card | Fabricator | Leave parts in the sheet on micro-tabs so the 82 pieces don't get mixed up. |
| Hardware bag: 30 ml wood glue, 3 g CA gel, 4 felt pads | Hardware supplier | All stock catalog items; the fabricator can stock them, or drop-ship. No brass or fasteners needed. |
| Personalised text (bass head, base plate) | Andrew -> fabricator | Edit HEAD_TEXT / PLATE_TEXT at the top of `kit_drum_kit_trophy.py`, run `python run_kits.py drum-kit-trophy`, send the 2 changed SVGs. Only per-order touch; remove it with an order form that fills the text and runs the generator. |
| Gluing the ring stacks (4 drums, base) | Customer | About 2 h plus clamp time. Stacks self-align by the lug tabs; a rubber band around each stack is the clamp. |
| First article / test cut | Andrew (once) | Check the 6.55 mm cross-lap and foot slots on real 6.4 mm stock and that the heads drop into the hoops (0.5 mm radial clearance). Afterwards no hands-on step remains. |
"""

HEAD_TEXT = "JAZZ BAND 2026"
PLATE_TEXT = "OUTSTANDING PERCUSSIONIST"


def base_parts(slots):
    outer = G.rrect(BASE_W, BASE_D, BASE_R, -BASE_W / 2, -BASE_D / 2)
    inner = G.rrect(BASE_W - 2 * FRAME_WALL, BASE_D - 2 * FRAME_WALL, 8.0,
                    -BASE_W / 2 + FRAME_WALL, -BASE_D / 2 + FRAME_WALL)
    top = G.rrect(TOP_W, TOP_D, BASE_R - 6, -TOP_W / 2, -TOP_D / 2).difference(unary_union(slots))
    pw, ph = 236.0, 15.0
    peng = unary_union([G.text(PLATE_TEXT, "serif_bold", 6.0, pw / 2, ph / 2 - 3.0, "center", 0.5, pw - 24),
                        G.border_line(pw, ph, 1.6, 0.5, r=1.2)])
    return [
        Part("base_frame", "walnut_6", outer.difference(inner), poses=[flat(0, 0, 0)],
             note="Bottom riser layer (hollow). The drop-out inside is used to nest drum rings."),
        Part("base_solid", "walnut_6", outer, poses=[flat(0, 0, tW6)],
             note="Third riser layer: solid floor under the slots."),
        Part("base_top", "walnut_6", top, poses=[flat(0, 0, 2 * tW6)],
             note="Stepped top layer with the slots for the stand feet and bass cradles."),
        Part("name_plate", "birch_3", G.rrect(pw, ph, 1.5), engrave=peng,
             poses=[upright(-pw / 2, -BASE_D / 2, (3 * tW6 - ph) / 2)],
             note="Glue on the front of the riser, centred."),
    ]


@product
def drum_kit_trophy():
    parts = []
    parts += bass_drum()
    parts += vertical_drum("snare", [(SNARE["cx"], SNARE["cy"])], SNARE["z0"], SNARE["R"], SNARE["wall"],
                           "Snare.")
    parts += vertical_drum("tom", [(x, TOM_Y) for x in TOMS_X], TOM["z0"], TOM["R"], TOM["wall"],
                           "Tom (2 identical toms).")
    parts += tom_mount()
    # snare stand: shoulder bears on the snare bottom disc
    sn_shoulder = SNARE["z0"] + tM6 - tM3 - ZB
    sn_parts, sn_slots = stand_pair("snare_stand", SNARE["cx"], SNARE["cy"], 36.0, 26.0, 50.0,
                                    post_top=sn_shoulder, tenon_h=tM3 + 6.0, note="Snare stand.")
    cy_shoulder = CYM_Z - ZB
    cy_parts, cy_slots = stand_pair("cymbal_stand", CYM_X, CYM_Y, 40.0, 30.0, 56.0,
                                    post_top=cy_shoulder, tenon_h=tG + tM3,
                                    collars=(95.0, 150.0, cy_shoulder - 12.0), note="Cymbal stand.")
    cr_parts, cr_slots = cradles()
    parts += sn_parts + cy_parts + cr_parts + cymbal()
    parts.append(Part("drumstick", "birch_3", stick(),
                      poses=[Pose((22.0, -88.0, ZB), (0, 0, 4.0)), Pose((30.0, -78.0, ZB), (0, 0, 1.5))],
                      note="Pair of drumsticks, lying loose (or glued) on the base in front of the kit."))
    parts += base_parts(sn_slots + cy_slots + cr_slots)

    total_h = CYM_Z + tG + tM3
    pieces = sum(p.qty for p in parts)
    summary = (f"Layered drum-kit trophy, {BASE_W:.0f} x {BASE_D:.0f} mm footprint, {total_h:.0f} mm tall to the "
               f"cymbal. Stacked-ring walnut/birch drums: bass drum {2 * BASS_HOOP_R:.0f} mm with frosted white "
               f"front head engraved {HEAD_TEXT}, snare {2 * (SNARE['R'] + 3.5):.0f} mm on a cross-lap stand, two "
               f"{2 * (TOM['R'] + 3.5):.0f} mm toms on a holder post, gold mirror acrylic cymbal "
               f"{2 * CYM_R:.0f} mm, two birch drumsticks, on a 3-layer walnut riser with a birch plate engraved "
               f"{PLATE_TEXT}. {len(parts)} distinct parts, {pieces} pieces.")
    return Product(
        "drum-kit-trophy", "Drum Kit Trophy (Outstanding Percussionist)", PRICE, "award", summary, parts,
        camera="front_3q", priority=1,
        hardware=[
            "Wood glue (Titebond II), about 30 ml, for the ring stacks, base layers and plate",
            "Clear CA gel, 3 g, for the acrylic heads and the cymbal cap",
            "4 x 10 mm self-adhesive felt pads under the base",
            "(Assembly aid, optional) 4 rubber bands to clamp the ring stacks while the glue sets",
        ],
        assembly=[
            "Peel the masking film from all acrylic parts. Sort the rings by drum: the bass rings are the "
            "biggest (with a notch at the top), then the snare, then the two tom sets (identical).",
            "Base: glue the hollow base_frame layer, then base_solid, then the slotted base_top (centred, "
            "6 mm step all round) on top. Clamp or weight flat for 30 min. Glue the birch name plate centred on "
            "the front of the riser.",
            "Bass drum: on a flat table, stack the shell layers walnut / birch / walnut ... (11 rings, starting and "
            "ending with walnut) with a thin coat of glue between them. Line up the lug tabs and the top notch of "
            "every ring (push a straight stick through the notches). Glue a birch hoop on each end, then drop the "
            "engraved front head (text facing out, upright) into the front hoop and the plain head into the back "
            "hoop; a few dots of CA gel hold them. Put a rubber band round it while it sets.",
            "Snare and toms: stack the same way - bottom hoop, then the bottom disc inside it (slot across), then "
            "walnut / birch / walnut / birch / walnut layers, top hoop, and the white head in the top hoop. Keep the "
            "lug tabs lined up. Make one snare and two toms. Glue a birch lug plate (screw heads out) on the end of "
            "every lug column of every drum.",
            "Glue the two bass cradles into their slots in the base top (the pair near the centre), then glue the "
            "bass drum onto them with the front head facing forward and both hoops standing on the base.",
            "Tom holder: slide the tom_arm (slot down) onto the tom_post (slot up) to make a T. Drop the post's long "
            "foot into the notch channel on top of the bass drum (glue). Push the two toms down onto the arm "
            "tenons through their bottom-disc slots (glue).",
            "Snare stand: cross-lap snare_stand_B (slot up) into snare_stand_A (slot down) so the four legs make a "
            "cross. Push the four foot tenons into the slots at the left of the base, then push the snare onto "
            "the top tenon through its bottom-disc slot.",
            "Cymbal stand: cross-lap the two cymbal_stand plates the same way and plug them into the slots at the "
            "right of the base. Slide the gold cymbal (engraved rings up) over the top tenon and glue the small "
            "birch cymbal cap on top.",
            "Lay the two drumsticks on the base in front of the kit (a dot of glue keeps them there) and stick the "
            "4 felt pads under the base.",
        ],
        sample_text=f"Bass head: {HEAD_TEXT} / plate: {PLATE_TEXT}",
        personalization=("Bass front head: band/ensemble name + year (2 short lines + year). Base plate: award "
                         "title, 1 line up to ~28 characters."),
        process_notes=(
            "FIX 2026-10-29 (audit 1 #28 scored 3/5: shells good, but blocky stacked-square stands, no brass lugs "
            "or black feet, maple cymbal in the render). Changes: slimmer stands (5 mm legs, 8 mm posts, 10 mm tom "
            "arm) with dark engraved feet; birch lug plates with 2 engraved screw heads on every lug column; the "
            "cymbal is gold mirror acrylic and now renders gold (ring-engraved top face). Maple -> Baltic birch "
            "everywhere (hoops, stripes, stands, tom holder, bottoms, sticks, plate, cap). Cost cuts with no "
            "visible change: the shell layers are solid discs (the drum inside is hidden by the heads), and the "
            "walnut riser is 3 layers (19 mm) instead of 4. No paint, stain or solvent: acrylic is CA-gel glued.\n\n"
            "Vendor split: Ponoko cuts the walnut 6.4 parts (riser layers, shell layers), because Pololu has no "
            "walnut, plus the white 3 mm heads and the gold mirror cymbal (both Ponoko stock colours; 2 acrylic "
            "colours in the kit). Pololu cuts and engraves the Baltic birch 6 and 3 parts (hoops, stripes, stands, "
            "tom holder, cradles, lug plates, bottoms, sticks, cap and the personalised plate). Ponoko also stocks "
            "birch if one shipment is preferred.\n\n"
            "Loses money at estimated rates; needs a real Ponoko/Pololu quote before repricing (50% would need $739). "
            "PRICE (cost pass 2026-10-29, costing.py rates, batch 10, Ponoko assumed at the Pololu rates, $8 "
            "hardware + box): the old build cost about $440 at $149 (margin -196 %); the fixed build about $347 + "
            "card fee. 50 % margin would need $739; the price stays $149. FLAG FOR ANDREW: about 5x the current price; "
            "~70 % of the cost is cut length (82 pieces, many rings and hoops). Get a real Ponoko + Pololu quote, "
            "or plan a lite SKU (fewer stripe layers, one tom).\n\n"
            "Every part fits the 305 x 508 mm sheet (largest: the base layers, 380 x 210 mm). Materials: walnut "
            "6.4 mm (3 riser layers, shell layers), Baltic birch 6 mm (hoops, stands, tom holder, cradles), "
            "Baltic birch 3 mm (stripes, lug plates, bottom discs, sticks, plate, cap), white cast acrylic 3 mm "
            "(heads), gold mirror acrylic 3 mm (cymbal).\n\n"
            "Why stacked rings, not flat side-profiles: profiles only look like drums from straight ahead; rings "
            "give real round drums from every angle (and in the web 3D view) and reproduce the concept's striped "
            "shells. To keep the part count down, the lugs and hoop claws are tabs on the rings (no separate "
            "pieces), the two toms are identical, and each drum's shell rings are one file in two materials. "
            "Nesting: cut walnut shell discs inside the base-frame drop-out (336 x 166 mm). The 3 base layers "
            "(380 x 210) each need their own sheet, so estimated sheet use is about 4 walnut-6, 1 birch-6, "
            "1 birch-3, 1 white acrylic and a gold-acrylic offcut (110 mm disc).\n\n"
            "Differences from the concept: the lug screws are engraved dots on birch lug plates, not brass; the toms and cymbal sit level instead of tilted, the bass drum "
            "has hidden cradles instead of angled spurs, and the toms are the same size. Test cut first: "
            "cross-lap and foot slots are 6.55 mm for 6.4 mm ply; heads have 0.5 mm radial clearance in the "
            "hoops.\n" + FULFILMENT),
    )
