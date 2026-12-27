"""Studio renders for kit_heart_sculpture.py (render only: never saves a .blend or GLB).

blender -b --factory-startup --python heart_sculpture_studio.py -- --mode midcheck|main|front|preview|test
        [--samples N] [--azel AZ,EL] [--name OUTNAME]

Same approach as the scratchpad render_targets.py and the espresso / key-to-city peers: studio_render.py's look is
exec'd in memory, the model is loaded from its .blend and never re-saved. studio_render.py itself is never edited.

Lighting is physical: the studio's light linking is cleared, every light is visible to every ray type, the window
occluder is removed, the world is a plain warm-neutral colour. Key = a big neutral window-sized area light from the
left; a soft neutral overhead area adds the ceiling bounce. No bounce card, no helper light aimed at any material, no
tint. No material emits (asserted). Every light and every area-light corner is asserted outside every camera frame.

Materials (render honesty, BUILDABILITY gate 2), local overrides only:
  * maple_solid_*  -> SOLID maple (no ply lines on cut edges), built by studio_render's own sheet-wood function;
  * walnut_solid_* -> studio_render's walnut;
  * acrylic_ruby_3 -> through-tinted translucent ruby cast acrylic on EVERY face (edges are the same ruby);
  * acrylic_gold_3 -> gold mirror on the two sheet faces; the cut edges are the stock's real edge (near-clear acrylic
    with the dark mirror backing line), as the key-to-city peer.
Writes into 09_Ideabook/image_queue/out/blender/<slug>/ (midcheck.png is never overwritten).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

SLUG = "heart-sculpture"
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
CONCEPT = "no concept image (REBUILD_PLAN section 11 brief; replaces cath-lab-trace-block); compare with " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_truck-championship-sculpture.png") + " ; " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_fishing-trophy-bass.png")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, SAMPLES, AZEL, OUTNAME, LIFT = "main", 160, None, None, 0.0
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--mode":
        MODE = argv[i + 1]; i += 2; continue
    if a == "--lift":
        LIFT = float(argv[i + 1]); i += 2; continue
    if a == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    if a == "--name":
        OUTNAME = argv[i + 1]; i += 2; continue
    if a == "--azel":
        AZEL = tuple(float(v) for v in argv[i + 1].split(",")); i += 2; continue
    i += 1
if AZEL is None:
    AZEL = (-3.0, 6.0) if MODE == "front" else (-24.0, 18.0)

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_heart", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
# kit grade: pale honey maple with visible grain, mid-dark chocolate walnut, browner char on maple edges, dark engraving
ns["BIRCH"].update(light=(0.80, 0.66, 0.47), dark=(0.66, 0.51, 0.33), figure_k=0.18)
ns["WALNUT"].update(light=(0.150, 0.080, 0.046), dark=(0.040, 0.020, 0.012))
ns["ENGRAVE_ON_WALNUT"] = (0.012, 0.0055, 0.0025)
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
            o.data.color = (1.0, 1.0, 1.0)         # neutral: no tinted lights (house rule 12-26)
    blk = bpy.data.collections.get("_studio_blockers")
    if blk is not None:
        bpy.data.collections.remove(blk)
    for o in list(bpy.context.scene.objects):
        if o.name.startswith("_window"):
            bpy.data.objects.remove(o, do_unlink=True)
    w = bpy.data.worlds.new("heart_world")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.86, 0.80, 0.71, 1)
    bg.inputs["Strength"].default_value = 0.32
    bpy.context.scene.world = w
    sc = bpy.context.scene
    sc.cycles.max_bounces = 16


def key_light(lo, hi):
    """Warm window light from the left, raking across the front so the relief levels and the base steps read;
    plus a soft overhead (ceiling bounce). Physical lights; they light everything."""
    ctr = (lo + hi) / 2
    span = (hi - lo).length
    for o in list(bpy.context.scene.objects):
        if o.name == "_key_window":
            o.data.energy *= 0.55
    L = bpy.data.lights.new("_key_left_window", "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = span * 0.9, span * 1.2
    L.color = (1.0, 1.0, 1.0)                    # neutral: no tinted helper lights
    loc = ctr + Vector((-1.0, -0.35, 0.55)).normalized() * span * 2.2
    L.energy = 4.6 * (span * 2.2) ** 2
    o = bpy.data.objects.new("_key_left_window", L)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (ctr - loc).to_track_quat("-Z", "Y").to_euler()
    S = bpy.data.lights.new("_overhead_soft", "AREA")
    S.shape = "RECTANGLE"
    S.size, S.size_y = span * 1.6, span * 0.8
    S.color = (1.0, 1.0, 1.0)
    sloc = ctr + Vector((0.0, 0.10, 1.0)).normalized() * span * 1.8
    S.energy = 1.4 * (span * 1.8) ** 2
    so = bpy.data.objects.new("_overhead_soft", S)
    bpy.context.scene.collection.objects.link(so)
    so.location = sloc
    so.rotation_euler = (ctr - sloc).to_track_quat("-Z", "Y").to_euler()


def principled(name, color, rough=0.05, metal=0.0, trans=0.0, ior=1.49, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat
    m.diffuse_color = (*color, 1)
    return m


def stock_grade(objs):
    """Ruby (all faces, edges included) and gold mirror (mirror faces, real acrylic edges); this kit's parts only."""
    old = bpy.data.materials.get("acrylic_ruby_3")
    if old is not None:
        old.name = "acrylic_ruby_3_build"         # the build's own (GLB) material; the studio one takes the name
    ruby = principled("acrylic_ruby_3", (0.70, 0.015, 0.035), rough=0.03, trans=0.90)
    face = principled("gold_mirror_face", (1.0, 0.76, 0.34), rough=0.02, metal=1.0, coat=1.0)
    edges = {}

    def edge_mat(na):
        """Near-clear glossy acrylic edge; dark mirror-backing line where the thickness coordinate < 0.3/3."""
        if na in edges:
            return edges[na]
        m = bpy.data.materials.new(f"clear_acrylic_mirror_edge_{na}")
        m.use_nodes = True
        nt = m.node_tree
        for nd in list(nt.nodes):
            nt.nodes.remove(nd)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        clear = nt.nodes.new("ShaderNodeBsdfPrincipled")
        clear.inputs["Base Color"].default_value = (0.90, 0.94, 0.91, 1)
        clear.inputs["Roughness"].default_value = 0.06
        clear.inputs["Transmission Weight"].default_value = 0.92
        clear.inputs["IOR"].default_value = 1.49
        dark = nt.nodes.new("ShaderNodeBsdfPrincipled")
        dark.inputs["Base Color"].default_value = (0.025, 0.022, 0.020, 1)
        dark.inputs["Roughness"].default_value = 0.45
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        lt = nt.nodes.new("ShaderNodeMath")
        lt.operation = "LESS_THAN"
        nt.links.new(sep.outputs["XYZ"[na]], lt.inputs[0])
        lt.inputs[1].default_value = 0.3 / 3.0
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lt.outputs[0], mix.inputs[0])
        nt.links.new(clear.outputs[0], mix.inputs[1])
        nt.links.new(dark.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        m.diffuse_color = (0.9, 0.94, 0.91, 1)
        edges[na] = m
        return m

    felt = principled("felt_charcoal", (0.045, 0.045, 0.050), rough=0.95)
    brass = principled("studio_brass_polished", (0.86, 0.64, 0.28), rough=0.18, metal=1.0)
    n = {"ruby": 0, "gold_edges": 0, "brass": 0}
    for o in objs:
        m = str(o.get("material", ""))
        if m == "acrylic_ruby_3":
            for s in o.material_slots:
                s.material = ruby                  # every face: through-tinted stock, the edge is the same ruby
            n["ruby"] += 1
        elif o.get("component") and o.name.startswith("felt_"):
            for s in o.material_slots:
                s.material = felt                  # bought charcoal felt (through-dyed)
            n["felt"] = n.get("felt", 0) + 1
        elif o.get("component") and o.name.startswith("brass_"):
            for s in o.material_slots:
                s.material = brass                 # the customer's own pin (display only)
            n["brass"] += 1
        elif m == "acrylic_gold_3":
            me = o.data
            if me.users > 1 or "_edged" in me:
                continue
            me["_edged"] = 1
            na, _, _, _ = ns["sheet_axes"](o)
            edge = edge_mat(na)
            me.materials.clear()
            me.materials.append(face)
            me.materials.append(edge)
            for f in me.polygons:
                f.material_index = 1 if abs(f.normal[na]) < 0.5 else 0
                n["gold_edges"] += f.material_index
    print("STOCK", n, flush=True)
    return n


def solid_maple(objs):
    """studio_render classifies every maple part as birch and draws ply laminations on its cut edges. This kit's
    maple is SOLID hard maple: after rematerial, swap each maple_solid_* part's birch sheet material for a solid
    sheet material built by the same shared function in its no-ply branch, with the maple palette and the birch
    char. Local to this script; studio_render.py is untouched."""
    cache, n = {}, 0
    saved = (ns["WALNUT"], ns["CHAR_WALNUT"])
    try:
        ns["WALNUT"] = dict(ns["BIRCH"])
        ns["CHAR_WALNUT"] = ns["CHAR_BIRCH"]
        for o in objs:
            if not str(o.get("material", "")).startswith("maple_solid"):
                continue
            na, ga, ext, z0 = ns["sheet_axes"](o)
            for sl in o.material_slots:
                if sl.material and sl.material.name.startswith("studio_birch"):
                    key = (na, ga)
                    if key not in cache:
                        m = ns["mat_sheet_wood"]("walnut", na, ga)
                        m.name = f"studio_maple_solid_{na}{ga}"
                        cache[key] = m
                    sl.material = cache[key]
                    n += 1
    finally:
        ns["WALNUT"], ns["CHAR_WALNUT"] = saved
    print(f"SOLID MAPLE slots {n}", flush=True)
    return n


def no_emission(objs):
    for o in objs:
        for s in o.material_slots:
            m = s.material
            if not m or not m.use_nodes:
                continue
            for nd in m.node_tree.nodes:
                if nd.type == "EMISSION":
                    assert nd.inputs["Strength"].default_value == 0.0 or not nd.outputs[0].is_linked, \
                        f"EMISSIVE NODE on {o.name} / {m.name}"
                if nd.type == "BSDF_PRINCIPLED":
                    st = nd.inputs["Emission Strength"].default_value
                    col = tuple(nd.inputs["Emission Color"].default_value)[:3]
                    assert st == 0.0 or max(col) == 0.0, f"EMISSIVE MATERIAL on {o.name} / {m.name}"


def _oval(name, rx, ry, h, z0, cx, cy, yaw, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=1.0, depth=1.0)
    o = bpy.context.active_object
    o.name = name
    o.scale = (rx * MM, ry * MM, h * MM)
    o.rotation_euler = (0.0, 0.0, yaw)
    o.location = (cx, cy, z0 + h * MM / 2)
    o.data.materials.append(mat)
    o["component"] = True
    return o


def add_pin(objs, lift_mm):
    """DISPLAY PROP (the buyer's own pin, not in the kit, the BOM or the GLB): a generic oval lapel pin - polished
    gold body with a 1.6 mm gold rim, a navy enamel field and a raised gold centre boss; no marks, letters or logos -
    with its post. lift_mm > 0: the alternate state (rule 22) - the puck (disc, ring, felt) lifted out of its pocket
    and the pin above it, post down, going in."""
    felt = next(o for o in objs if o.name.startswith("felt_pin_face"))
    puck = [o for o in objs if o.name.startswith(("pin_disc", "pin_ring", "felt_pin_face"))]
    for o in puck:
        m = o.matrix_world.copy()
        m.translation.z += lift_mm * MM
        o.matrix_world = m
    bpy.context.view_layer.update()
    W = [felt.matrix_world @ Vector(c) for c in felt.bound_box]
    cx, cy = sum(p.x for p in W) / 8, sum(p.y for p in W) / 8
    ztop = max(p.z for p in W)
    zb = ztop + (14.0 * MM if lift_mm else 0.0)
    gold = principled("pin_gold_polished", (0.90, 0.68, 0.30), rough=0.12, metal=1.0)
    navy = principled("pin_enamel_navy", (0.018, 0.035, 0.13), rough=0.08, coat=1.0)
    yaw = math.radians(18.0)
    made = [_oval("pin_body", 12.0, 8.5, 1.6, zb, cx, cy, yaw, gold),
            _oval("pin_enamel", 10.4, 6.9, 0.35, zb + 1.6 * MM, cx, cy, yaw, navy),
            _oval("pin_boss", 4.6, 3.3, 0.8, zb + 1.6 * MM, cx, cy, yaw, gold)]
    bv = made[0].modifiers.new("rim_round", "BEVEL")
    bv.width, bv.segments = 0.45 * MM, 3
    bv2 = made[2].modifiers.new("boss_dome", "BEVEL")
    bv2.width, bv2.segments = 0.6 * MM, 4
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.55 * MM, depth=8.0 * MM)
    post = bpy.context.active_object
    post.name = "pin_post"
    post.location = (cx, cy, zb - 4.0 * MM)
    post.data.materials.append(gold)
    post["component"] = True
    made.append(post)
    for o in made:
        for f in o.data.polygons:
            f.use_smooth = o.name != "pin_body" or abs(f.normal.z) < 0.5
    print("PIN (display prop)", [o.name for o in made], "lift", lift_mm, flush=True)
    return made


