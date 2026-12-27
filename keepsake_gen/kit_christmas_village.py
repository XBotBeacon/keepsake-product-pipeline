"""Kit: Christmas village (concept round7 #60, `60-christmas-village.png`).

A slot-together wooden village of three small houses on a long walnut base, flat-pack:

  base     finger-jointed open walnut box, 480 x 124 x 40 mm: deck + 4 aprons. The family
           name is engraved on the deck's top face along the front edge.
  houses   three reusable designs (HOUSES), each a finger-jointed 4-wall box with gable
           tabs that lock the two maple roof panels, a glued-on chimney, layered door
           appliques and steps. Window mullions are cut in the walls; a frosted acrylic
           pane stands just inside every wall in its own deck slot.
  light    one bought-in LED tealight per house, standing on the deck. The houses sit on
           loose-fit tabs, so a house lifts straight off to switch its tealight on.
  extras   two upright snowflakes, a cross-halved slot-together tree, 4 brass bollards.

Each house design is a plain spec + `house_parts()`, so the same parts sell as a single
add-on house on its own short walnut "lot" (`christmas-village-addon-house`), engraved
with the year: "add a house each year".

Engraving is on the top face only (the deck's upper face; the add-on lot's upper face).
Change FAMILY (or call christmas_village(name=...)) and re-run.

World axes: X right, -Y toward the viewer, Z up. Base centred on the origin.
"""
import math

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import geom as G
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# ---------------------------------------------------------------- materials
MATERIALS.setdefault("acrylic_satin_3", dict(
    t=3.0, label='Cast acrylic, frosted / satin white 3 mm (1/8"), LED-diffusing',
    render="cream", laser=True))

W6, W3, M3, AC = "walnut_6", "walnut_3", "maple_3", "acrylic_satin_3"
T6, T3, TA = MATERIALS[W6]["t"], MATERIALS[W3]["t"], MATERIALS[AC]["t"]

FAMILY = "THE PARKER FAMILY"
ADDON_YEAR = "2027"

# ---------------------------------------------------------------- base sizes (mm)
BL, BD, BH = 480.0, 124.0, 36.0      # village base
LOT_L = 160.0                        # add-on lot length (same depth / height)
LIFT_CLR = 0.3                       # extra clearance so a house lifts off its tabs
WALL_TAB_W = 14.0
OV, OVY = 7.0, 6.0                   # roof overhang at the eaves / at the gables
GTAB_W = 12.0                        # gable tabs through the roof
PANE_GAP = 0.2                       # pane stands this far inside the wall
BOLLARD_R, BOLLARD_HOLE_R, BOLLARD_L = 9.525 / 2, 9.40 / 2, 19.05
TEA_R, TEA_H = 19.0, 16.0

SIDES = {   # rot (Blender XYZ deg), along-wall unit u, outward normal n
    "front": ((90, 0, 0), (1, 0), (0, -1)),
    "right": ((90, 0, 90), (0, 1), (1, 0)),
    "back":  ((90, 0, 180), (-1, 0), (0, 1)),
    "left":  ((90, 0, -90), (0, -1), (-1, 0)),
}
RANK = {"front": 0, "back": 1, "right": 2, "left": 3}
NEIGH = {"front": ("left", "right"), "right": ("front", "back"),
         "back": ("right", "left"), "left": ("back", "front")}


def wall_pose(side, half_len, D, t, u0, z0, ox=0.0, oy=0.0):
    """Pose of a flat layer parallel to one wall of a box centred at (ox, oy).
    half_len = half the wall length; D = distance of the layer's OUTER face from the
    centre; u0 = start along the wall (0 = its left end seen from outside); z0 = world z
    of local y = 0. Local +Z (the engraved top face) points outward."""
    rot, u, n = SIDES[side]
    a = -half_len + u0
    return Pose((ox + n[0] * (D - t) + u[0] * a, oy + n[1] * (D - t) + u[1] * a, z0), rot)


def wall_rect(side, half_len, D, t, u_c, w, clr, ox=0.0, oy=0.0):
    """World-XY footprint of a tab (width w along the wall, depth t) + clearance."""
    _, u, n = SIDES[side]
    a = -half_len + u_c
    cx, cy = ox + n[0] * (D - t / 2) + u[0] * a, oy + n[1] * (D - t / 2) + u[1] * a
    lu, ln = (w + clr) / 2, (t + clr) / 2
    hx = abs(u[0]) * lu + abs(n[0]) * ln
    hy = abs(u[1]) * lu + abs(n[1]) * ln
    return box(cx - hx, cy - hy, cx + hx, cy + hy)


def ring_panel(side, A, B, t, edges_v=(None, None)):
    """Finger panel for a 4-wall ring (+ optional top/bottom neighbours)."""
    left, right = NEIGH[side]
    edges = {"u0": RANK[side] < RANK[left], "u1": RANK[side] < RANK[right],
             "v0": edges_v[0], "v1": edges_v[1]}
    corners = {}
    for cu, nb in (("u0", left), ("u1", right)):
        for cv, ev in (("v0", edges_v[0]), ("v1", edges_v[1])):
            corners[(cu, cv)] = (RANK[side] < RANK[nb]) if ev is None else False
    return G.finger_panel(A, B, t, edges, corners)


# ================================================================ window shapes
def grid_window(x0, z0, w, h, cols, rows, bar=3.0):
    """Window opening with wooden mullions (cut out of the wall)."""
    o = G.rect(w, h, x0, z0)
    bars = [G.rect(bar, h + 2, x0 + w * k / cols - bar / 2, z0 - 1) for k in range(1, cols)] + \
           [G.rect(w + 2, bar, x0 - 1, z0 + h * k / rows - bar / 2) for k in range(1, rows)]
    return o.difference(unary_union(bars)) if bars else o


def round_window(cx, cz, r, bar=3.0):
    c = G.circle(cx, cz, r, 64)
    return c.difference(unary_union([G.rect(bar, 2 * r + 2, cx - bar / 2, cz - r - 1),
                                     G.rect(2 * r + 2, bar, cx - r - 1, cz - bar / 2)]))


def arched_door(cx, z0, w, h, bar=3.0):
    rise = w / 2
    o = G.arch_top(w, h, cx - w / 2, z0, rise=rise)
    # fanlight bar at the spring line
    return o.difference(G.rect(w + 2, bar, cx - w / 2 - 1, z0 + h - rise - bar))


