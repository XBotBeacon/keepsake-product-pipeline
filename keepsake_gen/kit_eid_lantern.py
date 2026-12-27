"""Profit kit (round 11, #105): frosted acrylic + walnut Ramadan/Eid lantern, LED tealight ONLY.

Concept: 09_Ideabook/concepts/round11/105-eid-lantern.png (round11/PROMPT.md concept 105).
QA redo (MODEL_QA.md round 11, worst-3 #3): walnut corner posts, brass ring handle, glow render, and bold
engraving (filled art, strokes >= 2 mm, text >= 9 mm cap).

Laser parts:
  1 frosted acrylic 3 mm FRONT panel, engraved on the outside (top) face with BOLD filled art: a solid
    crescent with a geometric lattice knocked out of it, filled 6 mm sparkle stars, a filled hanging
    lantern, the GREETING ("EID / MUBARAK", serif_book_bold 9 mm cap, split onto 2 lines when one line would shrink) and a filled mosque-skyline silhouette;
  1 plain frosted BACK panel and 2 plain frosted narrow side panels (single engraved panel: margin);
  4 walnut 3.2 corner posts (9 mm wide, a tab top and bottom) standing outside the front and back panels at
    each corner, wrapping the side-panel edge;
  walnut 3.2 base with 8 slots (4 panel tabs, 4 post tabs);
  walnut 3.2 lid with the same 8 slots + a 4.2 mm hole for the ring pull; it lifts off by the ring.
No glue: the tabs in the base and lid hold panels and posts square.
Bought: 1 warm-white flickering LED tealight (CR2032), 1 brass ring drawer pull (ring + backplate + M4 bolt).
NEVER a real flame: acrylic softens at ~80 C and burns. The LED-only warning is on the printed card and
the tealight bag (it used to be a 2.6 mm engraved line on the base, under the 6 mm text rule).

Parameter: GREETING (default "EID MUBARAK"; "" = none).
World: lantern on a table, centred on the origin, bottom at z = 0, mm.

Blender post-step (LED glow + cylindrical shading, re-render, re-export GLB):
  blender -b --factory-startup --python kit_eid_lantern.py -- --samples 64
"""
import math
import os
import sys

SLUG = "eid-lantern"


# ------------------------------------------------------------------ Blender post-step
def _blender_post():
    import bpy
    from mathutils import Vector
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    flame = BB.plain("led_flame_glow", (1.0, 0.75, 0.4), rough=0.4)
    b = flame.node_tree.nodes.get("Principled BSDF")
    b.inputs["Emission Color"].default_value = (1.0, 0.62, 0.25, 1)
    b.inputs["Emission Strength"].default_value = 25.0
    for o in objs:
        if o.name.startswith("led_tealight_flame"):
            o.material_slots[0].material = flame
            L = bpy.data.lights.new("_glow", "POINT")
            L.energy = 6.0
            L.color = (1.0, 0.62, 0.3)
            L.shadow_soft_size = 0.01
            lo = bpy.data.objects.new("_glow", L)
            bpy.context.scene.collection.objects.link(lo)
            lo.location = o.matrix_world @ Vector((0, 0, 0.004))
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"GLOW {SLUG}: GLB {os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_post()
        raise SystemExit(0)

# ------------------------------------------------------------------ generator side
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
import model  # noqa: E402
import r11_life as L  # noqa: E402,F401
from builders import T  # noqa: E402

# FIX 2026-10-30: frosted acrylic is not Pololu stock. The panels are Ponoko's stock translucent white 3 mm
# (it diffuses the LED like frosted glass), so the walnut and the acrylic come from ONE vendor (Ponoko).
ACR = "acrylic_transwhite_3"
model.MATERIALS.setdefault(ACR, dict(
    t=3.0, label="Cast acrylic, translucent white 3 mm (Ponoko stock colour)", render="acrylic_frost", laser=True))
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

