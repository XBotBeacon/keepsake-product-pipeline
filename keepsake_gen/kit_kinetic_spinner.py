"""Kit: counter-rotating desk kinetic spinner ("TEAM OF THE YEAR 2026"),
concept round4 #27 (09_Ideabook/concepts/round4/27-kinetic-spinner.png).

Layout (front = -Y). As in the concept, a brass crossbar runs left-right in
front of the rotors between two side uprights. It is two 1/4 in rod halves,
each pressed into an upright, that meet in a laminated walnut hub block in the
middle. A short brass stub axle runs from that hub block straight back
(front-to-back, the real rotation axis), and both rotors turn on ball
bearings on it, so the whole face of both rotors is visible from the front:

    crossbar (X) + hub block | tube | BIRCH rotor | tube | WALNUT rotor | tube | collar
                                    (stub axle along Y)

Rotors. Each rotor is ONE flat, open swirl frame (rim + ring/hub + curved
spokes, 3 mm) with 4 wide crescent vanes, each engraved with a name.

Vanes and air (no bending). Each vane is a flat 3 mm blade that crosses its
frame plate at 30 deg along a radial line, half in front of the plate and half
behind, so it reads as a flat swirl disc from the front but works as a
propeller blade. A tongue at each end of the vane passes through a slot in
the frame that is cut to the tilted tongue's exact footprint,
t/sin(phi) + T*cot(phi) wide. That wedges the tongue against opposite slot
walls and holds the 30 deg tilt; the closed slot ends hold it radially.
The vane threads in along its own tilt direction, so no part has to flex.
The walnut vanes tilt +30 deg and the birch vanes -30 deg, so a breath from the
front turns the rotors in opposite directions.

FIX 2026-10-29 (audit 1 #23; previous version in _replaced/kit_kinetic_spinner_pre_fix.py):
bolder, wider swirl blades and spokes; matched uprights (birch / walnut stripe / birch, the
same from both sides); finger-jointed Baltic birch base box with a walnut lid top; maple ->
Baltic birch everywhere (Pololu has no maple). The vane slots are computed per rotor for its
real sheet thickness (walnut 3.2, birch 3.0).
"""
import math

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import finger_box
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

NAMES = ["ALEX", "SAM", "LEO", "MAYA", "NINA", "OMAR", "NOAH", "ELLA"]
BASE_TEXT = "TEAM OF THE YEAR 2026"

T3, T6 = 3.2, 6.4                    # walnut 3.2 / 6.4 (Ponoko solid walnut)
TB3, TB6 = 3.0, 6.0                  # Baltic birch 3 / 6 (Pololu)
PHI = 30.0                           # vane tilt to the frame plate (deg)
ROD_D, ROD_PRESS = 6.35, 6.20        # 1/4 in brass rod; press fit in wood
BRG_OD, BRG_W, BRG_SEAT = 15.875, 4.98, 15.75   # R4ZZ 1/4 x 5/8 x 0.196 in
TUBE_OD = 7.14                       # 9/32 in brass tube, slides on 1/4 in rod
COLLAR_R, COLLAR_W = 6.35, 7.9       # 1/4 in bore shaft collar 1/2 OD x 5/16
HUB_DISC_R = 13.0
SLOT_CL = 0.10                       # slot clearance on the tongue footprint
WEB = 3.0                            # wood left beyond a closed slot end
R_OUT = 115.0

ROTORS = {
    # frame: rim (Rr..Ro), root ring (Ri0..Ri1; birch: hub disc 0..Ri1), window between
    # FIX 2026-10-29 (audit 1 #23): bolder, wider swirl blades (vane W 38 -> 50 / 23 -> 30 mm, swept
    # spokes 7 -> 13 / 5.5 -> 9 mm, bigger name caps). t = sheet thickness the slots are cut for.
    "walnut": dict(Ro=R_OUT, Rr=105.0, Ri0=59.0, Ri1=70.0, W=50.0, bow=0.0, s=+1, mat="walnut_3", t=T3,
                   ang=[112.5, 22.5, -67.5, 202.5], cap=7.5, sweep=-22.0, spoke=13.0),
    "birch": dict(Ro=60.0, Rr=51.0, Ri0=0.0, Ri1=22.0, W=30.0, bow=0.0, s=-1, mat="birch_3", t=TB3,
                  ang=[135.0, 45.0, -45.0, 225.0], cap=5.4, sweep=+22.0, spoke=9.0),
}

# ------------------------------------------------------------------ Y stack
HB = (-1.5 * T6, -0.5 * T6, 0.5 * T6, 1.5 * T6)       # hub block layers -9.6 .. 9.6
TUBE_A, TUBE_B, TUBE_C = 9.525, 3.175, 3.175          # 3/8, 1/8, 1/8 in
Y_M_FRONT = HB[3] + TUBE_A                            # birch frame front face 15.95
Y_M_HUB_END = Y_M_FRONT + 4 * TB3                     # birch frame + 3 hub discs
Y_W_FRONT = Y_M_HUB_END + TUBE_B                      # 31.925
Y_W_HUB_END = Y_W_FRONT + 4 * T3                      # 44.725
Y_COLLAR = Y_W_HUB_END + TUBE_C                       # 47.9
STUB_LEN = 66.7                                       # 2-5/8 in
ROTORS["birch"]["yf"] = Y_M_FRONT
ROTORS["walnut"]["yf"] = Y_W_FRONT