# ================================================================ house designs
# All x are along the front wall from its left end, z up from the deck top.
HOUSES = {
    "cottage": dict(   # left house in the concept: walnut, 2x2 windows, walnut door in a maple frame
        title="Cottage", wall=W3, roof=M3, W=128.0, Dp=70.0, Hw=72.0, pitch=45.0,
        front=[("grid", 13, 22, 30, 30, 2, 2), ("grid", 85, 22, 30, 30, 2, 2),
               ("grid", 54, 84, 20, 20, 2, 2), ("round", 64, 39, 4.5)],
        back=[("grid", 13, 22, 30, 30, 2, 2), ("grid", 85, 22, 30, 30, 2, 2),
              ("grid", 54, 84, 20, 20, 2, 2)],
        side=[("grid", 21, 22, 28, 30, 2, 2)],
        door=dict(kind="framed", cx=64, w=24, h=42, z0=6.4, win_r=4.5, win_z=39),
        steps=[(36, 12), (30, 6)], chimney=dict(cx=-36, from_front=22, w=16, above=14)),
    "townhouse": dict(  # tall middle house: maple, round attic window, porch over a walnut door
        title="Townhouse", wall=M3, roof=M3, W=104.0, Dp=70.0, Hw=118.0, pitch=45.0,
        front=[("grid", 9, 44, 22, 48, 2, 3), ("grid", 73, 44, 22, 48, 2, 3),
               ("roundx", 52, 140, 13), ("round", 52, 37, 4.0)],
        back=[("grid", 9, 44, 22, 48, 2, 3), ("grid", 73, 44, 22, 48, 2, 3),
              ("roundx", 52, 140, 13)],
        side=[("grid", 22, 44, 26, 48, 2, 3)],
        door=dict(kind="porch", cx=52, w=22, h=40, z0=6.4, win_r=4.0, win_z=37),
        steps=[(34, 12), (28, 6)], chimney=dict(cx=22, from_front=46, w=16, above=16)),
    "chapel": dict(     # right house: walnut, round attic window, glowing arched door
        title="Chapel House", wall=W3, roof=M3, W=112.0, Dp=70.0, Hw=80.0, pitch=45.0,
        front=[("grid", 10, 28, 22, 36, 2, 3), ("grid", 80, 28, 22, 36, 2, 3),
               ("roundx", 56, 104, 11), ("arch", 56, 6.4, 26, 48)],
        back=[("grid", 10, 28, 22, 36, 2, 3), ("grid", 80, 28, 22, 36, 2, 3),
              ("roundx", 56, 104, 11)],
        side=[("grid", 21, 26, 28, 30, 2, 2)],
        door=dict(kind="arch", cx=56, w=26, h=48, z0=6.4),
        steps=[(40, 9)], chimney=dict(cx=-26, from_front=46, w=16, above=14)),
}


def openings(items):
    out = []
    for it in items:
        k = it[0]
        if k == "grid":
            out.append(grid_window(*it[1:]))
        elif k == "roundx":
            out.append(round_window(*it[1:]))
        elif k == "round":
            out.append(G.circle(it[1], it[2], it[3], 48))
        elif k == "arch":
            out.append(arched_door(*it[1:]))
    return unary_union(out)


def roof_geom(h):
    """Derived roof numbers for house spec h."""
    p = math.radians(h["pitch"])
    W, Hw = h["W"], h["Hw"]
    apex = Hw + W / 2 * math.tan(p)
    s_edge = (W / 2) / math.cos(p)                 # gable sloped edge length
    SL = OV + s_edge                               # left panel slope length (ends at the ridge)
    SR = SL + T3 / math.sin(2 * p)                 # right panel laps over the left at the ridge
    return p, apex, s_edge, SL, SR


def gable_tab_s(h):
    _, _, s_edge, _, _ = roof_geom(h)
    return s_edge * 0.45


def gable_wall(h, side):
    """Front/back gable wall: finger-jointed rectangle + gable + roof tabs + bottom tabs."""
    W, Hw = h["W"], h["Hw"]
    p, apex, s_edge, _, _ = roof_geom(h)
    t = MATERIALS[h["wall"]]["t"]
    shape = ring_panel(side, W, Hw, t)
    tri = Polygon([(0, Hw - 0.01), (W, Hw - 0.01), (W / 2, apex)])
    st = gable_tab_s(h)
    tabs = []
    for sgn in (1, -1):   # right edge, then left edge (mirror)
        ex, ez = (W, Hw) if sgn == 1 else (0, Hw)
        d = (-math.cos(p) * sgn, math.sin(p))
        n = (math.sin(p) * sgn, math.cos(p))
        P = (ex + d[0] * st, ez + d[1] * st)
        a = (P[0] - d[0] * GTAB_W / 2 - n[0] * 0.5, P[1] - d[1] * GTAB_W / 2 - n[1] * 0.5)
        b = (P[0] + d[0] * GTAB_W / 2 - n[0] * 0.5, P[1] + d[1] * GTAB_W / 2 - n[1] * 0.5)
        c = (b[0] + n[0] * (T3 + 0.5), b[1] + n[1] * (T3 + 0.5))
        e = (a[0] + n[0] * (T3 + 0.5), a[1] + n[1] * (T3 + 0.5))
        tabs.append(Polygon([a, b, c, e]))
    bt = [G.rect(WALL_TAB_W, T6 + 0.01, f * W - WALL_TAB_W / 2, -T6) for f in (0.25, 0.75)]
    g = unary_union([shape, tri] + tabs + bt)
    return g.difference(openings(h["front"] if side == "front" else h["back"]))


def side_wall(h, side):
    Dp, Hw = h["Dp"], h["Hw"]
    t = MATERIALS[h["wall"]]["t"]
    shape = ring_panel(side, Dp, Hw, t)
    bt = [G.rect(WALL_TAB_W, T6 + 0.01, f * Dp - WALL_TAB_W / 2, -T6) for f in (0.25, 0.75)]
    return unary_union([shape] + bt).difference(openings(h["side"]))


def roof_panel(h, right):
    W, Dp = h["W"], h["Dp"]
    p, _, _, SL, SR = roof_geom(h)
    tw = MATERIALS[h["wall"]]["t"]
    S = SR if right else SL
    Lr = Dp + 2 * OVY
    v = OV + gable_tab_s(h)
    c = SLOT_CLEARANCE
    slots = [box(u0 - c / 2, v - GTAB_W / 2 - c / 2, u0 + tw + c / 2, v + GTAB_W / 2 + c / 2)
             for u0 in (OVY, OVY + Dp - tw)]
    return G.rect(Lr, S).difference(unary_union(slots))


