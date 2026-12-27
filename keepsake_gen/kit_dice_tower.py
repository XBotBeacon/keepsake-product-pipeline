"""Advanced flat-pack kit: working dice tower trophy ("CAMPAIGN OF THE YEAR — THE DRAGON'S HOARD").\n
Concept: 09_Ideabook/concepts/round5/36-dice-tower.png (round5/PROMPT.md concept 36).

World frame: Z up, -Y toward the viewer, mm. The tower's front face is the plane y = 0 and the
tower runs back to y = YD; the dice tray sits in front of it (y < 0). x = 0 is the tower centre.

Build:
  plinth      one walnut 6 mm floor plate under the tower AND the tray (5 mm lip all round).
              Every wall has tabs that drop into slots in it.
  tower       four walnut 6 mm walls, finger-jointed at the vertical corners, castle crenellations
              on top. The left wall is a frame with a large window; behind it a clear 3 mm acrylic
              liner carries the baffle slots on that side (so the baffles show through the window).
  baffles     4 birch 3 mm baffles at 35 deg, alternately hung from the back and the front wall,
              plus a 22 deg exit ramp. Each has a long tab at both ends: one through the acrylic
              liner, one through the right wall (tab ends flush outside, as in the concept).
  exit        an opening at the foot of the front wall; the ramp delivers the dice through it.
  tray        walnut 6 mm front + 2 side walls (finger-jointed, tabbed into the plinth), lined with
              adhesive burgundy felt.
  banner      a birch 3 mm banner with a crenellated top on a gold-mirror acrylic backer (2 mm
              reveal = the gold border), glued to the front wall, engraved with the title and a
              dragon on its hoard (traced line art, art/dice-tower/dragon.png).
Internal channel 66 x 84 mm; every baffle leaves a 38 mm gap to the opposite wall and >= 40 mm
vertical drop clearance above the element below, so 16-20 mm dice (and a d20) cannot jam.
"""
import math

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product
from trace_art import art

SLUG = "dice-tower"

t6 = T("walnut_6")          # 6.4
t3 = T("birch_3")           # 3.0 (Baltic birch, Pololu)
ta = T("acrylic_clear_3")   # 3.0
tg = T("acrylic_gold_3")    # 3.0
C2 = SLOT_CLEARANCE / 2

# ------------------------------------------------------------------ key dimensions
IW, D = 78.0, 84.0                      # internal channel: width (x) x depth (y)
XW = t6 + ta + IW + t6                  # tower outer width (x)  = 81.8
YD = D + 2 * t6                         # tower outer depth (y)  = 96.8
X0 = -XW / 2
X_L = X0 + t6 + ta                      # channel left face (acrylic liner inner face)
X_R = X0 + XW - t6                      # channel right face (right wall inner face)
Y_F, Y_B = t6, YD - t6                  # channel front / back faces
ZF = t6                                 # floor-plate top (walls stand here)
LIP = 5.0                               # plinth lip around the walls

TD, TH = 95.0, 28.0                     # tray outer depth (y) and wall height above the plinth

BAFFLE_A = 35.0                         # baffle angle (deg)
REACH = 46.0                            # baffle horizontal reach -> 84 - 46 = 38 mm gap
RAMP_A = 22.0
CLEAR = 38.0                            # min vertical clearance under every baffle tip
HEAD = 30.0                             # free drop above the top baffle to the crenel base
CREN_D, CREN_W = 14.0, 11.0             # crenel depth / width

EXIT_W, EXIT_H = 66.0, 50.0             # exit opening in the front wall (above the plinth)
GAP_END = 0.3                           # clearance between a baffle end and the wall


# ------------------------------------------------------------------ baffle geometry
class Plank:
    """A baffle / ramp: flat birch part rotated about X by theta. Local x = world x (from
    X_L - ta), local s (shape y) runs up the slope, local w = thickness."""

    def __init__(self, name, theta, Y0, Z0, L, s_tab):
        self.name, self.th, self.Y0, self.Z0, self.L, self.s_tab = name, theta, Y0, Z0, L, s_tab
        self.c, self.s = math.cos(math.radians(theta)), math.sin(math.radians(theta))

    def world(self, s, w):
        return (self.Y0 + s * self.c - w * self.s, self.Z0 + s * self.s + w * self.c)

    def section(self, s0, s1):
        return Polygon([self.world(s0, 0), self.world(s1, 0), self.world(s1, t3), self.world(s0, t3)])

    def top_z(self, y):
        """Height of the upper surface at world y (None outside the plank)."""
        sec = self.section(0, self.L)
        cut = sec.intersection(box(y - 1e-3, -1e3, y + 1e-3, 1e3))
        return None if cut.is_empty else cut.bounds[3]

    def tip(self):
        """(y, lowest z) at the s = 0 end."""
        a, b = self.world(0, 0), self.world(0, t3)
        return (a[0] + b[0]) / 2, min(a[1], b[1])

    def slot(self):
        return self.section(*self.s_tab).buffer(C2, join_style="mitre")

    def part(self):
        s0, s1 = self.s_tab
        body = G.rect(IW - 2 * 0.2, self.L, ta + 0.2, 0)
        tabL = G.rect(ta + 0.2, s1 - s0, 0, s0)
        tabR = G.rect(t6 + 0.2, s1 - s0, ta + IW - 0.2, s0)
        shape = unary_union([body, tabL, tabR])
        return Part(self.name, "birch_3", shape,
                    poses=[Pose((X_L - ta, self.Y0, self.Z0), (self.th, 0, 0))])


