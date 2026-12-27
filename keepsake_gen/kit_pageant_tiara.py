"""Advanced flat-pack kit: pageant tiara display.

Concept: 09_Ideabook/concepts/round6/51-tiara.png (round6/PROMPT.md concept #51).

A layered tiara of clear and gold-mirror acrylic filigree with faceted pink and clear acrylic
"gems", standing on a curved, arched walnut display stand with an engraved two-tone plate
(default "MISS DESERT BLOOM 2026").

Why a segmented tiara and a stacked-rib stand (not a flexed band)
-----------------------------------------------------------------
Bending a 3 mm acrylic band to a display curve (R ~220 mm) puts ~0.7 % permanent strain in it:
cast acrylic crazes and cracks around laser-cut filigree holes at that strain, especially once a
solvent or CA glue touches it, and the metallised film of gold mirror acrylic cracks first. A
living hinge does not work in acrylic at all. So the tiara is FIVE FLAT SEGMENTS (centre, two
mids, two ends) set on a polygon that follows the curve. Each segment is a glued stack of a clear
filigree back layer and a gold filigree front layer with gems on top, and stands by two tabs in a
slot of the stand. Four gold "posts" with round clear gems cover the four joints (the posts in
the concept picture sit exactly there).
The stand is eleven stacked walnut "curved ribs": crescent-shaped (ring-sector) layers cut flat,
so the curve needs no bending. The six lower layers are left/right feet that step inwards, which
forms the arch under the stand; the five upper layers span the full width. The top two carry the
faceted slot for the tiara and the four post slots. A flat facet on the front holds the plate.

World: X right, Y back (front faces -Y), Z up, mm. Stand bottom at z = 0. The tiara's curve is a
circle of radius R about C = (0, R).

Run inside Blender (after blender_build.py has built the model) to tint the pink gems,
re-render and re-export the GLB:
  blender -b --factory-startup --python kit_pageant_tiara.py -- --samples 64
"""
import math
import os
import sys

SLUG = "pageant-tiara"


# ------------------------------------------------------------------ Blender post-step
def _blender_tint():
    """blender_build.py has no pink acrylic, so the pink gems are built with the clear acrylic
    material. Swap in a rose-tinted transmissive acrylic, re-render, save and re-export the GLB."""
    import bpy
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import blender_build as BB   # parses --samples / --res after "--"
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    pink = BB.plain("acrylic_pink", (0.95, 0.52, 0.55), rough=0.03, trans=0.85)
    pink.diffuse_color = (0.95, 0.55, 0.58, 1)
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = 0
    for o in objs:
        if o.get("material") != "acrylic_pink_3":
            continue
        for slot in o.material_slots:
            if slot.material and slot.material.name.startswith("acrylic_clear"):
                slot.material = pink
        n += 1
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"TINTED {SLUG}: {n} pink parts, GLB "
          f"{os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_tint()
        raise SystemExit(0)

# ------------------------------------------------------------------ generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
from builders import T  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

MATERIALS.setdefault("acrylic_pink_3", dict(
    t=3.0, label='Cast acrylic, translucent pink 3 mm (Ponoko stock colour)',
    render="acrylic_clear", laser=True))
# AUDIT FIX 2026-10-29: the 11-layer stepped crescent stand is replaced by an open ARCH: two rings of
# vertical walnut fascia panels (front + back) with a smooth arch cut in their lower edge, under a 3-layer
# crescent deck. Gold mirror + pink come from Ponoko (2 colours); the plate is gold mirror acrylic.

# ------------------------------------------------------------------ parameters
PLATE_TEXT = "MISS DESERT BLOOM 2026"     # engraved plate (the personalisation)
SC = SLOT_CLEARANCE
tA = T("acrylic_clear_3")     # 3.0 (gold mirror and pink are 3.0 too)
tW = T("walnut_6")            # 6.4
R = 220.0                     # radius of the tiara curve (polygon vertices lie on it)
C = (0.0, R)                  # centre of the curve
# segment angular widths (deg): end, mid, centre, mid, end
SEG = [("end", 12.0), ("mid", 17.0), ("centre", 26.0), ("mid", 17.0), ("end", 12.0)]
HALF_SPAN = sum(a for _, a in SEG) / 2          # 42 deg
END_GAP = 0.5                 # each panel stops this far short of the polygon vertex
BAND_C, BAND_G = 10.0, 7.0    # clear / gold band heights
TAB_D = 2 * tW - 0.3          # tab length: through the two slotted layers, not bottoming out
STROKE = 3.0                  # filigree stroke width (min web 2 mm is checked by the exporter)

