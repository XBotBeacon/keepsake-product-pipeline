"""Studio renders for kit_reindeer_and_sleigh.py (render only: never saves a .blend or GLB).

blender -b --factory-startup --python reindeer_and_sleigh_studio.py -- --mode midcheck|main|front|preview|test
        [--samples N] [--azel AZ,EL] [--empty] [--border x0,y0,x1,y1 (test mode)]

Copied from game_ball_trophy_studio.py (same approach as the scratchpad render_targets.py): studio_render.py's look is exec'd in memory, the model is loaded
from its .blend and never re-saved.

Lighting is physical: the studio's shadow-linking (light linking) is cleared, every light is visible to every ray
type, the window-frame occluder is removed, and the world is a plain warm-neutral colour. The key is a big warm
window-sized area light from the left; a soft overhead area adds the ceiling bounce. There is no bounce card.

Display props: none. The kit's materials use house prefixes, so studio_render's rematerial grades them; the
frosted snow acrylic is then given its stock look (transmissive, rough, faintly milky: frosted both sides).
Writes into 09_Ideabook/image_queue/out/blender/<slug>/ (midcheck.png is never overwritten):
  midcheck.png                        (--mode midcheck; refuses to overwrite)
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

SLUG = "reindeer-and-sleigh"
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
README_WH = (290.0, 263.6)        # one-deer build: plinth width x built height
CONCEPT = os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_truck-championship-sculpture.png") + " ; " + \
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
    AZEL = (-3.0, 6.0) if MODE == "front" else (-22.0, 15.0)

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_rds", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
# kit grade (as game-ball-trophy): pale honey maple with visible grain, mid-dark chocolate walnut, dark engraving
ns["BIRCH"].update(light=(0.80, 0.66, 0.47), dark=(0.66, 0.51, 0.33), figure_k=0.18)
ns["WALNUT"].update(light=(0.150, 0.080, 0.046), dark=(0.040, 0.020, 0.012))
ns["ENGRAVE_ON_WALNUT"] = (0.014, 0.0065, 0.0030)
ns["CHAR_BIRCH"] = (0.36, 0.23, 0.12)


def frost_snow(objs):
    """Frosted cast acrylic (matte both sides) is a stock: transmissive, rough on both faces, faintly milky."""
    m = bpy.data.materials.new("studio_acrylic_frost_snow")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.97, 0.98, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.62
    b.inputs["Transmission Weight"].default_value = 0.92
    b.inputs["IOR"].default_value = 1.49
    b.inputs["Subsurface Weight"].default_value = 0.08
    m.diffuse_color = (0.93, 0.95, 0.97, 1)
    n = 0
    for o in objs:
        if o.get("material") == "acrylic_frost_3":
            for s_ in o.material_slots:
                if s_.material and not s_.material.name.startswith(("engrave", "studio_engrave")):
                    s_.material = m
                    n += 1
    return n


MIRROR_STOCK = {"acrylic_gold_3": ((1.0, 0.74, 0.30), (0.35, 0.22, 0.08)),     # gold mirror acrylic: smoky amber core
                "mirror_silver_3": ((0.95, 0.95, 0.96), (0.45, 0.46, 0.48))}   # silver mirror acrylic: grey core


def mat_mirror_acrylic(key, na):
    """Mirror acrylic is a 3 mm tinted cast sheet with a metallised back: the two faces read as mirror, the
    laser-cut edge shows the tinted translucent acrylic core. Same object-space edge mask as mat_sheet_wood."""
    face, core = MIRROR_STOCK[key]
    m = bpy.data.materials.new(f"studio_{key}_{'XYZ'[na]}")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    fb = nt.nodes.new("ShaderNodeBsdfPrincipled")
    fb.inputs["Base Color"].default_value = (*face, 1)
    fb.inputs["Metallic"].default_value = 1.0
    fb.inputs["Roughness"].default_value = 0.03
    eb = nt.nodes.new("ShaderNodeBsdfPrincipled")
    eb.inputs["Base Color"].default_value = (*core, 1)
    eb.inputs["Metallic"].default_value = 0.0
    eb.inputs["Roughness"].default_value = 0.25
    eb.inputs["Transmission Weight"].default_value = 0.5
    eb.inputs["IOR"].default_value = 1.49
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    vt = nt.nodes.new("ShaderNodeVectorTransform")
    vt.vector_type, vt.convert_from, vt.convert_to = "NORMAL", "WORLD", "OBJECT"
    nt.links.new(geo.outputs["True Normal"], vt.inputs[0])
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vt.outputs[0], sp.inputs[0])
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
    nt.links.new(sp.outputs[na], ab.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"
    nt.links.new(ab.outputs[0], lt.inputs[0]); lt.inputs[1].default_value = 0.55
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lt.outputs[0], mx.inputs[0])
    nt.links.new(fb.outputs[0], mx.inputs[1])
    nt.links.new(eb.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (*face, 1)
    return m


def mirror_edges_and_pink_frost(objs):
    """Gate line 2 (edges match faces): gold/silver mirror acrylic gets mirror faces + tinted translucent edges
    (the moon included, so it reads polished silver, not brushed aluminium); frost engraving on red acrylic is the
    pale pink-white a laser actually leaves on red cast acrylic."""
    cache, n_m, n_p = {}, 0, 0
    pink = bpy.data.materials.new("studio_engrave_frost_on_red")
    pink.use_nodes = True
    pb = next(x for x in pink.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    pb.inputs["Base Color"].default_value = (0.95, 0.80, 0.80, 1)
    pb.inputs["Roughness"].default_value = 0.8
    pink.diffuse_color = (0.95, 0.80, 0.80, 1)
    for o in objs:
        key = str(o.get("material", ""))
        if key in MIRROR_STOCK and not o.get("component"):
            na = ns["sheet_axes"](o)[0]
            mm = cache.setdefault((key, na), None) or mat_mirror_acrylic(key, na)
            cache[(key, na)] = mm
            for s_ in o.material_slots:
                if s_.material and not s_.material.name.startswith(("engrave", "studio_engrave")):
                    s_.material = mm
                    n_m += 1
        if key == "acrylic_red_3":
            for s_ in o.material_slots:
                if s_.material and s_.material.name.startswith("studio_engrave_frost"):
                    s_.material = pink
                    n_p += 1
    return n_m, n_p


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
    w = bpy.data.worlds.new("rds_world")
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


def reflection_mats(cam, ctr, floor_z, res):
    """Something physical for the vertical mirror faces to reflect (they see the desk 0.1-0.8 m in front of the
    product, so far they mirrored warm oak and read ochre): two plain matte cards lying on the desk toward the camera,
    a charcoal felt (near) then a white card (far). The mirrors then show real dark-to-bright gradients and read as
    gold / silver. Both sit entirely OUTSIDE the camera frame (checked); nothing emits; no light linking."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    for o in list(sc.objects):
        if o.name.startswith("_refl_"):
            bpy.data.objects.remove(o, do_unlink=True)
    u = Vector((cam.location.x - ctr.x, cam.location.y - ctr.y, 0.0)).normalized()
    v = Vector((-u.y, u.x, 0.0))
    half_w = 0.9

    def out_of_frame(d):
        for k in (-1.0, -0.5, 0.0, 0.5, 1.0):
            p = Vector((ctr.x, ctr.y, floor_z)) + u * d + v * (k * half_w)
            q = world_to_camera_view(sc, cam, p)
            if q.z > 0 and -0.05 <= q.x <= 1.05 and -0.05 <= q.y <= 1.05:
                return False
        return True
    d0 = 0.05
    while not out_of_frame(d0):
        d0 += 0.01
    d0 += 0.03
    zones = (("_refl_felt", d0, d0 + 0.14, (0.035, 0.032, 0.030), 0.9),
             ("_refl_card", d0 + 0.14, d0 + 1.40, (0.82, 0.80, 0.76), 0.85))
    for name, a, b, col, rough in zones:
        mesh = bpy.data.meshes.new(name)
        c0 = Vector((ctr.x, ctr.y, floor_z + 0.0004))
        vs = [c0 + u * a - v * half_w, c0 + u * a + v * half_w, c0 + u * b + v * half_w, c0 + u * b - v * half_w]
        mesh.from_pydata([tuple(x) for x in vs], [], [(0, 1, 2, 3)])
        o = bpy.data.objects.new(name, mesh)
        sc.collection.objects.link(o)
        m = bpy.data.materials.new(name + "_mat")
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (*col, 1)
        bsdf.inputs["Roughness"].default_value = rough
        o.data.materials.append(m)
        bpy.context.view_layer.update()
        for x in vs:
            q = world_to_camera_view(sc, cam, x)
            assert not (q.z > 0 and -0.05 <= q.x <= 1.05 and -0.05 <= q.y <= 1.05), f"CARD IN FRAME: {name}"
    return round(d0, 3)


def main():
    root, objs = ns["load"](SLUG)
    ns["setup_render"]()
    notes = ns["rematerial"](objs)
    frost_snow(objs)
    print('mirror slots, pink-frost slots:', mirror_edges_and_pink_frost(objs))
    for o in objs:
        if not o.get("component"):
            bv = o.modifiers.new("edge_soft", "BEVEL")
            # a laser-cut edge catches a thin highlight (0.35 mm), as on every kit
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
           "display_props": "none (every visible part is in parts.csv; the brass rods and ball-chain reins are "
                            "BOM hardware)",
           "lighting": "physical: no light linking, all lights visible to all rays, no hidden occluder, uniform warm "
                       "world; two matte reflection cards (charcoal felt, white card) on the desk toward the camera "
                       "for the mirrors to reflect; every area-light and card corner checked outside every frame",
           "renders": {}}
    if MODE == "front":
        shots = (("front", (1536, 1024)),)
    elif MODE in ("midcheck", "midcheck2", "midcheck3"):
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
        rep.setdefault("reflection_cards_start_m", {})[shot] = reflection_mats(cam, ctr, lo.z, res)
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