def make_planks():
    """Ramp + 4 baffles, bottom to top, each placed as low as the clearance rule allows."""
    a = BAFFLE_A
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    # exit ramp: low (front) end on the floor, high end against the back wall
    th = RAMP_A
    cr, sr = math.cos(math.radians(th)), math.sin(math.radians(th))
    Y0 = Y_F + GAP_END + t3 * sr
    L = (Y_B - GAP_END - Y0) / cr
    ramp = Plank("exit_ramp", th, Y0, ZF, L, (14.0, L - 8.0))
    planks = [ramp]
    Lb = REACH / ca
    for k, side in enumerate(["back", "front", "back", "front"]):
        if side == "back":   # top end at the back wall, slopes down toward the front
            mk = lambda z: Plank("", a, Y_B - GAP_END - Lb * ca, z, Lb, (7.0, Lb - 7.0))
        else:                # top end at the front wall, slopes down toward the back
            mk = lambda z: Plank("", 180 - a, Y_F + GAP_END + Lb * ca + t3 * sa, z, Lb, (7.0, Lb - 7.0))
        z = ZF
        for _ in range(2000):    # raise until the tip clears everything below by CLEAR
            p = mk(z)
            ty, tz = p.tip()
            below = [q.top_z(ty) for q in planks]
            below = max([b for b in below if b is not None] + [ZF])
            if tz - below >= CLEAR:
                break
            z += 0.5
        else:
            raise RuntimeError("baffle placement failed")
        p.name = f"baffle_{4 - k}"          # baffle_1 = top
        planks.append(p)
    return planks


PLANKS = make_planks()
Z_TOPB = max(max(q.world(q.L, 0)[1], q.world(q.L, t3)[1]) for q in PLANKS)   # top of the top baffle
H = round(Z_TOPB + HEAD + CREN_D - ZF)        # wall height above the plinth
V_CREN = H - CREN_D                           # crenel base (wall local v)


# ------------------------------------------------------------------ walls
def crenels(width, n=3):
    """Notches cut from the top of a wall `width` wide: n crenels, equal merlons."""
    m = (width - n * CREN_W) / (n + 1)
    return unary_union([G.rect(CREN_W, CREN_D + 1, m + i * (m + CREN_W), V_CREN) for i in range(n)])


def bottom_tabs(centres, w=14.0):
    return unary_union([G.rect(w, t6, c - w / 2, -t6) for c in centres])


FB_TABS = (XW / 2 - 22, XW / 2 + 22)   # back wall tab centres (local u)
SIDE_TABS = (22.0, YD - 22.0)          # side wall tab centres (local u = world y)
TRAY_F_TABS = (XW / 2 - 22, XW / 2 + 22)
TRAY_S_TABS = (TD * 0.45,)


def front_back(front):
    edges = {"u0": True, "u1": True, "v0": None, "v1": None}
    corners = {(u, v): True for u in ("u0", "u1") for v in ("v0", "v1")}
    shape = G.finger_panel(XW, H, t6, edges, corners).difference(crenels(XW))
    if front:
        xc = (X_L + X_R) / 2 - X0
        door = unary_union([G.rrect(EXIT_W, EXIT_H, 4.0, xc - EXIT_W / 2, 0),
                            G.rect(EXIT_W, 10, xc - EXIT_W / 2, -1)])
        shape = shape.difference(door)
    else:
        shape = shape.union(bottom_tabs(FB_TABS))
    return shape


def side(window=False, slots=None):
    edges = {"u0": False, "u1": False, "v0": None, "v1": None}
    corners = {(u, v): False for u in ("u0", "u1") for v in ("v0", "v1")}
    shape = G.finger_panel(YD, H, t6, edges, corners).difference(crenels(YD))
    shape = shape.union(bottom_tabs(SIDE_TABS))
    if window:
        shape = shape.difference(G.rrect(YD - 32, WIN_TOP - WIN_BOT, 3.0, 16, WIN_BOT))
    if slots is not None:
        shape = shape.difference(slots)
    return shape


WIN_BOT = 30.0
WIN_TOP = V_CREN - 16.0


def plank_slots(u_off):
    """All baffle/ramp slots in a side wall frame (u = y - u_off, v = z - ZF)."""
    return unary_union([affinity.translate(q.slot(), -u_off, -ZF) for q in PLANKS])


LINER_U0 = Y_F + 0.2
LINER_L = D - 0.4
LINER_TAB_C = YD / 2


def liner():
    body = G.rect(LINER_L, V_CREN, 0, 0)
    tab = G.rect(20, t6, LINER_TAB_C - LINER_U0 - 10, -t6)
    return unary_union([body, tab]).difference(plank_slots(LINER_U0))


# ------------------------------------------------------------------ tray
def tray_front():
    edges = {"u0": True, "u1": True, "v0": None, "v1": None}
    corners = {(u, v): True for u in ("u0", "u1") for v in ("v0", "v1")}
    return G.finger_panel(XW, TH, t6, edges, corners).union(bottom_tabs(TRAY_F_TABS))


