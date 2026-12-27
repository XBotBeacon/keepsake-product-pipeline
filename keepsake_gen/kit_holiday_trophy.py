"""Advanced flat-pack kit: holiday tournament trophy ("UGLY SWEATER 5K — 2026 CHAMPION").

Concept: 09_Ideabook/concepts/round8/75-holiday-trophy.png (round8/PROMPT.md concept 75).

Build (world Z up, -Y toward the viewer, mm, base centred on the origin):
  base   stepped walnut laminate, bottom to top: plinth layer, step layer, 5 middle-block layers
         (the gold plate is glued on the middle block's front face), top step. The top step and
         the top 2 middle layers carry the slot for the cup's tab and 2 holes for brass posts.
  cup    one walnut 3.2 mm "spine" (backer) (ornament disc + 2 handles + ornament cap + hanging loop + flared
         stem + tab) stands in the base slot. On its front face: a gold mirror disc and a red
         acrylic disc (engraved snowflake + ugly-sweater bands), a gold mirror ornament cap with
         loop, and a gold stem trim under a walnut stem front.
Every engraving is on the TOP face of its sheet (front face once assembled); nothing is mirrored.
Plate text is a parameter: holiday_trophy(plate_text="...").

FIX 2026-10-29 (09_Ideabook/audit/AUDIT_2.md #71; old module _replaced/kit_holiday_trophy_pre_fix.py):
red 6 mm acrylic (not a stock colour) -> Ponoko stock red 3 mm on the walnut backer; cup spine and stem
front walnut 6.4 -> 3.2; two-tone laminate plate -> gold mirror acrylic (drops a third source; whole kit
is one Ponoko order); base footprint ~8% smaller; red-disc engraving split into separate blocks.
Blender post-step (deep glossy red instead of the shared matte 'burgundy_photo' pink):
  blender -b --factory-startup --python kit_holiday_trophy.py
"""
import math
import os
import sys

SLUG = "holiday-trophy"
HERE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------------ Blender post-step
def _blender_red():
    """The shared 'burgundy_photo' render key is a matte paint and reads pink under the studio lights.
    Make the red ornament a deep glossy red (cast acrylic), re-render, save and re-export the GLB."""
    import bpy
    sys.path.insert(0, HERE)
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    n = 0
    for m in bpy.data.materials:
        if m.name.startswith("burgundy_paint") and m.use_nodes:
            b = m.node_tree.nodes.get("Principled BSDF")
            b.inputs["Base Color"].default_value = (0.16, 0.004, 0.008, 1.0)
            b.inputs["Roughness"].default_value = 0.12
            if "Coat Weight" in b.inputs:
                b.inputs["Coat Weight"].default_value = 0.6
            m.diffuse_color = (0.16, 0.004, 0.008, 1.0)
            n += 1
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    bpy.context.scene.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"REDFIX {SLUG}: {n} materials", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_red()
        raise SystemExit(0)

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import geom as G
import model
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

PLATE_TEXT = "UGLY SWEATER 5K — 2026 CHAMPION"

# ------------------------------------------------------------------ extra materials
# FIX 2026-10-29 (audit 2 #71): red 6 mm acrylic is not a stock colour; the ornament is now Ponoko
# stock red 3 mm on a walnut backer. The two-tone laminate plate (a third source) is now gold mirror.
# Red reuses the 'burgundy_photo' render key; the Blender post-step makes it a deep glossy red.
model.MATERIALS.setdefault("acrylic_red_3", dict(
    t=3.0, label="Cast acrylic, red 3 mm (Ponoko stock colour)", render="burgundy_photo", laser=True))

tW, tR, tG = T("walnut_6"), T("acrylic_red_3"), T("acrylic_gold_3")
tS = T("walnut_3")                   # cup spine + stem front: walnut 3.2 backer

