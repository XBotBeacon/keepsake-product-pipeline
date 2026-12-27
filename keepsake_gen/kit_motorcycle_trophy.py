"""Advanced flat-pack kit: motorcycle trophy with spinning wheels (REBUILD 2026-10-28).

Concept: 09_Ideabook/concepts/round6/48-motorcycle.png (round6/PROMPT.md concept #48).
Audit 2 (#47) scored the first build 2/5: a flat tourer slab, no bars/mirrors/frame.
Old module: _replaced/kit_motorcycle_trophy_pre_rebuild.py.

ART PASS: the whole bike side profile is traced line art, not procedural shapes.
Codex drew art/motorcycle-trophy/bike.png from the concept (generic adventure-tourer,
facing right, no wheels): a black silhouette split by ~2.5 mm white gaps into the panels
of the concept (windscreen, beak, fairing, tank shroud, side panels, seat + rack, pannier,
bars with mirrors on stalks, trellis frame tubes, engine with round cover, sump guard,
silencer, fork, swingarm). trace_art.py turned it into art/motorcycle-trophy/bike.json;
wheels.json holds the axle centres and tyre radius Codex drew it around. Every traced
panel becomes one laser part; the panel gaps show the dark walnut layer below, exactly like
the concept's dark seams. No brand, model name, badge or logo anywhere.

Layers, back to front (display side faces the front, customer glues the stack):
  core      walnut 3.2    whole closed silhouette + swingarm + fork, 3 stand tabs; birch hub
                          bosses behind it double the axle press-fit length
  depth 1   frame/engine pieces and the small bodywork glued straight on the core; clear screen
  depth 2   the big bodywork panels (tank shroud, tank top, fairing, side panel, seat + rack) on
            hidden birch risers, so they stand 3 mm proud of the exposed frame and engine
  proud     pannier (birch lid + walnut case), silencer, fork + beak fender: 3 hidden birch
            spacers each, faces 9 mm out, in front of the wheels like the concept
Wheels (spin on 4 mm brass, 1 nylon washer behind, 2 in front): birch spoked wheel (16 crossed
spokes, rim) + black acrylic tyre ring + walnut drilled brake disc, three separate layers.
Cost rule (brief 2026-10-28): birch for every hidden layer, walnut only where it shows, a
hollow butt-jointed plinth (6.4 top, 3.2 walls) instead of the finger-jointed 6.4 box.
"""
import json
import math
import os

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product
from trace_art import ART_DIR, art

# ------------------------------------------------------------------ materials (real sourcing)
MATERIALS.setdefault("acrylic_black_3", dict(
    t=3.0, label="Cast acrylic, black 3 mm (Ponoko stock colour)", render="rubber", laser=True))
# walnut_3 / walnut_6 = Ponoko solid walnut 3.2 / 6.4; birch_3, acrylic_clear_3, acrylic_gold_3
# are standard keys (see the Vendor split in process_notes).

tW3, tW6, tB3, tA3 = T("walnut_3"), T("walnut_6"), T("birch_3"), T("acrylic_clear_3")

PLATE_TEXT = "DESERT RIDERS — BEST BIKE 2026"      # exact text from round6/PROMPT.md #48
SHEET = (295.0, 508.0)                              # Ponoko walnut largest part (stricter than Pololu)

# ------------------------------------------------------------------ traced art -> bike mm
ART = "motorcycle-trophy/bike"
with open(os.path.join(ART_DIR, "motorcycle-trophy", "wheels.json"), encoding="utf-8") as _f:
    WHEELS_PX = json.load(_f)                       # px, y down (Codex's measurement)
with open(os.path.join(ART_DIR, ART + ".json"), encoding="utf-8") as _f:
    _ART_SIZE = json.load(_f)["size_px"]
_H = _ART_SIZE[1]
GY = _H - WHEELS_PX["ground_y"]                    # ground line, px y-up
RPX = WHEELS_PX["wheel_radius"]
AXLES_PX = [(x, _H - y) for x, y in (WHEELS_PX["rear_axle"], WHEELS_PX["front_axle"])]

BIKE_L = 310.0                                      # 12.2 in, pannier/rear tyre to front tyre


def _art_bounds():
    with open(os.path.join(ART_DIR, ART + ".json"), encoding="utf-8") as f:
        d = json.load(f)
    xs = [p[0] for s in d["shapes"] for p in s["outer"]]
    ys = [p[1] for s in d["shapes"] for p in s["outer"]]
    return min(xs), min(ys), max(xs), max(ys)


