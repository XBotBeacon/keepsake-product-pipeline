"""Niche kit (2026-12, pickleball players): birch paddle wall rack, 2 paddles + 3 balls, "THE MILLERS' COURT".

Concept: 09_Ideabook/image_queue/out/concept/pickleball-paddle-wall-rack/main.png (+ in-use.png).

Design:
  board      Baltic birch, 696 x 300 mm, in THREE pieces: a 470 mm centre panel and two 113 mm end wings.
             A real paddle is ~190 x 405 mm, so the concept's board (paddles + 3 balls + name between them) is
             ~700 mm wide, wider than Pololu's 508 mm sheet. The two seams run down the paddle centre lines,
             so the hanging paddles hide them; two dovetail keys per seam align and glue them. Each piece has
             its own keyhole (4 in a level row, also hidden behind the paddle heads).
  nameplate  walnut 3 mm (Ponoko) plaque with notched corners, text engraved, glued on the board.
  holders    per paddle: a birch shelf (U-notch for the handle, tabbed into the board) and a birch front lip
             (two "blocks" either side of the handle). The paddle head drops into the 28 mm gap between board
             and lip and rests on the shelf by its shoulders; the handle hangs through the notch.
  rings      3 x clear acrylic 6 mm ring shelves, 61 mm hole: a 74 mm ball sits in each.
Paddles and balls are the customer's own: Components only, never in the BOM.

World: board front face y = 0 (parts in front at -Y), board bottom z = 0, x centred, mm.
Rebuild: python run_kits.py pickleball-paddle-wall-rack, then blender_build.py on the slug, then this module in
Blender (real paddle + perforated-ball meshes in place of the box/cyl stand-ins, re-render, re-export GLB):
  blender -b --factory-startup --python kit_pickleball_paddle_wall_rack.py -- --samples 64
"""
import math
import os
import sys

SLUG = "pickleball-paddle-wall-rack"

# ---- customer's paddle (typical 7.5 x 16 in) and ball (74 mm outdoor ball), shared with the Blender step
PAD_W, PAD_HEAD, PAD_HANDLE, PAD_T = 190.0, 265.0, 140.0, 16.0
GRIP_W, GRIP_T = 32.0, 26.0
BALL_R = 37.0


