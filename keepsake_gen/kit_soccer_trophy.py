"""Kit: soccer ball sliceform on a goal (concept round6 #47, `47-soccer.png`).

A sliceform soccer ball - 6 thin radial walnut meridian ribs (3.2 mm) crossing
5 thin horizontal maple ring annuli with half-depth slots, egg-crate style - rests in front of a
small laser-cut goal: a maple portal frame, two tapered side frames (maple frame +
clear acrylic net layer) and an acrylic roof net and slanted back net, all engraved
with a net grid. Everything stands in slots in the top of a finger-jointed walnut
"pitch" box engraved with field lines. A gold/black engraving-plastic plate on the
front reads the plate text (parameter).

Ball slots use the slot-from-intersection method of kit_puzzle_cup.py: the rib/ring
crossing is split at its midpoint r_mid; ribs are slotted from their INNER edge to
r_mid, rings from their OUTER edge to r_mid, so every rib slides radially in from
outside and the rings stay closed loops. Because the ball is symmetric, ring pairs
(+z / -z) are identical and all ribs share one slot pattern.

World axes: X right, -Y toward the viewer, Z up, mm. Base centred on the origin.
Run `python kit_soccer_trophy.py` for the self-check.
"""
import math

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import geom as G
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# new material (plate), reusing an existing render key
MATERIALS.setdefault("gold_black_1_6", dict(
    t=1.6, label='Two-tone engraving plastic, brushed gold / black core 1/16" (1.6 mm, LaserMax type)',
    render="brushed_gold", laser=True))

SLUG = "soccer-trophy"
PLATE_TEXT = "UNITED FC U12 — GOLDEN BOOT"      # exact text, round6/PROMPT.md #47

CL = SLOT_CLEARANCE
T3 = MATERIALS["maple_3"]["t"]           # 3.2 (walnut_3 same)
T6 = MATERIALS["walnut_6"]["t"]          # 6.4
TA = MATERIALS["acrylic_clear_3"]["t"]   # 3.0
TP = MATERIALS["gold_black_1_6"]["t"]

# ---------------------------------------------------------------- base (pitch box)
BL, BW, BH = 280.0, 190.0, 44.0          # x, y, z
Z0 = BH                                  # pitch surface
OX, OY = -BL / 2, -BW / 2

# ---------------------------------------------------------------- ball
R_BALL = 55.0
N_RIBS = 6
W_RIB = 9.0                             # thin meridian band (true sphere surface inward)
R_CORE = 6.0
RING_PROTRUDE = 0.8
RING_W_IN = 4.5                         # ring material inside the slot split r_mid
RING_MID = [-40.0, -20.0, 0.0, 20.0, 40.0]
RIB_PHASE = 30.0                        # rib angles offset so meridians face the viewer
BALL_XY = (-70.0, -38.0)
FOOT = (6.6, 11.5)                       # radial span of the foot tab (walnut ribs)

# ---------------------------------------------------------------- goal
GW, GH = 196.0, 118.0                    # front frame outer
POST = 14.0                              # front frame member width
DB, DT = 64.0, 40.0                      # side frame depth at bottom / top
SBAR = 10.0                              # side frame member width
YG = 28.0                                # back face of the front frame
TS = T3 + TA                             # side sandwich thickness (maple + acrylic)
XSC = GW / 2 - POST / 2                  # side sandwich centre plane |x|
XSI, XSO = XSC - TS / 2, XSC + TS / 2    # inner / outer face |x|
TENONS = [(14.0, 26.0), (54.0, 66.0), (96.0, 108.0)]   # side front tenons (v)
SIDE_TABS = [(8.0, 20.0), (40.0, 52.0)]                 # side bottom tabs (u)
NET_PITCH, NET_W = 7.5, 0.45

# ---------------------------------------------------------------- plate
PW, PH = 200.0, 24.0
PZ = (BH - PH) / 2
PIN_X = PW / 2 - 7.0


