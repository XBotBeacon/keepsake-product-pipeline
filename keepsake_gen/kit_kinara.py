"""Profit kit (round 11, #106): solid walnut Kwanzaa kinara - a bought walnut beam boldly engraved with
kente-style bands, one walnut saddle foot and 7 bought brass candle cups.

Concept: 09_Ideabook/concepts/round11/106-kwanzaa-kinara.png (round11/PROMPT.md concept 106).
QA redo (MODEL_QA.md round 11, worst-3 #2): a chunky beam instead of a thin plate, one centre foot, bold
filled kente motifs in 2 rows with 2 mm frame lines, cylindrical cups, tapered candles with wicks, 3 in pitch.

Parts:
  beam   BOUGHT solid walnut strip 500 x 44.5 x 25.4 mm (20 x 1-3/4 x 1 in, S4S, cut to length;
         `walnut_strip_20`, ~$14 ESTIMATE). The fabricator engraves the front (top) face only: two kente
         bands, each a solid 2 mm frame around 2 rows of FILLED motifs (sawtooth triangles over stepped
         diamonds), and a stepped-diamond end block at each end. The middle is left plain for the foot.
  foot   LASER-CUT walnut 6.4 saddle foot, 120 mm deep, with a 25.6 mm notch up from the bottom; it straddles
         the beam at the centre (press fit; a drop of wood glue if loose), so the beam cannot roll forward.
Bought: 7 solid-brass taper candle cups (25 mm OD x 20 mm, flat base) epoxied onto the flat top of the beam by
the customer, spaced with the 1:1 template printed on the card (no holes to drill). Candles are NOT included
(3 red, 1 black, 3 green 7/8 in dripless tapers).

FIRE SAFETY (also in the README and the customer sheet):
  - Cup centres PITCH = 76.2 mm (3 in): a 54 mm (2.1 in) clear gap between 22 mm tapers. 500 mm is as long
    as the 508 mm engraving bed allows at this pitch.
  - Brass cups 20 mm deep: wax and flame never touch the wood; the flame sits a taper's length above it.
  - 25 mm deep beam + 120 mm foot, so a bump does not tip the tall tapers.
  - Dripless 7/8 in tapers only, pushed fully into the cups; heat-rated epoxy (J-B Weld type), 24 h cure.
  - Never leave lit candles unattended; stand it on a heat-proof surface, 30 cm (12 in) from curtains,
    blinds and anything that burns, out of reach of children and pets.

Parameter: DEDICATION, an optional family line printed on the card (the beam face carries only the bands, as
in the concept; default none).
World: kinara on a sideboard, beam front face toward -Y, bottom at z = 0, centred on x = 0, mm.

Blender post-step (cylindrical cups, tapered candles with wicks, re-render, re-export GLB):
  blender -b --factory-startup --python kit_kinara.py -- --samples 64
"""
import os
import sys

SLUG = "kinara"


# ------------------------------------------------------------------ Blender post-step
def _blender_post():
    import bpy
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    wick_mat = BB.plain("wick", (0.03, 0.025, 0.02), rough=0.9)
    for o in objs:
        if o.name.startswith("brass_taper_cup"):          # crisp cylinder: smooth sides, flat caps
            for f in o.data.polygons:
                f.use_smooth = abs(f.normal.z) < 0.5
    for o in list(objs):
        if not o.name.startswith("taper_candle"):
            continue
        mat = o.material_slots[0].material
        r, hgt = o.dimensions.x / 2, o.dimensions.z
        bb = [o.matrix_world @ v.co for v in o.data.vertices]
        zmin = min(v.z for v in bb)
        cx = sum(v.x for v in bb) / len(bb)
        cy = sum(v.y for v in bb) / len(bb)
        bpy.data.objects.remove(o)
        objs.remove(o)
        bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r, radius2=r * 0.72, depth=hgt,
                                        location=(cx, cy, zmin + hgt / 2))
        c = bpy.context.active_object
        c.name = "taper_candle"
        c.data.materials.append(mat)
        for f in c.data.polygons:
            f.use_smooth = abs(f.normal.z) < 0.5
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.0007, depth=0.010,
                                            location=(cx, cy, zmin + hgt + 0.004))
        w = bpy.context.active_object
        w.name = "candle_wick"
        w.data.materials.append(wick_mat)
        for n in (c, w):
            m = n.matrix_world.copy()
            n.parent = root
            n.matrix_world = m
            n["component"] = True
            objs.append(n)
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"POST {SLUG}: GLB {os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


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
from shapely.geometry import Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
import model  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

