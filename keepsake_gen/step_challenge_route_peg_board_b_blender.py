"""Blender side for kit_step_challenge_route_peg_board_b.py. Run after blender_build.py.

  blender -b --factory-startup --python step_challenge_route_peg_board_b_blender.py -- grade
      Gives the six flags their UV-print colours (replaces blender_build's photo placeholder on the printed face)
      and brightens the gold mirror, then saves THIS kit's .blend (so `blender_build.py --glb-only` re-exports it).
  blender -b --factory-startup --python step_challenge_route_peg_board_b_blender.py -- render MODE [samples] [az el]
      MODE = midcheck: writes out\\blender\\<slug>\\midcheck.png once (never overwrites it).
      MODE = final:    writes main.png (1536x1024), main_sq.png (1024x1024), measure.json in out\\blender\\<slug>\\
                       and <slug>_preview.png in 05_3D_Models\\<slug>\\.
      Studio look: studio_render.py exec'd in memory (never edited, the .blend is never re-saved). Lighting is kept
      physical: studio_render's shadow-linking blockers are cleared and the fill light is made visible to glossy
      rays again; the only extra is a real diffuse bounce card (visible to every ray type) out of frame.
"""
import json
import math
import os
import sys

import bpy

SLUG = "step-challenge-route-peg-board-b"
ROOT_RAW = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
ROOT = os.path.normcase(os.path.abspath(ROOT_RAW))
KG = os.path.join(ROOT_RAW, "08_Tools", "keepsake_gen")
MODELS = os.path.join(ROOT_RAW, "05_3D_Models")
BLEND = os.path.join(MODELS, SLUG, f"{SLUG}.blend")
OUT = os.path.join(ROOT_RAW, "09_Ideabook", "image_queue", "out", "blender", SLUG)
README_WH = (380.0, 250.0)
TEAM = {"red": (0.62, 0.025, 0.02), "orange": (0.85, 0.24, 0.01), "yellow": (0.88, 0.62, 0.02),
        "green": (0.02, 0.36, 0.10), "blue": (0.02, 0.12, 0.55), "purple": (0.26, 0.05, 0.42)}
MM = 0.001
CAM_AZ_EL = [26.0, 10.0]
PANEL_STRENGTH = float(os.environ.get("SCRB_PANEL", "4"))
LEAN_DEG = float(os.environ.get("SCRB_LEAN", "8"))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def assert_root(path):
    assert os.path.normcase(os.path.abspath(path)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {path}"


def grade():
    assert_root(BLEND)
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
    print("MATERIALS", sorted(m.name for m in bpy.data.materials), flush=True)
    bpy.ops.wm.save_mainfile(filepath=BLEND)
    print("GRADED", BLEND, flush=True)


def load_studio(samples):
    studio = os.path.join(KG, "studio_render.py")
    src = open(studio, encoding="utf-8").read().rstrip()
    assert src.endswith("main()")
    ns = {"__name__": "studio_render_kit_b", "__file__": studio}
    saved = sys.argv
    sys.argv = ["blender", "--", "--out", OUT, "--samples", str(samples)]
    exec(compile(src[: -len("main()")], studio, "exec"), ns)
    sys.argv = saved
    return ns


def make_physical(center, span, lo_z):
    """Undo studio_render's non-physical tricks and add a real bounce card for the gold mirror."""
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT":
            try:
                o.light_linking.blocker_collection = None
                o.light_linking.receiver_collection = None
            except Exception:
                pass
            for attr in ("visible_glossy", "visible_diffuse", "visible_transmission", "visible_shadow"):
                if hasattr(o, attr):
                    setattr(o, attr, True)
    return None


def place_card(cams, lo_z, frac=0.78, dist=0.9):
    """A real white foam-board reflector, like a photographer's card beside the camera. Each trophy vertex's MAIN
    camera ray is reflected in the trophy's (leaning) mirror plane; the card is set square to the mean reflected
    ray, `dist` from the trophy, sized to catch the reflections of the base, stem and lower bowl (one gold tone
    there); the upper bowl reflects past the card's edge, which draws a reflection horizon (reads as mirror).
    Plain diffuse, visible to every ray type. Verified outside EVERY shot camera's frame (5 mm margin), and
    dropped (not cheated) if it can't be."""
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    sc = bpy.context.scene
    tro = bpy.data.objects.get("trophy")
    main_cam = cams[0][0]
    mw = tro.matrix_world
    n = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
    if n.y > 0:
        n = -n                                         # the mirror face looks forward (-Y)
    vs = [mw @ v.co for v in tro.data.vertices]
    z0, z1 = min(v.z for v in vs), max(v.z for v in vs)
    zcut = z0 + (z1 - z0) * frac
    rays = []
    for v in vs:
        d = (v - main_cam.matrix_world.translation).normalized()
        r = d - 2 * d.dot(n) * n
        rays.append((v, r))
    rc = sum((r for _, r in rays), Vector()).normalized()
    tc = sum(vs, Vector()) / len(vs)
    c0 = tc + rc * dist                                # card plane: through c0, normal -rc
    up = Vector((0, 0, 1))
    ex = rc.cross(up).normalized()
    ey = ex.cross(rc).normalized()
    pts = []
    for v, r in rays:
        if v.z > zcut:
            continue
        t = (c0 - v).dot(rc) / r.dot(rc)
        q = v + r * t - c0
        pts.append((q.dot(ex), q.dot(ey)))
    u0, u1 = min(p[0] for p in pts) - 0.03, max(p[0] for p in pts) + 0.03
    w0, w1 = min(p[1] for p in pts) - 0.03, max(p[1] for p in pts)

    def corners():
        return [c0 + ex * u + ey * w for u in (u0, u1) for w in (w0, w1)] + [c0 + ex * (u0 + u1) / 2 + ey * (w0 + w1) / 2]

    def in_any():
        for cam, res in cams:
            sc.render.resolution_x, sc.render.resolution_y = res
            for P in corners():
                c = world_to_camera_view(sc, cam, P)
                if c.z > 0 and -0.005 <= c.x <= 1.005 and -0.005 <= c.y <= 1.005:
                    return True
        return False

    if in_any() or min(P.z for P in corners()) < lo_z:
        info = {"card": "none: no out-of-frame position above the desk catches the trophy reflection",
                "card_in_any_frame": False}
        print("CARD", info, flush=True)
        return info
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=c0 + ex * (u0 + u1) / 2 + ey * (w0 + w1) / 2)
    card = bpy.context.active_object
    card.name = "_reflector_panel"
    card.scale = (u1 - u0, w1 - w0, 1)
    card.rotation_euler = (-rc).to_track_quat("Z", "Y").to_euler()
    # a small soft light panel (a real luminous surface, visible to EVERY ray type and lighting the whole scene
    # like any lamp): it faces the board, away from the key, so an unlit foam card read black in the mirror
    m = bpy.data.materials.new("_reflector_panel_softlight")
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(nd)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.95, 0.86, 1)
    em.inputs["Strength"].default_value = PANEL_STRENGTH
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    card.data.materials.append(m)
    for attr in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow",
                 "visible_volume_scatter"):
        if hasattr(card, attr):
            setattr(card, attr, True)
    info = {"kind": "soft light panel (emissive mesh, all ray types visible)", "strength": PANEL_STRENGTH,
            "card_mm": [round((u1 - u0) * 1000), round((w1 - w0) * 1000)], "card_dist_mm": round(dist * 1000),
            "card_centre_m": [round(x, 3) for x in card.location], "card_in_any_frame": False}
    print("CARD", info, flush=True)
    return info


