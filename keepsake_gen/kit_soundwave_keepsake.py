"""Round 17 kit (#212): soundwave keepsake, "Their voice, in walnut."

Concept (09_Ideabook/concepts/round17/PROMPT.md #212, written, no image): the customer uploads an audio clip of up
to 10 seconds (a voicemail, a first word, a wedding vow, a song line). Its loudness envelope is cut as a symmetric
walnut soundwave of vertical bars, ONE connected piece (the bars joined by a 3 mm centre spine), glued raised on a
maple (or birch) panel of about 10 x 4 in that stands in a slotted walnut foot. Engraved small under the wave:
"“I do.” — SAM & JORDAN · 06.14.2025". No QR spot (we host nothing).

  wave    Walnut 3.2 mm (Ponoko): N bars (60-90) + a 3 mm centre spine, one piece. Bars >= 2.0 mm wide (concept min
          1.6; 2.0 keeps the cut web check), gaps >= 1.2 mm, min bar height 5 mm (spine 3 mm + 1 mm each side).
  panel   Maple hardwood ply 3.2 mm (Ponoko), 254 x 102 mm (10 x 4 in), two 60 mm tabs under the bottom edge.
          Front: the caption line, and two small glue-guide marks hidden under the spine ends.
  foot    Walnut 6.4 mm (Ponoko), 280 x 58 mm, two through slots for the tabs (slot set back, so more foot in front).

THE CUSTOM INPUT IS THE PRODUCT:
  --wav clip.wav   any PCM .wav (8/16/24/32-bit, mono or stereo), read with the stdlib `wave` module; silence trimmed
                   (-30 dB of the loudest 10 ms), first 10 s kept, RMS per bar, log scale (36 dB window) + gamma so
                   quiet speech still reads.
  --seed N         no clip: a procedural two-word speech sample ("I do."): voiced carrier with a falling pitch, word
                   attacks and decays, a 'd' plosive burst, breath; written to art/soundwave-keepsake/sample_<N>.wav
                   and then read back through exactly the same --wav pipeline.

    python kit_soundwave_keepsake.py --wav vow.wav --quote "I do." --names "SAM & JORDAN" --date 06.14.2025
    python kit_soundwave_keepsake.py --csv orders.csv [--batch name]
        columns: order_id, wav, seed, quote, names, date, wood, bars
    python kit_soundwave_keepsake.py --cost

Blender (studio build, then this module re-dresses the scene: a sideboard, a wall, the phone the clip came from):
    blender -b --factory-startup --python blender_build.py -- --no-render soundwave-keepsake
    blender -b --factory-startup --python kit_soundwave_keepsake.py -- --samples 64 soundwave-keepsake
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "soundwave-keepsake"


# ================================================================== Blender side
def _blender_main():
    import bpy
    import bmesh
    import json
    from mathutils import Vector
    import blender_build as BB
    for slug in BB.slugs:
        out = os.path.join(BB.MODELS, slug)
        meta = json.load(open(os.path.join(out, "uv", "sw_post.json"), encoding="utf-8"))
        bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
        BB.setup_render()
        sc = bpy.context.scene
        if meta.get("cpu"):
            sc.cycles.device = "CPU"
        root = bpy.data.objects[slug]
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        for o in objs:
            for s in o.material_slots:
                m = s.material
                if m and m.name.startswith("engrave_burn"):
                    b = m.node_tree.nodes.get("Principled BSDF")
                    b.inputs["Base Color"].default_value = (0.05, 0.025, 0.012, 1)
                    b.inputs["Roughness"].default_value = 0.95
            for s in o.material_slots:            # a deeper, richer walnut so the wave reads against the maple
                m = s.material
                if m and m.name.startswith("walnut") and not m.get("sw_done"):
                    m["sw_done"] = 1
                    cr = [n for n in m.node_tree.nodes if n.type == "VALTORGB"][0]
                    for el, c in zip(cr.color_ramp.elements, ((0.028, 0.014, 0.008), (0.062, 0.032, 0.017),
                                                               (0.10, 0.052, 0.027))):
                        el.color = (*c, 1)
        bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        ob = bpy.data.objects.get("_backdrop")
        if ob is not None:
            bpy.data.objects.remove(ob)

        def slab(name, size, loc, mat, rot=0.0, bevel=0.0):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
            me2 = bpy.data.meshes.new(name)
            bm.to_mesh(me2)
            bm.free()
            o2 = bpy.data.objects.new(name, me2)
            sc.collection.objects.link(o2)
            o2.location = Vector(loc)
            o2.rotation_euler = (0, 0, math.radians(rot))
            o2.data.materials.append(mat)
            if bevel:
                mod = o2.modifiers.new("bev", "BEVEL")
                mod.width = bevel
                mod.segments = 4
            return o2
        z0 = lo.z
        top = BB.wood("sw_sideboard", (0.60, 0.47, 0.32), (0.45, 0.33, 0.21), scale=1.0, rough=0.5, coat=0.05)
        slab("_sideboard", (1.6, 0.9, 0.03), (0.05, -0.12, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("sw_wall", (0.62, 0.58, 0.52), rough=0.95)                     # warm greige plaster
        slab("_wall", (2.4, 0.02, 1.4), (0.05, hi.y + 0.14, z0 + 0.6), wall)
        # the phone the clip came from, lying face up front-right, a little askew
        pw, ph, pt = 0.0715, 0.147, 0.0078
        body = BB.plain("sw_phone", (0.03, 0.03, 0.035), rough=0.35)
        rot = -14
        px, py = hi.x + 0.03, lo.y - 0.06
        slab("_phone", (pw, ph, pt), (px, py, z0 + pt / 2), body, rot=rot, bevel=0.006)
        bpy.ops.mesh.primitive_plane_add(size=1.0)
        scr = bpy.context.active_object
        scr.name = "_phone_screen"
        scr.scale = (pw - 0.005, ph - 0.006, 1)
        scr.location = (px, py, z0 + pt + 0.0002)
        scr.rotation_euler = (0, 0, math.radians(rot))
        sm = bpy.data.materials.new("sw_screen")
        sm.use_nodes = True
        nt = sm.node_tree
        sb = nt.nodes.get("Principled BSDF")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(os.path.join(out, "uv", meta["screen"]), check_existing=True)
        nt.links.new(tex.outputs["Color"], sb.inputs["Base Color"])
        nt.links.new(tex.outputs["Color"], sb.inputs["Emission Color"])
        sb.inputs["Emission Strength"].default_value = 0.35
        sb.inputs["Roughness"].default_value = 0.12
        scr.data.materials.append(sm)
        # soft window light from the left
        L = bpy.data.lights.new("_window", "AREA")
        L.energy = 34.0
        L.size = 1.2
        L.color = (1.0, 0.95, 0.88)
        wo = bpy.data.objects.new("_window", L)
        sc.collection.objects.link(wo)
        wo.location = (lo.x - 1.0, lo.y - 0.7, z0 + 0.9)
        wo.rotation_euler = (Vector((0, 0, z0 + 0.05)) - wo.location).to_track_quat("-Z", "Y").to_euler()
        rim = bpy.data.objects.get("_rim")
        if rim is not None:
            rim.data.energy *= 0.6
        cam = sc.camera
        right = px + 0.055
        tgt = Vector(((lo.x + right) / 2, (lo.y + hi.y) / 2 - 0.03, z0 + (hi.z - z0) * 0.42))
        az, el = math.radians(-14), math.radians(13)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 60
        span = (right - lo.x) * 1.06
        dist = span * 0.5 / (cam.data.sensor_width / 2 / cam.data.lens)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.view_settings.exposure = -0.55
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:          # GPU memory: retry on the CPU
            print("GPU render failed, CPU fallback:", e, flush=True)
            sc.cycles.device = "CPU"
            bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
        BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
        print(f"POST {slug}: GLB {os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


try:
    import bpy  # noqa: F401
    _IN_BLENDER = True
except ImportError:
    _IN_BLENDER = False

if _IN_BLENDER and __name__ == "__main__":
    _blender_main()
    raise SystemExit(0)

# ================================================================== generator side
import json  # noqa: E402
import wave  # noqa: E402

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from builders import flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Product  # noqa: E402
from products import product  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ART = os.path.join(HERE, "art", SLUG)

# ------------------------------------------------------------------ personalisation (defaults = the concept)
QUOTE, NAMES, DATE = "I do.", "SAM & JORDAN", "06.14.2025"
WOOD = "maple"
SEED = 614
BARS = 60
WOODS = {"maple": "maple_3", "birch": "birch_3"}

# ------------------------------------------------------------------ dimensions (mm)
C = SLOT_CLEARANCE
PW, PH, PR = 254.0, 101.6, 4.0          # panel 10 x 4 in
TAB_W, TAB_X = 44.0, 74.0               # two tabs, centres at +-TAB_X
TF = 6.4                                # walnut foot thickness
TAB_D = TF - 0.4
FOOT = (266.0, 54.0, 6.0)               # length, depth, corner radius
SLOT_Y = 6.0                            # slot centre behind the foot centre (more foot in front of the wave)
WAVE_W = 220.0                          # wave length at the default bar count (grows for many bars)
WAVE_W_MAX = PW - 16.0
WAVE_CY, WAVE_H = 58.0, 52.0            # wave centre height on the panel / tallest bar
SPINE_H = 3.0
MIN_BAR_H = 5.0                         # quietest bar: 1 mm above and below the spine (concept min 3 mm)
BAR_MIN_W, GAP_MIN = 2.0, 1.2           # bar width (concept min 1.6; 2.0 passes the 2 mm web check) / gap
BARS_RANGE = (60, 90)
CLIP_MAX_S = 10.0
DB_RANGE, GAMMA = 32.0, 1.6             # log window and gamma of the bar heights
CAP_Q, CAP_L, LINE_Y = 6.2, 4.2, 12.5   # quote cap, line caps, caption baseline
STEM = 0.9                              # caption strokes thickened to at least this


# ------------------------------------------------------------------ audio: the stdlib wave reader
def read_wav(path, max_s=CLIP_MAX_S):
    """Mono float samples in [-1, 1] and the sample rate. PCM only (the stdlib `wave` module)."""
    try:
        w = wave.open(path, "rb")
    except wave.Error as e:
        raise ValueError(f"{os.path.basename(path)}: not a PCM .wav ({e}). Export the clip as WAV (PCM 16-bit) "
                         "from the phone's voice-memo app, Audacity or `ffmpeg -i clip.m4a clip.wav`.")
    with w:
        nch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(min(n, int(sr * 60)))           # read at most a minute; trimmed to 10 s below
    if sw == 1:
        x = (np.frombuffer(raw, np.uint8).astype(np.float32) - 128.0) / 128.0
    elif sw == 2:
        x = np.frombuffer(raw, "<i2").astype(np.float32) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        x = (np.where(v >= 1 << 23, v - (1 << 24), v)).astype(np.float32) / float(1 << 23)
    elif sw == 4:
        x = np.frombuffer(raw, "<i4").astype(np.float32) / float(1 << 31)
    else:
        raise ValueError(f"unsupported sample width {sw}")
    x = x[: len(x) // nch * nch].reshape(-1, nch).mean(axis=1)
    return x, sr


def envelope(x, sr, bars=BARS, max_s=CLIP_MAX_S):
    """Bar heights 0..1 from a clip: trim silence, keep <= max_s, RMS per bar, log + gamma scale."""
    hop = max(1, int(sr * 0.010))
    nf = len(x) // hop
    if nf < bars:
        raise ValueError("clip too short (need at least %.1f s of sound)" % (bars * 0.010))
    fr = np.sqrt((x[: nf * hop].reshape(nf, hop) ** 2).mean(axis=1) + 1e-12)
    thr = fr.max() * 10 ** (-30 / 20)
    on = np.nonzero(fr > thr)[0]
    a, b = max(0, on[0] - 4), min(nf, on[-1] + 5)              # 40 ms of air either side
    seg = x[a * hop: b * hop]
    rep = {"clip_s": round(len(x) / sr, 2), "sound_s": round(len(seg) / sr, 2)}
    if len(seg) > max_s * sr:
        seg = seg[: int(max_s * sr)]
        rep["cut_to_s"] = max_s
    edges = np.linspace(0, len(seg), bars + 1).astype(int)
    rms = np.array([np.sqrt((seg[edges[i]:edges[i + 1]] ** 2).mean() + 1e-12) for i in range(bars)])
    db = 20 * np.log10(rms / rms.max())
    v = np.clip((db + DB_RANGE) / DB_RANGE, 0, 1) ** GAMMA
    rep["bars"] = bars
    return v, rep


# ------------------------------------------------------------------ the procedural "I do." sample
def sample_wav(seed=SEED, sr=16000):
    """Write a believable two-word utterance ("I do.") to art/<slug>/sample_<seed>.wav and return its path."""
    os.makedirs(ART, exist_ok=True)
    path = os.path.join(ART, f"sample_{seed}.wav")
    if os.path.exists(path):
        return path
    rng = np.random.default_rng(seed)
    j = lambda s: 1 + rng.uniform(-s, s)                       # noqa: E731
    lead, w1, gap, w2, tail = 0.16 * j(.2), 0.34 * j(.15), 0.17 * j(.2), 0.52 * j(.15), 0.28
    T = lead + w1 + gap + w2 + tail
    n = int(T * sr)
    t = np.arange(n) / sr
    env = np.zeros(n)
    f0 = np.full(n, 120.0)
    # word 1 "I": fast attack, a diphthong that swells then glides down, ~80 ms release
    s1 = lead
    u = (t - s1) / w1
    m = (u >= 0) & (u <= 1.25)
    e1 = (1 - np.exp(-np.clip(u, 0, None) * w1 / 0.035)) * (0.78 + 0.22 * np.sin(np.pi * np.clip(u, 0, 1) ** 0.7))
    e1 *= np.where(u > 0.82, np.exp(-(u - 0.82) * w1 / 0.055), 1.0)
    env[m] += (0.80 * j(.08) * e1)[m]
    f0[m] = (152 - 34 * np.clip(u, 0, 1))[m] * j(.05)
    # 'd' closure (silence) then a short plosive burst
    s2 = lead + w1 + gap
    burst = np.exp(-((t - s2) / 0.006) ** 2) * 0.55
    # word 2 "do": voicing onset right after the burst, peak, then a long natural decay (the vowel trails off)
    u2 = (t - s2 - 0.018) / w2
    m2 = (u2 >= 0) & (u2 <= 1.6)
    e2 = (1 - np.exp(-np.clip(u2, 0, None) * w2 / 0.028)) * np.exp(-np.clip(u2 - 0.12, 0, None) * w2 / 0.24)
    env[m2] += (1.0 * j(.05) * e2)[m2]
    f0[m2] = (132 - 30 * np.clip(u2, 0, 1) ** 0.8)[m2] * j(.05)
    # syllable shimmer (slow random amplitude wobble), never a pure tone
    k = int(sr * 0.04)
    wob = np.convolve(rng.standard_normal(n + k), np.hanning(k) / np.hanning(k).sum(), "same")[:n]
    env *= np.clip(1 + 1.6 * wob, 0.6, 1.4)
    ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.004 * rng.standard_normal(n))) / sr
    voice = sum(np.sin(h * ph + rng.uniform(0, 6)) / h ** 1.1 * (1.0 if h < 6 else 0.5) for h in range(1, 14))
    noise = rng.standard_normal(n)
    breath = 0.004 * noise * (np.exp(-((t - lead * 0.45) / 0.06) ** 2) + np.exp(-((t - (T - 0.12)) / 0.07) ** 2))
    y = 0.33 * env * voice + burst * noise * 0.5 + breath + 0.0015 * noise
    y = y / np.abs(y).max() * 0.85
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((y * 32767).astype("<i2").tobytes())
    return path


# ------------------------------------------------------------------ the wave part
def bar_layout(bars):
    """(n, pitch, bar width, wave width): 60-90 bars, bar >= BAR_MIN_W, gap >= GAP_MIN; n clamped if it won't fit."""
    n = int(min(max(bars, BARS_RANGE[0]), BARS_RANGE[1]))
    n = min(n, int(WAVE_W_MAX // (BAR_MIN_W + GAP_MIN)))
    ww = min(max(WAVE_W, n * (BAR_MIN_W + GAP_MIN)), WAVE_W_MAX)
    p = ww / n
    bw = max(BAR_MIN_W, min(p - GAP_MIN, p * 0.62))
    return n, p, bw, ww


def wave_geometry(levels, bars):
    n, p, bw, ww = bar_layout(bars)
    if len(levels) != n:                                     # resample (only after a clamp)
        levels = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(levels)), levels)
    hs = MIN_BAR_H + (WAVE_H - MIN_BAR_H) * np.asarray(levels)
    x0 = -ww / 2 + p / 2
    shapes = []
    for i, h in enumerate(hs):
        x = x0 + i * p
        shapes.append(G.rrect(bw, h, bw / 2 - 0.01, x - bw / 2, WAVE_CY - h / 2, res=6))
    xs, xe = x0, x0 + (n - 1) * p
    shapes.append(G.rrect(xe - xs + bw, SPINE_H, SPINE_H / 2 - 0.01, xs - bw / 2, WAVE_CY - SPINE_H / 2, res=6))
    g = unary_union(shapes).buffer(0)
    info = {"bars": n, "pitch": round(p, 2), "bar_w": round(bw, 2), "gap": round(p - bw, 2),
            "wave_w": round(ww, 1), "pieces": len(G.polys(g)), "spine_ends": (xs, xe)}
    return g, info, hs


