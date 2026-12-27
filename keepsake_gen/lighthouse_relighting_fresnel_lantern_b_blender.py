"""Grade + lit studio renders for kit_lighthouse_relighting_fresnel_lantern_b.py (Blender side only).
Copied (not imported) from lighthouse_relighting_fresnel_lantern_blender.py / render_targets.py; edits neither, and
never edits studio_render.py (its look is exec'd in memory).

  blender -b --factory-startup --python lighthouse_relighting_fresnel_lantern_b_blender.py -- grade
      grades the kit's .blend (house prefixes walnut_*, birch_*, engrave_*, brass_*, acrylic_clear_*) and saves it,
      so `blender_build.py --glb-only <slug>` re-exports the GLB with it.
  ... -- midcheck [--samples N] [--az A --el E]   -> out/blender/<slug>/midcheck.png (refuses to overwrite)
  ... -- preview [--unlit] [--turn DEG]            -> 05_3D_Models/<slug>/<slug>_preview[_unlit|_turned].png
  ... -- main                                      -> out/blender/<slug>/main.png, main_sq.png, measure.json
  ... -- front                                     -> out/blender/<slug>/front.png (az 0, el 5; added to measure.json)

Physical lighting only: the studio key / fill / sun from studio_render, with its shadow-linking (blocker
collection) REMOVED and every light visible to glossy rays; the window frame that throws the sun's mullion
shadows is made camera-visible and checked to be outside the frame. The lantern is lit by a real warm area light
standing on the LED puck inside the plinth, shining up through the deck hole and the clear window, plus emission on
the engraved prism rings (low emission: the frosted engraving re-emitting the puck light). Rims are plain clear.
No light-linking, no object-only lights, no bounce cards.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

SLUG = "lighthouse-relighting-fresnel-lantern-b"
ROOT_RAW = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
ROOT = os.path.normcase(os.path.abspath(ROOT_RAW))
KG = os.path.join(ROOT_RAW, "08_Tools", "keepsake_gen")
MODEL_DIR = os.path.join(ROOT_RAW, "05_3D_Models", SLUG)
MAIN_OUT = os.path.join(ROOT_RAW, "09_Ideabook", "image_queue", "out", "blender", SLUG)
for _d in (MODEL_DIR, MAIN_OUT):
    assert os.path.normcase(os.path.abspath(_d)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"
MM = 0.001
README_W, README_H = 116.0, 180.0

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "preview"
SAMPLES, AZ, EL, LIT, TURN = 128, -18.0, 13.0, True, 0.0
DRY = os.environ.get("LHB_DRY") == "1"      # measure only, no render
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
    path = os.path.join(MODEL_DIR, f"{SLUG}.blend")
    assert os.path.normcase(os.path.abspath(path)).startswith(ROOT + os.sep)
    bpy.ops.wm.open_mainfile(filepath=path)
    BB.setup_render()
    walnut = BB.wood("walnut_lhb", (0.085, 0.039, 0.017), (0.040, 0.018, 0.008), scale=1.1, rough=0.5, coat=0.1)
    birch = BB.wood("birch_lhb", (0.73, 0.47, 0.215), (0.58, 0.355, 0.145), scale=1.3, rough=0.55, coat=0.12)
    eng = BB.plain("engrave_burn_dark_lhb", (0.018, 0.010, 0.006), rough=0.9)
    frost = BB.plain("engrave_frost_lens_lhb", (0.93, 0.92, 0.88), rough=0.6)
    brass = BB.plain("brass_lhb", (0.90, 0.66, 0.26), rough=0.35, metal=1.0)
    clear = BB.plain("acrylic_clear_lhb", (0.95, 0.97, 0.98), rough=0.02, trans=1.0)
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
    src_path = os.path.join(KG, "studio_render.py")
    src = open(src_path, encoding="utf-8").read().rstrip()
    assert src.endswith("main()")
    src = src[: -len("main()")]
    ns = {"__name__": "studio_render_lhb", "__file__": src_path}
    saved = sys.argv
    sys.argv = ["blender", "--", "--out", MAIN_OUT, "--samples", str(SAMPLES), "--res", str(res[0]), str(res[1])]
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


def make_physical():
    """Undo studio_render's non-physical tricks: shadow linking and glossy-invisible lights."""
    sc = bpy.context.scene
    for o in sc.objects:
        if o.type == "LIGHT":
            try:
                o.light_linking.blocker_collection = None
                o.light_linking.receiver_collection = None
            except Exception:
                pass
            o.visible_glossy = True
            o.visible_transmission = True
            o.visible_diffuse = True
    col = bpy.data.collections.get("_studio_blockers")
    if col is not None:
        bpy.data.collections.remove(col)
    for o in sc.objects:
        if o.name.startswith("_window"):
            # a real window frame: every ray type sees it (allowed because it is outside every frame)
            o.visible_camera = o.visible_glossy = o.visible_diffuse = o.visible_transmission = True
            o.visible_shadow = True


