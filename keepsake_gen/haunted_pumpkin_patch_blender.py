"""Grade step for haunted-pumpkin-patch (run after run_kits.py + blender_build.py).

  python run_kits.py haunted-pumpkin-patch
  blender -b --factory-startup --python blender_build.py -- --no-render haunted-pumpkin-patch
  blender -b --factory-startup --python haunted_pumpkin_patch_blender.py -- [--glb] [--preview] [--samples 64]

Opens 05_3D_Models/<slug>/<slug>.blend and gives the kit's stocks their real look. Every sheet is through-coloured,
so each material is the same on faces and cut edges. The acrylic values are the studio's own (studio_render
mat_acrylic): the same in the studio renders, this preview and the GLB.
  * acrylic_frost_3  -> "acrylic_frost": frosted clear, full transmission, roughness 0.35, IOR 1.49
                        (base colour 0.35 c + 0.65 of the frost colour, as studio_render does)
  * the LED tealight  -> warm white plastic body + an emissive flicker bulb ("led_glow"): the only light source in the
                        kit; it is in the parts list and costed (EXTRAS)
  * brass rods        -> polished brass
Then saves the .blend; --glb re-exports the web GLB, --preview renders <slug>_preview.png.
Edits only this kit's files. Every output path is asserted inside the Keepsake root.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blender_build as BB  # noqa: E402  (shared, read only: used for setup_render / plain / export_glb)

SLUG = "haunted-pumpkin-patch"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
_KROOT = os.path.normcase(os.path.abspath(ROOT))
assert os.path.normcase(os.path.abspath(OUT)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"
OPAL = (0.92, 0.92, 0.90)
LED_STRENGTH = float(os.environ.get("HPP_LED", "60"))     # W/m2 on the bulb surface (flicker LED, warm 2000 K)


def led_material():
    m = bpy.data.materials.new("led_glow")
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (1.0, 0.62, 0.25, 1)
    b.inputs["Emission Color"].default_value = (1.0, 0.52, 0.16, 1)
    b.inputs["Emission Strength"].default_value = LED_STRENGTH
    b.inputs["Roughness"].default_value = 0.5
    m.diffuse_color = (1.0, 0.6, 0.25, 1)
    return m


def grade(objs):
    white = BB.plain("acrylic_white_ghost", (0.86, 0.86, 0.84), rough=0.18, coat=0.35)
    white.diffuse_color = (0.86, 0.86, 0.84, 1)
    # satin opal white (LED-diffusing) acrylic: glTF has no subsurface, so a white satin surface is the nearest
    frost = BB.plain("acrylic_opal", OPAL, rough=0.45)
    frost.diffuse_color = (*OPAL, 1)
    brass = BB.plain("brass_polished", (0.86, 0.66, 0.30), rough=0.16, metal=1.0)
    brass.diffuse_color = (0.80, 0.60, 0.25, 1)
    body = BB.plain("tealight_plastic", (0.85, 0.83, 0.78), rough=0.45)
    glow = led_material()
    n = {"white": 0, "frost": 0, "brass": 0, "led": 0}
    for o in objs:
        m = str(o.get("material", ""))
        for slot in o.material_slots:
            if not slot.material:
                continue
            nm = slot.material.name
            if m == "acrylic_white_3" and nm.startswith("cream"):
                slot.material = white
                n["white"] += 1
            elif m == "acrylic_opal_3" and nm.startswith("acrylic"):
                slot.material = frost
                n["frost"] += 1
            elif o.get("component") and o.name.startswith(("ghost_rod", "bat_pin")):
                slot.material = brass
                n["brass"] += 1
            elif o.get("component") and o.name.startswith("led_tealight"):
                slot.material = body
                n["led"] += 1
            elif o.get("component") and o.name.startswith("led_flame"):
                slot.material = glow
                n["led"] += 1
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
