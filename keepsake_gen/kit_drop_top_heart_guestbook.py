"""Niche kit: drop-top heart guest book frame (wedding guest-book alternative).

Concept: 09_Ideabook/image_queue/out/concept/drop-top-heart-guestbook/main.png (+ in-use.png).
Guests sign 30 mm birch hearts at the reception and drop them through a slot in the top of a walnut
frame; the hearts pile up behind clear acrylic under the couple's engraved names.

Layers, back to front (about 300 x 300 x 12.4 mm, standing in two walnut feet):
  back      Baltic birch 3 mm (Pololu). Front face engraved "Emma & James" / "June 20, 2026" (the concept
            shows the names as dark burnt text on the birch, seen through the acrylic; see ENGRAVE_ON).
  spacer    Walnut 6.4 mm (Ponoko). A 22 mm picture frame of 5 mitred rails (3 long + 2 short top rails);
            the 110 mm gap between the top rails, closed by the back and the acrylic, IS the drop slot.
            Mitred rails instead of one ring: no 295 mm square of walnut wasted inside the ring.
  front     Clear cast acrylic 3 mm (Pololu), full size, so the walnut ring reads as a frame behind glass.
  4 Chicago screws (binding posts) through the corners clamp the three layers: no glue, and the couple
  can open the frame later.
  feet      2 x walnut 6.4 mm D-shaped feet with a 12.7 mm notch; the frame drops into them.
  hearts    60 x 30 mm Baltic birch 3 mm hearts (one pack). Guests write on them: the signatures in the
            3D model are placeholder squiggles, CUSTOMER-WRITTEN, never in the laser files.
  pen       shown in 3D only, NOT included (customer's own).

    python run_kits.py drop-top-heart-guestbook
    python kit_drop_top_heart_guestbook.py --cost
Blender (studio build, then this module adds signatures, a table, a wall and the concept camera):
    blender -b --factory-startup --python blender_build.py -- --no-render drop-top-heart-guestbook
    blender -b --factory-startup --python kit_drop_top_heart_guestbook.py -- --samples 64 drop-top-heart-guestbook
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "drop-top-heart-guestbook"
SIG_TAG = "signature_customer_written"


# ================================================================== Blender side
def _blender_main():
    import random

    import bmesh
    import bpy
    from mathutils import Vector

    import blender_build as BB
    for slug in BB.slugs:
        out = os.path.join(BB.MODELS, slug)
        bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
        BB.setup_render()
        sc = bpy.context.scene
        root = bpy.data.objects[slug]
        bpy.context.view_layer.update()

        # ---- bought blank hearts (3D only, from the sidecar)
        import json
        hj = json.load(open(os.path.join(out, f"{slug}.hearts.json"), encoding="utf-8"))
        birch = bpy.data.materials.get("birch")
        proto = BB.solid_from_geojson("heart_bought_blank", hj["shape"], hj["t"])
        proto.data.materials.append(birch)
        for i, pose in enumerate(hj["poses"]):
            o = proto if i == 0 else proto.copy()
            if i:
                o.data = proto.data
                sc.collection.objects.link(o)
                o.name = f"heart_bought_blank.{i + 1:02d}"
            BB.apply_pose(o, pose)
            o.location.z += root.location.z
            o.parent = root
            o.matrix_parent_inverse = root.matrix_world.inverted()
            o["thickness_mm"] = hj["t"]
            o["component"] = True
        bpy.context.view_layer.update()
        # ---- customer-written signatures: dark pen-like squiggles on the hearts inside the frame
        ink = BB.plain("signature_ink_customer_written", (0.018, 0.016, 0.02), rough=0.75)
        rnd = random.Random(20)
        hearts = [o for o in root.children if o.type == "MESH" and o.name.startswith("heart")
                  and abs(o.rotation_euler.x - math.pi / 2) < 1e-3]
        for k, h in enumerate(sorted(hearts, key=lambda o: o.name)):
            t = float(h.get("thickness_mm", 3.0))
            strokes = _squiggle(rnd)
            bm = bmesh.new()
            for pts in strokes:
                _ribbon(bm, pts, 0.5, t + 0.03)
            me = bpy.data.meshes.new(f"{SIG_TAG}_{k + 1:02d}")
            bm.to_mesh(me)
            bm.free()
            o = bpy.data.objects.new(me.name, me)
            sc.collection.objects.link(o)
            o.data.materials.append(ink)
            o.parent = h
            o.matrix_parent_inverse.identity()
            o["note"] = "placeholder: guests write their own signatures (not engraved, not in the BOM)"
        bpy.context.view_layer.update()

        objs = [o for o in root.children_recursive if o.type == "MESH"]
        bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        ob = bpy.data.objects.get("_backdrop")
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
        z0 = lo.z
        top = BB.wood("dt_table", (0.60, 0.40, 0.22), (0.40, 0.24, 0.11), scale=1.0, rough=0.5, coat=0.05)
        slab("_table", (1.8, 1.0, 0.03), (0.0, -0.15, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("dt_wall", (0.80, 0.75, 0.68), rough=0.95)
        slab("_wall", (2.6, 0.02, 1.6), (0.0, hi.y + 0.22, z0 + 0.7), wall)
        L = bpy.data.lights.new("_window", "AREA")
        L.energy = 30.0
        L.size = 1.2
        L.color = (1.0, 0.95, 0.86)
        wo = bpy.data.objects.new("_window", L)
        sc.collection.objects.link(wo)
        wo.location = (lo.x - 1.0, lo.y - 0.6, z0 + 0.9)
        wo.rotation_euler = (Vector((0, 0, z0 + 0.12)) - wo.location).to_track_quat("-Z", "Y").to_euler()
        cam = sc.camera
        tgt = Vector((0.0, (lo.y + hi.y) / 2, z0 + (hi.z - z0) * 0.46))
        az, el = math.radians(-18), math.radians(13)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 55
        span = (hi.z - z0) * 1.30
        dist = span * 0.5 / (cam.data.sensor_width * (BB.RES[1] / BB.RES[0]) / 2 / cam.data.lens)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.view_settings.exposure = -0.65
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:          # GPU memory: retry on the CPU
            print("GPU render failed, CPU fallback:", e, flush=True)
            sc.cycles.device = "CPU"
            bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
        BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
        print(f"POST {slug}: {len(hearts)} signed hearts, GLB "
              f"{os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


def _squiggle(rnd):
    """A cursive-looking 'signature' in heart-local mm (heart centred on 0,0, ~30 x 27 mm): a capital stroke,
    then letters as loops / humps of mixed heights (l, e, n, a...), slanted; sometimes a surname or a flourish."""
    MM = 0.001
    strokes = []

    def word(x0, y0, n, cap_h, xh, slant):
        pts = []
        # capital: a tall narrow loop with a lead-in
        for i in range(15):
            a = i * 2 * math.pi / 14
            yy = cap_h * (1 - math.cos(a)) / 2
            pts.append((x0 + 0.9 * math.sin(a) * (1 if i < 8 else 0.6) + slant * yy, y0 + yy))
        x = x0 + 1.4
        for _ in range(n):
            kind = rnd.choice("eeennaollt")
            h = {"e": xh, "n": xh, "a": xh, "o": xh, "l": xh * 2.4, "t": xh * 2.0}[kind]
            lf = {"e": 0.9, "n": 0.0, "a": 0.5, "o": 0.7, "l": 0.8, "t": 0.1}[kind]
            wd = {"e": 1.4, "n": 1.9, "a": 1.7, "o": 1.6, "l": 1.3, "t": 1.2}[kind] * rnd.uniform(0.85, 1.15)
            for i in range(1, 13):
                a = i * 2 * math.pi / 12
                yy = h * (1 - math.cos(a)) / 2
                xx = x + wd * a / (2 * math.pi) - lf * 0.55 * math.sin(a)
                pts.append((xx + slant * yy, y0 + yy))
            x += wd
        pts.append((x + 1.2, y0 + xh * 0.6))
        return pts, x

    slant = rnd.uniform(0.15, 0.4)
    xh = rnd.uniform(1.1, 1.6)
    n = rnd.randint(4, 6)
    x0 = -8.5 + rnd.uniform(-1.0, 1.0)
    y0 = rnd.uniform(-1.5, 1.5)
    pts, xe = word(x0, y0, n, rnd.uniform(4.0, 5.5), xh, slant)
    strokes.append(pts)
    r = rnd.random()
    if r < 0.35:                                       # surname on a second line
        pts2, _ = word(x0 + 2.5, y0 - 5.2, rnd.randint(3, 5), rnd.uniform(3.5, 4.5), xh * 0.9, slant)
        strokes.append(pts2)
    elif r < 0.6:                                      # underline flourish
        uy = y0 - 1.4
        strokes.append([(x0 + i * (xe - x0 + 1.5) / 12, uy + 0.45 * math.sin(i * 0.7)) for i in range(13)])
    elif r < 0.72:                                     # a small heart doodle
        hx, hy = xe + 2.5, y0 + 1.5
        strokes.append([(hx + 0.13 * 16 * math.sin(t) ** 3,
                         hy + 0.13 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)))
                        for t in [i * 2 * math.pi / 24 for i in range(25)]])
    # keep it on the heart: shrink if wide
    xs = [x for st in strokes for x, _ in st]
    k = min(1.6, 21.0 / max(1e-6, max(xs) - min(xs)))
    cx = (max(xs) + min(xs)) / 2
    return [[((x - cx) * k * MM, (y * k + 1.0) * MM) for x, y in st] for st in strokes]


def _ribbon(bm, pts, width_mm, z_mm):
    """Flat ribbon (quads) along a polyline at height z (heart-local, metres)."""
    from mathutils import Vector
    MM = 0.001
    hw = width_mm * MM / 2
    z = z_mm * MM
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln * hw, dx / ln * hw
        left.append(bm.verts.new(Vector((x + nx, y + ny, z))))
        right.append(bm.verts.new(Vector((x - nx, y - ny, z))))
    for i in range(len(pts) - 1):
        bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))


try:
    import bpy  # noqa: F401
    _IN_BLENDER = True
except ImportError:
    _IN_BLENDER = False

if _IN_BLENDER and __name__ == "__main__":
    _blender_main()
    raise SystemExit(0)

# ================================================================== generator side
import random  # noqa: E402

from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
import model  # noqa: E402
from builders import upright  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# ------------------------------------------------------------------ personalisation (the concept's text, exactly)
NAMES, DATE = "Emma & James", "June 20, 2026"
ENGRAVE_ON = "back"        # "back" = birch back panel (matches the concept); "acrylic" = frosted on the acrylic

# ------------------------------------------------------------------ dimensions (mm)
W = H = 295.0                         # overall frame (Ponoko walnut max part 295 mm)
RIM = 22.0                            # walnut ring width
R_OUT, R_IN = 3.0, 4.0                # corner radii
SLOT_W = 110.0                        # drop slot length (top rail gap)
HOLE_D, HOLE_IN = 6.2, 13.0           # Chicago-screw holes (post OD <= 6 mm), centre inset from the edges
HEART = 30.0                          # heart width
N_HEARTS = 60                         # pack size (BOM / costing)
INSET = 4.0                           # the acrylic stops 4 mm short of the walnut edge (walnut lip shows)
T_BACK = model.MATERIALS["birch_3"]["t"]
T_SPACER = model.MATERIALS["walnut_6"]["t"]
T_FRONT = model.MATERIALS["acrylic_clear_3"]["t"]
T_STACK = T_BACK + T_SPACER + T_FRONT          # 12.4 mm
FOOT_L, FOOT_H = 74.0, 40.0           # D-foot: depth (front-back) x height
NOTCH_W, NOTCH_D = T_STACK + 0.3, 18.0
FOOT_X = 92.0                         # foot centres +/- from the middle
NAME_CAP, DATE_CAP = 25.0, 12.0
NAME_Y, DATE_Y = 196.0, 164.0         # baselines on the back panel (panel coords, 0 = bottom edge)

PRICE = 185


def _holes():
    c = [(HOLE_IN, HOLE_IN), (W - HOLE_IN, HOLE_IN), (HOLE_IN, H - HOLE_IN), (W - HOLE_IN, H - HOLE_IN)]
    return unary_union([G.circle(x, y, HOLE_D / 2, res=32) for x, y in c])


def _engraving():
    names = G.text(NAMES, "script_neon", NAME_CAP, W / 2, NAME_Y)
    date = G.text(DATE, "clean_bold", DATE_CAP, W / 2, DATE_Y)
    return unary_union([names, date])


def _heart():
    # the parametric heart has a pinched cusp in the cleft: close it with a 0.8 mm radius, drop duplicate points
    g = G.heart(0.0, 0.0, HEART, res=160).buffer(0.8, join_style="round").buffer(-0.8, join_style="round")
    return g.simplify(0.02).buffer(0)


def _rails():
    """Mitred walnut spacer frame in 3 shapes: the long rail (x3: left, right, bottom) and the top rail (x2,
    one flipped), meeting at 45-degree mitres. The Chicago-screw holes sit ON the mitres (half in each
    piece), so the four screws locate every corner. The gap between the two top rails is the drop slot."""
    hole = G.circle(HOLE_IN, HOLE_IN, HOLE_D / 2, res=32)
    long_rail = Polygon([(0, 0), (RIM, RIM), (RIM, H - RIM), (0, H)])
    long_rail = long_rail.difference(hole).difference(G.circle(HOLE_IN, H - HOLE_IN, HOLE_D / 2, res=32))
    L = W / 2 - SLOT_W / 2
    top_rail = Polygon([(0, RIM), (RIM, 0), (L, 0), (L, RIM)]).difference(G.circle(HOLE_IN, RIM - HOLE_IN, HOLE_D / 2, res=32))
    return long_rail.buffer(0), top_rail.buffer(0)


def _foot():
    """D-profile foot (x = front-back depth, y = up), flat bottom, notch from the top for the frame."""
    body = G.rrect(FOOT_L, FOOT_H - 12, 2.0).union(
        G.ellipse(FOOT_L / 2, FOOT_H - 12, FOOT_L / 2, 12.0, res=96).intersection(box(0, FOOT_H - 12, FOOT_L, FOOT_H)))
    body = body.union(box(0.0, FOOT_H - 14, FOOT_L, FOOT_H - 11)).buffer(0)
    notch = box(FOOT_L / 2 - NOTCH_W / 2, FOOT_H - NOTCH_D, FOOT_L / 2 + NOTCH_W / 2, FOOT_H + 5)
    return body.difference(notch).buffer(0.6).buffer(-0.6)


def _pile(rnd, layer_seed, n_target, top_fn, region, avoid=()):
    """Place in-plane-rotated hearts in one depth layer of the frame, lowest first, without overlap."""
    hz = _heart()
    placed, geoms = [], list(avoid)
    rnd2 = random.Random(layer_seed)
    cands = []
    for _ in range(9000):
        x = rnd2.uniform(region.bounds[0] + 12, region.bounds[2] - 12)
        z = region.bounds[1] + 12 + rnd2.random() ** 1.6 * 150
        cands.append((z, x, rnd2.uniform(-38, 38)))
    cands.sort()
    for z, x, a in cands:
        if z > top_fn(x):
            continue
        g = affinity.translate(affinity.rotate(hz, a, origin=(0, 0)), x, z)
        if not g.within(region):
            continue
        if any(g.distance(o) < 0.4 for o in geoms[-60:]) or any(g.intersects(o) for o in geoms):
            continue
        geoms.append(g)
        placed.append((x, z, a))
        if len(placed) >= n_target:
            break
    return placed, geoms


def build():
    C = SLOT_CLEARANCE
    outer = G.rrect(W, H, R_OUT)
    opening = G.rrect(W - 2 * RIM, H - 2 * RIM, R_IN, RIM, RIM)
    holes = _holes()
    eng = _engraving()

    x0 = -W / 2
    back = Part("back", "birch_3", outer.difference(holes),
                engrave=eng if ENGRAVE_ON == "back" else None,
                poses=[upright(x0, 0.0, 0.0)],
                note="Engraved face toward the acrylic (names read through the glass)")
    long_rail, top_rail = _rails()
    yb = -T_BACK - 0.02                      # tiny render gaps: no coincident faces
    rails = Part("frame_rail", "walnut_6", long_rail,
                 poses=[Pose((x0, yb, 0.0), (90, 0, 0)),                 # left
                        Pose((x0 + W, yb, 0.0), (90, -90, 0)),           # bottom
                        Pose((x0 + W, yb, H), (90, 180, 0))],            # right
                 note="Left, right and bottom sides of the frame (45-degree mitres)")
    tops = Part("frame_top_rail", "walnut_6", top_rail,
                poses=[Pose((x0, yb, H - RIM), (90, 0, 0)),
                       Pose((x0 + W, yb - T_SPACER, H - RIM), (90, 0, 180))],
                note=f"Two per kit (turn one over); the {SLOT_W:.0f} mm gap between them is the drop slot")
    front = Part("front_acrylic", "acrylic_clear_3",
                 G.rrect(W - 2 * INSET, H - 2 * INSET, R_OUT, INSET, INSET).difference(holes),
                 engrave=eng if ENGRAVE_ON == "acrylic" else None,
                 engrave_face="bottom" if ENGRAVE_ON == "acrylic" else "top",
                  poses=[upright(x0, -T_BACK - T_SPACER - 0.08, 0.0)], note="Peel both films before assembly")
    # full-width walnut top rail on the FRONT of the acrylic: the frame reads as continuous across the top and
    # hides the slot gap between the two spacer top rails behind it (the slot opens only upward)
    y_cover = -T_BACK - T_SPACER - 0.08 - T_FRONT - 0.05
    cover_shape = G.rrect(W, RIM, R_OUT).difference(unary_union(
        [G.circle(HOLE_IN, RIM - HOLE_IN, HOLE_D / 2, res=32), G.circle(W - HOLE_IN, RIM - HOLE_IN, HOLE_D / 2, res=32)]))
    cover = Part("front_top_rail", "walnut_3", cover_shape, poses=[upright(x0, y_cover, H - RIM)],
                 note="Full-width front rail over the acrylic; the top two screws pass through it")

    # feet: upright in the YZ plane, the frame bottom sits in the notch, on the table
    foot_shape = _foot()
    yc = -T_STACK / 2                          # frame mid-depth
    feet = Part("foot", "walnut_6", foot_shape,
                poses=[Pose((fx - T_SPACER / 2 + 0.0, yc - FOOT_L / 2, 0.0), (90, 0, 90)) for fx in (-FOOT_X, FOOT_X)],
                note="Two per kit; the frame drops into the notches")
    # frame sits on the notch floor
    z_frame = FOOT_H - NOTCH_D
    for p in (back, rails, tops, front, cover):
        p.poses = [Pose((q.loc[0], q.loc[1], q.loc[2] + z_frame), q.rot) for q in p.poses]

    # hearts inside the frame: two depth layers, an uneven pile up to ~half height
    rnd = random.Random(7)
    region = opening.buffer(-0.6)

    def top_fn(x):
        return 140 + 12 * math.sin(x / 37.0 + 0.6) + 9 * math.sin(x / 13.0)

    lay_a, ga = _pile(rnd, 11, 30, top_fn, region)
    lay_b, _ = _pile(rnd, 23, 26, lambda x: top_fn(x) - 6, region)
    poses = []
    ya, yb = -T_BACK - 0.1, -T_BACK - 0.1 - 3.0 - 0.15
    for (x, z, a), y in [(p, ya) for p in lay_a] + [(p, yb) for p in lay_b]:
        poses.append(Pose((x0 + x, y, z_frame + z), (90, -a, 0)))
    # spare blank hearts on the table, left front: a small stack and a few loose
    stack = [(-205.0, -70.0, 0, 8), (-200.0, -68.5, 1, 31), (-207.0, -71.5, 2, -14), (-203.0, -69.0, 3, 52),
             (-170.0, -95.0, 0, -25), (-238.0, -95.0, 0, 18), (-188.0, -120.0, 0, 70)]
    for x, y, lvl, a in stack:
        poses.append(Pose((x, y, lvl * 3.05), (0, 0, a)))
    # BOUGHT blank hearts (hardware line, drop-shipped): not a laser part, so they are written to a 3D-only
    # sidecar that the Blender post-step turns into meshes
    _write_hearts_sidecar(poses)

    pa, px, py = math.radians(18), -250.0, -150.0
    pen = [Component("pen_not_included_customers_own", "cyl", (4.5, 112.0), "black_metal",
                     [Pose((px, py, 4.5), (0, 90, 18))], note="NOT included"),
           Component("pen_tip_not_included", "cyl", (2.2, 14.0), "brushed_alu",
                     [Pose((px + 112 * math.cos(pa), py + 112 * math.sin(pa), 4.5), (0, 90, 18))]),
           Component("pen_cap_end_not_included", "cyl", (4.8, 22.0), "black_metal",
                     [Pose((px - 22 * math.cos(pa), py - 22 * math.sin(pa), 4.8), (0, 90, 18))])]
    # Chicago-screw heads, front (on the acrylic) and back
    yf = -T_BACK - T_SPACER - T_FRONT - 0.08
    screws = [Component("chicago_screw_head", "cyl", (6.0, 2.6), "brushed_alu",
                        [Pose((x0 + hx, yf, z_frame + hz), (90, 0, 0)) for hx, hz in [(HOLE_IN, HOLE_IN), (W - HOLE_IN, HOLE_IN)]]
                        + [Pose((x0 + hx, y_cover - model.MATERIALS["walnut_3"]["t"], z_frame + hz), (90, 0, 0))
                           for hx, hz in [(HOLE_IN, H - HOLE_IN), (W - HOLE_IN, H - HOLE_IN)]]
                        + [Pose((x0 + hx, 2.6, z_frame + hz), (90, 0, 0)) for hx, hz in
                           [(HOLE_IN, HOLE_IN), (W - HOLE_IN, HOLE_IN), (HOLE_IN, H - HOLE_IN), (W - HOLE_IN, H - HOLE_IN)]])]

    parts = [back, rails, tops, front, cover, feet]
    hw = [f"{N_HEARTS} x blank 30 mm Baltic birch hearts, 3 mm, unfinished (bought pack, about $0.08 each, "
          "drop-shipped from the craft-blank supplier; guests write on them)",
          "4 x Chicago screws (binding posts), stainless, post OD <= 6 mm, 12-13 mm posts for the bottom corners (12.4 mm stack), 15-16 mm "
          "posts for the top corners (15.6 mm with the front top rail), 10-12 mm heads (about $0.40 each in 50-packs; drop-shipped with the kit)",
          "Not included: the pen (customer's own; any fine-tip permanent marker or ballpoint works on birch)"]
    assembly = [
        "Peel the protective film off both faces of the acrylic.",
        "Lay the birch back on the table, engraved names facing UP.",
        "Lay the five walnut frame pieces on it like a picture frame: the three long rails on the left, right and "
        "bottom, the two short rails at the top with the gap (the slot) in the middle above the names. Each corner "
        "hole is half in one piece and half in the next; line them up with the holes in the back.",
        "Lay the acrylic on top and line up the holes, then the full-width walnut front rail along the top edge "
        "over the acrylic (it hides the slot from the front).",
        "Push a Chicago-screw post through each corner from the back, screw the cap in from the front, finger-tight.",
        "Stand the frame up and drop its bottom edge into the notches of the two walnut feet, about 9 cm in from each side.",
        "At the wedding: guests sign a heart and drop it through the slot on top. Put the pen beside the frame.",
        "To take the hearts out later, undo the four screws.",
    ]
    summary = (f"Drop-top wedding guest book: {W:.0f} x {H:.0f} mm walnut frame (12 mm deep) behind clear acrylic, "
               f"names engraved on the birch back, a {SLOT_W:.0f} mm slot on top, {N_HEARTS} x 30 mm birch hearts "
               f"for guests to sign, two slot-in walnut feet. About {W:.0f} x {FOOT_L:.0f} x "
               f"{H + z_frame:.0f} mm standing.")
    vendor = ("**Vendor split.** Pololu (Las Vegas): the birch back (engraved) and the clear acrylic front, both "
              "Pololu stock. Ponoko: the 5 walnut spacer rails, the walnut 3.2 mm front top rail and the two walnut feet (Pololu has no "
              "hardwood; Ponoko solid walnut 6.4 mm, whose largest part is 295 mm, which is why the frame is 295 "
              "x 295). Costing uses costing.py's walnut ESTIMATE rates (it has no Ponoko table).")
    notes = (
        f"{vendor}\n\n"
        "**Engraving.** The concept shows the names as dark burnt text on the birch back, read through the acrylic; "
        "that is what these files do (ENGRAVE_ON = 'back'). Set ENGRAVE_ON = 'acrylic' to frost the names on the "
        "back face of the acrylic instead (lighter look, same cost).\n\n"
        "**Hearts.** Bought blank 30 mm birch hearts (60 per kit, about $0.08 each), drop-shipped from a "
        "craft-blank supplier: no laser time. Laser-cut they cost $34 a kit (5.5 m of cutting).\n\n"
        "**Slot.** The two spacer top rails leave a 110 mm gap (the slot opens upward, 6.4 mm wide between the "
        "birch and the acrylic). A full-width walnut 3.2 mm rail on the front of the acrylic covers the gap, so "
        "from the front the frame is continuous. (A slot cut through a flat rail's face cannot feed hearts "
        "downward, so the cover rail does that job.)\n\n"
        "**Signatures.** The squiggles on the hearts in the 3D model are placeholders for what guests write "
        "(customer-written). They are not in any laser file.\n\n"
        "**Price.** $185 (51.5% at batch 10); $179 is the 50% break point at costing.py rates. The target "
        "$119-129 is not reachable at 295 mm: the cut perimeters of the back, acrylic, walnut rails and feet plus "
        "the 25 mm names' engraving are about $58 of fixed laser cost. A 250 mm frame would need $160. "
        "Etsy drop-top heart frames run $24-100, walnut-and-acrylic premium ones to about $150-200.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who |\n|---|---|\n"
        "| Cut + engrave the birch back, cut the acrylic, pack them | Pololu |\n"
        "| 60 blank birch hearts | craft-blank supplier, drop-shipped |\n"
        "| Cut the 6 walnut rails and the two feet, ship to Pololu (or direct to the customer) | Ponoko |\n"
        "| Chicago screws | hardware supplier, drop-shipped (or stocked by Pololu and packed in) |\n"
        "| Assembly (4 screws, 2 feet), the pen | customer |\n"
        "| Proof of the names/date | Andrew approves the proof PNG (the only touch; could be automated with a "
        "customer-approved proof at checkout) |\n"
    )
    prod = Product(SLUG, "Drop-Top Heart Guest Book", PRICE, "wedding", summary, parts, components=pen + screws,
                   hardware=hw, assembly=assembly, sample_text=f"{NAMES}  |  {DATE}",
                   personalization="NAMES (one line, ~16 characters), DATE (one line). Heart count: 60 per pack; "
                                   "extra packs of 60 as an add-on.",
                   camera="front_3q", stand="table", priority=1, process_notes=notes)
    return prod


def _write_hearts_sidecar(poses):
    import json
    d = os.path.join(os.path.abspath(os.path.join(HERE, "..", "..")), "05_3D_Models", SLUG)
    os.makedirs(d, exist_ok=True)
    data = {"note": "bought blank hearts (hardware, not laser parts); 3D only", "t": 3.0,
            "shape": model.trimesh2d(_heart()), "poses": [q.as_dict() for q in poses]}
    with open(os.path.join(d, f"{SLUG}.hearts.json"), "w", encoding="utf-8") as f:
        json.dump(data, f)


@product
def drop_top_heart_guestbook():
    return build()


# ------------------------------------------------------------------ costing (costing.py method, filtered to this slug)
EXTRAS = (12.8, "60 bought blank birch hearts $4.80, 4 Chicago screws $1.60, large flat kit box + padding $6.40")


def cost_report():
    import costing
    costing.EXTRAS[SLUG] = EXTRAS
    import products
    fns = [f for f in products.REGISTRY if f.__name__ == "drop_top_heart_guestbook"]
    saved = list(products.REGISTRY)
    products.REGISTRY[:] = fns
    try:
        prows, prods = costing.build_rows()
        pc = costing.product_costs(prows, prods)
    finally:
        products.REGISTRY[:] = saved
    for r in prows:
        c, br = costing.part_cost(r)
        print(f"  {r['part']:14} {r['material']:16} qty {r['qty']:3} cut {r['cut_in']:7.1f} in  eng "
              f"{r['engrave_sqin']:5.1f} sq in  -> ${c:7.2f}  " + " ".join(f"{k} {v:.2f}" for k, v in br.items() if v))
    for c in pc:
        print(f"{c['slug']}: price ${c['price']}  unit q1 ${c['unit_cost_qty1']}  ({c['margin_pct_qty1']}%)  "
              f"batch10 ${c['unit_cost_batch10']}  margin {c['margin_pct_batch10']}%  routes {c['routes']}")
    return pc


if __name__ == "__main__" and "--cost" in sys.argv:
    cost_report()
