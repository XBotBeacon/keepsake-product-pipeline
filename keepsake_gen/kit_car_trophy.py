"""Advanced flat-pack kit: car-meet trophy with spinning wheels (REBUILD 2026-10-28).

Concept: 09_Ideabook/concepts/round2/11-car-trophy.png (round2/PROMPT.md concept #11).
Andrew: the car must read unmistakably as a modern compact sport sedan (his reference class).
The audit (09_Ideabook/audit/AUDIT_1.md #8) scored the old procedural car 1/5 (generic
2000s sedan, long overhangs, straight beltline, toy 5-spoke wheels). Old module:
_replaced/kit_car_trophy_pre_rebuild.py.

The car is now TRACED LINE ART (trace_art.py), not hand polylines:
  art/car-trophy/side_profile.png  solid body, window openings as holes, empty wheel arches
  art/car-trophy/wheel.png         multi-spoke wheel face (black = metal)
Only the side silhouette and its panel lines are modelled. No maker's logo, roundel,
grille graphic, badge or model name anywhere; the listing says "sport sedan".

Car layers, back to front (the customer glues the stack):
  1. body_core       birch 3      hidden, 1 mm inside the outline: silhouette + 2 stand tabs;
                                  dark-engraved wheel-well arcs;
                                  press-fit holes for the brass axles
  2. body_front      walnut 3.2   silhouette minus the arches and the glass opening; engraved
                                  door shut lines, handles, bumper intake, reflector
     window          black acrylic 3, one piece, sits flush in the glass opening
  3. trims           birch 3      window surround (holds the glass), side skirt, shoulder line,
                                  front splitter, rear diffuser
     lamps / pillars black acrylic 3, same level: headlamp, tail lamp, B-pillar, C-pillar
  4. mirror          black acrylic 3, on top of the window surround
Wheels (spin): washer (walnut 3) | tyre (black acrylic 3) | multi-spoke rim (birch 3) |
               centre cap (walnut 3), all on a 4 mm brass rod pressed into the core.
Base (2026-10-29 cost pass): hollow plinth, walnut 6.4 top + 2 walnut 6.4 end blocks + walnut
3.2 front fascia (open back/bottom), birch name plate. Was a 5-panel finger-jointed box.

CUSTOM CARS: trace another car's side view in the same style (body black, glass and empty
arches white, nose right) to art/car-trophy/<name>.png, run trace_art.py on it and pass
car_parts(art_name="car-trophy/<name>"). Everything else is derived from the trace.
"""
import math
import os

import numpy as np

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
import model
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product
from trace_art import art

# ------------------------------------------------------------------ materials (sourcing)
model.MATERIALS.setdefault("acrylic_black_3", dict(
    t=3.0, label="Cast acrylic, black gloss 3 mm (Ponoko stock colour)", render="black_metal", laser=True))

W6, W3, B3, K3 = "walnut_6", "walnut_3", "birch_3", "acrylic_black_3"
tW3, tW6, tB3, tK3 = T(W3), T(W6), T(B3), T(K3)
CORE = B3                     # hidden body core: birch, inset 1 mm behind the walnut face
tC = T(CORE)

# ------------------------------------------------------------------ key dimensions (mm)
# per order: art made from the customer's photo by art/car-trophy/car_from_photo.py
CAR_ART = os.environ.get("KEEPSAKE_CAR_ART", "car-trophy/side_profile")
WHEEL_ART = "car-trophy/wheel"
CAR_L = 356.0                 # 14 in, bumper to bumper
# 2026-11-01 (Andrew: make it look like the concept / a Mustang GT): side_profile.png is now a Mustang
# GT (S650) coupe outline measured off a studio side view (art/car-trophy/mustang_outline.py), and the
# body is built as LAYERED RELIEF like the concept: proud walnut upper panel, maple (birch) accents,
# mesh wheels and a real rear wing that stands out in depth. G20 sedan art: side_profile_g20.png.
LAYERED = True                # walnut panels on a maple face, seams follow the car (style rules)
COUPE = os.environ.get("KEEPSAKE_CAR_DOORS", "2") == "1"   # one door: single shut lines + handle
WING = os.environ.get("KEEPSAKE_CAR_WING", "0") == "1"     # rear wing stands + blade
# the walnut panels traced straight from the concept image (None: draw the seams procedurally)
PANEL_ART = os.environ.get("KEEPSAKE_PANEL_ART") or None    # optional traced panels (concept experiment)
REAL_L = 4496.0               # the traced outline's real-world length (mm): sets the tyre size
TYRE_REAL = 705.0             # 275/40 R19 tyre diameter (Mustang GT)
AXLE_D = 4.0                  # brass rod
AXLE_PRESS = 3.9              # hole in core / cap (press fit)
AXLE_FREE = 4.4               # hole in wheel / washer (spins freely)
RIDE = 3.0                    # tyre clearance above the base top
SILL_DROP = 5.0               # mm the traced body bottom is lowered
ARCH_GAP = 3.0                # wheel-arch radius = tyre radius + this (spin clearance)
RIM_FRAC = 0.80               # rim (spoke layer) radius / tyre radius (big maple wheel face, concept)
SHUT_W = 1.4                  # engraved shut-line width

BASE_L, BASE_W, BASE_H = 392.0, 100.0, 46.0
Z0 = BASE_H + RIDE            # world z of the car ground line
X0 = -CAR_L / 2               # world x of the car's rear bumper
Y_CORE_BACK = 6.0             # world y of the core's back face


# 2026-11-01: side_profile.png is now the G20 outline measured off a real side view
# (art/car-trophy/g20_outline.py), which draws its own Hofmeister kink, so the patch below that
# fixed the old Codex drawing is off. Old art: art/car-trophy/_replaced_2026-11-01/.
KINK_PATCH = False
# quarter glass of the OLD side_profile in output mm (rear, belt, kink tip, roof edge)
KINK_QUARTER = [(90.4, 75.8), (87.1, 95.3), (78.0, 92.6), (71.0, 90.2), (66.0, 88.6), (63.2, 87.2),
                (61.3, 84.6), (60.3, 81.6), (60.9, 80.6), (63.4, 80.4), (67.0, 79.6), (70.5, 77.9),
                (73.5, 76.4), (76.0, 76.0)]


