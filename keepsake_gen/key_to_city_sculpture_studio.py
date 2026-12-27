"""Studio renders for kit_key_to_city_sculpture.py (render only: never saves a .blend or GLB).

blender -b --factory-startup --python key_to_city_sculpture_studio.py -- --mode midcheck|main|front|preview|test
        [--samples N] [--azel AZ,EL]

Same approach as the scratchpad render_targets.py: studio_render.py's look is exec'd in memory, the model is loaded
from its .blend and never re-saved.

Lighting is physical: the studio's shadow-linking (light linking) is cleared, every light is visible to every ray
type, the window-frame occluder is removed, the world is a plain warm-neutral colour. Key = a big warm window-sized
area light from the left; a soft overhead area adds the ceiling bounce; a white matte bounce card lies on the desk in
front (a real diffuse surface, what the mirror-gold faces reflect). Every area-light corner and every card corner is
asserted outside every camera frame.

Materials (render honesty, BUILDABILITY gate 2): the kit's house-prefixed materials are graded by studio_render's
rematerial; then, by each object's stock key:
  * acrylic_smoke_3  -> grey-tinted transparent acrylic ("clear_acrylic_smoke");
  * acrylic_amber_3  -> amber transparent acrylic ("clear_acrylic_amber");
  * acrylic_gold_3   -> the faces are a real gold mirror (metal 1, roughness 0.02, under a clear acrylic coat); the cut
    EDGE faces are the real edge of mirror acrylic: glossy near-clear acrylic with a thin dark line (the 0.3 mm
    mirror coating + paint backing) along the coated side (never cream or gold). Every gold part has its coating at
    local z = 0 (key_back is cut mirrored so its acrylic side faces out).
The brass split ring (a hardware line) is drawn here as a torus at the kit's ring pose (blender_build has no torus).
Writes into 09_Ideabook/image_queue/out/blender/<slug>/ (midcheck.png is never overwritten).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

SLUG = "key-to-city-sculpture"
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
CONCEPT = "no concept image (REBUILD_PLAN section 11 brief); anchors: " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_truck-championship-sculpture.png") + " ; " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_fishing-trophy-bass.png")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, SAMPLES, AZEL = "main", 160, None
DEBUG_CARD = os.environ.get("KCS_DEBUG_CARD") == "1"
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--mode":
        MODE = argv[i + 1]; i += 2; continue
    if a == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    if a == "--azel":
        AZEL = tuple(float(v) for v in argv[i + 1].split(",")); i += 2; continue
    i += 1
if AZEL is None:
    AZEL = (-3.0, 6.0) if MODE == "front" else (-22.0, 13.0)


src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_kcs", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
# grade: pale honey maple with visible grain, mid-dark chocolate walnut, dark recessed engraving
ns["BIRCH"].update(light=(0.80, 0.64, 0.44), dark=(0.64, 0.48, 0.30), figure_k=0.18)
ns["WALNUT"].update(light=(0.150, 0.080, 0.046), dark=(0.040, 0.020, 0.012))
ns["ENGRAVE_ON_BIRCH"] = (0.030, 0.014, 0.006)
ns["CHAR_BIRCH"] = (0.36, 0.23, 0.12)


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
    return m


def stock_grade(objs):
    smoke = principled("clear_acrylic_smoke", (0.36, 0.36, 0.37), rough=0.03, trans=0.80)
    amber = principled("clear_acrylic_amber", (0.98, 0.50, 0.08), rough=0.04, trans=0.85)
    face = principled("gold_mirror_face", (1.0, 0.76, 0.34), rough=0.02, metal=1.0, coat=1.0)
    edges = {}

    def edge_mat(na):
        """Near-clear glossy acrylic edge; dark backing line where the object-space thickness coordinate < 0.3/3."""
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

    n = {"smoke": 0, "amber": 0, "gold_edges": 0}
    for o in objs:
        m = str(o.get("material", ""))
        if m == "acrylic_smoke_3":
            for s in o.material_slots:
                if s.material and not s.material.name.startswith("studio_engrave"):
                    s.material = smoke
            n["smoke"] += 1
        elif m == "acrylic_amber_3":
            for s in o.material_slots:
                s.material = amber
            n["amber"] += 1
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
    return n


def add_ring():
    """Brass split ring 22 mm (1.6 mm wire), ring plane Y-Z (it threads the key's loop hole and the ribbon)."""
    # written by `python kit_key_to_city_sculpture.py` (Blender's Python has no shapely)
    cx, cy, cz = json.load(open(os.path.join(PREV_DIR, f"{SLUG}.ring.json"), encoding="utf-8"))["ring"]
    root = bpy.data.objects[SLUG]
    R, r = (11.0 - 0.8) * MM, 0.8 * MM
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=96, minor_segments=16)
    o = bpy.context.active_object
    o.name = "brass_split_ring"
    o.rotation_euler = (0.0, math.radians(90.0), 0.0)
    o.location = root.matrix_world @ Vector((cx * MM, cy * MM, cz * MM))
    o.data.materials.append(principled("brass_ring", (0.80, 0.60, 0.25), rough=0.22, metal=1.0))
    o["component"] = True
    return o