BX0, BY0, BX1, BY1 = _art_bounds()
PX0 = min(BX0, AXLES_PX[0][0] - RPX)                # rearmost point (pannier or rear tyre)
S = BIKE_L / (AXLES_PX[1][0] + RPX - PX0)           # mm per px


def mm(x, y):
    return ((x - PX0) * S, (y - GY) * S)


WHEELS = [mm(*a) for a in AXLES_PX]                 # axle centres in bike mm
R = RPX * S                                          # tyre radius (~44 mm)

# Each traced panel, picked by an anchor point (px, y-up) inside it:
#   name: (anchor, role, material)
# roles: frame (on the core), body (on the core, or on a birch riser if in RAISED), proud_<group>, screen
PANELS = {
    "tank_shroud":     ((1543, 888), "body", "birch_3"),
    "seat_rack":       ((681, 1035), "body", "walnut_3"),
    "side_panel":      ((731, 866), "body", "birch_3"),
    "bars_mirrors":    ((1683, 1330), "body", "walnut_3"),
    "tank_top":        ((1727, 1071), "body", "walnut_3"),
    "fairing_side":    ((1993, 1040), "body", "birch_3"),
    "fairing_lower":   ((1699, 729), "body", "birch_3"),
    "tank_edge":       ((1261, 1123), "body", "walnut_3"),
    "radiator_cover":  ((1757, 692), "body", "walnut_3"),
    "fairing_top":     ((1910, 1162), "body", "walnut_3"),
    "headlight":       ((1960, 926), "body", "walnut_3"),
    "tail_light":      ((359, 1087), "body", "walnut_3"),
    "mudguard_trim":   ((2137, 750), "body", "walnut_3"),
    "hand_guard":      ((1843, 1284), "body", "walnut_3"),
    "sump_guard":      ((1504, 385), "frame", "birch_3"),
    "crankcase":       ((1397, 508), "frame", "walnut_3"),
    "frame_front":     ((1067, 686), "frame", "birch_3"),
    "clutch_cover":    ((1191, 536), "frame", "birch_3"),
    "cylinder_cover":  ((1289, 741), "frame", "walnut_3"),
    "swingarm":        ((657, 419), "frame", "birch_3"),
    "frame_gusset":    ((1207, 933), "frame", "walnut_3"),
    "frame_rail":      ((1470, 662), "frame", "birch_3"),
    "cylinder_head":   ((1196, 675), "frame", "birch_3"),
    "subframe_link":   ((598, 815), "frame", "walnut_3"),
    "peg_bracket":     ((1037, 426), "frame", "birch_3"),
    "footpeg":         ((967, 337), "frame", "walnut_3"),
    "pillion_bracket": ((876, 643), "frame", "birch_3"),
    "water_pump":      ((1600, 530), "frame", "walnut_3"),
    "shock_mount":     ((903, 556), "frame", "walnut_3"),
    "pannier_lid":     ((247, 893), "proud_pannier", "birch_3"),
    "pannier_case":    ((489, 907), "proud_pannier", "walnut_3"),
    "silencer":        ((721, 595), "proud_silencer", "birch_3"),
    "fork_fender":     ((1980, 623), "proud_fork", "birch_3"),
    "windscreen":      ((1944, 1291), "screen", "acrylic_clear_3"),
}

# ------------------------------------------------------------------ key dimensions (mm)
AXLE_D, AXLE_PRESS, AXLE_FREE = 4.0, 3.9, 4.4
NYLON = 0.8                   # DIN 125 M4 nylon washer
RIDE = 3.0                    # tyre clearance above the base top
ARCH = R + 2.5                # clearance of every body layer around a tyre
CAP_R = 5.0
POST_W, HUB_TAB_W = 14.0, 12.0
N_SPACER = 3                  # hidden birch 3.0 spacers under each proud face (9.0 mm)
W_BACK, W_FRONT = NYLON, 2 * NYLON   # 1 washer behind, 2 in front of each wheel (6 total)
T_CORE = tW3                  # core is 3.2 walnut (cost rule); birch hub bosses double it at the axles

BASE_L, BASE_W, BASE_H = 340.0, 84.0, 38.0   # hollow butt-jointed walnut box (cost rule)
Z0 = BASE_H + RIDE
X0 = -BIKE_L / 2
Y_CORE_BACK = 6.0
Y_CF = Y_CORE_BACK - T_CORE   # core front face
# big bodywork panels raised on hidden birch risers (depth 2); everything else sits on the core
RAISED = ("tank_shroud", "side_panel", "fairing_side", "fairing_lower", "seat_rack", "tank_top")