# ------------------------------------------------------------------ key dimensions
# base (L x D per layer, bottom to top)
# Kept to 5 walnut layers: every 6 mm walnut layer costs ~$4-5 of cutting at quoted rates.
# FIX 2026-10-29: footprint ~8% smaller (cut length is what costs), plate still 2 lines.
PLINTH = (146.0, 82.0)
MID = (122.0, 64.0)
MID_LAYERS = 3
TOPSTEP = (104.0, 54.0)
SLOTTED_MID = 1                     # top middle layer that also carries the slot
POST_X, POST_D, POST_H = 43.0, 6.0, 25.0

Z_MID = tW
Z_TOP = Z_MID + MID_LAYERS * tW      # bottom of the top step
Z_BASE = Z_TOP + tW                  # top surface of the base = where the cup stands

# cup (heights measured from the base top surface)
R_WAL, R_GOLD, R_RED = 62.0, 59.0, 56.0
FOOT_H = 34.0                        # base top -> bottom of the disc
CY = FOOT_H + R_WAL                  # disc centre
TAB_W = 46.0
TAB_H = 2 * tW - 0.3                 # through the top step + the slotted middle layer
STEM_FOOT, STEM_NECK, STEM_FLARE = 37.0, 12.0, 26.0   # half-widths / flare height

CAP_W, CAP_TOP = 44.0, 14.0          # gold cap: width, top above the disc rim
LOOP_R, LOOP_HOLE = 12.5, 6.5        # gold hanging loop
LOOP_CY = CY + R_WAL + CAP_TOP + 9.5

# depth (y): the cup is centred on the base depth
Y_BACK = (tS + tG + tR) / 2          # back face of the walnut spine
Y_FRONT1 = Y_BACK - tS               # front face of the spine (gold layer sits here)
Y_FRONT2 = Y_FRONT1 - tG             # front of the gold layer (red disc, walnut stem front)


# ------------------------------------------------------------------ geometry helpers
def chaikin(pts, n=3):
    for _ in range(n):
        new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        new.append(pts[-1])
        pts = new
    return pts


def stem(inset=0.0, top=None):
    """Flared pedestal from the base top (y=0) up to `top`, centred on x=0."""
    top = CY if top is None else top
    foot, neck = STEM_FOOT - inset, STEM_NECK - inset
    right = [(foot, 0.0)]
    n = 24
    for i in range(n + 1):
        y = 4.0 + (STEM_FLARE - 4.0) * i / n
        s = 1 - i / n
        right.append((neck + (foot - neck) * s ** 2.2, y))
    right.append((neck, top))
    left = [(-x, y) for x, y in reversed(right)]
    return Polygon(right + left).buffer(0)


def handle(side):
    R = R_WAL
    path = [(0.70 * R, 0.52 * R), (R + 6, 0.86 * R), (R + 22, 0.90 * R), (R + 30, 0.74 * R),
            (R + 30, 0.36 * R), (R + 21, -0.04 * R), (R + 7, -0.36 * R), (0.55 * R, -0.62 * R)]
    loop = LineString(chaikin(path)).buffer(7.5, quad_segs=10)
    ear = LineString([(R + 20, 0.88 * R), (R + 33, 1.00 * R)]).buffer(5.5, quad_segs=10)
    g = unary_union([loop, ear])
    g = affinity.translate(g, 0, CY)
    return g if side > 0 else affinity.scale(g, -1, 1, origin=(0, 0))


def spine_shape():
    disc = G.circle(0, CY, R_WAL, 96)
    capblock = G.rrect(CAP_W + 4, CAP_TOP + 12, 2.0, -(CAP_W + 4) / 2, CY + R_WAL - 10)
    loop = G.circle(0, LOOP_CY, LOOP_R + 2.5, 48)
    neck = G.rect(14, 12, -7, CY + R_WAL + CAP_TOP - 4)
    tab = G.rect(TAB_W, TAB_H + 1, -TAB_W / 2, -TAB_H)
    body = unary_union([disc, handle(1), handle(-1), capblock, loop, neck, stem(), tab])
    body = body.buffer(1.5, quad_segs=8).buffer(-1.5, quad_segs=8)
    # keep the tab's corners square (it must seat in the slot)
    body = unary_union([body, tab])
    return body.difference(G.circle(0, LOOP_CY, LOOP_HOLE, 32))


