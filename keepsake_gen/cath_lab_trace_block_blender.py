"""Grade for kit_cath_lab_trace_block.py (Blender side only). Run after blender_build.py:
    blender -b --factory-startup --python cath_lab_trace_block_blender.py
Sets this kit's gold mirror to a bright yellow mirror (metallic 1, roughness 0.05) in ITS OWN .blend only and saves it,
so `blender_build.py --glb-only cath-lab-trace-block` re-exports the GLB with it. Material names keep the house
prefixes (birch, gold_mirror, engrave_burn) so studio_render's rematerial picks them up.
"""
import os

import bpy

SLUG = "cath-lab-trace-block"
ROOT_ABS = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
OUT = os.path.join(ROOT_ABS, "05_3D_Models", SLUG)
_ROOT = os.path.normcase(os.path.abspath(ROOT_ABS))
assert os.path.normcase(os.path.abspath(OUT)).startswith(_ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"

blend = os.path.join(OUT, f"{SLUG}.blend")
bpy.ops.wm.open_mainfile(filepath=blend)
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    b = m.node_tree.nodes.get("Principled BSDF")
    if b is None:
        continue
    if m.name.startswith("gold_mirror"):
        b.inputs["Base Color"].default_value = (1.0, 0.78, 0.18, 1)
        b.inputs["Metallic"].default_value = 1.0
        b.inputs["Roughness"].default_value = 0.05
        m.diffuse_color = (1.0, 0.78, 0.18, 1)
print("MATERIALS", sorted(m.name for m in bpy.data.materials), flush=True)
bpy.ops.wm.save_mainfile(filepath=blend)
print("GRADED", blend, flush=True)
