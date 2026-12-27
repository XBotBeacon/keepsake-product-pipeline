"""Advanced flat-pack kit: baby milestone growth tree (nursery wall plaque). REBUILD 2026-10-29.

Concept: 09_Ideabook/concepts/round7/57-baby-tree.png (round7/PROMPT.md concept 57):
"A wall plaque with a layered tree whose branches hold 12 small slot-in maple "month" leaves
(engraved 1-12; 4 filled, the rest blank), and a name banner "BABY NOAH". It hangs on a nursery wall."

Audit #59 (AUDIT_2.md, scored 2/5): the old model was a straight post with ladder branches (a fir /
fishbone) and the leaves dangled off it. The rebuild uses traced line art (Codex drawings, traced
with trace_art.py) so it reads as the concept's full storybook oak:

  art/baby-growth-tree/tree.png  the walnut tree: root flare, split trunk, S-curved branches, a
                                 rounded egg-shaped crown with ~60 small leaves. The white detail
                                 lines in the drawing (leaf veins, bark grooves, the trunk split)
                                 become ENGRAVING, not cuts; only the outline and one opening are cut.
  art/baby-growth-tree/leaf.png  the plump serrated month-leaf outline.

Layers, wall side first (front view: x right, z up, mm; world -Y toward the viewer):
  backer   birch 3, hidden: a splice spine behind the trunk seam + two hanger plates (keyholes).
  board    walnut 3.2, the whole tree in two halves (seam down the trunk centre, like the concept's
           split trunk). Engraved bark + veins. Hidden leaf pads behind every month leaf.
  front    12 birch month leaves on brass screws, and the birch name banner across the roots.

RECURRING ADD-ON: python kit_baby_growth_tree.py leaf 5 "FIRST TOOTH" "JUL 2"
New banner:       python kit_baby_growth_tree.py banner "BABY EMMA"
"""
import math
import os
import sys

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T
from model import Component, Part, Pose, Product
from products import product
from trace_art import art

SLUG = "baby-growth-tree"

# ------------------------------------------------------------------ parameters (customer options)
NAME = "BABY NOAH"
MILESTONES = {                     # month -> (milestone, date); months not listed stay blank
    1: ("FIRST SMILE", "MAR 12"),
    2: ("ROLLED OVER", "APR 20"),
    3: ("FIRST LAUGH", "MAY 6"),
    4: ("SAT UP", "JUN 18"),
}
FONT_NUM = "serif_bold"
FONT_SMALL = "sans_bold"
PRICE = 299

# ------------------------------------------------------------------ materials / sizes (mm)
WOOD, LIGHT = "walnut_3", "birch_3"          # Ponoko solid walnut 3.2; Ponoko birch ply 3
tW, tL = T(WOOD), T(LIGHT)
PONOKO_MAX = (295.0, 508.0)                  # largest walnut part at Ponoko

TREE_W = 380.0                               # traced tree, centred on (0, 0): about 380 x 471
ART_SIMPLIFY = 0.18                          # mm, keeps the GLB small
CLOSE_R = 1.2                                # bays narrower than 2.4 mm are filled (shorter cut line)
BARK_MIN = 40.0                              # engrave detail lines longer than this (bark grooves)
BARK_X = 40.0                                # ... and only the upright trunk grooves (narrow bbox)
LEAF_W = 56.0                                # month leaf, about 56 x 66.5

# month leaf centres (x, z): the concept's layout, mapped onto the traced crown, made symmetric
LEAVES = {
    1: (-150.0, -140.0), 2: (-72.0, -140.0), 3: (72.0, -140.0), 4: (150.0, -140.0),
    5: (-80.0, -58.0), 6: (142.0, -16.0), 7: (-148.0, -12.0),
    8: (128.0, 82.0), 9: (-140.0, 72.0),
    10: (78.0, 152.0), 11: (-92.0, 150.0), 12: (-8.0, 196.0),
}
# leaf frame (x = 0 on the leaf axis, z = 0 at its centre)
S_T, S_B = 9.5, -29.5                         # installed top / bottom screw
TRAVEL = 10.5                                # lift-and-slide travel
KEY_R, SLOT_W = 4.0, 3.9                     # 8 mm head hole + 3.9 mm slot (#6 screw: 6.9 head, 3.5 shank)
HEAD_R, HEAD_H = 3.45, 2.4
PILOT_R = 1.2
PAD_IN = 2.5                                 # hidden board pad: leaf outline inset
LABEL_W, LABEL_H, LABEL_Z = 32.0, 13.0, -23.0
NUM_CAP, NUM_Z = 10.0, -6.0