def main():
    root, objs = ns["load"](SLUG)
    ns["setup_render"]()
    notes = ns["rematerial"](objs)
    nmap = solid_maple(objs)
    graded = stock_grade(objs)
    pin = add_pin(objs, LIFT)
    no_emission(objs + pin)
    for o in objs:
        if o.get("component") or o.name.startswith(("nameplate", "h3_rv_inset", "h3_lv_cap")):
            continue                                # no bevel over the engraved recesses (it smeared the letters)
        bv = o.modifiers.new("edge_soft", "BEVEL")
        bv.width = (0.6 if str(o.get("material", "")).startswith(("maple", "walnut")) else 0.3) * MM
        bv.segments = 2
        bv.limit_method = "ANGLE"
    parts = [o for o in objs if not o.get("component")]
    lo, hi = ns["bbox"](parts)
    ns["build_room"](lo, hi, False)
    make_physical()
    key_light(lo, hi)
    bpy.context.view_layer.update()
    center = (lo + hi) / 2
    pts_prod = ns["verts"](parts)
    frame_pts = ns["verts"](objs)
    os.makedirs(OUT, exist_ok=True)
    README_WH = (round((hi.x - lo.x) / MM, 1), round((hi.z - lo.z) / MM, 1))
    rep = {"slug": SLUG, "model_bbox_mm_xyz": [round((hi[k] - lo[k]) / MM, 1) for k in range(3)],
           "readme_W_H_mm": list(README_WH),
           "display_props": "pin_body / pin_enamel / pin_boss / pin_post = a generic oval enamel lapel pin standing in "
                            "for the buyer's own nursing / unit pin (display only; not included, not in the BOM or GLB)",
           "lift_mm": LIFT,
           "lighting": "physical: no light linking, all lights visible to all rays, no hidden occluder, no bounce "
                       "card, uniform warm world; helper lights neutral white (no tint); no emitters; solid maple rendered without ply lines; ruby edges = ruby, "
                       "gold-mirror edges = clear acrylic with the backing line; every light and area-light corner checked outside every "
                       "camera frame",
           "solid_maple_slots": nmap, "stock_grade": graded, "renders": {}}
    if MODE == "front":
        shots = (("front", (1536, 1024)),)
    elif MODE.startswith("midcheck"):
        shots = ((OUTNAME or MODE, (1024, 1024)),)       # square: the piece is about 0.9 : 1, so ~75 % fill both ways
        assert not os.path.exists(os.path.join(OUT, shots[0][0] + ".png")), f"{shots[0][0]}.png exists: never overwrite it"
    elif MODE == "preview":
        shots = (("preview", (1600, 1200)),)
    elif MODE == "test":
        shots = (("test", (1024, 1024)),)
    elif MODE == "lifted":
        shots = ((OUTNAME or "main_lifted", (1536, 1024)),)    # finish alt: the pin puck lifted (use --lift)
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
        if MODE in ("main", "front", "lifted"):
            tw, mh = 0.92, 0.79                     # finish: height-bound, ~75-80 % height fill, top spike clear
        elif shot == "main_sq" or res[0] == res[1]:
            tw, mh = 0.76, 0.90                     # round 3: tighter, ~74-75 % of the width
        else:
            tw = 0.80 if shot == "front" else (0.74 if res[0] > res[1] else 0.80)
            mh = 0.88 if res[0] > res[1] else 0.80
        cam, wf, hf, dist = ns["camera"](center, frame_pts, lo, hi, az=AZEL[0], el=AZEL[1], target_w=tw, max_h=mh)
        Lm = 100.0                                  # longer lens from further back: product-photo perspective
        k = Lm / cam.data.lens
        cam.location = center + (cam.location - center) * k
        cam.data.lens = Lm
        dist *= k
        cam.data.dof.focus_distance = (cam.location - Vector((center.x, lo.y + (hi.y - lo.y) * 0.45,
                                                              center.z))).length
        cam.data.dof.aperture_fstop = 5.6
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
                                "cam_mm": round(dist / MM), "az_el": list(AZEL), "lens_mm": Lm}
        if shot == "preview":
            path = os.path.join(PREV_DIR, f"{SLUG}_preview.png")
        elif shot == "test":
            path = os.path.join(PREV_DIR, "_test.png")
        else:
            path = os.path.join(OUT, f"{shot}.png")
        assert os.path.normcase(os.path.abspath(path)).startswith(_KROOT + os.sep)
        for lo_ in [o for o in sc.objects if o.type == "LIGHT" and o.data.type in ("SPOT", "POINT", "SUN")]:
            if lo_.data.type == "SUN":
                continue                            # a sun has no position (directional); none is added here
            q = world_to_camera_view(sc, cam, lo_.matrix_world.translation)
            assert not (q.z > 0 and -0.05 <= q.x <= 1.05 and -0.05 <= q.y <= 1.05), f"LIGHT IN FRAME: {lo_.name} ({shot})"
        n_chk = 0
        for lo_ in [o for o in sc.objects if o.type == "LIGHT" and o.data.type == "AREA"]:
            hs = [lo_.matrix_world @ Vector((a * lo_.data.size / 2, b * (lo_.data.size_y if lo_.data.shape in
                  ("RECTANGLE", "ELLIPSE") else lo_.data.size) / 2, 0)) for a in (-1, 1) for b in (-1, 1)]
            for p in hs + [lo_.matrix_world.translation]:
                q = world_to_camera_view(sc, cam, p)
                inside = q.z > 0 and -0.05 <= q.x <= 1.05 and -0.05 <= q.y <= 1.05
                assert not inside, f"LIGHT PANEL IN FRAME: {lo_.name} ({shot})"
                n_chk += 1
        assert not [o for o in sc.objects if "card" in o.name.lower()], "no bounce card in this kit's scenes"
        rep["renders"][shot]["light_corners_checked_outside"] = n_chk
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("RENDERED", shot, path, json.dumps(rep["renders"][shot]), flush=True)
    rep["concept"] = CONCEPT
    rep["materials"] = list(notes) + [
        "acrylic_ruby_3->acrylic_ruby_3 (through-tinted translucent ruby, every face; no emission)",
        "acrylic_gold_3->gold_mirror_face + clear_acrylic_mirror_edge (real edge)",
        "maple_solid_*->studio_maple_solid_* (solid maple, no ply lines)"]
    mpath = os.path.join(OUT, "measure.json")
    if os.path.exists(mpath):
        old = json.load(open(mpath, encoding="utf-8"))
        old.setdefault("renders", {}).update(rep["renders"])
        for k in ("slug", "model_bbox_mm_xyz", "readme_W_H_mm", "display_props", "lighting", "solid_maple_slots",
                  "stock_grade", "concept", "materials"):
            old[k] = rep[k]
        rep = old
    with open(mpath, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep["renders"]), flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
