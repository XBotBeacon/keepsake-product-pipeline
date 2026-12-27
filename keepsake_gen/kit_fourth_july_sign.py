"""Profit kit (round 10, #98): birch porch sign, big waving stars and stripes UV-printed, "LAND OF THE FREE".
REBUILD 2026-10-29 (audit 98: "a small, stiff vertical flag with stripes as thin straight bars in the middle of
a big empty plank"). Old module: _replaced/kit_fourth_july_sign_pre_rebuild.py.

Concept: 09_Ideabook/concepts/round10/98-fourth-july-sign.png (round10/PROMPT.md concept 98).

ONE laser part, all at Pololu: a birch ply 6 mm plank 180 x 490 mm (fits the 305 x 508 mm sheet), cut to
shape, UV COLOUR PRINTED with a large waving flag that fills the top two thirds (union top-left, stripes
flowing in big S-waves to the fly at the bottom right, as in the concept), and ENGRAVED with the
personalised text under it. The flag print is one fixed UV layout (reused for every order, so the $50 setup
is per batch, not per sign); only the engraved text changes per order.

Flag art: traced Codex drawing art/fourth-july-sign/flag.png (black = red stripes + union with 50 star
holes) -> trace_art.py; the union is the shape with the star holes; white stripes = the flag silhouette.

Production: 06_Production_Files/fourth-july-sign/uv_print/ (300 dpi RGBA print file, exactly
the plank outline). Render texture: 05_3D_Models/fourth-july-sign/uv/.
Blender post-step (puts the print on the plank face, re-renders, re-exports the GLB):
  blender -b --factory-startup --python kit_fourth_july_sign.py -- --samples 64

Parameters: LINES (headline, 1-3 lines, default "LAND OF THE" / "FREE —") and FAMILY ("THE BAKERS").
World: sign leaning on a porch wall, front toward -Y, bottom at z = 0, mm.
"""
import os
import sys

SLUG = "fourth-july-sign"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
UV_TEX = os.path.join(ROOT, "05_3D_Models", SLUG, "uv")
UV_PROD = os.path.join(ROOT, "06_Production_Files", SLUG, "uv_print")
PART = "birch_plank"


