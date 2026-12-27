"""Studio renders for kit_road_champion_vehicle_trophy.py (render only: never saves a .blend or GLB).

blender -b --factory-startup --python road_champion_vehicle_trophy_studio.py -- --mode midcheck|midcheck2|midcheck3|main|front|preview|stowed|test
        [--samples N] [--azel AZ,EL] [--border x0,y0,x1,y1 (test mode)]

Same approach as the scratchpad render_targets.py and cologne_valet_organizer_studio.py: studio_render.py's look is
exec'd in memory, the graded model is loaded from its .blend and never re-saved.

Lighting is physical: the studio's shadow-linking (light linking) is cleared, every light is visible to every ray
type, the window-frame occluder is removed, the world is a plain warm-neutral colour. Key: a big warm window-sized
area light from the left; a soft overhead area adds the ceiling bounce. No bounce card. Every area light is checked in
code to lie outside the camera frame of every shot.

--mode stowed: the alternate state of the mechanism (rule 22): the stop arm turned +90 deg about its hinge pin, folded
flat against the rails (the kit's pose is deployed).
Writes into 09_Ideabook/image_queue/out/blender/<slug>/ (midcheck.png is never overwritten):
  midcheck.png (--mode midcheck), main.png + main_sq.png + measure.json (--mode main), front.png (--mode front),
  stowed.png (--mode stowed); 05_3D_Models/<slug>/<slug>_preview.png (--mode preview), _test.png (--mode test).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

SLUG = "road-champion-vehicle-trophy"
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
README_WH = (260.0, 86.0)    # round 4: the real model bbox height (85.9 mm), was a 95 mm guess
ANCHORS = [os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_truck-championship-sculpture.png"),
           os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_fishing-trophy-bass.png")]

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, SAMPLES, AZEL, BORDER = "main", 160, None, None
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
    i += 1
if AZEL is None:
    AZEL = (-2.0, 4.0) if MODE == "front" else ((40.0, 16.0) if MODE == "stowed" else (-26.0, 15.0))

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_rcvt", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
# kit grade: pale honey birch with grain (the road and the keyline), mid-dark walnut, dark recessed engraving
ns["BIRCH"].update(light=(0.80, 0.66, 0.47), dark=(0.66, 0.51, 0.33), figure_k=0.18)
ns["WALNUT"].update(light=(0.150, 0.080, 0.046), dark=(0.040, 0.020, 0.012))
ns["ENGRAVE_ON_WALNUT"] = (0.014, 0.0065, 0.0030)
ns["CHAR_BIRCH"] = (0.36, 0.23, 0.12)


def make_physical():
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT":
            try:
                o.light_linking.blocker_collection = None
                o.light_linking.receiver_collection = None
            except Exception:
                pass
            for attr in ("visible_glossy", "visible_diffuse", "visible_transmission", "visible_volume_scatter"):
                if hasattr(o, attr):
                    setattr(o, attr, True)
    blk = bpy.data.collections.get("_studio_blockers")
    if blk is not None:
        bpy.data.collections.remove(blk)
    for o in list(bpy.context.scene.objects):
        if o.name.startswith("_window"):
            bpy.data.objects.remove(o, do_unlink=True)
    w = bpy.data.worlds.new("rcvt_world")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.86, 0.80, 0.71, 1)
    bg.inputs["Strength"].default_value = 0.32
    bpy.context.scene.world = w
    sc = bpy.context.scene
    sc.cycles.transmission_bounces = 16
    sc.cycles.max_bounces = 20
    sc.cycles.transparent_max_bounces = 24


def key_light(lo, hi):
    ctr = (lo + hi) / 2
    span = (hi - lo).length
    for o in list(bpy.context.scene.objects):
        if o.name == "_key_window":
            o.data.energy *= 0.55
    L = bpy.data.lights.new("_key_left_window", "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = span * 0.9, span * 1.2
    L.color = (1.0, 0.88, 0.72)
    loc = ctr + Vector((-1.0, -0.35, 0.65)).normalized() * span * 2.2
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


def lights_outside_frame(cam):
    """Every area light (any light panel) must lie wholly outside this camera's frame."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    bad = []
    for o in sc.objects:
        if o.type != "LIGHT":
            continue
        if o.data.type == "AREA":
            sx, sy = o.data.size / 2, (o.data.size_y if o.data.shape in ("RECTANGLE", "ELLIPSE") else o.data.size) / 2
            pts = [o.matrix_world @ Vector((x, y, 0)) for x in (-sx, 0, sx) for y in (-sy, 0, sy)]
        elif o.data.type == "SUN":
            continue
        else:
            pts = [o.matrix_world.translation]
        for p in pts:
            q = world_to_camera_view(sc, cam, p)
            if q.z > 0 and 0.0 <= q.x <= 1.0 and 0.0 <= q.y <= 1.0:
                bad.append(o.name)
                break
    assert not bad, f"light panel(s) inside the camera frame: {bad}"
    return True


