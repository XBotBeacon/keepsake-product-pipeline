"""Advanced flat-pack kit: Grandparents' Brag Board (round 15 #207), a wall rail + add-on grandchild tiles.

Concept (09_Ideabook/concepts/round15/PROMPT.md #207, written, no image): a long walnut wall rail engraved
"GRANDMA & GRANDPA'S BRAG BOARD". Small UV-printed birch photo tiles of each grandchild, with their name and
birth year, slide into the rail's groove; 6 tiles now and room to add more as grandkids arrive.

A REPEAT-PURCHASE product: the rail (with the first tiles) is the gift; every new grandchild is a separate
add-on tile ordered later (ADDON table below), printed in a shared weekly gang run.

Design (World: X right, -Y = front, Z up, mm; wall at y = 0; upright parts drawn in world (x, z)):
  * The rail is a 3-layer laminate, glued by the customer, 499 mm long:
      - wall_plate (birch 3, Pololu, hidden behind the fascia): 2 keyhole slots, posts at both ends;
      - spacer (walnut 3.2, Ponoko, middle): a low bar (groove floor at z = 20) with full-height posts at both ends,
        so the groove is CLOSED at the ends; 2 pockets behind the keyholes hold the screw heads;
      - fascia (walnut 3.2, Ponoko, front, between the posts): engraved title; its upper 16 mm is the front wall
        of the groove.
    The groove = the 3.2 mm gap between wall plate and fascia above the spacer bar: 3.2 wide, 16 deep.
  * end_cap x 2 (walnut 6.4): heart-topped posts glued on the spacer's end posts, standing 3.2 mm proud of the
    fascia; they close the groove ends and frame the row.
  * Photo tiles (birch 3 mm, UV printed, Pololu): an arched photo window + a colour name/birth-year label.
    Tiles drop in from the top and slide along the groove to any spot. The rail holds 8 tiles (6 in the
    box, room for 2 more); tile height grows with the grandchild's age, so the row reads like kids lined up
    for a photo (the story in the silhouette).
  * Groove tolerance: groove 3.2 mm (Ponoko walnut 3.2, +/-0.15) for 3.0 mm tiles (Pololu Baltic birch,
    +/-0.1): 0.2 mm nominal play, 16 mm deep -> a tile leans at most ~1 degree and cannot tip out.
    Tiles never need glue, so they can be rearranged and new ones added.
  * Print: ONE ganged layout per order (6 tiles, ~171 x 248 mm); a 12 x 20 in UV bed takes 20 tiles, so 3
    orders + 2 add-on tiles share one $50 setup. Add-on tiles are printed in a weekly gang run.

Personalisation: title line, 1..8 grandchildren (name, birth year, label colour, photo). CSV batch:
    python kit_grandparents_brag_board.py --csv orders.csv [--name nov-wk1]
        columns: order_id, title, names (";"-separated), years (";"), colours (";", optional),
                 photos (folder with <NAME>.jpg/png, optional)
    python kit_grandparents_brag_board.py --addon addons.csv [--name nov-wk1]
        columns: order_id, name, year [, colour, photo]   -> ganged add-on tile sheets for the week
    python kit_grandparents_brag_board.py --cost

Blender (UV textures on the tiles, re-render, GLB):
    blender -b --factory-startup --python blender_build.py -- --no-render grandparents-brag-board
    blender -b --factory-startup --python fixkit_post.py -- --samples 64 grandparents-brag-board
"""
import json
import math
import os
import sys

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import costing
import geom as G
import model
from builders import upright
from model import Part, Product
from products import product

SLUG = "grandparents-brag-board"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
UVDIR = os.path.join(ROOT, "05_3D_Models", SLUG, "uv")
ART_PHOTOS = os.path.join(HERE, "art", SLUG, "photos")

TILE_MAT = "birch_3_uvtile"
model.MATERIALS.setdefault(TILE_MAT, dict(
    t=3.0, label="Baltic birch ply 3 mm, UV colour printed on the front (Pololu, ganged layout)",
    render="birch", laser=True))

# ---------------------------------------------------------------- customer data (exact concept text)
TITLE = "GRANDMA & GRANDPA'S BRAG BOARD"
THIS_YEAR = 2026
# fictional placeholder grandchildren (name, birth year, label colour key, look)
KIDS = [
    dict(name="EMMA", year=2011, colour="coral", look="emma"),
    dict(name="MARCUS", year=2013, colour="teal", look="marcus"),
    dict(name="SOFIA", year=2015, colour="plum", look="sofia"),
    dict(name="LIAM", year=2017, colour="orange", look="liam"),
    dict(name="AIKO", year=2020, colour="pink", look="aiko"),
    dict(name="NOAH", year=2023, colour="blue", look="noah"),
]
LABEL_COLOURS = {          # print sRGB of the name label + photo border
    "coral": (226, 92, 78), "teal": (22, 132, 136), "plum": (122, 74, 160), "orange": (232, 134, 34),
    "pink": (218, 84, 136), "blue": (52, 112, 196), "green": (60, 146, 82), "navy": (34, 52, 104),
    "gold": (196, 150, 44), "red": (196, 44, 52),
}
COLOUR_CYCLE = list(LABEL_COLOURS)

# ---------------------------------------------------------------- sizes
TB = 3.2                     # walnut 3.2 rail layers
TE = 6.4                     # walnut 6.4 end caps
TT = 3.0                     # birch tile
L_RAIL = 499.0               # overall rail length (Ponoko walnut max 508)
POST_W = 20.0
X_IN = L_RAIL / 2 - POST_W   # inner half-span (between the posts)
H_RAIL = 36.0                # wall plate / fascia height
Z_FLOOR = 20.0               # spacer bar top = groove floor
POST_H = 50.0                # spacer / wall-plate posts
SLOTS = 8                    # tiles the rail holds
TILE_W = 54.0
GAP = 3.0
PITCH = TILE_W + GAP
WIN_W = TILE_W - 7.0         # photo window width
LABEL_H = 16.0
PH_MIN, PH_STEP, PH_MAX = 58.0, 1.6, 78.0   # photo window height: 58 mm (toddler) +1.6 per year, cap 78
Y_WALL = 0.0                 # back of wall plate
Y_SPC = -TB                  # back of spacer
Y_FAS = -2 * TB              # back of fascia
Y_TILE = Y_SPC - 0.1         # tile back face (0.1 play behind, 0.1 in front)
KEY_X = (-150.0, 150.0)      # keyhole centres (300 mm apart)
TEX_PX_MM = 10.0
PROD_DPI = 600
BED = (290.0, 495.0)         # usable 12 x 20 in UV bed (mm)
BIRCH = (224, 194, 150)


def slot_cx(i):
    return -X_IN + GAP + TILE_W / 2 + i * PITCH


def age(year):
    return max(0, THIS_YEAR - int(year))


def photo_h(year):
    return min(PH_MAX, PH_MIN + max(0, age(year) - 3) * PH_STEP)


def _mix(c, d, t):
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c, d))


def _egg(cx, cz, rx, rz, chin=0.8, n=72):
    pts = []
    for j in range(n):
        t = 2 * math.pi * j / n
        s = math.sin(t)
        k = 1.0 if s >= 0 else (1.0 - (1.0 - chin) * (-s) ** 1.4)
        pts.append((cx + rx * math.cos(t) * k, cz + rz * s))
    return Polygon(pts)