# ------------------------------------------------------------------ helpers
def fillet(g, r):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def clean(g, min_area=4.0):
    return unary_union([p for p in G.polys(g) if p.area >= min_area])


def opened(g, w=2.2):
    """Remove necks thinner than w (min-web rule) and slivers."""
    return clean(g.buffer(-w / 2, quad_segs=6).buffer(w / 2, quad_segs=6))


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def fill_holes(g):
    return unary_union([Polygon(p.exterior) for p in G.polys(g)])


def traced_panels():
    """Traced art in bike mm, split into the named PANELS."""
    g = art(ART, width=(BX1 - BX0) * S,
            cx=((BX0 + BX1) / 2 - PX0) * S, cy=((BY0 + BY1) / 2 - GY) * S)
    g = G.drop_small_holes(g, 3.0)
    polys = G.polys(g)
    out = {}
    for name, (anchor, role, mat) in PANELS.items():
        pt = Point(*mm(*anchor))
        p = min(polys, key=lambda q: q.distance(pt))
        if p.distance(pt) > 3.0:
            raise ValueError(f"traced panel for {name} not found")
        out[name] = p
    return out, g


# ------------------------------------------------------------------ wheels
def spoke_wheel():
    """Birch spoked wheel: rim ring + 16 crossed (tangential) spokes + hub, radius R."""
    r_hub, r_rim_in = 0.20 * R, 0.72 * R
    w = 2.2
    strokes = [G.circle(0, 0, r_hub, 72),
               G.ring(G.circle(0, 0, R, 160), G.circle(0, 0, r_rim_in, 160))]
    n = 16
    for k in range(n):
        a = 2 * math.pi * k / n
        side = 1 if k % 2 else -1
        # spoke leaves the hub flange tangentially, crossing its neighbours (wire-spoke look)
        p0 = (r_hub * 0.85 * math.cos(a), r_hub * 0.85 * math.sin(a))
        b = a + side * 0.26
        p1 = ((r_rim_in + 1) * math.cos(b), (r_rim_in + 1) * math.sin(b))
        strokes.append(LineString([p0, p1]).buffer(w / 2, cap_style="flat"))
    solid = unary_union(strokes)
    holes = G.circle(0, 0, R, 160).difference(solid)
    holes = opened(holes, 1.4)
    holes = unary_union([p for p in G.polys(holes) if p.area >= 3.0])
    wheel = G.circle(0, 0, R, 160).difference(holes).difference(G.circle(0, 0, AXLE_FREE / 2, 32))
    return wheel


def tyre_ring():
    return G.ring(G.circle(0, 0, R, 160), G.circle(0, 0, 0.81 * R, 160))


def brake_disc():
    D = 0.40 * R
    disc = G.circle(0, 0, D, 96).difference(G.circle(0, 0, AXLE_FREE / 2, 32))
    holes = []
    for k in range(10):
        a = 2 * math.pi * k / 10
        rr = D - 3.0
        holes.append(G.circle(rr * math.cos(a), rr * math.sin(a), 0.9, 16))
    for k in range(5):                                  # carrier cut-outs
        a = 2 * math.pi * k / 5 + 0.3
        holes.append(G.circle(0.5 * D * math.cos(a), 0.5 * D * math.sin(a), 1.6, 20))
    disc = disc.difference(unary_union(holes))
    return disc


# ------------------------------------------------------------------ engraved details
def cog(cx, cy, r, teeth=14):
    pts = []
    for k in range(teeth * 4):
        a = 2 * math.pi * k / (teeth * 4)
        rr = r if (k % 4) in (1, 2) else r * 0.86
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    outer = Polygon(pts)
    return unary_union([G.ring(outer, outer.buffer(-1.4, join_style="mitre")),
                        G.ring(G.circle(cx, cy, r * 0.5, 64), G.circle(cx, cy, r * 0.5 - 1.0, 64)),
                        G.circle(cx, cy, r * 0.16, 32)])


