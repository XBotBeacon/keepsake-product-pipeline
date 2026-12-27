"""Advanced flat-pack kit: Family Milestone Timeline (round 15 #208), a wall rail + add-on milestone markers.

Concept (09_Ideabook/concepts/round15/PROMPT.md #208, written, no image): a long horizontal walnut timeline rail
with clip-on clear acrylic milestone markers, each UV printed with a small photo, a date and a caption
("WE MET — 2012", "MARRIED — 2015", "FIRST HOME — 2017", "EMMA — 2019", "JACK — 2022"), plus blank slots for
the future. On a family-room wall.

A REPEAT-PURCHASE product, like kit_grandparents_brag_board.py (whose keyhole / pocket / paint / portrait
helpers it imports, unchanged): the rail with the first markers is the gift; every new milestone is a separate
add-on marker product (slug family-milestone-timeline-marker, own price), printed in a shared weekly gang run.

Design (World: X right, -Y = front, Z up, mm; wall at y = 0; upright parts drawn in world (x, z)):
  * The rail is a 4-layer laminate + a printed clear front, glued by the customer, 499 mm long:
      - wall_plate (birch 3, Pololu, hidden): 2 keyhole slots (brag-board keyholes), 44 mm tall;
      - back_spacer (walnut 3.2, Ponoko): bar up to z 26 = BACK groove floor, full-height end posts close the
        groove; 2 pockets hold the screw heads;
      - mid_wall (walnut 3.2): 44 mm, front wall of the back groove / back wall of the front groove;
      - front_spacer (walnut 3.2): bar up to z 12 = FRONT groove floor, full-height end posts;
      - timeline_strip (clear acrylic 3, Pololu, UV printed with white underlayer): 459 x 30 mm front face
        between the end caps: the printed timeline line with a tick + label for every year, a coloured node
        under each milestone and dashed line + hollow rings for the future. The walnut shows through the clear.
      - end_cap x 2 (walnut 6.4): posts with a ring "node" top, glued on the front spacer's end posts.
    Two grooves, 3.2 mm wide (the walnut spacer thickness), 18 mm deep, closed at both ends.
  * Markers (clear acrylic 3 mm, UV printed: white-framed photo 68 x 60 mm + colour caption band with the
    caption and the date; the stem carries a colour "pin" line down to the rail). Each marker drops into a
    groove at its own YEAR on the printed scale and slides there: FRONT-row markers stand low (card just above
    the rail), BACK-row markers stand on taller stems so their cards sit above the front row. Alternating rows
    lets markers a few years apart overlap in x: the gaps between photos ARE the time between milestones
    (the story in the shape), and the empty right-hand end of the rail is the future.
  * Print: marker layouts ganged per order (2 orders per 12 x 20 in bed); strips ganged weekly (8 per bed).

Personalisation: 1..8 milestones (caption, date, colour, photo), future years shown. CSV batch:
    python kit_family_milestone_timeline.py --csv orders.csv [--name nov-wk1]
        columns: order_id, captions (";"-separated, each ends in the year), dates (";", optional),
                 colours (";", optional), photos (folder with 1.jpg .. N.jpg, optional), future (years, optional)
    python kit_family_milestone_timeline.py --addon addons.csv [--name nov-wk1]
        columns: order_id, caption, date [, colour, photo, row]  -> ganged add-on marker sheets for the week
    python kit_family_milestone_timeline.py --cost

Blender (UV textures with clear/printed mix on the acrylic, re-render, GLB):
    blender -b --factory-startup --python blender_build.py -- --no-render family-milestone-timeline family-milestone-timeline-marker
    blender -b --factory-startup --python family_milestone_timeline_blender.py -- --samples 64
"""
import json
import math
import os
import re
import sys

from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import costing
import geom as G
import model
from builders import upright
from model import Part, Product
from products import product

SLUG = "family-milestone-timeline"
ADDON_SLUG = "family-milestone-timeline-marker"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ART_PHOTOS = os.path.join(HERE, "art", SLUG, "photos")

UV_MAT = "acrylic_clear_3_uv"
model.MATERIALS.setdefault(UV_MAT, dict(
    t=3.0, label="Cast acrylic, clear 3 mm, UV colour printed on the front with a white underlayer (Pololu, ganged)",
    render="acrylic_clear", laser=True))



class _LazyBragBoard:
    """kit_grandparents_brag_board (keyholes, pockets, paint, portrait, _arc), imported on first use so that
    `run_kits.py family-milestone-timeline` does not register and rebuild the brag board too."""

    def __getattr__(self, k):
        import kit_grandparents_brag_board as m
        if not getattr(m, "_fm_looks_added", False):
            for kk, v in EXTRA_LOOKS.items():
                m.LOOKS.setdefault(kk, v)
            m._fm_looks_added = True
        return getattr(m, k)


BB = _LazyBragBoard()


def _mix(c, d, t):
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c, d))


# ---------------------------------------------------------------- customer data (exact concept text)
THIS_YEAR = 2026
MILESTONES = [   # fictional placeholder family; captions are the concept's exact text
    dict(caption="WE MET — 2012", date="AUGUST 4", colour="coral", scene="couple"),
    dict(caption="MARRIED — 2015", date="JUNE 13", colour="plum", scene="wedding"),
    dict(caption="FIRST HOME — 2017", date="MARCH 18", colour="teal", scene="house"),
    dict(caption="EMMA — 2019", date="OCTOBER 2", colour="pink", scene="baby"),
    dict(caption="JACK — 2022", date="MAY 27", colour="blue", scene="toddler"),
]
COLOURS = {   # same print colours as the brag board labels
    "coral": (226, 92, 78), "teal": (22, 132, 136), "plum": (122, 74, 160), "orange": (232, 134, 34),
    "pink": (218, 84, 136), "blue": (52, 112, 196), "green": (60, 146, 82), "navy": (34, 52, 104),
    "gold": (196, 150, 44), "red": (196, 44, 52),
}
COLOUR_CYCLE = ["coral", "plum", "teal", "pink", "blue", "orange", "green", "gold", "navy", "red"]
CREAM = (246, 238, 222)

# ---------------------------------------------------------------- sizes
TB, TP, TA, TE = 3.2, 3.0, 3.0, 6.4      # walnut 3.2, birch plate, acrylic, walnut 6.4
L_RAIL = 499.0                           # = brag board rail (Ponoko walnut max 508); keyholes at x +/-150
POST_W = 20.0
X_IN = L_RAIL / 2 - POST_W               # 229.5: strip / groove half-span
H_RAIL = 44.0                            # wall plate, mid wall, spacer posts
Z_BF, Z_FF, H_STRIP = 26.0, 12.0, 30.0   # back / front groove floors, printed strip height
CARD_W, CARD_H, CARD_R = 80.0, 98.0, 6.0
STEM_W = 16.0
Z_CF = H_STRIP + 4.0                     # front card bottom (34)
Z_CB = Z_CF + CARD_H + 4.0               # back card bottom (136)
PH_W, PH_H = 68.0, 60.0                  # photo window (BUILDER_NOTES: >= 55 mm tall)
BAND_H = 22.0
Y_PLATE = 0.0
Y_BSPC = -TP                             # back spacer back face
Y_MID = Y_BSPC - TB
Y_FSPC = Y_MID - TB
Y_STRIP = Y_FSPC - TB
Y_BACK_MK = Y_BSPC - 0.1                 # marker back faces (0.1 play each side)
Y_FRONT_MK = Y_FSPC - 0.1
FUTURE = 6                               # years of empty timeline after the last milestone
MARGIN = CARD_W / 2 + 4.0
TEX_PX_MM = 8.0
PROD_DPI = 600
BED = (495.0, 290.0)                     # 20 x 12 in UV bed, landscape (mm)


def year_of(caption):
    m = re.findall(r"(\d{4})", caption)
    if not m:
        raise ValueError(f"caption {caption!r} must end in the year, e.g. 'WE MET — 2012'")
    return int(m[-1])


