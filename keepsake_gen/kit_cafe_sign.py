"""Kit: floating edge-lit cafe counter sign with a coffee-bean back panel (concept round1 #3).

Layout (world mm, X right, -Y toward the viewer, Z up):
  - Back panel = MDF backer (6 mm, front UV printed with a roasted-bean photo field) + MDF rim
    frame (6 mm, UV printed black) glued on by the customer: a 6 mm deep printed 'bean tray'.
    (2026-10-29 audit fix: no paint, no real beans; see process_notes.)
  - 4 brass standoffs (bought) hold a 6 mm clear acrylic panel 25 mm in front of the rim.
  - A 4-layer black base (24 mm tall) has a slot for the back panel, a slot for the acrylic,
    and an LED channel under the acrylic slot; a USB warm-white LED strip edge-lights
    the acrylic so the back-face engraving glows.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import flat, upright
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# ---------------------------------------------------------------- materials
# 2026-10-29 audit FIX: no paint. All wood parts are Pololu MDF 6 mm (laser-cut edges come off
# dark brown); the visible faces are UV colour printed at Pololu (one print run, no finishing).
MATERIALS.setdefault("mdf_6", dict(
    t=6.0, label='MDF 6 mm (1/4"), laser-cut, edges left dark (Pololu)', render="leather", laser=True))
MATERIALS.setdefault("mdf_6_uv_black", dict(
    t=6.0, label='MDF 6 mm (1/4"), front face UV colour printed matte black (Pololu)',
    render="eng_black", laser=True))
MATERIALS.setdefault("mdf_6_uv_beans", dict(
    t=6.0, label='MDF 6 mm (1/4"), front face UV colour printed: roasted-coffee-bean photo field '
                 'with a matte-black border (Pololu)', render="eng_black", laser=True))
MATERIALS.setdefault("acrylic_clear_6_cast", dict(
    t=6.0, label='Cast acrylic, clear 6 mm (1/4"), laser-polished edges (edge-lit)',
    render="acrylic_clear", laser=True))

BLK, BLKP, BEAN, ACR = "mdf_6", "mdf_6_uv_black", "mdf_6_uv_beans", "acrylic_clear_6_cast"
TB, TA = MATERIALS[BLK]["t"], MATERIALS[ACR]["t"]

# ---------------------------------------------------------------- dimensions
PW, PH = 406.0, 242.0          # back panel (16 in wide); bottom 12 mm sits in the base slot
RIM, RIM_BOT = 18.0, 30.0      # rim width (sides/top) and bottom (12 mm buried + 18 visible)
AW, AH = 380.0, 234.0          # acrylic; bottom 12 mm sits in the base slot
GAP = 25.0                     # standoff length = air gap rim -> acrylic
BL, BD, NL = 420.0, 65.0, 4    # base length, depth, number of 6 mm layers
Z0 = 12.0                      # panel/acrylic bottom (top of base layer 2)
SO_R, SO_CAP = 9.5, 10.0       # 19 mm standoff, cap length
SO_X = 34.0                    # standoff centre from the back panel's side edges
SO_ZB, SO_ZT = 38.0, PH - 34.0 # standoff centre heights in back-panel coordinates
HOLE_BACK, HOLE_ACR = 6.6, 7.0 # M6 clearance in the panel, acrylic hole for the cap stud
LED_CH_L, LED_CH_W = 360.0, 12.0

# world Y planes
Y_BACK = 0.0                   # back face of the backer
Y_RIM = -2 * TB                # front face of the rim
Y_ACR_BACK = Y_RIM - GAP
Y_ACR_FRONT = Y_ACR_BACK - TA
BASE_Y0 = Y_ACR_FRONT - 14.0   # front edge of the base
BASE_REAR = 8.0


def stroke(pts, w=1.6, smooth=False):
    return LineString(pts).buffer(w / 2, quad_segs=6, cap_style="round")


def arc(cx, cy, rx, ry, a0, a1, n=48):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def ell_ring(cx, cy, rx, ry, w=1.6):
    return G.ellipse(cx, cy, rx + w / 2, ry + w / 2).difference(G.ellipse(cx, cy, rx - w / 2, ry - w / 2))


def leaf(x, y, ang, L=26.0, W=11.0, w=1.3):
    """Outlined pointed leaf with a midrib and two side veins, base at (x, y), pointing at `ang`."""
    n = 24
    top = [(L * i / n, W / 2 * math.sin(math.pi * i / n) ** 0.9 * (1 - 0.25 * i / n)) for i in range(n + 1)]
    bot = [(px, -py) for px, py in reversed(top)]
    body = Polygon(top + bot[1:-1])
    outline = body.difference(body.buffer(-w))
    rib = stroke([(1.5, 0), (L - 2.5, 0)], w * 0.8)
    veins = unary_union([stroke([(L * f, 0), (L * f + 4.5, s * W * 0.28)], w * 0.7)
                         for f in (0.35, 0.6) for s in (1, -1)])
    g = unary_union([outline, rib, veins]).intersection(body)
    g = unary_union([g, outline])
    g = affinity.rotate(g, ang, origin=(0, 0))
    return affinity.translate(g, x, y)


def bean(cx, cy, rx=4.2, ry=6.0, ang=0.0):
    """Filled coffee bean with the centre crease cut out."""
    b = G.ellipse(0, 0, rx, ry)
    crease = LineString([(0.6, -ry * 0.85), (-0.9, -ry * 0.3), (0.9, ry * 0.3), (-0.6, ry * 0.85)]).buffer(0.55)
    g = b.difference(crease)
    g = affinity.rotate(g, ang, origin=(0, 0))
    return affinity.translate(g, cx, cy)


def branch(side):
    """Coffee branch on the left of the cup (side=-1 mirrors to the right)."""
    p0, p1, p2 = (146.0, 124.0), (104.0, 122.0), (60.0, 170.0)   # from beside the saucer, out and up
    stem_pts = [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                 (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
                for t in [i / 40 for i in range(41)]]
    stem = LineString(stem_pts)
    g = [stem.buffer(0.9)]
    spec = [(0.10, 1, 26, 11), (0.22, -1, 28, 12), (0.36, 1, 30, 12), (0.50, -1, 28, 11.5),
            (0.64, 1, 26, 11), (0.78, -1, 24, 10), (0.98, 0, 20, 9)]
    for t, s, L, W in spec:
        p = stem.interpolate(t, normalized=True)
        q = stem.interpolate(min(t + 0.02, 1), normalized=True)
        a = math.degrees(math.atan2(q.y - p.y, q.x - p.x))
        g.append(leaf(p.x, p.y, a + s * 48 if s else a, L, W))
    # cherry clusters (filled dots with a highlight hole)
    for t, d in ((0.15, (-2, -8)), (0.43, (2, -8)), (0.70, (0, -7))):
        p = stem.interpolate(t, normalized=True)
        for k, (ox, oy) in enumerate(((0, 0), (5.5, -2.5), (-5, -3))):
            c = G.circle(p.x + d[0] + ox, p.y + d[1] + oy, 2.8, 16)
            g.append(c.difference(G.circle(p.x + d[0] + ox - 0.8, p.y + d[1] + oy + 0.8, 0.7, 8)))
    art = unary_union(g)
    if side > 0:
        art = affinity.scale(art, -1, 1, origin=(AW / 2, 0))
    return art


def cafe_art():
    cx = AW / 2
    w = 1.7
    parts = []
    # saucer
    parts += [ell_ring(cx, 112, 64, 9.5, w), stroke(arc(cx, 112, 36, 4.2, 200, 340), w * 0.8)]
    # cup bowl: rim ellipse + U-shaped body
    rim_y, rx = 168.0, 40.0
    parts.append(ell_ring(cx, rim_y, rx, 6.5, w))
    body = arc(cx, rim_y, rx, 50, 180, 360, 60)
    body = [(x, max(y, 114.5)) for x, y in body]
    parts.append(stroke(body, w))
    # flat foot
    parts.append(stroke([(cx - 20, 114.5), (cx + 20, 114.5)], w))
    # coffee surface line inside the rim
    parts.append(stroke(arc(cx, rim_y + 0.5, 33, 3.6, 195, 345), w * 0.8))
    # handle (two concentric arcs)
    parts.append(stroke(arc(cx + 40, 151, 15, 11.5, -95, 88), w))
    parts.append(stroke(arc(cx + 40, 151, 8.5, 5.5, -95, 88), w * 0.8))
    # shading hatch on the left of the bowl
    for i, a in enumerate((196, 204, 212)):
        p = arc(cx, rim_y, rx - 5 - i * 1.5, 46 - i * 4, a, a + 40, 16)
        parts.append(stroke(p, 1.0))
    # steam: three S-curves
    for dx, y0, y1, amp, ph in ((-12, 178, 214, 4.5, 0.0), (0, 176, 228, 6.0, 1.6), (12, 178, 210, 4.0, 3.2)):
        pts = [(cx + dx + amp * math.sin(ph + 2 * math.pi * (y - y0) / 34.0), y)
               for y in [y0 + (y1 - y0) * i / 50 for i in range(51)]]
        parts.append(stroke(pts, w * 0.95))
    cup = unary_union(parts)
    # branches either side
    art = unary_union([cup, branch(-1), branch(1)])
    # lettering
    words = G.text("THE DAILY GRIND", "serif", 25.0, cx, 62, "center", tracking=2.5, max_w=300)
    # divider: rule - leaf - bean - leaf - rule
    div_y = 40.0
    divider = unary_union([
        stroke([(cx - 112, div_y), (cx - 30, div_y)], 1.5),
        stroke([(cx + 30, div_y), (cx + 112, div_y)], 1.5),
        bean(cx, div_y, 4.6, 6.6),
        leaf(cx - 9, div_y, 180 + 10, 17, 8, 1.1),
        leaf(cx + 9, div_y, -10, 17, 8, 1.1),
    ])
    return unary_union([art, words, divider]).buffer(0)


# ---------------------------------------------------------------- parts
def standoff_centres_panel():
    return [(x, z) for x in (SO_X, PW - SO_X) for z in (SO_ZB, SO_ZT)]


def back_panel_parts():
    holes = unary_union([G.circle(x, z, HOLE_BACK / 2) for x, z in standoff_centres_panel()])
    opening = G.rect(PW - 2 * RIM, PH - RIM - RIM_BOT, RIM, RIM_BOT)
    pads = unary_union([G.rect(36, 36, x - 18, z - 18) for x, z in standoff_centres_panel()])
    bean_area = opening.difference(pads).buffer(-0.5)
    backer = Part("back_panel_backer", BEAN, G.rrect(PW, PH, 3.0).difference(holes),
                  photo=bean_area, poses=[upright(-PW / 2, Y_BACK, Z0)],
                  note="UV print the FRONT face (Pololu): full-colour photo of a bed of dark-roast whole "
                       "beans inside the tray opening (photo guide = tray), matte black outside it. "
                       "Artwork: 09_Ideabook/concepts/round2/03b-cafe-sign-beans.png style, 600 dpi")
    frame = G.rrect(PW, PH, 3.0).difference(opening.difference(pads))
    frame = frame.buffer(1.5, quad_segs=6).buffer(-1.5, quad_segs=6)       # soften inner corners
    frame = G.rrect(PW, PH, 3.0).intersection(frame).difference(holes)
    rim = Part("back_panel_bean_rim", BLKP, frame, poses=[upright(-PW / 2, Y_BACK - TB, Z0)],
               note="Front face UV printed matte black (same print run as the backer). Glued onto the "
                    "backer by the customer; frames the printed bean field 6 mm deep")
    return backer, rim, opening, pads


def acrylic_part():
    holes = unary_union([G.circle(x - (PW - AW) / 2, z, HOLE_ACR / 2) for x, z in standoff_centres_panel()])
    shape = G.rrect(AW, AH, 4.0)
    # square bottom corners where it drops into the slot
    shape = unary_union([shape, G.rect(AW, 20)]).difference(holes)
    eng = cafe_art()
    return Part("front_acrylic_engraved", ACR, shape, engrave=eng, engrave_face="bottom",
                poses=[upright(-AW / 2, Y_ACR_BACK, Z0)],
                note="Engrave the BACK face (file is mirrored); peel film after engraving. "
                     "Edge-lit from the bottom edge - leave the laser-cut bottom edge unsanded")


def base_parts():
    def ly(world_y):
        return world_y - BASE_Y0
    c = SLOT_CLEARANCE
    outline = G.rrect(BL, BD, 3.0)
    acr_slot = G.rect(AW + 0.3, TA + c, (BL - AW - 0.3) / 2, ly(Y_ACR_FRONT) - c / 2)
    pan_slot = G.rect(PW + 0.3, 2 * TB + c, (BL - PW - 0.3) / 2, ly(Y_RIM) - c / 2)
    ch_y = ly((Y_ACR_FRONT + Y_ACR_BACK) / 2) - LED_CH_W / 2
    channel = G.rect(LED_CH_L, LED_CH_W, (BL - LED_CH_L) / 2, ch_y)
    cable = G.rect(8.0, BD - ch_y - LED_CH_W + 1.0, BL / 2 + LED_CH_L / 2 - 14, ch_y + LED_CH_W - 0.5)
    x0, y0 = -BL / 2, BASE_Y0
    solid = Part("base_layer_1_bottom", BLK, outline, poses=[flat(x0, y0, 0)],
                 note="Bottom layer. Stick 4 felt/rubber pads underneath")
    led = Part("base_layer_2_led_channel", BLK, outline.difference(unary_union([channel, cable])),
               poses=[flat(x0, y0, TB)],
               note="LED strip lies in the channel; the cable exits through the rear notch")
    sl = outline.difference(unary_union([acr_slot, pan_slot]))
    slotted = Part("base_layer_3_slotted", BLK, sl, poses=[flat(x0, y0, 2 * TB)],
                   note="Front slot holds the acrylic, rear slot holds the back panel")
    top = Part("base_layer_4_top", BLKP, sl, poses=[flat(x0, y0, 3 * TB)],
               note="Same outline as layer 3; top face UV printed matte black")
    return [solid, led, slotted, top]


def components(opening, pads):
    comps = []
    # brass standoff barrels (rim -> acrylic) and caps (front of acrylic)
    so = [(-PW / 2 + x, Z0 + z) for x, z in standoff_centres_panel()]
    comps.append(Component("brass_standoff_barrel", "cyl", (SO_R, GAP), "brass",
                           [Pose((x, Y_RIM, z), (90, 0, 0)) for x, z in so]))
    comps.append(Component("brass_standoff_cap", "cyl", (SO_R, SO_CAP), "brass",
                           [Pose((x, Y_ACR_FRONT, z), (90, 0, 0)) for x, z in so]))
    # (2026-10-29) no loose/glued beans any more: the bean field is UV printed on the backer
    # LED strip lying on base layer 1 in the channel, under the acrylic edge
    comps.append(Component("led_strip_warm_white", "box", (LED_CH_L - 10, 8.0, 2.0), "cream",
                           [Pose((-(LED_CH_L - 10) / 2, (Y_ACR_FRONT + Y_ACR_BACK) / 2 - 4.0, TB))]))
    return comps


FULFILMENT_TOUCH = ("\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut the 7 MDF parts (backer, rim, 4 base layers) and cut + back-engrave the clear 6 mm acrylic panel | "
    "Fabricator (Pololu) | One vendor, one order: MDF, clear acrylic, engraving and UV print are all Pololu items |\n"
    "| UV print: bean-photo field + black border on the backer, matte black on the rim and the base top layer | "
    "Fabricator (Pololu) | Gang all three faces into ONE print layout (one $50 setup). The bean photo is a stock "
    "asset, the same for every order, so the layout never changes. No paint, no sealer, no finishing |\n"
    "| 4 brass standoffs, USB LED strip, wood glue, felt pads | Hardware supplier (catalog) | Pre-counted bag |\n"
    "| Assembly (about 45 min + glue time) | Customer | Printed assembly card / QR video in the box. No beans, "
    "no paint, no sealer |\n"
    "| Per-order text: edit the personalised text, run `python run_kits.py cafe-sign`, proof and send the "
    "changed SVG(s) | Andrew | Remove it with the shared order form: it writes the text fields, runs the "
    "generator and emails the changed SVG + proof PNG to the fabricator; Andrew only answers yes/no on the proof |\n"
    "| Business logo per order | Andrew (vector check) | Make the order form require an SVG / PDF logo, or offer "
    "only the stock cup art, so no tracing is needed |\n"
    "| Pairing the hardware bag with the fabricator's boards | Andrew (only while Pololu does not stock the bags) | "
    "Remove it: the supplier ships pre-counted bags, labelled by kit SKU, to Pololu in bulk, or straight to the "
    "customer |\n"
    "| First article / test cut (6.15 mm acrylic slot, 12.15 mm back-panel slot in MDF) + one UV print proof "
    "of the bean field | Andrew (once) | Fold it into the single batched test-cut order |\n\n"
    "No stain, paint, sealer or oil by anyone: the black is UV ink, the bean bed is a UV-printed photo.")

COST_NOTE = ("Cost (costing.py method and rates, unverified; batch of 10, same $23 hardware + box estimate for "
             "both versions): old painted-ply + real-bean build $233 per unit (-56% margin at $149); this fix "
             "$249 (-67%) because the UV print (bean field, rim, base top: ~$32 + one $50 setup / 10) replaces "
             "the paint that the old figure never costed. The clear acrylic's engraving at costing.py's $1/sq in "
             "($71) is the largest line. Price kept at $149 (audit: fine for a B2B cafe sign). costing.py's "
             "engraving and cut rates are guesses: get a real Pololu quote (cut + engrave + UV print) before "
             "pricing; if it confirms these rates the sign needs ~$199 or a smaller cup/branch engraving.")


@product
def cafe_sign():
    backer, rim, opening, pads = back_panel_parts()
    acr = acrylic_part()
    parts = [backer, rim, acr] + base_parts()
    return Product(
        "cafe-sign", "Floating Edge-Lit Cafe Sign", 149, "sign",
        f"Floating edge-lit counter sign, {BL:.0f} x {BD:.0f} x {Z0 + PH:.0f} mm overall "
        f"(16.5 x 2.6 x 10 in): 406 x 242 mm matte-black back panel whose 6 mm deep tray shows a "
        f"full-colour UV-printed bed of roasted coffee beans, a 380 x 234 mm clear 6 mm acrylic front "
        f"engraved with a coffee cup and \"THE DAILY GRIND\" floating 25 mm in front on 4 brass standoffs, "
        f"and a 24 mm black base that hides a warm-white USB LED strip edge-lighting the acrylic so the "
        f"engraving glows.",
        parts, components=components(opening, pads), priority=1, camera="front_3q", stand="table",
        hardware=[
            "4 x brass sign standoffs, 19 mm dia x 25 mm barrel + 10 mm cap, M6 (each with M6 x 20 mm screw from the back)",
            "1 x warm-white (3000 K) 5 V USB LED strip, 8 mm wide, cut to 350 mm, adhesive-backed, 1.5 m USB cable with inline switch",
            "1 x wood glue, 1 oz, for the rim and the 4 base layers",
            "4 x self-adhesive felt pads for the base",
        ],
        assembly=[
            "Peel the protective film off the acrylic. Keep it clean; handle by the edges.",
            "Glue the 4 base layers into a block in order: layer 1 (solid) at the bottom, layer 2 (LED channel) "
            "next with its cable notch to the rear, then layer 3 (slotted, plain) and layer 4 (slotted, black "
            "printed face UP). Line the outlines up, clamp or weigh down flat for 1 hour. Stick the felt pads underneath.",
            "Glue the black rim frame onto the printed face of the backer with a thin bead of wood glue (keep glue "
            "off the bean print), lining up the edges and the 4 standoff holes (push a pencil through the holes to "
            "align). Weigh down flat for 1 hour.",
            "Push an M6 screw through each hole from the back of the panel and thread a standoff barrel onto it "
            "on the front. Tighten by hand.",
            "Remove the backing from the LED strip and press it into the bottom of the channel through the "
            "front slot, LEDs facing up, cable leading out through the rear notch.",
            "Stand the back panel (bean print facing forward) in the rear slot of the base.",
            "Lower the acrylic into the front slot so its ends rest on the base ledges above the LEDs, lining "
            "its 4 holes up with the barrels. Screw the 4 brass caps through the acrylic into the barrels.",
            "Plug the USB cable into any USB charger and switch on: the engraving glows warm white.",
        ],
        sample_text="THE DAILY GRIND (coffee cup with steam, coffee branches, bean divider)",
        personalization="Business name (1 line) and optional logo in place of the coffee cup",
        process_notes=(
            "AUDIT FIX 2026-10-29 (AUDIT_1 #3): (1) no paint: the 'birch painted matte black' parts are now "
            "MDF 6 mm from Pololu with the visible faces UV printed matte black (laser-cut MDF edges come off "
            "dark brown, so no edge finishing either). (2) Beans: real beans glued in by the customer were a "
            "quality risk (oil bleeding into the glue, smell, loose beans rattling behind the acrylic over "
            "months), so the bean bed is now a full-colour UV print of roasted beans on the backer, inside the "
            "6 mm black rim. It looks like the concept's bean tray through the acrylic, ships finished, never "
            "goes stale, and keeps the kit to one vendor. Trade-off: it is flat; a cafe that wants real beans "
            "can still glue its own on top of the print. (3) The LED glow is rendered: see "
            "05_3D_Models/cafe-sign/cafe-sign_lit.png (cafe_sign_lit.py). Gallery/lifestyle photos must be "
            "regenerated from the new renders (no walnut backer).\n\n"
            "Vendor split: everything at Pololu in one order. MDF 6 mm (7 parts), clear cast acrylic 6 mm "
            "(the engraved front), back-face engraving and one UV print layout are all Pololu stock services; "
            "nothing in the kit needs Ponoko (no walnut, no coloured acrylic). Hardware is drop-shipped.\n\n"
            "Laser parts: 7 MDF 6 mm pieces on 2 sheets of 600 x 400 mm, and 1 clear 6 mm cast acrylic panel. "
            "Engrave the acrylic on the back face (mirrored file) so the front stays smooth and the edge light "
            "catches the engraving. Do a test cut of the 6.15 mm acrylic slot and the 12.15 mm back-panel slot.\n\n"
            + COST_NOTE + FULFILMENT_TOUCH),
    )