def slots(g, n, length, angle_deg, w=2.0):
    """n short engraved slots across the middle of g (the concept's dash details)."""
    c = g.representative_point()
    a = math.radians(angle_deg)
    out = []
    for k in range(n):
        off = (k - (n - 1) / 2) * (w + 2.6)
        ox, oy = -math.sin(a) * off, math.cos(a) * off
        dx, dy = math.cos(a) * length / 2, math.sin(a) * length / 2
        out.append(LineString([(c.x + ox - dx, c.y + oy - dy), (c.x + ox + dx, c.y + oy + dy)])
                   .buffer(w / 2, cap_style="round"))
    return unary_union(out).intersection(g.buffer(-1.5))


def number(n, x, y):
    return G.text(str(n), "sans", 4.0, x, y - 2.0, "center")


# ------------------------------------------------------------------ bike parts
def bike_parts():
    P, all_art = traced_panels()
    (xr, yr), (xf, yf) = WHEELS
    arches = unary_union([G.circle(x, y, ARCH, 160) for x, y in WHEELS])
    press = unary_union([G.circle(x, y, AXLE_PRESS / 2, 32) for x, y in WHEELS])

    # swingarm drawn as a 2.9 mm bar: thicken it to a chunky 7 mm arm
    P["swingarm"] = fillet(P["swingarm"].buffer(2.1), 0.5)
    screen = P["windscreen"]
    screen_low = screen.intersection(box(-10, -10, 400, screen.bounds[1] + 0.32 * (screen.bounds[3] - screen.bounds[1])))

    # ---- core: everything except the free upper windscreen, gaps closed, holes filled
    rest = unary_union([g for n, g in P.items() if n != "windscreen"])
    core = fill_holes(rest.buffer(2.6, quad_segs=8).buffer(-2.6, quad_segs=8))
    core = unary_union([core, screen_low.buffer(-0.8)])
    hubs = unary_union([G.circle(x, y, 8.0, 48) for x, y in WHEELS])
    # stand tabs: centre post under the sump guard + one hidden behind each tyre
    post_x = P["sump_guard"].centroid.x - POST_W / 2
    rocker = core.intersection(box(post_x, -50, post_x + POST_W, 200)).bounds[1]
    tabs = [G.rect(POST_W, rocker + RIDE + tW6 + 3, post_x, -RIDE - tW6)]
    tabs += [G.rect(HUB_TAB_W, y + RIDE + tW6, x - HUB_TAB_W / 2, -RIDE - tW6) for x, y in WHEELS]
    tab_x = [post_x] + [x - HUB_TAB_W / 2 for x, _ in WHEELS]
    tab_w = [POST_W, HUB_TAB_W, HUB_TAB_W]
    core = fillet(unary_union([core, hubs] + tabs), 0.6)
    core = largest(core).difference(press)

    # ---- classify panels
    num = {n: i + 1 for i, n in enumerate(PANELS)}
    proud = {}
    for n, g in P.items():
        if PANELS[n][1].startswith("proud_"):
            proud.setdefault(PANELS[n][1][6:], {})[n] = g

    def piece(g):
        g = g.intersection(core.buffer(0.3))
        return opened(fillet(g, 0.4), 2.1)

    pieces = []   # (name, mat, shape, engrave, depth_back_offset, note)
    risers = []
    core_eng = []

    # frame/engine and smaller bodywork straight on the core; big bodywork raised on a riser
    for n, g in P.items():
        role = PANELS[n][1]
        if role not in ("frame", "body"):
            continue
        g = largest(piece(g.difference(arches)))
        eng = None
        if n == "clutch_cover":
            c = g.centroid
            eng = cog(c.x, c.y, min(g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]) / 2 - 2.2)
            eng = eng.intersection(g.buffer(-1.0))
        if n == "sump_guard":
            eng = slots(g, 3, 8.0, 60)
        if n == "tank_shroud":
            eng = slots(g, 2, 9.0, -20)
        c = g.representative_point()
        core_eng.append(number(num[n], c.x, c.y))
        if n in RAISED:
            risers.append(opened(g.buffer(-2.5).simplify(1.5).intersection(g.buffer(-0.8)), 2.4))
            pieces.append((n, PANELS[n][2], g, eng, tB3, "raised bodywork: glue on its birch riser"))
        else:
            what = "exposed frame/engine" if role == "frame" else "bodywork"
            pieces.append((n, PANELS[n][2], g, eng, 0.0, f"{what}, straight on the core"))
    risers = clean(unary_union(risers), 20.0)

    # proud groups: 3 hidden birch spacers (clear of the tyre) + faces in front of the wheels
    proud_parts = []
    for grp, members in proud.items():
        foot = unary_union(list(members.values())).buffer(1.5).buffer(-1.5)
        spacer = opened(fill_holes(foot.buffer(-0.5)).difference(arches).intersection(core.buffer(-0.3)), 3.2)
        spacer = clean(spacer, 25.0)
        c = spacer.representative_point()
        core_eng.append(number(num[list(members)[0]], c.x, c.y))
        faces = []
        for n, g in members.items():
            g = opened(fillet(g, 0.4), 2.1)
            if n == "fork_fender":     # axle boss at the fork foot
                g = unary_union([g, G.circle(xf, yf, 5.0, 48)]).difference(G.circle(xf, yf, AXLE_PRESS / 2, 32))
            else:
                g = g.difference(G.circle(xr, yr, CAP_R + 1.5, 48))
            g = largest(g)
            eng = None
            if n == "pannier_lid":
                eng = slots(g, 3, 8.0, 80)
            faces.append((n, PANELS[n][2], g, eng))
        proud_parts.append((grp, spacer, faces))

    screen_part = opened(fillet(screen, 0.6), 2.1)
    geo = dict(tab_x=tab_x, tab_w=tab_w, rocker=rocker, post_x=post_x,
               top=max(core.bounds[3], screen_part.bounds[3]), num=num)
    core_eng = unary_union(core_eng).intersection(core.buffer(-0.6))
    return dict(core=core, core_eng=core_eng, risers=risers, screen=screen_part,
                pieces=pieces, proud=proud_parts, geo=geo)


