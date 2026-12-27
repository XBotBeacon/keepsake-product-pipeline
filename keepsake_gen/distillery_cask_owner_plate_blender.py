"""Final preview render for kit_distillery_cask_owner_plate.py (Blender side only). Run after blender_build.py:
    blender -b --factory-startup --python distillery_cask_owner_plate_blender.py -- --samples 96
Grades the walnut in this kit's .blend only (mid brown with visible grain, as the concept photo; blender_build's walnut
renders near-black in the studio light) and the engraving as a dark burn, and saves the .blend, so
`blender_build.py --glb-only <slug>` re-exports the GLB with it. Then adds a light oak desk and a cream wall behind the
plate (which stands on the desk leaning back), warm window light and a low 3/4 camera from the left like the concept,
and renders <slug>_preview.png (desk / wall / lights are not saved). Approach copied from
golden_spike_layout_plaque_blender.py (not imported)."""
import math
import os
import sys

SLUG = "distillery-cask-owner-plate"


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
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--samples" in argv:
        sc.cycles.samples = int(argv[argv.index("--samples") + 1])

    def grade(m, hue=0.5, sat=1.0, val=1.0):
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        links = [l for l in nt.links if l.to_socket == b.inputs["Base Color"]]
        if not links:
            return
        old = next((n for n in nt.nodes if n.type == "HUE_SAT"), None)
        if old is not None:                          # already graded (re-run): just update the values
            old.inputs["Hue"].default_value = hue
            old.inputs["Saturation"].default_value = sat
            old.inputs["Value"].default_value = val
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
        if m.name.startswith("walnut"):
            grade(m, 0.50, 1.1, WALNUT_VAL)
            b.inputs["Roughness"].default_value = 0.55
            m.diffuse_color = (0.30, 0.17, 0.09, 1)
        elif m.name.startswith("engrave_burn") or m.name.startswith("engrave_dark"):
            b.inputs["Base Color"].default_value = (0.012, 0.006, 0.003, 1)
            b.inputs["Roughness"].default_value = 1.0
            for k in ("Specular IOR Level", "Coat Weight", "Sheen Weight"):
                if k in b.inputs:
                    b.inputs[k].default_value = 0.0
            m.diffuse_color = (0.03, 0.014, 0.007, 1)
    bpy.ops.wm.save_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))

    # render only from here on (not saved)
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

    slab("_desk", (1.2, 0.8, 0.02), (ctr.x, ctr.y - 0.15, floor - 0.0100),
         BB.wood("desk_oak", (0.66, 0.44, 0.22), (0.42, 0.25, 0.10), scale=0.5))
    slab("_wall", (2.0, 0.02, 1.2), (ctr.x, hi.y + 0.10, floor + 0.4),
         BB.plain("wall_paint", (0.86, 0.82, 0.74), rough=0.9))
    for nm, sz, loc in (("_soft_front", (0.6, 0.01, 0.6), (ctr.x - 0.35, ctr.y - 0.7, floor + 0.45)),
                        ("_soft_top", (0.8, 0.8, 0.01), (ctr.x, ctr.y - 0.3, floor + 0.8))):
        card = slab(nm, sz, loc, BB.plain(nm, (0.04, 0.03, 0.02), rough=0.6))
        bs = card.data.materials[0].node_tree.nodes.get("Principled BSDF")
        bs.inputs["Emission Color"].default_value = (1.0, 0.86, 0.66, 1)
        bs.inputs["Emission Strength"].default_value = 0.35
        card.visible_camera = False
        card.visible_shadow = False

    sun = bpy.data.lights.new("_sun", "SUN")
    sun.energy = 1.1
    sun.color = (1.0, 0.92, 0.80)
    so = bpy.data.objects.new("_sun", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), 0, math.radians(-35))

    cam = sc.camera
    az, el, dist = math.radians(-22), math.radians(9), 0.40
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.004, 0.0, 0.0))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 55
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


WALNUT_VAL = 0.6

if __name__ == "__main__":
    _preview()
