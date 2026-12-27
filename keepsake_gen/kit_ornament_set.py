"""Kit: family year ornament set (concept round8 #69, `69-ornament-set.png`).

REBUILT 2026-10-29 (audit AUDIT_2 #69 scored 2/5: "small flat maple shapes on walnut, the frosted
layers barely read, shown tiny on a flat display tree"). The old module is in
`_replaced/kit_ornament_set_pre_rebuild.py`.

Six layered Christmas ornaments - snowflake, house, sled, reindeer, stocking, bell - each engraved
with a name and the year. Every outline is TRACED LINE ART: Codex drew each ornament as a black
"mosaic" (art/ornament-set/<kind>.png, see PROMPT.md), traced with trace_art.py. Each black island
is one front piece; the thin white gaps between islands become the dark walnut lines.

Construction (every ornament exactly 2 layers, about 6.2 mm thick):
  back    solid walnut 3.2 mm: the whole silhouette grown by a 2.5 mm rim, with the hanging tab.
          Parts of the drawing that should read dark (the house walls and chimney, the sled
          runners, the stocking leg) are NOT cut as front pieces: the walnut back IS that part.
          The house windows are cut through the back so the tree lights glow through them.
  front   one layer of small pieces side by side on the walnut:
          birch 3 mm   - every name piece (name + year engraved), the house door, sled deck,
                         reindeer body, stocking snowflake;
          white 3 mm   - the snow: snowflake arms, house roof and base, sled bar, antlers,
                         bell dome, stocking toe;
          red 3 mm     - the stocking heel;
          gold mirror  - the bell clapper and the bell star.
  pins    solid brass dowel pins 2 x 6 mm press through each front piece into the walnut: the
          gold dots of the concept. No glue (except the tiny gold star: one drop of clear glue).

Detail that the concept shows as lines (sled slats, reindeer collar, door wreath) is ENGRAVED.

Each ornament is a plain function (ORNAMENTS) so it also sells alone (`ornament-single`), and the
cheaper `ornament-set-lite` (walnut silhouette + one birch name label) is built from the same art.

Names and year are parameters: ornament_set(names=[...6 names...], year="2026").
World axes: X right, -Y toward the viewer, Z up.
"""
import json
import math
import os

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polylabel, unary_union

import geom as G
from model import MATERIALS, Component, Part, Pose, Product
from products import product
from trace_art import ART_DIR, art

# ---------------------------------------------------------------- materials
MATERIALS.setdefault("orn_acrylic_white_3", dict(
    t=3.0, label="Cast acrylic, white (opaque) 3 mm (1/8\") - Ponoko stock colour",
    render="paper", laser=True))
MATERIALS.setdefault("orn_acrylic_red_3", dict(
    t=3.0, label="Cast acrylic, red 3 mm (1/8\") - Ponoko stock colour",
    render="burgundy_photo", laser=True))

WB, BF, AW, AR, AG = "walnut_3", "birch_3", "orn_acrylic_white_3", "orn_acrylic_red_3", "acrylic_gold_3"
TB = MATERIALS[WB]["t"]
TF = 3.0                       # every front material is 3.0 mm
ACRYLICS = (AW, AR, AG)

YEAR = "2026"
# concept picture order: snowflake EMMA, house MOM, sled LIAM, reindeer DAD, stocking EMMA, bell LIAM
NAMES = ["EMMA", "MOM", "LIAM", "DAD", "EMMA", "LIAM"]
KINDS = ["snowflake", "house", "sled", "reindeer", "stocking", "bell"]

REVEAL = 2.5          # walnut rim showing round the front pieces
GAP = 0.5             # walnut line between neighbouring front pieces
PIN_D, PIN_L = 2.0, 6.0
HOLE_PRESS = 1.9      # in the walnut back: press fit on the 2 mm pin
HOLE_CLR = {BF: 2.1, AW: 2.2, AR: 2.2, AG: 2.2}   # front pieces: slip fit (acrylic looser, never cracks)
PIN_WEB = 2.0         # min material round a pin hole
HANG_D, TAB_R = 5.0, 6.5
FONT = "serif_book_bold"
ART = "ornament-set/"


# ---------------------------------------------------------------- helpers
def smooth(g, r):
    """Round concave corners (fillet) without changing the overall outline."""
    return g.buffer(r, quad_segs=8).buffer(-r, quad_segs=8)


def soften(g, r):
    """Round convex corners."""
    return g.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)


def stroke(pts, w):
    return LineString(pts).buffer(w / 2, quad_segs=8)


def islands(name, height):
    """Traced drawing as a list of polygons (mm, centred) plus a mapper from the drawing's
    pixel coordinates (y down) to mm, for placing details."""
    g = art(ART + name, height=height)
    with open(os.path.join(ART_DIR, ART + name + ".json"), encoding="utf-8") as f:
        d = json.load(f)
    xs = [p[0] for s in d["shapes"] for p in s["outer"]]
    ys = [p[1] for s in d["shapes"] for p in s["outer"]]
    cx, cy, s = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, height / (max(ys) - min(ys))
    H = d["size_px"][1]

    def px(x, y):
        x, y = x * 1.04, y * 1.04          # coordinates read off a 1932 px preview of the 2000 px image
        return ((x - cx) * s, (H - y - cy) * s)
    return list(G.polys(g)), px