# stand: arch fascia (2 rings of vertical panels) under a 3-layer crescent deck
N_FULL = 3                    # deck: 1 solid rib (fascia mortises) + 2 slotted ribs
R_OUT, R_IN = 245.0, 185.0    # crescent radii about C
STAND_HALF = 44.0             # angular half-span of the stand (deg)
FACET_D = 236.0               # distance of the flat front facet from C
ARCH_A = 126.0                # half-width of the arch opening at floor level
FASCIA_H = 64.0               # vertical fascia panels (below the deck)
ARCH_H = 40.0                 # arch rise at the centre
R_BACK = 207.0                # back fascia ring: polygon vertex radius
FAS_TAB_W = 12.0
STAND_H = FASCIA_H + N_FULL * tW

# plate
PLATE_W, PLATE_H = 124.0, 22.0


# ------------------------------------------------------------------ 2D helpers
def leaf(p0, p1, hw, bend=0.0, n=48, power=0.85):
    """Pointed leaf / flame from p0 to p1, max half-width hw. bend (fraction of length) bows
    the centreline to the left of the p0->p1 direction (negative = right)."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    cx, cy = (x0 + x1) / 2 + nx * bend * L, (y0 + y1) / 2 + ny * bend * L
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1
        py = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1
        dx = 2 * (1 - t) * (cx - x0) + 2 * t * (x1 - cx)
        dy = 2 * (1 - t) * (cy - y0) + 2 * t * (y1 - cy)
        dl = math.hypot(dx, dy)
        qx, qy = -dy / dl, dx / dl
        w = hw * math.sin(math.pi * t) ** power
        left.append((px + qx * w, py + qy * w))
        right.append((px - qx * w, py - qy * w))
    return Polygon(left + right[::-1]).buffer(0)


def outline(shape, stroke=STROKE):
    """Filigree stroke: the shape minus its inward offset."""
    inner = shape.buffer(-stroke, join_style="mitre")
    return shape.difference(inner) if not inner.is_empty else shape


def mirror_x(g, cx):
    return affinity.scale(g, -1, 1, origin=(cx, 0))


def both(g, cx):
    return unary_union([g, mirror_x(g, cx)])


def tidy(g, r_open=0.7, r_close=0.6, min_hole=4.0):
    """Round sharp tips (fragile in acrylic), fill tiny notches, drop holes too small to cut."""
    g = g.buffer(r_close, quad_segs=6).buffer(-r_close, quad_segs=6)
    g = g.buffer(-r_open, quad_segs=6).buffer(r_open, quad_segs=6)
    g = G.drop_small_holes(g, min_hole)
    return largest(g)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def marquise_facets(p0, p1, hw, bend=0.0, w=0.45):
    """Engraved facet lines of a marquise / pear gem (frosted on the laser face)."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    tbl_a = (mx - ux * L * 0.27, my - uy * L * 0.27)
    tbl_b = (mx + ux * L * 0.27, my + uy * L * 0.27)
    table = leaf(tbl_a, tbl_b, hw * 0.42, n=32, power=0.7)
    lines = [outline(table, w)]
    tips_in = [tbl_a, tbl_b]
    lines += [LineString([p0, tbl_a]).buffer(w / 2), LineString([tbl_b, p1]).buffer(w / 2)]
    # girdle points to table points
    for s in (-1, 1):
        for f in (0.30, 0.5, 0.70):
            gx = x0 + ux * L * f + s * nx * hw * math.sin(math.pi * f) ** 0.85 * 0.97
            gy = y0 + uy * L * f + s * ny * hw * math.sin(math.pi * f) ** 0.85 * 0.97
            tf = (f - 0.5) * 0.54 + 0.5
            tx = x0 + ux * L * tf + s * nx * hw * 0.42 * math.sin(math.pi * ((tf - 0.23) / 0.54)) ** 0.7
            ty = y0 + uy * L * tf + s * ny * hw * 0.42 * math.sin(math.pi * ((tf - 0.23) / 0.54)) ** 0.7
            lines.append(LineString([(gx, gy), (tx, ty)]).buffer(w / 2))
    gem = leaf(p0, p1, hw, bend)
    return unary_union(lines).intersection(gem.buffer(-0.8))


def round_gem(cx, cy, r, w=0.4):
    """Round brilliant: disc + engraved octagonal table and star facets."""
    disc = G.circle(cx, cy, r, 48)
    tbl = Polygon([(cx + r * 0.5 * math.cos(math.radians(22.5 + 45 * i)),
                    cy + r * 0.5 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)])
    lines = [outline(tbl, w)]
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        lines.append(LineString([(cx + r * 0.5 * math.cos(a), cy + r * 0.5 * math.sin(a)),
                                 (cx + r * math.cos(a), cy + r * math.sin(a))]).buffer(w / 2))
    return disc, unary_union(lines).intersection(disc.buffer(-0.7))