def tray_side():
    edges = {"u0": False, "u1": None, "v0": None, "v1": None}
    corners = {("u0", "v0"): False, ("u0", "v1"): False, ("u1", "v0"): True, ("u1", "v1"): True}
    shape = G.finger_panel(TD, TH, t6, edges, corners).union(bottom_tabs(TRAY_S_TABS))
    # finger_panel spaces fingers over the full edge; the free back end butts the tower front
    return shape


# ------------------------------------------------------------------ plinth
PX0, PY0 = X0 - LIP, -TD - LIP           # plinth lower-left corner (world)


def floor_slot(xa, xb, ya, yb):
    return G.rect(xb - xa + SLOT_CLEARANCE, yb - ya + SLOT_CLEARANCE, xa - C2 - PX0, ya - C2 - PY0)


def plinth():
    shape = G.rrect(XW + 2 * LIP, YD + TD + 2 * LIP, 2.0)
    s = []
    for c in FB_TABS:                                   # back wall
        s.append(floor_slot(X0 + c - 7, X0 + c + 7, YD - t6, YD))
    for c in SIDE_TABS:                                 # left / right walls
        s.append(floor_slot(X0, X0 + t6, c - 7, c + 7))
        s.append(floor_slot(X0 + XW - t6, X0 + XW, c - 7, c + 7))
    s.append(floor_slot(X0 + t6, X0 + t6 + ta, LINER_TAB_C - 10, LINER_TAB_C + 10))   # liner
    for c in TRAY_F_TABS:                               # tray front
        s.append(floor_slot(X0 + c - 7, X0 + c + 7, -TD, -TD + t6))
    for c in TRAY_S_TABS:                               # tray sides
        s.append(floor_slot(X0, X0 + t6, -TD + c - 7, -TD + c + 7))
        s.append(floor_slot(X0 + XW - t6, X0 + XW, -TD + c - 7, -TD + c + 7))
    return shape.difference(unary_union(s))


# ------------------------------------------------------------------ banner
BAN_W = 60.0
BAN_V1 = V_CREN - 10.0                  # banner top (front-wall local v)
BAN_V0 = BAN_V1 - 132.0                 # banner bottom
BAN_H = BAN_V1 - BAN_V0
REVEAL = 2.0


def banner_shape():
    w, h = BAN_W, BAN_H
    ch = 9.0                            # bottom corner chamfer
    body = Polygon([(ch, 0), (w - ch, 0), (w, ch), (w, h), (0, h), (0, ch)])
    n, cd, cw = 3, 6.0, 8.0             # small crenellated top
    m = (w - n * cw) / (n + 1)
    notches = unary_union([G.rect(cw, cd + 1, m + i * (m + cw), h - cd) for i in range(n)])
    return body.difference(notches)


def dragon_art(cx, base_y, w):
    """Western dragon seated on its coin hoard: traced line art (art/dice-tower/dragon.png, an
    original Codex drawing traced with trace_art.py), w mm wide, bottom at base_y. Cleaned so
    holes under 1.5 mm2 are dropped (the drawing is bold: strokes and gaps >= 2 mm at 44 mm wide)."""
    d = art("dice-tower/dragon", width=w, cx=cx, cy=0.0)
    d = affinity.translate(d, 0, base_y - d.bounds[1])
    d = d.buffer(0.15).buffer(-0.15)          # smooth trace stair-steps
    return G.drop_small_holes(d, 1.5)


TITLE = ["CAMPAIGN", "OF THE YEAR —", "THE DRAGON'S", "HOARD"]


def banner_engrave():
    w, h = BAN_W, BAN_H
    shp = banner_shape()
    border = shp.buffer(-2.6, join_style="mitre").difference(shp.buffer(-3.3, join_style="mitre"))
    # one cap height for every line, as large as the widest line allows
    widest = max(G.text_width(s, "serif_bold", 10.0) for s in TITLE)
    cap = min(9.0, 10.0 * (w - 10.0) / widest)
    txt, ybot = G.text_lines([dict(t=s, font="serif_bold", cap=cap, gap=cap * 0.62)
                              for s in TITLE], w / 2, h - 15.0)
    txt = txt.buffer(0.12)
    # dragon + hoard fills the space below, up to 48 mm wide
    y0, y1 = 11.0, ybot - 3.0
    art_g = dragon_art(w / 2, 0.0, 50.0)
    k = min(1.0, (y1 - y0) / (art_g.bounds[3] - art_g.bounds[1]))
    art_g = affinity.scale(art_g, k, k, origin=(w / 2, 0))
    art_g = affinity.translate(art_g, 0, (y0 + y1) / 2 - (art_g.bounds[1] + art_g.bounds[3]) / 2)
    return unary_union([border, txt, art_g]).intersection(shp.buffer(-0.5))