def make_physical():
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
    w = bpy.data.worlds.new("kcs_world")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.86, 0.80, 0.71, 1)
    bg.inputs["Strength"].default_value = 0.32
    bpy.context.scene.world = w
    bpy.context.scene.cycles.max_bounces = 16


def key_light(lo, hi):
    ctr = (lo + hi) / 2
    span = (hi - lo).length
    for o in list(bpy.context.scene.objects):
        if o.name == "_key_window":
            o.data.energy *= 0.55
    L = bpy.data.lights.new("_key_left_window", "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = span * 0.9, span * 1.2
    L.color = (1.0, 0.88, 0.72)
    loc = ctr + Vector((-1.0, -0.35, 0.55)).normalized() * span * 2.2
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


def bounce_card(cam, ctr, lo, f=0.80):
    """A white matte card standing low on the desk in front of the product, OUTSIDE the frame, where the vertical
    mirror-gold faces of the key reflect (they otherwise mirror the oak desk and read mustard). It is a real diffuse
    object lit by the room's lights (no emission); its corners are asserted outside every camera frame."""
    import bmesh
    v = (ctr - cam.location).normalized()
    d = Vector((v.x, -v.y, v.z)).normalized()          # camera ray mirrored off a -Y facing key face
    k = (ctr.z - lo.z) / max(1e-6, -d.z)
    hit = ctr + d * k * f
    w, h = 0.46, 0.22
    bm = bmesh.new()
    vs = [bm.verts.new((x, 0.0, z)) for x, z in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))]
    bm.faces.new(vs)
    me = bpy.data.meshes.new("_bounce_card")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("_bounce_card", me)
    bpy.context.scene.collection.objects.link(o)
    o.location = Vector((hit.x, hit.y, lo.z + 0.001))
    face = (ctr - o.location)
    face.z = 0.0
    o.rotation_euler = (-face.normalized()).to_track_quat("Y", "Z").to_euler()
    o.data.materials.append(principled("_card_white_matte", (0.92, 0.91, 0.88), rough=0.9))
    return o