# banner across the roots
BANNER_W, BANNER_H, BANNER_Z, BANNER_SAG = 236.0, 40.0, -207.0, 7.0
BANNER_SCREW_X = 104.0

# hanging: keyholes on hidden birch plates behind leaves 9 and 8, pocket through the board
HANG = (9, 8)
KH_DX, KH_DZ = 11.0, -14.0                   # keyhole circle centre in the leaf frame (toward the trunk)
KH_R, KH_SLOT, KH_RISE = 4.8, 4.4, 14.0

SEAM_X = 0.0                                 # board halves meet on the trunk centre line

Y_BACK = 0.0
Y_BOARD = Y_BACK - tL                        # -3.0
Y_FRONT = Y_BOARD - tW                       # -6.2 (leaves + banner start here)
Y_TOP = Y_FRONT - tL                         # -9.2


# ------------------------------------------------------------------ helpers
def smooth(g, r=1.0):
    return g.buffer(r, quad_segs=6).buffer(-r, quad_segs=6)


def opening(g, r):
    return g.buffer(-r, quad_segs=6).buffer(r, quad_segs=6)


def clean(g):
    """Snap to a 1 micron grid so the 3D triangulation never chokes on near-touching rings."""
    import shapely
    return biggest(shapely.set_precision(g.simplify(0.02), 0.001).buffer(0))


def biggest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def fits(g, lim=PONOKO_MAX):
    minx, miny, maxx, maxy = g.bounds
    a, b = sorted((maxx - minx, maxy - miny))
    return a <= lim[0] and b <= lim[1]


# ------------------------------------------------------------------ traced art
_CACHE = {}


def tree_art():
    """(outline, cut openings, engraved detail lines) of the traced tree, mm, centred on (0, 0)."""
    if "tree" not in _CACHE:
        g = biggest(art("baby-growth-tree/tree", width=TREE_W, simplify=ART_SIMPLIFY))
        solid = Polygon(g.exterior)
        holes = [Polygon(h) for h in g.interiors]
        lines = [h for h in holes if h.buffer(-2.2).is_empty]      # thin white lines -> engrave
        opens = [h for h in holes if not h.buffer(-2.2).is_empty]  # real openings -> cut
        # cost: only the long bark grooves are engraved; the ~75 short leaf veins are dropped
        # (they were half the engraving bill and barely read on dark walnut)
        lines = [h for h in lines if max(h.bounds[2] - h.bounds[0], h.bounds[3] - h.bounds[1]) > BARK_MIN
                 and h.bounds[2] - h.bounds[0] < BARK_X]
        body = smooth(solid.difference(unary_union(opens)), CLOSE_R)    # fill hairline bays between leaves
        _CACHE["tree"] = (body, unary_union(opens), unary_union(lines))
    return _CACHE["tree"]


def leaf_blade():
    if "leaf" not in _CACHE:
        _CACHE["leaf"] = biggest(art("baby-growth-tree/leaf", width=LEAF_W, simplify=0.08)).buffer(0)
    return _CACHE["leaf"]


# ------------------------------------------------------------------ month leaf
def leaf_outline():
    """Blade with a keyhole near the tip and an open notch at the base (both on brass screws)."""
    key = unary_union([G.circle(0, S_T + TRAVEL, KEY_R, 32),
                       G.rect(SLOT_W, TRAVEL, -SLOT_W / 2, S_T),
                       G.circle(0, S_T, SLOT_W / 2, 24)])
    b0 = leaf_blade().bounds[1]
    notch = unary_union([G.rect(SLOT_W, S_B - b0 + 2.0, -SLOT_W / 2, b0 - 2.0),
                         G.circle(0, S_B, SLOT_W / 2, 24)])
    return leaf_blade().difference(key).difference(notch)