# ------------------------------------------------------------------ Blender post-step
def _blender_post():
    import bmesh
    import bpy
    from mathutils import Vector
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import blender_build as BB   # parses --samples / --res after "--"
    MM = BB.MM
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]

    face_m = BB.wood("paddle_walnut", (0.14, 0.075, 0.04), (0.05, 0.025, 0.012), scale=1.6, rough=0.45)
    guard_m = BB.plain("paddle_edge_guard", (0.62, 0.45, 0.28), rough=0.5)
    grip_m = BB.plain("paddle_grip_black", (0.018, 0.018, 0.02), rough=0.75)
    ball_m = BB.plain("pickleball_yellow", (0.50, 0.68, 0.0), rough=0.5, coat=0.15)

    def outline(cx, z0):
        """Paddle head + throat outline in the x-z plane (CCW), bottom of the head at z0."""
        pts = []
        w, h = PAD_W / 2, PAD_HEAD
        rt, rb = 62.0, 22.0                      # top / bottom corner radii
        def arc(ax, az, r, a0, a1, n=14):
            for i in range(n + 1):
                a = math.radians(a0 + (a1 - a0) * i / n)
                pts.append((ax + r * math.cos(a), az + r * math.sin(a)))
        # bottom edge from the throat to the right, corners CCW
        pts.append((cx + GRIP_W / 2 + 2, z0 - 22))
        arc(cx + w - rb, z0 + rb, rb, -90, 0)
        arc(cx + w - rt, z0 + h - rt, rt, 0, 90)
        arc(cx - w + rt, z0 + h - rt, rt, 90, 180)
        arc(cx - w + rb, z0 + rb, rb, 180, 270)
        pts.append((cx - GRIP_W / 2 - 2, z0 - 22))
        return pts

    from mathutils import Matrix
    R = Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))   # local x->z, y->x, z->y

    def prism(name, pts, y0, y1, mat):
        # built in a local frame where the wood shader's grain runs along the paddle (world z)
        bm = bmesh.new()
        lo = [bm.verts.new((z * MM, x * MM, y0 * MM)) for x, z in pts]
        hi = [bm.verts.new((z * MM, x * MM, y1 * MM)) for x, z in pts]
        bm.faces.new(lo[::-1] if y1 > y0 else lo)
        bm.faces.new(hi if y1 > y0 else hi[::-1])
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.append(mat)
        o.matrix_world = R
        return o

    def inset(pts, d):
        cx = sum(p[0] for p in pts) / len(pts)
        cz = sum(p[1] for p in pts) / len(pts)
        out_ = []
        for x, z in pts:
            vx, vz = x - cx, z - cz
            L = math.hypot(vx, vz) or 1
            out_.append((x - vx / L * d, z - vz / L * d))
        return out_

    def finish(o):
        mw = o.matrix_world.copy()
        o.parent = root
        o.matrix_world = root.matrix_world @ mw
        o["component"] = True
        objs.append(o)

    # stand-ins -> world positions (root may be shifted to rest on the floor)
    heads = [o for o in objs if o.name.startswith("paddle_standin")]
    balls = [o for o in objs if o.name.startswith("ball_standin")]
    inv = root.matrix_world.inverted()
    n_p = n_b = 0
    for o in heads:
        bb = [inv @ (o.matrix_world @ Vector(v)) for v in o.bound_box]
        x0 = min(v.x for v in bb) / MM
        x1 = max(v.x for v in bb) / MM
        y0 = min(v.y for v in bb) / MM
        y1 = max(v.y for v in bb) / MM
        z0 = min(v.z for v in bb) / MM
        cx, yc = (x0 + x1) / 2, (y0 + y1) / 2
        objs.remove(o)
        bpy.data.objects.remove(o)
        pts = outline(cx, z0)
        finish(prism("paddle_edge_guard", pts, yc - PAD_T / 2 - 0.6, yc + PAD_T / 2 + 0.6, guard_m))
        core = inset(pts, 6.0)
        finish(prism("paddle_face", core, yc - PAD_T / 2 - 1.0, yc + PAD_T / 2 + 1.0, face_m))
        # grip: rounded-rect section, from the throat down, with a flared butt cap
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=1.0, depth=PAD_HANDLE * MM,
                                            location=(cx * MM, yc * MM, (z0 - PAD_HANDLE / 2 + 4) * MM))
        g = bpy.context.active_object
        g.name = "paddle_grip"
        g.scale = (GRIP_W / 2 * MM, GRIP_T / 2 * MM, 1.0)
        bpy.ops.object.transform_apply(scale=True)
        g.data.materials.append(grip_m)
        bv = g.modifiers.new("bevel", "BEVEL")
        bv.width = 3 * MM
        bv.segments = 3
        bpy.ops.object.modifier_apply(modifier="bevel")
        for f in g.data.polygons:
            f.use_smooth = True
        # grip-tape spiral ridges as shallow tori stack
        for k in range(9):
            zz = z0 - 14 - k * 13
            bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.06, major_segments=40,
                                             minor_segments=6, location=(cx * MM, yc * MM, zz * MM),
                                             rotation=(math.radians(6), 0, 0))
            t = bpy.context.active_object
            t.scale = ((GRIP_W / 2 + 0.3) * MM, (GRIP_T / 2 + 0.3) * MM, (GRIP_W / 2) * MM)
            bpy.ops.object.transform_apply(scale=True)
            t.data.materials.append(grip_m)
            t.name = "paddle_grip_wrap"
            finish(t)
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=1.0, depth=8 * MM,
                                            location=(cx * MM, yc * MM, (z0 - PAD_HANDLE + 4 - 4) * MM))
        cap = bpy.context.active_object
        cap.name = "paddle_butt"
        cap.scale = ((GRIP_W / 2 + 2.5) * MM, (GRIP_T / 2 + 2.5) * MM, 1.0)
        bpy.ops.object.transform_apply(scale=True)
        cap.data.materials.append(grip_m)
        for f in cap.data.polygons:
            f.use_smooth = True
        finish(g)
        finish(cap)
        n_p += 1

    # perforated balls: hollow shell + 40 holes (Fibonacci layout)
    for o in balls:
        c = inv @ o.matrix_world.translation.copy()
        bb = [inv @ (o.matrix_world @ Vector(v)) for v in o.bound_box]
        c = Vector(((min(v.x for v in bb) + max(v.x for v in bb)) / 2,
                    (min(v.y for v in bb) + max(v.y for v in bb)) / 2,
                    (min(v.z for v in bb) + max(v.z for v in bb)) / 2))
        objs.remove(o)
        bpy.data.objects.remove(o)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=BALL_R * MM, location=c)
        s = bpy.context.active_object
        s.name = "pickleball"
        s.data.materials.append(ball_m)
        sol = s.modifiers.new("shell", "SOLIDIFY")
        sol.thickness = 2.2 * MM
        sol.offset = -1
        bpy.ops.object.modifier_apply(modifier="shell")
        bm = bmesh.new()
        N = 40
        for i in range(N):
            zf = 1 - 2 * (i + 0.5) / N
            r = math.sqrt(1 - zf * zf)
            a = i * math.pi * (3 - math.sqrt(5))
            d = Vector((r * math.cos(a), r * math.sin(a), zf))
            res = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=5.2 * MM, radius2=5.2 * MM,
                                        depth=12 * MM)
            q = d.to_track_quat("Z", "Y")
            bmesh.ops.rotate(bm, verts=res["verts"], cent=Vector(), matrix=q.to_matrix())
            bmesh.ops.translate(bm, verts=res["verts"], vec=d * (BALL_R - 1.0) * MM + c)
        me = bpy.data.meshes.new("holes")
        bm.to_mesh(me)
        bm.free()
        cut = bpy.data.objects.new("holes", me)
        bpy.context.scene.collection.objects.link(cut)
        b = s.modifiers.new("holes", "BOOLEAN")
        b.operation = "DIFFERENCE"
        b.object = cut
        b.solver = "EXACT"
        bpy.context.view_layer.objects.active = s
        bpy.ops.object.modifier_apply(modifier="holes")
        bpy.data.objects.remove(cut)
        for f in s.data.polygons:
            f.use_smooth = True
        finish(s)
        n_b += 1

    bpy.context.scene.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"POST {SLUG}: {n_p} paddles, {n_b} balls, GLB "
          f"{os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_post()
        raise SystemExit(0)

