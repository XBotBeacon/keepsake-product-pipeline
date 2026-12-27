"""Advanced flat-pack kit: articulated robot trophy ("ROBOTICS REGIONALS 2026 - 1ST PLACE").

Concept: 09_Ideabook/concepts/round3/16-robot.png (round3/PROMPT.md concept 16).

A friendly ~12 in robot built from flat Baltic birch / walnut plates (2026-10-29 FIX: the
~57-piece retail SKU, was 96; maple -> birch):
  * head and chest are finger-jointed six-sided boxes (the tab ends give the "interlocking
    plates" look of the picture), each with a clear acrylic window held by brass escutcheon
    pins. Behind the visor sits a walnut face with cut-through smile + eyes on a birch
    backer; behind the chest window a walnut plate with two birch gears + one engraved.
  * every limb is a 3-layer lamination (birch front / walnut core / birch back). At each
    joint one member keeps its two outer layers (the FORK) and the other keeps its core
    (the TONGUE); a 3/16 in brass pin is a press fit in the fork and a friction ("posing")
    fit in the tongue. Joints: shoulders, elbows, hips. Each leg is one bent lamination.
  * the leg cores run down as tenons through the feet into the base top, so the stance is
    rigid once the feet are seated; the held gear turns on its own pin.

Coordinates: X right, Z up (z = 0 = top of the base), robot centre plane y = 0, the robot
faces -Y (camera side). Front-view 2D shapes are (u, v) in a member's own frame.
"""
import math

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# 2026-10-29 FIX: maple -> Baltic birch (Pololu has no maple). Birch 6.0 / 3.0 mm, walnut 6.4 / 3.2.
B6, B3 = "birch_6", "birch_3"
TB, TW = T(B6), T("walnut_6")             # 6.0 / 6.4 mm
T6, T3 = TB, T(B3)                        # box panels, birch overlays
TW3 = T("walnut_3")
SC = SLOT_CLEARANCE

# ---------------------------------------------------------------- hardware fits
PIN_D = 4.7625            # 3/16 in brass pin
PIN_PRESS = 4.65          # press fit (fork layers, joint discs, gear)
PIN_POSE = 4.80           # friction "posing" fit (tongue layer) - tune with the test comb
ESC_HOLE = 1.0            # #18 brass escutcheon pin (1.2 mm shank) pressed into wood
ESC_ACR = 1.6             # clearance for the escutcheon shank in acrylic
R_LOBE = 10.0             # joint lobe radius
R_CLEAR = 11.2            # cut-back radius on layers that do NOT take part in a joint
R_DISC = 8.0              # walnut joint disc

# depth stack of every limb (y): front, core, back + discs
# birch front / walnut core / birch back
Y_F, Y_M, Y_B = -TW / 2, TW / 2, TW / 2 + TB         # back-face y of each layer
Y_DF = -TW / 2 - TB                                   # front face of the front layer

# ---------------------------------------------------------------- layout (front view, mm)
FOOT_H = TW + TB                  # walnut sole + birch top = 12.4
FOOT_X = 42.0
HIP = (27.0, 86.0)
KNEE = (42.0, 54.0)
CH_W, CH_D, CH_H, CH_Z = 84.0, 56.0, 70.0, 98.0     # chest box
SHOULDER = (56.0, 152.0)
NECK = (0.0, 176.0)
HD_W, HD_D, HD_H = 92.0, 56.0, 60.0                 # head box
HEAD_GAP = 8.0                                      # neck pivot -> head bottom
HEAD_TILT = 3.0                                     # deg, CCW seen from the front
UPPER_ARM = 42.0
R_UPPER_ANG, L_UPPER_ANG = -15.0, 215.0
R_FORE_ANG, L_FORE_ANG = 95.0, -30.0
HAND_U = 40.0
GEAR_LOCAL = (62.0, -8.0)        # held gear centre in the right forearm frame


