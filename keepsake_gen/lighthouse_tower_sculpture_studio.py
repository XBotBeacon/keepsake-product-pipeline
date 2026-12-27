"""Studio renders for kit_lighthouse_tower_sculpture.py (render only: never saves a .blend or GLB).

blender -b --factory-startup --python lighthouse_tower_sculpture_studio.py -- --mode midcheck|main|front|preview|test
        [--samples N] [--azel AZ,EL]

Same approach as the scratchpad render_targets.py and the family-11 peer key_to_city_sculpture_studio.py (copied, not
imported): studio_render.py's look is exec'd in memory, the model is loaded from its .blend and never re-saved.
studio_render.py is shared and is NOT edited; every override below lives in this process only.

Lighting is physical: the studio's shadow-linking (light linking) is cleared, every light is visible to every ray
type, the window-frame occluder is removed, the world is a plain warm-neutral colour. Key = a big warm window-sized
area light from the left; a soft overhead area adds the ceiling bounce; a warm SPOT high behind the tower, outside
every frame, shines through the amber lens and beam (no emission anywhere, no hidden emitter in the lantern). Every
area-light corner and every spot position is asserted outside every camera frame. No bounce card.

Materials (render honesty, BUILDABILITY gate 2):
  * maple_solid_* / walnut_solid_*: SOLID hardwood: the maple's cut edges are drawn without ply lines (an in-memory
    copy of studio_render.mat_sheet_wood with the ply-line block removed);
  * acrylic_blue_transparent_3 -> light transparent blue cast acrylic, tinted through the volume (its edges are the same
    blue, brighter where light runs along them, as real through-coloured cast acrylic);
  * acrylic_amber_3  -> transparent amber cast acrylic, tinted through the volume;
  * acrylic_gold_3   -> gold mirror on the faces; on the cut EDGE faces the real edge of mirror acrylic: glossy clear
    acrylic tinted by the gold backing (not a gold metal edge).
The bought brass ball finial is drawn as a sphere (blender_build has no sphere).
Writes into 09_Ideabook/image_queue/out/blender/<slug>/ (midcheck.png is never overwritten).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

SLUG = "lighthouse-tower-sculpture"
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
TOWER_XY = (-0.024, 0.026)                 # kit TX, TY (m): focus on the tower axis
CONCEPT = "no concept image (REBUILD_PLAN section 11 brief); anchors: " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_truck-championship-sculpture.png") + " ; " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_fishing-trophy-bass.png")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, SAMPLES, AZEL, SPOT_W, TURN, BACK_W = "main", 160, None, 22.0, 0.0, 14.0
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--mode":
        MODE = argv[i + 1]; i += 2; continue
    if a == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    if a == "--azel":
        AZEL = tuple(float(v) for v in argv[i + 1].split(",")); i += 2; continue
    if a == "--turn":                     # alternate state: the lantern room turned on its tube (deg)
        TURN = float(argv[i + 1]); i += 2; continue
    if a == "--back":
        BACK_W = float(argv[i + 1]); i += 2; continue
    if a == "--spot":
        SPOT_W = float(argv[i + 1]); i += 2; continue
    i += 1
if AZEL is None:
    AZEL = (-3.0, 6.0) if MODE == "front" else (-22.0, 15.0)

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_lts", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
# grade: pale honey maple with visible grain, mid-dark chocolate walnut, browner char on maple edges, dark engraving
ns["BIRCH"].update(light=(0.80, 0.65, 0.45), dark=(0.65, 0.50, 0.32), figure_k=0.18)
ns["WALNUT"].update(light=(0.150, 0.080, 0.046), dark=(0.040, 0.020, 0.012))
ns["ENGRAVE_ON_BIRCH"] = (0.030, 0.014, 0.006)
ns["CHAR_BIRCH"] = (0.62, 0.47, 0.30)   # gate 2: edges SANDED in the workshop (costed); sanded maple end grain
# SOLID maple: the kit has no birch ply; every "birch"-graded (maple) sheet uses a copy of mat_sheet_wood with the
# ply-line block removed (in memory only; studio_render.py is never edited).
_a = src.index("def mat_sheet_wood(")
_b = src.index("\ndef ", _a + 10)
_fn = src[_a:_b]
_p0 = _fn.index('    if kind == "birch":\n        nply')
_p1 = _fn.index("    edge_col = nb.scale_col(")
_fn = _fn[:_p0] + _fn[_p1:]
assert "ks_n" not in _fn and "glue" not in _fn.split("edge_col")[0]
exec(compile(_fn, STUDIO + " (mat_sheet_wood, ply lines removed for solid maple)", "exec"), ns)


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


def tinted_acrylic(name, absorb, density):
    """Through-coloured cast acrylic: clear glossy surface, colour absorbed in the volume (faces and edges alike)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    b.inputs["Base Color"].default_value = (0.97, 0.98, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.02
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.49
    vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vol.inputs["Color"].default_value = (*absorb, 1)
    vol.inputs["Density"].default_value = density
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    m.diffuse_color = (*absorb, 1)
    return m


def mirror_edge(na):
    """The real cut edge of 3 mm gold-mirror acrylic: near-clear glossy acrylic (faint green-grey through the
    thickness) with a thin dark line where the mirror coat and its backing paint sit (one face, ~0.3 mm)."""
    m = bpy.data.materials.new(f"clear_acrylic_mirror_edge_{na}")
    m.use_nodes = True
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.90, 0.93, 0.90, 1)
    b.inputs["Roughness"].default_value = 0.06
    b.inputs["Transmission Weight"].default_value = 0.92
    b.inputs["IOR"].default_value = 1.49
    b.inputs["Coat Weight"].default_value = 0.3
    dark = nt.nodes.new("ShaderNodeBsdfPrincipled")
    dark.inputs["Base Color"].default_value = (0.035, 0.032, 0.03, 1)
    dark.inputs["Roughness"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    nt.links.new(sep.outputs["XYZ"[na]], lt.inputs[0])
    lt.inputs[1].default_value = 0.11                  # ~0.33 mm of 3 mm: the coat + backing line
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lt.outputs[0], mix.inputs[0])
    nt.links.new(b.outputs[0], mix.inputs[1])
    nt.links.new(dark.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vol.inputs["Color"].default_value = (0.80, 0.92, 0.86, 1)
    vol.inputs["Density"].default_value = 30.0
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return m


TURNING = ("lantern_rotor", "lantern_post", "lens_", "light_beam", "cornice", "cap_")


def turn_lantern(objs, deg):
    """Alternate state: the lantern room (rotor, mullions, lens, beam, cornice, cap) turned on the brass tube."""
    if not deg:
        return 0
    M = (Matrix.Translation(Vector((TOWER_XY[0], TOWER_XY[1], 0))) @ Matrix.Rotation(math.radians(deg), 4, "Z") @
         Matrix.Translation(Vector((-TOWER_XY[0], -TOWER_XY[1], 0))))
    k = 0
    for o in objs:
        if not o.get("component") and o.name.startswith(TURNING):
            o.matrix_world = M @ o.matrix_world
            k += 1
    bpy.context.view_layer.update()
    return k


def stock_grade(objs):
    cobalt = tinted_acrylic("clear_acrylic_blue", (0.0, 0.55, 1.0), 700.0)   # transparent blue (round 3 calibration: 1 layer reads blue on the wall, 2 layers mid blue)
    amber = tinted_acrylic("clear_acrylic_amber", (1.0, 0.55, 0.0), 300.0)
    edges = {}
    n = {"cobalt": 0, "amber": 0, "gold_edges": 0}
    for o in objs:
        m = str(o.get("material", ""))
        if m == "acrylic_blue_transparent_3":
            for s in o.material_slots:
                s.material = cobalt
            n["cobalt"] += 1
        elif m == "acrylic_amber_3":
            for s in o.material_slots:
                s.material = amber
            n["amber"] += 1
        elif m == "acrylic_gold_3":
            me = o.data
            if "_edged" in me:
                continue
            me["_edged"] = 1
            na, _, _, _ = ns["sheet_axes"](o)
            edge = edges.get(na) or edges.setdefault(na, mirror_edge(na))
            me.materials.append(edge)
            ei = list(me.materials).index(edge)
            for f in me.polygons:
                if abs(f.normal[na]) < 0.5:
                    f.material_index = ei
                    n["gold_edges"] += 1
    return n


def brass_finial(objs):
    """The bought 8 mm brass ball finial: blender_build draws components as cylinders; draw it as a sphere."""
    for o in objs:
        if o.name.startswith("brass_ball_finial"):
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            c = sum(bb, Vector()) / 8
            r = (max(p.z for p in bb) - min(p.z for p in bb)) / 2
            o.hide_render = True
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=48, ring_count=24, location=c)
            s = bpy.context.active_object
            s.name = "brass_ball_finial_sphere"
            bpy.ops.object.shade_smooth()
            s.data.materials.append(principled("brass_finial", (0.80, 0.60, 0.25), rough=0.22, metal=1.0))
            s["component"] = True
            return s
    return None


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
    w = bpy.data.worlds.new("lts_world")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.86, 0.80, 0.71, 1)
    bg.inputs["Strength"].default_value = 0.32
    bpy.context.scene.world = w
    sc = bpy.context.scene
    sc.cycles.max_bounces = 20
    sc.cycles.transmission_bounces = 16
    sc.cycles.transparent_max_bounces = 24
    sc.cycles.caustics_refractive = True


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
    # round 3: a cool daylight window high BEHIND the piece (outside every frame, asserted) lighting the table just
    # behind the back wave row, so the light seen through that row is bright enough to read as blue, not grey
    Bk = bpy.data.lights.new("_back_window", "AREA")
    Bk.shape = "RECTANGLE"
    Bk.size, Bk.size_y = span * 0.8, span * 0.3
    Bk.color = (0.88, 0.93, 1.0)
    tgt = Vector((ctr.x, hi.y + 0.04, lo.z))
    bloc = Vector((ctr.x + 0.05, hi.y + 0.10, lo.z + 0.45))      # in front of the studio wall (hi.y + >= 0.09)
    Bk.energy = BACK_W * (bloc - tgt).length ** 2
    bo = bpy.data.objects.new("_back_window", Bk)
    bpy.context.scene.collection.objects.link(bo)
    bo.location = bloc
    bo.rotation_euler = (tgt - bloc).to_track_quat("-Z", "Y").to_euler()


