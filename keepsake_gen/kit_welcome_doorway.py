"""welcome-doorway "Welcome Doorway" (anchor-class build, REBUILD_PLAN.md section 13 Home, farm and ranch; process
anchor_build_brief_1224.md). Replaces move-in-giant-key-prop and shubh-griha-nameplate (those kits are untouched).
Built new 12-26; copies techniques (not files) from farmstead-diorama and the truck / bass anchors, edits nothing shared.
Round 2 (12-26, welcome_doorway_round2_fixes.md); round 1 is kept as kit_welcome_doorway_r1.py.bak.

THE MOMENT: the first turn of the key. A free-standing arched front doorway (one maple arch layer on a walnut backer,
their laminated edge showing; walnut archivolt, maple keystone, walnut quoins, a round window, a green four-panel door
in a walnut casing, a walnut hood on maple brackets with a dentil fascia, two walnut steps, a wall lantern on a
standoff, a potted bush) stands turned 18 deg (FAC_YAW) on a stepped walnut-and-maple base. An OVERSIZED solid-brass
house key is in the lock on the latch (right) stile, turned 30 deg mid-turn, its bow standing about 2.96 in proud of
the arch; a 25 mm brass split ring on its bow carries a maple key tag with the house number and has room for the
buyer's own real first house key. A toran of round orange and yellow marigold blooms on strings, with pointed mango
leaves between the strings, hangs across the door head. The walnut nameplate on the plinth front reads
'NAME . EST. YEAR'. "The day this door became ours."

KEY (hero; deliberately unlike key-to-city-sculpture's gold-mirror skeleton key in a cradle): a modern house-key
silhouette (straight spine, cut bitting, shoulder stop, rounded bow with a house-shaped window and a ring hole), cut
from 1/8 in solid brass (bought laser/waterjet part, SendCutSend route, rate ESTIMATE), its blade captured 18.8 mm deep
in a snug slot (0.15 mm total clearance) through the escutcheon, the door, the backer and a walnut lock block (epoxied;
stops on a second block).
DEPTH (facade frame, d = depth behind the arch front face, mm): keystone -6.4..-3.2, escutcheon -6.0..-2.8, door
frame -2.8..0.2, archivolt / quoins / muntin -3.2..0, casing -6.4..0 (walnut 6.4), arch 0..3.2 (maple), door slab and
window pane 0.2..3.2, backer 3.2..6.4 (walnut), lock blocks 6.4..16.0; lantern standoff -6.4..-3.2, lantern
-15.8..-6.4; garland -12.4..-6.4; hood and brackets to -28, dentils to -31.2, steps to -34, key bow to -75.2.
WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "welcome-doorway"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
_COL = ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; set at runtime)", "ponoko")
for _k, _lab, _rnd in [
        ("acrylic_orange_3", "Cast acrylic, orange 3 mm, opaque (Ponoko stock colour, through-coloured)", "orange_photo"),
        ("acrylic_yellow_3", "Cast acrylic, yellow 3 mm, opaque (Ponoko stock colour, through-coloured)", "yellow_photo"),
        ("acrylic_green_3", "Cast acrylic, green 3 mm, opaque (Ponoko stock colour, through-coloured)",
         "paint_green_photo")]:
    MATERIALS.setdefault(_k, dict(t=3.0, label=_lab, render=_rnd, laser=True))
    costing.RATES.setdefault(_k, _COL)
MATERIALS.setdefault("walnut_solid_6", dict(t=6.4, label='Solid black walnut 1/4" (6.4 mm), S2S, not ply',
                                            render="walnut", laser=True))
costing.RATES.setdefault("walnut_solid_6", ("Ponoko", 14.0, 0.25, "ESTIMATE, QUOTE PENDING (rule 42) (solid "
                                            "hardwood 1/4 in: walnut ply $10/sqft + 40 %; cut as 6 mm hardwood)",
                                            "estimate"))
MATERIALS.setdefault("walnut_solid_3", dict(t=3.2, label='Solid black walnut 1/8" (3.2 mm), S2S, not ply',
                                            render="walnut", laser=True))
costing.RATES.setdefault("walnut_solid_3", ("Ponoko", 11.0, 0.15, "ESTIMATE, QUOTE PENDING (rule 42) (solid "
                                            "hardwood 1/8 in: walnut ply $8/sqft + 40 %; cut as 3 mm)", "estimate"))
MATERIALS.setdefault("maple_solid_3", dict(t=3.2, label='Solid hard maple 1/8" (3.2 mm), S2S, not ply',
                                           render="maple", laser=True))
costing.RATES.setdefault("maple_solid_3", ("Ponoko", 11.0, 0.15, "ESTIMATE, QUOTE PENDING (rule 42) (solid hardwood "
                                           "1/8 in: maple ply $8/sqft + 40 %; vendor Ponoko: Pololu stocks no "
                                           "maple); Andrew's maple-vs-birch ruling pending", "estimate"))
LAM6 = os.environ.get("WDW_LAM6", "0") == "1"   # fix-11 lever (tested, costs MORE: $261 vs $248): walnut 6.4 as two 3.2 layers
# the key: solid C260 brass 1/8 in, cut by a metal shop (not a Pololu / Ponoko material), deburred and satin-brushed
MATERIALS.setdefault("brass_sheet_3", dict(t=3.175, label='Solid C260 brass 1/8" (3.175 mm), laser / waterjet cut, '
                                           'deburred, satin-brushed, clear-lacquered (SendCutSend)', render="brass",
                                           laser=True))
costing.RATES.setdefault("brass_sheet_3", ("SendCutSend", 70.0, 0.40, "ESTIMATE, QUOTE PENDING (rule 42) (1/8 in "
                                           "C260 brass ~$70/sqft incl. material; thick-metal cut $0.40/in incl. "
                                           "deburr + brush)",
                                           "https://sendcutsend.com/materials/"))

WS6, WS3, MS3 = "walnut_solid_6", "walnut_solid_3", "maple_solid_3"
ORG, YEL, GRN, BRASS = "acrylic_orange_3", "acrylic_yellow_3", "acrylic_green_3", "brass_sheet_3"
tW, t3, tA, tB = 6.4, 3.2, 3.0, 3.175

# ------------------------------------------------------------------ text (personalization)
FAMILY = "HARTWELL"
EST_YEAR = "2026"
HOUSE_NO = "14"
FONT_PLATE = "fraunces_medium"
G.FONTS.setdefault(FONT_PLATE, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
PLATE_CAP = 9.5                # hard gate: every engraved line >= 9.5 mm caps; never shrunk
TAG_CAP = 10.0
TAG_W_MIN, TAG_W_MAX, TAG_MARGIN = 22.0, 40.0, 3.0     # key tag width follows the house number (finish pass)
PLATE_W, PLATE_H = 170.0, 18.0
PLATE_TEXT_MAX = PLATE_W - 12.0
NAME_MAX = 12
PRICE = 247          # welcome_doorway_cost.py (round 2): lowest whole $ with >= 52 % at batch 10


def plate_text():
    assert len(FAMILY) <= NAME_MAX, f"family name '{FAMILY}' over {NAME_MAX} characters"
    return f"{FAMILY} \u00b7 EST. {EST_YEAR}"


def plate_lines():
    return [(plate_text(), PLATE_CAP)]


# ------------------------------------------------------------------ geometry helpers (copied from farmstead-diorama)
def smooth(g, r=1.0):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


def hash01(*a):
    v = math.sin(sum((i + 1) * 12.9898 * x for i, x in enumerate(a)) + 78.233) * 43758.5453
    return v - math.floor(v)


def vpose_t(cx, cy, z0, phi, t, yc=0.0):
    """Upright plate (local x along the plane, local y up, engraved face toward the rotated -Y), its mid-plane
    through (cx, cy) shifted yc along the rotated +Y; yaw phi (deg). Blender XYZ (90, 0, phi)."""
    a = math.radians(phi)
    dx, dy = -math.sin(a) * (yc + t / 2), math.cos(a) * (yc + t / 2)
    return Pose((cx + dx, cy + dy, z0), (90.0, 0.0, phi))


def plate_world(cx, cy, phi, u, d):
    a = math.radians(phi)
    return cx + u * math.cos(a) - d * math.sin(a), cy + u * math.sin(a) + d * math.cos(a)


def _unit(v):
    m = math.sqrt(sum(c * c for c in v))
    return tuple(c / m for c in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def frame_pose(origin, xl, yl):
    """Pose whose local x / y axes point along world xl / yl (local z = xl x yl), local origin at `origin`."""
    u = _unit(xl)
    w = _unit(yl)
    n = _cross(u, w)
    cy_ = math.asin(-max(-1.0, min(1.0, u[2])))
    cx_ = math.atan2(w[2], n[2])
    cz_ = math.atan2(u[1], u[0])
    return Pose(tuple(origin), (math.degrees(cx_), math.degrees(cy_), math.degrees(cz_)))


def tab_slot(x, y, yaw, w, t):
    s = box(-w / 2 - SC / 2, -t / 2 - SC / 2, w / 2 + SC / 2, t / 2 + SC / 2)
    return affinity.translate(affinity.rotate(s, yaw, origin=(0, 0)), x, y)


def tabs_on(shape, tabs, depth):
    return unary_union([shape] + [box(u - w / 2, -depth, u + w / 2, 0.5) for u, w in tabs])


# ------------------------------------------------------------------ base
PX, PY = 96.0, 60.0           # walnut plinth 192 x 120 (round 2: 14 % shallower; width kept for the 170 mm plate)
UX, UY = PX - 4.0, PY - 4.0   # walnut step, inset 4
DX, DY = PX - 8.0, PY - 8.0   # maple deck, inset 8
Z_UP = tW
Z_DECK = tW + t3              # 9.6
Z_TOP = Z_DECK + t3           # 12.8
TAB_D = 2 * t3                # load-bearing tabs (arch + backer): through the deck and the walnut step, stop on the plinth
TAB_S = t3                    # glued / light parts: through the deck only

# ------------------------------------------------------------------ the doorway frame
FAC_C = (0.0, 21.0)           # arch front-face centre on the deck (world xy)
FAC_YAW = 18.0                # the arch faces front-right: door and key both read from the 3/4 camera
W2, SPR = 50.0, 88.0          # arch half width; spring line (the arch is a semicircle of radius W2 above it)
DOOR_W2, DOOR_Z0, DOOR_Z1 = 20.0, 12.8, 84.8
CAS = 7.0                     # casing width
HOOD = dict(u=33.0, d=-28.0, z0=DOOR_Z1 + CAS)
OCU = (0.0, 114.0, 10.0)      # round window (u, z, r)
LOCK = (13.0, 49.8)           # keyhole (u, z): the latch (right) stile, in the lock rail
KEY_TURN = 30.0               # deg the key is turned in the lock (mid-turn; finish pass: 20 -> 30 so the turn reads)
KEY_L = 88.0
D_ESC, D_OVL, D_SLAB, D_BACK, D_LB1, D_LB2 = -6.0, -2.8, 0.2, 3.2, 6.4, 12.8
KEY_TIP_D = D_LB2             # the blade tip bottoms on lock block 2
KEY_BW2 = 6.2                 # blade half width
KEY_ENGAGE = KEY_TIP_D - D_ESC          # 18.8 mm of blade in the socket
RING_R, RING_WIRE = 11.6, 0.8 # 25 mm brass split ring: tag + the buyer's own real first house key


def fw(u, d, z=0.0):
    x, y = plate_world(FAC_C[0], FAC_C[1], FAC_YAW, u, d)
    return (x, y, Z_TOP + z)


def fdir(du, dd, dz):
    a = math.radians(FAC_YAW)
    return (du * math.cos(a) - dd * math.sin(a), du * math.sin(a) + dd * math.cos(a), dz)


def fpose(d0, t):
    """Plate parallel to the arch (local x = u, y = z), front face at depth d0."""
    return vpose_t(FAC_C[0], FAC_C[1], Z_TOP, FAC_YAW, t, d0 + t / 2)


def spose(u_c, t):
    """Plate perpendicular to the arch (local x = d, back positive; y = z), centred on u = u_c."""
    x, y = plate_world(FAC_C[0], FAC_C[1], FAC_YAW, u_c, 0.0)
    return vpose_t(x, y, Z_TOP, FAC_YAW + 90.0, t, 0.0)


def flat_pose(z0):
    """Flat part in the arch frame (local x = u, y = d)."""
    return Pose((FAC_C[0], FAC_C[1], Z_TOP + z0), (0.0, 0.0, FAC_YAW))


def ftab(u, d0, t, w):
    x, y = plate_world(FAC_C[0], FAC_C[1], FAC_YAW, u, d0 + t / 2)
    return (x, y, FAC_YAW, w, t)


def arch_outline():
    return unary_union([box(-W2, 0.0, W2, SPR), Point(0.0, SPR).buffer(W2, 128).intersection(
        box(-W2 - 1, SPR, W2 + 1, SPR + W2 + 1))])


def key_slot():
    """The keyhole: the blade section (tB x 2 KEY_BW2) + 0.15 mm total clearance (snug), turned KEY_TURN deg."""
    s = box(-tB / 2 - SC / 2, -KEY_BW2 - SC / 2, tB / 2 + SC / 2, KEY_BW2 + SC / 2)
    return affinity.translate(affinity.rotate(s, -KEY_TURN, origin=(0, 0)), *LOCK)


def door_opening(c=0.15):
    return box(-DOOR_W2 - c, DOOR_Z0, DOOR_W2 + c, DOOR_Z1 + c)


def ocu_hole(c=0.15):
    return Point(OCU[0], OCU[1]).buffer(OCU[2] + c, 96)


# --------------------------------------------------------------- the key
def key_shape():
    """House key, local x from the blade tip (0) to the bow end (KEY_L), y across (blade axis at y = 0).
    Straight spine on +y, cut bitting on -y (flat-topped teeth >= 2.4 mm), shoulder stop, rounded bow with a
    house-shaped window and the ring hole."""
    b = KEY_BW2
    top = [(0.0, 1.6), (4.2, b)]
    bit = [(50.0, b)]
    depths = [1.6, 3.4, 2.2, 3.8, 1.8, 3.0]
    x = 46.0
    pts = []
    for k, dp in enumerate(depths):       # from the shoulder toward the tip
        pts += [(x, -b), (x - 2.4, -b)]   # tooth flat (peak)
        x -= 2.4
        r = 0.6 * dp
        pts += [(x - r, -b + dp), (x - r - 0.8, -b + dp)]     # ~60-deg flank to a 0.8 mm flat valley
        x -= r + 0.8
        pts += [(x - r, -b)]
        x -= r
    pts += [(5.0, -b), (0.0, -1.2)]
    blade = Polygon(top + bit + [(50.0, -b)] + pts).buffer(0)
    shoulder = box(49.0, -8.6, 53.5, 8.6)
    neck = box(52.0, -b, 60.0, b)
    bow = rrect(57.0, -17.0, KEY_L, 17.0, 11.0)
    k = smooth(unary_union([blade, shoulder, neck, bow]), 0.6)
    house = unary_union([box(63.5, -6.5, 74.5, 1.5), Polygon([(61.0, 1.5), (77.0, 1.5), (69.0, 9.0)])])
    house = house.difference(box(67.5, -6.6, 70.5, -1.5))          # a door step-in at the bottom of the window
    house = smooth(house, 0.4)
    hole = Point(KEY_L - 5.5, 0.0).buffer(2.5, 48)
    return k.difference(house).difference(hole), (KEY_L - 5.5, 0.0)


def key_frame():
    """World origin and axes of the key's local frame (x out of the door, y turned KEY_TURN from up)."""
    xl = fdir(0.0, -1.0, 0.0)
    a = math.radians(KEY_TURN)
    yl = tuple(math.cos(a) * c1 + math.sin(a) * c2 for c1, c2 in zip((0.0, 0.0, 1.0), fdir(1.0, 0.0, 0.0)))
    zl = _cross(_unit(xl), _unit(yl))
    o = fw(LOCK[0], KEY_TIP_D, LOCK[1])
    o = tuple(o[k] - zl[k] * tB / 2 for k in range(3))
    return o, xl, yl, zl