# ================================================================ ball geometry
def rib_base():
    """Rib outline in its plane: x = radius from the ball axis, y = height from centre."""
    P = G.circle(0, 0, R_BALL, 128)
    band = P.difference(G.circle(0, 0, R_BALL - W_RIB, 128))
    rib = band.intersection(box(R_CORE, -R_BALL - 1, R_BALL + 1, R_BALL + 1))
    rib = rib.buffer(-0.6, quad_segs=6).buffer(0.6, quad_segs=6)
    return max(G.polys(rib), key=lambda p: p.area).simplify(0.02)


def span(shape, z):
    seg = LineString([(-1, z), (1000, z)]).intersection(shape)
    b = seg.bounds
    return b[0], b[2]


def ring_specs(rib):
    out = []
    for j, zm in enumerate(RING_MID):
        z = zm - T3 / 2
        zs = np.linspace(z - CL / 2, z + T3 + CL / 2, 9)
        ins, outs = zip(*[span(rib, zz) for zz in zs])
        r_mid = (max(ins) + min(outs)) / 2
        r_out = max(outs) + RING_PROTRUDE
        r_in = r_mid - RING_W_IN
        key = "ABC"[int(round(abs(zm) / 20.0))]
        out.append(dict(j=j, key=key, z=z, r_in=r_in, r_out=r_out, r_mid=r_mid))
    return out


def rib_angle(i):
    return RIB_PHASE + 360.0 * i / N_RIBS


def ball_geometry():
    rib = rib_base()
    rings = ring_specs(rib)
    zbot = rib.bounds[1]                     # lowest point -> rests on the pitch
    zc = Z0 - zbot                           # world z of the ball centre
    slots = unary_union([box(-1, rg["z"] - CL / 2, rg["r_mid"], rg["z"] + T3 + CL / 2) for rg in rings])
    plain = rib.difference(slots)
    foot = box(FOOT[0], zbot - T6, FOOT[1], zbot + 3.0)
    footed = unary_union([rib, foot]).difference(slots)
    plain = max(G.polys(plain), key=lambda p: p.area)
    footed = max(G.polys(footed), key=lambda p: p.area)
    return rib, rings, zc, zbot, plain, footed


def ball_parts():
    rib, rings, zc, zbot, plain, footed = ball_geometry()
    bx, by = BALL_XY
    walnut_poses, maple_poses = [], []
    for i in range(N_RIBS):
        th = rib_angle(i)
        n = (math.sin(math.radians(th)), -math.cos(math.radians(th)))
        pose = Pose((bx - T3 / 2 * n[0], by - T3 / 2 * n[1], zc), (90, 0, th))
        (walnut_poses if i % 2 == 0 else maple_poses).append(pose)
    parts = [
        Part("ball_rib_footed", "walnut_3", footed, poses=walnut_poses,
             note="6 walnut ribs with a foot (every other slice). The small foot tab at the bottom drops into "
                  "the pitch; slots open on the inner edge."),
        Part("ball_rib_plain", "walnut_3", plain, poses=maple_poses,
             note="6 walnut ribs without a foot tab; they go between the footed ribs."),
    ]
    by_key = {}
    for rg in rings:
        by_key.setdefault(rg["key"], []).append(rg)
    for key in "ABC":
        rgs = by_key[key]
        rg = rgs[0]
        sh = G.circle(0, 0, rg["r_out"], 96)
        if rg["r_in"] > 0:
            sh = sh.difference(G.circle(0, 0, rg["r_in"], 96))
        notches = [affinity.rotate(box(rg["r_mid"], -(T3 + CL) / 2, rg["r_out"] + 2, (T3 + CL) / 2),
                                   rib_angle(i), origin=(0, 0)) for i in range(N_RIBS)]
        sh = max(G.polys(sh.difference(unary_union(notches))), key=lambda p: p.area)
        poses = [Pose((bx, by, zc + r["z"]), (0, 0, 0)) for r in rgs]
        where = "equator" if key == "A" else f"{abs(RING_MID[rg['j']]):.0f} mm above and below the equator"
        parts.append(Part(f"ball_ring_{key}", "maple_3", sh, poses=poses,
                          note=f"Ring {key} ({where}); 12 identical notches, one per rib. A thin open annulus."))
    return parts, rings, zc, zbot


