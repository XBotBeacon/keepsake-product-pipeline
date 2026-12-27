"""Round 15 kit (#190): a couples' date-night spinner that really spins and clicks.

Concept: 09_Ideabook/concepts/round15/PROMPT.md concept 190 (built from the written concept; no picture):
"A round white acrylic wheel is UV printed in 8 coloured wedges (...). It spins on a walnut stand with a pink
acrylic pointer and has an engraved "ALEX & JORDAN" plate. On a kitchen counter."

  wheel    200 mm (7.9 in) white cast acrylic 3 mm, UV colour printed full bleed (Pololu): 8 wedges, each a
           bright colour with a drawn icon and its caption (upright when the wedge stops under the pointer),
           a plum rim band with 8 white "light" dots, a plum hub ring.
  pivot    a real 608ZZ skate bearing (8 x 22 x 7 mm) glued into the wheel + a white acrylic hub ring (6 mm of
           acrylic round the bearing), on an M8 x 30 bolt through the walnut post with nylon spacers that clamp
           only the bearing's inner ring: the wheel spins for several seconds from a flick.
  click    8 brass M3 acorn nuts on M3 screws at the wedge boundaries are the pegs; a pink acrylic heart pointer
           hangs free on an M4 brass standoff above the wheel. The pegs flick its tongue aside (click, click) and
           gravity always brings it to rest BETWEEN two pegs, i.e. on one wedge.
  stand    walnut 6.4 mm (Ponoko): a slim post (2 glued tabs into the base), a 150 x 100 mm base and a rear gusset.
  plate    pink acrylic 3 mm, engraved "ALEX & JORDAN" (frosted letters), glued to the post foot and the base.

Personalisation (parameters): NAMES (the plate) and CAPTIONS (8 wedge captions, clockwise from the top).
CSV batch:  python kit_date_night_spinner.py --csv orders.csv [--name batch-name]
columns: names, caption_1 ... caption_8 (blank = default), optional icon_1 ... icon_8 (taco, popcorn, moon, pot,
dice, cone, notes, heart or none; blank = the default for that wedge), order_id. Per order it writes the wheel cut file +
600 dpi UV print PNG and the engraved plate; plus gang_layout.svg placing every wheel of the batch on Pololu's
24 x 48 in UV bed (one $50 setup for the whole batch).

Blender (generator -> 3D):
    python run_kits.py date-night-spinner
    blender -b --factory-startup --python blender_build.py -- --no-render date-night-spinner
    blender -b --factory-startup --python fixkit_post.py -- --samples 64 date-night-spinner
    blender -b --factory-startup --python date_night_spinner_blender.py -- --samples 64

World: x right, -y toward the viewer, z up, mm. Post front face at y = 0, base top at z = 6.4.
"""
import math
import os
import sys

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import fixkit_post
import geom as G
import model
import r12_corp as R
import r13_home as HM
import r14_home2 as H
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "date-night-spinner"

# ------------------------------------------------------------------ materials
WHEEL_MAT, HUB_MAT, PINK, WAL = "acrylic_white_3_uv", "acrylic_white_3", "acrylic_pink_3", "walnut_6"
model.MATERIALS.setdefault(WHEEL_MAT, dict(
    t=3.0, label="Cast acrylic, white 3 mm, UV colour printed (Pololu)", render="cream", laser=True))
model.MATERIALS.setdefault(PINK, dict(
    t=3.0, label="Cast acrylic, pink 3 mm (Ponoko stock colour)", render="pink_photo", laser=True))
R.RATE_ALIAS.setdefault(WHEEL_MAT, "acrylic_white_3")
R.RATE_ALIAS.setdefault(PINK, "acrylic_white_3")     # costed at the 3 mm cast-acrylic rate (no Ponoko table yet)
TINTS = {PINK: ((0.78, 0.018, 0.13), 0.08, 0.35)}      # linear RGB, roughness, coat: glossy pink cast acrylic

# ------------------------------------------------------------------ personalisation
NAMES = "ALEX & JORDAN"
CAPTIONS = ["TACO NIGHT", "MOVIE MARATHON", "STARGAZING", "COOK TOGETHER",
            "BOARD GAMES", "DESSERT RUN", "DANCE IN THE KITCHEN", "YOUR PICK"]   # clockwise from the top
ICONS = ["taco", "popcorn", "moon", "pot", "dice", "cone", "notes", "heart"]

# print palette (sRGB): (wedge colour, text/icon colour)
WHITE, PLUM = (255, 255, 255), (74, 28, 84)
WEDGE_COLOURS = [
    ((238, 112, 26), WHITE),     # orange
    ((214, 36, 62), WHITE),      # red
    ((34, 50, 128), WHITE),      # midnight blue (+ printed stars)
    ((40, 158, 86), WHITE),      # green
    ((126, 78, 198), WHITE),     # purple
    ((240, 84, 150), WHITE),     # pink
    ((14, 158, 170), WHITE),     # teal
    ((255, 184, 0), PLUM),       # gold
]

T6 = model.MATERIALS[WAL]["t"]      # 6.4
T3 = 3.0
C = SLOT_CLEARANCE

