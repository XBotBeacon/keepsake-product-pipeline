"""Slug-specific Blender post-step for academic-medal-hanger. Run after blender_build.py has built the .blend
and academic_medal_hanger_props.py has written props_relief.json:

  blender -b --factory-startup --python academic_medal_hanger_blender.py

1. Rebuilds the walnut header with a real engraving recess 0.7 mm deep (blender_build cuts 0.4 mm), same
   shape / pose / materials, so the type and the book catch the raking light.
2. Builds the display props: 7 medals (30 mm, gold / silver / bronze) with a raised rim, a laurel ring and one
   generic academic icon each, on jump rings, hung on V-loop ribbons over the hooks. No ribbon geometry passes
   through a hook. Props are the customer's own (NOT in the kit or the BOM), named customers_own_*.
3. Saves the .blend and re-exports the Draco GLB exactly as blender_build.export_glb does.
The studio renders are made by academic_medal_hanger_studio.py (never saves).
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

SLUG = "academic-medal-hanger"
ROOT = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
OUT = os.path.join(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand", "05_3D_Models", SLUG)
assert os.path.normcase(os.path.abspath(OUT)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"
MM = 0.001
ENGRAVE_DEPTH = 0.7

# kit geometry (mirrors kit_academic_medal_hanger.py)
W, TB = 230.0, 6.0
HOOK_XS = [W / 2 + (i - 3) * 32.0 for i in range(7)]
CH_U0, CH_U1, CH_FLOOR_C, CH_R = 10.0, 16.0, 7.0, 3.0      # hook channel (u from the wall), round floor centre v

# concept ribbons, left to right: royal blue, maroon, green, purple, red, navy, gold-yellow (linear RGB)
RIBBON = [(0.010, 0.025, 0.26), (0.17, 0.010, 0.022), (0.010, 0.095, 0.035), (0.11, 0.015, 0.22),
          (0.40, 0.010, 0.012), (0.006, 0.009, 0.085), (0.62, 0.38, 0.015)]
ORDER = ["gold", "silver", "bronze", "gold", "silver", "bronze", "gold"]
METAL = {"gold": (0.80, 0.58, 0.22), "silver": (0.70, 0.70, 0.71), "bronze": (0.55, 0.30, 0.14)}
RIB_LEN = [30.0, 34.0, 29.0, 33.0, 30.0, 35.0, 29.0]       # ribbon drop below the hook floor (mm)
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


def rebuild_header(root, gj):
    p = next(q for q in gj["parts"] if q["name"] == "header")
    old = next(o for o in root.children if o.name.split(".")[0] == "header")
    base_mat = next(m for m in old.data.materials if m and m.name.startswith("walnut"))
    eng_mat = next(m for m in old.data.materials if m and m.name.startswith("engrave"))
    mw = old.matrix_world.copy()
    props = {k: old[k] for k in old.keys()}
    bpy.data.objects.remove(old, do_unlink=True)
    t = p["t"]
    o = BB.solid_from_geojson("header", p["shape"], t)
    o.data.materials.append(base_mat)
    BB.boolean_cut(o, p["engrave"], t - ENGRAVE_DEPTH, 2 * ENGRAVE_DEPTH, eng_mat)
    o.parent = root
    o.matrix_world = mw
    for k, v in props.items():
        o[k] = v
    return o


def build_props(root, relief):
    X0 = -W / 2
    mats = {k: BB.plain(f"medal_{k}", c, rough=0.22, metal=1.0) for k, c in METAL.items()}
    # antiqued field: darker, satin, so the polished rim / laurel / icon read as relief
    field = {k: BB.plain(f"medal_{k}_field", tuple(v * 0.55 for v in c), rough=0.55, metal=1.0)
             for k, c in METAL.items()}
    made = []
    uc = (CH_U0 + CH_U1) / 2
    floor_top = CH_FLOOR_C - math.sqrt(CH_R ** 2 - 0.8 ** 2)          # floor height at u = uc +- 0.8
    for i, x in enumerate(HOOK_XS):
        X = X0 + x
        k = i + 1
        rib = BB.plain(f"ribbon_{k}", RIBBON[i], rough=0.78)
        metal = mats[ORDER[i]]
        # bight: the folded ribbon resting on the round channel floor, between the back leg and the lip
        made.append(link(box(f"customers_own_ribbon_bight_{k}", X - 10.0, X + 10.0, -(uc + 0.8), -(uc - 0.8),
                             floor_top + 0.15, floor_top + 0.85), root, rib))
        top = floor_top + 0.5
        ring_top = top - RIB_LEN[i]
        # two strands in a V, each just outside the hook's thickness at the top, meeting at the jump ring
        for side, dy in ((-1, 0.0), (1, -0.7)):
            xi0, xo0 = X + side * 3.9, X + side * 10.6
            xi1, xo1 = X + side * 0.2, X + side * 4.4
            y = Y_RIB + 0.6 + dy
            made.append(link(quad_strip(f"customers_own_ribbon_{'L' if side < 0 else 'R'}_{k}",
                                        [(xi1, y, ring_top), (xo1, y, ring_top), (xo0, y, top), (xi0, y, top)],
                                        0.55), root, rib))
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
        for nm, tm, h in (("rim", relief["rim"], 0.75), ("laurel", relief["laurel"], 0.45),
                          ("icon", relief["icons"][i], 0.65)):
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
    rebuild_header(root, gj)
    n = len(build_props(root, relief))
    bpy.context.view_layer.update()
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    print("MATERIALS", sorted({m.name for o in objs for m in o.data.materials if m}), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(OUT, f"{SLUG}.glb"))
    print(f"POST {SLUG}: header engraving {ENGRAVE_DEPTH} mm, {n} prop objects, GLB "
          f"{os.path.getsize(os.path.join(OUT, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


main()