def gold_cap_shape():
    body = G.rrect(CAP_W, CAP_TOP + 14, 2.0, -CAP_W / 2, CY + R_WAL - 14)
    loop = G.circle(0, LOOP_CY, LOOP_R, 48)
    neck = G.rect(12, 10, -6, CY + R_WAL + CAP_TOP - 3)
    g = unary_union([body, loop, neck]).buffer(1.0, quad_segs=8).buffer(-1.0, quad_segs=8)
    g = g.difference(G.circle(0, CY, R_GOLD + 0.6, 128))          # sits on the gold disc rim
    slots = [G.rrect(4.0, 14.0, 2.0, x - 2.0, CY + R_WAL - 6.0) for x in (-11.0, 0.0, 11.0)]
    g = g.difference(unary_union(slots))
    g = g.difference(G.circle(0, LOOP_CY, LOOP_HOLE, 32))
    # cap ribs: 2 thin engraved bands across the cap body
    eng = unary_union([G.rect(CAP_W - 6, 1.2, -CAP_W / 2 + 3, CY + R_WAL + CAP_TOP - 4.5)])
    return g.buffer(0), eng.intersection(g.buffer(-0.6))


def snowflake(cx, cy, r, w):
    strokes = []
    for k in range(6):
        a = math.radians(90 + 60 * k)
        ux, uy = math.cos(a), math.sin(a)
        strokes.append(LineString([(cx, cy), (cx + r * ux, cy + r * uy)]))
        for t, L in ((0.42, 0.34), (0.70, 0.24)):
            px, py = cx + t * r * ux, cy + t * r * uy
            for s in (-1, 1):
                b = a + s * math.radians(50)
                strokes.append(LineString([(px, py), (px + L * r * math.cos(b), py + L * r * math.sin(b))]))
    g = unary_union([s.buffer(w / 2, quad_segs=6) for s in strokes])
    hexa = Polygon([(cx + r * 0.16 * math.cos(math.radians(30 + 60 * k)),
                     cy + r * 0.16 * math.sin(math.radians(30 + 60 * k))) for k in range(6)])
    return unary_union([g, hexa.exterior.buffer(w / 2)]).difference(G.circle(cx, cy, r * 0.05))


def sparkle(cx, cy, r):
    return G.star(cx, cy, r, r * 0.28, n=4, rot=90)


def red_disc_engraving():
    R = R_RED
    # FIX 2026-10-29: snowflake r 29 (was 31) and the 2 dots moved so the snowflake and the two
    # sweater bands are separate engraving blocks (>= 4 mm apart): about $3 less raster area.
    out = [snowflake(0, CY, 29.0, 2.2)]
    for sx in (-1, 1):
        out.append(sparkle(sx * 38, CY + 22, 4.2))
        out.append(sparkle(sx * 40, CY - 18, 3.4))
        out.append(G.circle(sx * 45, CY + 2, 1.6, 16))
    # ugly-sweater bands: rule / dot row / rule, top and bottom
    for sgn in (1, -1):
        y0 = CY + sgn * 0.70 * R
        for dy in (-4.0, 4.0):
            out.append(G.rect(200, 1.8, -100, y0 + dy - 0.9))
        for i in range(-9, 10):
            out.append(G.circle(i * 6.0, y0, 1.0, 12))
    disc = G.circle(0, CY, R, 96)
    return unary_union(out).intersection(disc.buffer(-3.0))


def plate_lines(text):
    if "\n" in text:
        return [s.strip() for s in text.split("\n") if s.strip()]
    if " — " in text:
        a, b = text.split(" — ", 1)
        return [a + " —", b]
    return [text]