def bike_part_list():
    c = bike_parts()
    geo = c["geo"]
    up = lambda off: [upright(X0, Y_CF - off, Z0)]
    (xr, yr), (xf, yf) = WHEELS
    boss = G.circle(0, 0, 7.5, 48).difference(G.circle(0, 0, AXLE_PRESS / 2, 32))
    parts = [
        Part("body_core", "walnut_3", c["core"], engrave=c["core_eng"],
             poses=[upright(X0, Y_CORE_BACK, Z0)],
             note="Back layer (3.2 mm walnut): whole bike outline. The small engraved numbers show "
                  "where each piece goes (they end up hidden). 3 tabs drop into the base."),
        Part("hub_boss", "birch_3", affinity.translate(boss, 7.5, 7.5),
             poses=[upright(X0 + x - 7.5, Y_CORE_BACK + tB3, Z0 + y - 7.5) for x, y in WHEELS],
             note="2 pcs, glued behind the core at the axle holes (doubles the press-fit length)."),
        Part("body_risers", "birch_3", c["risers"], poses=up(0),
             note="Hidden birch risers, one under each raised bodywork panel (same number)."),
        Part("windscreen", "acrylic_clear_3", c["screen"], poses=up(0),
             note="Peel both films; glue its lower third to the core with CA gel, outline matched."),
    ]
    num = geo["num"]
    for n, mat, shp, eng, off, note in c["pieces"]:
        parts.append(Part(f"p{num[n]:02d}_{n}", mat, shp, engrave=eng, poses=up(off),
                          note=f"Piece {num[n]}: {note}."))
    for grp, spacer, faces in c["proud"]:
        parts.append(Part(f"{grp}_spacer", "birch_3", spacer,
                          poses=[upright(X0, Y_CF - k * tB3, Z0) for k in range(N_SPACER)],
                          note=f"{N_SPACER} pcs (hidden birch) stacked under the {grp} faces, clear of the tyre."))
        for n, mat, g, eng in faces:
            parts.append(Part(f"p{num[n]:02d}_{n}", mat, g, engrave=eng, poses=up(N_SPACER * tB3),
                              note=f"Piece {num[n]}: proud face on the {grp} spacers, in front of the wheel."))

    # wheels: spokes (birch) + tyre ring (black acrylic) + brake disc (walnut), x2
    wheel = spoke_wheel()
    tyre = tyre_ring()
    disc = brake_disc()
    D = disc.bounds[2]
    at = lambda g, r: affinity.translate(g, r, r)
    wpose = lambda r, yback: [upright(X0 + x - r, yback, Z0 + y - r) for x, y in WHEELS]
    y_w = Y_CF - W_BACK
    parts += [
        Part("wheel_spokes", "birch_3", at(wheel, R), poses=wpose(R, y_w),
             note="Back layer of each wheel: rim + 16 crossed spokes."),
        Part("wheel_tyre", "acrylic_black_3", at(tyre, R), poses=wpose(R, y_w - tB3),
             note="Black tyre ring: glue on the spoke wheel's outer rim (CA gel), edges flush."),
        Part("wheel_disc", "walnut_3", at(disc, D), poses=wpose(D, y_w - tB3),
             note="Drilled brake disc: glue centred on the spokes (toothpick through the axle holes)."),
    ]
    y_front = y_w - 2 * tB3 - W_FRONT
    cap = G.circle(0, 0, CAP_R, 48).difference(G.circle(0, 0, AXLE_PRESS / 2, 32))
    parts.append(Part("axle_cap", "walnut_3", at(cap, CAP_R),
                      poses=[upright(X0 + xr - CAP_R, y_front, Z0 + yr - CAP_R)],
                      note="Rear wheel only: press onto the axle tip (drop of CA on the brass only)."))
    cheek = G.rect(POST_W, geo["rocker"] + RIDE)
    parts.append(Part("stand_cheek", "walnut_3", cheek,
                      poses=[upright(X0 + geo["post_x"], y, Z0 - RIDE) for y in (Y_CF, Y_CORE_BACK + tW3)],
                      note="Glue one on each face of the centre stand post (2 pcs)."))
    comps = [Component("axle_dowel", "cyl", (AXLE_D / 2, 18.0), "brass",
                       [Pose((X0 + x, Y_CORE_BACK + tB3, Z0 + y), (90, 0, 0)) for x, y in WHEELS]),
             Component("nylon_washer_back", "cyl", (4.5, W_BACK), "cream",
                       [Pose((X0 + x, Y_CF, Z0 + y), (90, 0, 0)) for x, y in WHEELS]),
             Component("nylon_washer_front", "cyl", (4.5, W_FRONT), "cream",
                       [Pose((X0 + x, y_w - 2 * tB3, Z0 + y), (90, 0, 0)) for x, y in WHEELS])]
    return parts, comps, c


