"""Final preview render for kit_family_handprints.py (Blender side only; see that module).
Run after fixkit_post.py:
    blender -b --factory-startup --python family_handprints_blender.py -- --samples 64
A painted living-room wall instead of the studio sweep, a low 3/4 camera and a raking window light so the
3 mm steps between the stacked hands cast real shadows, glossy colour acrylic, true yellow print.
Does not touch the GLB."""
import math
import os
import sys

SLUG = "family-handprints"


def _preview():
    import bpy
    import bmesh
    from mathutils import Vector
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    sc = bpy.context.scene

    # ---- materials: glossy cast acrylic, printed yellow with a light satin coat
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if b is None:
            continue
        if m.name.startswith("uvprint_"):
            b.inputs["Roughness"].default_value = 0.22
            b.inputs["Coat Weight"].default_value = 0.35
            for n in m.node_tree.nodes:
                if n.type == "GAMMA":
                    n.inputs["Gamma"].default_value = 1.1
        elif m.name.startswith("tint_acrylic"):
            b.inputs["Roughness"].default_value = 0.08
            b.inputs["Coat Weight"].default_value = 0.6
            b.inputs["Coat Roughness"].default_value = 0.04
        elif m.name == "engrave_frost":
            b.inputs["Base Color"].default_value = (0.90, 0.90, 0.92, 1)
            b.inputs["Roughness"].default_value = 0.85

    # ---- wall (replaces the studio backdrop)
    bd = bpy.data.objects.get("_backdrop")
    if bd is not None:
        bpy.data.objects.remove(bd)
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((4.0, 0.02, 3.0)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((ctr.x, hi.y + 0.01 + 0.0002, ctr.z)), verts=bm.verts)
    me = bpy.data.meshes.new("_wall")
    bm.to_mesh(me)
    bm.free()
    wall = bpy.data.objects.new("_wall", me)
    sc.collection.objects.link(wall)
    wm = bpy.data.materials.new("wall_paint")
    wm.use_nodes = True
    nt = wm.node_tree
    wb = nt.nodes.get("Principled BSDF")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 180.0
    noise.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.42, 0.38, 0.33, 1)     # warm greige paint
    ramp.color_ramp.elements[1].color = (0.46, 0.42, 0.36, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], wb.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], wb.inputs["Normal"])
    wb.inputs["Roughness"].default_value = 0.85
    wall.data.materials.append(wm)

    # ---- lights: raking window key from the upper left, warm fill from the right
    for n in ("_key", "_fill", "_rim"):
        o = bpy.data.objects.get(n)
        if o is not None:
            bpy.data.objects.remove(o)

    def area(name, loc, power, size, color):
        L = bpy.data.lights.new(name, "AREA")
        L.energy = power
        L.size = size
        L.color = color
        o = bpy.data.objects.new(name, L)
        sc.collection.objects.link(o)
        o.location = ctr + Vector(loc)
        o.rotation_euler = (ctr - o.location).to_track_quat("-Z", "Y").to_euler()
    area("_key", (-0.9, -0.7, 0.8), 85, 0.30, (1.0, 0.96, 0.90))
    area("_fill", (1.3, -1.2, 0.4), 20, 1.6, (1.0, 0.90, 0.78))
    area("_top", (0.2, -0.8, 1.2), 10, 0.8, (1.0, 0.96, 0.90))
    w = sc.world.node_tree.nodes.get("Background")
    w.inputs["Color"].default_value = (0.45, 0.40, 0.33, 1)
    w.inputs["Strength"].default_value = 0.35

    # ---- camera: 3/4 from the lower left so the layer steps and their shadows show
    cam = sc.camera
    az, el, dist = math.radians(-27), math.radians(7), 1.18
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.0, 0.0, -0.004))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 70
    sc.view_settings.exposure = 0.0
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _preview()