def scale(ms, future=FUTURE):
    """Linear year scale for this order: (first year, last year shown, mm per year, x(year))."""
    ys = [year_of(m["caption"]) for m in ms]
    y0 = min(ys)
    y1 = max(max(ys) + future, THIS_YEAR + 2)
    k = (2 * X_IN - 2 * MARGIN) / max(1, y1 - y0)
    return y0, y1, k, (lambda y: -X_IN + MARGIN + (y - y0) * k)


def assign_rows(ms, xf):
    """Alternate front/back; if a card would hit its row neighbour, try the other row; else flag."""
    last = {"front": -1e9, "back": -1e9}
    warn = []
    order = sorted(range(len(ms)), key=lambda i: year_of(ms[i]["caption"]))
    pref = "front"
    for i in order:
        x = xf(year_of(ms[i]["caption"]))
        want = ms[i].get("row") or pref
        other = "back" if want == "front" else "front"
        if x - last[want] >= CARD_W + 3.0:
            row = want
        elif x - last[other] >= CARD_W + 3.0:
            row = other
        else:
            row = want
            warn.append(f"{ms[i]['caption']}: card overlaps a neighbour in both rows (nudge it sideways)")
        ms[i]["row"] = row
        last[row] = x
        pref = "back" if row == "front" else "front"
    return warn


# ---------------------------------------------------------------- rail
def _posts(h):
    return [G.rect(POST_W, h, -L_RAIL / 2, 0), G.rect(POST_W, h, L_RAIL / 2 - POST_W, 0)]


def wall_plate():
    return G.rect(L_RAIL, H_RAIL, -L_RAIL / 2, 0).difference(BB.keyholes())


def back_spacer():
    return unary_union([G.rect(L_RAIL, Z_BF, -L_RAIL / 2, 0)] + _posts(H_RAIL)).difference(BB.pockets())


def mid_wall():
    return G.rect(L_RAIL, H_RAIL, -L_RAIL / 2, 0)


def front_spacer():
    return unary_union([G.rect(L_RAIL, Z_FF, -L_RAIL / 2, 0)] + _posts(H_RAIL))


def end_cap():
    """Walnut 6.4 post with a ring 'node' on top (the timeline's end dots), drawn for the LEFT end."""
    x0 = -L_RAIL / 2
    cx, cz, r = x0 + POST_W / 2, H_RAIL + 14.0, 15.0
    g = unary_union([G.rrect(POST_W, H_RAIL + 6.0, 2.0, x0, 0), G.circle(cx, cz, r, 96)])
    g = g.buffer(1.5, join_style="round").buffer(-1.5, join_style="round")
    return g.difference(G.circle(cx, cz, 6.0, 64)).simplify(0.02)


def strip_shape():
    return G.rect(2 * X_IN, H_STRIP, -X_IN, 0)


def strip_layers(ms, future=FUTURE):
    """Printed timeline (world x, z): line, a tick + label for every year, milestone nodes, dashed future."""
    y0, y1, k, xf = scale(ms, future)
    zl = 19.0
    L = []
    xa, xb = -X_IN + 9.0, X_IN - 12.0
    x_now = min(xb, xf(THIS_YEAR + 0.5))
    solid = LineString([(xa, zl), (x_now, zl)]).buffer(1.3, cap_style="flat")
    dashes = []
    x = x_now + 2.5
    while x < xb - 8:
        dashes.append(LineString([(x, zl), (min(x + 5.0, xb - 8), zl)]).buffer(1.1, cap_style="round"))
        x += 8.5
    arrow = Polygon([(xb - 7, zl + 4.2), (xb + 1.5, zl), (xb - 7, zl - 4.2)])
    L.append((unary_union([solid, G.circle(xa, zl, 3.0, 32)] + dashes + [arrow]), CREAM))
    years = {year_of(m["caption"]): m for m in ms}
    lab_dim = (214, 196, 170)
    for y in range(y0 - 1, y1 + 2):
        x = xf(y)
        if x < -X_IN + 6 or x > X_IN - 6:
            continue
        big = y % 5 == 0
        tick = G.rect(1.6 if big else 1.1, 6.0 if big else 4.2, x - (0.8 if big else 0.55), zl - (6.0 if big else 4.2))
        L.append((tick, CREAM if y <= THIS_YEAR else lab_dim))
        ms_y = years.get(y)
        if ms_y:
            L.append((G.text(str(y), "sans_bold", 4.6, x, 3.4, "center", 0.2), CREAM))
        else:
            L.append((G.text(str(y), "sans", 3.4, x, 4.0, "center", 0.2), lab_dim))
    for y, m in years.items():                       # coloured node under each milestone
        x = xf(y)
        col = COLOURS.get(m.get("colour"), (52, 112, 196))
        L.append((G.circle(x, zl, 5.6, 48), CREAM))
        L.append((G.circle(x, zl, 4.2, 48), col))
    for y in range(max(years) + 2, y1 + 1, 2):       # hollow rings: the empty slots for the future
        x = xf(y)
        if x > X_IN - 20:
            break
        L.append((G.circle(x, zl, 4.4, 48).difference(G.circle(x, zl, 3.0, 48)), CREAM))
    printed = unary_union([g for g, _ in L])
    return L, printed


# ---------------------------------------------------------------- markers
def marker_shape(cx, row):
    zc = Z_CF if row == "front" else Z_CB
    zf = Z_FF if row == "front" else Z_BF
    card = G.rrect(CARD_W, CARD_H, CARD_R, cx - CARD_W / 2, zc)
    stem = G.rrect(STEM_W, zc - zf + 4.0, 1.5, cx - STEM_W / 2, zf)
    fil = Polygon([(cx - STEM_W / 2 - 5, zc + 0.5), (cx + STEM_W / 2 + 5, zc + 0.5), (cx + STEM_W / 2, zc - 5),
                   (cx - STEM_W / 2, zc - 5)])
    g = unary_union([card, stem, fil]).buffer(1.2, join_style="round").buffer(-1.2, join_style="round")
    return g.simplify(0.02)


def photo_rect(cx, row):
    zc = Z_CF if row == "front" else Z_CB
    return cx - PH_W / 2, zc + CARD_H - 6.0 - PH_H


def marker_layers(cx, m):
    """Print layers (world x, z), photo paste box, printed area. Clear border round the white photo frame."""
    row = m["row"]
    zc = Z_CF if row == "front" else Z_CB
    col = COLOURS.get(m.get("colour"), (52, 112, 196))
    px, pz = photo_rect(cx, row)
    frame = G.rrect(PH_W + 4.0, PH_H + 4.0, 3.0, px - 2.0, pz - 2.0)
    win = G.rrect(PH_W, PH_H, 1.6, px, pz)
    band = G.rrect(PH_W + 4.0, BAND_H, 3.0, px - 2.0, zc + 4.0)
    L = [(frame, (252, 252, 250))]
    paste = None
    if m.get("photo"):
        paste = (win, m["photo"])
        L.append((win, (200, 200, 200)))
    else:
        L += [(g.intersection(win), c) for g, c in vignette(m.get("scene", "couple"), px, pz, PH_W, PH_H)]
    L.append((band, col))
    L.append((G.text(m["caption"].upper(), "sans_bold", 5.6, cx, zc + 4.0 + 12.2, "center", 0.2, PH_W - 4),
              (255, 255, 255)))
    if m.get("date"):
        L.append((G.text(m["date"].upper(), "sans_bold", 3.6, cx, zc + 4.0 + 4.6, "center", 0.8, PH_W - 10),
                  _mix(col, (255, 255, 255), 0.7)))
    zf = Z_FF if row == "front" else Z_BF
    z_rail = H_STRIP + 1.0 if row == "front" else H_RAIL + 1.0
    pin = None
    if zc - 1.0 > z_rail:                              # colour "pin" line down the stem, above the rail only
        pin = G.rrect(3.0, zc + 2.0 - z_rail, 1.5, cx - 1.5, z_rail)
        L.append((pin, col))
    del zf
    printed = unary_union([frame, band] + ([pin] if pin is not None else []))
    return L, paste, printed