def plate_engraving(text, w, h):
    lines = plate_lines(text)
    cap = 5.2 if len(lines) <= 2 else 3.8
    spec = [dict(t=s, font="sans_bold", cap=cap, max_w=w - 22, gap=cap * 0.75) for s in lines]
    g, _ = G.text_lines(spec, w / 2, h)
    g = G.fit_block_center(g, w / 2, h / 2)
    dots = [G.circle(x, y, 1.3, 16) for x in (4.0, w - 4.0) for y in (3.4, h - 3.4)]
    return unary_union([g] + dots)


# ------------------------------------------------------------------ parts
def up_part(name, mat, shape, eng, y_back, z0, note=""):
    """Upright part: shape is drawn in (world x, height above z0); normalise to (0, 0)."""
    minx, miny = shape.bounds[0], shape.bounds[1]
    sh = affinity.translate(shape, -minx, -miny)
    e = None if eng is None else affinity.translate(eng, -minx, -miny)
    return Part(name, mat, sh, engrave=e, poses=[upright(minx, y_back, z0 + miny)], note=note)


def cup_parts():
    parts = [up_part("cup_spine", "walnut_3", spine_shape(), None, Y_BACK, Z_BASE,
                     "Ornament disc, handles, cap block, hanging loop, stem and tab in one piece. "
                     "The tab drops into the base slot.")]
    parts.append(up_part("gold_disc", "acrylic_gold_3", G.circle(0, CY, R_GOLD, 128), None, Y_FRONT1, Z_BASE,
                         "Glue centred on the spine disc (3 mm walnut rim shows all round)."))
    parts.append(up_part("red_ornament", "acrylic_red_3", G.circle(0, CY, R_RED, 128), red_disc_engraving(),
                         Y_FRONT2, Z_BASE,
                         "Engrave the top face (film on), it faces the front. Glue centred on the gold disc."))
    cap, cap_eng = gold_cap_shape()
    parts.append(up_part("gold_cap", "acrylic_gold_3", cap, cap_eng, Y_FRONT1, Z_BASE,
                         "Ornament cap + hanging loop; glue on the spine's cap block, loop holes lined up."))
    trim = stem(2.2).difference(G.circle(0, CY, R_GOLD + 0.6, 128))
    parts.append(up_part("gold_stem_trim", "acrylic_gold_3", trim, None, Y_FRONT1, Z_BASE,
                         "Glue on the spine stem, bottom edge flush with the base top."))
    front = stem(5.0).difference(G.circle(0, CY, R_RED + 0.6, 128))
    parts.append(up_part("stem_front", "walnut_3", front, None, Y_FRONT2, Z_BASE,
                         "Glue on the gold stem trim, bottom edge flush."))
    return parts