def main():
    root, objs = ns["load"](SLUG)
    ns["setup_render"]()
    notes = ns["rematerial"](objs)
    graded = stock_grade(objs)
    ring = add_ring()
    for o in objs:
        if not o.get("component"):
            bv = o.modifiers.new("edge_soft", "BEVEL")
            bv.width = 0.35 * MM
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
    frame_pts = ns["verts"](parts + [ring])
    os.makedirs(OUT, exist_ok=True)
    README_WH = (round((hi.x - lo.x) / MM, 1), round((hi.z - lo.z) / MM, 1))
    rep = {"slug": SLUG, "model_bbox_mm_xyz": [round((hi[k] - lo[k]) / MM, 1) for k in range(3)],
           "readme_W_H_mm": list(README_WH),
           "display_props": "none (the brass split ring is a hardware line in the BOM, drawn as a torus)",
           "lighting": "physical: no light linking, all lights visible to all rays, no hidden occluder, no emission; one "
                       "white matte bounce card on the desk in front (what the mirror-gold faces reflect); uniform warm "
                       "world; every area-light and card corner checked outside every camera frame",
           "stock_grade": graded, "renders": {}}
    if MODE == "front":
        shots = (("front", (1536, 1024)),)
    elif MODE.startswith("midcheck"):
        shots = ((MODE, (1536, 1024)),)
        assert not os.path.exists(os.path.join(OUT, MODE + ".png")), f"{MODE}.png exists: never overwrite it"
    elif MODE == "preview":
        shots = (("preview", (1600, 1200)),)
    elif MODE == "test":
        shots = (("test", (1536, 1024)),)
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
        # rule 25 (finish): height-bound framing, ~80 % height fill with clear headroom over the top sun ray
        tw = 0.90 if res[0] > res[1] else 0.84     # square: width-bound, <= 85 % width (about 70 % height)
        cam, wf, hf, dist = ns["camera"](center, frame_pts, lo, hi, az=AZEL[0], el=AZEL[1], target_w=tw, max_h=0.80)
        Lm = 100.0
        k = Lm / cam.data.lens
        cam.location = center + (cam.location - center) * k
        cam.data.lens = Lm
        dist *= k
        cam.data.dof.focus_distance = (cam.location - Vector((center.x, lo.y + (hi.y - lo.y) * 0.40,
                                                              center.z))).length
        cam.data.dof.aperture_fstop = 5.6
        cams = [cam]
        for o in [o for o in sc.objects if o.name.startswith("_bounce_card")]:
            bpy.data.objects.remove(o, do_unlink=True)
        def card_in_frame(c):
            """True if any camera ray through a 48 x 32 grid over the frame (plus margin) hits the card first, or
            any card corner projects inside the frame."""
            bpy.context.view_layer.update()
            qs = [world_to_camera_view(sc, cam, c.matrix_world @ v.co) for v in c.data.vertices]
            if any(q.z > 0 and -0.05 <= q.x <= 1.05 and -0.05 <= q.y <= 1.05 for q in qs):
                return True
            dg = bpy.context.evaluated_depsgraph_get()
            fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]   # tr, br, bl, tl
            o = cam.matrix_world.translation
            for i in range(49):
                for j in range(33):
                    u, v = -0.05 + 1.1 * i / 48, -0.05 + 1.1 * j / 32
                    top = fr[3].lerp(fr[0], u)
                    bot = fr[2].lerp(fr[1], u)
                    pnt = bot.lerp(top, v)
                    hit, _, _, _, ob, _ = sc.ray_cast(dg, o, (pnt - o).normalized())
                    if hit and ob is not None and ob.name.startswith("_bounce_card"):
                        return True
            return False
        f = 0.8
        card = bounce_card(cam, center, lo, f)
        while card_in_frame(card) and f < 3.0:
            bpy.data.objects.remove(card, do_unlink=True)
            f += 0.05
            card = bounce_card(cam, center, lo, f)
        assert not card_in_frame(card), f"BOUNCE CARD IN FRAME ({shot})"
        print("CARD at", tuple(round(v, 3) for v in card.location), "f", round(f, 2), flush=True)
        xs, ys = [], []
        for p in pts_prod:
            q = world_to_camera_view(sc, cam, p)
            xs.append(q.x * res[0]); ys.append((1 - q.y) * res[1])
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        rep["renders"][shot] = {"res": list(res), "cut_parts_px_W_H": [round(w, 1), round(h, 1)],
                                "fill_W_H": [round(w / res[0], 3), round(h / res[1], 3)],
                                "headroom_top_px": round(min(ys), 1), "foot_room_px": round(res[1] - max(ys), 1),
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
        for lo_ in [o for o in sc.objects if o.type == "LIGHT" and o.data.type == "AREA"]:
            hs = [lo_.matrix_world @ Vector((a * lo_.data.size / 2, b * (lo_.data.size_y if lo_.data.shape in
                  ("RECTANGLE", "ELLIPSE") else lo_.data.size) / 2, 0)) for a in (-1, 1) for b in (-1, 1)]
            for p in hs + [lo_.matrix_world.translation]:
                q = world_to_camera_view(sc, cam, p)
                inside = q.z > 0 and -0.05 <= q.x <= 1.05 and -0.05 <= q.y <= 1.05
                assert not inside, f"LIGHT PANEL IN FRAME: {lo_.name} ({shot})"
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        # rule 16 measurement aid: the camera-facing faces of the nameplate and of the gold key, projected to pixels
        dg = bpy.context.evaluated_depsgraph_get()
        proj = {"image": path, "plate": [], "key": [], "text": []}
        for o in parts:
            grp = "plate" if o.name.startswith("name_plate") else (
                "key" if str(o.get("material", "")) == "acrylic_gold_3" else None)
            if grp is None:
                continue
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            mw = o.matrix_world
            for f in me.polygons:
                c = mw @ f.center
                nrm = (mw.to_3x3() @ f.normal).normalized()
                if nrm.dot((cam.location - c).normalized()) < 0.3:
                    continue
                pts = []
                for vi in f.vertices:
                    q = world_to_camera_view(sc, cam, mw @ me.vertices[vi].co)
                    pts.append((q.x * res[0], (1 - q.y) * res[1]))
                proj[grp].append(pts)
                ms = o.material_slots[f.material_index].material if f.material_index < len(o.material_slots) else None
                if grp == "plate" and ms is not None and ms.name.startswith("studio_engrave"):
                    proj["text"].append(pts)
            ev.to_mesh_clear()
        import tempfile
        with open(os.path.join(tempfile.gettempdir(), f"kcs_luma_proj_{shot}.json"), "w", encoding="utf-8") as fh:
            json.dump(proj, fh)
        print("RENDERED", shot, path, json.dumps(rep["renders"][shot]), flush=True)
    rep["concept"] = CONCEPT
    rep["materials"] = notes
    mpath = os.path.join(OUT, "measure.json")
    if MODE == "front" and os.path.exists(mpath):
        old = json.load(open(mpath, encoding="utf-8"))
        old.setdefault("renders", {})["front"] = rep["renders"]["front"]
        rep = old
    if MODE in ("main", "front"):
        with open(mpath, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep["renders"]), "GRADE", graded, flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
