"""Advanced flat-pack kit: horse show trophy - a layered horse head (walnut neck, birch blaze,
engraved layered mane) above a large layered rosette ribbon in coloured acrylic, on a
finger-jointed walnut base with a gold name plate.

Concept: 09_Ideabook/concepts/round6/52-horse-show.png (round6/PROMPT.md concept #52).

Construction (all customer-assembled; nothing is glued by us):
  * SPINE (walnut 6.4): one piece = horse head + neck + mane outline + the rosette backing disc,
    with two foot tenons into the base.
  * HALO (birch 3) glued behind the spine, 2.5 mm larger all round -> light outline edge.
  * Layer 1 on the spine (3.2): walnut head/neck overlay (engraved eye, ear, cheek and neck
    lines), birch mane layer (engraved strands), birch rosette backer (light edge round the
    rosette and the ribbon tails).
  * Layer 2 (3.2 / 3.0): birch blaze on the face (engraved nostril and mouth), walnut mane
    strands (engraved), and the coloured acrylic ribbon tails + rear scallop ring (one piece).
  * Layers 3-5: front scallop ring (placing colour), inner scallop ring (UV-printed white), gold
    mirror centre. Four brass escutcheon pins go through the rosette stack into the spine: they
    are the studs of the concept and hold the acrylic without glue.
  * Base: finger-jointed walnut box (open bottom), birch accent plate and walnut cap plate,
    mortised for the spine tenons. Gold mirror acrylic name plate on the front, 4 brass pins.

Parameters: PLATE_TEXT (the plate wording; split into two lines after an em dash) and PLACING
(rosette colours: "1st" blue, "2nd" red, "3rd" yellow, "4th" white, "5th" pink, "6th" green,
"7th" purple, "8th" brown, "9th" grey, "10th" light blue, "champion" blue/red/yellow tricolour,
"reserve" red/yellow/white). Use build(plate_text=..., placing=...) for a one-off order.

Coordinates: world X right, -Y toward the viewer, Z up, mm. Upright parts are drawn in world x/z
and posed with upright(0, y_back, 0). Base box bottom at z = 0.

AUDIT FIX 2026-10-29: the mane is 4 broad layered locks (birch) under 3 broad walnut locks, the rosette
rings and tails are white acrylic UV-printed in the placing colours (Pololu), maple -> birch, the plate is
gold mirror acrylic. Blender post-step (UV textures, re-render, GLB):
  blender -b --factory-startup --python fixkit_post.py -- --samples 64 horse-show
"""
import math
import os
import sys

SLUG = "horse-show"

if __name__ == "__main__":
    print("Blender post-step: blender -b --factory-startup --python fixkit_post.py -- --samples 64 horse-show")
    raise SystemExit(0)

# ------------------------------------------------------------------ generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
from builders import T, flat, upright  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# ---------------------------------------------------------------- materials
import fixkit_post  # noqa: E402

UVW = "acrylic_white_3_uv"
MATERIALS.setdefault(UVW, dict(
    t=3.0, label='Cast acrylic, white 3 mm, UV colour printed (Pololu)', render="cream", laser=True))
# UV ink colours (sRGB) for the US show-ribbon placings
INK = {"blue": (22, 52, 168), "red": (186, 22, 32), "yellow": (240, 192, 26), "white": (246, 246, 244),
       "pink": (236, 120, 160), "green": (24, 120, 52), "purple": (100, 40, 150), "brown": (110, 62, 30),
       "grey": (140, 142, 146), "light blue": (110, 170, 230)}

# ---------------------------------------------------------------- parameters
PLATE_TEXT = "SPRING CLASSIC — HUNTER JUMPER CHAMPION"
PLACING = "1st"
# placing -> (front scallop ring, inner scallop ring, tails + rear scallop ring) print colours
B, R, Y, W = "blue", "red", "yellow", "white"
PLACINGS = {
    "1st": (B, W, B), "2nd": (R, W, R), "3rd": (Y, W, Y), "4th": (W, B, W),
    "5th": ("pink", W, "pink"), "6th": ("green", W, "green"), "7th": ("purple", W, "purple"),
    "8th": ("brown", W, "brown"), "9th": ("grey", W, "grey"), "10th": ("light blue", W, "light blue"),
    "champion": (R, Y, B),      # tricolour blue / red / yellow
    "reserve": (Y, W, R),       # red / yellow / white
}

# ---------------------------------------------------------------- key dimensions (mm)
SHEET = (305.0, 508.0)
SC = SLOT_CLEARANCE
tW6, tW3, tM3, tA, tP = T("walnut_6"), T("walnut_3"), T("birch_3"), 3.0, T("acrylic_gold_3")

BOX = (220.0, 110.0, 56.0)            # finger-jointed base box L x W x H (incl. its top panel)
ACC = (213.0, 103.0)                  # birch accent plate
CAP = (204.0, 94.0)                   # walnut cap plate
Z_ACC = BOX[2]
Z_CAP = Z_ACC + tM3
H_B = Z_CAP + tW6                     # 65.6: top of the base, bottom of the upright stack
TENON_D = tW6 + tM3 + tW6             # through cap + accent + box top
TENONS = [(-62.0, -28.0), (8.0, 40.0)]

