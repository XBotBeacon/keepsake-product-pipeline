"""Slug-specific Blender post-step for medal-hanger: display-prop medals and the gold sun.

blender_build.py smooth-shades every cylinder, which makes the flat display-prop medals look like
bowls, and its gold-mirror material renders the small sun almost black in the studio light. After
blender_build.py has built 05_3D_Models/medal-hanger/medal-hanger.blend, run:

  blender -b --factory-startup --python medal_hanger_blender.py -- --samples 64

It flat-shades the medal faces (keeps the rims smooth), gives the sun a brighter polished-gold
render material (render only; the part is still gold mirror acrylic), re-renders the preview, saves
the .blend and re-exports the Draco GLB exactly as blender_build.export_glb does.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blender_build as BB  # noqa: E402  (argv after -- is parsed there: --samples / --res)

SLUG = "medal-hanger"
OUT = os.path.join(BB.MODELS, SLUG)


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    gold = BB.plain("sun_polished_gold", (0.98, 0.76, 0.34), rough=0.42, metal=0.55)
    n_med = n_sun = 0
    for o in objs:
        if o.name.startswith("prop_medal_") and not o.name.startswith("prop_medal_rim"):
            for f in o.data.polygons:
                f.use_smooth = len(f.vertices) == 4      # side quads smooth, the two flat caps flat
            n_med += 1
        elif o.name.startswith("sun"):
            for slot in o.material_slots:
                if slot.material and not slot.material.name.startswith("engrave"):
                    slot.material = gold
            n_sun += 1
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(OUT, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(OUT, f"{SLUG}.glb"))
    print(f"POST {SLUG}: {n_med} medals flat-shaded, {n_sun} sun object(s), GLB "
          f"{os.path.getsize(os.path.join(OUT, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


main()