def _arc(cx, cz, rx, rz, a0, a1, w, n=24):
    pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * j / n)),
            cz + rz * math.sin(math.radians(a0 + (a1 - a0) * j / n))) for j in range(n + 1)]
    return LineString(pts).buffer(w / 2, cap_style="round")


# ---------------------------------------------------------------- hand-drawn placeholder portraits
LOOKS = {
    # skin, hair, hair style, shirt, collar, iris, backdrop, extras
    "emma":   dict(skin=(236, 192, 164), hair=(112, 70, 40), style="long", shirt=(246, 236, 222), collar="vneck",
                   iris=(70, 110, 150), bg=(250, 214, 196), extra=()),
    "marcus": dict(skin=(118, 74, 50), hair=(26, 20, 18), style="short", shirt=(30, 150, 150), collar="polo",
                   iris=(52, 30, 20), bg=(196, 228, 226), extra=()),
    "sofia":  dict(skin=(204, 152, 112), hair=(58, 34, 22), style="curly", shirt=(250, 206, 70), collar="crew",
                   iris=(80, 52, 30), bg=(222, 206, 240), extra=("glasses",)),
    "liam":   dict(skin=(246, 208, 184), hair=(196, 94, 38), style="tousled", shirt=(70, 120, 70), collar="hood",
                   iris=(78, 140, 96), bg=(252, 222, 180), extra=("freckles",)),
    "aiko":   dict(skin=(242, 208, 176), hair=(28, 24, 30), style="bob", shirt=(246, 170, 196), collar="peter",
                   iris=(48, 30, 22), bg=(252, 206, 222), extra=("bow",)),
    "noah":   dict(skin=(172, 118, 84), hair=(46, 30, 22), style="tuft", shirt=(80, 140, 214), collar="stripe",
                   iris=(56, 34, 22), bg=(204, 222, 246), extra=("cheeks",)),
}