# ---------------------------------------------------------------- hand-drawn placeholder photo vignettes
EXTRA_LOOKS = {   # added to the brag board's look table at run time (that file is not edited)
    "fm_her":   dict(skin=(238, 196, 168), hair=(122, 64, 36), style="long", shirt=(232, 176, 64), collar="none",
                     iris=(70, 110, 150), bg=(0, 0, 0), extra=()),
    "fm_him":   dict(skin=(214, 162, 124), hair=(40, 28, 22), style="short", shirt=(70, 104, 150), collar="polo",
                     iris=(60, 40, 26), bg=(0, 0, 0), extra=()),
    "fm_bride": dict(skin=(238, 196, 168), hair=(122, 64, 36), style="long", shirt=(250, 248, 244), collar="none",
                     iris=(70, 110, 150), bg=(0, 0, 0), extra=()),
    "fm_groom": dict(skin=(214, 162, 124), hair=(40, 28, 22), style="short", shirt=(38, 44, 66), collar="none",
                     iris=(60, 40, 26), bg=(0, 0, 0), extra=()),
    "fm_baby":  dict(skin=(244, 210, 186), hair=(150, 104, 64), style="tuft", shirt=(250, 214, 226), collar="none",
                     iris=(70, 110, 150), bg=(0, 0, 0), extra=("cheeks",)),
    "fm_jack":  dict(skin=(232, 190, 156), hair=(150, 96, 52), style="tousled", shirt=(214, 70, 58), collar="stripe",
                     iris=(70, 110, 150), bg=(0, 0, 0), extra=("cheeks",)),
}


def _anchors(a, x0, z0, w, h):
    """Same proportions as BB.portrait: head centre, radii, shoulder top, neck base."""
    t = min(1.0, a / 15.0)
    hr = w * (0.30 - 0.075 * t)
    hrz = hr * (1.06 + 0.2 * t)
    hz = z0 + h - w / 2 - hr * 0.05
    sh_top = hz - hrz * (1.2 + 0.08 * t) - hr * 0.18
    return dict(cx=x0 + w / 2, hz=hz, hr=hr, hrz=hrz, sh_top=sh_top, nb=sh_top - hr * 0.1,
                neck_w=hr * (0.66 + 0.16 * t), sh_rx=w * (0.40 + 0.1 * t), z0=z0, w=w)


def person(look, a, cx, head_top, w, z_bottom):
    """Brag-board portrait figure (without its studio backdrop) whose head top sits at head_top."""
    t = min(1.0, a / 15.0)
    hr = w * (0.30 - 0.075 * t)
    hrz = hr * (1.06 + 0.2 * t)
    x0 = cx - w / 2
    z0 = z_bottom - 2.0
    h = head_top - z0 + w / 2 + hr * 0.05 - hrz * 1.12
    lay = BB.portrait(look, a, x0, z0, w, h)[6:]
    return lay, _anchors(a, x0, z0, w, h)


def _grad(x0, z0, w, h, top, bot, n=16):
    return [(box(x0 - 1, z0 + h * j / n - 0.05, x0 + w + 1, z0 + h * (j + 1) / n + 0.05),
             _mix(bot, top, (j + 0.5) / n)) for j in range(n)]


def _cloud(cx, cz, s):
    return unary_union([G.circle(cx - s * 0.9, cz, s * 0.65, 24), G.circle(cx, cz + s * 0.35, s * 0.85, 24),
                        G.circle(cx + s * 0.9, cz + s * 0.05, s * 0.6, 24), G.rrect(s * 2.6, s * 0.8, s * 0.4, cx - s * 1.3, cz - s * 0.6)])


def _flower(cx, cz, r, petal, centre):
    pet = unary_union([G.circle(cx + r * 0.62 * math.cos(math.radians(a)), cz + r * 0.62 * math.sin(math.radians(a)),
                                r * 0.5, 14) for a in range(0, 360, 72)])
    return [(pet, petal), (G.circle(cx, cz, r * 0.38, 12), centre)]


