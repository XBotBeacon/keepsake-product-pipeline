"""Blender side for kit_gaming_station_hex_number_plate.py. Run after blender_build.py.

  blender -b --factory-startup --python gaming_station_hex_number_plate_blender.py -- grade
      Renames and grades this kit's materials with house prefixes (acrylic_purple_*, walnut, birch) so the
      purple shows as purple (blender_build draws the 'navy' render key), then saves this kit's .blend only
      (so `blender_build.py --glb-only` re-exports the GLB with the right base colours).
  blender -b --factory-startup --python gaming_station_hex_number_plate_blender.py -- render MODE OUT_DIR [samples] [az el]
      MODE = midcheck | main | front | preview. Studio look (studio_render.py exec'd in memory, never saved).
      OUT_DIR must be absolute and inside the Keepsake root (asserted before any write).
"""
import json
import math
import os
import sys

import bpy

SLUG = "gaming-station-hex-number-plate"
KEEPSAKE = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
ROOT_NC = os.path.normcase(os.path.abspath(KEEPSAKE))
KG = os.path.join(KEEPSAKE, "08_Tools", "keepsake_gen")
MODELS = os.path.join(KEEPSAKE, "05_3D_Models")
BLEND = os.path.join(MODELS, SLUG, f"{SLUG}.blend")
PURPLE = (0.20, 0.042, 0.32)          # GLB base colour = same estimated Ponoko Purple swatch as the render
RENDER_PURPLE = tuple(float(v) for v in os.environ.get("GS_PURPLE", "0.20,0.042,0.32").split(","))  # satin albedo
PURPLE_ROUGH = float(os.environ.get("GS_PROUGH", "0.45"))
SUN_ANGLE = float(os.environ.get("GS_SUN", "35"))
HOUSE_FILL_K = float(os.environ.get("GS_HFILL", "1.6"))
README_WH = (120.0, 104.0)
MM = 0.001
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def guard(out_dir):
    assert os.path.isabs(out_dir), f"OUTPUT PATH NOT ABSOLUTE: {out_dir}"
    assert os.path.normcase(os.path.abspath(out_dir)).startswith(ROOT_NC + os.sep), \
        f"OUTPUT OUTSIDE KEEPSAKE ROOT: {out_dir}"
    assert "06_Production_Files" not in out_dir


def grade():
    guard(os.path.dirname(BLEND))
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    for o in bpy.data.objects:
        if o.type != "MESH" or not str(o.get("material", "")).startswith("acrylic_purple"):
            continue
        for s in o.material_slots:
            m = s.material
            if m is None or m.name.startswith("engrave"):
                continue
            if not m.name.startswith("acrylic_purple_satin"):
                m.name = "acrylic_purple_satin"
            b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
            if b:
                b.inputs["Base Color"].default_value = (*PURPLE, 1)
                b.inputs["Roughness"].default_value = 0.45
            m.diffuse_color = (*PURPLE, 1)
    deepen_engraving(0.35)
    bpy.ops.wm.save_mainfile(filepath=BLEND)
    print("GRADED", BLEND, [m.name for m in bpy.data.materials], flush=True)


def deepen_engraving(extra_mm):
    """blender_build recesses engraving 0.4 mm; push the engraved floors back so the recess is about 0.75 mm."""
    import bmesh
    done = set()
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name.split(".")[0] != "face" or o.data.name in done:
            continue
        done.add(o.data.name)
        me = o.data
        eng = {i for i, m in enumerate(me.materials) if m and m.name.startswith("engrave")}
        bm = bmesh.new()
        bm.from_mesh(me)
        zmax = max(v.co.z for v in bm.verts)
        sc = max(o.scale) or 1.0
        d = extra_mm * MM / sc
        floor = set()
        for f in bm.faces:
            if f.material_index in eng and f.normal.z > 0.9 and f.calc_center_median().z < zmax - 1e-6:
                floor.update(f.verts)
        for v in floor:
            v.co.z -= d
        bm.to_mesh(me)
        bm.free()
        print("DEEPENED", o.name, len(floor), "verts", flush=True)