# ------------------------------------------------------------------ base
def base_parts(tabs_world, plate_text):
    """Hollow walnut plinth (cost rule): a slotted 6.4 mm top on four plain 3.2 mm butt-jointed walls,
    open underneath. Gold mirror acrylic name plate with two brass pins on the front wall."""
    L, W, H = BASE_L, BASE_W, BASE_H
    t = tW3                      # walls 3.2 walnut, top 6.4 walnut
    hw = H - tW6
    ox, oy = -L / 2, -W / 2
    slots_ = unary_union([G.rect(w + SLOT_CLEARANCE, T_CORE + SLOT_CLEARANCE, x + L / 2 - SLOT_CLEARANCE / 2,
                                 Y_CF + W / 2 - SLOT_CLEARANCE / 2) for x, w in tabs_world])
    top = G.rrect(L, W, 1.5).difference(slots_)
    pw, ph = 200.0, 20.0
    pz = (hw - ph) / 2
    pins = [(6.0, ph / 2), (pw - 6.0, ph / 2)]
    front = G.rect(L, hw).difference(unary_union([G.circle(L / 2 - pw / 2 + x, pz + y, 0.5, 16) for x, y in pins]))
    parts = [
        Part("base_top", "walnut_6", top, poses=[Pose((ox, oy, hw), (0, 0, 0))],
             note="Base top; the bike's 3 tabs go through the slots. Glue it on the four walls."),
        Part("base_front", "walnut_3", front, poses=[upright(ox, oy + t, 0)],
             note="Front wall (2 pilot holes for the plate pins)."),
        Part("base_back", "walnut_3", G.rect(L, hw), poses=[upright(ox, oy + W, 0)], note="Back wall."),
        Part("base_end", "walnut_3", G.rect(W - 2 * t, hw),
             poses=[Pose((ox, oy + t, 0), (90, 0, 90)), Pose((ox + L - t, oy + t, 0), (90, 0, 90))],
             note="2 end walls, glued between the front and back walls."),
    ]
    plate = G.rrect(pw, ph, 1.5)
    plate = plate.difference(unary_union([G.circle(x, y, 0.65, 16) for x, y in pins]))
    t_eng = G.text(plate_text, "sans_bold", 6.5, pw / 2, ph / 2 - 3.25, "center", 0.3, pw - 24)
    parts.append(Part("name_plate", "acrylic_gold_3", plate, engrave=t_eng,
                      poses=[upright(-pw / 2, oy, pz)],
                      note="Gold mirror acrylic, text engraved. Glue centred on the front wall (CA gel "
                           "dots); tap in the 2 brass pins."))
    pin_comp = Component("plate_pin_head", "cyl", (1.5, 1.0), "brass",
                         [Pose((-pw / 2 + x, oy - 3.0, pz + y), (90, 0, 0)) for x, y in pins])
    return parts, pin_comp