def roof_top_z(h, x):
    """Height of the roof's top surface above the deck at house-local x (off the ridge)."""
    p, apex, _, _, _ = roof_geom(h)
    return h["Hw"] + (h["W"] / 2 - abs(x)) * math.tan(p) + T3 / math.cos(p)


def chimney_shape(h):
    ch = h["chimney"]
    x0, x1 = ch["cx"] - ch["w"] / 2, ch["cx"] + ch["w"] / 2
    ztop = max(roof_top_z(h, x0), roof_top_z(h, x1)) + ch["above"]
    pts = [(x0, ztop), (x1, ztop)]
    for k in range(21):
        x = x1 - (x1 - x0) * k / 20
        pts.append((x, roof_top_z(h, x) - 0.05))
    return Polygon(pts), ztop


def pane_shapes(h):
    """Frosted acrylic panes (front/back share one shape; sides share another).
    Returns (front_shape, front_u0, side_shape, side_u0)."""
    W, Dp, Hw = h["W"], h["Dp"], h["Hw"]
    p, apex, _, _, _ = roof_geom(h)
    tw = MATERIALS[h["wall"]]["t"]
    wp = W - 2 * tw - 1.0
    u0 = (W - wp) / 2
    top = max(openings(h["front"]).bounds[3], openings(h["back"]).bounds[3]) + 5
    gable = Polygon([(0, -20), (W, -20), (W, Hw), (W / 2, apex), (0, Hw)])
    gable = affinity.translate(gable, -u0, -(2.0 / math.cos(p) + tw * math.tan(p)))
    fp = G.rect(wp, top).intersection(gable)
    fp = unary_union([fp] + [G.rect(8, T6 + 0.01, wp / 2 + dx - 4, -T6) for dx in (-11, 11)])
    lp = Dp - 2 * tw - 2 * TA - 2 * PANE_GAP - 1.0
    su0 = (Dp - lp) / 2
    stop = min(openings(h["side"]).bounds[3] + 6, Hw - 2)
    sp = unary_union([G.rect(lp, stop), G.rect(14, T6 + 0.01, lp / 2 - 7, -T6)])
    return fp, u0, sp, su0


def door_parts(h, pre, ox, oy, z0):
    d = h["door"]
    W, Dp = h["W"], h["Dp"]
    tw = MATERIALS[h["wall"]]["t"]
    Dout = Dp / 2 + T3          # applique layer outer face
    parts = []

    def place(name, mat, g, note):
        minx, miny = g.bounds[:2]
        parts.append(Part(f"{pre}_{name}", mat, affinity.translate(g, -minx, -miny),
                          poses=[wall_pose("front", W / 2, Dout, T3, minx, z0 + miny, ox, oy)], note=note))

    if d["kind"] in ("framed", "porch"):
        door = G.rect(d["w"], d["h"], d["cx"] - d["w"] / 2, d["z0"])
        door = door.difference(G.circle(d["cx"], d["win_z"], d["win_r"], 48))
        place("door", W3, door, "Glue on the front wall over the round hole; the light shows through its window")
    if d["kind"] == "framed":
        fw = 3.0
        outer = G.rect(d["w"] + 2 * fw, d["h"] + fw, d["cx"] - d["w"] / 2 - fw, d["z0"])
        inner = G.rect(d["w"] + 0.4, d["h"] + 0.2, d["cx"] - d["w"] / 2 - 0.2, d["z0"] - 1)
        place("door_frame", M3, outer.difference(inner), "Glue round the door")
    if d["kind"] == "porch":
        zb = d["z0"] + d["h"] + 2
        base_w, rise, bw = 36.0, 18.0, 4.0
        outer = Polygon([(d["cx"] - base_w / 2, zb), (d["cx"] + base_w / 2, zb), (d["cx"], zb + rise)])
        k = bw / math.cos(math.atan2(rise, base_w / 2))
        chev = outer.difference(affinity.translate(outer, 0, -k))
        chev = chev.union(G.rect(base_w + 4, 3.0, d["cx"] - base_w / 2 - 2, zb - 3.0))
        place("porch_roof", W3, chev.buffer(0), "Glue above the door: the little porch gable")
    if d["kind"] == "arch":
        fw = 3.5
        op = G.arch_top(d["w"], d["h"], d["cx"] - d["w"] / 2, d["z0"], rise=d["w"] / 2)
        outer = G.arch_top(d["w"] + 2 * fw, d["h"] + fw, d["cx"] - d["w"] / 2 - fw, d["z0"],
                           rise=d["w"] / 2 + fw)
        inner = unary_union([op, G.rect(d["w"], 5, d["cx"] - d["w"] / 2, d["z0"] - 2)])
        place("door_frame", M3, outer.difference(inner), "Glue round the glowing arched doorway")
    return parts


