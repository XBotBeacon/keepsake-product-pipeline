"""Studio renders for kit_welcome_doorway.py (render only: never saves a .blend or GLB).

blender -b --factory-startup --python welcome_doorway_studio.py -- --mode midcheck|midcheck2|main|front|preview|in_use|crop|test
        [--samples N] [--azel AZ,EL] [--empty] [--border x0,y0,x1,y1 (test mode)]

Same approach as the scratchpad render_targets.py: studio_render.py's look is exec'd in memory, the model is loaded
from its .blend and never re-saved.

Lighting is physical: the studio's shadow-linking (light linking) is cleared, every light is visible to every ray
type, the window-frame occluder is removed, and the world is a plain warm-neutral colour. The key is a big warm
window-sized area light from the left; a soft overhead area adds the ceiling bounce. There is no bounce card.

Display props: none. The kit's materials use house prefixes, so studio_render's rematerial grades them (orange and
yellow opaque acrylic come from its house tints); this script adds the kit's own opaque green (acrylic_green_3) and
satin brass (the key, the split ring) grades, and draws the solid maple's edges without ply lines (an in-memory
copy of studio_render.mat_sheet_wood; the shared file is not edited).
Writes into 09_Ideabook/image_queue/out/blender/<slug>/ (midcheck.png is never overwritten):
  midcheck.png, midcheck2.png, midcheck3.png (--mode midcheck / midcheck2 / midcheck3; each refuses to overwrite)
  main.png, main_sq.png, measure.json (--mode main)
  front.png (+ measure.json entry)    (--mode front)
  in_use.png (+ measure.json entry)   (--mode in_use: a plain generic house key, modelled here, hangs on the ring;
                                       a display prop, KEY NOT INCLUDED)
  nameplate_crop.png (+ entry)        (--mode crop: straight-on orthographic crop of the nameplate, both end margins)
and 05_3D_Models/<slug>/<slug>_preview.png (--mode preview), 05_3D_Models/<slug>/_test.png (--mode test).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

SLUG = "welcome-doorway"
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
README_WH = (192.0, 155.0)     # README / model bbox W x H (finish pass: model 192 x 123.2 x 154.8 mm)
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
    AZEL = (-3.0, 6.0) if MODE == "front" else (-22.0, 15.0)

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_wdw", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
# kit grade: pale honey maple with visible grain, mid-dark chocolate walnut, browner char on the maple's laser-cut
# edges (solid wood: no ply lines, see below), dark recessed engraving
ns["BIRCH"].update(light=(0.80, 0.66, 0.47), dark=(0.66, 0.51, 0.33), figure_k=0.18)
ns["WALNUT"].update(light=(0.150, 0.080, 0.046), dark=(0.040, 0.020, 0.012))
ns["ENGRAVE_ON_WALNUT"] = (0.014, 0.0065, 0.0030)
ns["CHAR_BIRCH"] = (0.36, 0.23, 0.12)
# solid maple, not birch ply: the kit's maple parts are SOLID hardwood, so their cut edges must not show ply lines.
# studio_render.mat_sheet_wood draws ply lines for every "birch"-graded sheet; this process (only) swaps in a copy of
# that function with the ply-line block removed. studio_render.py itself is shared and is never edited.
_a = src.index("def mat_sheet_wood(")
_b = src.index("\ndef ", _a + 10)
_fn = src[_a:_b]
_p0 = _fn.index('    if kind == "birch":\n        nply')
_p1 = _fn.index("    edge_col = nb.scale_col(")
_fn = _fn[:_p0] + _fn[_p1:]
assert "ks_n" not in _fn and "glue" not in _fn.split("edge_col")[0]
exec(compile(_fn, STUDIO + " (mat_sheet_wood, ply lines removed for solid maple)", "exec"), ns)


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
    w = bpy.data.worlds.new("wdw_world")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.86, 0.80, 0.71, 1)
    bg.inputs["Strength"].default_value = 0.32
    bpy.context.scene.world = w
    sc = bpy.context.scene
    sc.cycles.transmission_bounces = 16
    sc.cycles.max_bounces = 20
    sc.cycles.transparent_max_bounces = 24
    # refractive caustics back on (studio_render turns them off as a speed shortcut), as the sport-hero kit does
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


def green_brass(objs):
    """This kit's own grades: opaque green cast acrylic (door, garland leaves, bush) as a deep front-door green, and the
    solid brass key + bought brass split ring as satin-brushed lacquered brass (not mirror: unlike the sister kit's
    gold-mirror key). Both are through-coloured stock: the cut edges are the same colour as the faces."""
    g = bpy.data.materials.new("studio_acrylic_green_opaque")
    g.use_nodes = True
    p = g.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (0.012, 0.16, 0.055, 1)
    p.inputs["Roughness"].default_value = 0.22
    try:
        p.inputs["Coat Weight"].default_value = 0.3
    except Exception:
        pass
    g.diffuse_color = (0.012, 0.16, 0.055, 1)
    br = bpy.data.materials.new("studio_brass_satin")
    br.use_nodes = True
    q = br.node_tree.nodes.get("Principled BSDF")
    q.inputs["Base Color"].default_value = (0.86, 0.62, 0.26, 1)
    q.inputs["Metallic"].default_value = 1.0
    q.inputs["Roughness"].default_value = 0.30
    try:
        q.inputs["Anisotropic"].default_value = 0.5
    except Exception:
        pass
    br.diffuse_color = (0.86, 0.62, 0.26, 1)
    n = {"green": 0, "brass": 0}
    for o in objs:
        m = str(o.get("material", ""))
        for s in o.material_slots:
            if not s.material or s.material.name.startswith(("studio_engrave", "engrave")):
                continue
            if m == "acrylic_green_3":
                s.material = g
                n["green"] += 1
            elif m == "brass_sheet_3" or s.material.name.startswith("brass"):
                s.material = br
                n["brass"] += 1
    print("GREEN/BRASS slots", n, flush=True)


def generic_key():
    """In-use display prop (NOT in the kit, NOT included): a plain, unbranded nickel-silver house key, real size
    (54 mm, 2 mm thick), threaded on the 25 mm split ring beside the tag. A real key cannot hang straight (the ring is
    about 40 mm above the deck), so it leans in its own plane until its tip rests on what is under it; the lean is found
    by ray casts against the scene (physical, no hidden supports). Returns (object, info)."""
    import bmesh
    ring = next(o for o in bpy.context.scene.objects if o.get("component") and "ring" in o.name.lower())
    R = 11.6 * MM
    rc = ring.matrix_world.translation.copy()
    h = (ring.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
    z = Vector((0, 0, 1))
    hp = h.cross(z).normalized()
    # outline in key-local mm: hole centre at the origin, the key hangs along -y, x across, thickness along local z
    bow = [(10.5 * math.cos(t), -6.0 + 10.5 * math.sin(t)) for t in [math.radians(a) for a in range(-60, 241, 10)]]
    blade = [(-3.8, -18.0), (-3.8, -46.0), (-1.0, -52.0), (1.6, -50.0), (3.8, -48.5), (2.2, -46.0), (3.8, -43.0),
             (2.0, -40.5), (3.8, -37.5), (1.8, -34.5), (3.8, -31.0), (2.4, -28.0), (3.8, -25.0), (3.8, -18.0)]
    shoulder = [(-8.0, -14.0), (-8.0, -18.5), (8.0, -18.5), (8.0, -14.0)]
    me = bpy.data.meshes.new("_inuse_key_mesh")
    bm = bmesh.new()
    for poly in (bow, blade, shoulder):
        vs = [bm.verts.new((x * MM, y * MM, -1.0 * MM)) for x, y in poly]
        f = bm.faces.new(vs)
        ex = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, 0, 2.0 * MM), verts=[v for v in ex["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    key = bpy.data.objects.new("_inuse_generic_key", me)
    bpy.context.scene.collection.objects.link(key)
    hole = bpy.data.objects.new("_inuse_key_hole", bpy.data.meshes.new("_inuse_key_hole_mesh"))
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=2.4 * MM, radius2=2.4 * MM, depth=6 * MM)
    bm.to_mesh(hole.data)
    bm.free()
    bpy.context.scene.collection.objects.link(hole)
    hole.parent = key
    hole.hide_render = True
    hole.hide_viewport = True
    bo = key.modifiers.new("hole", "BOOLEAN")
    bo.operation = "DIFFERENCE"
    bo.object = hole
    m = bpy.data.materials.new("studio_nickel_key")
    m.use_nodes = True
    q = m.node_tree.nodes.get("Principled BSDF")
    q.inputs["Base Color"].default_value = (0.78, 0.77, 0.74, 1)
    q.inputs["Metallic"].default_value = 1.0
    q.inputs["Roughness"].default_value = 0.26
    key.data.materials.append(m)
    dg = bpy.context.evaluated_depsgraph_get()
    best = None
    tag = next(o for o in bpy.context.scene.objects if o.name.startswith("key_tag"))
    tagc = tag.matrix_world.translation.copy()
    side = -1.0                               # far side of the bow (behind the tag from the camera): '14' stays clear
    th = math.radians(32.0)
    P = rc + R * (math.sin(th) * side * h - math.cos(th) * z)
    cands = []
    for phi_deg in range(-180, 180, 10):      # a 2.4 mm hole on a 0.8 mm wire lets the key splay off the ring plane
        phi = math.radians(phi_deg)
        lean_dir = (math.cos(phi) * hp + math.sin(phi) * h).normalized()
        for a_q in range(0, 352):
            a_deg = a_q * 0.25
            a = math.radians(a_deg)
            d = (-math.cos(a) * z + math.sin(a) * lean_dir).normalized()
            C = P - (2.4 - 0.8) * MM * (-d)
            tip = C + d * 52.0 * MM
            top = Vector((tip.x, tip.y, tip.z + 0.02))
            hit, loc, _n, _i, hob, _m = bpy.context.scene.ray_cast(dg, top, -z, distance=0.3)
            if not hit or tip.z < loc.z - 0.2 * MM:
                continue
            hit2, *_r = bpy.context.scene.ray_cast(dg, C + d * 1.0 * MM, d, distance=49.0 * MM)
            behind = max((C - tagc).dot(h), (tip - tagc).dot(h)) < -2.5 * MM
            if not hit2 and behind and hob and hob.name.startswith("deck"):
                cands.append(dict(side=side, phi=phi_deg, a=a_deg, C=C, d=d, rest_on=hob.name,
                                  rest_z_mm=round(loc.z / MM, 1), clear=True))
            break
    print("KEYDBG candidates", [(c["phi"], c["a"]) for c in cands], flush=True)
    best = min(cands, key=lambda c: c["a"]) if cands else None
    assert best is not None, "no physically resting pose for the generic key"
    d, C = best["d"], best["C"]
    yl = -d
    zl = (h - h.dot(yl) * yl).normalized()     # the key's face stays as square to the wire as its splay allows
    xl = yl.cross(zl).normalized()
    from mathutils import Matrix
    M = Matrix((xl, yl, zl)).transposed().to_4x4()
    M.translation = C
    key.matrix_world = M
    key["component"] = "display_prop"
    info = {k: (v if not isinstance(v, Vector) else [round(c / MM, 1) for c in v] if k == "C" else
                [round(c, 3) for c in v]) for k, v in best.items()}
    info["note"] = ("C = key hole centre (mm, world), d = unit vector hole -> tip, a = lean from vertical (deg), phi = lean "
                    "azimuth; hung on the far side of the bow, wholly behind the tag plane, tip resting on the maple deck, "
                    "blade path clear (ray cast)")
    print("GENERIC KEY", json.dumps(info), flush=True)
    return key, info


def main():
    root, objs = ns["load"](SLUG)
    ns["setup_render"]()
    notes = ns["rematerial"](objs)
    green_brass(objs)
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
    key_info = None
    if MODE == "in_use":
        bpy.context.view_layer.update()
        _k, key_info = generic_key()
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
           "display_props": "none (every visible item is in parts.csv; the brass split ring is in EXTRAS)",
           "lighting": "physical: no light linking, all lights visible to all rays, no hidden occluder, no bounce "
                       "card, uniform warm world; every area-light corner checked outside every camera frame; the only "
                       "lights are the studio's and this script's area lights (no emitters in the model)",
           "renders": {}}
    if MODE == "front":
        shots = (("front", (1536, 1024)),)
    elif MODE == "in_use":
        shots = (("in_use", (1536, 1024)),)
        rep["display_props"] = ("in_use.png only: a plain generic nickel-silver house key on the split ring (the "
                                "buyer's own key; NOT included, modelled in the render script, no brand)")
    elif MODE == "crop":
        shots = (("nameplate_crop", (1600, 400)),)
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
        # main_sq: about 75 % fill (finish pass); main (3:2) is height-limited by the piece's W/H (see measure.json)
        tw = 0.80 if shot in ("front", "main_sq") else 0.76
        if shot == "nameplate_crop":
            plate = next(o for o in parts if str(o.get("part", o.name)).startswith("nameplate") or
                         o.name.startswith("nameplate"))
            plo, phi = ns["bbox"]([plate])
            cd = bpy.data.cameras.new("crop_cam")
            cd.type = "ORTHO"
            cd.ortho_scale = (phi.x - plo.x) * 1.08
            cd.clip_start, cd.clip_end = 0.005, 10
            cam = bpy.data.objects.new("_crop_cam", cd)
            sc.collection.objects.link(cam)
            sc.camera = cam
            pc = (plo + phi) / 2
            cam.location = pc + Vector((0, -0.5, 0))
            cam.rotation_euler = (pc - cam.location).to_track_quat("-Z", "Y").to_euler()
            dist, L = 0.5, 0.0
        else:
            cam, wf, hf, dist = ns["camera"](ctr, frame_pts, lo, hi, az=AZEL[0], el=AZEL[1], target_w=tw,
                                             max_h=0.84)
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
                                "cut_parts_fraction_of_height": round(h / res[1], 3),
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
    if key_info:
        rep["in_use_generic_key"] = key_info
    if "main" in rep["renders"]:
        rep["main_fill_note"] = ("main.png (3:2) is geometry-limited: the piece's 3/4 silhouette is about 1.15 W/H, so "
                                 "at the 0.84 height cap it fills about 63 % of the 1536 px width; main_sq.png is "
                                 "framed to about 75-80 % fill (see its fractions).")
    mpath = os.path.join(OUT, "measure.json")
    if MODE in ("front", "in_use", "crop") and os.path.exists(mpath):
        old = json.load(open(mpath, encoding="utf-8"))
        for k_, v_ in rep["renders"].items():
            old.setdefault("renders", {})[k_] = v_
        if key_info:
            old["in_use_generic_key"] = key_info
        rep = old
    if MODE in ("main", "front", "in_use", "crop") and not EMPTY:
        with open(mpath, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep["renders"]), flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