def portrait(look, a, x0, z0, w, h):
    """Hand-drawn flat portrait (shapely layers) in the arched window w x h at (x0, z0) for a child aged a.
    Younger children: bigger head in the frame, rounder face, bigger eyes, eyes lower in the face."""
    L = LOOKS[look]
    t = min(1.0, a / 15.0)
    win = G.arch_top(w, h, x0, z0, rise=w / 2)
    cx = x0 + w / 2
    skin, hair, bg = L["skin"], L["hair"], L["bg"]
    sk_d, sk_l = _mix(skin, (60, 30, 20), 0.22), _mix(skin, (255, 246, 236), 0.25)
    out = [(win, _mix(bg, (120, 120, 130), 0.18))]
    for k, s in enumerate((1.3, 1.05, 0.85, 0.66, 0.48)):        # soft studio glow
        out.append((G.ellipse(cx - w * 0.05, z0 + h - w * 0.55, w * s * 0.7, h * s * 0.55, 64),
                    _mix(_mix(bg, (120, 120, 130), 0.18), _mix(bg, (255, 255, 255), 0.45), (k + 1) / 5)))
    hr = w * (0.30 - 0.075 * t)
    hrz = hr * (1.06 + 0.2 * t)
    hz = z0 + h - w / 2 - hr * 0.05
    sh_top = hz - hrz * (1.2 + 0.08 * t) - hr * 0.18
    sh_rx = w * (0.40 + 0.1 * t)
    sh_rz = hr * 0.8
    shoulders = unary_union([G.ellipse(cx, sh_top - sh_rz, sh_rx, sh_rz, 64),
                             box(cx - sh_rx, z0 - 2, cx + sh_rx, sh_top - sh_rz)])
    style = L["style"]
    # hair behind the head
    if style == "long":
        back = unary_union([G.ellipse(cx, hz + hrz * 0.05, hr * 1.24, hrz * 1.16, 64),
                            G.rrect(hr * 2.5, hrz * 1.9, hr * 0.6, cx - hr * 1.25, sh_top - hr * 1.3)])
        out.append((back, _mix(hair, (0, 0, 0), 0.12)))
    elif style == "curly":
        blobs = [G.ellipse(cx, hz + hrz * 0.12, hr * 1.3, hrz * 1.2, 48)]
        for d in range(-55, 240, 20):
            r_ = math.radians(d)
            blobs.append(G.circle(cx + hr * 1.28 * math.cos(r_), hz + hrz * 0.12 + hrz * 1.18 * math.sin(r_),
                                  hr * 0.34, 20))
        out.append((unary_union(blobs), _mix(hair, (0, 0, 0), 0.1)))
    elif style == "bob":
        back = unary_union([G.ellipse(cx, hz + hrz * 0.12, hr * 1.22, hrz * 1.12, 64),
                            G.rrect(hr * 2.44, hrz * 1.1, hr * 0.25, cx - hr * 1.22, hz - hrz * 0.78)])
        out.append((back, hair))
    out.append((shoulders, L["shirt"]))
    out.append((shoulders.intersection(box(cx + sh_rx * 0.3, z0 - 2, x0 + w, z0 + h)), _mix(L["shirt"], (0, 0, 0), 0.12)))
    if style == "long":                                           # locks falling over the shoulders
        for sx in (-1, 1):
            lock = G.rrect(hr * 0.62, hrz * 1.55, hr * 0.3, cx + sx * hr * 0.98 - hr * 0.31, sh_top - hr * 1.15)
            out.append((lock, hair))
    neck_w = hr * (0.66 + 0.16 * t)
    out.append((box(cx - neck_w / 2, sh_top - hr * 0.25, cx + neck_w / 2, hz - hrz * 0.4), sk_d))
    # collar styles
    nb = sh_top - hr * 0.1
    col = L["collar"]
    sc = L["shirt"]
    if col == "vneck":
        v = Polygon([(cx - neck_w * 0.7, nb + 0.3), (cx + neck_w * 0.7, nb + 0.3), (cx, nb - hr * 0.6)])
        out.append((v, sk_d))
        cardi = unary_union([Polygon([(cx - sh_rx, z0 - 2), (cx - sh_rx, nb - hr * 0.2), (cx - neck_w * 0.75, nb + 0.2),
                                      (cx - hr * 0.08, nb - hr * 0.7), (cx - hr * 0.1, z0 - 2)]),
                             Polygon([(cx + sh_rx, z0 - 2), (cx + sh_rx, nb - hr * 0.2), (cx + neck_w * 0.75, nb + 0.2),
                                      (cx + hr * 0.08, nb - hr * 0.7), (cx + hr * 0.1, z0 - 2)])])
        out.append((cardi.intersection(shoulders), (96, 124, 170)))
    elif col == "polo":
        for sx in (-1, 1):
            out.append((Polygon([(cx + sx * neck_w * 0.95, nb + 0.5), (cx, nb - hr * 0.45),
                                 (cx + sx * neck_w * 0.15, nb + hr * 0.1)]), _mix(sc, (255, 255, 255), 0.25)))
        out.append((box(cx - 0.35, nb - hr * 1.1, cx + 0.35, nb - hr * 0.45), _mix(sc, (0, 0, 0), 0.25)))
    elif col == "crew":
        out.append((G.ellipse(cx, nb, neck_w * 0.66, hr * 0.14, 32).difference(
            G.ellipse(cx, nb + hr * 0.03, neck_w * 0.52, hr * 0.1, 32)), _mix(sc, (0, 0, 0), 0.15)))
        out.append((G.star(cx + sh_rx * 0.35, nb - hr * 0.95, hr * 0.28, hr * 0.12), (232, 84, 120)))
    elif col == "hood":
        out.append((G.ellipse(cx, nb - hr * 0.02, neck_w * 1.25, hr * 0.26, 32).difference(
            G.ellipse(cx, nb + hr * 0.06, neck_w * 0.62, hr * 0.15, 32)), _mix(sc, (0, 0, 0), 0.25)))
        for sx in (-1, 1):
            out.append((LineString([(cx + sx * neck_w * 0.32, nb - hr * 0.15),
                                    (cx + sx * neck_w * 0.38, nb - hr * 0.8)]).buffer(0.32), (236, 232, 222)))
    elif col == "peter":
        for sx in (-1, 1):
            out.append((G.ellipse(cx + sx * neck_w * 0.55, nb - hr * 0.1, neck_w * 0.62, hr * 0.26, 32),
                        (255, 255, 255)))
            out.append((G.ellipse(cx + sx * neck_w * 0.55, nb - hr * 0.1, neck_w * 0.62, hr * 0.26, 32).boundary
                        .buffer(0.18), (226, 120, 150)))
    elif col == "stripe":
        stripes = unary_union([box(x0, nb - hr * (0.3 + 0.36 * j), x0 + w, nb - hr * (0.3 + 0.36 * j) + hr * 0.16)
                               for j in range(8)])
        out.append((stripes.intersection(shoulders), (246, 244, 236)))
        for sx in (-1, 1):                                        # overall straps + button
            strap = box(cx + sx * hr * 0.55 - hr * 0.13, z0 - 2, cx + sx * hr * 0.55 + hr * 0.13, nb - hr * 0.3)
            out.append((strap.intersection(shoulders), (70, 96, 140)))
            out.append((G.circle(cx + sx * hr * 0.55, nb - hr * 0.55, hr * 0.08, 12), (236, 196, 80)))
    # ears (hidden by long / curly / bob hair)
    if style in ("short", "tousled", "tuft"):
        for sx in (-1, 1):
            out.append((G.ellipse(cx + sx * hr * 0.97, hz - hrz * 0.06, hr * 0.18, hr * 0.27, 24), sk_d))
            out.append((G.ellipse(cx + sx * hr * 0.99, hz - hrz * 0.06, hr * 0.08, hr * 0.15, 16),
                        _mix(sk_d, (80, 30, 20), 0.3)))
    face = _egg(cx, hz, hr, hrz, chin=0.86 - 0.12 * t)
    out.append((face, skin))
    out.append((face.intersection(G.ellipse(cx - hr * 0.3, hz + hrz * 0.15, hr * 0.75, hrz * 0.85, 48)), sk_l))
    out.append((face.difference(G.ellipse(cx - hr * 0.12, hz + hrz * 0.05, hr * 0.98, hrz * 1.06, 48)), sk_d))
    # front hair
    crown = _egg(cx, hz + hrz * 0.05, hr * 1.07, hrz * 1.13, chin=1.0)
    if style in ("short", "tousled", "long", "curly"):
        inner = _egg(cx, hz - hrz * (0.16 if style != "short" else 0.12), hr * 0.98, hrz * 0.98, chin=1.0)
        cap = crown.difference(inner).intersection(box(x0, hz + hrz * 0.05, x0 + w, z0 + h + 5))
        out.append((cap, hair))
    if style == "short":                                          # crisp line-up and a little height on top
        out.append((G.ellipse(cx, hz + hrz * 0.98, hr * 0.85, hrz * 0.22, 32), hair))
        out.append((LineString([(cx - hr * 0.55, hz + hrz * 0.75), (cx + hr * 0.45, hz + hrz * 0.88)]).buffer(0.2),
                    _mix(hair, (120, 110, 100), 0.35)))
    elif style == "tousled":
        spikes = [Polygon([(cx + hr * u - hr * 0.22, hz + hrz * 0.85), (cx + hr * u + hr * 0.1 + hr * 0.15 * (k % 2),
                                                                         hz + hrz * (1.28 + 0.06 * (k % 3))),
                           (cx + hr * u + hr * 0.24, hz + hrz * 0.85)]) for k, u in enumerate((-0.75, -0.4, -0.05, 0.3, 0.62))]
        fringe = Polygon([(cx - hr * 0.95, hz + hrz * 0.55), (cx - hr * 0.3, hz + hrz * 0.42), (cx + hr * 0.2, hz + hrz * 0.5),
                          (cx + hr * 0.7, hz + hrz * 0.4), (cx + hr * 0.98, hz + hrz * 0.6), (cx + hr * 0.6, hz + hrz * 1.0),
                          (cx - hr * 0.6, hz + hrz * 1.0)])
        out.append((unary_union(spikes + [fringe]), hair))
        out.append((LineString([(cx - hr * 0.4, hz + hrz * 0.95), (cx - hr * 0.1, hz + hrz * 0.6)]).buffer(0.22),
                    _mix(hair, (255, 220, 160), 0.35)))
    elif style == "long":                                         # side-swept fringe
        fringe = Polygon([(cx - hr * 1.02, hz + hrz * 0.2), (cx - hr * 0.6, hz + hrz * 0.62), (cx + hr * 0.1, hz + hrz * 0.7),
                          (cx + hr * 0.75, hz + hrz * 0.45), (cx + hr * 1.02, hz + hrz * 0.3), (cx + hr * 0.9, hz + hrz * 0.95),
                          (cx - hr * 0.9, hz + hrz * 0.95)])
        out.append((fringe, hair))
        out.append((_arc(cx + hr * 0.2, hz + hrz * 0.3, hr * 0.7, hrz * 0.6, 40, 120, 0.4), _mix(hair, (230, 190, 140), 0.3)))
    elif style == "curly":
        curls = [G.circle(cx + hr * 0.92 * math.cos(math.radians(d)), hz + hrz * 0.06 + hrz * 0.86 * math.sin(math.radians(d)),
                          hr * 0.26, 16) for d in range(25, 160, 22)]
        out.append((unary_union(curls), hair))
        for d in range(30, 160, 30):
            out.append((G.circle(cx + hr * 0.95 * math.cos(math.radians(d)), hz + hrz * 0.2 + hrz * 0.9 * math.sin(math.radians(d)),
                                 hr * 0.09, 10), _mix(hair, (200, 150, 110), 0.35)))
    elif style == "bob":                                          # straight bangs
        bangs = crown.intersection(box(x0, hz + hrz * 0.36, x0 + w, z0 + h + 5))
        out.append((bangs, hair))
        out.append((_arc(cx - hr * 0.2, hz + hrz * 0.75, hr * 0.5, hrz * 0.2, 30, 150, 0.4), (90, 86, 100)))
    elif style == "tuft":                                         # toddler: soft cap + a curl on top
        cap = crown.difference(_egg(cx, hz - hrz * 0.25, hr * 1.0, hrz * 1.0, chin=1.0)).intersection(
            box(x0, hz + hrz * 0.45, x0 + w, z0 + h + 5))
        out.append((cap, hair))
        pts = [(cx + 0.9 * math.cos(u) * (1 + u * 0.35), hz + hrz * 1.08 + 0.9 * math.sin(u) * (1 + u * 0.35))
               for u in [k * 0.3 for k in range(22)]]
        out.append((LineString(pts).buffer(0.55), hair))
    # face features
    ez = hz + hrz * (0.02 - 0.1 * (1 - t))
    ex = hr * (0.38 - 0.02 * t)
    er = hr * (0.2 - 0.06 * t)
    for sx in (-1, 1):
        out.append((_arc(cx + sx * ex, ez + er * 0.3, er * 1.35, er * 1.55, 50 if sx > 0 else 40, 130 if sx > 0 else 140,
                         max(0.45, er * 0.32)), _mix(hair, (0, 0, 0), 0.1)))
        out.append((G.ellipse(cx + sx * ex, ez, er * 1.2, er * 0.78, 24), (246, 242, 238)))
        out.append((G.circle(cx + sx * ex, ez - er * 0.05, er * 0.66, 20), L["iris"]))
        out.append((G.circle(cx + sx * ex, ez - er * 0.05, er * 0.33, 12), (14, 10, 8)))
        out.append((G.circle(cx + sx * ex - er * 0.2, ez + er * 0.2, er * 0.17, 8), (255, 255, 255)))
        out.append((_arc(cx + sx * ex, ez + er * 0.05, er * 1.2, er * 0.82, 20, 160, max(0.3, er * 0.18)),
                    _mix(skin, (40, 20, 15), 0.55)))
    if "glasses" in L["extra"]:
        for sx in (-1, 1):
            out.append((G.rrect(er * 3.1, er * 2.5, er * 0.8, cx + sx * ex - er * 1.55, ez - er * 1.2).boundary.buffer(0.32),
                        (110, 40, 120)))
        out.append((_arc(cx, ez + er * 0.2, ex - er * 1.55, er * 0.5, 30, 150, 0.6), (110, 40, 120)))
    nz = hz - hrz * (0.22 + 0.06 * t)
    out.append((G.ellipse(cx, nz, hr * (0.16 + 0.05 * t), hr * 0.09, 24), sk_d))
    out.append((G.ellipse(cx - hr * 0.04, nz + hr * 0.05, hr * 0.06, hr * 0.03, 12), sk_l))
    if "freckles" in L["extra"] or "cheeks" in L["extra"]:
        for sx in (-1, 1):
            out.append((G.ellipse(cx + sx * hr * 0.55, nz, hr * 0.22, hr * 0.13, 24), _mix(skin, (236, 110, 110), 0.35)))
    if "freckles" in L["extra"]:
        for sx in (-1, 1):
            for fx, fz in ((0.35, 0.05), (0.5, -0.05), (0.62, 0.08), (0.45, 0.16), (0.28, -0.04)):
                out.append((G.circle(cx + sx * hr * fx, nz + hr * fz, 0.32, 8), _mix(skin, (150, 70, 30), 0.45)))
    mz = hz - hrz * (0.5 + 0.05 * t)
    mw = hr * (0.42 + 0.04 * t)
    mouth = G.ellipse(cx, mz, mw, hr * 0.2, 32).difference(G.ellipse(cx, mz + hr * 0.13, mw * 1.2, hr * 0.17, 32))
    out.append((mouth, (110, 40, 40)))
    if a >= 5:
        out.append((G.ellipse(cx, mz - hr * 0.0, mw * 0.78, hr * 0.08, 24).intersection(mouth), (250, 248, 242)))
    else:
        out.append((G.ellipse(cx, mz - hr * 0.13, mw * 0.5, hr * 0.06, 24).intersection(mouth), (226, 110, 120)))
    if "bow" in L["extra"]:
        bx, bz = cx + hr * 0.78, hz + hrz * 0.9
        out.append((unary_union([Polygon([(bx, bz), (bx - hr * 0.5, bz + hr * 0.3), (bx - hr * 0.5, bz - hr * 0.3)]).buffer(0.3),
                                 Polygon([(bx, bz), (bx + hr * 0.5, bz + hr * 0.3), (bx + hr * 0.5, bz - hr * 0.3)]).buffer(0.3)]),
                    (236, 92, 140)))
        out.append((G.circle(bx, bz, hr * 0.13, 12), (200, 60, 110)))
    return [(g.intersection(win), c) for g, c in out if g is not None and not g.is_empty]


