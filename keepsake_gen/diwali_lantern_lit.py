"""Lit ("LED on, room dim") render of the diwali-lantern, from the .blend that fixkit_post.py saved.

  blender -b --factory-startup --python diwali_lantern_lit.py -- [--samples 96]

Writes 05_3D_Models/diwali-lantern/diwali-lantern_lit.png. The UV-printed panels become warm translucent
emitters driven by their own print texture (stand-in for the LED tealight shining through the frost layer), a
small warm point light sits at the tealight, and the studio lights are dimmed. The .blend is not saved, so the
GLB and the standard preview are untouched.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SLUG = "diwali-lantern"
OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 96

bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
sc = bpy.context.scene
sc.cycles.samples = SAMPLES

n = 0
for m in bpy.data.materials:
    if not m.name.startswith("uvprint_panel") or not m.use_nodes:
        continue
    nt = m.node_tree
    tex = next((x for x in nt.nodes if x.type == "TEX_IMAGE"), None)
    b = nt.nodes.get("Principled BSDF")
    if tex is None or b is None:
        continue
    warm = nt.nodes.new("ShaderNodeMix")              # warm LED colour x print colour
    warm.data_type = "RGBA"
    warm.blend_type = "MULTIPLY"
    warm.inputs["Factor"].default_value = 1.0
    nt.links.new(tex.outputs["Color"], warm.inputs["A"])
    warm.inputs["B"].default_value = (1.0, 0.72, 0.42, 1.0)
    nt.links.new(warm.outputs["Result"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 2.2
    n += 1
print("glowing panel materials:", n)

# warm light at the tealight
ld = bpy.data.lights.new("tealight_glow", "POINT")
ld.energy = 6.0
ld.color = (1.0, 0.62, 0.28)
ld.shadow_soft_size = 0.01
lo = bpy.data.objects.new("tealight_glow", ld)
sc.collection.objects.link(lo)
lo.location = (0.0, 0.0, 0.03)

for o in bpy.data.objects:
    if o.type == "LIGHT" and o is not lo:
        o.data.energy *= 0.10
w = sc.world
if w and w.node_tree:
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.25, 0.18, 0.13, 1)
        bg.inputs["Strength"].default_value = 0.05
sc.view_settings.exposure = 0.0
sc.render.filepath = os.path.join(OUT, f"{SLUG}_lit.png")
bpy.ops.render.render(write_still=True)
print("wrote", sc.render.filepath)