def _check_sheet(parts):
    bad = []
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        a, b = sorted((x1 - x0, y1 - y0))
        if a > SHEET[0] or b > SHEET[1]:
            bad.append(f"{p.name} {x1 - x0:.0f}x{y1 - y0:.0f}")
    if bad:
        raise ValueError("parts larger than the 295 x 508 mm walnut limit: " + ", ".join(bad))


# ------------------------------------------------------------------ product
FULFILMENT_TOUCH = """

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave all parts (walnut 3.2 / 6.4, birch ply 3, clear, black and gold mirror acrylic 3); pack flat | Ponoko (one order, one vendor) | Every engraving is on the top face: no mirrored files. Largest part fits Ponoko's 295 x 508 mm walnut limit |
| Hardware bag: 2 brass dowel pins 4 x 18 mm, 6 nylon M4 washers (DIN 125, 0.8 mm), 2 brass escutcheon pins #18 x 3/8 in, 4 felt bumpers, glue + CA gel, toothpick | Hardware supplier (catalog) | All standard catalog items; pre-counted bag |
| Assembly (about 2 h + glue time): numbered placement marks are engraved under every piece | Customer | Printed assembly card / QR video (the proof sheet doubles as the layout map) |
| Per-order plate text: edit PLATE_TEXT (or pass plate_text), run `python run_kits.py motorcycle-trophy`, proof, send name_plate.svg | Andrew | Remove it with the shared order form that regenerates and emails the plate file + proof |
| Pairing the hardware bag with the Ponoko boards | Andrew (until the supplier ships bags with the order) | Have the supplier drop-ship the bag to the customer, labelled by kit SKU |
| First article / test cut (axle press 3.9 mm, free 4.4 mm, 2.2 mm spokes, proud spacers) | Andrew (once) | Fold into the batched test-cut order and re-run the kit |

No stain, paint or solvent welding by anyone. Optional finish (customer): one wipe of Danish oil or paste wax on the wood only."""


