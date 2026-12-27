"""Advanced flat-pack kit: slot-together walnut tabletop Christmas tree.

Concept: 09_Ideabook/concepts/round8/68-slot-tree.png (round8/PROMPT.md concept #68).

The tree
--------
Two walnut 6.4 mm tree profiles cross-lap at 90 degrees (same idea as kit_chess_king.py):
profile A (front, faces the viewer) is slotted from the TOP down to MEET and stops a little
below the apex (its two upper prongs would get too thin); profile B (side) is slotted from
the BOTTOM up to MEET and carries the full height plus a tenon on the apex. The gold mirror
acrylic star faces the front and cross-laps onto that tenon (star slot from below, tenon slot
from above), so it lifts off for storage.

Both profiles end in a 24 mm tenon at the bottom that drops into a cross socket in the
3-layer walnut base. The trunk plate (maple, engraved "OUR FIRST CHRISTMAS / 2026") stands in
two slots in the base in front of the trunk: lift it out to swap or store it.

Ornaments (swappable, one per year)
-----------------------------------
6 brass pins go through the profiles (4 through A, 2 through B) and stick out 9.5 mm on both
faces, so there are 12 hanging spots. Each ornament is 3 layers: a coloured acrylic back disc
with a hanging bail (hole 4.4 mm over the 3.175 mm pin), a maple front ring engraved with the
year in its wide lower band, and a motif glued on the back disc inside the ring. The kit ships
with 6 ornaments; `slot-tree-ornament` is the yearly add-on (one ornament, any motif, any year).
Motifs are drawn as own geometry (no font glyphs).

World: x right, -Y faces the camera, z up, table at z = 0. Profile coordinates: x across,
y = height above the base top.
"""
import math

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import geom as G
import model
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# ------------------------------------------------------------------ materials
# Same definition as kit_darts_trophy.py (setdefault: identical whichever wins).
model.MATERIALS.setdefault("acrylic_red_3", dict(
    t=3.0, label='Cast acrylic, red 3 mm (1/8"), e.g. ACRYLITE / Chemcast red 2283-type',
    render="burgundy_photo", laser=True))
model.MATERIALS.setdefault("acrylic_xmas_green_3", dict(
    t=3.0, label='Cast acrylic, dark green 3 mm (1/8"), opaque (e.g. ACRYLITE green 2108-type)',
    render="forest_photo", laser=True))

# ------------------------------------------------------------------ parameters
PLATE_TEXT = "OUR FIRST CHRISTMAS 2026"     # exact text from round8/PROMPT.md #68
ORNAMENT_YEAR = "2026"                       # engraved on every starter ornament ring
ADDON_YEAR = "2027"                          # sample year for the add-on ornament SKU

W6, M3, GOLD = "walnut_6", "maple_3", "acrylic_gold_3"
RED, GREEN = "acrylic_red_3", "acrylic_xmas_green_3"
tW6, tM3, tA = T(W6), T(M3), T(GOLD)
SLOT6 = tW6 + SLOT_CLEARANCE                 # 6.55 cross-lap / socket slot
SLOT_A = tA + SLOT_CLEARANCE                 # 3.15 tenon slot for the star
SLOT_M3 = tM3 + SLOT_CLEARANCE               # 3.35 plate slot

# ------------------------------------------------------------------ base
BASE_W, BASE_D, BASE_R = 170.0, 100.0, 6.0
Z_BASE_TOP = 3 * tW6                         # 19.2
TENON_W, TENON_L = 24.0, 2 * tW6 - 0.6       # into the two socket layers, 0.6 mm clear of the floor
TRUNK_W, TRUNK_H = 32.0, 46.0                # exposed trunk, base top -> bottom tier