# ================================================================ goal geometry
def side_section():
    """Side frame geometry in its own plane: u = world y - YG (back), v = height above pitch."""
    outer = Polygon([(0, 0), (DB, 0), (DT, GH), (0, GH)])
    opening = outer.buffer(-SBAR, join_style="mitre")
    # slanted back bar centre line, direction d (up the slope) and inward normal
    L = math.hypot(DT - DB, GH)
    d = ((DT - DB) / L, GH / L)
    n_in = (-d[1], d[0])
    c0 = (DB + SBAR / 2 * n_in[0], 0 + SBAR / 2 * n_in[1])

    def C(s, w=0.0):
        return (c0[0] + s * d[0] + w * n_in[0], c0[1] + s * d[1] + w * n_in[1])

    def strip(s0, s1, half):
        return Polygon([C(s0, -half), C(s1, -half), C(s1, half), C(s0, half)])

    # back net extent: bottom corner on the pitch, top corner 0.5 below the roof
    zr0 = GH - SBAR / 2 - TA / 2                       # roof bottom face
    # s at which the lower (outer, w=-TA/2) corner is at v=0.2
    s0 = (0.2 - C(0, -TA / 2)[1]) / d[1]
    s0 = max(s0, (0.2 - C(0, TA / 2)[1]) / d[1])
    s1 = (zr0 - 0.6 - C(0, TA / 2)[1]) / d[1]
    s1 = min(s1, (zr0 - 0.6 - C(0, -TA / 2)[1]) / d[1])
    back_tabs = [(s0 + 14, s0 + 28), (s1 - 30, s1 - 16)]
    # roof depth: stop 0.4 short of the back net's inner face at the roof top
    v_top = zr0 + TA
    s_at = (v_top - C(0, TA / 2)[1]) / d[1]
    u_back = C(s_at, TA / 2)[0] - 0.4
    roof_tabs = [(5.0, 17.0), (u_back - 14.0, u_back - 4.0)]
    mort = [box(u0 - CL / 2, zr0 - CL / 2, u1 + CL / 2, zr0 + TA + CL / 2) for u0, u1 in roof_tabs]
    mort += [strip(a - CL / 2, b + CL / 2, TA / 2 + CL / 2) for a, b in back_tabs]
    tenons = [box(-T6, a, 0.01, b) for a, b in TENONS]
    tabs = [box(a, -T6, b, 0.01) for a, b in SIDE_TABS]
    return dict(outer=outer, opening=opening, d=d, n_in=n_in, C=C, strip=strip, s0=s0, s1=s1,
                back_tabs=back_tabs, roof_tabs=roof_tabs, zr0=zr0, u_back=u_back,
                mortises=unary_union(mort), tenons=unary_union(tenons), tabs=unary_union(tabs))


def net_grid(region, pitch=NET_PITCH, w=NET_W, angle=0.0):
    minx, miny, maxx, maxy = region.bounds
    lines = []
    x = minx + (((maxx - minx) % pitch) / 2 or pitch / 2)
    while x < maxx:
        lines.append(G.line_rect(x, miny - 1, x, maxy + 1, w))
        x += pitch
    y = miny + (((maxy - miny) % pitch) / 2 or pitch / 2)
    while y < maxy:
        lines.append(G.line_rect(minx - 1, y, maxx + 1, y, w))
        y += pitch
    border = region.difference(region.buffer(-w * 1.6, join_style="mitre"))
    return unary_union(lines + [border]).intersection(region)


