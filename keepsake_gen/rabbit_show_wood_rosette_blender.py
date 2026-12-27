"""Colour grade + final preview for kit_rabbit_show_wood_rosette.py (Blender side only). Run after
blender_build.py --no-render rabbit-show-wood-rosette:
    blender -b --factory-startup --python rabbit_show_wood_rosette_blender.py -- --samples 96
then re-export the GLB with the graded materials:
    blender -b --factory-startup --python blender_build.py -- --glb-only rabbit-show-wood-rosette

Saved into THIS kit's .blend (so the GLB re-export carries them); each graded material is renamed with an rsr_
prefix so blender_build's shared bake cache (05_3D_Models/_textures/<material>.jpg) bakes fresh textures instead
of reusing another kit's walnut / birch:
  walnut   opaque mid-dark chocolate brown with visible grain, satin (roughness 0.6, no clear coat)
  birch    pale honey-beige with soft grain
  teal     teal cast acrylic, clearly teal (linear 0.02 / 0.33 / 0.25), gloss with a light coat
  engraving on the teal: frosted pale teal-white (what a raster engrave on coloured cast acrylic looks like)
  engraving on walnut (the eye): near-black burn
Render only (not saved): a warm cream wall the rosette hangs on, an oak shelf below, a warm sun, and a 3/4 camera
like the concept. Writes <slug>_preview.png. Approach as tattoo_convention_award_trophy_blender.py (not imported).
"""
import math
import os
import sys

SLUG = "rabbit-show-wood-rosette"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 96


def _grade_wood(m, light, dark, grain_scale, distortion, rough):
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    mp = next(n for n in nt.nodes if n.type == "MAPPING")
    mp.inputs["Scale"].default_value = grain_scale
    wv = next(n for n in nt.nodes if n.type == "TEX_WAVE")
    wv.inputs["Distortion"].default_value = distortion
    els = next(n for n in nt.nodes if n.type == "VALTORGB").color_ramp.elements
    els[0].color = (*dark, 1)
    els[-1].color = (*light, 1)
    for e in els[1:-1]:
        e.color = (*[(2 * l + d) / 3 for l, d in zip(light, dark)], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = 0.0
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.3
    m.diffuse_color = (*[(l + d) / 2 for l, d in zip(light, dark)], 1)


def _grade():
    import bpy
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.node_tree.nodes.get("Principled BSDF") is None or m.name.startswith("rsr_"):
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if m.name.startswith("walnut"):
            _grade_wood(m, (0.125, 0.058, 0.026), (0.030, 0.013, 0.006), (5.0, 70.0, 5.0), 6.0, 0.6)
            m.name = "rsr_walnut"
        elif m.name.startswith("birch"):
            _grade_wood(m, (0.80, 0.62, 0.38), (0.60, 0.43, 0.24), (1.6, 18.0, 1.6), 8.0, 0.62)
            m.name = "rsr_birch"
        elif m.name.startswith("teal_acrylic"):
            c = (0.012, 0.250, 0.185)
            b.inputs["Base Color"].default_value = (*c, 1)
            b.inputs["Roughness"].default_value = 0.18
            b.inputs["Metallic"].default_value = 0.0
            b.inputs["Coat Weight"].default_value = 0.35
            if "Coat Roughness" in b.inputs:
                b.inputs["Coat Roughness"].default_value = 0.05
            m.diffuse_color = (*c, 1)
            m.name = "rsr_teal_acrylic"
        elif m.name.startswith("engrave_frost"):
            c = (0.46, 0.66, 0.61)
            b.inputs["Base Color"].default_value = (*c, 1)
            b.inputs["Roughness"].default_value = 0.88
            b.inputs["Transmission Weight"].default_value = 0.0
            b.inputs["Coat Weight"].default_value = 0.0
            m.diffuse_color = (*c, 1)
            m.name = "rsr_engrave_frost"
        elif m.name.startswith("engrave_burn_dark"):
            c = (0.010, 0.005, 0.003)
            b.inputs["Base Color"].default_value = (*c, 1)
            b.inputs["Roughness"].default_value = 0.9
            m.diffuse_color = (*c, 1)
            m.name = "rsr_engrave_dark"
    # tails: grain runs down each tail (as in the concept), so they get a copy with the bands along local y
    wal = bpy.data.materials.get("rsr_walnut")
    if wal is not None and bpy.data.materials.get("rsr_walnut_tails") is None:
        tm = wal.copy()
        tm.name = "rsr_walnut_tails"
        mp = next(n for n in tm.node_tree.nodes if n.type == "MAPPING")
        mp.inputs["Scale"].default_value = (70.0, 5.0, 5.0)     # bands vary across x: lines run down the tail
        wv = next(n for n in tm.node_tree.nodes if n.type == "TEX_WAVE")
        wv.bands_direction = "X"
        for o in bpy.data.objects:
            if o.type == "MESH" and o.name.startswith("tails"):
                for s in o.material_slots:
                    if s.material is wal:
                        s.material = tm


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
    sc.cycles.samples = SAMPLES
    _grade()
    bpy.ops.wm.save_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    print("GRADED + SAVED", [m.name for m in bpy.data.materials if m.name.startswith("rsr_")], flush=True)

    # ---- render only from here on (not saved)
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

    # wall right behind the tails (the rosette hangs on it), an oak shelf top under the tail tips
    slab("_wall", (3.0, 0.02, 2.0), (ctr.x, hi.y + 0.0103, floor + 0.6),
         BB.plain("wall_paint", (0.80, 0.74, 0.64), rough=0.92))
    slab("_shelf", (1.4, 0.30, 0.03), (ctr.x, hi.y - 0.15, floor - 0.0152),
         BB.wood("shelf_oak", (0.60, 0.36, 0.16), (0.36, 0.19, 0.07), scale=0.6))

    sun = bpy.data.lights.new("_sun", "SUN")
    sun.energy = 2.4
    sun.color = (1.0, 0.90, 0.76)
    so = bpy.data.objects.new("_sun", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), 0, math.radians(-35))

    cam = sc.camera
    az, el, dist = math.radians(-18), math.radians(6), 0.66
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.location = ctr + d * dist
    cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 55
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _preview()
