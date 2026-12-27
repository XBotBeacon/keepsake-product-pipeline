"""Re-export on-air-mic-sculpture.glb with the AMBER acrylic shown amber (FINISH pass).

blender -b --factory-startup --python on_air_mic_sculpture_glb.py

The shared blender_build.py has no amber acrylic material, so the kit's acrylic_amber_3 parts (waves, amber keys, ON AIR
letters) came out of the shared build as clear acrylic in the web GLB. This script opens the kit's own .blend (never
re-saved), gives exactly the parts whose kit material is acrylic_amber_3 an amber transparent acrylic material (same
plain() recipe as the shared builder, through-tinted amber), and re-exports the GLB with the shared builder's own
export_glb() (loaded in memory, blender_build.py is never edited). Nothing else changes.
"""
import os

import bpy

SLUG = "on-air-mic-sculpture"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
_KROOT = os.path.normcase(os.path.abspath(ROOT))
KG = os.path.join(ROOT, "08_Tools", "keepsake_gen")
MDIR = os.path.join(ROOT, "05_3D_Models", SLUG)
assert os.path.normcase(os.path.abspath(MDIR)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {MDIR}"

src = open(os.path.join(KG, "blender_build.py"), encoding="utf-8").read()
ns = {"__name__": "blender_build_oams", "__file__": os.path.join(KG, "blender_build.py")}
exec(compile(src, "blender_build.py", "exec"), ns)

bpy.ops.wm.open_mainfile(filepath=os.path.join(MDIR, f"{SLUG}.blend"))
ns["setup_render"]()
root = bpy.data.objects[SLUG]
objs = [o for o in root.children_recursive if o.type == "MESH"]
amber = ns["plain"]("acrylic_amber", (1.0, 0.50, 0.05), rough=0.02, trans=0.55)
n = 0
for o in objs:
    if o.get("material") == "acrylic_amber_3":
        for slot in o.material_slots:
            if slot.material is not None and slot.material.name.startswith("acrylic_clear"):
                slot.material = amber
                n += 1
print("AMBER slots", n, "objects", sorted({o.name.split(".")[0] for o in objs if o.get("material") == "acrylic_amber_3"}))
assert n > 0
out = os.path.join(MDIR, f"{SLUG}.glb")
assert os.path.normcase(os.path.abspath(out)).startswith(_KROOT + os.sep)
ns["export_glb"](objs, root, out)
print("GLB", out, round(os.path.getsize(out) / 1e6, 2), "MB")
# nothing is saved: no save_mainfile here
