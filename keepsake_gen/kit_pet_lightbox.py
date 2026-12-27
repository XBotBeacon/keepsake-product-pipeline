"""Kit: layered LED lightbox pet memorial (concept round2 #07, `07-pet-lightbox.png`).

FIX 2026-10-29 (audit 1, #9): 8 layers instead of 6 (a lake between a near shore
and a far shore, clouds on their own layer), a WALNUT front tree layer for depth
contrast, Codex-traced retriever, trees and pines (art/pet-lightbox/), maple ->
birch, opal acrylic -> Ponoko white 3 mm, spacer rings -> 4 small L corners per gap.

A 229 mm (9 in) square walnut box with finger-jointed corners
(slot-together, no glue at our end). Inside, from the front:

  front frame (walnut 6, engraved bottom rail "FOREVER OUR GOOD BOY — MAX")
  L1 foreground oaks + grass bank  (walnut 3.2)   <- dark front layer
  L2 hill with the sitting dog     (birch 3)      <- swappable pet silhouette
  L3 mid-ground pine stands        (birch 3)
  L4 near lake shore + small pines (birch 3)
  L5 far shore hills (hanging band above the lake gap)   (birch 3)
  L6 mountain ridge                (birch 3)
  L7 cloud bank + wisps            (birch 3)
  L8 night sky, moon + stars cut through (white acrylic 3)
     (4 birch L corner spacers between each pair of layers)
  diffuser                         (white acrylic 3)
  LED chamber: 2 x 4 birch 6 L corners - USB LED strip stuck round the walnut walls
  back panel                       (walnut 6, finger-jointed, removable, USB cable hole)

World axes: X right, -Y toward the viewer, Z up. The back face of the box is at y = 0.
Scene art is drawn in FRONT-PANEL coordinates (0..229 mm both ways, origin at the
lower-left of the front face) and shifted into each layer's own coordinates.

Swapping the pet: `pet_silhouette()` is the only place the dog comes from. Pass
`trace_path=` a GeoJSON polygon traced from the customer's photo (any units; it is
scaled to `height` and dropped onto the hill) and every file regenerates.
"""
import json
import math
import os
import random

from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Polygon, box, shape as read_shape
from shapely.ops import unary_union

import geom as G
from geom import polys
from builders import upright
from model import MATERIALS, Component, Part, Pose, Product
from products import product

# ---------------------------------------------------------------- materials
MATERIALS.setdefault("acrylic_white_3_ponoko", dict(
    t=3.0, label='Cast acrylic, white 3 mm (Ponoko stock colour)', render="cream", laser=True))

WAL, FRT, BIR, SKY, DIF, CH = ("walnut_6", "walnut_3", "birch_3", "acrylic_white_3_ponoko",
                               "acrylic_white_3_ponoko", "birch_6")
TW, TF, TM, TS, TD, TC = (MATERIALS[m]["t"] for m in (WAL, FRT, BIR, SKY, DIF, CH))
ART_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art", "pet-lightbox")

# ---------------------------------------------------------------- dimensions
W = H = 228.6                    # 9 in square box
BORDER, RAIL = 20.0, 40.0        # visible front-frame border (sides/top) and bottom rail
CLR = 0.3                        # clearance per side between layers and the walls
LS = W - 2 * TW - 2 * CLR        # layer / ring size (square)
LO = TW + CLR                    # layer origin offset inside front-panel coordinates
GAP = 0.05                       # render-only gap between stacked parts (no z-fighting)
SPACER_W, SPACER_LEG = 8.0, 24.0      # L corner spacers (birch 3) between layers
LED_RING_W = 12.0                     # LED chamber L corners (birch 6): leg width
LED_LEG = 34.0
N_LED_RINGS = 2
N_LAYERS = 8                          # 7 scene layers + the night sky
INNER_DEPTH = (TF + 6 * TM + TS) + (N_LAYERS - 1) * TM + TD + N_LED_RINGS * TC + 0.9   # 0.9 mm play
D = INNER_DEPTH + 2 * TW         # overall depth
OPEN = (BORDER, RAIL, W - BORDER, H - BORDER)      # window in the front frame
WIN = box(OPEN[0] - 3, OPEN[1] - 3, OPEN[2] + 3, OPEN[3] + 3)  # art window in each layer (hidden edge)
LAYER = box(LO, LO, LO + LS, LO + LS)              # a layer, in front-panel coordinates
BORDER_RING = LAYER.difference(WIN)