def lantern_spot(objs):
    """A warm physical spot, high and behind-right of the tower (outside every frame, asserted), aimed through the
    lantern: the amber lens stack and the amber beam glow by the light passing through them toward the camera."""
    lens = [o for o in objs if o.name.startswith("lens_")]
    lo, hi = ns["bbox"](lens)
    tgt = (lo + hi) / 2
    loc = tgt + Vector((0.08, 0.20, 0.46))      # raised (round 2): steeper through the lens and down the beam
    L = bpy.data.lights.new("_lantern_spot", "SPOT")
    L.spot_size = math.radians(14.0)
    L.spot_blend = 0.5
    L.shadow_soft_size = 0.01
    L.color = (1.0, 0.86, 0.62)
    L.energy = SPOT_W
    o = bpy.data.objects.new("_lantern_spot", L)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    return o


def fit(cam, pts, res, target):
    """studio_render.camera() assumes a landscape (horizontal) sensor fit; refit with the real projection so the
    cut parts fill `target` (W, H fractions) of the frame, centred. Distance only (the lens stays)."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    cam.data.sensor_fit = "AUTO"
    big = max(res)
    for _ in range(6):
        bpy.context.view_layer.update()
        q = [world_to_camera_view(sc, cam, p) for p in pts]
        x0, x1 = min(v.x for v in q), max(v.x for v in q)
        y0, y1 = min(v.y for v in q), max(v.y for v in q)
        cam.data.shift_x += ((x0 + x1) / 2 - 0.5) * res[0] / big
        cam.data.shift_y += ((y0 + y1) / 2 - 0.5) * res[1] / big
        k = max((x1 - x0) / target[0], (y1 - y0) / target[1])
        ctr = cam.location - cam.matrix_world.to_quaternion() @ Vector((0, 0, 1)) * 0.0
        fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        d = sum(((p - cam.location).dot(fwd) for p in pts[::50]), 0.0) / len(pts[::50])
        cam.location = cam.location + fwd * d * (1 - k)


def main():
    root, objs = ns["load"](SLUG)
    ns["setup_render"]()
    notes = ns["rematerial"](objs)
    graded = stock_grade(objs)
    fin = brass_finial(objs)
    turned = turn_lantern(objs, TURN)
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
    lantern_spot(objs)
    bpy.context.view_layer.update()
    center = (lo + hi) / 2
    pts_prod = ns["verts"](parts)
    frame_pts = ns["verts"](parts + ([fin] if fin else []))
    os.makedirs(OUT, exist_ok=True)
    README_WH = (round((hi.x - lo.x) / MM, 1), round((hi.z - lo.z) / MM, 1))
    rep = {"slug": SLUG, "model_bbox_mm_xyz": [round((hi[k] - lo[k]) / MM, 1) for k in range(3)],
           "readme_W_H_mm": list(README_WH),
           "display_props": "none (brass rod, tubes and the ball finial are hardware lines in the BOM)",
           "lighting": "physical: no light linking, all lights visible to all rays, no hidden occluder, no emission, "
                       "no emitter inside the lantern; warm window key from the left, soft overhead, one warm spot "
                       "high behind-right shining through the amber lens and beam; every light corner / position "
                       "checked outside every camera frame; uniform warm world; no bounce card",
           "stock_grade": graded, "lantern_turn_deg": TURN, "turned_objects": turned, "renders": {}}
    if MODE == "front":
        shots = (("front", (1024, 1280)),)
    elif MODE.startswith("midcheck"):
        shots = ((MODE, (1024, 1280)),)
        assert not os.path.exists(os.path.join(OUT, MODE + ".png")), f"{MODE}.png exists: never overwrite it"
    elif MODE == "preview":
        shots = (("preview", (1200, 1500)),)
    elif MODE == "test":
        shots = (("test", (820, 1024)),)
    else:
        shots = (("main", (1536, 1024)), ("main_sq", (1024, 1024)), ("main_45", (1024, 1280)))
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    cams = []
    for shot, res in shots:
        ns["RES"] = res
        sc.render.resolution_x, sc.render.resolution_y = res
        for c in cams:
            bpy.data.objects.remove(c, do_unlink=True)
        portrait = res[1] > res[0]
        tw = 0.76 if portrait else (0.80 if res[0] > res[1] else 0.80)
        cam, wf, hf, dist = ns["camera"](center, frame_pts, lo, hi, az=AZEL[0], el=AZEL[1], target_w=tw,
                                         max_h=0.80 if portrait else 0.84)
        Lm = 100.0
        k = Lm / cam.data.lens
        cam.location = center + (cam.location - center) * k
        cam.data.lens = Lm
        dist *= k
        cam.data.dof.focus_distance = (cam.location - Vector((center.x - 0.02, lo.y + (hi.y - lo.y) * 0.45,
                                                              center.z))).length
        cam.data.dof.aperture_fstop = 6.3
        cams = [cam]
        fit(cam, frame_pts, res, (0.74, 0.80) if portrait else (0.80, 0.84))
        bpy.context.view_layer.update()
        cam.data.dof.focus_distance = (cam.location - Vector((TOWER_XY[0], TOWER_XY[1], center.z))).length
        dist = (cam.location - center).length
        xs, ys = [], []
        for p in pts_prod:
            q = world_to_camera_view(sc, cam, p)
            xs.append(q.x * res[0]); ys.append((1 - q.y) * res[1])
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        rep["renders"][shot] = {"res": list(res), "cut_parts_px_W_H": [round(w, 1), round(h, 1)],
                                "fill_W_H": [round(w / res[0], 3), round(h / res[1], 3)],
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
        for lo_ in [o for o in sc.objects if o.type == "LIGHT" and o.data.type != "SUN"]:   # a sun is a direction
            pts = [lo_.matrix_world.translation]
            if lo_.data.type == "AREA":
                sy = lo_.data.size_y if lo_.data.shape in ("RECTANGLE", "ELLIPSE") else lo_.data.size
                pts += [lo_.matrix_world @ Vector((a * lo_.data.size / 2, b * sy / 2, 0))
                        for a in (-1, 1) for b in (-1, 1)]
            elif lo_.data.type in ("SPOT", "POINT"):
                r = lo_.data.shadow_soft_size
                pts += [lo_.matrix_world.translation + Vector(v) * r for v in
                        ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
            for p in pts:
                q = world_to_camera_view(sc, cam, p)
                inside = q.z > 0 and -0.05 <= q.x <= 1.05 and -0.05 <= q.y <= 1.05
                assert not inside, f"LIGHT IN FRAME: {lo_.name} ({shot})"
        for m in bpy.data.materials:
            if m.node_tree:
                for nd in m.node_tree.nodes:
                    if nd.type == "EMISSION" or (nd.type == "BSDF_PRINCIPLED" and
                                                 nd.inputs["Emission Strength"].default_value > 0 and
                                                 any(nd.inputs["Emission Color"].default_value[:3])):
                        users = [o.name for o in sc.objects if o.type == "MESH" and not o.hide_render and
                                 any(s.material == m for s in o.material_slots)]
                        assert not users, f"EMISSION in {m.name} on {users[:3]}"
        regions = {}
        for key, pref in (("nameplate", ("nameplate",)), ("maple_bands", ("tower_",)), ("lens", ("lens_",)),
                          ("beam", ("light_beam",))):
            ob = [o for o in objs if o.name.startswith(pref) and not o.get("component") and
                  (key != "maple_bands" or str(o.get("material", "")).startswith("maple"))]
            if ob:
                q = [world_to_camera_view(sc, cam, p) for p in ns["verts"](ob)]
                regions[key] = [round(min(v.x for v in q) * res[0]), round((1 - max(v.y for v in q)) * res[1]),
                                round(max(v.x for v in q) * res[0]), round((1 - min(v.y for v in q)) * res[1])]
        print("REGIONS", shot, json.dumps(regions), flush=True)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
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
