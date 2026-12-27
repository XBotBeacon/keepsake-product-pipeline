"""Kit: puzzle trophy cup (concept round4 #23, `23-puzzle-cup.png`).

A two-handled trophy cup built entirely from interlocking flat slices: N radial
ribs (vertical slices through the axis, alternating walnut / birch) cross M
horizontal rings with half-depth slots, egg-crate style, on a slot-together
hexagonal box base engraved "ESCAPE ROOM MASTERS 2026".

Everything is generated from ONE profile curve r(z) (the cup's surface of
revolution):
    rib    = the profile band of width W_RIB (true normal offset of the profile),
             kept outside a small core radius so the 12 ribs never touch at the axis
    ring j = a flat annulus (or disc in the stem) at height z_j, its outer edge
             W_RING_PROTRUDE proud of the ribs
    slots  = computed from each rib/ring intersection: the crossing runs radially
             from the rib's inner edge to its outer edge, and is split at its midpoint
             r_mid. Ribs are slotted from their INNER edge to r_mid, rings from their
             OUTER edge to r_mid, so every rib slides radially IN from outside the
             cup and the rings stay closed loops (a provably collision-free order,
             checked by self_check()).
Every slice carries an engraved ID (ribs V1..V12, rings H1..H9) plus small
labels next to each slot telling which slice goes there, so it assembles like a
numbered puzzle. Two ribs (V1, V7) carry the handles; each handle gets two birch
cheeks pinned with brass dowels (layered look of the concept).

FIX 2026-10-29 (audit 1 #26: see-through skeleton instead of the concept's filled walls; slice
labels on hero faces). 48 flat infill panels (checkerboard walnut / birch) fill every rib gap of
the bowl between rings H5..H9, set back to the ribs' mid-depth; each has a tab into a slot in the
ring below and is trapped by the ribs and the ring above (no glue). Rib labels now sit on the
inner half of each rib (behind the infill), ring labels on the ring undersides. Maple -> birch;
the base top and bottom are birch 6. Previous version: _replaced/kit_puzzle_cup_pre_fix.py.

World axes: X right, -Y toward the viewer, Z up, mm. Cup axis on the origin.
Run `python kit_puzzle_cup.py` for the self-check and a nesting estimate.
"""
import math

import numpy as np
from scipy.interpolate import PchipInterpolator
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import geom as G
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# ---------------------------------------------------------------- parameters
SLUG = "puzzle-cup"
TXT1, TXT2 = "ESCAPE ROOM", "MASTERS 2026"      # exact text from round4/PROMPT.md (#23)

T = MATERIALS["walnut_3"]["t"]          # slots sized for 3.2 mm walnut; 3.0 mm birch slices fit them too
TP = MATERIALS["birch_6"]["t"]          # 6 mm birch base plates
CL = SLOT_CLEARANCE
N_RIBS = 12
W_RIB = 16.0                            # rib band width (normal to the profile)
R_CORE = 9.0                            # ribs stop here: 12 x 3.2 mm ribs clear at the axis
RING_PROTRUDE = 4.0                     # rings stand proud of the ribs (shelves in the concept)
H_CUP = 262.0                           # foot (on the base) to rim

# (z, r) control points of the cup profile, traced from the concept picture
PROFILE = [(0, 62), (8, 60), (22, 46), (38, 31), (52, 21), (60, 21), (68, 27), (76, 29),
           (83, 25), (90, 33), (100, 48), (116, 67), (140, 83), (172, 91), (205, 90),
           (235, 86), (262, 81)]
RING_Z = [12, 32, 56, 72, 112, 146, 180, 214, 248]   # bottom face of each ring

# base: hexagonal slot-together box, flat side to the front
HEX_S = 95.0                            # side = circumradius of the panels' outer faces
TPAN = MATERIALS["walnut_3"]["t"]       # side panels 3.2 mm
H_BASE = 52.0
PLATE_OVER = 3.0                        # plates overhang the panels
HP = H_BASE - 2 * TP                    # panel height between the plates
TAB_W = 18.0
Z0 = H_BASE                             # cup coordinates start on the base top

DOWEL_D, DOWEL_L = 3.175, 12.7          # 1/8 x 1/2 in brass
HOLE_PRESS, HOLE_FREE = 3.1, 3.3

_r = PchipInterpolator([p[0] for p in PROFILE], [p[1] for p in PROFILE])


def r_of(z):
    return float(_r(min(max(z, 0.0), H_CUP)))