def key_world(px, py):
    o, xl, yl, zl = key_frame()
    return tuple(o[k] + xl[k] * px + yl[k] * py + zl[k] * tB / 2 for k in range(3))


# --------------------------------------------------------------- marigold toran (round 2)
def bloom(cx, cy, rot=0.0):
    """A round 8-petal marigold bloom, 6.8 mm across (petals 2.5 mm round, centre disc 4.0 mm)."""
    r_c, r_p, n = 1.8, 1.25, 8
    pet = [Point(cx + (r_c + 0.35) * math.cos(math.radians(rot + 360 * k / n)),
                 cy + (r_c + 0.35) * math.sin(math.radians(rot + 360 * k / n))).buffer(r_p, 24) for k in range(n)]
    return unary_union([Point(cx, cy).buffer(r_c + 0.2, 32)] + pet)


BLOOM_PITCH = 9.0             # 6.8 mm blooms, 2.2 mm of orange string showing between them
STRANDS = [(-20.0, 3), (-10.0, 3), (0.0, 2), (10.0, 3), (20.0, 3)]   # (u, blooms); short over the key's blade
GAR_BAR = (DOOR_Z1 + 1.2, DOOR_Z1 + 3.8)


def bloom_xy():
    """[(u, z, colour)]: colours alternate orange / yellow down each string, starting orange; each string ends in a
    bloom."""
    out = []
    for j, (u, n) in enumerate(STRANDS):
        z = GAR_BAR[0] - 3.8
        for k in range(n):
            out.append((u, z, "o" if k % 2 == 0 else "y", 22.5 * ((j + k) % 2)))
            z -= BLOOM_PITCH
    return out