# ------------------------------------------------------------------ helpers
def fillet(g, r):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def opening(g, r):
    """Remove anything thinner than 2r (laser web rule)."""
    return g.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def clean(g, min_area=4.0):
    return unary_union([p for p in G.polys(g) if p.area >= min_area])


def top_y(g, x):
    return g.intersection(box(x - 0.05, -100, x + 0.05, 400)).bounds[3]


def bot_y(g, x):
    return g.intersection(box(x - 0.05, -100, x + 0.05, 400)).bounds[1]


def arc(cx, cy, r, a0, a1, n=24):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ------------------------------------------------------------------ the traced car
def traced_car(art_name=CAR_ART, length=CAR_L):
    """Traced side profile -> body (arches filled), glass panes, wheel centres, tyre R.
    Output mm: rear bumper x=0, nose x=length, ground (tyre contact) y=0."""
    g = art(art_name, width=length)
    g = largest(g)
    minx, miny, _, _ = g.bounds
    g = affinity.translate(g, -minx, -miny)
    outer = Polygon(g.exterior)
    H = outer.bounds[3]
    # glass panes = the big holes in the top half
    panes = [Polygon(r) for r in g.interiors]
    panes = sorted([p for p in panes if p.area > 40 and p.centroid.y > 0.45 * H],
                   key=lambda p: p.centroid.x)
    # wheel arches = the two biggest notches in the lower half of the outline
    hull = outer.convex_hull
    # (opened by 1 mm so a hairline gap along a straight sill can't join an arch to the bumper)
    notches = [p for p in G.polys(hull.difference(outer).buffer(-1.0).buffer(1.0)
                                  .intersection(box(-1, -1, length + 1, 0.5 * H))) if p.area > 30]
    notches = sorted(sorted(notches, key=lambda p: -p.area)[:2], key=lambda p: p.centroid.x)
    assert len(notches) == 2, "could not find the two wheel arches in the trace"
    R = TYRE_REAL / REAL_L * length / 2
    meta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art", art_name + ".meta.json")
    if os.path.exists(meta):                      # photo orders: this car's own tyre / length ratio
        import json
        R = json.load(open(meta))["tyre_frac"] * length / 2
    wheels, arch_tops = [], []
    for n in notches:
        x1, _, x2, y2 = n.bounds
        wheels.append((x1 + x2) / 2)
        arch_tops.append(y2)
    # tyre centre: the arch crown sits ARCH_GAP above the tyre
    wy = sum(arch_tops) / 2 - R - ARCH_GAP
    ground = wy - R
    body = unary_union([outer] + [box(n.bounds[0] - 0.5, 0, n.bounds[2] + 0.5, n.bounds[3] + 0.2)
                                  .intersection(hull) for n in notches])
    body = largest(body.buffer(0.3).buffer(-0.3))
    body = affinity.translate(body, 0, -ground)
    # the drawing rides high (about 230 mm real ground clearance): drop the sills and bumper
    # bottoms by SILL_DROP so the car sits on its wheels like the real class (~160 mm)
    body = unary_union([body, affinity.translate(body, 0, -SILL_DROP)])
    body = fillet(opening(body, 1.2), 1.0)          # smooth the drawing's wobbly tail
    tail_zone = box(-1, 0, 16, 400)
    body = unary_union([body, body.intersection(tail_zone).convex_hull])
    panes = [affinity.translate(p, 0, -ground) for p in panes]
    # the car's floor: nothing below a 9 mm ride height ahead of / behind the wheels
    body = largest(body.intersection(box(-5, 0.0, length + 5, 400)))
    if KINK_PATCH and art_name == CAR_ART and len(panes) == 3:
        # the drawing's quarter glass has a hairline spike where the kink should be: redraw
        # that pane with a clean Hofmeister kink (glass edge runs down the C-pillar, then
        # hooks FORWARD to the beltline), keeping the traced roof and belt edges
        panes[0] = fillet(Polygon(KINK_QUARTER), 0.4)
    panels = None
    if PANEL_ART:
        # the concept's own walnut areas (art/car-trophy/concept_layers.py), traced in the same frame as
        # the silhouette (registration squares in its corners), so the same moves put it on the body
        p = art(PANEL_ART, width=length)
        p = affinity.translate(p, -minx, -miny)
        x1, y1 = p.bounds[2], p.bounds[3]
        reg = unary_union([box(x - 3.0, y - 3.0, x + 3.0, y + 3.0) for x in (0, x1) for y in (0, y1)])
        panels = affinity.translate(p.difference(reg), 0, -ground)
    return dict(body=body, panes=panes, wheels=[(x, R) for x in wheels], R=R, panels=panels)


def wheel_dims(R):
    return dict(R=R, rim=RIM_FRAC * R, hub=0.24 * RIM_FRAC * R, arch=R + ARCH_GAP, well=R - 2.0)