# ------------------------------------------------------------------ dimensions (mm)
R_WHEEL = 100.0          # 200 mm wheel
R_BAND = 90.0            # plum rim band r 90..100
R_PEG = 95.0             # pegs (M3 acorn nuts) on the band, at the wedge boundaries
PEG_HOLE = 3.2
R_HUB_RING = 26.5        # plum hub ring r 23..26.5, white centre
BORE = 22.0              # 608ZZ outer diameter (glued, slip fit + gel CA)
HUB_R = 20.0             # white acrylic hub ring behind the wheel
R_TXT_IN, R_TXT_OUT = 44.0, 86.5
CAP_SPREAD = 1.25        # captions: at most 25% bigger than the smallest, so the wheel reads as one set
CAP_FONT = "sans"        # geom.FONTS key (a semi-condensed sans: long captions stay big)
SEP = 1.3                # white line between wedges
ZC = 141.0               # wheel centre height above the counter (wheel bottom 41)
TIP_R = 90.0             # pointer tongue tip radius (pegs r 91.8..98.2)
PIVOT_Z = ZC + 118.0     # pointer pivot (M4 standoff)
POST_W = 36.0
TAB_W = 10.0
TAB_X = (-10.0, 10.0)    # tab centres
BASE_W, BASE_D, BASE_Y0 = 150.0, 90.0, -55.0
GUS_D, GUS_H = 30.0, 78.0

# Y planes (front = more negative)
Y_POST_F = 0.0
Y_HUB = -5.0             # hub ring -5 .. -8
Y_WHEEL = -8.0           # wheel -8 .. -11 (printed face at -11)
Y_FACE = Y_WHEEL - T3
Y_PTR = -12.5            # pointer -12.5 .. -15.5 (M4 x 12 standoff + 0.5 mm nylon washer)
PLATE_W, PLATE_H, PLATE_Z0 = 140.0, 30.0, T6


# ------------------------------------------------------------------ helpers
def pol(r, a):
    return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))


