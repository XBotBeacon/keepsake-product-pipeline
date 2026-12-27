"""Final preview render for kit_reasons_love_box.py (Blender side only). Run after blender_build.py:
    blender -b --factory-startup --python reasons_love_box_blender.py -- --samples 64
Medium solid-walnut tone with deep burnt engraving, creamy birch with laser-charred cut edges (real on unsanded
laser parts), cream paper rolls with open rolled ends, bright red twine, a light oak table and a warm cream wall,
3/4 view from the front left, a little above, like the concept. Does not touch the GLB or the .blend."""
import math
import os
import sys

SLUG = "reasons-love-box"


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
            grade(m, 0.495, 1.1, 0.55)
            b.inputs["Roughness"].default_value = 0.5
        elif m.name.startswith("birch"):
            grade(m, 0.505, 1.25, 1.02)
        elif m.name.startswith("engrave_burn_dark"):
            b.inputs["Base Color"].default_value = (0.018, 0.008, 0.004, 1)
        elif m.name.startswith("paper"):
            b.inputs["Base Color"].default_value = (0.74, 0.64, 0.46, 1)
            b.inputs["Roughness"].default_value = 0.8
        elif m.name.startswith("velvet"):
            b.inputs["Base Color"].default_value = (0.55, 0.02, 0.025, 1)
            b.inputs["Roughness"].default_value = 0.75

    char_birch = BB.plain("laser_char_birch", (0.20, 0.10, 0.045), rough=0.8)
    char_walnut = BB.plain("laser_char_walnut", (0.05, 0.025, 0.012), rough=0.8)
    root = bpy.data.objects[SLUG]
    for o in root.children_recursive:
        if o.type != "MESH":
            continue
        if not o.get("component"):
            mat = o.get("material", "")
            ch = char_walnut if mat.startswith("walnut") else char_birch
            me = o.data
            me.materials.append(ch)
            idx = len(me.materials) - 1
            for f in me.polygons:
                if abs(f.normal.z) < 0.2 and me.materials[f.material_index].name.split(".")[0] in ("birch", "walnut"):
                    f.material_index = idx
        elif o.name.startswith("note_rolls"):
            # open rolled ends: inset each end cap and push it in, so the roll reads as a paper tube
            bm = bmesh.new()
            bm.from_mesh(o.data)
            caps = [f for f in bm.faces if abs(f.normal.z) > 0.9]
            res = bmesh.ops.inset_individual(bm, faces=caps, thickness=0.0011, depth=0.0)
            for f in caps:
                n = f.normal.copy()
                bmesh.ops.translate(bm, vec=-n * 0.004, verts=list(f.verts))
            bm.to_mesh(o.data)
            bm.free()
            for f in o.data.polygons:
                f.use_smooth = abs(f.normal.z) < 0.9

    bd = bpy.data.objects.get("_backdrop")
    if bd is not None:
        bpy.data.objects.remove(bd)
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2
    floor = lo.z

    def slab(name, size, loc, mat):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        ob.data.materials.append(mat)
        return ob

    slab("_table", (1.4, 0.8, 0.02), (ctr.x, ctr.y + 0.15, floor - 0.010),
         BB.wood("table_oak", (0.60, 0.38, 0.17), (0.40, 0.22, 0.09), scale=0.6))
    slab("_wall", (2.0, 0.02, 1.2), (ctr.x, hi.y + 0.16, floor + 0.4),
         BB.plain("wall_paint", (0.82, 0.78, 0.71), rough=0.9))

    cam = sc.camera
    az, el, dist = math.radians(-24), math.radians(31), 0.56
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.0, 0.0, -0.012))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 60
    sc.render.resolution_x, sc.render.resolution_y = 1536, 1024
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _preview()
