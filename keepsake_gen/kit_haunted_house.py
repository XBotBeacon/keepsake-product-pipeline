"""Kit: Halloween haunted house (concept round7 #59, `59-haunted-house.png`). Seasonal decor kit.

A slot-together layered haunted manor on an engraved walnut base, about 290 x 190 mm footprint
and 330 mm to the tallest bat. Flat-pack, customer-assembled:

  base     finger-jointed open walnut box (deck + 4 aprons with bracket-foot cut-outs). The front
           apron's outward (top) face is engraved "THE MILLER MANOR — EST. 2026" along the front edge (parameter).
  house    three finger-jointed dark walnut 6.4 "blocks" (tall centre gable, left and right wings),
           each 4 walls with a front-facing gable, tabbed down into the deck so each block lifts
           off to switch its LED tealight. Each block: two walnut 3.2 roof panels with a fish-scale
           eave plus a second scalloped shingle course on top, a walnut fretwork bargeboard with a
           tall finial, walnut window trims, and a translucent ORANGE acrylic glow panel inside.
  tower    walnut 3.2 square tower astride the centre ridge, walnut cap and a cross-halved spire.
  crest    black acrylic "iron" cresting along the three ridges + a cross-halved walnut spire on
           the left wing.
  porch    walnut arcade front with railings, two side arches and a flat roof, a door overlay
           and a walnut step.
  fence    two crooked walnut picket fence runs (one part, qty 2), tabbed into the deck.
  bats     four black acrylic bats on PRE-BENT 1/16 in brass rods (bought in) that plug into the deck.

FIX 2026-10-29 (09_Ideabook/audit/AUDIT_2.md #61, "reads as a cheerful church/cottage"): maple
fence/trims/porch -> walnut; engraved shingles -> real shingle layers; engraved siding dropped (cost);
taller finials, a wing spire and black ridge cresting; bats black acrylic; rods arrive pre-bent;
bolder box-joint fingers. Old module: _replaced/kit_haunted_house_pre_fix.py.
  chimney  two cross-halved walnut plates on the right wing ridge.
  light    3 bought-in flameless LED tealights, one per block.

Engraving is on the top face only (outward faces of walls/roofs, top of the deck).
World axes: X right, -Y toward the viewer, Z up, mm. Deck centred on the origin.

Blender post-step (orange glow on the acrylic + warm lights inside, re-render, re-export GLB):
  blender -b --factory-startup --python kit_haunted_house.py -- --samples 64
"""
import math
import os
import random
import sys

SLUG = "haunted-house"
ORANGE_KEY = "acrylic_orange_3"
TEALIGHTS = []   # filled below on the generator side; the Blender step recomputes them


# ------------------------------------------------------------------ Blender post-step
def _blender_tint():
    import bpy
    from mathutils import Vector
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import blender_build as BB   # parses --samples / --res after "--"
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    col = (1.0, 0.25, 0.01)
    m = BB.plain("acrylic_orange_glow", col, rough=0.12, trans=0.0, coat=0.2)
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Emission Color"].default_value = (1.0, 0.16, 0.0, 1)
    b.inputs["Emission Strength"].default_value = 1.2
    m.diffuse_color = (*col, 1)
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = 0
    for o in objs:
        if o.get("material") != ORANGE_KEY:
            continue
        for slot in o.material_slots:
            if slot.material and not slot.material.name.startswith("engrave"):
                slot.material = m
        n += 1
    # warm point lights where the LED tealights stand (render only, not exported)
    for o in objs:
        if o.name.startswith("led_tealight_flame"):
            L = bpy.data.lights.new("_glow", "POINT")
            L.energy = 1.5
            L.color = (1.0, 0.55, 0.2)
            L.shadow_soft_size = 0.006
            lo = bpy.data.objects.new("_glow", L)
            bpy.context.scene.collection.objects.link(lo)
            lo.location = o.matrix_world @ Vector((0, 0, 0.012))
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"TINTED {SLUG}: {n} orange acrylic parts, GLB "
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
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

MATERIALS.setdefault(ORANGE_KEY, dict(
    t=3.0, label='Cast acrylic, translucent orange 3 mm (Ponoko stock colour)',
    render="ochre_photo", laser=True))
BLACK_KEY = "acrylic_black_3"
MATERIALS.setdefault(BLACK_KEY, dict(
    t=3.0, label="Cast acrylic, black gloss 3 mm (Ponoko stock colour)", render="black_metal", laser=True))

# FIX 2026-10-29 (audit 2 #61): no maple anywhere. The old white maple trims, bargeboards, porch and
# fence read as a cheerful cottage; they are walnut 3.2 now (dark Victorian manor). MP is kept as a
# name for "trim stock" so the geometry code is unchanged.
W6, W3, OR, BK = "walnut_6", "walnut_3", ORANGE_KEY, BLACK_KEY
MP = W3
M6 = W6   # walls: dark walnut 6.4
T6, T3, TA = MATERIALS[W6]["t"], MATERIALS[W3]["t"], MATERIALS[OR]["t"]

INSCRIPTION = "THE MILLER MANOR — EST. 2026"

# ---------------------------------------------------------------- key sizes (mm)
BW, BD, BH = 290.0, 190.0, 34.0      # base footprint / height
Z0 = BH                              # deck top
LIFT_CLR = 0.3                       # extra mortise clearance so the house blocks lift off
BACK_OV = 4.0                        # roof overhang at the back

# block: centre x, front-face y, width, depth, wall height, pitch, eave overhang L/R,
#        finial height, pendant length
BLOCKS = {
    "centre": dict(xc=0.0, yf=-35.0, W=90.0, D=100.0, Hw=135.0, p=62.0, ovL=8.0, ovR=8.0, fin=32.0, pend=16.0),
    "left":   dict(xc=-88.0, yf=-25.0, W=80.0, D=80.0, Hw=115.0, p=58.0, ovL=8.0, ovR=0.0, fin=34.0, pend=8.0),
    "right":  dict(xc=83.0, yf=-20.0, W=70.0, D=70.0, Hw=95.0, p=58.0, ovL=0.0, ovR=8.0, fin=30.0, pend=8.0),
}
for _b in BLOCKS.values():
    _b["apex"] = _b["Hw"] + _b["W"] / 2 * math.tan(math.radians(_b["p"]))

FENCE_YB = -62.4          # back face of the fence
FENCE_L = 112.0           # each fence run, x from +-142 to +-30
PORCH_Y = -60.0           # front face of the porch arcade
PORCH_H = 64.0
WIRE_Y = 82.0

# ---------------------------------------------------------------- wall orientation helpers
SIDES = {  # rot, along-wall unit u, outward normal n
    "front": ((90, 0, 0), (1, 0), (0, -1)),
    "right": ((90, 0, 90), (0, 1), (1, 0)),
    "back": ((90, 0, 180), (-1, 0), (0, 1)),
    "left": ((90, 0, -90), (0, -1), (-1, 0)),
}
RANK = {"front": 0, "back": 1, "right": 2, "left": 3}
NEIGH = {"front": ("left", "right"), "right": ("front", "back"),
         "back": ("right", "left"), "left": ("back", "front")}


