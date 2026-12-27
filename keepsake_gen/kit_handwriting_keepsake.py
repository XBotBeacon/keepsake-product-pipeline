"""Round 16 kit (#210): handwriting keepsake, "In their handwriting".

Concept (09_Ideabook/concepts/round16/PROMPT.md #210, written, no image): a short handwritten note from a loved one,
traced from a photo of a card, recipe or letter, engraved at true size, darkly and crisply, on a maple panel of about
8 x 5 in that stands in a walnut frame-foot. A small engraved line along the bottom edge reads
"IN HER WORDS — ROSE ALVAREZ, 1951–2024". Quiet and warm: no clip art, plenty of negative space.

  panel   Maple hardwood ply 3.2 mm (Ponoko), 203 x 127 mm (8 x 5 in), 3 mm corner radius, two 40 mm tabs under
          the bottom edge. Front: the handwriting fill-engraved dark at true size (strokes >= MIN_STROKE mm, checked),
          and the dedication line in Josefin SemiBold caps along the bottom edge.
  rail    Walnut 6.4 mm (Ponoko), 220 x 24 mm: the upper step of the frame-foot, two through slots for the tabs.
  base    Walnut 6.4 mm (Ponoko), 236 x 56 mm: the lower step. The rail is glued on it (customer, wood glue, a
          stepped walnut plinth that frames the panel's bottom edge). 4 felt pads.

THE CUSTOM INPUT IS THE PRODUCT (handwriting_ink.py):
  --art photo.jpg   the customer's photo/scan of the note -> paper light flattened, Otsu threshold, cropped, scaled
                    to the note's TRUE width (--true-width, measured by the customer with a ruler; else fitted to the
                    panel), specks dropped, thickened until every stroke passes the min-stroke check, contoured.
  --text "a/b/c"    no photo: the drawn sample handwriting ("/" breaks lines). Built from Sacramento's centre line,
                    bent by a smooth warp field and re-inked with a pressure-varying nib (see handwriting_ink.py).
Fields: NAME, YEARS, DEDICATION ("IN HER WORDS"), WOOD (maple / birch), TRUE_WIDTH, SEED.

    python kit_handwriting_keepsake.py --art card.jpg --true-width 140 --name "ROSE ALVAREZ" --years 1951-2024
    python kit_handwriting_keepsake.py --csv orders.csv [--batch name]
        columns: order_id, art, text, true_width, name, years, dedication, wood, seed
    python kit_handwriting_keepsake.py --cost

Blender (studio build, then this module re-dresses the scene: a sideboard, a wall, the paper card beside it):
    blender -b --factory-startup --python blender_build.py -- --no-render handwriting-keepsake
    blender -b --factory-startup --python kit_handwriting_keepsake.py -- --samples 64 handwriting-keepsake
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "handwriting-keepsake"


# ================================================================== Blender side
def _blender_main():
    import bpy
    import bmesh
    import json
    from mathutils import Vector
    import blender_build as BB
    for slug in BB.slugs:
        out = os.path.join(BB.MODELS, slug)
        meta = json.load(open(os.path.join(out, "uv", "hk_post.json"), encoding="utf-8"))
        bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
        BB.setup_render()
        sc = bpy.context.scene
        if meta.get("cpu"):
            sc.cycles.device = "CPU"
        root = bpy.data.objects[slug]
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        # engraving: a deep, slightly warm burn, matte (reads dark at a glance)
        for o in objs:
            for s in o.material_slots:
                m = s.material
                if m and m.name.startswith("engrave_burn_dark"):
                    b = m.node_tree.nodes.get("Principled BSDF")
                    b.inputs["Base Color"].default_value = (0.028, 0.016, 0.010, 1)
                    b.inputs["Roughness"].default_value = 0.95
        bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        for nm in ("_backdrop",):
            ob = bpy.data.objects.get(nm)
            if ob is not None:
                bpy.data.objects.remove(ob)

        def slab(name, size, loc, mat, rot=0.0):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
            me2 = bpy.data.meshes.new(name)
            bm.to_mesh(me2)
            bm.free()
            ob = bpy.data.objects.new(name, me2)
            sc.collection.objects.link(ob)
            ob.location = Vector(loc)
            ob.rotation_euler = (0, 0, math.radians(rot))
            ob.data.materials.append(mat)
            return ob
        z0 = lo.z
        # a pale oak sideboard top and a warm plaster wall
        top = BB.wood("hk_sideboard", (0.56, 0.42, 0.27), (0.42, 0.30, 0.18), scale=1.0, rough=0.5, coat=0.05)  # oak
        slab("_sideboard", (1.6, 0.9, 0.03), (0.05, -0.12, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("hk_wall", (0.30, 0.33, 0.27), rough=0.95)                      # muted sage plaster
        slab("_wall", (2.4, 0.02, 1.4), (0.05, hi.y + 0.16, z0 + 0.6), wall)
        # the original card, lying on the sideboard in front-right, a little askew
        cw, ch = meta["card"]["size_mm"][0] / 1000, meta["card"]["size_mm"][1] / 1000
        bpy.ops.mesh.primitive_plane_add(size=1.0)
        card = bpy.context.active_object
        card.name = "_card_original"
        card.scale = (cw, ch, 1)
        card.location = (hi.x + cw * 0.38, lo.y - ch * 0.42, z0 + 0.0004)
        card.rotation_euler = (0, 0, math.radians(-9))
        pm = bpy.data.materials.new("hk_card")
        pm.use_nodes = True
        pnt = pm.node_tree
        pb = pnt.nodes.get("Principled BSDF")
        ptex = pnt.nodes.new("ShaderNodeTexImage")
        ptex.image = bpy.data.images.load(os.path.join(out, "uv", meta["card"]["file"]), check_existing=True)
        pnt.links.new(ptex.outputs["Color"], pb.inputs["Base Color"])
        pb.inputs["Roughness"].default_value = 0.8
        card.data.materials.append(pm)
        # soft window light from the left
        L = bpy.data.lights.new("_window", "AREA")
        L.energy = 30.0
        L.size = 1.2
        L.color = (1.0, 0.95, 0.88)
        wo = bpy.data.objects.new("_window", L)
        sc.collection.objects.link(wo)
        wo.location = (lo.x - 1.0, lo.y - 0.6, z0 + 0.9)
        wo.rotation_euler = (Vector((0, 0, z0 + 0.05)) - wo.location).to_track_quat("-Z", "Y").to_euler()
        for nm in ("_key", "_fill", "_rim"):
            lo_ = bpy.data.objects.get(nm)
            if lo_ is not None and nm == "_rim":
                lo_.data.energy *= 0.6
        cam = sc.camera
        right = card.location.x + cw * 0.5
        tgt = Vector(((lo.x + right) / 2 - 0.012, (lo.y + hi.y) / 2 - 0.05, z0 + (hi.z - z0) * 0.36))
        az, el = math.radians(-12), math.radians(12)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 60
        span = (right - lo.x) * 1.08
        dist = span * 0.5 / (cam.data.sensor_width / 2 / cam.data.lens)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.view_settings.exposure = -0.6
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

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import handwriting_ink as HW  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from builders import flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Product  # noqa: E402
from products import product  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ART = os.path.join(HERE, "art", SLUG)

# ------------------------------------------------------------------ personalisation (defaults = the concept)
TEXT = "Love you more than / all the stars. / — Mom"
NAME, YEARS, DEDICATION = "ROSE ALVAREZ", "1951–2024", "IN HER WORDS"
WOOD = "maple"
SEED = 7
WOODS = {"maple": "maple_3", "birch": "birch_3"}

# ------------------------------------------------------------------ dimensions (mm)
C = SLOT_CLEARANCE
PW, PH, PR = 203.2, 127.0, 3.0          # panel 8 x 5 in
TAB_W, TAB_X = 40.0, 58.0               # two tabs, centres at +-TAB_X
TF = 6.4                                # walnut thickness
TAB_D = TF - 0.4
RAIL = (220.0, 24.0, 5.0)               # length, depth, corner radius
BASE = (236.0, 56.0, 8.0)
RAIL_Y = 4.0                            # rail centre behind the base centre (more step in front)
NOTE_BOX = (166.0, 78.0)                # the handwriting must fit this box on the panel
NOTE_CY = 70.0                          # its centre height on the panel
LINE_CAP, LINE_Y = 4.0, 11.0            # dedication caps / baseline
MIN_STROKE = 0.8                        # every engraved stroke at least this wide (opening check)
LINE_STEM = 0.85                        # dedication caps thickened to this stem
SAMPLE_CAP = 17.0                       # the drawn sample's Sacramento cap height (sets its true size)


def dedication_line(name=NAME, years=YEARS, dedication=DEDICATION):
    s = dedication.upper().strip()
    if name:
        s += f" — {name.upper().strip()}"
    if years:
        s += f", {years.replace('-', '–')}"
    return s


# ------------------------------------------------------------------ the note
def _cache_path(key):
    os.makedirs(os.path.join(ART, "cache"), exist_ok=True)
    return os.path.join(ART, "cache", key + ".json")


def _geom_to_json(g):
    return [{"o": [list(c) for c in p.exterior.coords], "h": [[list(c) for c in r.coords] for r in p.interiors]}
            for p in G.polys(g)]


def _geom_from_json(d):
    from shapely.geometry import Polygon
    return unary_union([Polygon(p["o"], p["h"]) for p in d]).buffer(0)


def note_geometry(text=TEXT, art=None, true_width=None, seed=SEED):
    """(geometry centred on (0, 0) in mm, report). Cached per input (the sample takes a few seconds)."""
    import hashlib
    if art:
        st = os.stat(art)
        key = hashlib.md5(f"art|{os.path.abspath(art)}|{st.st_mtime}|{true_width}|{MIN_STROKE}|"
                          f"{os.path.getmtime(HW.__file__)}".encode()).hexdigest()[:16]
    else:
        key = hashlib.md5(f"text|{text}|{seed}|{SAMPLE_CAP}|{os.path.getmtime(HW.__file__)}".encode()).hexdigest()[:16]
    cp = _cache_path(key)
    if os.path.exists(cp):
        d = json.load(open(cp, encoding="utf-8"))
        return _geom_from_json(d["g"]), d["rep"]
    if art:
        w = true_width or NOTE_BOX[0]
        g, rep = HW.trace_note(art, width_mm=w, min_w=MIN_STROKE)
        x0, y0, x1, y1 = g.bounds
        k = min(1.0, NOTE_BOX[0] / (x1 - x0), NOTE_BOX[1] / (y1 - y0))
        if k < 0.995:          # too big for the panel: re-trace smaller so the stroke check runs at final size
            g, rep = HW.trace_note(art, width_mm=w * k * 0.99, min_w=MIN_STROKE)
            rep["shrunk_from_true_width"] = round(k, 3)
        rep["source"] = "customer photo"
    else:
        lines = [s.strip() for s in text.split("/")]
        indents = _indents(lines)
        g, _ = HW.draw_note(lines, cap=SAMPLE_CAP, seed=seed, indents=indents)
        rep = {"source": "drawn sample (Sacramento centre line, warped, pressure nib)", "seed": seed}
    x0, y0, x1, y1 = g.bounds
    g = affinity.translate(g, -(x0 + x1) / 2, -(y0 + y1) / 2)
    # fit the panel's note box (never enlarge: true size unless it does not fit)
    k = min(1.0, NOTE_BOX[0] / (x1 - x0), NOTE_BOX[1] / (y1 - y0))
    if k < 1.0:
        g = affinity.scale(g, k, k, origin=(0, 0))
    rep["scale_to_fit"] = round(k, 3)
    rep["size_mm"] = [round((x1 - x0) * k, 1), round((y1 - y0) * k, 1)]
    rep["stroke_loss"] = round(HW.geom_stroke_loss(g, MIN_STROKE), 4)
    json.dump({"g": _geom_to_json(g), "rep": rep}, open(cp, "w", encoding="utf-8"))
    return g, rep


def _indents(lines):
    """Left-aligned like a real note; a sign-off line ("— Mom") drifts to the right."""
    out = []
    for i, ln in enumerate(lines):
        if ln.startswith(("—", "–", "-", "~")) or (i == len(lines) - 1 and len(ln) <= 10 and len(lines) > 1):
            out.append(4.4)
        else:
            out.append([0.0, 0.5, 0.25, 0.7][i % 4])
    return out


# ------------------------------------------------------------------ parts
def panel_shape():
    body = G.rrect(PW, PH, PR, -PW / 2, 0.0)
    tabs = [G.rect(TAB_W, TAB_D + 0.6, x - TAB_W / 2, -TAB_D) for x in (-TAB_X, TAB_X)]
    return unary_union([body] + tabs).buffer(0)


def line_geom(line):
    g = G.text(line, "engrave_sans", LINE_CAP, 0, LINE_Y, "center", tracking=0.9, max_w=PW - 30)
    stem = 0.16 * LINE_CAP                      # Josefin SemiBold stem ~0.16 x cap
    if stem < LINE_STEM:
        g = g.buffer((LINE_STEM - stem) / 2, quad_segs=4)
    return g


def panel_part(note, line, wood):
    shape = panel_shape()
    g = affinity.translate(note, 0, NOTE_CY)
    eng = unary_union([g, line_geom(line)])
    yb = RAIL_Y + 3.2 / 2                       # panel's back face (centred on the rail)
    p = Part("panel", WOODS[wood], shape, engrave=eng, poses=[upright(0, yb, 2 * TF)],
             engrave_render="eng_dark",
             note=(f"{'Maple' if wood == 'maple' else 'Birch'} 3.2 mm, {PW:.1f} x {PH:.0f} mm, two {TAB_W:.0f} x "
                   f"{TAB_D:.1f} mm tabs. FRONT: handwriting fill-engraved DARK (slow speed / high power, one pass, "
                   f"strokes >= {MIN_STROKE} mm), dedication line \"{line}\" ({LINE_CAP:.0f} mm caps)."))
    return p


def rail_part():
    L, D, r = RAIL
    sh = G.rrect(L, D, r, -L / 2, -D / 2)
    for x in (-TAB_X, TAB_X):
        sh = sh.difference(G.rect(TAB_W + C, 3.2 + C, x - (TAB_W + C) / 2, -(3.2 + C) / 2))
    return Part("rail", "walnut_6", sh, poses=[flat(0, RAIL_Y, TF)],
                note=f"Walnut 6.4 mm, {L:.0f} x {D:.0f} mm, two {TAB_W + C:.2f} x {3.2 + C:.2f} mm through slots. "
                     "Upper step of the frame-foot; glue on the base.")


def base_part():
    L, D, r = BASE
    return Part("base", "walnut_6", G.rrect(L, D, r, -L / 2, -D / 2), poses=[flat(0, 0, 0)],
                note=f"Walnut 6.4 mm, {L:.0f} x {D:.0f} mm, plain. Lower step of the frame-foot; 4 felt pads under.")


# ------------------------------------------------------------------ card texture for the render
def write_card(note, card=(178.0, 127.0), px_mm=10.0, seed=3):
    """The 'original' note card for the render: the same handwriting at the same (true) size, blue-black
    ballpoint on a cream card with faint paper tooth."""
    uvdir = os.path.join(ROOT, "05_3D_Models", SLUG, "uv")
    os.makedirs(uvdir, exist_ok=True)
    W, H = int(card[0] * px_mm), int(card[1] * px_mm)
    rng = np.random.default_rng(seed)
    paper = np.ones((H, W, 3), np.float32) * np.array([0.955, 0.935, 0.885], np.float32)
    tooth = HW.ndi.gaussian_filter(rng.standard_normal((H, W)), 1.2) * 0.012
    paper += tooth[..., None]
    g = affinity.translate(note, card[0] / 2, card[1] / 2 + 2.0)
    m, (x0, ytop) = HW.rasterize(g, px_mm, pad=0.0)
    m = HW.ndi.gaussian_filter(m.astype(np.float32), 0.6)
    ox, oy = int(round(x0 * px_mm)), int(round((card[1] - ytop) * px_mm))
    ink = np.zeros((H, W), np.float32)
    hh, ww = m.shape
    ys, xs = slice(max(oy, 0), min(oy + hh, H)), slice(max(ox, 0), min(ox + ww, W))
    ink[ys, xs] = m[ys.start - oy:ys.stop - oy, xs.start - ox:xs.stop - ox]
    inkc = np.array([0.04, 0.05, 0.14], np.float32)
    var = 0.85 + 0.15 * HW._smooth_noise((H, W), 60, rng)[..., None]
    img = paper * (1 - ink[..., None] * 0.97 * var) + inkc * ink[..., None] * 0.97 * var
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(os.path.join(uvdir, "card.png"))
    json.dump({"card": {"file": "card.png", "size_mm": list(card)}, "cpu": False},
              open(os.path.join(uvdir, "hk_post.json"), "w", encoding="utf-8"))


# ------------------------------------------------------------------ cost
FELT_COST, BOX_COST = 0.60, 4.50
PRICE = 85
MARKET = ("custom handwriting keepsakes on Etsy: engraved handwriting plaques and signs sell for about $35-90; "
          "memorial pieces with a stand at the upper end")

TOUCH = [
    ("Customer uploads a phone photo or scan of the note (flat, in daylight, the whole note in frame), measures its "
     "width with a ruler, and types name / years / dedication", "Customer",
     "Order form; a photo under ~150 dpi at true size is flagged in the proof"),
    ("Run the module with `--art` (or `--csv` for the week); glance at the proof and email it", "Andrew",
     "~2 min per order: the trace is automatic; only a messy photo needs a crop or a re-shoot request"),
    ("Cut + engrave the maple panel; cut the walnut rail and base", "Ponoko",
     "One vendor, one parcel: maple ply, walnut and engraving are all Ponoko stock (birch option: Pololu)"),
    ("Felt pads, kit box + card", "Hardware supplier / packer", "Drop-shipped"),
    ("Glue the rail on the base, stand the panel in its slots", "Customer", "Wood glue, 10 min clamp with books"),
]


def notes_head(line, wood, rep, note):
    x0, y0, x1, y1 = note.bounds
    src = rep.get("source")
    trace = (f"Traced from the customer's photo: threshold {rep.get('threshold')}, source "
             f"{rep.get('source_dpi_at_size')} dpi at true size, thickened {rep.get('thickened_mm')} mm."
             if rep.get("threshold") is not None else
             f"Drawn sample ({src}, seed {rep.get('seed')}).")
    return f"""Round 16 kit #210, built from the WRITTEN concept (no concept image, no Codex, no image API). The custom part is the product: the loved one's own handwriting.