# ------------------------------------------------------------------ tiara segments
def seg_geometry(W, H, kind):
    """Clear layer, gold layer and gem list for one segment (symmetric about cx = W/2).
    Local coords: x 0..W, y = 0 at the stand top (band bottom), tabs below y = 0."""
    cx = W / 2
    s = H / 175.0 if kind == "centre" else H / 112.0 if kind == "mid" else H / 74.0
    clear, gold, gems = [box(0, 0, W, BAND_C)], [box(0, 0, W, BAND_G)], []

    def P(dx, y):
        return (cx + dx * s, y * s if y > 12 else y)

    if kind == "centre":
        # main pink marquise and its bezel/backing
        g0, g1, ghw = (cx, 58 * s), (cx, 132 * s), 13.5 * s
        gems.append(("pink_marquise_L", g0, g1, ghw))
        gold.append(outline(leaf((cx, g0[1] - 4), (cx, g1[1] + 4), ghw + 3.4), 4.2))
        clear.append(leaf((cx, g0[1] - 2), (cx, g1[1] + 2), ghw + 1.5))          # solid backing
        # outer clear flame to the top tip, and the inner clear flame
        clear.append(outline(leaf((cx, 4), (cx, H), 30 * s)))
        # small pink gem at the bottom centre + bezel
        b0, b1, bhw = (cx, 20 * s), (cx, 47 * s), 6.0 * s
        gems.append(("pink_marquise_S", b0, b1, bhw))
        gold.append(outline(leaf((cx, 4), (cx, b1[1] + 5), bhw + 3.4), 4.0))
        clear.append(leaf((cx, 3), (cx, b1[1] + 3), bhw + 1.5))
        # side clear teardrops with gold bezels
        for sx in (-1, 1):
            t0, t1, thw = P(sx * 31, 64), P(sx * 37, 92), 6.2 * s
            gems.append((f"clear_side_{'L' if sx < 0 else 'R'}", t0, t1, thw))
            gold.append(outline(leaf((t0[0] - sx * 0.6, t0[1] - 3), (t1[0] + sx * 0.6, t1[1] + 3),
                                     thw + 3.2), 3.9))
            clear.append(leaf((t0[0], t0[1] - 1.5), (t1[0], t1[1] + 1.5), thw + 1.4))
        # gold flames hugging the main gem, gold and clear petals fanning out
        petals_g = [((6, 3), (19, 116), 7.0, -0.10), ((15, 3), (41, 100), 7.0, -0.12),
                    ((22, 3), (46, 56), 6.5, 0.10)]
        petals_c = [((10, 3), (31, 145), 11.5, -0.10), ((18, 3), (47, 124), 11.0, -0.10),
                    ((26, 3), (48, 84), 9.5, 0.05), ((30, 3), (48, 36), 7.0, 0.12)]
    elif kind == "mid":
        g0, g1, ghw = (cx, 48 * s), (cx, 88 * s), 9.0 * s
        gems.append(("pink_marquise_M", g0, g1, ghw))
        gold.append(outline(leaf((cx, g0[1] - 3.5), (cx, g1[1] + 3.5), ghw + 3.3), 4.1))
        clear.append(leaf((cx, g0[1] - 2), (cx, g1[1] + 2), ghw + 1.5))
        clear.append(outline(leaf((cx, 4), (cx, H), 19 * s)))
        rx, ry = cx, 26 * s
        gems.append(("clear_round", (rx, ry), None, 5.0))
        gold.append(G.circle(rx, ry, 5.0 + 2.6).difference(G.circle(rx, ry, 5.0 - 1.4)))
        gold.append(box(rx - 2.2, 3, rx + 2.2, ry))
        clear.append(G.circle(rx, ry, 6.2))
        petals_g = [((5, 3), (14, 82), 6.0, -0.10), ((12, 3), (29, 62), 6.0, 0.08)]
        petals_c = [((8, 3), (23, 100), 9.0, -0.10), ((16, 3), (31, 54), 8.0, 0.10)]
    else:  # end
        g0, g1, ghw = (cx, 30 * s), (cx, 58 * s), 6.8 * s
        gems.append(("pink_marquise_E", g0, g1, ghw))
        gold.append(outline(leaf((cx, g0[1] - 3.2), (cx, g1[1] + 3.2), ghw + 3.2), 4.0))
        clear.append(leaf((cx, g0[1] - 2), (cx, g1[1] + 2), ghw + 1.4))
        clear.append(outline(leaf((cx, 4), (cx, H), 15 * s)))
        gold.append(box(cx - 2.0, 3, cx + 2.0, g0[1]))
        petals_g = [((6, 3), (19, 46), 6.0, 0.08)]
        petals_c = [((5, 3), (14, 62), 6.5, -0.10), ((12, 3), (21, 34), 5.5, 0.12)]

    # inner gold flame outline around the main gem
    flame = {"centre": (36, 160, 23), "mid": (30, 103, 14.5), "end": (20, 67, 10.5)}[kind]
    gold.append(outline(leaf((cx, flame[0] * s), (cx, flame[1] * s), flame[2] * s), STROKE))
    for (b, t, hw, bend) in petals_g:
        lf = leaf(P(*b), P(*t), hw * s ** 0.5, bend)
        gold.append(both(outline(lf, STROKE), cx))
    for (b, t, hw, bend) in petals_c:
        lf = leaf(P(*b), P(*t), hw * s ** 0.5, bend)
        clear.append(both(outline(lf, STROKE), cx))

    keep = box(END_GAP * 0 + 0.0, -50, W, H + 20)
    tabs = tab_shapes(W, kind)
    clear_g = tidy(unary_union(clear).intersection(keep))
    gold_g = tidy(unary_union(gold).intersection(keep))
    clear_g = unary_union([clear_g, tabs])
    gold_g = unary_union([gold_g, tabs])
    return clear_g, gold_g, gems


