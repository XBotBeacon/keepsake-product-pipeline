"""Final preview render for kit_tattoo_convention_award_trophy.py (Blender side only). Run after blender_build.py:
    blender -b --factory-startup --python tattoo_convention_award_trophy_blender.py -- --samples 96
Grades the materials in THIS kit's .blend only: the black acrylic machine becomes a glossy black (clear-coat,
low roughness, not metal) and is saved, so `blender_build.py --glb-only <slug>` re-exports the GLB with it. Then
(render only, not saved) birch is graded pale honey with visible grain, walnut mid-dark brown, the engraving dark
burn; adds a light oak desk, a warm cream wall, warm light panels, a low 3/4 camera like the concept, and renders
<slug>_preview.png. Approach copied from golden_spike_layout_plaque_blender.py (not imported)."""
import math
import os
import sys

SLUG = "tattoo-convention-award-trophy"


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

    # saved into the .blend (GLB re-export picks it up): glossy black acrylic, distinct from the walnut
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.node_tree.nodes.get("Principled BSDF") is None:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if m.name.startswith("black_powdercoat"):
            b.inputs["Base Color"].default_value = (0.006, 0.006, 0.007, 1)
            b.inputs["Metallic"].default_value = 0.0
            b.inputs["Roughness"].default_value = 0.22
            if "Coat Weight" in b.inputs:
                b.inputs["Coat Weight"].default_value = 0.5
                b.inputs["Coat Roughness"].default_value = 0.06
            m.diffuse_color = (0.006, 0.006, 0.007, 1)
        elif m.name.startswith("walnut"):
            # real walnut: opaque mid-dark chocolate brown with visible grain along the base. blender_build's grain
            # bands are ~25 mm apart, so a 48 mm deep base shows almost none: tighten them, darken the ramp.
            nt = m.node_tree
            mp = next(n for n in nt.nodes if n.type == "MAPPING")
            mp.inputs["Scale"].default_value = (6.0, 90.0, 6.0)
            wv = next(n for n in nt.nodes if n.type == "TEX_WAVE")
            wv.inputs["Distortion"].default_value = 6.0
            els = next(n for n in nt.nodes if n.type == "VALTORGB").color_ramp.elements
            els[0].color = (0.022, 0.009, 0.004, 1)
            els[-1].color = (0.115, 0.052, 0.022, 1)
            for e in els[1:-1]:
                e.color = (0.065, 0.029, 0.012, 1)
            b.inputs["Roughness"].default_value = 0.72
            b.inputs["Coat Weight"].default_value = 0.0
            if "Specular IOR Level" in b.inputs:
                b.inputs["Specular IOR Level"].default_value = 0.25
            b.inputs["Alpha"].default_value = 1.0
            m.diffuse_color = (0.08, 0.04, 0.018, 1)
    bpy.ops.wm.save_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))

    # render only from here on (not saved)
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.node_tree.nodes.get("Principled BSDF") is None:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if m.name.startswith("birch"):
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
         BB.wood("desk_oak", (0.66, 0.44, 0.22), (0.42, 0.25, 0.10), scale=0.5))
    slab("_wall", (3.0, 0.02, 2.0), (ctr.x, hi.y + 0.12, floor + 0.5),
         BB.plain("wall_paint", (0.86, 0.82, 0.74), rough=0.9))
    # big warm panels out of shot for the gold mirror to pick up (the concept's window light)
    for nm, sz, loc in (("_refl_front", (0.9, 0.01, 1.6), (ctr.x + 0.55, ctr.y - 1.1, floor + 0.9)),
                        ("_refl_left", (0.01, 1.6, 1.2), (ctr.x - 0.9, ctr.y - 0.5, floor + 0.5)),
                        ("_refl_top", (1.2, 1.2, 0.01), (ctr.x, ctr.y - 0.4, floor + 1.2))):
        card = slab(nm, sz, loc, BB.plain(nm, (0.04, 0.03, 0.02), rough=0.6))   # dark base: emission only
        bs = card.data.materials[0].node_tree.nodes.get("Principled BSDF")
        bs.inputs["Emission Color"].default_value = (1.0, 0.78, 0.42, 1)   # warm amber: the gold mirror reads yellow
        bs.inputs["Emission Strength"].default_value = 0.6
        card.visible_camera = False
        card.visible_shadow = False

    sun = bpy.data.lights.new("_sun", "SUN")
    sun.energy = 2.2
    sun.color = (1.0, 0.92, 0.80)
    so = bpy.data.objects.new("_sun", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(55), 0, math.radians(-40))

    cam = sc.camera
    az, el, dist = math.radians(-20), math.radians(10), 0.62
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.0, 0.0, 0.0))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 55
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _preview()