# ------------------------------------------------------------------ stand
BASE_L, BASE_W, BASE_H = 290.0, 110.0, 40.0
BASE_YC = 20.0
Z_TOP = BASE_H + T6                  # walnut 6.4 lid top on the birch box
HC = round(Z_TOP + R_OUT + 12.0, 1)
UP_IN = R_OUT + 12.0                 # inner face of each upright (|x|)
UP_T = TB3 + T3 + TB3                # birch / walnut stripe / birch: both faces match
UP_HALF_D, UP_FOOT = 20.0, 30.0      # half depth of the upright, half foot width
TAB_HALF, TAB_LEN = 12.0, T6 + TB6 + 3.0   # through the walnut lid top + birch lip
ROD_HALF_LEN = 139.7                 # 5-1/2 in each half
HUB_BLOCK_R = 16.0


# ------------------------------------------------------------------ helpers
def polar(r, a):
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


def euler_xyz(R):
    b = math.asin(max(-1.0, min(1.0, -R[2, 0])))
    a = math.atan2(R[2, 1], R[2, 2])
    c = math.atan2(R[1, 0], R[0, 0])
    return tuple(math.degrees(v) for v in (a, b, c))


def spiral(r0, r1, a0, sweep, w, n=28):
    pts = [polar(r0 + (r1 - r0) * i / n, a0 + sweep * i / n) for i in range(n + 1)]
    return LineString(pts).buffer(w / 2, cap_style="round", quad_segs=6)


def tongue_geometry(t=T3):
    """Half-height h of a tongue (in the vane plane) so it fully crosses the
    plate, and the tangential footprint (x0, x1) of the slot it needs, for a
    vane and plate both cut from sheet of thickness t."""
    phi = math.radians(PHI)
    sp, cp = math.sin(phi), math.cos(phi)
    h = (t / 2 + t / 2 * cp) / sp
    xs = []
    for y in (-t / 2, t / 2):
        for w in (-t / 2, t / 2):
            v = (y + w * cp) / sp          # s = +1; the footprint is symmetric
            xs.append(v * cp + w * sp)
    return h, (min(xs) - SLOT_CL / 2, max(xs) + SLOT_CL / 2)


H_TONGUE, FOOT = tongue_geometry()


def tg(R):
    """(h, foot) of the tongues for this rotor's sheet thickness."""
    return tongue_geometry(R.get("t", T3))


def tongue_ranges(R):
    """(u0, u1) of the root and tip tongues; slots are open towards the window."""
    root = ((R["Ri1"] - 7.0) if R["Ri0"] == 0 else (R["Ri0"] + WEB), R["Ri1"] + 1.0)
    tip = (R["Rr"] - 1.0, R["Ro"] - WEB)
    return root, tip


def frame_shape(R):
    Ro, Rr, Ri0, Ri1 = R["Ro"], R["Rr"], R["Ri0"], R["Ri1"]
    parts = [G.circle(0, 0, Ro, 180).difference(G.circle(0, 0, Rr, 180))]
    if Ri0 > 0:
        parts.append(G.circle(0, 0, Ri1, 120).difference(G.circle(0, 0, Ri0, 120)))
        parts.append(G.circle(0, 0, HUB_DISC_R, 64))
        for a in R["ang"]:
            parts.append(spiral(HUB_DISC_R - 1, Ri0 + 1, a + 45 + R["sweep"] / 2, -R["sweep"], 5.0))
    else:
        parts.append(G.circle(0, 0, Ri1, 96))
    for a in R["ang"]:
        parts.append(spiral(Ri1 - 1, Rr + 1, a + 45 - R["sweep"] / 2, R["sweep"], R["spoke"]))
    shape = unary_union(parts).buffer(2.0, quad_segs=6).buffer(-2.0, quad_segs=6)
    return shape


def slots(R):
    out = []
    root, tip = tongue_ranges(R)
    x0, x1 = tg(R)[1]
    for a in R["ang"]:
        th = math.radians(a)
        er = np.array([math.cos(th), math.sin(th)])
        et = np.array([-math.sin(th), math.cos(th)])
        for (u0, u1), open_end in ((root, 1), (tip, 0)):
            a0, a1 = u0 - 0.15, u1 + 0.15
            if open_end == 1:
                a1 = R["Ri1"] + 3.0
            else:
                a0 = R["Rr"] - 3.0
            out.append(Polygon([tuple(er * aa + et * xx) for aa, xx in ((a0, x0), (a1, x0), (a1, x1), (a0, x1))]))
    return unary_union(out)


def vane(R, name, a):
    root, tip = tongue_ranges(R)
    u0, u1 = R["Ri1"] + 0.6, R["Rr"] - 0.6           # blade body stays inside the window
    h, W, bow = tg(R)[0], R["W"], R["bow"]
    top, bot = [], []
    n = 48
    sg = -R["s"]                                       # crescent bulges towards the front
    for i in range(n + 1):
        f = i / n
        u = u0 + (u1 - u0) * f
        b = math.sin(math.pi * f)
        lead = h + (W - h) * b ** 0.6                  # convex leading edge
        trail = -h + 0.42 * W * b ** 1.4               # concave trailing edge -> crescent
        top.append((u, sg * lead))
        bot.append((u, sg * trail))
    body = Polygon(top + bot[::-1])
    tongues = [box(root[0], -h, u0 + 2.0, h), box(u1 - 2.0, -h, tip[1], h)]
    shape = unary_union([body] + tongues).buffer(0.8, quad_segs=6).buffer(-0.8, quad_segs=6)
    shape = shape.intersection(box(root[0], -100, tip[1], 100))
    um = (u0 + u1) / 2
    cap, safe = R["cap"], shape.buffer(-1.5)
    while True:                                        # shrink long names until they sit inside the blade
        txt = G.text(name, "sans", cap, 0, 0, "center", 0.5, (u1 - u0) - 10)
        if math.cos(math.radians(a)) < -1e-6:
            txt = affinity.rotate(txt, 180, origin=(0, 0))
        txt = G.fit_block_center(txt, um, -R["s"] * (W + 0.42 * W) / 2 * 0.95)
        if txt.within(safe) or cap < 3.0:
            break
        cap -= 0.2
    return shape, txt