# ------------------------------------------------------------------ caption
def caption_parts(quote=QUOTE, names=NAMES, date=DATE):
    q = (quote or "").strip().strip('"“”')
    rest = " · ".join(s for s in ((names or "").upper().strip(), (date or "").strip()) if s)
    return (f"“{q}”" if q else ""), rest


def caption_geom(quote=QUOTE, names=NAMES, date=DATE, max_w=PW - 28):
    q, rest = caption_parts(quote, names, date)
    tr = 0.9
    sep = "  —  " if q and rest else ""
    wq = G.text_width(q, "display", CAP_Q) if q else 0.0
    gap, dash = 3.2, 6.0                                     # a drawn em rule between quote and names
    rest_s = rest
    wr = G.text_width(rest_s, "engrave_sans", CAP_L) + tr * max(len(rest_s) - 1, 0) if rest_s else 0.0
    tot = wq + ((2 * gap + dash) if q and rest_s else 0) + wr
    k = min(1.0, max_w / tot) if tot else 1.0
    x = -tot * k / 2
    gs = []
    if q:
        gq = G.text(q, "display", CAP_Q * k, x, LINE_Y, "left")
        gs.append(gq)
        x = gq.bounds[2] + gap * k
        if rest_s:
            gs.append(G.rect(dash * k, STEM, x, LINE_Y + CAP_L * k * 0.5 - STEM / 2))
            x += (dash + gap) * k
    if rest_s:
        gr = G.text(rest_s, "engrave_sans", CAP_L * k, x, LINE_Y, "left", tracking=tr * k)
        gr = gr.buffer(max(0.0, (STEM - 0.16 * CAP_L * k) / 2), quad_segs=4)
        gs.append(gr)
    g = unary_union(gs)
    if not g.is_empty:                                       # re-centre on the panel exactly
        bx0, _, bx1, _ = g.bounds
        g = affinity.translate(g, -(bx0 + bx1) / 2, 0)
    return g, (q + (sep if q and rest else "") + rest)