def goal_parts():
    S = side_section()
    parts, comps = [], []
    # ---- front portal frame (maple 6.4), upright, back face at y = YG
    outer = G.rect(GW, GH)
    opening = G.rect(GW - 2 * POST, GH - POST, POST, 0)
    feet = [box(POST / 2 - 4 + x, -T6, POST / 2 + 4 + x, 0.01) for x in (0, GW - POST)]
    mort = []
    for xc in (GW / 2 - XSC, GW / 2 + XSC):
        for a, b in TENONS:
            mort.append(box(xc - TS / 2 - CL / 2, a - CL / 2, xc + TS / 2 + CL / 2, b + CL / 2))
    front = unary_union([outer.difference(opening)] + feet).difference(unary_union(mort))
    parts.append(Part("goal_front_frame", "maple_6", front,
                      poses=[Pose((-GW / 2, YG, Z0), (90, 0, 0))],
                      note="Goal posts + crossbar. The side frames' tenons show as small squares "
                           "on its face (as in the concept); the two post feet drop into the pitch."))
    # ---- side frames: maple frame (outside) + acrylic net layer (inside)
    full = unary_union([S["outer"], S["tenons"], S["tabs"]]).difference(S["mortises"])
    frame = unary_union([S["outer"].difference(S["opening"]), S["tenons"], S["tabs"]]).difference(S["mortises"])
    side_net_eng = net_grid(S["opening"].buffer(0.8, join_style="mitre")).intersection(full.buffer(-0.4))
    # right side: acrylic at [XSI, XSI+TA], maple at [XSI+TA, XSO]; left side mirrored
    parts.append(Part("goal_side_frame", "maple_3", frame,
                      poses=[Pose((XSI + TA, YG, Z0), (90, 0, 90)), Pose((-XSO, YG, Z0), (90, 0, 90))],
                      note="2 identical. Outside layer of each side; same tabs as the acrylic net layer."))
    parts.append(Part("goal_side_net", "acrylic_clear_3", full, engrave=side_net_eng,
                      poses=[Pose((XSI, YG, Z0), (90, 0, 90)), Pose((-XSO + T3, YG, Z0), (90, 0, 90))],
                      note="2 identical. Inside layer of each side, against the maple frame. Peel the film."))
    # ---- roof net (flat)
    ub = S["u_back"]
    roof = box(-XSI + 0.15, 0.3, XSI - 0.15, ub)
    rtabs = [box(sx * XSI - (0 if sx > 0 else TS), a, sx * XSI + (TS if sx > 0 else 0), b)
             for sx in (-1, 1) for a, b in S["roof_tabs"]]
    roof = unary_union([roof] + rtabs)
    roof_eng = net_grid(box(-XSI + 0.15, 0.3, XSI - 0.15, ub)).intersection(roof.buffer(-0.4))
    parts.append(Part("goal_roof_net", "acrylic_clear_3", roof, engrave=roof_eng,
                      poses=[Pose((0, YG, Z0 + S["zr0"]), (0, 0, 0))],
                      note="Flat roof net; its four tabs go through both layers of the side frames."))
    # ---- back net (slanted)
    s0, s1 = S["s0"], S["s1"]
    back = box(-XSI + 0.15, s0, XSI - 0.15, s1)
    btabs = [box(sx * XSI - (0 if sx > 0 else TS), a, sx * XSI + (TS if sx > 0 else 0), b)
             for sx in (-1, 1) for a, b in S["back_tabs"]]
    back = unary_union([back] + btabs)
    back_eng = net_grid(box(-XSI + 0.15, s0, XSI - 0.15, s1)).intersection(back.buffer(-0.4))
    d, n_in = S["d"], S["n_in"]
    alpha = math.degrees(math.atan2(d[1], d[0]))
    o = S["C"](0, -TA / 2)                       # local origin: outer face, s = 0
    parts.append(Part("goal_back_net", "acrylic_clear_3", back, engrave=back_eng,
                      poses=[Pose((0, YG + o[0], Z0 + o[1]), (alpha, 0, 0))],
                      note="Slanted back net; its four tabs go through the slanted back bars of the "
                           "side frames. Its bottom edge rests on the pitch."))
    return parts, S