from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

LINE1, LINE2 = "THE MILLERS' COURT", "EST. 2024"
FONT = "clean_bold"                         # Outfit SemiBold (OFL)

MAT_B = os.environ.get("PB_MAT_B", "birch_3")
MAT_H = os.environ.get("PB_MAT_H", "birch_3")
MAT_R = os.environ.get("PB_MAT_R", "acrylic_clear_3")
MAT_N = "walnut_3"
tB, tH, tR = T(MAT_B), T(MAT_H), T(MAT_R)
SC = SLOT_CLEARANCE

H = 300.0                                  # board height (Pololu sheet short side 305)
CX = 235.0                                 # paddle centre lines = seams; centre panel 470 wide
MARGIN = 15.0
W = 2 * (CX + PAD_W / 2 + MARGIN)          # 696
PAD_TOP = H - 8.0                          # top of the paddle head
SHOULDER = PAD_TOP - PAD_HEAD              # bottom of the head, rests on the shelf top
# holder
GAP = 28.0                                 # board face -> lip back: paddle + handle thickness room
BAR = 8.0                                  # shelf front bar in front of the handle notch
SH_W, NOTCH_W = 110.0, 38.0
ZS = SHOULDER - tH                         # shelf bottom
LIP_BELOW, LIP_ABOVE, LIP_NOTCH = 8.0, 38.0, 42.0
ARM_X = (NOTCH_W / 2 + SH_W / 2) / 2       # arm centre offset from the paddle centre line
TAB = 20.0
# ball rings
RING_PITCH, HOLE_R, RING_R = 88.0, 30.5, 39.0
RING_Y = BALL_R + 4.0                      # hole centre in front of the board
ZR = 82.0                                  # ring bottom
RTAB_X, RTAB = (0.0,), 34.0           # one wide tab per ring
# nameplate
NP_W, NP_H, NP_Z, NP_NOTCH = 250.0, 92.0, 184.0, 13.0
CAP1, CAP2 = 14.0, 10.0
# seam keys + keyholes
KEY_Z = (165.0,)                           # one dovetail key per seam
KEYHOLE_Z, KEYHOLE_DX = 205.0, 50.0
HW_COST = 5.40   # ESTIMATE: 4 screws + anchors $0.60, wood glue $0.30, CA glue tube $0.50, 28 x 13 x 3 in flat box $4.00