def render(mode, out, samples=128, az=-22.0, el=12.0):
    guard(out)
    guard(os.path.join(MODELS, SLUG))
    studio = os.path.join(KG, "studio_render.py")
    src = open(studio, encoding="utf-8").read().rstrip()
    assert src.endswith("main()")
    ns = {"__name__": "studio_render_kit", "__file__": studio}
    saved = sys.argv
    sys.argv = ["blender", "--", "--out", out, "--samples", str(samples)]
    exec(compile(src[: -len("main()")], studio, "exec"), ns)
    sys.argv = saved
    ns["ACRYLIC_TINT"]["purple"] = RENDER_PURPLE
    # walnut: warmer mid-chocolate with stronger figure and darker streaks (reviewer 12-24)
    # walnut: the house grain is procedural by design. Its streak and figure noise are stretched about 50:1 along
    # the grain, which reads as motion blur on a small 120 mm part; re-exec wood_pattern (in memory only) with
    # shorter streaks, broader figure and a steeper ring slope so cathedral arcs show. Mid chocolate brown.
    wsrc = open(studio, encoding="utf-8").read()
    i0 = wsrc.index("def wood_pattern(")
    i1 = wsrc.index("\ndef ", i0 + 10)
    wp = wsrc[i0:i1]
    for a_, b_ in (('nb.math("MULTIPLY", u, 0.02)', 'nb.math("MULTIPLY", u, P.get("streak_u", 0.02))'),
                   ('nb.math("MULTIPLY", u, 0.006)', 'nb.math("MULTIPLY", u, P.get("fig_u", 0.006))'),
                   ('nb.math("MULTIPLY", v, 0.12)', 'nb.math("MULTIPLY", v, P.get("fig_v", 0.12))')):
        assert a_ in wp, a_
        wp = wp.replace(a_, b_)
    exec(compile(wp, studio + "#wood_pattern_gshex", "exec"), ns)
    ns["WALNUT"].update(light=tuple(float(v) for v in os.environ.get("GS_WL", "0.45,0.222,0.138").split(",")),
                        dark=(0.11, 0.046, 0.024), figure_k=0.50, spacing=3.0,
                        depth=14.0, slope=0.08, warp=1.5, warp_u=0.02, warp_v=0.05, ring_k=0.30, ring=(0.45, 0.88),
                        streak_k=0.45, streak_v=0.6, streak_u=0.10, fig_u=0.012, fig_v=0.05, var_k=0.18,
                        pore_k=0.70, bump=0.35)
    ns["OAK_DESK"].update(streak_u=0.08, fig_u=0.02, warp=4.0)
    # desk: the house plank seam showed as a stray line on the right; re-exec mat_desk without it (in memory)
    i0 = wsrc.index("def mat_desk(")
    i1 = wsrc.index("\ndef ", i0 + 10)
    md = wsrc[i0:i1].replace("nb.math(\"LESS_THAN\", fr, 0.004)", "nb.math(\"LESS_THAN\", fr, -1.0)") \
                    .replace("nb.math(\"GREATER_THAN\", fr, 0.996)", "nb.math(\"GREATER_THAN\", fr, 2.0)")
    assert "fr, -1.0" in md and "fr, 2.0" in md
    exec(compile(md, studio + "#mat_desk_gshex", "exec"), ns)
    ns["ENGRAVE_ON_WALNUT"] = (0.040, 0.018, 0.008)     # charred dark brown, not flat black
    from bpy_extras.object_utils import world_to_camera_view

    root, objs = ns["load"](SLUG)
    ns["setup_render"]()
    notes = ns["rematerial"]([o for o in objs if o.type == "MESH"])
    for mat in bpy.data.materials:                 # satin cast acrylic, not gloss
        if mat.name.startswith("studio_acrylic") and mat.node_tree:
            for n in mat.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Roughness"].default_value = PURPLE_ROUGH
                    if "Coat Weight" in n.inputs:
                        n.inputs["Coat Weight"].default_value = 0.0
    lo, hi = ns["bbox"](objs)
    ns["build_room"](lo, hi, False)
    sun = bpy.data.lights.get("_sun")                # soften the window sun so the 3.2 mm numeral walls cast a
    if sun is not None:                              # soft edge on the purple, not a hard crease
        sun.angle = math.radians(SUN_ANGLE)
    # straight laser-cut walls: no bevel modifier. Honest light (review r2): no render-only or light-linked
    # cards. The house key window (front-left, raking) and the house fill light every object alike; the fill
    # is raised a little so it reaches the shallow numeral wells the way a room bounce would.
    hf = bpy.data.objects.get("_fill")
    if hf is not None and hf.type == "LIGHT":
        hf.data.energy *= HOUSE_FILL_K
    center = (lo + hi) / 2
    sc = bpy.context.scene
    cut = [o for o in objs if o.get("material")]
    pts = [o.matrix_world @ v.co for o in cut for v in o.data.vertices]

    def proj(cam, res):
        xs, ys = [], []
        for p in pts:
            c = world_to_camera_view(sc, cam, p)
            xs.append(c.x * res[0])
            ys.append((1 - c.y) * res[1])
        return max(xs) - min(xs), max(ys) - min(ys)

    dims = [round((max(p[k] for p in pts) - min(p[k] for p in pts)) / MM, 1) for k in range(3)]
    rep = {"slug": SLUG, "model_bbox_mm_xyz": dims, "readme_W_H_mm": list(README_WH),
           "readme_W_over_H": round(README_WH[0] / README_WH[1], 3), "cam_az_el": [az, el], "renders": {},
           "display_props": "none (screws and anchors are not shown)", "materials": notes,
           "concept": os.path.join(KEEPSAKE, "09_Ideabook", "image_queue", "out", "concept", SLUG, "main.png")}
    if mode == "midcheck":
        assert not os.path.exists(os.path.join(out, "midcheck.png")), "midcheck.png exists: not overwritten"
        shots = [("midcheck", (1536, 1024), os.path.join(out, "midcheck.png"))]
    elif mode == "test":
        shots = [("test", (1536, 1024), os.path.join(out, "_wip_test.png"))]
    elif mode == "preview":
        shots = [("preview", (1600, 1200), os.path.join(MODELS, SLUG, f"{SLUG}_preview.png"))]
    elif mode == "front":
        shots = [("front", (1536, 1024), os.path.join(out, "front.png"))]
    else:
        shots = [("main", (1536, 1024), os.path.join(out, "main.png")),
                 ("main_sq", (1024, 1024), os.path.join(out, "main_sq.png"))]
    cams = []
    for shot, res, path in shots:
        guard(os.path.dirname(path))
        ns["RES"] = res
        sc.render.resolution_x, sc.render.resolution_y = res
        for c in cams:
            bpy.data.objects.remove(c, do_unlink=True)
        cam, wf, hf, dist = ns["camera"](center, ns["verts"](objs), lo, hi, az=az, el=el, target_w=0.74, max_h=0.80)
        L = 85.0                                   # a slightly longer lens (product-photo perspective)
        k = L / cam.data.lens
        cam.location = center + (cam.location - center) * k
        cam.data.lens = L
        dist *= k
        cam.data.dof.focus_distance = (cam.location - center).length
        cams = [cam]
        bpy.context.view_layer.update()
        w, h = proj(cam, res)
        rep["renders"][shot] = {"res": list(res), "cut_parts_px_W_H": [round(w, 1), round(h, 1)],
                                "silhouette_W_over_H": round(w / h, 3),
                                "ratio_to_readme": round((w / h) / (README_WH[0] / README_WH[1]), 3),
                                "cam_mm": round(dist / MM), "az_el": [az, el]}
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("RENDERED", path, json.dumps(rep["renders"][shot]), flush=True)
    if mode in ("main", "front"):
        mpath = os.path.join(out, "measure.json")
        if mode == "front" and os.path.exists(mpath):
            old = json.load(open(mpath, encoding="utf-8"))
            old.setdefault("renders", {})["front"] = rep["renders"]["front"]
            rep = old
        with open(mpath, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep["renders"]), flush=True)


if __name__ == "__main__":
    if argv and argv[0] == "grade":
        grade()
    elif argv and argv[0] == "render":
        mode, out = argv[1], argv[2]
        guard(out)
        os.makedirs(out, exist_ok=True)
        s = int(argv[3]) if len(argv) > 3 else 128
        az, el = (float(argv[4]), float(argv[5])) if len(argv) > 5 else (-22.0, 12.0)
        render(mode, out, s, az, el)
# render mode never saves a .blend or exports anything