def sector(r0, r1, a0, a1, n=48):
    pts = [pol(r1, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    pts += [pol(r0, a1 - (a1 - a0) * i / n) for i in range(n + 1)]
    return Polygon(pts)


def seg_angles(n=8):
    return [90.0 - 360.0 / n * k for k in range(n)]


def spoke_angles(n=8):
    return [a + 180.0 / n for a in seg_angles(n)]


def stroke(pts, w, smooth=False):
    if smooth:
        pts = HM.open_spline(pts, 8)
    return LineString(pts).buffer(w / 2, cap_style="round", join_style="round", quad_segs=6)


def norm_unit(g):
    minx, miny, maxx, maxy = g.bounds
    k = 1.0 / max(maxx - minx, maxy - miny)
    g = affinity.scale(g, k, k, origin=(0, 0))
    minx, miny, maxx, maxy = g.bounds
    return affinity.translate(g, -(minx + maxx) / 2, -(miny + maxy) / 2)


# ------------------------------------------------------------------ icons (own geometry, unit size)
def ic_taco():
    """A taco on its side (like the familiar emoji): the folded shell as a dome with its thickness line, the
    filling frilling out along the open bottom edge, tilted a little."""
    shell = G.circle(0, -0.08, 0.5, 72).intersection(box(-1, -0.08, 1, 1))
    inner = G.circle(0, -0.08, 0.37, 72).exterior.buffer(0.035).intersection(box(-1, -0.02, 1, 1))
    frill = unary_union([G.circle(x, -0.12, 0.1, 24) for x in (-0.4, -0.22, -0.04, 0.14, 0.32)] +
                        [G.circle(x, -0.2, 0.07, 16) for x in (-0.31, -0.13, 0.05, 0.23)])
    frill = frill.difference(shell.buffer(0.04))
    g = unary_union([shell.difference(inner), frill])
    return affinity.rotate(g, 14, origin=(0, 0))


def ic_popcorn():
    bucket = Polygon([(-0.32, 0.12), (0.32, 0.12), (0.22, -0.5), (-0.22, -0.5)])
    stripes = unary_union([Polygon([(x - 0.05, 0.12), (x + 0.05, 0.12), (x * 0.7 + 0.035, -0.5),
                                    (x * 0.7 - 0.035, -0.5)]) for x in (-0.16, 0.0, 0.16)])
    corn = unary_union([G.circle(x, y, r, 24) for x, y, r in
                        ((-0.26, 0.2, 0.12), (-0.08, 0.28, 0.14), (0.12, 0.27, 0.13), (0.28, 0.19, 0.11),
                         (0.02, 0.42, 0.11), (-0.18, 0.38, 0.1), (0.2, 0.4, 0.09))])
    return unary_union([bucket.difference(stripes), corn.difference(bucket.buffer(0.03))])


def ic_moon():
    moon = G.circle(0, 0, 0.42, 48).difference(G.circle(0.2, 0.16, 0.36, 48))
    stars = unary_union([G.star(0.3, -0.18, 0.13, 0.055), G.star(0.42, 0.32, 0.09, 0.04)])
    return unary_union([moon, stars])


def ic_pot():
    body = G.rrect(0.8, 0.5, 0.1, -0.4, -0.5)
    lid = G.rrect(0.9, 0.1, 0.04, -0.45, 0.04)
    knob = G.rrect(0.16, 0.1, 0.04, -0.08, 0.13)
    handles = unary_union([G.rrect(0.16, 0.1, 0.05, -0.56, -0.16), G.rrect(0.16, 0.1, 0.05, 0.4, -0.16)])
    steam = unary_union([stroke([(x - 0.04, 0.3), (x + 0.05, 0.38), (x - 0.04, 0.47), (x + 0.03, 0.56)], 0.08, True)
                         for x in (-0.22, 0.0, 0.22)])
    return unary_union([body, lid, knob, handles, steam])


def ic_dice():
    def die(cx, cy, s, ang, pips):
        d = G.rrect(s, s, s * 0.16, cx - s / 2, cy - s / 2)
        p = unary_union([G.circle(cx + a * s * 0.27, cy + b * s * 0.27, s * 0.09, 16) for a, b in pips])
        return affinity.rotate(d.difference(p), ang, origin=(cx, cy))
    a = die(-0.2, -0.12, 0.56, -12, [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)])
    b = die(0.24, 0.16, 0.44, 18, [(-1, -1), (1, 1)])
    return unary_union([a, b.difference(a.buffer(0.05))])


def ic_cone():
    scoop = unary_union([G.circle(0, 0.2, 0.27, 40), G.circle(-0.2, 0.08, 0.13, 24), G.circle(0.2, 0.08, 0.13, 24)])
    cone = Polygon([(-0.27, 0.02), (0.27, 0.02), (0.0, -0.52)])
    hatch = unary_union([LineString([(x, 0.1), (x + 0.4, -0.6)]).buffer(0.03) for x in (-0.25,)] +
                        [LineString([(x, 0.1), (x - 0.4, -0.6)]).buffer(0.03) for x in (0.25,)])
    cherry = G.circle(0.04, 0.53, 0.07, 16)
    return unary_union([scoop, cone.difference(hatch).difference(scoop.buffer(0.04)), cherry])


def ic_notes():
    heads = unary_union([G.ellipse(-0.24, -0.34, 0.15, 0.11, 32, 25), G.ellipse(0.26, -0.22, 0.15, 0.11, 32, 25)])
    stems = unary_union([box(-0.13, -0.32, -0.07, 0.36), box(0.37, -0.2, 0.43, 0.48)])
    beam = Polygon([(-0.13, 0.36), (0.43, 0.48), (0.43, 0.32), (-0.13, 0.2)])
    return unary_union([heads, stems, beam])


def ic_heart():
    return G.heart(0, 0, 1.0)


ICON_LIB = {"taco": ic_taco, "popcorn": ic_popcorn, "moon": ic_moon, "pot": ic_pot, "dice": ic_dice,
            "cone": ic_cone, "notes": ic_notes, "heart": ic_heart}


def icon(name, cx, cy, s):
    return affinity.translate(affinity.scale(norm_unit(ICON_LIB[name]()), s, s, origin=(0, 0)), cx, cy)


# ------------------------------------------------------------------ captions
def _wraps(label):
    words = label.split()
    opts = [[label]]
    for i in range(1, len(words)):
        opts.append([" ".join(words[:i]), " ".join(words[i:])])
    for i in range(1, len(words)):
        for j in range(i + 1, len(words)):
            opts.append([" ".join(words[:i]), " ".join(words[i:j]), " ".join(words[j:])])
    return opts


def fit_caption(label, n=8, font=CAP_FONT, track=0.3, max_cap=10.0):
    """Largest caption that fits the wedge (canonical frame: wedge pointing up, text upright).
    Returns (geometry, cap, lines, bottom y of the block)."""
    th = math.tan(math.radians(180.0 / n))
    edge = (SEP / 2) / math.cos(math.radians(180.0 / n)) + 2.6      # margin to the wedge edge

    def halfw(y):
        return y * th - edge

    best = None
    for lines in _wraps(label):
        w10 = [G.text_width(s, font, 10.0) for s in lines]
        for cap20 in range(200, 89, -2):           # 10.0 .. 4.5 mm caps
            cap = cap20 / 20
            if cap > max_cap + 1e-9:
                continue
            pitch = cap * 1.38
            ws = [w * cap / 10 + track * (len(s) - 1) for w, s in zip(w10, lines)]
            found = None
            top = R_TXT_OUT
            while top - cap - pitch * (len(lines) - 1) >= R_TXT_IN:
                ok = True
                for i, w in enumerate(ws):
                    t = top - i * pitch
                    if w / 2 > halfw(t - cap) or math.hypot(w / 2, t) > R_TXT_OUT:
                        ok = False
                        break
                if ok:
                    found = top
                    break
                top -= 0.5
            if found is not None:
                score = cap * (1.0 if len(lines) == 1 else 0.97 if len(lines) == 2 else 0.93)
                if best is None or score > best[0]:
                    best = (score, cap, lines, found)
                break
    if best is None:
        raise ValueError(f"caption {label!r} does not fit a wedge; shorten it")
    _, cap, lines, top = best
    pitch = cap * 1.38
    geo = unary_union([G.text(s, font, cap, 0.0, top - cap - i * pitch, "center", track)
                       for i, s in enumerate(lines)]).buffer(0.12)     # print weight: a touch bolder
    return geo, cap, lines, top - cap - pitch * (len(lines) - 1)


# ------------------------------------------------------------------ wheel print
def wheel_print(captions, icons=None):
    """[(geometry, rgb)] in wheel-local mm (centre 0, 0), painted in order; plus caption caps."""
    icons = list(icons or ICONS)
    n = len(captions)
    h = 180.0 / n
    seps = unary_union([LineString([(0, 0), pol(R_WHEEL + 3, s)]).buffer(SEP / 2, cap_style="flat")
                        for s in spoke_angles(n)])
    layers, caps = [], []
    cmax = min(fit_caption(c, n)[1] for c in captions) * CAP_SPREAD
    for k, (lab, a) in enumerate(zip(captions, seg_angles(n))):
        col, ink = WEDGE_COLOURS[k % len(WEDGE_COLOURS)]
        wedge = sector(R_HUB_RING - 1.0, R_BAND + 1.0, a - h, a + h).difference(seps)
        layers.append((wedge, col))
        txt, cap, lines, bottom = fit_caption(lab, n, max_cap=cmax)
        caps.append(cap)
        # icon between the hub ring and the caption
        gap0, gap1 = R_HUB_RING + 2.0, bottom - 2.5
        yc = (gap0 + gap1) / 2
        s = min(15.0, gap1 - gap0, 2 * (yc - 7.0) * math.tan(math.radians(h)) - 5.0)
        ic = icon(icons[k % len(icons)], 0.0, yc, s) if s >= 7.0 and icons[k % len(icons)] in ICON_LIB else None
        art = unary_union([txt] + ([ic] if ic is not None else []))
        extras = None
        if icons[k % len(icons)] == "moon":      # stargazing: a sprinkle of printed stars
            pts = [(-17, 80, 1.5), (16, 76, 1.3), (-23, 64, 1.0), (21, 58, 1.2), (-10, 33, 0.9), (10, 37, 1.0),
                   (-13, 50, 0.8), (14, 47, 0.8)]
            st = unary_union([G.star(x, y, r * 1.8, r * 0.75) for x, y, r in pts])
            st = st.difference(art.buffer(2.0)).intersection(
                sector(R_HUB_RING + 2, R_BAND - 2, 90 - h + 2.5, 90 + h - 2.5))
            extras = st
        rot = a - 90.0
        art = affinity.rotate(art, rot, origin=(0, 0))
        layers.append((art, ink))
        if extras is not None and not extras.is_empty:
            layers.append((affinity.rotate(extras, rot, origin=(0, 0)), (255, 244, 200)))
    # rim band + light dots, hub ring
    band = G.circle(0, 0, R_WHEEL + 2, 180).difference(G.circle(0, 0, R_BAND, 180))
    layers.append((band, PLUM))
    dots = unary_union([G.circle(*pol(R_PEG, a), 1.9, 20) for a in seg_angles(n)])
    layers.append((dots, (255, 236, 170)))
    pegpads = unary_union([G.circle(*pol(R_PEG, a), 3.8, 24) for a in spoke_angles(n)])
    layers.append((pegpads, (150, 96, 160)))        # soft ring under each brass peg
    layers.append((G.circle(0, 0, R_HUB_RING, 96).difference(G.circle(0, 0, R_HUB_RING - 3.5, 96)), PLUM))
    hearts = unary_union([affinity.rotate(G.heart(0, R_HUB_RING - 9.5, 4.6), a - 90, origin=(0, 0))
                          for a in spoke_angles(n)])
    layers.append((hearts, (240, 84, 150)))
    return layers, caps


def wheel_outline(n=8):
    holes = unary_union([G.circle(*pol(R_PEG, a), PEG_HOLE / 2, 24) for a in spoke_angles(n)] +
                        [G.circle(0, 0, BORE / 2, 64)])
    return G.circle(0, 0, R_WHEEL, 240).difference(holes)


# ------------------------------------------------------------------ name plate
def plate_parts(names):
    shape = G.rrect(PLATE_W, PLATE_H, 6.0, -PLATE_W / 2, PLATE_Z0)
    cap = 9.0
    max_w = PLATE_W - 30.0
    w = G.text_width(names, "sans_bold", cap) + 0.6 * (len(names) - 1)
    if w > max_w:
        cap = max(6.0, cap * max_w / w)
    yb = PLATE_Z0 + PLATE_H / 2 - cap / 2
    txt = G.text(names, "sans_bold", cap, 0.0, yb, "center", 0.6, max_w=max_w)
    tw = txt.bounds[2] - txt.bounds[0]
    hx = tw / 2 + 8.0
    hearts = unary_union([G.heart(sx * hx, PLATE_Z0 + PLATE_H / 2, 7.5) for sx in (-1, 1)])
    eng = unary_union([txt, hearts])      # no border line: engraving is billed by each block's box
    return shape, eng, cap


# ------------------------------------------------------------------ pointer
def pointer_shape():
    """Pink heart pointer, local origin = pivot. The heart sits round the pivot; a tapered tongue hangs down to
    TIP_R from the wheel centre and is what the pegs flick."""
    heart = G.heart(0, 5.0, 40.0)
    d = PIVOT_Z - ZC - TIP_R                         # 28: pivot -> tongue tip
    tongue = Polygon([(-7.0, -6.0), (7.0, -6.0), (2.6, -d + 2.2), (-2.6, -d + 2.2)])
    tip = G.circle(0, -d + 2.4, 2.6, 24)
    g = unary_union([heart, tongue, tip]).buffer(1.2, join_style="round").buffer(-1.2, join_style="round")
    hole = G.circle(0, 0, 2.25, 32)                  # 4.5 mm: swings free on the M4 screw
    return g.difference(hole), heart


def peg_clearance_check():
    """Simulate the click: for each peg position near the top, the pointer turns until it clears the peg.
    Returns the largest swing angle (deg) and the lowest point of the HEART (not the tongue) during it."""
    shape, heart = pointer_shape()
    worst, low = 0.0, 1e9
    dz = PIVOT_Z - ZC
    for a10 in range(0, 900, 5):
        a = 90.0 - a10 / 10.0               # peg moving toward the top from the right
        px, pz = pol(R_PEG, a)
        peg = G.circle(px, pz - dz, 3.2, 24)
        if not shape.intersects(peg):
            continue
        for phi in range(1, 90):
            if not affinity.rotate(shape, phi, origin=(0, 0)).intersects(peg):
                worst = max(worst, phi)
                hb = affinity.rotate(heart, phi, origin=(0, 0)).bounds[1] + dz
                low = min(low, hb)
                break
    return worst, low


# ------------------------------------------------------------------ stand
def stand_parts():
    s = T6 + C
    # post: local x across, local y = world z
    body = unary_union([G.rect(POST_W, PIVOT_Z - T6, -POST_W / 2, T6),
                        G.circle(0, PIVOT_Z, POST_W / 2, 72)])
    tabs = unary_union([G.rect(TAB_W, T6 + 0.01, x - TAB_W / 2, 0.0) for x in TAB_X])
    holes = unary_union([G.circle(0, ZC, 4.3, 32), G.circle(0, PIVOT_Z, 2.25, 24)])
    post = unary_union([body, tabs]).difference(holes)
    p_post = Part("stand_post", WAL, post, poses=[Pose((0.0, T6, 0.0), (90, 0, 0))],
                  note="Walnut post; 2 tabs glue into the base, M8 axle hole (8.6 mm) and M4 pointer-pivot hole.")
    # base (flat), post front face at y = 0 -> post occupies y 0 .. 6.4
    base = G.rrect(BASE_W, BASE_D, 14.0, -BASE_W / 2, BASE_Y0)
    morts = unary_union([G.rect(TAB_W + C, s, x - (TAB_W + C) / 2, -C / 2) for x in TAB_X] +
                        [G.rect(s, 18.0 + C, -s / 2, T6 + 7.0 - C / 2)])
    p_base = Part("stand_base", WAL, base.difference(morts), poses=[Pose((0.0, 0.0, 0.0))],
                  note="Walnut base 150 x 90 mm; 2 mortises take the post tabs, 1 the gusset tab (glued).")
    # rear gusset in the YZ plane at x = 0: local u = world y - 6.4 (back face of the post), v = z
    tri = Polygon([(0, T6), (GUS_D, T6), (GUS_D, T6 + 8.0), (0, T6 + GUS_H)])
    tri = tri.buffer(-2.0, join_style="round").buffer(2.0, join_style="round")
    tri = unary_union([tri, G.rect(GUS_D, 4.0, 0.0, T6)])            # keep the bottom edge square
    tab = G.rect(18.0, T6 + 0.01, 7.0, 0.0)
    gus = unary_union([tri, tab]).buffer(0)
    p_gus = Part("stand_gusset", WAL, gus, poses=[Pose((-T6 / 2, T6, 0.0), (90, 0, 90))],
                 note="Rear gusset: tab glues into the base, front edge glues to the back of the post.")
    return [p_post, p_base, p_gus]


# ------------------------------------------------------------------ components
def components():
    out = []
    wp = lambda y: Pose((0.0, y, ZC), (90, 0, 0))            # noqa: E731  cylinder toward the viewer
    out.append(Component("bearing_608zz", "cyl", (BORE / 2 - 0.05, 7.0), "brushed_alu", [wp(-4.0)]))
    out.append(Component("spacer_rear_nylon_8x12x4", "cyl", (6.0, 4.0), "cream", [wp(0.0)]))
    out.append(Component("spacer_front_nylon_8x12x3", "cyl", (6.0, 3.0), "cream", [wp(Y_FACE)]))
    out.append(Component("acorn_nut_m8_brass", "cyl", (6.6, 8.0), "brass", [wp(Y_FACE - 3.0)]))
    out.append(Component("acorn_nut_m8_dome", "cyl", (5.6, 5.0), "brass", [wp(Y_FACE - 11.0)]))
    out.append(Component("axle_bolt_head_m8", "cyl", (6.5, 5.3), "brushed_alu", [Pose((0.0, T6, ZC), (-90, 0, 0))]))
    pegs = [pol(R_PEG, a) for a in spoke_angles()]
    out.append(Component("peg_acorn_nut_m3_brass", "cyl", (2.9, 3.6), "brass",
                         [Pose((x, Y_FACE, ZC + z), (90, 0, 0)) for x, z in pegs]))
    out.append(Component("peg_acorn_dome", "cyl", (2.2, 1.9), "brass",
                         [Pose((x, Y_FACE - 3.6, ZC + z), (90, 0, 0)) for x, z in pegs]))
    out.append(Component("peg_screw_head_m3", "cyl", (2.75, 1.8), "brushed_alu",
                         [Pose((x, Y_WHEEL, ZC + z), (-90, 0, 0)) for x, z in pegs]))
    out.append(Component("pivot_standoff_m4x12_brass", "cyl", (3.5, 12.0), "brass",
                         [Pose((0.0, 0.0, PIVOT_Z), (90, 0, 0))]))
    out.append(Component("pivot_washer_nylon", "cyl", (4.6, 0.5), "cream", [Pose((0.0, -12.0, PIVOT_Z), (90, 0, 0))]))
    out.append(Component("pivot_screw_head_m4", "cyl", (3.6, 2.4), "brass",
                         [Pose((0.0, Y_PTR - T3, PIVOT_Z), (90, 0, 0))]))
    out.append(Component("pivot_rear_screw_head_m4", "cyl", (3.6, 2.4), "brass",
                         [Pose((0.0, T6, PIVOT_Z), (-90, 0, 0))]))
    return out


# ------------------------------------------------------------------ product
PRICE = 79
HW = dict(bearing=0.45, axle=0.85, pegs=0.95, pivot=0.75, felt=0.15, glue=0.35, bag=0.15)   # ESTIMATES, $ per kit
BOX = 3.0
WHEELS_PER_LAYOUT = 10   # Pololu UV bed 24 x 48 in holds 2 x 6 = 12 wheels; a batch of 10 orders = 1 layout


def build(names=NAMES, captions=CAPTIONS, render=True, icons=None):
    captions = [c.strip().upper() for c in captions]
    if len(captions) != 8:
        raise ValueError("8 captions needed")
    parts = []
    layers, caps = wheel_print(captions, icons)
    outline = wheel_outline(len(captions))
    if render:
        fixkit_post.uv_print(SLUG, "wheel_print", outline, layers, bg=WHITE, tex_px_mm=8.0)
    parts.append(Part("wheel_print", WHEEL_MAT, outline, photo=outline.buffer(-0.01),
                      poses=[Pose((0.0, Y_WHEEL, ZC), (90, 0, 0))],
                      note="Spinner wheel: white cast acrylic 3 mm, UV colour printed full bleed on the FRONT face "
                           "(uv_print/wheel_print_600dpi.png; print first, cut on the same registration). 22 mm "
                           "bearing bore, 8 x 3.2 mm peg holes. Caption caps "
                           f"{min(caps):.1f}-{max(caps):.1f} mm."))
    hub = G.circle(0, 0, HUB_R, 96).difference(G.circle(0, 0, BORE / 2, 64))
    parts.append(Part("hub_ring", HUB_MAT, hub, poses=[Pose((0.0, Y_HUB, ZC), (90, 0, 0))],
                      note="Plain white acrylic 3 mm ring glued behind the wheel centre: with the wheel it holds "
                           "6 of the bearing's 7 mm."))
    parts += stand_parts()
    pshape, peng, pcap = plate_parts(names)
    parts.append(Part("name_plate", PINK, pshape, engrave=peng, engrave_render="eng_frost",
                      poses=[Pose((0.0, Y_POST_F, 0.0), (90, 0, 0))],
                      note=f"Pink acrylic 3 mm, engraved on the front (frosted): \"{names}\" ({pcap:.1f} mm caps) "
                           "between two hearts. Glued to the post foot and standing on the base."))
    ptr, _ = pointer_shape()
    parts.append(Part("heart_pointer", PINK, ptr, poses=[Pose((0.0, Y_PTR, PIVOT_Z), (90, 0, 0))],
                      note="Pink acrylic 3 mm heart pointer; hangs free on the M4 brass standoff (4.5 mm hole). No spare "
                           "in the kit (cost); a replacement is a $2 Ponoko part."))
    return parts, caps, pcap


@product
def date_night_spinner(names=NAMES, captions=CAPTIONS):
    fixkit_post.reset(SLUG)
    fixkit_post.tints(SLUG, TINTS)
    parts, caps, pcap = build(names, captions)
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        a, b = sorted((x1 - x0, y1 - y0))
        if a > 295.0 or b > 508.0:
            raise ValueError(f"{p.name} exceeds the sheet")
    import costing
    disc_sqft = math.pi * R_WHEEL ** 2 / 92903.04
    uv = disc_sqft * costing.UV_SQFT
    setup = costing.UV_SETUP / WHEELS_PER_LAYOUT
    hw = sum(HW.values()) + uv + setup
    swing, heart_low = peg_clearance_check()
    n_pieces = sum(p.qty for p in parts)
    summary = (f"Couples' date-night spinner, about 200 W x 90 D x 282 H mm (7.9 x 3.5 x 11.1 in): a 200 mm (7.9 in) "
               f"white acrylic wheel UV printed in 8 bright wedges with icons ({', '.join(chr(34) + c + chr(34) for c in captions)}) "
               f"spinning on a 608 ball bearing on a slim walnut stand; 8 brass pegs click past a pink acrylic heart "
               f"pointer that always comes to rest on one wedge; a pink plate engraved \"{names}\".")
    prod = Product(
        SLUG, "Date Night Spinner", PRICE, "game", summary, parts, components=components(),
        camera="front_3q", stand="table", priority=1,
        hardware=[
            "1 x 608ZZ ball bearing, 8 x 22 x 7 mm, shielded (skate bearing) - the wheel's pivot",
            "1 x M8 x 30 mm hex bolt (zinc) - the axle; 1 x M8 brass acorn (dome) nut",
            "2 x nylon round spacer 8 mm ID x 12 mm OD, one 4 mm and one 3 mm long (they clamp only the bearing's "
            "inner ring)",
            "8 x M3 x 8 mm pan-head screw (stainless) + 8 x M3 brass acorn nut (DIN 1587) - the click pegs",
            "1 x M4 x 12 mm brass hex standoff, female-female + 2 x M4 x 8 mm brass pan-head screws + 1 x M4 nylon "
            "washer - the pointer pivot",
            "4 x clear self-adhesive bumper/felt pads, 10 mm (under the base)",
            "1 x gel CA (super glue) 3 g - bearing, hub ring and name plate; 1 x wood glue 5 ml - stand",
            "Tools the customer needs: 13 mm spanner (or pliers), small Phillips screwdriver",
        ],
        assembly=[
            "Peel the backing film off the pink pointer and plate and off the BACK of the printed wheel and the "
            "hub ring (the printed front has no film).",
            "Stand: put a little wood glue in the three mortises of the base. Push the post's two tabs into the "
            "front pair (flat face of the post toward the front edge of the base, round top up) and the gusset's "
            "tab into the rear mortise, its long edge against the back of the post. Wipe off squeeze-out and let it "
            "set upright for 1 hour.",
            "Name plate: put 4-5 small dots of gel CA on the back of the pink plate behind the letters, stand it on "
            "the base against the front of the post, centred, and press for 30 seconds.",
            "Wheel hub: lay the wheel print-side DOWN on a clean towel. Put a thin ring of gel CA round the bore, lay "
            "the white hub ring on it (holes lined up) and push the 608 bearing into both, flat on the towel, so its "
            "front face is flush with the printed face. Leave 10 minutes.",
            "Pegs: push an M3 screw through each of the 8 small holes from the back and screw a brass acorn nut on the "
            "front, finger tight plus a quarter turn (do not crack the acrylic).",
            "Axle: push the M8 bolt through the post from the back, slide on the 4 mm spacer, hang the wheel on the "
            "bolt through the bearing (print to the front), add the 3 mm spacer and screw on the brass acorn nut. "
            "Tighten: the nut clamps only the bearing's inner ring, so the wheel spins freely.",
            "Pointer: screw the brass standoff to the front of the post top with an M4 screw from the back. Hang the "
            "heart on it with the nylon washer and the second M4 screw, snug but loose enough to swing; its tongue "
            "must hang down between two pegs.",
            "Stick the 4 pads under the base. Spin! The pegs click past the heart and it always stops on one wedge: "
            "that's tonight's date.",
        ],
        sample_text=f"{names} | " + " / ".join(captions),
        personalization=("NAMES on the plate (about 16 characters at 10 mm caps, longer names shrink to 6 mm), and "
                         "8 CAPTIONS (up to about 22 characters each, wrapped to 1-3 lines and auto-sized; captions "
                         "take an icon from the library (taco, popcorn, moon, pot, dice, cone, notes, heart) or none). CSV batch: `python kit_date_night_spinner.py --csv "
                         "orders.csv` (columns names, caption_1..caption_8, optional icon_1..icon_8, order_id). The customer uploads nothing."),
    )
    prod._hw_cost = hw
    prod._caps = caps
    head = HEAD.format(disc_sqft=disc_sqft, uv=uv, setup=setup, hw=hw, n=n_pieces, cmin=min(caps), cmax=max(caps),
                       pcap=pcap, swing=swing, heart_clear=heart_low - (R_PEG + 3.2))
    H.finish(prod, PRICE, head, TOUCH, box=BOX,
             market="personalised date-night spinners / date wheels sell for about $35-90 on Etsy and gift sites; "
                    "this one is a real bearing spinner in walnut with a printed wheel, so it sits at the top",
             hw_note="(wheel UV print + its $50 setup share, bearing, axle, pegs, pivot, pads, glue) ")
    return prod


HEAD = """Round 15 kit #190, built from the written concept (no concept picture; Codex image generation was not
used). The price is my guess.

**Pivot (what spins).** A real 608ZZ skate bearing (8 x 22 x 7 mm, ~$0.45 in 100s) glued into the 22 mm bore of
the wheel plus a plain white acrylic hub ring behind it (6 of the bearing's 7 mm are held), on an M8 x 30 bolt
through the walnut post. Two nylon spacers (4 mm behind, 3 mm in front) and the brass acorn nut clamp ONLY the
inner ring, so the wheel never rubs the post or the nut and spins for several seconds from a flick. I chose the
bearing over a shoulder bolt + nylon washers (acrylic on steel wears an oval bore and stops fast) and over a
laser-cut axle stack (more friction, more parts). Every hardware item is a catalog part a supplier can drop-ship.

**Click and rest.** 8 brass M3 acorn nuts on M3 screws stand 5.5 mm proud at the wedge boundaries (r 95 mm). The
pink heart hangs free on an M4 brass standoff 118 mm above the axle; its tongue reaches r 90, so each peg flicks it
aside (simulated: max swing {swing:.0f} deg; the heart itself stays {heart_clear:.1f} mm above the pegs) and it
drops back with a click. Gravity always parks the tongue BETWEEN two pegs, so the wheel can never stop on a line.

**Print.** One full-bleed print on the white disc (uv_print/wheel_print_600dpi.png): 8 wedges in orange, red,
midnight blue (with printed stars), green, purple, pink, teal and gold, 1.3 mm white lines between them, a drawn
icon per wedge (taco, popcorn, moon, pot, dice, ice-cream cone, music notes, heart; my own geometry, no font
glyphs), each caption upright when its wedge stops under the heart ({cmin:.1f}-{cmax:.1f} mm caps, geom sans (Bahnschrift) thickened 0.12 mm; the biggest is held to 1.25x the
smallest so the wheel reads as one set), a
plum rim band with a warm "light" dot under each wedge, a plum hub ring with 8 small pink hearts. Print area
{disc_sqft:.2f} sq ft x $15 = ${uv:.2f}; the $50 setup is per bed layout, and Pololu's 24 x 48 in bed holds 12
wheels, so a batch of 10 orders shares one layout (${setup:.2f} a wheel; a lone rush order carries the full $50).
The CSV batch writes gang_layout.svg for exactly that.

**Vendor split.** Pololu: the printed wheel and the plain white hub ring (one white 3 mm acrylic sheet, UV print +
cut). Ponoko: the walnut 6.4 mm stand (post, base, gusset; Pololu has no walnut) and the pink 3 mm acrylic heart pointer
and name plate (one Ponoko colour; Pololu has no colour acrylic). Two laser vendors because walnut and
pink are Ponoko-only and the UV print is Pololu-only. Hardware from McMaster-Carr / Amazon Business in bulk, packed
as one counted bag.

**Cost pass.** First sketch (220 mm wheel, walnut back disc and rim, a flared post with two cross-lap feet, a
walnut hub) cost about $55 a kit. Cut first: one printed 3 mm disc instead of a walnut-backed wheel, wheel 220 ->
200 mm, the hub in plain white acrylic from the wheel's own sheet, a straight 36 mm post with glued tabs + small
gusset instead of a flared post with two feet, the plate in the pointer's pink acrylic instead of a walnut plate
(frosted letters also read far better than dark-on-walnut), M3 acorn nuts instead of brass dowel pegs, no spare pointer, no engraved border on the plate (engraving is billed
by each block's box: the border alone was $4), a $3 flat mailer box. That took it to about $51. Then the price:
$79, just above the ~$45-75 couples'-gift band.

**HONEST MARGIN: this kit does NOT reach 50% at the costing.py rates** (table below: ~36% at $79; 50% needs
about $103). What is left is the irreducible core: the UV print + its setup share (~$10), the printed disc's cut
(~$7), the walnut stand (~$17 at the ESTIMATE walnut rate of $10/sq ft + $0.25/in) and ~$9 of hardware, box and
card fee. Levers for Andrew: (1) price it as a premium heirloom at $99-105; (2) get a real Ponoko walnut quote (the
walnut rate in costing.py is an estimate, and 3 small stand parts nest well); (3) a birch-stand variant saves only
~$3 (the cost is cut length, not wood). Hardware/print line: ${hw:.2f}.

**Engraving / print legibility.** Plate: "ALEX & JORDAN" {pcap:.1f} mm caps sans bold, frosted on pink, with two
engraved hearts (strokes >= 2.6 mm). {n} laser pieces.

**Test cut:** the 608 bearing in the 22.0 mm bore (slip fit + gel CA; kerf-dependent), the M3 acorn nuts on 3 mm
acrylic (finger tight), the post tabs / gusset tab in the 6.55 mm mortises, the heart's swing on the standoff, and
white-underbase print registration on the disc (colours bleed 1 mm past the band and under the white lines).
"""

TOUCH = [
    ("Enter the names and 8 captions from the order form into the CSV", "Andrew (from the order form)",
     "`python kit_date_night_spinner.py --csv orders.csv` writes each wheel's print + cut file, the engraved plate "
     "and gang_layout.svg; an order form that writes the CSV removes this step"),
    ("UV print + cut the wheels (one ganged bed layout per batch) and cut the hub rings", "Pololu", "One $50 setup per batch"),
    ("Cut the walnut stand parts; cut the pink pointers and engrave + cut the name plates", "Ponoko",
     "Stand parts are identical in every kit (stock them); plates are per order"),
    ("Hardware bag (bearing, bolt, nuts, spacers, screws, standoff, pads, glue)", "Hardware supplier",
     "Bulk, pre-counted bags; drop-shipped to the packer"),
    ("Pack wheel, stand parts, pink parts and the bag; ship", "Pololu (or a packer)",
     "Ponoko parcel + hardware meet the Pololu wheel: still an Andrew/packer step. Idea: Ponoko and the supplier ship "
     "to Pololu, who packs"),
    ("Glue the stand and plate, fit the bearing, pegs, axle and pointer", "Customer", "About 20 minutes + 1 h glue"),
]


# ------------------------------------------------------------------ CSV batch
def _batch(csv_path, name=None):
    name = name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out_root = os.path.join(R.PROD_DIR, SLUG, "batch", name)
    os.makedirs(out_root, exist_ok=True)
    man, wheels = [], []
    for i, r in enumerate(R.read_csv(csv_path), 1):
        names = (r.get("names") or "").strip().upper()
        rec = {"row": i, "order": "", "names": names, "min_caption_cap_mm": "", "status": ""}
        if not names:
            rec["status"] = "SKIPPED: names required"
            man.append(rec)
            continue
        try:
            caps_in = [((r.get(f"caption_{k + 1}") or "").strip().upper() or CAPTIONS[k]) for k in range(8)]
            ics = [((r.get(f"icon_{k + 1}") or "").strip().lower() or ICONS[k]) for k in range(8)]
            bad = [x for x in ics if x not in ICON_LIB and x != "none"]
            if bad:
                raise ValueError(f"unknown icon {bad[0]!r}; use one of {', '.join(ICON_LIB)} or none")
            parts, caps, pcap = build(names, caps_in, render=False, icons=ics)
            layers, _ = wheel_print(caps_in, ics)
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
            man.append(rec)
            continue
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        od = os.path.join(out_root, f"{oid}_{R.tag(names)[:30]}")
        os.makedirs(od, exist_ok=True)
        for p in parts:
            if p.name in ("wheel_print", "name_plate"):
                R.write_part_files(p, od, f"{SLUG}__{p.name}",
                                   f"{SLUG} - {p.name} - {names} - {model.MATERIALS[p.material]['label']}")
            if p.name == "wheel_print":
                fixkit_post._paint(p.shape, layers, WHITE, 600 / 25.4, os.path.join(od, "wheel_print_UVPRINT_600dpi.png"))
                wheels.append(os.path.basename(od))
        ok = min(caps) >= 5.0 and pcap >= 7.0
        rec.update(order=os.path.basename(od), min_caption_cap_mm=f"{min(caps):.1f}",
                   status="OK" if ok else "CHECK: long caption or names shrunk, review the print PNG")
        man.append(rec)
    _gang_svg(out_root, wheels)
    import csv
    with open(os.path.join(out_root, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["row", "order", "names", "min_caption_cap_mm", "status"])
        w.writeheader()
        w.writerows(man)
        f.write("\n# Each order folder: the printed wheel (cut DXF/SVG + 600 dpi UV PNG) and the engraved pink name "
                "plate. gang_layout.svg places every wheel on one 24 x 48 in UV bed (12 per layout). Shared, identical "
                "in every kit: stand_post, stand_base, stand_gusset, hub_ring, heart_pointer (main production folder).\n")
    for m in man:
        print(f"{m['status'][:5]:6} {m['order'] or '-':40} {m['names']}")
    print("->", out_root)
    return man


def _gang_svg(out_root, wheels, bed=(609.6, 1219.2), cols=2, pitch=(250.0, 202.5)):
    """Wheel positions on Pololu's UV bed, 12 per layout; one SVG per layout."""
    per = cols * int((bed[1] - 4) // pitch[1])
    for L in range(max(1, math.ceil(len(wheels) / per))):
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{bed[0]}mm" height="{bed[1]}mm" '
               f'viewBox="0 0 {bed[0]} {bed[1]}">',
               f"<title>{SLUG} UV gang layout {L + 1}: place each order's wheel_print_UVPRINT_600dpi.png in its circle"
               "</title>",
               f'<rect width="{bed[0]}" height="{bed[1]}" fill="none" stroke="#999" stroke-width="0.5"/>']
        for j, o in enumerate(wheels[L * per:(L + 1) * per]):
            cx = 55.0 + R_WHEEL + (j % cols) * pitch[0]
            cy = 4.0 + R_WHEEL + (j // cols) * pitch[1]
            out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R_WHEEL}" fill="none" stroke="#0000FF" stroke-width="0.1"/>')
            out.append(f'<text x="{cx:.1f}" y="{cy:.1f}" font-size="8" text-anchor="middle">{o}</text>')
        out.append("</svg>")
        with open(os.path.join(out_root, f"gang_layout_{L + 1}.svg"), "w", encoding="utf-8") as f:
            f.write("\n".join(out))


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Date-night spinner: per-order wheel print + plate files")
    ap.add_argument("--csv", required=True, help="columns names, caption_1..caption_8 [, order_id]")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    m = _batch(a.csv, a.name)
    sys.exit(0 if all(x["order"] for x in m) else 1)