def label(name, year, region, cx, cy, cap_name=6.5, cap_year=4.4, margin=1.3, vgap=2.4):
    """Name + year block centred on (cx, cy), shrunk until it sits inside `region`."""
    for k in [1.0 - 0.03 * i for i in range(14)]:
        cn, cyr = cap_name * k, max(cap_year * k, 3.6)
        g = unary_union([G.text(name.upper(), FONT, cn, 0, cyr + vgap, "center", 0.3, None),
                         G.text(year, FONT, cyr, 0, 0, "center", 0.4, None)])
        g = G.fit_block_center(g, cx, cy)
        if g.within(region.buffer(-margin)):
            return g
    raise ValueError(f"label {name}/{year} does not fit")


def piece(suffix, mat, shape, eng=None, pins=(), name_eng=None):
    return dict(suffix=suffix, mat=mat, shape=shape, eng=eng, pins=list(pins), name_eng=name_eng)


def pin_ok(shape, p, eng=None):
    hole = Point(p).buffer(1.1 + PIN_WEB)
    if not hole.within(shape):
        return False
    return eng is None or not hole.intersects(eng)


def auto_pins(shape, n, eng=None):
    """n pin positions spread along the piece's long axis, inside with a web."""
    room = shape.buffer(-(1.1 + PIN_WEB + 0.05))
    if eng is not None:
        room = room.difference(eng.buffer(1.1 + PIN_WEB + 0.05))
    if room.is_empty:
        return []
    room = max(G.polys(room), key=lambda q: q.area)
    if n == 1:
        c = polylabel(room, 0.05)
        return [(c.x, c.y)]
    x0, y0, x1, y1 = room.bounds
    ax = 0 if (x1 - x0) >= (y1 - y0) else 1
    pts = list(room.exterior.coords)
    return [min(pts, key=lambda q: q[ax]), max(pts, key=lambda q: q[ax])]


def mid_y(shape, x):
    """Middle of the piece's vertical extent at x (for pins on curved bands)."""
    seg = LineString([(x, -500), (x, 500)]).intersection(shape)
    return (seg.bounds[1] + seg.bounds[3]) / 2


def tree_icon(cx, y0, w, h):
    """Little three-tier fir (own geometry, used as a cut-out window in the bell)."""
    tiers = []
    for k in range(3):
        yb = y0 + 2.6 + k * h * 0.25
        ww = w * (1 - 0.22 * k)
        tiers.append(Polygon([(cx - ww / 2, yb), (cx + ww / 2, yb), (cx, yb + h * 0.42)]))
    trunk = box(cx - 1.4, y0, cx + 1.4, y0 + 3.0)
    return soften(unary_union(tiers + [trunk]), 0.4)


def sparkle(cx, cy, r_out, r_in):
    """Four-point sparkle star (the bell's star)."""
    pts = []
    for k in range(8):
        a = math.radians(90 + 45 * k)
        r = r_out if k % 2 == 0 else r_in
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return Polygon(pts)