GREETING = "EID MUBARAK"
FONT = "serif_book_bold"
tA, tW = T(ACR), T("walnut_3")
W = 98.0                         # outside of the acrylic box (front/back panel width)
H = 126.0                        # visible panel height (between base and lid)
OV = 7.0                         # base / lid overhang beyond the acrylic
TAB_W = 24.0
PW = 12.0                        # corner post width (FIX: was 9 mm; wider walnut corners read as a dark frame)
PTAB = 6.0                       # corner post tab width
STROKE = 2.0                     # minimum engraved stroke (QA rule)
HW_COST = 2.70   # ESTIMATE: LED flicker tealight + CR2032 $0.60, brass ring pull (ring, backplate, M4 bolt + nut)
                 # $1.60, 4 felt pads $0.20, printed LED-only card + bag $0.30
SLOT_W, SLOT_T = TAB_W + 0.3, tA + SLOT_CLEARANCE
S = W + 2 * OV
h = W / 2


def panel_shape(width):
    body = G.rect(width, H, 0.0, tW)
    tabs = [G.rect(TAB_W, tW, width / 2 - TAB_W / 2, 0.0), G.rect(TAB_W, tW, width / 2 - TAB_W / 2, tW + H)]
    return unary_union([body] + tabs)


def post_shape():
    body = G.rect(PW, H, 0.0, tW)
    tabs = [G.rect(PTAB, tW, PW / 2 - PTAB / 2, 0.0), G.rect(PTAB, tW, PW / 2 - PTAB / 2, tW + H)]
    return unary_union([body] + tabs)


def post_spots():
    """(x_left, y_front, facing) for the 4 posts: outside the front (y<0) and back panels, overlapping the
    side-panel edge by tW so the corner reads solid."""
    out = []
    for sy in (-1, 1):
        for sx in (-1, 1):
            x0 = -h - tW if sx < 0 else h + tW - PW
            y0 = -h - tW if sy < 0 else h
            out.append((x0, y0, sy))
    return out


# ------------------------------------------------------------------ bold art
def crescent(cx, cy, r):
    """Solid crescent with a hexagonal lattice knocked out (engraved triangles >= 3 mm, solid 2.5 mm rim)."""
    outer = Point(cx, cy).buffer(r, quad_segs=48)
    inner = Point(cx + r * 0.42, cy + r * 0.30).buffer(r * 0.86, quad_segs=48)
    moon = outer.difference(inner)
    core = moon.buffer(-2.5)
    step = 7.5
    lines = []
    for ang in (0, 60, 120):
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        for k in range(-12, 13):
            ox, oy = cx + nx * k * step, cy + ny * k * step
            lines.append(LineString([(ox - ux * 2 * r, oy - uy * 2 * r), (ox + ux * 2 * r, oy + uy * 2 * r)]))
    knock = unary_union([ln.buffer(0.6, quad_segs=2) for ln in lines]).intersection(core)
    g = moon.difference(knock)
    # drop knocked-out slivers smaller than the stroke rule
    keep = [p for p in G.polys(g) if p.buffer(-STROKE / 2).area > 0 or p.area > 60]
    return unary_union(keep)


def lantern(x, top, drop, s=1.0):
    """Filled hanging lantern on a 2 mm stem from y=top."""
    y = top - drop
    stem = G.rect(STROKE, drop, x - STROKE / 2, y)
    body = Polygon([(x - 2.6 * s, y), (x + 2.6 * s, y), (x + 4.8 * s, y - 4 * s), (x + 4.8 * s, y - 13 * s),
                    (x + 3.0 * s, y - 16 * s), (x - 3.0 * s, y - 16 * s), (x - 4.8 * s, y - 13 * s),
                    (x - 4.8 * s, y - 4 * s)])
    window = G.rect(3.4 * s, 6.5 * s, x - 1.7 * s, y - 11.5 * s)
    finial = Point(x, y - 18.0 * s).buffer(1.4 * s)
    return unary_union([stem, body.difference(window), finial])


