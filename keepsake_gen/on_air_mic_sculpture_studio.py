"""Studio renders for kit_on_air_mic_sculpture.py (render only: never saves a .blend or GLB).

blender -b --factory-startup --python on_air_mic_sculpture_studio.py -- --mode main|front|stop_lo|stop_hi|preview|test|midcheck*
        [--samples N] [--azel AZ,EL] [--tilt DEG] [--square]

--tilt re-poses the capsule (+ axles, knobs) about its real pivot (from <slug>.pivot.json, written by the kit) to show
the working tilt (render-only pose of a real articulation); --square renders 1024 x 1024 framed to about 75 % fill.
FINISH: there is NO bounce card and NO helper object of any kind (the round-2 card was removed: it only made the gold
ring mirror white). The gold ring mirrors whatever the real room gives it. The key window light turns with the camera
(same light relative to the view; unchanged at the default az -22); every gate below still runs on every shot.
The wall is a darker warm grey so the pale grille separates from it (a physical colour change of the wall).

Same approach as the scratchpad render_targets.py: studio_render.py's look is exec'd in memory, the model is loaded
from its .blend and never re-saved. studio_render.py itself is never edited.

Lighting is physical: the studio's shadow-linking (light linking) is cleared, every light is visible to every ray
type, the window-frame occluder is removed, and the world is a plain warm-neutral colour. Key = a big warm
window-sized area light from the left; a soft overhead area adds the ceiling bounce. No bounce card. No material
emits (asserted). Every light and every area-light corner is asserted outside every camera frame.

Materials (render honesty, BUILDABILITY gate 2), local overrides only:
  * maple_solid_*  -> SOLID maple (no ply lines on the cut edges): studio_render's birch sheet material is swapped for
    one built by the same shared function in its no-ply branch with the maple palette and the birch char;
  * walnut_solid_* -> studio_render's walnut (it draws no ply lines on walnut);
  * acrylic_amber_3 -> amber transparent cast acrylic on EVERY face (through-tinted: the cut edges are the same
    amber as the faces);
  * acrylic_gold_3 (the trim ring) -> faces a real gold mirror under a clear coat; the cut EDGE faces are the real
    edge of mirror acrylic: near-clear glossy acrylic with a thin dark line (0.3 mm coat + backing) on the coated
    side (local z = 0, glued down; acrylic side out);
  * the brass tubes (post, knob sleeves, axles; hardware lines) -> polished brass.
Lighting check: every light's corners are projected AND a 64 x 43 ray grid over each camera frame (+5 % margin) is
intersected with every area-light rectangle and every point light's 5 cm sphere: none may be hit. No bounce card.
Writes into 09_Ideabook/image_queue/out/blender/<slug>/ (midcheck.png is never overwritten).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

SLUG = "on-air-mic-sculpture"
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
CONCEPT = "no concept image (REBUILD_PLAN section 15 brief); compare with " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_truck-championship-sculpture.png") + " ; " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_fishing-trophy-bass.png")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, SAMPLES, AZEL, TILT_TO, SQUARE = "main", 160, None, None, False
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--mode":
        MODE = argv[i + 1]; i += 2; continue
    if a == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    if a == "--tilt":
        TILT_TO = float(argv[i + 1]); i += 2; continue
    if a == "--square":
        SQUARE = True; i += 1; continue
    if a == "--azel":
        AZEL = tuple(float(v) for v in argv[i + 1].split(",")); i += 2; continue
    i += 1
if AZEL is None:
    AZEL = (-3.0, 6.0) if MODE == "front" else (-22.0, 14.0)

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_oams", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
# kit grade: pale honey maple with visible grain, mid-dark chocolate walnut, browner char on maple edges, dark engraving
ns["BIRCH"].update(light=(0.80, 0.66, 0.47), dark=(0.66, 0.51, 0.33), figure_k=0.18)
ns["WALNUT"].update(light=(0.150, 0.080, 0.046), dark=(0.040, 0.020, 0.012))
ns["ENGRAVE_ON_WALNUT"] = (0.014, 0.0065, 0.0030)
ns["CHAR_BIRCH"] = (0.36, 0.23, 0.12)


def retilt(root, objs, to_deg):
    """Re-pose the moving group (capsule laminations, axles, knob caps and sleeves) about the real pivot axis."""
    import math
    from mathutils import Matrix
    pj = json.load(open(os.path.join(PREV_DIR, f"{SLUG}.pivot.json"), encoding="utf-8"))
    lo_, hi_ = pj["tilt_range"]
    assert lo_ <= to_deg <= hi_, f"tilt {to_deg} outside the stops {pj['tilt_range']}"
    piv = root.matrix_world @ Vector(tuple(v * MM for v in pj["pivot_mm"]))
    axis = (root.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
    R = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-(to_deg - pj["tilt"])), 4, axis) @ \
        Matrix.Translation(-piv)
    n = 0
    for o in objs:
        if o.name.startswith(tuple(pj["moving_prefixes"])):
            o.matrix_world = R @ o.matrix_world
            n += 1
    bpy.context.view_layer.update()
    print("RETILT", to_deg, "moved", n, flush=True)
    return n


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
    w = bpy.data.worlds.new("oams_world")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.86, 0.80, 0.71, 1)
    bg.inputs["Strength"].default_value = 0.32
    bpy.context.scene.world = w
    sc = bpy.context.scene
    sc.cycles.max_bounces = 16


def key_light(lo, hi):
    """Warm window light from the left, raking across the front so the cup's ring steps and the base steps read;
    plus a soft overhead (ceiling bounce). Physical lights; they light everything."""
    ctr = (lo + hi) / 2
    span = (hi - lo).length
    for o in list(bpy.context.scene.objects):
        if o.name == "_key_window":
            o.data.energy *= 0.55
    L = bpy.data.lights.new("_key_left_window", "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = span * 0.9, span * 1.2
    L.color = (1.0, 0.88, 0.72)
    # round 3: the window turns with the camera (same light relative to the view; 0 at the default az -22), so the
    # side 3/4 tilt-stop shots keep the window behind the camera, out of frame (the gates are unchanged)
    from mathutils import Matrix
    dv = Matrix.Rotation(math.radians(-(AZEL[0] + 22.0)), 3, "Z") @ Vector((-1.0, -0.35, 0.55))
    loc = ctr + dv.normalized() * span * 2.2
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
    """Amber acrylic (every face), gold-mirror faces + real mirror-acrylic edges, polished brass. No emission."""
    amber = principled("clear_acrylic_amber", (0.98, 0.52, 0.07), rough=0.04, trans=0.88)
    face = principled("gold_mirror_face", (1.0, 0.76, 0.34), rough=0.03, metal=1.0, coat=1.0)
    brass = principled("studio_brass_polished", (0.86, 0.64, 0.28), rough=0.16, metal=1.0)
    edges = {}

    def edge_mat(na):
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

    n = {"amber": 0, "gold_edge_faces": 0, "brass": 0}
    for o in objs:
        m = str(o.get("material", ""))
        if m == "acrylic_amber_3":
            for s in o.material_slots:
                s.material = amber
            n["amber"] += 1
        elif m == "acrylic_gold_3":
            me = o.data
            if "_edged" in me:
                continue
            me["_edged"] = 1
            na, _, _, _ = ns["sheet_axes"](o)
            edge = edge_mat(na)
            me.materials.clear()
            me.materials.append(face)
            me.materials.append(edge)
            for f in me.polygons:
                f.material_index = 1 if abs(f.normal[na]) < 0.5 else 0
                n["gold_edge_faces"] += f.material_index
        elif o.get("component") and o.name.startswith("brass_"):
            for s in o.material_slots:
                s.material = brass
            n["brass"] += 1
    print("STOCK", n, flush=True)
    return n


def lights_ray_grid(sc, cam, nx=64, ny=43, margin=0.05):
    """Ray-grid test: cast nx x ny rays through the camera frame (+ margin) and intersect each with every area
    light's rectangle and every point / spot light's 5 cm sphere. Returns the number of hits (must be 0)."""
    fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]   # tr, br, bl, tl
    o = cam.matrix_world.translation
    hits = 0
    lights = [l for l in sc.objects if l.type == "LIGHT"]
    for i in range(nx + 1):
        for j in range(ny + 1):
            u, v = -margin + (1 + 2 * margin) * i / nx, -margin + (1 + 2 * margin) * j / ny
            top = fr[3].lerp(fr[0], u)
            bot = fr[2].lerp(fr[1], u)
            d = (bot.lerp(top, v) - o).normalized()
            for l in lights:
                mw = l.matrix_world
                p = mw.translation
                if l.data.type == "AREA":
                    nrm = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
                    den = d.dot(nrm)
                    if abs(den) < 1e-9:
                        continue
                    t = (p - o).dot(nrm) / den
                    if t <= 0:
                        continue
                    q = mw.inverted() @ (o + d * t)
                    sx = l.data.size / 2
                    sy = (l.data.size_y if l.data.shape in ("RECTANGLE", "ELLIPSE") else l.data.size) / 2
                    if abs(q.x) <= sx and abs(q.y) <= sy:
                        hits += 1
                elif l.data.type in ("POINT", "SPOT"):
                    w = p - o
                    t = w.dot(d)
                    if t > 0 and (w - d * t).length < 0.05:
                        hits += 1
    return hits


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
            if o.name.startswith("cap_grille"):
                ga = next(k for k in range(3) if k not in (na, ga))   # grille grain HORIZONTAL, along the slots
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


def main():
    root, objs = ns["load"](SLUG)
    if TILT_TO is not None:
        retilt(root, objs, TILT_TO)
    ns["setup_render"]()
    notes = ns["rematerial"](objs)
    nmap = solid_maple(objs)
    graded = stock_grade(objs)
    no_emission(objs)
    for o in objs:
        if not o.get("component"):
            bv = o.modifiers.new("edge_soft", "BEVEL")
            bv.width = 0.35 * MM
            bv.segments = 2
            bv.limit_method = "ANGLE"
    parts = [o for o in objs if not o.get("component")]
    lo, hi = ns["bbox"](parts)
    w = ns["TINT"][ns["VIEW"]]["wall"]
    ns["TINT"][ns["VIEW"]]["wall"] = tuple(c * 0.74 for c in w)       # darker warm wall (in memory only)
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
           "display_props": "none (the brass tubes are hardware lines in the BOM)",
           "lighting": "physical: no light linking, all lights visible to all rays, no hidden occluder; NO bounce "
                       "card, reflector or helper object; key window light turned with the camera (same light "
                       "relative to the view); darker warm wall; uniform warm world; no emitters; solid maple rendered without ply lines; amber acrylic "
                       "edges = amber; gold-mirror edges = near-clear with a dark coat line; every light corner and "
                       "a 64 x 43 ray grid checked outside every camera frame",
           "solid_maple_slots": nmap, "stock_grade": graded, "renders": {}}
    if MODE == "front":
        shots = (("front", (1536, 1024)),)
    elif MODE.startswith("midcheck"):
        shots = ((MODE, (1024, 1024) if SQUARE else (1536, 1024)),)
        assert not os.path.exists(os.path.join(OUT, MODE + ".png")), f"{MODE}.png exists: never overwrite it"
    elif MODE in ("stop_lo", "stop_hi"):
        assert TILT_TO is not None, "stop shots need --tilt"
        shots = ((MODE, (1024, 1024)),)
    elif MODE == "preview":
        shots = (("preview", (1600, 1200)),)
    elif MODE == "test":
        shots = (("test", (1024, 1024) if SQUARE else (1536, 1024)),)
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
        tw = 0.80 if shot == "front" else (0.78 if res[0] > res[1] else 0.78)
        mh = 0.84 if res[0] > res[1] else 0.76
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
        helpers = [o.name for o in sc.objects if "card" in o.name.lower() or "bounce" in o.name.lower()
                   or "reflector" in o.name.lower()]
        assert not helpers, f"HELPER OBJECT IN SCENE ({shot}): {helpers}"
        rep["renders"][shot]["helper_objects"] = 0
        rh = lights_ray_grid(sc, cam)
        assert rh == 0, f"LIGHT HIT BY THE CAMERA RAY GRID ({shot}): {rh}"
        rep["renders"][shot]["light_corners_checked_outside"] = n_chk
        rep["renders"][shot]["ray_grid_light_hits"] = rh
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("RENDERED", shot, path, json.dumps(rep["renders"][shot]), flush=True)
    rep["concept"] = CONCEPT
    rep["materials"] = notes
    mpath = os.path.join(OUT, "measure.json")
    rep["tilt_deg"] = TILT_TO
    if MODE in ("front", "stop_lo", "stop_hi") and os.path.exists(mpath):
        old = json.load(open(mpath, encoding="utf-8"))
        r = dict(rep["renders"][MODE], tilt_deg=TILT_TO)
        old.setdefault("renders", {})[MODE] = r
        rep = old
    if MODE in ("main", "front", "stop_lo", "stop_hi"):
        with open(mpath, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep["renders"]), flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
