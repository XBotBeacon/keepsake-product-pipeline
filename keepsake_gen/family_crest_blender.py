"""Final preview render for kit_family_crest.py (Blender side only; see that module).
Run after fixkit_post.py:
    blender -b --factory-startup --python family_crest_blender.py -- --samples 64
A painted living-room wall instead of the studio sweep, a 3/4 camera that shows the layer depth, matte print
finish, deeper gloss red acrylic, bright gold mirror and frosted (pale pink) engraving on the red banner.
Does not touch the GLB."""
import math
import os
import sys

SLUG = "family-crest"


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

    # ---- materials
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if b is None:
            continue
        if m.name.startswith("uvprint_"):
            b.inputs["Roughness"].default_value = 0.5
            b.inputs["Coat Weight"].default_value = 0.08
            for n in m.node_tree.nodes:
                if n.type == "GAMMA":
                    n.inputs["Gamma"].default_value = 1.18
        elif m.name.startswith("tint_acrylic_red"):
            b.inputs["Base Color"].default_value = (0.40, 0.004, 0.010, 1)
            b.inputs["Roughness"].default_value = 0.12
            b.inputs["Coat Weight"].default_value = 0.25
            b.inputs["Coat Roughness"].default_value = 0.05
            b.inputs["Specular IOR Level"].default_value = 0.35
        elif m.name == "gold_mirror":
            b.inputs["Base Color"].default_value = (0.80, 0.50, 0.13, 1)
            b.inputs["Roughness"].default_value = 0.24
        elif m.name == "engrave_frost":
            b.inputs["Base Color"].default_value = (0.86, 0.60, 0.58, 1)
            b.inputs["Roughness"].default_value = 0.8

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
    ramp.color_ramp.elements[0].color = (0.150, 0.190, 0.150, 1)     # warm sage paint
    ramp.color_ramp.elements[1].color = (0.175, 0.215, 0.170, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], wb.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], wb.inputs["Normal"])
    wb.inputs["Roughness"].default_value = 0.85
    wall.data.materials.append(wm)

    # ---- lights: soft window key from the upper left, warm lamp fill from the right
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
    area("_key", (-0.8, -0.9, 0.9), 70, 0.35, (1.0, 0.95, 0.88))
    area("_fill", (1.3, -1.0, 0.7), 14, 1.6, (1.0, 0.88, 0.74))
    area("_top", (0.1, -0.5, 1.2), 8, 0.6, (1.0, 0.95, 0.88))
    w = sc.world.node_tree.nodes.get("Background")
    w.inputs["Color"].default_value = (0.42, 0.34, 0.24, 1)     # a warm, darker room for the reflections
    w.inputs["Strength"].default_value = 0.3

    # ---- camera: 3/4 from the lower left so the layer edges and wall shadows show
    cam = sc.camera
    az, el, dist = math.radians(-30), math.radians(9), 1.1
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.0, 0.0, -0.002))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 70
    sc.view_settings.exposure = 0.0
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _preview()