# ------------------------------------------------------------------ parts
def parts():
    xc_front = X0
    P = []
    P.append(Part("plinth_floor", "walnut_6", plinth(), poses=[flat(PX0, PY0, 0)],
                  note="Floor of tower and tray in one piece; every wall tab drops into its slots."))
    P.append(Part("tower_front", "walnut_6", front_back(True), poses=[upright(xc_front, Y_F, ZF)],
                  note="Front wall: exit opening at the foot; the banner is glued on its face."))
    P.append(Part("tower_back", "walnut_6", front_back(False), poses=[upright(X0, YD, ZF)],
                  note="Back wall, 2 tabs into the plinth."))
    P.append(Part("tower_left_window_frame", "walnut_6", side(window=True),
                  poses=[Pose((X0, 0, ZF), (90, 0, 90))],
                  note="Left wall with the window; the acrylic liner sits behind it."))
    P.append(Part("tower_right", "walnut_6", side(slots=plank_slots(0.0)),
                  poses=[Pose((X0 + XW - t6, 0, ZF), (90, 0, 90))],
                  note="Right wall: 5 angled slots take the baffle/ramp tabs (tab ends flush outside)."))
    P.append(Part("window_liner", "acrylic_clear_3", liner(),
                  poses=[Pose((X0 + t6, LINER_U0, ZF), (90, 0, 90))],
                  note="Clear window / left baffle wall. Peel both films. Trapped between the frame, "
                       "the front/back walls and the baffle shoulders - no screws or glue."))
    for q in PLANKS:
        P.append(q.part())
        P[-1].note = ("Exit ramp (22 deg), tabs into liner + right wall." if q.name == "exit_ramp"
                      else "Baffle, 35 deg; tabs through the acrylic liner and the right wall.")
    P.append(Part("tray_front", "walnut_6", tray_front(), poses=[upright(X0, -TD + t6, ZF)],
                  note="Tray front wall, finger-jointed to the tray sides, 2 tabs into the plinth."))
    P.append(Part("tray_side", "walnut_6", tray_side(),
                  poses=[Pose((X0, -TD, ZF), (90, 0, 90)), Pose((X0 + XW - t6, -TD, ZF), (90, 0, 90))],
                  note="2 identical tray sides; the plain end butts against the tower front."))
    bx = -BAN_W / 2 + ((X_L + X_R) / 2)
    backer = banner_shape().buffer(REVEAL, join_style="mitre")
    P.append(Part("banner_gold_backer", "acrylic_gold_3", backer,
                  poses=[upright(bx, 0.0, ZF + BAN_V0)],
                  note="Gold mirror acrylic, shows as a 2 mm gold border round the banner. Glue to the "
                       "front wall with a few dots of clear-drying glue (or 3M 300LSE tape)."))
    P.append(Part("banner", "birch_3", banner_shape(), engrave=banner_engrave(),
                  poses=[upright(bx, -tg, ZF + BAN_V0)],
                  note="Engraved title banner; glued centred on the gold backer."))
    return P


def components():
    felt = Component("tray_felt", "box", (XW - 2 * t6 - 0.4, TD - t6 - 0.2, 0.8), "burgundy_photo",
                     [Pose((X0 + t6 + 0.2, -TD + t6, ZF))])
    dice = []
    spots = [("burgundy_photo", -18, -48, 12), ("forest_photo", 8, -30, -20),
             ("navy", 14, -60, 33), ("ochre_photo", -6, -72, -8)]
    for mat, x, y, a in spots:
        dice.append(Component(f"die_16mm_{mat.split('_')[0]}", "box", (16, 16, 16), mat,
                              [Pose((x, y, ZF + 0.8), (0, 0, a))]))
    # one die resting on each baffle, near the window side (as in the concept)
    for q, mat in zip(PLANKS[1:], ["forest_photo", "navy", "burgundy_photo", "ochre_photo"]):
        if q.th < 90:     # hung from the back: top face is w = t, cube sits with the plank's tilt
            y, z = q.world(14.0, t3)
            rot = (q.th, 0, 0)
        else:             # hung from the front: top face is w = 0; cube extends down-slope
            y, z = q.world(30.0, 0.0)
            rot = (q.th - 180, 0, 0)
        dice.append(Component(f"die_16mm_on_{q.name}", "box", (16, 16, 16), mat,
                              [Pose((X_L + 5.0, y, z), rot)]))
    return [felt] + dice


