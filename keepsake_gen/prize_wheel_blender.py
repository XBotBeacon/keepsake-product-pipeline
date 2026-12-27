"""Slug-specific Blender post-step for prize-wheel (FIX 2026-10-29): true UV-print colours.

The segment colours are UV printed on one white acrylic disc. blender_build has no jewel-tone
render keys, so kit_prize_wheel.py gives each colour separation a stand-in key and names the
overlay objects '<part>_print_<tag>'. After

  blender -b --factory-startup --python blender_build.py -- --samples 64 prize-wheel

run

  blender -b --factory-startup --python prize_wheel_blender.py -- --samples 64

It opens the .blend, gives each print overlay its print colour (the hex values in
kit_prize_wheel.PRINT_COLOURS, slightly glossy like a UV ink with gloss varnish), re-renders the
preview, saves the .blend and re-exports the Draco GLB exactly as blender_build does.
Colour only: no geometry changes.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blender_build as BB  # noqa: E402  (argv after -- is parsed there: --samples / --res)

SLUG = "prize-wheel"
OUT = os.path.join(BB.MODELS, SLUG)
# print colours (sRGB hex, as in kit_prize_wheel.PRINT_COLOURS / TEXT_DARK)
HEX = {"cream": "#EFE4CC", "amber": "#E3A008", "emerald": "#1E7B3A", "peach": "#F0A08A",
       "ruby": "#A3122A", "sapphire": "#1F4FA0", "amethyst": "#6A3FB5", "orange": "#E0561B",
       "text": "#4A2A17"}


def lin(h):
    def c(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    h = h.lstrip("#")
    return tuple(c(int(h[i:i + 2], 16)) for i in (0, 2, 4))


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    BB.setup_render()
    mats = {t: BB.plain(f"uv_print_{t}", lin(h), rough=0.18, coat=0.3) for t, h in HEX.items()}
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = 0
    for o in objs:
        if "_print_" not in o.name:
            continue
        tag = o.name.rsplit("_print_", 1)[1].split(".")[0]
        if tag in mats:
            for slot in o.material_slots:
                slot.material = mats[tag]
            n += 1
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(OUT, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(OUT, f"{SLUG}.glb"))
    print(f"COLOURED {SLUG}: {n} print overlays, GLB "
          f"{os.path.getsize(os.path.join(OUT, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


main()