# ================================================================ base box
def box_parts(ball_rings_zbot, S):
    t = T6
    rank = {"bottom": 0, "top": 0.5, "front": 1, "back": 2, "left": 3, "right": 4}
    spec = {
        "bottom": (BL, BW, {"v0": "front", "v1": "back", "u0": "left", "u1": "right"}),
        "top":    (BL, BW, {"v0": "front", "v1": "back", "u0": "left", "u1": "right"}),
        "front":  (BL, BH, {"v0": "bottom", "v1": "top", "u0": "left", "u1": "right"}),
        "back":   (BL, BH, {"v0": "bottom", "v1": "top", "u0": "left", "u1": "right"}),
        "left":   (BW, BH, {"v0": "bottom", "v1": "top", "u0": "front", "u1": "back"}),
        "right":  (BW, BH, {"v0": "bottom", "v1": "top", "u0": "front", "u1": "back"}),
    }
    poses = {
        "bottom": Pose((OX, OY, 0), (0, 0, 0)),
        "top":    Pose((OX, OY, BH - t), (0, 0, 0)),
        "front":  Pose((OX, OY + t, 0), (90, 0, 0)),
        "back":   Pose((OX, OY + BW, 0), (90, 0, 0)),
        "left":   Pose((OX, OY, 0), (90, 0, 90)),
        "right":  Pose((OX + BL - t, OY, 0), (90, 0, 90)),
    }
    shapes = {}
    for pname, (A, B, nb) in spec.items():
        edges = {e: rank[pname] < rank[n] for e, n in nb.items()}
        corners = {}
        for cu in ("u0", "u1"):
            for cv in ("v0", "v1"):
                corners[(cu, cv)] = min((pname, nb[cu], nb[cv]), key=lambda n: rank[n]) == pname
        shapes[pname] = G.finger_panel(A, B, t, edges, corners)
    # --- top: slots (world -> local: +BL/2, +BW/2)
    lx, ly = -OX, -OY
    sl = []
    bx, by = BALL_XY
    for i in range(0, N_RIBS, 2):
        s = box(FOOT[0] - CL / 2, -(T3 + CL) / 2, FOOT[1] + CL / 2, (T3 + CL) / 2)
        sl.append(affinity.translate(affinity.rotate(s, rib_angle(i), origin=(0, 0)), bx + lx, by + ly))
    for x in (-GW / 2 + POST / 2, GW / 2 - POST / 2):          # front frame feet
        sl.append(box(x - 4 - CL / 2 + lx, YG - T6 - CL / 2 + ly, x + 4 + CL / 2 + lx, YG + CL / 2 + ly))
    for sx in (-1, 1):                                          # side frame tabs
        x0, x1 = (XSI, XSO) if sx > 0 else (-XSO, -XSI)
        for a, b in SIDE_TABS:
            sl.append(box(x0 - CL / 2 + lx, YG + a - CL / 2 + ly, x1 + CL / 2 + lx, YG + b + CL / 2 + ly))
    top = shapes["top"].difference(unary_union(sl))
    # --- pitch markings (world coords, then to local)
    lw = 1.0
    ins = 8.0
    yg = YG - T6 / 2                     # goal line under the posts
    xf, yf = BL / 2 - ins, -BW / 2 + ins
    m = []

    def rect_line(x0, y0, x1, y1):
        o = box(x0 - lw / 2, y0 - lw / 2, x1 + lw / 2, y1 + lw / 2)
        return o.difference(box(x0 + lw / 2, y0 + lw / 2, x1 - lw / 2, y1 - lw / 2))

    def arc(cx, cy, r, a0, a1):
        pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
               for a in np.linspace(a0, a1, 64)]
        return LineString(pts).buffer(lw / 2, cap_style="flat")

    m.append(rect_line(-xf, yf, xf, yg))                       # touchlines, halfway (front), goal line
    m.append(rect_line(-115, yg - 50, 115, yg))                # penalty area
    m.append(rect_line(-106, yg - 18, 106, yg))                # goal area
    ps = (0.0, yg - 36)
    m.append(G.circle(ps[0], ps[1], 1.6, 24))                  # penalty spot
    a = math.degrees(math.asin(14.0 / 22.0))
    m.append(arc(ps[0], ps[1], 22, -90 - (90 - a), -90 + (90 - a)))   # penalty arc outside the box
    m.append(arc(0, yf, 34, 0, 180))                           # centre circle (half)
    m.append(G.circle(0, yf, 1.8, 24))                         # centre spot
    m.append(arc(-xf, yg, 6, -90, 0))                          # corner arcs on the goal line
    m.append(arc(xf, yg, 6, 180, 270))
    marks = unary_union(m)
    marks = marks.difference(G.circle(ps[0], ps[1], 0.01))
    marks = affinity.translate(marks, lx, ly)
    eng_top = marks.intersection(top.buffer(-0.6)).difference(unary_union(sl).buffer(0.8))
    # --- front wall: pilot holes for the plate pins
    fw = shapes["front"].difference(unary_union(
        [G.circle(BL / 2 + s * PIN_X, PZ + PH / 2, 0.6, 16) for s in (-1, 1)]))
    parts = [
        Part("base_top_pitch", "walnut_6", top, engrave=eng_top, poses=[poses["top"]],
             note="The pitch: engraved field lines; slots take the ball's 6 foot tabs, the goal "
                  "posts and the side frames."),
        Part("base_front", "walnut_6", fw, poses=[poses["front"]],
             note="Front wall; the two 1.2 mm pilot holes take the plate's escutcheon pins."),
        Part("base_back", "walnut_6", shapes["back"], poses=[poses["back"]]),
        Part("base_end", "walnut_6", shapes["left"], poses=[poses["left"], poses["right"]],
             note="2 identical (left and right ends)."),
        Part("base_bottom", "walnut_6", shapes["bottom"], poses=[poses["bottom"]]),
    ]
    return parts