def vane_frame(R, a):
    th, phi = math.radians(a), math.radians(PHI)
    er = np.array([math.cos(th), 0, math.sin(th)])
    et = np.array([-math.sin(th), 0, math.cos(th)])
    d = math.cos(phi) * et + R["s"] * math.sin(phi) * np.array([0, 1.0, 0])
    n = np.cross(er, d)
    return er, d, n


def vane_pose(R, a):
    er, d, n = vane_frame(R, a)
    t = R.get("t", T3)
    C = np.array([0, R["yf"] + t / 2, HC])
    loc = C - t / 2 * n
    return Pose(tuple(float(v) for v in loc), euler_xyz(np.column_stack([er, d, n])))


def fit_check(R, frame, vanes):
    """Sample every vane solid; any sample inside the plate's thickness must
    fall in a hole of the frame (slot or window), never in wood."""
    bad, inplate = 0, 0
    wood = frame.buffer(-0.03)
    for a, shp in vanes:
        er, d, n = vane_frame(R, a)
        minx, miny, maxx, maxy = shp.bounds
        us, vs = np.meshgrid(np.arange(minx, maxx, 0.5), np.arange(miny, maxy, 0.5))
        us, vs = us.ravel(), vs.ravel()
        keep = shapely.contains_xy(shp.buffer(-0.05), us, vs)
        us, vs = us[keep], vs[keep]
        t = R.get("t", T3)
        for w in np.linspace(-t / 2 + 0.03, t / 2 - 0.03, 5):
            P = np.outer(us, er) + np.outer(vs, d) + w * n
            m = np.abs(P[:, 1]) < t / 2 - 0.03
            inplate += int(m.sum())
            bad += int(shapely.contains_xy(wood, P[m, 0], P[m, 2]).sum())
    return bad, inplate


def spoke_hit(R, frame_raw, sl):
    """Slot area that falls on a spoke (outside the rings) - must be zero."""
    rings = G.circle(0, 0, R["Ro"], 180).difference(G.circle(0, 0, R["Rr"] - 0.5, 180)).union(
        G.circle(0, 0, R["Ri1"] + 0.5, 120).difference(G.circle(0, 0, max(R["Ri0"] - 0.5, 0.01), 120)))
    return sl.intersection(frame_raw.difference(rings)).area


# ------------------------------------------------------------------ stand parts
def upright_shape():
    """In the upright's own plane: local x = world Y, local y = world Z."""
    stem = box(-UP_HALF_D, Z_TOP, UP_HALF_D, HC)
    top = G.circle(0, HC, UP_HALF_D, 48)
    flare = Polygon([(-UP_FOOT, Z_TOP), (UP_FOOT, Z_TOP), (UP_HALF_D, Z_TOP + 34), (-UP_HALF_D, Z_TOP + 34)])
    tab = box(-TAB_HALF, Z_TOP - TAB_LEN, TAB_HALF, Z_TOP + 1)
    shape = unary_union([stem, top, flare, tab]).buffer(1.5, quad_segs=6).buffer(-1.5, quad_segs=6)
    slot = LineString([(0, Z_TOP + 24), (0, HC - 30)]).buffer(2.4, cap_style="round")
    return shape.difference(slot).difference(G.circle(0, HC, ROD_PRESS / 2, 24))


def hub_block():
    disc = G.circle(0, 0, HUB_BLOCK_R, 64)
    cover = disc.difference(G.circle(0, 0, ROD_PRESS / 2, 24))
    core_half = disc.intersection(box(-30, ROD_PRESS / 2, 30, 30))   # tunnel 6.20 wide for the crossbar
    return cover, core_half


