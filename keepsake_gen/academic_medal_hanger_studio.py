"""House-studio renders for academic-medal-hanger (Blender-only; never saves the .blend or exports anything).

blender -b --factory-startup --python academic_medal_hanger_studio.py -- --mode midcheck|final [--samples N]

studio_render.py's look is exec'd in memory (same approach as the 2026-12-24 render_targets.py, copied, not
imported). The piece hangs flush on the warm wall above the oak desk; the medals are display props (customer's own).
  midcheck -> 09_Ideabook/image_queue/out/blender/<slug>/midcheck.png
  final    -> main.png (1536x1024), main_sq.png (1024x1024), front.png, measure.json in the same folder, and
              05_3D_Models/<slug>/<slug>_preview.png
"""
import json
import math
import os
import shutil
import sys

import bpy

ROOT_RAW = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
ROOT = os.path.normcase(os.path.abspath(ROOT_RAW))
KG = os.path.join(ROOT_RAW, "08_Tools", "keepsake_gen")
STUDIO = os.path.join(KG, "studio_render.py")
SLUG = "academic-medal-hanger"
OUT = os.path.join(ROOT_RAW, "09_Ideabook", "image_queue", "out", "blender", SLUG)
PREVIEW = os.path.join(ROOT_RAW, "05_3D_Models", SLUG, f"{SLUG}_preview.png")
for _d in (OUT, os.path.dirname(PREVIEW)):
    assert os.path.normcase(os.path.abspath(_d)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, SAMPLES = "midcheck", 96
AZ, EL = float(os.environ.get("AMH_AZ", "-22")), float(os.environ.get("AMH_EL", "12"))
i = 0
while i < len(argv):
    if argv[i] == "--mode":
        MODE = argv[i + 1]; i += 2; continue
    if argv[i] == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    i += 1

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_amh", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
MM = 0.001
README_WH = (230.0, 110.0)


def project(cam, pts, res):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    xs, ys = [], []
    for p in pts:
        c = world_to_camera_view(sc, cam, p)
        xs.append(c.x * res[0]); ys.append((1 - c.y) * res[1])
    return min(xs), min(ys), max(xs), max(ys)


def obj_pts(objs):
    out = []
    for o in objs:
        mw = o.matrix_world
        out += [mw @ v.co for v in o.data.vertices]
    return out


def world_dims(objs):
    p = obj_pts(objs)
    return [round((max(v[k] for v in p) - min(v[k] for v in p)) / MM, 1) for k in range(3)]


def main():
    os.makedirs(OUT, exist_ok=True)
    root, objs = ns["load"](SLUG)
    cut = [o for o in objs if o.get("material") and not o.get("component")]
    ns["setup_render"]()
    # concept walnut: a warmer, lighter reddish mid-brown with finer grain (render-time tweak of the house walnut
    # parameters in this script's own namespace only; studio_render.py itself is untouched)
    ns["WALNUT"].update(light=(0.27, 0.125, 0.058), dark=(0.080, 0.035, 0.017), spacing=4.5, figure_k=0.45,
                        streak_k=0.22, var_k=0.30)
    # crisp laser edge: a 0.2 mm bevel catches a hairline highlight on the cut edges (render only)
    for o in cut:
        if o.name.split(".")[0] in ("header", "bar", "hook"):
            b = o.modifiers.new("laser_edge", "BEVEL")
            b.width = 0.0002
            b.segments = 1
            b.limit_method = "ANGLE"
            b.angle_limit = math.radians(60)
            b.harden_normals = False
    notes = ns["rematerial"]([o for o in objs if o.type == "MESH"])
    lo, hi = ns["bbox"](objs)
    lo_room = lo.copy()
    lo_room.z -= 0.040                     # desk 45 mm below the lowest medal: everything hangs free
    ns["build_room"](lo_room, hi, True)    # wall right behind the bar's back (flush mount)
    center = (lo + hi) / 2
    rep = {"slug": SLUG, "materials": notes, "model_bbox_mm_xyz": world_dims(cut),
           "model_bbox_with_props_mm_xyz": world_dims(objs), "readme_W_H_mm": list(README_WH),
           "display_props": "medals + ribbons are the customer's own (not included); shown as props", "renders": {}}
    shots = [("midcheck", (1536, 1024), AZ, EL)] if MODE == "midcheck" else \
        [("main", (1536, 1024), AZ, EL), ("main_sq", (1024, 1024), AZ, EL), ("front", (1536, 1024), -2.0, 6.0)]
    cams = []
    sc = bpy.context.scene
    for shot, res, az, el in shots:
        ns["RES"] = res
        sc.render.resolution_x, sc.render.resolution_y = res
        for c in cams:
            bpy.data.objects.remove(c, do_unlink=True)
        cams = []
        cam, wf, hf, dist = ns["camera"](center, ns["verts"](objs), lo, hi, az=az, el=el)
        cams.append(cam)
        x0, y0, x1, y1 = project(cam, obj_pts(cut), res)
        wh = (x1 - x0) / (y1 - y0)
        rep["renders"][shot] = {"res": list(res), "az_el": [az, el], "cut_parts_px_W_H": [round(x1 - x0, 1), round(y1 - y0, 1)],
                                "cut_parts_img_W_over_H": round(wh, 3),
                                "ratio_vs_readme_W_over_H": round(wh / (README_WH[0] / README_WH[1]), 3),
                                "cam_mm": round(dist / MM), "fstop": round(cam.data.dof.aperture_fstop, 1)}
        sc.render.filepath = os.path.join(OUT, f"{shot}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {shot}", json.dumps(rep["renders"][shot]), flush=True)
        if shot == "main":
            shutil.copyfile(os.path.join(OUT, "main.png"), PREVIEW)
    if MODE != "midcheck":
        with open(os.path.join(OUT, "measure.json"), "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep), flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