def tab_xs(W, kind):
    return [W / 2] if kind == "end" else [W * 0.27, W * 0.73]


def tab_w(kind):
    return 14.0 if kind == "end" else 12.0


def tab_shapes(W, kind):
    tw = tab_w(kind)
    return unary_union([box(x - tw / 2, -TAB_D, x + tw / 2, 0.5) for x in tab_xs(W, kind)])


def seg_layout():
    """Per segment: kind, centre angle phi (deg), chord distance d from C, panel width W."""
    out, a = [], -HALF_SPAN
    for kind, th in SEG:
        phi = a + th / 2
        d = R * math.cos(math.radians(th / 2))
        W = 2 * R * math.sin(math.radians(th / 2)) - 2 * END_GAP
        out.append(dict(kind=kind, phi=phi, d=d, W=W, th=th))
        a += th
    return out


SEG_H = {"centre": 175.0, "mid": 112.0, "end": 74.0}


def seg_point(seg, x, s):
    """World plan point of segment-local x (0..W) at s mm outward from the back (chord) face."""
    ph = math.radians(seg["phi"])
    ux, uy = math.cos(ph), math.sin(ph)
    nx, ny = math.sin(ph), -math.cos(ph)
    mx, my = C[0] + seg["d"] * nx, C[1] + seg["d"] * ny
    return (mx + (x - seg["W"] / 2) * ux + s * nx, my + (x - seg["W"] / 2) * uy + s * ny)


def seg_pose(seg, s, z, x_left=0.0):
    x, y = seg_point(seg, x_left, s)
    return Pose((x, y, z), (90, 0, seg["phi"]))


def vertices():
    """Polygon vertices between segments (angles in deg), excluding the two outer ends."""
    out, a = [], -HALF_SPAN
    for _, th in SEG[:-1]:
        a += th
        out.append(a)
    return out


# ------------------------------------------------------------------ stand
def sector(r_in, r_out, a0, a1, n=160):
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((C[0] + r_out * math.sin(a), C[1] - r_out * math.cos(a)))
    for i in range(n + 1):
        a = math.radians(a1 - (a1 - a0) * i / n)
        pts.append((C[0] + r_in * math.sin(a), C[1] - r_in * math.cos(a)))
    return Polygon(pts)


def stand_outline():
    g = sector(R_IN, R_OUT, -STAND_HALF, STAND_HALF)
    # flat front facet for the plate (keeps everything at least FACET_D from C)
    g = g.difference(box(-400, C[1] - 400, 400, C[1] - FACET_D))
    # round the outer corners a little
    return g.buffer(-2.0, join_style="round").buffer(2.0, join_style="round")


def slot_rect(seg, x0, x1, s0, s1):
    return Polygon([seg_point(seg, x0, s0), seg_point(seg, x1, s0),
                    seg_point(seg, x1, s1), seg_point(seg, x0, s1)])


POST_S0 = 2 * tA + 0.6        # post back face, outward of the panel front, at the vertex
POST_W, POST_H, POST_R = 6.0, 21.0, 7.0