def garland_orange():
    """Orange piece: the top bar (hidden behind the leaf bar), one 2.4 mm string per strand down to its last bloom,
    and the orange blooms (odd places are left for the separate yellow blooms that glue on the string)."""
    g = [box(-25.0, GAR_BAR[0], 25.0, GAR_BAR[1])]
    bl = bloom_xy()
    for u, n in STRANDS:
        zs = [z for (uu, z, c, r) in bl if uu == u]
        g.append(LineString([(u, GAR_BAR[0] + 0.5), (u, min(zs))]).buffer(1.2))
    g += [bloom(u, z, r) for (u, z, c, r) in bl if c == "o"]
    return smooth(unary_union(g), 0.25)


def garland_yellow():
    return unary_union([bloom(u, z, r) for (u, z, c, r) in bloom_xy() if c == "y"])


def mango_leaves():
    """Green piece: a 2.6 mm cord over the bars with pointed mango leaves hanging between the strings (and one at each
    end); blunt 2.2 mm tips, a slight curl."""
    g = [box(-27.0, GAR_BAR[0], 27.0, GAR_BAR[1])]
    for k, u in enumerate([-25.0, -15.0, -5.0, 5.0, 15.0, 25.0]):
        L = 10.5 + 1.0 * hash01(k, 7.1)
        curl = 0.9 * (1 if k % 2 else -1)
        top = Point(u, GAR_BAR[0] - 1.0).buffer(2.3, 24)
        mid = Point(u + 0.4 * curl, GAR_BAR[0] - 0.45 * L).buffer(2.2, 24)
        tip = Point(u + curl, GAR_BAR[0] - L).buffer(1.1, 24)
        g.append(unary_union([MultiPoint(list(top.exterior.coords) + list(mid.exterior.coords)).convex_hull,
                              MultiPoint(list(mid.exterior.coords) + list(tip.exterior.coords)).convex_hull]))
    return smooth(unary_union(g), 0.3)