def vignette(scene, x0, z0, w, h):
    """Flat hand-drawn placeholder 'photo' for each milestone kind (shapely layers, painted in order)."""
    L = []
    cx = x0 + w / 2
    if scene == "couple":                      # WE MET: evening street, string lights
        L += _grad(x0, z0, w, h, (46, 54, 104), (248, 176, 124))
        for bx, bw, bh in ((0.0, 0.16, 0.42), (0.14, 0.12, 0.55), (0.25, 0.15, 0.36), (0.62, 0.13, 0.5),
                           (0.74, 0.16, 0.62), (0.88, 0.14, 0.4)):
            b = box(x0 + w * bx, z0, x0 + w * (bx + bw), z0 + h * bh)
            L.append((b, (92, 70, 112)))
            for wx in range(2):
                for wz in range(4):
                    win = box(x0 + w * (bx + bw * (0.22 + 0.4 * wx)), z0 + h * bh * (0.2 + 0.2 * wz),
                              x0 + w * (bx + bw * (0.22 + 0.4 * wx)) + 1.6, z0 + h * bh * (0.2 + 0.2 * wz) + 2.0)
                    if (wx + wz + int(bx * 10)) % 3:
                        L.append((win, (252, 214, 120)))
        pts = [(x0 - 2 + (w + 4) * u / 30, z0 + h * 0.9 - 7.0 * math.sin(math.pi * u / 30)) for u in range(31)]
        L.append((LineString(pts).buffer(0.3), (40, 34, 50)))
        for j, (px, pz) in enumerate(pts[1:-1:3]):
            L.append((G.circle(px, pz - 1.2, 1.9, 16), (255, 230, 150)))
            L.append((G.circle(px, pz - 1.2, 1.1, 12), (255, 250, 220)))
        him, A = person("fm_him", 22, cx + 9.5, z0 + h * 0.80, 34.0, z0)
        her, B2 = person("fm_her", 20, cx - 9.0, z0 + h * 0.74, 32.0, z0)
        L += him + her
        L.append((G.heart(cx + 0.5, z0 + h * 0.86, 5.0), (232, 70, 96)))
    elif scene == "wedding":                   # MARRIED: flower arch, bride and groom, confetti
        L += _grad(x0, z0, w, h, (252, 236, 232), (240, 204, 198))
        ac, ar = (cx, z0 + h * 0.38), w * 0.46
        arch = G.circle(*ac, ar, 96).difference(G.circle(*ac, ar - 4.0, 96)).intersection(box(x0, z0 + h * 0.2, x0 + w, z0 + h))
        L.append((arch, (110, 150, 104)))
        for a in range(10, 180, 14):
            fx, fz = ac[0] + (ar - 2) * math.cos(math.radians(a)), ac[1] + (ar - 2) * math.sin(math.radians(a))
            L += _flower(fx, fz, 3.2, (255, 255, 255) if a % 28 else (238, 150, 170), (240, 196, 90))
        for j in range(26):
            u, v = (j * 37 % 100) / 100, (j * 61 % 100) / 100
            L.append((G.circle(x0 + w * u, z0 + h * (0.45 + 0.5 * v), 0.7, 8),
                      [(238, 130, 150), (250, 210, 110), (150, 196, 230)][j % 3]))
        groom, A = person("fm_groom", 24, cx - 10.5, z0 + h * 0.80, 34.0, z0)
        bride, B2 = person("fm_bride", 22, cx + 10.0, z0 + h * 0.76, 32.0, z0)
        L += groom
        nb, nw = A["nb"], A["neck_w"]
        gx = A["cx"]
        L.append((Polygon([(gx - nw * 0.9, nb + 0.4), (gx + nw * 0.9, nb + 0.4), (gx, nb - A["hr"] * 1.4)]), (250, 250, 248)))
        for sx in (-1, 1):                     # lapels + bow tie
            L.append((Polygon([(gx + sx * nw * 0.9, nb + 0.4), (gx + sx * nw * 1.6, nb - A["hr"] * 0.3),
                               (gx + sx * nw * 0.2, nb - A["hr"] * 1.5)]), (24, 28, 44)))
            L.append((Polygon([(gx, nb - 1.6), (gx + sx * 3.2, nb - 0.2), (gx + sx * 3.2, nb - 3.0)]), (20, 20, 24)))
        L += _flower(gx + nw * 1.7, nb - A["hr"] * 0.9, 1.8, (255, 255, 255), (240, 196, 90))
        bx, bhz, bhr = B2["cx"], B2["hz"], B2["hr"]
        veil = Polygon([(bx - bhr * 0.9, bhz + B2["hrz"] * 0.9), (bx + bhr * 0.9, bhz + B2["hrz"] * 0.9),
                        (bx + bhr * 2.2, z0), (bx - bhr * 2.0, z0)])
        L.append((veil, (246, 244, 246)))
        L += bride
        for j, a in enumerate(range(40, 150, 18)):         # flower crown
            L += _flower(bx + bhr * 0.98 * math.cos(math.radians(a)), bhz + B2["hrz"] * 0.98 * math.sin(math.radians(a)),
                         1.5, (238, 150, 170) if j % 2 else (255, 255, 255), (240, 196, 90))
        bq = (bx - bhr * 0.6, z0 + 6.0)                    # bouquet
        L.append((G.circle(bq[0], bq[1], 5.0, 24), (110, 150, 104)))
        for dx, dz, c in ((-2.5, 1.5, (238, 150, 170)), (2.2, 1.8, (255, 255, 255)), (0, -1.5, (244, 190, 120)),
                          (-0.4, 3.4, (255, 255, 255))):
            L += _flower(bq[0] + dx, bq[1] + dz, 2.2, c, (240, 196, 90))
    elif scene == "house":                     # FIRST HOME: house, tree, lawn, a heart on the door
        L += _grad(x0, z0, w, h, (132, 190, 232), (214, 236, 248))
        L.append((G.circle(x0 + w * 0.86, z0 + h * 0.82, 6.0, 32), (252, 214, 96)))
        L.append((_cloud(x0 + w * 0.22, z0 + h * 0.82, 3.6), (255, 255, 255)))
        L.append((_cloud(x0 + w * 0.6, z0 + h * 0.9, 2.6), (255, 255, 255)))
        hill = Polygon([(x0 - 1, z0 + h * 0.36)] + [(x0 + w * u / 20, z0 + h * (0.34 + 0.06 * math.sin(u / 3.2)))
                                                    for u in range(21)] + [(x0 + w + 1, z0 - 1), (x0 - 1, z0 - 1)])
        L.append((hill, (128, 182, 104)))
        L.append((box(x0 - 1, z0 - 1, x0 + w + 1, z0 + h * 0.2), (104, 160, 84)))
        hx, hw, hb, hh = cx + 2.0, 34.0, z0 + h * 0.2, 20.0
        L.append((box(hx + 8, hb + hh + 2, hx + 13, hb + hh + 15), (150, 80, 60)))          # chimney
        L.append((box(hx - hw / 2, hb, hx + hw / 2, hb + hh), (246, 232, 204)))
        roof = Polygon([(hx - hw / 2 - 3.5, hb + hh - 0.5), (hx, hb + hh + 15.5), (hx + hw / 2 + 3.5, hb + hh - 0.5)])
        L.append((roof, (176, 66, 56)))
        L.append((LineString([(hx - hw / 2 - 3.5, hb + hh - 0.5), (hx, hb + hh + 15.5),
                              (hx + hw / 2 + 3.5, hb + hh - 0.5)]).buffer(0.6), (120, 40, 36)))
        L.append((G.circle(hx, hb + hh + 6.0, 2.6, 24), (250, 234, 170)))                     # attic window
        L.append((G.rrect(8.0, 13.0, 3.6, hx - 4, hb), (32, 120, 128)))                      # door
        L.append((G.heart(hx, hb + 8.6, 3.6), (246, 110, 120)))
        L.append((G.circle(hx + 2.6, hb + 5.6, 0.6, 8), (240, 200, 90)))
        for sx in (-1, 1):
            wx = hx + sx * 10.5
            L.append((box(wx - 4.2, hb + 5.0, wx + 4.2, hb + 14.0), (255, 255, 255)))
            L.append((box(wx - 3.4, hb + 5.8, wx + 3.4, hb + 13.2), (150, 200, 232)))
            L.append((box(wx - 0.35, hb + 5.8, wx + 0.35, hb + 13.2), (255, 255, 255)))
            L.append((box(wx - 3.4, hb + 9.15, wx + 3.4, hb + 9.85), (255, 255, 255)))
            L.append((box(wx - 4.6, hb + 4.2, wx + 4.6, hb + 5.0), (210, 196, 170)))
        L.append((Polygon([(hx - 3, hb), (hx + 3, hb), (hx + 7, z0 - 1), (hx - 7, z0 - 1)]), (226, 214, 186)))
        tx = x0 + w * 0.14
        L.append((box(tx - 1.4, z0 + h * 0.18, tx + 1.4, z0 + h * 0.5), (120, 82, 52)))
        L.append((unary_union([G.circle(tx, z0 + h * 0.6, 7.0, 32), G.circle(tx - 4, z0 + h * 0.5, 5.0, 24),
                               G.circle(tx + 4.5, z0 + h * 0.52, 5.0, 24)]), (70, 140, 76)))
        L.append((G.circle(tx - 2, z0 + h * 0.64, 2.6, 16), (96, 166, 96)))
        for j in range(18):                                                                  # picket fence
            fx = x0 + 1 + j * 4.0
            if hx - 9.5 < fx < hx + 7.5:
                continue
            L.append((Polygon([(fx, z0 + 2), (fx + 2.4, z0 + 2), (fx + 2.4, z0 + 9), (fx + 1.2, z0 + 10.4), (fx, z0 + 9)]),
                      (255, 255, 255)))
        L.append((box(x0, z0 + 4.5, hx - 9.0, z0 + 5.6), (255, 255, 255)))
        L.append((box(hx + 9.0, z0 + 4.5, x0 + w, z0 + 5.6), (255, 255, 255)))
    elif scene == "baby":                      # EMMA: newborn swaddled, knit hat, stars
        L += _grad(x0, z0, w, h, (252, 228, 236), (244, 204, 220))
        for j in range(9):
            u, v = (j * 41 % 100) / 100, (j * 67 % 100) / 100
            L.append((G.star(x0 + 4 + (w - 8) * u, z0 + 8 + (h - 14) * v, 1.8, 0.8), (255, 255, 255)))
        moon = G.circle(x0 + w * 0.84, z0 + h * 0.78, 6.0, 48).difference(G.circle(x0 + w * 0.84 + 2.8, z0 + h * 0.8, 5.2, 48))
        L.append((moon, (252, 220, 140)))
        lay, A = person("fm_baby", 0, cx, z0 + h * 0.86, 44.0, z0)
        L += lay
        bx, hz, hr, hrz = A["cx"], A["hz"], A["hr"], A["hrz"]
        wrap = unary_union([G.ellipse(bx, A["sh_top"] - 3, A["sh_rx"] * 0.95, 7, 48),
                            box(bx - A["sh_rx"] * 0.95, z0 - 2, bx + A["sh_rx"] * 0.95, A["sh_top"] - 3)])
        L.append((wrap, (250, 214, 226)))
        L.append((_arc_band(bx - hr * 1.6, A["sh_top"] - 4, hr * 2.2, 14, -70, 5, 2.2), (236, 180, 200)))
        L.append((_arc_band(bx + hr * 1.6, A["sh_top"] - 4, hr * 2.2, 14, 185, 250, 2.2), (236, 180, 200)))
        hat = G.ellipse(bx, hz + hrz * 0.35, hr * 1.06, hrz * 0.78, 64).intersection(box(bx - 40, hz + hrz * 0.42, bx + 40, hz + 60))
        L.append((hat, (150, 206, 190)))
        L.append((G.rrect(hr * 2.2, hrz * 0.26, hrz * 0.12, bx - hr * 1.1, hz + hrz * 0.36), (120, 184, 168)))
        for j in range(-4, 5):
            L.append((box(bx + j * hr * 0.24 - 0.25, hz + hrz * 0.4, bx + j * hr * 0.24 + 0.25, hz + hrz * 0.58),
                      (104, 166, 150)))
        L.append((G.circle(bx, hz + hrz * 1.16, hr * 0.28, 24), (250, 250, 246)))
    elif scene == "toddler":                   # JACK: toddler on the grass with a beach ball
        L += _grad(x0, z0, w, h, (176, 220, 246), (226, 242, 250))
        L.append((_cloud(x0 + w * 0.2, z0 + h * 0.84, 3.0), (255, 255, 255)))
        L.append((_cloud(x0 + w * 0.8, z0 + h * 0.76, 3.4), (255, 255, 255)))
        L.append((box(x0 - 1, z0 - 1, x0 + w + 1, z0 + h * 0.3), (120, 180, 92)))
        for j in range(18):
            gx = x0 + 2 + j * 3.8
            L.append((Polygon([(gx, z0 + h * 0.3 - 0.5), (gx + 1.0, z0 + h * 0.3 + 2.2), (gx + 2.0, z0 + h * 0.3 - 0.5)]),
                      (120, 180, 92)))
        lay, A = person("fm_jack", 2, cx - 4.0, z0 + h * 0.86, 42.0, z0)
        L += lay
        bx, bz, br = cx + 18.0, z0 + 10.5, 10.0
        ball = G.circle(bx, bz, br, 64)
        cols = [(232, 70, 60), (255, 255, 255), (250, 200, 60), (255, 255, 255), (60, 130, 210), (255, 255, 255)]
        for j, c in enumerate(cols):
            a0, a1 = math.radians(j * 60 + 20), math.radians(j * 60 + 80)
            wedge = Polygon([(bx, bz)] + [(bx + br * 1.2 * math.cos(a0 + (a1 - a0) * u / 8),
                                           bz + br * 1.2 * math.sin(a0 + (a1 - a0) * u / 8)) for u in range(9)])
            L.append((wedge.intersection(ball), c))
        L.append((G.circle(bx, bz, 2.0, 16), (255, 255, 255)))
        L.append((G.ellipse(bx - 3.5, bz + 4.5, 2.4, 1.2, 16, 30), (255, 255, 255)))
        for sx in (-1, 1):                                  # two little hands on the ball
            L.append((G.ellipse(bx + sx * 7.5 - 1.5, bz + 5.0, 2.8, 2.2, 16), EXTRA_LOOKS["fm_jack"]["skin"]))
    else:
        L += _grad(x0, z0, w, h, (220, 220, 220), (190, 190, 190))
    return [(g, c) for g, c in L if g is not None and not g.is_empty]