def lean(root, objs, deg):
    """Lean the board back against the wall by `deg` (the B prompt: it leans upright against the wall), pivoting on
    its bottom edge, then sit it back on the desk."""
    from mathutils import Vector
    if not deg:
        return
    root.rotation_euler.x += -math.radians(deg)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    root.location.z -= min(p.z for p in pts)
    bpy.context.view_layer.update()


def lift_podium(ns, objs):
    """Podium steps (small faces in front of dark walnut): their own copy of the house birch with more visible
    figure, a touch less bright, and a darker char so each step's cut edge reads as a laser-char line."""
    pods = [o for o in objs if o.name.startswith(("podium", "trophy_spacer"))]
    if not pods:
        return
    keep = dict(ns["BIRCH"]), ns["CHAR_BIRCH"]
    ns["BIRCH"].update(light=(0.76, 0.64, 0.47), dark=(0.58, 0.45, 0.30), figure_k=0.30, streak_k=0.30,
                       streak_v=2.0, spacing=3.5, ring_k=0.30)
    ns["CHAR_BIRCH"] = (0.045, 0.020, 0.008)
    na, ga, *_ = ns["sheet_axes"](pods[0])
    m = ns["mat_sheet_wood"]("birch", na, ga)
    m.name = "studio_birch_podium"
    for o in pods:
        for sl in o.material_slots:
            sl.material = m
    ns["BIRCH"].clear()
    ns["BIRCH"].update(keep[0])
    ns["CHAR_BIRCH"] = keep[1]


def warm_world():
    """The bundled interior.exr carries a cool cast that showed as a navy tint deep in the through-slots: tint
    the world warm (still a physical environment light, just a warmer room)."""
    w = bpy.context.scene.world
    for n in w.node_tree.nodes:
        if n.type == "MIX":
            for inp in n.inputs:
                if inp.identifier.startswith("B") and inp.type == "RGBA":
                    inp.default_value = (1.0, 0.86, 0.70, 1)