def dovetail(x_seam, z, sign, grow=0.0):
    """Key on a wing reaching into the centre panel. sign=+1: right seam (key points to -x)."""
    d, n, w = 10.0, 12.0, 18.0
    xs = x_seam
    xi = x_seam - sign * d
    pts = [(xs + sign * 0.5, z - n / 2), (xi, z - w / 2), (xi, z + w / 2), (xs + sign * 0.5, z + n / 2)]
    p = Polygon(pts)
    return p.buffer(grow, join_style="mitre") if grow else p


def board_slots(side_x):
    """Shelf and ring slots that fall on a board piece; filtered by the caller."""
    cuts = []
    for s in (-1, 1):
        cx = s * CX
        for ax in (-ARM_X, ARM_X):
            cuts.append(G.rect(TAB + SC, tH + SC, cx + ax - (TAB + SC) / 2, ZS - SC / 2))
        for kx in (-KEYHOLE_DX, KEYHOLE_DX):
            x = cx + kx
            cuts.append(G.circle(x, KEYHOLE_Z, 2.4, 24))
    for i in (-1, 0, 1):
        bx = i * RING_PITCH
        for tx in RTAB_X:
            cuts.append(G.rect(RTAB + SC, tR + SC, bx + tx - (RTAB + SC) / 2, ZR - SC / 2))
    return unary_union(cuts)


def board_pieces():
    full = G.rrect(W, H, 14.0, -W / 2, 0.0)
    keys_r = unary_union([dovetail(CX, z, 1) for z in KEY_Z])
    keys_l = unary_union([dovetail(-CX, z, -1) for z in KEY_Z])
    sock = unary_union([dovetail(CX, z, 1, SC / 2) for z in KEY_Z] + [dovetail(-CX, z, -1, SC / 2) for z in KEY_Z])
    cuts = board_slots(0)
    centre = full.intersection(G.rect(2 * CX, H, -CX, 0)).difference(sock).difference(cuts)
    right = full.intersection(G.rect(W, H, CX, 0)).union(keys_r).difference(cuts)
    left = full.intersection(G.rect(W, H, -CX - W, 0)).union(keys_l).difference(cuts)
    return centre, left, right


def shelf_shape():
    """Holder shelf, flat. Local x centred on the paddle line; y = 0 board face, -GAP-BAR front edge."""
    body = G.rect(SH_W, GAP + BAR, -SH_W / 2, -(GAP + BAR))
    body = body.difference(G.rect(NOTCH_W, GAP + 0.01, -NOTCH_W / 2, -GAP))
    tabs = [G.rect(TAB, tB, ax - TAB / 2, -0.01) for ax in (-ARM_X, ARM_X)]
    front = [G.rect(TAB, tH, ax - TAB / 2, -(GAP + BAR) - tH + 0.01) for ax in (-ARM_X, ARM_X)]
    sh = unary_union([body] + tabs + front)
    # round the outer front corners a little
    return sh


def lip_shape():
    """Front lip, upright: local x 0..SH_W, local y 0 = LIP_BELOW under the shelf bottom."""
    hgt = LIP_BELOW + tH + LIP_ABOVE
    body = G.rrect(SH_W, hgt, 3.0)
    notch = G.rect(LIP_NOTCH, LIP_ABOVE + 1, SH_W / 2 - LIP_NOTCH / 2, LIP_BELOW + tH)
    slots = [G.rect(TAB + SC, tH + SC, SH_W / 2 + ax - (TAB + SC) / 2, LIP_BELOW - SC / 2) for ax in (-ARM_X, ARM_X)]
    return body.difference(unary_union([notch] + slots))


def ring_shape():
    """Ball ring shelf, flat: hole centre at (0, -RING_Y); tabs into the board at y 0..tB."""
    body = unary_union([G.circle(0, -RING_Y, RING_R, 96), G.rect(2 * RING_R, RING_Y, -RING_R, -RING_Y)])
    tabs = [G.rect(RTAB, tB, tx - RTAB / 2, -0.01) for tx in RTAB_X]
    return unary_union([body] + tabs).difference(G.circle(0, -RING_Y, HOLE_R, 96))


def nameplate_shape():
    """Plaque with concave (notched) corners, lower-left at the origin."""
    r = NP_NOTCH
    p = G.rect(NP_W, NP_H)
    corners = [G.circle(x, y, r, 40) for x in (0, NP_W) for y in (0, NP_H)]
    return p.difference(unary_union(corners))