# ------------------------------------------------------------------ tree profile (right half)
L0 = TRUNK_H
TIERS = [  # (tip x, tip h) -> (notch x, notch h): tiers step in toward the apex
    ((100.0, L0), (50.0, L0 + 74)),
    ((82.0, L0 + 68), (38.0, L0 + 138)),
    ((64.0, L0 + 132), (26.0, L0 + 196)),
    ((46.0, L0 + 190), (0.0, L0 + 260)),
]
B_SCALE = 0.65                               # side profile is narrower so the front reads as one tree
APEX = L0 + 260                              # 306 above the base top
MEET = 160.0                                 # cross-lap height
A_TOP = APEX - 16.0                          # profile A stops here (prongs >= 6.6 mm)
B_SHOULDER = APEX - 19.0                     # profile B -> star tenon
STAR_S0 = A_TOP + 2.0                        # star stem bottom (2 mm above A_TOP)
STAR_SLOT = 10.0                             # star slot depth from below
TENON_TOP = STAR_S0 + 22.0                   # B tenon top (its slot runs down to S0+10)
STAR_TENON_W = 12.0
STAR_CY, STAR_R, STAR_RI = 32.0, 40.0, 16.0  # star centre above S0, outer / inner radius
STEM_W = 18.0

# ------------------------------------------------------------------ ornaments
PIN_D, PIN_HOLE, PIN_L = 3.175, 3.05, 25.4   # 1/8 in brass pin, press fit in the profile
ORN_R, ORN_DROP = 28.0, 34.0                 # disc radius, pin -> disc centre
INNER_R, INNER_UP = 21.0, 3.0                # ring opening (offset up: wide lower band for the year)
BAIL_W, BAIL_HOLE = 12.0, 2.2
PINS_A = [(-56.0, L0 + 96), (56.0, L0 + 96), (-38.0, L0 + 164), (38.0, L0 + 164)]   # (x, h), pin along Y
PINS_B = [(-42.0, L0 + 86), (42.0, L0 + 86)]                                       # (y, h), pin along X


def _round(g, r=1.5):
    g = g.buffer(-r, join_style="round").buffer(r, join_style="round")      # round convex tips
    return g.buffer(r, join_style="round").buffer(-r, join_style="round")   # ease the notches


def tree_body(sx=1.0):
    """Tree outline, trunk + tenon included; sx scales the branch width. y = height above base top."""
    right = [(TENON_W / 2, -TENON_L), (TENON_W / 2, 0.0), (TRUNK_W / 2, 0.0)]
    right.append((TRUNK_W / 2, L0))
    for tip, notch in TIERS:
        right += [(tip[0] * sx, tip[1]), (notch[0] * sx, notch[1])]
    right[-1] = (0.0, APEX)
    left = [(-x, y) for x, y in reversed(right[:-1])]
    poly = Polygon(right + left).buffer(0)
    # keep the tenon/trunk corners sharp: round only the tree part
    crown = _round(poly.intersection(box(-200, L0 - 1, 200, 400)))
    stem = poly.intersection(box(-TRUNK_W / 2, -50, TRUNK_W / 2, L0 + 3))
    return unary_union([crown, stem])


def pin_holes(pins):
    return unary_union([G.circle(x, h, PIN_HOLE / 2, 24) for x, h in pins])


def profile_a():
    body = tree_body().intersection(box(-200, -50, 200, A_TOP))
    slot = G.rect(SLOT6, A_TOP - MEET + 1, -SLOT6 / 2, MEET)
    return body.difference(slot).difference(pin_holes(PINS_A))


def profile_b():
    body = tree_body(B_SCALE).intersection(box(-200, -50, 200, B_SHOULDER))
    tenon = G.rect(STAR_TENON_W, TENON_TOP - (B_SHOULDER - 4), -STAR_TENON_W / 2, B_SHOULDER - 4).difference(
        G.rect(SLOT_A, TENON_TOP - (STAR_S0 + STAR_SLOT) + 1, -SLOT_A / 2, STAR_S0 + STAR_SLOT))
    b = body.union(tenon)
    slot = G.rect(SLOT6, MEET + TENON_L + 1, -SLOT6 / 2, -TENON_L - 1)
    return b.difference(slot).difference(pin_holes(PINS_B))