# ------------------------------------------------------------------ derived features
def features(c):
    body, panes, wheels, R = c["body"], c["panes"], c["wheels"], c["R"]
    wd = wheel_dims(R)
    A = wd["arch"]
    (xr, wy), (xf, _) = wheels
    L = body.bounds[2]
    glass = unary_union(panes)
    # daylight opening = the panes joined across the pillars
    # daylight opening = the panes joined across the pillars (hull of each neighbouring pair)
    dlo = unary_union([glass] + [unary_union([p, q]).convex_hull.intersection(
        box(p.centroid.x, -10, q.centroid.x, 400)) for p, q in zip(panes, panes[1:])])
    dlo = fillet(dlo, 0.3)
    dlo = largest(dlo)
    pillars = [largest(opening(unary_union([p, q]).convex_hull.intersection(
        box(p.centroid.x, -10, q.centroid.x, 400)).difference(unary_union([p, q]).buffer(0.01)), 0.8))
        for p, q in zip(panes, panes[1:])]
    belt = dlo.bounds[1]
    gx = [p.bounds for p in panes]          # rear -> front: quarter, rear door, front door
    f = dict(dlo=dlo, glass=glass, pillars=pillars, belt=belt, wd=wd)
    # pillar positions (between panes)
    if len(panes) >= 3:
        x_c = (gx[0][2] + gx[1][0]) / 2     # quarter / rear-door divider
        x_b = (gx[-2][2] + gx[-1][0]) / 2   # B-pillar
    else:
        x_c = dlo.bounds[0] + 0.12 * (dlo.bounds[2] - dlo.bounds[0])
        x_b = dlo.bounds[0] + 0.55 * (dlo.bounds[2] - dlo.bounds[0])
    x_a = dlo.bounds[2]                     # front end of the glass (A-pillar foot)
    rocker = max(bot_y(body, x) for x in (xr + A + 8, (xr + xf) / 2, xf - A - 8))
    # ---- shut lines (front door front edge wraps behind the front arch, rear door rear
    #      edge wraps in front of the rear arch)
    ra = A + 5.0
    y_belt_line = belt - 1.0
    x_fd = x_a - 4.0                        # front door leading edge (under the mirror)
    front_edge = [(x_fd, y_belt_line), (x_fd + 1.5, wy + 14), (x_fd - 1.0, rocker + 1.5)]
    b_line = [(x_b + 1.5, y_belt_line), (x_b, rocker + 1.5)]
    rear_edge = [(x_c, y_belt_line), (x_c - 2.0, wy + ra * 0.9)] + \
        [p for p in arc(xr, wy, ra, 65, 0, 16)] + [(xr + ra, rocker + 1.5)]
    door_bottom = [(xr + ra, rocker + 1.5), (x_fd - 1.0, rocker + 1.5)]
    f["shut"] = [LineString(front_edge), LineString(b_line), LineString(rear_edge), LineString(door_bottom)]
    # handles sit on the upper character line, at the rear of each door
    hy = belt - 8.5
    f["handles"] = [G.rrect(12, 2.6, 1.3, x_b + 5, hy - 1.3), G.rrect(12, 2.6, 1.3, x_c + 4, hy - 1.3)]
    if COUPE:
        # one long door: its rear edge runs down from the back of the door glass, curving forward
        # into the rocker well ahead of the rear arch; the handle sits just ahead of that edge
        x_d = dlo.bounds[0] + 0.50 * (dlo.bounds[2] - dlo.bounds[0])
        d_rear = [(x_d, y_belt_line), (x_d - 2.0, wy + 10), (x_d + 4.0, rocker + 4.0), (x_d + 12.0, rocker + 1.5)]
        f["shut"] = [LineString(front_edge), LineString(d_rear),
                     LineString([(x_d + 12.0, rocker + 1.5), (x_fd - 1.0, rocker + 1.5)])]
        f["handles"] = [G.rrect(13, 2.6, 1.3, x_d + 5, hy - 1.3)]
        x_b = x_c = x_d
    # ---- lamps (black acrylic): strips that follow the hood / deck edge and wrap the corner
    def band(x0, x1, d0, d1, n=14):
        xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        top = [(x, top_y(body, x) - d0) for x in xs]
        bot = [(x, top_y(body, x) - d1 - 0) for x in reversed(xs)]
        return Polygon(top + bot)
    head = band(L - 31.0, L - 1.0, 1.8, 7.5)
    f["head"] = fillet(head.intersection(body.buffer(-1.2)), 0.8)
    tail = unary_union([band(1.0, 38.0, 2.0, 8.5), band(1.0, 12.0, 2.0, 14.0)])
    f["tail"] = fillet(tail.intersection(body.buffer(-1.2)), 0.8)
    # ---- character line (birch strip): rises from over the front wheel to the tail lamp
    #      at handle height; lower crease (engraved) rises from the front door to the rear arch
    tx1 = f["tail"].bounds[2]
    f["shoulder"] = LineString([(xf + 4, hy - 6.8), (x_b, hy - 4.6), (x_c, hy - 3.9),
                                (tx1 - 1.0, hy - 2.6)])
    f["crease"] = LineString([(xf - A - 5, rocker + 6.0), (xr + A + 5, wy + 3.0)])
    # ---- lower trims
    f["skirt"] = Polygon([(xr + A + 1.5, 0.0), (xf - A - 1.5, 0.0), (xf - A - 1.5, rocker + 3.4),
                          (xf - A - 10, rocker + 3.8), (xr + A + 12, rocker + 4.4), (xr + A + 1.5, rocker + 5.0)])
    f["splitter"] = Polygon([(xf + A + 1.0, 0.0), (L + 3, 0.0), (L + 3, bot_y(body, L - 6) + 4.0),
                             (xf + A + 8, bot_y(body, xf + A + 8) + 3.2), (xf + A + 1.0, bot_y(body, xf + A + 2) + 3.0)])
    f["diffuser"] = Polygon([(-3, 0.0), (xr - A - 1.0, 0.0), (xr - A - 1.0, bot_y(body, xr - A - 2) + 3.6),
                             (14, bot_y(body, 14) + 6.0), (-3, bot_y(body, 4) + 6.0)])
    # side intake on the front bumper (dark engraved), reflector on the rear bumper
    ix = xf + A + 6
    f["intake"] = fillet(Polygon([(ix, rocker + 5), (L - 9, rocker + 4), (L - 5, rocker + 13),
                                  (ix + 3, rocker + 14)]).intersection(body.buffer(-3)), 1.0)
    f["reflector"] = G.rrect(13, 2.4, 1.2, 6, rocker + 9)
    # mirror (black acrylic): sail at the A-pillar foot
    mx = x_a - 22
    f["mirror"] = fillet(Polygon([(mx, belt - 4.0), (mx + 13, belt - 4.0), (mx + 19, belt + 1.5),
                                  (mx + 19, belt + 7.5), (mx + 5, belt + 8.5), (mx + 1, belt + 4.0)]), 1.2)
    f.update(rocker=rocker, x_a=x_a, x_b=x_b, x_c=x_c, hy=hy)
    return f


def stand_tabs(body, wheels, wd, rocker, ride=RIDE, depth=None):
    """Two tabs hanging below the rocker: visible stand + tenon through the base top."""
    depth = depth if depth is not None else tC
    (xr, _), (xf, _) = wheels
    xs = (xr + wd["arch"] + 18, xf - wd["arch"] - 18 - 22)
    return [G.rect(22, rocker + ride + depth + 2, x, -ride - depth) for x in xs], xs