# ---------------------------------------------------------------- tiles
def tile_shape(cx, year):
    ph = photo_h(year)
    top = H_RAIL + 2.5 + LABEL_H + 3.0 + ph + 3.5
    return G.arch_top(TILE_W, top - Z_FLOOR, cx - TILE_W / 2, Z_FLOOR, rise=TILE_W / 2, res=96)


def tile_layers(cx, kid):
    """Print layers (world x, z) + photo paste box for one tile; the birch shows round the print."""
    col = LABEL_COLOURS.get(kid.get("colour", "blue"), (52, 112, 196))
    ph = photo_h(kid["year"])
    zl = H_RAIL + 2.5
    lab = G.rrect(TILE_W - 7.0, LABEL_H, 3.0, cx - (TILE_W - 7.0) / 2, zl)
    L = [(lab, col)]
    L.append((G.text(kid["name"].upper(), "sans_bold", 6.4, cx, zl + 7.4, "center", 0.3, TILE_W - 12), (255, 255, 255)))
    L.append((G.text(str(kid["year"]), "sans_bold", 4.0, cx, zl + 2.2, "center", 0.6, TILE_W - 16),
              _mix(col, (255, 255, 255), 0.72)))
    wx, wz = cx - WIN_W / 2, zl + LABEL_H + 3.0
    win = G.arch_top(WIN_W, ph, wx, wz, rise=WIN_W / 2, res=96)
    L.append((win.buffer(1.3, join_style="round"), col))
    paste = None
    if kid.get("photo"):
        paste = (win, kid["photo"])
        L.append((win, (200, 200, 200)))
    else:
        L += portrait(kid.get("look") or "noah", age(kid["year"]), wx, wz, WIN_W, ph)
    printed = unary_union([lab, win.buffer(1.3, join_style="round")])
    return L, paste, printed


