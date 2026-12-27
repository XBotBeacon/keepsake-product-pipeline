"""Studio renders for kit_our_place_diorama.py (render only: never saves a .blend or GLB).

blender -b --factory-startup --python our_place_diorama_studio.py -- --mode midcheck|midcheck2|midcheck2_low|midcheck3|midcheck4|main|front|preview|test
        [--samples N] [--azel AZ,EL] [--empty] [--border x0,y0,x1,y1 (test mode)]

Same approach as the scratchpad render_targets.py: studio_render.py's look is exec'd in memory, the model is loaded
from its .blend and never re-saved.

Lighting is physical: the studio's shadow-linking (light linking) is cleared, every light is visible to every ray
type, the window-frame occluder is removed, and the world is a plain warm-neutral colour. The key is a big warm
window-sized area light from the left; a soft overhead area adds the ceiling bounce. There is no bounce card.

Display props: none. The kit's materials use house prefixes, so studio_render's rematerial grades them; this script
adds the kit's own translucent blue (acrylic_blue_3), satin opal (acrylic_opal_3 / acrylic_opal_6) and polished
brass grades.
Writes into 09_Ideabook/image_queue/out/blender/<slug>/ (midcheck.png is never overwritten):
  midcheck.png, midcheck2.png, midcheck2_low.png (--mode midcheck / midcheck2 / midcheck2_low; each refuses to
                                      overwrite; midcheck2_low is the lower front 3/4 view, az -32 el 11)
  main.png, main_sq.png, measure.json (--mode main)
  front.png (+ measure.json entry)    (--mode front)
and 05_3D_Models/<slug>/<slug>_preview.png (--mode preview), 05_3D_Models/<slug>/_test.png (--mode test).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

SLUG = "our-place-diorama"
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
README_WH = (210.0, 173.6)     # model bbox W x H (finish pass)
CONCEPT = "no concept image (new anchor-class product); compare with " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_truck-championship-sculpture.png") + " ; " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_fishing-trophy-bass.png")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, SAMPLES, AZEL, EMPTY, BORDER = "main", 160, None, False, None
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--mode":
        MODE = argv[i + 1]; i += 2; continue
    if a == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    if a == "--azel":
        AZEL = tuple(float(v) for v in argv[i + 1].split(",")); i += 2; continue
    if a == "--empty":
        EMPTY = True; i += 1; continue
    if a == "--border":
        BORDER = tuple(float(v) for v in argv[i + 1].split(",")); i += 2; continue
    i += 1
if AZEL is None:
    AZEL = (-3.0, 6.0) if MODE == "front" else ((-32.0, 11.0) if MODE == "midcheck2_low" else (-22.0, 15.0))

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_opd", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
# kit grade (as the game-ball kit): pale honey birch/maple with visible grain, mid-dark chocolate walnut (concept), browner char on birch edges
# so the 2-ply laminated step top reads as ply lines, dark recessed engraving
ns["BIRCH"].update(light=(0.80, 0.66, 0.47), dark=(0.66, 0.51, 0.33), figure_k=0.18)
ns["WALNUT"].update(light=(0.150, 0.080, 0.046), dark=(0.040, 0.020, 0.012))
ns["ENGRAVE_ON_WALNUT"] = (0.014, 0.0065, 0.0030)
ns["CHAR_BIRCH"] = (0.36, 0.23, 0.12)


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
            for attr in ("visible_glossy", "visible_diffuse", "visible_transmission", "visible_volume_scatter"):
                if hasattr(o, attr):
                    setattr(o, attr, True)
    blk = bpy.data.collections.get("_studio_blockers")
    if blk is not None:
        bpy.data.collections.remove(blk)
    for o in list(bpy.context.scene.objects):
        if o.name.startswith("_window"):
            bpy.data.objects.remove(o, do_unlink=True)
    w = bpy.data.worlds.new("opd_world")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.86, 0.80, 0.71, 1)
    bg.inputs["Strength"].default_value = 0.32
    bpy.context.scene.world = w
    sc = bpy.context.scene
    sc.cycles.transmission_bounces = 16
    sc.cycles.max_bounces = 20
    sc.cycles.transparent_max_bounces = 24
    # physical light transport through the acrylic lake (studio_render turns refractive caustics off as a speed
    # shortcut, which leaves the walnut under the lake unlit); turned back on, as the sport-hero kit does
    sc.cycles.caustics_refractive = True


def key_light(lo, hi):
    """Warm window light from the left, raking across the front so the rim, deck and step read; plus a soft
    overhead (ceiling bounce) into the pockets. Physical lights, they light everything."""
    ctr = (lo + hi) / 2
    span = (hi - lo).length
    for o in list(bpy.context.scene.objects):
        if o.name == "_key_window":
            o.data.energy *= 0.55
    L = bpy.data.lights.new("_key_left_window", "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = span * 0.9, span * 1.2
    L.color = (1.0, 0.88, 0.72)
    loc = ctr + Vector((-1.0, -0.35, 0.55)).normalized() * span * 2.2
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


def opal_mat(objs):
    """Satin opal white (LED-diffusing) cast acrylic: light enters and scatters a few mm inside the sheet, so lit
    edges glow and the faces read milky white. Modelled as white subsurface (2.5 mm mean free path) with a satin
    surface. Applied to this kit's acrylic_opal_3 / acrylic_opal_6 parts only; the shared rematerial has no opal
    grade."""
    m = bpy.data.materials.new("studio_acrylic_opal")
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.93, 0.93, 0.91, 1)
    b.inputs["Subsurface Weight"].default_value = 1.0
    b.inputs["Subsurface Radius"].default_value = (1.0, 1.0, 0.95)
    b.inputs["Subsurface Scale"].default_value = 2.5 * MM
    b.inputs["IOR"].default_value = 1.49
    b.inputs["Roughness"].default_value = 0.45
    m.diffuse_color = (0.93, 0.93, 0.91, 1)
    # frosted engraving on satin opal: a laser line in satin opal is a slightly matter, near-white groove (white on
    # white, rule 15): only a whisper of contrast from the rougher surface, never a grey line
    f = bpy.data.materials.new("studio_opal_engrave_frost")
    f.use_nodes = True
    fb = f.node_tree.nodes.get("Principled BSDF")
    fb.inputs["Base Color"].default_value = (0.90, 0.90, 0.885, 1)
    fb.inputs["Subsurface Weight"].default_value = 1.0
    fb.inputs["Subsurface Radius"].default_value = (1.0, 1.0, 0.95)
    fb.inputs["Subsurface Scale"].default_value = 1.5 * MM
    fb.inputs["Roughness"].default_value = 0.9
    f.diffuse_color = (0.90, 0.90, 0.885, 1)
    n, nf = 0, 0
    for o in objs:
        if str(o.get("material", "")) in ("acrylic_opal_3", "acrylic_opal_6"):
            for s in o.material_slots:
                if not s.material:
                    continue
                if "engrave" in s.material.name.lower():
                    s.material = f
                    nf += 1
                else:
                    s.material = m
                    n += 1
    print(f"OPAL slots {n}, frost engrave slots {nf}", flush=True)


def blue_brass(objs):
    """Translucent blue cast acrylic (the lake) and polished brass (the two bands): this kit's parts only."""
    b = bpy.data.materials.new("studio_acrylic_blue_lake")
    b.use_nodes = True
    p = b.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (0.05, 0.30, 0.85, 1)
    p.inputs["Transmission Weight"].default_value = 0.88
    p.inputs["IOR"].default_value = 1.49
    p.inputs["Roughness"].default_value = 0.04
    b.diffuse_color = (0.10, 0.40, 0.90, 1)
    br = bpy.data.materials.new("studio_brass_polished")
    br.use_nodes = True
    q = br.node_tree.nodes.get("Principled BSDF")
    q.inputs["Base Color"].default_value = (0.86, 0.64, 0.28, 1)
    q.inputs["Metallic"].default_value = 1.0
    q.inputs["Roughness"].default_value = 0.18
    n = {"blue": 0, "brass": 0}
    for o in objs:
        m = str(o.get("material", ""))
        for s in o.material_slots:
            if not s.material or s.material.name.startswith(("studio_engrave", "engrave")):
                continue
            if m == "acrylic_blue_3":
                s.material = b
                n["blue"] += 1
            elif m == "brass_ring_tube" or (o.get("component") and o.name.startswith("rod_")):
                s.material = br
                n["brass"] += 1
    print("BLUE/BRASS slots", n, flush=True)