def leaf_engraving(month, milestone=None, date=None):
    """Month number + label. Blank: a 1.5 mm frame. Filled: dark plate, light reverse letters."""
    num = G.text(str(month), FONT_NUM, NUM_CAP, 0, NUM_Z, "center")
    frame = G.rrect(LABEL_W, LABEL_H, 2.5, -LABEL_W / 2, LABEL_Z)
    if not milestone:
        return unary_union([num, frame.difference(frame.buffer(-1.5))])
    if date:
        t1 = G.text(milestone.upper(), FONT_SMALL, 3.6, 0, LABEL_Z + 7.2, "center", 0.2, max_w=LABEL_W - 4)
        t2 = G.text(date.upper(), FONT_SMALL, 3.0, 0, LABEL_Z + 2.4, "center", 0.2, max_w=LABEL_W - 6)
        words = unary_union([t1, t2])
    else:
        words = G.text(milestone.upper(), FONT_SMALL, 4.0, 0, LABEL_Z + 4.5, "center", 0.2, max_w=LABEL_W - 4)
    return unary_union([num, frame.difference(words.buffer(0.15))])


def leaf_part_shapes(month, milestone=None, date=None):
    return leaf_outline(), leaf_engraving(month, milestone, date)


def leaf_at(k, g=None):
    lx, lz = LEAVES[k]
    return affinity.translate(leaf_blade() if g is None else g, lx, lz)


# ------------------------------------------------------------------ banner
def _banner_R():
    return (BANNER_W / 2) ** 2 / (2 * BANNER_SAG) + BANNER_SAG / 2


def banner_z_at(x):
    R = _banner_R()
    cz = BANNER_Z - BANNER_H / 2 + R - BANNER_SAG / 2
    return cz - math.sqrt(R * R - x * x) + BANNER_H / 2


def banner_shape():
    """Gently curved ribbon with swallow-tail ends."""
    R = _banner_R()
    c = (0.0, BANNER_Z - BANNER_H / 2 + R - BANNER_SAG / 2)
    band = G.circle(c[0], c[1], R, 720).difference(G.circle(c[0], c[1], R - BANNER_H, 720))
    band = band.intersection(G.rect(BANNER_W, 400, -BANNER_W / 2, BANNER_Z - 200))
    tails = []
    for s in (-1, 1):
        ex, ez = s * BANNER_W / 2, banner_z_at(s * (BANNER_W / 2 - 6))
        tails.append(Polygon([(ex + s, ez + 11), (ex - s * 11, ez + 1), (ex - s * 11, ez - 1), (ex + s, ez - 11)]))
    return smooth(band.difference(unary_union(tails)), 1.5)


def banner_holes(r=2.0):
    return unary_union([G.circle(s * BANNER_SCREW_X, banner_z_at(s * BANNER_SCREW_X), r, 24) for s in (-1, 1)])


def banner_engraving(name):
    word = G.text(name.upper(), FONT_NUM, 16.0, 0, 0, "center", 1.0, max_w=BANNER_W - 2 * 40)
    minx, miny, maxx, maxy = word.bounds
    return affinity.translate(word, -(minx + maxx) / 2, banner_z_at(0) - (miny + maxy) / 2)


# ------------------------------------------------------------------ layout
def screw_points():
    pts = []
    for k, (lx, lz) in sorted(LEAVES.items()):
        pts += [(lx, lz + S_T), (lx, lz + S_B)]
    return pts


def keyholes():
    out = []
    for k in HANG:
        lx, lz = LEAVES[k]
        s = 1 if lx > 0 else -1
        out.append((lx - s * KH_DX, lz + KH_DZ))
    return out


def split_halves(g, x0):
    """Cut g at x = x0 into a left and a right piece, each ONE polygon: stray fragments of one side
    (bits of leaf or branch that cross the line) go to the other side, which they touch."""
    L = g.intersection(box(-1e4, -1e4, x0, 1e4))
    R = g.intersection(box(x0, -1e4, 1e4, 1e4))
    for _ in range(6):
        lp, rp = G.polys(L), G.polys(R)
        if len(lp) == 1 and len(rp) == 1:
            break
        lm, rm = max(lp, key=lambda p: p.area), max(rp, key=lambda p: p.area)
        L = unary_union([lm] + [p for p in rp if p is not rm])
        R = unary_union([rm] + [p for p in lp if p is not lm])
        L = L.buffer(0.01, join_style=2).buffer(-0.01, join_style=2)
        R = R.buffer(0.01, join_style=2).buffer(-0.01, join_style=2)
    return L, R


def check_leaves():
    ks = sorted(LEAVES)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            hb = G.circle(LEAVES[b][0], LEAVES[b][1] + S_B, HEAD_R + 1.0, 16)
            if leaf_at(a).buffer(2.0).intersects(leaf_at(b).union(hb)):
                raise RuntimeError(f"month leaves {a} and {b} touch")