def quoins(side):
    """Stone quoins up one edge of the arch (side -1 left / +1 right): alternating long and short blocks with 1 mm
    reveals cut as notches into one piece (each block >= 9 mm tall)."""
    blocks = []
    z = 3.0
    k = 0
    while z + 10.0 <= SPR - 6.0:
        w = 12.0 if k % 2 == 0 else 8.0
        blocks.append(box(-W2, z, -W2 + w, z + 10.0))
        z += 11.0
        k += 1
    spine = box(-W2, 3.0, -W2 + 4.0, z - 1.0)            # hidden behind the blocks' outer edge: holds them as one part
    g = unary_union(blocks + [spine])
    return g if side < 0 else affinity.scale(g, -1, 1, origin=(0, 0))


def add_w6(parts, name, shape, pose_of, note):
    """A walnut 6.4 part: one solid 6.4 piece, or (LAM6, fix-11 lever) two 3.2 layers glued face to face.
    pose_of(offset, t) returns the pose of a layer of thickness t whose rear/bottom face is `offset` behind/above the
    6.4 part's front/bottom face."""
    if not LAM6:
        parts.append(Part(name, WS6, shape, poses=[pose_of(0.0, tW)], note=note))
        return
    for k in range(2):
        parts.append(Part(f"{name}_{'ab'[k]}", WS3, shape, poses=[pose_of(k * t3, t3)],
                          note=note.replace("solid walnut 6.4", "solid walnut 6.4 (two 3.2 layers glued face to face)")
                          + f" Layer {k + 1} of 2."))