def skyline(x0, x1, base):
    """Filled mosque silhouette: big central dome, two small domes, two minarets, arched doors knocked out."""
    cx = (x0 + x1) / 2
    parts = [G.rect(x1 - x0, 5.0, x0, base)]

    def dome(x, r, wall, ww):
        pts = []
        for i in range(0, 37):
            a = math.radians(180 - i * 5)
            k = 1.0 + 0.25 * math.sin(a) ** 6
            pts.append((x + r * math.cos(a), base + wall + r * k * math.sin(a)))
        return unary_union([Polygon([(x - r, base)] + pts + [(x + r, base)]), G.rect(ww, wall, x - ww / 2, base)])

    def minaret(x, hgt, w=4.0):
        return unary_union([G.rect(w, hgt, x - w / 2, base), G.rect(w + 2.4, 2.0, x - w / 2 - 1.2, base + hgt * 0.7),
                            Polygon([(x - w / 2 - 0.6, base + hgt), (x + w / 2 + 0.6, base + hgt), (x, base + hgt + 7.0)])])

    parts += [dome(cx, 12.0, 11.0, 26.0), dome(cx - 19, 6.5, 8.0, 14.0), dome(cx + 19, 6.5, 8.0, 14.0),
              minaret(cx - 33, 24.0), minaret(cx + 33, 24.0), G.rect(1.6, 6.0, cx - 0.8, base + 11.0 + 14.0)]
    g = unary_union(parts)
    for dx in (-6.5, 0.0, 6.5):                                         # arched doorways knocked out
        g = g.difference(G.arch_top(3.6, 7.0, cx + dx - 1.8, base + 1.5))
    return g


def panel_engrave(width, greeting=GREETING):
    cx = width / 2
    top = tW + H
    out = [crescent(cx - 5.0, top - 33.0, 25.0)]
    for (dx, dy) in ((-33, -12), (33, -58), (-35, -70), (20, -12)):
        out.append(L.star4(cx + dx, top + dy, 3.0, waist=0.3))
    out.append(lantern(cx + 28, top, 15.0, 1.05))
    if greeting:
        avail = width - 2 * (PW - tW) - 8
        lines = [greeting]
        if G.text_width(greeting, FONT, 9.0) > avail and " " in greeting:
            lines = greeting.split(" ", 1)              # keep 9 mm caps: two lines (EID / MUBARAK)
        y = tW + 40.0 + 13.0 * (len(lines) - 1)
        for ln in lines:
            out.append(G.text(ln, FONT, 9.0, cx, y, "center", 0.6, max_w=avail))
            y -= 13.0
    out.append(skyline(PW - tW + 3.0, width - PW + tW - 3.0, tW + 4.0))
    return unary_union(out).intersection(G.rect(width - 4, H - 3, 2, tW + 1.5))


def panel_engrave_back(width):
    """Back panel (FIX 2026-10-30, audit 105: 'all 4 panels richly engraved'): two hanging lanterns, stars and
    the mosque skyline (the crescent and greeting stay on the front)."""
    cx, top = width / 2, tW + H
    out = [lantern(cx - 22, top, 22.0, 1.15), lantern(cx + 20, top, 12.0, 1.0)]
    for (dx, dy) in ((-34, -14), (2, -18), (33, -40), (-30, -66), (8, -60)):
        out.append(L.star4(cx + dx, top + dy, 3.0, waist=0.3))
    out.append(skyline(PW - tW + 3.0, width - PW + tW - 3.0, tW + 4.0))
    return unary_union(out).intersection(G.rect(width - 4, H - 3, 2, tW + 1.5))


def panel_engrave_side(width, flip=False):
    """Side panels: a pair of hanging lanterns at different drops and three sparkle stars."""
    cx, top = width / 2, tW + H
    k = -1 if flip else 1
    out = [lantern(cx - k * 14, top, 20.0, 1.1), lantern(cx + k * 14, top, 40.0, 0.95)]
    for (dx, dy) in ((14, -14), (-18, -75), (10, -95)):
        out.append(L.star4(cx + k * dx, top + dy, 3.0, waist=0.3))
    return unary_union(out).intersection(G.rect(width - 4, H - 3, 2, tW + 1.5))