# ------------------------------------------------------------------ wheels
def mesh_spokes(RIM, hub, n=10):
    """Forged mesh wheel like the concept: n spokes that split into a Y toward the rim, tied by an
    inner ring, so the face reads as a dense web (every web >= 2 mm, cut in birch)."""
    w = 2.1
    lines = []
    for i in range(n):
        a = 2 * math.pi * i / n
        mid = 0.58 * RIM
        p_mid = (mid * math.cos(a), mid * math.sin(a))
        lines.append(LineString([(0, 0), p_mid]))
        for da in (-0.21, 0.21):                         # the two arms of the Y meet the rim
            lines.append(LineString([p_mid, (RIM * math.cos(a + da), RIM * math.sin(a + da))]))
    s = unary_union([ln.buffer(w / 2, cap_style="round") for ln in lines] +
                    [G.ring(G.circle(0, 0, 0.58 * RIM + 1.1, 96), G.circle(0, 0, 0.58 * RIM - 1.1, 96))])
    return s


def spoke_layer(wd):
    """Wheel face (birch), cleaned to >=2 mm webs, axle hole free: procedural mesh (COUPE) or the
    traced multi-spoke drawing."""
    RIM, hub = wd["rim"], wd["hub"]
    s = mesh_spokes(RIM, hub) if LAYERED else \
        art(WHEEL_ART, width=2 * RIM).buffer(0.55, quad_segs=8)   # fuller spokes, tighter gaps
    s = unary_union([s, G.ring(G.circle(0, 0, RIM, 128), G.circle(0, 0, RIM - 2.4, 128)),
                     G.circle(0, 0, hub, 64)])
    s = s.intersection(G.circle(0, 0, RIM, 128))
    s = opening(s, 0.95)                                 # webs >= 1.9-2 mm
    s = G.drop_small_holes(s, 3.0)
    s = largest(s).difference(G.circle(0, 0, AXLE_FREE / 2, 32))
    return s


def wheel_layers(wd):
    R, RIM = wd["R"], wd["rim"]
    axle = G.circle(0, 0, AXLE_FREE / 2, 32)
    tyre = G.circle(0, 0, R, 128).difference(axle)
    tyre_eng = G.ring(G.circle(0, 0, RIM + 2.6, 128), G.circle(0, 0, RIM + 0.6, 128))  # sidewall bead
    return tyre, tyre_eng, spoke_layer(wd)


