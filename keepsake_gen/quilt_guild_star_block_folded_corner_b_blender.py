"""Blender side of kit_quilt_guild_star_block_folded_corner_b.py (this kit only; nothing shared is edited).

  blender -b --factory-startup --python quilt_guild_star_block_folded_corner_b_blender.py -- grade
      Grades THIS kit's .blend for the GLB base colours (approach copied from the held kit's script): walnut
      mid-dark brown, birch honey-beige, gold mirror bright, engraving near-black, brass warm. Material NAMES ARE
      KEPT (birch*, walnut*, gold_mirror*, engrave*: the house prefixes studio_render.py's rematerial recognises);
      a custom property guards against grading twice. Then re-export with `blender_build.py --glb-only <slug>`.
  blender -b --factory-startup --python quilt_guild_star_block_folded_corner_b_blender.py -- render
          --mode midcheck|final [--samples N]
      House studio look: studio_render.py is exec'd in memory (render_targets.py approach, copied); nothing is
      saved or exported. Lighting is made physical after build_room(): the key/fill shadow-linking blocker
      collections are cleared, the fill is visible in reflections again, and the invisible window occluder is
      removed (so no light-linked or object-only lights remain). The piece leans 5 deg back against the wall,
      resting on its bottom-rear edge.
        midcheck -> 09_Ideabook/image_queue/out/blender/<slug>/midcheck.png (never overwritten)
        final    -> main.png (1536x1024), main_sq.png (1024x1024), measure.json there, and
                    05_3D_Models/<slug>/<slug>_preview.png (= main) + <slug>_closed.png (flap closed)
"""
import json
import math
import os
import shutil
import sys

import bpy
from mathutils import Matrix, Vector

ROOT_RAW = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
ROOT = os.path.normcase(os.path.abspath(ROOT_RAW))
KG = os.path.join(ROOT_RAW, "08_Tools", "keepsake_gen")
STUDIO = os.path.join(KG, "studio_render.py")
SLUG = "quilt-guild-star-block-folded-corner-b"
OUT_MODEL = os.path.join(ROOT_RAW, "05_3D_Models", SLUG)
OUT = os.path.join(ROOT_RAW, "09_Ideabook", "image_queue", "out", "blender", SLUG)
SCRATCH = r"C:\Users\you\AppData\Local\Temp\claude\s\923771653592\scratchpad\qgb_scratch"
for _d in (OUT, OUT_MODEL):
    assert os.path.normcase(os.path.abspath(_d)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"
BLEND = os.path.join(OUT_MODEL, f"{SLUG}.blend")
MM = 0.001
README_WH = (180.0, 180.0)
LEAN = 5.0

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CMD = argv[0] if argv else "render"
MODE, SAMPLES = "midcheck", 96
AZ, EL = float(os.environ.get("QGB_AZ", "-22")), float(os.environ.get("QGB_EL", "12"))
i = 1
while i < len(argv):
    if argv[i] == "--mode":
        MODE = argv[i + 1]; i += 2; continue
    if argv[i] == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    i += 1


# ------------------------------------------------------------------ grade (saves the .blend; names kept)
def grade():
    bpy.ops.wm.open_mainfile(filepath=BLEND)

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
        if not m.use_nodes or m.node_tree.nodes.get("Principled BSDF") is None or m.get("qgb_graded"):
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        n = m.name
        if n.startswith("walnut"):
            hsv(m, 0.497, 1.25, 0.42)
            b.inputs["Roughness"].default_value = 0.5
            m.diffuse_color = (0.17, 0.09, 0.048, 1)
        elif n.startswith("birch"):
            hsv(m, 0.503, 1.35, 0.90)
            m.diffuse_color = (0.74, 0.58, 0.38, 1)
        elif n.startswith("gold_mirror"):
            b.inputs["Base Color"].default_value = (1.0, 0.76, 0.22, 1)
            b.inputs["Metallic"].default_value = 1.0
            b.inputs["Roughness"].default_value = 0.18
            m.diffuse_color = (1.0, 0.76, 0.22, 1)
        elif n.startswith("engrave"):
            b.inputs["Base Color"].default_value = (0.03, 0.015, 0.007, 1)
            b.inputs["Roughness"].default_value = 0.85
            m.diffuse_color = (0.03, 0.015, 0.007, 1)
        elif n.startswith("brass"):
            b.inputs["Base Color"].default_value = (0.95, 0.68, 0.25, 1)
            m.diffuse_color = (0.95, 0.68, 0.25, 1)
        else:
            continue
        m["qgb_graded"] = 1
    bpy.ops.wm.save_mainfile(filepath=BLEND)
    print("GRADED + SAVED (names kept):", sorted(m.name for m in bpy.data.materials), flush=True)


# ------------------------------------------------------------------ render (in memory only)
def load_studio():
    src = open(STUDIO, encoding="utf-8").read().rstrip()
    assert src.endswith("main()")
    src = src[: -len("main()")]
    ns = {"__name__": "studio_render_qgb", "__file__": STUDIO}
    saved = sys.argv
    os.makedirs(SCRATCH, exist_ok=True)
    sys.argv = ["blender", "--", "--out", SCRATCH, "--samples", str(SAMPLES)]
    exec(compile(src, STUDIO, "exec"), ns)
    sys.argv = saved
    return ns


def obj_pts(objs):
    out = []
    for o in objs:
        mw = o.matrix_world
        out += [mw @ v.co for v in o.data.vertices]
    return out


def project(cam, pts, res):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    xs, ys = [], []
    for p in pts:
        c = world_to_camera_view(sc, cam, p)
        xs.append(c.x * res[0]); ys.append((1 - c.y) * res[1])
    return min(xs), min(ys), max(xs), max(ys)


def world_dims(objs):
    p = obj_pts(objs)
    return [round((max(v[k] for v in p) - min(v[k] for v in p)) / MM, 1) for k in range(3)]


def close_flap(root):
    """Swing the flap, its backing and the lug shut about the brass rod's axis (alternate state)."""
    import kit_quilt_guild_star_block_folded_corner_b as K
    rod = bpy.data.objects.get("brass_hinge_rod")
    mw = rod.matrix_world
    p0 = mw.translation.copy()
    ax = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
    ang = K.rest_angle()
    rot = Matrix.Translation(p0) @ Matrix.Rotation(math.radians(ang), 4, ax) @ Matrix.Translation(-p0)
    for o in root.children_recursive:
        if o.name.split(".")[0] in ("flap", "flap_back", "lug"):
            o.matrix_world = rot @ o.matrix_world
    bpy.context.view_layer.update()


def physical_lights():
    """Undo build_room()'s non-physical tricks in THIS scene only (studio_render.py is untouched)."""
    sc = bpy.context.scene
    for o in list(sc.objects):
        if o.type == "LIGHT":
            try:
                o.light_linking.blocker_collection = None
                o.light_linking.receiver_collection = None
            except Exception:
                pass
            for k in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission",
                      "visible_volume_scatter", "visible_shadow"):
                if hasattr(o, k) and k != "visible_camera":
                    setattr(o, k, True)
    for o in list(sc.objects):
        if o.name.startswith("_window"):
            bpy.data.objects.remove(o, do_unlink=True)
    col = bpy.data.collections.get("_studio_blockers")
    if col:
        bpy.data.collections.remove(col)