def led_light(objs):
    """The warm LED puck as a real light: a 46 mm disc on the puck's top face, shining up."""
    puck = [o for o in objs if o.name.startswith("led_puck_light")]
    top = max((o.matrix_world @ Vector(v)).z for o in puck for v in o.bound_box) if puck else 0.021
    ld = bpy.data.lights.new("lhb_led_puck", "AREA")
    ld.shape = "DISK"
    ld.size = 0.046
    ld.energy = 3.0
    ld.color = (1.0, 0.72, 0.45)      # about 2700 K
    o = bpy.data.objects.new("lhb_led_puck", ld)
    bpy.context.scene.collection.objects.link(o)
    o.location = (0.0, 0.0, top + 0.0005)
    o.rotation_euler = (0.0, 0.0, 0.0)  # area lights shine down -Z by default: flip to shine up
    o.rotation_euler = (math.pi, 0.0, 0.0)
    return o


def stage(ns, res):
    root, objs = ns["load"](SLUG)
    if TURN:
        turn = Matrix.Rotation(math.radians(TURN), 4, "Z")
        for o in objs:
            if o.name.startswith(("fresnel_lens", "brass_rod", "brass_spacer", "brass_collar", "finial_")):
                o.matrix_world = turn @ o.matrix_world
    ns["RES"] = res
    ns["setup_render"]()
    notes = ns["rematerial"]([o for o in objs if o.type == "MESH" and not o.hide_render])
    lo, hi = ns["bbox"](objs)
    ns["build_room"](lo, hi, False)
    make_physical()
    # the engraved name is a light burn (tan-brown), quieter than the lit lens
    tan = ns["mat_engrave"]((0.52, 0.34, 0.18))
    for o in objs:
        if o.name.startswith("wall_front"):
            for sl in o.material_slots:
                if sl.material and sl.material.name.startswith("studio_engrave"):
                    sl.material = tan
    bm = bpy.data.materials.get("brass_lhb")
    if bm is not None and bm.node_tree.nodes.get("Principled BSDF") is not None:
        bm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.65
        bm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.80, 0.62, 0.34, 1)  # satin brass
    if LIT:
        led_light(objs)
        # The engraved prism rings are frosted acrylic lit from below by the puck: a translucent white that scatters
        # the real light, plus a low emission for the light the frosting re-emits (scaled to a ~2-3 W puck: the
        # rings glow a little brighter than the lit birch, never like a lamp). Disc rims stay plain clear acrylic.
        ring = warm_glow_mat("lhb_lens_ring_glow", 1.6, base=(1.0, 0.93, 0.80), emit=(1.0, 0.70, 0.38), trans=0.3,
                             rough=0.8)
        for o in objs:
            if o.name.startswith("fresnel_lens"):
                for sl in o.material_slots:
                    if sl.material and "frost" in sl.material.name:
                        sl.material = ring
        for ob in bpy.context.scene.objects:
            if ob.type == "LIGHT" and ob.name in ("_key_window", "_sun", "_fill"):
                ob.data.energy *= 0.8
    return root, objs, notes, lo, hi


def project(cam, pts, res):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    xs, ys, zs = [], [], []
    for p in pts:
        c = world_to_camera_view(sc, cam, p)
        xs.append(c.x * res[0])
        ys.append((1 - c.y) * res[1])
        zs.append(c.z)
    return min(xs), min(ys), max(xs), max(ys), min(zs)


def cut_pts(objs):
    out = []
    for o in objs:
        if o.get("material") and o.type == "MESH" and not o.hide_render:
            mw = o.matrix_world
            out += [mw @ v.co for v in o.data.vertices]
    return out


def window_in_frame(cam, res):
    """True if any vertex of the studio window frame projects inside the image (in front of the camera)."""
    w = [o for o in bpy.context.scene.objects if o.name.startswith("_window") and o.type == "MESH"]
    if not w:
        return False
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    for o in w:
        for v in o.data.vertices:
            c = world_to_camera_view(sc, cam, o.matrix_world @ v.co)
            if c.z > 0 and 0 <= c.x <= 1 and 0 <= c.y <= 1:
                return True
    return False


