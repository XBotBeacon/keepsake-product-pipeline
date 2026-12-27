"""Grade step for kit_sport_hero_trophy.py (run after blender_build.py):
    blender -b --factory-startup --python sport_hero_trophy_blender.py [-- --glb]
Gives the translucent-blue acrylic parts their own transparent blue material (named "acrylic_blue..." so
studio_render keeps the tint), saves the .blend. With --glb it also re-exports the web GLB.
Edits only this kit's files.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SLUG = "sport-hero-trophy"
ROOT = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
OUT = os.path.join(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand", "05_3D_Models", SLUG)
assert os.path.normcase(os.path.abspath(OUT)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"
_argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
GLB = "--glb" in _argv
sys.argv = [sys.argv[0], "--", "--no-render", "__none__"]
import blender_build as BB  # noqa: E402


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    # same stock and tint as the bass anchor (kit_fishing_trophy: acrylic_blue_3, "Cast acrylic, translucent blue
    # 3 mm (Ponoko stock colour)"), rendered as tinted transparent cast acrylic: transmission 0.95, no diffuse body
    blue = BB.plain("acrylic_blue", (0.05, 0.36, 0.90), rough=0.03, trans=0.95)
    blue.diffuse_color = (0.10, 0.40, 0.90, 0.6)
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = 0
    for o in objs:
        if o.get("material") == "acrylic_blue_3":
            for slot in o.material_slots:
                if slot.material and slot.material.name.startswith("acrylic_clear"):
                    slot.material = blue
                    n += 1
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    if GLB:
        BB.export_glb(objs, root, os.path.join(OUT, f"{SLUG}.glb"))
    print(f"GRADED {SLUG}: {n} blue slots, glb={GLB}", flush=True)


main()
