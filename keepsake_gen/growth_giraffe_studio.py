"""Studio renders for kit_growth_giraffe.py (copied from pet_hero_sculpture_studio.py; that file is untouched) (render only: never saves a .blend or GLB).

blender -b --factory-startup --python growth_giraffe_studio.py -- --mode midcheck|main|front|preview|test
        [--samples N] [--azel AZ,EL] [--border x0,y0,x1,y1 (test mode)]

Same approach as the scratchpad render_targets.py and the snowman / game-ball studio scripts: studio_render.py's look
is exec'd in memory, the model is loaded from its .blend and never re-saved.

Lighting is physical: the studio's light linking is cleared, every light is visible to every ray type, the window-frame
occluder is removed, the world is a plain warm-neutral colour. Key = a big warm window-sized area light from the left;
a soft overhead area adds the ceiling bounce. There is NO bounce or reflection card. Every area-light corner is
asserted outside every camera frame.

Kit looks (honest stock):
  * solid walnut and solid maple: studio_render's procedural wood WITHOUT the birch ply lines (solid stock has none);
    laser-cut parts keep a charred edge; the slice-stack pieces (sanded after glue-up, a costed labour step) show
    wood on their edges, darker where the edge is end grain, with a faint dark line in every step's inside corner
    (sanding cannot reach it) and a 1.0 mm round where each layer's step corner was sanded;
  * blue acrylic (rosette): studio_render's own opaque acrylic, from blender_build's paint_blue_acrylic colour;
    the stock is coloured right through, so its edges are blue as well;
  * brass crook / pins: the grade script's polished brass (one swept rod for the crook);
  * no mirror acrylic is used.
Writes into 09_Ideabook/image_queue/out/blender/<slug>/ (midcheck*.png is never overwritten).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

SLUG = "growth-giraffe"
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
README_WH = (138.4, 207.0)                 # base width x overall height (mm), from the build (updated at finish)
CONCEPT = "no concept image (new slug); judged against the anchors: " + \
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
ns = {"__name__": "studio_render_sms", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
ns["ENGRAVE_ON_WALNUT"] = (0.014, 0.0065, 0.0030)

sys.path.insert(0, KG)

MAPLE = dict(ns["WALNUT"])
MAPLE.update(light=(0.80, 0.64, 0.44), dark=(0.64, 0.48, 0.30), figure_k=0.14, spacing=8.0, depth=200.0,
             slope=0.02, ring_k=0.20, streak_k=0.22, pore_k=0.0, var_k=0.16, rough=0.48, coat=0.10, bump=0.08)
WALNUT = dict(ns["WALNUT"])
WALNUT.update(light=(0.150, 0.080, 0.046), dark=(0.040, 0.020, 0.012))
CHAR_MAPLE = (0.20, 0.11, 0.05)
SANDED = ("gir_", "bird_body", "bird_wing", "trunk")   # sculpted giraffe + bird: hand-sanded round
SANDED_BEVEL_MM = 1.0                      # round-over left by sanding each 6.4 mm layer edge toward its neighbour
_cache = {}


def sanded_edges(m, na, ga, kind):
    """Honest sanded slice stack (round-2 review, gate line 2):
      * the edge band keeps the wood face colour (sanded), BUT
      * end grain (where the disc edge runs across the grain) soaks up the oil and reads darker, varying around
        the disc;
      * the inside corner where each 3.2 mm step meets the next slice cannot be reached by sanding: a faint dark
        char / glue line runs along the top and bottom 0.25 mm of every slice edge."""
    nt = m.node_tree
    edge_lt = next(nd for nd in nt.nodes if nd.type == "MATH" and nd.operation == "LESS_THAN"
                   and abs(nd.inputs[1].default_value - 0.55) < 1e-6)
    edge_sock = edge_lt.outputs[0]
    edge_lt_val = edge_lt
    # keep the edge mask for our tint, but stop the base material from swapping to char on the edge
    for lk in list(nt.links):
        if lk.from_socket == edge_sock:
            dst = lk.to_socket
            nt.links.remove(lk)
            zero = nt.nodes.new("ShaderNodeValue")
            zero.outputs[0].default_value = 0.0
            nt.links.new(zero.outputs[0], dst)
    bsdf = next(nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED")
    base_link = next(lk for lk in nt.links if lk.to_socket == bsdf.inputs["Base Color"])
    src = base_link.from_socket

    def math(op, a_, b_=None):
        nd = nt.nodes.new("ShaderNodeMath")
        nd.operation = op
        for i, v in enumerate((a_, b_)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                nt.links.new(v, nd.inputs[i])
        return nd.outputs[0]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    vt = nt.nodes.new("ShaderNodeVectorTransform")
    vt.vector_type, vt.convert_from, vt.convert_to = "NORMAL", "WORLD", "OBJECT"
    nt.links.new(geo.outputs["True Normal"], vt.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vt.outputs[0], sep.inputs[0])
    endg = math("POWER", math("ABSOLUTE", sep.outputs[ga]), 2.0)          # 1 where the edge cuts across the grain
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    za = nt.nodes.new("ShaderNodeAttribute"); za.attribute_name = "ks_z0"; za.attribute_type = "OBJECT"
    ta = nt.nodes.new("ShaderNodeAttribute"); ta.attribute_name = "ks_t"; ta.attribute_type = "OBJECT"
    d0 = math("SUBTRACT", sp.outputs[na], za.outputs["Fac"])                   # metres from the slice's lower face
    d1 = math("SUBTRACT", ta.outputs["Fac"], d0)                               # metres from its upper face
    line = math("LESS_THAN", math("MINIMUM", d0, d1), 0.00025)
    dark_end = 0.62 if kind == "maple" else 0.78
    k_end = math("SUBTRACT", 1.0, math("MULTIPLY", endg, 1.0 - dark_end))
    k_line = math("SUBTRACT", 1.0, math("MULTIPLY", line, 0.55))
    k = math("MULTIPLY", k_end, k_line)
    k = math("ADD", math("MULTIPLY", math("SUBTRACT", k, 1.0), edge_sock), 1.0)   # only on the edge band
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    for i in range(3):
        nt.links.new(k, cmb.inputs[i])
    nt.links.new(src, mul.inputs[6])
    nt.links.new(cmb.outputs[0], mul.inputs[7])
    nt.links.remove(base_link)
    nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])


def solid_wood(kind, na, ga, sanded):
    key = (kind, na, ga, sanded)
    if key in _cache:
        return _cache[key]
    old_w, old_c = ns["WALNUT"], ns["CHAR_WALNUT"]
    ns["WALNUT"] = MAPLE if kind == "maple" else WALNUT
    ns["CHAR_WALNUT"] = CHAR_MAPLE if kind == "maple" else old_c
    try:
        m = ns["mat_sheet_wood"]("walnut", na, ga)      # walnut code path = solid stock, no ply lines
    finally:
        ns["WALNUT"], ns["CHAR_WALNUT"] = old_w, old_c
    m.name = f"studio_solid_{kind}{'_sanded' if sanded else ''}"
    if sanded:
        sanded_edges(m, na, ga, kind)
    _cache[key] = m
    return m


def kit_looks(objs):
    n = {"maple": 0, "walnut": 0, "sanded": 0}
    for o in objs:
        m = str(o.get("material", ""))
        if o.get("component"):
            continue
        sanded = o.name.startswith(SANDED)
        kind = "maple" if m.startswith("maple") else "walnut" if m.startswith("walnut") else None
        if kind:
            na, ga, ext, z0 = ns["sheet_axes"](o)
        for s_ in o.material_slots:
            if not s_.material:
                continue
            nm = s_.material.name
            if nm.startswith(("engrave", "studio_engrave")) or "engrave" in nm:
                continue
            if kind:
                s_.material = solid_wood(kind, na, ga, sanded)
                n[kind] += 1
                n["sanded"] += int(sanded)
    return n


def seam_weights(objs):
    """Giraffe layers are puzzle-inlaid (walnut body + maple inlays + collar, edge-glued flush). Sanding rounds the
    layer's outer edges but cannot round a flush glue seam: give a bevel weight only to sharp edges that are NOT on
    a seam with another piece of the same layer."""
    import bmesh
    from mathutils.bvhtree import BVHTree
    groups = {}
    for o in objs:
        if o.name.startswith("gir_L") and not o.get("component"):
            groups.setdefault(o.name[:6], []).append(o)
    n_seam = 0
    for key, grp in groups.items():
        trees = {}
        for o in grp:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bm.transform(o.matrix_world)
            trees[o.name] = BVHTree.FromBMesh(bm)
            bm.free()
        for o in grp:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            lay = bm.edges.layers.float.get("bevel_weight_edge") or bm.edges.layers.float.new("bevel_weight_edge")
            mw = o.matrix_world
            for e in bm.edges:
                w = 0.0
                if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > 0.5:
                    mid = mw @ ((e.verts[0].co + e.verts[1].co) / 2)
                    seam = False
                    for nm, t in trees.items():
                        if nm == o.name:
                            continue
                        hit = t.find_nearest(mid, 6e-5)
                        if hit[0] is not None:
                            seam = True
                            break
                    w = 0.0 if seam else 1.0
                    n_seam += int(seam)
                e[lay] = w
            bm.to_mesh(o.data)
            bm.free()
    print("SEAM EDGES (not bevelled)", n_seam, flush=True)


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
    w = bpy.data.worlds.new("sms_world")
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


def main():
    root, objs = ns["load"](SLUG)
    ns["setup_render"]()
    notes = ns["rematerial"](objs)
    print("KIT LOOKS", kit_looks(objs), flush=True)
    seam_weights(objs)
    for o in objs:
        if not o.get("component"):
            bv = o.modifiers.new("edge_soft", "BEVEL")
            # a laser-cut edge catches a thin highlight (0.35 mm), as on every kit
            sanded = o.name.startswith(SANDED)
            bv.width = (SANDED_BEVEL_MM if sanded else 0.35) * MM
            bv.segments = 5 if sanded else 2
            if o.name.startswith("gir_L"):
                # every outer edge of every piece (walnut AND maple inlay) carries the sanded round; only the
                # flush puzzle-inlay glue seams inside a face (weight 0) stay crisp
                bv.limit_method = "WEIGHT"
            else:
                bv.limit_method = "ANGLE"
            if sanded:
                bv.profile = 0.5
                bv.harden_normals = False
                o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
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
           "display_props": "none (every visible part is in parts.csv; the brass rods are hidden BOM hardware)",
           "lighting": "physical: no light linking, all lights visible to all rays, no hidden occluder, no bounce "
                       "card, uniform warm world; every area-light corner checked outside every camera frame",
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