@product
def dice_tower():
    P = parts()
    tall = H + ZF
    depth = YD + TD + 2 * LIP
    wide = XW + 2 * LIP
    summary = (f"Working dice tower trophy, about {wide:.0f} mm wide x {depth:.0f} mm deep x {tall:.0f} mm "
               f"tall ({wide / 25.4:.1f} x {depth / 25.4:.1f} x {tall / 25.4:.1f} in). A finger-jointed "
               f"walnut tower with castle crenellations, a clear acrylic side window showing 4 birch "
               f"baffles at {BAFFLE_A:.0f} deg and an exit ramp, all held in slots, delivers the dice "
               f"into a walled, burgundy-felt-lined tray. The front carries a birch banner on a gold mirror "
               f"border, engraved CAMPAIGN OF THE YEAR — THE DRAGON'S HOARD with a dragon on its hoard. "
               f"Internal channel {IW:.0f} x {D:.0f} mm for standard 16-20 mm dice.")
    tips = []
    for i, q in enumerate(PLANKS[1:], 1):
        ty, tz = q.tip()
        below = max([b for b in (r.top_z(ty) for r in PLANKS[:i]) if b is not None] + [ZF])
        tips.append(f"{q.name} {tz - below:.0f} mm")
    return Product(
        SLUG, "Dice Tower Trophy (Campaign of the Year)", 109, "award", summary, P,
        components=components(), camera="front_3q", priority=1,
        hardware=[
            "1 x self-adhesive felt sheet, burgundy, 9 x 12 in (A4) - tray liner, cut to "
            f"{XW - 2 * t6 - 0.4:.0f} x {TD - t6 - 0.2:.0f} mm (polyester felt is laser-cuttable; the "
            "fabricator can cut it in the same job, otherwise the customer trims it to the tray floor)",
            "4 x clear self-adhesive bumper feet 10 mm (under the plinth)",
            "Wood glue (Titebond II), small bottle - optional for the finger joints; needed for the banner",
            "Optional add-on: 7-piece polyhedral dice set, standard 16 mm (catalog item, drop-shipped)",
        ],
        assembly=[
            "Peel the masking film from both faces of the clear window liner and the gold backer "
            "(keep fingerprints off the window: hold it by the edges).",
            "Lay the plinth floor flat, slot side up. Stand the right wall in its two slots (tower part, at "
            "the back), angled slots facing in, finger joints toward the front and back.",
            "Slide the exit ramp and the 4 baffles into the right wall's angled slots: the longest piece "
            "(ramp) goes in the lowest slot, high end at the back; then baffle_4 to baffle_1 up the wall. "
            "Each tab's end sits flush with the outside of the wall.",
            "Lower the clear liner onto the free tab ends of all 5 pieces (tab in its centre slot in the "
            "plinth); press it home until it rests on the baffle shoulders.",
            "Fit the back wall (2 tabs into the plinth) and the front wall (exit opening at the bottom) to "
            "the right wall's finger joints; they also hold the liner's front and back edges.",
            "Close the tower with the left window frame: its fingers lock into the front and back walls and "
            "its tabs drop into the plinth. Tap all joints home with a mallet over a scrap block. A drop of "
            "wood glue in each finger joint makes it permanent (optional - it is a tight fit).",
            "Tray: push the two tray sides into their plinth slots (plain ends against the tower front), then "
            "fit the tray front's fingers and tabs between them.",
            "Peel and stick the felt on the tray floor, starting at the tower and smoothing it forward.",
            "Banner: glue the gold backer centred on the front wall above the exit (its bottom edge "
            f"{BAN_V0:.0f} mm above the plinth), then glue the engraved birch banner centred on the backer "
            "so an even 2 mm gold border shows. Weight it flat for 30 minutes.",
            "Stick the 4 bumper feet under the plinth corners. Drop a die in the top and roll for initiative.",
        ],
        sample_text="CAMPAIGN OF THE YEAR — THE DRAGON'S HOARD",
        personalization="Banner: award title (1-2 short lines) and campaign / group name (1-2 lines), up "
                        "to ~14 characters per line at this size. The dragon can be swapped for another "
                        "emblem (d20, sword, castle) per order.",
        process_notes=(
            "FIX 2026-10-29 (audit 1, kit #34): the dragon is now an original Western dragon on a coin hoard, "
            "traced line art (art/dice-tower/dragon.png, Codex drawing, traced with trace_art.py) instead of the "
            "Segoe UI Symbol serpent glyph (font licence + wrong dragon). Maple -> Baltic birch (baffles, ramp, "
            "banner). The burgundy felt tray liner is a bought self-adhesive sheet (hardware line) and now renders "
            "burgundy as in the concept. No paint, stain or solvent work by anyone. Previous version: "
            "_replaced/kit_dice_tower_pre_fix.py.\n\n"
            "Loses money at estimated rates; needs a real Ponoko/Pololu quote before repricing (50% would need $279). "
            "**Price (cost pass 2026-10-29, costing.py rates, batch 10, Ponoko assumed at the Pololu rates, $6 "
            "felt/feet/glue/box):** old $109 at about $133 unit cost (-22 % margin); the fix barely changes the "
            "cost (about $132). The 6.4 mm walnut finger joints are most of it (about $90 of cut length). 50 % "
            "margin would need $279 (incl. the 2.9 % card fee); the price stays $109 - 50 % would be more than 2x: get a real Ponoko quote "
            "(the walnut cut rate is an estimate). dice-tower-lite ($119, about 51 %) is the realistic retail SKU.\n\n"
            "**Vendor split.** Ponoko: the walnut 6.4 walls, plinth and tray (Pololu has no walnut) and the gold "
            "mirror banner backer (a Ponoko stock colour; 1 acrylic colour in the kit). Pololu: the Baltic birch "
            "3 mm baffles, ramp and engraved banner, and the clear 3 mm window liner (both Pololu stock), plus the "
            "felt if laser-cut. To ship from one vendor, Ponoko can also cut the birch and clear parts (both are "
            "Ponoko stock); the split only saves money if Pololu engraves the banner locally.\n\n"
            f"Sheets: walnut 6 mm is ~0.9 of a 12 x 20 in sheet by bounding box (the 4 walls, plinth and tray nest "
            "on ONE sheet only at ~5 mm spacing; allow 2 if the fabricator needs more), birch 3 mm ~0.25 sheet, "
            "clear acrylic 3 mm ~0.15 sheet, gold mirror acrylic ~0.06 sheet. Largest part 96.8 x 287.4 mm.\n\n"
            "**Sells beyond trophies.** Because it is a fully working dice tower, the same kit sells as a "
            "gaming accessory: tabletop / D&D groups and game stores (the banner reads the party or campaign "
            "name), birthday and holiday gifts for players and game masters, convention prizes, and a "
            "plain-banner retail version. Change the banner text (or leave it blank) and re-run.\n\n"
            f"**Dice path.** Channel {IW:.0f} (w) x {D:.0f} (d) mm; baffles at {BAFFLE_A:.0f} deg reach "
            f"{REACH:.0f} mm, leaving a {D - REACH:.0f} mm gap at every tip (1.9x a 20 mm die); vertical "
            f"clearance under each tip: {', '.join(tips)}. Exit ramp {RAMP_A:.0f} deg; exit opening "
            f"{EXIT_W:.0f} x {EXIT_H:.0f} mm. Top opening {IW:.0f} x {D:.0f} mm. Baffles are 3 mm Baltic birch "
            "(quiet enough; optional felt strips on the baffles reduce noise further).\n\n"
            "**Differences from the concept.** The concept's 4 brass screws at the window corners are left "
            "out: the clear liner is trapped by the frame, the front/back walls and the baffle shoulders, "
            "so it needs no screws (they could be added as decoration). The acrylic sits inside the window "
            "frame rather than proud of it. The banner text is set in Georgia Bold (FONTS key; pending the "
            "range-wide open-licence font swap); the dragon is our own traced drawing. Dice are not included unless the add-on is ordered.\n\n"
            "**Needs a test cut:** finger-joint and tab fit in 6.4 mm walnut ply (tight press fit) and the "
            "baffle tab fit in the 3 mm cast acrylic slots (acrylic sheet thickness varies +/-0.3 mm; the "
            "birch tabs are 3.0 mm stock in a 3.15 mm slot: add a drop of glue if loose). The angled slots are drawn exactly to the baffle cross-section "
            "+0.15 mm.\n\n"
            "## Fulfilment / touch points\n\n"
            "| Step | Who |\n|---|---|\n"
            "| Cut walnut 6 + gold mirror acrylic 3 (film left on) | Ponoko |\n"
            "| Cut + engrave birch 3 and clear acrylic 3, optionally cut the adhesive felt; bag per kit with "
            "the Ponoko parts, a printed parts sheet and QR to the assembly video | Pololu |\n"
            "| Felt sheet (if not laser-cut), bumper feet, glue, optional dice set | Hardware supplier "
            "(catalog items, drop-shipped to the fabricator or packed in the kit box) |\n"
            "| Personalisation: edit the banner lines in `kit_dice_tower.py`, run "
            "`python run_kits.py dice-tower`, send the banner SVG | Andrew (about 2 minutes per order) |\n"
            "| Assembly, banner gluing, felt | Customer |\n\n"
            "Still needs Andrew's hands: (1) the per-order banner edit - remove it with a web form that "
            "fills the banner text and runs the generator; the retail/gaming version needs no edit at all. "
            "(2) Combining the bought felt/feet with the fabricator's bagged parts - remove it by having the "
            "fabricator laser-cut the felt and stock the feet (both cheap bulk items). No staining, sanding "
            "or painting by anyone: walnut and birch come off the laser finished."),
    )


