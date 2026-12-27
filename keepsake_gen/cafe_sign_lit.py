"""cafe-sign finishing pass, run AFTER blender_build.py cafe-sign:

  blender -b --factory-startup --python cafe_sign_lit.py -- [--samples 64]
  blender -b --factory-startup --python blender_build.py -- --glb-only cafe-sign

1. Swaps the photo-placeholder on the backer's bean area for a procedural roasted-bean
   print (stand-in for the UV-printed bean photo), adds real-scale UVs (same projection
   as blender_build's GLB export, so the --glb-only export bakes the same texture),
   saves the .blend and re-renders <slug>_preview.png (studio light).
2. Renders <slug>_lit.png: the LED strip on, room dim, the back-engraved artwork glowing
   warm white (emission on the engraving), the .blend is not saved after this step.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SLUG = "cafe-sign"
OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 64
TILE_M = 0.6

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


def box_uvs(me):
    if me.uv_layers:
        return
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda k: abs(n[k]))
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            a, b = ((co.x, co.y) if ax == 2 else (co.x, co.z) if ax == 1 else (co.y, co.z))
            uv.data[li].uv = (a / TILE_M, b / TILE_M)


def bean_material():
    m = bpy.data.materials.get("cafe_bean_print") or bpy.data.materials.new("cafe_bean_print")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    uv = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 0.72, 1.0)       # beans a little longer than wide
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 62.0                  # ~10 mm beans (1 UV unit = 600 mm)
    vor.inputs["Randomness"].default_value = 0.7
    edge = nt.nodes.new("ShaderNodeTexVoronoi")
    edge.feature = "DISTANCE_TO_EDGE"
    edge.inputs["Scale"].default_value = 62.0
    edge.inputs["Randomness"].default_value = 0.85
    nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], vor.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], edge.inputs["Vector"])
    # body shade: F1 distance -> round beans, light centre with a crease, black gaps
    body = nt.nodes.new("ShaderNodeValToRGB")
    e = body.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.36, 0.18, 0.08, 1)
    e[1].position, e[1].color = 0.66, (0.008, 0.004, 0.002, 1)
    mid = e.new(0.48)
    mid.color = (0.17, 0.08, 0.035, 1)
    nt.links.new(vor.outputs["Distance"], body.inputs["Fac"])
    # crease: thin dark line through each bean centre (cell-local x near 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    vsub = nt.nodes.new("ShaderNodeVectorMath")
    vsub.operation = "SUBTRACT"
    scl = nt.nodes.new("ShaderNodeVectorMath")
    scl.operation = "SCALE"
    scl.inputs["Scale"].default_value = 62.0
    nt.links.new(mp.outputs["Vector"], scl.inputs[0])
    nt.links.new(scl.outputs["Vector"], vsub.inputs[0])
    nt.links.new(vor.outputs["Position"], vsub.inputs[1])
    nt.links.new(vsub.outputs["Vector"], sep.inputs["Vector"])
    crease = nt.nodes.new("ShaderNodeMapRange")
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    nt.links.new(sep.outputs["X"], ab.inputs[0])
    nt.links.new(ab.outputs[0], crease.inputs["Value"])
    crease.inputs["From Min"].default_value = 0.0
    crease.inputs["From Max"].default_value = 0.07
    crease.inputs["To Min"].default_value = 0.25
    crease.inputs["To Max"].default_value = 1.0
    # per-bean roast variation
    var = nt.nodes.new("ShaderNodeValToRGB")
    v = var.color_ramp.elements
    v[0].color, v[1].color = (0.6, 0.6, 0.6, 1), (1.3, 1.2, 1.1, 1)
    nt.links.new(vor.outputs["Color"], var.inputs["Fac"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(body.outputs["Color"], mul.inputs[6])
    nt.links.new(var.outputs["Color"], mul.inputs[7])
    mul2 = nt.nodes.new("ShaderNodeMix")
    mul2.data_type = "RGBA"
    mul2.blend_type = "MULTIPLY"
    mul2.inputs["Factor"].default_value = 1.0
    nt.links.new(mul.outputs[2], mul2.inputs[6])
    nt.links.new(crease.outputs["Result"], mul2.inputs[7])
    mul = mul2
    nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.45
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    m.diffuse_color = (0.16, 0.08, 0.04, 1)
    return m


beans = bean_material()
n = 0
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("back_panel_backer"):
        box_uvs(o.data)
        for slot in o.material_slots:
            if slot.material and slot.material.name.startswith("photo"):
                slot.material = beans
                n += 1
print("bean print slots:", n)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
sc.render.filepath = os.path.join(OUT, f"{SLUG}_preview.png")
bpy.ops.render.render(write_still=True)

# ---------------------------------------------------------------- lit version
glow = bpy.data.materials.new("led_engrave_glow")
glow.use_nodes = True
nt = glow.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1.0, 0.72, 0.38, 1)
em.inputs["Strength"].default_value = 9.0
nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("front_acrylic"):
        for slot in o.material_slots:
            if slot.material and slot.material.name.startswith("engrave"):
                slot.material = glow
    if o.type == "MESH" and o.name.startswith("led_strip"):
        o.data.materials.clear()
        o.data.materials.append(glow)
# warm light spilling from the LED channel up the acrylic
L = bpy.data.lights.new("_led_spill", "AREA")
L.shape = "RECTANGLE"
L.size, L.size_y = 0.36, 0.008
L.energy = 2.5
L.color = (1.0, 0.7, 0.4)
lo = bpy.data.objects.new("_led_spill", L)
sc.collection.objects.link(lo)
acr = [o for o in bpy.data.objects if o.name.startswith("front_acrylic")][0]
bb = [acr.matrix_world @ __import__("mathutils").Vector(c) for c in acr.bound_box]
cx = sum(p.x for p in bb) / 8
cy = sum(p.y for p in bb) / 8
z0 = min(p.z for p in bb)
lo.location = (cx, cy + 0.012, z0 + 0.0135)    # just above the base, between acrylic and beans
lo.rotation_euler = (3.14159, 0, 0)             # shine up
for o in bpy.data.objects:
    if o.type == "LIGHT" and not o.name.startswith("_led"):
        o.data.energy *= 0.18
w = sc.world
if w and w.node_tree:
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.25, 0.18, 0.13, 1)
        bg.inputs["Strength"].default_value = 0.06
sc.render.filepath = os.path.join(OUT, f"{SLUG}_lit.png")
bpy.ops.render.render(write_still=True)
print("wrote", sc.render.filepath)