def post_frame(a_deg):
    """Pseudo-segment for a joint post: centred on the vertex direction."""
    ph = math.radians(a_deg)
    return dict(phi=a_deg, d=R, W=POST_W)


def tiara_slots():
    out = []
    for seg in seg_layout():
        tw = tab_w(seg["kind"])
        for x in tab_xs(seg["W"], seg["kind"]):
            out.append(slot_rect(seg, x - tw / 2 - SC, x + tw / 2 + SC, -SC / 2, 2 * tA + SC / 2))
    for a in vertices():
        pf = post_frame(a)
        out.append(slot_rect(pf, -SC, POST_W + SC, POST_S0 - SC / 2, POST_S0 + tA + SC / 2))
    return unary_union(out)


def fascia_apothem(kind_th, front):
    if front:
        return min(R_OUT * math.cos(math.radians(kind_th / 2)) - 1.0, FACET_D)
    return R_BACK * math.cos(math.radians(kind_th / 2))


def fascia_layout(front):
    """Per segment: plan frame (as seg_layout) for a fascia panel, outer face at the apothem."""
    out = []
    for seg in seg_layout():
        d = fascia_apothem(seg["th"], front)
        half = d * math.tan(math.radians(seg["th"] / 2)) - (0.6 if front else 0.4)
        out.append(dict(kind=seg["kind"], phi=seg["phi"], d=d, W=2 * half, th=seg["th"]))
    return out


def arch_z(xw):
    return ARCH_H * math.sqrt(1 - (xw / ARCH_A) ** 2) if abs(xw) < ARCH_A else 0.0


def fascia_panel(fr, front):
    """Panel in its own frame: local x 0..W along the panel, y = z. Bottom edge follows the arch."""
    W = fr["W"]
    n = 80
    bottom = []
    for i in range(n + 1):
        x = W * i / n
        xw = seg_point(fr, x, 0.0)[0]
        bottom.append((x, arch_z(xw) * (1.0 if front else 0.92)))
    poly = Polygon(bottom + [(W, FASCIA_H), (0, FASCIA_H)]).buffer(0)
    tabs = unary_union([box(x - FAS_TAB_W / 2, FASCIA_H - 0.5, x + FAS_TAB_W / 2, FASCIA_H + tW)
                        for x in (W * 0.25, W * 0.75)])
    g = unary_union([poly, tabs])
    return g.buffer(-0.8, join_style="round").buffer(0.8, join_style="round")


def fascia_mortises():
    out = []
    for front in (True, False):
        for fr in fascia_layout(front):
            W = fr["W"]
            for x in (W * 0.25, W * 0.75):
                # panel outer face is at s = 0 of the frame; thickness goes inward (toward C) = -s
                out.append(slot_rect(fr, x - FAS_TAB_W / 2 - SC / 2, x + FAS_TAB_W / 2 + SC / 2,
                                     -tW - SC / 2, SC / 2))
    return unary_union(out)


def fascia_parts():
    parts = []
    for front in (True, False):
        done = {}
        for fr in fascia_layout(front):
            kind = fr["kind"]
            nm = f"stand_fascia_{'front' if front else 'back'}_{kind}"
            if nm not in done:
                done[nm] = Part(nm, "walnut_6", fascia_panel(fr, front), poses=[],
                                note=("Front" if front else "Back") + f" arch fascia panel ({kind}); "
                                     "its 2 top tabs go into the mortises under the deck. The lower edge is "
                                     "cut to the arch." + (" Symmetric: the left copy is the same part." if kind != "centre" else ""))
                parts.append(done[nm])
            # outer face at s = 0, thickness inward: pose the panel with its back face at s = -tW
            x, y = seg_point(fr, 0.0, -tW)
            done[nm].poses.append(Pose((x, y, 0.0), (90, 0, fr["phi"])))
    return parts


def stand_parts():
    full = stand_outline()
    slots = tiara_slots()
    parts = fascia_parts()
    zf = FASCIA_H
    solid = full.difference(fascia_mortises())
    parts.append(Part("stand_deck_base", "walnut_6", solid, poses=[Pose((0, 0, zf))],
                      note="Bottom deck layer: the 20 fascia tabs go into its mortises from below."))
    slotted = full.difference(slots)
    parts.append(Part("stand_rib_slotted", "walnut_6", slotted,
                      poses=[Pose((0, 0, zf + i * tW)) for i in (1, 2)],
                      note="Top two deck layers: faceted slot for the tiara tabs + 4 post slots. "
                           "Glue them with a tab dry-fitted in each slot so the slots line up."))
    return parts


