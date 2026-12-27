"""Lit ("LED on, room dim") render of the dance-trophy, from the .blend that blender_build.py saved.

  blender -b --factory-startup --python dance_trophy_lit.py -- [--samples 64]

Writes 05_3D_Models/dance-trophy/dance-trophy_lit.png. The frosted engraving on the three
edge-lit panels becomes a warm emitter (stand-in for the light the LED strip under each
tab sends up the acrylic), with a faint glow where each panel leaves its slot; the studio
lights are dimmed. The .blend is not saved, so the GLB and the standard preview are untouched.
"""
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SLUG = "dance-trophy"
OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 64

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


def emitter(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


glow = emitter("led_engrave_glow", (1.0, 0.78, 0.48), 7.0)
strip = emitter("led_strip_on", (1.0, 0.8, 0.55), 12.0)
n = 0
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    if o.name.startswith("panel_"):
        for slot in o.material_slots:
            if slot.material and slot.material.name.startswith("engrave"):
                slot.material = glow
                n += 1
        # warm glow where the panel leaves the base (light escaping the slot)
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        L = bpy.data.lights.new("_slot_glow", "AREA")
        L.shape = "RECTANGLE"
        L.size = max(p.x for p in bb) - min(p.x for p in bb) - 0.012
        L.size_y = 0.004
        L.energy = 1.2
        L.color = (1.0, 0.72, 0.42)
        lo = bpy.data.objects.new("_slot_glow", L)
        sc.collection.objects.link(lo)
        lo.location = (sum(p.x for p in bb) / 8, sum(p.y for p in bb) / 8 - 0.005, 0.0455)
        lo.rotation_euler = (3.14159, 0, 0)
    if o.name.startswith("led_strip"):
        o.data.materials.clear()
        o.data.materials.append(strip)
print("glowing engraving slots:", n)

for o in bpy.data.objects:
    if o.type == "LIGHT" and not o.name.startswith("_slot"):
        o.data.energy *= 0.16
w = sc.world
if w and w.node_tree:
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.25, 0.18, 0.13, 1)
        bg.inputs["Strength"].default_value = 0.05
sc.render.filepath = os.path.join(OUT, f"{SLUG}_lit.png")
bpy.ops.render.render(write_still=True)
print("wrote", sc.render.filepath)
