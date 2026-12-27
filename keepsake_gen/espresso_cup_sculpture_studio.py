"""Studio renders for kit_espresso_cup_sculpture.py (render only: never saves a .blend or GLB).

blender -b --factory-startup --python espresso_cup_sculpture_studio.py -- --mode midcheck2|main|front|preview|test
        [--samples N] [--azel AZ,EL] [--lift MM] [--name OUTNAME]

ROUND 2: the cup stack is shown as the WORKSHOP ships it - glued and sanded into one smooth curve: each ring's outer
wall runs from the ring below's radius (its bottom) to its own radius (its top), the seams are flush (no edge bevel on
the inner rings) and only the rim ring and the foot's bottom edge get a 1.2 mm round-over. This is the sanded part,
not a hidden lathe body: the cut rings and their materials are the ones in the kit. --lift raises the cup sub-assembly
(cup rings, crema, heart, handle, steam) to show the lift-off reveal; the spoon, the dowel and the disc stay.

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
  * acrylic_opal_3 -> satin opal white cast acrylic: white subsurface with a satin surface on EVERY face, so the cut
    edges render as the stock's own milky edge (no clear-glass edges, no frosted faces over a clear core);
  * the brass handle tube (a hardware line) -> polished brass.
Writes into 09_Ideabook/image_queue/out/blender/<slug>/ (midcheck.png is never overwritten).
"""
import json
import os
import sys

import bpy
from mathutils import Vector

SLUG = "espresso-cup-sculpture"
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
CONCEPT = "no concept image (REBUILD_PLAN section 11 brief); compare with " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_truck-championship-sculpture.png") + " ; " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_fishing-trophy-bass.png")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, SAMPLES, AZEL, LIFT, OUTNAME = "main", 160, None, 0.0, None
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--mode":
        MODE = argv[i + 1]; i += 2; continue
    if a == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    if a == "--lift":
        LIFT = float(argv[i + 1]); i += 2; continue
    if a == "--name":
        OUTNAME = argv[i + 1]; i += 2; continue
    if a == "--azel":
        AZEL = tuple(float(v) for v in argv[i + 1].split(",")); i += 2; continue
    i += 1
if AZEL is None:
    AZEL = (-3.0, 6.0) if MODE == "front" else (-35.0, 20.0)

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_ecs", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
# kit grade: pale honey maple with visible grain, mid-dark chocolate walnut, browner char on maple edges, dark engraving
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
    w = bpy.data.worlds.new("ecs_world")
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


def stock_grade(objs):
    """Opal acrylic (all faces, edges included) and polished brass; this kit's parts only. No emission."""
    old = bpy.data.materials.get("acrylic_opal_3")
    if old is not None:
        old.name = "acrylic_opal_3_build"         # the build's own (GLB) material; the studio one takes the name
    op = bpy.data.materials.new("acrylic_opal_3")
    op.use_nodes = True
    b = op.node_tree.nodes.get("Principled BSDF")
    # satin opal white: milky; light scatters a millimetre or two inside the 3 mm sheet - no emission
    b.inputs["Base Color"].default_value = (0.95, 0.95, 0.93, 1)
    b.inputs["Subsurface Weight"].default_value = 1.0
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.97, 0.90)
    b.inputs["Subsurface Scale"].default_value = 1.5 * MM
    b.inputs["IOR"].default_value = 1.49
    b.inputs["Roughness"].default_value = 0.42
    op.diffuse_color = (0.93, 0.93, 0.91, 1)
    br = bpy.data.materials.new("studio_brass_polished")
    br.use_nodes = True
    q = br.node_tree.nodes.get("Principled BSDF")
    q.inputs["Base Color"].default_value = (0.86, 0.64, 0.28, 1)
    q.inputs["Metallic"].default_value = 1.0
    q.inputs["Roughness"].default_value = 0.16
    br.diffuse_color = (0.86, 0.64, 0.28, 1)
    n = {"opal": 0, "brass": 0}
    for o in objs:
        if str(o.get("material", "")) == "acrylic_opal_3":
            for s in o.material_slots:
                s.material = op                  # every face: the opal stock's edge is the same milky white
                n["opal"] += 1
        elif o.get("component") and o.name.startswith("brass_"):
            for s in o.material_slots:
                s.material = br
                n["brass"] += 1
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


CUP_N = 9


def _cup_objs(objs):
    out = {}
    for o in objs:
        if o.type == "MESH" and not o.get("component") and o.name.startswith("cup_") and o.name[4:6].isdigit():
            out[int(o.name[4:6])] = o
    return [out[k] for k in sorted(out)]