def wall_origin(b, side):
    """World (x, y) of the wall's local origin (left end seen from outside, inner face)."""
    t = b.get("t", T6)
    x0, x1 = b["xc"] - b["W"] / 2, b["xc"] + b["W"] / 2
    y0, y1 = b["yf"], b["yf"] + b["D"]
    return {"front": (x0, y0 + t), "back": (x1, y1 - t),
            "right": (x1 - t, y0), "left": (x0 + t, y1)}[side]


def layer_pose(b, side, offset=0.0, z=Z0):
    """Pose of a layer parallel to a block wall. offset > 0 moves it outward (overlays sit at
    offset = T6), offset < 0 inward (acrylic behind the wall at offset = -TA)."""
    rot, u, n = SIDES[side]
    ox, oy = wall_origin(b, side)
    return Pose((ox + n[0] * offset, oy + n[1] * offset, z), rot)


def footprint(pose, u0, u1, t, clr):
    """World XY rectangle under a vertical part's tab (local x u0..u1, thickness t)."""
    rot = tuple(pose.rot)
    _, u, n = next(v for v in SIDES.values() if v[0] == rot)
    pts = [(pose.loc[0] + a * u[0] + s * n[0], pose.loc[1] + a * u[1] + s * n[1])
           for a in (u0, u1) for s in (0, t)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return box(min(xs) - clr / 2, min(ys) - clr / 2, max(xs) + clr / 2, max(ys) + clr / 2)


def box_side_panel(side, A, B, t):
    left, right = NEIGH[side]
    edges = {"u0": RANK[side] < RANK[left], "u1": RANK[side] < RANK[right], "v0": None, "v1": None}
    corners = {}
    for cu, nb in (("u0", left), ("u1", right)):
        for cv in ("v0", "v1"):
            corners[(cu, cv)] = RANK[side] < RANK[nb]
    return G.finger_panel(A, B, t, edges, corners, finger=WALL_FINGER)


WALL_FINGER = 30.0   # FIX (cost): bolder 30 mm box-joint fingers on the house walls (was 19 mm)
BASE_FINGER = 40.0   # and 40 mm on the base box: about a third less cut line, same box-joint look


# ---------------------------------------------------------------- 2D motifs
def gothic(w, h, x, y):
    """Pointed (equilateral) gothic arch opening, lower-left at (x, y)."""
    spring = h - w * math.sqrt(3) / 2
    top = G.circle(x, y + spring, w, 96).intersection(G.circle(x + w, y + spring, w, 96))
    top = top.intersection(box(x, y + spring, x + w, y + h + 1))
    return unary_union([box(x, y, x + w, y + spring), top])


def window_panes(kind, w, h, x, y):
    """Opening outline and the cut-out panes (outline minus 2.4 mm muntins)."""
    if kind == "round":
        r = w / 2
        out = G.circle(x + r, y + r, r, 64)
        bars = unary_union([box(x + r - 1.4, y, x + r + 1.4, y + w), box(x, y + r - 1.4, x + w, y + r + 1.4)])
    elif kind == "slit":
        out = G.arch_top(w, h, x, y, rise=w / 2)
        bars = box(x, y + h * 0.45 - 1.2, x + w, y + h * 0.45 + 1.2)
    else:
        out = gothic(w, h, x, y)
        spring = h - w * math.sqrt(3) / 2
        bars = unary_union([box(x + w / 2 - 1.2, y, x + w / 2 + 1.2, y + h),
                            box(x, y + spring - 1.2, x + w, y + spring + 1.2),
                            box(x, y + spring * 0.45 - 1.2, x + w, y + spring * 0.45 + 1.2)])
    return out, out.difference(bars)


def window_trim(kind, w, h, x, y):
    out, _ = window_panes(kind, w, h, x, y)
    ring = out.buffer(3.5, quad_segs=16).difference(out)
    if kind != "round":
        ring = unary_union([ring, box(x - 6, y - 4.5, x + w + 6, y + 0.5)])
    return ring


def siding(shape, avoid, step=7.0, w=0.5):
    minx, miny, maxx, maxy = shape.bounds
    lines = [G.line_rect(minx - 1, yy, maxx + 1, yy, w) for yy in
             [miny + step * k for k in range(1, int((maxy - miny) / step) + 1)]]
    g = unary_union(lines).intersection(shape.buffer(-1.5))
    return g.difference(avoid.buffer(2.0)) if avoid is not None else g


def cobweb(cx, cy, r, a0, a1, w=0.7):
    n = 5
    angs = [math.radians(a0 + (a1 - a0) * i / (n - 1)) for i in range(n)]
    out = [G.line_rect(cx, cy, cx + r * math.cos(a), cy + r * math.sin(a), w) for a in angs]
    for k in range(1, 5):
        rk = r * k / 4.6
        pts = []
        for i, a in enumerate(angs):
            pts.append((cx + rk * math.cos(a), cy + rk * math.sin(a)))
            if i < n - 1:
                am = (a + angs[i + 1]) / 2
                pts.append((cx + rk * 0.86 * math.cos(am), cy + rk * 0.86 * math.sin(am)))
        out.append(LineString(pts).buffer(w / 2, quad_segs=3))
    return unary_union(out)


def bat(span):
    s = span / 2
    half = [(0.06, 0.08), (0.30, 0.27), (0.50, 0.34), (0.75, 0.31), (1.0, 0.22), (0.86, 0.03),
            (0.80, 0.11), (0.67, -0.05), (0.58, 0.05), (0.45, -0.09), (0.35, 0.02), (0.19, -0.11),
            (0.06, -0.10)]
    wing = Polygon(half)
    wings = unary_union([wing, affinity.scale(wing, -1, 1, origin=(0, 0))])
    body = G.ellipse(0, -0.02, 0.12, 0.18)
    head = G.circle(0, 0.17, 0.08)
    ears = [Polygon([(-0.08, 0.18), (-0.06, 0.32), (0.0, 0.22)]),
            Polygon([(0.08, 0.18), (0.06, 0.32), (0.0, 0.22)])]
    g = unary_union([wings, body, head] + ears)
    g = affinity.scale(g, s, s * 1.35, origin=(0, 0)).buffer(0.6, quad_segs=6).buffer(-0.6, quad_segs=6)
    hole_y = -0.02 * s * 1.35
    return g.difference(G.circle(0, hole_y, 0.85, 24)), hole_y


# ---------------------------------------------------------------- windows per block (wall coords)
# (wall side, kind, w, h, x, y)
WINDOWS = {
    "centre": [("front", "gothic", 20, 44, 17, 84), ("front", "gothic", 20, 44, 53, 84),
               ("front", "round", 26, 26, 32, 155),
               ("front", "slit", 7, 34, 21, 8), ("front", "slit", 7, 34, 62, 8)],
    "left": [("front", "gothic", 22, 46, 29, 14), ("front", "gothic", 20, 40, 30, 68),
             ("front", "gothic", 12, 22, 34, 120), ("left", "gothic", 18, 36, 31, 56)],
    "right": [("front", "gothic", 22, 44, 24, 14), ("front", "gothic", 16, 24, 27, 96),
              ("right", "gothic", 18, 34, 26, 40)],
}
TRIMMED = {"gothic", "round"}


def gable_outline(b):
    W, Hw, apex = b["W"], b["Hw"], b["apex"]
    return Polygon([(0, 0), (W, 0), (W, Hw), (W / 2, apex), (0, Hw)])


def wall_tabs(A, n=2):
    cs = [A * 0.28, A * 0.72] if n == 2 else [A / 2]
    return cs, [box(c - 7, -T6, c + 7, 0.01) for c in cs]


def bargeboard(b):
    W, Hw, p = b["W"], b["Hw"], math.radians(b["p"])
    tp, rise = math.tan(p), T3 / math.cos(p)
    ovL, ovR, band = b["ovL"], b["ovR"], 7.5 / math.cos(p)
    xa, ya = W / 2, b["apex"] + rise
    pL = (-ovL, Hw - ovL * tp + rise)
    pR = (W + ovR, Hw - ovR * tp + rise)
    top = [pL, (xa, ya), pR]
    bot = [(x, y - band) for x, y in top]
    g = Polygon(top + bot[::-1])
    bumps = []
    for (xs, ys), (xe, ye) in ((bot[0], bot[1]), (bot[1], bot[2])):
        L = math.dist((xs, ys), (xe, ye))
        k = int(L // 6.5)
        for i in range(1, k):
            t = i / k
            bumps.append(G.circle(xs + (xe - xs) * t, ys + (ye - ys) * t, 2.3, 16))
    fh = b["fin"]
    fin = [box(xa - 2.2, ya - 3, xa + 2.2, ya + fh - 6),
           G.circle(xa, ya + fh * 0.45, max(3.2, fh * 0.1), 32),
           Polygon([(xa - 3, ya + fh - 7), (xa + 3, ya + fh - 7), (xa, ya + fh)])]
    yb = ya - band
    pend = [box(xa - 2.2, yb - b["pend"], xa + 2.2, yb + 1),
            Polygon([(xa - 4, yb - b["pend"]), (xa, yb - b["pend"] - 5), (xa + 4, yb - b["pend"]),
                     (xa, yb - b["pend"] + 4)])]
    holes = []
    for (xs, ys), (xe, ye) in ((top[0], top[1]), (top[1], top[2])):
        L = math.dist((xs, ys), (xe, ye))
        k = int(L // 9.0)
        for i in range(1, k):
            t = i / k
            holes.append(G.circle(xs + (xe - xs) * t, ys + (ye - ys) * t - 3.75 / math.cos(p), 1.4, 16))
    return unary_union([g] + bumps + fin + pend).buffer(0).difference(unary_union(holes))


def roof_shingles(L, Dl):
    out = []
    row = 7.0
    k = 1
    y = row
    while y < L - 2:
        out.append(G.line_rect(1.5, y, Dl - 1.5, y, 0.6))
        y += row
    # staggered vertical joints
    j = 0
    y = 0.0
    while y < L - 2:
        off = 4.5 if j % 2 else 0.0
        x = 4.0 + off
        while x < Dl - 3:
            out.append(G.line_rect(x, y + 0.5, x, min(y + row, L - 1.5), 0.6))
            x += 9.0
        y += row
        j += 1
    return unary_union(out).intersection(box(1.5, 1.5, Dl - 1.5, L - 1.5))


SC_R = 4.6     # fish-scale shingle radius (9.2 mm scallops)


def scalloped(a, L, Dl, phase):
    """Roof layer: local x from a (scalloped lower edge) to L (ridge), y 0..Dl."""
    r = SC_R
    g = [box(a + r, 0, L, Dl)]
    y = r - phase
    while y < Dl + r:
        g.append(G.circle(a + r, y, r, 32))
        y += 2 * r
    return unary_union(g).intersection(box(a, 0, L, Dl)).buffer(0)


# ---------------------------------------------------------------- one block of the house
def block_parts(name, b, mortises):
    parts = []
    W, D, Hw = b["W"], b["D"], b["Hw"]
    p = math.radians(b["p"])
    wins = WINDOWS[name]
    gab = gable_outline(b)

    def openings(side):
        outs, panes = [], []
        for s, kind, w, h, x, y in wins:
            if s == side:
                o, pn = window_panes(kind, w, h, x, y)
                outs.append(o)
                panes.append(pn)
        return unary_union(outs) if outs else None, unary_union(panes) if panes else None

    # front / back
    cs, tabs = wall_tabs(W)
    fb = box_side_panel("front", W, Hw, T6)
    fb = unary_union([fb, Polygon([(0, Hw - 0.01), (W, Hw - 0.01), (W / 2, b["apex"])])] + tabs).buffer(0)
    outs, panes = openings("front")
    front = fb.difference(panes)
    eng = None                      # FIX: no engraved siding (cost); cobwebs only
    if name == "left":
        eng = unary_union([eng, cobweb(T6 - 2, Hw - 1, 22, 270, 345)])
    if name == "right":
        eng = unary_union([eng, cobweb(W - T6 + 2, Hw - 1, 20, 195, 270)])
    if eng is not None:
        eng = eng.intersection(front.buffer(-1.0)).difference(outs.buffer(1.5))
    fp, bp = layer_pose(b, "front"), layer_pose(b, "back")
    parts.append(Part(f"{name}_wall_front", M6, front, engrave=eng, poses=[fp],
                      note="Finger-jointed corners; engraved siding faces out; tabs into the deck"))
    parts.append(Part(f"{name}_wall_back", M6, fb, poses=[bp],
                      note="Plain gable back wall"))
    for c in cs:
        mortises.append(footprint(fp, c - 7, c + 7, T6, SLOT_CLEARANCE + LIFT_CLR))
        mortises.append(footprint(bp, c - 7, c + 7, T6, SLOT_CLEARANCE + LIFT_CLR))

    # sides
    cs, tabs = wall_tabs(D)
    for side in ("left", "right"):
        sw = unary_union([box_side_panel(side, D, Hw, T6)] + tabs).buffer(0)
        so, spn = openings(side)
        shape = sw.difference(spn) if spn is not None else sw
        outer = (name == "left" and side == "left") or (name == "right" and side == "right")
        eng = None                  # FIX: no engraved siding
        sp = layer_pose(b, side)
        pname = f"{name}_wall_{side}"
        if name == "centre" and side == "right":
            parts[-1].poses.append(sp)            # centre left/right walls are identical
            parts[-1].name = "centre_wall_side"
        else:
            parts.append(Part(pname, M6, shape, engrave=eng, poses=[sp],
                              note="Outer side wall with a window" if so is not None else "Side wall"))
        for c in cs:
            mortises.append(footprint(sp, c - 7, c + 7, T6, SLOT_CLEARANCE + LIFT_CLR))
        if so is not None:
            minx, miny, maxx, maxy = so.bounds
            patch = box(minx - 6, miny - 6, maxx + 6, maxy + 6)
            parts.append(Part(f"{name}_side_glow", OR, patch, poses=[layer_pose(b, side, -TA)],
                              note="Orange glow patch, glue inside behind the side window"))

    # orange glow panel behind the front windows
    top = max(o.bounds[3] for o in [outs]) + 8
    glow = gab.buffer(-1.2, join_style="mitre").intersection(box(T6 + 0.3, 0.5, W - T6 - 0.3, top))
    parts.append(Part(f"{name}_glow_panel", OR, glow, poses=[layer_pose(b, "front", -TA)],
                      note="Transparent orange acrylic; glue inside the front wall behind the windows"))

    # window trims (walnut overlays), grouped by identical shape
    groups = {}
    for s, kind, w, h, x, y in wins:
        if kind not in TRIMMED:
            continue
        groups.setdefault((kind, w, h), []).append((s, x, y))
    for (kind, w, h), lst in groups.items():
        s0, x0, y0 = lst[0]
        ring = window_trim(kind, w, h, 0, 0)
        poses = []
        for s, x, y in lst:
            pz = layer_pose(b, s, T6)
            u, n = SIDES[s][1], SIDES[s][2]
            poses.append(Pose((pz.loc[0] + u[0] * x, pz.loc[1] + u[1] * x, Z0 + y), pz.rot))
        parts.append(Part(f"{name}_trim_{kind}_{w}x{h}", MP, ring, poses=poses,
                          note="Maple window trim + sill, glue round the window opening"))

    # bargeboard with finial
    parts.append(Part(f"{name}_bargeboard", MP, bargeboard(b), poses=[layer_pose(b, "front", T6)],
                      note="Gingerbread gable trim with finial; glue to the gable, top edge flush with the roof"))

    # roof panels
    x0, x1 = b["xc"] - W / 2, b["xc"] + W / 2
    Dl = D + BACK_OV
    for nm, ov, loc in (("L", b["ovL"], None), ("R", b["ovR"], None)):
        L = (W / 2 + ov) / math.cos(p)
        z = Z0 + Hw - ov * math.tan(p)
        if nm == "L":
            pose = Pose((x0 - ov, b["yf"], z), (0, -b["p"], 0))
        else:
            pose = Pose((x1 + ov, b["yf"] + Dl, z), (0, -b["p"], 180))
        # local x along the slope (0 = eave), local y along the depth
        # FIX: real shingle LAYERS instead of engraved shingles: the panel has a fish-scale eave and a
        # second scalloped shingle course is glued over its upper part (stepped, shadowed rows).
        shape = scalloped(0.0, L, Dl, 0.0)
        parts.append(Part(f"{name}_roof_{nm}", W3, shape, poses=[pose],
                          note="Roof panel with a fish-scale eave; glue onto the gable edges"))
        a = round(L * 0.48, 1)
        nx, nz = (-math.sin(p), math.cos(p)) if nm == "L" else (math.sin(p), math.cos(p))
        opose = Pose((pose.loc[0] + nx * T3, pose.loc[1], pose.loc[2] + nz * T3), pose.rot)
        parts.append(Part(f"{name}_shingle_{nm}", W3, scalloped(a, L, Dl, SC_R), poses=[opose],
                          note="Upper shingle course: glue on the roof panel, straight edge flush with the ridge"))
    return parts


# ---------------------------------------------------------------- porch, step, fence, chimney, bats
def porch_parts(mortises):
    parts = []
    PW = 76.0
    panel = unary_union([G.rect(PW, PORCH_H), Polygon([(-2, PORCH_H - 0.01), (PW + 2, PORCH_H - 0.01),
                                                       (PW / 2, PORCH_H + 20)]),
                         box(PW / 2 - 1.6, PORCH_H + 18, PW / 2 + 1.6, PORCH_H + 30),
                         G.circle(PW / 2, PORCH_H + 31, 3.2, 24)])
    opens = unary_union([G.arch_top(16, 39, 5, 5, rise=8), G.arch_top(16, 39, 55, 5, rise=8),
                         G.arch_top(28, 48, 24, -1, rise=14), G.circle(PW / 2, PORCH_H + 8, 3.5, 32)])
    rails = [box(5, 16, 21, 19), box(55, 16, 71, 19)]
    for x0 in (5, 55):
        for k in range(1, 4):
            xx = x0 + 16 * k / 4
            rails.append(box(xx - 1.1, 5, xx + 1.1, 16.5))
    tabs = [box(5, -T6, 15, 0.01), box(61, -T6, 71, 0.01)]
    front = unary_union([panel.difference(opens)] + rails + tabs).buffer(0)
    fpose = Pose((-PW / 2, PORCH_Y + T3, Z0), (90, 0, 0))
    parts.append(Part("porch_front", MP, front, poses=[fpose],
                      note="Arcade with railings and a small pediment; tabs into the deck"))
    for c in (10, 66):
        mortises.append(footprint(fpose, c - 5, c + 5, T3, SLOT_CLEARANCE))
    # side arches
    SD = -35.0 - (PORCH_Y + T3)     # 21.8
    side = unary_union([G.rect(SD, PORCH_H).difference(G.arch_top(12, 40, (SD - 12) / 2, 6, rise=6)),
                        box(SD / 2 - 5, -T6, SD / 2 + 5, 0.01), box(SD / 2 - 4, PORCH_H - 0.01, SD / 2 + 4, PORCH_H + T3)])
    xs = PW / 2 - T3
    rp = Pose((xs, PORCH_Y + T3, Z0), (90, 0, 90))
    lp = Pose((-xs, -35.0, Z0), (90, 0, -90))
    parts.append(Part("porch_side", MP, side, poses=[rp, lp], note="Tabs into the deck and up through the porch roof"))
    roof_m = []
    for pz in (rp, lp):
        mortises.append(footprint(pz, SD / 2 - 5, SD / 2 + 5, T3, SLOT_CLEARANCE))
        roof_m.append(footprint(pz, SD / 2 - 4, SD / 2 + 4, T3, SLOT_CLEARANCE))
    rx0, ry0 = -40.0, PORCH_Y + T3
    roof = G.rect(80, -35.0 - ry0).difference(unary_union([affinity.translate(m, -rx0, -ry0) for m in roof_m]))
    parts.append(Part("porch_roof", MP, roof, poses=[Pose((rx0, ry0, Z0 + PORCH_H), (0, 0, 0))],
                      note="Rests on the side-arch tabs; glue its back edge to the centre wall"))
    # door overlay on the centre front wall
    door = G.arch_top(26, 48, 0, 0, rise=13)
    deng = unary_union([G.line_rect(x, 3, x, 40, 0.6) for x in (6.5, 13, 19.5)] +
                       [G.circle(21.5, 22, 1.4, 16)]).intersection(door.buffer(-1.5))
    b = BLOCKS["centre"]
    pz = layer_pose(b, "front", T6)
    parts.append(Part("door", W3, door, engrave=deng,
                      poses=[Pose((pz.loc[0] + 32, pz.loc[1], Z0), pz.rot)],
                      note="Glue to the centre wall between the two slit windows"))
    # step
    parts.append(Part("porch_step", W6, G.rrect(50, 10, 1.0),
                      poses=[Pose((-25, PORCH_Y - 10, Z0), (0, 0, 0))],
                      note="Glue on the deck in front of the porch"))
    return parts


def fence_shape(seed=13):
    rnd = random.Random(seed)
    g = []
    for x in (5.0, FENCE_L / 2, FENCE_L - 5.0):          # posts with ball tops
        g += [box(x - 5, 0, x + 5, 38), box(x - 6, 37, x + 6, 40), G.circle(x, 44, 4.2, 24)]
    rails = [affinity.rotate(box(0, 10, FENCE_L, 15), rnd.uniform(-1.6, 1.6)),
             affinity.rotate(box(0, 25, FENCE_L, 30), rnd.uniform(-1.6, 1.6))]
    g += rails
    x = 14.0
    while x < FENCE_L - 12:
        if abs(x - FENCE_L / 2) > 8:
            h = rnd.uniform(27, 37)
            pk = Polygon([(-2.6, -2), (2.6, -2), (2.6, h - 4), (0, h + rnd.uniform(0, 3)), (-2.6, h - 4)])
            pk = affinity.rotate(pk, rnd.uniform(-6, 6), origin=(0, 0))
            g.append(affinity.translate(pk, x, 0))
        x += 9.0
    shape = unary_union(g).intersection(box(-10, 0, FENCE_L + 10, 100))
    shape = unary_union([shape] + [box(c - 4, -T6, c + 4, 0.01) for c in (5.0, FENCE_L / 2, FENCE_L - 5.0)])
    return G.drop_small_holes(shape.buffer(0), 4.0)


def fence_parts(mortises):
    shape = fence_shape()
    lp = Pose((-142.0, FENCE_YB, Z0), (90, 0, 0))
    rp = Pose((142.0, FENCE_YB - T3, Z0), (90, 0, 180))
    for pz in (lp, rp):
        for c in (5.0, FENCE_L / 2, FENCE_L - 5.0):
            mortises.append(footprint(pz, c - 4, c + 4, T3, SLOT_CLEARANCE))
    return [Part("fence_run", MP, shape, poses=[lp, rp],
                 note="Crooked picket fence; the second run is the same part turned round")]


def chimney_parts():
    b = BLOCKS["right"]
    p = math.radians(b["p"])
    xr, yc = b["xc"], b["yf"] + b["D"] - 22.0
    za = Z0 + b["apex"]
    rise = T3 / math.cos(p)
    sl = SLOT_CLEARANCE + T6
    a = Polygon([(-10, rise - 10 * math.tan(p)), (0, rise), (10, rise - 10 * math.tan(p)), (10, 36), (12, 36),
                 (12, 42), (-12, 42), (-12, 36), (-10, 36)]).difference(box(-sl / 2, 20, sl / 2, 43))
    bb = unary_union([box(-8, 2.4, 8, 36), box(-10, 36, 10, 42)]).difference(box(-sl / 2, 1, sl / 2, 20))
    return [Part("chimney_a", W6, a, poses=[Pose((xr, yc + T6 / 2, za), (90, 0, 0))],
                 note="V-notch sits on the right-wing ridge; slot from the top"),
            Part("chimney_b", W6, bb, poses=[Pose((xr - T6 / 2, yc, za), (90, 0, 90))],
                 note="Slot from the bottom; cross-halves into chimney_a, glue to the roof")]


# ---------------------------------------------------------------- central tower with spire
TW, TUP, TCAP = 46.0, 40.0, 56.0      # tower outer square, wall height above the ridge, cap plate
TYC = 23.0                            # tower centre y (on the centre block ridge)
SPIRE_H = 74.0
TOWER_TOP = 0.0                       # set by tower_parts (deck-relative)


def tower_parts():
    global TOWER_TOP
    b = BLOCKS["centre"]
    p = math.radians(b["p"])
    tp, rise = math.tan(p), T3 / math.cos(p)
    h = TW / 2
    zt0 = Z0 + b["apex"] + rise - h * tp            # roof-top height under the tower's outer faces
    vh = h * tp                                     # height of the inverted V at the centre
    yside = T3 * tp                                 # side-wall bottom (roof top at their inner face)
    top = vh + TUP                                  # wall top (local)
    tb = dict(xc=0.0, yf=TYC - h, W=TW, D=TW, t=T3)
    sl = SLOT_CLEARANCE
    parts = []

    def wall(side, win):
        fp = affinity.translate(box_side_panel(side, TW, top - yside, T3), 0, yside)
        g = [fp, box(h - 5, top - 0.01, h + 5, top + T6)]
        if side in ("front", "back"):
            g.append(Polygon([(0, 0), (TW, 0), (TW, yside + 0.01), (0, yside + 0.01)]))
            g = unary_union(g).difference(Polygon([(0, 0), (h, vh), (TW, 0), (TW, -5), (0, -5)]))
        else:
            g = unary_union(g)
        g = g.buffer(0)
        return g.difference(win) if win is not None else g

    fw_out, fw_pane = window_panes("gothic", 14, 28, h - 7, vh + 4)
    sw_out, sw_pane = window_panes("slit", 7, 22, h - 3.5, vh + 6)
    front = wall("front", fw_pane)
    parts.append(Part("tower_wall_front", W3, front,
                      poses=[layer_pose(tb, "front", z=zt0)],
                      note="Inverted-V bottom sits astride the centre roof ridge"))
    parts.append(Part("tower_wall_back", W3, wall("back", None), poses=[layer_pose(tb, "back", z=zt0)]))
    parts.append(Part("tower_wall_side", W3, wall("right", sw_pane),
                      poses=[layer_pose(tb, "right", z=zt0), layer_pose(tb, "left", z=zt0)],
                      note="Side wall with a slit window; flat bottom rests on the roof slope"))
    minx, miny, maxx, maxy = fw_out.bounds
    parts.append(Part("tower_glow", OR, box(minx - 4, miny - 4, maxx + 4, maxy + 4),
                      poses=[layer_pose(tb, "front", -TA, z=zt0)],
                      note="Orange patch glued inside behind the tower window"))
    tr = window_trim("gothic", 14, 28, 0, 0)
    pz = layer_pose(tb, "front", T3, z=zt0)
    parts.append(Part("tower_trim", MP, tr, poses=[Pose((pz.loc[0] + h - 7, pz.loc[1], zt0 + vh + 4), pz.rot)],
                      note="Maple trim round the tower window"))
    # cap plate: wall top tabs + spire tabs
    zc = zt0 + top
    c = TCAP / 2
    m = [footprint(layer_pose(tb, side, z=zc), h - 5, h + 5, T3, sl) for side in ("front", "back", "right", "left")]
    m += [box(-5 - sl / 2, TYC - T3 / 2 - sl / 2, 5 + sl / 2, TYC + T3 / 2 + sl / 2)]
    m += [box(-T3 / 2 - sl / 2, TYC + d - 3 - sl / 2, T3 / 2 + sl / 2, TYC + d + 3 + sl / 2) for d in (-13, 13)]
    cap = G.rect(TCAP, TCAP).difference(unary_union([affinity.translate(q, c, c - TYC) for q in m]))
    parts.append(Part("tower_cap", W6, cap, poses=[Pose((-c, TYC - c, zc), (0, 0, 0))],
                      note="Wall top tabs and spire tabs pass through"))
    # cross-halved spire
    zs = zc + T6
    S = SPIRE_H
    prof = Polygon([(-18, 0), (18, 0), (18, 5), (13, 9), (3.2, S - 14), (0, S), (-3.2, S - 14), (-13, 9), (-18, 5)])
    ball = G.circle(0, S * 0.62, 4.0, 32)
    ss = SLOT_CLEARANCE + T3
    mid = S * 0.42
    spa = unary_union([prof, ball, box(-5, -T6, 5, 0.01)]).intersection(box(-30, -T6 - 1, 30, S * 0.56))
    spa = spa.difference(box(-ss / 2, mid, ss / 2, S))
    spb = unary_union([prof, ball, box(-16, -T6, -10, 0.01), box(10, -T6, 16, 0.01)])
    spb = spb.difference(box(-ss / 2, -T6 - 1, ss / 2, mid))
    parts.append(Part("spire_a", W3, spa, poses=[Pose((0, TYC + T3 / 2, zs), (90, 0, 0))],
                      note="Slot from the top; cross-halves with spire_b"))
    parts.append(Part("spire_b", W3, spb, poses=[Pose((-T3 / 2, TYC, zs), (90, 0, 90))],
                      note="Slot from the bottom; carries the spire point"))
    TOWER_TOP = zs + S - Z0
    return parts


# ---------------------------------------------------------------- FIX: iron cresting + wing spire
def cresting(Lc):
    """Black acrylic ridge cresting: a 3.5 mm rail with spear posts and rings (webs >= 2 mm)."""
    g = [box(0, 0, Lc, 3.5)]
    n = max(2, int(round((Lc - 4) / 9.0)))
    xs = [2.5 + (Lc - 5) * i / n for i in range(n + 1)]
    for x in xs:
        g += [box(x - 1.1, 0, x + 1.1, 9.0), Polygon([(x - 2.6, 8.5), (x + 2.6, 8.5), (x, 14.0)])]
    for x0, x1 in zip(xs, xs[1:]):
        xm = (x0 + x1) / 2
        g.append(G.circle(xm, 6.6, 3.3, 32).difference(G.circle(xm, 6.6, 1.3, 24)))
    return unary_union(g).buffer(0)


def ridge_pose(bn, y0, t):
    b = BLOCKS[bn]
    return Pose((b["xc"] - t / 2, y0, Z0 + b["apex"] + 0.8), (90, 0, 90))


CREST = [("centre", -35.0, 31.0), ("left", -25.0, 52.0), ("right", -20.0, 34.0)]   # block, y start, length


def crest_parts():
    parts = []
    tk = MATERIALS[BK]["t"]
    for bn, y0, Lc in CREST:
        parts.append(Part(f"crest_{bn}", BK, cresting(Lc), poses=[ridge_pose(bn, y0, tk)],
                          note="Black 'iron' cresting: glue upright along the roof ridge (CA gel), front end at the gable"))
    # cross-halved spire on the left wing ridge, behind the cresting
    b = BLOCKS["left"]
    tp = math.tan(math.radians(b["p"]))
    S, hw = 52.0, 9.0
    yc = b["yf"] + 66.0
    ss = SLOT_CLEARANCE + T3
    za = Z0 + b["apex"] + T3 / math.cos(math.radians(b["p"]))   # extrapolated roof-top ridge line
    body = [Polygon([(-hw, -hw * tp), (0, 0), (hw, -hw * tp), (hw, 4), (6, 8), (1.8, S - 10), (0, S),
                     (-1.8, S - 10), (-6, 8), (-hw, 4)]), G.circle(0, S * 0.55, 3.4, 32)]
    a = unary_union(body).buffer(0).difference(box(-ss / 2, S * 0.4, ss / 2, S + 1))
    zb = Z0 + b["apex"] + 0.8
    bb = unary_union([box(-hw, 0, hw, 5), Polygon([(-6, 4.9), (6, 4.9), (1.8, S - 10 - (za - zb)), (0, S - (za - zb)),
                      (-1.8, S - 10 - (za - zb))]), G.circle(0, S * 0.55 - (za - zb), 3.4, 32)]).buffer(0)
    bb = bb.difference(box(-ss / 2, -1, ss / 2, S * 0.4 - (za - zb)))
    parts.append(Part("wing_spire_a", W3, a, poses=[Pose((b["xc"], yc + T3 / 2, za), (90, 0, 0))],
                      note="V-notch straddles the left wing ridge; slot from the top"))
    parts.append(Part("wing_spire_b", W3, bb, poses=[Pose((b["xc"] - T3 / 2, yc, zb), (90, 0, 90))],
                      note="Flat foot along the ridge; slot from the bottom; glue"))
    return parts


BATS = [(-100.0, 205.0, 70.0), (78.0, 252.0, 70.0), (106.0, 212.0, 52.0), (128.0, 150.0, 52.0)]
TILT = 35.0


def bat_parts_and_wires():
    big, hy_b = bat(70)
    small, hy_s = bat(52)
    poses = {70.0: [], 52.0: []}
    wires = []
    zb = Z0 - T6
    for x, zh, span in BATS:
        zv_top = Z0 + zh - 30 * math.cos(math.radians(TILT))
        y2 = WIRE_Y - 30 * math.sin(math.radians(TILT))
        wires.append(Component(f"brass_rod_up_{len(wires)}", "cyl", (0.8, zv_top - zb), "brass",
                               [Pose((x, WIRE_Y, zb))]))
        wires.append(Component(f"brass_rod_bend_{len(wires)}", "cyl", (0.8, 30.0), "brass",
                               [Pose((x, WIRE_Y, zv_top), (TILT, 0, 0))]))
        wires.append(Component(f"brass_rod_tip_{len(wires)}", "cyl", (0.8, 9.0), "brass",
                               [Pose((x, y2, Z0 + zh), (90, 0, 0))]))
        hy = hy_b if span == 70.0 else hy_s
        poses[span].append(Pose((x, y2 - 3.0, Z0 + zh - hy), (90, 0, 0)))
    parts = [Part("bat_large", BK, big, poses=poses[70.0], note="Black acrylic; the pre-bent rod tip goes through the belly hole"),
             Part("bat_small", BK, small, poses=poses[52.0], note="Black acrylic; the pre-bent rod tip goes through the belly hole")]
    return parts, wires


# ---------------------------------------------------------------- base
def base_parts(mortises, text):
    deck_edges = {"v0": True, "v1": True, "u0": True, "u1": True}
    deck = G.finger_panel(BW, BD, T6, deck_edges, {(a, c): True for a in ("u0", "u1") for c in ("v0", "v1")},
                          finger=BASE_FINGER)
    ox, oy = BW / 2, BD / 2
    cut = [affinity.translate(m, ox, oy) for m in mortises]
    cut += [G.circle(x + ox, WIRE_Y + oy, 0.75, 16) for x, _, _ in BATS]
    deck = deck.difference(unary_union(cut))
    eng = G.text(text, "serif_bold", 9.0, BW / 2, 13.0, "center", tracking=0.8, max_w=BW - 50)
    hb = dict(xc=0.0, yf=-BD / 2, W=BW, D=BD)

    def apron(side, A):
        left, right = NEIGH[side]
        edges = {"u0": RANK[side] < RANK[left], "u1": RANK[side] < RANK[right], "v0": None, "v1": False}
        corners = {}
        for cu, nb in (("u0", left), ("u1", right)):
            corners[(cu, "v0")] = RANK[side] < RANK[nb]
            corners[(cu, "v1")] = False
        g = G.finger_panel(A, BH, T6, edges, corners, finger=BASE_FINGER)
        return g.difference(G.rrect(A - 50, 16, 6.0, 25, -8))

    def bpose(side):
        rot, u, n = SIDES[side]
        x0, x1, y0, y1 = -BW / 2, BW / 2, -BD / 2, BD / 2
        o = {"front": (x0, y0 + T6), "back": (x1, y1 - T6), "right": (x1 - T6, y0), "left": (x0 + T6, y1)}[side]
        return Pose((o[0], o[1], 0.0), rot)

    return [
        Part("base_deck", W6, deck, poses=[Pose((-ox, -oy, BH - T6), (0, 0, 0))],
             note="Mortises for the house, porch, fence; holes for the bat rods"),
        Part("base_apron_front", W6, apron("front", BW), engrave=eng, poses=[bpose("front")],
             note=f"Name engraved on its top face, which faces out at the front: \"{text}\""),
        Part("base_apron_back", W6, apron("back", BW), poses=[bpose("back")],
             note="Bracket-foot cut-out at the bottom"),
        Part("base_apron_sides", W6, apron("right", BD), poses=[bpose("right"), bpose("left")]),
    ]


FULFILMENT_TOUCH = (
    "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut + engrave all parts (walnut 6.4 + 3.2, translucent orange + black acrylic 3); engraving on the "
    "top face only; pack flat in the sheets | Fabricator: Ponoko (one order) | About 5 sheets. No finishing by anyone |\n"
    "| 3 LED tealights, 4 PRE-BENT 1/16 in brass bat wires, 1 oz wood glue, CA gel, a sheet of clear glue dots | "
    "Hardware supplier (catalog; rods bent to the kit drawing by a wire-forming shop) | Ship as one pre-counted bag per kit |\n"
    "| Assembly (about 60-75 min + glue time) | Customer | Printed card / QR video. No bending, painting or staining |\n"
    "| Per-order text: edit INSCRIPTION (or call haunted_house(text=...)), run `python run_kits.py haunted-house`, "
    "proof and send the changed `base_apron_front` SVG | Andrew | Only one part changes; the shared order form can write the "
    "text, run the generator and email the deck SVG + proof to the fabricator |\n"
    "| Pairing the hardware bag with the sheets | Andrew (until the fabricator stocks the bags) | Remove it: the supplier "
    "drop-ships the bag to the customer, or ships bags in bulk to the fabricator |\n"
    "| First article / test cut (finger-joint fit in walnut 6.4, lift-off fit of the house tabs, roof angles, rod "
    "press fit in the deck, thin fence/bat parts) | Andrew (once) | Fold into the batched tolerance-comb test order |\n\n"
    "No stain, paint, oil or solvent work by anyone: every part comes off the laser finished.")


def tidy(g, min_area=0.4):
    """Drop slivers (tiny polygons / holes) that boolean unions leave behind."""
    if g is None or g.is_empty:
        return g
    import shapely
    g = shapely.set_precision(g.buffer(0), 0.001)
    out = [Polygon(q.exterior, [r for r in q.interiors if Polygon(r).area >= min_area])
           for q in G.polys(g) if q.area >= min_area]
    return unary_union(out) if out else None


@product
def haunted_house(text=INSCRIPTION):
    mortises = []
    parts = []
    for name, b in BLOCKS.items():
        parts += block_parts(name, b, mortises)
    parts += porch_parts(mortises)
    parts += fence_parts(mortises)
    parts += chimney_parts()
    parts += tower_parts()
    parts += crest_parts()
    bparts, wires = bat_parts_and_wires()
    parts += bparts
    parts = base_parts(mortises, text) + parts
    for prt in parts:
        prt.shape = G.drop_small_holes(tidy(prt.shape), 3.0)
        prt.engrave = tidy(prt.engrave, 0.05)
    comps = list(wires)
    for name, (x, y) in (("centre", (0.0, 15.0)), ("left", (-88.0, 15.0)), ("right", (83.0, 15.0))):
        comps.append(Component(f"led_tealight_{name}", "cyl", (19.0, 16.0), "cream", [Pose((x, y, Z0))]))
        comps.append(Component(f"led_tealight_flame_{name}", "cyl", (3.2, 9.0), "brass", [Pose((x, y, Z0 + 16))]))
    top = Z0 + max(z + 12 for _, z, _ in BATS)
    roof_top = Z0 + TOWER_TOP
    return Product(
        SLUG, "Haunted House Kit", 149, "decor",
        f"Seasonal Halloween decor kit: a slot-together layered haunted manor on a walnut base, "
        f"{BW:.0f} x {BD:.0f} mm footprint ({BW / 25.4:.1f} x {BD / 25.4:.1f} in), {roof_top:.0f} mm to the spire "
        f"and about {top:.0f} mm to the highest bat ({top / 25.4:.1f} in). Dark walnut walls with engraved "
        f"cobwebs, a central tower with a spire, steep layered fish-scale shingle roofs with black iron-style cresting, "
        f"walnut fretwork gables with tall finials, a porch, a crooked walnut picket fence, translucent orange "
        f"acrylic glowing behind the windows from three LED tealights, four black bats on brass rods, "
        f"and \"{text}\" engraved on the front of the base.",
        parts, components=comps, priority=1, camera="front_3q", stand="table",
        hardware=[
            "3 x warm-white flameless LED tealight, 38 mm dia, CR2032 battery (included), ideally with a 6 h timer",
            "4 x brass bat wire, 1/16 in (1.6 mm) solid brass rod, PRE-BENT to the kit drawing (35 degree bend + "
            "9 mm level tip; wire-forming shop or the hardware supplier bends them) - the customer does not bend",
            "Wood glue, 1 oz (roofs, shingle courses, trims, bargeboards, porch, chimney, step)",
            "Clear CA gel, 3 g tube (black acrylic cresting on the ridges)",
            "1 sheet of clear glue dots (to hold the orange acrylic behind the walls)",
        ],
        assembly=[
            "Peel the protective film off every orange and black acrylic part and the walnut faces. Keep the three "
            "house blocks' parts in separate piles (centre block, tower, left wing, right wing).",
            "Base: push the four walnut aprons into the deck's finger joints (bracket-foot cut-outs at the bottom, "
            "long aprons front and back) and into each other at the corners. The apron with the engraved name goes at the front.",
            "For each house block: stick the orange glow panel to the inside of the front wall with glue dots, so it "
            "covers all the window openings (it sits between the side walls). Stick the small orange patch inside "
            "the outer side wall of each wing the same way.",
            "Join the four walls of each block at their finger-jointed corners (front wall with the windows to the "
            "front). Do not glue the walls to the base: each block must lift off to switch its tealight.",
            "Roofs: glue the two roof panels of each block onto the gable edges (fish-scale edge down at the eave) "
            "so they meet at the ridge and stand flush with the front wall. The wings' short (inner) eave faces the "
            "tower. Glue a scalloped shingle course on each panel, its straight edge flush with the ridge.",
            "Glue the walnut window trims round each pointed and round window, the gingerbread bargeboard with its "
            "finial on each gable (top edge flush with the roof), and the door between the two slit windows of the tower.",
            "Tower: join the four small walnut tower walls at their corners (window wall to the front), stick the "
            "orange patch behind its window and glue the walnut trim round it. Glue the tower astride the centre "
            "roof ridge, near the back, so its V-notched front and back walls sit on the ridge. Push the wall top "
            "tabs into the cap plate. Slide the two spire plates together at their slots (spire_b, the one with "
            "the point, from above) and push their tabs into the cap; glue.",
            "Chimney: slide the two chimney plates together at their slots and glue the V-notch onto the right "
            "wing's ridge, near the back.",
            "Switch on the three LED tealights and stand one in the middle of each block's area on the deck. Lower "
            "each block over its tealight so its wall tabs drop into the deck mortises: tall centre block in the middle, the "
            "taller wing on the left.",
            "Porch: drop the arcade's tabs into the deck in front of the tower door, push the two side arches in "
            "behind it, then press the porch roof onto their top tabs and glue its back edge to the tower. Glue the "
            "step on the deck in front of the porch.",
            "Fence: push the two crooked fence runs into the deck slots either side of the step.",
            "Cresting: stand each black cresting strip on its roof ridge, front end at the gable, and fix it with CA gel "
            "(longest on the left wing, shortest on the centre in front of the tower). Slide the two small spire "
            "plates together and glue the spire on the left wing ridge behind its cresting.",
            "Bats: the brass rods come already bent. Thread each rod's level tip through a black bat's belly hole "
            "(a drop of CA holds it). Push each rod into its hole behind the house, tip pointing forward: large bats "
            "on the left and centre, small bats on the right.",
            "To change batteries or switch the lights, lift a block straight up off the deck by its roof.",
        ],
        sample_text=text,
        personalization="Family / house name and year engraved on the base front, e.g. \"THE MILLER MANOR — EST. 2026\" "
                        "(about 34 characters at 8 mm caps; longer text shrinks to fit)",
        process_notes=(
            "Seasonal decor kit (Halloween): sell from about August to October; it also works as a year-round "
            "gothic piece. "
            "FIX 2026-10-29 (audit 2 #61: 'reads as a cheerful church/cottage: white maple picket fence and white "
            "bargeboards, few shingles, no ironwork'): every maple part (fence, bargeboards, window trims, porch) is "
            "walnut 3.2 now, so the manor reads dark; the engraved roof shingles became real layers (fish-scale eave + "
            "a second scalloped course per roof panel); black acrylic 'iron' cresting on the three ridges, a cross-halved "
            "spire on the left wing and taller gable finials; bats are black acrylic; the brass bat wires arrive "
            "pre-bent (no customer bending); the engraved siding was dropped (it barely read on dark walnut and was "
            "~$30 of engraving); box-joint fingers are bolder (30 mm walls, 40 mm base) to save cut line. "
            "Vendor split: everything goes to Ponoko in one order: solid walnut 3.2/6.4 (Pololu has no walnut), "
            "translucent orange 3 mm and black 3 mm acrylic (2 Ponoko stock colours). Nothing needs Pololu; the "
            "largest part (deck 290 x 190 mm) fits Ponoko's 295 x 508 mm walnut limit. "
            "PRICE: $149 kept (large layered wooden Halloween houses retail about $60-200). At the costing.py rates "
            "(unverified $0.15-0.25/in cut, Ponoko assumed equal) the old build cost ~$392/unit (batch 10, -163%); "
            "the fix brings it to ~$309 (-107%). About 80% of the cost is cut line (12 finger-jointed walls with "
            "muntin windows, deck mortises, pickets, fretwork), so no price the market accepts reaches 50% (that needs "
            "~$620). Andrew to decide: get a real Ponoko quote (the per-inch cut rate is the unknown), or a smaller "
            "2-block version. "
            "Sheets: walnut 6.4 mm x 2 (12 walls, deck, 4 aprons, chimney, step, tower cap), walnut 3.2 mm x ~2 "
            "(6 roof panels + 6 shingle courses, trims, bargeboards, porch, fences, tower, spires, door), orange "
            "acrylic 3 mm x 1, black acrylic 3 mm (cresting + 4 bats, part of a sheet). "
            "Engraving is on the top face only: cobwebs on the wing fronts, "
            "planks on the door, and the name on the front apron (its top face is the outward front face, as in "
            "the concept picture). The tower window glows only faintly in real life: its light comes up through "
            "the ridge gap from the centre block's tealight. "
            "House blocks lift off: their deck mortises have 0.3 mm extra clearance. "
            "Brass rods press into 1.5 mm holes in the walnut deck. "
            "Needs a test cut: walnut 6.4 finger-joint fit, the lift-off fit, the roof angle on the gables, the tower seat on the ridge, the rod "
            "press fit, and the thin fence pickets and bat ears. The 3D preview shows the lit state (orange glow "
            "added as a render material)." + FULFILMENT_TOUCH),
    )