# ------------------------------------------------------------------ parts
def panel_shape():
    body = G.rrect(PW, PH, PR, -PW / 2, 0.0)
    tabs = [G.rect(TAB_W, TAB_D + 0.6, x - TAB_W / 2, -TAB_D) for x in (-TAB_X, TAB_X)]
    return unary_union([body] + tabs).buffer(0)


def panel_part(cap, spine_ends, wood, line):
    xs, xe = spine_ends
    marks = [G.rect(1.6, 1.6, x - 0.8, WAVE_CY - 0.8) for x in (xs, xe)]   # glue guides, hidden under the spine
    eng = unary_union([cap] + marks)
    yb = SLOT_Y + 3.2 / 2
    return Part("panel", WOODS[wood], panel_shape(), engrave=eng, poses=[upright(0, yb, TF)],
                engrave_render="eng_dark",
                note=(f"{'Maple' if wood == 'maple' else 'Birch'} 3.2 mm, {PW:.0f} x {PH:.1f} mm, two {TAB_W:.0f} x "
                      f"{TAB_D:.1f} mm tabs. FRONT: caption \"{line}\" fill-engraved dark; two 1.6 mm glue-guide "
                      f"squares at the spine ends (hidden once the wave is glued)."))


def wave_part(g, info):
    yb = SLOT_Y + 3.2 / 2 - 3.2
    return Part("wave", "walnut_3", g, poses=[upright(0, yb, TF)],
                note=(f"Walnut 3.2 mm, ONE piece: {info['bars']} bars {info['bar_w']} mm wide, {info['gap']} mm "
                      f"gaps, on a {SPINE_H:.0f} mm centre spine, {info['wave_w']:.0f} mm long. Cut only. Customer "
                      "glues it on the panel."))


