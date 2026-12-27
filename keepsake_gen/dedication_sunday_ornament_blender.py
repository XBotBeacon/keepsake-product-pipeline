"""Final preview render for kit_dedication_sunday_ornament.py (Blender side only). Run after blender_build.py:
    blender -b --factory-startup --python dedication_sunday_ornament_blender.py -- --samples 64
Deeper solid-walnut tone, warmer birch, an oak shelf and a cream wall, 3/4 camera from the left like the concept.
Adapted from dispatcher_headset_desk_sign_blender.py (copied, not imported). Does not touch the GLB or the .blend."""
import math
import os
import sys

SLUG = "dedication-sunday-ornament"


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
        """Insert a Hue/Saturation/Value node in front of Base Color (works on procedural or baked wood)."""
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        links = [l for l in nt.links if l.to_socket == b.inputs["Base Color"]]
        if not links:
            c = b.inputs["Base Color"].default_value
            import colorsys
            h, s_, v = colorsys.rgb_to_hsv(c[0], c[1], c[2])
            r, g, bb = colorsys.hsv_to_rgb(h, min(1, s_ * sat), v * val)
            b.inputs["Base Color"].default_value = (r, g, bb, 1)
            return
        ramp = next((n for n in nt.nodes if n.type == "VALTORGB"), None)
        src = ramp.outputs["Color"] if ramp is not None else links[0].from_socket   # procedural grain, not the bake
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
            grade(m, 0.49, 1.25, 0.34)              # solid walnut reads darker than the shared studio walnut
            b.inputs["Roughness"].default_value = 0.45
        elif m.name.startswith("birch"):
            grade(m, 0.49, 1.5, 0.95)
        elif m.name.startswith("tint_acrylic_red"):
            b.inputs["Base Color"].default_value = (0.30, 0.004, 0.008, 1)
            b.inputs["Roughness"].default_value = 0.08
            b.inputs["Coat Weight"].default_value = 0.4
            b.inputs["Coat Roughness"].default_value = 0.03
        elif m.name.startswith("engrave_burn"):
            b.inputs["Base Color"].default_value = (0.045, 0.018, 0.007, 1)
        elif m.name == "engrave_frost":
            b.inputs["Base Color"].default_value = (0.85, 0.72, 0.58, 1)

    bd = bpy.data.objects.get("_backdrop")
    if bd is not None:
        bpy.data.objects.remove(bd)

    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH" and "ribbon" not in o.name]   # frame the ornament
    pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2

    # oak desk top under the sign (render only)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((0.8, 0.3, 0.02)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((ctr.x, ctr.y + 0.10, lo.z - 0.0100)), verts=bm.verts)
    me = bpy.data.meshes.new("_desk")
    bm.to_mesh(me)
    bm.free()
    desk = bpy.data.objects.new("_desk", me)
    sc.collection.objects.link(desk)
    oak = bpy.data.materials.get("oak_photo") or BB.wood("desk_oak", (0.55, 0.32, 0.13), (0.30, 0.15, 0.05), scale=0.5)
    desk.data.materials.append(oak)

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((3.0, 0.02, 2.0)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((ctr.x, hi.y + 0.12, lo.z + 0.5)), verts=bm.verts)
    me = bpy.data.meshes.new("_wall")
    bm.to_mesh(me)
    bm.free()
    wall = bpy.data.objects.new("_wall", me)
    sc.collection.objects.link(wall)
    wall.data.materials.append(BB.plain("wall_paint", (0.80, 0.76, 0.68), rough=0.9))

    cam = sc.camera
    az, el, dist = math.radians(-22), math.radians(8), 0.42
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.0, 0.0, 0.004))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 85
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _preview()
