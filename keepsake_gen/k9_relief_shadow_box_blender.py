"""Colour grade + final preview for kit_k9_relief_shadow_box.py (Blender side only). Run after blender_build.py:
    blender -b --factory-startup --python k9_relief_shadow_box_blender.py -- [--samples 128] [--no-render]
Grades THIS kit's .blend only (approach copied from golden_spike_layout_plaque_blender.py, nothing imported from it):
walnut mid-dark brown with visible grain, birch honey-beige, gold mirror bright yellow, engraving near-black. The
graded materials are renamed (k9rsb_*) and saved into the .blend, so `blender_build.py --glb-only <slug>` bakes
fresh base-colour textures from them (the shared _textures cache is keyed by material name). Then adds an oak shelf
and a warm wall, a raking light from the upper left so the relief steps and spacer gaps throw shadows, and renders
<slug>_preview.png (shelf / wall / lights are not saved)."""
import math
import os
import sys

SLUG = "k9-relief-shadow-box"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 128
RENDER = "--no-render" not in argv


def main():
    import bpy
    import bmesh
    from mathutils import Vector
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    sc = bpy.context.scene
    sc.cycles.samples = SAMPLES

    def grade(m, hue=0.5, sat=1.0, val=1.0):
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        links = [lk for lk in nt.links if lk.to_socket == b.inputs["Base Color"]]
        if not links:
            return
        src = links[0].from_socket
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Hue"].default_value = hue
        hsv.inputs["Saturation"].default_value = sat
        hsv.inputs["Value"].default_value = val
        nt.links.new(src, hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], b.inputs["Base Color"])

    # ---- saved grade (GLB re-export bakes these)
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.node_tree.nodes.get("Principled BSDF") is None or m.name.startswith("k9rsb_"):
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if m.name.startswith("walnut"):
            grade(m, 0.497, 1.25, 0.40)                 # mid-dark brown, grain kept
            b.inputs["Roughness"].default_value = 0.5
            m.diffuse_color = (0.16, 0.085, 0.045, 1)
            m.name = "k9rsb_walnut"
        elif m.name.startswith("birch"):
            grade(m, 0.505, 1.75, 0.86)                 # honey-beige with visible grain
            m.diffuse_color = (0.70, 0.50, 0.28, 1)
            m.name = "k9rsb_birch"
        elif m.name.startswith("gold_mirror"):
            b.inputs["Base Color"].default_value = (1.0, 0.76, 0.22, 1)
            b.inputs["Metallic"].default_value = 1.0
            b.inputs["Roughness"].default_value = 0.3
            m.diffuse_color = (1.0, 0.76, 0.22, 1)
            m.name = "k9rsb_gold_mirror"
        elif m.name.startswith("engrave"):
            b.inputs["Base Color"].default_value = (0.012, 0.006, 0.003, 1)
            b.inputs["Roughness"].default_value = 0.85
            m.diffuse_color = (0.012, 0.006, 0.003, 1)
        elif m.name.startswith("brass"):
            b.inputs["Base Color"].default_value = (0.95, 0.68, 0.25, 1)
            m.diffuse_color = (0.95, 0.68, 0.25, 1)
    bpy.ops.wm.save_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    if not RENDER:
        return

    # ---- render-only staging
    bd = bpy.data.objects.get("_backdrop")
    if bd is not None:
        bpy.data.objects.remove(bd)
    for o in list(sc.objects):
        if o.type == "LIGHT":
            o.data.energy *= 0.35                       # keep the studio fill low: the raking key does the work
            if o.data.type == "AREA":
                o.data.size *= 4.0                      # soft edge on the arch's light patch (read as a glass dome)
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

    slab("_shelf", (1.4, 0.7, 0.02), (ctr.x, ctr.y - 0.12, floor - 0.0102),
         BB.wood("shelf_oak", (0.62, 0.42, 0.22), (0.40, 0.24, 0.10), scale=0.5))
    slab("_wall", (3.0, 0.02, 2.0), (ctr.x, hi.y + 0.03, floor + 0.6),
         BB.plain("wall_paint", (0.80, 0.77, 0.71), rough=0.9))
    # warm emissive cards out of shot: the gold mirror reflects them as bright yellow
    for nm, sz, loc in (("_refl_front", (0.9, 0.01, 1.2), (ctr.x + 0.3, ctr.y - 1.0, floor + 0.7)),
                        ("_refl_top", (1.0, 1.0, 0.01), (ctr.x, ctr.y - 0.5, floor + 1.3))):
        card = slab(nm, sz, loc, BB.plain(nm, (0.03, 0.02, 0.01), rough=0.6))
        bs = card.data.materials[0].node_tree.nodes.get("Principled BSDF")
        bs.inputs["Emission Color"].default_value = (1.0, 0.78, 0.45, 1)
        bs.inputs["Emission Strength"].default_value = 2.2
        card.visible_camera = False
        card.visible_shadow = False
    # raking key: a sun low from the upper left, grazing across the relief (layer edges and gaps cast shadows)
    sun = bpy.data.lights.new("_rake", "SUN")
    sun.energy = 0.7                                # low: its arch-shaped light patch read like a glass dome at 1.6
    sun.angle = math.radians(3)
    sun.color = (1.0, 0.93, 0.82)
    so = bpy.data.objects.new("_rake", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(60), 0, math.radians(-35))
    # raking key into the box: a small spot just outside the opening, front-left, grazing the relief at ~30 deg
    med = Vector((ctr.x, lo.y + 0.0, lo.z + 0.2075))
    med.y = hi.y - 0.012
    # (a spot outside the opening cast a hard arch-shaped shadow and showed as a glint: it now sits INSIDE the box,
    # tucked behind the left stile, grazing across the relief from the side like a hidden LED, invisible to camera)
    spot = bpy.data.lights.new("_rake_spot", "SPOT")
    spot.energy = 2.5
    spot.shadow_soft_size = 0.02
    spot.spot_size = math.radians(120)
    spot.spot_blend = 1.0
    spot.color = (1.0, 0.9, 0.76)
    sp = bpy.data.objects.new("_rake_spot", spot)
    sc.collection.objects.link(sp)
    sp.location = Vector((ctr.x - 0.115, med.y - 0.045, med.z + 0.05))
    sp.rotation_euler = (med - sp.location).to_track_quat("-Z", "Y").to_euler()
    sp.visible_camera = False
    sp.visible_glossy = False
    fill = bpy.data.lights.new("_fill", "AREA")
    fill.energy = 25
    fill.size = 0.6
    fo = bpy.data.objects.new("_fill", fill)
    sc.collection.objects.link(fo)
    fo.location = ctr + Vector((0.35, -0.7, 0.15))
    fo.rotation_euler = (ctr - fo.location).to_track_quat("-Z", "Y").to_euler()

    cam = sc.camera
    az, el, dist = math.radians(12), math.radians(10), 0.86   # near-front so the right stile does not hide the nose
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.0, -0.01, -0.005))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 50
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    main()
