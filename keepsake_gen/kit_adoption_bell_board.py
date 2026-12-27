"""Niche kit (animal shelters / rescues, build by 2027-03; MODEL_QUEUE row 89; build_priority_70 rank 8): adoption
bell board "RING THE BELL / I'M GOING HOME / HAPPY TAILS".

Concept: 09_Ideabook/image_queue/out/concept/adoption-bell-board/main.png - a walnut board with rounded corners hung
by the shelter exit: "RING THE BELL" engraved across the top, a raised gold mirror acrylic heart outline with a gold
paw print inside it on the left, a thick birch bracket standing out from the board on the right with a brass hand
bell hanging from a ring through its tip, "I'M GOING HOME" engraved under them and the shelter's name between two
engraved rules at the bottom. Spec 300 x 220 mm.

Duplicate check (top level of 05_3D_Models listed, not searched): no bell or adoption-bell kit. gotcha-day-paw is
the same adoption theme (a 6.4 mm walnut paw-shaped tabletop plaque for one pet's gotcha day) - a different product
for a different buyer (pet owner vs shelter). pet-paw-ornament is a paw ornament. No overlap in parts.

Parts (5 laser part files, 3 materials, ONE Ponoko order, vendors {"*": "Ponoko"}):
  board      walnut 3.2, 300 x 220 R14: 3 text lines + 2 rules engraved (shelter name per order), 9 hidden locator
             dots under the gold pieces, 2 hook slots + 2 screw holes behind the bracket.
  heart      gold mirror acrylic 3: heart outline ring + paw (pad + 4 toes) - 6 pieces in one file (standard part).
  backplate  Baltic birch 6, 42 x 96 R8: 2 hook slots + 2 screw holes (standard part).
  arm        Baltic birch 6, bracket knee 121 x 66 (112 mm reach), 2 hooked tabs, 5 mm ring hole (standard part).
Bought: brass hand bell 57 mm with clapper, 25 mm brass split ring, 2 brass round-head wood screws #8 x 1-1/2 in +
2 threaded self-drilling drywall anchors, 1 pair removable hanging strips, wood-glue sachet, placement card.

Bracket joint: the arm's two tabs pass through the 6 mm backplate, and each ends in a downward hook (2.8 mm thick)
that sits in a taller slot in the walnut board behind the backplate. The customer pushes the arm in 8 mm high and
drops it: the hooks lock behind the backplate, which is screwed through the walnut into the wall (the wall is the
cleat behind). Necks and hooks are glued. A bell pull loads the backplate screws directly, never the walnut alone.

Lettering: Outfit SemiBold capitals set glyph by glyph by award_plaque_common (per-glyph emboldening to >= 2 mm
strokes, 1.7 mm letter gaps); every line is measured on each build with min_stroke and
kit_drive_safe_keychain.min_gap. The apostrophe in I'M is the font's curly right quote (U+2019), emboldened like
every glyph.

World: wall plane y = 0, board back on the wall, front toward -Y, board bottom at z = 0, x = 0 on the board centre.

    python run_kits.py adoption-bell-board
    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python blender_build.py -- --no-render adoption-bell-board
    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python kit_adoption_bell_board.py -- --samples 64 adoption-bell-board
    python kit_adoption_bell_board.py --cost
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "adoption-bell-board"


# ================================================================== Blender side (bell mesh + photo-matched render)
def _blender_main():
    import bpy
    import bmesh
    from mathutils import Vector
    import blender_build as BB
    import json
    for slug in BB.slugs:
        out = os.path.join(BB.MODELS, slug)
        bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
        BB.setup_render()
        sc = bpy.context.scene
        if "--samples" in sys.argv:
            sc.cycles.samples = int(sys.argv[sys.argv.index("--samples") + 1])
        root = bpy.data.objects[slug]
        MM = 0.001
        wal = BB.wood("abb_walnut", (0.150, 0.075, 0.040), (0.062, 0.028, 0.013), scale=2.0, rough=0.45, coat=0.12)
        bir = BB.wood("abb_birch", (0.86, 0.72, 0.50), (0.76, 0.60, 0.40), scale=1.2, rough=0.6)
        brass = BB.plain("abb_brass", (0.72, 0.50, 0.18), rough=0.22, metal=1.0)
        for o in root.children_recursive:
            if o.type != "MESH":
                continue
            for s in o.material_slots:
                m = s.material
                if not m:
                    continue
                base = m.name.split(".")[0]
                if base == "walnut":
                    s.material = wal
                elif base == "birch":
                    s.material = bir
                elif base == "brass":
                    s.material = brass
        # ---- the bell: lathe profile (mm, r / z from the mouth), replaces the placeholder cylinder
        geo = json.load(open(os.path.join(out, f"{slug}.geometry.json"), encoding="utf-8"))
        ph = next(c for c in geo["components"] if c["name"] == "bell_body")
        bx, by, bz = ph["poses"][0]["loc"]               # mouth centre (mm, before the floor shift)
        for o in list(root.children_recursive):
            if o.name.split(".")[0] in ("bell_body", "bell_clapper"):
                bpy.data.objects.remove(o)
        prof = [(29.0, 0.0), (29.5, 1.2), (28.6, 3.0), (26.0, 4.2), (24.0, 7.0), (21.5, 13.0), (19.6, 22.0),
                (18.4, 32.0), (17.8, 41.0), (17.0, 48.0), (14.5, 54.0), (10.0, 58.5), (4.0, 60.5), (0.0, 60.8)]
        inner = [(0.0, 57.0), (12.0, 54.5), (15.0, 47.0), (15.8, 40.0), (16.4, 31.0), (17.8, 21.0), (20.0, 12.0),
                 (22.5, 5.5), (25.5, 2.0), (27.6, 0.8)]
        ring_pts = prof + inner
        segs = 64
        bm = bmesh.new()
        rings = []
        for (r, z) in ring_pts:
            if r < 1e-6:
                rings.append([bm.verts.new((0, 0, z * MM))])
            else:
                rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / segs) * MM,
                                            r * math.sin(2 * math.pi * k / segs) * MM, z * MM)) for k in range(segs)])
        n = len(rings)
        for i in range(n):
            a, b = rings[i], rings[(i + 1) % n]
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1 or len(b) == 1:
                c, ring = (a[0], b) if len(a) == 1 else (b[0], a)
                for k in range(segs):
                    bm.faces.new((c, ring[k], ring[(k + 1) % segs]) if len(a) == 1 else
                                 (ring[k], ring[(k + 1) % segs], c))
                continue
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("bell_body")
        bm.to_mesh(me)
        bm.free()
        bell = bpy.data.objects.new("bell_body", me)
        sc.collection.objects.link(bell)
        bell.data.materials.append(brass)
        for f in bell.data.polygons:
            f.use_smooth = True
        bell.parent = root
        bell.location = Vector((bx * MM, by * MM, bz * MM))
        bell["component"] = True
        bpy.ops.mesh.primitive_uv_sphere_add(radius=5.5 * MM, location=(bx * MM, by * MM, (bz - 4.0) * MM),
                                             segments=24, ring_count=12)
        cl = bpy.context.active_object
        cl.name = "bell_clapper"
        cl.data.materials.append(brass)
        for f in cl.data.polygons:
            f.use_smooth = True
        cl.parent = root
        cl["component"] = True
        bpy.context.view_layer.update()
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        for nm in ("_backdrop", "_table", "_wall", "_window"):
            ob = bpy.data.objects.get(nm)
            if ob is not None:
                bpy.data.objects.remove(ob)

        def slab(name, size, loc, mat):
            bm2 = bmesh.new()
            bmesh.ops.create_cube(bm2, size=1.0)
            bmesh.ops.scale(bm2, vec=Vector(size), verts=bm2.verts)
            me2 = bpy.data.meshes.new(name)
            bm2.to_mesh(me2)
            bm2.free()
            o2 = bpy.data.objects.new(name, me2)
            sc.collection.objects.link(o2)
            o2.location = Vector(loc)
            o2.data.materials.append(mat)
            return o2
        wall = BB.plain("abb_wall", (0.80, 0.77, 0.71), rough=0.95)
        slab("_wall", (2.6, 0.02, 1.8), (0.0, 0.010 + 0.0002, lo.z + 0.5), wall)
        L = bpy.data.lights.new("_window", "AREA")
        L.energy = 30.0
        L.size = 1.2
        L.color = (1.0, 0.95, 0.86)
        wo = bpy.data.objects.new("_window", L)
        sc.collection.objects.link(wo)
        wo.location = (lo.x - 0.9, lo.y - 0.7, hi.z + 0.5)
        wo.rotation_euler = (Vector(((lo.x + hi.x) / 2, 0, (lo.z + hi.z) / 2)) - wo.location).to_track_quat(
            "-Z", "Y").to_euler()
        cam = sc.camera
        tgt = Vector(((lo.x + hi.x) / 2 + 0.01, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2))
        az, el = math.radians(-30), math.radians(8)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 60
        span = (hi.x - lo.x) * 1.30
        dist = span * 0.5 / (cam.data.sensor_width / 2 / cam.data.lens)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x, sc.render.resolution_y = 1536, 1024
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:          # GPU memory: retry on the CPU
            print("GPU render failed, CPU fallback:", e, flush=True)
            sc.cycles.device = "CPU"
            bpy.ops.render.render(write_still=True)
        bf = os.path.join(out, f"{slug}.blend")
        try:                                  # OneDrive can lock the .blend1 version backup
            bpy.ops.wm.save_as_mainfile(filepath=bf, compress=True)
        except RuntimeError as e:
            print("blend save warning:", e, flush=True)
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
        print(f"POST {slug}: GLB {os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


try:
    import bpy  # noqa: F401
    _IN_BLENDER = True
except ImportError:
    _IN_BLENDER = False

if _IN_BLENDER and __name__ == "__main__":
    _blender_main()
    raise SystemExit(0)

# ================================================================== generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as A  # noqa: E402  (glyph engine + measuring; registers no product, not modified)
import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# ------------------------------------------------------------------ text
LINE1, LINE2, NAME = "RING THE BELL", "I’M GOING HOME", "HAPPY TAILS"
LINE1_CHOICES = ("RING THE BELL", "RING ME", "RING FOR ME")
LINE2_CHOICES = ("I’M GOING HOME", "WE’RE GOING HOME", "GOING HOME!", "I GOT ADOPTED!", "I FOUND MY FAMILY")
LONG_NAME = "COUNTY ANIMAL RESCUE LEAGUE"
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,'’&-#/!"

# ------------------------------------------------------------------ materials
MB, MG, MS = "walnut_3", "acrylic_gold_3", "birch_6"
TB, TG, TS = (model.MATERIALS[m]["t"] for m in (MB, MG, MS))

# ------------------------------------------------------------------ board (board coords: x 0..300, y 0..220)
BW, BH, BR = 300.0, 220.0, 14.0
CX = BW / 2
EDGE = 8.0                      # engraving stays this far inside the board edge
CLEAR = 4.0                     # text to the heart / backplate
# lines: (key, caps tried in order (first in "wide" then condensed), baseline at the first cap, max width)
L1 = ("line1", (16.5, 16.0, 15.0, 14.0), 185.0, 165.0)
L2 = ("line2", (15.5, 15.0, 14.0, 13.0, 12.0), 60.0, 172.0)
MAX_STEP = 2
L3 = ("name", (11.0, 10.5, 10.0), 26.0, 222.0)
RULE_T, RULE_GAP, RULE_MAX, RULE_MIN = 2.5, 7.0, 45.0, 30.0
# heart (gold): overall width, ring width, centre
HEART_W, RING_W, HEART_C = 96.0, 5.5, (92.0, 131.0)
PAW_W = 56.0                   # paw print width inside the ring
DOT_D = 2.1                    # hidden locator dots (engraved under the gold pieces)
# bracket
BP_W, BP_H, BP_R = 42.0, 96.0, 8.0
BP_X0, BP_Y0 = 181.0, 84.0     # backplate lower-left on the board
ARM_X = BP_X0 + BP_W / 2       # arm centre line on the board
ROOT_Y = 101.0                 # arm root bottom (board y)
ROOT_H, REACH, TIP_D, BRACE_X, FOOT = 66.0, 112.0, 24.0, 72.0, 8.0
NECK_H, HOOK_T, DROP = 12.0, 2.8, 8.0
NECKS = (8.0, 45.0)            # neck bottoms (arm local y)
RING_HOLE_D = 5.0
SCREW_D = 4.5
SCREWS = (BP_Y0 + 7.5, BP_Y0 + BP_H - 7.5)      # screw hole centres (board y), on the arm centre line
CLR = SLOT_CLEARANCE

# ------------------------------------------------------------------ price / extras / floor
PRICE = 109
PONOKO_MIN = 50.0
BELL = 3.80        # ESTIMATE: solid brass hanging bell 2-1/4 in (57 mm) mouth with clapper and top loop, ~150 g, case lots
RING = 0.12        # ESTIMATE: 25 mm brass-plated steel split ring
SCREWS_ANCHORS = 0.50   # ESTIMATE: 2 brass round-head wood screws #8 x 1-1/2 in + 2 threaded zinc drywall anchors
STRIPS, GLUE, CARD = 0.40, 0.30, 0.15   # ESTIMATES: 1 pair removable hanging strips, glue sachet, placement card
PACK = 2.40        # ESTIMATE: 330 x 250 x 60 kraft kit box + bubble pouch for the bell
HW_COST = BELL + RING + SCREWS_ANCHORS + STRIPS + GLUE + CARD
EXTRAS = (round(HW_COST + PACK, 2), "brass hand bell 57 mm + 25 mm split ring, 2 brass #8 screws + drywall anchors, "
          "hanging strips, glue sachet, placement card, 330 x 250 x 60 kit box + bell pouch")


def fab_max(price=PRICE):
    """Largest laser cost per kit (batch 10, floor not binding) that keeps >= 50% margin at `price`."""
    return 0.5 * price - (price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - EXTRAS[0]


# ------------------------------------------------------------------ measuring
def min_stroke(g):
    return A.min_stroke(g)


def min_web(shape):
    return A.min_web(shape)


def min_gap(g):
    """kit_drive_safe_keychain.min_gap (imported lazily: that module registers a product on import)."""
    import kit_drive_safe_keychain as DS
    return DS.min_gap(g)


def text_gap(g):
    """min_gap on the lettering only (the hidden locator dots are not text)."""
    return min_gap(g)


# ------------------------------------------------------------------ shapes
def board_outline():
    return G.rrect(BW, BH, BR, res=16)


def heart_outline():
    """Full round-lobed heart (as the concept): two circles r = W / 3.1, 0.55 r either side of the centre line, each
    hulled to a bottom point 1.75 r below them; the point is softened (2 mm)."""
    r = HEART_W / 3.1
    a = 0.55 * r
    cx, cy = HEART_C
    yc = cy + (2.75 * r) / 2 - r                # circle centres: the heart's box is centred on HEART_C
    tip = Point(cx, yc - 1.75 * r)
    lobes = [G.circle(cx + s * a, yc, r, 64) for s in (-1, 1)]
    g = unary_union([unary_union([lb, tip]).convex_hull for lb in lobes])
    return g.buffer(-2.0, join_style=1).buffer(2.0, join_style=1)


def heart_ring():
    h = heart_outline()
    return h.difference(h.buffer(-RING_W, join_style=1))


def paw_pieces():
    """Pad + 4 toes (separate pieces) inside the heart outline, as the concept; the paw slides up / down to the
    height that leaves the most room to the ring."""
    s = PAW_W / 100.0
    pad = unary_union([G.ellipse(50, 40, 23, 17), G.circle(34, 30, 12), G.circle(50, 25, 13), G.circle(66, 30, 12)])
    pad = pad.buffer(3.0, join_style=1).buffer(-3.0, join_style=1)
    toes = [G.ellipse(15, 62, 9.5, 12.5, angle=30), G.ellipse(36, 82, 10.5, 13.5, angle=10),
            G.ellipse(64, 82, 10.5, 13.5, angle=-10), G.ellipse(85, 62, 9.5, 12.5, angle=-30)]
    ps = [affinity.scale(q, s, s, origin=(0, 0)) for q in [pad] + toes]
    x0, y0, x1, y1 = unary_union(ps).bounds
    ring = heart_ring()
    best = None
    for k in range(-40, 41):
        dy = HEART_C[1] + 0.5 * k - (y0 + y1) / 2
        g = unary_union([affinity.translate(q, HEART_C[0] - (x0 + x1) / 2, dy) for q in ps])
        d = g.distance(ring)
        if best is None or d > best[0] + 1e-9:
            best = (d, dy)
    return [affinity.translate(q, HEART_C[0] - (x0 + x1) / 2, best[1]) for q in ps]


def heart_shape():
    return unary_union([heart_ring()] + paw_pieces())


def _dot(x, y):
    return G.circle(x, y, DOT_D / 2, 16)


def locator_dots():
    """Hidden engraved dots, >= 1.2 mm inside each gold piece: 3 under the ring, 2 under the pad, 1 per toe."""
    ring = heart_ring()
    core = ring.buffer(-(DOT_D / 2 + 1.2))
    x0, y0, x1, y1 = ring.bounds
    pts = []
    for tx, ty in ((x0 + 0.18 * (x1 - x0), y1), (x1 - 0.18 * (x1 - x0), y1), ((x0 + x1) / 2, y0)):
        p = core.boundary.interpolate(core.boundary.project(Point(tx, ty)))
        pts.append((p.x, p.y))
    pad, *toes = paw_pieces()
    px0, py0, px1, py1 = pad.bounds
    pc = pad.buffer(-(DOT_D / 2 + 1.2))
    for tx in (px0 + 0.3 * (px1 - px0), px1 - 0.3 * (px1 - px0)):
        p = pc.boundary.interpolate(pc.boundary.project(Point(tx, (py0 + py1) / 2)))
        p = Point(tx, (py0 + py1) / 2) if pc.contains(Point(tx, (py0 + py1) / 2)) else p
        pts.append((p.x, p.y))
    for t in toes:
        c = t.centroid
        pts.append((c.x, c.y))
    return unary_union([_dot(x, y) for x, y in pts]), len(pts)


def backplate_slot(y_neck_board):
    """Backplate (and arm-side) hook slot: passes the neck + hook 8 mm high, the neck then rests on its bottom."""
    w = TS + CLR
    return box(ARM_X - w / 2, y_neck_board, ARM_X + w / 2, y_neck_board + NECK_H + DROP + 0.3)


def board_slot(y_neck_board):
    """Walnut slot behind the backplate: holds the hook in both the raised (insert) and dropped (locked) position."""
    w = TS + CLR
    return box(ARM_X - w / 2, y_neck_board - DROP - CLR, ARM_X + w / 2, y_neck_board + NECK_H + DROP + CLR)


def screw_holes():
    return unary_union([G.circle(ARM_X, y, SCREW_D / 2, 24) for y in SCREWS])


def backplate_board():
    """Backplate outline in board coordinates (for clearances)."""
    return G.rrect(BP_W, BP_H, BP_R, BP_X0, BP_Y0)


def backplate_shape():
    bp = backplate_board()
    cuts = unary_union([backplate_slot(ROOT_Y + n) for n in NECKS] + [screw_holes()])
    return affinity.translate(bp.difference(cuts), -BP_X0, -BP_Y0)


def board_shape():
    cuts = unary_union([board_slot(ROOT_Y + n) for n in NECKS] + [screw_holes()])
    return board_outline().difference(cuts)


def arm_shape():
    """Bracket knee in arm coords: x = reach out from the backplate face (tabs at x < 0), y = up from the root bottom.
    Top edge straight, round tip with the ring hole, concave quarter-ellipse brace down to an 8 mm foot."""
    tip_r = TIP_D / 2
    yb = ROOT_H - TIP_D                      # underside of the bar
    a, b = BRACE_X - FOOT, yb
    arc = [(BRACE_X - a * math.cos(t), b * math.sin(t)) for t in [i * (math.pi / 2) / 48 for i in range(49)]]
    tip = [(REACH - tip_r + tip_r * math.cos(t), ROOT_H - tip_r + tip_r * math.sin(t))
           for t in [-math.pi / 2 + i * math.pi / 32 for i in range(33)]]
    pts = [(0.0, 0.0)] + arc + tip[:1] + tip + [(0.0, ROOT_H)]
    knee = Polygon(pts).buffer(0)
    tabs = []
    for n in NECKS:
        tabs.append(box(-TS - 0.01, n, 0.01, n + NECK_H))                         # neck through the backplate
        tabs.append(box(-TS - HOOK_T, n - DROP, -TS, n + NECK_H))               # hook behind it, in the walnut
    g = unary_union([knee] + tabs)
    g = g.buffer(0.6, join_style=1).buffer(-0.6, join_style=1)                    # no knife-edge inside corners
    hole = G.circle(REACH - tip_r, ROOT_H - tip_r, RING_HOLE_D / 2, 24)
    return g.difference(hole)


# ------------------------------------------------------------------ lettering
def _clean(s, what, required=True):
    s = A.norm(s).replace("'", "’")
    bad = sorted({c for c in s if c not in CHARS})
    if bad:
        raise ValueError(f"{what}: character(s) {''.join(bad)!r} not offered")
    if required and not s:
        raise ValueError(f"{what} is required")
    return s


def _fit(s, spec, step=0):
    key, caps0, base, maxw = spec
    caps = caps0[min(step, len(caps0) - 1):]
    cands = [(caps[0], "wide")] + [(c, m) for c in caps for m in ("wide", "cond")][1:]
    seen = []
    for cap, mode in cands:
        if (cap, mode) in seen:
            continue
        seen.append((cap, mode))
        pieces, w = A.run(s, cap, mode)
        if w <= maxw + 1e-6:
            g = affinity.translate(unary_union([g for _, g, _ in pieces]), CX - w / 2, base + (caps0[0] - cap) / 2)
            return g, (cap, mode, round(w, 1))
    w = A.line_width(s, caps[-1], "cond")
    raise ValueError(f"{key} '{s}' too long: {w:.0f} mm at {caps[-1]} mm condensed caps (max {maxw:.0f} mm) "
                     f"-> NEEDS_REVIEW")


def name_line(name, step=0):
    """Shelter name centred at the bottom between two engraved rules (rules shorten for long names, dropped when
    shorter than RULE_MIN)."""
    g, info = _fit(name, L3, step)
    cap, mode, w = info
    y = L3[2] + (L3[1][0] - cap) / 2 + cap / 2 - 0.4
    room = (BW - 2 * EDGE - w) / 2 - RULE_GAP
    ln = min(RULE_MAX, room)
    geo = [g]
    if ln >= RULE_MIN:
        for s in (-1, 1):
            xa = CX + s * (w / 2 + RULE_GAP)
            xb = xa + s * ln
            geo.append(LineString([(xa + s * RULE_T / 2, y), (xb - s * RULE_T / 2, y)]).buffer(RULE_T / 2, quad_segs=8))
    else:
        ln = 0.0
    return unary_union(geo), dict(cap=cap, mode=mode, width=w, rule=round(ln, 1))


def lettering(line1=LINE1, line2=LINE2, name=NAME, step=0):
    """step > 0 starts every line that many cap sizes down (build() uses it to bring an order inside the budget)."""
    l1, l2, nm = _clean(line1, "top line"), _clean(line2, "middle line"), _clean(name, "shelter name")
    g1, c1 = _fit(l1, L1, step)
    g2, c2 = _fit(l2, L2, step)
    g3, c3 = name_line(nm, step)
    return unary_union([g1, g2, g3]), dict(line1=c1, line2=c2, name=c3, step=step)


# ------------------------------------------------------------------ parts
UP = (90, 0, 0)


def _board_pose(px, py, y_back):
    return Pose((px - BW / 2, y_back, py), UP)


def parts(line1=LINE1, line2=LINE2, name=NAME, step=0):
    text, caps = lettering(line1, line2, name, step)
    dots, ndots = locator_dots()
    eng = unary_union([text, dots])
    board = board_shape()
    out = [Part("board", MB, board, engrave=eng, poses=[_board_pose(0.0, 0.0, 0.0)],
                note="Walnut 3.2 board: 2 hook slots + 2 screw holes; lines, rules and 9 hidden locator dots "
                     "engraved (shelter name per order).")]
    hs = heart_shape()
    hx0, hy0 = hs.bounds[:2]
    out.append(Part("heart", MG, affinity.translate(hs, -hx0, -hy0), poses=[_board_pose(hx0, hy0, -TB)],
                    note="Gold mirror acrylic 3 mm (standard part): heart outline + paw pad + 4 toes, 6 pieces. Glue "
                         "on the walnut over the locator dots."))
    out.append(Part("backplate", MS, backplate_shape(), poses=[_board_pose(BP_X0, BP_Y0, -TB)],
                    note="Baltic birch 6 mm (standard part): 2 hook slots + 2 screw holes. Glued and screwed through "
                         "the walnut into the wall."))
    # arm: local x -> world -Y (out from the backplate face), local y -> world Z, thickness -> world -X
    y_face = -(TB + TS)
    out.append(Part("arm", MS, arm_shape(), poses=[Pose((ARM_X - BW / 2 + TS / 2, y_face, ROOT_Y), (90, 0, -90))],
                    note="Baltic birch 6 mm (standard part): bracket knee, 112 mm reach, 2 hooked tabs, 5 mm ring "
                         "hole at the tip."))
    return out, dict(caps=caps, dots=ndots)


def check_layout(ps):
    """Clearances in board coordinates. Returns a list of problems (empty = OK)."""
    probs = []
    text, _ = lettering_from(ps)
    inner = board_outline().buffer(-EDGE)
    if not inner.contains(text):
        probs.append(f"engraving within {EDGE} mm of the board edge")
    hs = heart_shape()
    bp = backplate_board()
    if text.distance(hs) < CLEAR:
        probs.append("text closer than 4 mm to the heart")
    if text.distance(bp) < CLEAR:
        probs.append("text closer than 4 mm to the backplate")
    if hs.distance(bp) < 10.0:
        probs.append("heart within 10 mm of the backplate")
    if not inner.contains(hs):
        probs.append("heart within 8 mm of the edge")
    dots, _ = locator_dots()
    pieces = G.polys(hs)
    for d in G.polys(dots):
        if not any(p.buffer(-1.2).contains(d) for p in pieces):
            probs.append("a locator dot is not hidden 1.2 mm inside a gold piece")
    for i, a in enumerate(pieces):
        for b in pieces[i + 1:]:
            if a.distance(b) < 2.0:
                probs.append("gold pieces closer than 2 mm")
    if not bp.buffer(-1.0).contains(unary_union([board_slot(ROOT_Y + n) for n in NECKS] + [screw_holes()])):
        probs.append("a walnut slot / screw hole is not hidden behind the backplate")
    arm_top = ROOT_Y + ROOT_H
    if SCREWS[1] - SCREW_D / 2 - 4.0 < arm_top - 4.0 or SCREWS[0] + 4.0 > ROOT_Y:
        probs.append("screw heads foul the arm")
    return probs


def lettering_from(ps):
    """Board text (without the locator dots) from a built board part."""
    dots, _ = locator_dots()
    eng = ps[0].engrave
    return eng.difference(dots.buffer(0.01)), dots


def fab(ps):
    """Laser cost of one kit (costing.py method, award_plaque_common.cost_rows x each part's quantity)."""
    return sum((r["mat"] + r["cut"] + r["eng"]) * p.qty for r, p in zip(A.cost_rows(ps), ps))


def build(line1=LINE1, line2=LINE2, name=NAME):
    """Per-order builder (personalize.py). Raises ValueError -> NEEDS_REVIEW (fit, characters, layout, budget)."""
    for step in range(MAX_STEP + 1):     # an order over the budget steps its lines down one cap size at a time
        ps, info = parts(line1, line2, name, step)
        probs = check_layout(ps)
        if probs:
            raise ValueError("; ".join(probs) + " -> NEEDS_REVIEW")
        v = fab(ps)
        if v <= fab_max() + 1e-9:
            return ps
    raise ValueError(f"parts cost ${v:.2f} > ${fab_max():.2f} budget (50% margin at ${PRICE}) even with smaller "
                     f"letters -> NEEDS_REVIEW")


def checks(ps):
    text, dots = lettering_from(ps)
    return dict(text_stroke=min_stroke(text), text_gap=min_gap(text), dot_stroke=min_stroke(dots),
                web=min(min_web(p.shape) for p in ps), board_web=min_web(ps[0].shape))


def unit_cost(ps, n, price=PRICE):
    v = fab(ps)
    laser = max(v * n, PONOKO_MIN) / n
    return laser + EXTRAS[0] + price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1], v