# ================================================================== LITE variant
# dice-tower-lite: the same working castle dice tower with the engraved banner, re-engineered for
# outsourced cutting: 3.2 mm walnut walls (the usual stock for commercial dice towers) butt-glued
# instead of 6.4 mm finger joints, 3 baffles + ramp instead of 4 + ramp (shorter tower), short centre
# tabs on the baffles, no side window / acrylic liner, no gold backer, smaller tray. 2 sheet types.
L_TW = T("walnut_3")                  # 3.2 wall / floor thickness
L_IW, L_D = 78.0, 84.0                # same internal channel as the full tower
L_XW = L_IW + 2 * L_TW                # 84.4
L_YD = L_D + 2 * L_TW                 # 90.4
L_X0 = -L_XW / 2
L_XL, L_XR = L_X0 + L_TW, L_X0 + L_TW + L_IW
L_YF, L_YB = L_TW, L_TW + L_D         # channel front / back faces
L_ZF = L_TW                           # floor top
L_LIP = 5.0
L_TD, L_TH = 80.0, 24.0               # tray depth / wall height
L_TAB = 14.0                          # baffle centre-tab length (along the slope)
L_HW_COST = 1.7                       # ESTIMATE: felt sheet, bumper feet, glue (as the full kit)


def _lite_planks():
    """Ramp + 3 baffles, placed with the full kit's clearance rule (CLEAR, REACH, angles)."""
    a = BAFFLE_A
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    th = RAMP_A
    cr, sr = math.cos(math.radians(th)), math.sin(math.radians(th))
    Y0 = L_YF + GAP_END + t3 * sr
    L = (L_YB - GAP_END - Y0) / cr
    planks = [Plank("exit_ramp", th, Y0, L_ZF, L, (L / 2 - L_TAB / 2, L / 2 + L_TAB / 2))]
    Lb = REACH / ca
    st = (Lb / 2 - L_TAB / 2, Lb / 2 + L_TAB / 2)
    for k, side in enumerate(["back", "front", "back"]):
        if side == "back":
            mk = lambda z: Plank("", a, L_YB - GAP_END - Lb * ca, z, Lb, st)
        else:
            mk = lambda z: Plank("", 180 - a, L_YF + GAP_END + Lb * ca + t3 * sa, z, Lb, st)
        z = L_ZF
        for _ in range(2000):
            p = mk(z)
            ty, tz = p.tip()
            below = max([b for b in (q.top_z(ty) for q in planks) if b is not None] + [L_ZF])
            if tz - below >= CLEAR:
                break
            z += 0.5
        p.name = f"baffle_{3 - k}"
        planks.append(p)
    return planks