# ------------------------------------------------------------------ car parts
def car_parts(art_name=CAR_ART, length=CAR_L):
    c = traced_car(art_name, length)
    body, wheels = c["body"], c["wheels"]
    f = features(c)
    wd = f["wd"]
    A = wd["arch"]
    dlo, rocker = f["dlo"], f["rocker"]
    arches = unary_union([G.circle(x, y, A, 128) for x, y in wheels])
    wells = unary_union([G.circle(x, y, wd["well"], 128) for x, y in wheels])
    tabs, tab_x = stand_tabs(body, wheels, wd, rocker)
    press = unary_union([G.circle(x, y, AXLE_PRESS / 2, 32) for x, y in wheels])

    # core: the upper arch stays solid (dark wheel well); the lower arch outside the well goes
    low = unary_union([box(x - A - 1, -50, x + A + 1, y) for x, y in wheels])
    core = unary_union([body.buffer(-1.0).difference(arches.intersection(low).difference(wells)), wells] + tabs)
    core = fillet(core, 0.6).difference(press)
    # only the ring of wheel well that shows around the tyre is engraved (the rest is hidden)
    # (upper half only: the gap below the axle line is open)
    core_eng = arches.buffer(-0.01).intersection(core.buffer(-0.8)).difference(
        unary_union([G.circle(x, y, wd["R"] - 1.5, 96) for x, y in wheels])).intersection(
        unary_union([box(x - A - 2, y, x + A + 2, y + A + 2) for x, y in wheels]))

    shell = fillet(body.difference(arches), 0.8)
    front = shell.difference(dlo)
    eng = [ln.buffer(SHUT_W / 2, cap_style="round") for ln in f["shut"] + [f["crease"]]]
    eng += f["handles"] + [f["intake"], f["reflector"]]
    front_eng = unary_union(eng).difference(arches.buffer(0.8)).intersection(front.buffer(-1.2))
    front_eng = front_eng.difference(dlo.buffer(2.6))

    birch, black = [], []
    keep_out = unary_union([arches.buffer(1.5), dlo.buffer(4.0), f["head"].buffer(1.2), f["tail"].buffer(1.2)])
    sh = f["shoulder"].buffer(SHUT_W / 2, cap_style="round").difference(keep_out).intersection(front.buffer(-1.2))
    front_eng = unary_union([front_eng, sh])
    relief = None
    if LAYERED:
        # ---- concept look (09_Ideabook/concepts/round2/11-car-trophy.png): the face layer is MAPLE
        # (birch), and the body is a set of separate WALNUT panels glued on it, cut back from every edge
        # and split along the car's real lines, so pale maple shows as fine lines between the panels,
        # around the glass, round the arches and along the outline. Plus maple mesh wheels and a wing.
        (xr, wy), (xf, _) = wheels
        L = body.bounds[2]
        x_d, x_a, hy = f["x_b"], f["x_a"], f["hy"]
        wing_x = 18.0                                 # wing stands along the deck
        deck = top_y(body, wing_x)
        # swan-neck stand like the concept's wing: broad foot on the deck, leaning back, wide top
        stand = Polygon([(wing_x - 7.0, deck - 10), (wing_x + 8.0, deck - 10), (wing_x + 6.0, deck + 3),
                         (wing_x + 2.0, deck + 22), (wing_x - 10.0, deck + 25), (wing_x - 8.0, deck + 19),
                         (wing_x - 4.0, deck + 3)])
        top = lambda x: top_y(body, x)

        def sweep(pts, n=48):
            """Catmull-Rom through the control points: the concept's lines flow with the body."""
            out = []
            P = [pts[0]] + pts + [pts[-1]]
            for i in range(1, len(P) - 2):
                for k in range(n // (len(P) - 3)):
                    t = k / (n // (len(P) - 3))
                    p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
                    out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t +
                                            (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t +
                                            (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
            return LineString(out + [pts[-1]])
        # maple seams (cut through the walnut), each following the body like the concept:
        #   shoulder: from behind the headlamp, over the front arch, along the door, up over the rear haunch
        #   slash:    the bold side vent from the front fender down and back to the sill
        #   haunch:   over the rear wheel down behind it
        #   sill:     a full-length maple band along the rocker
        #   fascia:   nose panel split + lower intake
        # STYLE RULE (any car): the shoulder follows the car's own top line - a fixed depth under the
        # hood and the deck, and under the window line through the cabin - so it always reads as designed
        sh_pts = []
        for xs_ in np.linspace(L - 30, 8, 26):
            y_hood = top(xs_) - 10.0
            y_cab = f["belt"] - 9.0
            sh_pts.append((xs_, min(y_hood, y_cab)))
        ys_s = np.convolve([p[1] for p in sh_pts], np.ones(5) / 5, mode="same")
        ys_s[:2], ys_s[-2:] = [p[1] for p in sh_pts[:2]], [p[1] for p in sh_pts[-2:]]
        shoulder = sweep([(p[0], y) for p, y in zip(sh_pts[::3], ys_s[::3])], n=96)
        slash = sweep([(xf - A + 1, wy + A + 4), (xf - A - 9, wy + A * 0.25), (xf - A - 24, rocker + 6)])
        haunch = sweep([(xr + A + 9, f["belt"] - 8.5), (xr + A * 0.5, wy + A + 5), (xr - A * 0.3, wy + A * 0.9)])
        fascia = LineString([(L - 21, rocker), (L - 23.5, top(L - 23.5) + 1)])
        seams = [(shoulder, 2.2), (slash, 2.6), (fascia, 1.8)]
        sill = box(-10, -10, L + 10, rocker + 6.5)
        intake = Polygon([(L - 19, rocker + 4), (L - 5, rocker + 3), (L - 3, rocker + 13), (L - 17, rocker + 15)])
        cut_back = unary_union([dlo.buffer(4.2), arches.buffer(3.0), f["head"].buffer(1.8), f["tail"].buffer(1.8),
                                stand.buffer(1.0) if WING else Polygon(), sill, intake])
        panels = shell.buffer(-2.4).difference(cut_back).difference(
            unary_union([ln.buffer(w, cap_style="round") for ln, w in seams]))
        panels = unary_union([fillet(p, 0.4) for p in G.polys(opening(panels, 1.1)) if p.area > 25])
        if c.get("panels") is not None:
            # concept-traced walnut, kept at the concept's own proportions: fill wood-grain specks, open
            # thin walnut slivers (< 1.8 mm, the laser web rule), and nudge every gap to >= 1.2 mm so
            # neighbouring pieces stay separate. (A narrow maple gap is just two cuts; slivers are the risk.)
            pc = G.drop_small_holes(c["panels"], 60.0)          # grain blotches out; real seams are long
            pc = unary_union([p for p in G.polys(pc) if p.area > 30]).intersection(shell.buffer(-1.2))
            pc = pc.buffer(-0.35).difference(unary_union([dlo.buffer(2.4), arches.buffer(2.4), f["head"].buffer(1.2),
                                                          f["tail"].buffer(1.2), stand.buffer(1.0)]))
            panels = opening(unary_union([fillet(p, 0.3) for p in G.polys(opening(pc, 1.25)) if p.area > 12]), 1.15)
            # no necked lobes: regrow each piece only from its main eroded core (opening alone can leave necks)
            panels = unary_union([largest(p.buffer(-1.05)).buffer(1.05, quad_segs=8).intersection(p)
                                  for p in G.polys(panels) if p.area > 12 and not p.buffer(-1.05).is_empty])
        relief = panels
        # door shut lines and the handle are ENGRAVED on the walnut (thin, dark), not maple seams
        door = [ln.buffer(SHUT_W / 2, cap_style="round") for ln in f["shut"]]
        panel_eng = unary_union(door + f["handles"]).intersection(panels.buffer(-1.0))
        front_eng = None                              # the maple layer is all seams: nothing to engrave
        f["wing"] = dict(x=wing_x, deck=deck, stand=stand, z_top=deck + 24, panel_eng=panel_eng)
        # Mustang tri-bar tail lamp: two vertical slots split the black lamp into three bars (maple shows)
        tb = f["tail"].bounds
        slots = unary_union([box(tb[0] + (tb[2] - tb[0]) * k / 3 - 0.7, tb[1] - 1,
                                 tb[0] + (tb[2] - tb[0]) * k / 3 + 0.7, tb[3] + 1) for k in (1, 2)])
        f["tail"] = unary_union([p for p in G.polys(f["tail"].difference(slots)) if p.area > 2])
        # proud maple frames ON TOP of the walnut (the concept's 3D detail): window frame, headlamp
        # surround and the lower nose intake frame
        win = fillet(dlo.buffer(4.0, join_style="mitre", mitre_limit=2.5).difference(dlo.buffer(0.6)), 0.4)
        lamp = f["head"].buffer(2.4).difference(f["head"].buffer(0.3)).intersection(body.buffer(-0.6))
        intake_f = intake.buffer(2.2).difference(intake.buffer(-0.4)).intersection(body.buffer(-0.6))
        f["overlay"] = [] if c.get("panels") is not None else [("frame_window", largest(win), "Window frame (proud maple): glue on top of the walnut "
                                                     "panels, inner edge just over the glass."),
                        ("frame_nose", unary_union([largest(fillet(opening(lamp, 0.9), 0.3)),
                                                    largest(fillet(opening(intake_f, 0.9), 0.3))]),
                         "Nose frames (headlamp surround + lower intake, one part): glue on the nose panels.")]
    else:
        # G20 sedan: black shadowline surround, engraved shoulder (see 2026-11-01 note in features)
        surround = G.ring(dlo.buffer(1.6, join_style="mitre", mitre_limit=2.5), dlo.buffer(-1.4, join_style="mitre"))
        black.append(("trim_window", fillet(surround, 0.3).intersection(body.buffer(-1.0)),
                      "Shadowline window surround (black gloss): glue over the edge of the black window; "
                      "it holds the window in."))
    sk = f["skirt"].intersection(body.buffer(-0.3)).difference(arches.buffer(1.2))
    birch.append(("trim_skirt", largest(fillet(sk, 0.8)), "Side skirt: glue along the bottom edge between the wheels."))
    sp = f["splitter"].intersection(body.buffer(-0.3)).difference(arches.buffer(1.2))
    birch.append(("trim_splitter", largest(opening(fillet(sp, 0.6), 1.05)), "Front splitter: glue under the nose, ahead of the front wheel."))
    df = f["diffuser"].intersection(body.buffer(-0.3)).difference(arches.buffer(1.2))
    birch.append(("trim_diffuser", largest(opening(fillet(df, 0.6), 1.05)), "Rear diffuser: glue under the tail, behind the rear wheel."))

    black.append(("lamp_head", f["head"], "Headlamp: glue on the nose, under the hood line."))
    black.append(("lamp_tail", f["tail"], "Tail lamp: glue at the top of the rear corner, under the boot lip."))
    pil = [p.buffer(1.0, quad_segs=6).intersection(dlo.buffer(-1.6)) for p in f["pillars"]]
    pil = sorted([largest(p) for p in pil if p.area > 6], key=lambda p: p.centroid.x)
    names = ["pillar_c", "pillar_b"] if len(pil) == 2 else [f"pillar_{i + 1}" for i in range(len(pil))]
    for n, p in zip(names, pil):
        black.append((n, p, "Gloss pillar: glue over the window, between the panes (CA dot on the wood "
                            "trim ends only, or clear glue)."))
    geo = dict(body=body, wheels=wheels, dlo=dlo, tab_x=tab_x, core=core, rocker=rocker, wd=wd, f=f)
    tyre, tyre_eng, spokes = wheel_layers(wd)
    return dict(core=core, core_eng=core_eng, front=front, front_eng=front_eng, window=dlo,
                birch=birch, black=black, mirror=f["mirror"], tyre=tyre, tyre_eng=tyre_eng,
                spokes=spokes, geo=geo, relief=relief)


def car_part_list():
    c = car_parts()
    geo = c["geo"]
    y_core_front = Y_CORE_BACK - tC
    face = B3 if LAYERED else W3                # COUPE: maple face layer under the walnut panels
    y_front_face = y_core_front - T(face)
    y_trim_face = y_front_face - tB3
    parts = [
        Part("body_core", CORE, c["core"], engrave=c["core_eng"],
             poses=[upright(X0, Y_CORE_BACK, Z0)],
             note="Layer 1 (back, birch 3 mm, 1 mm smaller than the walnut face so it hides). Engraved wheel wells face forward. The two bottom tabs drop into "
                  "the base slots. Press the brass axles into the 2 small holes."),
        Part("body_front", face, c["front"], engrave=c["front_eng"],
             poses=[upright(X0, y_core_front, Z0)],
             note="Layer 2: glue on the core, outlines matched (wheel arches and window open)."),
        Part("window", K3, c["window"], poses=[upright(X0, y_core_front, Z0)],
             note="Black gloss window, one piece: peel the film, drop it into the window opening of layer 2."),
    ]
    for name, shp, note in c["birch"]:
        parts.append(Part(name, B3, shp, poses=[upright(X0, y_front_face, Z0)], note=note))
    for name, shp, note in c["black"]:
        parts.append(Part(name, K3, shp, poses=[upright(X0, y_front_face, Z0)], note=note))
    if c["relief"] is not None:
        wing = geo["f"]["wing"]
        for name, shp, note in geo["f"]["overlay"]:
            parts.append(Part(name, B3, shp, poses=[upright(X0, y_front_face - tW3, Z0)], note=note))
        parts.append(Part("body_panel", W3, c["relief"], engrave=wing["panel_eng"],
                          poses=[upright(X0, y_front_face, Z0)],
                          note="Layer 3 (walnut): the proud upper body. Glue on layer 2, outline matched; the "
                               "lower door sculpt, nose and arches stay one layer down."))
    if c["relief"] is not None and WING:
        # rear wing: a stand on the front face and one behind the core, a flat blade across both
        wing = geo["f"]["wing"]
        y_back_stand = Y_CORE_BACK + tB3
        parts.append(Part("wing_stand", B3, wing["stand"],
                          poses=[upright(X0, y_front_face, Z0), upright(X0, y_back_stand, Z0)],
                          note="Wing stands (2): one on the front face of the deck, one on the back of the core, "
                               "level with each other."))
        chord, y0 = 62.0, y_front_face - tW3 - 6.0
        span = (y_back_stand + 6.0) - y0
        blade = fillet(Polygon([(0, 0), (chord, 3.0), (chord, span - 3.0), (0, span)]), 1.2)
        parts.append(Part("wing_blade", B3, blade,
                          poses=[flat(X0 + wing["x"] - chord * 0.55, y0, Z0 + wing["z_top"])],
                          note="Wing blade: glue flat across the tops of both stands, overhanging 6 mm each side."))
    y_mirror = y_front_face - tW3 - tB3 if LAYERED else y_trim_face   # coupe: on top of the window frame
    parts.append(Part("mirror", K3, c["mirror"], poses=[upright(X0, y_mirror, Z0)],
                      note="Door mirror: glue on the window surround at the front corner of the glass."))
    # wheels: washer | tyre | spokes | centre cap
    cx = [x for x, _ in geo["wheels"]]
    cyz = geo["wheels"][0][1]
    R, RIM = geo["wd"]["R"], geo["wd"]["rim"]
    washer = G.circle(0, 0, 8.0, 48).difference(G.circle(0, 0, AXLE_FREE / 2, 32))
    cap = G.circle(0, 0, 5.2, 48).difference(G.circle(0, 0, AXLE_PRESS / 2, 32))

    def wpose(r, y):
        return [upright(X0 + x - r, y, Z0 + cyz - r) for x in cx]

    def at(g, r):
        return affinity.translate(g, r, r)

    wy = y_core_front
    parts += [
        Part("wheel_washer", W3, at(washer, 8.0), poses=wpose(8.0, wy),
             note="Spacer between body and wheel so the wheel clears the body layers and spins."),
        Part("wheel_tyre", K3, at(c["tyre"], R), poses=wpose(R, wy - tW3),
             note="Tyre (black gloss acrylic). The walnut rim glues on its face."),
        Part("wheel_rim", B3 if LAYERED else W3, at(c["spokes"], RIM), poses=wpose(RIM, wy - tW3 - tK3),
             note="Multi-spoke rim: glue on the tyre, a pin through both axle holes to centre it."),
        Part("wheel_cap", W3, at(cap, 5.2), poses=wpose(5.2, wy - tW3 - tK3 - tB3),
             note="Centre cap: press onto the axle tip to hold the wheel (CA on the brass only)."),
    ]
    cheek_h = geo["rocker"] + RIDE
    parts.append(Part("stand_cheek", B3, G.rect(22, cheek_h),
                      poses=[upright(X0 + x, y, Z0 - RIDE) for x in geo["tab_x"]
                             for y in (y_core_front, Y_CORE_BACK + tB3)],
                      note="Glue one on each face of both stand tabs (4 pcs): widens the foot."))
    ax_len = tC + tW3 + tK3 + tB3 + tW3 + 0.6
    comps = [Component("axle_dowel", "cyl", (AXLE_D / 2, ax_len), "brass",
                       [Pose((X0 + x, Y_CORE_BACK, Z0 + cyz), (90, 0, 0)) for x in cx])]
    return parts, comps, c


# ------------------------------------------------------------------ base
END_TAB = 14.0                # locating tabs on the end blocks, 2 per end


def base_parts(tab_x_world):
    """Hollow plinth, 4 pieces + plate (was a 5-panel finger box): walnut 6.4 top, walnut 3.2
    front fascia, two walnut 6.4 end blocks with locating tabs; open back and bottom
    (hidden). World: x centred, front face at y = -W/2, z = 0 on the table."""
    L, W, H = BASE_L, BASE_W, BASE_H
    y_in = -W / 2 + tW3                       # back face of the fascia = front edge of the top
    D = W / 2 - y_in                          # top / end depth
    he = H - tW6                              # end block height under the top
    tab_y = (0.25 * D - END_TAB / 2, 0.75 * D - END_TAB / 2)   # along the depth (local x of the end)

    # top plate (local x = world x + L/2, local y = world y - y_in)
    top = G.rect(L, D)
    slots = [G.rect(22 + SLOT_CLEARANCE, tC + SLOT_CLEARANCE, x + L / 2 - SLOT_CLEARANCE / 2,
                    (Y_CORE_BACK - tC) - y_in - SLOT_CLEARANCE / 2) for x in tab_x_world]
    for x0 in (0.0, L - tW6):
        slots += [G.rect(tW6 + SLOT_CLEARANCE, END_TAB + SLOT_CLEARANCE, x0 - SLOT_CLEARANCE / 2,
                         ty - SLOT_CLEARANCE / 2) for ty in tab_y]
    top = top.difference(unary_union(slots))
    sq, rows = 5.5, 2                          # checkered band, 5.5 mm squares, no hairline frame
    n = int((L - 30) // sq)
    x_start, y0 = (L - n * sq) / 2, 5.0
    checks = unary_union([G.rect(sq, sq, x_start + i * sq, y0 + r * sq)
                          for r in range(rows) for i in range(n) if (i + r) % 2 == 0])
    parts = [Part("base_top", W6, top, engrave=checks, poses=[flat(-L / 2, y_in, H - tW6)],
                  note="Base top: checkered band at the front edge, facing up. The car's tabs go "
                       "through the 2 middle slots; the end blocks' tabs into the 4 corner slots.")]
    # end blocks: local x = depth (world y from y_in), local y = height; 2 tabs on the top edge
    end = unary_union([G.rect(D, he)] + [G.rect(END_TAB, tW6, ty, he) for ty in tab_y])
    parts.append(Part("base_end", W6, end,
                      poses=[Pose((-L / 2, y_in, 0), (90, 0, 90)), Pose((L / 2 - tW6, y_in, 0), (90, 0, 90))],
                      note="End block (2 pcs): tabs up into the top's corner slots; glue."))
    parts.append(Part("base_front", W3, G.rect(L, H), poses=[upright(-L / 2, y_in, 0)],
                      note="Front fascia: glue onto the front edges of the top and both end blocks."))
    pw, ph, r = 330.0, 30.0, 5.0
    plate = G.rect(pw, ph)
    plate = plate.difference(unary_union([G.circle(cx, cy, r, 32) for cx in (0, pw) for cy in (0, ph)]))
    txt = "BEST IN SHOW — DESERT NIGHTS CAR MEET"
    t_eng = G.text(txt, "sans_bold", 7.2, pw / 2, ph / 2 - 3.6, "center", 0.5, pw - 70)
    tw = t_eng.bounds[2] - t_eng.bounds[0]
    rules = unary_union([G.line_rect(10, ph / 2, pw / 2 - tw / 2 - 6, ph / 2, 2.0),
                         G.line_rect(pw / 2 + tw / 2 + 6, ph / 2, pw - 10, ph / 2, 2.0)])
    parts.append(Part("name_plate", B3, plate, engrave=unary_union([t_eng, rules]),
                      poses=[upright(-pw / 2, -W / 2, (H - ph) / 2)],
                      note="Glue centred on the front fascia."))
    return parts


# ------------------------------------------------------------------ product
FULFILMENT_TOUCH = (
    "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut + engrave all parts (solid walnut 3.2 / 6.4, birch ply 3, black acrylic 3); pack flat | "
    "Ponoko (one order, three materials) | - |\n"
    "| 2 brass rods 4 x 16 mm, wood glue, CA gel, felt bumpers | Hardware supplier (catalog) | Pre-counted bag |\n"
    "| Assembly (about 1 h + glue time) | Customer | Printed assembly card / QR video in the box |\n"
    "| Per-order text: edit the plate text, run `python run_kits.py car-trophy`, proof and send the changed "
    "SVG | Andrew | Remove it with the shared order form (writes the text, runs the generator, sends the SVG "
    "+ proof to the fabricator; Andrew only answers yes/no) |\n"
    "| Custom-car silhouette (per order, optional upsell) | Andrew (one Codex drawing + trace_art.py) | "
    "Sell the default sport sedan only, or outsource the side-view drawing |\n"
    "| Pairing the hardware bag with the boards | Andrew (until the supplier ships bags to Ponoko or the "
    "customer) | Supplier ships pre-counted bags labelled by SKU |\n"
    "| First article / test cut (axle press + free fits, spoke webs) | Andrew (once) | Fold into the batched "
    "test-cut order |\n\nNo stain or paint by anyone. Optional finish (customer): one wipe of Danish oil or "
    "paste wax on the wood only.")


@product
def car_trophy():
    cparts, comps, c = car_part_list()
    tab_world = [X0 + x for x in c["geo"]["tab_x"]]
    parts = cparts + base_parts(tab_world)
    top_z = Z0 + c["core"].bounds[3]
    wd = c["geo"]["wd"]
    summary = (f"Car-meet trophy: a layered side profile of a modern compact sport sedan, {CAR_L:.0f} mm "
               f"(14 in) long, on a walnut plinth {BASE_L:.0f} x {BASE_W:.0f} x {BASE_H:.0f} mm; "
               f"overall {BASE_L:.0f} x {BASE_W:.0f} x {top_z:.0f} mm high. Short front overhang, long hood, "
               f"kinked rear window line, layered body (walnut face over a hidden birch core) with engraved shut lines, "
               f"birch window surround, character line, skirt, splitter and diffuser, gloss black glass, "
               f"pillars, lamps and mirror, and two {2 * wd['R']:.0f} mm wheels (black tyre + birch "
               f"multi-spoke rim) that spin on 4 mm brass axles. Checkered band on the base top; birch "
               f"plate: BEST IN SHOW — DESERT NIGHTS CAR MEET. No badge, logo, grille emblem or model name.")
    return Product(
        "car-trophy", "Car-Meet Trophy (Spinning Wheels)", 239, "award", summary, parts,
        components=comps, camera="front_3q", priority=1,
        hardware=[
            "2 x brass rod 4 mm dia x 16 mm (wheel axles), press-fit into the body core",
            "Wood glue (Titebond II), about 15 ml, for the body layers, trims, stand cheeks and the base",
            "Clear CA gel (2 g) for the acrylic parts and the centre caps",
            "4 x 10 mm felt bumpers under the base",
            "1 x round toothpick (supplied) to keep glue out of the axle holes",
        ],
        assembly=[
            "Peel the masking film from every black acrylic part. Pop all the parts out of the sheets.",
            "Base: lay the walnut top face down (checkered band toward you). Push the tabs of the two end "
            "blocks into the corner slots and glue. Glue the front fascia onto the front edges of the top "
            "and both end blocks, flush at the top, and let it set 30 minutes. Glue the birch name plate "
            "centred on the fascia.",
            "Body: glue the walnut front layer onto the body core, edges and wheel arches matched. Clamp "
            "flat between two boards for 30 minutes. Keep glue away from the two axle holes.",
            "Drop the black window into the window opening (it sits flush). Glue the birch window surround "
            "over its edge, wood glue on the walnut only: it holds the window in.",
            "Glue the birch trims: side skirt between the wheels, character line (behind the headlamp to "
            "the tail lamp), front splitter and rear diffuser. Each one matches the outline it sits on.",
            "Glue the black parts with clear CA gel: headlamp, tail lamp, the two pillars over the window, "
            "then the mirror on the front corner of the window surround.",
            "Glue a birch stand cheek on the front and back face of each of the two stand tabs.",
            "Wheels: glue each birch rim onto a black tyre, a toothpick through both axle holes to centre "
            "them. Let them dry 15 minutes.",
            "Axles: from the back of the car, tap a brass rod through each axle hole until it sticks out "
            "about 12 mm at the front. Slide on a walnut washer, then a wheel (birch face out). Press a "
            "centre cap onto the tip, leaving a hair of play, and fix it with a drop of CA on the brass "
            "only. Spin the wheels to check.",
            "Set the car on the base: push the two stand tabs into the slots in the top until the cheeks "
            "sit on the base (a drop of glue if it will travel). Stick the felt bumpers under the base.",
        ],
        sample_text="BEST IN SHOW — DESERT NIGHTS CAR MEET",
        personalization=("Plate: award + event (1 line, about 40 characters). Car: the default modern sport "
                         "sedan, or (upsell) the customer's own car drawn as a side-view silhouette and traced "
                         "(art/car-trophy/<name>.png). Brand names, model names, badges and logos are never "
                         "engraved, even on request."),
        process_notes=(
            "REBUILD 2026-10-28 (audit #8 scored 1/5). The car is traced line art: a Codex side-view "
            "silhouette (art/car-trophy/side_profile.png) and a multi-spoke wheel face (wheel.png), traced "
            "with trace_art.py. The profile follows a modern compact sport sedan (real-class proportions: "
            "length 4709, wheelbase 2851, 680 mm tyres, scaled to 356 mm): short front overhang, long "
            "hood, set-back cabin, kinked rear window line, short high deck. Only the silhouette and "
            "panel lines; no badge, grille emblem, logo or model name anywhere. Selling a recognisable "
            "real-car-class silhouette is still a trade-dress judgement for Andrew. "
            "Vendor split: everything goes to Ponoko in one order: solid walnut 3.2/6.4 (body, base, "
            "washers, caps; Pololu has no walnut), birch ply 3 (trims, rims, plate, cheeks; Ponoko stocks "
            "birch, so no second vendor is needed) and black gloss acrylic 3 mm (window, pillars, lamps, "
            "mirror, tyres: a Ponoko stock colour, one acrylic colour). The largest part (base top, 392 x "
            "100 mm) is inside Ponoko's 295 x 508 mm walnut limit. Pololu alternative: birch + clear "
            "acrylic only, so it can't cut this kit as designed. PRICE (cost pass 2026-10-29): the finger "
            "box became a 4-piece hollow plinth (base $61 -> $38), the hidden core is birch 3 mm inset 1 mm, "
            "and only the visible upper wheel-well arcs are engraved. costing.py (batch 10, unverified "
            "$0.15-0.25/in cut + $1/sq in engraving, Ponoko assumed equal) now gives about $105 of cutting "
            "and engraving + $5.50 hardware/box + card fee: $239 for 50% (at $149 the margin is 23%). "
            "Reaching 50% at $149 needs about $65 of fabrication, i.e. cutting the car itself (~$62) in "
            "half: not possible without visible losses. Get a real Ponoko quote before pricing. "
            "Engraved shut lines are 1.4 mm (thin by nature; they read as dark grooves). "
            "Test-cut one wheel first: axle press fit (3.9 mm hole on a 4 mm rod), free fit (4.4 mm) and "
            "the spoke webs (>= 2 mm)." + FULFILMENT_TOUCH),
    )