# ------------------------------------------------------------------ components (bought hardware, 3D only)
def _components():
    yf = -(TB + TS)                                       # backplate front face
    tip_r = TIP_D / 2
    hole_y = yf - (REACH - tip_r)                          # ring hole centre (world y)
    hole_z = ROOT_Y + ROOT_H - tip_r
    ax = ARM_X - BW / 2
    ring_r, wire = 11.0, 1.1
    rz = hole_z - ring_r + RING_HOLE_D / 2 - wire           # split ring hangs from the top of the hole
    loop_r = 5.0
    lz = rz - ring_r - loop_r + wire                        # bell loop hangs from the bottom of the ring
    mouth = lz - loop_r - 60.8 + 1.0                         # bell mouth (bell 60.8 mm to the crown)
    return [
        Component("split_ring", "torus", (ring_r, wire), "brass", [Pose((ax, hole_y, rz), (90, 0, 0))],
                  note="included: 25 mm brass-plated split ring through the arm's 5 mm hole"),
        Component("bell_loop", "torus", (loop_r, 1.6), "brass", [Pose((ax, hole_y, lz), (90, 0, 90))],
                  note="part of the bought bell"),
        Component("bell_body", "cyl", (29.0, 60.8), "brass", [Pose((ax, hole_y, mouth))],
                  note="included: solid brass bell 57 mm mouth with clapper (lathe mesh in the Blender post-step)"),
        Component("screw_head", "cyl", (4.0, 2.6), "brass",
                  [Pose((ax, yf, z), (90, 0, 0)) for z in SCREWS],
                  note="included: 2 brass round-head wood screws #8 x 1-1/2 in + 2 threaded drywall anchors"),
        Component("hanging_strip", "box", (40.0, 1.0, 16.0), "paper", [Pose((-BW / 2 + 30.0, -0.5, 110.0))],
                  note="included: 1 pair removable hanging strips behind the left end (keeps it square)"),
    ]