L_PLANKS = _lite_planks()
L_ZTOP = max(max(q.world(q.L, 0)[1], q.world(q.L, t3)[1]) for q in L_PLANKS)
L_H = round(L_ZTOP + HEAD + CREN_D - L_ZF)       # wall height above the floor
L_VCREN = L_H - CREN_D


def _lite_crenels(width, n=3):
    m = (width - n * CREN_W) / (n + 1)
    return unary_union([G.rect(CREN_W, CREN_D + 1, m + i * (m + CREN_W), L_VCREN) for i in range(n)])


def _lite_tabs(centres, w=14.0):
    return unary_union([G.rect(w, L_TW, c - w / 2, -L_TW) for c in centres])


def _lite_plank_part(q):
    s0, s1 = q.s_tab
    body = G.rect(L_IW - 0.4, q.L, L_TW + 0.2, 0)
    tabs = [G.rect(L_TW + 0.2, s1 - s0, 0, s0), G.rect(L_TW + 0.2, s1 - s0, L_TW + L_IW - 0.2, s0)]
    return Part(q.name, "birch_3", unary_union([body] + tabs),
                poses=[Pose((L_X0, q.Y0, q.Z0), (q.th, 0, 0))],
                note=("Exit ramp (22 deg)" if q.name == "exit_ramp" else "Baffle, 35 deg")
                + "; hidden inside the tower, so Baltic birch 3 mm. Its two centre tabs go through both side "
                  "walls (tab ends flush outside); a drop of glue in each slot (birch runs 3.0 mm in a 3.35 mm slot).")


L_SIDE_TABS = (20.0, L_D - 20.0)                 # side-wall tab centres (local u = y - L_TW)
L_BACK_TABS = (L_XW / 2 - 24, L_XW / 2 + 24)
L_TRAY_F_TABS = (L_XW / 2 - 24, L_XW / 2 + 24)


def _lite_side():
    slots = unary_union([affinity.translate(q.slot(), -L_TW, -L_ZF) for q in L_PLANKS])
    g = unary_union([G.rect(L_D, L_H), _lite_tabs(L_SIDE_TABS)]).difference(_lite_crenels(L_D))
    return g.difference(slots)


def _lite_front_back(front):
    g = G.rect(L_XW, L_H).difference(_lite_crenels(L_XW))
    if front:
        xc = L_XW / 2
        door = unary_union([G.rrect(EXIT_W, EXIT_H, 4.0, xc - EXIT_W / 2, 0),
                            G.rect(EXIT_W, 10, xc - EXIT_W / 2, -1)])
        return g.difference(door)
    return g


def _lite_floor():
    px0, py0 = L_X0 - L_LIP, -L_TD - L_LIP
    shape = G.rrect(L_XW + 2 * L_LIP, L_YD + L_TD + 2 * L_LIP, 2.0)
    c = SLOT_CLEARANCE

    def slot(xa, xb, ya, yb):
        return G.rect(xb - xa + c, yb - ya + c, xa - c / 2 - px0, ya - c / 2 - py0)
    s = []
    for u in L_SIDE_TABS:
        for x in (L_X0, L_XR):
            s.append(slot(x, x + L_TW, L_TW + u - 7, L_TW + u + 7))
    return shape.difference(unary_union(s)), (px0, py0)


L_BAN_W = 60.0
L_BAN_V1 = L_VCREN - 8.0
L_BAN_H = 54.0
L_BAN_V0 = L_BAN_V1 - L_BAN_H


def _lite_banner():
    w, h = L_BAN_W, L_BAN_H
    ch = 9.0
    body = Polygon([(ch, 0), (w - ch, 0), (w, ch), (w, h), (0, h), (0, ch)])
    n, cd, cw = 3, 6.0, 8.0
    m = (w - n * cw) / (n + 1)
    shape = body.difference(unary_union([G.rect(cw, cd + 1, m + i * (m + cw), h - cd) for i in range(n)]))
    widest = max(G.text_width(s, "serif_bold", 10.0) for s in TITLE)
    cap = min(9.0, 10.0 * (w - 10.0) / widest)
    txt, ybot = G.text_lines([dict(t=s, font="serif_bold", cap=cap, gap=cap * 0.62) for s in TITLE],
                             w / 2, h - 13.0)
    eng = txt.buffer(0.12).intersection(shape.buffer(-0.5))
    return shape, eng