def base_parts(text):
    cup_yc = Y_BACK - tS / 2                     # centre of the spine (y) = slot centre
    sw, sd = TAB_W + SLOT_CLEARANCE, tS + SLOT_CLEARANCE
    slot = G.rect(sw, sd, -sw / 2, cup_yc - sd / 2)
    holes = unary_union([G.circle(sx * POST_X, cup_yc, POST_D / 2, 32) for sx in (-1, 1)])

    def layer(L, D, r=2.5):
        return G.rrect(L, D, r, -L / 2, -D / 2)

    def fl(name, shape, zs, note=""):
        minx, miny = shape.bounds[0], shape.bounds[1]
        return Part(name, "walnut_6", affinity.translate(shape, -minx, -miny),
                    poses=[flat(minx, miny, z) for z in zs], note=note)

    parts = [
        fl("base_plinth", layer(*PLINTH, r=3.0), [0.0], "Bottom layer."),
        fl("base_mid_solid", layer(*MID), [Z_MID + i * tW for i in range(MID_LAYERS - SLOTTED_MID)],
           "Middle block: glue centred on the plinth, layers stacked with flush edges."),
        fl("base_mid_slotted", layer(*MID).difference(unary_union([slot, holes])),
           [Z_MID + i * tW for i in range(MID_LAYERS - SLOTTED_MID, MID_LAYERS)],
           "Top middle-block layer: slot and post holes line up with the top step."),
        fl("base_top_step", layer(*TOPSTEP).difference(unary_union([slot, holes])), [Z_TOP],
           "Top step: the cup tab goes through its slot; brass posts in the 2 holes."),
    ]
    # gold plate on the middle block's front face
    PW, PH = MID[0] - 18.0, MID_LAYERS * tW - 2.4
    plate = G.rrect(PW, PH, 1.5)
    # 2026-11-03: front engraving read frosted pale on gold and was hard to read; now reverse-engraved like the
    # darts plate and the other gold plates so the letters show dark on gold
    parts.append(Part("name_plate", "acrylic_gold_3", plate, engrave=plate_engraving(text, PW, PH),
                      engrave_render="eng_dark",
                      poses=[upright(-PW / 2, -MID[1] / 2, Z_MID + 1.2)],
                      note="Gold mirror acrylic 3 mm (same sheet as the cup's gold parts), REVERSE-engraved: engrave "
                           "the mirror backing on the BACK face (mirror the engraving layer) so the text shows dark "
                           "on gold. VHB-tape centred on the middle block's front."))
    return parts


def components():
    cup_yc = Y_BACK - tS / 2
    z_post = Z_BASE - 2 * tW                       # posts sit in top step + top middle layer
    return [Component("brass_post", "cyl", (POST_D / 2, POST_H), "brass",
                      [Pose((sx * POST_X, cup_yc, z_post)) for sx in (-1, 1)]),
            Component("bumper_foot", "cyl", (5.0, 2.0), "black_metal",
                      [Pose((sx * 60, sy * 29, -2.0)) for sx in (-1, 1) for sy in (-1, 1)])]


# ------------------------------------------------------------------ product
FULFIL = """## Fulfilment / touch points

| Step | Who |
|---|---|
| Cut 4 sheet types in one Ponoko order (solid walnut 6.4 and 3.2 mm, red cast acrylic 3 mm, gold mirror acrylic 3 mm); engrave the TOP face of the red ornament, gold cap and gold plate (film on); bag each kit with a printed parts + assembly card | Fabricator (Ponoko) |
| 2 brass posts (6 mm x 25 mm brass dowel pins / rod cut to length), 4 bumper feet, 1 small bottle of wood glue, 1 VHB strip for the plate | Hardware supplier, drop-shipped in bulk to the fabricator once per season (packed into each bag) |
| Plate text per order | Andrew: `holiday_trophy(plate_text=...)` or edit `PLATE_TEXT`, run `python run_kits.py holiday-trophy`, send `holiday-trophy__name_plate.svg` (~2 min per order) |
| Gluing the base stack and cup layers, fitting the cup, posts, plate and feet | Customer (race organiser) |

Nothing is stained, painted, oiled, sanded or pre-glued by anyone: the walnut and the acrylics come off the
laser finished.

Still needs Andrew's hands: (1) the per-order plate text - remove it with an order form that passes the text
to the generator (or lets an organiser upload a CSV of plate texts, one SVG each); (2) getting the posts and feet
into the fabricator's bags - remove it with one bulk hardware drop-ship to the fabricator per season. Every
trophy is identical apart from the 112 x 17 mm plate, so the fabricator can batch-cut cups and bases ahead of
the race season and only cut plates per order."""

