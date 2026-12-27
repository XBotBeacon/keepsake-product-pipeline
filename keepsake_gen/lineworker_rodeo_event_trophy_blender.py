"""Colour grade + final preview render for kit_lineworker_rodeo_event_trophy.py (Blender side only). Run after
blender_build.py:
    blender -b --factory-startup --python lineworker_rodeo_event_trophy_blender.py -- --samples 96
then re-export the GLB with `blender_build.py --glb-only lineworker-rodeo-event-trophy`.
Same approach as tradeswoman_hex_nut_award_blender.py (copied, not imported). Saved into this kit's .blend (so the
GLB re-export carries it): a clear, saturated glossy YELLOW for the yellow cast acrylic hard hat (render key
yellow_photo, material "yellow_acrylic", which only the hat uses in this .blend; the stock colour reads orange-amber),
the hat's engraved ridge lines a pale frosted yellow (material "engrave_frost", hat only here) and the walnut / birch
engraving near-black. Render only (not saved): walnut graded mid-dark brown, birch honey-beige with visible grain, a light
oak desk, a cream wall, warm window light and a low front-left 3/4 camera like the concept.
Writes <slug>_preview.png."""
import math
import os
import sys

SLUG = "lineworker-rodeo-event-trophy"
YELLOW = (0.56, 0.31, 0.0, 1)      # linear; a clear safety yellow under AgX + warm light (not orange, not cream)
FROST = (0.80, 0.62, 0.22, 1)      # frosted engraving on yellow acrylic: pale yellow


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

    # saved into the .blend (GLB re-export picks it up)
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.node_tree.nodes.get("Principled BSDF") is None:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if m.name.startswith("yellow_acrylic"):
            b.inputs["Base Color"].default_value = YELLOW
            b.inputs["Roughness"].default_value = 0.35
            if "Coat Weight" in b.inputs:
                b.inputs["Coat Weight"].default_value = 0.0
                b.inputs["Coat Roughness"].default_value = 0.05
            m.diffuse_color = YELLOW
        elif m.name.startswith("engrave_frost"):
            b.inputs["Base Color"].default_value = FROST
            b.inputs["Roughness"].default_value = 0.8
            m.diffuse_color = FROST
        elif m.name.startswith("engrave_burn") or m.name.startswith("engrave_dark"):
            b.inputs["Base Color"].default_value = (0.010, 0.005, 0.002, 1)
            b.inputs["Roughness"].default_value = 0.95
    bpy.ops.wm.save_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))

    # render only from here on (not saved): procedural wood grade (the GLB keeps its own baked wood textures)
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.node_tree.nodes.get("Principled BSDF") is None:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if m.name.startswith("walnut"):
            grade(m, 0.49, 1.15, 0.56)             # solid walnut: mid-dark brown, engraving still reads
            b.inputs["Roughness"].default_value = 0.45
        elif m.name.startswith("birch"):
            grade(m, 0.48, 1.9, 0.84)              # honey-beige with visible grain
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
         BB.wood("desk_oak", (0.46, 0.27, 0.12), (0.30, 0.16, 0.06), scale=0.5))
    slab("_wall", (3.0, 0.02, 2.0), (ctr.x, hi.y + 0.16, floor + 0.5),
         BB.plain("wall_paint", (0.86, 0.82, 0.74), rough=0.9))
    for nm, sz, loc in (("_refl_front", (0.9, 0.01, 1.6), (ctr.x + 0.55, ctr.y - 1.1, floor + 0.9)),
                        ("_refl_left", (0.01, 1.6, 1.2), (ctr.x - 0.9, ctr.y - 0.5, floor + 0.5))):
        card = slab(nm, sz, loc, BB.plain(nm, (0.04, 0.03, 0.02), rough=0.6))
        bs = card.data.materials[0].node_tree.nodes.get("Principled BSDF")
        bs.inputs["Emission Color"].default_value = (1.0, 0.90, 0.75, 1)
        bs.inputs["Emission Strength"].default_value = 0.35
        card.visible_camera = False
        card.visible_shadow = False

    sun = bpy.data.lights.new("_sun", "SUN")
    sun.energy = 2.0
    sun.color = (1.0, 0.93, 0.82)
    so = bpy.data.objects.new("_sun", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(55), 0, math.radians(-35))

    cam = sc.camera
    az, el, dist = math.radians(-16), math.radians(12), 0.62
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.0, 0.0, -0.006))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 55
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _preview()