def shoot(ns, objs, lo, hi, res, path, az=None, el=None):
    sc = bpy.context.scene
    ns["RES"] = res
    sc.render.resolution_x, sc.render.resolution_y = res
    for c in [o for o in sc.objects if o.name.startswith("_camera")]:
        bpy.data.objects.remove(c, do_unlink=True)
    center = (lo + hi) / 2
    cam, wf, hf, dist = ns["camera"](center, ns["verts"](objs), lo, hi, az=AZ if az is None else az,
                                     el=EL if el is None else el)
    x0, y0, x1, y1, _ = project(cam, cut_pts(objs), res)
    win = window_in_frame(cam, res)
    assert not win, "studio window frame would be in frame: move the camera"
    sc.render.filepath = path
    if not DRY:
        assert os.path.normcase(os.path.abspath(path)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE ROOT: {path}"
        bpy.ops.render.render(write_still=True)
        print("RENDERED", path, flush=True)
    return {"res": list(res), "product_px": [round(x1 - x0, 1), round(y1 - y0, 1)],
            "product_img_W_over_H": round((x1 - x0) / (y1 - y0), 3), "cam_mm": round(dist / MM),
            "fstop": round(cam.data.dof.aperture_fstop, 1), "az_el": [AZ if az is None else az, EL if el is None else el],
            "window_frame_in_frame": win}


def midcheck(name="midcheck.png"):
    path = os.path.join(MAIN_OUT, name)
    if os.path.exists(path):
        raise SystemExit(f"midcheck.png exists; never overwritten: {path}")
    os.makedirs(MAIN_OUT, exist_ok=True)
    ns = studio_ns((1536, 1024))
    root, objs, notes, lo, hi = stage(ns, (1536, 1024))
    r = shoot(ns, objs, lo, hi, (1536, 1024), path)
    print("MIDCHECK", json.dumps(r), flush=True)


def preview():
    res = (1600, 1200)
    ns = studio_ns(res)
    root, objs, notes, lo, hi = stage(ns, res)
    tag = "" if LIT and not TURN else ("_unlit" if not LIT else "_turned")
    if TURN and not LIT:
        tag = "_turned_unlit"
    r = shoot(ns, objs, lo, hi, res, os.path.join(MODEL_DIR, f"{SLUG}_preview{tag}.png"))
    print("PREVIEW", json.dumps(r), flush=True)


def _measure_base(objs, notes):
    cut = [o for o in objs if o.get("material") and not o.hide_render]
    p = cut_pts(cut)
    dims = [round((max(v[k] for v in p) - min(v[k] for v in p)) / MM, 1) for k in range(3)]
    return {"slug": SLUG, "model_dims_mm_xyz": dims, "readme_W_H_mm": [README_W, README_H],
            "readme_W_over_H": round(README_W / README_H, 3), "lit": LIT,
            "hidden": ["none: the LED puck (included) sits inside the plinth, out of sight"],
            "lighting": "physical: studio key/fill/sun with shadow-linking removed, lights glossy-visible, window "
                        "frame visible to all ray types and outside every frame; LED = real area light on the puck + "
                        "low-emission frosted prism rings (rims plain clear)", "materials": notes, "renders": {}}


def front_shot():
    """Straight-on front view (az 0, el 5), measured into measure.json beside main / main_sq."""
    os.makedirs(MAIN_OUT, exist_ok=True)
    ns = studio_ns((1536, 1024))
    root, objs, notes, lo, hi = stage(ns, (1536, 1024))
    r = shoot(ns, objs, lo, hi, (1536, 1024), os.path.join(MAIN_OUT, "front.png"), az=0.0, el=5.0)
    r["ratio_to_readme_W_H"] = round(r["product_img_W_over_H"] / (README_W / README_H), 3)
    if DRY:
        print("DRY front", json.dumps(r), flush=True)
        return
    mpath = os.path.join(MAIN_OUT, "measure.json")
    rep = json.load(open(mpath, encoding="utf-8")) if os.path.exists(mpath) else _measure_base(objs, notes)
    rep["renders"]["front"] = r
    with open(mpath, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1)
    print("FRONT", json.dumps(r), flush=True)


def main_shots():
    if not DRY:
        os.makedirs(MAIN_OUT, exist_ok=True)
    ns = studio_ns((1536, 1024))
    root, objs, notes, lo, hi = stage(ns, (1536, 1024))
    rep = _measure_base(objs, notes)
    rep["cam_az_el"] = [AZ, EL]
    for shot, res in (("main", (1536, 1024)), ("main_sq", (1024, 1024))):
        rep["renders"][shot] = shoot(ns, objs, lo, hi, res, os.path.join(MAIN_OUT, f"{shot}.png"))
        rep["renders"][shot]["ratio_to_readme_W_H"] = round(
            rep["renders"][shot]["product_img_W_over_H"] / (README_W / README_H), 3)
    if DRY:
        print("DRY", AZ, EL, json.dumps(rep["renders"]), flush=True)
        return
    mpath = os.path.join(MAIN_OUT, "measure.json")
    if os.path.exists(mpath):                   # keep a front.png entry written earlier
        old = json.load(open(mpath, encoding="utf-8"))
        if "front" in old.get("renders", {}):
            rep["renders"]["front"] = old["renders"]["front"]
    with open(mpath, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep["renders"]), flush=True)


if MODE == "grade":
    grade()
elif MODE == "main":
    main_shots()
elif MODE == "front":
    front_shot()
elif MODE == "midcheck":
    midcheck()
elif MODE == "midcheck2":
    midcheck("midcheck2.png")
else:
    preview()
# midcheck / preview / main never save the .blend: no save_mainfile or export in those paths