# upright stack (y_back of each layer; thickness goes toward -y)
Y_HALO = tW6 + tM3                    # 9.6 .. 6.4
Y_SPINE = tW6                         # 6.4 .. 0
Y_L1 = 0.0                            # overlays, mane, rosette backer   0 .. -3.2
Y_L2 = -tM3                           # blaze, mane strands, tails       -3.2 .. -6.4 / -6.2
Y_L3 = Y_L2 - tA                      # front scallop ring               -6.2 .. -9.2
Y_L4 = Y_L3 - tA                      # inner scallop ring               -9.2 .. -12.2
Y_L5 = Y_L4 - tA                      # gold centre                      -12.2 .. -15.2

# rosette (horse coordinates: z measured from the top of the base)
ROS_C = (-6.0, 113.0)
R_OUT, N_OUT, r_OUT = 60.0, 20, 8.5
R_IN, N_IN, r_IN = 47.0, 16, 7.0
R_GOLD = 24.5
PIN_R = 36.0                          # pins on the inner ring at 12/3/6/9 o'clock
PIN_HOLE, PIN_PILOT = 1.9, 1.4        # #16 escutcheon pin: clearance in acrylic, press-fit pilot in walnut
PLATE = (176.0, 32.0)
PLATE_PIN_HOLE, PLATE_PILOT = 1.5, 1.1   # #18 escutcheon pin


# ---------------------------------------------------------------- helpers
def hz(g):
    """Horse coordinates (z from base top) -> world x/z."""
    return affinity.translate(g, 0, H_B)


def limb(pts):
    """Tapered organic stroke: union of hulls of consecutive circles. pts = [(x, y, r), ...]."""
    cs = [Point(x, y).buffer(r, quad_segs=12) for x, y, r in pts]
    return unary_union([unary_union([a, b]).convex_hull for a, b in zip(cs, cs[1:])] or cs)


def smooth(g, r):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def bezier(p0, p1, p2, p3, n=12):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                    a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def strand(p0, p1, p2, p3, w0, w1, n=12):
    """Tapered curved strand along a cubic Bezier, width w0 -> w1."""
    pts = bezier(p0, p1, p2, p3, n)
    return limb([(x, y, (w0 + (w1 - w0) * i / n) / 2) for i, (x, y) in enumerate(pts)])


def eng_line(pts, w=0.7):
    return LineString(pts).buffer(w / 2, quad_segs=4)


def eng_curve(p0, p1, p2, p3, w=0.7):
    return eng_line(bezier(p0, p1, p2, p3, 16), w)


def largest(g):
    ps = list(G.polys(g))
    return max(ps, key=lambda p: p.area) if ps else g


def keep(g, min_area):
    return unary_union([p for p in G.polys(g) if p.area >= min_area])


def scallop(cx, cz, R, n, r, rot=0.0):
    """Rosette ring outline: n circles of radius r whose outer edge sits on R, plus the core."""
    cs = [G.circle(cx + (R - r) * math.cos(rot + 2 * math.pi * i / n),
                   cz + (R - r) * math.sin(rot + 2 * math.pi * i / n), r, 32) for i in range(n)]
    return unary_union(cs + [G.circle(cx, cz, R - r + 0.5, 96)])


def pleats(cx, cz, r0, R, n, r, rot=0.0, w=0.6):
    """Engraved pleat lines into the valleys between scallops."""
    out = []
    for i in range(n):
        a = rot + 2 * math.pi * (i + 0.5) / n
        r1 = R - r * 0.95 - 1.2
        out.append(eng_line([(cx + r0 * math.cos(a), cz + r0 * math.sin(a)),
                             (cx + r1 * math.cos(a), cz + r1 * math.sin(a))], w))
    return unary_union(out)


def chamfer_rect(w, d, c, cx=0.0, cy=0.0):
    x0, y0, x1, y1 = cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2
    return Polygon([(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1),
                    (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)])


# ---------------------------------------------------------------- horse (own geometry)
# Horse coordinates: x right (the horse faces right), z up from the top of the base.
NECK_HEAD = [
    (-75, 0), (55, 0),                                                       # neck foot
    (57, 28), (53, 66), (45, 104), (37, 134), (31, 154), (30, 163),          # chest / throat
    (36, 165), (48, 159), (64, 154), (78, 150), (88, 148), (96, 149),        # jaw line
    (101, 152), (107, 157), (113, 163), (117, 170), (118.5, 178), (116, 186),   # muzzle
    (108, 198), (96, 214), (83, 232), (70, 250), (60, 263), (52, 272),       # nose bridge, forehead
    (46, 279), (36, 283), (18, 280), (0, 272), (-20, 260), (-40, 243),       # poll, crest
    (-56, 222), (-67, 196), (-75, 166), (-80, 132), (-82, 96), (-81, 58), (-78, 26),
]
EARS = [Polygon([(40, 276), (60, 300), (64, 304), (60, 280), (54, 268)]),     # near ear
        Polygon([(28, 279), (42, 296), (48, 300), (46, 284), (42, 276)])]     # far ear