def render(mode):
    sys.path.insert(0, KG)
    os.makedirs(OUT, exist_ok=True)
    ns = load_studio()
    shots = {"midcheck": [("midcheck", (1536, 1024), AZ, EL, False)],
             "test": [("test", (768, 512), AZ, EL, False)],
             "testclosed": [("testclosed", (768, 512), AZ, EL, True)],
             "final": [("main", (1536, 1024), AZ, EL, False), ("main_sq", (1024, 1024), AZ, EL, False),
                       ("closed", (1536, 1024), AZ, EL, True)]}[mode]
    rep = {"slug": SLUG, "readme_W_H_mm": list(README_WH), "renders": {}}
    for shot, res, az, el, closed in shots:
        root, objs = ns["load"](SLUG)
        if closed:
            close_flap(root)
        # lean back 5 deg about the bottom-rear edge (y = 0, z = 0), then rest on the desk again
        root.matrix_world = Matrix.Rotation(math.radians(-LEAN), 4, "X") @ root.matrix_world
        bpy.context.view_layer.update()
        zmin = min((o.matrix_world @ Vector(v)).z for o in objs for v in o.bound_box)
        root.location.z -= zmin
        bpy.context.view_layer.update()
        cut = [o for o in objs if o.get("material") and not o.get("component")]
        ns["setup_render"]()
        sc = bpy.context.scene
        sc.cycles.samples = SAMPLES
        ns["RES"] = res
        sc.render.resolution_x, sc.render.resolution_y = res
        notes = ns["rematerial"]([o for o in objs if o.type == "MESH"])
        lo, hi = ns["bbox"](objs)
        ns["build_room"](lo, hi, True)
        physical_lights()
        center = (lo + hi) / 2
        cam, wf, hf, dist = ns["camera"](center, ns["verts"](objs), lo, hi, az=az, el=el)
        cam.data.dof.aperture_fstop = max(cam.data.dof.aperture_fstop, 11.0)   # open flap stands ~50 mm proud
        x0, y0, x1, y1 = project(cam, obj_pts(cut), res)
        wh = (x1 - x0) / (y1 - y0)
        rep["renders"][shot] = {"res": list(res), "az_el": [az, el], "flap": "closed" if closed else "open",
                                "cut_parts_px_W_H": [round(x1 - x0, 1), round(y1 - y0, 1)],
                                "cut_parts_img_W_over_H": round(wh, 3),
                                "ratio_vs_readme_W_over_H": round(wh / (README_WH[0] / README_WH[1]), 3),
                                "cam_mm": round(dist / MM), "fstop": round(cam.data.dof.aperture_fstop, 1)}
        rep["materials"] = notes
        if shot == "main":
            rep["model_bbox_mm_xyz_leaned"] = world_dims(cut)
        if shot == "closed":
            path = os.path.join(OUT_MODEL, f"{SLUG}_closed.png")
        elif shot.startswith("test"):
            path = os.path.join(SCRATCH, f"{shot}.png")
        else:
            path = os.path.join(OUT, f"{shot}.png")
        if shot == "midcheck":
            assert not os.path.exists(path), "midcheck.png exists: never overwrite it"
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {shot}", json.dumps(rep["renders"][shot]), flush=True)
        if shot == "main":
            shutil.copyfile(path, os.path.join(OUT_MODEL, f"{SLUG}_preview.png"))
    if mode == "final":
        m = rep["renders"]["main"]["ratio_vs_readme_W_over_H"]
        rep["silhouette_WH_over_readme_WH"] = m
        rep["band_0_8_to_1_0_ok"] = 0.8 <= m <= 1.0
        rep["note"] = ("Silhouette = laser-cut parts only (brass rod and hanger excluded), flap open on its stop "
                       "(it stands ~50 mm proud of the face, as a door). Model leaned 5 deg back against the wall "
                       "in the render only. Nothing hidden: every part is in the kit.")
        with open(os.path.join(OUT, "measure.json"), "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep), flush=True)


if CMD == "grade":
    grade()
else:
    render(MODE)
# render mode never saves the .blend and never exports