# ------------------------------------------------------------------ product
@product
def kinetic_spinner(names=None):
    names = list(names or NAMES)
    assert len(names) == 8, "8 names: the first 4 go on the walnut rotor, the last 4 on the birch rotor"

    def up(y_back, z=HC, x=0.0):
        return Pose((x, y_back, z), (90, 0, 0))

    parts, comps = [], []
    for key, nm in (("walnut", names[:4]), ("birch", names[4:])):
        R = ROTORS[key]
        t = R["t"]
        raw = frame_shape(R)
        sl = slots(R)
        if spoke_hit(R, raw, sl) > 0.2:
            raise ValueError(f"{key}: a vane slot cuts into a spoke")
        frame = raw.difference(sl).difference(G.circle(0, 0, BRG_SEAT / 2, 48))
        hub = G.circle(0, 0, HUB_DISC_R, 64).difference(G.circle(0, 0, BRG_SEAT / 2, 48))
        parts.append(Part(f"{key}_frame", R["mat"], frame, poses=[up(R["yf"] + t)],
                          note=f"{key.title()} rotor swirl frame; 8 angled slots take the vane tongues; "
                               "bearing seat 15.75 mm"))
        parts.append(Part(f"{key}_hub_disc", R["mat"], hub,
                          poses=[up(R["yf"] + t * (i + 2)) for i in range(3)],
                          note=f"3 per rotor, glued behind the frame hub to make a {4 * t:.1f} mm bearing housing"))
        vanes = []
        for a, name in zip(R["ang"], nm):
            shp, txt = vane(R, name, a)
            vanes.append((a, shp))
            parts.append(Part(f"{key}_vane_{name.lower()}", R["mat"], shp, engrave=txt, poses=[vane_pose(R, a)],
                              note=f"Wide swirl vane, tilted {'+' if R['s'] > 0 else '-'}{PHI:.0f} deg; "
                                   f"engraved '{name}' (top face)"))
        bad, n_in = fit_check(R, frame, vanes)
        if bad or n_in == 0:
            raise ValueError(f"{key}: {bad} vane samples inside frame wood ({n_in} checked)")
        for y_back in (R["yf"] + BRG_W, R["yf"] + 4 * t):
            comps.append(Component(f"bearing_R4ZZ_{key}", "cyl", (BRG_OD / 2 - 0.05, BRG_W), "brushed_alu",
                                   [up(y_back)]))

    # hub block (crossbar + stub axle junction)
    cover, core = hub_block()
    parts += [
        Part("hub_block_cover", "walnut_6", cover, poses=[up(HB[1]), up(HB[3])],
             note="Front and back covers; stub-axle hole is a press fit"),
        Part("hub_block_core", "walnut_6", core,
             poses=[up(HB[2]), Pose((0.0, HB[1], HC), (-90, 0, 0))],
             note="2 half-discs glued between the covers leave a 6.2 mm tunnel for the crossbar ends"),
    ]
    # side uprights (FIX: matched): birch face / walnut stripe / birch face, so both uprights look the
    # same from every side and the dark walnut line runs round every edge as in the concept
    ups = upright_shape()
    parts += [
        Part("upright_face", "birch_3", ups,
             poses=[Pose((x, 0.0, 0.0), (90, 0, 90)) for x in
                    (UP_IN, UP_IN + TB3 + T3, -UP_IN - UP_T, -UP_IN - TB3)],
             note="4 identical birch faces: an inner and an outer face on each upright"),
        Part("upright_stripe", "walnut_3", ups,
             poses=[Pose((UP_IN + TB3, 0.0, 0.0), (90, 0, 90)), Pose((-UP_IN - TB3 - T3, 0.0, 0.0), (90, 0, 90))],
             note="Walnut core of each upright, glued between two birch faces (the dark edge stripe)"),
    ]

    # base: finger-jointed birch box with a walnut lid top (dark top band as in the concept); the upright
    # tabs pass through the lid and lock it.
    eng = G.fit_block_center(G.text(BASE_TEXT, "sans", 10.0, 0, 0, "center", 1.4, BASE_L - 60),
                             BASE_L / 2, BASE_H / 2)
    base = finger_box(BASE_L, BASE_W, BASE_H, "birch_6", name="base", lid=True, lid_mat="walnut_6",
                      finger=22.0, engrave_front=eng)
    for p in base:
        p.poses = [Pose((q.loc[0], q.loc[1] + BASE_YC, q.loc[2]), q.rot) for q in p.poses]
        if p.name in ("base_lid_top", "base_lid_lip"):
            q = p.poses[0]
            sl = [G.rect(UP_T + SLOT_CLEARANCE, 2 * TAB_HALF + SLOT_CLEARANCE,
                         x0 - SLOT_CLEARANCE / 2 - q.loc[0], -TAB_HALF - SLOT_CLEARANCE / 2 - q.loc[1])
                  for x0 in (UP_IN, -UP_IN - UP_T)]
            p.shape = p.shape.difference(unary_union(sl))
            p.note = ("Walnut top; the two upright tabs pass through it and lock it on" if p.name == "base_lid_top"
                      else "Birch lip, glued centred under the top (slots aligned); it locates the top in the box")
    parts += base

    # ------------------------------------------------------------ components
    def cyl_y(name, r, y0, length, mat="brass"):
        return Component(name, "cyl", (r, length), mat, [up(y0 + length)])

    def cyl_x(name, r, x0, length, mat="brass"):
        return Component(name, "cyl", (r, length), mat, [Pose((x0, 0.0, HC), (0, 90, 0))])

    x_end = UP_IN + UP_T + COLLAR_W
    comps += [
        cyl_y("stub_axle_brass_1_4in", ROD_D / 2, HB[0], STUB_LEN),
        cyl_y("tube_spacer_A_1_4in", TUBE_OD / 2, HB[3], TUBE_A),
        cyl_y("tube_spacer_B_1_8in", TUBE_OD / 2, Y_M_HUB_END, TUBE_B),
        cyl_y("tube_spacer_C_1_8in", TUBE_OD / 2, Y_W_HUB_END, TUBE_C),
        cyl_y("collar_stub", COLLAR_R, Y_COLLAR, COLLAR_W),
        cyl_x("crossbar_right_brass_1_4in", ROD_D / 2, ROD_D / 2, ROD_HALF_LEN),
        cyl_x("crossbar_left_brass_1_4in", ROD_D / 2, -ROD_D / 2 - ROD_HALF_LEN, ROD_HALF_LEN),
        cyl_x("collar_right", COLLAR_R, UP_IN + UP_T, COLLAR_W),
        cyl_x("collar_left", COLLAR_R, -x_end, COLLAR_W),
    ]

    height = HC + R_OUT
    summary = (f"Counter-rotating desk kinetic spinner, about {BASE_L / 25.4:.1f} in wide x "
               f"{height / 25.4:.1f} in tall x {BASE_W / 25.4:.1f} in deep ({BASE_L:.0f} x {height:.0f} x "
               f"{BASE_W:.0f} mm). Two open swirl rotors, a 230 mm walnut outer rotor and a 120 mm birch inner "
               "rotor, each with 4 wide swirl blades engraved with team members' first names. They spin in "
               "opposite directions on ball bearings behind a brass crossbar held between two matching "
               "birch uprights with a walnut edge stripe. Finger-jointed birch base with a walnut top, "
               f"engraved \"{BASE_TEXT}\".")
    hardware = [
        "2 x brass rod 1/4 in (6.35 mm) x 5-1/2 in (139.7 mm), 360 brass - the two crossbar halves",
        "1 x brass rod 1/4 in x 2-5/8 in (66.7 mm) - stub axle (same supplier, cut-to-length, e.g. OnlineMetals)",
        "4 x ball bearing R4ZZ (or R4-2RS), 1/4 in bore x 5/8 in OD x 0.196 in - 2 per rotor (catalog part)",
        "Brass tube 9/32 in OD x 0.014 in wall (K&S-type, slides on 1/4 in rod): 1 x 3/8 in and 2 x 1/8 in long "
        "- spacers that touch only the bearing inner races",
        "3 x shaft collar, 1/4 in bore, 1/2 in OD x 5/16 in, brass, with set screw + hex key (2 crossbar end "
        "knobs, 1 stub-axle retainer)",
        "Wood glue 1 oz; 2-part 5-minute epoxy (small pack) for the crossbar ends in the hub block",
    ]
    assembly = [
        "Pop all parts out of the boards. The 4 walnut vanes belong to the big walnut frame, the 4 birch vanes "
        "to the small birch frame.",
        "Bearing housings: glue the 3 hub discs of each rotor behind its frame hub (bores lined up). While the "
        "glue is wet, press a bearing into each end of the bore (clamp or vice, with scrap wood) so the stack "
        "stays aligned.",
        "Vanes: lay a frame flat, engraved names up. Each vane has a tongue at each end. Tilt the vane to "
        "about 30 deg and feed both tongues into their two angled slots, sliding the vane along its own tilt "
        "until the tongue ends are flush with the frame faces. Half the vane is then in front of the frame, "
        "half behind. Fit all 4 the same way, then put a drop of wood glue in each slot. The walnut and birch "
        "vanes lean opposite ways; the slots only accept them the right way round.",
        "Uprights: glue each walnut stripe between two birch faces (edges flush, rod holes lined up). Clamp 30 min.",
        "Hub block: glue the two core half-discs between the two covers, flat edges facing each other, so a "
        "square tunnel runs across the middle. Push the stub axle through the covers and the tunnel at once "
        "(press fit) until it is flush with the front cover.",
        "Base: fit the 4 birch walls into the birch bottom (finger joints) with a little glue, engraved panel "
        "at the front. Glue the lid lip centred under the lid top, slots lined up.",
        "Crossbar: press a 5-1/2 in rod into each upright from the outside so 8 mm stays outside. Mix a little "
        "epoxy, put it on the inner rod ends, stand both uprights in the lid slots and slide the rod ends into "
        "the hub-block tunnel from each side until they touch the stub axle. Keep the stub axle pointing "
        "straight back and let it cure 10 min.",
        "Set the lid on the base and press the upright tabs fully home. Slide a brass collar onto each outer "
        "rod end and tighten.",
        "Rotors: on the stub axle slide the 3/8 in tube, the birch rotor (names facing you), a 1/8 in tube, the "
        "walnut rotor, the last 1/8 in tube, then the brass collar. Push the collar until the stack is snug "
        "but both rotors still spin freely, and tighten it.",
        "Blow gently at the front or flick a vane: the walnut and birch rotors spin in opposite directions.",
    ]
    process = (
        "FIX 2026-10-29 (audit 1 #23 scored 3/5: thin rings with small vane tabs, chunky hub, mismatched "
        "uprights, block base). Changes: vanes widened 38 -> 50 mm (walnut) and 23 -> 30 mm (birch) with "
        "bigger names, swept spokes 7 -> 13 mm and 5.5 -> 9 mm, so both rotors read as bold swirl discs; "
        "uprights are now birch 3 / walnut 3 / birch 3 (both identical, both faces birch, dark stripe on every "
        "edge); the base is a finger-jointed Baltic birch box with a walnut 6.4 lid top (the concept's dark top "
        "band); the hub block is walnut. Maple is gone (Pololu has no maple): the inner rotor is Baltic birch 3, "
        "and its slots are recomputed for 3.0 mm sheet.\n\n"
        "Vendor split: Ponoko cuts the walnut parts (walnut 3.2 rotor, vanes, upright stripes; walnut 6.4 lid "
        "top and hub block), because only Ponoko has solid walnut. Pololu cuts and engraves the Baltic birch "
        "parts (birch 3 rotor, vanes and upright faces; birch 6 base box and lid lip) and the base engraving. "
        "Ponoko also stocks birch, so the whole kit can go to Ponoko as one order if pairing two shipments is a "
        "nuisance. No acrylic, no paint or stain.\n\n"
        "Loses money at estimated rates; needs a real Ponoko/Pololu quote before repricing (50% would need $329). "
            "PRICE (cost pass 2026-10-29, costing.py rates, batch of 10, Ponoko assumed at the Pololu walnut rates, "
        "$18 hardware + box): old $149 at about -10 % margin; the fixed kit costs about $154 + card fee, so 50 % "
        "margin would need $329; the price stays $149. Cutting is 75 % of the cost (finger joints, 230 mm swirl "
        "frame). FLAG for Andrew: 50 % would be over 2x the current price; get a real Pololu/Ponoko quote (the cut rates are "
        "unverified) or sell kinetic-spinner-lite ($139, about 60 % margin) as the retail SKU.\n\n"
        "Sheets (305 x 508 mm): walnut 3.2 x1 (230 mm frame, 4 vanes, hub discs, 2 upright stripes), walnut "
        "6.4 x1 (lid top, hub block), birch 3 x1 (inner rotor, 4 upright faces), birch 6 x1 (box, lip). Largest "
        "part 290 x 110 mm (base lid).\n\n"
        "Vane method chosen: TILTED-SLOT LOCK, no bending. The flat vanes cross their flat frame at 30 deg; "
        "each end tongue sits in a slot cut to the exact footprint of a 3.2 mm tongue crossing a 3.2 mm plate "
        "at 30 deg (6.4 + 5.5 = 11.9 mm wide), so it is wedged against opposite slot walls and keeps its angle. "
        "Closed slot ends lock the vane radially. A drop of glue stops it sliding back along its tilt. The "
        "generator samples every vane in 3D and refuses to export if any vane would hit frame wood. "
        "NEEDS ONE TEST CUT: the lock depends on the real 3 mm sheet thickness (designed for 3.2 mm) and kerf; "
        "also test the bearing seat (15.75 mm), the 6.20 mm rod press fits and the 6.20 mm crossbar tunnel.\n\n"
        "Why the axle looks like the concept but works: the concept's brass bar across the front cannot be the "
        "rotation axis of front-facing discs, so it is a fixed crossbar (two half-rods glued into the hub block) "
        "and the rotors turn on a short stub axle behind it. Engraving is on top faces only, Bahnschrift "
        "(Windows font, outlined). Names are a list parameter, kinetic_spinner(names=[...]): the first 4 go on "
        "the walnut rotor, the last 4 on the birch rotor; up to about 5 letters fit at full size, and longer names "
        "are shrunk to fit.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut + engrave 4 sheets, parts left tabbed in the boards, pack with QR assembly card | Fabricator "
        "(Ponoko: walnut; Pololu: birch) | Personalization = 8 vane files + base front |\n"
        "| Brass rods cut to length (2 x 139.7, 1 x 66.7 mm), brass tube spacers, 4 R4ZZ bearings, 3 collars, "
        "glue + epoxy | Hardware supplier (OnlineMetals cut-to-length; McMaster/VXB bearings + collars) | "
        "Pre-counted bag to the fabricator or straight to the customer |\n"
        "| Finish | Nobody | Walnut and birch come off the laser finished; no oil, stain or paint |\n"
        "| Assembly (about 60 min incl. glue time) | Customer | Video via QR |\n"
        "| Order intake: 8 names + base line, regenerate, send SVGs | Andrew | Remove with a web form that fills "
        "NAMES and emails the files to the fabricator |\n"
        "| Cutting the short tube spacers | Hardware supplier (Andrew only if it refuses) | Or swap them for "
        "standard 1/4 in ID nylon spacers |\n"
        "| Combining hardware bag with boards | Andrew only if the fabricator will not stock bags | Ask Pololu "
        "to stock bags, or ship hardware separately |\n"
    )
    return Product(
        "kinetic-spinner", "Counter-Rotating Kinetic Spinner", 149, "kit", summary,
        parts, components=comps, hardware=hardware, assembly=assembly,
        sample_text=f"Vanes: {', '.join(names)}; base: \"{BASE_TEXT}\"",
        personalization="8 first names (one per vane, about 5 letters max at full size) and the base line",
        camera="front_3q", stand="table", priority=1, process_notes=process,
    )


