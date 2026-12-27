"""Slug-specific Blender post-step for academic-medal-hanger-b (copied from the held kit's post-step, never imported).
Run after blender_build.py has built the .blend and academic_medal_hanger_b_props.py has written props_relief.json:

  blender -b --factory-startup --python academic_medal_hanger_b_blender.py

1. Rebuilds the walnut header and the raised birch book with a real engraving recess (0.7 mm on the header,
   0.6 mm on the 3 mm book; blender_build cuts 0.4 mm), same shape / pose / materials, so the type and the page
   lines catch the raking light.
2. Builds the display props: 5 medals (30 mm, gold / silver / bronze) with a raised rim, a laurel ring and one
   generic academic icon each, on jump rings, hung on V-loop ribbons over the hooks. No ribbon geometry passes
   through a hook. Props are the customer's own (NOT in the kit or the BOM), named customers_own_*.
3. Saves the .blend and re-exports the Draco GLB exactly as blender_build.export_glb does.
The studio renders are made by academic_medal_hanger_b_studio.py (never saves).
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand\08_Tools\keepsake_gen"
sys.path.insert(0, HERE)
sys.argv = [sys.argv[0], "--", "--no-render", "__none__"]
import blender_build as BB  # noqa: E402

SLUG = "academic-medal-hanger-b"
ROOT = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
OUT = os.path.join(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand", "05_3D_Models", SLUG)
assert os.path.normcase(os.path.abspath(OUT)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"
MM = 0.001
ENGRAVE_DEPTH = 0.8
BOOK_ENGRAVE_DEPTH = 0.6

# kit geometry (mirrors kit_academic_medal_hanger_b.py)
W, TB = 200.0, 6.0
HOOK_XS = [W / 2 + (i - 2) * 38.0 for i in range(5)]
CH_U0, CH_U1, CH_FLOOR_C, CH_R = 10.0, 16.0, 7.0, 3.0      # hook channel (u from the wall), round floor centre v

# concept ribbons, left to right: royal blue, maroon, green, red, gold-yellow (linear RGB)
RIBBON = [(0.010, 0.025, 0.26), (0.17, 0.010, 0.022), (0.010, 0.095, 0.035),
          (0.40, 0.010, 0.012), (0.62, 0.38, 0.015)]
ORDER = ["gold", "silver", "bronze", "silver", "gold"]
METAL = {"gold": (0.80, 0.58, 0.22), "silver": (0.70, 0.70, 0.71), "bronze": (0.55, 0.30, 0.14)}
RIB_LEN = [42.0, 46.0, 41.0, 45.0, 43.0]       # ribbon drop below the hook floor (mm)
Y_RIB = -13.0                                              # ribbon plane: the middle of the hook channel


def link(o, root, mat):
    o.data.materials.clear()
    o.data.materials.append(mat)
    o.parent = root
    o["component"] = True
    return o


def quad_strip(name, pts, thick):
    """A flat 4-corner strip solidified toward -Y by `thick` mm. pts: [(x, y, z) * 4] in mm."""
    bm = bmesh.new()
    f = [bm.verts.new(Vector(p) * MM) for p in pts]
    b = [bm.verts.new((Vector(p) + Vector((0, -thick, 0))) * MM) for p in pts]
    bm.faces.new(f)
    bm.faces.new(list(reversed(b)))
    for k in range(4):
        bm.faces.new((f[k], f[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def box(name, x0, x1, y0, y1, z0, z1):
    return quad_strip(name, [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], y1 - y0)


def cylinder_y(name, r, t, segs=64):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r * MM, radius2=r * MM, depth=t * MM)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (math.radians(90), 0, 0)
    for f in o.data.polygons:
        f.use_smooth = len(f.vertices) == 4
    return o


def torus(name, R, r):
    bpy.ops.mesh.primitive_torus_add(major_radius=R * MM, minor_radius=r * MM, major_segments=40, minor_segments=10)
    o = bpy.context.active_object
    o.name = name
    for f in o.data.polygons:
        f.use_smooth = True
    return o


def desat(c, k=0.25):
    """One step less saturated (B midcheck fix 4: dyed-fabric tones, not plastic)."""
    lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    return tuple(v + (lum - v) * k for v in c)


def _smooth01(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ribbon_sweep(name, X, floor_top, ring_top, idx, th=0.4, m=11):
    """A real medal ribbon (final review fix 1), mm in, metres out. 18 mm wide, 0.4 mm thick, as one swept strip:
      - over the hook: gathered to 5 mm and turned edge-on (width along Y) so it lies in the 6 mm channel on the round
        floor, with small pleats;
      - down both sides of the hook: still gathered and edge-on, clear of the hook's 6 mm thickness;
      - below the hook's curl: each leg twists to face the camera and fans out to the full 18 mm, the two legs
        overlapping (left leg in front) as a hanging ribbon does;
      - at the bottom: V-folded into the jump ring.
    Section frame: a = 1 edge-on (width along Y), a = 0 face-on (width in the wall plane)."""
    WF, WG = 18.0, 5.0                               # full and gathered width
    xin, R_C = 3.25, 1.8
    xs = xin + R_C                                   # legs run down the hook's sides at |x| = xs
    zc = CH_FLOOR_C - CH_R + 0.05 + th / 2           # channel centre line (cupped to the floor)
    z_corner = zc - R_C
    z_tw0, z_tw1 = -1.9, -6.0                        # twist zone (hook curl ends at -1.5)
    z_vf = ring_top + 9.0                            # V-fold starts here
    x_face = 1.4                                     # face-on legs sit 1.4 mm off centre (slight V read)

    def leg(sd):
        pts = []                                     # from the jump ring up to the corner: (x, z, a, w, pleat, sd)
        n = 46
        for j in range(n + 1):
            t = j / n
            z = ring_top + (z_corner - ring_top) * t
            # width: gathered at the hook, widening steadily down to the V-fold (the concept's hanging trapezoid)
            fw = min(1.0, max(0.0, (z_tw0 - z) / (z_tw0 - z_vf)))
            w_fan = WG + (WF - WG) * (1 - (1 - fw) ** 1.4)
            if z <= z_vf:
                f = (z - ring_top) / (z_vf - ring_top)
                x, a, w = sd * (0.5 + (x_face - 0.5) * f), 0.0, 3.0 + (WF - 3.0) * _smooth01(f ** 0.8)
            elif z <= z_tw1:
                x, a, w = sd * x_face, 0.0, w_fan
            elif z <= z_tw0:
                f = (z - z_tw1) / (z_tw0 - z_tw1)
                x = sd * (x_face + (xs - x_face) * _smooth01(f))
                a, w = _smooth01(f), w_fan
            else:
                x, a, w = sd * xs, 1.0, WG
            pleat = max(0.0, min(1.0, (z - z_tw1) / (z_tw0 - z_tw1 + 4.0)))
            pts.append((X + x, z, a, w, pleat, sd))
        return pts

    left = leg(-1)
    path = list(left)
    for j in range(1, 10):                           # round fold over the hook's side into the channel
        ang = math.pi - (math.pi / 2) * j / 9
        path.append((X - xin + R_C * math.cos(ang), z_corner + R_C * math.sin(ang), 1.0, WG, 1.0, 0))
    for j in range(1, 8):
        path.append((X - xin + 2 * xin * j / 8, zc, 1.0, WG, 1.0, 0))
    path.append((X + xin, zc, 1.0, WG, 1.0, 0))
    for j in range(8, -1, -1):
        ang = math.pi - (math.pi / 2) * j / 9
        path.append((X + xin - R_C * math.cos(ang), z_corner + R_C * math.sin(ang), 1.0, WG, 1.0, 0))
    path += [(2 * X - x, z, a, w, pl, -sd) for (x, z, a, w, pl, sd) in reversed(left)]
    clean = [path[0]]
    for q in path[1:]:
        if abs(q[0] - clean[-1][0]) + abs(q[1] - clean[-1][1]) > 1e-4:
            clean.append(q)
    path = clean
    from mathutils import Matrix
    bm = bmesh.new()
    rows = []
    n = len(path)
    for i, (x, z, a, w, pl, sd) in enumerate(path):
        p0, p1 = path[max(0, i - 1)], path[min(n - 1, i + 1)]
        tx, tz = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(tx, tz) or 1.0
        T = Vector((tx / L, 0.0, tz / L))
        w_plane = Vector((-T.z, 0.0, T.x))
        if w_plane.x < 0:
            w_plane = -w_plane
        Wv = (w_plane * (1 - a) + Vector((0.0, 1.0, 0.0)) * a).normalized()
        if sd != 0 and a < 1.0:                        # a little hang twist on the face-on legs
            tw = math.radians(6.0) * sd * (1 if idx % 2 else -1) * (1 - a)
            Wv = (Matrix.Rotation(tw, 3, T) @ Wv).normalized()
        Nv = T.cross(Wv).normalized()
        if Nv.y > 0 or (abs(Nv.y) < 1e-6 and Nv.z < 0):
            Nv = -Nv
        # legs' depth: left leg 1.0 mm in front of the right one where they overlap face-on; centred in the channel
        y_leg = Y_RIB + (-1.0 if sd < 0 else 1.0 if sd > 0 else 0.0) * (1 - a)
        c = Vector((x, y_leg, z))
        sec = []
        for j in range(m):
            u = j / (m - 1) - 0.5
            off = Wv * (u * w)
            if sd == 0:                                # in the channel: cup to the round floor
                yy = min(abs(u * w), CH_R - 0.05)
                off += Vector((0.0, 0.0, CH_R - math.sqrt(CH_R ** 2 - yy ** 2) + 0.6))   # pleats stay above the floor
            # gathered pleats where the ribbon is bunched, a soft fabric cup where it is flat
            off += Nv * (pl * 0.55 * math.sin(u * math.pi * 4.0 + idx) + (1 - pl) * 0.25 * (1 - (2 * u) ** 2))
            sec.append((bm.verts.new((c + off + Nv * th / 2) * MM), bm.verts.new((c + off - Nv * th / 2) * MM)))
        rows.append(sec)
    for i in range(n - 1):
        A, B = rows[i], rows[i + 1]
        for j in range(m - 1):
            bm.faces.new((A[j][0], A[j + 1][0], B[j + 1][0], B[j][0]))
            bm.faces.new((A[j][1], B[j][1], B[j + 1][1], A[j + 1][1]))
        bm.faces.new((A[0][0], B[0][0], B[0][1], A[0][1]))
        bm.faces.new((A[m - 1][1], B[m - 1][1], B[m - 1][0], A[m - 1][0]))
    for sec in (rows[0], rows[-1]):
        bm.faces.new([v[0] for v in sec] + [v[1] for v in reversed(sec)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def rebuild_engraved(root, gj, name, prefix, depth):
    p = next(q for q in gj["parts"] if q["name"] == name)
    old = next(o for o in root.children if o.name.split(".")[0] == name)
    base_mat = next(m for m in old.data.materials if m and m.name.startswith(prefix))
    eng_mat = next(m for m in old.data.materials if m and m.name.startswith("engrave"))
    mw = old.matrix_world.copy()
    props = {k: old[k] for k in old.keys()}
    bpy.data.objects.remove(old, do_unlink=True)
    t = p["t"]
    o = BB.solid_from_geojson(name, p["shape"], t)
    o.data.materials.append(base_mat)
    BB.boolean_cut(o, p["engrave"], t - depth, 2 * depth, eng_mat)
    o.parent = root
    o.matrix_world = mw
    for k, v in props.items():
        o[k] = v
    return o


def build_props(root, relief):
    X0 = -W / 2
    mats = {k: BB.plain(f"medal_{k}", c, rough=0.22, metal=1.0) for k, c in METAL.items()}
    # antiqued field: darker, satin, so the polished rim / laurel / icon read as relief
    field = {k: BB.plain(f"medal_{k}_field", tuple(v * 0.42 for v in c), rough=0.62, metal=1.0)
             for k, c in METAL.items()}
    made = []
    uc = (CH_U0 + CH_U1) / 2
    floor_top = CH_FLOOR_C - math.sqrt(CH_R ** 2 - 0.8 ** 2)          # floor height at u = uc +- 0.8
    for i, x in enumerate(HOOK_XS):
        X = X0 + x
        k = i + 1
        rib = BB.plain(f"ribbon_{k}", desat(RIBBON[i], 0.45 if i in (0, 3) else 0.30), rough=0.72)
        metal = mats[ORDER[i]]
        # one continuous ribbon: left strand up from the jump ring, over the hook's round channel floor (cupped to
        # the floor, turned edge-on to fit the 6 mm channel), down the right strand. Clear of the hook everywhere.
        ring_top = floor_top + 0.5 - RIB_LEN[i]
        made.append(link(ribbon_sweep(f"customers_own_ribbon_{k}", X, floor_top, ring_top, i), root, rib))
        r = relief["radius"]
        jr = torus(f"customers_own_medal_loop_{k}", 2.6, 0.65)
        jr.location = Vector((X, Y_RIB - 0.3, ring_top - 1.6)) * MM
        jr.rotation_euler = (math.radians(90), 0, 0)
        made.append(link(jr, root, metal))
        zc = ring_top - 3.6 - r
        disc = cylinder_y(f"customers_own_medal_{k}", r, 2.6)
        disc.location = Vector((X, Y_RIB - 0.3, zc)) * MM
        made.append(link(disc, root, field[ORDER[i]]))
        bail = cylinder_y(f"customers_own_medal_bail_{k}", 1.6, 2.0, 24)
        bail.location = Vector((X, Y_RIB - 0.3, zc + r + 0.6)) * MM
        made.append(link(bail, root, metal))
        face_y = Y_RIB - 0.3 - 1.3
        for nm, tm, h in (("rim", relief["rim"], 0.85), ("laurel", relief["laurel"], 0.55),
                          ("icon", relief["icons"][i], 0.80)):
            o = BB.solid_from_geojson(f"customers_own_medal_{nm}_{k}", tm, h)
            o.location = Vector((X, face_y, zc)) * MM
            o.rotation_euler = (math.radians(90), 0, 0)
            made.append(link(o, root, metal))
    return made


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    gj = json.load(open(os.path.join(OUT, f"{SLUG}.geometry.json"), encoding="utf-8"))
    relief = json.load(open(os.path.join(OUT, "props_relief.json"), encoding="utf-8"))
    root = bpy.data.objects[SLUG]
    for o in list(root.children_recursive):
        if o.name.startswith("customers_own_"):
            bpy.data.objects.remove(o, do_unlink=True)
    rebuild_engraved(root, gj, "header", "walnut", ENGRAVE_DEPTH)
    rebuild_engraved(root, gj, "book", "birch", BOOK_ENGRAVE_DEPTH)
    n = len(build_props(root, relief))
    bpy.context.view_layer.update()
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    print("MATERIALS", sorted({m.name for o in objs for m in o.data.materials if m}), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(OUT, f"{SLUG}.glb"))
    print(f"POST {SLUG}: engraving header {ENGRAVE_DEPTH} / book {BOOK_ENGRAVE_DEPTH} mm, {n} prop objects, GLB "
          f"{os.path.getsize(os.path.join(OUT, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


main()