def paint(outline, layers, paste, px_mm, path=None, bg=None):
    """RGBA print (transparent = bare birch) or, with bg, an opaque texture with a birch-grain background."""
    from PIL import Image, ImageDraw, ImageOps
    from geom import polys
    x0, y0, x1, y1 = outline.bounds
    W, H = int(round((x1 - x0) * px_mm)), int(round((y1 - y0) * px_mm))

    def xy(c):
        return [((x - x0) * px_mm, (y1 - y) * px_mm) for x, y in c]

    def mask(g):
        mk = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mk)
        for p in polys(g):
            md.polygon(xy(p.exterior.coords), fill=255)
            for r in p.interiors:
                md.polygon(xy(r.coords), fill=0)
        return mk

    if bg is None:
        im = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    else:
        im = Image.new("RGBA", (W, H), bg + (255,))
        d = ImageDraw.Draw(im)
        import random
        rnd = random.Random(int(x0 * 10))
        for k in range(int(W / 3)):
            xx = rnd.uniform(0, W)
            wob = rnd.uniform(-0.04, 0.04)
            c = _mix(bg, (170, 130, 86), rnd.uniform(0.1, 0.32))
            d.line([(xx, 0), (xx + wob * H, H)], fill=c + (255,), width=max(1, int(px_mm * rnd.uniform(0.08, 0.3))))
    for g, rgb in layers:
        if g is None or g.is_empty:
            continue
        im.paste(Image.new("RGBA", (W, H), tuple(int(v) for v in rgb) + (255,)), (0, 0), mask(g))
    if paste:
        g, f = paste
        try:
            ph = Image.open(f).convert("RGBA")
            gx0, gy0, gx1, gy1 = g.bounds
            size = (max(1, int(round((gx1 - gx0) * px_mm))), max(1, int(round((gy1 - gy0) * px_mm))))
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            layer.paste(ImageOps.fit(ph, size, centering=(0.5, 0.3)), (int(round((gx0 - x0) * px_mm)), int(round((y1 - gy1) * px_mm))))
            im.paste(layer, (0, 0), mask(g))
        except Exception:
            pass
    clip = mask(outline)                       # nothing printed outside the tile
    if bg is None:
        a = im.split()[3]
        from PIL import ImageChops
        im.putalpha(ImageChops.multiply(a, clip))
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        (im if bg is None else im.convert("RGB")).save(path, dpi=(px_mm * 25.4, px_mm * 25.4))
    return im


def gang(cells, out_dir, base):
    """cells: [(label, RGBA image at PROD_DPI)]. Shelf-pack into 12 x 20 in UV beds (BED mm). Returns the
    sheet files and how many tiles fit one bed."""
    from PIL import Image, ImageDraw
    px = PROD_DPI / 25.4
    gap = int(3 * px)
    BW, BH = int(BED[0] * px), int(BED[1] * px)
    sheets, cur, x, y, row_h = [], [], gap, gap, 0
    for lab, im in cells:
        w, h = im.size
        if x + w + gap > BW:
            x, y, row_h = gap, y + row_h + gap, 0
        if y + h + gap > BH:
            sheets.append(cur)
            cur, x, y, row_h = [], gap, gap, 0
        cur.append((lab, im, x, y))
        x += w + gap
        row_h = max(row_h, h)
    if cur:
        sheets.append(cur)
    files = []
    for i, sh in enumerate(sheets):
        Wd = max(x + im.size[0] for _, im, x, _ in sh) + gap
        Hd = max(y + im.size[1] for _, im, _, y in sh) + gap
        s = Image.new("RGBA", (Wd, Hd), (255, 255, 255, 0))
        for lab, im, x, y in sh:
            s.paste(im, (x, y), im)
        d = ImageDraw.Draw(s)
        for lab, im, x, y in sh:                 # registration: hairline outline of each tile (cut guide)
            d.rectangle([x - 1, y - 1, x + im.size[0], y + im.size[1]], outline=(255, 0, 255, 255), width=1)
        f = os.path.join(out_dir, f"{base}_{i + 1}_600dpi.png")
        os.makedirs(out_dir, exist_ok=True)
        s.save(f, dpi=(PROD_DPI, PROD_DPI))
        files.append((f, Wd / px, Hd / px, len(sh)))
    return files