# --------------------------------------------------------------- build
def build():
    parts, comps = [], []
    deep, shallow = [], []
    text_geoms = {}
    arch = arch_outline()
    slot_k = key_slot()

    # arch: ONE solid-maple layer + the walnut backer (round 2: arch_back and the side returns dropped; the laminated
    # maple / walnut edge shows on the sides)
    ftabs = [(-36.0, 10.0), (36.0, 10.0)]
    fac_f = tabs_on(arch.difference(door_opening()).difference(ocu_hole()), ftabs, TAB_D)
    parts.append(Part("arch_front", MS3, fac_f, poses=[fpose(0.0, t3)],
                      note="Arch, solid maple 3.2: the round-topped doorway wall with the door and round-window "
                           "openings (the door slab and window pane sit in them, on the backer). Two deep tabs."))
    backer = tabs_on(arch.difference(slot_k), ftabs, TAB_D)
    parts.append(Part("arch_backer", WS3, backer, poses=[fpose(D_BACK, t3)],
                      note="Backer, solid walnut 3.2, glued behind the maple arch (their laminated edge shows round the "
                           "arch); the door slab and the window pane glue on it. Snug keyhole slot through it. Two deep "
                           "tabs, laminated with the arch's: a 6.4 mm tab in a 6.4 mm deep socket."))
    for u, w in ftabs:
        deep.append(tab_slot(*ftab(u, 0.0, 2 * t3, w)[:2], FAC_YAW, w, 2 * t3))
    # lock blocks behind the backer (the key's socket; they also buttress the arch): deck-only tabs (fix 11)
    lb = box(1.0, 0.0, 25.0, 62.0)
    lbt = [(7.0, 7.0), (19.0, 7.0)]

    def lbpose(d0):
        return lambda off, t: fpose(d0 + off, t)
    add_w6(parts, "lock_block_1", tabs_on(lb.difference(slot_k), lbt, TAB_S), lbpose(D_LB1),
           "Lock block 1, solid walnut 6.4, glued behind the backer: the key's socket (snug keyhole slot through "
           "it) and a buttress for the arch. Two tabs into the deck.")
    parts.append(Part("lock_block_2", WS3, tabs_on(lb, lbt, TAB_S), poses=[fpose(D_LB2, t3)],
                      note="Lock block 2, solid walnut 3.2, glued behind block 1: the key blade's end stop. Two tabs "
                           "into the deck."))
    for u, w in lbt:
        shallow.append(tab_slot(*ftab(u, D_LB1, tW + t3, w)[:2], FAC_YAW, w, tW + t3))
    # archivolt + keystone
    ring = Point(0, SPR).buffer(W2, 128).difference(Point(0, SPR).buffer(W2 - 8.0, 128)).intersection(
        box(-W2 - 1, SPR, W2 + 1, SPR + W2 + 1))
    imposts = unary_union([box(-W2, SPR - 5.0, -W2 + 10.0, SPR), box(W2 - 10.0, SPR - 5.0, W2, SPR)])
    parts.append(Part("archivolt", WS3, unary_union([ring, imposts]), poses=[fpose(-t3, t3)],
                      note="Archivolt, solid walnut 3.2: the dark band round the arch head with its two impost "
                           "blocks, glued on the maple face."))
    ks = Polygon([(-4.6, SPR + W2 - 9.0), (4.6, SPR + W2 - 9.0), (6.8, SPR + W2 + 4.0), (-6.8, SPR + W2 + 4.0)])
    parts.append(Part("keystone", MS3, ks, poses=[fpose(-2 * t3, t3)],
                      note="Keystone, solid maple 3.2, glued on the archivolt crown; stands 4 mm above the arch."))
    # round window: yellow pane (in the arch opening, on the backer) + walnut ring-and-cross muntin in front
    parts.append(Part("window_pane", YEL, Point(OCU[0], OCU[1]).buffer(OCU[2] - 0.15, 96),
                      poses=[fpose(D_SLAB, tA)],
                      note="Round-window pane, yellow cast acrylic (not engraved), glued on the backer inside the "
                           "arch's window opening: the warm glass behind the muntins."))
    mun = unary_union([Point(OCU[0], OCU[1]).buffer(OCU[2] + 3.5, 96).difference(Point(OCU[0], OCU[1]).buffer(
        OCU[2], 96)), box(-1.5, OCU[1] - OCU[2] - 0.5, 1.5, OCU[1] + OCU[2] + 0.5),
        box(-OCU[2] - 0.5, OCU[1] - 1.5, OCU[2] + 0.5, OCU[1] + 1.5)])
    parts.append(Part("window_muntin", WS3, mun, poses=[fpose(-t3, t3)],
                      note="Round-window ring and cross muntin, solid walnut 3.2 (bars 3 mm), glued on the maple face "
                           "over the opening."))
    # door: green slab + green stile-and-rail overlay (4 recessed panels, 18 mm lock rail) + walnut escutcheon
    slab = box(-DOOR_W2, DOOR_Z0, DOOR_W2, DOOR_Z1).difference(slot_k)
    parts.append(Part("door_slab", GRN, slab, poses=[fpose(D_SLAB, tA)],
                      note="Door slab, green cast acrylic 3 (not engraved), glued on the backer in the arch opening; "
                           "the panel recesses show it. Snug keyhole slot through it."))
    z = DOOR_Z0
    rails = [(z, z + 8.0), (z + 28.0, z + 46.0), (DOOR_Z1 - 7.0, DOOR_Z1)]
    pan = []
    for (a0, a1), (b0, b1) in zip(rails, rails[1:]):
        for u0, u1 in ((-DOOR_W2 + 7.0, -2.5), (2.5, DOOR_W2 - 7.0)):
            pan.append(rrect(u0, a1, u1, b0, 1.0))
    ovl = box(-DOOR_W2, DOOR_Z0, DOOR_W2, DOOR_Z1).difference(unary_union(pan)).difference(slot_k)
    parts.append(Part("door_frame", GRN, ovl, poses=[fpose(D_OVL, tA)],
                      note="Door stiles and rails, green cast acrylic 3: four recessed panels, a deep lock rail; "
                           "glued on the slab. Keyhole slot through the lock rail on the latch (right) side."))
    esc = rrect(LOCK[0] - 7.0, LOCK[1] - 9.5, LOCK[0] + 7.0, LOCK[1] + 9.5, 6.5).difference(slot_k)
    parts.append(Part("escutcheon", WS3, esc, poses=[fpose(D_ESC, t3)],
                      note="Escutcheon, solid walnut 3.2, glued on the lock rail round the keyhole (latch side)."))
    # casing (walnut 6.4) standing on the deck
    cas = box(-DOOR_W2 - CAS, 0.0, DOOR_W2 + CAS, DOOR_Z1 + CAS).difference(
        box(-DOOR_W2 - 0.2, -1.0, DOOR_W2 + 0.2, DOOR_Z1 + 0.2))
    add_w6(parts, "door_casing", cas, lambda off, t: fpose(-tW + off, t),
           "Door casing, solid walnut 6.4: the dark frame round the door, standing on the deck behind the steps; "
           "glued on the maple face.")
    # hood on two maple brackets, maple dentil fascia
    hood = rrect(-HOOD["u"], HOOD["d"], HOOD["u"], 0.0, 1.5)
    add_w6(parts, "hood", hood, lambda off, t: flat_pose(HOOD["z0"] + off),
           "Door hood, solid walnut 6.4, flat, resting on the casing head and the two brackets.")
    br = Polygon([(0.0, 62.0), (0.0, HOOD["z0"]), (-24.0, HOOD["z0"]), (-24.0, HOOD["z0"] - 5.0),
                  (-17.0, HOOD["z0"] - 8.5), (-9.0, HOOD["z0"] - 13.0), (-4.5, 72.0), (-3.6, 66.0)]).buffer(0)
    br = smooth(br.union(Point(-21.0, HOOD["z0"] - 6.0).buffer(3.4, 32)), 0.8).intersection(
        box(-30, 0, 0, HOOD["z0"]))
    for s, nm in ((-1, "l"), (1, "r")):
        parts.append(Part(f"bracket_{nm}", MS3, br, poses=[spose(s * (DOOR_W2 + CAS + 1.8 + t3 / 2), t3)],
                          note="Hood bracket (scroll corbel), solid maple 3.2, glued to the arch face under the hood."))
    den = [box(-HOOD["u"], HOOD["z0"] + 0.8, HOOD["u"], HOOD["z0"] + tW)]
    n_d = 11
    p_d = 2 * HOOD["u"] / n_d
    for k in range(n_d):
        u = -HOOD["u"] + p_d * (k + 0.5)
        den.append(box(u - 1.6, HOOD["z0"] - 3.0, u + 1.6, HOOD["z0"] + 1.0))
    parts.append(Part("hood_fascia", MS3, unary_union(den), poses=[fpose(HOOD["d"] - t3, t3)],
                      note="Hood fascia, solid maple 3.2: the pale front edge of the hood with 11 dentils hanging "
                           "below it; glued on the hood front edge."))
    # toran: orange strings + blooms, separate yellow blooms glued on the strings, green mango-leaf piece in front
    go, gy, gl = garland_orange(), garland_yellow(), mango_leaves()
    assert gy.intersection(gl).area < 1e-6, "yellow blooms and mango leaves share a layer: they must not overlap"
    parts.append(Part("garland_strings", ORG, go, poses=[fpose(-tW - tA, tA)],
                      note="Toran strings, orange cast acrylic (not engraved): the top bar, five 2.4 mm strings and the "
                           "orange marigold blooms (round, 8 petals, 6.8 mm); glued on the casing head. Ships flat in "
                           "foam."))
    parts.append(Part("garland_yellow_blooms", YEL, gy, poses=[fpose(-tW - 2 * tA, tA)],
                      note="Toran yellow blooms, yellow cast acrylic (not engraved), separate round 8-petal blooms "
                           "glued on the orange strings between the orange ones (colours alternate down each string)."))
    parts.append(Part("garland_leaves", GRN, gl, poses=[fpose(-tW - 2 * tA, tA)],
                      note="Toran mango leaves, green cast acrylic (not engraved): a cord over the bar with six pointed "
                           "mango leaves hanging between the strings; glued on the orange bar."))
    for s_, nm in ((-1, "l"), (1, "r")):
        parts.append(Part(f"quoins_{nm}", WS3, quoins(s_), poses=[fpose(-t3, t3)],
                          note=f"Quoins ({'left' if s_ < 0 else 'right'}), solid walnut 3.2: alternating long and "
                               "short stone blocks up the arch edge, one piece, glued on the maple face."))
    # wall lantern: a walnut standoff face-glued to the quoins and the lantern back, plus the arm (left of the door)
    lu = -40.5
    body = box(-7.75, 54.0, 7.75, 74.0)
    cap = Polygon([(-10.5, 74.0), (10.5, 74.0), (10.5, 76.4), (4.0, 80.5), (-4.0, 80.5), (-10.5, 76.4)])  # eave >= 2.4
    fin = unary_union([box(-1.6, 80.0, 1.6, 83.0), box(-4.0, 50.0, 4.0, 54.5), Point(0, 49.5).buffer(2.4, 24)])
    lant = smooth(unary_union([body, cap, fin]), 0.4)
    wins = unary_union([box(-5.25, 56.5, -1.25, 71.5), box(1.25, 56.5, 5.25, 71.5)])
    D_LAN = -6.4                  # lantern back face sits on the standoff
    parts.append(Part("lantern_standoff", WS3, box(lu - 5.5, 48.0, lu + 2.0, 66.0), poses=[fpose(-t3 - t3, t3)],
                      note="Lantern standoff, solid walnut 3.2, 7.5 x 18: face-glued to the quoin blocks and to the "
                           "lantern back (the lantern's load path)."))
    parts.append(Part("lantern_back", WS3, affinity.translate(lant, lu, 0), poses=[fpose(D_LAN - t3, t3)],
                      note="Lantern back, solid walnut 3.2: cap, body and finials; face-glued on the standoff."))
    parts.append(Part("lantern_glass", YEL, affinity.translate(box(-6.5, 55.0, 6.5, 73.0), lu, 0),
                      poses=[fpose(D_LAN - t3 - tA, tA)],
                      note="Lantern glass, yellow cast acrylic (not engraved), between the back and the frame."))
    parts.append(Part("lantern_frame", WS3, affinity.translate(lant.difference(wins), lu, 0),
                      poses=[fpose(D_LAN - 2 * t3 - tA, t3)],
                      note="Lantern frame, solid walnut 3.2: the cap and body with two tall windows (2.5 mm "
                           "mullion) over the yellow glass."))
    fr = D_LAN - 2 * t3 - tA      # lantern front face (-15.8)
    arm = Polygon([(-3.2, 77.0), (-3.2, 90.0), (-5.0, 90.0), (-12.5, 86.5), (fr, 83.0), (D_LAN, 83.0), (-5.0, 83.5),
                   (-5.0, 77.0)]).buffer(0)
    arm = smooth(arm, 0.5).intersection(box(-20, 83.0, -3.2, 95)).union(box(-6.2, 69.0, -3.2, 90.0))
    parts.append(Part("lantern_arm", WS3, arm, poses=[spose(lu, t3)],
                      note="Lantern arm, solid walnut 3.2, glued to the quoin and the impost; the lantern cap glues "
                           "under its end."))
    # steps (two walnut treads)
    add_w6(parts, "step_lower", rrect(-32.0, -34.0, 32.0, -tW, 1.5), lambda off, t: flat_pose(off),
           "Lower step, solid walnut 6.4, glued on the deck against the casing.")
    add_w6(parts, "step_upper", rrect(-26.0, -22.0, 26.0, -tW, 1.5), lambda off, t: flat_pose(tW + off),
           "Upper step, solid walnut 6.4, glued on the lower step: the door threshold.")
    # one potted bush (cross-slotted walnut pot, cross-slotted green bush): front-left of the steps (finish pass: fills
    # the empty front-left deck)
    pu, pd = -48.0, -42.0
    pot = Polygon([(-6.5, 0.0), (6.5, 0.0), (8.0, 12.5), (9.2, 12.5), (9.2, 16.0), (-9.2, 16.0), (-9.2, 12.5),
                   (-8.0, 12.5)])
    s_ = t3 + SC
    pot_a = tabs_on(pot.difference(box(-s_ / 2, 8.0, s_ / 2, 20.0)), [(0.0, 5.0)], TAB_S)
    pot_b = pot.difference(box(-s_ / 2, -1.0, s_ / 2, 8.0))
    bush = smooth(unary_union([Point(x, 16.0 + y).buffer(r, 32) for x, y, r in
                               [(0, 11, 8.0), (-6.5, 7, 5.5), (6.5, 7.5, 5.8), (-3.5, 16.5, 5.2), (4.0, 16.0, 5.0),
                                (0, 4.5, 6.0), (-8.0, 12.0, 3.8), (8.5, 12.5, 3.6)]]), 0.8)
    bush = bush.intersection(box(-30, 16.0, 30, 60))
    zb = bush.bounds[3]
    bush_a = bush.difference(box(-s_ / 2, (16.0 + zb) / 2, s_ / 2, zb + 1))
    bush_b = bush.difference(box(-s_ / 2, 15.0, s_ / 2, (16.0 + zb) / 2))
    px_, py_ = plate_world(FAC_C[0], FAC_C[1], FAC_YAW, pu, pd)
    parts.append(Part("pot_a", WS3, pot_a, poses=[vpose_t(px_, py_, Z_TOP, FAC_YAW, t3, 0.0)],
                      note="Plant pot, plate A, solid walnut 3.2 (slot from the top), one tab into the deck."))
    parts.append(Part("pot_b", WS3, pot_b, poses=[vpose_t(px_, py_, Z_TOP, FAC_YAW + 90.0, t3, 0.0)],
                      note="Plant pot, plate B, solid walnut 3.2 (slot from the bottom), slides down over A."))
    parts.append(Part("bush_a", GRN, bush_a, poses=[vpose_t(px_, py_, Z_TOP, FAC_YAW, tA, 0.0)],
                      note="Bush, plate A, green cast acrylic (not engraved), glued on pot A's rim."))
    parts.append(Part("bush_b", GRN, bush_b, poses=[vpose_t(px_, py_, Z_TOP, FAC_YAW + 90.0, tA, 0.0)],
                      note="Bush, plate B, green cast acrylic, slides down over A, glued on pot B's rim."))
    shallow.append(tab_slot(px_, py_, FAC_YAW, 5.0, t3))
    if STONES:
        stones = []
        for k, (u, d, w, h, a) in enumerate([(4.0, -44.0, 24.0, 12.0, 6.0), (-6.0, -59.0, 22.0, 12.0, -8.0)]):
            stones.append(affinity.rotate(rrect(u - w / 2, d - h / 2, u + w / 2, d + h / 2, 4.5), a, origin=(u, d)))
        parts.append(Part("path_stones", WS3, unary_union(stones), poses=[flat_pose(0.0)],
                          note="Two path stones, solid walnut 3.2, glued on the deck in front of the steps."))
    # the key (hero)
    ks_, hole_xy = key_shape()
    o, xl, yl, zl = key_frame()
    parts.append(Part("key", BRASS, ks_, poses=[frame_pose(o, xl, yl)],
                      note=f"THE KEY: oversized house key, solid 1/8 in brass, {KEY_L:.0f} mm, laser / waterjet cut "
                           "(SendCutSend), deburred and satin-brushed: straight spine, cut bitting, shoulder stop, "
                           "round bow with a house-shaped window and the ring hole. Its blade is epoxied "
                           f"{KEY_ENGAGE:.1f} mm deep in the snug keyhole (escutcheon, door, backer, lock block 1) and "
                           f"stops on lock block 2, turned {KEY_TURN:.0f} deg mid-turn; the bow stands "
                           f"{KEY_L - KEY_TIP_D:.1f} mm proud of the arch."))
    # key ring (bought 25 mm brass split ring: holds the tag AND the buyer's real first house key) + maple tag
    hx, hy, hz = key_world(*hole_xy)
    hor = _unit((zl[0], zl[1], 0.0))
    psi = math.degrees(math.atan2(hor[1], hor[0]))
    rc = (hx, hy, hz - RING_R + 1.5)
    comps.append(Component("key_ring", "torus", (RING_R, RING_WIRE), "brass",
                           poses=[Pose(rc, (90.0, 0.0, psi))],
                           note="Brass split ring 25 mm (bought; in EXTRAS), through the key bow's hole: carries the "
                                "tag and has room for the buyer's own real first house key (the hook)."))
    tag_yaw = psi + 90.0
    # tag width follows the house number (22 mm for 1-2 characters, up to 40 mm for 4): caps never shrunk
    tag_txt = G.text(HOUSE_NO, FONT_PLATE, TAG_CAP, 0.0, -19.0, "center", 0.0) if HOUSE_NO else None
    tw2 = max(TAG_W_MIN, (G.text_width(HOUSE_NO, FONT_PLATE, TAG_CAP) + 2 * TAG_MARGIN) if HOUSE_NO else 0.0) / 2
    assert tw2 <= TAG_W_MAX / 2 + 1e-6, f"house number '{HOUSE_NO}' too wide for a {TAG_W_MAX:.0f} mm tag"
    tag = rrect(-tw2, -26.0, tw2, 0.0, 5.0).union(Point(0, -2.0).buffer(6.5, 48)).difference(
        Point(0, -4.0).buffer(1.9, 32))
    tz = rc[2] - RING_R - RING_WIRE + 4.0 + 1.9
    a = math.radians(tag_yaw)
    off = (-math.sin(a) * (-t3 / 2), math.cos(a) * (-t3 / 2))
    parts.append(Part("key_tag", MS3, tag, engrave=tag_txt, poses=[Pose((rc[0] + off[0], rc[1] + off[1], tz),
                                                                          (90.0, 0.0, tag_yaw))],
                      note=f"Key tag, solid maple 3.2, {2 * tw2:.0f} x 32: the house number '{HOUSE_NO}' engraved dark at "
                           f"{TAG_CAP} mm caps; hangs from the split ring."))
    text_geoms["tag"] = tag_txt
    # nameplate (walnut, dark engraving: never the brightest element)
    txt = G.text(plate_text(), FONT_PLATE, PLATE_CAP, 0.0, 0.0, "center", 0.0)
    tb = txt.bounds
    assert tb[2] - tb[0] <= PLATE_TEXT_MAX, f"plate text {tb[2] - tb[0]:.1f} mm too long"
    txt = affinity.translate(txt, 0, PLATE_H / 2 - (tb[1] + tb[3]) / 2)
    parts.append(Part("nameplate", WS3, rrect(-PLATE_W / 2, 0, PLATE_W / 2, PLATE_H, 1.5), engrave=txt,
                      poses=[vpose_t(0.0, -PY, 0.0, 0.0, t3, -t3 / 2)],
                      note=f"Nameplate, solid walnut 3.2, {PLATE_W:.0f} x {PLATE_H:.0f}: '{plate_text()}' "
                           f"({PLATE_CAP} mm caps, Fraunces Medium), engraved dark. Glued on the plinth's front face, "
                           "bottom flush."))
    text_geoms["nameplate"] = txt
    # base
    plinth = rrect(-PX, -PY, PX, PY, 10.0)      # flat front 172 mm: the whole nameplate sits on it
    step = rrect(-UX, -UY, UX, UY, 8.0)
    deck = rrect(-DX, -DY, DX, DY, 6.0)
    sl = unary_union(deep + shallow)
    deck = deck.difference(sl)
    step = step.difference(unary_union(deep))
    add_w6(parts, "plinth", plinth, lambda off, t: Pose((0, 0, off)),
           "Plinth, solid walnut 6.4, 192 x 120: the floor of the two deep sockets. Felt pads underneath.")
    parts += [
        Part("plinth_step", WS3, step, poses=[Pose((0, 0, Z_UP))],
             note="Solid walnut step (3.2 mm), inset 4 mm: the two deep arch sockets go through it."),
        Part("deck", MS3, deck, poses=[Pose((0, 0, Z_DECK))],
             note="Solid maple deck (3.2 mm), inset 8 mm: tab slots for the arch and backer, the lock blocks and the "
                  "pot."),
    ]
    return parts, comps, dict(text=text_geoms, key_hole_world=(hx, hy, hz))


