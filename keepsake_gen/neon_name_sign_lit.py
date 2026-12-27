"""Evening ("LED on, room dim") render + GLB for neon-name-sign, run AFTER blender_build.py neon-name-sign:

  blender -b --factory-startup --python neon_name_sign_lit.py -- [--samples 96]

1. Keeps blender_build's studio render as <slug>_day.png.
2. Fluorescent pink acrylic: glossy saturated pink faces with a weak fluorescent face glow, and STRONG emission on
   the cut edges (side faces) - that is where edge-lit fluorescent acrylic really glows. The clear backer gets a
   faint pink edge glow and its back-engraved "EST." glows; the LED strip glows inside the slot.
3. A real bedroom in the evening (polish 2026-10-31): the studio sweep and lights are removed; the sign stands on an
   oak dresser against a greige plaster wall, a linen-shade bedside lamp off the left edge is the warm key, a faint
   blue-hour window fill from the right, two cloth books, a glazed cup and a framed print out of focus; hand-held
   phone camera (off-axis, a hair off level, f/2 depth of field), pink spill on wall and oak, light bloom.
   Writes <slug>_preview.png and <slug>_lit.png (same image).
4. Re-exports the GLB with the pink as an emissive glTF material (web viewer shows it glowing).
The .blend is NOT saved after this.
"""
import os
import shutil
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SLUG = "neon-name-sign"
OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 96

PINK = (1.0, 0.045, 0.42)          # linear: fluorescent pink
PINK_GLOW = (1.0, 0.06, 0.40)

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

pv = os.path.join(OUT, f"{SLUG}_preview.png")
day = os.path.join(OUT, f"{SLUG}_day.png")
blend = os.path.join(OUT, f"{SLUG}.blend")
if os.path.exists(pv) and (not os.path.exists(day) or os.path.getmtime(blend) > os.path.getmtime(day)):
    shutil.copy2(pv, day)


def mat_principled(name, color, rough, emit_col=None, emit=0.0, coat=0.0, trans=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Transmission Weight"].default_value = trans
    if emit_col:
        b.inputs["Emission Color"].default_value = (*emit_col, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*color, 1)
    return m


pink_face = mat_principled("neon_pink_face", PINK, 0.3, PINK_GLOW, 0.5, coat=0.1)
pink_edge = mat_principled("neon_pink_edge", PINK, 0.2, PINK_GLOW, 4.5)


def fade_with_height(m, top_m=0.10, top_factor=0.55, base=4.5):
    """Honest falloff: light enters at the swash, so the edges glow less toward the top of line 1."""
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = top_m
    mr.inputs["To Min"].default_value = base
    mr.inputs["To Max"].default_value = base * top_factor
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Emission Strength"])


fade_with_height(pink_edge)
lasered_walnut = mat_principled("walnut_laser_edge", (0.045, 0.022, 0.012), 0.7)
clear_edge = mat_principled("backer_edge_glow", (0.95, 0.9, 0.95), 0.05, PINK_GLOW, 0.8)
est_glow = mat_principled("est_engrave_glow", (1.0, 0.85, 0.92), 0.6, (1.0, 0.45, 0.72), 1.8)
strip_glow = mat_principled("led_strip_glow", (1.0, 0.4, 0.7), 0.4, PINK_GLOW, 40.0)


def split_edges(o, face_mat, edge_mat):
    """slot 0 -> face_mat (top/bottom faces), new slot -> edge_mat (side faces = laser-cut edges)."""
    me = o.data
    if face_mat is not None:
        if me.materials:
            me.materials[0] = face_mat
        else:
            me.materials.append(face_mat)
    me.materials.append(edge_mat)
    ei = len(me.materials) - 1
    for p in me.polygons:
        if abs(p.normal.z) < 0.5:
            p.material_index = ei


done = set()
for o in bpy.data.objects:
    if o.type != "MESH" or o.data.name in done:
        continue
    if o.name.startswith("neon_script"):
        done.add(o.data.name)
        split_edges(o, pink_face, pink_edge)
    elif o.name.startswith("clear_backer"):
        done.add(o.data.name)
        for i, m in enumerate(o.data.materials):
            if m and m.name.startswith("engrave"):
                o.data.materials[i] = est_glow
        # only the outer contour sides glow (the engraving's walls keep est_glow)
        me = o.data
        me.materials.append(clear_edge)
        ei = len(me.materials) - 1
        for p in me.polygons:
            if abs(p.normal.z) < 0.5 and me.materials[p.material_index].name.startswith("acrylic"):
                p.material_index = ei
    elif o.name.startswith("base_"):
        done.add(o.data.name)
        split_edges(o, None, lasered_walnut)      # laser-cut walnut edges come off dark brown
    elif o.name.startswith("led_strip"):
        o.data.materials.clear()
        o.data.materials.append(strip_glow)

# ---------------------------------------------------------------- evening room: a real bedroom dresser
# (polish 2026-10-31) The studio sweep goes; the sign stands on an oak dresser against a painted plaster wall,
# a linen-shade bedside lamp glows at the left edge of the frame, two cloth books and a stoneware cup sit to
# the right, a framed print hangs out of focus. Phone-photo camera: slightly off-axis, a hair off level,
# shallow depth of field focused on the script.
import math  # noqa: E402

import blender_build as BB  # noqa: E402

for o in bpy.data.objects:
    if o.type == "LIGHT":
        o.data.energy = 0.0
bd = bpy.data.objects.get("_backdrop")
if bd:
    bpy.data.objects.remove(bd, do_unlink=True)
w = sc.world
if w and w.node_tree:
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.05, 0.06, 0.09, 1)
        bg.inputs["Strength"].default_value = 0.02

