"""Final preview render for kit_collar_pinning_rank_plaque.py (Blender side only). Run after fixkit_post.py:
    blender -b --factory-startup --python collar_pinning_rank_plaque_blender.py -- --samples 64
Darker solid-walnut tone, pale birch, deep burnt engraving, gloss red acrylic with pale frosted engraving, a light oak shelf and a cream
wall the plaque leans on, low 3/4 camera like the concept. Does not touch the GLB or the .blend."""
import math
import os
import sys

SLUG = "collar-pinning-rank-plaque"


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

    def grade(m, hue=0.5, sat=1.0, val=1.0):
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        links = [l for l in nt.links if l.to_socket == b.inputs["Base Color"]]
        if not links:
            return
        ramp = next((n for n in nt.nodes if n.type == "VALTORGB"), None)
        src = ramp.outputs["Color"] if ramp is not None else links[0].from_socket
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Hue"].default_value = hue
        hsv.inputs["Saturation"].default_value = sat
        hsv.inputs["Value"].default_value = val
        nt.links.new(src, hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], b.inputs["Base Color"])

    for m in list(bpy.data.materials):
        if not m.use_nodes or m.node_tree.nodes.get("Principled BSDF") is None:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if m.name.startswith("walnut"):
            grade(m, 0.495, 1.15, 0.24)
            b.inputs["Roughness"].default_value = 0.45
        elif m.name.startswith("birch"):
            grade(m, 0.51, 1.9, 0.93)
        elif m.name.startswith("engrave_burn"):
            b.inputs["Base Color"].default_value = (0.035, 0.014, 0.006, 1)
        elif m.name.startswith("tint_acrylic_red"):
            b.inputs["Base Color"].default_value = (0.42, 0.008, 0.01, 1)
            b.inputs["Roughness"].default_value = 0.1
            b.inputs["Coat Weight"].default_value = 0.4
        elif m.name == "engrave_frost":                 # engraved red cast acrylic frosts pale pink
            b.inputs["Base Color"].default_value = (0.80, 0.55, 0.52, 1)

    bd = bpy.data.objects.get("_backdrop")
    if bd is not None:
        bpy.data.objects.remove(bd)

    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH" and not o.get("component")]
    pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2
    floor = lo.z

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((1.6, 1.0, 0.02)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((ctr.x, ctr.y - 0.3, floor - 0.0100)), verts=bm.verts)
    me = bpy.data.meshes.new("_shelf")
    bm.to_mesh(me)
    bm.free()
    shelf = bpy.data.objects.new("_shelf", me)
    sc.collection.objects.link(shelf)
    shelf.data.materials.append(BB.wood("shelf_oak", (0.62, 0.40, 0.18), (0.38, 0.21, 0.08), scale=0.5))

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((3.0, 0.02, 2.0)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((ctr.x, hi.y + 0.0105, floor + 0.5)), verts=bm.verts)   # plaque top touches
    me = bpy.data.meshes.new("_wall")
    bm.to_mesh(me)
    bm.free()
    wall = bpy.data.objects.new("_wall", me)
    sc.collection.objects.link(wall)
    wall.data.materials.append(BB.plain("wall_paint", (0.80, 0.76, 0.68), rough=0.9))

    cam = sc.camera
    az, el, dist = math.radians(-24), math.radians(9), 0.66
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.004, 0.0, -0.004))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 60
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _preview()