# ================================================================== LITE variant
# kinetic-spinner-lite: the same two counter-rotating swirl rotors with named, tilted vanes (same
# tilted-slot lock, same fit check), made smaller (200 / 100 mm), each on ONE bearing with ONE hub disc,
# carried on a stub axle in a single walnut post that stands in a BOUGHT pre-slotted walnut base engraved
# by the trophy shop. Drops the finger-jointed base box, the two laminated uprights, the hub block,
# the 2 crossbar rods and 2 collars.
import model as _model  # noqa: E402

_model.MATERIALS.setdefault("walnut_base_slotted", dict(
    t=38.0, label='Solid walnut trophy base, pre-slotted for a 1/4" upright (bought blank, engraved only; '
                  'trophy-shop stock)', render="walnut", laser=False))

LITE_ROTORS = {
    "walnut": dict(Ro=100.0, Rr=91.0, Ri0=0.0, Ri1=52.0, W=30.0, bow=0.0, s=+1, mat="walnut_3", t=T3,
                   ang=[112.5, 22.5, -67.5, 202.5], cap=5.5, sweep=-22.0, spoke=6.0),
    "birch": dict(Ro=50.0, Rr=43.0, Ri0=0.0, Ri1=18.0, W=19.0, bow=0.0, s=-1, mat="birch_3", t=TB3,
                  ang=[135.0, 45.0, -45.0, 225.0], cap=4.2, sweep=+22.0, spoke=5.0),
}
LB_W, LB_H, LB_D = 203.0, 38.0, 76.0          # bought base 8 x 1-1/2 x 3 in, 1/4 in slot
LITE_HC = LB_H + LITE_ROTORS["walnut"]["Ro"] + 12.0
POST_HW, FOOT_HW, TAB_D = 16.0, 36.0, 10.0
LITE_HW_COST = 8.0     # ESTIMATE: 2 R4ZZ bearings, 1/4 in brass stub axle, 2 tube spacers, 1 collar, glue