# crest polyline the mane grows from (poll -> withers)
CREST = [(36, 283), (18, 280), (0, 272), (-20, 260), (-40, 243), (-56, 222), (-67, 196),
         (-75, 166), (-80, 132), (-82, 96), (-81, 66)]


def crest_point(s):
    """Point, outward (left/up) unit normal and downward unit tangent at fraction s along CREST."""
    ln = LineString(CREST)
    p = ln.interpolate(s, normalized=True)
    q = ln.interpolate(min(1.0, s + 0.01), normalized=True)
    o = ln.interpolate(max(0.0, s - 0.01), normalized=True)
    tx, tz = q.x - o.x, q.y - o.y
    d = math.hypot(tx, tz) or 1.0
    tx, tz = tx / d, tz / d
    return (p.x, p.y), (tz, -tx), (tx, tz)   # crest runs poll -> withers; left normal points outward


N_LOCKS = 4                      # audit fix: 3-4 broad layered locks, not a fringe of spikes


def lock_path(s, k, out_scale=1.0, root=8.0):
    """Bezier control points of one mane lock rooted at fraction s along the crest: it lies
    along the neck (down the crest) and flicks outward, so neighbouring locks overlap."""
    (px, pz), (nx, nz), (tx, tz) = crest_point(s)
    L = (78 + 40 * math.sin(math.pi * min(1.0, s * 1.1))) * (1.0 if k % 2 == 0 else 0.9)
    o = (22 + 22 * math.sin(math.pi * min(1.0, s * 1.15))) * out_scale       # how far it flicks out
    gx, gz = 0.0, -1.0                                                        # gravity
    f = 0.25 + 0.5 * s
    dx, dz = (1 - f) * tx + f * gx, (1 - f) * tz + f * gz
    m = math.hypot(dx, dz)
    dx, dz = dx / m, dz / m
    p0 = (px - nx * root, pz - nz * root)
    p1 = (px + nx * o * 0.45 + dx * L * 0.15, pz + nz * o * 0.45 + dz * L * 0.15)
    p2 = (px + nx * o * 0.9 + dx * L * 0.55, pz + nz * o * 0.9 + dz * L * 0.55)
    flick = 8 if k % 2 == 0 else -2
    p3 = (px + nx * (o + flick) + dx * L, pz + nz * (o + flick) + dz * L)
    return p0, p1, p2, p3


def mane_strands(width_scale=1.0, phase=0.0, out_scale=1.0):
    """Flowing mane: tapered locks rooted on the crest, lying down the neck and flicking out."""
    out = []
    for k in range(N_LOCKS):
        s = 0.03 + 0.80 * (k + phase) / N_LOCKS
        w0 = (46 if k % 2 == 0 else 40) * width_scale
        out.append(strand(*lock_path(s, k, out_scale), w0, 5.0))
    # forelock: one broad lock falling over the forehead between the ears
    out.append(strand((38, 280), (48, 276), (54, 264), (58, 252), 16 * width_scale, 4.0))
    return unary_union(out)


def opening(g, r=1.1):
    """Remove features narrower than 2 r (keeps the 2 mm minimum web)."""
    return g.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)


def horse():
    head = Polygon(NECK_HEAD).buffer(0)
    head = smooth(unary_union([head] + EARS), 1.2)
    crest_band = LineString(CREST).buffer(9, quad_segs=8).intersection(head.buffer(-1.0))
    strands = mane_strands()
    mane = smooth(unary_union([strands, crest_band]), 0.8)
    mane = G.drop_small_holes(mane, 1e6)                # no enclosed gaps between locks
    body = smooth(unary_union([head, mane]), 0.8).intersection(box(-300, 0, 300, 400))
    return dict(head=head, mane=mane, body=body)


def face_art():
    """Engraved lines on the walnut head/neck overlay (horse coordinates)."""
    eye = G.ellipse(66, 229, 5.2, 3.0, res=32, angle=-28)
    lid = eng_curve((57, 230), (61, 237), (69, 237), (75, 231), 0.9)
    brow = eng_curve((55, 238), (60, 244), (68, 245), (74, 240), 0.7)
    cheek = eng_curve((44, 214), (34, 196), (38, 168), (64, 160), 1.0)       # round jaw
    jaw2 = eng_curve((48, 206), (44, 190), (48, 176), (62, 168), 0.6)
    vein = eng_curve((62, 196), (74, 186), (82, 178), (92, 170), 0.6)
    ear_in = unary_union([Polygon([(46, 278), (58, 296), (60, 296), (57, 281), (53, 273)]),
                          Polygon([(33, 281), (41, 292), (43, 293), (42, 284), (40, 279)])])
    neck1 = eng_curve((26, 160), (10, 130), (2, 96), (0, 60), 0.9)          # jugular groove
    neck2 = eng_curve((-10, 238), (-22, 200), (-30, 170), (-40, 140), 0.7)
    neck3 = eng_curve((44, 120), (48, 90), (50, 60), (48, 30), 0.7)        # chest line
    return unary_union([eye, lid, brow, cheek, jaw2, vein, ear_in, neck1, neck2, neck3])


