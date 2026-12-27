"""Lit ("LED on, room dim") render of the wedding-lamp, from the .blend that blender_build.py saved.

  blender -b --factory-startup --python wedding_lamp_lit.py -- [--samples 96]

Writes 05_3D_Models/wedding-lamp/wedding-lamp_lit.png. The white acrylic sky becomes a warm
emitter (stand-in for the COB LED behind it), the studio lights are dimmed. The .blend itself
is not saved, so the GLB and the standard preview are untouched.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SLUG = "wedding-lamp"
OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 96

bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
sc = bpy.context.scene
sc.cycles.samples = SAMPLES
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dev in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dev
            prefs.get_devices()
            if any(d.type == dev for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == dev
                sc.cycles.device = "GPU"
                break
        except Exception:
            continue
except Exception:
    pass

# warm glowing sky: radial gradient, brightest low in the middle (sunset behind the couple)
glow = bpy.data.materials.new("led_glow")
glow.use_nodes = True
nt = glow.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
em = nt.nodes.new("ShaderNodeEmission")
tc = nt.nodes.new("ShaderNodeTexCoord")
grad = nt.nodes.new("ShaderNodeTexGradient")
grad.gradient_type = "SPHERICAL"
mp = nt.nodes.new("ShaderNodeMapping")
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (0.85, 0.22, 0.03, 1)
ramp.color_ramp.elements[1].color = (1.0, 0.58, 0.22, 1)
nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
mp.inputs["Scale"].default_value = (1 / 0.13, 1 / 0.13, 1 / 0.13)
nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
nt.links.new(grad.outputs["Color"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
em.inputs["Strength"].default_value = 3.5
nt.links.new(em.outputs["Emission"], out.inputs["Surface"])

n = 0
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("layer_4_sky"):
        o.data.materials.clear()
        o.data.materials.append(glow)
        # centre the gradient on the disc's glow centre (object origin is the part's local 0,0)
        mp.inputs["Location"].default_value = (-0.110 / 0.13, -0.075 / 0.13, 0)
        n += 1
    if o.type == "MESH" and o.name.startswith("led_strip"):
        o.hide_render = True
print("glowing parts:", n)

# dim the room: studio lights down, warm dark world
for o in bpy.data.objects:
    if o.type == "LIGHT":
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
