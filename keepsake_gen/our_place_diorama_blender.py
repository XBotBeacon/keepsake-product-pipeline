"""Grade step for our-place-diorama (run after run_kits.py + blender_build.py).

  python run_kits.py our-place-diorama
  blender -b --factory-startup --python blender_build.py -- --no-render our-place-diorama
  blender -b --factory-startup --python our_place_diorama_blender.py -- [--glb] [--preview] [--samples 64]

Opens 05_3D_Models/<slug>/<slug>.blend and gives the kit's stocks their real look. Every sheet is through-coloured,
so each material is the same on faces and cut edges:
  * acrylic_blue_3  -> translucent blue cast acrylic (transmission 0.88, the fishing-trophy anchor's blue)
  * acrylic_opal_3 / acrylic_opal_6 -> satin opal white (glTF has no subsurface: an opaque satin white, as the
    pumpkin kit)
  * brass bands -> polished brass
Then saves the .blend; --glb re-exports the web GLB, --preview renders <slug>_preview.png.
Edits only this kit's files. Every output path is asserted inside the Keepsake root.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blender_build as BB  # noqa: E402  (shared, read only)

SLUG = "our-place-diorama"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
_KROOT = os.path.normcase(os.path.abspath(ROOT))
assert os.path.normcase(os.path.abspath(OUT)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"
OPAL = (0.92, 0.92, 0.90)


def grade(objs):
    blue = BB.plain("acrylic_blue", (0.05, 0.36, 0.90), rough=0.04, trans=0.88)
    blue.diffuse_color = (0.10, 0.40, 0.90, 1)
    opal = BB.plain("acrylic_opal", OPAL, rough=0.45)
    opal.diffuse_color = (*OPAL, 1)
    brass = BB.plain("brass_polished", (0.86, 0.66, 0.30), rough=0.16, metal=1.0)
    brass.diffuse_color = (0.80, 0.60, 0.25, 1)
    frost = BB.plain("acrylic_opal_engrave_frost", (0.95, 0.95, 0.94), rough=0.9)   # white-on-white (rule 15)
    frost.diffuse_color = (0.95, 0.95, 0.94, 1)
    n = {"blue": 0, "opal": 0, "brass": 0, "opal_frost": 0}
    for o in objs:
        m = str(o.get("material", ""))
        for slot in o.material_slots:
            if not slot.material:
                continue
            nm = slot.material.name
            if nm.startswith("engrave"):
                if m in ("acrylic_opal_3", "acrylic_opal_6"):
                    slot.material = frost
                    n["opal_frost"] += 1
                continue
            if m == "acrylic_blue_3":
                slot.material = blue
                n["blue"] += 1
            elif m in ("acrylic_opal_3", "acrylic_opal_6"):
                slot.material = opal
                n["opal"] += 1
            elif m == "brass_ring_tube" or (o.get("component") and o.name.startswith("rod_")):
                slot.material = brass
                n["brass"] += 1
    return n


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    BB.setup_render()
    if "--samples" in argv:
        bpy.context.scene.cycles.samples = int(argv[argv.index("--samples") + 1])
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