def plate_part(text):
    holes = unary_union([G.circle(PW / 2 + s * PIN_X, PH / 2, 0.8, 24) for s in (-1, 1)])
    shape = G.rrect(PW, PH, 1.5).difference(holes)
    txt = G.text(text, "sans_bold", 8.0, PW / 2, PH / 2 - 4.0, "center", 0.3, PW - 30)
    eng = txt.intersection(shape.buffer(-0.3))
    return Part("name_plate", "gold_black_1_6", shape, engrave=eng,
                poses=[Pose((-PW / 2, OY, PZ), (90, 0, 0))],
                note="Gold/black engraving plastic: the engraving cuts through the gold skin to the "
                     "black core. Two brass escutcheon pins hold it on the front wall.")


# ================================================================ self-check
def self_check():
    rib, rings, zc, zbot, plain, footed = ball_geometry()
    rep = []
    for sh, name in ((plain, "maple rib"), (footed, "walnut rib")):
        for rg in rings:
            solid = box(rg["r_in"], rg["z"], rg["r_mid"], rg["z"] + T3)
            ov = sh.intersection(solid).area
            assert ov < 1e-6, f"{name} hits ring {rg['key']} ({ov:.3f})"
            band = sh.intersection(box(-1, rg["z"], 1000, rg["z"] + T3))
            assert band.is_empty or band.bounds[0] >= rg["r_mid"] - 1e-6
    for a, b in zip(rings, reversed(rings)):
        assert abs(a["r_out"] - b["r_out"]) < 0.05 and abs(a["r_mid"] - b["r_mid"]) < 0.05 \
            and abs(a["r_in"] - b["r_in"]) < 0.05, "ring pair not symmetric"
    for rg in rings:
        rep.append(f"ring {rg['key']} z={rg['z']:.1f} r_in={rg['r_in']:.1f} r_mid={rg['r_mid']:.1f} "
                   f"r_out={rg['r_out']:.1f}")
    # adjacent ribs clear each other at the core
    dth = math.radians(360 / N_RIBS)
    assert R_CORE * math.sin(dth) - T3 / 2 * math.cos(dth) > T3 / 2
    # ball vs goal front face
    r_max = max(rg["r_out"] for rg in rings)
    assert BALL_XY[1] + r_max < YG - T6 - 1.0, "ball touches the goal"
    assert BALL_XY[1] - r_max > OY - 1.0 and BALL_XY[0] - r_max > OX
    # goal section: roof and back net don't collide, mortises inside the frame
    S = side_section()
    roof_sec = box(0.3, S["zr0"], S["u_back"], S["zr0"] + TA)
    back_sec = S["strip"](S["s0"], S["s1"], TA / 2)
    assert roof_sec.intersection(back_sec).area < 1e-6, "roof hits back net"
    assert back_sec.bounds[1] >= 0.0, "back net below the pitch"
    frame = S["outer"].difference(S["opening"])
    assert all(m.buffer(2.0).within(frame) for m in G.polys(S["mortises"])), "mortise too close to the frame edge"
    rep.append(f"ball centre z={zc:.1f}, foot at z={zbot:.1f}; roof depth {S['u_back']:.1f}; "
               f"back net s {S['s0']:.1f}..{S['s1']:.1f}")
    return rep