# ---------------------------------------------------------------- profile geometry
def section():
    """Half cross-section of the solid of revolution (r >= 0), extended below the foot
    and above the rim so the normal offset is not closed off there."""
    zs = np.linspace(-30, H_CUP + 40, 300)
    right = [(r_of(z), z) for z in zs]
    left = [(-r, z) for r, z in reversed(right)]
    return Polygon(right + left)     # full (mirrored) section so the axis is not an edge


def _largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area)


def rib_base():
    """Rib outline in its own plane: x = radius, y = height (cup coords), no slots."""
    P = section()
    band = P.difference(P.buffer(-W_RIB, quad_segs=24))
    rib = band.intersection(box(R_CORE, 0, 400, H_CUP))
    rib = rib.buffer(-0.6, quad_segs=6).buffer(0.6, quad_segs=6)     # no slivers
    return _largest(rib).simplify(0.02)


def span(shape, z):
    seg = LineString([(0, z), (1000, z)]).intersection(shape)
    b = seg.bounds
    return b[0], b[2]


def ring_specs(rib):
    """Per ring: z, inner radius (0 = disc), outer radius and the slot split r_mid."""
    out = []
    for j, z in enumerate(RING_Z):
        zs = np.linspace(z - CL / 2, z + T + CL / 2, 9)
        ins, outs = zip(*[span(rib, zz) for zz in zs])
        r_mid = (max(ins) + min(outs)) / 2
        r_out = max(outs) + RING_PROTRUDE
        r_in = 0.0 if max(ins) <= R_CORE + 0.5 else min(ins) + 1.5
        out.append(dict(j=j, id=f"H{j + 1}", z=z, r_in=r_in, r_out=r_out, r_mid=r_mid,
                        mat="birch_3" if j % 2 == 0 else "walnut_3"))
    return out


def rib_angle(i):
    return 360.0 * i / N_RIBS


# ---------------------------------------------------------------- handles
def _chaikin(pts, n=3):
    for _ in range(n):
        new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        new.append(pts[-1])
        pts = new
    return pts


def handle_centerline():
    ra, rb = r_of(236), r_of(140)
    pts = [(ra - 7, 236), (ra + 8, 243), (ra + 26, 251), (ra + 42, 252), (ra + 52, 243),
           (ra + 54, 225), (ra + 49, 203), (ra + 38, 183), (ra + 24, 164), (rb + 12, 148),
           (rb - 7, 140)]
    return LineString(_chaikin(pts, 4))


def handle_band():
    cl = handle_centerline()
    band = cl.buffer(7.5, quad_segs=12)
    # scroll knob at the top outer corner and a spur at the lower attachment (concept)
    p_top = cl.interpolate(0.30, normalized=True)
    knob = Point(p_top.x + 3, p_top.y + 5).buffer(8.5, quad_segs=16)
    p_low = cl.interpolate(0.86, normalized=True)
    spur = Point(p_low.x + 2, p_low.y - 6).buffer(7.0, quad_segs=16)
    return unary_union([band, knob, spur]).buffer(1.0, quad_segs=8).buffer(-1.0, quad_segs=8)


def cheek_shape():
    """Birch cheek glued/pinned on each face of the handle, kept clear of the rings."""
    ch = handle_band().difference(section().buffer(11.0, quad_segs=16))
    ch = ch.buffer(-1.0, quad_segs=8).buffer(1.0, quad_segs=8)
    return _largest(ch)


def dowel_points():
    cl = handle_centerline()
    ch = cheek_shape().buffer(-3.2)
    pts = []
    for f in (0.30, 0.55, 0.78):
        p = cl.interpolate(f, normalized=True)
        if f == 0.30:
            p = Point(p.x + 3, p.y + 5)                    # centre of the scroll knob
        if ch.contains(p):
            pts.append((p.x, p.y))
    return pts


# ---------------------------------------------------------------- engraving helpers
def _fits(g, shape, taken, m=0.6):
    return g.within(shape.buffer(-m)) and (taken is None or not g.intersects(taken.buffer(0.6)))


def _label(s, cx, cy, cap, angle=0.0, font="sans_bold"):
    g = G.text(s, font, cap, 0, 0, "center")
    g = G.fit_block_center(g, 0, 0)
    if angle:
        g = affinity.rotate(g, angle, origin=(0, 0))
    return affinity.translate(g, cx, cy).simplify(0.03)     # light mesh for the web GLB