def blaze_shape(overlay_h):
    """Birch blaze: a band along the front of the face from forehead to muzzle (horse coords)."""
    prof = LineString([(50, 262), (58, 254), (70, 240), (83, 222), (96, 204), (108, 188),
                       (116, 176), (114, 162), (104, 152)])
    band = unary_union([prof.buffer(12.5, quad_segs=8, cap_style="round"),
                        G.circle(106, 170, 15, 48)])
    star = G.ellipse(58, 250, 9, 12, res=32, angle=-35)
    b = unary_union([band, star]).intersection(overlay_h.buffer(-0.01))
    return opening(smooth(largest(b), 1.0))


def blaze_art():
    nostril = unary_union([eng_curve((106, 176), (111, 180), (114, 175), (110, 169), 1.6),
                           G.ellipse(109, 174, 2.6, 1.6, res=24, angle=50)])
    mouth = eng_curve((100, 156), (95, 154), (90, 153), (86, 155), 0.9)
    lip = eng_curve((112, 162), (108, 159), (104, 159), (101, 157), 0.7)
    return unary_union([nostril, mouth, lip])


def strand_lines(region, phase=0.5, out_scale=0.8):
    """Engraved hair lines following the locks (horse coords)."""
    out = []
    for k in range(N_LOCKS):
        s = 0.03 + 0.80 * (k + phase) / N_LOCKS
        p0, p1, p2, p3 = lock_path(s, k, out_scale, root=4.0)
        for off in (-9.0, -3.0, 3.0, 9.0):
            sh = lambda p: (p[0] + off * 0.6, p[1] + off)
            out.append(eng_curve(sh(p0), sh(p1), sh(p2), p3, 0.6))
    return unary_union(out).intersection(region.buffer(-1.2))


# ---------------------------------------------------------------- rosette
def rosette():
    cx, cz = ROS_C
    outer = scallop(cx, cz, R_OUT, N_OUT, r_OUT)
    rear = scallop(cx, cz, R_OUT + 1.5, N_OUT, r_OUT, rot=math.pi / N_OUT)   # offset scallops
    inner = scallop(cx, cz, R_IN, N_IN, r_IN, rot=math.pi / N_IN)
    gold = G.circle(cx, cz, R_GOLD, 96)
    # two swallow-tail ribbon tails from the centre to the base
    def tail(top_c, bot_c, w_top, w_bot, notch=13):
        (tx, tz), (bx, bz) = top_c, bot_c
        return Polygon([(tx - w_top / 2, tz), (tx + w_top / 2, tz), (bx + w_bot / 2, bz),
                        (bx, bz + notch), (bx - w_bot / 2, bz)])
    tails = unary_union([tail((cx - 10, cz), (-37, 0), 30, 40), tail((cx + 10, cz), (21, 0), 30, 40)])
    tails_piece = smooth(unary_union([rear, tails]), 0.6).intersection(box(-300, 0, 300, 400))
    backer = unary_union([rear, tails]).buffer(2.5, quad_segs=8).intersection(box(-300, 0, 300, 400))
    backer = smooth(backer, 1.0)
    pins = [(cx + PIN_R * math.cos(a), cz + PIN_R * math.sin(a))
            for a in (math.pi / 2, 0, -math.pi / 2, math.pi)]
    return dict(outer=outer, rear=rear, inner=inner, gold=gold, tails=tails_piece, backer=backer,
                pins=pins)


def holes(pts, d):
    return unary_union([G.circle(x, z, d / 2, 20) for x, z in pts])


# ---------------------------------------------------------------- base
def closed_box(name, L, W, H, z0, front_holes=None, top_holes=None):
    """Finger-jointed walnut box with a top and no bottom, centred on x/y, bottom at z0
    (pattern as in kit_science_atom.py)."""
    t = tW6
    ox, oy = -L / 2, -W / 2
    rank = {"top": 0, "front": 1, "back": 2, "left": 3, "right": 4}

    def own(a, b):
        return rank[a] < rank[b]

    def corner_owner(me, n1, n2):
        names = [n for n in (me, n1, n2) if n]
        return min(names, key=lambda n: rank[n]) == me

    spec = {
        "top":   (L, W, {"v0": "front", "v1": "back", "u0": "left", "u1": "right"}),
        "front": (L, H, {"v0": None, "v1": "top", "u0": "left", "u1": "right"}),
        "back":  (L, H, {"v0": None, "v1": "top", "u0": "left", "u1": "right"}),
        "left":  (W, H, {"v0": None, "v1": "top", "u0": "front", "u1": "back"}),
        "right": (W, H, {"v0": None, "v1": "top", "u0": "front", "u1": "back"}),
    }
    poses = {
        "top":   Pose((ox, oy, z0 + H - t), (0, 0, 0)),
        "front": Pose((ox, oy + t, z0), (90, 0, 0)),
        "back":  Pose((ox, oy + W, z0), (90, 0, 0)),
        "left":  Pose((ox, oy, z0), (90, 0, 90)),
        "right": Pose((ox + L - t, oy, z0), (90, 0, 90)),
    }
    shapes = {}
    for pname, (A, Bv, nb) in spec.items():
        edges = {e: (own(pname, n) if n else None) for e, n in nb.items()}
        corners = {(cu, cv): corner_owner(pname, nb[cu], nb[cv]) for cu in ("u0", "u1") for cv in ("v0", "v1")}
        shapes[pname] = G.finger_panel(A, Bv, t, edges, corners, finger=16.0)
    if top_holes is not None:
        shapes["top"] = shapes["top"].difference(top_holes)
    if front_holes is not None:
        shapes["front"] = shapes["front"].difference(front_holes)
    assert shapes["left"].equals(shapes["right"])
    return [
        Part(f"{name}_top", "walnut_6", shapes["top"], poses=[poses["top"]],
             note="Box top with the two through-mortises for the spine tenons."),
        Part(f"{name}_front", "walnut_6", shapes["front"], poses=[poses["front"]],
             note="Box front; the four pilot holes take the name-plate pins."),
        Part(f"{name}_back", "walnut_6", shapes["back"], poses=[poses["back"]]),
        Part(f"{name}_end", "walnut_6", shapes["left"], poses=[poses["left"], poses["right"]],
             note="2 identical ends (left and right)."),
    ]