def sand_cup(objs):
    """The workshop sands the glued stack into one curve: ring k's outer wall goes from r(k-1) at its bottom to r(k)
    at its top (material is only removed; the sanded wall never leaves the cut ring). Flush seams: no bevel on the
    inner rings. Round-over (bevel weight) on the foot's bottom outer edge and every edge of the rim ring's top."""
    cups = _cup_objs(objs)
    assert len(cups) == CUP_N, [o.name for o in cups]
    foot = cups[0]
    fw = [foot.matrix_world @ v.co for v in foot.data.vertices]
    ax = Vector(((min(p.x for p in fw) + max(p.x for p in fw)) / 2, (min(p.y for p in fw) + max(p.y for p in fw)) / 2))
    radii, rep = [], []
    for o in cups:
        W = [o.matrix_world @ v.co for v in o.data.vertices]
        radii.append(max((Vector((p.x, p.y)) - ax).length for p in W))
    for k, o in enumerate(cups):
        mw, inv = o.matrix_world, o.matrix_world.inverted()
        W = [mw @ v.co for v in o.data.vertices]
        z0, z1 = min(p.z for p in W), max(p.z for p in W)
        r = radii[k]
        outer = [i for i, p in enumerate(W) if abs((Vector((p.x, p.y)) - ax).length - r) < 0.05 * MM]
        moved = 0
        if k > 0:
            rb = radii[k - 1]
            for i in outer:
                p = W[i]
                if abs(p.z - z0) < 1e-6:
                    d = Vector((p.x, p.y)) - ax
                    q = ax + d * (rb / d.length)
                    o.data.vertices[i].co = inv @ Vector((q.x, q.y, p.z))
                    moved += 1
        # smooth shading on the outer wall only
        os_ = set(outer)
        for f in o.data.polygons:
            f.use_smooth = all(v in os_ for v in f.vertices)
        if k in (0, CUP_N - 1):
            o.data.update()
            att = o.data.attributes.get("bevel_weight_edge") or o.data.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
            W2 = [mw @ v.co for v in o.data.vertices]
            n = 0
            for e in o.data.edges:
                a, b = W2[e.vertices[0]], W2[e.vertices[1]]
                if k == 0:
                    hit = abs(a.z - z0) < 1e-6 and abs(b.z - z0) < 1e-6 and e.vertices[0] in os_ and e.vertices[1] in os_
                else:
                    hit = abs(a.z - z1) < 1e-6 and abs(b.z - z1) < 1e-6
                att.data[e.index].value = 1.0 if hit else 0.0
                n += hit
            rep.append(f"{o.name}: round-over on {n} edges")
        o.data.update()
        rep.append(f"{o.name}: r {radii[k - 1] / MM if k else r / MM:.1f} -> {r / MM:.1f} mm ({moved} verts sanded)")
    print("SANDED CUP", rep, flush=True)
    return {"flush": {o.name for o in cups[1:CUP_N - 1]}, "round": {cups[0].name, cups[-1].name}, "report": rep}


def lift_cup(objs, mm):
    if not mm:
        return []
    names = []
    for o in objs:
        n = o.name
        if (n.startswith("cup_") or n.startswith("crema") or n.startswith("latte_heart") or n.startswith("steam_")) \
                and not o.get("component"):
            m = o.matrix_world.copy()
            m.translation.z += mm * MM
            o.matrix_world = m
            names.append(n)
    bpy.context.view_layer.update()
    print("LIFTED", mm, "mm:", names, flush=True)
    return names


def main():
    root, objs = ns["load"](SLUG)
    ns["setup_render"]()
    notes = ns["rematerial"](objs)
    nmap = solid_maple(objs)
    graded = stock_grade(objs)
    no_emission(objs)
    sanded = sand_cup(objs)
    for o in objs:
        if o.get("component") or o.name in sanded["flush"]:
            continue
        bv = o.modifiers.new("edge_soft", "BEVEL")
        if o.name in sanded["round"]:
            bv.width = 1.2 * MM
            bv.segments = 4
            bv.limit_method = "WEIGHT"
        else:
            bv.width = 0.35 * MM
            bv.segments = 2
            bv.limit_method = "ANGLE"
    lifted = lift_cup(objs, LIFT)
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
           "display_props": "none (the brass rod and the dowel are hardware lines in the BOM)",
           "lighting": "physical: no light linking, all lights visible to all rays, no hidden occluder, no bounce "
                       "card, uniform warm world; helper lights neutral white (no tint); no emitters; solid maple rendered without ply lines; opal acrylic "
                       "edges = the stock's milky edge; every light and area-light corner checked outside every "
                       "camera frame",
           "solid_maple_slots": nmap, "stock_grade": graded, "sanded_cup": sanded["report"], "lift_mm": LIFT,
           "lifted_objects": lifted, "renders": {}}
    if MODE == "front":
        shots = (("front", (1536, 1024)),)
    elif MODE.startswith("midcheck"):
        shots = ((OUTNAME or MODE, (1248, 1024)),)       # round 2: framed so 85 % height gives 72-75 % width
        assert not os.path.exists(os.path.join(OUT, shots[0][0] + ".png")), f"{shots[0][0]}.png exists: never overwrite it"
    elif MODE == "lifted":
        shots = (("main_lifted", (1024, 1024)),)
    elif MODE == "preview":
        shots = (("preview", (1600, 1200)),)
    elif MODE == "test":
        shots = (("test", (1248, 1024)),)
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
        if shot in ("main_sq", "main_lifted"):
            tw, mh = 0.75, 0.75                     # FINISH hero: 1:1, about 75 % fill on both axes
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
    rep["materials"] = [m for m in notes if not m.startswith("acrylic_opal_3->")] + [
        "acrylic_opal_3->acrylic_opal_3 (satin opal white, subsurface, every face; no emission)",
        "maple_solid_*->studio_maple_solid_* (solid maple, no ply lines)"]
    mpath = os.path.join(OUT, "measure.json")
    if os.path.exists(mpath):
        old = json.load(open(mpath, encoding="utf-8"))
        old.setdefault("renders", {}).update(rep["renders"])
        for k in ("slug", "model_bbox_mm_xyz", "readme_W_H_mm", "display_props", "lighting", "solid_maple_slots",
                  "stock_grade", "concept", "materials"):
            old[k] = rep[k]
        old.setdefault("by_shot", {})[OUTNAME or MODE] = {k: rep[k] for k in ("lift_mm", "lifted_objects",
                                                                               "sanded_cup", "model_bbox_mm_xyz")}
        rep = old
    with open(mpath, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep["renders"]), flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
