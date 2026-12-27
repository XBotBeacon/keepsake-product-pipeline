"""Slug-specific Blender post-step for topo-trophy (rebuild 2026-10-28): true wood tones.
(Old per-band stain version: _replaced/topo_trophy_blender_pre_rebuild.py.)

The kit's whole look is the contrast of dark walnut cliffs and pale birch terraces.
blender_build's shared walnut renders as a mid tan in this lighting, so after

  blender -b --factory-startup --python blender_build.py -- --samples 64 topo-trophy

run

  blender -b --factory-startup --python topo_trophy_blender.py -- --samples 64

It opens the .blend, gives every walnut part a darker solid-walnut tone and every birch
part a Baltic-birch cream (linear RGB), re-renders the preview, saves the .blend and
re-exports the Draco GLB exactly as blender_build does. Colour only: no geometry changes.
"""
import glob
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blender_build as BB  # noqa: E402  (argv after -- is parsed there: --samples / --res)

SLUG = "topo-trophy"
OUT = os.path.join(BB.MODELS, SLUG)
WALNUT = ((0.115, 0.047, 0.022), (0.048, 0.020, 0.010))
BIRCH = ((0.76, 0.58, 0.36), (0.62, 0.45, 0.26))


def main():
    for f in glob.glob(os.path.join(BB.TEX_DIR, "topo_*.jpg")):
        os.remove(f)                      # this slug's baked textures are re-made every run
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    BB.setup_render()
    wal = BB.wood("topo_walnut", *WALNUT, rough=0.5, coat=0.08)
    bir = BB.wood("topo_birch", *BIRCH, scale=1.3, rough=0.6, coat=0.05)
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = 0
    for o in objs:
        for slot in o.material_slots:
            name = slot.material.name if slot.material else ""
            if name.startswith("walnut"):
                slot.material = wal
                n += 1
            elif name.startswith("birch"):
                slot.material = bir
                n += 1
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(OUT, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(OUT, f"{SLUG}.glb"))
    print(f"COLOURED {SLUG}: {n} slots, GLB "
          f"{os.path.getsize(os.path.join(OUT, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


main()
