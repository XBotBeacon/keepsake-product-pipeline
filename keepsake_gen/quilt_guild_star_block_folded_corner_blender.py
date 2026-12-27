"""Blender side of kit_quilt_guild_star_block_folded_corner.py (this kit only).

  blender -b --factory-startup --python quilt_guild_star_block_folded_corner_blender.py -- grade
      Grades THIS kit's .blend (approach copied from golden_spike_layout_plaque_blender.py, nothing imported from
      it): walnut mid-dark brown with grain, birch honey-beige, gold mirror bright yellow, engraving near-black, brass
      warm. Graded materials are renamed qgsb_* and saved, so `blender_build.py --glb-only <slug>` bakes fresh
      base-colour textures from them.
  blender -b --factory-startup --python quilt_guild_star_block_folded_corner_blender.py -- render [--samples N]
          [--only preview|closed|main]
      House studio look (studio_render.py exec'd in memory, the way scratchpad render_targets.py does it; nothing
      here is saved): <slug>_preview.png (flap open, as the concept) and <slug>_closed.png (alternate state) in
      05_3D_Models/<slug>/, and main.png (1536 x 1024), main_sq.png (1024 x 1024) and measure.json in
      09_Ideabook/image_queue/out/blender/<slug>/.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

SLUG = "quilt-guild-star-block-folded-corner"
KG = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(KG, "..", ".."))
MODELS = os.path.join(ROOT, "05_3D_Models")
OUT_MODEL = os.path.join(MODELS, SLUG)
OUT_MAIN = os.path.join(ROOT, "09_Ideabook", "image_queue", "out", "blender", SLUG)
SCRATCH = os.environ.get("QG_SCRATCH", os.path.join(os.environ.get("TEMP", KG), "qg_studio_scratch"))
MM = 0.001
OPEN_DEG = float(os.environ.get("QG_OPEN", "178.5"))
README_WH = (240.0, 240.0)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "render"
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 160
ONLY = argv[argv.index("--only") + 1] if "--only" in argv else None
AZ = float(os.environ.get("QG_AZ", "-22"))
EL = float(os.environ.get("QG_EL", "12"))


def grade():
    sys.path.insert(0, KG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT_MODEL, f"{SLUG}.blend"))

    def hsv(m, hue=0.5, sat=1.0, val=1.0):
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        links = [lk for lk in nt.links if lk.to_socket == b.inputs["Base Color"]]
        if not links:
            return
        src = links[0].from_socket
        n = nt.nodes.new("ShaderNodeHueSaturation")
        n.inputs["Hue"].default_value = hue
        n.inputs["Saturation"].default_value = sat
        n.inputs["Value"].default_value = val
        nt.links.new(src, n.inputs["Color"])
        nt.links.new(n.outputs["Color"], b.inputs["Base Color"])

    for m in list(bpy.data.materials):
        if not m.use_nodes or m.node_tree.nodes.get("Principled BSDF") is None or m.name.startswith("qgsb_"):
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if m.name.startswith("walnut"):
            hsv(m, 0.497, 1.25, 0.42)
            b.inputs["Roughness"].default_value = 0.5
            m.diffuse_color = (0.17, 0.09, 0.048, 1)
            m.name = "qgsb_walnut"
        elif m.name.startswith("birch"):
            hsv(m, 0.505, 1.75, 0.86)
            m.diffuse_color = (0.70, 0.50, 0.28, 1)
            m.name = "qgsb_birch"
        elif m.name.startswith("gold_mirror"):
            b.inputs["Base Color"].default_value = (1.0, 0.76, 0.22, 1)
            b.inputs["Metallic"].default_value = 1.0
            b.inputs["Roughness"].default_value = 0.22
            m.diffuse_color = (1.0, 0.76, 0.22, 1)
            m.name = "qgsb_gold_mirror"
        elif m.name.startswith("eng"):
            b.inputs["Base Color"].default_value = (0.012, 0.006, 0.003, 1)
            b.inputs["Roughness"].default_value = 0.85
            m.diffuse_color = (0.012, 0.006, 0.003, 1)
        elif m.name.startswith("brass"):
            b.inputs["Base Color"].default_value = (0.95, 0.68, 0.25, 1)
            m.diffuse_color = (0.95, 0.68, 0.25, 1)
    bpy.ops.wm.save_mainfile(filepath=os.path.join(OUT_MODEL, f"{SLUG}.blend"))
    print("GRADED + SAVED", flush=True)


# ------------------------------------------------------------------ render (in memory only)
def _studio(res):
    src = open(os.path.join(KG, "studio_render.py"), encoding="utf-8").read().rstrip()
    assert src.endswith("main()")
    src = src[: -len("main()")]
    ns = {"__name__": "studio_render_qg", "__file__": os.path.join(KG, "studio_render.py")}
    saved = sys.argv
    os.makedirs(SCRATCH, exist_ok=True)
    sys.argv = ["blender", "--", "--out", SCRATCH, "--samples", str(SAMPLES), "--res", str(res[0]), str(res[1])]
    exec(compile(src, os.path.join(KG, "studio_render.py"), "exec"), ns)
    sys.argv = saved
    return ns


def _pts(objs):
    out = []
    for o in objs:
        mw = o.matrix_world
        out += [mw @ v.co for v in o.data.vertices]
    return out


def _project(cam, pts, res):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    xs, ys = [], []
    for p in pts:
        c = world_to_camera_view(sc, cam, p)
        xs.append(c.x * res[0])
        ys.append((1 - c.y) * res[1])
    return min(xs), min(ys), max(xs), max(ys)


def _close_flap(root):
    """Fold the flap and its lug back down onto the label (about the brass hinge rod's axis)."""
    rod = bpy.data.objects.get("brass_hinge_rod")
    mw = rod.matrix_world
    p0 = mw.translation.copy()
    ax = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
    rot = Matrix.Translation(p0) @ Matrix.Rotation(math.radians(OPEN_DEG), 4, ax) @ Matrix.Translation(-p0)
    for o in root.children_recursive:
        if o.name.split(".")[0] in ("flap", "flap_back", "lug"):
            o.matrix_world = rot @ o.matrix_world
    bpy.context.view_layer.update()


def render_one(shot, res, closed=False, az=None, el=None, out_path=None):
    ns = _studio(res)
    root, objs = ns["load"](SLUG)
    if closed:
        _close_flap(root)
    ns["setup_render"]()
    sc = bpy.context.scene
    sc.cycles.samples = SAMPLES
    sc.render.resolution_x, sc.render.resolution_y = res
    ns["RES"] = res
    notes = ns["rematerial"]([o for o in objs if o.type == "MESH"])
    lo, hi = ns["bbox"](objs)
    ns["build_room"](lo, hi, False)
    center = (lo + hi) / 2
    cam, wf, hf, dist = ns["camera"](center, ns["verts"](objs), lo, hi, az=AZ if az is None else az,
                                     el=EL if el is None else el)
    cam.data.dof.aperture_fstop = max(cam.data.dof.aperture_fstop, 14.0)   # the open flap stands ~70 mm proud
    sc.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    cut = [o for o in objs if o.type == "MESH" and not o.get("component")]
    x0, y0, x1, y1 = _project(cam, _pts(cut), res)
    p = _pts(cut)
    dims = [round((max(v[k] for v in p) - min(v[k] for v in p)) / MM, 1) for k in range(3)]
    info = {"res": list(res), "product_px": [round(x1 - x0, 1), round(y1 - y0, 1)],
            "product_img_W_over_H": round((x1 - x0) / (y1 - y0), 3), "cam_mm": round(dist / MM),
            "fstop": round(cam.data.dof.aperture_fstop, 1), "az_el": [AZ if az is None else az, EL if el is None else el],
            "materials": notes, "model_dims_mm_xyz": dims, "frame_fill_w_h": [round(wf, 3), round(hf, 3)]}
    print("RENDERED", shot, json.dumps(info), flush=True)
    return info


def render_all():
    rep = {"slug": SLUG, "readme_W_H_mm": list(README_WH), "renders": {}}
    if ONLY in (None, "preview"):
        render_one("preview", (1536, 1024), False, out_path=os.path.join(OUT_MODEL, f"{SLUG}_preview.png"))
    if ONLY in (None, "closed"):
        render_one("closed", (1536, 1024), True, out_path=os.path.join(OUT_MODEL, f"{SLUG}_closed.png"))
    if ONLY in (None, "main"):
        os.makedirs(OUT_MAIN, exist_ok=True)
        for shot, res in (("main", (1536, 1024)), ("main_sq", (1024, 1024))):
            info = render_one(shot, res, False, out_path=os.path.join(OUT_MAIN, f"{shot}.png"))
            rep["renders"][shot] = info
        rep["model_bbox_mm_xyz"] = rep["renders"]["main"]["model_dims_mm_xyz"]
        r = rep["renders"]["main"]["product_img_W_over_H"] / (README_WH[0] / README_WH[1])
        rep["silhouette_WH_over_readme_WH"] = round(r, 3)
        rep["band_0_8_to_1_0_ok"] = 0.8 <= r <= 1.0
        rep["note"] = ("Silhouette = laser-cut parts only (rod / hanger excluded). Flap shown open on its stop (it swings "
                       "like a door toward the viewer and stands ~70 mm proud of the face, so bbox depth is the open "
                       "state; closed depth = 30 mm as README). Nothing hidden (all parts are in the kit).")
        with open(os.path.join(OUT_MAIN, "measure.json"), "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
        print("MEASURE", json.dumps(rep), flush=True)


if MODE == "grade":
    grade()
else:
    render_all()
# render mode never saves the .blend and never exports
