"""Grade + renders for kit_planetarium_dome_turning_projector.py (Blender side only; edits only this kit's files).

  blender -b --factory-startup --python planetarium_dome_turning_projector_blender.py -- --grade
      opens 05_3D_Models/<slug>/<slug>.blend (from blender_build.py), makes the LED strip and the engraved stars
      warm-emissive (so the web GLB glows too), saves the .blend and re-exports the Draco GLB.
  blender -b --factory-startup --python planetarium_dome_turning_projector_blender.py -- --render OUT.png
          [--res W H] [--az A] [--el E] [--tilt DEG] [--samples N] [--measure OUT.json]
      the house studio look (studio_render.py exec'd in memory, as tonight's render_targets.py did), plus this
      kit's glow: stars and the panel's cut edges lit warm from the LED strip. Optional --tilt turns the projector
      bar + globes to that tilt about the brass pin (the .blend holds the hero tilt). Never saves anything.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SLUG = "planetarium-dome-turning-projector"
MODELS = os.path.abspath(os.path.join(HERE, "..", "..", "05_3D_Models"))
MM = 0.001
TILT_BLEND = -12.0                       # kit TILT_SHOW
PIVOT = (0.0, 0.0, 0.0124 + 0.062)       # world (m): deck top 12.4 mm + 62 mm (x, z used; axis along Y)
WARM = (1.0, 0.55, 0.18)
BRONZE = (0.50, 0.30, 0.13)              # transparent bronze (smoked) acrylic sky panel

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, n=1, default=None, cast=str):
    if name not in argv:
        return default
    i = argv.index(name)
    vals = [cast(v) for v in argv[i + 1:i + 1 + n]]
    return vals if n > 1 else vals[0]


def emissive(name, base, strength, rough=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Emission Color"].default_value = (*WARM, 1)
    b.inputs["Emission Strength"].default_value = strength
    m.diffuse_color = (*base, 1)
    return m


def moving(objs):
    return [o for o in objs if o.name.startswith(("bar", "globe_", "chicago_screw_head"))]


def turn(objs, deg):
    """Turn the moving parts about the brass pin axis (world Y through the pivot) by deg (positive = right side up)."""
    if abs(deg) < 1e-9:
        return
    root = objs[0].parent
    p = root.matrix_world @ Vector((PIVOT[0], 0.0, PIVOT[2]))
    r = Matrix.Translation(p) @ Matrix.Rotation(math.radians(-deg), 4, "Y") @ Matrix.Translation(-p)
    for o in moving(objs):
        o.matrix_world = r @ o.matrix_world


def grade():
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    led = emissive("led_warm", (1.0, 0.9, 0.75), 6.0, 0.4)
    star = emissive("engrave_frost_star_glow", (0.95, 0.86, 0.70), 2.5, 0.8)
    sky = bpy.data.materials.new("clear_acrylic_bronze_sky")      # web GLB: tinted see-through sheet
    sky.use_nodes = True
    sb = sky.node_tree.nodes.get("Principled BSDF")
    sb.inputs["Base Color"].default_value = (*BRONZE, 1)
    sb.inputs["Roughness"].default_value = 0.05
    sb.inputs["Transmission Weight"].default_value = 0.6
    sb.inputs["Alpha"].default_value = 0.55
    sky.diffuse_color = (*BRONZE, 0.55)
    n = 0
    for o in objs:
        if o.name.startswith("led_strip"):
            o.data.materials[0] = led
            n += 1
        if o.name.startswith("sky_panel"):
            for s in o.material_slots:
                if s.material and s.material.name.startswith("engrave_frost"):
                    s.material = star
                    n += 1
                elif s.material and "acrylic" in s.material.name:
                    s.material = sky
                    n += 1
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"GRADED {SLUG}: {n} slots, GLB {os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


def load_studio(res, samples):
    studio = os.path.join(HERE, "studio_render.py")
    src = open(studio, encoding="utf-8").read().rstrip()
    assert src.endswith("main()")
    src = src[: -len("main()")]
    ns = {"__name__": "studio_render_pdtp", "__file__": studio}
    saved = sys.argv
    sys.argv = ["blender", "--", "--out", os.path.join(HERE, "_unused_out"), "--samples", str(samples),
                "--res", str(res[0]), str(res[1])]
    exec(compile(src, studio, "exec"), ns)
    sys.argv = saved
    ns["RES"] = tuple(res)
    return ns


def glow_panel(objs, star_strength, edge_strength):
    """Stars: warm emission over a frosted base. Panel: the studio's clear acrylic, plus a warm glow on the cut
    edge faces only (object-space normal across the sheet), as an edge-lit sheet shows at its far edge."""
    for o in objs:
        if o.name.startswith("led_strip"):
            o.data.materials[0] = emissive("studio_led", (1.0, 0.92, 0.8), 25.0, 0.4)
        if not o.name.startswith("sky_panel"):
            continue
        for s in o.material_slots:
            m = s.material
            if m is None:
                continue
            nm = m.name.lower()
            if "engrave" in nm or "star" in nm or "frost" in nm:
                s.material = emissive("studio_star_glow", (0.55, 0.34, 0.14), star_strength, 0.8)
            elif "acrylic" in nm:
                mm = m.copy()
                mm.name = "studio_acrylic_edge_glow"
                nt = mm.node_tree
                outn = next(nd for nd in nt.nodes if nd.type == "OUTPUT_MATERIAL")
                sh = outn.inputs["Surface"].links[0].from_socket
                geo = nt.nodes.new("ShaderNodeNewGeometry")
                vt = nt.nodes.new("ShaderNodeVectorTransform")
                vt.vector_type = "NORMAL"
                vt.convert_from, vt.convert_to = "WORLD", "OBJECT"
                nt.links.new(geo.outputs["True Normal"], vt.inputs["Vector"])
                sep = nt.nodes.new("ShaderNodeSeparateXYZ")
                nt.links.new(vt.outputs["Vector"], sep.inputs["Vector"])
                ab = nt.nodes.new("ShaderNodeMath")
                ab.operation = "ABSOLUTE"
                nt.links.new(sep.outputs["Z"], ab.inputs[0])
                lt = nt.nodes.new("ShaderNodeMath")
                lt.operation = "LESS_THAN"
                lt.inputs[1].default_value = 0.5
                nt.links.new(ab.outputs[0], lt.inputs[0])
                em = nt.nodes.new("ShaderNodeEmission")
                em.inputs["Color"].default_value = (*WARM, 1)
                em.inputs["Strength"].default_value = edge_strength
                add = nt.nodes.new("ShaderNodeMixShader")
                nt.links.new(lt.outputs[0], add.inputs["Fac"])
                nt.links.new(sh, add.inputs[1])
                nt.links.new(em.outputs[0], add.inputs[2])
                nt.links.new(add.outputs[0], outn.inputs["Surface"])
                s.material = mm


def glow_panel_stars(objs, star_strength, ns=None):
    """Stars + horizon glow; the panel is the studio's transmissive acrylic tinted bronze (no cut-edge glow)."""
    sky = ns["mat_acrylic"]("sky_bronze", BRONZE, True, 0.02) if ns else None
    for o in objs:
        if o.name.startswith("led_strip"):
            o.data.materials[0] = emissive("studio_led", (1.0, 0.92, 0.8), 25.0, 0.4)
        if not o.name.startswith("sky_panel"):
            continue
        for s in o.material_slots:
            m = s.material
            if m is not None and any(k in m.name.lower() for k in ("engrave", "star", "frost")):
                s.material = emissive("studio_star_glow", (0.55, 0.34, 0.14), star_strength, 0.8)
            elif m is not None and "acrylic" in m.name.lower() and sky is not None:
                s.material = sky