# ------------------------------------------------------------------ Blender post-step
def _blender_uv():
    """Give the plank's wood slot the printed texture (planar map over the part outline), keep the engraving
    slot, re-render the preview, save the .blend and re-export the GLB."""
    import json
    import bpy
    sys.path.insert(0, HERE)
    import blender_build as BB   # parses --samples / --res after "--"
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    meta = json.load(open(os.path.join(UV_TEX, "uv_meta.json"), encoding="utf-8"))
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    prints = []
    for o in objs:
        base = o.name.split(".")[0]
        if base not in meta:
            continue
        info = meta[base]
        x0, y0, x1, y1 = [v * 0.001 for v in info["bounds"]]
        me = o.data
        while me.uv_layers:
            me.uv_layers.remove(me.uv_layers[0])
        uv = me.uv_layers.new(name="UVMap")
        for li, loop in enumerate(me.loops):
            co = me.vertices[loop.vertex_index].co
            uv.data[li].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
        m = bpy.data.materials.new(f"uvprint_{base}")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(os.path.join(UV_TEX, info["file"]), check_existing=True)
        gam = nt.nodes.new("ShaderNodeGamma")      # render only: the studio light washes prints out
        gam.inputs["Gamma"].default_value = 1.6
        nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
        nt.links.new(gam.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.55
        m.diffuse_color = (0.8, 0.7, 0.55, 1)
        prints.append((nt, tex, b))
        # replace only the wood slot(s); the engraving slot keeps its burn material
        for i, sm in enumerate(me.materials):
            if sm is not None and not sm.name.startswith("engrave"):
                me.materials[i] = m
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    for nt, tex, b in prints:     # GLB: true print colours straight from the texture
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"UVPRINT {SLUG}: {len(prints)} printed parts, GLB "
          f"{os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_uv()
        raise SystemExit(0)

# ------------------------------------------------------------------ generator side
import json  # noqa: E402

from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
from builders import upright  # noqa: E402
from geom import polys  # noqa: E402
from model import MATERIALS, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
from trace_art import art  # noqa: E402

LINES = ["LAND OF THE", "FREE —"]
FAMILY = "THE BAKERS"
FONT = "serif_bold"
PRICE = 109
PW, PH = 180.0, 490.0                    # plank (Pololu sheet 305 x 508; 508 itself leaves no margin)
FLAG_W = 160.0                           # flag width on the plank (height follows, ~339 mm)
FLAG_TOP = PH - 11.0
CAP = 14.0                               # engraved text cap height
HW_COST = 0.60       # ESTIMATE: sawtooth hanger + nails $0.30, 2 felt pads $0.10, care card $0.20
UVB = "birch_6_uv"
MATERIALS.setdefault(UVB, dict(
    t=6.0, label="Baltic birch ply 6 mm, UV colour printed + engraved (Pololu)", render="birch", laser=True))
tP = MATERIALS[UVB]["t"]

# UV print colours (sRGB): a slightly muted, rustic palette that sits well on birch
C_RED = (164, 36, 46)
C_BLUE = (30, 44, 86)
C_WHITE = (246, 242, 232)


def flag_shapes():
    """(red stripes, union with star holes, flag silhouette) in plank coordinates."""
    g = art("fourth-july-sign/flag", width=FLAG_W)
    x0, y0, x1, y1 = g.bounds
    from shapely import affinity
    g = affinity.translate(g, PW / 2 - (x0 + x1) / 2, FLAG_TOP - y1)
    ps = polys(g)
    union = max(ps, key=lambda p: len(p.interiors))
    stripes = unary_union([p for p in ps if p is not union])
    # white stripes: close each pair of neighbouring shapes with a large radius (fills the 8-12 mm white band
    # between them, leaves only a <1 mm bite at the band ends), then fill any enclosed holes
    filled = [type(union)(p.exterior) for p in ps]
    pieces = list(filled)
    for i in range(len(filled)):
        for j in range(i + 1, len(filled)):
            if filled[i].distance(filled[j]) < 26.0:
                pieces.append(unary_union([filled[i], filled[j]]).buffer(40.0, quad_segs=24).buffer(-40.0, quad_segs=24))
    sil = unary_union([type(union)(p.exterior) for p in polys(unary_union(pieces))])
    return stripes, union, sil


def engrave(lines=LINES, family=FAMILY):
    _, _, sil = flag_shapes()
    rows = list(lines) + [family]
    txt, bottom = G.text_lines([dict(t=s, font=FONT, cap=CAP, tracking=0.4, max_w=PW - 26.0) for s in rows],
                               PW / 2, sil.bounds[1] - 12.0, gap_scale=0.55)
    if txt.bounds[1] < 14.0:
        raise ValueError("text runs off the bottom - shorten LINES/FAMILY")
    return txt


def render_uv(path, px_mm, background=True):
    """Paint the print: flag silhouette white, red stripes, blue union with the stars left white.
    background=True adds a birch-grain backdrop (render texture); False leaves it transparent (print file)."""
    import numpy as np
    from PIL import Image, ImageDraw
    stripes, union, sil = flag_shapes()
    W, H = int(round(PW * px_mm)), int(round(PH * px_mm))

    def mask(g):
        m = Image.new("L", (W, H), 0)
        dr = ImageDraw.Draw(m)
        for p in polys(g):
            dr.polygon([(x * px_mm, (PH - y) * px_mm) for x, y in p.exterior.coords], fill=255)
            for r in p.interiors:
                dr.polygon([(x * px_mm, (PH - y) * px_mm) for x, y in r.coords], fill=0)
        return np.array(m) > 127

    img = np.zeros((H, W, 4), np.uint8)
    if background:
        rng = np.random.default_rng(7)
        yy = np.arange(H)[:, None] / px_mm
        xx = np.arange(W)[None, :] / px_mm
        wob = np.sin(yy * 0.05 + np.sin(xx * 0.9) * 0.3)
        grain = 0.5 + 0.5 * np.sin(xx * 1.7 + 3.0 * wob + rng.normal(0, 0.15, (H, W)))
        base = np.array((226, 196, 150), float)
        dark = np.array((205, 170, 120), float)
        col = base[None, None, :] * (1 - 0.35 * grain[..., None]) + dark * 0.35 * grain[..., None]
        img[..., :3] = col.clip(0, 255).astype(np.uint8)
        img[..., 3] = 255
    for g, c in ((sil, C_WHITE), (stripes, C_RED), (union, C_BLUE)):
        mk = mask(g)
        img[mk, :3] = c
        img[mk, 3] = 255
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(img if not background else img[..., :3]).save(path, dpi=(px_mm * 25.4, px_mm * 25.4))


def write_uv_files():
    fn = f"{PART}_tex.png"
    render_uv(os.path.join(UV_TEX, fn), 4.0, background=True)
    with open(os.path.join(UV_TEX, "uv_meta.json"), "w", encoding="utf-8") as f:
        json.dump({PART: dict(file=fn, bounds=[0.0, 0.0, PW, PH])}, f, indent=1)
    render_uv(os.path.join(UV_PROD, f"{PART}_flag_print_300dpi.png"), 300 / 25.4, background=False)


NOTES = (
    "Profit-designed round 10 kit. REBUILT 2026-10-29 (audit 98: small stiff flag in an empty plank). The flag "
    "is now a traced Codex drawing of the concept's flag (art/fourth-july-sign/flag.png -> trace_art.py): it "
    "fills the top two thirds of the plank, union top-left, stripes sweeping in big S-waves to the fly.\n\n"
    "**Colour instead of the concept's tone-on-tone engraving (rebuild instruction, 2026-10-29).** A plank-filling "
    "flag engraved by area would be ~85 sq in (~$85 of engraving). It is UV colour printed instead (red "
    "stripes, navy union, white stars and white stripes on birch, ~$8 of print + $50 setup per batch), and only "
    "the personalised text is engraved, so the print layout never changes. The concept shows a dark walnut "
    "plank with an engraved flag; this is a coloured flag on light birch, same layout.\n\n"
    "**Material.** The old kit was a bought 20 x 7 x 3/4 in walnut plank engraved by a trophy shop (bought "
    "finished blanks are no longer allowed, and 508 mm is a full bed). Now one Pololu birch 6 mm part, "
    "180 x 490 mm, cut + UV printed + engraved in one order. It is thinner than the concept's 3/4 in plank; a "
    "second glued birch layer for a 12 mm edge would add ~$19 and drop the margin to ~37%, so it is left out.\n\n"
)
COST_NOTE = "Price $109 (was $129) is a guess; personalised flag porch signs sell ~$45-120 on Etsy. Cost (ESTIMATE, COSTING.md method, batch of 10): birch 6 $5.46 + cut $13.14 + engraving 10.4 sq in $10.39 + UV print 0.44 sq ft $6.66 + UV setup $50/10 = $5.00 + hanger/pads/card $0.60 + large box $7 + card fee $3.46 = $51.72, **52.6% margin at $109** (old: $129 at 50.8% on a bought walnut plank). A single first order carries the whole $50 UV setup and Pololu's $25 minimum (11% margin): batch orders before July 4.\n\n"
FULFIL = (
    "**Vendor split.** Everything at Pololu (birch, cutting, UV print, engraving): one vendor, one order per "
    "batch. Hardware (sawtooth hanger, felt pads) from a supplier.\n\n"
    "**UV print file:** `uv_print/birch_plank_flag_print_300dpi.png` (RGBA, transparent outside the flag, "
    "exactly the 180 x 490 mm plank, top edge up). Register it to the plank outline in the SVG.\n\n"
    "Indoor / covered porch. A customer can brush 2 coats of clear spar urethane on for more weather "
    "resistance (recipe in the assembly steps).\n\n"
    "## Fulfilment / touch points\n\n"
    "| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut, UV-print the flag (fixed layout), engrave the names, pack with the hanger bag | Fabricator "
    "(Pololu) | Box ~520 x 210 mm. Batch orders to spread the $50 UV setup |\n"
    "| Hanger, pads | Hardware supplier | |\n"
    "| Optional spar urethane | Customer | Recipe on the card |\n"
    "| Per-order personalisation into the SVG | Andrew | A web order form that fills the parameters and "
    "re-runs `python run_kits.py fourth-july-sign` removes it |\n"
)


@product
def fourth_july_sign(lines=None, family=FAMILY, write_art=True):
    lines = lines or LINES
    stripes, union, sil = flag_shapes()
    if write_art:
        write_uv_files()
    plank = Part(PART, UVB, G.rrect(PW, PH, 3.0), engrave=engrave(lines, family), photo=sil,
                 poses=[upright(-PW / 2, tP, 0.0)],
                 note="Birch 6 mm plank: cut, UV colour print the flag (uv_print/ file, registered to this outline, "
                      "top edge up), then engrave the text (black fill).")
    comps = [Component("sawtooth_hanger", "box", (30.0, 1.0, 8.0), "brass", [Pose((-15.0, tP, PH - 25.0))])]
    summary = (f"Fourth of July porch sign, {PW:.0f} x {PH:.0f} x {tP:.0f} mm ({PW / 25.4:.1f} x {PH / 25.4:.1f} in): "
               "a birch plank UV colour printed with a large waving stars-and-stripes flag filling its top two "
               "thirds, engraved \"" + " ".join(lines) + f"\" / \"{family}\" below. Leans by the door or hangs on "
               "a sawtooth hanger.")
    prod = Product(
        SLUG, "Land of the Free Porch Sign", PRICE, "seasonal", summary, [plank], components=comps,
        camera="front_3q", stand="wall", lean=8.0, priority=1,
        hardware=["1 x sawtooth hanger with nails (optional, for hanging)", "2 x felt pads (for leaning on a wall)"],
        assembly=["Stick the two felt pads on the back near the top so it does not mark the wall, and lean it by "
                  "the door - or tap the sawtooth hanger into the back, centred near the top, and hang it.",
                  "For a covered porch only. For more weather resistance, brush on 2 coats of clear spar "
                  "urethane (front, back and edges) before use."],
        sample_text=" / ".join(lines) + f" / {family}",
        personalization="LINES (1-3 headline lines, up to ~12 characters each; default LAND OF THE / FREE —) and "
                        "FAMILY (up to ~12 characters, e.g. THE BAKERS). The flag print never changes.",
        process_notes=NOTES + COST_NOTE + FULFIL,
    )
    prod._hw_cost = HW_COST
    prod._uv_sqft = sil.area / 92903.04
    prod._max_mm = PH
    return prod