def plate_part():
    eng = unary_union([
        G.border_line(PLATE_W, PLATE_H, 1.8, 0.5, r=1.5),
        G.text(PLATE_TEXT, "serif", 6.6, PLATE_W / 2, PLATE_H / 2 - 3.3, "center", 0.25,
               max_w=PLATE_W - 22),
    ])
    for sx in (5.2, PLATE_W - 5.2):
        d = Polygon([(sx - 1.6, PLATE_H / 2), (sx, PLATE_H / 2 + 1.6), (sx + 1.6, PLATE_H / 2),
                     (sx, PLATE_H / 2 - 1.6)])
        eng = unary_union([eng, d])
    shape = G.rrect(PLATE_W, PLATE_H, 2.0)
    zc = (ARCH_H + FASCIA_H) / 2
    y_face = C[1] - fascia_apothem(SEG[2][1], True)
    return Part("name_plate", "acrylic_gold_3", shape, engrave=eng, engrave_render="eng_dark",
                poses=[Pose((-PLATE_W / 2, y_face, zc - PLATE_H / 2), (90, 0, 0))],
                note="Gold mirror acrylic (Ponoko), REVERSE-engraved: engrave the mirror backing on the BACK "
                     "face (mirror the engraving layer) so the text shows the dark walnut. Sticks to the "
                     "centre front arch panel with the supplied double-sided tape.")


# ------------------------------------------------------------------ product
@product
def pageant_tiara():
    parts, comps = [], []
    zt = STAND_H
    layout = seg_layout()
    done = {}
    gem_parts = {}
    for seg in layout:
        kind = seg["kind"]
        W, H = seg["W"], SEG_H[kind]
        if kind not in done:
            clear_g, gold_g, gems = seg_geometry(W, H, kind)
            pc = Part(f"tiara_{kind}_clear", "acrylic_clear_3", clear_g, poses=[],
                      note="Clear filigree back layer.")
            pg = Part(f"tiara_{kind}_gold", "acrylic_gold_3", gold_g, poses=[],
                      note="Gold mirror filigree front layer; glue onto the clear layer, tabs aligned.")
            parts += [pc, pg]
            done[kind] = (pc, pg, gems)
        pc, pg, gems = done[kind]
        pc.poses.append(seg_pose(seg, 0.0, zt))
        pg.poses.append(seg_pose(seg, tA, zt))
        for (gname, p0, p1, hw) in gems:
            if gname == "clear_round":
                disc, fac = round_gem(p0[0], p0[1], hw)
                key, mat, shape = f"gem_clear_round", "acrylic_clear_3", disc
            else:
                bend = 0.0
                shape = leaf(p0, p1, hw, bend)
                shape = shape.buffer(-0.5, quad_segs=6).buffer(0.5, quad_segs=6)
                fac = marquise_facets(p0, p1, hw, bend)
                mat = "acrylic_clear_3" if gname.startswith("clear") else "acrylic_pink_3"
                key = f"gem_{gname}"
            # gem shapes are stored in their own local frame (lower-left at the gem); poses
            # place that frame on the segment
            minx, miny = shape.bounds[0], shape.bounds[1]
            loc_shape = affinity.translate(shape, -minx, -miny)
            loc_fac = affinity.translate(fac, -minx, -miny)
            if key not in gem_parts:
                gem_parts[key] = Part(key, mat, loc_shape, engrave=loc_fac, poses=[],
                                      note="Faceted gem: facets engraved (frosted) on the top face. "
                                           "Glue onto its gold bezel.")
                parts.append(gem_parts[key])
            gx, gy = seg_point(seg, minx, 2 * tA)
            gem_parts[key].poses.append(Pose((gx, gy, zt + miny), (90, 0, seg["phi"])))
    # mirror-pair gems (pears) share one part: same shape both sides only if symmetric -> check
    # joint posts with round gems
    post = unary_union([box(0, -TAB_D, POST_W, POST_H), G.circle(POST_W / 2, POST_H + 2.0, POST_R)])
    post = post.buffer(0.6, quad_segs=6).buffer(-0.6, quad_segs=6)
    pp = Part("joint_post_gold", "acrylic_gold_3", post, poses=[],
              note="Gold post that covers each joint between two tiara segments.")
    pr = gem_parts["gem_clear_round"]          # same 10 mm round gem as on the mid segments
    pr.note = "Round faceted gem (10 mm): one on each mid segment's lower bezel, one on each joint post."
    for a in vertices():
        pf = post_frame(a)
        pp.poses.append(seg_pose(pf, POST_S0, zt))
        gx, gy = seg_point(pf, POST_W / 2 - 5.0, POST_S0 + tA)
        pr.poses.append(Pose((gx, gy, zt + POST_H + 2.0 - 5.0), (90, 0, a)))
    parts += [pp]
    parts += stand_parts()
    parts.append(plate_part())


    # sheet-limit check (305 x 508 mm)
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        w, h = sorted((x1 - x0, y1 - y0))
        assert w <= 305 and h <= 508, f"{p.name} {w:.0f} x {h:.0f} mm exceeds the 305 x 508 sheet"

    full = stand_outline()
    bx0, by0, bx1, by1 = full.bounds
    height = STAND_H + SEG_H["centre"]
    summary = (f"Pageant tiara display, {bx1 - bx0:.0f} x {by1 - by0:.0f} mm footprint, {height:.0f} mm tall "
               f"({(bx1 - bx0) / 25.4:.1f} x {(by1 - by0) / 25.4:.1f} x {height / 25.4:.1f} in). A five-segment "
               f"tiara of clear and gold-mirror acrylic filigree with faceted pink and clear acrylic gems, "
               f"standing in a curved slot on an open walnut arch stand (front and back arch panels under a "
               f"3-layer curved deck), with a gold mirror engraved plate: {PLATE_TEXT}. Display piece, not wearable.")
    return Product(
        SLUG, "Pageant Tiara Display", 129, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=HARDWARE, assembly=ASSEMBLY, sample_text=PLATE_TEXT,
        personalization="Plate text (one line, up to ~26 characters at full size; longer text shrinks "
                        "to fit). Set PLATE_TEXT in kit_pageant_tiara.py.",
        process_notes=PROCESS_NOTES)