def main():
    root, objs = ns["load"](SLUG)
    ns["setup_render"]()
    notes = ns["rematerial"](objs)
    opal_mat(objs)
    blue_brass(objs)
    for o in objs:
        if not o.get("component"):
            bv = o.modifiers.new("edge_soft", "BEVEL")
            # a laser-cut edge catches a thin highlight
            bv.width = 0.35 * MM
            bv.segments = 2
            bv.limit_method = "ANGLE"
    parts = [o for o in objs if not o.get("component")]
    props = [o for o in objs if o.get("component")]
    if EMPTY:
        for o in props:
            o.hide_render = True
    lo, hi = ns["bbox"](parts)
    ns["build_room"](lo, hi, False)
    make_physical()
    key_light(lo, hi)
    bpy.context.view_layer.update()
    center = (lo + hi) / 2
    pts_prod = ns["verts"](parts)
    frame_objs = parts if EMPTY else objs
    frame_pts = ns["verts"](frame_objs)
    lo2, hi2 = ns["bbox"](frame_objs)
    ctr = center.copy()
    ctr.z = (lo2.z + hi2.z) / 2
    os.makedirs(OUT, exist_ok=True)
    rep = {"slug": SLUG, "model_bbox_mm_xyz": [round((hi[k] - lo[k]) / MM, 1) for k in range(3)],
           "model_bbox_with_props_mm_xyz": [round((hi2[k] - lo2[k]) / MM, 1) for k in range(3)],
           "readme_W_H_mm": list(README_WH),
           "display_props": "none (every visible item is in parts.csv; the brass bands are costed blanks)",
           "lighting": "physical: no light linking, all lights visible to all rays, no hidden occluder, no bounce "
                       "card, uniform warm world; every area-light corner checked outside every camera frame; the only "
                       "lights are the studio's and this script's area lights (no emitters in the model)",
           "renders": {}}
    if MODE == "front":
        shots = (("front", (1536, 1024)),)
    elif MODE in ("midcheck", "midcheck2", "midcheck2_low", "midcheck3", "midcheck4"):
        shots = ((MODE, (1536, 1024)),)
        assert not os.path.exists(os.path.join(OUT, MODE + ".png")), f"{MODE}.png exists: never overwrite it"
    elif MODE == "preview":
        shots = (("preview", (1600, 1200)),)
    elif MODE == "test":
        shots = (("test", (1536, 1024)),)
    elif EMPTY:
        shots = (("main_empty", (1536, 1024)),)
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
        tw = 0.80 if shot == "front" else (0.76 if res[0] > res[1] else 0.86)
        cam, wf, hf, dist = ns["camera"](ctr, frame_pts, lo, hi, az=AZEL[0], el=AZEL[1], target_w=tw, max_h=0.84)
        L = 100.0                                   # longer lens from further back: product-photo perspective
        k = L / cam.data.lens
        cam.location = ctr + (cam.location - ctr) * k
        cam.data.lens = L
        dist *= k
        cam.data.dof.focus_distance = (cam.location - Vector((center.x, lo.y + (hi.y - lo.y) * 0.40,
                                                              center.z))).length
        cam.data.dof.aperture_fstop = 4.0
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
        elif shot == "test":
            path = os.path.join(PREV_DIR, "_test.png")      # scratch render
            if BORDER:
                sc.render.use_border = True
                sc.render.use_crop_to_border = True
                (sc.render.border_min_x, sc.render.border_min_y,
                 sc.render.border_max_x, sc.render.border_max_y) = BORDER
        else:
            path = os.path.join(OUT, f"{shot}.png")
        assert os.path.normcase(os.path.abspath(path)).startswith(_KROOT + os.sep)
        for lo_ in [o for o in sc.objects if o.type == "LIGHT" and o.data.type == "AREA"]:
            # physical lighting rule: no light panel (or bounce card) may sit inside any camera frame
            hs = [lo_.matrix_world @ Vector((a * lo_.data.size / 2, b * (lo_.data.size_y if lo_.data.shape in
                  ("RECTANGLE", "ELLIPSE") else lo_.data.size) / 2, 0)) for a in (-1, 1) for b in (-1, 1)]
            for p in hs + [lo_.matrix_world.translation]:
                q = world_to_camera_view(sc, cam, p)
                inside = q.z > 0 and -0.05 <= q.x <= 1.05 and -0.05 <= q.y <= 1.05
                assert not inside, f"LIGHT PANEL IN FRAME: {lo_.name} ({shot})"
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
    if MODE in ("main", "front") and not EMPTY:
        with open(mpath, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep["renders"]), flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