# ------------------------------------------------------------------ the build
def build(name=NAME, milestones=None, slug=SLUG):
    milestones = MILESTONES if milestones is None else milestones
    months = sorted(LEAVES)
    check_leaves()
    solid, opens, lines = tree_art()
    ban = banner_shape()

    # ---- board: traced outline - cut openings + hidden pads behind the month leaves
    pads = unary_union([leaf_at(k).buffer(-PAD_IN) for k in months])
    board = unary_union([solid.difference(opens), pads]).buffer(0)
    board = smooth(G.drop_small_holes(board, 40.0), 0.6)
    screws = screw_points()
    pilots = unary_union([G.circle(x, z, PILOT_R, 16) for x, z in screws] + [banner_holes(PILOT_R)])
    khs = keyholes()
    kh_pocket = unary_union([G.rrect(11.0, 2 * KH_R + KH_RISE + 4.0, 5.5, x - 5.5, z - KH_R - 2.0) for x, z in khs])
    if not kh_pocket.within(unary_union([leaf_at(k).buffer(-2.0) for k in HANG])):
        raise RuntimeError("keyhole pocket shows outside its month leaf")

    # engraving: the traced detail lines, minus what the leaves and banner hide
    hidden = unary_union([leaf_at(k).buffer(0.5) for k in months] + [ban.buffer(0.5)])
    eng_all = lines.difference(hidden)

    left, right = split_halves(board, SEAM_X)
    parts = []
    up = lambda y_back: Pose((0.0, y_back, 0.0), (90, 0, 0))
    for nm, g, side in (("tree_left", left, "left"), ("tree_right", right, "right")):
        g = clean(g.difference(pilots).difference(kh_pocket))
        eng = eng_all.intersection(g.buffer(-1.0))
        eng = unary_union([p for p in G.polys(eng) if p.area > 3.0])
        parts.append(Part(nm, WOOD, g, engrave=None if eng.is_empty else eng, poses=[up(Y_BOARD)],
                          note=f"Walnut tree, {side} half (traced storybook oak). Engraved bark grooves and leaf "
                               "veins; the seam runs down the trunk centre. Pilot holes for the leaf screws."))

    # ---- hidden birch backer: spine across the seam + 2 keyhole plates
    inner = board.buffer(-4.0)
    spine = opening(inner.intersection(box(SEAM_X - 26, -228, SEAM_X + 26, 240)), 2.0)
    seam_line = LineString([(SEAM_X, -300), (SEAM_X, 300)])
    spines = sorted([p for p in G.polys(spine) if p.area > 500 and p.intersects(seam_line)], key=lambda p: p.bounds[1])
    for i, p in enumerate(spines):
        parts.append(Part(f"splice_{i + 1}", LIGHT, clean(p.difference(pilots.buffer(1.5))), poses=[up(Y_BACK)],
                          note="Hidden birch splice, glued behind the seam of the two tree halves (wall side)."))
    for k, (x, z) in zip(HANG, khs):
        plate = biggest(opening(inner.intersection(leaf_at(k).buffer(-4.0)), 2.0)).difference(pilots.buffer(1.5))
        kh = unary_union([G.circle(x, z, KH_R, 32),
                          G.rrect(KH_SLOT, KH_RISE + KH_SLOT / 2, KH_SLOT / 2, x - KH_SLOT / 2, z)])
        if not kh.buffer(2.0).within(plate):
            raise RuntimeError(f"keyhole plate {k} too small")
        parts.append(Part(f"hanger_{'left' if x < 0 else 'right'}", LIGHT, plate.difference(kh), poses=[up(Y_BACK)],
                          note=f"Hidden birch keyhole plate behind leaf {k}: glue on the back, round hole down, "
                               "slot pointing UP over the pocket in the walnut."))

    # ---- month leaves, banner, gauge
    for k in months:
        ms = milestones.get(k)
        shape, eng = leaf_part_shapes(k, *(ms if ms else (None, None)))
        lx, lz = LEAVES[k]
        parts.append(Part(f"leaf_{k:02d}", LIGHT, shape, engrave=eng, poses=[Pose((lx, Y_FRONT, lz), (90, 0, 0))],
                          note=f"Month {k} leaf ({(ms[0] + ' ' + ms[1]) if ms else 'blank label'}). Hangs on its two "
                               "brass screws; no glue."))
    parts.append(Part("name_banner", LIGHT, ban.difference(banner_holes()), engrave=banner_engraving(name),
                      poses=[up(Y_FRONT)],
                      note=f"Birch name banner \"{name.upper()}\": glue on the roots + a brass screw at each end."))
    gauge = G.rrect(40.0, 14.0, 3.0).difference(unary_union([G.rect(12.0, 4.4, -1.0, 4.8), G.circle(11.0, 7.0, 2.2, 16)]))
    parts.append(Part("screw_gauge", LIGHT, gauge, poses=[], count=1,
                      note="Spacer fork, same stock as the leaves: slip it under a screw head while driving so the "
                           "head stands one leaf thickness proud. Not shown in 3D."))

    for p in parts:
        if not fits(p.shape):
            raise RuntimeError(f"{p.name} is larger than Ponoko's 295 x 508 mm: {p.shape.bounds}")

    heads = [Pose((x, Y_TOP, z), (90, 0, 0)) for x, z in screws]
    heads += [Pose((s * BANNER_SCREW_X, Y_TOP, banner_z_at(s * BANNER_SCREW_X)), (90, 0, 0)) for s in (-1, 1)]
    comps = [Component("brass_screw_head", "cyl", (HEAD_R, HEAD_H), "brass", heads)]

    # ---- text
    allg = unary_union([board, ban] + [leaf_at(k) for k in months])
    minx, minz, maxx, maxz = allg.bounds
    W, H, D = maxx - minx, maxz - minz, -Y_TOP + HEAD_H
    n_pieces = sum(p.qty for p in parts)
    n_screws = len(heads)
    filled = [k for k in months if milestones.get(k)]
    summary = (f"Nursery milestone growth tree, {W:.0f} W x {H:.0f} H x {D:.0f} mm deep ({W / 25.4:.1f} x "
               f"{H / 25.4:.1f} in). A full, rounded storybook oak in solid walnut (two halves joined down the "
               f"trunk) with engraved bark and leaf veins, holding 12 slot-in birch month leaves engraved 1-12 "
               f"on brass screw heads ({len(filled)} filled with sample milestones, the rest with a blank label) "
               f"and a curved birch banner reading \"{name.upper()}\". {n_pieces} laser pieces; hangs on 2 hidden "
               f"keyholes.")
    hardware = [
        f"{n_screws + 2} x #6 x 1/4 in solid-brass round-head slotted wood screws ({n_screws - 2} hold the 12 "
        "leaves, 2 the banner, 2 spares); standard catalog item",
        "2 x #6 x 1-1/4 in pan-head screws + 2 drywall anchors (keyhole hangers)",
        "Wood glue (Titebond II), about 10 ml: splice, keyhole plates, banner",
        "RECURRING ADD-ON: one engraved birch month leaf (python kit_baby_growth_tree.py leaf <month> "
        "\"<MILESTONE>\" \"<DATE>\")",
    ]
    asm = [
        f"Lay out the parts: the two walnut tree halves, {len(spines)} birch splice(s) and 2 keyhole plates "
        "(plain birch, they go on the back), the 12 birch leaves, the banner, the screw gauge and the screw bag.",
        "Lay both tree halves FACE DOWN on a towel and push the trunk seam together.",
        "Glue the splice(s) over the seam on the back, its outline 4 mm inside the walnut edge. Glue the two "
        "keyhole plates behind the two pockets near leaves 9 and 8, round hole DOWN, slot pointing up over the "
        "pocket. Weight flat for 1 hour.",
        "Turn the tree face up. Glue the banner across the roots and drive a brass screw through each end hole.",
        "Leaf screws: at every leaf position there are two pilot holes. Drive a brass screw into each with the "
        "screw gauge under the head; stop when the head touches the gauge and pull the gauge out (24 screws).",
        "Hang a leaf: hold it about 10 mm above its place, put the round hole near its tip over the top screw "
        "head with the bottom screw just below the leaf, push it flat and slide it down. The top screw runs into "
        "the keyhole slot and the bottom screw into the notch at the base; both heads hold it.",
        f"Hang the tree: two pan-head screws (anchors in drywall) {abs(khs[1][0] - khs[0][0]):.0f} mm apart, the "
        f"right one {khs[1][1] - khs[0][1]:.0f} mm higher (use the paper template on the assembly card), heads "
        "5 mm out from the wall. Lift leaves 9 and 8 off, hook the keyholes over the screws, slide the tree down, "
        "put the leaves back.",
        "Each month: lift that month's blank leaf off and hang the engraved add-on leaf, or write on the blank "
        "label with a paint pen.",
    ]
    fulfil = f"""
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave walnut 3.2 (2 tree halves) and birch 3 (leaves, banner, splice, plates, gauge) | Fabricator (Ponoko) | One vendor, one order. Largest part {max(max(p.shape.bounds[2] - p.shape.bounds[0], p.shape.bounds[3] - p.shape.bounds[1]) for p in parts):.0f} mm, inside Ponoko's 295 x 508 mm walnut limit. Engraving top face only; mask the birch leaves so the reverse-engraved labels come off clean. No stain, no paint. |
| Pack sheets + screw bag + QR assembly card (with a paper hanging template) | Fabricator | Flat box about 500 x 330 x 40 mm. |
| Screw bag ({n_screws + 2} brass #6 x 1/4 round-head, 2 pan-head + anchors, glue) | Hardware supplier | Standard catalog items, drop-shipped to the fabricator in bulk. |
| Per-order banner + milestones known at order time | Andrew -> fabricator | `python kit_baby_growth_tree.py banner "BABY EMMA"` / `leaf <month> "<TEXT>" "<DATE>"`. Idea to remove: an order form that runs the same commands and emails the SVGs. |
| Monthly add-on leaf | Andrew -> fabricator -> customer | Same leaf command; posts flat in a card envelope (hangs on the screws already there). |
| Assembly (glue 3 small birch parts + banner, 26 screws, hang) | Customer | About 40 minutes plus glue time. |
| First article | Andrew (once) | Check the leaf slide on the brass screws, the 3 mm reverse-engraved label text, and that the seam closes tight. |
"""
    notes = (
        "REBUILD 2026-10-29 (audit #59, 2/5: 'fir/fishbone' tree, leaves dangling). The tree is now traced line "
        "art (art/baby-growth-tree/tree.png, drawn by Codex from the concept, traced with trace_art.py): root "
        "flare, split trunk, S-curved branches and a rounded leafy crown. The drawing's white detail lines (leaf "
        "veins, bark grooves) are NOT cut: the upright trunk grooves are engraved, the rest left solid, so each "
        "walnut half is one outline plus the openings between the branches. The month leaves use the traced leaf.png outline. Leaves sit on hidden pads "
        "inside the crown, as in the concept, instead of hanging off branch tips.\n\n"
        "Fewer, bolder pieces: the old kit had 12 walnut sections in three glued layers (board, overlay, backer, "
        "each cut in 4); the rebuild has ONE walnut layer in two halves, a hidden birch splice and two hidden "
        "keyhole plates. Trade-off vs the concept: the concept's raised second walnut layer on the trunk is "
        "shown only by the trunk seam and a few engraved trunk grooves, not a separate overlay (that layer "
        "would add roughly $40 of cutting). Cost cuts after the first rebuild pass: walnut 3.2 instead of 6.4 "
        "for the tree ($0.15 vs $0.25 per inch of cut), the ~75 leaf veins and long branch grooves in the "
        "drawing are not engraved (about $27 of raster), and the leaves, banner and backer are cheap birch.\n\n"
        "Vendor split: everything goes to Ponoko in one order. Solid walnut 3.2 (the two tree halves; Pololu "
        "has no walnut; each half is inside Ponoko's 295 x 508 mm limit) and birch ply 3 (leaves, banner, "
        "splice, keyhole plates, gauge; Ponoko stocks birch, so no second vendor). The concept's 'maple' leaves "
        "are birch (no maple at Pololu; birch gives the same pale look). No acrylic.\n\n"
        "LEAF FIXING: two #6 x 1/4 brass round-head screws per leaf (the concept's pegs at tip and base): an "
        "8 mm keyhole with a 10.5 mm slot near the tip and an open notch at the base. Lift, push flat, slide "
        "down; no glue, so leaves swap every month. 1/4 in screws: 3 mm under the head + 3.2 walnut, so the tip "
        "ends flush with the back; the 3 mm birch backer keeps it off the wall. A leaf weighs about 5 g, so "
        "3.2 mm of thread in solid walnut is plenty; the gauge stops over-driving (stripping).\n\n"
        "FONTS: geom.FONTS serif_bold (numbers, banner) and sans_bold (milestones).\n\n"
        "Concept differences: brass screw heads instead of wooden pegs; the dark label inserts are reverse "
        "engraving; the brass dots on the branches are left out; the raised trunk layer is engraved grooves; "
        "the leaf layout is made symmetric so the bottom row clears the trunk.\n\n"
        + COST_NOTE + "\n" + fulfil)

    return Product(
        slug, "Baby Milestone Growth Tree", PRICE, "decor", summary, parts,
        components=comps, camera="wall", stand="wall", priority=1,
        hardware=hardware, assembly=asm,
        sample_text=f"{name.upper()}; leaves 1-4: " + "; ".join(f"{k} {a} {b}" for k, (a, b) in sorted(milestones.items())),
        personalization=("Banner name (up to ~12 characters). Month leaves 1-12: milestone (up to ~13 characters) "
                         "+ date (up to ~8), filled at order time or added month by month."),
        process_notes=notes,
    )