HARDWARE = [
    "Wood glue (Titebond II), about 15 ml, for the walnut stand (10 arch panels + 3 deck layers)",
    "Clear gem glue, 9 ml tube (Beacon Gem-Tac or E6000 Clear, both acrylic-safe), for the acrylic layers and gems",
    "Double-sided mounting tape, 2 pieces 100 x 12 mm (3M 4011 / VHB type) for the plate",
    "4 x 10 mm self-adhesive felt bumpers under the stand",
    "2 cotton gloves (keep fingerprints off the mirror acrylic) - optional",
]

ASSEMBLY = [
    "Peel the masking film from every acrylic part (clear and gold filigree layers, joint posts, pink "
    "and clear gems) and from the gold plate. Wear the cotton gloves for the gold parts.",
    "Stand: turn the bottom deck layer (with 20 small mortises) upside down. Glue the 5 front arch panels "
    "into the outer row of mortises (centre panel in the middle, the matching mid and end panels either "
    "side, arch cut toward the floor) and the 5 back arch panels into the inner row. Let it set 30 minutes, "
    "then turn it over.",
    "Glue the two slotted deck layers on top. Before the glue sets, push one tiara segment's tabs into "
    "each slot to line them up, then pull them out. Weigh the stand down with books for 1 hour.",
    "Tiara segments: for each of the five segments, put a few small dots of gem glue on the clear layer's "
    "band and filigree, lay the matching gold layer on top with the tabs exactly aligned, and press. Keep "
    "glue away from the tabs and the gem seats' edges. Leave 20 minutes.",
    "Gems: glue the large pink marquise on the centre segment's gold bezel, the small one below it, the two "
    "clear pears on the side bezels, the medium pink marquises on the two mid segments (with a clear round "
    "gem on each lower bezel) and the small pink marquises on the two end segments. Engraved facets face "
    "out. Glue a clear round gem on the disc of each of the four gold joint posts. Leave 1 hour.",
    "Stand the tiara: push the centre segment's tabs into the middle of the curved slot, then a mid and an "
    "end segment on each side. Clear layer to the back, gold to the front.",
    "Push a gold joint post into each of the four small slots in front of the joints.",
    "Stick the double-sided tape on the back of the name plate and press it centred on the front centre "
    "arch panel, above the arch. Stick the four felt bumpers under the feet.",
]