TIERS = """## Quantity tiers (race organisers buy in bulk)

Prices are guesses. One plate text per order is included; different text per plate (1st / 2nd / 3rd, age
groups) adds $2 per distinct plate (one extra small SVG each).

| Quantity per order | Price each | Notes |
|---|---|---|
| 1-4 | $59 | single kits, retail |
| 5-24 | $49 | typical race: overall + age-group winners |
| 25-99 | $42 | race series / clubs; cups and bases batch-cut on full sheets |
| 100+ | $36 | by quote; organiser assembles |

Per-kit cost (FIX 2026-10-29, cost_kit.py at costing.py rates, batch of 10, all ESTIMATES): about $63 of cutting,
engraving and sheet (5 walnut base layers ~$25, red ornament ~$12 of which ~$10 is engraving, walnut spine
~$11, gold parts ~$12) + ~$3 hardware/bag + card fee = ~$68 per kit: -15% at $59 (the pre-fix kit was ~$79, -35%).
50% at these per-inch rates would need ~$140, which a race trophy can't carry, so the price stays $59 and the
margin rests on a machine-time quote: laser shops price batches by machine time (6 mm walnut at roughly
8-10 mm/s, about 5 min of cutting per kit, $10-15 at $1.5-2/min), which puts a batch of 25 at about $28-33 per
kit, ~45-52% at $59. DECISION FOR ANDREW: get one Ponoko quote for 25 kits before publishing these tiers.
Already done to keep it cheap: 5 walnut base layers (not 8), cup spine and stem front in 3.2 mm walnut, one big
snowflake instead of three, a gold mirror plate (no brass, no screws, no laminate), no stain or finish. Next
savings if needed: drop the gold stem trim and stem front (~$3) or one middle base layer (~$5, plate gets
shorter).

Sheet use per kit: walnut parts about 1 sq ft net (one 305 x 508 mm sheet per kit in ones; about 3 kits per 2
sheets when nested in quantity); walnut 3.2 mm spine + stem front about 0.5 sq ft; red acrylic one 112 mm
disc (8 per 12 x 20 in sheet); gold mirror parts incl. the plate about 0.25 sq ft (5-6 kits per sheet)."""