# ================================================================ one house
def house_parts(key, ox, oy, z0, pre=None):
    """All laser parts + components for house `key`, footprint centred at (ox, oy) on a
    deck whose top is at z0. Returns (parts, components, deck_cuts_world)."""
    h = HOUSES[key]
    pre = pre or key
    W, Dp, Hw = h["W"], h["Dp"], h["Hw"]
    tw = MATERIALS[h["wall"]]["t"]
    p, apex, _, SL, SR = roof_geom(h)
    parts, cuts = [], []
    tone = "walnut" if h["wall"] == W3 else "maple"

    parts.append(Part(f"{pre}_wall_front", h["wall"], gable_wall(h, "front"),
                      poses=[wall_pose("front", W / 2, Dp / 2, tw, 0, z0, ox, oy)],
                      note=f"{tone} front gable with the door; tabs lock the roof"))
    parts.append(Part(f"{pre}_wall_back", h["wall"], gable_wall(h, "back"),
                      poses=[wall_pose("back", W / 2, Dp / 2, tw, 0, z0, ox, oy)]))
    parts.append(Part(f"{pre}_wall_side", h["wall"], side_wall(h, "right"),
                      poses=[wall_pose(s, Dp / 2, W / 2, tw, 0, z0, ox, oy) for s in ("right", "left")],
                      note="Left and right side walls (identical)"))
    for side, hl, D in (("front", W / 2, Dp / 2), ("back", W / 2, Dp / 2)):
        for f in (0.25, 0.75):
            cuts.append(wall_rect(side, hl, D, tw, f * W, WALL_TAB_W, SLOT_CLEARANCE + LIFT_CLR, ox, oy))
    for side in ("right", "left"):
        for f in (0.25, 0.75):
            cuts.append(wall_rect(side, Dp / 2, W / 2, tw, f * Dp, WALL_TAB_W, SLOT_CLEARANCE + LIFT_CLR, ox, oy))

    # roof: right panel rot (p, 0, 90) local x -> +Y; left (p, 0, -90) local x -> -Y
    pd = math.degrees(p)
    c, s = math.cos(p), math.sin(p)
    parts.append(Part(f"{pre}_roof_right", h["roof"], roof_panel(h, True),
                      poses=[Pose((ox + W / 2 + OV * c, oy - Dp / 2 - OVY, z0 + Hw - OV * s), (pd, 0, 90))],
                      note="Laps over the left panel at the ridge; the gable tabs pass through its slots"))
    parts.append(Part(f"{pre}_roof_left", h["roof"], roof_panel(h, False),
                      poses=[Pose((ox - W / 2 - OV * c, oy + Dp / 2 + OVY, z0 + Hw - OV * s), (pd, 0, -90))]))

    # chimney: two stacked walnut 6.4 plates + cap
    chs, ztop = chimney_shape(h)
    minx, minz = chs.bounds[0], chs.bounds[1]
    yb = -Dp / 2 + h["chimney"]["from_front"]
    parts.append(Part(f"{pre}_chimney", W6, affinity.translate(chs, -minx, -minz),
                      poses=[Pose((ox + minx, oy + yb + k * T6, z0 + minz), (90, 0, 0)) for k in (0, 1)],
                      note="Glue the two layers together, then onto the roof"))
    cw = h["chimney"]["w"] + 4
    parts.append(Part(f"{pre}_chimney_cap", W3, G.rrect(cw, 2 * T6 + 4, 1.0),
                      poses=[Pose((ox + h["chimney"]["cx"] - cw / 2, oy + yb - T6 - 2, z0 + ztop), (0, 0, 0))]))

    # panes
    fp, fu0, sp, su0 = pane_shapes(h)
    Df = Dp / 2 - tw - PANE_GAP
    Ds = W / 2 - tw - PANE_GAP
    parts.append(Part(f"{pre}_pane_front_back", AC, fp,
                      poses=[wall_pose(sd, W / 2, Df, TA, fu0, z0, ox, oy) for sd in ("front", "back")],
                      note="Peel the film; stands in its deck slot just inside the wall"))
    parts.append(Part(f"{pre}_pane_side", AC, sp,
                      poses=[wall_pose(sd, Dp / 2, Ds, TA, su0, z0, ox, oy) for sd in ("right", "left")]))
    wp = fp.bounds[2] - fp.bounds[0]
    lp = sp.bounds[2] - sp.bounds[0]
    for sd in ("front", "back"):
        for dx in (-11, 11):
            cuts.append(wall_rect(sd, W / 2, Df, TA, fu0 + wp / 2 + dx, 8, SLOT_CLEARANCE, ox, oy))
    for sd in ("right", "left"):
        cuts.append(wall_rect(sd, Dp / 2, Ds, TA, su0 + lp / 2, 14, SLOT_CLEARANCE, ox, oy))

    # door + steps
    parts += door_parts(h, pre, ox, oy, z0)
    d = h["door"]
    for i, (sw, sdp) in enumerate(h["steps"]):
        parts.append(Part(f"{pre}_step_{i + 1}", M3, G.rrect(sw, sdp, 0.8),
                          poses=[Pose((ox - W / 2 + d["cx"] - sw / 2, oy - Dp / 2 - sdp, z0 + i * T3), (0, 0, 0))],
                          note="Glue the steps together and onto the deck in front of the door"))

    comps = [Component(f"{pre}_led_tealight", "cyl", (TEA_R, TEA_H), "cream", [Pose((ox, oy, z0))]),
             Component(f"{pre}_led_flame", "cyl", (3.0, 8.0), "brass", [Pose((ox, oy, z0 + TEA_H))])]
    return parts, comps, cuts


# ================================================================ decorations
def snowflake(R=28.0, arm=3.6):
    lines = []
    for k in range(6):
        a = math.radians(-90 + 60 * k)
        ux, uy = math.cos(a), math.sin(a)
        lines.append(G.line_rect(0, 0, R * ux, R * uy, arm))
        for f, L in ((0.45, 0.34 * R), (0.72, 0.24 * R)):
            bx, by = f * R * ux, f * R * uy
            for sgn in (1, -1):
                b = a + sgn * math.radians(55)
                lines.append(G.line_rect(bx, by, bx + L * math.cos(b), by + L * math.sin(b), 3.0))
        if k:
            lines.append(G.circle(R * ux, R * uy, 3.0, 24))
    g = unary_union(lines + [G.circle(0, 0, 8.0, 6)])
    g = g.difference(G.circle(0, 0, 3.0, 6))
    # stable foot + tab on the bottom arm
    g = unary_union([g, G.rect(12, 3.5, -6, -R), G.rect(9, T6 + 0.01, -4.5, -R - T6)])
    return affinity.translate(g.buffer(0.01).buffer(-0.01), R, R + T6)


def tree(slot_from_top):
    H, trunk_w = 98.0, 12.0
    tiers = [(10, 50, 52), (34, 40, 76), (58, 30, 98)]
    g = unary_union([G.rect(trunk_w, 12, -trunk_w / 2, 0)] +
                    [Polygon([(-w / 2, y0), (w / 2, y0), (0, y1)]) for y0, w, y1 in tiers] +
                    [Polygon([(-w / 2 - 3, y0), (-w / 2 + 6, y0 + 4), (0, y0 + 2)]).union(
                        Polygon([(w / 2 + 3, y0), (w / 2 - 6, y0 + 4), (0, y0 + 2)])) for y0, w, _ in tiers])
    sw = T3 + SLOT_CLEARANCE
    if slot_from_top:
        g = g.intersection(G.rect(100, H - 16, -50, -1))           # flat top, hidden behind piece A's tip
        g = g.difference(G.rect(sw, 60, -sw / 2, H / 2 - 8))
    else:
        g = g.difference(G.rect(sw, H / 2 - 8 + 1, -sw / 2, -1))
    tab = G.rect(trunk_w, T6 + 0.01, -trunk_w / 2, -T6)
    if not slot_from_top:
        tab = tab.difference(G.rect(sw, T6 + 2, -sw / 2, -T6 - 1))
    g = unary_union([g, tab])
    return affinity.translate(g, 29 + 4, T6), 33.0