PROCESS_NOTES = """**AUDIT FIX 2026-10-29 (audit 2 #51).** The stand was 11 stacked walnut crescents whose lower 6 layers stepped inward to make the arch, so from the side it read as a staircase (and used 17 walnut part-layers). It is now an open ARCH like the concept: 5 front and 5 back vertical walnut 6.4 panels following the tiara's polygon, each with a smooth arch curve cut in its lower edge (40 mm rise, 252 mm span at the floor), tabbed into a 3-layer curved walnut deck that carries the tiara slot. Gold mirror and pink acrylic both come from Ponoko (2 colours); the gold/black plastic plate is gold mirror acrylic, reverse-engraved. The tiara and its filigree are unchanged. **Vendor split:** Ponoko cuts everything in one order: walnut (Pololu has no walnut), gold mirror and pink acrylic (Pololu has no colour or mirror acrylic) and the clear acrylic (Pololu stocks it, but one shipment is simpler). No paint, stain or solvent work: the acrylic layers are glued with an acrylic-safe gem glue (not solvent cement).

Price $129 is a guess at retail for a 9.7 in tall premium pageant display kit; it needs a costing pass in costing.py / cost_model.xlsx.

**Is it wearable?** No. The tiara is five rigid flat segments that are only held by their tabs in the stand; it has no continuous band, no combs or loops, and the curve (R 220 mm) is far wider than a head. It is sold as a display piece. A wearable version would need a bought metal tiara band (or headband) with the acrylic filigree glued to its front - a possible later product.

**Why segments, not a flexed band.** Bending 3 mm cast acrylic to R 220 mm leaves ~0.7 % strain in the part; around laser-cut filigree holes that crazes and cracks over weeks (faster if glue or cleaner touches it), and the metallised film on gold mirror acrylic cracks first. Living hinges do not work in acrylic. So the curve is a five-sided polygon of flat segments; four gold posts with round gems cover the joints, as in the concept picture. The stand is eleven flat-cut walnut crescents ("stacked curved ribs") - no bending, no steaming, and the crescents nest concentrically on the sheet. A walnut living hinge would also work for a curved front fascia, but it would only be decoration, and kerf-bent hinges need a jig and glue-up that customers find hard.

**Sheets (all parts fit 305 x 508 mm):** walnut ply 6.4 mm: about 1.5 sheets (3 deck crescents + 10 arch panels). Clear cast acrylic 3 mm: 1 sheet (5 filigree layers, gems, post gems). Gold mirror acrylic 3 mm: 1 sheet (5 filigree layers + 4 posts; could be a half sheet). Pink translucent acrylic 3 mm: offcut (6 gems, ~120 x 60 mm). The plate comes from the gold mirror sheet.

**Fit / test cut.** The tiara slot is 2 x 3.0 + 0.15 mm = 6.15 mm wide; acrylic sheet thickness varies about +-10 %, so a thick sheet pair may not enter. Cut the centre segment layers and a 60 mm piece of the slotted rib first and dry-fit before the first sale. Filigree strokes are 3 mm wide (min web >= 2 mm, checked); sharp tips are rounded at 0.7 mm so acrylic points do not snap off in packing.

**Finishes.** None needed: walnut comes off the laser finished (no oil, stain or paint). Gold mirror acrylic: the mirror is seen through its front face, so its painted back faces the clear layer; from behind the tiara the clear areas show the grey backing (acceptable for a display piece; note it on the listing). Engraving is on the laser (top) face only: the plate text, the gem facets (frosted lines). Nothing is flipped or engraved on the back.

**Fonts.** Plate: Georgia via geom.FONTS["serif"]. Gem facets, diamonds and filigree are drawn geometry, not glyphs.

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave all laser parts (walnut 6.4 mm, clear acrylic 3 mm, gold mirror acrylic 3 mm, pink acrylic 3 mm) | Ponoko | Every part comes off the laser finished. Leave the masking film on the acrylic (protects the mirror). Engrave the gem facets and the plate on the top face. If the fabricator has no pink acrylic, transparent red or "rose" works, or clear gems throughout. |
| Pack the sheets/parts with the printed assembly card | Fabricator | Filigree layers flat between card (the tips are fragile); gems and posts in a small zip bag. |
| Hardware bag: 15 ml wood glue, 9 ml gem glue, plate tape, 4 felt bumpers, gloves | Hardware supplier (McMaster-Carr / Amazon) drop-ships, or the fabricator stocks pre-packed bags | All standard catalogue items. |
| Glue the stand stack, glue the tiara layers and gems, slot it together, fit the plate | Customer | About 1.5 h plus drying. Needs only a few heavy books and a paper towel. |
| Personalise PLATE_TEXT, re-run the generator, send the plate file | Andrew | ~5 min per order (only the plate file changes; the rest of the kit can be cut in batches). |

**Still needs Andrew's hands:** (1) the per-order plate text + upload, (2) pairing the hardware bag with the laser parcel if supplier and fabricator ship separately, (3) one test cut of the slot fit.
Ideas to remove them: (1) a website form that writes PLATE_TEXT and emails the plate SVG to the fabricator (the tiara and stand are not personalised, so the fabricator can keep a stock of them); (2) have the fabricator hold pre-packed hardware bags (one supplier order a quarter); (3) put the slot/tab test pieces on the first calibration order with the tolerance comb.
"""