# ---------------------------------------------------------------- the six designs
# Each returns (front pieces, walnut-back-only geometry, back holes, hang_x or None).
def d_snowflake(name, year):
    (flake,), _ = islands("snowflake", 88)
    disc = G.circle(0, 0, 16.6, 72)          # overlaps the flake centre: the arms become 6 pieces
    arms = flake.difference(G.circle(0, 0, 16.6 + GAP, 72))
    eng = label(name, year, disc, 0, 0.4, 6.2, 3.8, margin=0.6, vgap=1.6)
    arm_pins = []
    for a in (30, 90, 150, 210, 270, 330):
        for r in (27.0, 26.0, 28.0, 25.0, 29.0, 24.0, 30.0):
            p = (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
            if pin_ok(arms, p):
                arm_pins.append(p)
                break
    fronts = [piece("disc_birch", BF, disc, eng, [(0, 12.9), (0, -12.9)]),
              piece("arms_white", AW, arms, None, arm_pins)]
    return fronts, [], [], 0.0


def d_house(name, year):
    isl, px = islands("house", 78)
    snow = max(isl, key=lambda q: q.centroid.y)
    body = min(isl, key=lambda q: q.centroid.y)
    snow = snow.buffer(0.35, quad_segs=8).difference(body.buffer(GAP))   # >= 2 mm webs at the drips
    snow = max(G.polys(snow), key=lambda q: q.area)
    ax, ay = px(965, 425)                    # gable apex
    _, eave_y = px(0, 1058)                  # eave / wall-top line
    chim_x0, _ = px(1290, 0)
    wl, _ = px(305, 0)
    wr, _ = px(1625, 0)
    _, ybot = px(0, 1765)
    run = 1.6 * (ay - eave_y)
    tri = Polygon([(ax, ay + 1), (ax - run, eave_y), (ax + run, eave_y)])
    gable = body.intersection(tri).intersection(box(-99, eave_y + GAP / 2, chim_x0 - GAP, 99))
    gable = soften(max(G.polys(gable), key=lambda q: q.area), 0.6)
    base_top = ybot + 8.0
    door_w, door_h = 12.0, 18.0
    door = G.arch_top(door_w, door_h, -door_w / 2, base_top + GAP, rise=door_w / 2)
    base = body.intersection(box(-99, -99, 99, base_top))
    # windows: arched holes through the walnut with a centre mullion (the tree lights shine through)
    holes = []
    wy0 = base_top + GAP + 6.5
    for xc in ((wl - door_w / 2) / 2 - 1.0, (wr + door_w / 2) / 2 + 1.0):
        w, h = 11.0, 14.0
        win = G.arch_top(w, h, xc - w / 2, wy0, rise=w / 2)
        bars = box(xc - 1.15, wy0 - 1, xc + 1.15, wy0 + h + 1)       # one mullion: 2 panes, less cutting
        holes += [soften(p, 0.4) for p in G.polys(win.difference(bars))]
    eng = label(name, year, gable, ax, eave_y + 9.5, 6.5, 4.2, margin=1.4)
    wc = (0, base_top + GAP + door_h - 4.6)
    wreath = G.ring(G.circle(*wc, 3.6, 40), G.circle(*wc, 1.5, 40))
    fronts = [piece("snow_roof_white", AW, snow, None, auto_pins(snow, 2)),
              piece("gable_birch", BF, gable, eng, auto_pins(gable, 2, eng)),
              piece("door_birch", BF, door, wreath, [(door_w / 2 - 3.7, base_top + GAP + 6.0)]),
              piece("snow_base_white", AW, base, None,
                    [(wl + 6.0, (ybot + base_top) / 2), (wr - 6.0, (ybot + base_top) / 2)])]
    return fronts, [body], holes, 0.0


def d_sled(name, year):
    isl, _ = islands("sled", 82)
    isl.sort(key=lambda q: -q.area)
    deck = isl[0]
    bar0 = max(isl[1:], key=lambda q: q.centroid.y)
    runners = [q for q in isl[1:] if q is not bar0]
    bar = bar0.buffer(1.2, quad_segs=8).difference(unary_union(runners + [deck]).buffer(GAP))
    bar = max(G.polys(bar), key=lambda q: q.area)
    x0, y0, x1, y1 = deck.bounds
    eng_name = label(name, year, deck, 0, (y0 + y1) / 2 + 2, 6.8, 4.4, margin=2.0)
    keep = eng_name.envelope.buffer(5.0, join_style="mitre")   # >4 mm: billed as separate small engravings
    w = x1 - x0
    grooves = [box(x - 1.1, y0 + 9.0, x + 1.1, y1 - 9.0).difference(keep)
               for x in (-w / 4, 0.0, w / 4)]
    eng = unary_union([eng_name] + grooves)
    deck_pins = [(x0 + 5.2, y0 + 5.2), (x1 - 5.2, y0 + 5.2), (x0 + 5.2, y1 - 5.2), (x1 - 5.2, y1 - 5.2)]
    fronts = [piece("deck_birch", BF, deck, eng, deck_pins, eng_name),
              piece("bar_white", AW, bar, None, auto_pins(bar, 2))]
    return fronts, runners, [], 0.0


def d_reindeer(name, year):
    isl, px = islands("reindeer", 94)
    body, antlers = sorted(isl, key=lambda q: -q.area)
    antlers = antlers.buffer(1.0, quad_segs=8).difference(body.buffer(GAP))
    antlers = max(G.polys(antlers), key=lambda q: q.area)
    cx, cy = px(1080, 1265)
    eng_name = label(name, year, body, cx, cy, 6.4, 3.8, margin=1.0, vgap=1.6)
    collar = stroke([px(1330, 905), px(1585, 870)], 2.4).intersection(body.buffer(-0.9))
    eng = unary_union([eng_name, collar])
    body_pins = [p for p in (px(1470, 975), px(720, 1270)) if pin_ok(body, p, eng)]
    fronts = [piece("body_birch", BF, body, eng, body_pins, eng_name),
              piece("antlers_white", AW, antlers, None, auto_pins(antlers, 2))]
    return fronts, [], [], None


def d_stocking(name, year):
    isl, px = islands("stocking", 80)
    cuff = max(isl, key=lambda q: q.centroid.y)
    leg = max(isl, key=lambda q: q.area)
    rest = [q for q in isl if q is not cuff and q is not leg]
    heel = min(rest, key=lambda q: q.centroid.x)
    toe = max(rest, key=lambda q: q.centroid.x)
    c = cuff.centroid
    x0, y0, x1, y1 = cuff.bounds
    eng = label(name, year, cuff.intersection(box(x0 + 7.6, -99, x1 - 7.6, 99)), (x0 + x1) / 2, c.y, 6.4, 3.8, margin=0.8, vgap=1.6)
    fx, fy = px(760, 790)
    (flake,), _ = islands("snowflake", 24)
    flake = G.drop_small_holes(affinity.translate(flake.buffer(0.35, quad_segs=6), fx, fy), 3.0)
    x0, y0, x1, y1 = cuff.bounds
    fronts = [piece("cuff_birch", BF, cuff, eng, [(x0 + 4.4, mid_y(cuff, x0 + 4.4)), (x1 - 4.4, mid_y(cuff, x1 - 4.4))]),
              piece("heel_red", AR, heel, None, auto_pins(heel, 1)),
              piece("toe_white", AW, toe, None, auto_pins(toe, 1)),
              piece("snowflake_birch", BF, flake, None, [(fx, fy)])]
    return fronts, [leg], [], None


def d_bell(name, year):
    isl, px = islands("bell", 88)
    isl.sort(key=lambda q: -q.centroid.y)
    dome_loop, lip, clapper = isl
    _, ycut = px(0, 360)
    dome = dome_loop.intersection(box(-99, -99, 99, ycut))
    dome = Polygon(max(G.polys(dome), key=lambda q: q.area).exterior)
    t1x, t1y = px(790, 1150)
    t2x, t2y = px(1160, 1150)
    trees = unary_union([tree_icon(t1x, t1y, 15.0, 24.0), tree_icon(t2x, t2y, 12.0, 19.0)])
    sx, sy = px(966, 700)
    star_hole = soften(sparkle(sx, sy, 7.0, 2.6), 0.3)
    star = soften(star_hole.buffer(-GAP, join_style="mitre"), 0.2)
    dome = dome.difference(trees).difference(star_hole)
    c = lip.centroid
    # the lip band is only ~12 mm tall: name and year on one line, as on the concept band
    nm = G.text(name.upper(), FONT, 6.4, 0, 0, "left", 0.3)
    yr = G.text(year, FONT, 4.6, 0, 0, "left", 0.4)
    nw = nm.bounds[2] - nm.bounds[0]
    eng = unary_union([nm, affinity.translate(yr, nw + 3.0, 0)])
    eng = G.fit_block_center(eng, c.x, c.y + 0.4)
    if not eng.within(lip.buffer(-1.0)):
        raise ValueError("bell: name does not fit the lip band")
    cl = clapper.centroid
    lx0, _, lx1, _ = lip.bounds
    lip_pins = [(x, mid_y(lip, x)) for x in (lx0 + 6.0, lx1 - 6.0)]
    dome_pins = [p for p in (px(600, 1000), px(1330, 1000)) if pin_ok(dome, p)]
    fronts = [piece("dome_white", AW, dome, None, dome_pins),
              piece("lip_birch", BF, lip, eng, lip_pins),
              piece("clapper_gold", AG, clapper, None, [(cl.x, cl.y)]),
              piece("star_gold", AG, star, None, [])]
    return fronts, [], [], 0.0


ORNAMENTS = {"snowflake": d_snowflake, "house": d_house, "sled": d_sled,
             "reindeer": d_reindeer, "stocking": d_stocking, "bell": d_bell}
TITLES = {"snowflake": "Snowflake", "house": "House", "sled": "Sled", "reindeer": "Reindeer",
          "stocking": "Stocking", "bell": "Bell"}


def ornament_geometry(kind, name, year=YEAR):
    """Build one ornament. Returns (walnut back shape, [front pieces], [pin xy]) with the
    hanging-hole centre at the local origin."""
    fronts, extra, holes, hang_x = ORNAMENTS[kind](name, year)
    fu = unary_union([f["shape"] for f in fronts] + list(extra))
    back = smooth(fu.buffer(REVEAL, quad_segs=10), 3.0)
    back = Polygon(max(G.polys(back), key=lambda q: q.area).exterior)
    hx = back.centroid.x if hang_x is None else hang_x
    seg = LineString([(hx, -500), (hx, 500)]).intersection(back)
    ytop = seg.bounds[3]
    hy = ytop + 3.2
    tab = unary_union([G.circle(hx, hy, TAB_R, 32), box(hx - 4.5, ytop - 6, hx + 4.5, hy)])
    back = smooth(unary_union([back, tab]), 2.0).difference(G.circle(hx, hy, HANG_D / 2, 32))
    for h in holes:
        back = back.difference(h)
    pins = []
    for f in fronts:
        for (px_, py_) in f["pins"]:
            if not pin_ok(f["shape"], (px_, py_), f["eng"]):
                raise ValueError(f"{kind}: pin {px_:.1f},{py_:.1f} on {f['suffix']} lacks a {PIN_WEB} mm web")
        for (px_, py_) in f["pins"]:
            f["shape"] = f["shape"].difference(G.circle(px_, py_, HOLE_CLR[f["mat"]] / 2, 24))
            back = back.difference(G.circle(px_, py_, HOLE_PRESS / 2, 24))
            pins.append((px_, py_))
    for f in fronts:
        if f["eng"] is not None and not f["eng"].within(f["shape"].buffer(-0.3)):
            raise ValueError(f"{kind}: engraving on {f['suffix']} runs into a hole or the edge")
        if not f["shape"].within(Polygon(back.exterior)):
            raise ValueError(f"{kind}: {f['suffix']} overhangs the walnut back")
    sh = lambda g: affinity.translate(g, -hx, -hy)
    back = sh(back)
    for f in fronts:
        f["shape"] = sh(f["shape"])
        f["eng"] = sh(f["eng"]) if f["eng"] is not None else None
        f["name_eng"] = sh(f["name_eng"]) if f["name_eng"] is not None else None
        f["pins"] = [(x - hx, y - hy) for x, y in f["pins"]]
    return back, fronts, [(x - hx, y - hy) for x, y in pins]


# ---------------------------------------------------------------- 3D placement
# An ornament hangs with its walnut back face at y = Y_BACK; hanging-hole centre at (x, z).
Y_BACK = -1.0
RIBBON_W, RIBBON_T = 8.0, 0.4


def ornament_parts(kind, name, year, places, prefix=None, ribbon_top=None):
    """places: list of (x, z) hanging-hole positions in the world (same ornament repeated).
    ribbon_top: world z the ribbon loop hangs from (None = a loose 60 mm loop)."""
    back, fronts, pins = ornament_geometry(kind, name, year)
    pre = prefix or kind
    yb, yf = Y_BACK, Y_BACK - TB
    parts = [Part(f"{pre}_back_walnut", WB, back,
                  poses=[Pose((x, yb, z), (90, 0, 0)) for x, z in places],
                  note="Back layer (solid walnut): hanging hole + press-fit pin holes; shows as the dark rim"
                       + (" and walls; windows open" if kind == "house" else ""))]
    for f in fronts:
        parts.append(Part(f"{pre}_{f['suffix']}", f["mat"], f["shape"], engrave=f["eng"],
                          poses=[Pose((x, yf, z), (90, 0, 0)) for x, z in places],
                          note=("Engraved on the top face. " if f["eng"] is not None else "")
                          + ("Peel the film both sides. " if f["mat"] in ACRYLICS else "")
                          + ("Pinned onto the walnut back with brass pins" if f["pins"] else
                             "No pin: one drop of clear glue (too small to pin)")))
    pin_poses = []
    for x, z in places:
        for px, py in pins:
            pin_poses.append(Pose((x + px, yf - TF + 0.2 + PIN_L, z + py), (90, 0, 0)))
    comps = [Component(f"{pre}_brass_pin", "cyl", (HOLE_PRESS / 2, PIN_L), "brass", pin_poses)]
    legs = []
    for x, z in places:
        legs += [Pose((x - RIBBON_W / 2, yf - 0.1 - RIBBON_T, z), (0, 0, 0)),
                 Pose((x - RIBBON_W / 2, yb + 0.1, z), (0, 0, 0))]
    L = (ribbon_top if ribbon_top is not None else places[0][1] + 60) - places[0][1]
    comps.append(Component(f"{pre}_ribbon_leg", "box", (RIBBON_W, RIBBON_T, L), "paper", legs))
    comps.append(Component(f"{pre}_ribbon_top", "box", (RIBBON_W, TB + 0.2 + 2 * RIBBON_T, RIBBON_T), "paper",
                           [Pose((x - RIBBON_W / 2, yf - 0.1 - RIBBON_T, z + L), (0, 0, 0)) for x, z in places]))
    return parts, comps, len(pins)


# ---------------------------------------------------------------- products
HARDWARE_ORN = [
    "Solid brass dowel pins, 2 mm dia x 6 mm (ISO 2338 m6 / '2 x 6 brass dowel pin', catalog item, "
    "about $0.05 each in 100s): {n} per set",
    "Ivory satin ribbon 3/8 in (10 mm), pre-cut 9 in (230 mm) lengths: 1 per ornament",
    "Clear craft glue dot (bell star only): 1 per set",
]
FINISH = ("No finish needed: walnut, birch and acrylic come off the laser finished. Optional "
          "(customer): a wipe of paste wax on the wood.")


def assembly_steps(single=False):
    return [
        "Peel the protective film off both sides of every acrylic piece (white, red and gold), and wipe "
        "any laser smoke off the birch with a dry cloth.",
        "Lay the walnut back on the table, smooth side up (the hanging hole at the top). The front pieces "
        "fit one way only, like a jigsaw: match their outline and pin holes to the back."
        + ("" if single else " Each ornament's pieces are grouped on the sheet."),
        "Push a brass pin through each hole of a front piece by hand, then press it home into the walnut "
        "underneath: squeeze with smooth-jaw pliers (a scrap of card on the jaws) or tap with a small hammer "
        "on a wood block until the pin head is level with the front. No glue needed.",
        "Bell only: put the glue dot in the star window and drop the little gold star in.",
        "Thread a ribbon through the hanging hole and tie it in a loop.",
    ]


def touch_points(slug, sheets):
    return (
        "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
        f"| Cut + engrave all parts ({sheets}); engraving on the birch top faces only; parts left in the "
        "sheet on small tabs, sheets packed flat | Fabricator (Ponoko, one order) | No sanding, staining or "
        "gluing by us. Walnut backs and acrylic pieces don't change per order: cut them in bulk |\n"
        "| Brass pins (counted bag), ribbons, glue dot | Hardware supplier (catalog) | Pre-counted bag per SKU |\n"
        "| Pressing the pins, tying the ribbon (about 2 min per ornament) | Customer | Printed card / QR "
        "video. Upsell: 'assembled' option |\n"
        f"| Per-order names: edit the list, run `python run_kits.py {slug}`, proof and send the birch "
        "SVGs | Andrew | Only the birch name pieces change per order. Remove the touch point with the "
        "shared order form: it writes the names, runs the generator and sends the birch SVGs + proof PNG "
        "to the fabricator |\n"
        "| Pairing the hardware bag with the sheets | Andrew (until the fabricator stocks the bags) | Remove it: "
        "the supplier ships labelled bags to the fabricator in bulk, or straight to the customer |\n"
        "| First article / test cut (pin press fit in walnut 1.9 mm, slip fit in birch 2.1 / acrylic 2.2 mm, "
        "the 0.5 mm walnut lines between pieces) | Andrew (once) | Fold into the batched tolerance-comb test "
        "order for all kits, then re-run |\n\n" + FINISH)


def _sizes(kinds, names, year):
    out = {}
    for k, n in zip(kinds, names):
        b, _, _ = ornament_geometry(k, n, year)
        x0, y0, x1, y1 = b.bounds
        out[k] = (x1 - x0, y1 - y0)
    return out


# render: two rows of three hanging from a dowel against a wall, close up
GRID = [("snowflake", -122.0, 0.0), ("house", 0.0, 0.0), ("sled", 122.0, 0.0),
        ("reindeer", -122.0, -140.0), ("stocking", 0.0, -140.0), ("bell", 122.0, -140.0)]
RIBBON_L = 30.0
ROD_R = 3.0

PRICE = 115
VENDOR_SPLIT = (
    "Vendor split: ONE vendor, Ponoko, in one order: solid walnut 3.2 mm (the backs; Pololu has no "
    "walnut), birch ply 3 mm (name pieces, door, sled deck, reindeer body, small snowflake; Ponoko stocks "
    "birch so no second vendor is needed), and three 3 mm stock acrylic colours: white (snow), red "
    "(stocking heel) and gold mirror (bell clapper + star). Pololu could cut only the birch, so splitting "
    "would add a second order and minimum for no gain. Brass pins and ribbon are drop-shipped from a "
    "hardware supplier.")


@product
def ornament_set(names=None, year=YEAR):
    names = list(names or NAMES)
    if len(names) != 6:
        raise ValueError("ornament_set needs 6 names (snowflake, house, sled, reindeer, stocking, bell)")
    by_kind = dict(zip(KINDS, names))
    parts, comps, npins = [], [], 0
    rods = set()
    for kind, x, z in GRID:
        top = z + 60.0
        p, c, n = ornament_parts(kind, by_kind[kind], year, [(x, top - RIBBON_L)], ribbon_top=top)
        parts += p
        comps += c
        npins += n
        rods.add(top - ROD_R - 0.5)
    comps.append(Component("render_prop_dowel", "cyl", (ROD_R, 380.0), "walnut",
                           [Pose((-190.0, Y_BACK - TB / 2, zz), (0, 90, 0)) for zz in sorted(rods)],
                           note="Render prop only (not in the kit)"))
    sizes = _sizes(KINDS, names, year)
    size_txt = ", ".join(f"{k} {w:.0f} x {h:.0f}" for k, (w, h) in sizes.items())
    big = max(max(s) for s in sizes.values())
    sheets = ("walnut 3.2 mm about 0.25 sheet, birch 3 mm about 0.1 sheet, white acrylic about 0.06 sheet, "
              "red and gold mirror acrylic offcuts per set (gang 3-4 sets per 12 x 20 in sheet)")
    hw = [HARDWARE_ORN[0].format(n=npins)] + HARDWARE_ORN[1:]
    names_txt = " / ".join(f"{TITLES[k]} {by_kind[k]}" for k in KINDS)
    return Product(
        "ornament-set", "Family Year Ornament Set (6)", PRICE, "seasonal",
        f"Set of 6 layered Christmas ornaments (snowflake, house, sled, reindeer, stocking, bell), each "
        f"engraved with a name and \"{year}\": solid walnut backs with a mosaic of birch name pieces, white "
        f"acrylic snow, a red stocking heel and a gold bell clapper, held by brass pins (the gold dots); the "
        f"house windows are open so tree lights glow through. 6.2 mm thick, each at most {big:.0f} mm "
        f"({big / 25.4:.1f} in) ({size_txt} mm incl. hanging tab), on ivory ribbons. "
        f"Every ornament also sells alone (ornament-single).",
        parts, components=comps, priority=1, camera="wall", stand="wall",
        hardware=hw,
        assembly=assembly_steps(),
        sample_text=f"{names_txt} / {year}",
        personalization=("6 names (one per ornament, in the order snowflake, house, sled, reindeer, stocking, "
                         "bell; up to about 6-8 letters, longer names shrink to fit) and the year. "
                         "Call ornament_set(names=[...], year='2026')."),
        process_notes=(
            "## Production notes\n\n"
            "REBUILD 2026-10-29 (audit AUDIT_2 #69, 2/5). Every outline is traced line art: Codex drew each "
            "ornament as a black mosaic (art/ornament-set/{snowflake,house,sled,reindeer,stocking,bell}.png, "
            "prompt in PROMPT.md, log codex_ornament-set.log), traced with trace_art.py; each island is a "
            "front piece and the gaps become 0.5 mm walnut lines. Fixes for the audit: the white snow is now "
            "large opaque white acrylic pieces (snowflake arms, house roof + base, sled bar, antlers, bell "
            "dome, stocking toe), the house windows are open so the tree lights glow through, the stocking "
            "heel is red, the bell clapper and star are gold mirror, brass pin dots throughout, and the "
            "render is a close-up of the six hanging (no display tree). The walnut display tree is no longer "
            "part of the set (it was about $67 of the old set's cost); sell it as its own add-on if wanted. "
            "Every ornament is 2 layers only: walnut back + one front layer; the sled slats, reindeer collar "
            "and door wreath are engraved rather than cut. PRICE (an estimate): costing.py rates (batch 10; unverified $0.15/in cut, $1/sq in raster, Ponoko assumed equal to the Pololu rates) give about $49.60 of cutting, material and engraving per set (cut length about 240 in, which is 75% of the cost) + about $3.50 pins, ribbons and box + card fee. That is 50% at $115 (29% at the old $79). Cost cuts made before raising the price: the display tree left the set (the old $79 set cost about $112 with it, -50%), the ornaments are about 10% smaller than the first draft (84-99 mm), the windows have one mullion, the slats are engraved, and engraving clusters are kept apart so they bill small. A real Ponoko quote decides the final price.\n\n"
            + VENDOR_SPLIT + "\n\n"
            "Deviations from the concept: the stocking cuff is birch, not white, so the engraved name reads "
            "(engraving on white acrylic is white-on-white); the windows glow only from the tree lights behind "
            "(no LEDs); the brass dots are flat pin heads, not domed; fewer dots than the concept (4-6 per "
            "ornament)." + touch_points("ornament-set", sheets)),
    )


SINGLE_KIND, SINGLE_NAME = "house", "MOM"


@product
def ornament_single(kind=SINGLE_KIND, name=SINGLE_NAME, year=YEAR):
    """One ornament of the set as its own product (kind = snowflake/house/sled/reindeer/stocking/bell)."""
    parts, comps, npins = ornament_parts(kind, name, year, [(0.0, 0.0)])
    w, h = _sizes([kind], [name], year)[kind]
    sheets = "walnut 3.2 mm, birch 3 mm and acrylic offcuts (about 110 x 110 mm each)"
    return Product(
        "ornament-single", f"Family Year Ornament - {TITLES[kind]}", 23, "seasonal",
        f"One layered {TITLES[kind].lower()} ornament, {w:.0f} x {h:.0f} x 6.2 mm ({w / 25.4:.1f} x "
        f"{h / 25.4:.1f} in), solid walnut back, birch name piece engraved \"{name.upper()}\" / \"{year}\", "
        f"white acrylic snow, brass pins, ivory ribbon. Shapes: " + ", ".join(KINDS) + ".",
        parts, components=comps, priority=1, camera="wall", stand="wall",
        hardware=[f"Solid brass dowel pins, 2 mm x 6 mm: {npins}", "Ivory satin ribbon 3/8 in, 9 in: 1"],
        assembly=assembly_steps(single=True),
        sample_text=f"{name.upper()} / {year}",
        personalization="Name (up to about 6-8 letters) and year; shape: " + " / ".join(KINDS)
                        + ". Call ornament_single(kind=..., name=..., year=...).",
        process_notes=("Single-ornament SKU built from the same function as the set "
                       "(`ornament_geometry(kind, name, year)`). Price $23 is an estimate (about 50% at the costing.py rates with ~$1 ribbon + bag; it was $16 at 12%). " + VENDOR_SPLIT
                       + touch_points("ornament-single", sheets)),
    )


# ================================================================== LITE variant
# ornament-set-lite: the same six traced walnut silhouettes, each with one birch name label
# engraved with the name + year and held by 2 brass pins.
LITE_HW_COST = 1.3     # ESTIMATE: 12 brass pins 2 x 6 mm (~$0.05), 6 pre-cut ribbons, bag
LABEL_MX, LABEL_MY, LABEL_PIN = 7.5, 3.0, 3.6


def ornament_lite_geometry(kind, name, year=YEAR):
    """(walnut silhouette, birch label, label engraving, pin xy) with the hanging hole at the origin."""
    back, fronts, _ = ornament_geometry(kind, name, year)
    solid = Polygon(back.exterior).difference(G.circle(0, 0, HANG_D / 2, 32))
    named = [f.get("name_eng") or f["eng"] for f in fronts
             if f["eng"] is not None and f["mat"] == BF and f["suffix"] != "door_birch"]
    eng0 = max(named, key=lambda g: g.area)
    room = solid.buffer(-1.5)
    c = eng0.centroid
    for k in [1.0 - 0.04 * i for i in range(11)]:     # shrink the name until its label fits the silhouette
        eng = affinity.scale(eng0, k, k, origin=c)
        x0, y0, x1, y1 = eng.bounds
        lab = G.rrect(x1 - x0 + 2 * LABEL_MX, y1 - y0 + 2 * LABEL_MY, 2.5, x0 - LABEL_MX, y0 - LABEL_MY)
        if lab.within(room):
            break
    else:
        lab = lab.intersection(room).buffer(-0.5).buffer(0.5)
    yc = (y0 + y1) / 2
    pins = [(x0 - LABEL_MX + LABEL_PIN, yc), (x1 + LABEL_MX - LABEL_PIN, yc)]
    for px, py in pins:
        lab = lab.difference(G.circle(px, py, HOLE_CLR[BF] / 2, 24))
        solid = solid.difference(G.circle(px, py, HOLE_PRESS / 2, 24))
    if not eng.within(lab.buffer(-0.3)):
        raise ValueError(f"lite {kind}: name engraving runs off the label")
    return solid, lab, eng, pins


@product
def ornament_set_lite(names=None, year=YEAR):
    names = list(names or NAMES)
    if len(names) != 6:
        raise ValueError("ornament_set_lite needs 6 names")
    parts, pin_poses = [], []
    places = [(-115.0, 62.0), (0.0, 62.0), (115.0, 62.0), (-115.0, -62.0), (0.0, -62.0), (115.0, -62.0)]
    sizes = []
    for (kind, name), (cx, cy) in zip(zip(KINDS, names), places):
        solid, lab, eng, pins = ornament_lite_geometry(kind, name, year)
        bx0, by0, bx1, by1 = solid.bounds
        sizes.append((kind, bx1 - bx0, by1 - by0))
        ox, oy = cx - (bx0 + bx1) / 2, cy - (by0 + by1) / 2
        parts.append(Part(f"{kind}_walnut", WB, solid, poses=[Pose((ox, oy, 0.0))],
                          note="Walnut silhouette with the hanging hole and 2 press-fit pin holes."))
        parts.append(Part(f"{kind}_name_label", BF, lab, engrave=eng, poses=[Pose((ox, oy, TB))],
                          note=f"Birch name label engraved {name.upper()} / {year} (top face); pinned on."))
        pin_poses += [Pose((ox + px, oy + py, TB + TF - PIN_L + 0.25)) for px, py in pins]
    comps = [Component("brass_pin", "cyl", (HOLE_PRESS / 2, PIN_L), "brass", pin_poses)]
    big = max(max(w, h) for _, w, h in sizes)
    prod = Product(
        "ornament-set-lite", "Family Year Ornament Set LITE (6)", 79, "seasonal",
        "LITE set of 6 Christmas ornaments (snowflake, house, sled, reindeer, stocking, bell): walnut 3.2 mm "
        "silhouettes, each with a birch name label engraved with a name and \"" + year + "\", held by 2 brass "
        f"pins, about 6.2 mm thick, each at most {big:.0f} mm ({big / 25.4:.1f} in), on ivory ribbons.",
        parts, components=comps, priority=1, camera="top_3q", stand="table",
        hardware=["Solid brass dowel pins 2 x 6 mm: 12 per set",
                  "Ivory satin ribbon 3/8 in, pre-cut 9 in: 6 per set"],
        assembly=[
            "Lay each walnut ornament flat, hanging hole at the top. Put its birch label on it so the two pin "
            "holes line up.",
            "Press a brass pin through each label hole into the walnut (smooth-jaw pliers or a light tap) until "
            "flush. No glue needed.",
            "Thread a ribbon through the hanging hole and tie a loop.",
        ],
        sample_text=" / ".join(names) + f" / {year}",
        personalization="6 names (one per ornament, up to about 8 letters) and the year, on the birch labels.",
        process_notes=(
            "LITE variant of ornament-set for outsourced production (see 09_Ideabook/LITE_VARIANTS.md). Since the "
            "2026-10-29 rebuild it uses the same traced silhouettes as the full set: a plain walnut silhouette "
            "with one small birch name label and 2 brass pins per ornament. Sheets: walnut 3.2 mm (about 0.25 "
            "sheet per set) and a birch 3 mm offcut for the labels, both Ponoko. Only the 6 labels change per "
            "order.\n\n"
            "## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
            "| Cut walnut silhouettes in bulk; cut + engrave the 6 birch labels per order | Fabricator (Ponoko) |\n"
            "| 12 pins + 6 ribbons per set (pre-counted bag) | Hardware supplier |\n"
            "| Pinning, ribbons (about 5 min) | Customer |\n"
            "| Names per order | Andrew, until a web order form sends the label SVG |\n"),
    )
    prod._hw_cost = LITE_HW_COST
    return prod