# ---------------------------------------------------------------- 3D frames
def _rx(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def _ry(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def _rz(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def _mat(rot):
    return _rz(rot[2]) @ _ry(rot[1]) @ _rx(rot[0])


def _euler(R):
    """Blender XYZ euler (degrees) of R = Rz @ Ry @ Rx."""
    sb = max(-1.0, min(1.0, -R[2, 0]))
    b = math.asin(sb)
    if abs(math.cos(b)) > 1e-8:
        a = math.atan2(R[2, 1], R[2, 2])
        c = math.atan2(R[1, 0], R[0, 0])
    else:
        a, c = math.atan2(-R[1, 2], R[1, 1]), 0.0
    return tuple(round(math.degrees(v), 6) for v in (a, b, c))


class Frame:
    def __init__(self, R=None, t=(0, 0, 0)):
        self.R = np.eye(3) if R is None else R
        self.t = np.array(t, dtype=float)

    def __matmul__(self, other):
        return Frame(self.R @ other.R, self.R @ other.t + self.t)

    def pose(self, loc, rot=(0, 0, 0)):
        loc = self.R @ np.array(loc, dtype=float) + self.t
        return Pose(tuple(round(float(v), 5) for v in loc), _euler(self.R @ _mat(rot)))

    def up(self, y_back, u=0.0, v=0.0):
        """Frontal plate: local (u, v) -> world (X, Z), thickness from y_back toward -Y."""
        return self.pose((u, y_back, v), (90, 0, 0))

    def pt(self, u, v):
        p = self.R @ np.array([u, 0, v], dtype=float) + self.t
        return float(p[0]), float(p[2])


def frontal(px, pz, ang=0.0):
    """Frame at front-view point (px, pz), rotated CCW (seen from the front) by ang."""
    return Frame(_ry(-ang), (px, 0.0, pz))


WORLD = Frame()


# ---------------------------------------------------------------- 2D helpers
def C(x, y, r, res=40):
    return Point(x, y).buffer(r, quad_segs=res)


def slot(cx, cy, w, h):
    """Slot for a w x h tab, centred, with SLOT_CLEARANCE added."""
    return box(cx - (w + SC) / 2, cy - (h + SC) / 2, cx + (w + SC) / 2, cy + (h + SC) / 2)


def spur(nt, r_root, r_tip, top=0.42, root=0.62):
    """Simple trapezoid-tooth display gear centred on the origin."""
    p = 2 * math.pi / nt
    teeth = []
    for k in range(nt):
        a = k * p
        hr, ht = root * p / 2, top * p / 2
        r0 = r_root - 0.8
        teeth.append(Polygon([(r0 * math.cos(a - hr), r0 * math.sin(a - hr)),
                              (r_tip * math.cos(a - ht), r_tip * math.sin(a - ht)),
                              (r_tip * math.cos(a + ht), r_tip * math.sin(a + ht)),
                              (r0 * math.cos(a + hr), r0 * math.sin(a + hr))]))
    g = unary_union([C(0, 0, r_root, 48)] + teeth)
    return g.buffer(0.5, quad_segs=6).buffer(-0.5, quad_segs=6).buffer(-0.3, quad_segs=6).buffer(0.3, quad_segs=6)


def spoke_windows(r_in, r_out, n, w, rot=45.0):
    ann = C(0, 0, r_out).difference(C(0, 0, r_in))
    spokes = [affinity.rotate(box(0, -w / 2, r_out + 2, w / 2), rot + 360.0 * k / n, origin=(0, 0))
              for k in range(n)]
    win = ann.difference(unary_union(spokes))
    return win.buffer(1.0, quad_segs=6).buffer(-1.0, quad_segs=6)


def octagon(x0, y0, w, h, c):
    return Polygon([(x0 + c, y0), (x0 + w - c, y0), (x0 + w, y0 + c), (x0 + w, y0 + h - c),
                    (x0 + w - c, y0 + h), (x0 + c, y0 + h), (x0, y0 + h - c), (x0, y0 + c)])


def window_set(cx, cz, ww, wh, chamfer=12.0, border=4.0):
    """Window in a box front panel + acrylic cover + 4 escutcheon pin points (panel coords)."""
    win = octagon(cx - ww / 2, cz - wh / 2, ww, wh, chamfer)
    acr = octagon(cx - ww / 2 - border, cz - wh / 2 - border, ww + 2 * border, wh + 2 * border, 7.0)
    pins = [(cx + sx * (ww / 2 - 3.5), cz + sz * (wh / 2 - 3.5)) for sx in (-1, 1) for sz in (-1, 1)]
    return win, acr, pins


def tab_marks(L, w, n=2):
    """Engraved 'slot' marks along a limb face (the look of tab ends in the picture)."""
    out = []
    for k in range(n):
        u = L * (k + 1) / (n + 1)
        for s in (-1, 1):
            out.append(box(u - 3.0, s * (w / 2 - 3.2) - 0.8, u + 3.0, s * (w / 2 - 3.2) + 0.8))
    return unary_union(out)


# ---------------------------------------------------------------- finger-jointed closed box
RANK = {"bottom": 0, "top": 1, "front": 2, "back": 3, "left": 4, "right": 5}


def closed_box(L, W, H, mat, cuts=None):
    """Six-panel finger-jointed box, outer L (x) x W (y) x H (z), origin at the bottom centre.
    cuts: {panel: geometry to remove, in that panel's own (u, v) coordinates}
      bottom/top: u = x + L/2, v = y + W/2      front/back: u = x + L/2, v = z
      left/right: u = y + W/2, v = z
    Returns [(panel, shape, local Pose)]."""
    t = T(mat)
    cuts = cuts or {}
    ox, oy = -L / 2, -W / 2
    nb_h = {"v0": "front", "v1": "back", "u0": "left", "u1": "right"}
    nb_fb = {"v0": "bottom", "v1": "top", "u0": "left", "u1": "right"}
    nb_lr = {"v0": "bottom", "v1": "top", "u0": "front", "u1": "back"}
    spec = {"bottom": (L, W, nb_h), "top": (L, W, nb_h), "front": (L, H, nb_fb),
            "back": (L, H, nb_fb), "left": (W, H, nb_lr), "right": (W, H, nb_lr)}
    poses = {"bottom": ((ox, oy, 0), (0, 0, 0)), "top": ((ox, oy, H - t), (0, 0, 0)),
             "front": ((ox, oy + t, 0), (90, 0, 0)), "back": ((ox, oy + W, 0), (90, 0, 0)),
             "left": ((ox, oy, 0), (90, 0, 90)), "right": ((ox + L - t, oy, 0), (90, 0, 90))}
    out = []
    for name, (A, B, nb) in spec.items():
        edges = {e: RANK[name] < RANK[n] for e, n in nb.items()}
        corners = {}
        for cu in ("u0", "u1"):
            for cv in ("v0", "v1"):
                corners[(cu, cv)] = min((name, nb[cu], nb[cv]), key=lambda n: RANK[n]) == name
        shape = G.finger_panel(A, B, t, edges, corners)
        if name in cuts:
            shape = shape.difference(cuts[name])
        out.append((name, shape, poses[name]))
    return out


# ---------------------------------------------------------------- laminated limb segment
def segment(L, w, prox, dist, prox_r=R_LOBE, dist_r=R_LOBE, extra=None, extra_layers="FMB",
            prox_clear=R_CLEAR, dist_clear=R_CLEAR):
    """Three layer outlines (F, M, B) of a limb from pivot (0,0) to pivot (L,0).
    prox / dist: 'fork' (F+B keep the lobe), 'tongue' (M keeps the lobe), None (square end)."""
    body = box(0, -w / 2, L, w / 2)
    if extra is not None:
        body_x = {k: (body.union(extra) if k in extra_layers else body) for k in "FMB"}
    else:
        body_x = {k: body for k in "FMB"}
    out = {}
    for k in "FMB":
        s = body_x[k]
        holes = []
        for pos, kind, r, rc in (((0, 0), prox, prox_r, prox_clear), ((L, 0), dist, dist_r, dist_clear)):
            if kind is None:
                continue
            keep = (kind == "fork") == (k in "FB")
            if keep:
                s = s.union(C(*pos, r))
                holes.append(C(*pos, (PIN_PRESS if kind == "fork" else PIN_POSE) / 2, 24))
            else:
                s = s.difference(C(*pos, rc))
        if holes:
            s = s.difference(unary_union(holes))
        out[k] = s.buffer(0)
    return out


LAYER_Y = {"F": Y_F, "M": Y_M, "B": Y_B}
LAYER_MAT = {"F": B6, "M": "walnut_6", "B": B6}


def to_world(g, px, pz, ang):
    """Member-frame (u, v) geometry -> front-view world (x, z), same mapping as frontal()."""
    return affinity.translate(affinity.rotate(g, ang, origin=(0, 0)), px, pz)


def joint_mark(u=0.0, v=0.0):
    """Engraved dark ring round a pin on a front layer (replaces the old walnut joint discs)."""
    return C(u, v, 8.0).difference(C(u, v, 4.2))


# ---------------------------------------------------------------- product
@product
def robot_trophy():
    parts, comps = [], []
    pins_j, escs = [], []           # (Frame, u, v, y_back) for 3/16 pins; escutcheon heads

    def add(name, mat, shape, poses, engrave=None, note=""):
        p = Part(name, mat, shape, engrave=engrave, poses=list(poses), note=note)
        parts.append(p)
        return p

    def disc_pair(fr, u, v, r=R_DISC, name=None):
        """Walnut discs on the front and back of a fork joint."""
        return [fr.up(Y_DF, u, v), fr.up(Y_DB, u, v)]

    discs = []          # poses of the standard R8 joint disc

    # ============================================================ LEGS
    thigh_vec = (KNEE[0] - HIP[0], KNEE[1] - HIP[1])
    THIGH_L = math.hypot(*thigh_vec)
    thigh_ang_r = math.degrees(math.atan2(thigh_vec[1], thigh_vec[0]))
    # 2026-10-29 FIX (retail SKU, ~50 pieces): each leg is ONE 3-layer lamination (thigh + shin,
    # bent at the knee) instead of two pinned segments - the knees were glued rigid by the tenons
    # anyway. The hip stays a pinned fork on the pelvis tongue.
    SHIN_L = KNEE[1] - FOOT_H                          # knee pivot to foot top
    TENON_L = FOOT_H + TW                               # through the foot + base top
    thigh = segment(THIGH_L, 19.0, "fork", None)
    shin = segment(SHIN_L, 20.0, None, None)
    for s, side in ((1, "right"), (-1, "left")):
        ang_t = thigh_ang_r if s > 0 else 180 - thigh_ang_r
        hx, kx = s * HIP[0], s * KNEE[0]
        for k in "FMB":
            sh_k = shin[k]
            if k == "M":
                sh_k = sh_k.union(box(SHIN_L - 0.5, -6.0, SHIN_L + TENON_L, 6.0))
            g = unary_union([to_world(thigh[k], hx, HIP[1], ang_t), to_world(sh_k, kx, KNEE[1], -90.0),
                             C(kx, KNEE[1], R_LOBE)])
            if k == "M":       # core cut back round the hip pin (the pelvis tongue swings there)
                g = g.difference(C(hx, HIP[1], R_CLEAR))
            g = g.buffer(0)
            eng = None
            if k == "F":
                eng = unary_union([to_world(tab_marks(THIGH_L, 19.0, 1), hx, HIP[1], ang_t),
                                   to_world(tab_marks(SHIN_L - 10, 20.0, 1), kx, KNEE[1], -90.0),
                                   joint_mark(hx, HIP[1]), joint_mark(kx, KNEE[1])]).intersection(g.buffer(-0.8))
            add(f"leg_{side}_{k.lower()}", LAYER_MAT[k], g, [WORLD.up(LAYER_Y[k])], engrave=eng,
                note={"F": "Leg front layer (engraved side forward)",
                      "M": "Leg walnut core; its 12 mm tenon goes through the foot into the base top",
                      "B": "Leg back layer"}[k])
        pins_j.append((WORLD, hx, HIP[1]))

    # feet: two flat layers (walnut sole, shorter birch top for the stepped toe), mortise for the tenon
    FY0, FY1 = -34.0, 16.0
    foot_full = G.rrect(40, FY1 - FY0, 5.0, -20, FY0)
    mortise = slot(0, 0, 12.0, TW)
    foot_top = G.rrect(40, FY1 - (FY0 + 9), 5.0, -20, FY0 + 9).difference(mortise)
    fpos = [s * FOOT_X for s in (1, -1)]
    add("foot_sole", "walnut_6", foot_full.difference(mortise), [Pose((x, 0, 0)) for x in fpos],
        note="Bottom layer of each foot")
    add("foot_top", B6, foot_top, [Pose((x, 0, TW)) for x in fpos],
        engrave=unary_union([box(-14, FY0 + 13, -8, FY0 + 14.6), box(8, FY0 + 13, 14, FY0 + 14.6)]),
        note="Shorter top layer gives the stepped toe")

    # pelvis (walnut tongue for both hips), tabs up into the chest bottom
    pelvis = unary_union([box(-HIP[0], HIP[1] - 8, HIP[0], CH_Z),
                          C(-HIP[0], HIP[1], R_LOBE), C(HIP[0], HIP[1], R_LOBE),
                          box(-27, CH_Z - 1, -13, CH_Z + TB), box(13, CH_Z - 1, 27, CH_Z + TB)])
    pelvis = pelvis.difference(unary_union([C(s * HIP[0], HIP[1], PIN_POSE / 2, 24) for s in (1, -1)]))
    add("pelvis", "walnut_6", pelvis, [WORLD.up(Y_M)],
        note="Hip tongue: two tabs glue into the chest bottom; the thighs pivot on it")

    # ============================================================ CHEST BOX
    win_c, acr_c, pins_c = window_set(CH_W / 2, CH_H / 2, 60.0, 48.0)
    chest_cuts = {
        "front": unary_union([win_c] + [C(x, z, ESC_HOLE / 2, 12) for x, z in pins_c]),
        "top": slot(CH_W / 2, CH_D / 2, 12.0, TW),
        "bottom": unary_union([slot(CH_W / 2 - 20, CH_D / 2, 14.0, TW),
                               slot(CH_W / 2 + 20, CH_D / 2, 14.0, TW)]),
        "left": slot(CH_D / 2, SHOULDER[1] - CH_Z, TW, 12.0),
        "right": slot(CH_D / 2, SHOULDER[1] - CH_Z, TW, 12.0),
    }
    fr_chest = Frame(None, (0, 0, CH_Z))
    for name, shp, (loc, rot) in closed_box(CH_W, CH_D, CH_H, B6, chest_cuts):
        add(f"chest_{name}", B6, shp, [fr_chest.pose(loc, rot)],
            note="Finger-jointed chest box panel (glue the joints)")
    yc_front = -CH_D / 2 + T6           # back face of the chest front panel
    ox = -CH_W / 2
    add("chest_window", "acrylic_clear_3",
        acr_c.difference(unary_union([C(x, z, ESC_ACR / 2, 12) for x, z in pins_c])),
        [fr_chest.up(-CH_D / 2, ox, 0)], note="Peel both films; held by 4 brass escutcheon pins")
    for x, z in pins_c:
        escs.append(fr_chest.pose((ox + x, -CH_D / 2 - T3, z), (90, 0, 0)))
    # gear scene behind the window
    SC_W, SC_H = 68.0, 56.0
    scx0, scz0 = (CH_W - SC_W) / 2, (CH_H - SC_H) / 2
    gears = [(spur(11, 11.5, 15.0), (47.0 - scx0, 36.0 - scz0), True),
             (spur(8, 6.0, 9.0), (22.5 - scx0, 38.0 - scz0), False)]
    # FIX: the third (smallest) gear is engraved on the walnut scene instead of a loose part
    small_gear_eng = affinity.translate(spur(7, 5.2, 8.0).difference(C(0, 0, 2.2)), 30.0 - scx0, 20.0 - scz0)
    scene_pins = []
    for i, (g, (gx, gz), big) in enumerate(gears):
        holes = [C(0, 0, ESC_HOLE / 2 + 0.3, 12)]
        if big:
            holes.append(spoke_windows(3.5, 8.3, 4, 2.6))
        else:
            holes.append(C(0, 0, 3.0))
        gs = g.difference(unary_union(holes))
        add(f"chest_gear_{i + 1}", B3, gs, [fr_chest.up(yc_front, ox + scx0 + gx, scz0 + gz)],
            note="Glue onto the walnut chest scene (inside the window opening)")
        if big:
            scene_pins.append((gx, gz))
    scene = G.rect(SC_W, SC_H)
    scene_eng = unary_union([box(6, 6, 18, 9), box(48, 6, 62, 9), box(54, 40, 62, 50),
                             box(8, 40, 11, 50), small_gear_eng])
    add("chest_scene", "walnut_3", scene.difference(unary_union([C(x, z, ESC_HOLE / 2, 12) for x, z in scene_pins])),
        [fr_chest.up(yc_front + TW3, ox + scx0, scz0)], engrave=scene_eng,
        note="Glue behind the chest front panel, centred on the window, before closing the box")
    for x, z in scene_pins:
        escs.append(fr_chest.pose((ox + scx0 + x, yc_front - T3, scz0 + z), (90, 0, 0)))

    # shoulder mounts (walnut tongues tabbed through the chest sides)
    d_sh = SHOULDER[0] - CH_W / 2        # pivot to chest side
    sh = unary_union([C(0, 0, R_LOBE), box(-d_sh, -9, 0, 9), box(-d_sh - TB, -6, -d_sh + 0.5, 6)])
    sh = sh.difference(C(0, 0, PIN_POSE / 2, 24))
    fr_sh = [frontal(SHOULDER[0], SHOULDER[1], 0.0), frontal(-SHOULDER[0], SHOULDER[1], 180.0)]
    add("shoulder_mount", "walnut_6", sh, [f.up(Y_M) for f in fr_sh],
        note="Tab glues into the chest side slot; the upper arm pivots on the round end")

    # ============================================================ ARMS
    upper = segment(UPPER_ARM, 17.0, "fork", "tongue", dist_clear=14.5)
    fr_up = [frontal(SHOULDER[0], SHOULDER[1], R_UPPER_ANG), frontal(-SHOULDER[0], SHOULDER[1], L_UPPER_ANG)]
    for k in "FMB":
        eng = None
        if k == "F":
            eng = unary_union([tab_marks(UPPER_ARM, 17.0, 1), joint_mark(0, 0)])
        add(f"upper_arm_{k.lower()}", LAYER_MAT[k], upper[k], [f.up(LAYER_Y[k]) for f in fr_up], engrave=eng)
    for f in fr_up:
        pins_j.append((f, 0, 0))
    elbows = [f.pt(UPPER_ARM, 0) for f in fr_up]

    # left forearm (viewer's left, x < 0): hand on the hip
    hand_l = G.rrect(22, 20, 4.0, HAND_U - 11, -10)
    fl = segment(HAND_U, 15.0, "fork", None, extra=hand_l, prox_clear=14.5)
    fr_fl = frontal(elbows[1][0], elbows[1][1], L_FORE_ANG)
    hand_eng = unary_union([box(HAND_U - 4, -7, HAND_U - 2.6, 7), box(HAND_U + 2.6, -7, HAND_U + 4, 7)])
    for k in "FMB":
        add(f"forearm_left_{k.lower()}", LAYER_MAT[k], fl[k], [fr_fl.up(LAYER_Y[k])],
            engrave=unary_union([tab_marks(HAND_U - 12, 15.0, 1), hand_eng, joint_mark(0, 0)]) if k == "F" else None)
    pins_j.append((fr_fl, 0, 0))

    # right forearm: hand up, a finger stalk carries the held gear's pin
    gx, gv = GEAR_LOCAL
    hand_r = unary_union([G.rrect(22, 20, 4.0, HAND_U - 11, -10),
                          LineString([(HAND_U, 0), (gx, gv)]).buffer(6.0, cap_style="round"),
                          C(gx, gv, 8.0)])
    fr_ = segment(HAND_U, 15.0, "fork", None, extra=hand_r, prox_clear=14.5)
    fr_fr = frontal(elbows[0][0], elbows[0][1], R_FORE_ANG)
    for k in "FMB":
        s = fr_[k].difference(C(gx, gv, PIN_POSE / 2, 24))
        add(f"forearm_right_{k.lower()}", LAYER_MAT[k], s, [fr_fr.up(LAYER_Y[k])],
            engrave=unary_union([tab_marks(HAND_U - 12, 15.0, 1), hand_eng, joint_mark(0, 0)]) if k == "F" else None,
            note="The gear pin turns in the hand (posing fit)" if k == "M" else "")
    pins_j.append((fr_fr, 0, 0))

    # held gear: birch gear with 4 spoke windows, walnut backer showing through
    hg = spur(12, 19.5, 24.5).difference(unary_union([spoke_windows(5.0, 14.0, 4, 4.6),
                                                       C(0, 0, PIN_PRESS / 2, 24)]))
    add("held_gear", B6, hg, [fr_fr.up(Y_DF - TW3, gx, gv)],
        note="Turns on its brass pin; glue the walnut backer to its back face")
    add("held_gear_backer", "walnut_3", C(0, 0, 15.0).difference(C(0, 0, PIN_PRESS / 2, 24)),
        [fr_fr.up(Y_DF, gx, gv)])
    comps.append(Component("pin_gear_3-16x1in", "cyl", (PIN_D / 2, 25.4), "brass",
                           [fr_fr.pose((gx, Y_DF - TW3 - TB + 25.4, gv), (90, 0, 0))]))

    # ============================================================ NECK + HEAD
    # FIX: one walnut neck piece (tab into the chest top, tab into the head bottom, head tilt fixed)
    fr_neck = frontal(NECK[0], NECK[1], HEAD_TILT)
    tongue = unary_union([box(-7, 0, 7, HEAD_GAP), box(-5, HEAD_GAP - 0.5, 5, HEAD_GAP + TB)])
    neck = unary_union([box(-6, CH_Z + CH_H - TB, 6, CH_Z + CH_H + 0.5), box(-7, CH_Z + CH_H, 7, NECK[1]),
                        C(0, NECK[1], 7.0), to_world(tongue, NECK[0], NECK[1], HEAD_TILT)])
    add("neck", "walnut_6", neck, [WORLD.up(Y_M)],
        note="Bottom tab glues into the chest top, top tab into the head bottom")

    fr_head = fr_neck @ Frame(None, (0, 0, HEAD_GAP))
    win_h, acr_h, pins_h = window_set(HD_W / 2, HD_H / 2, 66.0, 36.0)
    ANT_X = 33.0
    head_cuts = {
        "front": unary_union([win_h] + [C(x, z, ESC_HOLE / 2, 12) for x, z in pins_h]),
        "bottom": slot(HD_W / 2, HD_D / 2, 10.0, TW),
        "top": unary_union([slot(HD_W / 2 - ANT_X, HD_D / 2, 6.0, TW),
                            slot(HD_W / 2 + ANT_X, HD_D / 2, 6.0, TW)]),
    }
    for name, shp, (loc, rot) in closed_box(HD_W, HD_D, HD_H, B6, head_cuts):
        add(f"head_{name}", B6, shp, [fr_head.pose(loc, rot)],
            note="Finger-jointed head box panel (glue the joints)")
    hox = -HD_W / 2
    yh_front = -HD_D / 2 + TB
    add("visor", "acrylic_clear_3",
        acr_h.difference(unary_union([C(x, z, ESC_ACR / 2, 12) for x, z in pins_h])),
        [fr_head.up(-HD_D / 2, hox, 0)], note="Peel both films; held by 4 brass escutcheon pins")
    for x, z in pins_h:
        escs.append(fr_head.pose((hox + x, -HD_D / 2 - T3, z), (90, 0, 0)))
    # face: walnut plate with cut-through eyes + smile, birch backer behind
    FW, FH = 74.0, 44.0
    fx0, fz0 = (HD_W - FW) / 2, (HD_H - FH) / 2
    cx, cz = FW / 2, FH / 2

    def eye(x):
        arc = C(x, cz - 1.0, 7.0).difference(C(x, cz - 1.0, 4.0))
        return arc.intersection(box(x - 8, cz - 1.0, x + 8, cz + 8)).buffer(0.6, quad_segs=8)
    mouth = C(cx, cz - 5.5, 7.5).intersection(box(cx - 8, cz - 14, cx + 8, cz - 5.5))
    face_cut = unary_union([eye(cx - 16), eye(cx + 16), mouth])
    add("face", "walnut_3", G.rect(FW, FH).difference(face_cut), [fr_head.up(yh_front + TW3, hox + fx0, fz0)],
        note="Eyes and smile are cut through so the birch backer shows (no paint)")
    add("face_backer", B3, G.rect(FW, FH), [fr_head.up(yh_front + TW3 + T3, hox + fx0, fz0)],
        note="Glue behind the face, then glue both behind the head front panel")

    # antennas (walnut, tab into the head top); FIX: engraved ring on the ball instead of a glued cap
    def antenna(lean):
        tip = (-lean, 12.0)
        g = unary_union([box(-3, -TB, 3, 0.5), LineString([(0, 0), (0, 3), tip]).buffer(2.6),
                         C(tip[0], tip[1] + 3.0, 6.0)])
        return g, (tip[0], tip[1] + 3.0)
    ant_l, tip_l = antenna(5.0)
    ant_r, tip_r = antenna(0.0)
    ring_l = C(tip_l[0], tip_l[1], 4.2).difference(C(tip_l[0], tip_l[1], 2.0))
    ring_r = C(tip_r[0], tip_r[1], 4.2).difference(C(tip_r[0], tip_r[1], 2.0))
    add("antenna_left", "walnut_6", ant_l, [fr_head.up(Y_M, -ANT_X, HD_H)], engrave=ring_l)
    add("antenna_right", "walnut_6", ant_r, [fr_head.up(Y_M, ANT_X, HD_H)], engrave=ring_r)

    # ears: FIX one walnut disc per side (was a 3-disc stack), engraved rings
    ear_z = HD_H / 2 + 2.0
    ear = C(0, 0, 15.0)
    ear_eng = unary_union([C(0, 0, 11.5).difference(C(0, 0, 9.5)), C(0, 0, 3.5)])
    add("ear", "walnut_6", ear, [fr_head.pose((HD_W / 2, 0, ear_z), (90, 0, 90)),
                                 fr_head.pose((-HD_W / 2 - TW, 0, ear_z), (90, 0, 90))],
        engrave=ear_eng, note="Glue centred on each head side (engraved face out: flip one)")

    # ============================================================ pins
    PIN_L = 19.05                    # 3/16 x 3/4 in: birch 6 + walnut 6.4 + birch 6 = 18.4 mm stack
    for f, u, v in pins_j:
        comps.append(Component("pin_3-16x3-4in", "cyl", (PIN_D / 2, PIN_L),
                               "brass", [f.pose((u, Y_B + 0.3, v), (90, 0, 0))]))

    # ============================================================ BASE
    # FIX: walnut bottom + 3 hollow birch rings + walnut top (was bottom + 4 rings + step + top)
    BY = -6.0
    NR = 3
    b_bot = G.rrect(236, 146, 6.0, -118, BY - 73)
    b_ring = G.rrect(220, 128, 4.0, -110, BY - 64).difference(G.rrect(180, 88, 4.0, -90, BY - 44))
    tenon_slots = unary_union([slot(x, 0, 12.0, TW) for x in fpos])
    b_top = G.rrect(206, 118, 5.0, -103, BY - 59).difference(tenon_slots)
    z_bot = -(TW + NR * TB + TW)
    add("base_bottom", "walnut_6", b_bot, [Pose((0, 0, z_bot))])
    add("base_ring", B6, b_ring, [Pose((0, 0, z_bot + TW + TB * k)) for k in range(NR)],
        note="Three identical hollow layers; the cut-out centres nest the small parts")
    add("base_top", "walnut_6", b_top, [Pose((0, 0, -TW))], note="Slots take the leg tenons")
    PW, PH = 198.0, 15.0
    plate_esc = [(5.5, PH / 2), (PW - 5.5, PH / 2)]
    TEXT = "ROBOTICS REGIONALS 2026 — 1ST PLACE"
    peng = unary_union([
        G.border_line(PW, PH, 1.0, 0.5, r=1.0),
        G.text(TEXT, "sans", 7.0, PW / 2, PH / 2 - 3.5, "center", 0.3, max_w=PW - 24),
    ])
    z_pl = z_bot + TW + (NR * TB - PH) / 2
    add("name_plate", B3, G.rect(PW, PH).difference(unary_union([C(x, z, ESC_HOLE / 2, 12) for x, z in plate_esc])),
        [WORLD.up(BY - 64, -PW / 2, z_pl)], engrave=peng,
        note="Glue to the front of the base rings; two brass escutcheon pins as rivets")
    for x, z in plate_esc:
        escs.append(WORLD.pose((-PW / 2 + x, BY - 64 - T3, z_pl + z), (90, 0, 0)))

    # escutcheon heads (render only: dome as a short brass cylinder)
    comps.append(Component("escutcheon_pin_18x1-2in", "cyl", (2.3, 1.0), "brass", escs))

    # ============================================================ product text
    top_z = max(fr_head.pt(-ANT_X + tip_l[0], HD_H + tip_l[1] + 6)[1],
                fr_head.pt(ANT_X + tip_r[0], HD_H + tip_r[1] + 6)[1])
    total_h = top_z - z_bot
    n_pieces = sum(p.qty for p in parts)
    summary = (f"Articulated robot trophy, {total_h:.0f} mm ({total_h / 25.4:.1f} in) tall on a 236 x 146 mm "
               f"stepped walnut/birch base: {len(parts)} different laser parts ({n_pieces} pieces) in Baltic birch "
               "and walnut plus clear acrylic. Finger-jointed head and chest boxes with acrylic visor and "
               "chest window, laminated limbs with 6 brass-pin joints (shoulders, elbows, hips; the arms "
               "pose), a gear that turns in the raised hand, and the base engraved "
               "ROBOTICS REGIONALS 2026 — 1ST PLACE.")

    fulfil = (
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut + engrave all sheets (birch 6, birch 3, walnut 6.4, walnut 3.2, clear acrylic 3) | Fabricator "
        "(Ponoko, one order) | Send the SVGs; parts stay in the sheet on small hold tabs. No sanding, staining, "
        "oiling or gluing - the two-tone look comes from birch vs walnut, the face from cut-through holes over "
        "a birch backer, the joint rings are engraved. |\n"
        "| Pack the sheets flat with the hardware bag and the QR assembly card | Fabricator | "
        "Needs the hardware bags in stock (see next row). |\n"
        f"| Hardware bag: {len(pins_j) + 1} x 3/16 x 3/4 in brass pins, 1 x 3/16 x 1 in brass pin, "
        f"{len(escs) + 2} x #18 x 1/2 in brass escutcheon pins (spares incl.), 1 small bottle wood glue, paste "
        "wax sachet | Hardware supplier drop-ships a bulk lot to the fabricator | All standard catalog items "
        "(McMaster-Carr / Hillman / Titebond). |\n"
        "| Peel acrylic film, glue the boxes and laminations, pin the joints, pose | Customer | About 60 min; "
        "QR video rendered from the Blender model. |\n"
        "| Approve the first proof + a test cut of the joint comb | Andrew (once per material lot) | "
        "To remove: have the fabricator cut the 3-hole tolerance comb (4.65 / 4.80 / 4.95 mm) on each new "
        "sheet lot and photo it against a pin; Andrew only answers yes/no. |\n"
        "| Personalise the plate text | Andrew (per order) | Edit TEXT in kit_robot_trophy.py and re-run "
        "(2 s). To remove: a web form that writes the text and re-runs the generator, then e-mails the SVG "
        "to the fabricator. |\n")

    return Product(
        "robot-trophy", "Articulated Robot Trophy", 139, "award", summary,
        parts, components=comps, priority=1, camera="front_3q",
        hardware=[
            f"{len(pins_j)} x brass pin 3/16 in (4.76 mm) x 3/4 in (shoulder, elbow and hip pivots) and 1 x "
            "3/16 in x 1 in (gear axle). Bulk cut brass dowel/rod pins; fallback: 3/16 in K&S brass rod cut "
            "with a tubing cutter",
            f"{len(escs)} x brass escutcheon pin #18 x 1/2 in (dome head; visor, chest window, chest gear, "
            "name plate)",
            "Wood glue (Titebond II), 1 small bottle",
            "Paste wax sachet (a dab on each tongue face so the joints move smoothly; not a finish)",
        ],
        assembly=[
            "Pop all parts out of the sheets. Peel the protective film from both acrylic parts. Lay the parts "
            "out by name (every part name is on the parts sheet).",
            "Base: glue the three hollow birch rings onto the walnut base bottom, then the walnut top on "
            "(slots toward the back). Clamp or weigh down 30 min. Glue the engraved name plate to the "
            "front of the rings and tap in its two brass escutcheon pins.",
            "Face: glue the birch face backer behind the walnut face. Chest scene: glue the two birch gears "
            "onto the walnut scene plate (they fit inside the window outline; the third gear is engraved), "
            "tap the escutcheon pin into the big gear.",
            "Chest box: glue the scene plate centred behind the chest FRONT panel (the gears sit in the window). "
            "Dry-fit the six chest panels, then glue the finger joints and close the box. Do the same for the "
            "head box with the face plate behind the head front panel.",
            "Press the visor and the chest window onto the box fronts with four brass escutcheon pins each "
            "(a small hammer, gently - the acrylic holes are clearance holes).",
            "Glue the walnut neck into the chest-top slot, the pelvis tabs into the chest-bottom slots and "
            "the shoulder mounts into the chest-side slots. Set the head on the neck's top tab and glue. "
            "Glue the two antennas into the head-top slots and an ear disc centred on each head side.",
            "Laminate every limb: glue front (birch, engraved marks forward) + walnut core + back (birch) for "
            "each leg, upper arm and forearm, using a spare brass pin through the holes to keep the layers "
            "aligned. Keep glue away from the joint holes. Let dry 30 min.",
            "Joints: wax the tongue faces, slide each tongue between its fork and press a 3/4 in brass pin "
            "through (fork - tongue - fork): hips on the pelvis, upper arms on the shoulder mounts, forearms "
            "on the upper arms.",
            "Push each leg tenon through its foot (walnut sole at the bottom, short birch layer on top) and "
            "into the base-top slot; glue the feet and tenons.",
            "Gear: glue the walnut backer to the back of the birch gear, then press the 1 in brass pin "
            "through the gear and into the right hand; the gear spins.",
            "Pose the arms like the picture: left hand on the hip, right forearm up holding the gear. If a "
            "joint is loose, a drop of white glue on the pin (let it dry) stiffens it.",
        ],
        sample_text=TEXT,
        personalization="Base plate text (event, year, place); optional team number engraved on the chest "
                        "scene or the back of the head",
        process_notes=(
            "AUDIT FIX 2026-10-29 (AUDIT_1 #17, '96 pieces is too many for $139'): this is now the ~50-piece "
            f"retail SKU, {n_pieces} pieces (was 96). Removed: the 16 walnut joint discs and 2 neck discs "
            "(replaced by an engraved ring round each pin on the front layer), the knee joints (each leg is one "
            "bent 3-layer lamination; the tenons glued the knees rigid anyway), the 3-disc ear stacks (one "
            "engraved walnut disc a side), the antenna caps and ankle rosettes (engraved instead), the smallest "
            "chest gear (engraved on the scene), the separate neck cheeks/tongue (one neck piece, head tilt "
            "fixed), one foot layer and two base layers (base step + one ring). Maple -> Baltic birch "
            "throughout. The look is the same robot; the arms and the gear still move.\n\n"
            "Construction: limbs are 3-layer laminations (birch 6 / walnut 6.4 / birch 6 = 18.4 mm). At each "
            "joint the FORK member keeps its outer layers and the TONGUE member keeps its core; non-joint "
            f"layers are cut back to R{R_CLEAR} around the pin so the joint swings freely. Pin holes: "
            f"{PIN_PRESS} mm press (forks, gear) and {PIN_POSE} mm posing friction fit (tongues) for "
            "a 3/16 in (4.76 mm) x 3/4 in pin. TEST CUT FIRST: a comb with 4.60/4.65/4.70 and 4.75/4.80/4.85/4.95 "
            "holes in birch and walnut; pick the press hole and the hole that holds a pose, then change "
            "PIN_PRESS / PIN_POSE and re-run. Slots are thickness + 0.15 mm. Escutcheon holes 1.0 mm in "
            "wood, 1.6 mm in acrylic. The rigid stance comes from the leg tenons (12 x 6.4 mm) passing "
            "through the feet and the base top.\n\n"
            "Vendor split: one Ponoko order. The walnut (leg/arm cores, pelvis, neck, mounts, antennas, ears, "
            "face, scene, base top/bottom, foot soles) has to come from Ponoko (Pololu has no walnut; largest "
            "walnut part 236 x 146 mm), and Ponoko also cuts birch ply and clear acrylic, so the birch boxes, "
            "limb skins and acrylic visor/window go in the same order rather than a second Pololu box. "
            "Fallback if Ponoko's birch is dearer: birch + clear acrylic at Pololu, walnut at Ponoko (two "
            "parcels to pair). No paint, stain, oil or solvent by anyone.\n\n"
            "Price $139 (unchanged) is a guess. Cost by the costing.py method (unverified rates, Ponoko assumed "
            "equal to costing.py's walnut/birch estimates, batch of 10, $9 hardware/box + card fee): old $258 "
            "per kit (-85%), new $209 (-50%). The three base rings costed at full bounding box are ~$41; a "
            "real Ponoko quote is needed before pricing - at these rates no flat-pack of this size reaches a "
            "50% margin at $139."
            + fulfil),
    )


# ---------------------------------------------------------------- self-test helpers
def frontal_overlaps(prod, tol=0.5):
    """Pairs of frontal plates whose front-view outlines overlap (area > tol mm^2)
    while their depth ranges overlap - i.e. real 3D interference."""
    items = []
    for p in prod.parts:
        for i, q in enumerate(p.poses):
            M = _mat(q.rot)
            if abs(M[1, 0]) > 1e-6 or abs(M[1, 1]) > 1e-6:
                continue
            loc = np.array(q.loc)
            ux, vx = M[[0, 2], 0], M[[0, 2], 1]
            A = [ux[0], vx[0], ux[1], vx[1], loc[0], loc[2]]
            shp = affinity.affine_transform(p.shape, A)
            y0, y1 = sorted((loc[1], loc[1] + p.t * M[1, 2]))
            items.append((f"{p.name}[{i}]", shp, y0, y1))
    bad = []
    for a in range(len(items)):
        for b in range(a + 1, len(items)):
            na, sa, a0, a1 = items[a]
            nb, sb, b0, b1 = items[b]
            if min(a1, b1) - max(a0, b0) <= 0.01:
                continue
            ar = sa.intersection(sb).area
            if ar > tol:
                bad.append((na, nb, round(ar, 1)))
    return bad


if __name__ == "__main__":
    pr = robot_trophy()
    print(pr.summary)
    for b in frontal_overlaps(pr):
        print("OVERLAP", b)