ENGRAVE_TEXT = "FOREVER OUR GOOD BOY — MAX"


def canvas_art(name, frame=None):
    """Codex-drawn, potrace-traced layer art (art/pet-lightbox/<name>.json, pixel units, y up),
    mapped canvas-to-box onto `frame` (front-panel coords; default: the art window WIN).
    Returns None when the drawing has not been traced (the procedural fallback is used)."""
    path = os.path.join(ART_DIR, name + ".json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    w, h = data["size_px"]
    g = unary_union([Polygon(s["outer"], s.get("holes", [])).buffer(0) for s in data["shapes"]])
    x0, z0, x1, z1 = (frame or WIN).bounds
    g = affinity.scale(g, (x1 - x0) / w, (z1 - z0) / h, origin=(0, 0))
    return affinity.translate(g, x0, z0).simplify(0.08, preserve_topology=True)


# ================================================================ the swappable pet
def pet_silhouette(cx, base_z, height, trace_path=None, facing=1):
    """Sitting pet, seen from behind with the head turned in profile (as in the concept).

    Returns ONE polygon whose bottom sits at base_z, centred on cx, `height` tall.
    trace_path: optional GeoJSON (Feature / geometry) of a silhouette traced from the
    customer's photo, y-up. It is cleaned, scaled to `height` and placed the same way,
    so the rest of the kit (hill joint, files, render) needs no change.
    facing: 1 = looks to the right (towards the moon), -1 = mirrored.
    """
    dog_art = os.path.join(ART_DIR, "dog.json")
    if trace_path or os.path.exists(dog_art):
        if trace_path:
            with open(trace_path, encoding="utf-8") as f:
                gj = json.load(f)
            gj = gj.get("geometry", gj) if gj.get("type") == "Feature" else gj
            if gj.get("type") == "FeatureCollection":
                gj = gj["features"][0]["geometry"]
            sil = read_shape(gj).buffer(0)
        else:   # default pet: the Codex-drawn sitting retriever (FIX 2026-10-29)
            with open(dog_art, encoding="utf-8") as f:
                data = json.load(f)
            sil = unary_union([Polygon(s["outer"], s.get("holes", [])).buffer(0) for s in data["shapes"]])
            sil = G.drop_small_holes(sil, 1e9)
        if isinstance(sil, MultiPolygon):
            sil = max(sil.geoms, key=lambda p: p.area)
        minx, miny, maxx, maxy = sil.bounds
        sil = affinity.translate(sil, -(minx + maxx) / 2, -miny)
        sil = affinity.scale(sil, 1 / (maxy - miny), 1 / (maxy - miny), origin=(0, 0))
    else:
        e = G.ellipse
        tail = LineString([(-0.24, 0.035), (-0.38, 0.03), (-0.50, 0.045), (-0.58, 0.085)])
        sil = unary_union([
            e(0.00, 0.20, 0.30, 0.22),                                             # haunches
            Polygon([(-0.27, 0.22), (0.25, 0.22), (0.15, 0.62), (-0.14, 0.62)]),   # back
            e(0.01, 0.61, 0.14, 0.10),                                             # shoulders
            Polygon([(-0.11, 0.60), (0.13, 0.60), (0.13, 0.78), (-0.05, 0.84)]),   # neck
            e(0.05, 0.865, 0.125, 0.10),                                           # skull
            Polygon([(0.12, 0.905), (0.25, 0.875), (0.305, 0.86), (0.318, 0.83),
                     (0.30, 0.80), (0.24, 0.785), (0.12, 0.77)]),                  # muzzle
            e(-0.055, 0.765, 0.055, 0.125, angle=-12),                             # floppy ear
            e(0.22, 0.025, 0.075, 0.03),                                           # front paw
            tail.buffer(0.042, cap_style="round"),                                 # tail on the ground
        ])
        sil = sil.intersection(box(-1, 0, 1, 2))
    sil = sil.buffer(0.025, quad_segs=8).buffer(-0.025, quad_segs=8)
    sil = affinity.scale(sil, height * facing, height, origin=(0, 0))
    return affinity.translate(sil, cx, base_z - sil.bounds[1])


def pet_detail_lines(cx, base_z, height, facing=1):
    """Engraved fur hints (haunch curve, ear edge) that go with the placeholder dog.
    Return None when a traced customer pet (or the traced Codex dog) is used."""
    if os.path.exists(os.path.join(ART_DIR, "dog.json")):
        return None

    def s(pts, w):
        pts = [(cx + facing * x * height, base_z + y * height) for x, y in pts]
        return LineString(pts).buffer(w / 2, cap_style="round")
    return unary_union([
        s([(-0.22, 0.08), (-0.25, 0.20), (-0.20, 0.32), (-0.11, 0.37)], 0.9),   # haunch
        s([(-0.04, 0.88), (-0.005, 0.80), (-0.02, 0.70), (-0.06, 0.65)], 0.8),  # ear front edge
        s([(0.19, 0.06), (0.18, 0.20)], 0.7),                                   # front leg
        s([(0.26, 0.80), (0.30, 0.805)], 0.6),                                  # mouth line
    ])


# ================================================================ scene helpers
def ground(fn, x0=0.0, x1=W, step=2.0, bottom=0.0):
    pts = [(x0, bottom)]
    x = x0
    while x <= x1:
        pts.append((x, fn(x)))
        x += step
    pts += [(x1, fn(x1)), (x1, bottom)]
    return Polygon(pts).buffer(0)


def tuft(x, z, h, n=5, seed=0, spread=34):
    rnd = random.Random(seed)
    blades = []
    for i in range(n):
        a = math.radians(90 - spread + 2 * spread * i / max(n - 1, 1) + rnd.uniform(-3, 3))
        hh = h * rnd.uniform(0.6, 1.0)
        tip = (x + hh * math.cos(a), z + hh * math.sin(a))
        bx = x + (i - (n - 1) / 2) * 1.6
        mid = (bx + 0.45 * (tip[0] - bx) + 0.6 * (1 if a < math.pi / 2 else -1), z + 0.45 * (tip[1] - z))
        blades.append(LineString([(bx, z - 2.0), mid, tip]).buffer(1.25, quad_segs=4))
    return unary_union(blades)


def pine(cx, base, h, w, tiers=5):
    trunk = box(cx - max(1.6, w * 0.07), base - 2, cx + max(1.6, w * 0.07), base + h * 0.25)
    out = [trunk]
    for i in range(tiers):
        f = i / tiers
        yb = base + h * (0.10 + 0.74 * f)
        wi = w * (1 - 0.72 * f)
        yt = min(yb + h * 0.36, base + h)
        out.append(Polygon([(cx - wi / 2, yb), (cx - wi * 0.18, yb + h * 0.035),
                            (cx + wi * 0.18, yb + h * 0.035), (cx + wi / 2, yb), (cx, yt)]))
    out.append(Polygon([(cx - w * 0.16, base + h * 0.78), (cx + w * 0.16, base + h * 0.78), (cx, base + h)]))
    return unary_union(out)


def oak(side, seed):
    """Framing tree hugging one side of the window: tall trunk, two inward limbs,
    a lumpy leaf canopy along the top. side = -1 (left) or 1 (right)."""
    rnd = random.Random(seed)
    m = (lambda x: x) if side < 0 else (lambda x: W - x)        # mirror for the right tree
    trunk_pts = [(4, 30), (42, 30), (36, 60), (34, 110), (36, 150), (40, 185), (44, 215),
                 (4, 215)]
    trunk = Polygon([(m(x), z) for x, z in trunk_pts])
    limbs = []
    for (x0, z0, x1, z1, x2, z2, w) in ((34, 120, 46, 150, 58, 178, 6.5), (37, 160, 50, 180, 70, 198, 5.0),
                                         (30, 140, 22, 168, 16, 190, 4.5), (36, 92, 42, 110, 50, 124, 4.0)):
        pts = [(m(x0 + (x1 - x0) * t * 2 if t < .5 else x1 + (x2 - x1) * (t - .5) * 2),
                z0 + (z1 - z0) * t * 2 if t < .5 else z1 + (z2 - z1) * (t - .5) * 2) for t in (0, .25, .5, .75, 1)]
        limbs.append(LineString(pts).buffer(w / 2, cap_style="round"))
    leaves = []
    for cx, cz, rx, rz, n in ((40, 202, 44, 18, 90), (64, 184, 16, 10, 22), (84, 198, 16, 9, 18),
                              (50, 126, 7, 5, 7), (22, 168, 12, 14, 14)):
        for _ in range(n):
            a_ = rnd.uniform(0, 2 * math.pi)
            rr = rnd.uniform(0, 1) ** 0.5
            leaves.append(G.circle(m(cx + rx * rr * math.cos(a_)), cz + rz * rr * math.sin(a_),
                                   rnd.uniform(3.2, 6.0), 12))
    return unary_union([trunk] + limbs + leaves)


def solid_layer(art, engrave=None):
    """Layer outline (front-panel coords) -> single polygon in layer-local coords."""
    g = unary_union([BORDER_RING, art.intersection(LAYER)]).buffer(0)
    g = G.drop_small_holes(g, 3.0)
    g = g.buffer(0.3, quad_segs=4).buffer(-0.3, quad_segs=4)
    # morphological opening: shaves every spike/neck below a 2.2 mm web (laser-safe)
    g = g.buffer(-1.1, quad_segs=6).buffer(1.1, quad_segs=6)
    g = G.drop_small_holes(g, 25.0).intersection(LAYER)
    if not isinstance(g, Polygon):
        bits = sorted(polys(g), key=lambda p: -p.area)
        big = [p for p in bits[1:] if p.area > 60]
        if big:
            raise AssertionError("layer art must stay connected to the frame border; islands at "
                                 + ", ".join(f"({p.centroid.x:.0f},{p.centroid.y:.0f}) {p.area:.0f}mm2" for p in big))
        g = bits[0]          # traced art: drop crumbs (< 60 mm2) the opening cut loose
    tr = lambda x: None if x is None else affinity.translate(x.intersection(g), -LO, -LO)
    return tr(g), tr(engrave)


# ================================================================ the eight scene layers
def layer_foreground():
    """L1 (walnut): two framing oaks (canopy along the top corners) and a grassy bank.
    Codex-traced art (art/pet-lightbox/foreground) when present, else the procedural oaks."""
    traced = canvas_art("foreground")
    if traced is not None:
        return solid_layer(traced)
    bf = lambda x: 47 + 0.0022 * (x - 114) ** 2 + 2.5 * math.sin(x / 7.0)
    bank = ground(bf)
    left = oak(-1, seed=4)
    right = oak(1, seed=11)
    tufts = [tuft(x, bf(x) - 1, h, 6, s)
             for x, h, s in ((52, 20, 1), (70, 15, 2), (84, 11, 3), (150, 12, 4), (166, 18, 5), (184, 22, 6))]
    return solid_layer(unary_union([bank, left, right] + tufts))


HILL_TOP = (118.0, 82.0)
DOG_H = 58.0


def hill_z(x):
    cx, top = HILL_TOP
    return top - 0.0021 * (x - cx) ** 2 if x < cx else top - 0.0016 * (x - cx) ** 2


def layer_hill(trace_path=None):
    """L2: the hill and the pet on top of it, plus grass tufts."""
    hill = ground(lambda x: max(hill_z(x), 30))
    cx, top = HILL_TOP
    pet = pet_silhouette(cx, top - 2.5, DOG_H, trace_path)
    tufts = [tuft(x, hill_z(x), h, 5, s) for x, h, s in
             ((150, 11, 7), (162, 9, 8), (176, 12, 9), (78, 9, 10), (64, 12, 11))]
    eng = None if trace_path else pet_detail_lines(cx, top - 2.5, DOG_H)
    return solid_layer(unary_union([hill, pet] + tufts), eng)


def layer_pines():
    """L3: mid-ground pine stands on both sides (Codex-traced art/pet-lightbox/pines)."""
    traced = canvas_art("pines")
    if traced is not None:
        return solid_layer(traced)
    gf = lambda x: 62 + 10 * math.exp(-((x - 40) / 30) ** 2) + 12 * math.exp(-((x - 190) / 30) ** 2)
    base = ground(gf)
    trees = [pine(x, gf(x) - 8, h + 8, w) for x, h, w in
             ((30, 112, 40), (56, 86, 32), (78, 58, 24), (98, 38, 17),
              (200, 110, 40), (176, 82, 32), (156, 54, 22), (140, 34, 15))]
    return solid_layer(unary_union([base] + trees))


def shore_z(x):
    return 104 + 18 * math.exp(-((x - 30) / 34) ** 2) + 14 * math.exp(-((x - 202) / 32) ** 2)


def layer_lake_shore():
    """L4 (new): the near lake shore - a flat bank in the middle, rising into wooded slopes at
    both sides with small pines. Its flat top is the lower edge of the lit lake."""
    base = ground(shore_z)
    trees = [pine(x, shore_z(x) - 3, h, w, 5) for x, h, w in
             ((14, 46, 18), (32, 40, 16), (50, 30, 13), (66, 20, 9), (164, 18, 9), (180, 28, 12),
              (198, 38, 15), (216, 44, 17))]
    return solid_layer(unary_union([base] + trees))


def far_top(x):
    return 128 + 11 * math.exp(-((x - 58) / 42) ** 2) + 9 * math.exp(-((x - 172) / 40) ** 2)


def layer_far_shore():
    """L5 (new): far shore hills as a band hanging between the side borders: its straight lower
    edge (z ~ 118) is the far edge of the lake, so the lit sky shows through as water between
    the near shore (L4) and this band. Tiny pines along the ridge."""
    xs = [i * 2.0 for i in range(int(W / 2) + 2)]
    top = [(x, far_top(x)) for x in xs]
    bottom = [(x, 118 + 0.8 * math.sin(x / 9.0)) for x in reversed(xs)]
    band = Polygon(top + bottom).buffer(0)
    trees = [pine(x, far_top(x) - 2, h, w, 4) for x, h, w in
             ((24, 13, 7), (40, 16, 8), (76, 12, 6), (92, 9, 5), (150, 10, 6), (190, 15, 8), (206, 12, 7))]
    return solid_layer(unary_union([band] + trees))


def layer_mountains():
    """L6: distant mountain ridge, a band hanging between the side borders (peaks stay clear of
    the moon)."""
    ridge_pts = [(0, 138), (24, 147), (48, 134), (78, 157), (102, 140), (122, 145), (148, 131),
                 (174, 153), (198, 139), (229, 148), (229, 122), (0, 122)]
    ridge = Polygon(ridge_pts).buffer(3, quad_segs=6).buffer(-3, quad_segs=6)
    return solid_layer(ridge)


def layer_clouds():
    """L7 (new, split from the mountains): cloud bank along the top plus two long cloud wisps
    reaching in from the side borders."""
    bank = unary_union([box(0, 202, W, H)] + [G.circle(x, z, r, 24) for x, z, r in
                       ((30, 200, 8), (46, 197, 7), (62, 201, 6), (80, 198, 8), (98, 201, 6), (116, 199, 7),
                        (134, 202, 6), (150, 198, 8), (168, 201, 6), (186, 197, 8), (204, 200, 7))])
    wisp_l = unary_union([G.ellipse(30, 172, 34, 4.5), G.ellipse(58, 175, 16, 5.5), G.ellipse(36, 177, 12, 5)])
    wisp_r = unary_union([G.ellipse(206, 142, 40, 4.5), G.ellipse(186, 146, 16, 5.5), G.ellipse(200, 147, 12, 5)])
    return solid_layer(unary_union([bank, wisp_l, wisp_r]))


MOON = (140.0, 164.0, 13.0)
STARS = [  # (x, z, r_out, kind)  kind: 4 = sparkle, 0 = dot
    (96, 176, 5.5, 4), (124, 186, 4.0, 4), (184, 160, 4.5, 4), (112, 156, 3.2, 4), (138, 148, 3.0, 4),
    (78, 160, 3.4, 4), (176, 186, 3.2, 4),
    (104, 188, 1.1, 0), (86, 146, 1.1, 0), (130, 168, 1.1, 0), (148, 190, 1.1, 0), (192, 176, 1.1, 0),
    (70, 180, 1.1, 0), (120, 140, 1.0, 0), (164, 146, 1.1, 0), (88, 132, 1.0, 0), (152, 130, 1.0, 0),
]


def layer_sky():
    """L6: full white-acrylic sky; crescent moon and stars cut through (they glow brightest)."""
    x, z, r = MOON
    moon = G.circle(x, z, r, 64).difference(G.circle(x + 6.5, z + 4.0, r * 0.86, 64))
    stars = [G.star(sx, sz, ro, ro * 0.28, n=4, rot=90) if k else G.circle(sx, sz, ro, 16)
             for sx, sz, ro, k in STARS]
    sky = LAYER.difference(unary_union([moon] + stars))
    return affinity.translate(sky, -LO, -LO), None


# ================================================================ frame (finger-jointed box)
RANK = {"front": 0, "back": 1, "bottom": 2, "top": 3, "left": 4, "right": 5}
NEIGH = {   # edge -> neighbour, per panel
    "front":  {"v0": "bottom", "v1": "top", "u0": "left", "u1": "right"},
    "back":   {"v0": "bottom", "v1": "top", "u0": "left", "u1": "right"},
    "bottom": {"v0": "front", "v1": "back", "u0": "left", "u1": "right"},
    "top":    {"v0": "front", "v1": "back", "u0": "left", "u1": "right"},
    "left":   {"v0": "bottom", "v1": "top", "u0": "front", "u1": "back"},
    "right":  {"v0": "bottom", "v1": "top", "u0": "front", "u1": "back"},
}
SIZE = {"front": (W, H), "back": (W, H), "bottom": (W, D), "top": (W, D), "left": (D, H), "right": (D, H)}


def frame_panel(name):
    A, B = SIZE[name]
    nb = NEIGH[name]
    edges = {e: RANK[name] < RANK[n] for e, n in nb.items()}
    corners = {}
    for cu in ("u0", "u1"):
        for cv in ("v0", "v1"):
            corners[(cu, cv)] = min((name, nb[cu], nb[cv]), key=RANK.get) == name
    return G.finger_panel(A, B, TW, edges, corners)


def front_engraving():
    txt = G.text(ENGRAVE_TEXT, "serif", 7.4, W / 2, 17.0, "center", tracking=0.9, max_w=W - 2 * BORDER - 6)
    return txt


def frame_parts():
    x0 = -W / 2
    front = frame_panel("front").difference(box(*OPEN))
    back = frame_panel("back").difference(G.rrect(15, 8, 2.0, W / 2 - 7.5, LO + LED_RING_W + 3))
    parts = [
        Part("frame_front", WAL, front, engrave=front_engraving(),
             poses=[upright(x0, -D + TW, 0)],
             note="Engraved face outward; bottom rail carries the inscription"),
        Part("frame_back", WAL, back, poses=[upright(x0, 0, 0)],
             note="Press-fit last, removable for LED access; USB plug passes through the slot"),
        Part("frame_bottom", WAL, frame_panel("bottom"), poses=[Pose((x0, -D, 0), (0, 0, 0))]),
        Part("frame_top", WAL, frame_panel("top"), poses=[Pose((x0, -D, H - TW), (0, 0, 0))]),
        Part("frame_left", WAL, frame_panel("left"), poses=[Pose((x0, -D, 0), (90, 0, 90))]),
        Part("frame_right", WAL, frame_panel("right"), poses=[Pose((W / 2 - TW, -D, 0), (90, 0, 90))]),
    ]
    return parts


# ================================================================ product
# ================================================================ product
BLOCK = 12.0          # square corner spacer blocks, hidden behind the 20 mm front-frame border

FULFILMENT_TOUCH = (
    "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut + engrave all parts (solid walnut 6.4 frame, walnut 3.2 front tree layer, birch 3 scene layers + "
    "spacer blocks, birch 6 LED-chamber blocks, white 3 mm acrylic sky + diffuser); pack flat | Fabricator "
    "(Ponoko, one order) | Spacer blocks nest in the scene layers' window offcuts |\n"
    "| USB LED strip, bumper feet | Hardware supplier (catalog) | Pre-counted bag |\n"
    "| Assembly (about 45 min) | Customer | Printed assembly card / QR video in the box |\n"
    "| Per-order text: edit the personalised text, run `python run_kits.py pet-lightbox`, proof and send the "
    "changed SVG(s) | Andrew | Remove it with the shared order form: it writes the text fields, runs the "
    "generator and emails the changed SVG + proof PNG to the fabricator; Andrew only answers yes/no on the "
    "proof |\n"
    "| Trace the customer's pet photo to a GeoJSON outline (per order) | Andrew (real labour today) | Remove "
    "it with an automatic pipeline (background removal + potrace -> trace_path) where Andrew only says "
    "yes/no to the proof |\n"
    "| Pairing the hardware bag with the fabricator's boards | Andrew (until the supplier ships bags to the "
    "fabricator or the customer) | Supplier ships pre-counted bags labelled by kit SKU |\n"
    "| First article / test cut (finger-joint press fit, LED brightness through the white diffuser) | Andrew "
    "(once) | Fold it into the single batched test-cut order |\n\n"
    "No stain, paint, oil or solvent by anyone.")


@product
def pet_lightbox(trace_path=None):
    x_l = -W / 2 + LO
    z_l = LO

    layers = [("layer_1_foreground_trees", FRT, layer_foreground()),
              ("layer_2_hill_and_pet", BIR, layer_hill(trace_path)),
              ("layer_3_pines", BIR, layer_pines()),
              ("layer_4_lake_shore", BIR, layer_lake_shore()),
              ("layer_5_far_shore", BIR, layer_far_shore()),
              ("layer_6_mountains", BIR, layer_mountains()),
              ("layer_7_clouds", BIR, layer_clouds()),
              ("layer_8_night_sky", SKY, layer_sky())]
    assert len(layers) == N_LAYERS
    corners = [(x_l + dx, z_l + dz) for dx in (0, LS - BLOCK) for dz in (0, LS - BLOCK)]
    parts = frame_parts()
    spacer = Part("spacer_block", BIR, G.rect(BLOCK, BLOCK), poses=[],
                  note="4 per gap (one in each corner), between every pair of scene layers: 28")
    y = -D + TW                     # back face of the front frame; stack goes toward +Y
    notes = {0: "Front layer: walnut, the dark framing trees nearest the window",
             1: "Pet silhouette: replace with the customer's traced pet (pet_silhouette)",
             7: "Peel film; moon and stars are cut through and glow brightest"}
    for i, (name, mat, (shape, eng)) in enumerate(layers):
        t = MATERIALS[mat]["t"]
        y += t + GAP
        parts.append(Part(name, mat, shape, engrave=eng, poses=[upright(x_l, y, z_l)],
                          note=notes.get(i, "")))
        if i < N_LAYERS - 1:
            y += TM + GAP
            spacer.poses += [upright(cx, y, cz) for cx, cz in corners]
    parts.append(spacer)
    y += TD + GAP
    parts.append(Part("diffuser", DIF, G.rect(LS, LS), poses=[upright(x_l, y, z_l)],
                      note="White 3 mm acrylic evens out the LED dots; peel film both sides"))
    led_block = Part("led_chamber_block", CH, G.rect(BLOCK, BLOCK), poses=[],
                     note="Two stacked in each corner behind the diffuser: they hold the LED chamber depth")
    for _ in range(N_LED_RINGS):
        y += TC + GAP
        led_block.poses += [upright(cx, y, cz) for cx, cz in corners]
    parts.append(led_block)
    assert y <= -TW + 0.01, f"stack overruns the back panel: {y:.2f}"

    # ---- bought-in LED strip (3D only): 8 mm strip stuck round the walnut walls of the chamber
    ch_y0 = y - N_LED_RINGS * TC
    yc = (ch_y0 + y) / 2 - 4
    inner = LS - 2 * BLOCK
    xi, zi = x_l, z_l
    comps = [
        Component("led_strip_bottom", "box", (inner, 8, 1.6), "cream", [Pose((xi + BLOCK, yc, zi))]),
        Component("led_strip_top", "box", (inner, 8, 1.6), "cream", [Pose((xi + BLOCK, yc, zi + LS - 1.6))]),
        Component("led_strip_left", "box", (1.6, 8, inner), "cream", [Pose((xi, yc, zi + BLOCK))]),
        Component("led_strip_right", "box", (1.6, 8, inner), "cream", [Pose((xi + LS - 1.6, yc, zi + BLOCK))]),
        Component("usb_cable", "cyl", (1.8, 70), "rubber", [Pose((0, 0, LO + 15), (-90, 0, 0))]),
        Component("usb_plug", "box", (12, 22, 5), "black_metal", [Pose((-6, 70, LO + 12.5))]),
    ]

    size_in = f"{W / 25.4:.0f} x {H / 25.4:.0f} x {D / 25.4:.1f} in"
    return Product(
        "pet-lightbox", "Layered LED Pet Memorial Lightbox", 129, "memorial",
        f"Layered LED lightbox, {W:.0f} x {H:.0f} x {D:.0f} mm overall ({size_in}). A finger-jointed walnut "
        f"box (6 mm) with a {OPEN[2] - OPEN[0]:.0f} x {OPEN[3] - OPEN[1]:.0f} mm window and "
        f"\"{ENGRAVE_TEXT}\" engraved on the bottom rail holds eight scene layers: dark walnut framing "
        f"trees in front, then (birch) the pet on a hill, pine stands, the near lake shore, the far shore, "
        f"the mountains and the clouds, and a white-acrylic night sky with the moon and stars cut through. "
        f"The lake is the lit gap between the two shores. A white acrylic diffuser and a warm-white USB LED "
        f"strip in a rear chamber light it from behind.",
        parts, components=comps, priority=1, camera="front_3q", stand="table",
        hardware=[
            "1 x warm-white (2700-3000 K) 5 V USB LED strip, 8 mm wide, adhesive-backed, cut to ~0.8 m "
            "(4 runs round the chamber walls), with a 1.5 m USB cable and inline on/off switch",
            "1 x 5 V USB wall adapter (1 A) - optional, most customers have one",
            "4 x self-adhesive clear bumper feet, 10 mm (optional)",
            "Wood glue, 1 oz (for the corner spacer blocks)",
        ],
        assembly=[
            "Peel the protective film off both sides of the night-sky layer and the diffuser. Handle the "
            "acrylic by its edges.",
            "Lay the engraved front frame face down on a towel. Push the bottom, top, left and right walls "
            "into its finger joints (inscription at the bottom), then into each other at the corners. "
            "Tap home with a wooden block; the joints are a press fit.",
            "Drop the scene in from the open back, smooth face toward the window, in this order: layer 1 "
            "(dark walnut trees), layer 2 (your pet on the hill), 3 (pines), 4 (near lake shore), 5 (far "
            "shore), 6 (mountains), 7 (clouds), 8 (night sky). Before each next layer, put a dot of glue "
            "on the four small birch spacer blocks and set one in each corner of the layer below; they "
            "hide behind the frame border.",
            "Lay the white diffuser on the sky layer, then glue two birch 6 mm blocks in each corner "
            "(stacked) to make the LED chamber.",
            "Stick the LED strip round the four walnut walls inside the chamber, between the corner "
            "blocks, LEDs pointing into the middle, starting and ending at the bottom centre. Cut the strip "
            "only at the marked cut lines.",
            "Feed the USB plug out through the slot in the back panel, then press the back panel onto the "
            "wall fingers. It holds by friction and lifts off again if the strip ever needs replacing.",
            "Optional: stick the 4 bumper feet under the box. Plug in, switch on, and set it on a shelf.",
        ],
        sample_text=ENGRAVE_TEXT,
        personalization="Pet silhouette traced from the customer's photo (layer 2); inscription line on "
                        "the bottom rail (pet's name and a short phrase, up to ~30 characters)",
        process_notes=(
            "FIX 2026-10-29 (audit 1, #9): 8 layers instead of 6 (near and far lake shores with the lit "
            "lake between them, mountains and clouds split), a WALNUT front tree layer for depth contrast, "
            "and Codex-drawn art traced with trace_art.py (art/pet-lightbox/dog, foreground, pines: a "
            "furry sitting retriever, lobed oak canopies, ragged spruce stands). Maple 3.2 -> birch 3.0; "
            "the opal diffuser (specialist sheet) -> Ponoko white 3 mm (thinner white diffuses about as "
            "well at this LED distance - check on the test cut); the 5 full spacer rings -> 28 small "
            "12 mm corner blocks and the walnut LED-chamber rings -> 8 birch 6 mm blocks (hidden, far less "
            "cut length). No paint, stain, oil or solvent by anyone.\n\n"
            "Vendor split: one order at Ponoko. Walnut (6.4 frame, 3.2 front trees) is Ponoko-only; Ponoko "
            "also stocks birch ply and white cast acrylic, so the whole kit ships in one box (Pololu could "
            "cut the birch, but a second vendor for the cheap layers is not worth the pairing work). "
            "Largest walnut part 229 x 229 mm, inside Ponoko's 295 x 508 mm. Hardware drop-shipped.\n\n"
            "Price $129 kept (a guess; similar layered lightboxes retail $90-160, the audit calls $129 "
            "high, now justified by 8 layers + walnut front). costing.py method (scratch cost_kit, batch of 10, unverified rates, same $12 LED + hardware + box for both): old build ~$313 per unit (-143% at $129), this fix ~$226 (-75%): the corner blocks save far more cut length than the 2 extra layers add. A 50% margin would need ~$450 at these rates, which does not sell. "
            "Get a real Ponoko quote before pricing. Layers 1-3 are the slow cuts (tree and grass detail). "
            "Every scene layer is one connected piece held by its hidden border behind the front frame. Per "
            "order, trace the customer's pet photo to a GeoJSON polygon and call pet_lightbox(trace_path=...). "
            "Needs a test cut: finger-joint press fit on the real walnut, LED brightness through the white "
            "diffuser."
            + FULFILMENT_TOUCH),
    )