def tiles_per_bed():
    w = TILE_W + 3.0
    h = (tile_shape(0, THIS_YEAR - 15).bounds[3] - Z_FLOOR) + 3.0
    return int((BED[0] - 3) // w) * int((BED[1] - 3) // h)


# ---------------------------------------------------------------- rail
def keyholes():
    """Keyhole in the wall plate: 8 mm head hole, 4 mm slot up to the hanging point (z 13.5)."""
    return unary_union([unary_union([G.circle(x, 8.0, 4.0, 32), G.rect(4.0, 5.5, x - 2.0, 8.0), G.circle(x, 13.5, 2.0, 24)])
                        for x in KEY_X])


def pockets():
    """Screw-head pockets in the spacer behind each keyhole (a #6 pan head, 6.7 mm, slides from z 8 to 13.5)."""
    return unary_union([G.rrect(10.0, 15.0, 3.0, x - 5.0, 3.0) for x in KEY_X])


def posts(h):
    return [G.rect(POST_W, h, -L_RAIL / 2, 0), G.rect(POST_W, h, L_RAIL / 2 - POST_W, 0)]


def wall_plate():
    return unary_union([G.rect(L_RAIL, H_RAIL, -L_RAIL / 2, 0)] + posts(POST_H)).difference(keyholes())


def spacer():
    return unary_union([G.rect(L_RAIL, Z_FLOOR, -L_RAIL / 2, 0)] + posts(POST_H)).difference(pockets())


def title_engraving(title):
    cap = 10.0
    tw = G.text_width(title, "serif_bold", cap)
    max_w = 2 * X_IN - 70.0
    txt = G.text(title, "serif_bold", cap, 0.0, H_RAIL / 2 - cap / 2, "center", tracking=0.8, max_w=max_w)
    x0, z0, x1, z1 = txt.bounds
    hs = 9.0
    hearts = unary_union([G.heart(x0 - 12.0, (z0 + z1) / 2, hs), G.heart(x1 + 12.0, (z0 + z1) / 2, hs)])
    del tw
    return unary_union([txt, hearts])


def fascia(title):
    return G.rect(2 * X_IN, H_RAIL, -X_IN, 0), title_engraving(title)


def end_cap():
    """Heart-topped post (walnut 6.4), drawn for the LEFT end; the right one is the same part."""
    x0 = -L_RAIL / 2
    hc = G.heart(x0 + POST_W / 2, POST_H + 9.0, 30.0)
    g = unary_union([G.rrect(POST_W, POST_H + 2.0, 2.0, x0, 0), hc.buffer(0)])
    g = g.buffer(0.6, join_style="round").buffer(-0.6, join_style="round").simplify(0.02)
    return max(G.polys(g), key=lambda p: p.area)


# ---------------------------------------------------------------- costing (costing.py rates, same method as senior-story-trophy)
RATE_ALIAS = {TILE_MAT: "birch_3"}
HW_COST, BOX_COST = 1.60, 7.00     # 2 screws + 2 anchors + glue sachet; long kit box ~52 x 17 x 4 cm
ADDON_BOX = 1.50                   # rigid mailer + backing card for an add-on tile
ADDON_PRICE = 16                   # market: $12-19 per add-on name tile on Etsy


def cost(parts, price, n=10, layouts_per_order=None):
    """Unit cost at costing.py rates. UV setup $50 per layout shared by the orders on one bed
    (layouts_per_order = this order's share of a bed), or costing.py's spread over n kits."""
    by_route, mats = {}, {}
    for p in parts:
        route, sqft, cut_rate = costing.RATES[RATE_ALIAS.get(p.material, p.material)][:3]
        route = "Ponoko" if p.material.startswith("walnut") else route
        x0, y0, x1, y1 = p.shape.bounds
        mat = (x1 - x0) / 25.4 * (y1 - y0) / 25.4 / 144 * costing.WASTE * sqft
        cut = (p.shape.boundary.length / 25.4) * cut_rate
        eng = costing.engrave_sqin(p.engrave) * costing.ENGRAVE_PER_SQIN
        uv = (p.photo.area / 92903.04 * costing.UV_SQFT) if p.photo is not None else 0.0
        by_route[route] = by_route.get(route, 0.0) + p.qty * (mat + cut + eng + uv)
        mats.setdefault(route, set()).add(p.material)
    tot = 0.0
    for route, v in by_route.items():
        mn = costing.ROUTE_MIN["Pololu"] + costing.ROUTE_MIN_EXTRA_MAT.get("Pololu", 0.0) * (len(mats[route]) - 1)
        tot += max(v * n, mn)
    setup = costing.UV_SETUP * layouts_per_order if layouts_per_order is not None else costing.UV_SETUP / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    unit = tot / n + setup + HW_COST + BOX_COST + fee
    return unit, (price - unit) / price, by_route


def addon_cost(price=ADDON_PRICE, kid=None):
    """One add-on tile, cut + printed in the weekly gang run (a full bed of tiles_per_bed() tiles)."""
    kid = kid or KIDS[-1]
    sh = tile_shape(0, kid["year"])
    _, _, printed = tile_layers(0, kid)
    route, sqft, cut_rate = costing.RATES["birch_3"][:3]
    x0, y0, x1, y1 = sh.bounds
    mat = (x1 - x0) / 25.4 * (y1 - y0) / 25.4 / 144 * costing.WASTE * sqft
    cut = sh.boundary.length / 25.4 * cut_rate
    uv = printed.area / 92903.04 * costing.UV_SQFT
    setup = costing.UV_SETUP / tiles_per_bed()
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    unit = mat + cut + uv + setup + ADDON_BOX + fee
    return unit, (price - unit) / price


PRICE = 129
PHOTO_NOTE = ("RENDER PHOTOS: hand-drawn flat placeholder portraits of 6 fictional grandchildren (shapely geometry: "
              "EMMA 2011 long brown hair + cardigan, MARCUS 2013 short hair + teal polo, SOFIA 2015 curls + purple "
              "glasses, LIAM 2017 ginger + freckles + hoodie, AIKO 2020 black bob + bow, NOAH 2023 toddler in striped "
              "overalls), varied skin tones. Codex image generation was not used (round 15 rule: no Codex, no API). "
              "For a real-looking render, put EMMA.png ... NOAH.png in art/grandparents-brag-board/photos/ and re-run; "
              "build() pastes them into the arched windows automatically.")


def default_photos():
    return _find_photos(ART_PHOTOS)


def _find_photos(folder):
    out = {}
    if not folder or not os.path.isdir(folder):
        return out
    for f in os.listdir(folder):
        if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            out[os.path.splitext(f)[0].strip().upper()] = os.path.join(folder, f)
    return out


# ---------------------------------------------------------------- product
def build(title=TITLE, kids=None, photos=None, prod_dir=None, tex=True, slots=None):
    kids = [dict(k) for k in (kids or KIDS)][:SLOTS]
    photos = default_photos() if photos is None else photos
    for i, k in enumerate(kids):
        k.setdefault("colour", COLOUR_CYCLE[i % len(COLOUR_CYCLE)])
        k["photo"] = k.get("photo") or photos.get(k["name"].upper())
    n = len(kids)
    first = (SLOTS - n) // 2 if slots is None else slots
    fas_shape, fas_eng = fascia(title)
    parts = [
        Part("wall_plate", "birch_3", wall_plate(), poses=[upright(0, Y_WALL, 0)],
             note="Back layer against the wall: 2 keyhole slots 300 mm apart, end posts. Groove back wall"),
        Part("spacer", "walnut_3", spacer(), poses=[upright(0, Y_SPC, 0)],
             note=f"Middle layer: {Z_FLOOR:.0f} mm bar = groove floor, full-height end posts close the groove; "
                  "2 pockets hold the screw heads. Its 3.2 mm thickness IS the groove width"),
        Part("fascia", "walnut_3", fas_shape, engrave=fas_eng, poses=[upright(0, Y_FAS, 0)],
             note=f"Front layer between the posts, engraved \"{title}\"; its top {H_RAIL - Z_FLOOR:.0f} mm is the "
                  "groove's front wall"),
        Part("end_cap", "walnut_6", end_cap(), poses=[upright(0, Y_FAS, 0), upright(L_RAIL - POST_W, Y_FAS, 0)],
             note="Heart-topped end cap x 2, glued on the spacer's end posts (3.2 mm proud of the fascia)"),
    ]
    prims = []
    for i, k in enumerate(kids):
        cx = slot_cx(first + i)
        sh = tile_shape(cx, k["year"])
        layers, paste, printed = tile_layers(cx, k)
        nm = f"tile_{i + 1}_{''.join(c for c in k['name'].lower() if c.isalnum())[:12]}"
        prims.append((nm, sh, layers, paste))
        parts.append(Part(nm, TILE_MAT, sh, photo=printed, poses=[upright(0, Y_TILE, 0)],
                          note=f"{k['name']} ({k['year']}) photo tile, UV printed (ganged layout); drops into the groove"))
    prod_dir = prod_dir or os.path.join(ROOT, "06_Production_Files", SLUG, "uv_print")
    meta = {"uv": {}, "tints": {}}
    cells = []
    for nm, sh, layers, paste in prims:
        if tex:
            paint(sh, layers, paste, TEX_PX_MM, os.path.join(UVDIR, f"{nm}.png"), bg=BIRCH)
            meta["uv"][nm] = {"file": f"{nm}.png", "bounds": list(sh.bounds), "trans": 0.0}
        cells.append((nm, paint(sh, layers, paste, PROD_DPI / 25.4)))
    sheets = gang(cells, prod_dir, "tiles_ganged")
    if tex:
        os.makedirs(UVDIR, exist_ok=True)
        json.dump(meta, open(os.path.join(UVDIR, "post.json"), "w", encoding="utf-8"), indent=1)
    return parts, sheets, kids


def make_product():
    parts, sheets, kids = build()
    tpb = tiles_per_bed()
    share = len(kids) / tpb
    cg, mg, routes = cost(parts, PRICE, 10, share)
    c10, m10, _ = cost(parts, PRICE, 10)
    c1, m1, _ = cost(parts, PRICE, 10, 1.0)
    p50 = next(p for p in range(60, 400) if cost(parts, p, 10, share)[1] >= 0.5)
    a_c, a_m = addon_cost()
    a50 = next(p for p in range(6, 60) if addon_cost(p)[1] >= 0.5)
    rail_only = [p for p in parts if not p.name.startswith("tile")]
    rc, rm, _ = cost(rail_only, 59, 10, 0)
    route_txt = ", ".join(f"{k} ${v:.2f}" for k, v in routes.items())
    H = max(p.shape.bounds[3] for p in parts)
    D = 2 * TB + TE
    gang_txt = "; ".join(f"{os.path.basename(f)} {w:.0f} x {h:.0f} mm ({n} tiles)" for f, w, h, n in sheets)
    summary = (f"Wall-mounted grandchildren photo rail, {L_RAIL:.0f} x {D:.1f} x {H:.0f} mm "
               f"({L_RAIL / 25.4:.1f} x {D / 25.4:.1f} x {H / 25.4:.1f} in). A walnut rail engraved \"{TITLE}\" with "
               f"heart-topped end caps; {len(kids)} UV-printed birch photo tiles (one per grandchild: arched "
               f"{WIN_W:.0f} x {PH_MIN:.0f}-{PH_MAX:.0f} mm photo, name and birth year) stand in its groove, lined up "
               f"oldest to youngest and taller with age. The groove holds {SLOTS} tiles: room for new grandkids "
               f"(add-on tiles sold separately).")
    hardware = [
        "2 x #6 x 1-1/4 in pan-head wood screws (head 6.7 mm) + 2 x #6 plastic drywall anchors",
        "Wood glue (Titebond II), 5 ml sachet - the 3 rail layers and the 2 end caps",
    ]
    assembly = [
        "Glue the rail: spread a thin film of glue on the back of the spacer (the layer with the low bar and 2 "
        "small pockets) and press it onto the wall plate (the layer with 2 keyhole slots), ends and bottom edges "
        "flush. The pockets must sit over the keyholes.",
        "Glue the engraved fascia onto the spacer's low bar between the two end posts, bottom edges flush. Wipe "
        "any glue that squeezes up into the groove at once (a folded paper towel run along it). Do not glue the "
        "tiles.",
        "Glue a heart end cap onto each end post, bottom edges flush. Weigh the rail flat on a table for 1 hour.",
        "Hang it: mark two points 300 mm apart on a level line, drill and fit the anchors, and drive the screws "
        "in until the heads stand 3.5 mm off the wall. Slip the keyholes over the heads and push the rail down "
        "5 mm; it locks against the wall.",
        "Peel the film off the photo tiles and drop each into the groove from the top, oldest on the left. Slide "
        "them along to space them evenly. New grandchild? Order an add-on tile and drop it in the free space.",
    ]
    fulfil = (
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who |\n|---|---|\n"
        "| Cut the walnut 3.2 spacer and fascia (engrave the title on the fascia) and the 2 walnut 6.4 end caps | Ponoko |\n"
        "| Cut the hidden birch 3 wall plate | Pololu |\n"
        f"| Cut the birch tiles and UV print them from the ganged layout ({gang_txt}; a 12 x 20 in bed takes "
        f"{tpb} tiles = 3 orders + 2 add-ons) | Pololu |\n"
        "| Screws, anchors, glue sachet | Hardware supplier, drop-shipped to the packer |\n"
        "| Per order: title + names + years + photos -> `python kit_grandparents_brag_board.py --csv orders.csv` | "
        "Andrew (about 5 minutes, checking photo crops) |\n"
        "| Add-on tiles: collect the week's orders -> `--addon addons.csv` -> one ganged bed to Pololu, tiles "
        "mailed flat in a rigid mailer | Andrew (weekly batch) + Pololu |\n"
        "| Glue 3 layers + 2 caps, hang on 2 screws, drop in the tiles (about 15 minutes + 1 h glue) | Customer |\n\n"
        "Still needs Andrew's hands: collecting the photos and checking the crops (remove with an upload form that "
        "crops each photo face-centred into the arch and writes the CSV), and batching add-on orders weekly "
        "(a fixed weekly print day keeps the $50 setup shared). Two vendors meet at the packer: Ponoko (walnut "
        "spacer, fascia, caps) and Pololu (hidden birch wall plate, printed tiles); an add-on order touches Pololu only.")
    addon_table = (
        "ADD-ON TILE PRODUCT (separate listing, the repeat purchase): \"Brag Board grandchild tile\", one UV-printed "
        f"birch tile with photo + name + birth year, made to match the rail (same {TILE_W:.0f} mm width, height from "
        f"the birth year). PRICE TABLE: single tile ${ADDON_PRICE} (market $12-19); 2 tiles ${2 * ADDON_PRICE - 4}; "
        f"rail + 6 tiles ${PRICE}; extra tiles at checkout with the rail ${ADDON_PRICE - 2} each. "
        f"Add-on cost at costing.py rates, printed in the weekly gang run ({tpb} tiles share one $50 setup = "
        f"${costing.UV_SETUP / tpb:.2f}/tile) + ${ADDON_BOX:.2f} rigid mailer + card fee: ${a_c:.2f} -> margin "
        f"{a_m * 100:.0f}% at ${ADDON_PRICE} (50% needs ${a50}); a lone tile on its own $50 layout loses money, so "
        "never print add-ons one at a time. Customer pays shipping (letter-size rigid mailer). The rail holds "
        f"{SLOTS} tiles; family number 9+ needs a second rail (decision for Andrew: sell a plain 'extension rail' "
        f"without title, rail-only cost ${rc:.2f}).")
    return Product(
        SLUG, "Grandparents' Brag Board", PRICE, "home", summary, parts,
        camera="wall", stand="wall", priority=1, hardware=hardware, assembly=assembly,
        sample_text=f"{TITLE} / " + " / ".join(f"{k['name']} {k['year']}" for k in kids),
        personalization=("Title line (default \"GRANDMA & GRANDPA'S BRAG BOARD\"; e.g. \"NANA & POP'S BRAG BOARD\", up "
                         "to ~34 characters), 1-8 grandchildren: first name (up to ~8 letters at full size), birth "
                         "year, label colour (" + ", ".join(LABEL_COLOURS) + ") and one head-and-shoulders photo each "
                         "(any size, cropped automatically into the arch). CSV batch: python "
                         "kit_grandparents_brag_board.py --csv orders.csv (order_id, title, names, years, colours, "
                         "photos); add-on tiles: --addon addons.csv (order_id, name, year, colour, photo)."),
        process_notes=(
            "Built 2026-10-30 from the written concept (round 15 #207, no image). REPEAT-PURCHASE design: the rail is "
            "the gift, every new grandchild is a later add-on tile. "
            "STRUCTURE: the rail is a 3-layer laminate (birch 3 wall plate with 2 keyholes, hidden behind the fascia / spacer whose low bar "
            "is the groove floor and whose full-height end posts close the groove / engraved fascia) glued by the "
            "customer, with 2 heart-topped walnut 6.4 end caps glued on the posts. GROOVE: 3.2 mm wide (the spacer's "
            f"own thickness), {H_RAIL - Z_FLOOR:.0f} mm deep, {2 * X_IN:.0f} mm long; holds {SLOTS} tiles at "
            f"{PITCH:.0f} mm pitch. TOLERANCE: Ponoko walnut 3.2 +/-0.15 mm vs Pololu 3 mm birch +/-0.1 mm -> 0.2 mm "
            "nominal play (0 to 0.45 worst case); at 16 mm depth a tile leans at most ~1 degree and cannot tip out, "
            "and it lifts out freely to rearrange. If a birch batch measures over 3.1 mm, ask Pololu to sand-skim "
            "or switch tiles to 3 mm white acrylic (UV print looks the same, no grain). TEST CUT the groove fit "
            "first. MOUNTING: 2 keyholes 300 mm apart in the wall plate; the #6 pan heads sit in pockets in the "
            "spacer (3.2 mm deep for a ~2.4 mm head), so the rail hangs flat and lifts off. DEPTH: wall plate, "
            "tiles 3 mm off the wall, fascia in front of the tile feet, end caps 3.2 mm proud; tile heights grow "
            "with age (the line-up silhouette). PHOTOS are the hero: arched windows "
            f"{WIN_W:.0f} mm wide x {PH_MIN:.0f} (toddler) to {PH_MAX:.0f} mm tall. "
            "VENDOR SPLIT: Ponoko cuts + engraves the walnut (spacer + fascia 3.2, 2 end caps 6.4); Pololu cuts the "
            "hidden birch wall plate and the birch tiles and UV prints them from one ganged layout per order (or, better, a shared bed). "
            f"COST (costing.py rates, batch 10, ${HW_COST:.2f} hardware, ${BOX_COST:.2f} long kit box, card fee): "
            f"variable {route_txt}. UV setup $50 per bed shared by tiles ({len(kids)} of {tpb} on a bed) -> unit "
            f"${cg:.2f}, MARGIN {mg * 100:.1f}% at ${PRICE}; costing.py's spread over 10 -> ${c10:.2f} "
            f"({m10 * 100:.1f}%); a lone order on its own layout ${c1:.2f} ({m1 * 100:.1f}%). 50% needs ${p50} "
            "(ganged). Market for rail + 6 tiles: $79-129, so the price sits at the top of the range. The cost is "
            "cut length at the per-inch rates (three 0.5 m rail layers + 6 tile outlines) and the engraved title. "
            "Price is a guess for Andrew to decide. " + addon_table + " "
            "FONTS (geom.FONTS keys, licence swap pending): title Georgia Bold (`serif_bold`), names Arial Bold "
            "(`sans_bold`); hearts are own geometry. " + PHOTO_NOTE + " "
            "NEEDS A TEST CUT: tile fit in the 3.2 mm groove (snug, not stiff), keyhole/pocket with a real #6 pan "
            "head, flatness of the glued 3-layer rail." + fulfil),
    )


@product
def grandparents_brag_board():
    return make_product()


# ---------------------------------------------------------------- CSV batch
def _split(s):
    return [x.strip() for x in (s or "").split(";") if x.strip()]


def run_csv(path, name=None):
    import csv
    import r12_corp as R
    rows = R.read_csv(path)
    bname = name or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(ROOT, "06_Production_Files", SLUG, "batch", bname)
    os.makedirs(out, exist_ok=True)
    man, all_cells = [], []
    for i, r in enumerate(rows, 1):
        rec = {"row": i, "order_id": r.get("order_id", ""), "title": r.get("title", "") or TITLE, "files": "",
               "tiles": 0, "photos": 0, "status": ""}
        try:
            names, years, cols = _split(r.get("names")), _split(r.get("years")), _split(r.get("colours"))
            if not names or len(names) != len(years):
                raise ValueError("names and years must have the same number of entries")
            if len(names) > SLOTS:
                raise ValueError(f"{len(names)} grandchildren > {SLOTS} slots (needs an extension rail)")
            kids = [dict(name=n.upper(), year=int(y), colour=(cols[j].lower() if j < len(cols) else COLOUR_CYCLE[j % 10]))
                    for j, (n, y) in enumerate(zip(names, years))]
            kids.sort(key=lambda k: k["year"])
            photos = _find_photos(r.get("photos", ""))
            oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
            d = os.path.join(out, f"{oid}_{R.tag(names[0])[:20]}")
            parts, sheets, kk = build(rec["title"].upper(), kids, photos, prod_dir=d, tex=False)
            for p in parts:
                if p.name == "fascia":
                    R.write_part_files(p, d, p.name, f"{SLUG} - fascia - {rec['title']} - {model.MATERIALS[p.material]['label']}")
                if p.name.startswith("tile_"):
                    R.write_part_files(p, d, p.name, f"{SLUG} - {p.name} - {model.MATERIALS[p.material]['label']}")
            n_ph = sum(1 for k in kk if k.get("photo"))
            rec.update(files=os.path.basename(d), tiles=len(kk), photos=n_ph,
                       status="OK" if n_ph == len(kk) else f"CHECK: {len(kk) - n_ph} photo(s) missing")
        except Exception as e:   # noqa: BLE001
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:5]:6} {rec['files'] or '-':40} {rec['title']}")
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    del all_cells
    print("->", out)
    return man


