"""Slug-specific Blender post-step for service-plaque: flat coin and screw-head faces.

blender_build.py smooth-shades every cylinder, which makes the flat challenge coin (a display prop,
customer-supplied) look like a ball. After blender_build.py has built
05_3D_Models/service-plaque/service-plaque.blend, run:

  blender -b --factory-startup --python service_plaque_blender.py -- --samples 64

It flat-shades the cylinder caps (keeps the rims smooth), re-renders the preview, saves the .blend
and re-exports the Draco GLB exactly as blender_build.export_glb does.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blender_build as BB  # noqa: E402

SLUG = "service-plaque"
OUT = os.path.join(BB.MODELS, SLUG)


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = 0
    for o in objs:
        if o.name.startswith(("challenge_coin", "brass_screw")):
            for f in o.data.polygons:
                f.use_smooth = len(f.vertices) == 4
            n += 1
    bpy.context.scene.render.filepath = os.path.join(OUT, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(OUT, f"{SLUG}.glb"))
    print(f"POST {SLUG}: {n} cylinders flat-capped, GLB "
          f"{os.path.getsize(os.path.join(OUT, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


main()