def project(cam, pts, res):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    xs, ys = [], []
    for p in pts:
        c = world_to_camera_view(sc, cam, p)
        xs.append(c.x * res[0])
        ys.append((1 - c.y) * res[1])
    return min(xs), min(ys), max(xs), max(ys)


def render():
    outpng = arg("--render")
    res = arg("--res", 2, [1536, 1024], int)
    az = arg("--az", 1, -26.0, float)
    el = arg("--el", 1, 15.0, float)
    tilt = arg("--tilt", 1, TILT_BLEND, float)
    samples = arg("--samples", 1, 128, int)
    star_s = arg("--stars", 1, 30.0, float)
    edge_s = arg("--edge", 1, 0.0, float)   # 0: no cut-edge glow (it read as a glow arc)
    ns = load_studio(res, samples)
    root, objs = ns["load"](SLUG)
    turn(objs, tilt - TILT_BLEND)
    bpy.context.view_layer.update()
    sc = ns["setup_render"]()
    notes = ns["rematerial"](objs)
    glow_panel(objs, star_s, edge_s) if edge_s > 0 else glow_panel_stars(objs, star_s, ns)
    lo, hi = ns["bbox"](objs)
    ns["build_room"](lo, hi, False)
    center = (lo + hi) / 2
    cam, wf, hf, dist = ns["camera"](center, ns["verts"](objs), lo, hi, az=az, el=el)
    sc.render.filepath = outpng
    bpy.ops.render.render(write_still=True)
    parts = [o for o in objs if o.get("material") and not o.get("component")]
    x0, y0, x1, y1 = project(cam, [o.matrix_world @ v.co for o in parts for v in o.data.vertices], res)
    pts = [o.matrix_world @ v.co for o in parts for v in o.data.vertices]
    dims = [round((max(p[k] for p in pts) - min(p[k] for p in pts)) / MM, 1) for k in range(3)]
    rep = {"slug": SLUG, "file": outpng, "res": res, "cam_az_el": [az, el], "tilt_deg": tilt,
           "model_bbox_mm_xyz": dims, "product_px": [round(x1 - x0, 1), round(y1 - y0, 1)],
           "silhouette_W_over_H": round((x1 - x0) / (y1 - y0), 3), "frame_fill_w_h": [round(wf, 3), round(hf, 3)],
           "cam_mm": round(dist / MM), "materials": notes}
    mj = arg("--measure")
    if mj:
        with open(mj, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps({k: v for k, v in rep.items() if k != "materials"}), flush=True)


if "--grade" in argv:
    grade()
elif "--render" in argv:
    render()
