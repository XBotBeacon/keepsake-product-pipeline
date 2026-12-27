"""Yellow window strip + final preview for kit_bus_number_driver_keepsake.py (Blender side). Run after
blender_build.py --no-render bus-number-driver-keepsake:
    blender -b --factory-startup --python bus_number_driver_keepsake_blender.py -- --samples 64
1. Gives the bought vinyl window strip its school-bus yellow (blender_build has no yellow), saves the .blend and
   re-exports the GLB.
2. Reopens the .blend and renders the preview only: deeper solid-walnut tone, warmer birch, an oak desk top and a
   wall, a low 3/4 camera from the left like the concept (the grade is not saved).
"""
import math
import os
import sys

SLUG = "bus-number-driver-keepsake"
YELLOW = (0.88, 0.55, 0.0)          # linear RGB, school-bus yellow


def _main():
    import bpy
    import bmesh
    from mathutils import Vector
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    blend = os.path.join(out, f"{SLUG}.blend")

    # ---- 1. yellow strip -> .blend + GLB
    bpy.ops.wm.open_mainfile(filepath=blend)
    BB.setup_render()
    import json
    yel = BB.plain("vinyl_yellow", YELLOW, rough=0.55)
    root = bpy.data.objects[SLUG]
    for o in [o for o in root.children_recursive if o.name.startswith("yellow_window_strip")]:
        bpy.data.objects.remove(o)
    back, front = json.load(open(os.path.join(out, "strip.json"), encoding="utf-8"))["rings"]
    k = len(back)
    verts = [tuple(c * BB.MM for c in p) for p in back + front]
    faces = [tuple(reversed(range(k))), tuple(range(k, 2 * k))]
    faces += [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
    me = bpy.data.meshes.new("yellow_window_strip")
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    so = bpy.data.objects.new("yellow_window_strip", me)
    bpy.context.scene.collection.objects.link(so)
    so.parent = root
    so["component"] = True
    so.data.materials.append(yel)
    n = 1
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"YELLOW strips: {n}; GLB {os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)

    # ---- 2. preview render (grade not saved)
    bpy.ops.wm.open_mainfile(filepath=blend)
    BB.setup_render()
    sc = bpy.context.scene

    def grade(m, hue=0.5, sat=1.0, val=1.0):
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        links = [lk for lk in nt.links if lk.to_socket == b.inputs["Base Color"]]
        if not links:
            return
        ramp = next((nd for nd in nt.nodes if nd.type == "VALTORGB"), None)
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
            grade(m, 0.49, 1.2, 0.45)
            b.inputs["Roughness"].default_value = 0.45
        elif m.name.startswith("birch"):
            grade(m, 0.49, 1.3, 1.0)
        elif m.name.startswith("engrave_burn"):
            b.inputs["Base Color"].default_value = (0.04, 0.016, 0.006, 1)

    bd = bpy.data.objects.get("_backdrop")
    if bd is not None:
        bpy.data.objects.remove(bd)
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2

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

    oak = bpy.data.materials.get("oak_photo") or BB.wood("desk_oak", (0.55, 0.32, 0.13), (0.30, 0.15, 0.05), scale=0.5)
    slab("_desk", (1.6, 1.0, 0.02), (ctr.x, ctr.y + 0.25, lo.z - 0.0100), oak)
    slab("_wall", (3.0, 0.02, 2.0), (ctr.x, hi.y + 0.30, lo.z + 0.5), BB.plain("wall_paint", (0.66, 0.62, 0.56), rough=0.9))

    cam = sc.camera
    az, el, dist = math.radians(-30), math.radians(12), 0.58
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.006, 0.0, -0.002))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 70
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _main()