@product
def motorcycle_trophy(plate_text=PLATE_TEXT):
    bparts, comps, c = bike_part_list()
    geo = c["geo"]
    tabs_world = [(X0 + x, w) for x, w in zip(geo["tab_x"], geo["tab_w"])]
    base, pin_comp = base_parts(tabs_world, plate_text)
    parts = bparts + base
    _check_sheet(parts)
    comps.append(pin_comp)
    top_z = Z0 + geo["top"]
    summary = (f"Motorcycle trophy: a layered side profile of a generic adventure-touring bike (no "
               f"brand, no model), {BIKE_L:.0f} mm (12 in) long, on a hollow walnut plinth "
               f"{BASE_L:.0f} x {BASE_W:.0f} x {BASE_H:.0f} mm; overall {BASE_L:.0f} x {BASE_W:.0f} x "
               f"{top_z:.0f} mm high. Traced from the concept: tall clear windscreen, beak fender, "
               f"layered birch and walnut fairing, tank and side panels, handlebars with hand guard and "
               f"mirrors on stalks, an exposed birch trellis frame and walnut engine with a cog clutch cover, "
               f"seat with luggage rack, a chunky hard pannier, silencer and fork standing out in front of "
               f"the wheels, and two {2 * R:.0f} mm spoked wheels (birch spokes, black tyre, drilled walnut "
               f"brake disc) that spin on brass axles. Gold plate: {plate_text}.")
    return Product(
        "motorcycle-trophy", "Motorcycle Trophy (Spinning Wheels)", 129, "award", summary, parts,
        components=comps, camera="front_3q", priority=1,
        hardware=[
            "2 x brass dowel pin 4 mm dia x 18 mm (wheel axles), press-fit into the core + hub boss",
            "6 x nylon flat washer M4 (DIN 125, 4.3 x 9 x 0.8 mm): one behind, two in front of each wheel",
            "2 x brass escutcheon pin #18 x 3/8 in, round head (name plate)",
            "Wood glue (Titebond II), about 15 ml, for the layers, pieces, spacers and base box",
            "Clear CA gel (3 g) for the windscreen, tyres, plate and the rear axle cap",
            "4 x 10 mm felt bumpers under the base",
            "1 x round toothpick (supplied) to keep glue out of the axle holes",
        ],
        assembly=[
            "Peel the films from the windscreen, tyres and plate. Pop all parts out and sort them: "
            "core, hub bosses, birch risers and spacers, numbered pieces, wheel layers, base.",
            "Base: glue the two end walls between the front and back walls (plate pilot holes facing "
            "out), then glue the top on, its three slots toward the front. Check square, set 30 minutes.",
            "Stick the gold plate centred on the front wall with dots of CA gel, its two holes over the "
            "pilot holes, and tap in the two brass pins.",
            "Glue the two birch hub bosses on the BACK of the core over the axle holes (toothpick through "
            "the holes to line them up).",
            "Frame, engine and small bodywork: glue each numbered piece over its engraved number on the "
            "core (frame tubes, engine covers, clutch cover with the cog, sump guard, swingarm, pegs, bars "
            "with mirrors, headlight, tail). The gaps between pieces are meant to show the dark core.",
            "Raised bodywork: glue a birch riser on each remaining number (tank, fairing, side panel, seat), "
            "then the matching panel on top, outline matched. Leave the even dark seams between them.",
            "Windscreen: glue its lower third to the core with CA gel, tucked against the fairing panels.",
            "Proud parts: stack and glue three birch spacers on each spacer mark (pannier, silencer, fork), "
            "then glue the pannier case and lid, the silencer and the fork/fender face on top. Do not glue "
            "the fork foot yet.",
            "Glue a walnut cheek on the front and back of the centre stand post.",
            "Wheels: glue the walnut brake disc centred on each birch spoke wheel (toothpick through both "
            "axle holes), then the black tyre ring flush on the rim with CA gel. Dry 15 minutes.",
            "Rear axle: tap a brass pin in from the back (through the boss) until it stands about 11.6 mm "
            "proud. Slide on 1 washer, the wheel (disc out), 2 washers, then press on the walnut cap leaving a "
            "hair of play; a drop of CA on the brass only.",
            "Front axle: tap the second pin in until it stands 11.8 mm proud, add 1 washer, the wheel and "
            "2 washers, then press the fork foot onto the rod tip and glue the fork top to its spacers. "
            "Spin both wheels.",
            "Push the three tabs into the base slots until the post cheeks sit on the base (a drop of glue "
            "if it will travel). Stick the felt bumpers under the base.",
        ],
        sample_text=plate_text,
        personalization=("Plate: club / award + year (1 line, about 32 characters; PLATE_TEXT or the "
                         "plate_text parameter). The bike is the one generic adventure-tourer drawn from the "
                         "concept; brand names, model names and logos are never engraved, even on request."),
        process_notes=(
            "REBUILD 2026-10-28 (audit 2 #47 scored 2/5). The silhouette and every panel outline are traced "
            "line art: Codex drew art/motorcycle-trophy/bike.png from the concept, trace_art.py traced it "
            "(bike.json), wheels.json gives the axle centres. A generic adventure-tourer: tall screen, beak, "
            "panniers, rack, trellis frame; no badge, roundel, name or model anywhere (trade dress: it is the "
            "type, not a copy of one maker's bike, but its proportions stay close to the class leader, "
            "Andrew's call). Vendor split: everything goes to Ponoko in one order: walnut 3.2/6.4 (Ponoko "
            "solid walnut), birch ply 3, clear acrylic 3 (screen), black acrylic 3 (tyres) and gold mirror "
            "acrylic 3 (plate) = 2 acrylic colours + clear. Pololu has no walnut, black or gold acrylic, so "
            "splitting would only add a second minimum; fallback: birch + clear screen to Pololu if Ponoko "
            "birch is out. COST: at costing.py rates (Pololu cut $0.15-0.25 per inch, used as the proxy "
            "for every route) the unit cost is ~$127 against the old build's ~$220, so the old $109 price "
            "lost money and $129 is only break-even; 50% margin would need ~$245. Hidden layers are "
            "birch, walnut only where it shows, base is a hollow plinth; the rest of the cost is cut "
            "length, i.e. the detail the audit asked for. Get a real Ponoko quote (machine-time pricing) "
            "before listing; Andrew decides price vs detail. Test-cut one wheel pair first (axle press 3.9 / "
            "free 4.4 mm, 2.2 mm crossed spokes). Placement numbers are engraved where they end up hidden "
            "under pieces. Codex log: art/motorcycle-trophy (run before the codex_<slug>.log rule; its "
            "codex.log went to the agent's working folder)."
            + FULFILMENT_TOUCH),
    )
