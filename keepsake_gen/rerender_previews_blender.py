"""Preview-only re-render for kits whose <slug>_preview.png was flagged unreliable (UPGRADE_TRIAGE 2026-12-17).

  blender -b --factory-startup --python rerender_previews_blender.py -- [--samples 64] [--out DIR] slug [slug ...]

Opens 05_3D_Models/<slug>/<slug>.blend (or, when a kit has no .blend, builds the scene in memory from
<slug>.geometry.json with blender_build's own part/component builders). It then swaps the old studio rig
for a consistent one and renders <slug>_preview.png into --out (default: a _rerender folder next to this script):

  * three-quarter view, whole object framed at ~65 % of frame width (capped at ~88 % of frame height
    for very tall pieces), centred with lens shift;
  * raking side key light (low, from the right) so layer edges and engraving cast shadows, soft fill, rim;
  * house colours: walnut mid-dark brown with grain, birch honey-beige, engraving near-black,
    colour acrylic left as modelled; per-kit preview-only fixes in KIT_FIX below.

It NEVER saves the .blend and NEVER exports a GLB: render only. Copying the PNG into the kit folder (and
renaming the old preview to <slug>_preview_old.png) is a separate, manual step.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUTDIR = os.path.join(HERE, "_rerender")
SLUGS = []
_rest = []
i = 0
while i < len(_argv):
    if _argv[i] == "--out":
        OUTDIR = _argv[i + 1]; i += 2; continue
    if _argv[i] == "--samples":
        _rest += _argv[i:i + 2]; i += 2; continue
    SLUGS.append(_argv[i]); i += 1
sys.argv = sys.argv[:sys.argv.index("--") + 1] + _rest if "--" in sys.argv else sys.argv
import blender_build as BB  # noqa: E402

WALNUT = ((0.17, 0.080, 0.038), (0.062, 0.027, 0.012))   # mid-dark walnut with visible grain
BIRCH = ((0.74, 0.52, 0.27), (0.58, 0.38, 0.17))          # honey-beige Baltic birch
ENGRAVE = (0.018, 0.012, 0.008)                            # near-black burn
CAM = {"front_3q": (-34, 16), "wall": (-34, 10), "top_3q": (-30, 40)}
TARGET_W, MAX_H = 0.65, 0.88


def photo_print(name, root, lo, hi, edge):
    """Placeholder customer photo printed on the top faces only, mapped across the whole assembly."""
    m = bpy.data.materials.new(name)
    nt, b = BB._bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.object = root
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-lo.x / (hi.x - lo.x), -lo.y / (hi.y - lo.y), 0)
    mp.inputs["Scale"].default_value = (1 / (hi.x - lo.x), 1 / (hi.y - lo.y), 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    # sky gradient (bottom -> top) + soft hill silhouette + a little noise so it reads as a photo
    sky = nt.nodes.new("ShaderNodeValToRGB")
    e = sky.color_ramp.elements
    e[0].color = (0.40, 0.06, 0.01, 1); e[0].position = 0.0
    e[1].color = (0.01, 0.05, 0.30, 1); e[1].position = 1.0
    mid = e.new(0.45); mid.color = (0.85, 0.25, 0.03, 1)
    nt.links.new(sep.outputs["Y"], sky.inputs["Fac"])
    wave = nt.nodes.new("ShaderNodeMath"); wave.operation = "SINE"
    mulx = nt.nodes.new("ShaderNodeMath"); mulx.operation = "MULTIPLY"; mulx.inputs[1].default_value = 7.0
    nt.links.new(sep.outputs["X"], mulx.inputs[0]); nt.links.new(mulx.outputs[0], wave.inputs[0])
    hill = nt.nodes.new("ShaderNodeMath"); hill.operation = "MULTIPLY_ADD"
    hill.inputs[1].default_value = 0.08; hill.inputs[2].default_value = 0.36
    nt.links.new(wave.outputs[0], hill.inputs[0])
    below = nt.nodes.new("ShaderNodeMath"); below.operation = "LESS_THAN"
    nt.links.new(sep.outputs["Y"], below.inputs[0]); nt.links.new(hill.outputs[0], below.inputs[1])
    land = nt.nodes.new("ShaderNodeMix"); land.data_type = "RGBA"
    land.inputs["B"].default_value = (0.025, 0.06, 0.02, 1)
    nt.links.new(below.outputs[0], land.inputs["Factor"])
    nt.links.new(sky.outputs["Color"], land.inputs["A"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    grain = nt.nodes.new("ShaderNodeMix"); grain.data_type = "RGBA"; grain.blend_type = "OVERLAY"
    grain.inputs["Factor"].default_value = 0.15
    nt.links.new(land.outputs["Result"], grain.inputs["A"]); nt.links.new(nz.outputs["Color"], grain.inputs["B"])
    # top faces (normal up / toward viewer) get the print, cut edges stay the board colour
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sn = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sn.inputs["Vector"])
    up = nt.nodes.new("ShaderNodeMath"); up.operation = "GREATER_THAN"; up.inputs[1].default_value = 0.5
    nt.links.new(sn.outputs["Z" if edge[1] == "Z" else "Y"], up.inputs[0])
    if edge[1] == "-Y":
        neg = nt.nodes.new("ShaderNodeMath"); neg.operation = "LESS_THAN"; neg.inputs[1].default_value = -0.5
        nt.links.new(sn.outputs["Y"], neg.inputs[0]); up = neg
    fin = nt.nodes.new("ShaderNodeMix"); fin.data_type = "RGBA"
    fin.inputs["A"].default_value = (*edge[0], 1)
    nt.links.new(up.outputs[0], fin.inputs["Factor"])
    nt.links.new(grain.outputs["Result"], fin.inputs["B"])
    nt.links.new(fin.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.4
    return m


def kit_fix(slug, objs, root, lo, hi, M):
    """Preview-only material fixes. Returns a list of notes."""
    notes = []
    if slug == "photo-puzzle":
        pm = photo_print("puzzle_photo_print", root, lo, hi, ((0.86, 0.80, 0.68), "Z"))
        for o in objs:
            o.data.materials.clear(); o.data.materials.append(pm)
        notes.append("placeholder photo printed on puzzle tops (model had plain ivory pieces)")
    elif slug == "hospital-bracelet-box":
        for o in objs:
            for s in o.material_slots:
                if not s.material:
                    continue
                if o.name.startswith("frame_") and s.material.name.startswith("ivory"):
                    s.material = M["walnut"]
                elif o.name == "neutral_display_mat":
                    s.material = M["birch"]
        notes.append("ivory frame -> walnut, ivory mat -> birch (house colours) so the contents read")
    elif slug == "vinyl-now-playing":
        sl = [o for o in objs if o.name.startswith("lp_sleeve")]
        if sl:
            pts = [sl[0].matrix_world @ Vector(c) for c in sl[0].bound_box]
            rl = Vector((min(p.x for p in pts), 0, min(p.z for p in pts)))
            rh = Vector((max(p.x for p in pts), 1, max(p.z for p in pts)))
            pm = photo_print("sleeve_art", None, Vector((rl.x, rl.z, 0)), Vector((rh.x, rh.z, 1)),
                             ((0.90, 0.86, 0.76), "-Y"))
            # map sleeve art in world X/Z: swap mapping to use Generated-free world coords
            nt = pm.node_tree
            tc = [n for n in nt.nodes if n.type == "TEX_COORD"][0]
            mp = [n for n in nt.nodes if n.type == "MAPPING"][0]
            sw = nt.nodes.new("ShaderNodeSeparateXYZ"); cm = nt.nodes.new("ShaderNodeCombineXYZ")
            gp = nt.nodes.new("ShaderNodeNewGeometry")
            nt.links.new(gp.outputs["Position"], sw.inputs["Vector"])
            nt.links.new(sw.outputs["X"], cm.inputs["X"]); nt.links.new(sw.outputs["Z"], cm.inputs["Y"])
            nt.links.new(cm.outputs["Vector"], mp.inputs["Vector"])
            nt.nodes.remove(tc)
            sl[0].data.materials.clear(); sl[0].data.materials.append(pm)
            for o in objs:
                if o.name.startswith("sleeve_art"):
                    o.hide_render = True
            notes.append("cream sleeve with two flat rust blocks -> placeholder album-art print")
    elif slug == "height-chart-ruler":
        for o in objs:
            for s in o.material_slots:
                if s.material and s.material.name.startswith("oak"):
                    s.material = M["birch"]
        notes.append("oak board shown in house birch")
    return notes


def regrade(objs, M):
    wal = BB.wood("house_walnut", *WALNUT, rough=0.5, coat=0.08)
    bir = BB.wood("house_birch", *BIRCH, scale=1.3, rough=0.6, coat=0.05)
    eng = BB.plain("house_engrave", ENGRAVE, rough=0.85)
    M["walnut"], M["birch"] = wal, bir
    for o in objs:
        for s in o.material_slots:
            n = s.material.name if s.material else ""
            if n.startswith("walnut"):
                s.material = wal
            elif n.startswith("birch"):
                s.material = bir
            elif n.startswith(("engrave_burn", "engrave_black")):
                s.material = eng


def load(slug):
    kit = os.path.join(BB.MODELS, slug)
    gj = json.load(open(os.path.join(kit, f"{slug}.geometry.json"), encoding="utf-8"))
    blend = os.path.join(kit, f"{slug}.blend")
    if os.path.exists(blend):
        bpy.ops.wm.open_mainfile(filepath=blend)
        src = "blend"
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        root = bpy.data.objects.new(slug, None)
        bpy.context.scene.collection.objects.link(root)
        Mb = BB.build_materials()
        for p in gj["parts"]:
            BB.build_part(p, Mb, root)
        for c in gj["components"]:
            BB.build_component(c, Mb, root)
        if gj.get("lean"):
            root.rotation_euler = (math.radians(-gj["lean"]), 0, 0)
        src = "geometry.json (in memory)"
    for o in list(bpy.data.objects):
        if o.name.startswith(("_backdrop", "_camera", "_key", "_fill", "_rim")) or o.type in ("LIGHT", "CAMERA"):
            bpy.data.objects.remove(o, do_unlink=True)
    root = bpy.data.objects[slug]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
    zmin = min(p.z for p in pts)
    if abs(zmin) > 1e-5:
        root.location.z -= zmin
        bpy.context.view_layer.update()
    return gj, root, objs, src


def bbox(objs, visible_only=True):
    pts = [o.matrix_world @ Vector(v) for o in objs if not (visible_only and o.hide_render) for v in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))


def verts(objs, cap=40000):
    out = []
    for o in objs:
        if o.hide_render:
            continue
        mw = o.matrix_world
        vs = o.data.vertices
        step = max(1, len(vs) * len(objs) // cap)
        out += [mw @ vs[k].co for k in range(0, len(vs), step)]
    return out


def rig(center, radius):
    def area(name, direction, power, size, color=(1, 0.97, 0.92)):
        L = bpy.data.lights.new(name, "AREA")
        dist = radius * 4.5
        L.energy = power * dist ** 2
        L.size = size * radius
        L.color = color
        o = bpy.data.objects.new(name, L)
        bpy.context.scene.collection.objects.link(o)
        o.location = center + Vector(direction).normalized() * dist
        o.rotation_euler = (center - o.location).to_track_quat("-Z", "Y").to_euler()
    area("_key", (1.0, -0.32, 0.30), 60, 0.8)                         # raking, low, from the right
    area("_fill", (-0.9, -1.5, 0.55), 4, 3.0, (0.92, 0.95, 1.0))      # soft from camera side
    area("_rim", (0.6, 0.9, 1.6), 16, 2.0)                           # top-back separation


def frame(center, pts, mode):
    az, el = CAM.get(mode, CAM["front_3q"])
    cd = bpy.data.cameras.new("cam"); cd.lens = 70; cd.clip_start = 0.005; cd.clip_end = 100
    cam = bpy.data.objects.new("_camera", cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)),
                -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    t = math.tan(2 * math.atan(cd.sensor_width / 2 / cd.lens) / 2)
    aspect = BB.RES[0] / BB.RES[1]
    dist = 1.0
    for _ in range(30):
        cam.location = center + d * dist
        cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        inv = cam.matrix_world.inverted()
        us, vs = [], []
        for p in pts:
            q = inv @ p
            us.append(q.x / -q.z / t); vs.append(q.y / -q.z / t)
        wf = (max(us) - min(us)) / 2
        hf = (max(vs) - min(vs)) / (2 / aspect)
        k = max(wf / TARGET_W, hf / MAX_H)
        if abs(k - 1) < 0.004:
            break
        dist *= k
    cd.shift_x = (max(us) + min(us)) / 4
    cd.shift_y = (max(vs) + min(vs)) / 4
    return wf, hf


def _blocked_slugs():
    """Slugs whose MODEL_QUEUE.md row status says BLOCKED. Never render these (a declined prompt is not routed around)."""
    import re
    q = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "09_Ideabook", "MODEL_QUEUE.md")
    out = set()
    with open(q, encoding="utf-8") as f:
        for line in f:
            parts = [x.strip() for x in line.split("|")]
            if len(parts) > 3 and re.fullmatch(r"\d+", parts[1] or "") and "BLOCKED" in parts[3]:
                out.add(parts[2])
    return out


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    blocked = _blocked_slugs()
    for slug in SLUGS:
        if slug in blocked:
            print(f"SKIP {slug}: marked BLOCKED in MODEL_QUEUE.md (needs Andrew's approval; no workaround)")
            continue
        gj, root, objs, src = load(slug)
        BB.setup_render()
        bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.12
        bpy.context.scene.view_settings.exposure = -0.45
        M = {}
        regrade(objs, M)
        lo, hi = bbox(objs)
        notes = kit_fix(slug, objs, root, lo, hi, M)
        lo, hi = bbox(objs)
        wall = gj.get("stand") == "wall"
        BB.backdrop(lo, hi, wall, M)
        center = (lo + hi) / 2
        rig(center, max((hi - lo).length / 2, 0.02))
        wf, hf = frame(center, verts(objs), gj.get("camera", "front_3q"))
        sc = bpy.context.scene
        sc.render.filepath = os.path.join(OUTDIR, f"{slug}_preview.png")
        bpy.ops.render.render(write_still=True)
        print(f"RERENDER {slug}: from {src}, width {wf:.0%} height {hf:.0%} of frame; "
              f"{'; '.join(notes) or 'regrade only'}", flush=True)


main()
