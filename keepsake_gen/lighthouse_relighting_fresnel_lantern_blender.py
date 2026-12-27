"""Grade + lit studio renders for kit_lighthouse_relighting_fresnel_lantern.py (Blender side only).
Run after blender_build.py has built the slug:

  1. grade (saved into this kit's .blend, so `blender_build.py --glb-only <slug>` re-exports the GLB with it):
     blender -b --factory-startup --python lighthouse_relighting_fresnel_lantern_blender.py -- grade
     Walnut mid-dark brown with grain, birch honey-beige with grain, dark engraving, frosted lens score rings,
     brighter brass. Graded materials keep their family prefix (walnut_, birch_, engrave_) so the shared studio
     look still recognises them.
  2. preview (render only, nothing saved): the house studio look (studio_render.py exec'd in memory, as the
     2026-12-24 render_targets.py does) plus the lantern LIT: warm LED glow in the light window, the score rings
     of the eight lens discs catching the light, and small warm lights on the axis that throw the glow onto the
     posts and deck.
     blender ... -- preview --samples 128 [--az -22 --el 12]            -> 05_3D_Models/<slug>/<slug>_preview.png
     blender ... -- preview --unlit ...                                  -> <slug>_preview_unlit.png
     blender ... -- preview --turn 30 ...                                -> <slug>_preview_turned.png (lens turned)
  3. main (render only): 09_Ideabook/image_queue/out/blender/<slug>/main.png (1536x1024), main_sq.png (1024x1024)
     and measure.json (model bbox, README W/H, rendered silhouette W/H of the cut parts).
     blender ... -- main --samples 160 [--az -22 --el 12]
Copies the approach of golden_spike_layout_plaque_blender.py / render_targets.py; imports and edits neither.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

SLUG = "lighthouse-relighting-fresnel-lantern"
KG = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(KG, "..", ".."))
MODELS = os.path.join(ROOT, "05_3D_Models")
MAIN_OUT = os.path.join(ROOT, "09_Ideabook", "image_queue", "out", "blender", SLUG)
SCRATCH = os.path.join(os.environ.get("TEMP", KG), "lh_studio_scratch")
MM = 0.001
README_W, README_H = 150.0, 240.0

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "preview"
SAMPLES, AZ, EL, LIT, TURN = 128, -22.0, 12.0, True, 0.0
DRY = os.environ.get("LH_DRY") == "1"      # measure only, no render
i = 1
while i < len(argv):
    a = argv[i]
    if a == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    if a == "--az":
        AZ = float(argv[i + 1]); i += 2; continue
    if a == "--el":
        EL = float(argv[i + 1]); i += 2; continue
    if a == "--unlit":
        LIT = False; i += 1; continue
    if a == "--turn":
        TURN = float(argv[i + 1]); i += 2; continue
    i += 1


# ------------------------------------------------------------------ 1. grade (saved)
def grade():
    sys.path.insert(0, KG)
    sys.argv = ["blender", "--", "--no-render", "__none__"]
    import blender_build as BB
    path = os.path.join(MODELS, SLUG, f"{SLUG}.blend")
    bpy.ops.wm.open_mainfile(filepath=path)
    BB.setup_render()
    walnut = BB.wood("walnut_lh", (0.085, 0.039, 0.017), (0.040, 0.018, 0.008), scale=1.1, rough=0.5, coat=0.1)
    birch = BB.wood("birch_lh", (0.73, 0.47, 0.215), (0.58, 0.355, 0.145), scale=1.3, rough=0.55, coat=0.12)
    eng = BB.plain("engrave_burn_dark_lh", (0.018, 0.010, 0.006), rough=0.9)
    frost = BB.plain("engrave_frost_lens_lh", (0.93, 0.92, 0.88), rough=0.6)
    brass = BB.plain("brass_lh", (0.90, 0.66, 0.26), rough=0.22, metal=1.0)
    clear = BB.plain("acrylic_clear_lh", (0.95, 0.97, 0.98), rough=0.02, trans=1.0)   # 6 mm lenses are clear, not frosted
    clear.diffuse_color = (0.92, 0.95, 0.97, 0.35)
    walnut.diffuse_color = (0.18, 0.09, 0.045, 1)
    birch.diffuse_color = (0.74, 0.54, 0.31, 1)
    eng.diffuse_color = (0.018, 0.010, 0.006, 1)
    frost.diffuse_color = (0.93, 0.92, 0.88, 1)
    brass.diffuse_color = (0.90, 0.66, 0.26, 1)
    root = bpy.data.objects[SLUG]
    for o in root.children_recursive:
        if o.type != "MESH":
            continue
        acrylic = str(o.get("material", "")).startswith("acrylic")
        for s in o.material_slots:
            m = s.material
            if m is None:
                continue
            base = m.name.split(".")[0]
            if base == "walnut":
                s.material = walnut
            elif base == "birch":
                s.material = birch
            elif base in ("engrave_burn", "engrave_burn_dark"):
                s.material = frost if acrylic else eng
            elif base == "brass":
                s.material = brass
            elif base in ("acrylic_frost", "acrylic_clear"):
                s.material = clear
    bpy.ops.wm.save_mainfile(filepath=path)
    print("GRADED", path, flush=True)


# ------------------------------------------------------------------ studio look (exec'd in memory)
def studio_ns(res):
    os.makedirs(SCRATCH, exist_ok=True)
    src_path = os.path.join(KG, "studio_render.py")
    src = open(src_path, encoding="utf-8").read().rstrip()
    assert src.endswith("main()")
    src = src[: -len("main()")]
    ns = {"__name__": "studio_render_lh", "__file__": src_path}
    saved = sys.argv
    sys.argv = ["blender", "--", "--out", SCRATCH, "--samples", str(SAMPLES), "--res", str(res[0]), str(res[1])]
    exec(compile(src, src_path, "exec"), ns)
    sys.argv = saved
    return ns


def warm_glow_mat(name, strength, base=(1.0, 0.86, 0.62), emit=(1.0, 0.60, 0.26), trans=0.0, rough=0.4):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = 1.49
    b.inputs["Emission Color"].default_value = (*emit, 1)
    b.inputs["Emission Strength"].default_value = strength
    m.diffuse_color = (*base, 1)
    return m


def point(name, loc, power, radius=0.004, color=(1.0, 0.62, 0.30)):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = power
    ld.shadow_soft_size = radius
    ld.color = color
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.visible_glossy = False          # no hot specks mirrored in, or seen through, the lens discs
    o.visible_transmission = False
    return o


def stage(ns, res):
    root, objs = ns["load"](SLUG)
    for o in objs:                                     # the puck is inside the plinth: not seen, not needed
        if o.name.startswith(("led_puck_light",) + tuple(x for x in os.environ.get("LH_HIDE", "").split(",") if x)):
            o.hide_render = True
    if TURN:
        # lens stack, rod, spacers, collars and finial turn together about the axis
        turn = Matrix.Rotation(math.radians(TURN), 4, "Z")
        for o in objs:
            if o.name.startswith(("fresnel_lens", "brass_rod", "brass_spacer", "brass_collar", "finial_")):
                o.matrix_world = turn @ o.matrix_world
    ns["RES"] = res
    ns["setup_render"]()
    notes = ns["rematerial"]([o for o in objs if o.type == "MESH" and not o.hide_render])
    lo, hi = ns["bbox"](objs)
    ns["build_room"](lo, hi, False)
    # the engraved name is a light burn (tan-brown), quieter than the lit lens
    tan = ns["mat_engrave"]((0.20, 0.105, 0.045))
    for o in objs:
        if o.name.startswith("wall_front"):
            for sl in o.material_slots:
                if sl.material and sl.material.name.startswith("studio_engrave"):
                    sl.material = tan
    # satin brass: a mirror-polished spacer picks up the bright window as hot blobs
    bm = bpy.data.materials.get("brass_lh")
    if bm is not None and bm.node_tree.nodes.get("Principled BSDF") is not None:
        bm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.5
    if LIT:
        ring = warm_glow_mat("lh_lens_ring_glow", 5.0)
        rim = warm_glow_mat("lh_lens_rim_glow", 0.9, base=(1.0, 0.92, 0.78), trans=0.75, rough=0.15)
        window = warm_glow_mat("lh_window_glow", 1.4, base=(1.0, 0.93, 0.80), trans=0.5, rough=0.3)
        done = set()
        for o in objs:
            if o.name.startswith("fresnel_lens"):
                for sl in o.material_slots:
                    if sl.material and "frost" in sl.material.name:
                        sl.material = ring
                me = o.data
                if me.name not in done:            # edge glow: the LED light leaves the discs through their rims
                    done.add(me.name)
                    me.materials.append(rim)
                    k = len(me.materials) - 1
                    for f in me.polygons:
                        if abs(f.normal.z) < 0.5:
                            f.material_index = k
            if o.name.startswith("light_window"):
                for sl in o.material_slots:
                    sl.material = window
        # no point lights on the axis (they made hot blobs on the brass spacers): the emissive window, rims
        # and rings light the posts and deck. The room is a little darker so the glow reads.
        for ob in bpy.context.scene.objects:
            if ob.type == "LIGHT" and ob.name in ("_key_window", "_sun", "_fill"):
                ob.data.energy *= 0.75
    return root, objs, notes, lo, hi


def project(cam, pts, res):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    xs, ys = [], []
    for p in pts:
        c = world_to_camera_view(sc, cam, p)
        xs.append(c.x * res[0])
        ys.append((1 - c.y) * res[1])
    return min(xs), min(ys), max(xs), max(ys)


def cut_pts(objs):
    out = []
    for o in objs:
        if o.get("material") and o.type == "MESH" and not o.hide_render:
            mw = o.matrix_world
            out += [mw @ v.co for v in o.data.vertices]
    return out


def shoot(ns, objs, lo, hi, res, path):
    sc = bpy.context.scene
    ns["RES"] = res
    sc.render.resolution_x, sc.render.resolution_y = res
    for c in [o for o in sc.objects if o.name.startswith("_camera")]:
        bpy.data.objects.remove(c, do_unlink=True)
    center = (lo + hi) / 2
    cam, wf, hf, dist = ns["camera"](center, ns["verts"](objs), lo, hi, az=AZ, el=EL)
    x0, y0, x1, y1 = project(cam, cut_pts(objs), res)
    sc.render.filepath = path
    if not DRY:
        bpy.ops.render.render(write_still=True)
        print("RENDERED", path, flush=True)
    return {"res": list(res), "product_px": [round(x1 - x0, 1), round(y1 - y0, 1)],
            "product_img_W_over_H": round((x1 - x0) / (y1 - y0), 3), "cam_mm": round(dist / MM),
            "fstop": round(cam.data.dof.aperture_fstop, 1)}


def preview():
    res = (1600, 1200)
    ns = studio_ns(res)
    root, objs, notes, lo, hi = stage(ns, res)
    tag = "" if LIT and not TURN else ("_unlit" if not LIT else "_turned")
    tag += os.environ.get("LH_TAG", "")
    if TURN and not LIT:
        tag = "_turned_unlit"
    r = shoot(ns, objs, lo, hi, res, os.path.join(MODELS, SLUG, f"{SLUG}_preview{tag}.png"))
    print("PREVIEW", json.dumps(r), flush=True)


def main_shots():
    if not DRY:
        os.makedirs(MAIN_OUT, exist_ok=True)
    ns = studio_ns((1536, 1024))
    root, objs, notes, lo, hi = stage(ns, (1536, 1024))
    cut = [o for o in objs if o.get("material") and not o.hide_render]
    p = cut_pts(cut)
    dims = [round((max(v[k] for v in p) - min(v[k] for v in p)) / MM, 1) for k in range(3)]
    rep = {"slug": SLUG, "model_dims_mm_xyz": dims, "readme_W_H_mm": [README_W, README_H],
           "readme_W_over_H": round(README_W / README_H, 3), "cam_az_el": [AZ, EL], "lit": LIT,
           "hidden": ["led_puck_light (included; sits inside the plinth, not visible)"],
           "materials": notes, "renders": {}}
    for shot, res in (("main", (1536, 1024)), ("main_sq", (1024, 1024))):
        rep["renders"][shot] = shoot(ns, objs, lo, hi, res, os.path.join(MAIN_OUT, f"{shot}.png"))
        rep["renders"][shot]["ratio_to_readme_W_H"] = round(
            rep["renders"][shot]["product_img_W_over_H"] / (README_W / README_H), 3)
    if DRY:
        print("DRY", AZ, EL, json.dumps(rep["renders"]), flush=True)
        return
    with open(os.path.join(MAIN_OUT, "measure.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep["renders"]), flush=True)


if MODE == "grade":
    grade()
elif MODE == "main":
    main_shots()
else:
    preview()
# preview / main never save: no save_mainfile or export in those paths