def foot_part():
    L, D, r = FOOT
    sh = G.rrect(L, D, r, -L / 2, -D / 2)
    for x in (-TAB_X, TAB_X):
        sh = sh.difference(G.rect(TAB_W + C, 3.2 + C, x - (TAB_W + C) / 2, SLOT_Y - (3.2 + C) / 2))
    return Part("foot", "walnut_6", sh, poses=[flat(0, 0, 0)],
                note=f"Walnut 6.4 mm, {L:.0f} x {D:.0f} mm, two {TAB_W + C:.2f} x {3.2 + C:.2f} mm through slots "
                     f"{SLOT_Y:.0f} mm behind the centre line. 4 felt pads under.")


# ------------------------------------------------------------------ render textures + proof
def _font(key, px):
    return ImageFont.truetype(G.FONTS[key], px)


def write_screen(hs, quote, date, px=8):
    """A voice-memo screen for the phone in the render: the same envelope, as the customer saw it."""
    uvdir = os.path.join(ROOT, "05_3D_Models", SLUG, "uv")
    os.makedirs(uvdir, exist_ok=True)
    W, H = 66 * px, 141 * px
    im = Image.new("RGB", (W, H), (18, 18, 20))
    d = ImageDraw.Draw(im)
    q, _ = caption_parts(quote, "", date)
    d.text((W / 2, 20 * px), (q.strip("“”") or "Voice memo"), fill=(236, 233, 228), font=_font("clean_bold", 6 * px),
           anchor="mm")
    d.text((W / 2, 27 * px), date, fill=(140, 140, 146), font=_font("clean", 3 * px), anchor="mm")
    n = len(hs)
    x0, x1, cy = 6 * px, W - 6 * px, 62 * px
    p = (x1 - x0) / n
    for i, h in enumerate(hs):
        hh = max(2, h / WAVE_H * 26 * px)
        x = x0 + i * p
        d.rounded_rectangle((x + p * 0.2, cy - hh / 2, x + p * 0.8, cy + hh / 2), radius=p * 0.3,
                            fill=(236, 233, 228) if i < n * 0.62 else (110, 110, 116))
    d.line((x0 + (x1 - x0) * 0.62, cy - 16 * px, x0 + (x1 - x0) * 0.62, cy + 16 * px), fill=(214, 88, 64), width=px // 2)
    d.text((W / 2, 86 * px), "0:01.36", fill=(236, 233, 228), font=_font("clean", 5 * px), anchor="mm")
    d.ellipse((W / 2 - 8 * px, 112 * px, W / 2 + 8 * px, 128 * px), outline=(236, 233, 228), width=px // 2)
    d.polygon([(W / 2 - 2.5 * px, 116 * px), (W / 2 - 2.5 * px, 124 * px), (W / 2 + 4.5 * px, 120 * px)],
              fill=(236, 233, 228))
    im.save(os.path.join(uvdir, "screen.png"))
    json.dump({"screen": "screen.png", "cpu": False},
              open(os.path.join(uvdir, "sw_post.json"), "w", encoding="utf-8"))


def write_proof(prod, path, scale=5):
    """The front of the finished piece: panel, caption, walnut wave."""
    pnl = [p for p in prod.parts if p.name == "panel"][0]
    wv = [p for p in prod.parts if p.name == "wave"][0]
    x0, y0, x1, y1 = pnl.shape.bounds
    m = 6
    W, H = int((x1 - x0 + 2 * m) * scale), int((y1 - y0 + 2 * m) * scale)
    im = Image.new("RGB", (W, H), (238, 236, 232))
    d = ImageDraw.Draw(im)

    def pts(ring):
        return [((x - x0 + m) * scale, (y1 - y + m) * scale) for x, y in ring.coords]

    def fill(g, col):
        for q in G.polys(g):
            d.polygon(pts(q.exterior), fill=col)
            for h in q.interiors:
                d.polygon(pts(h), fill=(238, 236, 232) if col != (238, 236, 232) else col)
    fill(pnl.shape, (226, 205, 168) if pnl.material == "maple_3" else (222, 200, 160))
    fill(pnl.engrave, (70, 45, 28))
    fill(wv.shape, (74, 50, 36))
    im.save(path)


# ------------------------------------------------------------------ cost
FELT_COST, GLUE_COST, BOX_COST = 0.60, 0.40, 4.50
PRICE = 99
MARKET = ("custom soundwave art on Etsy: flat engraved soundwave plaques $30-60; layered or 3D wood soundwave "
          "pieces with a stand $65-120")

TOUCH = [
    ("Customer uploads the clip (voice memo, voicemail, video sound; up to 10 s, any length is trimmed) and types the "
     "quote, names and date", "Customer",
     "Order form; a non-WAV file (m4a, mp3) is converted to WAV once (Audacity or ffmpeg) before the run"),
    ("Run the module with `--wav` (or `--csv` for the week); glance at the proof PNG and email it", "Andrew",
     "~2 min per order; the envelope is automatic. A noisy clip (music under the voice) may need a cleaner take"),
    ("Cut the walnut wave and foot; cut + engrave the maple panel", "Ponoko",
     "One vendor, one parcel: walnut and maple ply are Ponoko stock (birch option: panel from Pololu)"),
    ("Felt pads, glue sachet, kit box + card", "Hardware supplier / packer", "Drop-shipped"),
    ("Glue the wave on the panel over the guide marks, stand the panel in the foot", "Customer",
     "Wood glue, 20 min under a book"),
]


def notes_head(line, wood, rep, info):
    src = rep.get("source")
    return f"""Round 17 kit #212, built from the WRITTEN concept (no concept image, no Codex, no image API). The custom part is the product: their actual voice, as a walnut soundwave.

## How an order is made
1. **The customer sends** the audio clip (a voicemail, a first word, a vow, a song line; up to 10 s, anything longer is cut at 10 s after the leading silence), the quote to engrave ("I do."), the names and the date. Phone voice memos are .m4a: convert once to PCM WAV (Audacity "Export as WAV", or `ffmpeg -i clip.m4a clip.wav`).
2. **Run:** `python kit_soundwave_keepsake.py --wav clip.wav --quote "I do." --names "SAM & JORDAN" --date 06.14.2025 --order 1043` (or a CSV of the week's orders: `--csv orders.csv`, columns order_id, wav, seed, quote, names, date, wood, bars; example: `art/soundwave-keepsake/example_orders.csv`, output in `batch/example/`). The stdlib `wave` module reads the clip (8/16/24/32-bit, mono or stereo), silence under -30 dB is trimmed, the sound is split into {BARS_RANGE[0]}-{BARS_RANGE[1]} bars (default {BARS}), each bar's RMS goes on a {DB_RANGE:.0f} dB log scale with gamma {GAMMA} so quiet speech still reads, and the bars become one connected walnut piece on a {SPINE_H:.0f} mm spine (min bar {MIN_BAR_H:.0f} mm tall, >= {BAR_MIN_W} mm wide, gaps >= {GAP_MIN} mm). Out come per-order DXF/SVG files for the wave, panel and foot, a proof PNG of the front, and a manifest line.
3. **To the fabricator (Ponoko):** the wave (walnut 3.2, cut only), the panel (maple 3.2, cut + fill-engrave dark) and the foot (walnut 6.4, cut only).

**This order.** {src}. {info['bars']} bars, pitch {info['pitch']} mm (bar {info['bar_w']} / gap {info['gap']} mm), wave {info['wave_w']:.0f} mm long, {info['pieces']} piece. Caption "{line}".

**Construction.** Walnut wave glued raised (3.2 mm) on a {PW:.0f} x {PH:.0f} mm {wood} panel; two engraved 1.6 mm squares under the spine ends place it. The panel's two {TAB_W:.0f} mm tabs drop through a {FOOT[0]:.0f} x {FOOT[1]:.0f} mm walnut 6.4 foot; the slots sit {SLOT_Y:.0f} mm behind the centre, so the foot reaches further forward under the wave.

**Vendor split.** All Ponoko: walnut 3.2 (wave), maple ply 3.2 (panel, cut + engrave) and walnut 6.4 (foot): one vendor, one parcel. `--wood birch` moves the panel to Pololu birch (two vendors, two minimums). Felt pads and glue drop-shipped. Costing's rate table lists hardwood under its Pololu estimate; the money is the same estimate.

**Cut time is the cost.** The wave's outline is long (every bar is cut twice): about {info.get('cut_m', 0):.1f} m. A louder, denser clip costs a little more; the module reports the cost per order."""


def build(wav=None, seed=SEED, quote=QUOTE, names=NAMES, date=DATE, wood=WOOD, bars=BARS, price=PRICE,
          write_uv=True):
    if wood not in WOODS:
        raise ValueError(f"wood must be one of {tuple(WOODS)}")
    src_path = wav or sample_wav(seed)
    x, sr = read_wav(src_path)
    n, *_ = bar_layout(bars)
    levels, rep = envelope(x, sr, n)
    rep["source"] = (f"Customer clip {os.path.basename(wav)}: {rep['clip_s']} s file, {rep['sound_s']} s of sound"
                     + (f", cut to {rep['cut_to_s']:.0f} s" if rep.get("cut_to_s") else "")
                     if wav else f"Procedural two-word sample (\"I do.\", seed {seed}, {rep['sound_s']} s), "
                     f"written to art/{SLUG}/sample_{seed}.wav and read back through the --wav pipeline")
    g, info, hs = wave_geometry(levels, n)
    if info["pieces"] != 1:
        raise RuntimeError(f"wave is {info['pieces']} pieces, must be one")
    info["cut_m"] = g.boundary.length / 1000
    cap, line = caption_geom(quote, names, date)
    parts = [foot_part(), panel_part(cap, info["spine_ends"], wood, line), wave_part(g, info)]
    if write_uv:
        write_screen(hs, quote, date)
    H = TF + PH
    summary = (f"Soundwave keepsake, {FOOT[0]:.0f} x {FOOT[1]:.0f} x {H:.0f} mm ({FOOT[0] / 25.4:.1f} x "
               f"{FOOT[1] / 25.4:.1f} x {H / 25.4:.1f} in). Their own voice clip (a vow, a voicemail, a first word) "
               f"cut as a raised walnut soundwave of {info['bars']} bars in one piece, glued on a 10 x 4 in {wood} "
               f"panel engraved \"{line}\", standing in a slotted walnut foot.")
    assembly = [
        "Lay the panel flat, engraving up. Find the two tiny engraved squares on the centre line, one at each end.",
        "Spread a thin film of wood glue on the back of the walnut wave's centre spine and the middle of each bar "
        "(a toothpick works; keep it 2 mm away from the bar tips so nothing squeezes out). Lay the wave on the panel "
        "with the spine's two ends over the two squares.",
        "Cover with a sheet of paper and a heavy book for 20 minutes. Lift a corner of the paper early to wipe any "
        "squeeze-out with a damp cotton bud.",
        "Stick the 4 felt pads under the walnut foot, one near each corner.",
        "Push the panel's two tabs straight down into the foot's slots, wave to the front (the wider side of the "
        "foot), until the panel's bottom edge sits flat on the foot. A drop of glue in each slot makes it permanent.",
    ]
    prod = Product(SLUG, "Soundwave Keepsake", price, "wedding", summary, parts, camera="front_3q", priority=1,
                   hardware=["4 x self-adhesive felt pads 12 mm x 3 mm (under the foot)",
                             "Wood glue, small sachet (wave onto panel)"],
                   assembly=assembly, sample_text=line,
                   personalization=(
                       "WAV = the customer's audio clip (up to 10 s; converted to PCM .wav), or SEED for the "
                       "procedural sample; QUOTE (engraved in curly quotes), NAMES, DATE (caption "
                       "\"“QUOTE” — NAMES · DATE\", shrinks to fit ~200 mm), WOOD maple/birch, BARS 60-90. "
                       "CSV batch: python kit_soundwave_keepsake.py --csv orders.csv"))
    prod._hw_cost = FELT_COST + GLUE_COST
    hw_note = f"(felt ${FELT_COST:.2f}, glue sachet ${GLUE_COST:.2f}) "
    prod = XA.finish(prod, price, notes_head(line, wood, rep, info), TOUCH, box=BOX_COST, market=MARKET,
                     hw_note=hw_note)
    p50 = XA.price_for(prod, 0.5, 10, BOX_COST)
    prod.process_notes += (f"\n**Price.** ${price} (a guess at the Etsy market: {MARKET}); 50% at batch 10 would need "
                           f"${p50:.0f}.\n")
    prod._p50, prod._rep, prod._info = p50, rep, info
    return prod


@product
def soundwave_keepsake():
    return build()


# ------------------------------------------------------------------ per-order files + CSV batch
def write_order(prod, out):
    os.makedirs(out, exist_ok=True)
    for p in prod.parts:
        R.write_part_files(p, out, p.name, f"{SLUG} - {p.name} - {model.MATERIALS[p.material]['label']}")
    write_proof(prod, os.path.join(out, "front_proof.png"))


def run_csv(path, name=None):
    import csv
    rows = R.read_csv(path)
    bname = name or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(ROOT, "06_Production_Files", SLUG, "batch", bname)
    os.makedirs(out, exist_ok=True)
    man = []
    for i, r in enumerate(rows, 1):
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        wav = r.get("wav") or None
        if wav and not os.path.isabs(wav):
            wav = os.path.join(os.path.dirname(os.path.abspath(path)), wav)
        rec = {"row": i, "order_id": oid, "caption": "", "bars": "", "sound_s": "", "cut_m": "", "cost10": "",
               "status": ""}
        try:
            prod = build(wav, int(r.get("seed") or SEED), r.get("quote") or QUOTE, r.get("names") or NAMES,
                         r.get("date") or DATE, (r.get("wood") or WOOD).lower(), int(r.get("bars") or BARS),
                         write_uv=False)
            nm = R.tag(r.get("names") or NAMES)[:24]
            write_order(prod, os.path.join(out, f"{oid}_{nm}"))
            rep, info = prod._rep, prod._info
            rec.update(caption=prod.sample_text, bars=info["bars"], sound_s=rep["sound_s"],
                       cut_m=round(info["cut_m"], 2), cost10=round(prod._cost10, 2),
                       status="OK" if not rep.get("cut_to_s") else "OK (clip cut to 10 s)")
        except Exception as e:  # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:40]:8} {oid} {rec['caption']}")
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    print(f"-> {out}")
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Soundwave keepsake: per-order cut + engrave files from an audio clip")
    ap.add_argument("--wav", help="the customer's clip, PCM .wav (up to 10 s is used)")
    ap.add_argument("--seed", type=int, default=None, help="procedural two-word sample instead of a clip")
    ap.add_argument("--quote", default=QUOTE)
    ap.add_argument("--names", default=NAMES)
    ap.add_argument("--date", default=DATE)
    ap.add_argument("--wood", default=WOOD, choices=tuple(WOODS))
    ap.add_argument("--bars", type=int, default=BARS, help="60-90")
    ap.add_argument("--order", default=None, help="order id (output folder name)")
    ap.add_argument("--csv", help="columns order_id, wav, seed, quote, names, date, wood, bars")
    ap.add_argument("--batch", default=None, help="batch folder name for --csv")
    ap.add_argument("--cost", action="store_true", help="cost + margin of the default order")
    a = ap.parse_args()
    if a.csv:
        man = run_csv(a.csv, a.batch)
        sys.exit(0 if all(m["status"].startswith("OK") for m in man) else 1)
    elif a.cost:
        p = build(write_uv=False)
        print(f"price ${p.price}  cost@10 ${p._cost10:.2f}  margin {p._margin10 * 100:.1f}%  50% at ${p._p50:.0f}  "
              f"{p._info}")
    elif a.wav or a.seed is not None:
        p = build(a.wav, a.seed if a.seed is not None else SEED, a.quote, a.names, a.date, a.wood, a.bars,
                  write_uv=False)
        oid = R.tag(a.order or "") or "order"
        out = os.path.join(ROOT, "06_Production_Files", SLUG, "orders", f"{oid}_{R.tag(a.names)[:24]}")
        write_order(p, out)
        print(f"{p._rep}\n{p._info}\nprice ${p.price}  cost@10 ${p._cost10:.2f}  margin {p._margin10 * 100:.1f}%"
              f"\n-> {out}")
    else:
        ap.print_help()