def star_shape():
    """Gold star with a stem; local y = 0 at the stem bottom (world STAR_S0 above base top)."""
    s = G.star(0, STAR_CY, STAR_R, STAR_RI)
    s = s.buffer(-1.0, join_style="round").buffer(1.0, join_style="round")
    stem = G.rect(STEM_W, STAR_CY, -STEM_W / 2, 0)
    g = unary_union([s, stem])
    return g.difference(G.rect(SLOT6, STAR_SLOT + 1, -SLOT6 / 2, -1))


# ------------------------------------------------------------------ base parts
def socket():
    w = TENON_W + SLOT_CLEARANCE
    return unary_union([G.rect(w, SLOT6, -w / 2, -SLOT6 / 2), G.rect(SLOT6, w, -SLOT6 / 2, -w / 2)])


PLATE_W, PLATE_H, PLATE_TAB_W, PLATE_TAB_X = 130.0, 40.0, 20.0, 40.0
PLATE_Y_BACK = -42.0          # plate back face (y): near the base front edge (-50), clear of B


def plate_slots():
    w = PLATE_TAB_W + SLOT_CLEARANCE
    return unary_union([G.rect(w, SLOT_M3, s * PLATE_TAB_X - w / 2, PLATE_Y_BACK - tM3 - SLOT_CLEARANCE / 2)
                        for s in (-1, 1)])


def plate_lines(text):
    head, _, tail = text.rpartition(" ")
    if tail.isdigit() and head:
        return [head, tail]
    return [text]


def plate_part(text):
    tl = TENON_L
    shape = unary_union([G.rrect(PLATE_W, PLATE_H, 2.0, 0, tl)] +
                        [G.rect(PLATE_TAB_W, tl + 0.5, PLATE_W / 2 + s * PLATE_TAB_X - PLATE_TAB_W / 2, 0)
                         for s in (-1, 1)])
    ls = plate_lines(text)
    cx = PLATE_W / 2
    if len(ls) == 2:
        eng = unary_union([G.text(ls[0], "serif", 6.6, cx, tl + 22.5, "center", 0.3, PLATE_W - 16),
                           G.text(ls[1], "serif", 6.6, cx, tl + 9.0, "center", 0.6)])
    else:
        eng = G.text(ls[0], "serif", 6.0, cx, tl + 17.0, "center", 0.3, PLATE_W - 16)
    eng = unary_union([eng, G.border_line(PLATE_W, PLATE_H, 3.5, 0.6, 0, tl, 1.0)])
    return Part("trunk_plate", M3, shape, engrave=eng,
                poses=[upright(-PLATE_W / 2, PLATE_Y_BACK, Z_BASE_TOP - tl)],
                note="Engraved on its top (front) face. Stands in the two slots in front of the trunk; "
                     "lift out to swap. No glue.")


def base_parts():
    outer = G.rrect(BASE_W, BASE_D, BASE_R, -BASE_W / 2, -BASE_D / 2)
    holed = outer.difference(socket()).difference(plate_slots())
    return [
        Part("base_floor", W6, outer, poses=[flat(0, 0, 0)],
             note="Solid bottom layer. Felt pads underneath."),
        Part("base_socket_layer", W6, holed, poses=[flat(0, 0, tW6), flat(0, 0, 2 * tW6)],
             note="Two identical layers with the cross socket and plate slots. Glue on the floor, edges flush."),
    ]


# ------------------------------------------------------------------ ornaments
def _snowflake(r=16.0):
    arms = []
    for k in range(6):
        a = 90 + 60 * k
        arm = [G.rect(2.4, r - 1.2, -1.2, 0), G.circle(0, r - 1.2, 1.2, 16)]
        for t, l in ((0.42, 6.5), (0.68, 4.4)):
            for s in (-1, 1):
                br = unary_union([G.rect(2.2, l - 1.1, -1.1, 0), G.circle(0, l - 1.1, 1.1, 16)])
                br = affinity.rotate(br, s * 45, origin=(0, 0))
                arm.append(affinity.translate(br, 0, r * t))
        arm = unary_union(arm)
        arms.append(affinity.rotate(arm, a - 90, origin=(0, 0)))
    hexa = Polygon([(4.2 * math.cos(math.radians(30 + 60 * i)), 4.2 * math.sin(math.radians(30 + 60 * i)))
                    for i in range(6)])
    g = unary_union(arms + [hexa]).buffer(0.25, join_style="round").buffer(-0.25, join_style="round")
    return g