def plate_shape(lid=False):
    plate = G.rrect(S, S, 3.0)
    c = S / 2
    slots = [G.rect(SLOT_W, SLOT_T, c - SLOT_W / 2, OV), G.rect(SLOT_W, SLOT_T, c - SLOT_W / 2, S - OV - SLOT_T),
             G.rect(SLOT_T, SLOT_W, OV, c - SLOT_W / 2), G.rect(SLOT_T, SLOT_W, S - OV - SLOT_T, c - SLOT_W / 2)]
    for x0, y0, _ in post_spots():               # post tab slots (world -> plate coords: +S/2)
        slots.append(G.rect(PTAB + 0.3, tW + SLOT_CLEARANCE, x0 + PW / 2 - (PTAB + 0.3) / 2 + c,
                            y0 + c - SLOT_CLEARANCE / 2))
    if lid:
        slots.append(G.circle(c, c, 2.1, 24))
    return plate.difference(unary_union(slots))


NOTES = "FIX 2026-10-30 (audit 105, fidelity 3, make risk High: dark walnut frame and all 4 panels richly engraved in the concept; render had pale posts and one engraved panel; frosted acrylic + walnut + brass pull = 3 sources). (1) All four panels are engraved now: front = lattice crescent, stars, lantern, greeting, skyline; back = two hanging lanterns, stars and the skyline; each side = a pair of hanging lanterns and stars. (2) The walnut corner posts are 12 mm wide (were 9 mm), so the corners read as a dark frame. (3) Frosted acrylic (not Pololu stock) -> Ponoko stock translucent white 3 mm, which diffuses the LED like frosted glass and puts the acrylic and the walnut with ONE laser vendor.\n\nPRICE (a guess; costing.py rates, batch of 10): **$134, was $119.** Engraving the back and sides adds ~$11; at $119 the fixed kit is 44.3%. Cost: Ponoko laser $55.81 (4 translucent panels, 4 walnut posts, walnut base and lid, 23 sq in engraving) + LED tealight, ring pull, pads, card $2.70 + box $4 + card fee $4.19 = $66.70, **50.2% margin at $134** (old kit: $56.15, 52.8% at $119). The audit flags $119 as already above Etsy ($40-90 for small lanterns): this is a premium 4-sided walnut piece; if it does not sell, the cheaper fall-back is the old front-only engraving at $119.\n\n**Vendor split.** All laser parts at **Ponoko**: translucent white acrylic 3 mm (panels) and solid walnut 3.2 mm (posts, base, lid), one order. Nothing at Pololu (it has neither walnut nor frosted/translucent acrylic). The LED tealight, brass ring pull and felt pads are drop-shipped by a hardware supplier.\n\nLED ONLY: ships with a warm flicker LED tealight; the card and the tealight bag say LED ONLY - acrylic softens at ~80 C and burns.\n\nStill differs from the concept: the corner posts are flat 3.2 mm strips on the front and back faces wrapping the corner (not square posts).\n\nTest cut: tab/slot fit of the panels and posts in 3 mm translucent acrylic / walnut 3.2. Confirm a brass ring-pull supplier (~25 mm ring, M4).\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Cut + engrave the 10 parts, pack flat with the hardware bag | Fabricator (Ponoko) | 2 sheet types, no finishing |\n| LED tealights, ring pulls, felt pads, LED-only card | Hardware supplier, drop-shipped to the fabricator | Pre-counted bags |\n| Peel film, bolt on the ring, slot together | Customer | 5 minutes, no glue |\n| Optional GREETING change (the default EID MUBARAK needs none) | Andrew (~3 min) | A web order form that writes GREETING and re-runs `python run_kits.py eid-lantern` removes it |\n"