STONES = os.environ.get("WDW_STONES", "0") == "1"   # fix-11 lever: path stones dropped by default in round 2

# ------------------------------------------------------------------ assembly / costing
ASSEMBLY = [
    "Workshop: Door: glue the green stile-and-rail frame on the green slab, keyhole slots aligned (acrylic cement), "
    "then the walnut escutcheon round the keyhole (acrylic-safe CA).",
    "Workshop: Toran: glue the five yellow blooms on the orange strings at the gaps between the orange blooms, then "
    "the green mango-leaf piece over the orange bar (acrylic cement). Ships flat in its own foam pocket.",
    "Workshop: Lantern: glue the yellow glass on the walnut back, then the walnut frame over it, outlines even."
    + (" Walnut 6.4 parts (casing, hood, steps, lock blocks, plinth) are two 3.2 layers: glue each pair face to "
       "face, edges even (wood glue, clamp 20 min)." if LAM6 else ""),
    "Customer (about 30 min in all for steps 4-10): Glue the walnut step on the plinth (4 mm reveal), then the maple "
    "deck on the step (8 mm reveal), slots over sockets; clamp 20 min.",
    "Customer: Arch: glue the walnut backer behind the maple arch, tabs and edges even (wood glue, clamp 20 min). "
    "Glue the door unit and the yellow window pane on the backer inside the openings. Push the laminated tabs into "
    "the two deep sockets (a drop of glue in each). Glue lock block 1 then lock block 2 behind the backer, tabs into "
    "the deck, keyhole slots aligned (scrape any char off the slot walls first).",
    "Customer: Glue the walnut archivolt round the arch head, the maple keystone on its crown, the walnut window "
    "muntin over the round window and the two walnut quoin pieces up the arch edges.",
    "Customer: Glue the walnut casing round the door (standing on the deck), the two maple brackets under where the "
    "hood goes, then the walnut hood on the casing head and brackets, and the maple fascia on the hood's front edge.",
    "Customer: Glue the toran on the casing head under the hood. Lantern: glue the walnut standoff on the left quoins, "
    "the lantern back on the standoff, then the arm to the quoin and impost over the lantern cap.",
    "Customer: Glue the lower then the upper walnut step on the deck against the casing. Pot: B down over A, A's tab "
    "into the deck; bush B down over bush A, glued on the pot rims.",
    "Customer: Key: put the 25 mm split ring through the key's ring hole and the maple tag (room on the ring for your "
    "own first house key). Mix the epoxy, coat the blade, push it into the keyhole, turned 30 deg as the slot is cut, "
    "until it stops on lock block 2; leave 24 h. Glue the walnut nameplate on the plinth front, bottom flush (wood "
    "glue; tape 20 min).",
]

