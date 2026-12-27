"""Final preview render for kit_date_night_spinner.py (Blender side only; see that module).
Run after fixkit_post.py:
    blender -b --factory-startup --python date_night_spinner_blender.py -- --samples 64
A kitchen counter (light quartz top + white subway-tile backsplash) instead of the studio sweep, a closer
front-3/4 camera, and a slightly glossier print finish (UV ink on acrylic). Render only: the GLB written by
fixkit_post.py is not touched."""
import math
import os
import sys

SLUG = "date-night-spinner"


def _slab(name, size, loc, mat):
    import bmesh
    import bpy
    from mathutils import Vector
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


def _tiles():
    import bpy
    m = bpy.data.materials.new("subway_tile")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (math.radians(90), 0, 0)      # wall is the XZ plane
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Color1"].default_value = (0.86, 0.86, 0.84, 1)
    br.inputs["Color2"].default_value = (0.82, 0.83, 0.82, 1)
    br.inputs["Mortar"].default_value = (0.62, 0.61, 0.58, 1)
    br.inputs["Scale"].default_value = 2.7
    br.inputs["Mortar Size"].default_value = 0.006
    br.inputs["Brick Width"].default_value = 0.15
    br.inputs["Row Height"].default_value = 0.075
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.18
    b.inputs["Coat Weight"].default_value = 0.4
    return m


def _blender_preview():
    import bpy
    from mathutils import Vector
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    for m in bpy.data.materials:
        if m.name.startswith("uvprint_") and m.use_nodes:
            b = m.node_tree.nodes.get("Principled BSDF")
            b.inputs["Roughness"].default_value = 0.32
            b.inputs["Coat Weight"].default_value = 0.25
            for n in m.node_tree.nodes:
                if n.type == "GAMMA":
                    n.inputs["Gamma"].default_value = 1.3
    bd = bpy.data.objects.get("_backdrop")
    if bd is not None:
        bpy.data.objects.remove(bd)
    root = bpy.data.objects[SLUG]
    z0 = root.location.z
    quartz = BB.plain("quartz_counter", (0.80, 0.79, 0.77), rough=0.22, coat=0.2)
    _slab("_counter", (2.4, 0.9, 0.03), (0.0, 0.05, z0 - 0.015 - 0.0002), quartz)
    _slab("_backsplash", (2.4, 0.02, 1.2), (0.0, 0.17, z0 + 0.6), _tiles())
    # a little life on the counter: a ceramic mug and a small cutting board behind/right of the spinner
    board = BB.wood("board_maple", (0.62, 0.42, 0.22), (0.45, 0.28, 0.12), scale=3.0, rough=0.5)
    _slab("_board", (0.30, 0.20, 0.018), (0.30, 0.115, z0 + 0.009), board)
    bpy.data.objects["_board"].rotation_euler.z = math.radians(-8)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.042, depth=0.095, location=(-0.27, 0.125, z0 + 0.0475), vertices=64)
    mug = bpy.context.active_object
    mug.name = "_mug"
    mug.data.materials.append(BB.plain("mug_glaze", (0.13, 0.26, 0.30), rough=0.3, coat=0.5))
    bpy.ops.object.shade_smooth()
    cam = bpy.context.scene.camera
    tgt = Vector((0.0, -0.005, z0 + 0.142))
    az, el, dist = math.radians(-20), math.radians(9), 0.80
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 55
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.2
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _blender_preview()