@product
def eid_lantern(greeting=GREETING):
    wn = W - 2 * tA
    front = Part("panel_front", ACR, panel_shape(W), engrave=panel_engrave(W, greeting),
                 poses=[Pose((-h, -h + tA, 0.0), (90, 0, 0))],
                 note="Translucent white acrylic front panel: filled crescent with knocked-out lattice, stars, lanterns, greeting "
                      "and skyline silhouette engraved on the top face, which faces OUT.")
    back = Part("panel_back", ACR, panel_shape(W), engrave=panel_engrave_back(W),
                poses=[Pose((h, h - tA, 0.0), (90, 0, 180))],
                note="Translucent white back panel: two hanging lanterns, stars and the skyline engraved on the top "
                     "face, which faces OUT.")
    narrow = Part("panel_narrow", ACR, panel_shape(wn), engrave=panel_engrave_side(wn),
                  poses=[Pose((-h + tA, wn / 2, 0.0), (90, 0, -90)), Pose((h - tA, -wn / 2, 0.0), (90, 0, 90))],
                  note="Translucent white side panel, cut 2: a pair of hanging lanterns and stars engraved on the "
                       "top face (faces OUT); fits between the front and back panels.")
    posts = Part("corner_post", "walnut_3", post_shape(),
                 poses=[Pose((x0, y0 + tW, 0.0), (90, 0, 0)) for x0, y0, _ in post_spots()],
                 note="Walnut 3.2 corner post, cut 4: stands outside the front/back panel at each corner, tabs into "
                      "the base and lid.")
    base = Part("base", "walnut_3", plate_shape(), poses=[Pose((-S / 2, -S / 2, 0.0))],
                note="Walnut 3.2 base: 4 panel-tab slots + 4 post-tab slots.")
    lid = Part("lid", "walnut_3", plate_shape(lid=True), poses=[Pose((-S / 2, -S / 2, tW + H))],
               note="Walnut 3.2 lid: same 8 slots + a 4.2 mm hole for the brass ring pull; lifts off by the ring.")
    zt = 2 * tW + H
    comps = [Component("led_tealight", "cyl", (19.0, 16.0), "cream", [Pose((0.0, 0.0, tW))]),
             Component("led_tealight_flame", "cyl", (3.0, 9.0), "brass", [Pose((0.0, 0.0, tW + 16.0))]),
             Component("ring_pull_backplate", "cyl", (8.0, 3.0), "brass", [Pose((0.0, 0.0, zt))]),
             Component("ring_pull_post", "cyl", (2.5, 7.0), "brass", [Pose((0.0, 0.0, zt + 3.0))]),
             Component("ring_pull_ring", "torus", (11.0, 1.6), "brass", [Pose((0.0, 0.0, zt + 21.0), (90, 0, 0))]),
             Component("felt_pad", "cyl", (5.0, 0.01), "rubber",
                       [Pose((x, y, 0.0)) for x in (-S / 2 + 10, S / 2 - 10) for y in (-S / 2 + 10, S / 2 - 10)])]
    summary = (f"Eid lantern, {S:.0f} x {S:.0f} x {zt:.0f} mm (+ ring) ({S / 25.4:.1f} x {S / 25.4:.1f} x "
               f"{zt / 25.4:.1f} in): translucent white acrylic panels between four walnut corner posts, all four engraved; the front boldly "
               f"engraved with a lattice crescent, stars, hanging lanterns, a mosque skyline and \"{greeting}\"; "
               "slotted walnut base and lift-off lid with a brass ring pull; warm LED tealight (never a flame).")
    prod = Product(
        SLUG, "Crescent Eid Lantern", 134, "seasonal", summary, [front, back, narrow, posts, base, lid],
        components=comps, camera="front_3q", priority=1,
        hardware=["1 x warm-white flickering LED tealight with CR2032 battery (included). NEVER use a real candle.",
                  "1 x brass ring drawer pull, ~25 mm ring, with backplate, M4 x 10 bolt and nut",
                  "4 x felt pads 8 mm", "Printed card: LED ONLY - acrylic is not heat-proof"],
        assembly=[
            "Peel the protective film from both faces of the four acrylic panels.",
            "Bolt the brass ring pull through the hole in the middle of the lid (backplate on top, nut underneath).",
            "Stand the engraved panel in the front slot of the base, engraving facing out, and the plain panel in "
            "the back slot. Slide the two side panels into the side slots between them.",
            "Push the four walnut corner posts into the small slots at the corners, outside the front and back panels.",
            "Switch on the LED tealight and set it in the middle of the base. LED ONLY: never a real flame.",
            "Drop the lid over the panel and post tabs. Lift it off by the ring to switch the light on or off.",
            "Stick the four felt pads under the base corners.",
        ],
        sample_text=greeting or "(no text)",
        personalization="GREETING: the line under the crescent (default EID MUBARAK; up to ~12 characters at 9 mm, "
                        "e.g. RAMADAN KAREEM shrinks to fit; \"\" = none).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = S
    return prod