EXTRAS_COST = 7.9
EXTRAS = (EXTRAS_COST, "Brass split ring 25 mm (~$0.40), wood glue + acrylic-safe CA + acrylic cement + 2-part epoxy "
                       "sachet (~$1.30), 4 felt pads (~$0.40), 260 x 180 x 200 box + die-cut foam with pockets for "
                       "the arch, key, lantern and the flat toran (~$5.50), care card (~$0.30) (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def personalize(fields, outdir=None):
    """personalize.py hook (PERSONALIZATION.md): the walnut nameplate ('FAMILY . EST. YEAR', 9.5 mm caps, never
    shrunk) and the maple key tag (house number, 10 mm caps, tag widened to fit, never shrunk). Runs build() with the
    order's values and puts the module defaults back, so run_kits output is unchanged. Too-long text makes build()
    raise, which personalize.py turns into a NEEDS_REVIEW row (typed names are never rejected outright).
    Returns the two parts; writes no files itself."""
    global FAMILY, EST_YEAR, HOUSE_NO
    keep = (FAMILY, EST_YEAR, HOUSE_NO)
    FAMILY = (fields.get("family_name") or "").strip().upper()
    EST_YEAR = (fields.get("est_year") or "").strip()
    HOUSE_NO = (fields.get("house_no") or "").strip().upper()
    try:
        parts, _, info = build()
    finally:
        FAMILY, EST_YEAR, HOUSE_NO = keep
    plate = [p for p in parts if p.name == "nameplate"]
    tag = [p for p in parts if p.name == "key_tag"]
    if len(plate) != 1 or len(tag) != 1:
        raise ValueError("nameplate or key tag not built")
    pl, tg = plate[0], tag[0]
    eb = pl.engrave.bounds
    margins = (eb[0] - pl.shape.bounds[0], pl.shape.bounds[2] - eb[2])
    ok = (pl.engrave.within(pl.shape.buffer(-1.0)) and min(margins) >= (PLATE_W - PLATE_TEXT_MAX) / 2 - 1e-6
          and (tg.engrave is None or tg.engrave.within(tg.shape.buffer(-1.5))))
    return dict(parts=[pl, tg], caps={"family_name": PLATE_CAP, "est_year": PLATE_CAP, "house_no": TAG_CAP},
                checks={"layout": bool(ok)},
                info=dict(plate_end_margins_mm=[round(m, 1) for m in margins],
                          tag_w_mm=round(tg.shape.bounds[2] - tg.shape.bounds[0], 1)))


@product
def welcome_doorway():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * p.qty for p in parts)
    summary = ("Welcome Doorway: about 192 x 123 mm and 155 mm tall. A free-standing arched front doorway in maple "
               "and walnut (archivolt, keystone, quoins, round window, green four-panel door, walnut hood on scroll "
               "brackets, two walnut steps, a wall lantern and a potted bush) with an oversized solid-brass house key "
               "turning in the lock, standing nearly 3 in proud, a maple key tag with the house number on a 25 mm "
               "brass ring with room for your own first key (your house key is not included), and a toran of orange and yellow marigold blooms with "
               "mango leaves across the door head. Stepped solid walnut and maple base with a walnut nameplate "
               "(family name, EST. year).")
    return Product(
        SLUG, "Welcome Doorway", PRICE, "home", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["1 x brass split ring 25 mm (the key ring; holds the tag and the buyer's own key: KEY NOT INCLUDED)",
                  "Wood glue + acrylic-safe CA + acrylic cement + 2-part epoxy; 4 felt pads",
                  "Box with die-cut foam pockets for the arch, the key, the lantern and the flat toran"],
        assembly=ASSEMBLY,
        sample_text=plate_text(),
        personalization="Family name and the year (EST.) on the walnut nameplate; the house number on the key tag. "
                        "See personalization.json.",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces. Vendor split: solid walnut and solid maple Ponoko "
                      "(matches the personalize.py router; Pololu stocks no maple), wood rates ESTIMATE, QUOTE "
                      "PENDING rule 42; coloured acrylic Ponoko (green, orange, yellow stock colours), the brass key SendCutSend "
                      "(ESTIMATE, QUOTE PENDING rule 42). Price from welcome_doorway_cost.py.")


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(len(G.polys(p.shape)) * p.qty for p in parts), "pieces")
    for p in parts:
        print(f"  {p.name:22} {p.material:18} pieces {len(G.polys(p.shape))}  bbox "
              f"{p.shape.bounds[2] - p.shape.bounds[0]:6.1f} x {p.shape.bounds[3] - p.shape.bounds[1]:6.1f}")