def _arc_band(cx, cz, r, rz, a0, a1, wdt):
    return BB._arc(cx, cz, r, rz, a0, a1, wdt)


# ---------------------------------------------------------------- print files
def _shelf(sizes, bed=BED, rotate=False):
    """Shelf-pack (w, h) mm sizes (+3 mm gaps) into beds. rotate=True lays every part landscape first.
    Returns [[(index, x, y, rotated)], ...] per bed."""
    g = 3.0
    items = []
    for i, (w, h) in enumerate(sizes):
        rot = rotate and h > w
        items.append((i, (h, w) if rot else (w, h), rot))
    items.sort(key=lambda it: (-it[1][1], -it[1][0]))
    beds, cur, x, y, row_h = [], [], g, g, 0.0
    for i, (w, h), rot in items:
        if x + w + g > bed[0]:
            x, y, row_h = g, y + row_h + g, 0.0
        if y + h + g > bed[1]:
            beds.append(cur)
            cur, x, y, row_h = [], g, g, 0.0
        cur.append((i, x, y, rot))
        x += w + g
        row_h = max(row_h, h)
    if cur:
        beds.append(cur)
    return beds


def best_shelf(sizes, bed=BED):
    a, b = _shelf(sizes, bed, False), _shelf(sizes, bed, True)
    return b if len(b) < len(a) else a


def pack(cells, out_dir, base, bed=BED):
    """Pack RGBA cells (PROD_DPI) into landscape 20 x 12 in UV beds (rotating parts when that saves a bed);
    magenta cut-registration boxes. Returns [(file, w_mm, h_mm, n_parts)]."""
    from PIL import Image, ImageDraw
    px = PROD_DPI / 25.4
    sizes = [(im.size[0] / px, im.size[1] / px) for _, im in cells]
    files = []
    os.makedirs(out_dir, exist_ok=True)
    for bi, placed in enumerate(best_shelf(sizes, bed)):
        ims = []
        for i, x, y, rot in placed:
            im = cells[i][1].rotate(90, expand=True) if rot else cells[i][1]
            ims.append((im, int(x * px), int(y * px)))
        Wd = max(x + im.size[0] for im, x, _ in ims) + int(3 * px)
        Hd = max(y + im.size[1] for im, _, y in ims) + int(3 * px)
        s = Image.new("RGBA", (Wd, Hd), (255, 255, 255, 0))
        for im, x, y in ims:
            s.paste(im, (x, y), im)
        d = ImageDraw.Draw(s)
        for im, x, y in ims:
            d.rectangle([x - 1, y - 1, x + im.size[0], y + im.size[1]], outline=(255, 0, 255, 255), width=1)
        f = os.path.join(out_dir, f"{base}_{bi + 1}_600dpi.png")
        s.save(f, dpi=(PROD_DPI, PROD_DPI))
        files.append((f, Wd / px, Hd / px, len(placed)))
    return files


def _white_underlayer(im):
    """Separate white-ink channel for the printer: opaque wherever colour is printed (clear elsewhere)."""
    from PIL import Image
    a = im.split()[3]
    w = Image.new("RGBA", im.size, (0, 0, 0, 0))
    w.putalpha(a)
    return w


def _msize(row):
    sh = marker_shape(0, row)
    x0, y0, x1, y1 = sh.bounds
    return (x1 - x0, y1 - y0)


def markers_per_bed(rows=None):
    """Average markers per bed when 6 orders' markers (this mix of rows) are ganged together."""
    rows = rows or [m.get("row") or ("front" if i % 2 == 0 else "back") for i, m in enumerate(MILESTONES)]
    sizes = [_msize(r) for r in rows] * 6
    return len(sizes) / len(best_shelf(sizes))


def addon_per_bed(row="front"):
    sizes = [_msize(row)] * 40
    beds = best_shelf(sizes)
    return len(beds[0])


