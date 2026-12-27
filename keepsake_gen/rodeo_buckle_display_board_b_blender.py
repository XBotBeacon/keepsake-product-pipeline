"""Slug-specific Blender post-step for rodeo-buckle-display-board-b (approach copied from the academic-medal-hanger-b
post-step and golden_spike_layout_plaque_blender.py; never imported, nothing shared edited).
Run after blender_build.py has built the .blend and rodeo_buckle_display_board_b_props.py has written
props_relief.json:

  blender -b --factory-startup --python rodeo_buckle_display_board_b_blender.py

1. Rebuilds the walnut board and the 3 birch tags with a real engraving recess (0.7 mm name on the board, 0.6 mm on
   the tags; blender_build cuts 0.4 mm) and the rope SCORE lines as 0.5 mm wide, 0.45 mm deep charred grooves
   (blender_build: 0.3 mm), same shape / pose / materials (house prefixes walnut_* / birch_* / engrave_*).
2. Builds the display props: 3 western trophy buckles (100 x 76 mm cushion, silver with a twisted-rope rim, scroll
   relief, gold corner leaves and a generic centre figure: star in a ring, horseshoe, flower concho), each resting on
   its plate's face over the slot. No words, numbers, logos or association marks. Props are the customer's own
   (NOT in the kit or the BOM), named customers_own_*.
3. Saves the .blend and re-exports the Draco GLB exactly as blender_build.export_glb does.
The studio renders are made by rodeo_buckle_display_board_b_studio.py (never saves).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand\08_Tools\keepsake_gen"
sys.path.insert(0, HERE)
sys.argv = [sys.argv[0], "--", "--no-render", "__none__"]
import blender_build as BB  # noqa: E402

SLUG = "rodeo-buckle-display-board-b"
ROOT = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
OUT = os.path.join(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand", "05_3D_Models", SLUG)
assert os.path.normcase(os.path.abspath(OUT)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"
MM = 0.001
NAME_DEPTH, TAG_DEPTH, SCORE_DEPTH = 0.7, 0.6, 0.45

# kit geometry (mirrors kit_rodeo_buckle_display_board_b.py)
W = 420.0
COL_X = (W / 2 - 131.0, W / 2, W / 2 + 131.0)
PLATE_Z = 104.5
BUCKLE_DZ = 3.0                       # buckle centre above the plate centre (hangs from its hook in the slot)
Y_PLATE_FRONT = -(3.2 + 3.0 + 3.0)    # the buckle's back rests on the plate's face
BUCKLE_T = 2.6
RIM = ["gold", "silver", "gold"]
SILVER, GOLD = (0.80, 0.80, 0.79), (0.86, 0.63, 0.30)


def link(o, root, mat):
    o.data.materials.clear()
    o.data.materials.append(mat)
    o.parent = root
    o["component"] = True
    return o


def rebuild(root, gj, name, depth, score_depth=None):
    p = next(q for q in gj["parts"] if q["name"] == name)
    old = next(o for o in root.children if o.name.split(".")[0] == name)
    base_mat = next(m for m in old.data.materials if m and m.name.startswith(("walnut", "birch")))
    eng_mat = next((m for m in old.data.materials if m and m.name.startswith("engrave")), None)
    if eng_mat is None:
        eng_mat = BB.plain("engrave_dark_rbdb", (0.02, 0.01, 0.005), rough=0.9)
    mw = old.matrix_world.copy()
    props = {k: old[k] for k in old.keys()}
    bpy.data.objects.remove(old, do_unlink=True)
    t = p["t"]
    o = BB.solid_from_geojson(name, p["shape"], t)
    o.data.materials.append(base_mat)
    if p.get("engrave"):
        BB.boolean_cut(o, p["engrave"], t - depth, 2 * depth, eng_mat)
    if score_depth and p.get("grooves"):
        BB.boolean_cut(o, p["grooves"], t - score_depth, 2 * score_depth, eng_mat)
    o.parent = root
    o.matrix_world = mw
    for k, v in props.items():
        o[k] = v
    return o


def relief(name, tm, h, x, y_back, z, root, mat):
    """2D relief (local x, y in mm) standing in the wall plane, its back at y_back, extruded h mm toward -Y."""
    o = BB.solid_from_geojson(name, tm, h)
    o.location = Vector((x, y_back, z)) * MM
    o.rotation_euler = (math.radians(90), 0, 0)
    return link(o, root, mat)


def build_buckles(root, rel):
    silver = BB.plain("customers_own_silver", SILVER, rough=0.20, metal=1.0)
    field = BB.plain("customers_own_silver_field", tuple(v * 0.50 for v in SILVER), rough=0.48, metal=1.0)
    gold = BB.plain("customers_own_gold", GOLD, rough=0.20, metal=1.0)
    made = []
    for i, cx in enumerate(COL_X):
        k = i + 1
        z = PLATE_Z + BUCKLE_DZ
        yb = Y_PLATE_FRONT
        base = relief(f"customers_own_buckle_{k}", rel["plate"], BUCKLE_T, cx, yb, z, root, field)
        bv = base.modifiers.new("rolled_edge", "BEVEL")
        bv.width, bv.segments, bv.limit_method = 0.0011, 4, "ANGLE"
        made.append(base)
        yf = yb - BUCKLE_T
        rim_m = gold if RIM[i] == "gold" else silver
        made.append(relief(f"customers_own_buckle_rim_{k}", rel["rim"], 1.0, cx, yf, z, root, rim_m))
        made.append(relief(f"customers_own_buckle_border_{k}", rel["border"], 0.35, cx, yf, z, root, silver))
        made.append(relief(f"customers_own_buckle_scroll_{k}", rel["scroll"], 0.55, cx, yf, z, root, silver))
        made.append(relief(f"customers_own_buckle_corners_{k}", rel["corners"], 0.85, cx, yf, z, root, gold))
        made.append(relief(f"customers_own_buckle_boss_{k}", rel["figure_backs"][i], 0.45, cx, yf, z, root, silver))
        made.append(relief(f"customers_own_buckle_figure_{k}", rel["figures"][i], 1.1, cx, yf - 0.45, z, root, gold))
    return made


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    gj = json.load(open(os.path.join(OUT, f"{SLUG}.geometry.json"), encoding="utf-8"))
    rel = json.load(open(os.path.join(OUT, "props_relief.json"), encoding="utf-8"))
    root = bpy.data.objects[SLUG]
    for o in list(root.children_recursive):
        if o.name.startswith("customers_own_"):
            bpy.data.objects.remove(o, do_unlink=True)
    rebuild(root, gj, "board", NAME_DEPTH, SCORE_DEPTH)
    for k in (1, 2, 3):
        rebuild(root, gj, f"tag_{k}", TAG_DEPTH)
    n = len(build_buckles(root, rel))
    bpy.context.view_layer.update()
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    print("MATERIALS", sorted({m.name for o in objs for m in o.data.materials if m}), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(OUT, f"{SLUG}.glb"))
    print(f"POST {SLUG}: name {NAME_DEPTH} / tags {TAG_DEPTH} / score {SCORE_DEPTH} mm, {n} prop objects, GLB "
          f"{os.path.getsize(os.path.join(OUT, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


main()