def _tree():
    tiers = [Polygon([(-15, -9), (15, -9), (0, 3)]), Polygon([(-12, -1), (12, -1), (0, 10)]),
             Polygon([(-9, 6), (9, 6), (0, 17)])]
    trunk = G.rect(5, 6, -2.5, -14)
    return _round(unary_union(tiers + [trunk]), 0.6)


def _star():
    return G.star(0, -1, 17.5, 7.2).buffer(-0.6, join_style="round").buffer(0.6, join_style="round")


def _bell():
    pts = []
    for i in range(41):                      # bell flank: y from 11 (shoulder) down to -9 (lip)
        t = i / 40
        y = 11 - 20 * t
        x = 5.5 + 4.0 * math.sin(t * math.pi / 2) ** 1.5 + 4.5 * t ** 4
        pts.append((x, y))
    right = pts + [(15.5, -11.5)]
    body = Polygon([(0, 14.5)] + right + [(-x, y) for x, y in reversed(right)]).buffer(0)
    dome = G.circle(0, 10.5, 5.6, 32)
    clapper = G.circle(0, -12.5, 3.2, 24)
    loop = G.ring(G.circle(0, 16.5, 3.4, 24), G.circle(0, 16.5, 1.4, 16))
    bell = unary_union([body, dome, clapper, loop])
    return bell.buffer(0.4, join_style="round").buffer(-0.4, join_style="round")


def _mountain():
    m = Polygon([(-18, -10), (-8, 7), (-3, 1), (5, 14), (18, -10)])
    m = _round(m, 0.8)
    return m.intersection(G.circle(0, 0, 18.5, 64))


MOTIFS = {"snowflake": _snowflake, "tree": _tree, "star": _star, "bell": _bell, "mountain": _mountain}

# starter set: (motif, back material, motif material)
STARTER = [
    ("tree", M3, GREEN),
    ("bell", RED, GOLD),
    ("star", GREEN, GOLD),
    ("snowflake", RED, M3),
    ("mountain", GREEN, M3),
    ("snowflake", GREEN, M3),
]
# where each starter ornament hangs in the render: (profile, pin index, side) side -1 = front / left
HANG = [("A", 0, -1), ("A", 1, -1), ("A", 2, -1), ("A", 3, -1), ("B", 0, -1), ("B", 1, -1)]

MAT_TAG = {RED: "red", GREEN: "green", M3: "maple", GOLD: "gold"}


def back_shape():
    disc = G.circle(0, -ORN_DROP, ORN_R, 96)
    bail = unary_union([G.rect(BAIL_W, ORN_DROP - ORN_R + 4, -BAIL_W / 2, -ORN_DROP + ORN_R - 4),
                        G.circle(0, 0, BAIL_W / 2, 32)])
    return unary_union([disc, bail]).difference(G.circle(0, 0, BAIL_HOLE, 24))


def ring_shape(year):
    cy = -ORN_DROP
    ring = G.circle(0, cy, ORN_R, 96).difference(G.circle(0, cy + INNER_UP, INNER_R, 96))
    eng = G.text(year, "serif", 4.6, 0, cy - 25.4, "center", 0.4)
    return ring, eng


def motif_shape(name):
    return affinity.translate(MOTIFS[name](), 0, -ORN_DROP + INNER_UP)


def ornament_poses(where):
    """Poses for the 3 layers (back, ring, motif) of an ornament hung at `where`."""
    prof, i, side = where
    if prof == "A":
        x, h = PINS_A[i]
        z = Z_BASE_TOP + h
        face = side * tW6 / 2                       # -3.2 = front face
        return [upright(x, face, z), upright(x, face - tA, z), upright(x, face - tA, z)]
    y, h = PINS_B[i]
    z = Z_BASE_TOP + h
    face = side * tW6 / 2                            # -3.2 = left (-X) face
    # local x -> world -y, local thickness -> world -x
    return [Pose((face, y, z), (90, 0, -90)), Pose((face - tA, y, z), (90, 0, -90)),
            Pose((face - tA, y, z), (90, 0, -90))]


