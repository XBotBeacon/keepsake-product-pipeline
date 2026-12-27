"""Advanced flat-pack kit: BBQ cook-off trophy, a kettle grill with a lid that opens.

Concept: 09_Ideabook/concepts/round3/14-bbq-trophy.png (round3/PROMPT.md concept #14).

The kettle bowl and the domed lid are STACKED RINGS (6.4 / 3.2 mm walnut, birch accent
bands), each ring's outer radius taken from a sphere so the stack reads round. The
rings are concentric, so the fabricator nests the whole bowl/lid set out of a few
discs. The lid hangs on a 4 mm brass hinge pin through two walnut cheeks on the
bowl rim's hinge lug; a second brass pin (the prop pin) stops the lid's knuckle
plate so the lid stays propped open. Inside: a laser-cut birch grate resting on a
ledge two rings down, and a two small engraved walnut briskets. Three slanted birch legs
(tabbed into the bowl floor and the base top, locked by a half-lapped Y brace),
two spoked wheels on brass axles, a small ash cup, and a stacked walnut plinth with
an engraved birch plate: "SMOKE SHOW CHILI & BBQ COOK-OFF — GRAND CHAMPION".

World: base centred on the origin, bottom at z = 0, front faces -Y.
Hinge frame (lid, cheeks): x_h lateral, u = radial toward the hinge, v = up from the
rim top; it is turned by HINGE_AZ about Z so the hinge sits at the back-left.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# 2026-10-29 FIX: maple -> Baltic birch (Pololu has no maple; Ponoko stocks birch too).
B3, B6 = "birch_3", "birch_6"
tW3, tW6, tM3, tM6 = T("walnut_3"), T("walnut_6"), T(B3), T(B6)
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ key dimensions (mm)
R = 66.0                      # bowl sphere radius = rim outer radius (132 mm kettle)
# Bowl rings bottom-up. The flattest (lowest) zone uses thin 3.2 mm walnut rings so the steps
# there are half as deep; the birch accent band and the birch rim are the light lines.
BOWL_MATS = (["walnut_6"] + ["walnut_3"] * 6 + [B6, "walnut_6", "walnut_6", "walnut_6", B6])
# Lid rings from the rim up: birch rim band, three walnut 6.4 rings (ring 2 has the handle), then
# thin walnut 3.2 rings for the flat crown so it reads as a smooth dome, not a stepped target.
LID_MATS = ([B6, "walnut_6", "walnut_6", "walnut_6"] + ["walnut_3"] * 6)
BOWL_T = [T(m) for m in BOWL_MATS]
LID_T = [T(m) for m in LID_MATS]
BOWL_Z = [sum(BOWL_T[:i]) for i in range(len(BOWL_T))]      # ring bottoms, from the floor underside
LID_Z = [sum(LID_T[:j]) for j in range(len(LID_T))]         # ring bottoms, from the rim top
N_BOWL, N_LID = len(BOWL_MATS), len(LID_MATS)
BOWL_D, LID_H = sum(BOWL_T), sum(LID_T)
RING_T = LID_T[0]             # lid rim thickness (knuckle plate height)

# base (stacked plinth)
BOT_L, BOT_W = 222.0, 182.0   # bottom slab
FR_L, FR_W, FR_B = 210.0, 170.0, 14.0   # frames (x4)
TR_L, TR_W = 214.0, 174.0     # birch trim frame
TOP_L, TOP_W = 202.0, 162.0   # top slab
N_FRAMES = 4
ZB = tW6 + N_FRAMES * tW6 + tM3 + tW6   # base top surface

# legs (radial plates)
LEG_H = 74.0
ZBOT = ZB + LEG_H             # underside of the bowl floor ring
ZR = ZBOT + BOWL_D            # bowl rim top
LEG_TOP = (23.0, 37.0)        # radial span of the leg top edge
LEG_FOOT = (57.0, 69.0)       # radial span at the base top
LEG_TAB_TOP = (26.0, 34.0)
LEG_TAB_FOOT = (59.0, 67.0)
LEG_AZ = (0.0, 120.0, -120.0) # degrees from the front (-Y), + = toward -X
WHEEL_LEGS = (1, 2)
WHEEL_R = 19.0
WHEEL_Z = ZB + WHEEL_R + 0.6
BRACE_Z = ZB + 44.0
AXLE_D, AXLE_PRESS, AXLE_FREE = 4.0, 3.9, 4.4

# hinge
HINGE_AZ = 38.0               # hinge turned from the back toward the left (FIX: lid seen 3/4, dome shows)
U_PIN, V_PIN = R + 10.0, 8.0  # hinge pin in the hinge frame
STOP_ANG, STOP_DIST = 14.0, 10.5   # prop pin (FIX: ~80 deg open so the dome reads from the front), polar from the hinge pin
OPEN_TARGET = 100.0
KN_X = 0.0                    # knuckle plate centred on x_h = 0
CHEEK_X = tW6 + SC            # cheek centres at +-CHEEK_X
T_RIM = BOWL_T[-1]            # bowl rim ring thickness (cheek tabs drop into it)

TEXT1 = "SMOKE SHOW CHILI & BBQ COOK-OFF"
TEXT2 = "GRAND CHAMPION"


# ------------------------------------------------------------------ small helpers
def fillet(g, r):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def mv(A, v):
    return tuple(sum(A[i][k] * v[k] for k in range(3)) for i in range(3))


def Rx(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [[1, 0, 0], [0, c, -s], [0, s, c]]


def Rz(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def cols(c1, c2, c3):
    return [[c1[i], c2[i], c3[i]] for i in range(3)]


def to_pose(Rm, loc):
    """Rotation matrix -> Blender XYZ euler (R = Rz Ry Rx)."""
    ry = math.asin(max(-1.0, min(1.0, -Rm[2][0])))
    rx = math.atan2(Rm[2][1], Rm[2][2])
    rz = math.atan2(Rm[1][0], Rm[0][0])
    return Pose(tuple(round(c, 5) for c in loc),
                tuple(round(math.degrees(a), 5) for a in (rx, ry, rz)))


I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
# plate standing in the hinge frame's (u, v) plane: local X -> u (+Y), Y -> v (+Z), Z -> x_h
R_UV = cols((0, 1, 0), (0, 0, 1), (1, 0, 0))


def hinge_xform(open_deg):
    """Hinge frame (closed lid) -> world, with the lid swung open by open_deg."""
    pin = (0.0, U_PIN, ZR + V_PIN)
    Ro = Rx(-open_deg)
    Rh = Rz(HINGE_AZ)

    def f(Rl, loc):
        rel = tuple(loc[i] - pin[i] for i in range(3))
        r = mv(Ro, rel)
        p = tuple(pin[i] + r[i] for i in range(3))
        return to_pose(mm(Rh, mm(Ro, Rl)), mv(Rh, p))
    return f


def leg_dir(i):
    a = math.radians(LEG_AZ[i])
    return (-math.sin(a), -math.cos(a))


def radial_rect(d, r0, r1, w):
    """Rectangle along unit direction d from radius r0 to r1, width w (world XY)."""
    g = G.rect(r1 - r0, w, r0, -w / 2)
    return affinity.rotate(g, math.degrees(math.atan2(d[1], d[0])), origin=(0, 0))


def bowl_r(z_rel):
    return math.sqrt(max(R * R - z_rel * z_rel, 0.0))


def lid_sphere():
    H = LID_H
    s = R * R / H                      # (RL + c)
    RL = (s + H) / 2
    return RL, RL - H


def lid_r(h):
    RL, c = lid_sphere()
    return math.sqrt(max(RL * RL - (h + c) ** 2, 0.0))


# ------------------------------------------------------------------ bowl
def bowl_radii():
    outs = [bowl_r(-BOWL_D + BOWL_Z[i] + 0.5 * BOWL_T[i]) for i in range(N_BOWL)]
    outs[-1] = R
    ins = []
    for i, ro in enumerate(outs):
        if i == 0:
            ins.append(0.0)
            continue
        wall = 5.0 if i >= N_BOWL - 2 else 8.0
        ins.append(min(ro - wall, outs[i - 1] - 3.0))
    return outs, ins


def handle_loop(r_at, d, reach=19.0, width=26.0, hole=(4.0, 13.0, 15.0)):
    """D-loop handle lug on a ring of outer radius r_at, pointing along d."""
    lug = G.rrect(reach + 4, width, 4.0, r_at - 4, -width / 2)
    h = G.rrect(hole[1] - hole[0], hole[2], 2.5, r_at + hole[0], -hole[2] / 2)
    g = lug.difference(h)
    return affinity.rotate(g, math.degrees(math.atan2(d[1], d[0])), origin=(0, 0)), \
        affinity.rotate(h, math.degrees(math.atan2(d[1], d[0])), origin=(0, 0))


def hinge_lug_shape():
    """Back lug of the bowl rim (hinge frame x_h, u) with the two cheek slots."""
    lug = G.rrect(26, R + 32 - (R - 8), 4.0, -13, R - 8)
    slots = unary_union([G.rect(tW6 + SC, 16 + SC, cx - (tW6 + SC) / 2, U_PIN - 6 - SC / 2)
                         for cx in (-CHEEK_X, CHEEK_X)])
    return lug, slots


def bowl_parts():
    outs, ins = bowl_radii()
    parts = []
    for i in range(N_BOWL):
        z = ZBOT + BOWL_Z[i]
        g = G.circle(0, 0, outs[i], 128)
        eng = None
        note = f"Bowl ring {i + 1} of {N_BOWL} (from the bottom)."
        if i == 0:
            slots = unary_union([radial_rect(leg_dir(k), LEG_TAB_TOP[0] - SC / 2, LEG_TAB_TOP[1] + SC / 2,
                                             tM6 + SC) for k in range(3)])
            g = g.difference(slots)
            note = "Bowl floor (ring 1). The three leg tabs come up through its slots from below."
        else:
            hole = G.circle(0, 0, ins[i], 128)
            if i == N_BOWL - 2:        # handle ring
                loops, holes = zip(*[handle_loop(outs[i], d) for d in ((1, 0), (-1, 0))])
                g = unary_union([g] + list(loops)).difference(unary_union(holes))
                note = "Bowl ring with the two side handles (left / right)."
            if i == N_BOWL - 1:        # rim with the hinge lug
                lug, slots = hinge_lug_shape()
                lug = affinity.rotate(lug, HINGE_AZ, origin=(0, 0))
                slots = affinity.rotate(slots, HINGE_AZ, origin=(0, 0))
                g = unary_union([g, lug]).difference(slots)
                note = ("Bowl rim (top ring). The hinge lug goes at the back-left; the two walnut "
                        "cheeks drop into its slots.")
            g = g.difference(hole)
        mat = BOWL_MATS[i]
        parts.append(Part(f"bowl_ring_{i + 1:02d}", mat, g, engrave=eng,
                          poses=[Pose((0, 0, z), (0, 0, 0))], note=note))
    return parts, outs, ins


# ------------------------------------------------------------------ hinge parts (hinge frame)
def knuckle_shape():
    """Lid knuckle plate in (u, v): tab in the lid rim notch, ear around the hinge pin."""
    body = Polygon([(R - 5.0, 0.0), (U_PIN - 2.0, 0.0), (U_PIN, V_PIN - 6.5),
                    (U_PIN, V_PIN + 6.5), (R + 4.0, V_PIN + 13.0), (R + 2.5, RING_T + 2.0),
                    (R + 2.5, RING_T), (R - 5.0, RING_T)])
    g = unary_union([body, G.circle(U_PIN, V_PIN, 6.5, 48)])
    g = fillet(g, 0.8)
    return g.difference(G.circle(U_PIN, V_PIN, AXLE_FREE / 2, 32))


def stop_point():
    a = math.radians(STOP_ANG)
    return U_PIN + STOP_DIST * math.cos(a), V_PIN + STOP_DIST * math.sin(a)


def open_angle():
    """Largest swing before the knuckle plate meets the prop pin."""
    kn = knuckle_shape()
    sx, sy = stop_point()
    stop = G.circle(sx, sy, AXLE_D / 2 + 0.05, 32)
    th = 0.0
    while th < 170:
        nxt = th + 0.25
        if affinity.rotate(kn, -nxt, origin=(U_PIN, V_PIN)).intersects(stop):
            break
        th = nxt
    return th


def cheek_shape():
    sx, sy = stop_point()
    hull = unary_union([G.circle(U_PIN, V_PIN, 6.5, 48), G.circle(sx, sy, 5.0, 48),
                        G.rect(22, 1.0, U_PIN - 7, 0.0)]).convex_hull
    tab = G.rect(16, T_RIM, U_PIN - 6, -T_RIM)
    g = unary_union([hull, tab])
    return g.difference(unary_union([G.circle(U_PIN, V_PIN, AXLE_PRESS / 2, 32),
                                     G.circle(sx, sy, AXLE_PRESS / 2, 32)]))


def lid_parts(theta):
    X = hinge_xform(theta)
    parts = []
    radii = [R if j == 0 else lid_r(LID_Z[j] + 0.5 * LID_T[j]) for j in range(N_LID)]
    for j in range(N_LID):
        ro = radii[j]
        g = G.circle(0, 0, ro, 128)
        note = f"Lid ring {j + 1} of {N_LID} (from the rim)."
        eng = None
        if j < N_LID - 1:
            # thin shell (5 mm, rim 7 mm for the knuckle notch) so the inside reads as a bowl
            ri = min(ro - (7.0 if j == 0 else 5.0), radii[j + 1] - 3.0)
            hole = G.circle(0, 0, ri, 128)
            if j == 1:      # front handle (opposite the hinge)
                loop, h = handle_loop(ro, (0, -1), reach=17.0, width=30.0, hole=(4.0, 12.0, 20.0))
                g = unary_union([g, loop]).difference(h)
                note = "Lid ring 2 with the lid handle (points away from the hinge)."
            g = g.difference(hole)
            if j == 0:      # knuckle notch at the back
                g = g.difference(G.rect(tW6 + SC, 6.0, KN_X - (tW6 + SC) / 2, R - 5.0 - SC / 2))
                note = "Lid rim (ring 1). The knuckle plate glues into the notch at the back."
        else:
            note = "Lid top cap (solid)."
            # three vent slots like a real kettle lid
            vl = max(3.0, min(10.0, ro - 9.0))
            vents = unary_union([affinity.rotate(G.rrect(vl, 3.0, 1.5, 5, -1.5), 120 * k + 90,
                                                 origin=(0, 0)) for k in range(3)])
            eng = vents
        mat = LID_MATS[j]
        parts.append(Part(f"lid_ring_{j + 1:02d}", mat, g, engrave=eng,
                          poses=[X(I3, (0, 0, ZR + LID_Z[j]))], note=note))
    kn = Part("lid_knuckle", "walnut_6", knuckle_shape(),
              poses=[X(R_UV, (KN_X - tW6 / 2, 0, ZR))],
              note="Glue the tab into the notch in the lid rim, ear pointing back. The hinge pin "
                   "runs loose through its hole; it rests on the prop pin when the lid is open.")
    return parts + [kn]


def hinge_fixed_parts():
    Xc = hinge_xform(0.0)
    sx, sy = stop_point()
    cheeks = Part("hinge_cheek", "walnut_6", cheek_shape(),
                  poses=[Xc(R_UV, (cx - tW6 / 2, 0, ZR)) for cx in (-CHEEK_X, CHEEK_X)],
                  note="Two pieces. Tabs glue into the slots of the bowl rim lug. Pins press "
                       "into both cheeks: hinge pin (lower) and prop pin (upper, behind).")
    L = 2 * CHEEK_X + tW6
    comps = [Component("hinge_pin", "cyl", (AXLE_D / 2, L), "brass",
                       [Xc(R_UV, (-L / 2, U_PIN, ZR + V_PIN))]),
             Component("prop_pin", "cyl", (AXLE_D / 2, L), "brass",
                       [Xc(R_UV, (-L / 2, sx, ZR + sy))])]
    return [cheeks], comps


# ------------------------------------------------------------------ grate and brisket
def grate_parts(ins):
    gr = ins[N_BOWL - 2] - 0.6
    disc = G.circle(0, 0, gr, 128)
    pitch, slot_w = 7.0, 4.0
    slots = []
    n = int((gr - 6) // pitch)
    for k in range(-n, n + 1):
        x = k * pitch
        for y0, y1 in ((-gr, -2.5), (2.5, gr)):
            slots.append(G.rect(slot_w, y1 - y0, x - slot_w / 2, y0))
    inner = G.circle(0, 0, gr - 5.5, 128)
    s = unary_union(slots).intersection(inner)
    s = unary_union([p for p in G.polys(s.buffer(-0.4).buffer(0.4)) if p.area > 6])
    grate = disc.difference(s)
    z = ZBOT + BOWL_Z[N_BOWL - 2]
    return Part("grate", B3, grate, poses=[Pose((0, 0, z), (0, 0, 0))],
                note="Drops into the bowl and rests on the ledge two rings below the rim."), z + tM3


def brisket_part(z):
    """Two briskets on the grate (2026-10-29 FIX: the concept shows two): a whole flat with
    cross-hatched bark at the front, and a sliced point behind it."""
    k = 0.84
    pts = [(0, 4), (8, 0), (38, 2), (66, 0), (76, 5), (78, 18), (73, 33), (50, 37),
           (25, 36), (6, 34), (0, 22)]
    sh = fillet(Polygon([(x * k, y * k) for x, y in pts]), 2.6)
    bark = G.ring(sh, sh.buffer(-2.4))
    hatch = []
    for i in range(-8, 16):
        x0 = i * 6.0
        hatch.append(LineString([(x0, 0), (x0 + 32, 32)]).buffer(0.5))
        hatch.append(LineString([(x0 + 32, 0), (x0, 32)]).buffer(0.5))
    eng = unary_union([bark, unary_union(hatch).intersection(sh.buffer(-3.2))])
    w, h = sh.bounds[2], sh.bounds[3]
    flat = Part("brisket", "walnut_6", sh, engrave=eng,
                poses=[Pose((-w / 2 - 2, -h - 1, z), (0, 0, -6))],
                note="Brisket 1 (walnut, front): engraved bark and cross-hatch. Sits on the grate "
                     "(a dot of glue, or leave it loose).")
    # sliced point: five slices leaning on each other, drawn as one part with V-notches between them
    L, H, n = 60.0, 22.0, 5
    sw = L / n
    outline = [(0, 2)]
    for i in range(n):
        x0 = i * sw
        outline += [(x0 + 1.0, H - 1.5 - (i % 2) * 1.5), (x0 + sw / 2, H - (i % 2) * 1.2),
                    (x0 + sw - 1.0, H - 1.5 - (i % 2) * 1.5), (x0 + sw, H - 5.0)]
    outline[-1] = (L, H - 6.0)
    outline += [(L, 3), (L - 4, 0), (4, 0)]
    pt = fillet(Polygon(outline), 0.8)
    cuts = unary_union([LineString([(i * sw, H), (i * sw + 1.2, 2.5)]).buffer(0.9) for i in range(1, n)])
    bark2 = G.ring(pt, pt.buffer(-2.2)).difference(cuts.buffer(0.6))
    eng2 = unary_union([bark2, cuts.intersection(pt)])
    point = Part("brisket_slices", "walnut_6", pt, engrave=eng2,
                 poses=[Pose((-L / 2 + 3, 5, z), (0, 0, 4))],
                 note="Brisket 2 (walnut, behind): a row of five slices with engraved bark and slice lines.")
    return [flat, point]


# ------------------------------------------------------------------ legs, brace, wheels, ash cup
def leg_inner(z):
    f = (ZBOT - z) / LEG_H
    return LEG_TOP[0] + f * (LEG_FOOT[0] - LEG_TOP[0])


def leg_outer(z):
    f = (ZBOT - z) / LEG_H
    return LEG_TOP[1] + f * (LEG_FOOT[1] - LEG_TOP[1])


def brace_mid():
    z = BRACE_Z + tM6 / 2
    return (leg_inner(z) + leg_outer(z)) / 2, leg_outer(BRACE_Z) + 4.0


def wheel_r_at():
    return (leg_inner(WHEEL_Z) + leg_outer(WHEEL_Z)) / 2


def leg_shape():
    body = Polygon([(LEG_TOP[0], ZBOT), (LEG_TOP[1], ZBOT), (LEG_FOOT[1], ZB), (LEG_FOOT[0], ZB)])
    tabs = unary_union([G.rect(LEG_TAB_TOP[1] - LEG_TAB_TOP[0], tW6, LEG_TAB_TOP[0], ZBOT),
                        G.rect(LEG_TAB_FOOT[1] - LEG_TAB_FOOT[0], tW6, LEG_TAB_FOOT[0], ZB - tW6)])
    g = unary_union([body, tabs])
    rm, _ = brace_mid()
    lap = G.rect(rm, tM6 + SC, 0, BRACE_Z - SC / 2)
    g = g.difference(lap)
    g = g.difference(G.circle(wheel_r_at(), WHEEL_Z, AXLE_PRESS / 2, 32))
    return g


def leg_parts():
    poses = []
    for i in range(3):
        dx, dy = leg_dir(i)
        c3 = (dy, -dx, 0.0)
        Rm = cols((dx, dy, 0.0), (0, 0, 1), c3)
        poses.append(to_pose(Rm, tuple(-tM6 / 2 * c for c in c3)))
    return Part("leg", B6, leg_shape(), poses=poses,
                note="Three legs. Top tab into the bowl floor, foot tab into the base top, the "
                     "notch half-laps over the Y brace. The axle hole is used on the two back legs; "
                     "on the front leg it stays empty.")


def brace_part():
    rm, rend = brace_mid()
    arms, slots = [], []
    for i in range(3):
        d = leg_dir(i)
        arms.append(radial_rect(d, 0, rend, 14.0))
        slots.append(radial_rect(d, rm - SC / 2, rend + 1, tW6 + SC))
    g = unary_union(arms + [G.circle(0, 0, 13, 64)])
    g = fillet(g, 1.5).difference(unary_union(slots))
    return Part("leg_brace", B6, g, poses=[Pose((0, 0, BRACE_Z), (0, 0, 0))],
                note="Y brace: its three slots half-lap with the notches in the legs.")


def wheel_geom():
    hub, n, w = 5.5, 6, 2.8
    r_in = 13.5
    strokes = [G.circle(0, 0, hub, 48)]
    for k in range(n):
        a = 2 * math.pi * k / n + math.pi / 2
        strokes.append(LineString([(0, 0), ((r_in + 1) * math.cos(a), (r_in + 1) * math.sin(a))]).buffer(w / 2))
    holes = G.circle(0, 0, r_in, 96).difference(unary_union(strokes))
    holes = unary_union([p for p in G.polys(holes.buffer(-0.5).buffer(0.5)) if p.area > 3])
    axle = G.circle(0, 0, AXLE_FREE / 2, 32)
    tyre = G.circle(0, 0, WHEEL_R, 96).difference(unary_union([holes, axle]))
    rim = G.circle(0, 0, 16.0, 96).difference(unary_union([holes, axle]))
    tyre_eng = G.ring(G.circle(0, 0, WHEEL_R - 1.0, 96), G.circle(0, 0, WHEEL_R - 1.6, 96))
    rim_eng = G.ring(G.circle(0, 0, 15.0, 96), G.circle(0, 0, 14.4, 96))
    return tyre, rim, tyre_eng, rim_eng


def wheel_parts():
    tyre, rim, tyre_eng, rim_eng = wheel_geom()
    washer = G.circle(0, 0, 6.5, 48).difference(G.circle(0, 0, AXLE_FREE / 2, 32))
    r_w = wheel_r_at()
    poses = {"washer": [], "tyre": [], "rim": []}
    axles = []
    for i in WHEEL_LEGS:
        dx, dy = leg_dir(i)
        n = (dy, -dx, 0.0)
        if n[1] > 0:
            n = (-n[0], -n[1], 0.0)
        c1 = (-n[1], n[0], 0.0)
        Rm = cols(c1, (0, 0, 1), n)
        P = (dx * r_w, dy * r_w, WHEEL_Z)

        def at(s):
            return tuple(P[k] + s * n[k] for k in range(3))
        poses["washer"].append(to_pose(Rm, at(tM6 / 2)))
        poses["tyre"].append(to_pose(Rm, at(tM6 / 2 + tW3)))
        poses["rim"].append(to_pose(Rm, at(tM6 / 2 + tW3 + tW6)))
        axles.append(to_pose(Rm, at(-tM6 / 2)))
    ax_len = 20.0
    parts = [
        Part("wheel_washer", "walnut_3", washer, poses=poses["washer"],
             note="Spacer between leg and wheel so the wheel spins clear."),
        Part("wheel_tyre", "walnut_6", tyre, engrave=tyre_eng, poses=poses["tyre"],
             note="Wheel back layer (tyre + spokes)."),
        Part("wheel_rim", B3, rim, engrave=rim_eng, poses=poses["rim"],
             note="Wheel front layer; glue on the tyre, spokes aligned (use the axle to centre it)."),
    ]
    comps = [Component("wheel_axle", "cyl", (AXLE_D / 2, ax_len), "brass", axles)]
    return parts, comps


def ash_parts():
    cup = G.circle(0, 0, 17.0, 96)
    eng = unary_union([G.circle(9.5 * math.cos(a), 9.5 * math.sin(a), 1.6, 24)
                       for a in (2 * math.pi * k / 6 for k in range(6))])
    pan = G.circle(0, 0, 19.5, 96)
    return [
        Part("ash_cup", B6, cup,
             poses=[Pose((0, 0, ZBOT - tM6 * (k + 1)), (0, 0, 0)) for k in range(2)],
             note="Two discs glued under the bowl floor, centred between the legs."),
        Part("ash_pan", "walnut_3", pan, engrave=eng,
             poses=[Pose((0, 0, ZBOT - 2 * tM6 - tW3), (0, 0, 0))],
             note="Glue under the ash cup (dark band)."),
    ]


# ------------------------------------------------------------------ base
def notch_corners(w, h, r):
    g = G.rect(w, h)
    return g.difference(unary_union([G.circle(x, y, r, 32) for x in (0, w) for y in (0, h)]))


def base_parts():
    parts = []
    z = 0.0
    parts.append(Part("base_bottom", "walnut_6", G.rrect(BOT_L, BOT_W, 5.0, -BOT_L / 2, -BOT_W / 2),
                      poses=[Pose((0, 0, z), (0, 0, 0))],
                      note="Bottom slab of the plinth."))
    z += tW6
    frame = G.rrect(FR_L, FR_W, 3.0, -FR_L / 2, -FR_W / 2).difference(
        G.rrect(FR_L - 2 * FR_B, FR_W - 2 * FR_B, 3.0, -FR_L / 2 + FR_B, -FR_W / 2 + FR_B))
    parts.append(Part("base_frame", "walnut_6", frame,
                      poses=[Pose((0, 0, z + k * tW6), (0, 0, 0)) for k in range(N_FRAMES)],
                      note=f"{N_FRAMES} frames glued in a stack on the bottom slab (hollow plinth)."))
    z += N_FRAMES * tW6
    trim = G.rrect(TR_L, TR_W, 3.0, -TR_L / 2, -TR_W / 2).difference(
        G.rrect(TR_L - 2 * FR_B - 4, TR_W - 2 * FR_B - 4, 3.0, -TR_L / 2 + FR_B + 2, -TR_W / 2 + FR_B + 2))
    parts.append(Part("base_trim", B3, trim, poses=[Pose((0, 0, z), (0, 0, 0))],
                      note="Birch trim frame: the light line under the top slab."))
    z += tM3
    top = G.rrect(TOP_L, TOP_W, 4.0, -TOP_L / 2, -TOP_W / 2)
    slots = unary_union([radial_rect(leg_dir(i), LEG_TAB_FOOT[0] - SC / 2, LEG_TAB_FOOT[1] + SC / 2,
                                     tM6 + SC) for i in range(3)])
    top = top.difference(slots)
    top_eng = G.border_line(TOP_L, TOP_W, 6.0, 0.8, -TOP_L / 2, -TOP_W / 2, r=3.0)
    parts.append(Part("base_top", "walnut_6", top, engrave=top_eng,
                      poses=[Pose((0, 0, z), (0, 0, 0))],
                      note="Top slab; the three leg feet drop into its slots."))
    # name plate on the front of the frame stack
    pw, ph = 176.0, 24.0
    plate = notch_corners(pw, ph, 3.0)
    l1 = G.text(TEXT1, "serif_bold", 4.6, pw / 2, ph - 9.0, "center", 0.25, pw - 26)
    l2 = G.text(TEXT2, "serif_bold", 7.6, pw / 2, 4.6, "center", 0.4, pw - 70)
    w2 = l2.bounds[2] - l2.bounds[0]
    yr = 4.6 + 7.6 / 2
    rules = unary_union([G.line_rect(9, yr, pw / 2 - w2 / 2 - 6, yr, 0.8),
                         G.line_rect(pw / 2 + w2 / 2 + 6, yr, pw - 9, yr, 0.8)])
    border = G.ring(plate.buffer(-1.6, join_style="mitre"), plate.buffer(-2.2, join_style="mitre"))
    parts.append(Part("name_plate", B3, plate, engrave=unary_union([l1, l2, rules, border]),
                      poses=[upright(-pw / 2, -FR_W / 2, tW6 + (N_FRAMES * tW6 - ph) / 2)],
                      note="Glue centred on the front of the frame stack."))
    return parts


# ------------------------------------------------------------------ product
FULFILMENT = """
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave all sheets (walnut 6.4, walnut 3.2, birch 6, birch 3), parts left in the sheet on micro-tabs | Fabricator (Ponoko, one order: Pololu has no walnut) | Send the `.svg` files; the bowl and lid rings nest concentrically, so one 300 x 300 mm walnut blank yields most rings. No sanding or finish needed: laser edges are the look. |
| Pack the boards, hardware bag and QR assembly card into the box | Fabricator | Needs the hardware bag in stock (below). |
| Hardware: 4 x 4 mm brass rod cut to 20 mm (hinge pin, prop pin, 2 axles), 4 felt pads, 15 ml wood glue | Hardware supplier (e.g. McMaster 8859K / any hobby brass rod, cut-to-length) | Stocked by the fabricator or drop-shipped as a pre-packed bag. |
| Personalised plate (event / title) | Andrew -> fabricator | Edit TEXT1/TEXT2 in `kit_bbq_trophy.py`, run `python run_kits.py bbq-trophy`, email the new `name_plate.svg`. This is the only per-order touch. Idea to remove it: an order form that writes the two lines into the file automatically (same pipeline as the catalog awards). |
| Assembly (glue the ring stacks, legs, wheels, base) | Customer | About 2 hours plus glue time. No stain, paint or oil: the walnut/birch contrast is from the stock. |
| First article / test cut | Andrew (once) | Check the slot fits (6.15 mm on 6 mm birch legs, 6.55 mm on 6.4 mm walnut), the 3.9 mm press holes and the lid knuckle swing. Afterwards nothing needs Andrew's hands. |
"""


@product
def bbq_trophy():
    theta = open_angle()
    bparts, outs, ins = bowl_parts()
    lparts = lid_parts(theta)
    hparts, hcomps = hinge_fixed_parts()
    grate, z_grate_top = grate_parts(ins)
    brisket = brisket_part(z_grate_top)
    wparts, wcomps = wheel_parts()
    parts = (base_parts() + [leg_parts(), brace_part()] + ash_parts() + bparts
             + [grate] + brisket + lparts + hparts + wparts)
    comps = hcomps + wcomps
    summary = (f"BBQ cook-off trophy: a kettle grill {2 * R:.0f} mm across built from {N_BOWL + N_LID} "
               f"stacked walnut/birch rings, lid hinged on a brass pin and propped open "
               f"(~{theta:.0f} deg) by a second brass pin, laser-cut birch grate and an engraved "
               f"briskets inside, three birch legs with a Y brace and two spoked wheels, on a "
               f"stacked walnut plinth {BOT_L:.0f} x {BOT_W:.0f} mm. Overall about "
               f"{BOT_L:.0f} x 223 x 333 mm high with the lid open (W x D x H). Birch plate: "
               f"{TEXT1} — {TEXT2}.")
    return Product(
        "bbq-trophy", "BBQ Cook-Off Trophy (Opening Kettle Lid)", 119, "award", summary, parts,
        components=comps, camera="front_3q", priority=1,
        hardware=[
            "4 x brass rod 4 mm dia x 20 mm: hinge pin, prop pin and 2 wheel axles (press-fit into 3.9 mm holes)",
            "Wood glue (Titebond II), about 15 ml, for the ring stacks, plinth, ash cup and wheels",
            "4 x 10 mm felt bumpers under the base",
        ],
        assembly=[
            "Pop all parts out of the engraved sheets. Sort the bowl rings (bowl_ring_01 to 12) and lid "
            "rings (lid_ring_01 to 10) by number; the numbers are in the part list.",
            "Plinth: glue the four walnut frames in a stack on the bottom slab, edges flush and centred "
            "(the bottom slab sticks out 6 mm all round). Glue the birch trim frame on top, then the "
            "walnut top slab with the slots toward the frame's open centre. Clamp 30 minutes. Glue the "
            "birch name plate centred on the front of the frames.",
            "Bowl: glue the rings in order on the floor ring (bowl_ring_01, three slots). Each ring "
            "centres itself on the step below; turn the handle ring (11) so the handles point left and "
            "right, and the rim (12) so its hinge lug sits at the back-left. Clamp lightly 30 minutes.",
            "Lid: glue lid_ring_02 to 10 onto the lid rim (01) the same way, handle on ring 02 pointing "
            "straight away from the rim's notch. Glue the knuckle plate into the notch, its round ear "
            "sticking out past the rim.",
            "Hinge: glue the two cheeks into the slots on the rim lug, flat faces parallel. Hold the lid "
            "in place with the knuckle ear between the cheeks and push the hinge pin through the lower "
            "holes (cheek, knuckle, cheek) until flush. Push the prop pin through the upper holes. Open "
            "the lid: it swings back and rests on the prop pin.",
            "Ash cup: glue the two birch discs and then the walnut pan centred under the bowl floor.",
            "Legs: slide the Y brace onto the three legs (the brace slots half-lap into the leg notches). "
            "Push the leg top tabs up into the bowl floor slots and glue. Set the feet into the three "
            "slots in the base top and glue.",
            "Wheels: glue each birch rim on a walnut tyre, spokes lined up (a brass rod through both "
            "holes centres them). Press a brass rod into the axle hole of each back leg from behind, "
            "slide on a washer and a wheel, birch face out. Spin to check.",
            "Drop the grate into the bowl (it sits on the ledge below the rim), set the two briskets on it, "
            "and stick the felt bumpers under the base.",
        ],
        sample_text=f"{TEXT1} — {TEXT2}",
        personalization=("Plate line 1: event (about 32 characters), line 2: title (about 16 characters). "
                         "Optional: a name or year on the brisket."),
        process_notes=(
            "AUDIT FIX 2026-10-29 (AUDIT_1 #15): the open lid is now a real dome: 10 rings (birch rim band, "
            "three walnut 6.4 rings, six walnut 3.2 rings for the flat crown) with a 5 mm shell, so the inside "
            "reads as a bowl instead of a flat concentric 'target'; the hinge sits further round to the "
            "back-left (38 deg) and the lid props open at ~80 deg, so the dome's outside shows from the front. "
            "The flattest part of the bowl uses six 3.2 mm rings instead of three 6.4 mm rings (half-height "
            "steps). A second brisket (a row of five slices) joins the cross-hatched flat. Maple -> Baltic "
            "birch everywhere (legs, brace, grate, accent band, rims, ash cup, trim, plate). The kettle stays "
            "generic: no badge, own handle and leg shapes.\n\n"
            "Vendor split: one Ponoko order for everything. Walnut 6.4/3.2 (rings, plinth, hinge, briskets, "
            "wheels) is Ponoko-only (Pololu has no walnut; largest part the 222 x 182 mm bottom slab, inside "
            "Ponoko's 295 x 508 mm), and Ponoko also cuts the birch 6/3, so splitting the few birch parts off "
            "to Pololu would only add a second box to pair. Brass rod, felt and glue come from the hardware "
            "supplier. No paint, stain, oil or solvent anywhere.\n\n"
            "Price $119 (unchanged) is a guess. Cost at the costing.py method (unverified rates, Ponoko assumed "
            "equal to costing.py's walnut estimate, batch of 10, $8 hardware/box + card fee): old $319 per kit "
            "(-169%), new $325 (-173%). Four walnut plinth frames costed at their full bounding box are ~$73 "
            "of that; the rates (esp. $1/sq in engraving and $0.25/in cut on 6 mm) need a real Ponoko quote "
            "before this kit can be priced. A 50% margin is out of reach at these rates without dropping the "
            "stacked-ring construction itself.\n\n"
            "The bowl and lid are stacked rings whose outer radii follow a sphere. Rings are concentric: cut "
            "them nested from one disc to save walnut. The lid opening angle is computed from where the "
            "knuckle plate meets the prop pin (STOP_ANG / STOP_DIST). Test-cut first: slot fit, the 3.9 mm "
            "press holes for the 4 mm brass, and the lid swing. The plate splits the text over two lines at "
            "the em dash, like the concept.\n"
            + FULFILMENT),
    )
