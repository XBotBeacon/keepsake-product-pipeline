"""Studio renders for kit_keepsake_ornament_3d.py (render only: never saves a .blend or GLB).

blender -b --factory-startup --python keepsake_ornament_3d_studio.py -- --mode midcheck|main|front|bauble|preview|test
        [--samples N] [--azel AZ,EL] [--border x0,y0,x1,y1 (test mode)] [--name NAME (test/bauble file name)]

Same approach as the scratchpad render_targets.py: studio_render.py's look is exec'd in memory, the model is loaded
from its .blend and never re-saved.

Lighting is physical: the studio's shadow-linking (light linking) is cleared, every light is visible to every ray
type (the fill's glossy-only cut is undone too), the window-frame occluder is removed, and the world is a plain
warm-neutral colour. The key is a big warm window-sized area light from the left; a soft overhead area adds the
ceiling bounce. There is no bounce card. Every area light's corners and centre are asserted outside every camera's
frame before each render.

Materials: the house prefixes go through studio_render's rematerial; then this kit's own grade module
(keepsake_ornament_3d_blender.py: one definition for .blend, studio and GLB) gives
  * gold-mirror acrylic the one-face-coated look: mirror faces, cut edges plain clear, smoky-grey acrylic
    (studio_render.mat_mirror would make the edges metal too);
  * the white cast acrylic (snow ring, baby bunting) its plain glossy white, white right through.
Display props: none (the brass jump rings and hook are BOM hardware).
Writes into 09_Ideabook/image_queue/out/blender/<slug>/ (midcheck*.png are never overwritten):
  midcheck.png                        (--mode midcheck; refuses to overwrite)
  main.png, main_sq.png, measure.json (--mode main)
  front.png (+ measure.json entry)    (--mode front)
and 05_3D_Models/<slug>/<slug>_preview.png (--mode preview), 05_3D_Models/<slug>/_test*.png (--mode test).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

SLUG = "keepsake-ornament-3d"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
KG = os.path.join(ROOT, "08_Tools", "keepsake_gen")
OUT = os.path.join(ROOT, "09_Ideabook", "image_queue", "out", "blender", SLUG)
PREV_DIR = os.path.join(ROOT, "05_3D_Models", SLUG)
_KROOT = os.path.normcase(os.path.abspath(ROOT))
for _d in (OUT, PREV_DIR):
    assert os.path.isabs(_d)
    assert os.path.normcase(os.path.abspath(_d)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"
STUDIO = os.path.join(KG, "studio_render.py")
MM = 0.001
README_WH = (120.0, 159.8)
CONCEPT = os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_truck-championship-sculpture.png") + " ; " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_fishing-trophy-bass.png")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, SAMPLES, AZEL, BORDER, NAME = "main", 160, None, None, "_test"
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--mode":
        MODE = argv[i + 1]; i += 2; continue
    if a == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    if a == "--azel":
        AZEL = tuple(float(v) for v in argv[i + 1].split(",")); i += 2; continue
    if a == "--border":
        BORDER = tuple(float(v) for v in argv[i + 1].split(",")); i += 2; continue
    if a == "--name":
        NAME = argv[i + 1]; i += 2; continue
    i += 1
if AZEL is None:
    AZEL = (-3.0, 6.0) if MODE == "front" else (-22.0, 14.0)

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_ko3d", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
# kit grade: pale honey maple with visible grain, mid-dark chocolate walnut, dark recessed engraving
ns["BIRCH"].update(light=(0.80, 0.66, 0.47), dark=(0.66, 0.51, 0.33), figure_k=0.18)
ns["WALNUT"].update(light=(0.150, 0.080, 0.046), dark=(0.040, 0.020, 0.012))
ns["ENGRAVE_ON_WALNUT"] = (0.014, 0.0065, 0.0030)
ns["CHAR_BIRCH"] = (0.36, 0.23, 0.12)

sys.path.insert(0, KG)
import keepsake_ornament_3d_blender as KB  # noqa: E402  (this kit's own grade module: material definitions only)


def make_physical():
    """Undo the studio's non-physical tricks: light linking, ray-visibility-limited lights, the window occluder;
    warm-neutral uniform world."""
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT":
            try:
                o.light_linking.blocker_collection = None
                o.light_linking.receiver_collection = None
            except Exception:
                pass
            for attr in ("visible_glossy", "visible_diffuse", "visible_transmission", "visible_volume_scatter",
                         "visible_camera"):
                if hasattr(o, attr):
                    setattr(o, attr, True)
    blk = bpy.data.collections.get("_studio_blockers")
    if blk is not None:
        bpy.data.collections.remove(blk)
    for o in list(bpy.context.scene.objects):
        if o.name.startswith("_window"):
            bpy.data.objects.remove(o, do_unlink=True)
    w = bpy.data.worlds.new("ko3d_world")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.86, 0.80, 0.71, 1)
    bg.inputs["Strength"].default_value = 0.32
    bpy.context.scene.world = w


def key_light(lo, hi):
    """Warm window light from the left, raking across the front; plus a soft overhead (ceiling bounce).
    Physical lights, they light everything."""
    ctr = (lo + hi) / 2
    span = (hi - lo).length
    for o in list(bpy.context.scene.objects):
        if o.name == "_key_window":
            o.data.energy *= 0.55
    L = bpy.data.lights.new("_key_left_window", "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = span * 0.9, span * 1.2
    L.color = (1.0, 0.88, 0.72)
    loc = ctr + Vector((-1.0, -0.40, 0.55)).normalized() * span * 2.2
    L.energy = 4.6 * (span * 2.2) ** 2
    o = bpy.data.objects.new("_key_left_window", L)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (ctr - loc).to_track_quat("-Z", "Y").to_euler()
    S = bpy.data.lights.new("_overhead_soft", "AREA")
    S.shape = "RECTANGLE"
    S.size, S.size_y = span * 1.6, span * 0.8
    S.color = (1.0, 0.95, 0.88)
    sloc = ctr + Vector((0.0, 0.10, 1.0)).normalized() * span * 1.8
    S.energy = 1.4 * (span * 1.8) ** 2
    so = bpy.data.objects.new("_overhead_soft", S)
    bpy.context.scene.collection.objects.link(so)
    so.location = sloc
    so.rotation_euler = (ctr - sloc).to_track_quat("-Z", "Y").to_euler()


def assert_lights_out_of_frame(sc, cam, shot):
    from bpy_extras.object_utils import world_to_camera_view
    for lo_ in [o for o in sc.objects if o.type == "LIGHT" and o.data.type == "AREA"]:
        sy = lo_.data.size_y if lo_.data.shape in ("RECTANGLE", "ELLIPSE") else lo_.data.size
        hs = [lo_.matrix_world @ Vector((a * lo_.data.size / 2, b * sy / 2, 0)) for a in (-1, 1) for b in (-1, 1)]
        for p in hs + [lo_.matrix_world.translation]:
            q = world_to_camera_view(sc, cam, p)
            inside = q.z > 0 and -0.05 <= q.x <= 1.05 and -0.05 <= q.y <= 1.05
            assert not inside, f"LIGHT PANEL IN FRAME: {lo_.name} ({shot})"
    # no bounce cards in this scene: assert there is no emissive or card-like mesh outside the product and room
    for o in sc.objects:
        if o.type == "MESH" and o.name.startswith(("_card", "_bounce", "_refl")):
            raise AssertionError(f"unexpected card object {o.name}")


def main():
    root, objs = ns["load"](SLUG)
    ns["setup_render"]()
    notes = ns["rematerial"](objs)
    n = KB.grade(objs, gold_name="gold_mirror_edge_studio")
    print("KIT GRADE", n, flush=True)
    for o in objs:
        if not o.get("component"):
            bv = o.modifiers.new("edge_soft", "BEVEL")
            bv.width = 0.3 * MM               # a laser-cut edge catches a thin highlight
            bv.segments = 2
            bv.limit_method = "ANGLE"
    parts = [o for o in objs if not o.get("component")]
    if MODE == "bauble":                      # the ornament alone: hide the stand and its hook
        for o in objs:
            if o.name.startswith(("post_", "base_walnut", "step_maple", "brass_hook", "crook_star")):
                o.hide_render = True
        parts = [o for o in parts if not o.hide_render]
    lo, hi = ns["bbox"](parts)
    ns["build_room"](lo, hi, False)
    make_physical()
    key_light(lo, hi)
    bpy.context.view_layer.update()
    center = (lo + hi) / 2
    pts_prod = ns["verts"](parts)
    frame_objs = [o for o in objs if not o.hide_render]
    frame_pts = ns["verts"](frame_objs)
    lo2, hi2 = ns["bbox"](frame_objs)
    ctr = center.copy()
    ctr.z = (lo2.z + hi2.z) / 2
    os.makedirs(OUT, exist_ok=True)
    rep = {"slug": SLUG, "model_bbox_mm_xyz": [round((hi[k] - lo[k]) / MM, 1) for k in range(3)],
           "readme_W_H_mm": list(README_WH),
           "display_props": "none (every visible item is in parts.csv or the BOM: the brass jump rings and S-hook "
                            "are hardware lines, costed in EXTRAS)",
           "lighting": "physical: no light linking, all lights visible to all rays, no hidden occluder, no bounce "
                       "card, uniform warm world; every area-light corner checked outside every camera frame",
           "renders": {}}
    if MODE == "front":
        shots = (("front", (1536, 1024)),)
    elif MODE.startswith("midcheck"):
        shots = ((MODE, (1536, 1024)),)
        assert not os.path.exists(os.path.join(OUT, MODE + ".png")), f"{MODE}.png exists: never overwrite it"
    elif MODE == "preview":
        shots = (("preview", (1600, 1200)),)
    elif MODE in ("test", "bauble"):
        shots = ((MODE, (1536, 1024)),)
    else:
        shots = (("main", (1536, 1024)), ("main_sq", (1024, 1024)))
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    cams = []
    for shot, res in shots:
        ns["RES"] = res
        sc.render.resolution_x, sc.render.resolution_y = res
        for c in cams:
            bpy.data.objects.remove(c, do_unlink=True)
        tw = 0.80 if shot == "front" else (0.62 if res[0] > res[1] else 0.80)
        cam, wf, hf, dist = ns["camera"](ctr, frame_pts, lo, hi, az=AZEL[0], el=AZEL[1], target_w=tw, max_h=0.86)
        L = 100.0                                   # longer lens from further back: product-photo perspective
        k = L / cam.data.lens
        cam.location = ctr + (cam.location - ctr) * k
        cam.data.lens = L
        dist *= k
        # focus on the figure inside the bauble (the hero), modest depth of field
        bz = [o for o in objs if o.name.startswith("moon")]
        focus = ns["bbox"](bz) if bz else (lo, hi)
        fpt = (focus[0] + focus[1]) / 2
        cam.data.dof.focus_distance = (cam.location - fpt).length
        cam.data.dof.aperture_fstop = 8.0
        cams = [cam]
        bpy.context.view_layer.update()
        xs, ys = [], []
        for p in pts_prod:
            q = world_to_camera_view(sc, cam, p)
            xs.append(q.x * res[0]); ys.append((1 - q.y) * res[1])
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        rep["renders"][shot] = {"res": list(res), "cut_parts_px_W_H": [round(w, 1), round(h, 1)],
                                "cut_parts_fraction_of_width": round(w / res[0], 3),
                                "silhouette_W_over_H": round(w / h, 3),
                                "readme_W_over_H": round(README_WH[0] / README_WH[1], 3),
                                "ratio_to_readme": round((w / h) / (README_WH[0] / README_WH[1]), 3),
                                "cam_mm": round(dist / MM), "az_el": list(AZEL), "lens_mm": L}
        if shot == "preview":
            path = os.path.join(PREV_DIR, f"{SLUG}_preview.png")
        elif shot in ("test", "bauble") and MODE == "test":
            path = os.path.join(PREV_DIR, f"{NAME}.png")      # scratch render
            if BORDER:
                sc.render.use_border = True
                sc.render.use_crop_to_border = True
                (sc.render.border_min_x, sc.render.border_min_y,
                 sc.render.border_max_x, sc.render.border_max_y) = BORDER
        elif shot == "bauble":
            path = os.path.join(OUT, f"{NAME if NAME != '_test' else 'bauble'}.png")
        else:
            path = os.path.join(OUT, f"{shot}.png")
        assert os.path.normcase(os.path.abspath(path)).startswith(_KROOT + os.sep)
        if shot.startswith("midcheck"):
            assert not os.path.exists(path), "never overwrite a midcheck render"
        assert_lights_out_of_frame(sc, cam, shot)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("RENDERED", shot, path, json.dumps(rep["renders"][shot]), flush=True)
    rep["concept"] = CONCEPT
    rep["materials"] = notes
    mpath = os.path.join(OUT, "measure.json")
    if MODE == "front" and os.path.exists(mpath):
        old = json.load(open(mpath, encoding="utf-8"))
        old.setdefault("renders", {})["front"] = rep["renders"]["front"]
        rep = old
    if MODE in ("main", "front"):
        with open(mpath, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep["renders"]), flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
