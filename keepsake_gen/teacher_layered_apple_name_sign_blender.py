"""Slug-specific Blender post-step for teacher-layered-apple-name-sign.

blender_build.py has no coloured acrylics, and its birch engraving colour is a light tan. After
`blender_build.py --no-render teacher-layered-apple-name-sign`, run:

  blender -b --factory-startup --python teacher_layered_apple_name_sign_blender.py -- --samples 64

It gives the apple and the leaf glossy red / green cast-acrylic render materials, darkens the engraving on
the birch board (the concept's deep laser burn), drops the camera a little lower (the concept's near-eye-level
desk view), re-renders the preview, saves the .blend and re-exports the Draco GLB as blender_build.export_glb does.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blender_build as BB  # noqa: E402  (argv after -- is parsed there: --samples / --res)

SLUG = "teacher-layered-apple-name-sign"
OUT = os.path.join(BB.MODELS, SLUG)


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    red = BB.plain("acrylic_red_gloss", (0.22, 0.0015, 0.004), rough=0.05, coat=0.25)
    green = BB.plain("acrylic_green_gloss", (0.008, 0.09, 0.02), rough=0.05, coat=0.25)
    burn = BB.plain("engrave_burn_deep", (0.022, 0.011, 0.005), rough=0.9)
    n = 0
    for o in objs:
        base = o.name.split(".")[0]
        if base in ("apple", "leaf"):
            for slot in o.material_slots:
                slot.material = red if base == "apple" else green
            n += 1
        elif base == "board":
            for slot in o.material_slots:
                if slot.material and slot.material.name.startswith("engrave"):
                    slot.material = burn
                    n += 1
    cam = bpy.context.scene.camera
    if cam is not None:                       # lower the view ~6 degrees around the model centre
        c = Vector((0.0, 0.0, 0.045))
        v = cam.location - c
        r = v.length
        az = math.atan2(v.x, -v.y)
        el = math.radians(8)
        cam.location = c + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * r
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(OUT, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(OUT, f"{SLUG}.glb"))
    print(f"POST {SLUG}: {n} slots recoloured, GLB "
          f"{os.path.getsize(os.path.join(OUT, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


main()