# ================================================================ base / lot
def base_box(L, D, H, cuts_world, engrave_local, name, note_deck):
    deck_edges = {"v0": True, "v1": True, "u0": True, "u1": True}
    deck = G.finger_panel(L, D, T6, deck_edges, {(a, b): True for a in ("u0", "u1") for b in ("v0", "v1")})
    deck = deck.difference(affinity.translate(unary_union(cuts_world), L / 2, D / 2))
    apron_fb = ring_panel("front", L, H, T6, (None, False))
    apron_lr = ring_panel("right", D, H, T6, (None, False))
    return [
        Part(f"{name}_deck", W6, deck, engrave=engrave_local,
             poses=[Pose((-L / 2, -D / 2, H - T6), (0, 0, 0))], note=note_deck),
        Part(f"{name}_apron_front_back", W6, apron_fb,
             poses=[wall_pose("front", L / 2, D / 2, T6, 0, 0), wall_pose("back", L / 2, D / 2, T6, 0, 0)]),
        Part(f"{name}_apron_ends", W6, apron_lr,
             poses=[wall_pose("right", D / 2, L / 2, T6, 0, 0), wall_pose("left", D / 2, L / 2, T6, 0, 0)]),
    ]


HOUSE_Y = BD / 2 - 10 - 35.0          # house footprint centre (houses 70 deep, 10 mm from the back)
TEXT_Y, TEXT_CAP = -50.0, 12.5        # deck-world baseline y of the engraved name


def name_engraving(text, L, D, cx_max_w):
    g = G.text(text.upper(), "serif", TEXT_CAP, 0, 0, "center", tracking=2.2, max_w=cx_max_w)
    return affinity.translate(g, L / 2, D / 2 + TEXT_Y)


def deco_parts(z0, snow_x, tree_xy, bollards):
    parts, comps, cuts = [], [], []
    sf = snowflake()
    sy = TEXT_Y + 3.0
    parts.append(Part("snowflake", M3, sf,
                      poses=[Pose((x - 28, sy + T3, z0 - T6), (90, 0, 0)) for x in snow_x],
                      note="Stands in its deck slot"))
    for x in snow_x:
        cuts.append(box(x - 4.5 - 0.075, sy - 0.075, x + 4.5 + 0.075, sy + T3 + 0.075))
    ta, off = tree(False)
    tb, _ = tree(True)
    tx, ty = tree_xy
    parts.append(Part("tree_a", M3, ta, poses=[Pose((tx - off, ty + T3 / 2, z0 - T6), (90, 0, 0))],
                      note="Slot from the bottom; slides down over tree_b"))
    parts.append(Part("tree_b", M3, tb, poses=[Pose((tx - T3 / 2, ty - off, z0 - T6), (90, 0, 90))],
                      note="Slot from the top"))
    c = SLOT_CLEARANCE
    cuts += [box(tx - 6 - c / 2, ty - T3 / 2 - c / 2, tx + 6 + c / 2, ty + T3 / 2 + c / 2),
             box(tx - T3 / 2 - c / 2, ty - 6 - c / 2, tx + T3 / 2 + c / 2, ty + 6 + c / 2)]
    for (x, y) in bollards:
        cuts.append(G.circle(x, y, BOLLARD_HOLE_R, 48))
    if bollards:
        comps.append(Component("brass_bollard", "cyl", (BOLLARD_R, BOLLARD_L), "brass",
                               [Pose((x, y, z0 - T6)) for x, y in bollards]))
    return parts, comps, cuts


# ================================================================ products
LAYOUT = [("cottage", -150.0), ("townhouse", -22.0), ("chapel", 150.0)]

PITCH = (
    "## The pitch\n\n"
    "**A village that grows with the family.** Three little wooden houses with frosted windows that glow "
    "warm from inside, a slot-together tree and snowflakes, all on a long walnut base engraved with the "
    "family's name. It goes on the mantel the day after Thanksgiving and becomes the thing the kids "
    "switch on every evening until New Year.\n\n"
    "- **Add a house each year.** Every house design also sells on its own as an add-on house "
    "(`christmas-village-addon-house`) with its own small walnut lot engraved with the year, which "
    "lines up next to the village. One purchase becomes an annual tradition and repeat order: "
    "a new baby, a new home, a first Christmas together all get their own house.\n"
    "- **Built together, kept for decades.** It arrives as engraved flat boards and slots together "
    "at the kitchen table in about an hour, so building it is part of the gift.\n"
    "- **Safe, real glow.** Battery LED tealights (timer models) light each house; no flame near wood.\n"
    "- **Personal at a glance.** The family name is the first thing you read; change it per order "
    "in one line.\n"
    "- **Easy to gift and ship.** Flat-packed, about 50 x 33 cm, no fragile glass.\n\n")


def touch_points(slug, sheets):
    return (
        "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
        f"| Cut + engrave all parts ({sheets}); engraving on the top face only; parts left in the sheet on "
        "small tabs and packed flat | Fabricator (e.g. Pololu) | No sanding, staining or gluing by us |\n"
        "| LED tealights, brass bollards (3/8 in rod cut to 3/4 in), felt pads, 1 oz wood glue | Hardware supplier "
        "(catalog) | Pre-counted bag per kit SKU |\n"
        "| Assembly (about 60 min + 15 min glue time for chimneys, doors and steps) | Customer | Printed card / QR video |\n"
        f"| Per-order name: edit the text, run `python run_kits.py {slug}`, proof and send the changed deck SVG | "
        "Andrew | Remove it with the shared order form: it writes the name, runs the generator and emails the deck "
        "SVG + proof PNG to the fabricator; only the deck changes per order, everything else can be pre-cut in stock |\n"
        "| Pairing the hardware bag with the sheets | Andrew (until the fabricator stocks the bags) | Remove it: the "
        "supplier ships labelled bags to the fabricator in bulk, or straight to the customer |\n"
        "| First article / test cut (finger joints, house lift-off fit, pane slots, bollard press fit, roof tabs) | "
        "Andrew (once) | Fold into the batched tolerance-comb test order for all kits, then re-run |\n\n"
        "No stain or paint by us. Optional finish (customer): a wipe of paste wax on the walnut base.")