DEDICATION = ""                 # optional; printed on the card
N = 7
PITCH = 76.2                    # 3 in cup centres (fire safety: 54 mm clear between 22 mm tapers)
BL, BH, BT = 500.0, 44.5, 25.4  # bought beam 20 x 1-3/4 x 1 in
BEAM = "walnut_strip_20"
BLANK_COST = 14.00   # ESTIMATE: S4S solid walnut strip 1 x 1-3/4 x 20 in, cut to length, lumber-supplier price
CUP_R, CUP_H = 12.5, 20.0       # bought brass taper cup, 25 mm OD x 20 mm
FOOT_L, FOOT_H = 120.0, 34.0
NOTCH_H = 24.0
CANDLE_R, CANDLE_H = 11.0, 230.0
STROKE = 2.0                    # frame-line width (QA rule: >= 2 mm)
HW_COST = 10.60  # ESTIMATE: 7 brass taper cups 25 mm OD ~$1.10 each = $7.70 (candle-supply wholesale),
                 # 2-part high-temp epoxy 2 x 3 ml $0.90, 4 felt pads $0.20, fire-safety card with 1:1 cup
                 # template $0.10, bag + card $1.70
t6 = T("walnut_6")
COLOURS = ["velvet"] * 3 + ["rubber"] + ["forest_photo"] * 3     # red, black, green (render only)
model.MATERIALS.setdefault(BEAM, dict(
    t=BT, label='Solid walnut strip 1 x 1-3/4 x 20 in, S4S (bought, engraved)', render="walnut", laser=False))


def cup_x(i):
    return (i - (N - 1) / 2) * PITCH


def foot_shape():
    s = G.rrect(FOOT_L, FOOT_H, 9.0).union(G.rect(FOOT_L, 10.0))
    notch = G.rect(BT + 0.2, NOTCH_H + 1.0, FOOT_L / 2 - (BT + 0.2) / 2, -1.0)
    return s.difference(notch)


# ------------------------------------------------------------------ bold kente motifs (beam coords: x 0..BL, y 0..BH)
def sawtooth(x0, x1, y0, y1):
    """Row of filled triangles, alternately up and down."""
    hgt = y1 - y0
    n = max(2, int(round((x1 - x0) / (hgt * 1.1))))
    p = (x1 - x0) / n
    out = []
    for k in range(n):
        a = x0 + k * p
        if k % 2 == 0:
            out.append(Polygon([(a + 0.6, y0), (a + p - 0.6, y0), (a + p / 2, y1)]))
        else:
            out.append(Polygon([(a + 0.6, y1), (a + p - 0.6, y1), (a + p / 2, y0)]))
    return unary_union(out)


def step_diamond(cx, cy, r, steps=3):
    """Filled stepped (pixel) diamond of half-size r."""
    s = r / steps
    out = []
    for i in range(steps):
        w = (steps - i) * 2 * s
        out.append(G.rect(w, s, cx - w / 2, cy + i * s))
        out.append(G.rect(w, s, cx - w / 2, cy - (i + 1) * s))
    return unary_union(out)


def frame(x0, x1, y0, y1):
    return G.rect(x1 - x0, y1 - y0, x0, y0).difference(
        G.rect(x1 - x0 - 2 * STROKE, y1 - y0 - 2 * STROKE, x0 + STROKE, y0 + STROKE))