def stow_arm(root, objs):
    """Turn the stop arm (arm_sign, arm_letters, arm_backer, arm_knuckle) +90 deg about its hinge pin."""
    piv = json.load(open(os.path.join(PREV_DIR, f"{SLUG}.pivots.json"), encoding="utf-8"))
    ax = piv["arm"]["axis_world"]
    p = root.matrix_world @ Vector((ax[0] * MM, ax[1] * MM, 0.0))
    R = Matrix.Translation(p) @ Matrix.Rotation(math.radians(piv["arm"]["stow_turn_deg"]), 4, "Z") @ \
        Matrix.Translation(-p)
    n = 0
    for o in objs:
        if o.name.startswith(("arm_sign", "arm_letters", "arm_backer", "arm_knuckle")):
            o.matrix_world = R @ o.matrix_world
            n += 1
    return n


def main():
    root, objs = ns["load"](SLUG)
    ns["setup_render"]()
    notes = ns["rematerial"](objs)
    stowed = 0
    if MODE == "stowed":
        stowed = stow_arm(root, objs)
        bpy.context.view_layer.update()
    for o in objs:
        if not o.get("component"):
            bv = o.modifiers.new("edge_soft", "BEVEL")
            bv.width = 0.3 * MM
            bv.segments = 2
            bv.limit_method = "ANGLE"
    parts = [o for o in objs if not o.get("component")]
    lo, hi = ns["bbox"](parts)
    ns["build_room"](lo, hi, False)
    make_physical()
    key_light(lo, hi)
    bpy.context.view_layer.update()
    center = (lo + hi) / 2
    pts = ns["verts"](objs)
    rep = {"slug": SLUG, "model_bbox_mm_xyz": [round((hi[k] - lo[k]) / MM, 1) for k in range(3)],
           "readme_W_H_mm": list(README_WH), "display_props": "none",
           "lighting": "physical: no light linking, all lights visible to all rays, no hidden occluder, no bounce "
                       "card, uniform warm world; every area light checked outside each camera frame",
           "renders": {}}
    if MODE == "front":
        shots = (("front", (1536, 1024)),)
    elif MODE == "midcheck":
        shots = (("midcheck", (1536, 1024)),)
        assert not os.path.exists(os.path.join(OUT, "midcheck.png")), "midcheck.png exists: never overwrite it"
    elif MODE == "midcheck2":
        shots = (("midcheck2", (1536, 1024)),)
        assert not os.path.exists(os.path.join(OUT, "midcheck2.png")), "midcheck2.png exists: never overwrite it"
    elif MODE == "midcheck3":
        shots = (("midcheck3", (1536, 1024)),)
        assert not os.path.exists(os.path.join(OUT, "midcheck3.png")), "midcheck3.png exists: never overwrite it"
    elif MODE == "preview":
        shots = (("preview", (1600, 1200)),)
    elif MODE == "test":
        shots = (("test", (1536, 1024)),)
    elif MODE == "stowed":
        shots = (("stowed", (1536, 1024)),)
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
        tw = 0.80 if shot == "front" else (0.78 if res[0] > res[1] else 0.86)
        cam, wf, hf, dist = ns["camera"](center, pts, lo, hi, az=AZEL[0], el=AZEL[1], target_w=tw, max_h=0.84)
        L = 100.0
        k = L / cam.data.lens
        cam.location = center + (cam.location - center) * k
        cam.data.lens = L
        dist *= k
        cam.data.dof.focus_distance = (cam.location - Vector((center.x, lo.y + (hi.y - lo.y) * 0.40,
                                                              center.z))).length
        cam.data.dof.aperture_fstop = 5.6
        cams = [cam]
        bpy.context.view_layer.update()
        lights_outside_frame(cam)
        xs, ys = [], []
        for p in ns["verts"](parts):
            q = world_to_camera_view(sc, cam, p)
            xs.append(q.x * res[0]); ys.append((1 - q.y) * res[1])
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        rep["renders"][shot] = {"res": list(res), "cut_parts_px_W_H": [round(w, 1), round(h, 1)],
                                "cut_parts_fraction_of_width": round(w / res[0], 3),
                                "cut_parts_fraction_of_height": round(h / res[1], 3),
                                "silhouette_W_over_H": round(w / h, 3),
                                "readme_W_over_H": round(README_WH[0] / README_WH[1], 3),
                                "ratio_to_readme": round((w / h) / (README_WH[0] / README_WH[1]), 3),
                                "cam_mm": round(dist / MM), "az_el": list(AZEL), "lens_mm": L,
                                "arm": "stowed" if stowed else "deployed"}
        if shot == "preview":
            path = os.path.join(PREV_DIR, f"{SLUG}_preview.png")
        elif shot == "test":
            path = os.path.join(PREV_DIR, "_test.png")
            if BORDER:
                sc.render.use_border = True
                sc.render.use_crop_to_border = True
                (sc.render.border_min_x, sc.render.border_min_y,
                 sc.render.border_max_x, sc.render.border_max_y) = BORDER
        else:
            path = os.path.join(OUT, f"{shot}.png")
        assert os.path.normcase(os.path.abspath(path)).startswith(_KROOT + os.sep)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("RENDERED", shot, path, json.dumps(rep["renders"][shot]), flush=True)
    rep["anchors"] = ANCHORS
    rep["materials"] = notes
    mpath = os.path.join(OUT, "measure.json")
    if MODE in ("front", "stowed") and os.path.exists(mpath):
        old = json.load(open(mpath, encoding="utf-8"))
        old.setdefault("renders", {}).update(rep["renders"])
        rep = old
    if MODE in ("main", "front", "stowed"):
        with open(mpath, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep["renders"]), flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
