"""Blender side for kit_ski_rental_height_ruler_b.py (grade + studio renders). Run after blender_build.py.
Approach copied from the held ski_rental_height_ruler_blender.py / scratchpad br/render_targets.py: studio_render.py
is exec'd in memory and its look applied; the model .blend is never re-saved by a render.

  blender -b --factory-startup --python ski_rental_height_ruler_b_studio.py -- names
  blender -b --factory-startup --python ski_rental_height_ruler_b_studio.py -- grade
      Grades birch as pale honey and walnut mid-dark brown in this kit's .blend (house material names kept), saves it,
      so `blender_build.py --glb-only` re-exports the GLB with those base colours.
  ... -- mid OUT_DIR [samples] [az el]      one quick 3/4 render: OUT_DIR/midcheck.png (refuses to overwrite it)
  ... -- render OUT_DIR [samples] [az el]   main.png 1536x1024, main_sq.png 1024x1024, front.png (az 0),
                                            <slug>_preview.png in 05_3D_Models, measure.json in OUT_DIR
No extra lights or reflection cards: only studio_render's own physical lights.
"""
import json
import math
import os
import sys

import bpy

ROOT = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
SLUG = "ski-rental-height-ruler-b"
KG = os.path.join(ROOT, "08_Tools", "keepsake_gen")
MODELS = os.path.join(ROOT, "05_3D_Models")
MODEL_DIR = os.path.join(MODELS, SLUG)
BLEND = os.path.join(MODEL_DIR, f"{SLUG}.blend")
RW, RH = 110.0, 1000.0           # README W x H (mm)
MM = 0.001
HONEY = (0.62, 0.42, 0.22, 1)    # linear RGB, pale honey birch
WALNUT = (0.13, 0.065, 0.035, 1)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def assert_root(path):
    assert os.path.normcase(os.path.abspath(path)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {path}"


def names():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    for o in bpy.data.objects:
        print("OBJ", o.name, o.type, [m.name for m in getattr(o.data, "materials", [])] if o.data else "")


def grade():
    assert_root(BLEND)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    for m in bpy.data.materials:
        col = HONEY if m.name.startswith("birch") else WALNUT if m.name.startswith("walnut") else None
        if col is None:
            continue
        b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
        if b is not None and not b.inputs["Base Color"].is_linked:
            b.inputs["Base Color"].default_value = col
        m.diffuse_color = col
        print("GRADED", m.name, flush=True)
    bpy.ops.wm.save_mainfile(filepath=BLEND)


def render(out, samples=128, az=-22.0, el=12.0, mid=False, only=False):
    studio = os.path.join(KG, "studio_render.py")
    src = open(studio, encoding="utf-8").read().rstrip()
    assert src.endswith("main()")
    ns = {"__name__": "studio_render_kit", "__file__": studio}
    saved = sys.argv
    sys.argv = ["blender", "--", "--out", out, "--samples", str(samples)]
    exec(compile(src[: -len("main()")], studio, "exec"), ns)
    sys.argv = saved
    from bpy_extras.object_utils import world_to_camera_view

    root, objs = ns["load"](SLUG)
    ns["setup_render"]()
    notes = ns["rematerial"]([o for o in objs if o.type == "MESH"])
    lo, hi = ns["bbox"](objs)
    lo_room = lo.copy()
    lo_room.z -= 0.12                     # console top 120 mm below the ruler
    ns["build_room"](lo_room, hi, True)   # wall touching the board back
    center = (lo + hi) / 2
    sc = bpy.context.scene
    cut = [o for o in objs if o.get("material")]
    pts = [o.matrix_world @ v.co for o in cut for v in o.data.vertices]

    def proj(cam, P, res):
        xs, ys = [], []
        for p in P:
            c = world_to_camera_view(sc, cam, p)
            xs.append(c.x * res[0])
            ys.append((1 - c.y) * res[1])
        return (max(xs) - min(xs)) / (max(ys) - min(ys))

    dims = [round((max(p[k] for p in pts) - min(p[k] for p in pts)) / MM, 1) for k in range(3)]
    rep = {"slug": SLUG, "model_bbox_mm_xyz": dims, "readme_W_H_mm": [RW, RH],
           "readme_W_over_H": round(RW / RH, 3), "cam_az_el": [az, el], "renders": {}, "materials": notes}
    a = math.radians(abs(az))
    rep["expected_turned_W_over_H"] = round((RW * math.cos(a) + dims[1] * math.sin(a)) / RH, 3)
    if mid:
        shots = [("midcheck", (1536, 1024), os.path.join(out, "midcheck.png"), az, el)]
    elif only:
        shots = []
    else:
        shots = [("main", (1536, 1024), os.path.join(out, "main.png"), az, el),
                 ("main_sq", (1024, 1024), os.path.join(out, "main_sq.png"), az, el),
                 ("front", (1536, 1024), os.path.join(out, "front.png"), -2.0, 4.0),
                 ("preview", (1536, 1024), os.path.join(MODEL_DIR, f"{SLUG}_preview.png"), az, el)]
    cams = []
    for shot, res, path, a_, e_ in shots:
        assert_root(path)
        if shot == "midcheck":
            assert not os.path.exists(path), "midcheck.png exists: never overwrite it"
        ns["RES"] = res
        sc.render.resolution_x, sc.render.resolution_y = res
        for c in cams:
            bpy.data.objects.remove(c, do_unlink=True)
        cam, wf, hf, dist = ns["camera"](center, ns["verts"](objs), lo, hi, az=a_, el=e_)
        cams = [cam]
        r = proj(cam, pts, res)
        rep["renders"][shot] = {"res": list(res), "az_el": [a_, e_], "silhouette_W_over_H": round(r, 3),
                                "band_ratio_vs_readme": round(r / (RW / RH), 3), "cam_mm": round(dist / MM)}
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("RENDERED", path, flush=True)
    if not mid:
        # close 3/4 crop of the relief so the L0-L3 depth reads at review
        rel = [o for o in objs if o.type == "MESH" and o.name.split(".")[0] in
               ("skier", "skis", "swoosh_walnut", "swoosh_birch", "skier_spacer")]
        rp = [o.matrix_world @ v.co for o in rel for v in o.data.vertices]
        rlo = rp[0].copy()
        rhi = rp[0].copy()
        for p in rp:
            for k in range(3):
                rlo[k], rhi[k] = min(rlo[k], p[k]), max(rhi[k], p[k])
        rlo.z = max(rlo.z, rhi.z - 0.16)               # top of the run + the skier
        sel = [p for p in rp if p.z >= rlo.z]
        path = os.path.join(out, "relief_crop.png")
        assert_root(path)
        ns["RES"] = (1536, 1024)
        sc.render.resolution_x, sc.render.resolution_y = ns["RES"]
        for c in cams:
            bpy.data.objects.remove(c, do_unlink=True)
        cam, *_ = ns["camera"]((rlo + rhi) / 2, sel, rlo, rhi, az=-30.0, el=14.0, target_w=0.6, max_h=0.8)
        cams = [cam]
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("RENDERED", path, flush=True)
    ns["RES"] = (1536, 1024)
    for c in cams:
        bpy.data.objects.remove(c, do_unlink=True)
    cam, *_ = ns["camera"](center, ns["verts"](objs), lo, hi, az=0.0, el=0.0)
    rep["head_on_W_over_H"] = round(proj(cam, pts, (1536, 1024)), 3)
    if only:
        return
    mpath = os.path.join(out, "midcheck_measure.json" if mid else "measure.json")
    assert_root(mpath)
    with open(mpath, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps({k: v for k, v in rep.items() if k != "materials"}), flush=True)


if __name__ == "__main__":
    if argv and argv[0] == "names":
        names()
    elif argv and argv[0] == "grade":
        grade()
    elif argv and argv[0] in ("render", "mid"):
        out = os.path.abspath(argv[1])
        assert_root(out)
        assert out.lower().endswith(os.path.join("blender", SLUG).lower()), out
        os.makedirs(out, exist_ok=True)
        s = int(argv[2]) if len(argv) > 2 else 128
        az, el = (float(argv[3]), float(argv[4])) if len(argv) > 4 else (-22.0, 12.0)
        render(out, s, az, el, mid=argv[0] == "mid", only=("--relief-only" in argv))
