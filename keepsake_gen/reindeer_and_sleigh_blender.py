"""Grade step for reindeer-and-sleigh (run after run_kits.py + blender_build.py).

  python run_kits.py reindeer-and-sleigh
  blender -b --factory-startup --python blender_build.py -- --no-render reindeer-and-sleigh
  blender -b --factory-startup --python reindeer_and_sleigh_blender.py -- [--glb] [--preview] [--samples 64]

Opens 05_3D_Models/<slug>/<slug>.blend and gives the kit's stocks their real look (each one is a through-coloured
sheet, so the material is the same on faces and cut edges):
  * mirror_silver_3 (moon)      -> polished silver mirror, named "chrome_mirror" (studio_render keeps it)
  * acrylic_frost_3 (snow)      -> frosted (matte both sides) clear acrylic: transmissive, rough, faintly milky
  * brass (rods, ball chain)    -> polished brass
Then saves the .blend; --glb re-exports the web GLB, --preview renders <slug>_preview.png with the default scene.
Edits only this kit's files. Every output path is asserted inside the Keepsake root.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blender_build as BB  # noqa: E402  (shared, read only: used for setup_render / plain / export_glb)

SLUG = "reindeer-and-sleigh"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
_KROOT = os.path.normcase(os.path.abspath(ROOT))
assert os.path.normcase(os.path.abspath(OUT)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"


def grade(objs):
    chrome = BB.plain("chrome_mirror", (0.93, 0.93, 0.94), rough=0.035, metal=1.0)
    chrome.diffuse_color = (0.85, 0.85, 0.87, 1)
    frost = BB.plain("acrylic_frost_snow", (0.96, 0.97, 0.99), rough=0.55, trans=1.0)
    frost.diffuse_color = (0.93, 0.95, 0.97, 0.85)
    brass = BB.plain("brass_polished", (0.86, 0.66, 0.30), rough=0.16, metal=1.0)
    brass.diffuse_color = (0.80, 0.60, 0.25, 1)
    n = {"chrome": 0, "frost": 0, "brass": 0}
    for o in objs:
        m = str(o.get("material", ""))
        for slot in o.material_slots:
            if not slot.material:
                continue
            nm = slot.material.name
            if m == "mirror_silver_3" and nm.startswith("brushed_alu"):
                slot.material = chrome
                n["chrome"] += 1
            elif m == "acrylic_frost_3" and nm.startswith("acrylic_frost"):
                slot.material = frost
                n["frost"] += 1
            elif o.get("component") and nm.startswith("brass"):
                slot.material = brass
                o["material"] = "brass"
                n["brass"] += 1
    return n


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = grade(objs)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    msg = f"GRADED {SLUG}: {n}"
    if "--preview" in argv:
        bpy.context.scene.render.filepath = os.path.join(OUT, f"{SLUG}_preview.png")
        bpy.ops.render.render(write_still=True)
        msg += ", preview rendered"
    if "--glb" in argv:
        path = os.path.join(OUT, f"{SLUG}.glb")
        BB.export_glb(objs, root, path)
        msg += f", GLB {os.path.getsize(path) / 1e6:.2f} MB"
    print(msg, flush=True)


main()