def plate_lines(text):
    if "—" in text:
        a, b = text.split("—", 1)
        return [a.strip() + " —", b.strip()]
    words = text.split()
    h = len(words) // 2
    return [" ".join(words[:h]), " ".join(words[h:])] if len(words) > 3 else [text]


def name_plate(text):
    Wp, Hp = PLATE
    r = 3.0
    plate = G.rrect(Wp, Hp, r)
    pins = [(6.0, 6.0), (Wp - 6.0, 6.0), (6.0, Hp - 6.0), (Wp - 6.0, Hp - 6.0)]
    lines = plate_lines(text)
    spec = [dict(t=s, font="serif", cap=7.2, max_w=Wp - 32, gap=4.6) for s in lines]
    txt, _ = G.text_lines(spec, 0, 0)
    txt = G.fit_block_center(txt, Wp / 2, Hp / 2)
    border = G.ring(G.rrect(Wp - 2.4, Hp - 2.4, r - 1.0, 1.2, 1.2), G.rrect(Wp - 3.4, Hp - 3.4, r - 1.4, 1.7, 1.7))
    return plate.difference(holes(pins, PLATE_PIN_HOLE)), unary_union([txt, border]), pins


# ---------------------------------------------------------------- checks
def check_sheet(parts):
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        w, h = sorted((x1 - x0, y1 - y0))
        assert w <= SHEET[0] and h <= SHEET[1], f"{p.name} {w:.0f} x {h:.0f} mm exceeds the sheet"


def sheet_count(parts):
    area = {}
    for p in parts:
        area[p.material] = area.get(p.material, 0) + p.shape.convex_hull.area * p.qty
    return {m: (max(1, math.ceil(a / (SHEET[0] * SHEET[1] * 0.7))), a) for m, a in area.items()}