def strips_per_bed():
    return int((BED[1] - 3) // (H_STRIP + 3))


def uv_dir(slug):
    return os.path.join(ROOT, "05_3D_Models", slug, "uv")


def save_tex(slug, name, sh, layers, paste, meta):
    """RGBA texture (alpha = printed) for the render, plus a GLB copy where clear areas are 30% opaque."""
    from PIL import Image
    d = uv_dir(slug)
    im = BB.paint(sh, layers, paste, TEX_PX_MM, os.path.join(d, f"{name}.png"))
    a = im.split()[3].point(lambda v: max(v, 70))
    bg = Image.new("RGBA", im.size, (226, 236, 240, 255))
    bg.alpha_composite(im)
    bg.putalpha(a)
    bg.save(os.path.join(d, f"{name}_glb.png"))
    meta["uv"][name] = {"file": f"{name}.png", "glb": f"{name}_glb.png", "bounds": list(sh.bounds)}


# ---------------------------------------------------------------- build
def _find_photos(folder):
    return BB._find_photos(folder)


def build(milestones=None, photos=None, future=FUTURE, prod_dir=None, tex=True):
    ms = [dict(m) for m in (milestones or MILESTONES)][:8]
    photos = _find_photos(ART_PHOTOS) if photos is None else photos
    for i, m in enumerate(ms):
        m.setdefault("colour", COLOUR_CYCLE[i % len(COLOUR_CYCLE)])
        m["photo"] = m.get("photo") or photos.get(str(i + 1)) or photos.get(m["caption"].split("—")[0].strip().upper())
    y0, y1, k, xf = scale(ms, future)
    warn = assign_rows(ms, xf)
    parts = [
        Part("wall_plate", "birch_3", wall_plate(), poses=[upright(0, Y_PLATE, 0)],
             note="Back layer against the wall: 2 keyhole slots 300 mm apart. Back wall of the back groove"),
        Part("back_spacer", "walnut_3", back_spacer(), poses=[upright(0, Y_BSPC, 0)],
             note=f"Bar up to z {Z_BF:.0f} = back groove floor; full-height end posts close the groove; 2 screw-head "
                  "pockets. Its 3.2 mm thickness IS the groove width"),
        Part("mid_wall", "walnut_3", mid_wall(), poses=[upright(0, Y_MID, 0)],
             note="Middle wall: front of the back groove, back of the front groove"),
        Part("front_spacer", "walnut_3", front_spacer(), poses=[upright(0, Y_FSPC, 0)],
             note=f"Bar up to z {Z_FF:.0f} = front groove floor; full-height end posts carry the end caps"),
        Part("timeline_strip", UV_MAT, strip_shape(), poses=[upright(0, Y_STRIP, 0)],
             note="Clear front face, UV printed: the timeline line, a tick + label per year, milestone nodes, dashed "
                  "future with empty-slot rings. Taped to the front spacer bar"),
        Part("end_cap", "walnut_6", end_cap(), poses=[upright(0, Y_STRIP, 0), upright(L_RAIL - POST_W, Y_STRIP, 0)],
             note="Ring-topped end cap x 2 (the timeline's end dots), glued on the front spacer's end posts"),
    ]
    s_layers, s_printed = strip_layers(ms, future)
    parts[4].photo = s_printed
    prims = [("timeline_strip", strip_shape(), s_layers, None)]
    for i, m in enumerate(ms):
        x = xf(year_of(m["caption"]))
        sh = marker_shape(x, m["row"])
        layers, paste, printed = marker_layers(x, m)
        nm = f"marker_{i + 1}_{''.join(c for c in m['caption'].split('—')[0].lower() if c.isalnum())[:12]}"
        prims.append((nm, sh, layers, paste))
        parts.append(Part(nm, UV_MAT, sh, photo=printed,
                          poses=[upright(0, Y_FRONT_MK if m["row"] == "front" else Y_BACK_MK, 0)],
                          note=f"\"{m['caption']}\" marker ({m['row']} row), UV printed; drops into the "
                               f"{m['row']} groove at {year_of(m['caption'])} on the printed scale"))
    prod_dir = prod_dir or os.path.join(ROOT, "06_Production_Files", SLUG, "uv_print")
    meta = {"uv": {}}
    m_cells, s_cells = [], []
    for nm, sh, layers, paste in prims:
        if tex:
            save_tex(SLUG, nm, sh, layers, paste, meta)
        im = BB.paint(sh, layers, paste, PROD_DPI / 25.4)
        (s_cells if nm == "timeline_strip" else m_cells).append((nm, im))
    sheets = pack(m_cells, prod_dir, "markers_ganged") + pack(s_cells, prod_dir, "strip")
    pack([(n, _white_underlayer(im)) for n, im in m_cells], prod_dir, "markers_WHITE_underlayer")
    pack([(n, _white_underlayer(im)) for n, im in s_cells], prod_dir, "strip_WHITE_underlayer")
    if tex:
        os.makedirs(uv_dir(SLUG), exist_ok=True)
        json.dump(meta, open(os.path.join(uv_dir(SLUG), "post.json"), "w", encoding="utf-8"), indent=1)
    return parts, sheets, ms, warn, (y0, y1, k)


# ---------------------------------------------------------------- costing (costing.py rates, brag-board method)
RATE_ALIAS = {UV_MAT: "acrylic_clear_3"}
HW_COST, BOX_COST = 2.40, 7.00      # 2 screws + 2 anchors + glue sachet + clear tape; long kit box ~54 x 26 x 5 cm
ADDON_BOX = 1.50                    # rigid mailer + backing card for an add-on marker
PRICE = 149
ADDON_PRICE = 22


def cost(parts, price, n=10, layouts_per_order=None):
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


def setup_share(n_markers, rows=None):
    return n_markers / markers_per_bed(rows) + 1.0 / strips_per_bed()


def addon_cost(price=ADDON_PRICE, m=None):
    m = dict(m or MILESTONES[-1])
    m.setdefault("row", "front")
    sh = marker_shape(0, m["row"])
    _, _, printed = marker_layers(0, m)
    route, sqft, cut_rate = costing.RATES["acrylic_clear_3"][:3]
    x0, y0, x1, y1 = sh.bounds
    mat = (x1 - x0) / 25.4 * (y1 - y0) / 25.4 / 144 * costing.WASTE * sqft
    cut = sh.boundary.length / 25.4 * cut_rate
    uv = printed.area / 92903.04 * costing.UV_SQFT
    setup = costing.UV_SETUP / addon_per_bed(m["row"])
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    unit = mat + cut + uv + setup + ADDON_BOX + fee
    return unit, (price - unit) / price


PHOTO_NOTE = ("RENDER PHOTOS: hand-drawn flat placeholder vignettes (shapely geometry, faces from the brag board's "
              "portrait drawer): WE MET = a couple under string lights on an evening street; MARRIED = bride (veil, "
              "flower crown, bouquet) and groom (suit, bow tie) under a flower arch with confetti; FIRST HOME = a "
              "cottage with a heart on the door, tree, picket fence; EMMA = a newborn swaddled in a knit hat under "
              "stars and a moon; JACK = a toddler in striped overalls with a beach ball. Codex image generation was "
              "not used (round 15 rule: no Codex, no API). For a real-looking render put 1.png .. 5.png in "
              "art/family-milestone-timeline/photos/ and re-run; build() pastes them into the photo windows.")


# ---------------------------------------------------------------- products
def make_product():
    parts, sheets, ms, warn, (y0, y1, k) = build()
    rows = [m["row"] for m in ms]
    share = setup_share(len(ms), rows)
    cg, mg, routes = cost(parts, PRICE, 10, share)
    c1, m1, _ = cost(parts, PRICE, 10, 2.0)
    p50 = next(p for p in range(60, 500) if cost(parts, p, 10, share)[1] >= 0.5)
    a_c, a_m = addon_cost()
    a50 = next(p for p in range(6, 80) if addon_cost(p)[1] >= 0.5)
    mpb, apb = markers_per_bed(rows), addon_per_bed()
    route_txt = ", ".join(f"{kk} ${v:.2f}" for kk, v in routes.items())
    H = max(p.shape.bounds[3] for p in parts)
    D = TP + 3 * TB + TE
    sheet_txt = "; ".join(f"{os.path.basename(f)} {w:.0f} x {h:.0f} mm ({n} parts)" for f, w, h, n in sheets)
    summary = (f"Wall-mounted family timeline, {L_RAIL:.0f} x {D:.1f} x {H:.0f} mm ({L_RAIL / 25.4:.1f} x "
               f"{D / 25.4:.1f} x {H / 25.4:.1f} in). A walnut rail with a clear printed timeline face (a tick and "
               f"label for every year {y0 - 1}-{y1 + 1}, a coloured node under each milestone, a dashed line and "
               f"empty rings for the future) and ring-topped end caps; {len(ms)} clip-on clear acrylic milestone "
               f"markers, each UV printed with a {PH_W:.0f} x {PH_H:.0f} mm photo, the caption and the date, stand "
               "in two grooves at their own year, low front row and raised back row alternating. Room on the right "
               "for future milestones (add-on markers sold separately).")
    hardware = [
        "2 x #6 x 1-1/4 in pan-head wood screws (head 6.7 mm) + 2 x #6 plastic drywall anchors",
        "Wood glue (Titebond II), 5 ml sachet - the 4 rail layers and the 2 end caps",
        "Clear double-sided mounting tape, 6 mm x 450 mm (e.g. 3M VHB clear) - the printed strip to the front spacer",
    ]
    assembly = [
        "Glue the back spacer (the walnut layer with the low bar and 2 small pockets) onto the birch wall plate "
        "(the layer with 2 keyhole slots), ends and bottom edges flush, pockets over the keyholes.",
        "Glue the plain walnut mid wall onto the back spacer, edges flush. Wipe at once any glue that squeezes up "
        "into the gap above the low bar (the back groove) with a folded paper towel.",
        "Glue the front spacer (the layer with the lowest bar) onto the mid wall, edges flush, and clear the front "
        "groove the same way. Weigh the rail flat on a table for 1 hour.",
        "Stick the clear tape along the FRONT of the front spacer's low bar, peel the film off the printed "
        "timeline strip and press it on between the two end posts, bottom edges flush, print facing out.",
        "Glue a ring end cap onto each end post, bottom edges flush, so they hold the strip ends. Let it dry 1 hour.",
        "Hang it: mark two points 300 mm apart on a level line, drill and fit the anchors, drive the screws until "
        "the heads stand 3.5 mm off the wall, slip the keyholes over them and push the rail down 5 mm.",
        "Peel the film off the markers. Each marker's stem drops into its groove (short stems in the front groove, "
        "tall stems in the back one); slide it until its stem sits above its year node on the printed line. "
        "New milestone? Order an add-on marker and drop it in at its year on the empty right-hand side.",
    ]
    fulfil = (
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who |\n|---|---|\n"
        "| Cut the walnut 3.2 back spacer, mid wall, front spacer and the 2 walnut 6.4 end caps | Ponoko |\n"
        "| Cut the hidden birch 3 wall plate | Pololu |\n"
        f"| UV print (colour + white underlayer) and cut the clear markers ({sheet_txt}); markers ganged "
        f"~{mpb:.1f} per bed (~{mpb / len(ms):.1f} orders), strips ganged {strips_per_bed()} per bed in a weekly strip run | Pololu |\n"
        "| Screws, anchors, glue sachet, clear tape | Hardware supplier, drop-shipped to the packer |\n"
        "| Per order: captions + dates + photos -> `python kit_family_milestone_timeline.py --csv orders.csv`; "
        "check the photo crops and the CHECK flags (markers too close in time) | Andrew (about 5-10 minutes) |\n"
        "| Add-on markers: collect the week's orders -> `--addon addons.csv` -> one ganged bed to Pololu, "
        "mailed flat in a rigid mailer | Andrew (weekly batch) + Pololu |\n"
        "| Glue 4 layers + 2 caps, tape the strip, hang on 2 screws, drop in the markers (about 20 minutes + glue) | Customer |\n\n"
        "Still needs Andrew's hands: collecting the photos and checking crops (remove with an upload form that "
        "crops each photo and writes the CSV) and batching the weekly add-on and strip runs (a fixed weekly print "
        "day keeps the $50 setups shared). Two vendors meet at the packer: Ponoko (walnut) and Pololu (birch "
        "plate, all printed clear acrylic); an add-on order touches Pololu only.")
    addon_txt = (
        f"ADD-ON MARKER PRODUCT (separate listing + separate product `{ADDON_SLUG}`): one clear UV-printed milestone "
        "marker (photo, caption, date, colour) matching the rail, front- or back-row stem (the order form picks "
        f"the row from the family's existing years). PRICE ${ADDON_PRICE} (market $15-22 per add-on piece); "
        f"extra markers bought with the rail ${ADDON_PRICE - 4} each. Cost at costing.py rates, ganged in the weekly "
        f"add-on bed ({apb} markers share one $50 setup = ${costing.UV_SETUP / apb:.2f}/marker) + ${ADDON_BOX:.2f} "
        f"mailer + card fee: ${a_c:.2f} -> margin {a_m * 100:.0f}% at ${ADDON_PRICE} (50% needs ${a50}). Never print "
        "a lone add-on on its own $50 layout.")
    flags = (" GENERATOR FLAGS for the sample: " + "; ".join(warn) + ".") if warn else ""
    return Product(
        SLUG, "Family Milestone Timeline", PRICE, "home", summary, parts,
        camera="wall", stand="wall", priority=1, hardware=hardware, assembly=assembly,
        sample_text=" / ".join(f"{m['caption']} ({m['date']})" for m in ms),
        personalization=(
            "1-8 milestones, each: caption ending in the year (e.g. \"WE MET — 2012\", up to ~20 characters), "
            "date line (e.g. \"AUGUST 4\", optional), colour (" + ", ".join(COLOURS) + ") and one photo (any "
            "size, landscape works best, cropped automatically to 68 x 60 mm). The printed scale runs from the "
            f"year before the first milestone to {FUTURE} years after the last (or {THIS_YEAR + 2}+), adjustable. "
            "CSV batch: python kit_family_milestone_timeline.py --csv orders.csv (order_id, captions, dates, "
            "colours, photos, future); add-ons: --addon addons.csv (order_id, caption, date, colour, photo, row)."),
        process_notes=(
            "Built 2026-10-30 from the written concept (round 15 #208, no image). REPEAT-PURCHASE design like the "
            "grandparents brag board (its keyhole, pocket, paint and portrait helpers are imported unchanged). "
            "STRUCTURE: a 4-layer rail glued by the customer (hidden birch 3 wall plate with 2 keyholes / walnut "
            f"back spacer, floor z {Z_BF:.0f} / walnut mid wall {H_RAIL:.0f} mm / walnut front spacer, floor z "
            f"{Z_FF:.0f}) gives TWO grooves 3.2 mm wide and 18 mm deep, closed by the spacers' end posts. A clear "
            "printed timeline strip is taped on the front (walnut shows through) and the 2 walnut 6.4 ring end caps "
            "hold its ends. MARKERS: clear 3 mm acrylic, card "
            f"{CARD_W:.0f} x {CARD_H:.0f} mm on a {STEM_W:.0f} mm stem; front-row cards sit just above the rail, "
            "back-row cards above them on taller stems, so markers a few years apart overlap in x and each one "
            f"stands at its own year (scale {k:.1f} mm/year for the sample, {y0}-{y1}). 'Clip-on' = the stem drops "
            "into its groove and slides to its year; no flexing acrylic snaps (3 mm acrylic snaps crack). The "
            "generator alternates rows and flags CHECK when 3 milestones fall within ~3.5 years (cards collide). "
            "DEPTH: wall plate / back row 3 mm off the wall / mid wall / front row / clear strip / end caps 3.4 mm "
            "proud; the cards rise in 2 tiers above the rail. PHOTOS are the hero: "
            f"{PH_W:.0f} x {PH_H:.0f} mm in a white printed frame, colour caption band. PRINT: colour + white "
            "underlayer (separate white-ink file per layout), clear border left unprinted. TOLERANCE: Ponoko walnut "
            "3.2 +/-0.15 vs cast acrylic 3.0 (cast sheet can run +/-0.3): ask Pololu for the measured sheet "
            "thickness; TEST CUT the groove fit first. "
            "VENDOR SPLIT: Ponoko cuts the walnut (3 rail layers 3.2, 2 end caps 6.4); Pololu cuts the hidden birch "
            "wall plate and UV prints + cuts every clear acrylic part (strip + markers). "
            f"COST (costing.py rates, batch 10, ${HW_COST:.2f} hardware, ${BOX_COST:.2f} long kit box, card fee): "
            f"variable {route_txt}. UV setup: markers ganged ~{mpb:.1f} per bed, strips {strips_per_bed()} "
            f"per bed weekly -> {share:.2f} layouts per order -> unit ${cg:.2f}, MARGIN {mg * 100:.1f}% at "
            f"${PRICE}; a lone rush order (2 own layouts) ${c1:.2f} ({m1 * 100:.1f}%). 50% needs ${p50}. Market for "
            "a rail + 5 photo markers: $89-149, so the price sits at the top of the range. The cost is mostly cut "
            "length at the per-inch rates (four 0.5 m rail layers + the 0.46 m strip + 5 marker outlines) and the "
            "UV setup share. Price is a guess for Andrew to decide. " + addon_txt + flags + " "
            "FONTS (geom.FONTS keys, licence swap pending): captions/years Arial Bold (`sans_bold`), minor year "
            "labels Bahnschrift (`sans`); all art is own geometry. " + PHOTO_NOTE + " "
            "NEEDS A TEST CUT: marker stem fit in the 3.2 mm grooves (snug, not stiff), keyhole/pocket with a real "
            "#6 pan head, the tape hold of the strip, print registration on clear acrylic." + fulfil),
    )


def make_addon():
    m = dict(MILESTONES[-1], row="front")
    x = 0.0
    sh = marker_shape(x, "front")
    layers, paste, printed = marker_layers(x, m)
    meta = {"uv": {}}
    save_tex(ADDON_SLUG, "marker", sh, layers, paste, meta)
    json.dump(meta, open(os.path.join(uv_dir(ADDON_SLUG), "post.json"), "w", encoding="utf-8"), indent=1)
    BB.paint(sh, layers, paste, PROD_DPI / 25.4,
             os.path.join(ROOT, "06_Production_Files", ADDON_SLUG, "uv_print", "marker_600dpi.png"))
    a_c, a_m = addon_cost()
    a50 = next(p for p in range(6, 80) if addon_cost(p)[1] >= 0.5)
    mpb = addon_per_bed()
    H = sh.bounds[3] - sh.bounds[1]
    return Product(
        ADDON_SLUG, "Family Milestone Timeline - add-on marker", ADDON_PRICE, "home",
        f"Add-on milestone marker for the Family Milestone Timeline: one clear 3 mm acrylic marker, {CARD_W:.0f} x "
        f"{H:.0f} mm, UV printed with a {PH_W:.0f} x {PH_H:.0f} mm photo, a caption ending in the year and a date. "
        "It drops into the rail's front or back groove at its year on the printed scale.",
        [Part("marker", UV_MAT, sh, photo=printed, poses=[upright(0, 0, 0)],
              note=f"\"{m['caption']}\" add-on marker (front-row stem), UV printed in the weekly add-on bed")],
        camera="wall", stand="wall", priority=2,
        hardware=["Rigid mailer + backing card (no hardware)"],
        assembly=["Peel the protective film off both faces.",
                  "Drop the stem into the groove named on the packing card (front or back) and slide the marker "
                  "until its stem sits above its year on the printed timeline."],
        sample_text=f"{m['caption']} ({m['date']})",
        personalization="Caption ending in the year (up to ~20 characters), date line, colour, one photo; the "
                        "order form picks the front or back row from the family's existing years. Weekly batch: "
                        "python kit_family_milestone_timeline.py --addon addons.csv.",
        process_notes=(
            "Separate product (the repeat purchase) for the family-milestone-timeline rail. Pololu only: clear "
            "acrylic 3 mm, UV colour + white underlayer, cut. Printed in a weekly ganged add-on bed "
            f"({mpb} markers per $50 setup = ${costing.UV_SETUP / mpb:.2f} each). COST at costing.py rates: "
            f"${a_c:.2f} incl. ${ADDON_BOX:.2f} rigid mailer and card fee -> MARGIN {a_m * 100:.0f}% at "
            f"${ADDON_PRICE} (market $15-22; 50% needs ${a50}). A lone marker on its own layout costs over $55: "
            "never print one alone. Customer pays shipping. If the scale on the family's strip ends before the new "
            "year, sell a reprinted timeline strip (decision for Andrew; strip cost ~$8 + a share of the weekly "
            "strip bed). " + PHOTO_NOTE),
    )


@product
def family_milestone_timeline():
    return make_product()


@product
def family_milestone_timeline_marker():
    return make_addon()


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
    man = []
    for i, r in enumerate(rows, 1):
        rec = {"row": i, "order_id": r.get("order_id", ""), "files": "", "markers": 0, "photos": 0, "status": ""}
        try:
            caps, dates, cols = _split(r.get("captions")), _split(r.get("dates")), _split(r.get("colours"))
            if not caps:
                raise ValueError("no captions")
            if len(caps) > 8:
                raise ValueError(f"{len(caps)} milestones > 8")
            ms = [dict(caption=c.upper(), date=(dates[j].upper() if j < len(dates) else ""),
                       colour=(cols[j].lower() if j < len(cols) else COLOUR_CYCLE[j % 10]), scene="none")
                  for j, c in enumerate(caps)]
            for m in ms:
                year_of(m["caption"])
            photos = _find_photos(r.get("photos", ""))
            fut = int(r.get("future") or FUTURE)
            oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
            d = os.path.join(out, oid)
            parts, sheets, mm, warn, _ = build(ms, photos, fut, prod_dir=d, tex=False)
            for p in parts:
                if p.material == UV_MAT:
                    R.write_part_files(p, d, p.name, f"{SLUG} - {p.name} - {model.MATERIALS[p.material]['label']}")
            n_ph = sum(1 for m in mm if m.get("photo"))
            st = "OK" if n_ph == len(mm) else f"CHECK: {len(mm) - n_ph} photo(s) missing"
            if warn:
                st = "CHECK: " + "; ".join(warn)
            rec.update(files=os.path.basename(d), markers=len(mm), photos=n_ph, status=st)
        except Exception as e:   # noqa: BLE001
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:5]:6} {rec['files'] or '-':30} {rec['markers']} markers")
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    print("->", out)
    return man