def _lite_vane_pose(R, a, hc):
    er, d, n = vane_frame(R, a)
    t = R.get("t", T3)
    C = np.array([0, R["yf"] + t / 2, hc])
    loc = C - t / 2 * n
    return Pose(tuple(float(v) for v in loc), euler_xyz(np.column_stack([er, d, n])))


def _vane_y_extent(R, shp):
    """(min, max) world-y offset of a vane from its frame's mid-plane."""
    er, d, n = vane_frame(R, R["ang"][0])
    miny, maxy = shp.bounds[1], shp.bounds[3]
    t = R.get("t", T3)
    ys = [v * d[1] + w * n[1] for v in (miny, maxy) for w in (-t / 2, t / 2)]
    return min(ys), max(ys)


def _lite_post():
    stem = box(-POST_HW, LB_H, POST_HW, LITE_HC)
    top = G.circle(0, LITE_HC, POST_HW, 48)
    flare = Polygon([(-FOOT_HW, LB_H), (FOOT_HW, LB_H), (POST_HW, LB_H + 30), (-POST_HW, LB_H + 30)])
    tab = box(-FOOT_HW, LB_H - TAB_D, FOOT_HW, LB_H + 1)
    g = unary_union([stem, top, flare, tab]).buffer(1.5, quad_segs=6).buffer(-1.5, quad_segs=6)
    return g.difference(G.circle(0, LITE_HC, ROD_PRESS / 2, 24))