FULFILMENT = """
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave all laser parts: walnut 6.4 (base box), walnut 3.2 (ball ribs) + maple 3.2 (ball rings, side frames), maple 6.4 (goal frame), clear acrylic 3 (nets), gold/black engraving plastic 1.6 (plate) | Fabricator (e.g. Pololu) | Send the `.svg` files. All engraving is on the top face, no flipping. Every part comes off the laser finished: no sanding, stain, paint or glue by us. Leave the acrylic masking film on for shipping. |
| Pack sheets/parts + hardware bag + assembly card | Fabricator | Flat box about 300 x 210 x 50 mm. |
| Hardware bag: 2 brass escutcheon pins #18 x 1/2 in (+1 spare), 4 felt bumpers 12 mm, optional 20 ml wood glue | Hardware supplier (drop-ship) or stocked by the fabricator | All standard catalog items. |
| Build the box, the ball (the puzzle) and the goal | Customer | About 45-60 min. Box: press-fit, glue optional. Ball and goal: slot together, no glue. |
| Personalised plate | Andrew -> fabricator | Change `PLATE_TEXT` (or call `soccer_trophy(plate_text=...)`) in `kit_soccer_trophy.py`, run `python run_kits.py soccer-trophy`, send the new `name_plate.svg`. Idea to remove it: an order form that writes the text into the generator and emails the plate SVG to the fabricator automatically. |
| First test cut | Andrew (once) | Check slot fits on the real stock: 3.35 mm ball slots, 6.35 mm side-sandwich slots (maple 3.2 + acrylic 3.0 together), 3.15 mm acrylic tab mortises. If the vendor's stock runs thick, raise SLOT_CLEARANCE locally and re-run. After that nothing needs Andrew's hands. |

Optional finish (customer): one thin wipe of Danish oil or paste wax on the walnut box after assembly. Keep it off the engraved lines.
"""