def ornament_parts(designs, year, hang=None, prefix="ornament"):
    """Parts for a set of ornaments. Identical shapes in the same material share one Part."""
    groups = {}
    ring, ring_eng = ring_shape(year)
    order = []

    def add(key, mat, shape, eng, pose, note):
        if key not in groups:
            groups[key] = Part(key, mat, shape, engrave=eng, poses=[], note=note)
            order.append(key)
        groups[key].poses.append(pose)

    for k, (motif, back_mat, motif_mat) in enumerate(designs):
        poses = ornament_poses(hang[k]) if hang else [Pose((k * 70.0, -10, 40), (90, 0, 0))] * 3
        add(f"{prefix}_back_{MAT_TAG[back_mat]}", back_mat, back_shape(), None, poses[0],
            "Ornament back disc with the hanging bail; the hole slips over a brass pin.")
        add(f"{prefix}_ring", M3, ring, ring_eng, poses[1],
            f"Front ring, year engraved on its top face in the wide lower band. Glue on the back disc, "
            f"edges flush, bail up.")
        add(f"{prefix}_motif_{motif}_{MAT_TAG[motif_mat]}", motif_mat, motif_shape(motif), None, poses[2],
            "Motif; glue on the back disc inside the ring opening.")
    return [groups[k] for k in order]


def pins():
    comps = []
    for x, h in PINS_A:
        comps.append(Component("brass_pin_A", "cyl", (PIN_D / 2, PIN_L), "brass",
                               [Pose((x, PIN_L / 2, Z_BASE_TOP + h), (90, 0, 0))]))
    for y, h in PINS_B:
        comps.append(Component("brass_pin_B", "cyl", (PIN_D / 2, PIN_L), "brass",
                               [Pose((-PIN_L / 2, y, Z_BASE_TOP + h), (0, 90, 0))]))
    return comps


# ------------------------------------------------------------------ fulfilment
def touch_points(slug, sheets, per_order):
    return f"""

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave all parts ({sheets}) | Fabricator (Pololu) | Send the `.svg` files. Laser edges are the finish: no sanding, stain or paint by anyone. Engraving is on the top face only (trunk plate and ornament rings); nothing is flipped. Peel the acrylic masking before packing or leave it on for the customer (say which on the QR card). |
| Pack sheets + glue bag + QR assembly card | Fabricator | Ornament parts and pins go in a small zip bag so they are not lost. |
| Hardware: 1/8 in x 1 in brass pins, felt pads, a small tube of wood/acrylic-safe glue | Hardware supplier, drop-ship to the fabricator | Standard catalog items (see Hardware). Cut-to-length brass rod is the fallback if pre-cut pins are not stocked; that adds a cutting step, so buy pre-cut pins. |
| Personalised text | Andrew -> fabricator | {per_order} Only per-order touch; remove it with an order form that writes the text and runs the generator. |
| Pressing in the pins, gluing the base and the ornament layers | Customer | About 30 min. The tree, star and trunk plate are dry-fit (no glue) so the tree packs flat again after Christmas. |
| First article / test cut | Andrew (once) | Check the 6.55 mm cross-lap and base socket on the real walnut ply, the 3.05 mm pin press-fit (adjust the hole for the vendor's kerf), the 3.15 mm star/tenon cross-lap in gold acrylic, and that the plate tabs slide in and out easily. Afterwards no hands-on step remains. |
"""