ASSEMBLY_HOUSE = [
    "Peel the protective film off every frosted acrylic pane. Handle them by the edges.",
    "Stand each house's panes in their deck slots: the two big gable-shaped panes front and back, the two "
    "narrow panes at the sides. They stand just inside where the walls will go.",
    "Build each house: push the two side walls into the front and back gable walls at the finger-jointed "
    "corners (tap home with a block of wood). Lay the two maple roof panels on so the gable tabs pop through "
    "their slots; the longer panel goes on the right and laps over the shorter one at the ridge.",
    "Glue the two walnut chimney layers together, then glue the chimney onto the roof where the cut-out "
    "slope matches, and glue the cap on top. Glue the door, door frame or porch onto the front wall "
    "(the door's round window lines up with the hole in the wall).",
]


@product
def christmas_village(name=FAMILY):
    z0 = BH
    parts, comps, cuts = [], [], []
    for key, x in LAYOUT:
        p, c, k = house_parts(key, x, HOUSE_Y, z0)
        parts += p
        comps += c
        cuts += k
    snow_x = (-192.0, 192.0)
    dparts, dcomps, dcuts = deco_parts(z0, snow_x, (62.0, -4.0),
                                       [(-226.0, -47.0), (-80.0, -30.0), (34.0, -30.0), (226.0, -47.0)])
    max_w = 2 * (min(abs(snow_x[0]), abs(snow_x[1])) - 28 - 10)
    eng = name_engraving(name, BL, BD, max_w)
    base = base_box(BL, BD, BH, cuts + dcuts, eng, "base",
                    "Name engraved on the top face along the front; the houses, panes, tree, snowflakes "
                    "and bollards all locate in its slots and holes")
    parts = base + parts + dparts
    comps += dcomps + [Component("felt_pad", "cyl", (6.0, 1.5), "rubber",
                                 [Pose((sx * (BL / 2 - 14), sy * (BD / 2 - 14), -1.5)) for sx in (-1, 1) for sy in (-1, 1)])]
    top = max(HOUSES[k]["Hw"] + HOUSES[k]["W"] / 2 + HOUSES[k]["chimney"]["above"] + 15 for k, _ in LAYOUT) + BH
    hmax = BH + max(roof_geom(HOUSES[k])[1] for k, _ in LAYOUT)
    sheets = ("walnut 6.4 mm x 1, walnut 3.2 mm x 1, maple 3.2 mm x 2, frosted acrylic 3 mm x 1 (tight nest, about 73% fill; allow 2), "
              "all 12 x 20 in")
    return Product(
        "christmas-village", "Christmas Village (3 Houses)", 149, "seasonal",
        f"Slot-together Christmas village, {BL:.0f} x {BD:.0f} mm base, about {hmax + 4:.0f} mm tall at the "
        f"townhouse ridge ({BL / 25.4:.1f} x {BD / 25.4:.1f} x {(hmax + 4) / 25.4:.1f} in). Three wooden houses "
        f"(walnut cottage, maple townhouse, walnut chapel house) with maple roofs and frosted acrylic windows lit "
        f"by LED tealights, two snowflakes, a slot-together tree and brass bollards on a long walnut base "
        f"engraved \"{name}\". Every house also sells alone as an add-on: add a house each year.",
        parts, components=comps, priority=1, camera="front_3q", stand="table",
        hardware=[
            "3 x warm-white flameless LED tealight, 38 mm dia, CR2032 battery (included), ideally with a 6 h timer",
            "4 x solid brass round rod 3/8 in (9.5 mm) x 3/4 in (19 mm) - bollards, press fit in the deck",
            "4 x self-adhesive felt pads, 12 mm round",
            "Wood glue, 1 oz (chimneys, doors, porch, steps)",
        ],
        assembly=[
            "Base: push the walnut front, back and end aprons into the deck's finger joints and into each other "
            "at the corners (name side of the deck up, name toward the front). Tap home with a block of wood. "
            "Stick a felt pad under each corner.",
        ] + ASSEMBLY_HOUSE + [
            "Set the houses on the deck over their panes: cottage on the left, tall townhouse in the middle, "
            "chapel house on the right. Their wall tabs drop loosely into the deck so each house lifts straight off.",
            "Glue each house's maple steps together and onto the deck in front of its door.",
            "Slide the two tree halves together at their slots (a cross) and push the trunk tabs into the "
            "cross-shaped slot between the townhouse and the chapel house. Push the two snowflakes into their "
            "slots at the front corners.",
            "Press the four brass bollards into their holes along the front (a few taps with a block of wood).",
            "To light it: lift a house off, switch its tealight on, stand it in the middle between the panes "
            "and put the house back. Repeat for each house.",
        ],
        sample_text=name,
        personalization="Family name engraved on the base (top face, front edge; shrinks to fit about 300 mm, "
                        "about 24 characters at full size)",
        process_notes=(
            PITCH +
            "## Production notes\n\n"
            "Price $149 is an estimate, not a costed figure (wooden light-up Christmas villages retail about "
            "$60-180; this one is personalised hardwood with 3 tealights). Add-on house: $39 estimate. "
            f"Sheets (12 x 20 in): {sheets}. The base deck (480 mm) is the largest part and fits the 508 mm sheet "
            "length. All engraving is on the deck's top face only (no side-face or back-face engraving). "
            "Houses sit on loose tabs (+0.3 mm clearance) so they lift off for the tealights; panes are a snug "
            "slot fit and stay standing on the deck. Bollard holes are drawn at 9.40 mm for a press fit on "
            "3/8 in rod. Needs a test cut: finger joints, the roof-tab fit, the house lift-off fit, the pane "
            "slots and the bollard press fit. The 3D render shows the village unlit; the real one glows "
            "through the frosted windows."
            + touch_points("christmas-village", sheets)),
    )