COST_NOTE = (f"PRICE (a guess; costing.py rates, 2026-10-29): ${PRICE}. The old $89 build cost about $367 to "
             "fabricate at the costing.py rates (-323% margin: 12 walnut sections in 3 layers). The rebuild "
             "is about $133 of cutting, engraving and sheet (both tree halves ~$74, 12 leaves ~$40, banner ~$9, "
             "hidden birch ~$11) + ~$6 hardware/box + card fee: ~$148 per unit, 50.5% margin at $299. At $179 "
             "the margin would be ~17%. Reaching $89 is impossible at these (unverified) rates: the tree's cut "
             "line alone is ~345 in. Andrew to decide: a smaller one-piece 12 x 15 in version (tree 290 mm wide, "
             "no seam, 46 mm leaves) would land near $199-229. Get a real Ponoko quote before pricing.")


@product
def baby_growth_tree():
    return build()


# ------------------------------------------------------------------ add-on CLI
def _out_dir(sub):
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    d = os.path.join(root, "06_Production_Files", SLUG, sub)
    os.makedirs(d, exist_ok=True)
    return d


def _tag(s):
    return "".join(c if c.isalnum() else "-" for c in s.lower()).strip("-")


def write_addon_leaf(month, milestone, date=None, out_dir=None):
    from export import write_dxf, write_svg
    month = int(month)
    if not 1 <= month <= 12:
        raise ValueError("month must be 1-12")
    shape, eng = leaf_part_shapes(month, milestone, date)
    minx, miny, maxx, maxy = shape.bounds
    shape, eng = (affinity.translate(g, -minx, -miny) for g in (shape, eng))
    base = os.path.join(out_dir or _out_dir("addon_leaves"), f"{SLUG}__leaf_{month:02d}_{_tag(milestone)}")
    write_dxf(base + ".dxf", shape, eng, None, [])
    write_svg(base + ".svg", shape, eng, None, [], (maxx - minx, maxy - miny),
              title=f"Growth tree add-on leaf {month}: {milestone.upper()} {(date or '').upper()} - birch ply 3 mm - qty 1")
    return base


def write_banner(name, out_dir=None):
    from export import write_dxf, write_svg
    shape, eng = banner_shape().difference(banner_holes()), banner_engraving(name)
    minx, miny, maxx, maxy = shape.bounds
    shape, eng = (affinity.translate(g, -minx, -miny) for g in (shape, eng))
    base = os.path.join(out_dir or _out_dir("banners"), f"{SLUG}__name_banner_{_tag(name)}")
    write_dxf(base + ".dxf", shape, eng, None, [])
    write_svg(base + ".svg", shape, eng, None, [], (maxx - minx, maxy - miny),
              title=f"Growth tree name banner {name.upper()} - birch ply 3 mm - qty 1")
    return base


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "leaf":
        print("wrote", write_addon_leaf(a[1], a[2], a[3] if len(a) > 3 else None) + ".svg/.dxf")
    elif len(a) == 2 and a[0] == "banner":
        print("wrote", write_banner(a[1]) + ".svg/.dxf")
    else:
        print('usage: python kit_baby_growth_tree.py leaf <month 1-12> "<MILESTONE>" ["<DATE>"]\n'
              '       python kit_baby_growth_tree.py banner "<NAME>"')
        sys.exit(2)