HEAD = """Niche kit (animal shelters / rescues, build by 2027-03; MODEL_QUEUE row 89; build_priority_70 rank 8, BUILD; pre-screen $89, ceiling ~$111). Concept: `09_Ideabook/image_queue/out/concept/adoption-bell-board/main.png`.

Design: a walnut 3.2 mm board 300 x 220 with RING THE BELL / I'M GOING HOME / the shelter's name between two rules engraved in bold capitals; a raised gold mirror acrylic heart outline with a paw print inside on the left; on the right a 6 mm birch backplate and a 6 mm birch bracket knee standing 112 mm out from the board, a brass hand bell hanging from a split ring through its tip. Everything laser-cut on ONE Ponoko order (vendors {"*": "Ponoko"}); costing.py Pololu-route rates used as the Ponoko proxy, Ponoko $50 floor applied. Indoor use."""


@product
def adoption_bell_board(line1=LINE1, line2=LINE2, name=NAME):
    ps, info = parts(line1, line2, name)
    prod = Product(
        SLUG, "Shelter Adoption Bell Board", PRICE, "pet",
        f"Shelter adoption bell board, {BW:.0f} x {BH:.0f} mm ({BW / 25.4:.1f} x {BH / 25.4:.1f} in), bracket "
        f"{REACH + TS:.0f} mm out from the wall: walnut board engraved \"RING THE BELL\" / \"I'M GOING HOME\" / "
        f"\"{A.norm(name)}\", a raised gold mirror heart with a paw print, and a birch bracket carrying a 57 mm "
        f"brass bell. Screws to the wall.",
        ps, components=_components(), camera="wall", stand="wall", priority=1,
        hardware=["1 x solid brass hanging bell, 57 mm (2-1/4 in) mouth, with clapper and top loop, ~150 g",
                  "1 x brass-plated split ring 25 mm (hangs the bell from the bracket tip)",
                  "2 x brass round-head wood screws #8 x 1-1/2 in (38 mm)",
                  "2 x threaded self-drilling zinc drywall anchors for #8 screws (rated >= 20 kg each in 1/2 in "
                  "drywall); not needed into a stud",
                  "1 pair removable picture-hanging strips (behind the left end)",
                  "1 x wood-glue sachet, ~3 ml",
                  "Printed placement card: board outline full size with the gold pieces and the bracket"],
        assembly=[
            "Peel the protective film off the six gold acrylic pieces.",
            "Lay the walnut board face up. Each gold piece sits over small engraved dots (3 under the heart "
            "outline, 2 under the pad, 1 under each toe): put a thin film of glue on the back of each piece, kept "
            "3 mm in from its edges, and press it on so the dots are covered. Wipe squeeze-out with a damp cloth. "
            "Leave flat for 1 hour.",
            "Glue the birch backplate over the two slots on the right (its slots and holes line up with the "
            "board's). Leave 30 minutes.",
            "Hold the board level on the wall by the exit, mark the two holes through the backplate, drill and "
            "fit the drywall anchors (or drive straight into a stud), and screw the board up through the backplate. "
            "Stick the hanging strips behind the left end.",
            "Put a drop of glue on both tabs of the birch arm. Hold the arm level, push its tabs into the backplate "
            "slots at the TOP of the slots until they stop at the wall, then drop it 8 mm: the hooks lock behind "
            "the backplate. Leave 1 hour before hanging the bell.",
            "Open the split ring through the hole in the arm's tip, thread the bell's loop on, and close it.",
            "Indoor use. Ring by swinging the bell; check the screws now and then.",
        ],
        sample_text=f"{A.norm(line1)} / {A.norm(line2)} / {A.norm(name)}",
        personalization="Shelter name on the bottom line (11 mm caps, steps down to 10 mm condensed; up to about "
                        "28 characters, e.g. COUNTY ANIMAL RESCUE LEAGUE). Top line RING THE BELL (or RING ME / "
                        "RING FOR ME) and middle line I'M GOING HOME (or WE'RE GOING HOME / GOING HOME! / I GOT "
                        "ADOPTED! / I FOUND MY FAMILY) from fixed lists. ALL CAPS; A-Z 0-9 space . , ' & - # / !",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(ps, 10)
    eng = sum(costing.engrave_sqin(p.engrave) * p.qty for p in ps)
    prod.process_notes = (HEAD + f"\n\n## Cost (costing.py rates, Ponoko only + $50 floor)\n\nFab ${v:.2f}; batch-10 "
                          f"unit ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}. Billed "
                          f"engraving {eng:.2f} sq in. EXTRAS = {EXTRAS}.\n")
    return prod


# ------------------------------------------------------------------ cost check (costing.py, filtered registry)
def cost_report(price=PRICE, verbose=True, **kw):
    import products as PR
    costing.EXTRAS[SLUG] = EXTRAS                     # runtime only; the coordinator adds it to costing.py

    def one():
        p = adoption_bell_board(**kw)
        p.price = price
        return p
    keep = PR.REGISTRY[:]
    PR.REGISTRY[:] = [one]                            # full registry fails (KeyError 'ivory_3'): ours only
    try:
        prows, prods = costing.build_rows()
    finally:
        PR.REGISTRY[:] = keep
    c = costing.product_costs(prows, prods)[0]
    var = c["fab_variable"]
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    u10 = max(var * 10, PONOKO_MIN) / 10 + EXTRAS[0] + fee
    u1 = max(var, PONOKO_MIN) + EXTRAS[0] + fee
    eng = sum(r["engrave_sqin"] * r["qty"] for r in prows)
    cut = sum(r["cut_in"] * r["qty"] for r in prows)
    res = dict(fab=var, u10=u10, m10=(price - u10) / price, u1=u1, m1=(price - u1) / price, eng=eng, cut=cut,
               c_m10=c["margin_pct_batch10"], rows=prows)
    if verbose:
        print(f"[{kw or 'default'}] ${price}: fab ${var:.2f}  Ponoko batch10 ${u10:.2f} -> {res['m10'] * 100:.1f}%  "
              f"(floor {'BINDS' if var * 10 < PONOKO_MIN else 'not binding'}: ${var * 10:.0f} vs $50)  single ${u1:.2f}"
              f" -> {res['m1'] * 100:.1f}%  engraved {eng:.2f} sq in  cut {cut:.1f} in  "
              f"(costing.product_costs b10 {c['margin_pct_batch10']}%)")
        for r in prows:
            cc, br = costing.part_cost(r)
            print(f"   {r['part']:10s} {r['material']:15s} x{r['qty']} {r['w_in']}x{r['h_in']} in cut {r['cut_in']} in "
                  f"eng {r['engrave_sqin']} -> ${cc:.2f} " + " ".join(f"{k}={v:.2f}" for k, v in br.items() if v))
    return res


if __name__ == "__main__" and "--cost" in sys.argv:
    for kw in ({}, dict(name=LONG_NAME), dict(line2="WE’RE GOING HOME", name=LONG_NAME)):
        cost_report(**kw)
        ps, info = parts(**kw)
        print("   caps:", info["caps"])
        print("   checks:", {k: round(v, 2) for k, v in checks(ps).items()}, "layout:", check_layout(ps) or "OK")