def band(x0, x1, y0, y1):
    """2 mm frame + divider + 2 rows: sawtooth triangles over stepped diamonds (one cluster)."""
    mid = (y0 + y1) / 2
    div = G.rect(x1 - x0, STROKE, x0, mid - STROKE / 2)
    ra = (mid + STROKE / 2 + 1.0, y1 - STROKE - 1.0)
    rb = (y0 + STROKE + 1.0, mid - STROKE / 2 - 1.0)
    top = sawtooth(x0 + STROKE + 1.0, x1 - STROKE - 1.0, *ra)
    hr = (rb[1] - rb[0]) / 2
    n = max(1, int((x1 - x0 - 2 * STROKE) // (hr * 3.2)))
    p = (x1 - x0 - 2 * STROKE) / n
    dia = [step_diamond(x0 + STROKE + (k + 0.5) * p, (rb[0] + rb[1]) / 2, hr) for k in range(n)]
    return unary_union([frame(x0, x1, y0, y1), div, top] + dia)


def end_block(x0, x1, y0, y1):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = min(x1 - x0, y1 - y0) / 2 - STROKE - 1.5
    d = step_diamond(cx, cy, r, 4).difference(step_diamond(cx, cy, r * 0.5, 2))
    return unary_union([frame(x0, x1, y0, y1), d])


def engrave():
    y0, y1 = 10.0, 34.0
    gap = 5.0                   # between end block and band (separate clusters)
    eb = 26.0                   # end-block width
    clear = BT / 2 + 8.0        # plain middle where the foot straddles the beam
    out = []
    for sx in (-1, 1):
        if sx < 0:
            e0 = 6.0
            b0, b1 = e0 + eb + gap, BL / 2 - clear
        else:
            e0 = BL - 6.0 - eb
            b0, b1 = BL / 2 + clear, e0 - gap
        out.append(end_block(e0, e0 + eb, y0, y1))
        out.append(band(b0, b1, y0, y1))
    return unary_union(out)


NOTES = "**FIRE SAFETY - READ FIRST. This product holds 7 REAL candle flames (7/8 in tapers) on a solid walnut beam.** No flame or wax ever touches wood: each taper stands in a bought solid-brass candle cup (metal, 20 mm deep, flat base; a drop-shipped bought component, never a laser part), fixed to the beam top with heat-rated 2-part epoxy (24 h cure). Cup centres are 3 in apart (54 mm clear between tapers). **A TEST BURN IS REQUIRED BEFORE THE FIRST SALE** (audit verdict: KEEP after burn test): glue 7 cups on a production beam, burn 7 dripless tapers all the way down twice, and check (a) the beam top next to each cup stays below ~70 C and does not scorch, (b) the epoxy bond holds as the cup heats, (c) no taper leans into its neighbour. If the wood scorches, switch to cups with a wider drip plate (bobeche). Repeat the test whenever the cup or candle supplier changes. The customer card repeats: heat-proof surface, 30 cm from curtains and blinds, never unattended, dripless 7/8 in tapers only.\n\nSOURCING FIX 2026-10-30 (audit 106, verdict KEEP after burn test, so the design is unchanged). The walnut foot is solid walnut 6.4 mm from Ponoko (Pololu has no walnut). The beam stays a bought S4S walnut strip, as the audit says (find the supplier): a 1 x 1-3/4 in S4S walnut strip from a hardwood lumber supplier (to quote; ~$14 ESTIMATE), engraved on its face by **Abbott Trophies (Las Vegas)**, which engraves customer-supplied blanks (a simple edge jig; Pololu engraves flat sheets only).\n\n**Vendor split.** Ponoko: the walnut 6.4 saddle foot (one small laser part). Pololu: nothing. Object engraver (Abbott Trophies): the bought walnut beam, engraved and packed with the foot and the hardware bag. Brass cups, epoxy, pads and the fire-safety card: hardware/candle supplier, drop-shipped to the engraver. Price unchanged ($119).\n\nProfit-designed round 11 kit, REDONE after MODEL_QA (scored 2/5: 'thin upright plate'). Price RAISED from $99 to $119 (guess; solid walnut kinaras retail ~$70-180), as QA suggested.\n\nCost (ESTIMATE, COSTING.md method and rates, batch of 10): walnut strip blank $14.00 (ESTIMATE, no quote) + engraving $19.64 + walnut 6.4 foot $3.93 + 7 brass cups, epoxy, pads, card $10.60 + large box $7 (500 mm) + card fee $3.75 = $58.93 per kit, **50.5% margin at $119** (qty 1: ~33%, the $25 Pololu minimum for one small foot: batch the feet).\n\nTHE BEAM IS A BOUGHT BLANK: a solid S4S walnut strip 1 x 1-3/4 x 20 in, cut to length by the lumber supplier, engraved on the front face. That gives the concept's chunky beam without laminating 2 laser layers (+$28 of cutting). The cups sit on its flat top, epoxied by the customer with a 1:1 spacing template on the card - no drilled or routed holes, so no extra machining step.\n\nBOLD ENGRAVING (QA rule): each kente band is a 2 mm frame and divider around 2 rows of FILLED motifs (sawtooth triangles over stepped diamonds), plus a filled stepped-diamond end block at each end. The middle is plain where the single walnut saddle foot straddles the beam (one foot, as in the concept).\n\nFIRE-SAFETY SPACING: cup centres 3 in (76.2 mm) = a 54 mm (2.1 in) clear gap between 7/8 in tapers; 500 mm is as long as the 508 mm bed allows. Brass cups 20 mm deep, heat-rated epoxy, 24 h cure. The card says: heat-proof surface, 30 cm from curtains/blinds, never unattended, dripless 7/8 in tapers only.\n\nNEEDS A TEST BURN before sale (cups glued on a flat top, 7 tapers burned down) and suppliers for the walnut strip and 25 mm flat-base taper cups. The engraver refocuses to the 44.5 mm-wide face of a 25 mm-thick strip (lay it on edge in a jig).\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Walnut strips, cut to 500 mm | Hardware supplier (lumber, wholesale) | Shipped to the engraver |\n| Cut the walnut 6.4 foot | Ponoko | Shipped to the engraver |\n| Engrave the beam face; pack with the foot and the hardware bag | Abbott Trophies (object engraver) | A simple edge jig holds the strip |\n| Brass cups, epoxy, pads, fire-safety card with template | Hardware supplier, drop-shipped to the fabricator | Pre-packed bags |\n| Fit the foot, epoxy the cups (24 h cure), buy candles | Customer | ~10 min + cure; candles not included |\n| Optional DEDICATION (printed on the card) | Andrew | Default has none, so most orders need no touch at all |\n"


@product
def kinara(dedication=DEDICATION):
    beam = Part("beam", BEAM, G.rect(BL, BH), engrave=engrave(), cut=False, thickness=BT,
                poses=[upright(-BL / 2, BT / 2, 0.0)],
                note="BOUGHT 20 x 1-3/4 x 1 in walnut strip; engrave the front (top) face only (green outline = the "
                     "blank). Cups are epoxied onto its flat top by the customer: no holes.")
    foot = Part("foot", "walnut_6", foot_shape(), poses=[Pose((-t6 / 2, -FOOT_L / 2, 0.0), (90, 0, 90))],
                note="Walnut 6.4 saddle foot: straddles the beam at the centre (notch 25.6 mm wide, from the bottom).")
    zb = BH
    comps = [Component("brass_taper_cup", "cyl", (CUP_R, CUP_H), "brass", [Pose((cup_x(i), 0.0, zb)) for i in range(N)])]
    for i in range(N):
        comps.append(Component(f"taper_candle_{i + 1}", "cyl", (CANDLE_R, CANDLE_H), COLOURS[i],
                               [Pose((cup_x(i), 0.0, zb + 3.0))]))
    comps.append(Component("felt_pad", "cyl", (5.0, 0.01), "rubber",
                           [Pose((x, 0.0, 0.0)) for x in (-BL / 2 + 20, -BL / 4, BL / 4, BL / 2 - 20)]))
    summary = (f"Kwanzaa kinara, {BL:.0f} x {FOOT_L:.0f} x {BH:.0f} mm without candles ({BL / 25.4:.1f} x "
               f"{FOOT_L / 25.4:.1f} x {BH / 25.4:.2f} in): a solid walnut beam boldly engraved with two kente "
               f"bands, on one walnut saddle foot, with 7 brass taper cups 3 in apart.")
    prod = Product(
        SLUG, "Kente Band Kinara", 119, "seasonal", summary, [beam, foot], components=comps,
        camera="front_3q", priority=1,
        hardware=[
            "1 x solid walnut strip 1 x 1-3/4 x 20 in (S4S, wholesale), engraved",
            "7 x solid-brass taper candle cups, 25 mm OD x 20 mm, for 7/8 in (22 mm) tapers, flat base",
            "High-temperature 2-part epoxy (J-B Weld type), 2 x 3 ml with a mixing stick - NOT 5-minute epoxy",
            "4 x felt pads 8 mm",
            "Printed fire-safety card with a 1:1 cup-spacing template (candles NOT included: 3 red, 1 black, "
            "3 green 7/8 in dripless tapers)",
        ],
        assembly=[
            "Stick the four felt pads under the beam.",
            "Push the walnut foot down over the middle of the beam, notch first, until it touches the table "
            "(a drop of wood glue in the notch if it is loose).",
            "Lay the printed template on the top of the beam and mark the 7 cup centres, 3 in (76 mm) apart, the "
            "middle one over the foot. Mix the epoxy and glue a brass cup on each mark, upright and centred. Wipe "
            "off any squeeze-out.",
            "Leave it to cure for 24 hours before the first lighting.",
            "Candles: the black candle (umoja) in the centre, three red on the left, three green on the right. Use "
            "7/8 in dripless tapers pushed fully into the cups.",
            "Stand the kinara on a heat-proof surface, at least 30 cm (12 in) from curtains, blinds and anything "
            "that can burn, and never leave lit candles unattended.",
        ],
        sample_text=dedication or "(no text - kente bands only, as in the concept)",
        personalization="DEDICATION: optional family line printed on the card (the beam face carries only the "
                        "bands, as in the concept). Default: none.",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {BEAM: BLANK_COST}
    prod._max_mm = BL
    return prod