# ------------------------------------------------------------------ products
@product
def slot_tree(text=PLATE_TEXT, year=ORNAMENT_YEAR):
    a = Part("tree_profile_A", W6, profile_a(), poses=[upright(0, tW6 / 2, Z_BASE_TOP)],
             note="Front profile. Slot from the TOP; slide it down over profile B. Press 4 brass pins through.")
    b = Part("tree_profile_B", W6, profile_b(), poses=[Pose((-tW6 / 2, 0, Z_BASE_TOP), (90, 0, 90))],
             note="Side profile. Slot from the BOTTOM; it carries the star tenon. Press 4 brass pins through.")
    star = Part("star", GOLD, star_shape(), poses=[upright(0, tA / 2, Z_BASE_TOP + STAR_S0)],
                note="Gold mirror star. Its bottom slot drops over the tenon on top of profile B; faces the front.")
    orns = ornament_parts(STARTER, year, HANG)
    parts = [a, b, star] + base_parts() + [plate_part(text)] + orns
    comps = pins()
    pieces = sum(p.qty for p in parts)
    total_h = Z_BASE_TOP + STAR_S0 + STAR_CY + STAR_R
    summary = (f"Slot-together tabletop Christmas tree, {2 * TIERS[0][0][0]:.0f} mm wide x {total_h:.0f} mm "
               f"tall on a {BASE_W:.0f} x {BASE_D:.0f} mm base. Two cross-lapped walnut tree profiles in a "
               f"3-layer walnut base, a gold mirror acrylic star on top, a removable maple trunk plate engraved "
               f"\"{' / '.join(plate_lines(text))}\" and {len(STARTER)} layered ornaments (coloured acrylic back, "
               f"maple ring engraved {year}, maple / gold / green motif) hanging on 6 brass pins (12 hanging "
               f"spots, room for an add-on ornament every year). {len(parts)} distinct parts, {pieces} pieces.")
    sheets = ("walnut ply 6.4 mm x 2, maple ply 3.2 mm x 1 part-sheet, red / green / gold mirror acrylic 3 mm "
              "part-sheets")
    return Product(
        "slot-tree", "Slot-Together Christmas Tree (Our First Christmas)", 89, "seasonal", summary, parts,
        components=comps, camera="front_3q", priority=1,
        hardware=[
            "6 x brass dowel pin / cut brass rod, 1/8 in (3.175 mm) dia x 1 in (25.4 mm) long - ornament pegs",
            "4 x 10 mm self-adhesive felt pads under the base",
            "Glue: 10 ml wood glue for the base layers; 5 ml clear contact adhesive / CA gel for the ornament "
            "layers (acrylic to wood)",
        ],
        assembly=[
            "Base: glue the two base_socket_layer pieces on top of base_floor, edges flush, so the cross "
            "sockets and the two plate slots line up. Weight it flat for 30 min. Stick the felt pads underneath.",
            "Pins: press a brass pin through each of the 6 small holes in the two tree profiles (4 in A, 2 in B) "
            "until the same length sticks out on both faces (about 9.5 mm). Tap gently with a block if tight.",
            "Stand profile B (slot at the BOTTOM, tenon on top) upright. Slide profile A (slot at the TOP) down "
            "over it so the slots interlock and the bottoms are flush. No glue.",
            "Lower the tree into the cross socket in the base until the trunk shoulders sit on the base.",
            "Push the trunk plate's two tabs into the slots in front of the trunk, engraved side to the front.",
            "Drop the gold star onto the tenon at the top of the tree, star facing the front (its slot "
            "straddles the tenon). Peel the protective film first.",
            "Ornaments (each is 3 layers): glue the maple ring on the coloured back disc, bail up and edges flush; "
            "glue the motif in the middle of the ring opening. Let it set 10 min.",
            "Hang each ornament by its bail on any brass pin, front or back face. Add a new ornament each year; "
            "the tree comes apart and packs flat for storage.",
        ],
        sample_text=f"Plate: {text} | ornaments: {year}",
        personalization="Trunk plate: up to ~22 characters per line, 2 lines (a year at the end goes on line 2). "
                        "Ornament rings: year (4 digits). Add-on ornaments: year + motif.",
        process_notes=(
            "Price $89 is a guess at retail for a ~14 in premium seasonal kit with 6 ornaments; it needs a "
            "costing pass in costing.py / cost_model.xlsx. Add-on ornament (`slot-tree-ornament`) guessed at "
            "$14.\n\n"
            "Every part fits the 305 x 508 mm sheet. Largest: tree_profile_B 130 x 326 mm and tree_profile_A "
            "200 x 302 mm. Walnut sheet 1: profile A + the 3 base layers (170 x 100); walnut sheet 2: profile B "
            "(the rest of sheet 2 is free for a second tree or other kits). "
            "Maple 3.2: plate + 6 rings + 3 maple motifs + 1 maple back (about 200 x 200 mm). Acrylic: red "
            "(2 backs), green (3 backs + tree motif), gold mirror (star 80 x 95 mm + 2 motifs) are small "
            "part-sheets or offcuts.\n\n"
            "Construction: cross-lap like kit_chess_king.py. Profile A is slotted from the top and stops at "
            f"{A_TOP:.0f} mm (its prongs stay >= 6.7 mm wide); B is slotted from the bottom and carries the "
            "apex tenon. The star cross-laps onto that tenon (6.55 mm slot in the star, 3.15 mm slot in the "
            "tenon) so it faces the front and lifts off. The tree, star and plate are dry-fit, so the customer "
            "can take it apart after the season.\n\n"
            "Ornaments are the yearly add-on: identical bail/hole geometry, so any motif hangs on any of the "
            "12 pin spots. Motifs are own geometry (snowflake, tree, star, bell, mountain); add more in MOTIFS. "
            "Engraving is on the top face only (plate and rings). Font: geom.py 'serif'.\n\n"
            "Differences from the concept: the base is a low 3-layer walnut plinth with the plate standing in "
            "front of the trunk (the concept shows a taller light-wood box with the plate on its face); the "
            "ornaments are a starter set of 6 with 5 motifs (no reindeer: a reindeer at 40 mm would need "
            "sub-2 mm legs and antlers); the profile faces are plain walnut ply. Test cut first (see touch "
            "points)."
            + touch_points("slot-tree", sheets,
                           "Edit PLATE_TEXT / ORNAMENT_YEAR at the top of `kit_slot_tree.py`, run "
                           "`python run_kits.py slot-tree`, send the changed SVGs (trunk_plate, ornament_ring).")),
    )


