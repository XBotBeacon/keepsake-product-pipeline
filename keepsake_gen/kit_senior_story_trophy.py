"""Advanced flat-pack kit: Senior Story trophy v2, "the climb to graduation" (round 15 #201).

Concept (09_Ideabook/concepts/round15/PROMPT.md #201, written, no image): a graduation trophy, big cut-out
"2027" in school-colour acrylic (navy and gold mirror) on a walnut base, 13 school photos of the same student
K -> 12 labelled "K" to "12", base engraved "JAYDEN BROOKS — CLASS OF 2027".
v1 (photo rainbow on a clear arch, _replaced/kit_senior_story_trophy_v1.py) was rejected by Andrew as
"lame": tiny photos on an empty clear arch, flat. v2 makes the photos the hero:

  * A walnut staircase of 13 rising steps, K at the bottom left to 12 at the top right. It is a laminated
    stair wall: walnut 3.2 front fascia + walnut 3.2 slot layer (a notch at every tread) + birch 3 back,
    glued by the customer, standing in a walnut 6.4 base slab.
  * On every tread stands its own photo tile (white acrylic 3 mm, UV printed: the school photo + a navy
    grade foot "K" .. "12"), tab dropped into the tread's notch. The tiles grow step by step like the child.
  * In front of the high end of the stairs: the big "2027", school-colour digits on a gold-mirror rim layer
    that carries a gold-mirror mortarboard on the last digit. The base front is engraved with the name line.
  * Print: the 13 tiles are small separate parts, so they are printed as ONE ganged layout
    (uv_print/tiles_ganged_600dpi.png, about 265 x 165 mm): 3 orders share one 12 x 20 in UV bed and its
    $50 setup.

World: X right, -Y = front, Z up, mm. Upright parts are drawn in world (x, z) and posed upright(0, y_back, 0).

Personalisation: NAME, YEAR, school colours, 13 photos. CSV batch:
    python kit_senior_story_trophy.py --csv seniors.csv [--name may-2027]
        columns: name, year [, primary, accent, photos, order_id]; photos = folder with K.png/jpg, 1 .. 12

Blender (UV textures on the tiles, school-colour tint, re-render, GLB):
    blender -b --factory-startup --python blender_build.py -- --no-render senior-story-trophy
    blender -b --factory-startup --python fixkit_post.py -- --samples 64 senior-story-trophy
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
from builders import flat, upright
from model import SLOT_CLEARANCE, Part, Product
from products import product

SLUG = "senior-story-trophy"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
UVDIR = os.path.join(ROOT, "05_3D_Models", SLUG, "uv")
ART_PHOTOS = os.path.join(HERE, "art", SLUG, "photos")

# Ponoko 3 mm stock colours offered as "school colours": name -> (material key, label, render key,
# print sRGB, Blender linear colour for the tint, roughness, coat)
COLOURS = {
    "navy":   ("acrylic_navy_3", "Cast acrylic, opaque blue 3 mm (Ponoko stock colour; school colour \"navy\")",
               "navy", (22, 38, 92), (0.006, 0.016, 0.075), 0.15, 0.5),
    "gold":   ("acrylic_gold_3", "Mirror acrylic, gold 3 mm (Ponoko stock colour)",
               "gold_mirror", (201, 156, 58), None, 0.08, 0.0),
    "red":    ("acrylic_red_3", "Cast acrylic, red 3 mm (Ponoko stock colour)",
               "burgundy_photo", (178, 30, 40), (0.45, 0.02, 0.03), 0.12, 0.5),
    "black":  ("acrylic_black_3", "Cast acrylic, black 3 mm (Ponoko stock colour)",
               "black_metal", (25, 25, 28), (0.008, 0.008, 0.01), 0.12, 0.5),
    "green":  ("acrylic_green_3", "Cast acrylic, green 3 mm (Ponoko stock colour)",
               "forest_photo", (20, 100, 55), (0.01, 0.12, 0.04), 0.12, 0.5),
    "purple": ("acrylic_purple_3", "Cast acrylic, purple 3 mm (Ponoko stock colour)",
               "navy", (84, 40, 130), (0.08, 0.02, 0.22), 0.12, 0.5),
    "orange": ("acrylic_orange_3", "Cast acrylic, orange 3 mm (Ponoko stock colour)",
               "ochre_photo", (230, 110, 25), (0.75, 0.16, 0.01), 0.12, 0.5),
    "white":  ("acrylic_white_3", "Cast acrylic, white 3 mm",
               "cream", (245, 245, 240), (0.85, 0.85, 0.82), 0.15, 0.3),
}
for _n, (_k, _lab, _r, *_x) in COLOURS.items():
    model.MATERIALS.setdefault(_k, dict(t=3.0, label=_lab, render=_r, laser=True))
TILE_MAT = "acrylic_white_3_uvtile"
model.MATERIALS.setdefault(TILE_MAT, dict(
    t=3.0, label="Cast acrylic, white 3 mm, UV colour printed on the front (Pololu, ganged layout)",
    render="cream", laser=True))
G.FONTS.setdefault("slab_xb", "ROCKEB.TTF")   # Rockwell Extra Bold, same key as kit_flip_scoreboard (licence swap pending)

# ---------------------------------------------------------------- customer data (exact concept text)
NAME = "JAYDEN BROOKS"
YEAR = "2027"
PRIMARY, ACCENT = "navy", "gold"
GRADES = ["K"] + [str(i) for i in range(1, 13)]

# ---------------------------------------------------------------- sizes
C = SLOT_CLEARANCE
FELT = 3.0
TW, T3 = 6.4, 3.2                       # walnut 6.4 base, walnut 3.2 stair layers
TB3, TA = 3.0, 3.0                      # birch back layer, acrylic
ZB = FELT + TW                          # top of the base slab
N = 13
P = 37.0                                # tread length (x pitch)
R = 9.5                                 # riser height
BAND = 14.0                             # stair wall below the first tread
X0 = -N * P / 2
NOTCH_D = 8.0                           # tile tab depth into the tread notch
TILE_W = 33.0
TILE_TAB = 19.0
FOOT_H = 10.0                           # printed grade foot under each photo
PH0, PH1 = 46.0, 58.0                   # photo height K .. 12 (the tiles grow)
BASE_W, BASE_D = N * P + 22.0, 92.0
Y_FAS = 0.0                             # back face of the walnut fascia (front face at -3.2)
Y_SLOT = Y_FAS + T3                     # back face of the slot layer
Y_BACK = Y_SLOT + TB3                   # back face of the birch back layer
WALL_T = T3 + T3 + TB3
Y_NUM = -24.0                           # back face of the gold rim layer
Y_TEXT = -40.0
BASE_Y0 = -BASE_D / 2 - 8.0             # base front edge
NUM_W = 204.0
NUM_RIM = 4.0
NUM_BAR = 7.0
WALL_TABS = (-180.0, 0.0, 180.0)
WALL_TAB_W = 40.0
NUM_TAB_W = 26.0
TEX_PX_MM = 12.0
PROD_DPI = 600

SKIN, SKIN_SH, HAIR, FEAT = (150, 101, 72), (128, 84, 58), (32, 22, 18), (52, 30, 22)
BACKDROPS = [(70, 112, 170), (112, 118, 132), (40, 118, 128), (88, 74, 140), (66, 104, 150), (120, 92, 76),
             (54, 92, 140), (96, 110, 120), (36, 70, 110), (84, 120, 150), (70, 80, 96), (60, 60, 70),
             (40, 46, 62)]
SHIRTS = [(214, 50, 46), (40, 150, 80), (240, 196, 40), (40, 90, 190), (235, 120, 30), (150, 40, 60),
          (90, 90, 100), (30, 30, 34), (22, 38, 92), (200, 200, 205), (110, 30, 40), (40, 60, 50),
          (24, 24, 28)]


def colours(primary=PRIMARY, accent=ACCENT):
    return COLOURS[primary], COLOURS[accent]


def step_top(k):
    return ZB + BAND + k * R


def step_cx(k):
    return X0 + (k + 0.5) * P


def photo_h(k):
    return PH0 + (PH1 - PH0) * k / (N - 1)


def _mix(c, d, t):
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c, d))


def _egg(cx, cz, rx, rz, chin=0.78, n=72):
    """Face outline: wider at the cheeks, narrower toward the chin."""
    pts = []
    for j in range(n):
        t = 2 * math.pi * j / n
        s = math.sin(t)
        k = 1.0 if s >= 0 else (1.0 - (1.0 - chin) * (-s) ** 1.4)
        pts.append((cx + rx * math.cos(t) * k, cz + rz * s))
    return Polygon(pts)


# school-photo backdrops (light centre, dark edge) and outfits per grade:
# (main colour, collar style) collar: None | "crew" | "polo" | "hood" | "shirt" | "sweater" | "suit"
BACKDROPS2 = [(78, 120, 178), (88, 128, 182), (70, 112, 168), (92, 118, 168), (74, 122, 176), (84, 112, 160),
              (66, 108, 164), (90, 124, 172), (60, 100, 156), (82, 118, 170), (72, 110, 160), (64, 98, 150),
              (52, 82, 132)]
OUTFITS = [((206, 44, 42), "crew"), ((46, 140, 74), "crew"), ((236, 196, 52), "stripe"), ((44, 92, 186), "polo"),
           ((232, 120, 36), "crew"), ((196, 40, 48), "stripe"), ((120, 124, 132), "hood"), ((28, 28, 32), "crew"),
           ((26, 40, 88), "hood"), ((236, 236, 240), "shirt"), ((120, 30, 42), "sweater"),
           ((38, 66, 50), "sweater"), ((22, 22, 26), "suit")]
SKIN2 = (141, 92, 62)
SKIN_LIGHT = (163, 112, 78)
SKIN_DARK = (112, 70, 46)
HAIR2 = (26, 19, 16)
LIP = (118, 66, 54)


def portrait(i, x0, z0, w, h):
    """Stylised school portrait for grade index i (0 = K): the same boy every year. Mottled studio
    backdrop, shaded egg-shaped face, brows, eyes with whites and irises, nose shadow, lips, ears, a
    short haircut that changes with age and that year's outfit. The head gets smaller in the frame and
    the face longer as he grows."""
    a = i / 12.0
    rect = box(x0, z0, x0 + w, z0 + h)
    cx = x0 + w / 2
    L = []
    bg = BACKDROPS2[i]
    L.append((rect, _mix(bg, (20, 30, 50), 0.35)))
    for k, s in enumerate((1.25, 1.0, 0.8, 0.62, 0.45)):            # radial studio glow behind the head
        L.append((G.ellipse(cx - w * 0.06, z0 + h * 0.6, w * s * 0.62, h * s * 0.5, 64).intersection(rect),
                  _mix(_mix(bg, (20, 30, 50), 0.35), _mix(bg, (235, 240, 250), 0.35), (k + 1) / 5)))
    # head geometry (head shrinks relative to the frame, face lengthens)
    hr = w * (0.235 - 0.04 * a)
    hz = z0 + h * (0.56 + 0.02 * a)
    hrz = hr * (1.22 + 0.16 * a)
    # shoulders / outfit
    col, style = OUTFITS[i]
    sh_rx = w * (0.44 + 0.12 * a)
    sh_top = hz - hrz * (1.25 + 0.05 * a)
    shoulders = unary_union([G.ellipse(cx, sh_top - h * 0.16, sh_rx, h * 0.2, 64),
                             box(cx - sh_rx, z0 - 1, cx + sh_rx, sh_top - h * 0.16)]).intersection(rect)
    neck_w = hr * (0.72 + 0.22 * a)
    neck = box(cx - neck_w / 2, sh_top - h * 0.05, cx + neck_w / 2, hz - hrz * 0.5)
    L.append((neck, SKIN_DARK))
    L.append((G.ellipse(cx, sh_top - h * 0.02, neck_w * 0.55, h * 0.03, 32), _mix(SKIN_DARK, (0, 0, 0), 0.25)))
    L.append((shoulders, col))
    L.append((shoulders.intersection(box(cx + sh_rx * 0.35, z0, x0 + w, z0 + h)), _mix(col, (0, 0, 0), 0.22)))
    nb = sh_top - h * 0.03                                           # neckline height
    if style == "crew":
        L.append((G.ellipse(cx, nb, neck_w * 0.62, h * 0.035, 32).difference(
            G.ellipse(cx, nb + h * 0.006, neck_w * 0.5, h * 0.026, 32)), _mix(col, (255, 255, 255), 0.18)))
    elif style == "stripe":
        stripes = unary_union([box(x0, nb - h * (0.06 + 0.07 * j), x0 + w, nb - h * (0.06 + 0.07 * j) + h * 0.03)
                               for j in range(6)])
        L.append((stripes.intersection(shoulders), (246, 244, 236)))
    elif style == "polo":
        L += [(Polygon([(cx - neck_w * 0.9, nb + 0.4), (cx, nb - h * 0.06), (cx - neck_w * 0.2, nb + h * 0.02)]),
               _mix(col, (255, 255, 255), 0.15)),
              (Polygon([(cx + neck_w * 0.9, nb + 0.4), (cx, nb - h * 0.06), (cx + neck_w * 0.2, nb + h * 0.02)]),
               _mix(col, (255, 255, 255), 0.15))]
    elif style == "hood":
        L.append((G.ellipse(cx, nb - h * 0.01, neck_w * 1.15, h * 0.05, 32).difference(
            G.ellipse(cx, nb + h * 0.005, neck_w * 0.65, h * 0.03, 32)), _mix(col, (0, 0, 0), 0.25)))
        L.append((LineString([(cx - neck_w * 0.3, nb - h * 0.04), (cx - neck_w * 0.35, nb - h * 0.16)]).buffer(0.25)
                  .union(LineString([(cx + neck_w * 0.3, nb - h * 0.04), (cx + neck_w * 0.35, nb - h * 0.16)]).buffer(0.25)),
                  (230, 230, 230)))
    elif style in ("shirt", "sweater", "suit"):
        shirt = (244, 244, 246)
        if style != "shirt":
            v = Polygon([(cx - neck_w * 0.75, nb + 0.5), (cx + neck_w * 0.75, nb + 0.5), (cx, nb - h * 0.13)])
            L.append((v.intersection(shoulders), shirt))
        L += [(Polygon([(cx - neck_w * 0.8, nb + 0.6), (cx - 0.15, nb - h * 0.05), (cx - neck_w * 0.95, nb - h * 0.035)]),
               shirt if style != "shirt" else (226, 226, 230)),
              (Polygon([(cx + neck_w * 0.8, nb + 0.6), (cx + 0.15, nb - h * 0.05), (cx + neck_w * 0.95, nb - h * 0.035)]),
               shirt if style != "shirt" else (226, 226, 230))]
        if style == "suit":
            tie = Polygon([(cx - 0.6, nb - h * 0.04), (cx + 0.6, nb - h * 0.04), (cx + 1.0, nb - h * 0.15),
                           (cx, nb - h * 0.19), (cx - 1.0, nb - h * 0.15)])
            L.append((tie, (24, 40, 96)))
            L.append((G.circle(cx, nb - h * 0.035, 0.75, 16), (30, 48, 110)))
            for sx in (-1, 1):
                lap = Polygon([(cx + sx * neck_w * 0.85, nb + 0.5), (cx + sx * neck_w * 0.2, nb - h * 0.16),
                               (cx + sx * sh_rx * 0.55, z0 - 1), (cx + sx * sh_rx, z0 - 1), (cx + sx * sh_rx, nb)])
                L.append((lap.intersection(shoulders), (12, 12, 15)))
    # ears
    for sx in (-1, 1):
        L.append((G.ellipse(cx + sx * hr * 0.97, hz - hrz * 0.05, hr * 0.17, hr * 0.27, 24), SKIN_DARK))
        L.append((G.ellipse(cx + sx * hr * 0.99, hz - hrz * 0.05, hr * 0.08, hr * 0.15, 16), _mix(SKIN_DARK, (60, 30, 20), 0.4)))
    face = _egg(cx, hz, hr, hrz, chin=0.74 - 0.06 * a)
    L.append((face, SKIN2))
    L.append((face.intersection(G.ellipse(cx - hr * 0.35, hz + hrz * 0.1, hr * 0.7, hrz * 0.9, 48)), SKIN_LIGHT))
    L.append((face.difference(G.ellipse(cx - hr * 0.15, hz + hrz * 0.05, hr * 0.95, hrz * 1.05, 48)), SKIN_DARK))
    # hair: short cut that follows the skull; hairline lower for the little kid, a line-up from grade 9
    top_h = 0.18 + 0.06 * (1 if 5 <= i <= 8 else 0)
    crown = _egg(cx, hz + hrz * 0.06, hr * 1.06, hrz * (1.0 + top_h), chin=1.0)
    hairline = hz + hrz * (0.40 - 0.04 * a)
    # crescent that follows the skull: thick on top, thin at the temples, down to the top of the ears
    inner = _egg(cx, hz - hrz * (0.10 + 0.04 * a), hr * 0.98, hrz * 0.96, chin=1.0)
    hair = crown.difference(inner).intersection(box(x0, hz + hrz * 0.02, x0 + w, z0 + h))
    L.append((hair, HAIR2))
    if i <= 4:                                                         # little curls on top
        L.append((unary_union([G.circle(cx + hr * 0.8 * math.cos(t), hz + hrz * 0.98 * math.sin(t), hr * 0.12, 12)
                               for t in [math.radians(d) for d in range(30, 155, 15)]]), _mix(HAIR2, (70, 50, 40), 0.3)))
    if i >= 9:                                                         # a side part
        L.append((LineString([(cx - hr * 0.35, hairline + hrz * 0.05), (cx - hr * 0.2, hz + hrz * 1.1)]).buffer(0.18),
                  _mix(HAIR2, (90, 70, 60), 0.5)))
    # features
    ez = hz + hrz * 0.06
    ex = hr * 0.40
    er = hr * (0.17 - 0.02 * a)
    for sx in (-1, 1):
        brow = Polygon([(cx + sx * (ex - er * 1.3), ez + er * 1.6), (cx + sx * ex, ez + er * 1.95),
                        (cx + sx * (ex + er * 1.5), ez + er * 1.55), (cx + sx * (ex + er * 1.45), ez + er * 1.25),
                        (cx + sx * ex, ez + er * 1.6), (cx + sx * (ex - er * 1.25), ez + er * 1.25)])
        L.append((brow, HAIR2))
        L.append((G.ellipse(cx + sx * ex, ez, er * 1.25, er * 0.72, 24), (238, 232, 226)))
        L.append((G.circle(cx + sx * ex, ez - er * 0.05, er * 0.62, 20), (52, 30, 20)))
        L.append((G.circle(cx + sx * ex, ez - er * 0.05, er * 0.3, 12), (12, 8, 6)))
        L.append((G.circle(cx + sx * ex - er * 0.18, ez + er * 0.15, er * 0.14, 8), (250, 250, 250)))
    nz = hz - hrz * 0.28
    L.append((G.ellipse(cx, nz, hr * 0.22, hr * 0.11, 24), SKIN_DARK))
    L.append((Polygon([(cx - hr * 0.05, ez - er), (cx + hr * 0.1, nz + hr * 0.05), (cx - hr * 0.02, nz + hr * 0.05)]),
              _mix(SKIN2, SKIN_DARK, 0.5)))
    mz = hz - hrz * 0.52
    mouth = G.ellipse(cx, mz, hr * (0.36 + 0.03 * a), hr * 0.13, 32).difference(
        G.ellipse(cx, mz + hr * 0.09, hr * 0.42, hr * 0.12, 32))
    L.append((mouth, (70, 34, 30)))
    teeth = G.ellipse(cx, mz - hr * 0.01, hr * 0.27, hr * 0.06, 24).intersection(mouth)
    L.append((teeth, (246, 242, 236)))
    if i == 0:
        L.append((box(cx - hr * 0.04, mz - hr * 0.08, cx + hr * 0.05, mz + hr * 0.02).intersection(teeth), (70, 34, 30)))
    L.append((G.ellipse(cx, mz - hr * 0.16, hr * 0.2, hr * 0.06, 24).difference(mouth), LIP))
    return [(g.intersection(rect), c) for g, c in L if g is not None and not g.is_empty]


def paint_rgba(outline, layers, px_mm, path, pastes=()):
    """Print artwork, transparent where nothing is printed (clear acrylic shows through)."""
    from PIL import Image, ImageDraw, ImageOps
    from geom import polys
    x0, y0, x1, y1 = outline.bounds
    W, H = int(round((x1 - x0) * px_mm)), int(round((y1 - y0) * px_mm))
    im = Image.new("RGBA", (W, H), (255, 255, 255, 0))

    def xy(c):
        return [((x - x0) * px_mm, (y1 - y) * px_mm) for x, y in c]

    for g, rgb in layers:
        if g is None or g.is_empty:
            continue
        gx0, gy0, gx1, gy1 = g.bounds
        ox, oy = max(0, int((gx0 - x0) * px_mm) - 2), max(0, int((y1 - gy1) * px_mm) - 2)
        mw = min(W, int((gx1 - x0) * px_mm) + 3) - ox
        mh = min(H, int((y1 - gy0) * px_mm) + 3) - oy
        if mw <= 0 or mh <= 0:
            continue
        mk = Image.new("L", (mw, mh), 0)
        md = ImageDraw.Draw(mk)

        def xyo(c):
            return [(px - ox, py - oy) for px, py in xy(c)]
        for p in polys(g):
            md.polygon(xyo(p.exterior.coords), fill=255)
            for r in p.interiors:
                md.polygon(xyo(r.coords), fill=0)
        im.paste(Image.new("RGBA", (mw, mh), tuple(int(v) for v in rgb) + (255,)), (ox, oy), mk)
    for (bx0, by0, bx1, by1), f in pastes:
        try:
            ph = Image.open(f).convert("RGBA")
        except Exception:
            continue
        size = (max(1, int(round((bx1 - bx0) * px_mm))), max(1, int(round((by1 - by0) * px_mm))))
        im.paste(ImageOps.fit(ph, size), (int(round((bx0 - x0) * px_mm)), int(round((y1 - by1) * px_mm))))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, dpi=(px_mm * 25.4, px_mm * 25.4))
    return im




# ---------------------------------------------------------------- stair wall
def stair_profile():
    pts = [(X0, ZB), (X0, step_top(0))]
    for k in range(N):
        pts += [(X0 + k * P, step_top(k)), (X0 + (k + 1) * P, step_top(k))]
    pts += [(X0 + N * P, ZB)]
    return Polygon(pts).buffer(0)


def wall_tabs():
    return [G.rect(WALL_TAB_W, TW - 0.4 + 0.01, x - WALL_TAB_W / 2, ZB - TW + 0.4) for x in WALL_TABS]


def notches():
    return unary_union([G.rect(TILE_TAB + C, NOTCH_D, step_cx(k) - (TILE_TAB + C) / 2, step_top(k) - NOTCH_D)
                        for k in range(N)])


def name_engraving(name, year):
    """Name line engraved on the stair front, under treads 2..7 (left of the 2027)."""
    line = f"{name} — CLASS OF {year}"
    x_l, x_r = X0 + 2.15 * P, 26.0
    txt = G.text(line, "serif_book_bold", 9.0, (x_l + x_r) / 2, ZB + 17.0, "center", tracking=0.6, max_w=x_r - x_l)
    return txt, line


def stair_parts(name=NAME, year=YEAR):
    prof = unary_union([stair_profile()] + wall_tabs())
    txt, line = name_engraving(name, year)
    return [
        Part("stair_front", "walnut_3", prof, engrave=txt, poses=[upright(0, Y_FAS, 0)],
             note=f"Walnut stair fascia (front), engraved \"{line}\". Glue to the slot layer, edges flush; tabs "
                  "into the base"),
        Part("stair_slot_layer", "walnut_3", prof.difference(notches()), poses=[upright(0, Y_SLOT, 0)],
             note=f"Middle layer: a {TILE_TAB + C:.2f} x {NOTCH_D:.0f} mm notch in every tread holds a photo tile's "
                  "tab (walnut 3.2 so the slot is 3.2 mm for the 3 mm tiles)"),
        Part("stair_back", "birch_3", prof, poses=[upright(0, Y_BACK, 0)],
             note="Back layer (birch, Pololu): closes the notches into pockets. Glue behind the slot layer"),
    ]


# ---------------------------------------------------------------- photo tiles
def tile_rect(k):
    x = step_cx(k) - TILE_W / 2
    z = step_top(k)
    return x, z, TILE_W, FOOT_H + photo_h(k) + 1.6


def tile_shape(k):
    x, z, w, h = tile_rect(k)
    body = G.rrect(w, h, 1.6, x, z)
    tab = G.rect(TILE_TAB, NOTCH_D - 0.3 + 0.6, step_cx(k) - TILE_TAB / 2, z - NOTCH_D + 0.3)
    return unary_union([body, tab])


def tile_layers(k, primary, accent, photo_file=None):
    """Print layers (world coords) + optional photo paste for tile k. The tile is white acrylic, so the
    1.6 mm white frame round the photo is simply unprinted."""
    pc, ac = colours(primary, accent)
    x, z, w, h = tile_rect(k)
    g = GRADES[k]
    L, pastes = [], []
    foot = box(x, z, x + w, z + FOOT_H)
    L.append((foot, pc[3]))
    L.append((box(x, z + FOOT_H - 1.2, x + w, z + FOOT_H), ac[3]))
    cap = 6.2
    L.append((G.text(g, "sans_bold", cap, x + w / 2, z + (FOOT_H - 1.2) / 2 - cap / 2, "center", 0.0, w - 6),
              (255, 255, 255)))
    ph = (x + 1.6, z + FOOT_H + 0.8, x + w - 1.6, z + h - 1.6)
    if photo_file:
        pastes.append((ph, photo_file))
        L.append((box(*ph), (200, 200, 200)))
    else:
        L += portrait(k, ph[0], ph[1], ph[2] - ph[0], ph[3] - ph[1])
    return L, pastes, unary_union([foot, box(*ph)])




def paint_tile(k, layers, pastes, px_mm, path):
    """Opaque tile texture / print: white acrylic background, then the print."""
    from PIL import Image
    im = paint_rgba(tile_shape(k), layers, px_mm, path, pastes)
    bg = Image.new("RGB", im.size, (246, 246, 243))
    bg.paste(im, (0, 0), im)
    bg.save(path, dpi=(px_mm * 25.4, px_mm * 25.4))
    return bg


def write_prints(prims, prod_dir, tex=True):
    """prims: [(k, layers, pastes)]. Texture per tile for the 3D model; ONE ganged 600 dpi print layout of
    all 13 tiles (4 columns) for Pololu."""
    from PIL import Image
    os.makedirs(prod_dir, exist_ok=True)
    meta = {"uv": {}, "tints": {}}
    px = PROD_DPI / 25.4
    cells = []
    for k, layers, pastes in prims:
        nm = f"tile_{GRADES[k].zfill(2) if GRADES[k] != 'K' else 'K'}"
        if tex:
            paint_tile(k, layers, pastes, TEX_PX_MM, os.path.join(UVDIR, f"{nm}.png"))
            meta["uv"][nm] = {"file": f"{nm}.png", "bounds": list(tile_shape(k).bounds), "trans": 0.0}
        cells.append((nm, paint_tile(k, layers, pastes, px, os.path.join(prod_dir, f"_{nm}.png"))))
    cols, gap = 7, int(4 * px)
    cw = max(im.size[0] for _, im in cells) + gap
    rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
    rh = [max(im.size[1] for _, im in r) + gap for r in rows]
    sheet = Image.new("RGB", (cols * cw + gap, sum(rh) + gap), (255, 255, 255))
    y = gap
    for r, h in zip(rows, rh):
        for c, (nm, im) in enumerate(r):
            sheet.paste(im, (gap + c * cw, y))
            os.remove(os.path.join(prod_dir, f"_{nm}.png"))
        y += h
    sheet.save(os.path.join(prod_dir, "tiles_ganged_600dpi.png"), dpi=(PROD_DPI, PROD_DPI))
    return meta, (sheet.size[0] / px, sheet.size[1] / px)


# ---------------------------------------------------------------- numerals + mortarboard
def numeral_layers(year=YEAR):
    """(digits, gold rim layer with the mortarboard, tab xs) in world (x, z)."""
    cx = X0 + 10.1 * P                                 # centred under treads 7..12
    zb = ZB + NUM_BAR
    dg = G.text(year, "slab_xb", 80.0, cx, zb, "center", tracking=0.0, max_w=NUM_W)
    dg = G.drop_small_holes(dg, 4.0)
    x0, _, x1, z1 = dg.bounds
    rim = dg.buffer(NUM_RIM, join_style="round", quad_segs=12)
    bar = G.rect(x1 - x0 + 2 * NUM_RIM - 6.0, NUM_BAR + 4.0, x0 - NUM_RIM + 3.0, ZB)
    back = unary_union([rim, bar]).buffer(-2.0, join_style="round").buffer(2.0, join_style="round")
    back = back.intersection(box(-1000, ZB, 1000, 1000))
    back = G.drop_small_holes(back, 30.0)
    # mortarboard on the last digit, tipped back a little
    last = G.text(year[-1], "slab_xb", 80.0, 0, 0, "left")
    lw = last.bounds[2] - last.bounds[0]
    mx = x1 - lw / 2 - 2.0
    mz = z1 + NUM_RIM - 2.0
    board = Polygon([(-27, 8), (0, 15), (27, 8), (0, 1)])
    skull = unary_union([Polygon([(-14, 7), (14, 7), (12.5, -4), (-12.5, -4)]), G.ellipse(0, -4, 12.5, 3.2)])
    cord = LineString([(0, 8), (20, 6), (25, 3)]).buffer(1.2, cap_style="round")
    drop = LineString([(25, 3), (25, -8)]).buffer(1.2, cap_style="round")
    tassel = Polygon([(23.2, -8), (26.8, -8), (28.6, -19), (21.4, -19)]).buffer(0.4)
    cap = unary_union([board.buffer(1.0, join_style="round"), skull, cord, drop, tassel])
    cap = affinity.scale(cap, 1.3, 1.3, origin=(0, 0))
    cap = affinity.rotate(cap, 8.0, origin=(0, 0))
    cap = affinity.translate(cap, mx, mz)
    back = unary_union([back, cap])
    span = x1 - x0
    tab_xs = [x0 + 0.24 * span, x1 - 0.24 * span]
    tabs = [G.rect(NUM_TAB_W, TW - 0.4 + 0.01, x - NUM_TAB_W / 2, ZB - TW + 0.4) for x in tab_xs]
    return dg, unary_union([back] + tabs), tab_xs


# ---------------------------------------------------------------- base
def base_part(name, year, num_tab_xs):
    top = G.rrect(BASE_W, BASE_D, 5.0, -BASE_W / 2, BASE_Y0)
    socks = [G.rect(WALL_TAB_W + C, WALL_T + C, x - (WALL_TAB_W + C) / 2, Y_FAS - T3 - C / 2) for x in WALL_TABS]
    socks += [G.rect(NUM_TAB_W + C, TA + C, x - (NUM_TAB_W + C) / 2, Y_NUM - TA - C / 2) for x in num_tab_xs]
    top = top.difference(unary_union(socks))
    line = f"{name} — CLASS OF {year}"
    return Part("base", "walnut_6", top, poses=[flat(0, 0, FELT)],
                note="Walnut slab: 3 sockets for the stair wall, 2 for the 2027. 4 felt pads underneath"), line


# ---------------------------------------------------------------- costing (costing.py rates)
RATE_ALIAS = {"acrylic_navy_3": "acrylic_gold_3", "acrylic_red_3": "acrylic_gold_3",
              "acrylic_black_3": "acrylic_gold_3", "acrylic_green_3": "acrylic_gold_3",
              "acrylic_purple_3": "acrylic_gold_3", "acrylic_orange_3": "acrylic_gold_3",
              TILE_MAT: "acrylic_white_3"}
PONOKO = ("walnut", "acrylic_navy", "acrylic_gold", "acrylic_red", "acrylic_black", "acrylic_green",
          "acrylic_purple", "acrylic_orange")
HW_COST, BOX_COST = 1.80, 7.00
ORDERS_PER_LAYOUT = 3          # 13 tiles (~265 x 165 mm) x 3 orders per 12 x 20 in UV bed


def cost(prod, price, n=10, orders_per_layout=None):
    """costing.py method. UV setup: $50 per layout spread over n kits (costing.py convention), or, with
    orders_per_layout, over the orders that share one ganged layout."""
    by_route, mats = {}, {}
    for p in prod.parts:
        route, sqft, cut_rate = costing.RATES[RATE_ALIAS.get(p.material, p.material)][:3]
        route = "Ponoko" if p.material.startswith(PONOKO) else route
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
    setup = costing.UV_SETUP / orders_per_layout if orders_per_layout else costing.UV_SETUP / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    unit = tot / n + setup + HW_COST + BOX_COST + fee
    return unit, (price - unit) / price, by_route


class _Shell:
    def __init__(self, parts):
        self.parts = parts


def default_photos():
    return _find_photos(ART_PHOTOS)


def _find_photos(folder):
    out = {}
    if not folder or not os.path.isdir(folder):
        return out
    files = {os.path.splitext(f)[0].strip().upper(): os.path.join(folder, f) for f in os.listdir(folder)
             if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))}
    for g in GRADES:
        for k in (g, f"GRADE{g}", f"GRADE_{g}", "KINDERGARTEN" if g == "K" else f"0{g}"):
            if k in files:
                out[g] = files[k]
                break
    return out


PRICE = 249
PHOTO_NOTE = ("RENDER PHOTOS: hand-drawn stylised portraits (shapely geometry: the same boy K-12, shaded face, eyes, "
              "brows, hair and outfits that change each year, studio-blue backdrops). Codex image generation was "
              "unavailable on 2026-10-30 (no image tool on any model), so the render still needs real-looking "
              "photos: put K.png ... 12.png in art/senior-story-trophy/photos/ (prompt in art/senior-story-trophy/"
              "PROMPT.md) and re-run; build() uses them automatically.")


# ---------------------------------------------------------------- product
def build(name=NAME, year=YEAR, primary=PRIMARY, accent=ACCENT, photo_files=None, prod_dir=None, tex=True):
    pc, ac = colours(primary, accent)
    photo_files = default_photos() if photo_files is None else photo_files
    digits, back, tab_xs = numeral_layers(year)
    base, line = base_part(name, year, tab_xs)
    parts = [base] + stair_parts(name, year)
    prims = []
    for k in range(N):
        layers, pastes, printed = tile_layers(k, primary, accent, photo_files.get(GRADES[k]))
        prims.append((k, layers, pastes))
        nm = f"tile_{GRADES[k].zfill(2) if GRADES[k] != 'K' else 'K'}"
        parts.append(Part(nm, TILE_MAT, tile_shape(k), photo=printed, poses=[upright(0, Y_SLOT - 0.1, 0)],
                          note=f"Grade {GRADES[k]} photo tile, UV printed (ganged layout); tab into tread {k + 1}'s notch"))
    parts += [
        Part("numerals_back", ac[0], back, poses=[upright(0, Y_NUM, 0)],
             note=f"\"{year}\" rim layer ({accent}): digits + {NUM_RIM:.0f} mm rim + baseline bar + the mortarboard "
                  f"on the last digit; {len(tab_xs)} tabs into the front sockets"),
        Part("numerals_face", pc[0], digits, poses=[upright(0, Y_NUM - TA, 0)],
             note=f"{len(year)} {primary} digits, stuck on the rim layer with clear mounting-tape dots"),
    ]
    prod_dir = prod_dir or os.path.join(ROOT, "06_Production_Files", SLUG, "uv_print")
    meta, gang = write_prints(prims, prod_dir, tex=tex)
    if tex:
        if pc[4] is not None:
            meta["tints"][pc[0]] = [list(pc[4]), pc[5], pc[6]]
        if ac[4] is not None:
            meta["tints"][ac[0]] = [list(ac[4]), ac[5], ac[6]]
        os.makedirs(UVDIR, exist_ok=True)
        json.dump(meta, open(os.path.join(UVDIR, "post.json"), "w", encoding="utf-8"), indent=1)

    H = max(p.shape.bounds[3] for p in parts if p.name.startswith(("tile", "numerals")))
    W, D = BASE_W, BASE_D
    summary = (f"Graduation \"climb\" trophy, {W:.0f} x {D:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {D / 25.4:.1f} x "
               f"{H / 25.4:.1f} in). A walnut staircase of 13 steps climbs from kindergarten to senior year; on each "
               f"step stands that year's school photo (UV-printed acrylic tile, {photo_h(0):.0f} to {photo_h(12):.0f} mm "
               f"photo, growing with the student) on a {primary} foot labelled K to 12. At the top of the climb a big "
               f"{primary}-on-{accent}-mirror \"{year}\" wears a gold mortarboard; the front of the stair is engraved "
               f"\"{line}\".")
    hardware = [
        "4 x self-adhesive felt pads 12 mm x 3 mm (under the base)",
        "8 x clear acrylic-safe mounting tape dots 12 mm (e.g. 3M VHB clear) - digits to the rim layer",
        "Wood glue (Titebond II), 5 ml sachet - the 3 stair layers",
    ]
    assembly = [
        "Glue the stair: spread a thin film of glue on the back of the walnut fascia and press the walnut slot "
        "layer (the one with 13 notches) onto it, edges flush; then glue the birch back layer behind it. Clamp "
        "or weigh flat for 1 hour. The notches become 13 pockets in the treads.",
        "Stick the 4 felt pads under the walnut base. Push the stair's 3 tabs into the 3 rear sockets "
        "(engraved walnut fascia to the front).",
        f"Press the {len(year)} {primary} digits onto the {accent} rim layer with 2 tape dots each (even rim all "
        "round), then push its 2 tabs into the front sockets.",
        "Peel the film off the 13 photo tiles and drop each into its tread, K on the bottom step to 12 at the "
        "top (the grade is printed on each tile's foot).",
    ]
    c10, m10, routes = cost(_Shell(parts), PRICE, 10)
    cg, mg, _ = cost(_Shell(parts), PRICE, 10, ORDERS_PER_LAYOUT)
    c1, m1, _ = cost(_Shell(parts), PRICE, 10, 1)
    route_txt = ", ".join(f"{k} ${v:.2f}" for k, v in routes.items())
    fulfil = (
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who |\n|---|---|\n"
        "| Cut the walnut base and the 2 walnut stair layers (engrave the name on the front one); cut the 2 numeral layers (school colour + "
        "gold mirror) | Ponoko |\n"
        "| Cut the birch back layer; cut the 13 white acrylic tiles and UV print them from ONE ganged layout "
        f"(uv_print/tiles_ganged_600dpi.png, {gang[0]:.0f} x {gang[1]:.0f} mm; 3 orders fit one 12 x 20 in bed) | "
        "Pololu |\n"
        "| Felt pads, tape dots, glue sachet | Hardware supplier, drop-shipped to the packer |\n"
        "| Per order: 13 photos + name + year + colours -> `python kit_senior_story_trophy.py --csv orders.csv` "
        "(personalised cut files + ganged print per order in 06_Production_Files/senior-story-trophy/batch/) | "
        "Andrew (about 5 minutes, checking the photo crops) |\n"
        "| Glue the 3 stair layers, push in 3 parts, drop in 13 tiles (about 20 minutes + 1 h glue) | Customer |\n\n"
        "Still needs Andrew's hands: collecting the 13 photos and checking the crops (remove it with an upload "
        "form that crops each photo 4:5 face-centred and writes the CSV), and combining 3 orders' tile sheets "
        "into one print run. Two vendors (Ponoko wood + colour acrylic, Pololu birch + tiles) meet at the packer.")
    return Product(
        SLUG, "Senior Story Graduation Trophy", PRICE, "award", summary, parts,
        camera="front_3q", priority=1, hardware=hardware, assembly=assembly,
        sample_text=f"{year} / {line} / K, 1 ... 12",
        personalization=("Name (up to ~24 characters), class year (4 digits), school colours (digits + rim from "
                         "Ponoko 3 mm stock: " + ", ".join(COLOURS) + "; the tile feet print in the same colours) "
                         "and 13 school photos K-12. CSV batch: python kit_senior_story_trophy.py --csv orders.csv "
                         "(columns name, year, primary, accent, photos = folder with K.jpg, 1.jpg ... 12.jpg, order_id)."),
        process_notes=(
            "REDESIGN v2 2026-10-30 (Andrew: v1, a photo rainbow on a clear arch, looked \"lame\": tiny photos, "
            "empty clear area, flat; v1 kept as _replaced/kit_senior_story_trophy_v1.py). v2 is \"the climb to "
            "graduation\": a walnut staircase of 13 steps with each year's photo standing on its own step, growing "
            "with the child, up to a big 2027 wearing a gold mortarboard. Photos are now "
            f"{TILE_W - 3.2:.0f} x {photo_h(0):.0f} to {photo_h(12):.0f} mm (v1: 15 x 20 mm). "
            "STRUCTURE: the stair is a 9.4 mm laminated wall (walnut 3.2 fascia + walnut 3.2 slot layer with a "
            "notch in every tread + birch 3 back), glued by the customer and standing in 3 sockets of a walnut "
            "6.4 base on felt pads. Each tile's 19 mm tab drops 8 mm into its tread pocket (3.2 mm slot for 3 mm "
            "acrylic). The 2027 rim layer (gold mirror, mortarboard cut in one piece with it) stands in 2 sockets "
            "in front of the high end of the stair, below the photos. "
            "VENDOR SPLIT: Ponoko cuts and engraves the walnut (base, fascia, slot layer) and the 2 colour acrylic "
            "numeral layers (opaque blue as the \"navy\", gold mirror; Pololu has neither). Pololu cuts the birch "
            "back layer and the 13 white acrylic tiles and UV prints them from one ganged layout. Colours: 2 "
            "Ponoko acrylics (rule <= 3). "
            f"COST (costing.py rates, batch 10, Ponoko at Pololu rates, ${HW_COST:.2f} hardware, ${BOX_COST:.2f} "
            f"long kit box, card fee): variable {route_txt}. UV setup $50 per layout: shared by "
            f"{ORDERS_PER_LAYOUT} orders on one ganged bed -> unit ${cg:.2f}, margin {mg * 100:.1f}% at ${PRICE}; "
            f"costing.py's spread over 10 -> ${c10:.2f} ({m10 * 100:.1f}%); a lone order on its own layout "
            f"${c1:.2f} ({m1 * 100:.1f}%). PRICE ${PRICE} IS FOR ANDREW TO DECIDE: it is what 50% needs at costing.py "
            f"rates (at $149 the margin is {cost(_Shell(parts), 149, 10, ORDERS_PER_LAYOUT)[1] * 100:.0f}% ganged). The "
            "cost is the cut length: 3 stair layers of ~49 in each, a 0.5 m walnut base and 13 tile outlines. Cheaper "
            "routes: one printed photo plate instead of 13 tiles (but then no ganging: $50 setup per order), or "
            "smaller steps (31 mm tiles, about -12%). Real Ponoko/Pololu quotes may differ a lot from the per-inch "
            "estimates. "
            "FONTS (geom.FONTS keys, licence swap pending): numerals Rockwell Extra Bold (`slab_xb`, registered "
            "with setdefault like kit_flip_scoreboard), name Palatino Bold (`serif_book_bold`), grades Arial Bold "
            "(`sans_bold`). " + PHOTO_NOTE + " "
            "NEEDS A TEST CUT: 3 mm tiles in the 3.2 mm tread pockets (snug, not loose), the laminated stair's "
            "flatness after gluing, the mortarboard tassel (2.4 mm webs) in gold mirror." + fulfil),
    )


@product
def senior_story_trophy():
    return build()


# ---------------------------------------------------------------- CSV batch
def run_csv(path, name=None):
    import csv
    import r12_corp as R
    rows = R.read_csv(path)
    bname = name or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(ROOT, "06_Production_Files", SLUG, "batch", bname)
    os.makedirs(out, exist_ok=True)
    man = []
    for i, r in enumerate(rows, 1):
        rec = {"row": i, "name": r.get("name", ""), "year": r.get("year", ""), "files": "", "photos": 0, "status": ""}
        try:
            nm, yr = r["name"].upper(), r["year"]
            pr, ac = (r.get("primary") or PRIMARY).lower(), (r.get("accent") or ACCENT).lower()
            photos = _find_photos(r.get("photos", ""))
            oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
            d = os.path.join(out, f"{oid}_{R.tag(nm)[:30]}")
            prod = build(nm, yr, pr, ac, photos, prod_dir=d, tex=False)
            for p in prod.parts:
                if p.name in ("numerals_back", "numerals_face", "stair_front"):
                    R.write_part_files(p, d, p.name,
                                       f"{SLUG} - {p.name} - {nm} {yr} - {model.MATERIALS[p.material]['label']}")
            rec.update(files=os.path.basename(d), photos=len(photos),
                       status="OK" if len(photos) == 13 else f"CHECK: {13 - len(photos)} grade photo(s) missing")
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:5]:6} {rec['files'] or '-':40} {rec['name']}")
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    print("->", out)
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Senior story trophy: personalised files per CSV row")
    ap.add_argument("--csv", help="columns name, year [, primary, accent, photos, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name")
    ap.add_argument("--cost", action="store_true", help="print the cost estimate")
    a = ap.parse_args()
    if a.cost:
        p = build(tex=False)
        for lay in (None, ORDERS_PER_LAYOUT, 1):
            c, m, r = cost(p, PRICE, 10, lay)
            print(f"orders/layout={lay}: unit ${c:.2f} margin {m * 100:.1f}%  {r}")
    elif a.csv:
        man = run_csv(a.csv, a.name)
        sys.exit(0 if all(m["status"].startswith(("OK", "CHECK")) for m in man) else 1)
    else:
        ap.print_help()