# ---------------------------------------------------------------- parts
def rib_parts(rib, rings):
    hb = handle_band()
    holes = [Point(p).buffer(HOLE_FREE / 2, quad_segs=12) for p in dowel_points()]
    # foot tab into the base top plate
    a, b = span(rib, 0.5)
    tl = min(12.0, b - a - 6)
    tab = box((a + b) / 2 - tl / 2, -TP, (a + b) / 2 + tl / 2, 0.01)
    slots = unary_union([box(-1, rg["z"] - CL / 2, rg["r_mid"], rg["z"] + T + CL / 2) for rg in rings])
    parts = []
    for i in range(N_RIBS):
        th = rib_angle(i)
        handle = i in (0, N_RIBS // 2)
        sh = unary_union([rib, tab] + ([hb] if handle else []))
        sh = sh.difference(slots)
        if handle:
            sh = sh.difference(unary_union(holes))
        sh = _largest(sh)
        rid = f"V{i + 1}"
        eng = None
        zc = 163.0
        ri, ro = span(rib, zc)
        x0, x1 = ri, (ri + ro) / 2 - 1.0                      # inner half: hidden behind the infill
        for cap in (4.0, 3.5, 3.0):
            g = _label(rid, (x0 + x1) / 2, zc, cap)
            if _fits(g, sh, None):
                eng = g
                break
        for rg in rings:                                     # which ring goes in this slot
            zl = rg["z"] + T + CL / 2 + 2.6
            x0, x1 = span(sh, zl)
            x1 = min(x1, rg["r_mid"] - 1.0)                   # inner half of the rib only
            for cap in (2.6, 2.2):
                g = _label(rg["id"], (x0 + x1) / 2, zl, cap, font="sans")
                if _fits(g, sh, eng):
                    eng = g if eng is None else unary_union([eng, g])
                    break
        n = (math.sin(math.radians(th)), -math.cos(math.radians(th)), 0.0)
        pose = Pose((-T / 2 * n[0], -T / 2 * n[1], Z0), (90, 0, th))
        mat = "walnut_3" if i % 2 == 0 else "birch_3"
        note = (f"Rib {rid} at {th:.0f} deg. Slots open on the INNER edge; slides into the ring "
                f"slots from outside the cup.")
        if handle:
            note += " Carries a handle: pin the two birch cheeks on with 3 brass dowels."
        parts.append(Part(f"rib_{rid}", mat, sh, engrave=eng, poses=[pose], note=note))
    return parts, (a + b) / 2 - tl / 2, (a + b) / 2 + tl / 2


def ring_parts(rings):
    parts = []
    for rg in rings:
        sh = G.circle(0, 0, rg["r_out"], 64)
        if rg["r_in"] > 0:
            sh = sh.difference(G.circle(0, 0, rg["r_in"], 96))
        notches = []
        for i in range(N_RIBS):
            nb = box(rg["r_mid"], -(T + CL) / 2, rg["r_out"] + 2, (T + CL) / 2)
            notches.append(affinity.rotate(nb, rib_angle(i), origin=(0, 0)))
        sh = sh.difference(unary_union(notches))
        isl = infill_slots(rings, rg["j"])
        if isl is not None:
            sh = sh.difference(isl)
        sh = _largest(sh)
        # engraving: ring ID, plus the rib number next to every slot
        eng = None
        if rg["r_in"] == 0:
            cands = [(0.0, 0.0, 0.0)]
        else:
            rm = (rg["r_in"] + rg["r_out"]) / 2
            a = math.radians(rib_angle(N_RIBS // 4) + 180 / N_RIBS)    # behind, between slots
            cands = [(rm * math.cos(a), rm * math.sin(a), math.degrees(a) - 90)]
        for cx, cy, ang in cands:
            for cap in (5.0, 4.0, 3.2):
                g = _label(rg["id"], cx, cy, cap, ang)
                if _fits(g, sh, None):
                    eng = g
                    break
        rm = (max(rg["r_in"], rg["r_mid"] - 7) + rg["r_out"]) / 2
        for i in range(N_RIBS):
            a = math.radians(rib_angle(i) + 9.0 * 80 / max(rm, 40))
            for cap in (2.6, 2.2):
                g = _label(str(i + 1), rm * math.cos(a), rm * math.sin(a), cap,
                           math.degrees(a) - 90, font="sans")
                if _fits(g, sh, eng):
                    eng = g if eng is None else unary_union([eng, g])
                    break
        parts.append(Part(f"ring_{rg['id']}", rg["mat"], sh, engrave=eng, engrave_face="bottom",
                          poses=[Pose((0, 0, Z0 + rg["z"]), (0, 0, 0))],
                          note=f"Ring {rg['id']} (bottom face {rg['z']:.0f} mm above the base); "
                               f"slot k takes rib Vk."))
    return parts


# ---------------------------------------------------------------- infill panels (FIX 2026-10-29)
# The concept's bowl has filled walls: a flat panel in every rib gap between two rings, set back to
# the ribs' mid-depth so ribs and rings stand proud of it. Each panel is a flat trapezoid on the cone
# between ring j (bottom edge, on its top face) and ring j+1 (top edge, under it). A bottom tab drops
# into a slot in ring j; the ribs either side and the ring above trap it (no glue). Checkerboard
# walnut / birch like the concept.
INFILL_BANDS = (4, 5, 6, 7)          # bands H5-H6 ... H8-H9 (the bowl)
INFILL_TAB_W = 10.0
INFILL_CLEAR = 0.4                   # gap to each rib face


def _axes_pose(loc, ex, ey):
    """Pose whose local x/y axes point along ex/ey (local z = ex x ey)."""
    ez = np.cross(ex, ey)
    R = np.column_stack([ex, ey, ez])
    b = math.asin(max(-1.0, min(1.0, -R[2, 0])))
    a = math.atan2(R[2, 1], R[2, 2])
    c = math.atan2(R[1, 0], R[0, 0])
    return Pose(tuple(float(v) for v in loc), tuple(math.degrees(v) for v in (a, b, c)))


def infill_specs(rings):
    """Per band: local 2D outline, tab slot data and the 12 world poses (alternating materials)."""
    half_gap = math.radians(180.0 / N_RIBS)
    out = []
    for j in INFILL_BANDS:
        lo, hi = rings[j], rings[j + 1]
        rb, rt = lo["r_mid"], hi["r_mid"]
        zb, zt = lo["z"] + T, hi["z"]
        tP = MATERIALS["walnut_3"]["t"]
        wb = rb * math.sin(half_gap - math.asin((T / 2 + INFILL_CLEAR + tP / 2) / rb))
        wt = rt * math.sin(half_gap - math.asin((T / 2 + INFILL_CLEAR + tP / 2) / rt))
        db, dt = rb * math.cos(math.asin(wb / rb)), rt * math.cos(math.asin(wt / rt))   # chord distances
        dr, dz = dt - db, zt - zb
        L = math.hypot(dr, dz)
        tab_l = T * L / dz
        shape = unary_union([Polygon([(-wb, 0), (wb, 0), (wt, L), (-wt, L)]),
                             box(-INFILL_TAB_W / 2, -tab_l, INFILL_TAB_W / 2, 0.01)])
        poses = {"walnut_3": [], "birch_3": []}
        for i in range(N_RIBS):
            al = math.radians(rib_angle(i)) + half_gap
            er = np.array([math.cos(al), math.sin(al), 0.0])
            et = np.array([-math.sin(al), math.cos(al), 0.0])
            ey = (dr * er + dz * np.array([0, 0, 1.0])) / L
            n = np.cross(et, ey)
            loc = db * er + np.array([0, 0, Z0 + zb]) - n * (tP / 2)
            mat = "walnut_3" if (i + j) % 2 == 0 else "birch_3"
            poses[mat].append(_axes_pose(loc, et, ey))
        half = tP / 2 * L / dz + abs(dr) / dz * T   # half radial footprint of the slanted tab in the ring
        slot_r = (db - half, db + half)
        out.append(dict(j=j, shape=shape, poses=poses, slot=slot_r, name=f"infill_H{j + 1}_H{j + 2}"))
    return out


def infill_parts(rings):
    parts = []
    for sp in infill_specs(rings):
        for mat, poses in sp["poses"].items():
            parts.append(Part(f"{sp['name']}_{mat.split('_')[0]}", mat, sp["shape"], poses=poses,
                              note=f"Infill panel between rings H{sp['j'] + 1} and H{sp['j'] + 2}: tab down "
                                   "into the ring slot, top edge under the ring above, between two ribs. "
                                   "Walnut and birch alternate round the cup."))
    return parts


def infill_slots(rings, j):
    """Tab slots for the infill panels standing on ring j (ring coordinates)."""
    for sp in infill_specs(rings):
        if sp["j"] == j:
            r0, r1 = sp["slot"]
            cl = CL + 0.3
            sl = []
            for i in range(N_RIBS):
                b = box(r0 - cl / 2, -(INFILL_TAB_W + cl) / 2, r1 + cl / 2, (INFILL_TAB_W + cl) / 2)
                sl.append(affinity.rotate(b, rib_angle(i) + 180.0 / N_RIBS, origin=(0, 0)))
            return unary_union(sl)
    return None


def handle_cheeks():
    ch = cheek_shape().difference(unary_union([Point(p).buffer(HOLE_PRESS / 2, quad_segs=12)
                                               for p in dowel_points()]))
    poses, comps = [], []
    for i in (0, N_RIBS // 2):
        th = rib_angle(i)
        n = (math.sin(math.radians(th)), -math.cos(math.radians(th)), 0.0)
        for off in (T / 2, -T / 2 - T):
            poses.append(Pose((off * n[0], off * n[1], Z0), (90, 0, th)))
        u = (math.cos(math.radians(th)), math.sin(math.radians(th)))
        for k, (x, z) in enumerate(dowel_points()):
            c = (x * u[0] - DOWEL_L / 2 * n[0], x * u[1] - DOWEL_L / 2 * n[1], Z0 + z)
            comps.append(Pose(c, (90, 0, th)))
    part = Part("handle_cheek", "birch_3", ch, poses=poses,
                note="2 per handle, one on each face of ribs V1 and V7; brass dowels press through.")
    dowels = Component("brass_dowel", "cyl", (DOWEL_D / 2, DOWEL_L), "brass", comps,
                       note="1/8 x 1/2 in brass rod")
    return part, dowels


def hex_vertex(k, R=HEX_S):
    a = math.radians(60 * k)
    return (R * math.cos(a), R * math.sin(a))


def base_parts(rib_tab):
    tr0, tr1 = rib_tab
    e = TPAN / math.sin(math.radians(60)) + 0.05      # pinwheel set-back so square ends never clash
    Lp = HEX_S - e
    parts, strips = [], []
    top_slots, bot_slots = [], []
    tabs = [(0.22 * Lp - TAB_W / 2, 0.22 * Lp + TAB_W / 2), (0.78 * Lp - TAB_W / 2, 0.78 * Lp + TAB_W / 2)]
    panel = G.rect(Lp, HP)
    panel = unary_union([panel] + [box(a, HP - 0.01, b, HP + TP) for a, b in tabs]
                        + [box(a, -TP, b, 0.01) for a, b in tabs])
    plain_poses = []
    front = None
    for k in range(6):
        v0, v1 = hex_vertex(k), hex_vertex(k + 1)
        phi = math.degrees(math.atan2(v1[1] - v0[1], v1[0] - v0[0]))
        d = ((v1[0] - v0[0]) / HEX_S, (v1[1] - v0[1]) / HEX_S)
        n = (d[1], -d[0])                             # outward for a CCW hexagon
        p0 = (v0[0], v0[1])                           # outer face start (set back at the far end)
        inner0 = (p0[0] - TPAN * n[0], p0[1] - TPAN * n[1])

        def quad(s0, s1, w0, w1):
            return Polygon([(inner0[0] + s * d[0] + w * n[0], inner0[1] + s * d[1] + w * n[1])
                            for s, w in ((s0, w0), (s1, w0), (s1, w1), (s0, w1))])
        strips.append(quad(0, Lp, 0, TPAN))
        for a, b in tabs:
            slot = quad(a - CL / 2, b + CL / 2, -CL / 2, TPAN + CL / 2)
            top_slots.append(slot)
            bot_slots.append(slot)
        pose = Pose((inner0[0], inner0[1], TP), (90, 0, phi))
        if abs(phi) < 1e-6:
            front = pose
        else:
            plain_poses.append(pose)
    # sanity: the pinwheel panels must not overlap each other in plan
    for i in range(6):
        assert strips[i].intersection(strips[(i + 1) % 6]).area < 1e-6, "base panels overlap"

    eng = unary_union([
        G.text(TXT1, "serif_bold", 8.0, Lp / 2, HP / 2 + 3.2, "center", 0.3, Lp - 14),
        G.text(TXT2, "serif_bold", 8.0, Lp / 2, HP / 2 - 11.2, "center", 0.3, Lp - 14),
        G.border_line(Lp, HP, 2.6, 0.7),
    ])
    parts.append(Part("base_panel_front", "birch_3", panel, engrave=eng, poses=[front],
                      note="Engraved face outward, at the front of the hexagon."))
    parts.append(Part("base_panel_side", "walnut_3", panel, poses=plain_poses,
                      note="Pinwheel: each panel's square end butts against the next panel's face."))
    Rp = (HEX_S * math.cos(math.radians(30)) + PLATE_OVER) / math.cos(math.radians(30))
    hexp = Polygon([hex_vertex(k, Rp) for k in range(6)])
    hexp = hexp.buffer(-2.0, join_style="round").buffer(2.0, join_style="round")
    rib_slots = []
    for i in range(N_RIBS):
        sl = box(tr0 - CL / 2, -(T + CL) / 2, tr1 + CL / 2, (T + CL) / 2)
        rib_slots.append(affinity.rotate(sl, rib_angle(i), origin=(0, 0)))
    top = hexp.difference(unary_union(top_slots + rib_slots))
    bot = hexp.difference(unary_union(bot_slots))
    parts.append(Part("base_top", "birch_6", top, poses=[Pose((0, 0, H_BASE - TP), (0, 0, 0))],
                      note="The 12 rib foot tabs drop into the radial slots."))
    parts.append(Part("base_bottom", "birch_6", bot, poses=[Pose((0, 0, 0), (0, 0, 0))],
                      note="Hidden underside: Baltic birch (cost), same 6 mm as the top."))
    return parts


# ---------------------------------------------------------------- self-check
def self_check():
    """Interference check of the puzzle in each rib plane, and the sliding order."""
    rib = rib_base()
    rings = ring_specs(rib)
    ribs, *_ = rib_parts(rib, rings)
    ch = cheek_shape()
    report = []
    for rp in ribs:
        for rg in rings:
            solid = box(rg["r_in"], rg["z"], rg["r_mid"], rg["z"] + T)     # ring material in the rib plane
            ov = rp.shape.intersection(solid).area
            assert ov < 1e-6, f"{rp.name} hits {rg['id']} ({ov:.3f} mm2)"
            # sliding in radially from outside: rib material in the band is all >= r_mid
            band = rp.shape.intersection(box(-1, rg["z"], 1000, rg["z"] + T))
            assert band.is_empty or band.bounds[0] >= rg["r_mid"] - 1e-6
            assert band.is_empty or band.bounds[2] < rg["r_out"] + 2 or rp.name in ("rib_V1", "rib_V7")
    for rg in rings:
        assert ch.intersection(box(0, rg["z"] - 1, rg["r_out"] + 1.0, rg["z"] + T + 1)).is_empty, \
            f"cheek hits ring {rg['id']}"
        report.append(f"{rg['id']}: z={rg['z']:.0f} r_in={rg['r_in']:.1f} r_mid={rg['r_mid']:.1f} "
                      f"r_out={rg['r_out']:.1f}")
    return report


def sheet_estimate(parts, sheet=(305.0, 508.0), eff=0.62):
    """Rough sheet count per material from part area (concentric rings nest, ribs interleave)."""
    area = {}
    for p in parts:
        area[p.material] = area.get(p.material, 0.0) + p.shape.area * p.qty
    return {m: (a, math.ceil(a / (sheet[0] * sheet[1] * eff))) for m, a in area.items()}


# ---------------------------------------------------------------- product
FULFILMENT = """
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave the walnut 3.2 slices, infill panels and base side panels (Ponoko) and the Baltic birch 3 and 6 parts (Pololu) | Fabricators (Ponoko + Pololu) | Send the `.svg` files. Every part comes off the laser finished: no sanding, stain or glue. Leave the parts in their sheets on micro-tabs; popping them out is part of the puzzle. Rings nest inside each other (H9 inside H8, discs inside the bowl rings). |
| Pack sheets + hardware bag + assembly card (QR to the slot map) | Fabricator | One flat box, about 330 x 530 mm. |
| Hardware bag: 6 brass dowels 1/8 x 1/2 in, 4 felt bumpers | Hardware supplier (drop-ship) or stocked by the fabricator | Standard catalog items (brass rod cut-to-length, or ready-cut 1/8 x 1/2 in brass pins). |
| Personalised front panel (event + year) | Andrew -> fabricator | Edit TXT1 / TXT2 in `kit_puzzle_cup.py`, run `python run_kits.py puzzle-cup`, send the new `base_panel_front.svg`. This is the only per-order touch. Idea to remove it: an order form that writes the two lines into the file automatically (same pipeline as the catalog awards), or sell the stock "ESCAPE ROOM MASTERS" panel unchanged. |
| Assembly (the puzzle) | Customer | 45-90 minutes, no tools, no glue. That is the product. |
| First article / test cut | Andrew (once) | Check the slot fit on the real 1/8 in stock (slots are 3.35 mm for 3.2 mm walnut, so the 3.0 mm birch slices sit 0.35 mm loose; if stock is thicker, raise SLOT_CLEARANCE locally and re-run) and the dowel press fit. After that nothing needs Andrew's hands. |
"""


@product
def puzzle_cup():
    rib = rib_base()
    rings = ring_specs(rib)
    ribs, tr0, tr1 = rib_parts(rib, rings)
    cheek, dowels = handle_cheeks()
    parts = ribs + ring_parts(rings) + infill_parts(rings) + [cheek] + base_parts((tr0, tr1))
    feet = Component("felt_bumper", "cyl", (6.0, 1.5), "rubber",
                     [Pose((0.62 * HEX_S * math.cos(math.radians(a)), 0.62 * HEX_S * math.sin(math.radians(a)),
                            -1.5), (0, 0, 0)) for a in (30, 150, 270)])
    w_all = 2 * (handle_band().bounds[2] + 0.0)
    h_all = H_BASE + H_CUP
    n_pieces = sum(p.qty for p in parts)
    summary = (f"Puzzle trophy cup: a two-handled cup built only from {N_RIBS} radial ribs and "
               f"{len(rings)} horizontal rings (alternating walnut and birch) that cross with "
               f"half-depth slots, egg-crate style, with checkerboard walnut / birch infill panels "
               f"filling the bowl walls, on a slot-together hexagonal walnut-and-birch box base "
               f"with a birch front panel engraved \"{TXT1} {TXT2}\". Every slice has an engraved ID "
               f"and slot labels on hidden faces, so it assembles like a numbered puzzle - the assembly is the gift. "
               f"{n_pieces} laser pieces, no glue. Overall about {w_all:.0f} x {2 * HEX_S:.0f} x "
               f"{h_all:.0f} mm high (W x D x H; cup {2 * r_of(172):.0f} mm across the bowl, base "
               f"{2 * HEX_S:.0f} mm across corners).")
    sheets = sheet_estimate(parts)
    sheet_txt = "; ".join(f"{MATERIALS[m]['label']}: ~{n} sheet(s) ({a / 1e4:.0f} dm2 of parts)"
                          for m, (a, n) in sheets.items())
    return Product(
        SLUG, "Puzzle Trophy Cup (Sliceform Kit)", 109, "award", summary, parts,
        components=[dowels, feet], camera="front_3q", priority=1,
        hardware=[
            "6 x brass dowel 1/8 in (3.175 mm) x 1/2 in (12.7 mm): 3 per handle, pressed through "
            "cheek + rib + cheek (holes 3.1 mm press in the cheeks, 3.3 mm free in the rib)",
            "4 x clear felt / rubber bumpers 12 mm (self-adhesive) under the base (3 shown)",
            "No glue needed. Optional: a drop of wood glue in the base tabs for a permanent trophy.",
        ],
        assembly=[
            "Pop all parts out of the sheets. Sort them: 12 ribs (V1-V12, the tall curved slices; V1 "
            "and V7 have the handles), 9 rings (H1 at the foot to H9 at the rim; H1-H4 are the small "
            "ones; their numbers are engraved on the underside), 48 infill panels in 4 sizes (named by "
            "the two rings they sit between on the parts sheet), 4 handle cheeks, and the base (2 "
            "hexagons, 6 side panels).",
            "Base: lay the walnut bottom hexagon flat. Push the bottom tabs of the six side panels "
            "into its slots, engraved birch panel at the front, engraving facing out. Each panel's "
            "square end butts against the face of the next one (a pinwheel). Press the birch top "
            "hexagon down onto the top tabs.",
            "Lay rib V1 on the table, slots facing you. Slide each ring onto it in order H1 to H9: "
            "hold the ring flat, line its slot numbered 1 up with V1, and push it sideways until the "
            "slot labels match (every slot on the rib is labelled with the ring that goes there).",
            "Stand V1 up and slide rib V7 in from the opposite side: its inner-edge slots engage "
            "every ring at slot 7. The rings are now held between two ribs.",
            "Slide the remaining ribs in from outside, each into the ring slots carrying its number "
            "(V4 and V10 first, then the rest). Walnut and birch alternate all the way round. Push "
            "each rib in until its outer edge lines up with its neighbours. Before each rib goes in, "
            "fit the infill panels of the gap it closes: tilt a panel in, drop its tab into the slot of "
            "the ring below and swing its top edge under the ring above; the next rib then traps it. "
            "Walnut and birch panels alternate like a checkerboard.",
            "Lower the cup onto the base so the 12 foot tabs drop into the radial slots of the top "
            "hexagon; the handles point to the left and right corners.",
            "Handles: hold a birch cheek on each face of a handle, holes lined up, and press the "
            "three brass dowels through (tap gently with a block of wood). Repeat on the other "
            "handle. Stick the felt bumpers under the base.",
            "To gift it as a challenge, take it apart again and hand over the flat sheets.",
        ],
        sample_text=f"{TXT1} / {TXT2}",
        personalization="Front panel: two lines (event about 14 characters, title + year about "
                        "14 characters). Optional: a team name on the top hexagon.",
        process_notes=(
            "THE PITCH: the assembly is the gift. A trophy for escape-room teams, puzzle clubs and "
            "hackathons that arrives as flat numbered sheets, and the winners solve it together "
            "before it goes on the shelf.\n\n"
            "FIX 2026-10-29 (audit 1 #26 scored 3/5: see-through rib skeleton instead of the concept's filled "
            "walls; slice labels such as V10 and H7 visible on hero faces). Changes: 48 infill panels (4 sizes, "
            "checkerboard walnut / birch, as in the concept) fill every rib gap of the bowl between rings H5 and "
            "H9, set back to the ribs' mid-depth so ribs and rings stand proud; each is a flat trapezoid on the "
            "cone between two rings, with a tab into a slot in the lower ring, trapped by the ring above and the "
            "ribs either side (still no glue). Labels moved to hidden faces: rib labels on the inner half of each "
            "rib (behind the infill), ring labels on the ring undersides. The stem stays open (as before). Maple "
            "-> Baltic birch (ribs, rings, cheeks, front panel, base top); the hidden base bottom is birch 6 "
            "instead of walnut. No paint, stain or solvent.\n\n"
            "Vendor split: Ponoko cuts the walnut 3.2 parts (6 ribs, 4 rings, 24 infill panels, 5 base side "
            "panels), because Pololu has no walnut. Pololu cuts and engraves the Baltic birch 3 and 6 parts (6 "
            "ribs, 5 rings, 24 infill panels, cheeks, the personalised front panel, base top and bottom), so the "
            "per-order panel is a local Pololu job. Ponoko also stocks birch if one shipment is preferred.\n\n"
            "Loses money at estimated rates; needs a real Ponoko/Pololu quote before repricing (50% would need $589). "
            "PRICE (cost pass 2026-10-29, costing.py rates, batch 10, Ponoko assumed at the Pololu rates, $8 "
            "hardware + box): the old build cost about $248 at $109 (margin -128 %); the fixed build about $273 + "
            "card fee (+$43 for the 48 infill panels, -$15 for birch instead of maple and the birch base bottom). "
            "50 % margin would need $589; the price stays $109. FLAG FOR ANDREW: that is about 5.4x the current price; ~75 % "
            "of the cost is cut length (ribs, rings and slots). Get a real Ponoko + Pololu quote; a lite SKU "
            "(8 ribs, fewer rings) is the next step if the quote is close to this.\n\n"
            "Geometry is generated from one profile curve r(z) (PROFILE, monotone cubic through "
            "points traced from the concept picture): each rib is the profile band of width "
            f"{W_RIB:.0f} mm (true normal offset), each ring a flat annulus/disc at RING_Z. Slot "
            "positions come from the rib/ring intersections: the crossing is split at its midpoint, "
            "ribs are slotted from the inner edge and rings from the outer edge, so the rings stay "
            "closed loops and every rib slides in radially from outside (self-check in "
            "`python kit_puzzle_cup.py` verifies zero overlap for every rib/ring pair and that the "
            "handle cheeks clear the rings). Slots are 3.2 + 0.15 mm. "
            f"Sheet estimate (62% nesting): {sheet_txt}. Slices are walnut 3.2 and birch 3.0 mm (slots sized for 3.2), so the kit is "
            "just two sheet types plus the birch 6 base. TEST CUT FIRST: one rib and two rings to check the "
            "slot fit on the vendor's actual stock thickness, plus the 3.1 mm dowel press holes. "
            "Tiny labels (2.2-4 mm caps) are deliberate: they are puzzle hints on hidden faces, not display text.\n"
            + FULFILMENT),
    )


if __name__ == "__main__":
    for line in self_check():
        print(line)
    p = puzzle_cup()
    for m, (a, n) in sheet_estimate(p.parts).items():
        print(f"{m:10} {a / 1e4:6.1f} dm2 -> ~{n} sheet(s)")
    print(p.summary)