# ---------------------------------------------------------------- build
def build(plate_text=PLATE_TEXT, placing=PLACING):
    c_front, c_inner, c_tails = PLACINGS[placing]
    h = horse()
    ros = rosette()
    cx, cz = ROS_C

    # --- spine + halo
    body_h = smooth(unary_union([h["body"], ros["backer"].buffer(1.5)]), 1.0)
    body_h = body_h.intersection(box(-300, 0, 300, 400))
    body = hz(body_h)
    tenons = unary_union([box(a, H_B - TENON_D, b, H_B + 1) for a, b in TENONS])
    spine = unary_union([body, tenons]).difference(hz(holes(ros["pins"], PIN_PILOT)))
    halo = G.drop_small_holes(smooth(body.buffer(2.5, quad_segs=8), 1.5), 80.0)
    halo = halo.intersection(box(-300, H_B, 300, 900))

    # --- layer 1: rosette backer, mane (birch), head/neck overlay (walnut)
    backer_h = ros["backer"]
    mane_h = h["mane"].intersection(body_h.buffer(-1.6)).difference(backer_h.buffer(0.8))
    mane_h = keep(opening(smooth(mane_h, 0.6)), 120)
    mane_h = largest(mane_h) if len(list(G.polys(mane_h))) > 1 else mane_h
    head_ov = h["head"].buffer(-2.5, quad_segs=8).difference(mane_h.buffer(0.8))
    head_ov = head_ov.difference(backer_h.buffer(0.8))
    head_ov = keep(opening(smooth(head_ov, 0.8)), 400)

    # --- layer 2: blaze, walnut mane strands, tails piece
    top_piece = max(G.polys(head_ov), key=lambda p: p.bounds[3])
    blaze_h = blaze_shape(top_piece.buffer(-0.3))
    strands = mane_strands(width_scale=0.62, phase=0.5, out_scale=0.8)
    crest_thin = LineString(CREST).buffer(5, quad_segs=8)
    mane_front_h = unary_union([strands, crest_thin]).intersection(mane_h.buffer(-2.0))
    mane_front_h = mane_front_h.difference(blaze_h.buffer(0.8))
    mane_front_h = largest(opening(smooth(mane_front_h, 0.6)))

    pin_holes = holes(ros["pins"], PIN_HOLE)

    # --- engraving (horse coords)
    face_eng = face_art().intersection(head_ov.buffer(-1.0)).difference(blaze_h.buffer(0.8))
    blaze_eng = blaze_art().intersection(blaze_h.buffer(-0.8))
    mane_eng = strand_lines(mane_h).difference(mane_front_h.buffer(0.3))
    mane_front_eng = strand_lines(mane_front_h)
    outer_eng = pleats(cx, cz, R_IN + 1.5, R_OUT, N_OUT, r_OUT).difference(pin_holes.buffer(1.0))
    inner_eng = unary_union([pleats(cx, cz, R_GOLD + 1.5, R_IN, N_IN, r_IN, rot=math.pi / N_IN)])
    inner_eng = inner_eng.difference(pin_holes.buffer(1.2))
    gold_eng = G.ring(G.circle(cx, cz, R_GOLD - 2.6, 96), G.circle(cx, cz, R_GOLD - 3.3, 96))

    pose = lambda y: [upright(0, y, 0)]
    fixkit_post.reset(SLUG)

    def uvp(name, g_h, colour, eng_h, y, note):
        g = hz(g_h)
        fixkit_post.uv_print(SLUG, name, g, [(g, INK[colour])], bg=INK[colour])
        return Part(name, UVW, g, engrave=None if eng_h is None else hz(eng_h), photo=g.buffer(-0.01),
                    poses=pose(y), note=note + f" Print: uv_print/{name}_600dpi.png ({colour}).")

    parts = [
        Part("halo_back", "birch_3", halo, poses=pose(Y_HALO),
             note="Birch rear layer, 2.5 mm larger than the spine: the light outline edge. Glue to the back of the spine."),
        Part("spine", "walnut_6", spine, poses=pose(Y_SPINE),
             note="Main piece: horse head, neck, mane outline and rosette backing, with two tenons into the base."),
        Part("rosette_backer", "birch_3", hz(backer_h.difference(pin_holes)), poses=pose(Y_L1),
             note="Light edge round the rosette and tails. Glue on the spine (pin holes aligned)."),
        Part("mane_layer", "birch_3", hz(mane_h), engrave=hz(mane_eng), poses=pose(Y_L1),
             note="Birch mane: 4 broad flowing locks with engraved hair lines. Glue on the spine along the crest."),
        Part("head_overlay", "walnut_3", hz(head_ov), engrave=hz(face_eng), poses=pose(Y_L1),
             note="Walnut head/neck front layer (inset 2.5 mm), engraved eye, ears, jaw and neck lines. "
                  "3 pieces in one file: the head and two narrow neck strips either side of the ribbon tails."),
        Part("blaze", "birch_3", hz(blaze_h), engrave=hz(blaze_eng), poses=pose(Y_L2),
             note="Birch blaze down the face, engraved nostril and mouth. Glue on the head overlay, flush with the profile."),
        Part("mane_strands", "walnut_3", hz(mane_front_h), engrave=hz(mane_front_eng), poses=pose(Y_L2),
             note="Walnut mane: 3 broad locks layered over the birch locks, engraved. Glue on the birch mane layer."),
        uvp("ribbon_tails", ros["tails"].difference(pin_holes), c_tails, None, Y_L2,
            "Ribbon tails + rear scallop ring in one piece, white acrylic UV-printed in the placing colour. "
            "Sits on the birch backer."),
        uvp("rosette_front_ring", ros["outer"].difference(pin_holes), c_front, outer_eng, Y_L3,
            "Front scallop ring, white acrylic UV-printed in the placing colour; engraved pleats."),
        uvp("rosette_inner_ring", ros["inner"].difference(pin_holes), c_inner, inner_eng, Y_L4,
            "Inner scallop ring, white acrylic UV-printed (white for most placings); engraved pleats."),
        Part("rosette_center", "acrylic_gold_3", hz(ros["gold"]), engrave=hz(gold_eng), poses=pose(Y_L5),
             note="Gold mirror centre. Peel the film; stick on with 3M tape."),
    ]

    # --- base
    L, Wb, Hb = BOX
    morts = unary_union([box(a - SC / 2, -SC / 2, b + SC / 2, Y_SPINE + SC / 2) for a, b in TENONS])
    pw, ph = PLATE
    pz = (Hb - tW6 - ph) / 2 + 1.0                  # plate bottom (front-panel coords)
    plate_shape, plate_eng, plate_pins = name_plate(plate_text)
    px0 = (L - pw) / 2
    front_holes = holes([(px0 + x, pz + y) for x, y in plate_pins], PLATE_PILOT)
    to_top = lambda g: affinity.translate(g, L / 2, Wb / 2)
    parts += closed_box("base_box", L, Wb, Hb, 0.0, front_holes=front_holes, top_holes=to_top(morts))
    acc = chamfer_rect(ACC[0], ACC[1], 3.0).difference(morts)
    cap = chamfer_rect(CAP[0], CAP[1], 3.0).difference(morts)
    parts += [
        Part("base_accent", "birch_3", acc, poses=[flat(0, 0, Z_ACC)],
             note="Birch accent plate, mortised. Glue on the box top, mortises aligned."),
        Part("base_cap", "walnut_6", cap, poses=[flat(0, 0, Z_CAP)],
             note="Walnut cap plate, mortised. Glue on the birch accent plate."),
        Part("name_plate", "acrylic_gold_3", plate_shape, engrave=plate_eng, engrave_render="eng_dark",
             poses=[Pose((-L / 2 + px0, -Wb / 2, pz), (90, 0, 0))],
             note="Gold mirror acrylic (Ponoko), REVERSE-engraved: engrave the mirror backing on the BACK face "
                  "(mirror the engraving layer) so the text shows the dark walnut. Four brass pins into the box front."),
    ]
    check_sheet(parts)

    # --- bought-in hardware (3D)
    comps = [
        Component("rosette_pin_head", "cyl", (2.0, 1.4), "brass",
                  [Pose((x, Y_L5 - 1.4 + 0.01, z + H_B), (-90, 0, 0)) for x, z in ros["pins"]]),
        Component("plate_pin_head", "cyl", (1.6, 1.0), "brass",
                  [Pose((-L / 2 + px0 + x, -Wb / 2 - tP - 1.0 + 0.01, pz + y), (-90, 0, 0)) for x, y in plate_pins]),
    ]

    # --- text
    sheets = sheet_count(parts)
    H = halo.bounds[3]
    Wd = max(L, halo.bounds[2] - halo.bounds[0])
    depth = Wb
    spine_b = spine.bounds
    colours = {k: k for k in (c_front, c_inner, c_tails)}
    summary = (f"Horse show trophy, {H:.0f} mm tall x {Wd:.0f} mm wide x {depth:.0f} mm deep "
               f"({H / 25.4:.1f} x {Wd / 25.4:.1f} x {depth / 25.4:.1f} in). A layered horse head - walnut neck, "
               f"birch blaze, broad layered birch-and-walnut mane - above a {2 * R_OUT:.0f} mm layered UV-printed acrylic rosette "
               f"ribbon ({placing} place: {colours[c_front]} / {colours[c_inner]} / {colours[c_tails]} tails, gold "
               f"mirror centre, four brass studs) on a finger-jointed walnut base with a birch accent line and a "
               f"gold mirror plate engraved \"{plate_text}\".")
    sheet_txt = "; ".join(f"{MATERIALS[m]['label']}: ~{n} sheet(s) ({a / 1e4:.0f} dm2 of parts by convex hull)"
                          for m, (n, a) in sheets.items())
    process = (
        "AUDIT FIX 2026-10-29 (audit 2 #50): the mane was a fringe of 12 thin spikes (read as dreadlocks); it is "
        "now 4 broad flowing birch locks with a layer of 3 broad walnut locks over them, plus one forelock "
        "(procedural Bezier locks, widths 25-46 mm). The rosette rings and tails were royal blue opaque, frosted "
        "white and other stock colours (not available, and up to 10 colours for the placings): they are now "
        "white acrylic 3 mm UV-printed in the placing colour (one fixed layout per placing, $50 setup each, "
        "reused for every order of that placing). Maple -> birch; the gold/black plastic plate -> gold mirror "
        "acrylic, reverse-engraved; the optional customer oil step is dropped. "
        "Vendor split: Pololu UV-prints and cuts the 3 white acrylic rosette pieces (white acrylic and UV print "
        "are Pololu stock). Ponoko cuts the walnut 6.4 / 3.2 (Pololu has no walnut), the birch layers (same "
        "order) and the gold mirror centre and plate (the one Ponoko acrylic colour). No paint, stain or "
        "solvent work.\n\n"
        f"Retail price $129 is a guess (premium ~{H / 25.4:.0f} in layered trophy); confirm with a quote.\n\n"
        f"Sheets (305 x 508 mm): {sheet_txt}. The printed acrylic and gold mirror parts are small "
        f"(the tails piece is the largest, {ros['tails'].bounds[2] - ros['tails'].bounds[0]:.0f} x "
        f"{ros['tails'].bounds[3] - ros['tails'].bounds[1]:.0f} mm): ask the fabricator to cut them from "
        f"remnants. The largest part is the spine, {spine_b[2] - spine_b[0]:.0f} x {spine_b[3] - spine_b[1]:.0f} mm. "
        f"Every part is checked against 305 x 508 mm in code (check_sheet).\n\n"
        "Parameters: PLATE_TEXT (two plate lines, split after the em dash) and PLACING (rosette colours by "
        "US show placing: 1st blue, 2nd red, 3rd yellow, 4th white, 5th pink, 6th green, 7th purple, 8th brown, "
        "9th grey, 10th light blue, champion = blue/red/yellow tricolour, reserve = red/yellow/white). Call "
        "build(plate_text=..., placing=...) or change the constants and re-run run_kits.py. Only the plate and "
        "the three colour pieces change per order.\n\n"
        "Engraving is on the top (front) face of every part; nothing is back-engraved. Engraved pleat lines on "
        "the printed rosette rings read as fine light lines. The plate font is the 'serif' FONTS key (Georgia); the horse, mane, rosette and all symbols are "
        "drawn as geometry in this module (no font glyphs).\n\n"
        "Needs one test cut: the fit of the 4 pins (1.9 mm clearance in acrylic, "
        "1.4 mm press-fit pilot in walnut - check the pin gauge you buy) and the tenon fit through three "
        "stacked base layers.\n\n"
        "Differences from the concept: the concept's base front has dovetail-look corners; the kit uses square "
        "finger joints (laser-cut, self-locating). The rosette studs are #16 brass escutcheon pins (about 4 mm "
        "heads), smaller than the concept's domed studs.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| UV-print, cut and engrave the 3 white acrylic rosette pieces (layout per placing) | Pololu | Fixed "
        "layouts, $50 setup once per placing |\n"
        "| Cut + engrave walnut 6.4 / 3.2, birch 3 and the gold mirror centre + plate, pack flat with the printed "
        "assembly sheet / QR | Ponoko | Off the laser finished: no sanding, staining, painting or gluing by us |\n"
        "| 8 brass escutcheon pins (4 x #16 x 5/8\", 4 x #18 x 3/8\"), small bottle of wood glue, 3M tape tabs, "
        "4 felt pads | Hardware supplier (catalog items, e.g. McMaster-Carr / Amazon) drop-shipped, or fabricator "
        "stock | All standard sizes |\n"
        "| Gluing the wood layers, pinning the rosette and plate, fitting the spine (about 45 min + glue drying) | "
        "Customer | Video via QR |\n"
        "| Order intake: plate text + placing colour, re-run the generator, send the changed SVGs | Andrew | "
        "Remove with a web form that runs build(plate_text, placing) and emails the files to the fabricator |\n"
        "| Packing pins / glue / tape with the boards | Andrew (only if the fabricator will not stock them) | Ask "
        "Pololu to stock a pre-packed hardware bag, or have the supplier ship it with a packing-slip insert |\n"
    )
    return Product(
        SLUG, "Horse Show Trophy (Rosette & Horse Head)", 129, "award", summary, parts,
        components=comps, camera="front_3q", priority=1,
        hardware=[
            "4 x brass escutcheon pins #16 x 5/8\" (1.65 x 16 mm, round head) - rosette studs",
            "4 x brass escutcheon pins #18 x 3/8\" (1.2 x 9.5 mm) - name plate",
            "Wood glue (Titebond II), about 15 ml, for the wood layers",
            "3M 300LSE double-sided tape, 2 tabs of 20 x 12 mm, for the gold mirror centre",
            "4 x 10 mm self-adhesive felt bumpers under the base",
        ],
        assembly=[
            "Peel the masking film from every part. Lay the parts out using the proof sheet.",
            "Base box: dry-fit the walnut box front, back and two ends to the box top (the finger joints only go "
            "together one way, mortises toward the back half). Glue the joints and stand the box on a flat table "
            "until dry (30 min).",
            "Glue the birch accent plate on the box top, then the walnut cap plate on the birch, chamfers aligned "
            "and all three sets of mortises lined up. Push the spine's tenons through once while the glue is wet "
            "to align them, then pull the spine out again.",
            "Glue the birch halo to the BACK of the walnut spine: an even 2.5 mm light edge shows all round and its "
            "bottom is level with the spine's foot. Weight it flat for 30 min.",
            "On the front of the spine glue, in this order: the birch rosette backer (its four pin holes over the "
            "spine's pilot holes), the birch mane layer along the crest, and the walnut head overlay (head plus two neck strips beside the "
            "rosette, 2.5 mm inside the outline).",
            "Glue the birch blaze on the face (its front edge flush with the nose profile) and the walnut mane "
            "locks on the birch mane.",
            "Rosette: stack the ribbon-tails piece (tails pointing down to the base), the front scallop ring, and "
            "the inner scallop ring on the backer, turning each until the four pin holes line up. Push a brass "
            "#16 pin through each hole and tap it home into the walnut with a small hammer (no glue on the acrylic).",
            "Stick two 3M tape tabs on the back of the gold centre and press it into the middle of the rosette.",
            "Name plate: hold the gold plate on the box front, centred, and tap the four #18 brass pins through its "
            "corner holes into the pilot holes.",
            "Push the spine's two tenons down through the mortises in the base until the horse stands on the cap. "
            "A drop of glue makes it permanent; leave it dry to pack it flat again.",
            "Stick the four felt bumpers under the base walls.",
        ],
        sample_text=plate_text,
        personalization="Plate: event name and title (two lines, split after the em dash). Rosette colour by "
                        "placing (1st blue ... 10th light blue, champion tricolour, reserve).",
        process_notes=process,
    )


@product
def horse_show():
    return build()