## How an order is made
1. **The customer sends** one phone photo or scan of the note (a card, recipe, letter; dark ink on light paper, flat, whole note in frame), the note's width in mm measured with a ruler (for true size; optional), the name, the years and the dedication line ("IN HER WORDS", "IN HIS WORDS", "IN DAD'S WORDS"...).
2. **Run:** `python kit_handwriting_keepsake.py --art note.jpg --true-width 140 --name "ROSE ALVAREZ" --years 1951-2024 --order 1043` (or put the week's orders in a CSV and run `--csv orders.csv`). The trace (handwriting_ink.trace_note) divides out the paper's uneven light, thresholds the ink (Otsu), crops to it, scales it to the true width (never enlarged; shrunk only if it does not fit the {NOTE_BOX[0]:.0f} x {NOTE_BOX[1]:.0f} mm note area), drops specks under 0.6 mm², and thickens the ink until every stroke is at least {MIN_STROKE} mm (morphological opening check: < 2 % of the ink may be thinner). Out come per-order DXF/SVG files for the panel (CUT + ENGRAVE layers), the rail and the base, a proof PNG and a manifest line with the dpi and stroke check.
3. **To the fabricator:** the panel file (cut + fill-engrave, dark setting) and the two walnut parts. Everything is Ponoko stock.

**This order.** {trace} Note {x1 - x0:.0f} x {y1 - y0:.0f} mm on a {PW:.0f} x {PH:.0f} mm {wood} panel, dedication "{line}". Min-stroke check: {rep.get('stroke_loss', 0) * 100:.2f} % of the ink thinner than {MIN_STROKE} mm (limit 2 %).

**Construction.** Panel: {wood} 3.2 mm, fill-engraved on the front, two {TAB_W:.0f} mm tabs. Frame-foot: a stepped walnut plinth, a {RAIL[0]:.0f} x {RAIL[1]:.0f} mm rail (two slots) glued by the customer on a {BASE[0]:.0f} x {BASE[1]:.0f} mm base; the tabs pass through the rail and rest on the base, so the panel's bottom edge sits on the rail like a picture on a ledge.

**Vendor split.** All Ponoko: the maple panel (cut + engrave) and both walnut parts, so one vendor and one parcel. (Pololu has no maple or walnut; `--wood birch` moves the panel to Pololu birch, but the walnut still comes from Ponoko.) Confirm Ponoko's 3.2 mm maple ply stock and its darkest engrave setting with a test cut. Felt pads drop-shipped.

**Engraving.** Dark, crisp fill engraving is the whole product: the drawn strokes run {MIN_STROKE}-2.1 mm (no hairlines), the dedication caps are thickened to a {LINE_STEM} mm stem. Maple engraves a deep, even brown; ask for a single slow raster pass, no masking residue."""


def build(text=TEXT, art=None, true_width=None, name=NAME, years=YEARS, dedication=DEDICATION, wood=WOOD,
          seed=SEED, price=PRICE, write_uv=True):
    if wood not in WOODS:
        raise ValueError(f"wood must be one of {tuple(WOODS)}")
    line = dedication_line(name, years, dedication)
    note, rep = note_geometry(text, art, true_width, seed)
    panel = panel_part(note, line, wood)
    parts = [base_part(), rail_part(), panel]
    if write_uv:
        write_card(note)
    H = 2 * TF + PH
    summary = (f"Handwriting keepsake, {BASE[0]:.0f} x {BASE[1]:.0f} x {H:.0f} mm ({BASE[0] / 25.4:.1f} x "
               f"{BASE[1] / 25.4:.1f} x {H / 25.4:.1f} in). A loved one's handwritten note, traced from a photo of "
               f"their card, recipe or letter, fill-engraved dark at true size on an 8 x 5 in {wood} panel that "
               f"stands in a stepped walnut frame-foot; \"{line}\" engraved small along the bottom edge.")
    assembly = [
        "Spread a thin line of wood glue on the underside of the narrow walnut rail, centre it on the wide walnut "
        "base with the slots running along the length (about 12 mm of base shows in front, 8 mm at the back), "
        "and weigh it down with a few books for 10 minutes. Wipe off any squeeze-out with a damp cloth.",
        "Stick the 4 felt pads under the base, one near each corner.",
        "Peel any masking from the panel. Push its two tabs straight down into the rail's slots, engraving to "
        "the front, until the panel's bottom edge sits flat on the rail.",
        "Dust with a dry soft cloth. Keep out of strong direct sun so the maple does not darken unevenly.",
    ]
    prod = Product(SLUG, "Handwriting Keepsake", price, "memorial", summary, parts, camera="front_3q", priority=1,
                   hardware=["4 x self-adhesive felt pads 12 mm x 3 mm (under the base)",
                             "Wood glue, small bottle or sachet (rail onto base)"],
                   assembly=assembly, sample_text=f"{text}  |  {line}",
                   personalization=(
                       "ART = 1 photo or scan of the handwritten note (dark ink, flat, daylight, whole note in frame) "
                       "+ its TRUE_WIDTH in mm (optional; else fitted), or TEXT for the drawn sample; NAME, YEARS, "
                       "DEDICATION (engraved \"DEDICATION — NAME, YEARS\", ~44 characters max), WOOD maple/birch. "
                       "CSV batch: python kit_handwriting_keepsake.py --csv orders.csv"))
    prod._hw_cost = FELT_COST + 0.40
    hw_note = f"(felt ${FELT_COST:.2f}, glue sachet $0.40) "
    prod = XA.finish(prod, price, notes_head(line, wood, rep, note), TOUCH, box=BOX_COST, market=MARKET,
                     hw_note=hw_note)
    p50 = XA.price_for(prod, 0.5, 10, BOX_COST)
    prod.process_notes += (f"\n**Price.** ${price} (a guess at the Etsy market: {MARKET}); 50% at batch 10 would need "
                           f"${p50:.0f}. Engraving is billed by area, so a long letter costs more: the module "
                           f"reports the cost per order.\n")
    prod._p50, prod._rep, prod._note = p50, rep, note
    return prod


@product
def handwriting_keepsake():
    return build()


# ------------------------------------------------------------------ per-order files + CSV batch
def write_order(prod, out):
    os.makedirs(out, exist_ok=True)
    for p in prod.parts:
        R.write_part_files(p, out, p.name, f"{SLUG} - {p.name} - {model.MATERIALS[p.material]['label']}")
    # proof: the panel as it will look
    panel = [p for p in prod.parts if p.name == "panel"][0]
    m, _ = HW.rasterize(panel.shape, 6.0, pad=3.0)
    e, _ = HW.rasterize(panel.engrave, 6.0, pad=3.0 + 0.0)
    img = np.ones(m.shape + (3,), np.float32) * 0.93
    img[m] = (0.86, 0.74, 0.56)
    ex0 = panel.engrave.bounds
    sx0 = panel.shape.bounds
    ox, oy = int(round((ex0[0] - sx0[0]) * 6.0)), int(round((sx0[3] - ex0[3]) * 6.0))
    hh, ww = e.shape
    sub = img[oy:oy + hh, ox:ox + ww]
    sub[e[:sub.shape[0], :sub.shape[1]]] = (0.18, 0.10, 0.06)
    Image.fromarray((img * 255).astype(np.uint8)).save(os.path.join(out, "panel_proof.png"))


def run_csv(path, name=None):
    import csv
    rows = R.read_csv(path)
    bname = name or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(ROOT, "06_Production_Files", SLUG, "batch", bname)
    os.makedirs(out, exist_ok=True)
    man = []
    for i, r in enumerate(rows, 1):
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        art = r.get("art") or None
        if art and not os.path.isabs(art):
            art = os.path.join(os.path.dirname(os.path.abspath(path)), art)
        rec = {"row": i, "order_id": oid, "line": "", "note_mm": "", "dpi": "", "stroke_loss": "", "cost10": "",
               "status": ""}
        try:
            tw = float(r["true_width"]) if r.get("true_width") else None
            prod = build(r.get("text") or TEXT, art, tw, r.get("name") or NAME, r.get("years") or YEARS,
                         r.get("dedication") or DEDICATION, (r.get("wood") or WOOD).lower(),
                         int(r.get("seed") or SEED), write_uv=False)
            nm = R.tag(r.get("name") or NAME)[:24]
            write_order(prod, os.path.join(out, f"{oid}_{nm}"))
            rep = prod._rep
            ok = rep.get("stroke_loss", 0) <= 0.02 and (rep.get("source_dpi_at_size") or 999) >= 150
            rec.update(line=prod.sample_text.split("|")[-1].strip(), note_mm="x".join(map(str, rep["size_mm"])),
                       dpi=rep.get("source_dpi_at_size", ""), stroke_loss=rep.get("stroke_loss"),
                       cost10=round(prod._cost10, 2), status="OK" if ok else "CHECK: low-res photo or thin strokes")
        except Exception as e:  # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:40]:8} {oid} {rec['line']}")
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    print(f"-> {out}")
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Handwriting keepsake: per-order cut + engrave files")
    ap.add_argument("--art", help="photo/scan of the handwritten note")
    ap.add_argument("--text", help='drawn sample text, "/" between lines')
    ap.add_argument("--true-width", type=float, help="the note's real width in mm (true size)")
    ap.add_argument("--name", default=NAME)
    ap.add_argument("--years", default=YEARS)
    ap.add_argument("--dedication", default=DEDICATION)
    ap.add_argument("--wood", default=WOOD, choices=tuple(WOODS))
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--order", default=None, help="order id (output folder name)")
    ap.add_argument("--csv", help="columns order_id, art, text, true_width, name, years, dedication, wood, seed")
    ap.add_argument("--batch", default=None, help="batch folder name for --csv")
    ap.add_argument("--cost", action="store_true", help="cost + margin of the default order")
    a = ap.parse_args()
    if a.csv:
        man = run_csv(a.csv, a.batch)
        sys.exit(0 if all(m["status"] == "OK" for m in man) else 1)
    elif a.cost:
        p = build(write_uv=False)
        print(f"price ${p.price}  cost@10 ${p._cost10:.2f}  margin {p._margin10 * 100:.1f}%  50% at ${p._p50:.0f}")
    elif a.art or a.text:
        p = build(a.text or TEXT, a.art, a.true_width, a.name, a.years, a.dedication, a.wood, a.seed,
                  write_uv=False)
        oid = R.tag(a.order or "") or "order"
        out = os.path.join(ROOT, "06_Production_Files", SLUG, "orders", f"{oid}_{R.tag(a.name)[:24]}")
        write_order(p, out)
        print(f"{p._rep}\nprice ${p.price}  cost@10 ${p._cost10:.2f}  margin {p._margin10 * 100:.1f}%\n-> {out}")
    else:
        ap.print_help()
