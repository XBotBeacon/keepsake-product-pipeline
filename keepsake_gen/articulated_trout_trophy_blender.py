"""Colour grade + raking-light preview + GLB re-export for kit_articulated_trout_trophy.py and its -lite.
Blender side only; run after blender_build.py has built the slug:
    blender -b --factory-startup --python articulated_trout_trophy_blender.py -- --samples 128 articulated-trout-trophy
    blender -b --factory-startup --python articulated_trout_trophy_blender.py -- --samples 128 articulated-trout-trophy-lite
1. Grades the materials of THIS kit's .blend (saved): walnut mid-dark brown with visible grain, birch honey-beige
   with grain, translucent green acrylic (the light-catching lateral line), engraving near-black. Graded materials
   get kit-specific names, so the GLB bake writes fresh textures instead of reusing the shared walnut / birch ones.
2. Renders <slug>_preview.png on a dark slate desk against a warm grey wall with a low RAKING key light from the left
   (so every layer edge throws a shadow line), a soft fill and a rim light (scene items are not saved).
3. Re-exports <slug>.glb from the graded objects (Draco, baked base-colour textures).
Copies the golden-spike grading approach; does not import or edit any other kit's script."""
import math
import os
import sys

KIT_SLUGS = ("articulated-trout-trophy", "articulated-trout-trophy-lite")


def _run(slug):
    import bpy
    import bmesh
    from mathutils import Vector
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blender_build as BB
    out = os.path.join(BB.MODELS, slug)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
    BB.setup_render()
    sc = bpy.context.scene

    # ---------------------------------------------------------------- grade (saved)
    walnut = BB.wood("att_walnut", (0.085, 0.039, 0.017), (0.040, 0.018, 0.008), scale=1.1, rough=0.5, coat=0.1)
    birch = BB.wood("att_birch", (0.73, 0.47, 0.215), (0.58, 0.355, 0.145), scale=1.3, rough=0.55, coat=0.12)
    green = BB.plain("att_green_acrylic", (0.06, 0.55, 0.16), rough=0.06, trans=0.82, ior=1.49, coat=0.4)
    eng = BB.plain("att_engrave", (0.018, 0.010, 0.006), rough=0.9)
    gb = green.node_tree.nodes.get("Principled BSDF")
    gb.inputs["Base Color"].default_value = (0.06, 0.55, 0.16, 1)
    green.diffuse_color = (0.06, 0.55, 0.16, 1)
    walnut.diffuse_color = (0.18, 0.09, 0.045, 1)
    birch.diffuse_color = (0.74, 0.54, 0.31, 1)
    eng.diffuse_color = (0.018, 0.010, 0.006, 1)
    swap = {"walnut": walnut, "birch": birch, "paint_green_acrylic": green, "forest_paint": green,
            "engrave_burn": eng, "engrave_burn_dark": eng}
    root = bpy.data.objects[slug]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    for o in objs:
        for s in o.material_slots:
            m = s.material
            if m is None:
                continue
            base = m.name.split(".")[0]
            if base in swap:
                s.material = swap[base]
    bpy.ops.wm.save_mainfile(filepath=os.path.join(out, f"{slug}.blend"))

    # ---------------------------------------------------------------- scene (render only, not saved)
    for ob in list(bpy.data.objects):
        if ob.type == "LIGHT" or ob.name.startswith("_backdrop"):
            bpy.data.objects.remove(ob)
    parts = [o for o in objs if not o.get("component")]
    pts = [o.matrix_world @ Vector(v) for o in parts for v in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2
    floor = lo.z
    size = (hi - lo).length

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

    slab("_desk", (3.0, 2.0, 0.02), (ctr.x, ctr.y + 0.3, floor - 0.0100),
         BB.plain("_slate", (0.055, 0.058, 0.06), rough=0.55))
    slab("_wall", (4.0, 0.02, 2.5), (ctr.x, hi.y + 0.35, floor + 1.0), BB.plain("_wall", (0.46, 0.44, 0.41), rough=0.9))

    def area(name, loc, power, sz, color, target=None):
        li = bpy.data.lights.new(name, "AREA")
        li.energy, li.size, li.color = power, sz, color
        ob = bpy.data.objects.new(name, li)
        sc.collection.objects.link(ob)
        ob.location = loc
        t = target if target is not None else ctr
        ob.rotation_euler = (t - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return ob

    k = size / 0.35
    # raking key: low from the left and a little in front, so the stone steps and section layers cast shadow lines
    area("_key_rake", ctr + Vector((-0.75, -0.30, 0.10)) * k, 26 * k * k, 0.14 * k, (1.0, 0.86, 0.68))
    area("_fill", ctr + Vector((0.55, -0.85, 0.35)) * k, 5 * k * k, 0.8 * k, (0.85, 0.90, 1.0))
    area("_rim", ctr + Vector((0.35, 0.70, 0.55)) * k, 9 * k * k, 0.4 * k, (1.0, 0.95, 0.88))
    area("_top", ctr + Vector((0.0, -0.1, 0.9)) * k, 3 * k * k, 1.0 * k, (1.0, 0.97, 0.92))
    if sc.world is None:
        sc.world = bpy.data.worlds.new("_world")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs["Color"].default_value = (0.03, 0.03, 0.035, 1)
        bg.inputs["Strength"].default_value = 0.25

    cam = sc.camera
    az, el = math.radians(-24), math.radians(16)
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.0, 0.0, -0.004))
    cam.location = tgt + d * size * 1.85
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 68
    sc.view_settings.exposure = -0.45
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)

    # ---------------------------------------------------------------- GLB re-export from the graded objects
    for nm in ("att_walnut.jpg", "att_birch.jpg"):      # this kit's own cached bakes: re-bake with the current grade
        fp = os.path.join(BB.TEX_DIR, nm)
        if os.path.exists(fp):
            os.remove(fp)
    BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
    print("GLB", os.path.getsize(os.path.join(out, f"{slug}.glb")) / 1e6, "MB", flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for s in [a for a in argv if a in KIT_SLUGS] or [KIT_SLUGS[0]]:
        _run(s)