@product
def kinetic_spinner_lite(names=None):
    names = list(names or NAMES)
    assert len(names) == 8
    hc = LITE_HC
    # --- y stack (front = -Y): post front face at y = 0
    shapes, ext = {}, {}
    for key, nm in (("walnut", names[:4]), ("birch", names[4:])):
        R = dict(LITE_ROTORS[key])
        vs = [(a, *vane(R, name, a)) for a, name in zip(R["ang"], nm)]
        shapes[key] = vs
        e = [_vane_y_extent(R, shp) for _, shp, _ in vs]
        ext[key] = (min(x[0] for x in e), max(x[1] for x in e))
    yf_w = -2.0 - T3 / 2 - ext["walnut"][1]                      # walnut vanes clear the post by 2 mm
    yf_m = yf_w - 1.5 - TB3 / 2 - ext["birch"][1]                # birch vanes clear the walnut disc
    tube_a = -(yf_w + 2 * T3)
    tube_b = yf_w - (yf_m + 2 * TB3)
    y_collar = yf_m - COLLAR_W
    stub_len = T6 - y_collar + 1.0

    def up(y_back, z=hc):
        return Pose((0.0, y_back, z), (90, 0, 0))

    parts, comps = [], []
    for key, yf in (("walnut", yf_w), ("birch", yf_m)):
        R = dict(LITE_ROTORS[key], yf=yf)
        t = R["t"]
        raw = frame_shape(R)
        sl = slots(R)
        if spoke_hit(R, raw, sl) > 0.2:
            raise ValueError(f"lite {key}: a vane slot cuts into a spoke")
        frame = raw.difference(sl).difference(G.circle(0, 0, BRG_SEAT / 2, 48))
        hub = G.circle(0, 0, HUB_DISC_R, 64).difference(G.circle(0, 0, BRG_SEAT / 2, 48))
        parts.append(Part(f"{key}_frame", R["mat"], frame, poses=[up(yf + t)],
                          note=f"{key.title()} rotor swirl frame; 8 angled slots take the vane tongues."))
        parts.append(Part(f"{key}_hub_disc", R["mat"], hub, poses=[up(yf + 2 * t)],
                          note=f"Glued behind the frame hub: with the frame it makes a {2 * t:.1f} mm bearing housing."))
        vanes = []
        for a, shp, txt in shapes[key]:
            name = names[(0 if key == "walnut" else 4) + R["ang"].index(a)]
            vanes.append((a, shp))
            parts.append(Part(f"{key}_vane_{name.lower()}", R["mat"], shp, engrave=txt,
                              poses=[_lite_vane_pose(R, a, hc)],
                              note=f"Swirl vane, tilted {'+' if R['s'] > 0 else '-'}{PHI:.0f} deg; engraved "
                                   f"'{name}' (top face)"))
        bad, n_in = fit_check(R, frame, vanes)
        if bad or n_in == 0:
            raise ValueError(f"lite {key}: {bad} vane samples inside frame wood ({n_in} checked)")
        comps.append(Component(f"bearing_R4ZZ_{key}", "cyl", (BRG_OD / 2 - 0.05, BRG_W), "brushed_alu",
                               [up(yf + 2 * t - 0.7)]))
    parts.append(Part("post", "walnut_6", _lite_post(), poses=[Pose((0.0, T6, 0.0), (90, 0, 0))],
                      note="Walnut post; its foot tab drops into the base slot, the stub axle presses into the "
                           "hole at the top."))
    eng = G.fit_block_center(G.text(BASE_TEXT, "sans", 7.5, 0, 0, "center", 1.0, LB_W - 30), LB_W / 2, LB_H / 2)
    parts.append(Part("base_slotted_walnut", "walnut_base_slotted", G.rect(LB_W, LB_H), engrave=eng,
                      thickness=LB_D, cut=False, poses=[Pose((-LB_W / 2, LB_D / 2, 0.0), (90, 0, 0))],
                      note="BOUGHT solid walnut base 8 x 3 x 1-1/2 in with a 1/4 in slot; the trophy shop "
                           "engraves the front face (outline = reference only, not cut)."))

    def cyl_y(name, r, y0, length, mat="brass"):
        return Component(name, "cyl", (r, length), mat, [up(y0 + length)])

    comps += [
        cyl_y("stub_axle_brass_1_4in", ROD_D / 2, y_collar - 1.0, stub_len),
        cyl_y("tube_spacer_A", TUBE_OD / 2, yf_w + 2 * T3, tube_a),
        cyl_y("tube_spacer_B", TUBE_OD / 2, yf_m + 2 * TB3, tube_b),
        cyl_y("collar_stub", COLLAR_R, y_collar, COLLAR_W),
    ]
    height = hc + LITE_ROTORS["walnut"]["Ro"]
    summary = (f"LITE counter-rotating desk kinetic spinner, about {LB_W:.0f} x {height:.0f} x {LB_D:.0f} mm "
               f"({LB_W / 25.4:.1f} x {height / 25.4:.1f} x {LB_D / 25.4:.1f} in). Two open swirl rotors, a "
               "200 mm walnut rotor and a 100 mm birch rotor, each with 4 tilted vanes engraved with first names, "
               "spin in opposite directions on ball bearings on a brass stub axle in a walnut post, standing "
               f"in a bought solid walnut base engraved \"{BASE_TEXT}\".")
    prod = Product(
        "kinetic-spinner-lite", "Counter-Rotating Kinetic Spinner LITE", 139, "kit", summary, parts,
        components=comps, camera="front_3q", stand="table", priority=1,
        hardware=[
            "1 x solid walnut base 8 x 3 x 1-1/2 in, pre-slotted for a 1/4 in upright (trophy-shop stock), "
            "front engraved by the trophy shop",
            f"1 x brass rod 1/4 in x {stub_len:.0f} mm (stub axle, cut to length by the supplier)",
            "2 x ball bearing R4ZZ (1/4 x 5/8 x 0.196 in), one per rotor",
            f"Brass tube 9/32 in OD (slides on 1/4 in rod): 1 x {tube_a:.1f} mm and 1 x {tube_b:.1f} mm spacers",
            "1 x shaft collar 1/4 in bore, brass, with set screw + hex key",
            "Wood glue 1/2 oz",
        ],
        assembly=[
            "Glue each hub disc behind its frame hub (bores lined up) and press a bearing into each housing.",
            "Vanes: tilt each vane to about 30 deg and feed both tongues into their angled slots along the "
            "vane's own tilt until the tongue ends are flush; fit all 4 the same way, then a drop of glue in "
            "each slot. Walnut and birch vanes lean opposite ways; the slots only take them the right way round.",
            "Press the stub axle into the post's top hole (flush at the back), and push the post's foot into the "
            "slot of the walnut base (a drop of glue makes it permanent).",
            "On the axle slide the long tube, the walnut rotor (names facing you), the short tube, the birch "
            "rotor, then the collar; tighten the collar so both rotors still spin freely.",
            "Blow at the front or flick a vane: the two rotors spin in opposite directions.",
        ],
        sample_text=f"Vanes: {', '.join(names)}; base: \"{BASE_TEXT}\"",
        personalization="8 first names (4 per rotor, about 5 letters at full size, longer names shrink) and "
                        "the base line (engraved by the trophy shop).",
        process_notes=(
            "LITE variant of kinetic-spinner for outsourced production (see 09_Ideabook/LITE_VARIANTS.md). Price "
            "$139 (the KITS_STATUS price; the full module says $149). Changes: rotors "
            "scaled to 200 / 100 mm (full: 230 / 120) with a solid walnut centre disc (hidden behind the birch rotor) instead of the "
            "inner window ring; 1 bearing and 1 hub disc per rotor instead of 2 and 3 (the rotor runs on one "
            "R4ZZ in a 6.4 mm housing: slightly more wobble, test it); the crossbar, hub block, 2 laminated "
            "uprights and 6-part finger-jointed base become one walnut post in a bought pre-slotted walnut "
            "base engraved by the trophy shop. The same vane fit check runs at build time. Sheets: walnut 3.2 "
            "(walnut rotor), Baltic birch 3 (birch rotor; maple -> birch in the 2026-10-29 FIX), walnut 6.4 (post, offcut).\n\n"
            "## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
            "| Cut + engrave the rotor parts and the post, pack flat | Fabricator (e.g. Pololu) |\n"
            "| Supply + engrave the slotted walnut base | Trophy shop |\n"
            "| Bearings, axle, tube spacers cut to length, collar, glue (pre-counted bag) | Hardware supplier |\n"
            "| Assembly (about 30 min) | Customer |\n"
            "| Per-order names: vane SVGs to the fabricator, base line to the trophy shop | Andrew, until a web "
            "order form does it |\n"),
    )
    prod._hw_cost = LITE_HW_COST
    return prod