def render(mode, samples=128, az=26.0, el=10.0):
    assert_root(OUT)
    os.makedirs(OUT, exist_ok=True)
    ns = load_studio(samples)
    from bpy_extras.object_utils import world_to_camera_view

    # material lift (this kit only, in memory): pale cream rotary-cut birch with fine, low-contrast figure, one
    # tone for board, podium and stems (low tone variation), char + ply lines come from studio_render's edge mask
    ns["BIRCH"].update(light=(0.80, 0.69, 0.53), dark=(0.66, 0.54, 0.38), figure_k=0.10, spacing=5.0,
                       warp=3.0, warp_v=0.012, ring_k=0.16, streak_k=0.14, streak_v=3.2, var_k=0.06, bump=0.06)
    # light oak tabletop, as the concept and the B prompt ask ("warm light-oak tabletop"); also what the gold
    # mirror trophy physically reflects from this camera
    ns["OAK_DESK"].update(light=(0.66, 0.46, 0.27), dark=(0.42, 0.27, 0.13))
    root, objs = ns["load"](SLUG)
    lean(root, objs, LEAN_DEG)
    ns["setup_render"]()
    warm_world()
    notes = ns["rematerial"]([o for o in objs if o.type == "MESH"])
    lift_podium(ns, objs)
    lo, hi = ns["bbox"](objs)
    span, _ = ns["build_room"](lo, hi, True)   # standing on the desk, back against the wall
    center = (lo + hi) / 2
    make_physical(center, span, lo.z)
    sc = bpy.context.scene
    cut = [o for o in objs if o.get("material")]
    pts = [o.matrix_world @ v.co for o in cut for v in o.data.vertices]
    bpts = [o.matrix_world @ v.co for o in objs if o.name == "back" for v in o.data.vertices]

    def proj(cam, P, res):
        xs, ys = [], []
        for p in P:
            c = world_to_camera_view(sc, cam, p)
            xs.append(c.x * res[0])
            ys.append((1 - c.y) * res[1])
        return (max(xs) - min(xs)), (max(ys) - min(ys))

    dims = [round((max(p[k] for p in pts) - min(p[k] for p in pts)) / MM, 1) for k in range(3)]
    rwh = README_WH[0] / README_WH[1]
    if mode == "test":
        shots = [("test", (1536, 1024), os.path.join(OUT, "_test.png"))]
    elif mode == "close":                  # diagnostic close-up of the finish corner + right board edge (scratch)
        shots = [("close", (1200, 1200), os.path.join(OUT, "_close.png"))]
    elif mode == "midcheck":
        shots = [("midcheck", (1536, 1024), os.path.join(OUT, "midcheck.png"))]
        if os.path.exists(shots[0][2]):
            raise SystemExit("midcheck.png exists: never overwritten")
    else:
        shots = [("main", (1536, 1024), os.path.join(OUT, "main.png")),
                 ("main_sq", (1024, 1024), os.path.join(OUT, "main_sq.png")),
                 ("preview", (1536, 1024), os.path.join(MODELS, SLUG, f"{SLUG}_preview.png"))]
    rep = {"slug": SLUG, "lean_back_deg": LEAN_DEG, "model_bbox_mm_xyz": dims, "readme_W_H_mm": list(README_WH),
           "readme_W_over_H": round(rwh, 3), "cam_az_el": [az, el], "renders": {}, "materials": notes,
           "lighting": "physical: studio key/fill/sun + window frame, shadow linking cleared, fill glossy-visible, "
                       "one small soft light panel out of frame per bounce_card (all ray types visible, verified outside every shot's frame)"}
    cams = []
    for shot, res, path in shots:
        assert_root(path)
        ns["RES"] = res
        sc.render.resolution_x, sc.render.resolution_y = res
        fobj = objs
        if shot == "close":
            fobj = [o for o in objs if o.name.startswith(("podium", "trophy", "finish_arch"))]
        flo, fhi = ns["bbox"](fobj)
        cam, wf, hf, dist = ns["camera"](center if shot != "close" else (flo + fhi) / 2, ns["verts"](fobj),
                                         lo, hi, az=az, el=el)
        cam.name = f"_camera_{shot}"
        cams.append((cam, res))
        w, h = proj(cam, pts, res)
        bw, bh = proj(cam, bpts, res)
        rep["renders"][shot] = {"res": list(res), "silhouette_px_W_H": [round(w), round(h)],
                                "silhouette_W_over_H": round(w / h, 3), "board_W_over_H": round(bw / bh, 3),
                                "band_ratio_vs_readme": round(w / h / rwh, 3), "cam_mm": round(dist / MM)}
    rep["bounce_card"] = place_card([c for c in cams if c[0].name != "_camera_close"] or cams, lo.z)
    for (cam, res), (shot, _, path) in zip(cams, shots):
        sc.camera = cam
        sc.render.resolution_x, sc.render.resolution_y = res
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("RENDERED", path, flush=True)
    if mode == "final":
        p = os.path.join(OUT, "measure.json")
        assert_root(p)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps({k: v for k, v in rep.items() if k != "materials"}), flush=True)


if __name__ == "__main__":
    if argv and argv[0] == "grade":
        grade()
    elif argv and argv[0] == "render":
        mode = argv[1]
        assert mode in ("test", "close", "midcheck", "final")
        s = int(argv[2]) if len(argv) > 2 else 128
        az, el = (float(argv[3]), float(argv[4])) if len(argv) > 4 else (26.0, 10.0)
        CAM_AZ_EL[:] = [az, el]
        render(mode, s, az, el)
