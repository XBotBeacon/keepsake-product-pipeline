"""Colour grade + raking-light preview + GLB re-export for kit_engraved_map_plaque.py and its -lite.
Blender side only; run after blender_build.py has built the slug:
    blender -b --factory-startup --python engraved_map_plaque_blender.py -- --samples 128 engraved-map-plaque
    blender -b --factory-startup --python engraved_map_plaque_blender.py -- --samples 128 engraved-map-plaque-lite
1. Grades the materials of THIS kit's .blend (saved): walnut mid-dark brown with visible grain, bright yellow gold
   mirror, muted blue acrylic water, brass pin, engraving near-black. Graded materials get kit-specific names, so
   the GLB bake writes fresh textures instead of reusing the shared walnut one.
2. Renders <slug>_preview.png on a warm grey wall with a low RAKING key light from the left (every layer edge and
   the floating frame throw shadow lines), warm reflection cards out of shot for the gold, a soft fill and a rim.
3. Re-exports <slug>.glb from the graded objects (Draco, baked base-colour textures).
Copies the golden-spike / trout grading approach; does not import or edit any other kit's script."""
import math
import os
import sys

KIT_SLUGS = ("engraved-map-plaque", "engraved-map-plaque-lite")


def _run(slug, view=None):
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
    walnut = BB.wood("emp_walnut", (0.075, 0.034, 0.015), (0.030, 0.013, 0.006), scale=1.1, rough=0.5, coat=0.1)
    gold = BB.plain("emp_gold_mirror", (1.0, 0.56, 0.07), rough=0.16, metal=1.0)
    blue = BB.plain("emp_water_blue", (0.035, 0.16, 0.36), rough=0.05, coat=0.6)
    eng = BB.plain("emp_engrave", (0.014, 0.007, 0.004), rough=0.9)
    brass = BB.plain("emp_brass", (0.85, 0.62, 0.26), rough=0.22, metal=1.0)
    foam = BB.plain("emp_foam", (0.03, 0.03, 0.03), rough=0.95)
    for m, c in ((walnut, (0.20, 0.10, 0.05, 1)), (gold, (1.0, 0.56, 0.07, 1)), (blue, (0.035, 0.16, 0.36, 1)),
                 (eng, (0.014, 0.007, 0.004, 1)), (brass, (0.85, 0.62, 0.26, 1)), (foam, (0.03, 0.03, 0.03, 1))):
        m.diffuse_color = c
    swap = {"walnut": walnut, "gold_mirror": gold, "paint_blue_acrylic": blue, "navy_plastic": blue,
            "engrave_burn": eng, "engrave_burn_dark": eng, "engrave_frost": eng, "brass": brass, "rubber": foam}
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

    # wall right behind the plaque (bumpers keep it ~6 mm off)
    slab("_wall", (3.0, 0.02, 2.4), (ctr.x, hi.y + 0.006 + 0.01, ctr.z), BB.plain("_wall", (0.50, 0.47, 0.43), rough=0.92))
    # warm reflection cards out of shot: the gold mirror picks them up and reads bright yellow
    # a big warm dome of cards in front: the gold at the bottom of every street sees one of them from any angle
    for nm, sz, loc, st in (("_refl_front", (2.4, 0.01, 2.0), (ctr.x, ctr.y - 0.75, ctr.z), 0.55),
                            ("_refl_top", (2.4, 1.2, 0.01), (ctr.x, ctr.y - 0.45, ctr.z + 0.65), 0.45),
                            ("_refl_bot", (2.4, 1.2, 0.01), (ctr.x, ctr.y - 0.45, ctr.z - 0.65), 0.3),
                            ("_refl_left", (0.01, 1.2, 2.0), (ctr.x - 0.8, ctr.y - 0.5, ctr.z), 0.35),
                            ("_refl_right", (0.01, 1.2, 2.0), (ctr.x + 0.8, ctr.y - 0.5, ctr.z), 0.35)):
        card = slab(nm, sz, loc, BB.plain(nm, (0.03, 0.025, 0.02), rough=0.6))
        bs = card.data.materials[0].node_tree.nodes.get("Principled BSDF")
        bs.inputs["Emission Color"].default_value = (1.0, 0.74, 0.34, 1)
        bs.inputs["Emission Strength"].default_value = st
        bs.inputs["Emission Strength"].default_value = st * 2.0
        card.visible_camera = False
        card.visible_shadow = False
        card.visible_diffuse = False          # light the mirror (glossy) only, so the walnut stays mid-dark

    def area(name, loc, power, sz, color, target=None):
        li = bpy.data.lights.new(name, "AREA")
        li.energy, li.size, li.color = power, sz, color
        ob = bpy.data.objects.new(name, li)
        sc.collection.objects.link(ob)
        ob.location = loc
        t = target if target is not None else ctr
        ob.rotation_euler = (t - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return ob

    k = size / 0.33
    # raking key: low from the left, grazing the face, so the frame, the map and the heart throw shadow lines
    area("_key_rake", ctr + Vector((-0.80, -0.22, 0.22)) * k, 30 * k * k, 0.12 * k, (1.0, 0.87, 0.70))
    area("_fill", ctr + Vector((0.45, -0.95, 0.15)) * k, 5.5 * k * k, 0.9 * k, (0.86, 0.90, 1.0))
    area("_rim", ctr + Vector((0.55, -0.25, 0.70)) * k, 6 * k * k, 0.4 * k, (1.0, 0.95, 0.88))
    if sc.world is None:
        sc.world = bpy.data.worlds.new("_world")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs["Color"].default_value = (0.03, 0.03, 0.035, 1)
        bg.inputs["Strength"].default_value = 0.3

    cam = sc.camera
    az, el = math.radians(view[0] if view else -26), math.radians(view[1] if view else 12)
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.0, 0.0, 0.0))
    cam.location = tgt + d * size * (view[2] if view else 2.45)
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 70
    sc.view_settings.exposure = -0.35
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    name = f"{slug}_preview.png" if not view else f"{slug}_view_{int(view[0])}_{int(view[1])}.png"
    sc.render.filepath = os.path.join(out, name) if not view else os.path.join(SCRATCH or out, name)
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)
    if view:
        return

    # ---------------------------------------------------------------- GLB re-export from the graded objects
    for nm in ("emp_walnut.jpg",):      # this kit's own cached bake: re-bake with the current grade
        fp = os.path.join(BB.TEX_DIR, nm)
        if os.path.exists(fp):
            os.remove(fp)
    BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
    print("GLB", os.path.getsize(os.path.join(out, f"{slug}.glb")) / 1e6, "MB", flush=True)


SCRATCH = os.environ.get("EMP_SCRATCH")

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    view = None
    if "--angle" in argv:               # extra check view into $EMP_SCRATCH: --angle az el dist (no GLB)
        i = argv.index("--angle")
        view = (float(argv[i + 1]), float(argv[i + 2]), float(argv[i + 3]))
    for s in [a for a in argv if a in KIT_SLUGS] or [KIT_SLUGS[0]]:
        _run(s, view)