@product
def christmas_village_addon(style="cottage", year=ADDON_YEAR):
    """Single add-on house on its own short walnut lot, engraved with the year."""
    h = HOUSES[style]
    z0 = BH
    parts, comps, cuts = house_parts(style, 0.0, HOUSE_Y, z0)
    dparts, dcomps, dcuts = deco_parts(z0, (), (0, 0), [(-LOT_L / 2 + 14, -30.0), (LOT_L / 2 - 14, -30.0)])
    dparts = [p for p in dparts if not p.name.startswith("tree")]
    dcuts = dcuts[2:] if len(dcuts) > 2 else []
    eng = name_engraving(year, LOT_L, BD, LOT_L - 50)
    base = base_box(LOT_L, BD, BH, cuts + dcuts, eng, "lot",
                    "Year engraved on the top face; sits in line with the village base")
    sheets = "walnut 6.4 mm x 1 (shared), walnut or maple 3.2 mm part-sheet, frosted acrylic 3 mm part-sheet"
    return Product(
        "christmas-village-addon-house", f"Christmas Village Add-on House ({h['title']})", 39, "seasonal",
        f"One extra house for the Christmas Village ({h['title']}, {h['W']:.0f} mm wide) on its own "
        f"{LOT_L:.0f} x {BD:.0f} mm walnut lot engraved \"{year}\", the same height and depth as the village "
        f"base so it lines up at either end. Frosted windows lit by an LED tealight. Styles: "
        + ", ".join(HOUSES) + ".",
        base + parts + dparts, components=comps + dcomps, priority=1, camera="front_3q", stand="table",
        hardware=["1 x warm-white flameless LED tealight, 38 mm, CR2032, timer",
                  "2 x solid brass round rod 3/8 in x 3/4 in - bollards",
                  "4 x self-adhesive felt pads, 12 mm", "Wood glue, 1 oz"],
        assembly=["Lot: push the aprons into the deck's finger joints (year side up, toward the front); "
                  "add the felt pads."] + ASSEMBLY_HOUSE + [
                  "Set the house on the lot over its panes and glue the steps in front of the door. "
                  "Press in the two brass bollards. Lift the house off to switch the tealight on.",
                  "Stand the lot at either end of the village base."],
        sample_text=year,
        personalization="Year (or a short name / '1st Christmas') on the lot top face; house style: "
                        + " / ".join(HOUSES),
        process_notes=("Add-on SKU built from the same house functions as the village "
                       "(`house_parts(style, ...)`); call christmas_village_addon(style=..., year=...). "
                       "Price $39 is an estimate. Needs the same test cut as the village."
                       + touch_points("christmas-village-addon-house", sheets)),
    )


# ================================================================== LITE variant
# christmas-village-lite: the same three houses (walnut cottage, maple townhouse, walnut chapel), maple
# roofs, chimneys, doors, slot-together tree and LED tealights, on a BOUGHT solid walnut plank engraved with
# the family name. Houses are butt-glued plain walls (no finger joints, no deck tabs), each window is one
# opening (no cut mullions) backed by vellum instead of 4 acrylic panes, back walls are plain, one chimney
# layer, no steps / snowflakes / bollards. Replaces the 5-part finger-jointed walnut base box.
MATERIALS.setdefault("walnut_plank_blank", dict(
    t=19.0, label='Solid walnut plank 16 x 5 x 3/4 in, eased edges (bought blank, top face engraved only)',
    render="walnut", laser=False))
PLANK_T = 19.0
LBL = 406.0           # 16 in plank (fits a standard box; the full base is 480 mm)
LITE_HW_COST = 6.0     # ESTIMATE: 3 LED tealights, 1 vellum sheet, 4 felt pads, glue


def _lite_openings(items):
    out = []
    for it in items:
        k = it[0]
        if k == "grid":                       # one plain opening, no mullions
            out.append(G.rect(it[3], it[4], it[1], it[2]))
        elif k in ("round", "roundx"):
            out.append(G.circle(it[1], it[2], it[3], 48))
        elif k == "arch":
            cx, z0, w, h = it[1:5]
            out.append(G.arch_top(w, h, cx - w / 2, z0, rise=w / 2))
    return unary_union(out)


LITE_K = 0.8          # houses at 80% of the full size


def _lite_spec(h, k=LITE_K):
    """House spec scaled by k (walls, openings, door, chimney); roof pitch and overhangs unchanged."""
    def op(it):
        if it[0] == "grid":
            return ("grid", it[1] * k, it[2] * k, it[3] * k, it[4] * k)
        if it[0] in ("round", "roundx"):
            return (it[0], it[1] * k, it[2] * k, it[3] * k)
        return ("arch", it[1] * k, it[2] * k, it[3] * k, it[4] * k)
    d = {kk: (v * k if kk in ("cx", "w", "h", "z0", "win_r", "win_z") else v) for kk, v in h["door"].items()}
    ch = dict(h["chimney"], cx=h["chimney"]["cx"] * k, from_front=h["chimney"]["from_front"] * k,
              w=h["chimney"]["w"] * k, above=h["chimney"]["above"] * k)
    return dict(h, W=h["W"] * k, Dp=h["Dp"] * k, Hw=h["Hw"] * k, front=[op(i) for i in h["front"]],
                back=[], side=[], door=d, chimney=ch)


def lite_house_parts(key, ox, oy, z0):
    h = _lite_spec(HOUSES[key])
    W, Dp, Hw = h["W"], h["Dp"], h["Hw"]
    tw = MATERIALS[h["wall"]]["t"]
    p, apex, _, SL, SR = roof_geom(h)
    tri = Polygon([(0, Hw - 0.01), (W, Hw - 0.01), (W / 2, apex)])
    gable = unary_union([G.rect(W, Hw), tri])
    front = gable.difference(_lite_openings(h["front"]))
    side = G.rect(Dp - 2 * tw, Hw).difference(affinity.translate(_lite_openings(h["side"]), -tw, 0))
    hidden = "birch_3"    # back + sides face the wall on a mantel: cheaper Baltic birch
    parts = [
        Part(f"{key}_wall_front", h["wall"], front, poses=[wall_pose("front", W / 2, Dp / 2, tw, 0, z0, ox, oy)],
             note="Front gable with the windows and door opening; vellum glued behind the windows."),
        Part(f"{key}_wall_back", hidden, gable, poses=[wall_pose("back", W / 2, Dp / 2, tw, 0, z0, ox, oy)],
             note="Plain back gable (hidden: Baltic birch)."),
        Part(f"{key}_wall_side", hidden, side,
             poses=[wall_pose(s, Dp / 2 - tw, W / 2, tw, 0, z0, ox, oy) for s in ("right", "left")],
             note="2 plain side walls (birch), glued between the gables."),
    ]
    pd = math.degrees(p)
    c, s = math.cos(p), math.sin(p)
    Lr = Dp + 2 * OVY
    parts.append(Part(f"{key}_roof_right", h["roof"], G.rect(Lr, SR),
                      poses=[Pose((ox + W / 2 + OV * c, oy - Dp / 2 - OVY, z0 + Hw - OV * s), (pd, 0, 90))],
                      note="Glued on the gable slopes; laps over the left panel at the ridge."))
    parts.append(Part(f"{key}_roof_left", h["roof"], G.rect(Lr, SL),
                      poses=[Pose((ox - W / 2 - OV * c, oy + Dp / 2 + OVY, z0 + Hw - OV * s), (pd, 0, -90))]))
    chs, _ = chimney_shape(h)
    minx, minz = chs.bounds[0], chs.bounds[1]
    yb = -Dp / 2 + h["chimney"]["from_front"]
    parts.append(Part(f"{key}_chimney", W3, affinity.translate(chs, -minx, -minz),
                      poses=[Pose((ox + minx, oy + yb, z0 + minz), (90, 0, 0))], note="Glue onto the roof."))
    d = h["door"]
    if d["kind"] in ("framed", "porch"):
        door = G.rect(d["w"], d["h"]).difference(G.circle(d["w"] / 2, d["win_z"] - d["z0"], d["win_r"], 48))
        x0 = d["cx"] - d["w"] / 2
        parts.append(Part(f"{key}_door", M3 if h["wall"] == W3 else W3, door,
                          poses=[wall_pose("front", W / 2, Dp / 2 + T3, T3, x0, z0 + d["z0"], ox, oy)],
                          note="Door applique, glued over the round hole in the front wall."))
    comps = [Component(f"{key}_led_tealight", "cyl", (TEA_R, TEA_H), "cream", [Pose((ox, oy, z0))]),
             Component(f"{key}_led_flame", "cyl", (3.0, 8.0), "brass", [Pose((ox, oy, z0 + TEA_H))])]
    return parts, comps