root = bpy.data.objects[SLUG]
objs = [o for o in root.children_recursive if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
ctr = (mn + mx) / 2
Z0 = mn.z
WALL_Y = mx.y + 0.13


def cube(name, size, loc, mat, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        m = o.modifiers.new("bev", "BEVEL")
        m.width = bevel
        m.segments = 4
    o.data.materials.append(mat)
    return o


def cyl(name, r, h, loc, mat, r2=None, verts=64):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc)
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    return o


def plaster(name, col):
    m = mat_principled(name, col, 0.9)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60.0
    nz.inputs["Detail"].default_value = 8.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


# dresser top: oiled oak, grain left-right (BB.wood grain runs along local Y, so the slab is turned 90 deg)
oak = BB.wood("dresser_oak", (0.42, 0.27, 0.14), (0.20, 0.11, 0.05), scale=1.6, rough=0.58, coat=0.04)
top_d = (mx.y - mn.y) + 0.30
cube("_dresser_top", (top_d, 1.6, 0.028), (ctr.x + 0.05, WALL_Y - top_d / 2, Z0 - 0.014), oak,
     rot=(0, 0, math.radians(90)), bevel=0.003)
cube("_dresser_body", (1.6, top_d - 0.02, 0.5), (ctr.x + 0.05, WALL_Y - top_d / 2 - 0.01, Z0 - 0.028 - 0.25),
     mat_principled("dresser_paint", (0.30, 0.31, 0.26), 0.6))
# wall: warm greige plaster
cube("_wall", (3.0, 0.02, 2.0), (ctr.x, WALL_Y + 0.01, Z0 + 0.6), plaster("wall_plaster", (0.36, 0.32, 0.28)))
# framed print, right, out of focus: oak frame, cream mat, a flat sage/terracotta abstract (no text)
fx, fz = ctr.x + 0.30, Z0 + 0.33
cube("_frame", (0.24, 0.018, 0.30), (fx, WALL_Y - 0.012, fz), oak, bevel=0.002)
cube("_mat", (0.205, 0.004, 0.265), (fx, WALL_Y - 0.022, fz), mat_principled("print_mat", (0.80, 0.75, 0.66), 0.8))
cube("_print_a", (0.12, 0.002, 0.10), (fx, WALL_Y - 0.025, fz + 0.04),
     mat_principled("print_sage", (0.25, 0.30, 0.20), 0.85))
cube("_print_b", (0.12, 0.002, 0.07), (fx, WALL_Y - 0.025, fz - 0.05),
     mat_principled("print_terra", (0.55, 0.20, 0.11), 0.85))
# bedside lamp at the left edge: stoneware base + linen drum shade lit from inside
lx, ly = ctr.x - 0.33, WALL_Y - 0.12
cyl("_lamp_base", 0.05, 0.13, (lx, ly, Z0 + 0.065), mat_principled("stoneware", (0.62, 0.55, 0.46), 0.7), r2=0.035)
cyl("_lamp_stem", 0.006, 0.06, (lx, ly, Z0 + 0.155), mat_principled("brass", (0.6, 0.42, 0.18), 0.35))
shade = mat_principled("linen_shade", (0.85, 0.74, 0.58), 0.9, (1.0, 0.62, 0.30), 1.6)
cyl("_lamp_shade", 0.11, 0.13, (lx, ly, Z0 + 0.235), shade, r2=0.085)
# books + cup to the right of the sign
bx = mx.x + 0.05
cube("_book1", (0.16, 0.22, 0.026), (bx + 0.05, ctr.y + 0.02, Z0 + 0.013),
     mat_principled("cloth_sage", (0.20, 0.25, 0.17), 0.85), rot=(0, 0, math.radians(8)), bevel=0.002)
cube("_book2", (0.14, 0.20, 0.020), (bx + 0.05, ctr.y + 0.02, Z0 + 0.036),
     mat_principled("cloth_cream", (0.70, 0.64, 0.52), 0.85), rot=(0, 0, math.radians(-4)), bevel=0.002)
cyl("_cup", 0.034, 0.075, (bx + 0.01, ctr.y - 0.01, Z0 + 0.046 + 0.0375),
    mat_principled("glaze_terracotta", (0.42, 0.14, 0.07), 0.3, coat=0.4))


def add_light(name, kind, loc, energy, color, size=0.05, target=None):
    L = bpy.data.lights.new(name, kind)
    L.energy = energy
    L.color = color
    if kind == "AREA":
        L.size = size
    else:
        L.shadow_soft_size = size
    o = bpy.data.objects.new(name, L)
    sc.collection.objects.link(o)
    o.location = loc
    if target is not None:
        o.rotation_euler = (target - o.location).to_track_quat("-Z", "Y").to_euler()
    for a in ("visible_camera", "visible_glossy", "visible_transmission"):
        setattr(o, a, False)        # light only, never seen through the clear backer
    return o


# the lamp bulb inside the shade: warm 2700 K, the main light of the room
add_light("_lamp_bulb", "POINT", Vector((lx, ly, Z0 + 0.23)), 24.0, (1.0, 0.60, 0.30), 0.03)
# pink spill from the glowing script onto the wall behind and the oak top (stand-in for its emission range)
add_light("_neon_spill_back", "AREA", ctr + Vector((0, 0.02, 0.0)), 0.3, PINK_GLOW, 0.24,
          target=ctr + Vector((0, 0.5, 0.05)))
add_light("_neon_spill_front", "AREA", ctr + Vector((0, -0.03, 0.03)), 0.25, PINK_GLOW, 0.22,
          target=ctr + Vector((0, -0.3, -0.25)))
# blue hour through a window off to the right: a faint cool fill so the shadows are not black
add_light("_window_blue", "AREA", ctr + Vector((1.2, -0.6, 0.6)), 6.0, (0.55, 0.68, 1.0), 1.2, target=ctr)

# phone-photo camera: off-axis, a little above the dresser, shallow focus on the script
cam = sc.camera
cam.data.lens = 38
cam.data.sensor_width = 36
az, el, dist = math.radians(-19), math.radians(10), 0.47
aim = Vector((ctr.x - 0.02, ctr.y, Z0 + 0.075))
cam.location = aim + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist
cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.rotation_euler.y += math.radians(-0.8)     # a hand-held phone is never perfectly level
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = (Vector((ctr.x, ctr.y - 0.003, Z0 + 0.07)) - cam.location).length
cam.data.dof.aperture_fstop = 2.0
cam.data.clip_start = 0.01

sc.view_settings.exposure = 0.2
try:
    sc.view_settings.look = "AgX - Punchy"
except Exception:
    pass

# ---------------------------------------------------------------- neon bloom (compositor glare)
try:
    if hasattr(sc, "compositing_node_group"):
        tree = bpy.data.node_groups.new("neon_comp", "CompositorNodeTree")
        rl = tree.nodes.new("CompositorNodeRLayers")
        gl = tree.nodes.new("CompositorNodeGlare")
        if "Type" in gl.inputs:
            gl.inputs["Type"].default_value = "Bloom"
        else:
            gl.glare_type = "BLOOM"
        for k, v in (("Threshold", 1.0), ("Strength", 0.45), ("Size", 0.6), ("Smoothness", 0.3)):
            if k in gl.inputs:
                gl.inputs[k].default_value = v
        out = tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        go = tree.nodes.new("NodeGroupOutput")
        tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
        tree.links.new(gl.outputs["Image"], go.inputs[0])
        sc.compositing_node_group = tree
        sc.render.use_compositing = True
    else:
        sc.use_nodes = True
        nt = sc.node_tree
        rl = nt.nodes.get("Render Layers") or nt.nodes.new("CompositorNodeRLayers")
        comp = nt.nodes.get("Composite") or nt.nodes.new("CompositorNodeComposite")
        gl = nt.nodes.new("CompositorNodeGlare")
        gl.glare_type = "FOG_GLOW"
        gl.threshold = 1.6
        gl.size = 7
        nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
        nt.links.new(gl.outputs["Image"], comp.inputs["Image"])
    print("glare: on")
except Exception as e:
    print("glare: off", e)

sc.render.filepath = pv
bpy.ops.render.render(write_still=True)
shutil.copy2(pv, os.path.join(OUT, f"{SLUG}_lit.png"))
print("wrote", pv)

# ---------------------------------------------------------------- GLB: emissive pink for the web viewer
for m in (pink_face, pink_edge):
    b = m.node_tree.nodes.get("Principled BSDF")
    for l in list(b.inputs["Emission Strength"].links):
        m.node_tree.links.remove(l)
    b.inputs["Emission Strength"].default_value = 1.0 if m is pink_face else 3.0
b = strip_glow.node_tree.nodes.get("Principled BSDF")
b.inputs["Emission Strength"].default_value = 3.0
b = est_glow.node_tree.nodes.get("Principled BSDF")
b.inputs["Emission Strength"].default_value = 1.0
BB.export_glb(objs, root, os.path.join(OUT, f"{SLUG}.glb"))
print(f"GLB {os.path.getsize(os.path.join(OUT, SLUG + '.glb')) / 1e6:.2f} MB")