@product
def slot_tree_ornament(motif="snowflake", back=RED, motif_mat=M3, year=ADDON_YEAR):
    """Yearly add-on: one 3-layer ornament that hangs on any pin of the slot tree."""
    parts = ornament_parts([(motif, back, motif_mat)], year, None, prefix="ornament")
    for p in parts:
        z = ORN_DROP + ORN_R                     # disc bottom on the table
        p.poses = [upright(0, 0, z)]
        if p.name.startswith("ornament_ring") or "motif" in p.name:
            p.poses = [upright(0, -tA, z)]
    summary = (f"Add-on ornament for the Slot-Together Christmas Tree: {2 * ORN_R:.0f} mm, 3 layers "
               f"({MAT_TAG[back]} acrylic back with hanging bail, maple ring engraved {year}, {MAT_TAG[motif_mat]} "
               f"{motif} motif). Hangs on any brass pin of the tree. {len(parts)} parts.")
    return Product(
        "slot-tree-ornament", f"Slot Tree Add-on Ornament ({year})", 14, "seasonal", summary, parts,
        camera="front_3q", priority=1,
        hardware=["2 ml clear contact adhesive / CA gel (acrylic to wood)"],
        assembly=["Glue the maple ring on the back disc, bail up and edges flush.",
                  "Glue the motif in the middle of the ring opening; let it set 10 min.",
                  "Hang it by the bail on any brass pin of your tree."],
        sample_text=year,
        personalization="Year on the ring (4 digits); motif: " + " / ".join(MOTIFS) +
                        "; back colour: red / green / maple.",
        process_notes=("Price $14 is a guess. Built from the same `ornament_parts()` as the tree, so it always "
                       "fits; call slot_tree_ornament(motif=..., back=..., motif_mat=..., year=...)."
                       + touch_points("slot-tree-ornament", "3 small parts: acrylic + maple 3 mm offcuts",
                                      "Set ADDON_YEAR / motif in `kit_slot_tree.py`, run "
                                      "`python run_kits.py slot-tree slot-tree-ornament`, send the 3 SVGs.")),
    )
