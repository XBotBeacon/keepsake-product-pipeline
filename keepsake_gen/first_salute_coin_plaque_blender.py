"""Final preview render for kit_first_salute_coin_plaque.py (Blender side only). Run after blender_build.py --no-render:
    blender -b --factory-startup --python first_salute_coin_plaque_blender.py -- --samples 64
Darker solid-walnut tone, pale birch, a struck-silver look on the stand-in coin (noise bump + raised rim, render
only), an oak desk top and a cream wall with a low 3/4 camera like the concept. Does not touch the GLB or the .blend."""
import math
import os
import sys

SLUG = "first-salute-coin-plaque"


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
            grade(m, 0.49, 1.25, 0.45)
            b.inputs["Roughness"].default_value = 0.45
        elif m.name.startswith("birch"):
            grade(m, 0.485, 1.35, 1.0)
        elif m.name.startswith("engrave_burn"):
            b.inputs["Base Color"].default_value = (0.055, 0.022, 0.009, 1)
        elif m.name.startswith("acrylic_clear"):
            b.inputs["Roughness"].default_value = 0.0

    # coin: struck-silver look (render only)
    coin = next(o for o in bpy.data.objects if o.name.startswith("silver_dollar"))
    cm = bpy.data.materials.new("coin_silver_render")
    cm.use_nodes = True
    nt = cm.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.80, 0.79, 0.76, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.32
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (0.5, 0.5, 0.0)
    mp.inputs["Scale"].default_value = (1 / 0.0381, 1 / 0.0381, 1.0)
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "art", SLUG,
                                                  "coin_height_render_only.png"))
    img.image.colorspace_settings.name = "Non-Color"
    img.extension = "CLIP"
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], img.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 900.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 1.0
    bump.inputs["Distance"].default_value = 0.0006
    nt.links.new(img.outputs["Color"], bump.inputs["Height"])
    bump2 = nt.nodes.new("ShaderNodeBump")
    bump2.inputs["Strength"].default_value = 0.05
    nt.links.new(nz.outputs["Fac"], bump2.inputs["Height"])
    nt.links.new(bump2.outputs["Normal"], bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    tone = nt.nodes.new("ShaderNodeMapRange")          # toned field, bright relief
    tone.inputs["To Min"].default_value = 0.45
    tone.inputs["To Max"].default_value = 0.85
    nt.links.new(img.outputs["Color"], tone.inputs["Value"])
    nt.links.new(tone.outputs["Result"], b.inputs["Base Color"])
    coin.data.materials.clear()
    coin.data.materials.append(cm)
    # raised rim
    bm = bmesh.new()
    segs, sides, R, r = 96, 8, 0.0187, 0.0006
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        rings.append([bm.verts.new(((R + r * math.cos(t)) * math.cos(a), (R + r * math.cos(t)) * math.sin(a),
                                    0.0024 + r * math.sin(t) * 0.5))
                      for t in [2 * math.pi * j / sides for j in range(sides)]])
    for i in range(segs):
        for j in range(sides):
            bm.faces.new((rings[i][j], rings[(i + 1) % segs][j], rings[(i + 1) % segs][(j + 1) % sides],
                          rings[i][(j + 1) % sides]))
    me = bpy.data.meshes.new("_coin_rim")
    bm.to_mesh(me)
    bm.free()
    rim = bpy.data.objects.new("_coin_rim", me)
    sc.collection.objects.link(rim)
    rim.data.materials.append(cm)
    for f in rim.data.polygons:
        f.use_smooth = True
    rim.parent = coin
    rim.matrix_parent_inverse.identity()

    bd = bpy.data.objects.get("_backdrop")
    if bd is not None:
        bpy.data.objects.remove(bd)

    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH" and not o.get("component")]
    pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2

    allp = [o.matrix_world @ Vector(v) for o in root.children_recursive if o.type == "MESH" for v in o.bound_box]
    floor = min(p.z for p in allp)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((1.6, 1.0, 0.02)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((ctr.x, ctr.y + 0.25, floor - 0.0100)), verts=bm.verts)
    me = bpy.data.meshes.new("_desk")
    bm.to_mesh(me)
    bm.free()
    desk = bpy.data.objects.new("_desk", me)
    sc.collection.objects.link(desk)
    desk.data.materials.append(BB.wood("desk_oak", (0.55, 0.32, 0.13), (0.30, 0.15, 0.05), scale=0.5))

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((3.0, 0.02, 2.0)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((ctr.x, hi.y + 0.30, floor + 0.5)), verts=bm.verts)
    me = bpy.data.meshes.new("_wall")
    bm.to_mesh(me)
    bm.free()
    wall = bpy.data.objects.new("_wall", me)
    sc.collection.objects.link(wall)
    wall.data.materials.append(BB.plain("wall_paint", (0.78, 0.73, 0.64), rough=0.9))

    cam = sc.camera
    az, el, dist = math.radians(-20), math.radians(8), 0.53
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.002, 0.0, -0.002))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 70
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _preview()
