"""Final preview render for kit_cocktail_competition_coupe_trophy.py (Blender side only). Run after blender_build.py:
    blender -b --factory-startup --python cocktail_competition_coupe_trophy_blender.py -- --samples 96
Brightens the gold mirror material in this kit's .blend only (blender_build's gold_mirror renders dark olive in the
studio light) and saves the .blend, so `blender_build.py --glb-only <slug>` re-exports the GLB with it. Then adds a
light oak desk and a cream wall behind the trophy (the coupe and the engraved front stand in the slotted birch deck), warm window light, a low
3/4 camera like the concept, and renders <slug>_preview.png (desk / wall / lights are not saved)."""
import math
import os
import sys

SLUG = "cocktail-competition-coupe-trophy"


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

    # saved into the .blend (GLB re-export picks it up): bright gold mirror
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.node_tree.nodes.get("Principled BSDF") is None:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if m.name.startswith("gold_mirror"):
            b.inputs["Base Color"].default_value = (1.0, 0.78, 0.05, 1)
            b.inputs["Metallic"].default_value = 1.0
            b.inputs["Roughness"].default_value = 0.05
            m.diffuse_color = (1.0, 0.78, 0.05, 1)
    bpy.ops.wm.save_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))

    # render only from here on (not saved)
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.node_tree.nodes.get("Principled BSDF") is None:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if m.name.startswith("walnut"):
            grade(m, 0.495, 1.25, 0.30)
            b.inputs["Roughness"].default_value = 0.5
        elif m.name.startswith("birch"):
            grade(m, 0.50, 1.9, 0.82)              # pale wood with visible grain (academy / callsign birch grade)
        elif m.name.startswith("engrave_burn") or m.name.startswith("engrave_dark"):
            b.inputs["Base Color"].default_value = (0.012, 0.005, 0.002, 1)
            b.inputs["Roughness"].default_value = 0.85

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

    def slab(name, scale, loc, mat):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        ob.data.materials.append(mat)
        return ob

    slab("_desk", (1.6, 1.0, 0.02), (ctr.x, ctr.y - 0.2, floor - 0.0100),
         BB.wood("desk_oak", (0.26, 0.14, 0.05), (0.15, 0.07, 0.02), scale=0.5))
    slab("_wall", (3.0, 0.02, 2.0), (ctr.x, hi.y + 0.12, floor + 0.5),
         BB.plain("wall_paint", (0.86, 0.82, 0.74), rough=0.9))
    # big warm panels out of shot for the gold mirror to pick up (the concept's window light)
    # camera is front-right, so the gold (facing -Y) mirrors what is front-LEFT and in front: panels go there
    for nm, sz, loc in (("_refl_front", (1.6, 0.01, 1.0), (ctr.x - 0.35, ctr.y - 0.9, floor + 0.62)),
                        ("_refl_left", (0.01, 1.6, 1.2), (ctr.x - 0.9, ctr.y - 0.5, floor + 0.5)),
                        ("_refl_top", (1.2, 1.2, 0.01), (ctr.x, ctr.y - 0.4, floor + 1.2))):
        card = slab(nm, sz, loc, BB.plain(nm, (0.04, 0.03, 0.02), rough=0.6))   # dark base: emission only
        bs = card.data.materials[0].node_tree.nodes.get("Principled BSDF")
        bs.inputs["Emission Color"].default_value = (1.0, 0.80, 0.42, 1)   # warm amber: the gold mirror reads yellow
        bs.inputs["Emission Strength"].default_value = 1.6
        card.visible_camera = False
        card.visible_shadow = False
    # the gold (vertical, seen from above-front) mirrors the desk in front of it: a glossy-only warm card lying just
    # over the desk there makes the reflection bright yellow mirror instead of desk tan (no light, no shadow, unseen)
    fl = slab("_refl_floor", (2.4, 2.0, 0.002), (ctr.x - 0.3, ctr.y - 0.9, floor + 0.004),
              BB.plain("_refl_floor", (0.04, 0.03, 0.02), rough=0.6))
    bs = fl.data.materials[0].node_tree.nodes.get("Principled BSDF")
    bs.inputs["Emission Color"].default_value = (1.0, 0.70, 0.08, 1)
    bs.inputs["Emission Strength"].default_value = 1.4
    fl.visible_camera = fl.visible_shadow = fl.visible_diffuse = fl.visible_transmission = False
    fl.visible_volume_scatter = False
    # a bright warm strip in the floor card: the window-light highlight band the concept's gold mirror shows
    st = slab("_refl_strip", (0.9, 0.07, 0.002), (ctr.x - 0.36, ctr.y - 1.0, floor + 0.006),
              BB.plain("_refl_strip", (0.04, 0.03, 0.02), rough=0.6))
    bs = st.data.materials[0].node_tree.nodes.get("Principled BSDF")
    bs.inputs["Emission Color"].default_value = (1.0, 0.90, 0.55, 1)
    bs.inputs["Emission Strength"].default_value = 5.0
    fl = st
    fl.visible_camera = fl.visible_shadow = fl.visible_diffuse = fl.visible_transmission = False
    fl.visible_volume_scatter = False

    sun = bpy.data.lights.new("_sun", "SUN")
    sun.energy = 2.2
    sun.color = (1.0, 0.92, 0.80)
    so = bpy.data.objects.new("_sun", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(55), 0, math.radians(-40))

    cam = sc.camera
    az, el, dist = math.radians(18), math.radians(14), 0.66
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.006, 0.0, -0.004))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 55
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _preview()