def run_addon(path, name=None):
    """Weekly add-on run: every add-on tile in the CSV on shared ganged beds + one cut file per tile."""
    import csv
    import r12_corp as R
    rows = R.read_csv(path)
    bname = name or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(ROOT, "06_Production_Files", SLUG, "addon", bname)
    os.makedirs(out, exist_ok=True)
    cells, man = [], []
    for i, r in enumerate(rows, 1):
        rec = {"row": i, "order_id": r.get("order_id", ""), "name": r.get("name", ""), "year": r.get("year", ""),
               "file": "", "status": ""}
        try:
            kid = dict(name=r["name"].upper(), year=int(r["year"]), colour=(r.get("colour") or "blue").lower(),
                       photo=r.get("photo") or None)
            sh = tile_shape(0, kid["year"])
            layers, paste, printed = tile_layers(0, kid)
            oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
            base = f"{oid}_{R.tag(kid['name'])}"
            cells.append((base, paint(sh, layers, paste, PROD_DPI / 25.4)))
            R.write_part_files(Part(base, TILE_MAT, sh, photo=printed), out, base, f"{SLUG} add-on tile - {kid['name']} {kid['year']}")
            rec.update(file=base, status="OK" if kid["photo"] else "CHECK: no photo (placeholder grey)")
        except Exception as e:   # noqa: BLE001
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
    sheets = gang(cells, out, "addon_ganged") if cells else []
    with open(os.path.join(out, "addon_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    for f, w_, h_, n in sheets:
        print(f"bed {os.path.basename(f)}: {n} tiles, {w_:.0f} x {h_:.0f} mm")
    print("->", out)
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Grandparents' brag board: personalised files per CSV row")
    ap.add_argument("--csv", help="columns order_id, title, names, years [, colours, photos]")
    ap.add_argument("--addon", help="columns order_id, name, year [, colour, photo]")
    ap.add_argument("--name", default=None, help="batch folder name")
    ap.add_argument("--cost", action="store_true", help="print the cost estimate")
    a = ap.parse_args()
    if a.cost:
        parts, sheets, kids = build(tex=False, prod_dir=os.path.join(HERE, "__pycache__", "_bb_cost"))
        share = len(kids) / tiles_per_bed()
        for lay in (share, None, 1.0):
            c, m, r = cost(parts, PRICE, 10, lay)
            print(f"setup share={lay}: unit ${c:.2f} margin {m * 100:.1f}%  {r}")
        print("tiles per bed", tiles_per_bed(), "add-on", addon_cost())
    elif a.csv:
        man = run_csv(a.csv, a.name)
        sys.exit(0 if all(m["status"].startswith(("OK", "CHECK")) for m in man) else 1)
    elif a.addon:
        man = run_addon(a.addon, a.name)
        sys.exit(0 if all(m["status"].startswith(("OK", "CHECK")) for m in man) else 1)
    else:
        ap.print_help()