@product
def christmas_village_lite(name=FAMILY):
    z0 = PLANK_T
    parts, comps = [], []
    for key, x in (("cottage", -135.0), ("townhouse", -25.0), ("chapel", 125.0)):
        p, c = lite_house_parts(key, x, HOUSE_Y, z0)
        parts += p
        comps += c
    cut_base = lambda g: g.intersection(box(-1e3, T6, 1e3, 1e3))     # no deck slot: stands on its cross
    k = LITE_K
    ta, off = tree(False)
    tb, _ = tree(True)
    ta, tb = (affinity.scale(cut_base(g), k, k, origin=(0, T6)) for g in (ta, tb))
    off *= k
    tx, ty = 49.0, HOUSE_Y - 4.0
    parts.append(Part("tree_a", M3, ta, poses=[Pose((tx - off, ty + T3 / 2, z0 - T6), (90, 0, 0))],
                      note="Slot from the bottom; slides down over tree_b"))
    parts.append(Part("tree_b", M3, tb, poses=[Pose((tx - T3 / 2, ty - off, z0 - T6), (90, 0, 90))],
                      note="Slot from the top"))
    eng = affinity.translate(G.text(name.upper(), "serif", 8.0, LBL / 2, BD / 2 + TEXT_Y + 3.0, "center", 1.4, 260.0), 0, 0)
    parts.insert(0, Part("walnut_plank_base", "walnut_plank_blank", G.rect(LBL, BD), engrave=eng, thickness=PLANK_T,
                         cut=False, poses=[Pose((-LBL / 2, -BD / 2, 0.0))],
                         note="BOUGHT solid walnut plank 16 x 5 x 3/4 in; name engraved on the top face along the "
                              "front edge (outline = reference only, not cut)."))
    comps.append(Component("felt_pad", "cyl", (6.0, 1.5), "rubber",
                           [Pose((sx * (LBL / 2 - 14), sy * (BD / 2 - 14), -1.5)) for sx in (-1, 1) for sy in (-1, 1)]))
    hmax = PLANK_T + max(roof_geom(_lite_spec(HOUSES[k]))[1] for k, _ in LAYOUT)
    prod = Product(
        "christmas-village-lite", "Christmas Village LITE (3 Houses)", 179, "seasonal",
        f"LITE Christmas village on a bought solid walnut plank {LBL:.0f} x {BD:.0f} mm engraved \"{name}\", about "
        f"{hmax:.0f} mm tall: three wooden houses (walnut cottage, maple townhouse, walnut chapel house) with maple "
        "roofs, chimneys and doors, windows glowing through vellum from LED tealights, and a slot-together tree.",
        parts, components=comps, priority=1, camera="front_3q", stand="table",
        hardware=[
            "1 x solid walnut plank 16 x 5 x 3/4 in (bought blank, family name engraved on the top face)",
            "3 x warm-white flameless LED tealight, 38 mm, CR2032, ideally with a 6 h timer",
            "1 x A4 sheet of translucent vellum (window glow; cut to size behind the windows)",
            "4 x 12 mm felt pads; wood glue 1 oz",
        ],
        assembly=[
            "Glue a piece of vellum behind each window of the front gables.",
            "Build each house: glue the two side walls between the front and back gables (square on a flat "
            "table), then glue the two roof panels on the gable slopes, the longer panel lapping over the ridge. "
            "Glue the chimney onto the roof and the door over the round hole.",
            "Slide the two tree halves together at their slots. Stick the felt pads under the plank.",
            "Switch on a tealight, stand it on the plank and set a house over it: cottage left, townhouse middle, "
            "chapel right, tree between townhouse and chapel. The houses lift straight off.",
        ],
        sample_text=name,
        personalization="Family name engraved on the plank top face (by the trophy shop / fabricator).",
        process_notes=(
            "LITE variant of christmas-village for outsourced production (see 09_Ideabook/LITE_VARIANTS.md). Price "
            "$179 (full version $149; at $149 the lite version makes about 43%). Changes: the finger-jointed 5-part walnut base box (~$80 of walnut) becomes "
            "a bought walnut plank; house walls are plain butt-glued panels (no finger joints, no deck tabs), each "
            "window is a single opening instead of cut mullions, houses and tree at 80% size on a 16 in plank, back and side walls plain "
            "Baltic birch (they face the wall), 4 acrylic panes per house "
            "become vellum, chimney is 1 layer of walnut 3.2 instead of 2 x 6.4 + cap; door frame, porch, steps, "
            "snowflakes and bollards dropped. Sheets: walnut 3.2, maple 3.2 and birch 3 (part sheets).\n\n"
            "## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
            "| Cut all house and tree parts (no per-order changes), pack flat | Fabricator (e.g. Pololu) |\n"
            "| Supply the walnut plank and engrave the family name | Trophy shop / fabricator with a bed >= 20 in |\n"
            "| Tealights, vellum, pads, glue | Hardware supplier |\n| Assembly (about 60 min) | Customer |\n"
            "| Family name per order | Andrew, until a web order form sends it |\n"),
    )
    prod._hw_cost = LITE_HW_COST
    return prod
