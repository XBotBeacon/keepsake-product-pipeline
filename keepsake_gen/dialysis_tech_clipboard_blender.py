"""Final preview render for kit_dialysis_tech_clipboard.py (Blender side only). Run after blender_build.py:
    blender -b --factory-startup --python dialysis_tech_clipboard_blender.py -- --samples 96
Approach copied from golden_spike_layout_plaque_blender.py (not imported). Grades the materials in THIS kit's .blend
and saves it, so `blender_build.py --glb-only <slug>` re-exports the GLB with them: birch as pale honey wood with
visible grain, the engraving dark brown, the clip as bright polished steel. Then adds a light oak desk and a cream
wall that the clipboard leans on, warm window light panels, a low 3/4 camera like the concept, and renders
<slug>_preview.png (desk / wall / lights are not saved)."""
import math
import os
import sys

SLUG = "dialysis-tech-clipboard"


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

    # ---- saved into the .blend (GLB re-export bakes these)
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.node_tree.nodes.get("Principled BSDF") is None:
            continue
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        if m.name.startswith("birch"):
            ramp = next((n for n in nt.nodes if n.type == "VALTORGB"), None)
            if ramp is not None:                       # pale honey birch, grain visible but soft
                els = ramp.color_ramp.elements
                els[0].color = (0.56, 0.38, 0.17, 1)
                els[-1].color = (0.66, 0.48, 0.25, 1)
                for e in els[1:-1]:
                    e.color = (0.63, 0.45, 0.225, 1)
            mp = next((n for n in nt.nodes if n.type == "MAPPING"), None)
            if mp is not None:
                mp.inputs["Scale"].default_value = (2.2, 9.0, 2.2)
            b.inputs["Roughness"].default_value = 0.62
            b.inputs["Coat Weight"].default_value = 0.05
            m.diffuse_color = (0.63, 0.45, 0.22, 1)
        elif m.name.startswith("engrave_burn") or m.name.startswith("engrave_dark"):
            b.inputs["Base Color"].default_value = (0.022, 0.008, 0.003, 1)
            b.inputs["Roughness"].default_value = 0.85
            m.diffuse_color = (0.022, 0.008, 0.003, 1)
        elif m.name.startswith("brushed_alu"):
            b.inputs["Base Color"].default_value = (0.86, 0.86, 0.87, 1)
            b.inputs["Metallic"].default_value = 1.0
            b.inputs["Roughness"].default_value = 0.16
            b.inputs["Anisotropic"].default_value = 0.2
            m.diffuse_color = (0.86, 0.86, 0.87, 1)
    bpy.ops.wm.save_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))

    # ---- render only from here on (not saved)
    bd = bpy.data.objects.get("_backdrop")
    if bd is not None:
        bpy.data.objects.remove(bd)
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    parts = [o for o in objs if not o.get("component")]
    pts = [o.matrix_world @ Vector(v) for o in parts for v in o.bound_box]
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

    slab("_desk", (2.0, 1.2, 0.02), (ctr.x, ctr.y - 0.3, floor - 0.0100),
         BB.wood("desk_oak", (0.36, 0.18, 0.065), (0.17, 0.075, 0.025), scale=0.5))
    # wall touching the board's top-rear edge (it leans on it)
    slab("_wall", (3.0, 0.02, 2.0), (ctr.x, hi.y + 0.0102, floor + 0.8),
         BB.plain("wall_paint", (0.86, 0.83, 0.77), rough=0.9))
    for nm, sz, loc in (("_refl_front", (0.9, 0.01, 1.2), (ctr.x + 0.5, ctr.y - 1.1, floor + 0.8)),
                        ("_refl_left", (0.01, 1.4, 1.0), (ctr.x - 0.9, ctr.y - 0.5, floor + 0.6)),
                        ("_refl_top", (1.2, 1.2, 0.01), (ctr.x, ctr.y - 0.4, floor + 1.3))):
        card = slab(nm, sz, loc, BB.plain(nm, (0.04, 0.03, 0.02), rough=0.6))
        bs = card.data.materials[0].node_tree.nodes.get("Principled BSDF")
        bs.inputs["Emission Color"].default_value = (1.0, 0.90, 0.75, 1)
        bs.inputs["Emission Strength"].default_value = 0.5
        card.visible_camera = False
        card.visible_shadow = False

    sun = bpy.data.lights.new("_sun", "SUN")
    sun.energy = 1.6
    sun.color = (1.0, 0.93, 0.82)
    so = bpy.data.objects.new("_sun", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), 0, math.radians(-35))

    cam = sc.camera
    az, el, dist = math.radians(-22), math.radians(14), 0.62
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.0, 0.0, 0.004))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 50
    sc.render.resolution_x, sc.render.resolution_y = 1200, 1200
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _preview()