@product
def soccer_trophy(plate_text=PLATE_TEXT):
    ball, rings, zc, zbot = ball_parts()
    goal, S = goal_parts()
    parts = ball + goal + box_parts((rings, zbot), S) + [plate_part(plate_text)]
    comps = [
        Component("plate_pin_head", "cyl", (1.6, 0.9), "brass",
                  [Pose((s * PIN_X, OY - TP, PZ + PH / 2), (90, 0, 0)) for s in (-1, 1)]),
        Component("felt_bumper", "cyl", (6.0, 1.0), "rubber",
                  [Pose((sx * (BL / 2 - 25), sy * (BW / 2 - 22), -1.0), (0, 0, 0))
                   for sx in (-1, 1) for sy in (-1, 1)]),
    ]
    n_pieces = sum(p.qty for p in parts)
    h_all = Z0 + GH
    ball_d = 2 * max(rg["r_out"] for rg in rings)
    summary = (f"Soccer-ball sliceform trophy: a {ball_d:.0f} mm sliceform ball (6 thin walnut meridian "
               f"ribs crossing 5 thin maple ring annuli with half-depth slots) in front of a {GW:.0f} x {GH:.0f} mm maple "
               f"goal with engraved clear-acrylic nets, on a finger-jointed walnut pitch box with engraved "
               f"field lines and a gold plate \"{plate_text}\". {n_pieces} laser pieces, slot-together. "
               f"Overall about {BL:.0f} x {BW:.0f} x {h_all:.0f} mm high (W x D x H).")
    return Product(
        SLUG, "Soccer Ball Sliceform Trophy (Golden Boot Kit)", 89, "award", summary, parts,
        components=comps, camera="front_3q", priority=1,
        hardware=[
            "2 x brass escutcheon pin #18 x 1/2 in, round head (+1 spare): name plate to the front wall",
            "4 x felt bumper 12 mm, self-adhesive, under the base",
            "Optional: wood glue for the base box finger joints (it press-fits dry)",
        ],
        assembly=[
            "Pop all parts out and peel the film off the acrylic nets. Sort: base box (pitch top, "
            "bottom, front, back, 2 ends), ball (3 walnut ribs with a small foot tab, 3 without, "
            "rings A x1, B x2, C x2 - A is the largest, C the smallest), goal (front frame, "
            "2 maple side frames, 2 acrylic side nets, roof net, back net) and the gold plate.",
            "Base: push the front, back and two ends into the bottom panel's finger joints, then "
            "press the engraved pitch top on (goal line toward the back). For a permanent trophy, "
            "run a thin line of wood glue in the joints first.",
            "Plate: hold the gold plate on the front wall over the two pilot holes and tap the "
            "brass escutcheon pins in. Stick the felt bumpers under the base.",
            "Ball: hold ring A (equator) flat. Slide a footed rib onto it from outside, its inner-edge "
            "slots onto one of the ring's notches, foot tab pointing down. Slide the matching "
            "rings onto that rib in order C, B above and B, C below (each slot on the rib "
            "fits exactly one ring size).",
            "Slide the opposite footed rib in, then the remaining ribs one by one from outside, "
            "alternating footed and plain ribs all the way round, until all 6 are in and the outer "
            "edges line up into a sphere.",
            "Set the ball on the pitch at the front left so the three foot tabs drop into "
            "the three small radial slots.",
            "Goal: lay each acrylic side net against a maple side frame (tabs lined up), net on "
            "the inside. Push the two sandwiches' front tenons through the square mortises in "
            "the front frame's posts.",
            "Slide the roof net's four tabs into the top mortises of both side frames, then the "
            "back net's four tabs into the slanted back bars.",
            "Lower the goal onto the pitch so the post feet and side-frame tabs drop into their "
            "slots behind the ball.",
        ],
        sample_text=plate_text,
        personalization="Plate: one line, up to about 32 characters (team + award).",
        process_notes=(
            "Price $89 is a guess at retail (5 sheet types, ~25 pieces, a lot of cut length in the "
            "ball and the net engraving); it needs a costing pass.\n\n"
            "Ball geometry: sphere R=55 mm; each meridian rib is the outer 9 mm band of the sphere's "
            "section (kept 6 mm off the axis), 6 ribs 60 deg apart; each ring a thin flat annulus at "
            "z = 0, +-20, +-40 mm, so the ball reads as an open spherical lattice. Slots come from the rib/ring intersections, split at "
            "the midpoint (ribs slotted from the inner edge, rings from the outer edge), checked by "
            "`python kit_soccer_trophy.py`. Ring pairs are identical, so the ball has only 5 "
            "distinct parts.\n\n"
            "Sheets (305 x 508 mm): walnut 6.4 x2 (top + bottom + front + back fit one sheet; the "
            "two 190 x 44 ends need a second - batch two kits on 3 sheets), maple 3.2 x1, walnut "
            "3.2 x1 (6 ribs, a 305 x 130 offcut is enough), maple 6.4 x1 (goal frame only, "
            "an offcut), clear acrylic 3 x1, gold/black plastic one 210 x 30 blank. Every part fits "
            "the sheet; largest is the pitch top 280 x 190 mm.\n\n"
            "Differences from the concept: the engraved pitch lines on walnut read darker than "
            "the walnut (a laser burns, it cannot make light lines); the concept's pale lines would "
            "need a maple inlay or a white paint-fill (customer recipe: rub white acrylic paint into "
            "the lines, wipe the surface with a damp cloth before it dries). The plate is gold/black "
            "engraving plastic instead of brass so it can be cut and engraved on the same CO2 laser; "
            "real engraved brass would need a trophy shop or a fibre laser. Box corners use the "
            "standard finger joint; the concept's contrasting corner keys are not reproduced.\n"
            + FULFILMENT),
    )


if __name__ == "__main__":
    for line in self_check():
        print(line)
    p = soccer_trophy()
    for part in p.parts:
        b = part.shape.bounds
        w, h = b[2] - b[0], b[3] - b[1]
        ok = (w <= 305 and h <= 508) or (w <= 508 and h <= 305)
        print(f"{part.name:20} {part.material:16} x{part.qty} {w:6.1f} x {h:6.1f} {'' if ok else 'TOO BIG'}")
    print(p.summary)