def nameplate_engrave(l1, l2):
    t1 = G.text(l1, FONT, CAP1, NP_W / 2, NP_H * 0.53, "center", 0.6, max_w=NP_W - 2 * NP_NOTCH - 16)
    t2 = G.text(l2, FONT, CAP2, NP_W / 2, NP_H * 0.53 - CAP2 - 15.0, "center", 0.8, max_w=NP_W - 60)
    border = G.border_line(NP_W, NP_H, 6.0, 2.0)
    border = border.difference(unary_union([G.circle(x, y, NP_NOTCH + 8.0, 40)
                                            for x in (0, NP_W) for y in (0, NP_H)]))
    return unary_union([t1, t2]).buffer(0.3)                # a touch bolder, like the concept


NOTES = """Niche-list kit (2026-12, pickleball players, NICHE_MARKET_LIST #38). Price $149 is a guess (top of the market: the niche list says $25-60 for small racks; a 27 in personalised
rack with a walnut plate sits nearer $100-150).

Cost (costing.py estimate, batch of 10, EXTRAS = (5.40, "4 screws + anchors, wood glue, CA glue, 28x13x3 in box")):
fab $64.37 + extras $5.40 + card fee = $74.39 per kit, 50.1% margin at $149. To get there: every part 3 mm (birch_6 /
acrylic 6 mm cost ~$40 more), screw holes instead of keyholes, one dovetail key per seam, one tab per ring, no
nameplate border. Common-line cutting of the seams would make the real cut a little cheaper than the estimate.

Size: 690 x 300 mm board (27.2 x 11.8 in), 89 mm deep at the ball rings; with paddles hung, 690 x ~415 mm tall (the
handles hang ~115 mm below the board, as in the concept). The task asked for ~450 x 200 mm, but two real paddles
(~190 x 405 mm each) plus three 74 mm balls between them need ~700 mm of width: at 450 mm the paddles alone fill
the board. Pololu's sheet is 508 mm, so the board is three pieces whose seams run down the paddle centre lines
(hidden by the paddles; two glued dovetail keys per seam align them). Each piece has its own keyhole, so the
joint carries no load once it is on the wall.

Vendor split: Pololu (Las Vegas) cuts the birch board pieces, shelves and lips (Baltic birch 6 mm) and the three
clear-acrylic 6 mm ring shelves in one order. Ponoko cuts and engraves the walnut 3.2 mm nameplate (Pololu has no
walnut; the dark plate is the concept's focal point). No paint, stain or solvent-welding.

Customer's own (NOT included, not in the BOM): 2 pickleball paddles (fits paddles up to ~205 mm wide, head up to
24 mm thick, handle up to 36 x 28 mm) and 3 standard 74 mm balls.
"""

FULFIL = """
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut 3 board pieces, 2 shelves, 2 lips (birch 6 mm) and 3 ring shelves (clear acrylic 6 mm); pack flat | Fabricator (Pololu) | Comes off the laser finished; acrylic film left on |
| Cut + engrave the walnut nameplate; ship to Pololu (or direct to the customer in a mailer) | Fabricator (Ponoko) | One small part |
| Screws, anchors, wood glue, CA glue | Hardware supplier, drop-shipped to Pololu | All catalogue items |
| Per-order LINE1 / LINE2 into the SVG | Andrew | A web order form that re-runs `python run_kits.py pickleball-paddle-wall-rack` removes it |
| Glue the wings to the centre panel, glue the nameplate, tab in shelves, lips and rings, hang | Customer (20 min + 1 h glue drying) | |
| First article | Andrew (once) | Test-hang two paddles; check a wide paddle drops into the 28 mm gap |
"""


