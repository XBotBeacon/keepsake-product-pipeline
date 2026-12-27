"""Blender side for kit_step_challenge_route_peg_board.py. Run after blender_build.py.

  blender -b --factory-startup --python step_challenge_route_peg_board_blender.py -- grade
      Gives the six flags their UV-print colours (replaces blender_build's photo placeholder on the printed face)
      and brightens the gold mirror, then saves this kit's .blend (so `blender_build.py --glb-only` re-exports it).
  blender -b --factory-startup --python step_challenge_route_peg_board_blender.py -- render OUT_DIR [samples] [az el]
      Studio look (studio_render.py exec'd in memory, never saved): writes <slug>_preview.png in 05_3D_Models and
      main.png (1536x1024), main_sq.png (1024x1024), measure.json in OUT_DIR. Board hung on the wall above a console.
"""
import json
import math
import os
import sys

import bpy

SLUG = "step-challenge-route-peg-board"
KG = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.abspath(os.path.join(KG, "..", "..", "05_3D_Models"))
BLEND = os.path.join(MODELS, SLUG, f"{SLUG}.blend")
TEAM = {"red": (0.62, 0.025, 0.02), "orange": (0.85, 0.24, 0.01), "yellow": (0.88, 0.62, 0.02),
        "green": (0.02, 0.36, 0.10), "blue": (0.02, 0.12, 0.55), "purple": (0.26, 0.05, 0.42)}
MM = 0.001
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def grade():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    mats = {}
    for team, col in TEAM.items():
        m = bpy.data.materials.new(f"acrylic_print_{team}")
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = 0.22
        m.diffuse_color = (*col, 1)
        mats[team] = m
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.name.startswith("flag_"):
            continue
        team = o.name.split("_")[2].split(".")[0]
        for s in o.material_slots:
            if s.material and s.material.name.startswith("photo"):
                s.material = mats[team]
    for m in bpy.data.materials:
        if m.name.startswith("gold_mirror") and m.use_nodes:
            b = m.node_tree.nodes.get("Principled BSDF")
            b.inputs["Base Color"].default_value = (1.0, 0.72, 0.22, 1)
            b.inputs["Metallic"].default_value = 1.0
            b.inputs["Roughness"].default_value = 0.12
            m.diffuse_color = (1.0, 0.72, 0.22, 1)
    bpy.ops.wm.save_mainfile(filepath=BLEND)
    print("GRADED", BLEND, flush=True)


def render(out, samples=128, az=-22.0, el=12.0):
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
    lo_room.z -= 0.16                     # console top 160 mm below the board
    ns["build_room"](lo_room, hi, True)   # wall touching the board back
    center = (lo + hi) / 2
    # warm cards out of shot for the gold mirror to pick up (render only; same idea as the golden-spike grade)
    for nm, size, loc in (("_refl_front", (0.9, 0.9), (center.x + 0.33, center.y - 0.85, center.z - 0.18)),
                          ("_refl_top", (0.8, 0.5), (center.x, center.y - 0.35, center.z + 0.7))):
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc)
        card = bpy.context.active_object
        card.name = nm
        card.scale = (size[0], size[1], 1)
        card.rotation_euler = (center - card.location).to_track_quat("Z", "Y").to_euler()
        m = bpy.data.materials.new(nm)
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            if n.type != "OUTPUT_MATERIAL":
                nt.nodes.remove(n)
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (1.0, 0.66, 0.22, 1)
        em.inputs["Strength"].default_value = 2.5
        nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
        card.data.materials.append(m)
        card.visible_camera = False
        card.visible_shadow = False
        card.visible_diffuse = False
    sc = bpy.context.scene
    cut = [o for o in objs if o.get("material")]
    pts = [o.matrix_world @ v.co for o in cut for v in o.data.vertices]
    board = [o for o in objs if o.name in ("face", "back")]
    bpts = [o.matrix_world @ v.co for o in board for v in o.data.vertices]

    def proj(cam, P, res):
        xs, ys = [], []
        for p in P:
            c = world_to_camera_view(sc, cam, p)
            xs.append(c.x * res[0])
            ys.append((1 - c.y) * res[1])
        return (max(xs) - min(xs)) / (max(ys) - min(ys))

    dims = [round((max(p[k] for p in pts) - min(p[k] for p in pts)) / MM, 1) for k in range(3)]
    rep = {"slug": SLUG, "model_bbox_mm_xyz": dims, "readme_W_H_mm": [440.0, 290.0],
           "readme_W_over_H": round(440 / 290, 3), "cam_az_el": [az, el], "renders": {}, "materials": notes}
    a = math.radians(abs(az))
    rep["expected_turned_W_over_H"] = round((440 * math.cos(a) + dims[1] * math.sin(a)) / 290, 3)
    cams = []
    shots = [("main", (1536, 1024), os.path.join(out, "main.png")),
             ("main_sq", (1024, 1024), os.path.join(out, "main_sq.png")),
             ("preview", (1536, 1024), os.path.join(MODELS, SLUG, f"{SLUG}_preview.png"))]
    for shot, res, path in shots:
        ns["RES"] = res
        sc.render.resolution_x, sc.render.resolution_y = res
        for c in cams:
            bpy.data.objects.remove(c, do_unlink=True)
        cam, wf, hf, dist = ns["camera"](center, ns["verts"](objs), lo, hi, az=az, el=el)
        cams = [cam]
        r = proj(cam, pts, res)
        rep["renders"][shot] = {"res": list(res), "silhouette_W_over_H": round(r, 3),
                                "board_W_over_H": round(proj(cam, bpts, res), 3),
                                "band_ratio_vs_readme": round(r / (440 / 290), 3), "cam_mm": round(dist / MM)}
        if shot == "preview" and os.path.exists(os.path.join(out, "main.png")) and "--skip" in argv:
            continue
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("RENDERED", path, flush=True)
    # head-on W/H of the same geometry (az 0, el 0), measured only
    ns["RES"] = (1536, 1024)
    for c in cams:
        bpy.data.objects.remove(c, do_unlink=True)
    cam, *_ = ns["camera"](center, ns["verts"](objs), lo, hi, az=0.0, el=0.0)
    rep["head_on_W_over_H"] = round(proj(cam, pts, (1536, 1024)), 3)
    with open(os.path.join(out, "measure.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps({k: v for k, v in rep.items() if k != "materials"}), flush=True)


if __name__ == "__main__":
    if argv and argv[0] == "grade":
        grade()
    elif argv and argv[0] == "render":
        out = argv[1]
        assert "05_3D_Models" not in out and "06_Production_Files" not in out
        os.makedirs(out, exist_ok=True)
        s = int(argv[2]) if len(argv) > 2 else 128
        az, el = (float(argv[3]), float(argv[4])) if len(argv) > 4 else (-22.0, 12.0)
        render(out, s, az, el)
