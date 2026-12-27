"""Slug-specific Blender post-step for gymnast-level-hanger: colours the display-prop ribbons and medals.

blender_build.py only knows its own material keys, so the prop ribbons (ribbon_1 ...) and medals (medal_gold,
medal_silver) fall back to black. After blender_build.py has built the .blend, run:

  blender -b --factory-startup --python gymnast_level_hanger_blender.py -- --samples 64

It gives the props their colours (render + GLB base colours), flat-shades the medal faces, re-renders the
preview, saves the .blend and re-exports the Draco GLB exactly as blender_build.export_glb does.
The medals and ribbons are the customer's own (not in the kit). Same method as race_medal_bib_pr_hanger_blender.py.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blender_build as BB  # noqa: E402  (argv after -- is parsed there: --samples / --res)

SLUG = "gymnast-level-hanger"
OUT = os.path.join(BB.MODELS, SLUG)
# concept ribbons, left to right: purple, pink, teal, royal blue, red, lavender (linear RGB)
RIBBON = {"1": (0.20, 0.02, 0.42), "2": (0.85, 0.07, 0.30), "3": (0.0, 0.45, 0.42),
          "4": (0.01, 0.03, 0.45), "5": (0.55, 0.005, 0.02), "6": (0.50, 0.38, 0.78)}
MEDAL = {"1": "gold", "2": "silver", "3": "gold", "4": "silver", "5": "gold", "6": "silver"}


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    mats = {
        "silver": BB.plain("medal_silver", (0.78, 0.78, 0.80), rough=0.3, metal=1.0),
        "gold": BB.plain("medal_gold", (0.88, 0.66, 0.26), rough=0.3, metal=1.0),
    }
    rib = {k: BB.plain(f"ribbon_{k}", c, rough=0.7) for k, c in RIBBON.items()}
    n = 0
    for o in objs:
        nm = o.name.split(".")[0]
        if not nm.startswith("customers_own_"):
            continue
        idx = nm.rsplit("_", 1)[1]
        o.data.materials.clear()
        if "ribbon" in nm:
            o.data.materials.append(rib[idx])
        else:
            o.data.materials.append(mats[MEDAL[idx]])
            if nm.startswith("customers_own_medal_") and "rim" not in nm and "loop" not in nm:
                for f in o.data.polygons:
                    f.use_smooth = len(f.vertices) == 4      # side smooth, flat faces flat
        n += 1
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(OUT, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(OUT, f"{SLUG}.glb"))
    print(f"POST {SLUG}: {n} prop objects coloured, GLB "
          f"{os.path.getsize(os.path.join(OUT, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


main()