@product
def pickleball_paddle_wall_rack(line1=LINE1, line2=LINE2):
    centre, left, right = board_pieces()
    bp = upright(0.0, tB, 0.0)                         # board shapes are drawn in world x / z
    parts = [
        Part("board_centre", MAT_B, centre, poses=[bp],
             note="Birch 6 mm centre panel 470 x 300: shelf, ring and keyhole slots; dovetail sockets each side."),
        Part("board_wing", MAT_B, right, poses=[bp],
             note="Birch 6 mm right end wing; 2 dovetail keys glue into the centre panel."),
        Part("board_wing_left", MAT_B, left, poses=[bp],
             note="Birch 6 mm left end wing (mirror of the right one)."),
    ]
    npx = -NP_W / 2
    parts.append(Part("nameplate", MAT_N, nameplate_shape(), engrave=nameplate_engrave(line1, line2),
                      poses=[upright(npx, 0.0, NP_Z)],
                      note="Walnut 3.2 mm (Ponoko), text engraved; glued centred on the board."))
    parts.append(Part("holder_shelf", MAT_H, shelf_shape(),
                      poses=[Pose((s * CX, 0.0, ZS)) for s in (-1, 1)],
                      note="Birch 6 mm shelf; handle notch at the back; tabs into the board and the lip. 2 per kit."))
    parts.append(Part("holder_lip", MAT_H, lip_shape(),
                      poses=[upright(s * CX - SH_W / 2, -(GAP + BAR), ZS - LIP_BELOW) for s in (-1, 1)],
                      note="Birch 6 mm front lip (two blocks either side of the handle). 2 per kit."))
    parts.append(Part("ball_ring", MAT_R, ring_shape(),
                      poses=[Pose((i * RING_PITCH, 0.0, ZR)) for i in (-1, 0, 1)],
                      note="Clear cast acrylic 6 mm ring shelf, 61 mm hole holds a 74 mm ball. 3 per kit."))

    lift = (BALL_R ** 2 - HOLE_R ** 2) ** 0.5
    yc = -GAP / 2
    comps = [
        # stand-ins, replaced by real paddle / perforated-ball meshes in the Blender post-step
        Component("paddle_standin", "box", (PAD_W, PAD_T, PAD_HEAD), "walnut",
                  [Pose((s * CX - PAD_W / 2, yc - PAD_T / 2, SHOULDER)) for s in (-1, 1)],
                  note="customer's own paddle - not included"),
        Component("ball_standin", "cyl", (BALL_R, 2 * BALL_R), "paper",
                  [Pose((i * RING_PITCH, -RING_Y, ZR + tR + lift - BALL_R)) for i in (-1, 0, 1)],
                  note="customer's own ball - not included"),
        Component("screw", "cyl", (4.0, 2.0), "black_metal",
                  [Pose((s * CX + k * KEYHOLE_DX, -1.0, KEYHOLE_Z - 9.0), (90, 0, 0))
                   for s in (-1, 1) for k in (-1, 1)]),
    ]
    summary = (f"Pickleball paddle wall rack, {W:.0f} x {H:.0f} mm board (27.2 x 11.8 in), {RING_Y + RING_R + tB:.0f} "
               f"mm deep: Baltic birch board with a walnut nameplate engraved \"{line1}\" / \"{line2}\", two "
               f"slotted birch holders for the customer's own paddles and three clear acrylic rings for three balls. "
               f"Laser-cut flat-pack; paddles and balls not included.")
    prod = Product(
        SLUG, "Pickleball Paddle Wall Rack", 149, "gift", summary, parts, components=comps,
        camera="front_3q", stand="wall", priority=1,
        hardware=["4 x #8 x 1-1/4 in pan-head screws + 4 wall anchors", "1 x wood-glue sachet (5 ml)",
                  "1 x CA (super) glue tube 3 g"],
        assembly=[
            "Lay the three board pieces face down on a flat table. Put a little wood glue on the four dovetail keys "
            "of the two end wings and press them into the sockets of the centre panel so the edges are flush. "
            "Let it dry 1 hour.",
            "Turn the board face up. Glue the walnut nameplate on, centred left-right, its bottom edge 180 mm above "
            "the board's bottom edge (the top of the middle ring slot is a handy guide: 98 mm below the plate).",
            "Paddle holders: push the two tabs of a shelf into a lip's two slots (notch side toward the back), then "
            "push the shelf's back tabs into the pair of slots near the bottom of the board, under a seam. A drop "
            "of wood glue in each slot. Do the other holder the same way.",
            "Ball rings: peel the film, push each acrylic ring's two tabs into a pair of slots in the middle, a "
            "drop of CA glue on each tab from the back. Let everything dry 1 hour.",
            "Hang it: mark the four keyholes (a level row 205 mm above the bottom), drive the screws (anchors in "
            "drywall) leaving 4 mm proud, hook the board on and slide it down.",
            "Drop each paddle into the gap behind a lip, handle through the notch; it rests on the shelf by its "
            "shoulders. Sit a ball in each ring.",
        ],
        sample_text=f"{line1} / {line2}",
        personalization="LINE1 (team / family / court name, up to ~20 characters) and LINE2 (e.g. EST. year, up to "
                        "~12 characters).",
        process_notes=NOTES + FULFIL,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = 2 * CX
    return prod