@product
def holiday_trophy(plate_text=PLATE_TEXT):
    parts = cup_parts() + base_parts(plate_text)
    spine = parts[0]
    top = Z_BASE + (spine.shape.bounds[3] - spine.shape.bounds[1]) - TAB_H
    W = max(PLINTH[0], spine.shape.bounds[2] - spine.shape.bounds[0])
    D = PLINTH[1]
    summary = (f"Holiday tournament trophy, about {W:.0f} mm wide x {D:.0f} mm deep x {top:.0f} mm tall "
               f"({W / 25.4:.1f} x {D / 25.4:.1f} x {top / 25.4:.1f} in). A walnut cup shaped like a Christmas "
               f"ornament, with handles, a gold mirror ornament cap and loop, and a red acrylic face engraved with "
               f"a snowflake and ugly-sweater bands, stands in a stepped walnut base with two brass posts and a "
               f"gold plate reading \"{plate_text}\".")
    return Product(
        SLUG, "Holiday Tournament Trophy (Ugly Sweater 5K)", 59, "award", summary, parts,
        components=components(), camera="front_3q", priority=1,
        hardware=[
            f"2 x brass dowel pin / round rod 6 mm dia x {POST_H:.0f} mm (decorative posts)",
            "4 x clear self-adhesive bumper feet 10 mm (under the plinth)",
            "Wood glue (Titebond II), 1 small bottle (base stack, cup layers)",
            "1 strip of 3M VHB tape, about 100 x 12 mm (plate onto the walnut); a drop of CA for loose posts",
        ],
        assembly=[
            "Peel the masking film from the red ornament, gold disc, gold cap, gold stem trim and plate. Handle the "
            "gold mirror parts by the edges.",
            "Base: glue the 5 flat walnut layers into a stack, bottom to top: plinth (largest), 2 plain "
            "middle-block layers, the slotted middle-block layer, top step (smallest). Centre each layer; the slot "
            "and post holes of the top 2 layers must line up. Weight it flat for 30 minutes.",
            "Stick the plate centred on the front of the middle block with the VHB strip. The front is the long "
            "side farther from the slot (the slot sits 3 mm toward the back so the layered cup ends up centred).",
            "Stick the 4 bumper feet under the plinth corners.",
            "Cup: lay the walnut spine face-up. Glue the gold disc centred on the round part (an even walnut rim "
            "shows all round), then glue the red ornament centred on the gold disc, engraved face up.",
            "Glue the gold cap on the spine's cap block, its loop hole over the spine's loop hole and its curved "
            "bottom edge just touching the gold disc.",
            "Glue the gold stem trim on the spine's stem, bottom edge flush with the spine's shoulders (the line "
            "where the tab starts), then glue the walnut stem front on the trim, bottom edge flush too. "
            "Let the cup dry 30 minutes, lying flat.",
            "Put a little glue in the base slot and push the cup's tab down until its shoulders sit on the top "
            "step, ornament facing the same way as the plate. Check it is upright from the side.",
            "Tap the 2 brass posts into the holes either side of the cup (a drop of CA if they are loose).",
        ],
        sample_text=plate_text,
        personalization="Plate text: event + title, split into 2 lines at ' — ' (or use a newline), up to "
                        "~20 characters per line at full size (longer lines shrink to fit). Parameter: "
                        "holiday_trophy(plate_text=...).",
        process_notes=(
            "Price $59 (single kit) is a guess at retail for a ~25 cm tall walnut + acrylic trophy kit; see the "
            "quantity tiers and cost notes below (the margin needs a machine-time quote). "
            "FIX 2026-10-29 (audit 2 #71: red 6 mm acrylic is not offered; loses money at per-inch rates): the red "
            "ornament is Ponoko stock red 3 mm glued on a walnut 3.2 mm backer (the cup spine), the stem front is "
            "walnut 3.2 too, the plate is gold mirror acrylic instead of two-tone laminate, the base footprint is "
            "~8% smaller and the red-disc engraving is split into separate blocks; cost per kit ~$79 -> ~$68. "
            "Vendor split: everything is one Ponoko order: solid walnut 6.4 mm (5 base layers) and 3.2 mm "
            "(cup spine, stem front), red cast acrylic 3 mm and gold mirror acrylic 3 mm (2 acrylic colours, both "
            "Ponoko stock). Pololu has no walnut and no coloured acrylic, so splitting the order would only add a "
            "second minimum and a second shipment. The largest walnut part (spine, ~201 x 209 mm) is inside "
            "Ponoko's 295 x 508 mm walnut limit. Hardware (brass posts, feet, glue, VHB) is drop-shipped. "
            "ENGRAVING: every engraved part (red ornament, gold cap, plate) is engraved on its TOP face only, the "
            "face that ends up at the front: no mirrored files. On the red acrylic the engraving reads frosted pale "
            "(the render shows it gold-ish); on the gold plate and cap it reads frosted pale on gold (lower "
            "contrast than the old black-on-gold laminate, but no third material source). The render's red is set "
            "by the module's Blender post-step (deep glossy red). Fonts: plate text uses geom.FONTS['sans_bold']; "
            "the snowflake, sparkles, bands and dots are drawn geometry. "
            "DIFFERENCES FROM THE CONCEPT: one big snowflake instead of three (cheaper engraving); the gold edging "
            "along the handles is left out and kept on the disc rim, cap and stem; the plate is gold mirror with 4 "
            "engraved screw-head dots instead of a brass plate with screws; the base is 3 square-edged steps (5 "
            "layers) instead of 4 moulded steps. "
            "NEEDS A TEST CUT: the tab / slot fit (3.2 mm walnut tab in a 3.35 mm slot, 12.8 mm deep, glued) and "
            "how readable frosted engraving is on the red acrylic.\n\n" + TIERS + "\n\n" + FULFIL),
    )