@product
def dice_tower_lite():
    P = []
    floor, (px0, py0) = _lite_floor()
    P.append(Part("floor", "walnut_3", floor, poses=[flat(px0, py0, 0)],
                  note="Floor of tower and tray; the side-wall tabs drop into its 4 slots, everything else is glued."))
    P.append(Part("tower_front", "walnut_3", _lite_front_back(True), poses=[upright(L_X0, L_YF, L_ZF)],
                  note="Front wall with the exit opening; glued to the side-wall edges. Banner glued on its face."))
    P.append(Part("tower_back", "walnut_3", _lite_front_back(False), poses=[upright(L_X0, L_YD, L_ZF)],
                  note="Back wall; glued to the side-wall edges and the floor."))
    side = _lite_side()
    P.append(Part("tower_side", "walnut_3", side,
                  poses=[Pose((L_X0, L_TW, L_ZF), (90, 0, 90)), Pose((L_XR, L_TW, L_ZF), (90, 0, 90))],
                  note="Left and right walls (identical); 4 angled slots take the ramp/baffle tabs."))
    for q in L_PLANKS:
        P.append(_lite_plank_part(q))
    tray_front = G.rect(L_XW, L_TH)
    P.append(Part("tray_front", "walnut_3", tray_front, poses=[upright(L_X0, -L_TD + L_TW, L_ZF)],
                  note="Tray front; glued to the tray sides and the floor."))
    tray_side = G.rect(L_TD - L_TW, L_TH)
    P.append(Part("tray_side", "walnut_3", tray_side,
                  poses=[Pose((x, -L_TD + L_TW, L_ZF), (90, 0, 90)) for x in (L_X0, L_XR)],
                  note="2 tray sides; the back end butts against the tower front."))
    ban, ban_eng = _lite_banner()
    P.append(Part("banner", "birch_3", ban, engrave=ban_eng,
                  poses=[upright(-L_BAN_W / 2, 0.0, L_ZF + L_BAN_V0)],
                  note="Engraved title banner; glue centred on the front wall above the exit."))
    felt = Component("tray_felt", "box", (L_XW - 2 * L_TW - 0.4, L_TD - L_TW - 0.2, 0.8), "velvet",
                     [Pose((L_X0 + L_TW + 0.2, -L_TD + L_TW, L_ZF))])
    dice = [Component(f"die_16mm_{m.split('_')[0]}", "box", (16, 16, 16), m, [Pose((x, y, L_ZF + 0.8), (0, 0, a))])
            for m, x, y, a in [("burgundy_photo", -18, -42, 12), ("forest_photo", 8, -24, -20),
                               ("navy", 14, -58, 33)]]
    tall, depth, wide = L_H + L_ZF, L_YD + L_TD + 2 * L_LIP, L_XW + 2 * L_LIP
    summary = (f"LITE working dice tower trophy, about {wide:.0f} x {depth:.0f} x {tall:.0f} mm "
               f"({wide / 25.4:.1f} x {depth / 25.4:.1f} x {tall / 25.4:.1f} in): a 3.2 mm walnut castle tower "
               "with crenellations, 3 birch baffles and an exit ramp held in slots, a walled felt-lined tray and a "
               "birch banner engraved CAMPAIGN OF THE YEAR — THE DRAGON'S HOARD. "
               f"Internal channel {L_IW:.0f} x {L_D:.0f} mm for 16-20 mm dice.")
    prod = Product(
        "dice-tower-lite", "Dice Tower Trophy LITE (Campaign of the Year)", 119, "award", summary, P,
        components=[felt] + dice, camera="front_3q", priority=1,
        hardware=[
            "1 x self-adhesive burgundy felt sheet (tray liner; laser-cut by the fabricator or trimmed by the customer)",
            "4 x clear self-adhesive bumper feet 10 mm",
            "Wood glue (Titebond II), small bottle - wall corners and banner",
            "Optional add-on: 7-piece polyhedral dice set (drop-shipped)",
        ],
        assembly=[
            "Lay the floor flat. Stand one side wall in its 2 slots, angled slots facing in.",
            "Slide the exit ramp (longest piece, lowest slot) and the 3 baffles into its angled slots; each "
            "centre tab ends flush with the outside of the wall.",
            "Lower the second side wall onto the free tab ends and push its tabs into the floor.",
            "Glue the back wall and the front wall (exit opening at the bottom) onto the "
            "side-wall edges. Hold with tape for 30 minutes.",
            "Tray: glue the two tray sides (back ends against the tower front) and the tray front onto the floor lip lines, square to the tower.",
            "Stick the felt on the tray floor, glue the engraved banner centred on the front wall above the exit, "
            "and stick the 4 bumper feet under the floor.",
        ],
        sample_text="CAMPAIGN OF THE YEAR — THE DRAGON'S HOARD",
        personalization="Banner: award title and campaign / group name (4 short lines), "
                        "or left blank for retail.",
        process_notes=(
            "LITE variant of dice-tower for outsourced production (see 09_Ideabook/LITE_VARIANTS.md). Price "
            "$119 (full version $109; 50 % would need $279 at estimated rates; COSTING.md says the gaming market bears $149). Changes: walls 3.2 mm walnut ply butt-glued (no finger joints) "
            "instead of 6.4 mm finger-jointed; 3 baffles + ramp instead of 4 + ramp, so the tower is "
            f"{tall:.0f} mm instead of {H + ZF:.0f} mm; baffles hang on one 14 mm centre tab per side instead "
            "of a tab the full slope length; no side window, acrylic liner or gold backer; banner engraved with "
            "the title only (no dragon glyph, coin heap or border: icons must be own geometry, and engraving is billed per square inch); smaller tray. Same dice path rules (35 deg "
            "baffles, 38 mm gap, >= 38 mm drop clearance). Sheets: walnut 3.2 mm (walls, floor, tray) and Baltic birch 3 mm (hidden baffles and ramp, banner).\n\n"
            "## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
            "| Cut + engrave walnut 3.2 and birch 3 parts (and the felt), pack flat | Fabricator (e.g. Pololu) |\n"
            "| Feet, glue, optional dice | Hardware supplier |\n| Assembly and gluing | Customer |\n"
            "| Per-order banner text (retail version: none) | Andrew, until a web order form does it |\n"),
    )
    prod._hw_cost = L_HW_COST
    return prod