def run_addon(path, name=None):
    import csv
    import r12_corp as R
    rows = R.read_csv(path)
    bname = name or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(ROOT, "06_Production_Files", SLUG, "addon", bname)
    os.makedirs(out, exist_ok=True)
    cells, man = [], []
    for i, r in enumerate(rows, 1):
        rec = {"row": i, "order_id": r.get("order_id", ""), "caption": r.get("caption", ""), "file": "", "status": ""}
        try:
            m = dict(caption=r["caption"].upper(), date=(r.get("date") or "").upper(),
                     colour=(r.get("colour") or "blue").lower(), photo=r.get("photo") or None,
                     row=(r.get("row") or "front").lower(), scene="none")
            year_of(m["caption"])
            sh = marker_shape(0, m["row"])
            layers, paste, printed = marker_layers(0, m)
            oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
            base = f"{oid}_{R.tag(m['caption'])[:24]}"
            cells.append((base, BB.paint(sh, layers, paste, PROD_DPI / 25.4)))
            R.write_part_files(Part(base, UV_MAT, sh, photo=printed), out, base, f"{ADDON_SLUG} - {m['caption']}")
            rec.update(file=base, status="OK" if m["photo"] else "CHECK: no photo (placeholder grey)")
        except Exception as e:   # noqa: BLE001
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
    sheets = pack(cells, out, "addon_ganged") if cells else []
    if cells:
        pack([(n, _white_underlayer(im)) for n, im in cells], out, "addon_WHITE_underlayer")
    with open(os.path.join(out, "addon_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    for f, w_, h_, n in sheets:
        print(f"bed {os.path.basename(f)}: {n} markers, {w_:.0f} x {h_:.0f} mm")
    print("->", out)
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Family milestone timeline: personalised files per CSV row")
    ap.add_argument("--csv", help="columns order_id, captions [, dates, colours, photos, future]")
    ap.add_argument("--addon", help="columns order_id, caption [, date, colour, photo, row]")
    ap.add_argument("--name", default=None, help="batch folder name")
    ap.add_argument("--cost", action="store_true", help="print the cost estimate")
    a = ap.parse_args()
    if a.cost:
        parts, sheets, ms, warn, sc = build(tex=False, prod_dir=os.path.join(HERE, "__pycache__", "_fmt_cost"))
        for lay in (setup_share(len(ms), [m["row"] for m in ms]), None, 2.0):
            c, m, r = cost(parts, PRICE, 10, lay)
            print(f"setup layouts={lay}: unit ${c:.2f} margin {m * 100:.1f}%  {r}")
        print("markers per bed", markers_per_bed([m["row"] for m in ms]), "addon/bed", addon_per_bed(), "strips per bed", strips_per_bed(), "add-on", addon_cost())
        print("rows", [(m["caption"], m["row"]) for m in ms], "warn", warn, "scale", sc)
    elif a.csv:
        man = run_csv(a.csv, a.name)
        sys.exit(0 if all(m["status"].startswith(("OK", "CHECK")) for m in man) else 1)
    elif a.addon:
        man = run_addon(a.addon, a.name)
        sys.exit(0 if all(m["status"].startswith(("OK", "CHECK")) for m in man) else 1)
    else:
        ap.print_help()
