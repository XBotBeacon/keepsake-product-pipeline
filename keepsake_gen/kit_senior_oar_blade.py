"""Niche kit (2026-12, high-school / college rowers' senior gifts): senior rowing oar on a slot-together bracket.

Concept: 09_Ideabook/image_queue/out/concept/senior-oar-blade/main.png: a 450 mm birch oar (round shaft, handle knob)
with a hatchet blade in navy / white / navy stripes and "ELENA ROSS" across the white stripe, resting in two notched
birch cradles on a long, low, reclined birch board (rounded left end, chamfered right end); "VARSITY 8+ 3 SEAT
2024-2027" in dark engraving under the oar.

Distinct from team-paddle (one walnut signing paddle) and flight-paddle (bought beer-flight blank).

Revision 2 (coordinator review, 3.5/5 -> target 4/5): long low board reclined 18 deg instead of a tall upright panel;
a bought 5/8 in birch dowel shaft (reads round) with a two-disc laser-cut handle knob; the shaft line moved to an
engraving on the board just below the oar; the cradles pass through the board and become the rear kickstand legs.

Parts (4 part types, 6 pieces, all Pololu, no finger joints) + 1 bought dowel:
  board     birch 3, 380 x 110 mm, reclined 18 deg, shaft line engraved, two cradle slots.
  cradle    birch 3 x 2: front U-notch cradle + through-board tongue + rear kickstand leg in one piece.
  knob      birch 3 x 2 discs, 26 mm, glued on the dowel's handle end.
  blade     white cast acrylic 3, UV colour printed (navy stripes + the name in walnut brown), epoxied to the dowel end.
  dowel     bought 5/8 in (15.9 mm) x 12 in birch dowel = the shaft.

World: board front-bottom edge on y = 0, z = 0; oar handle end x = 0; viewer at -Y; mm.
Board frame: u = distance in front of the board face, v = distance up the board face.
Rebuild:
  python run_kits.py senior-oar-blade
  blender -b --factory-startup --python blender_build.py -- --no-render senior-oar-blade
  blender -b --factory-startup --python fixkit_post.py -- --samples 64 senior-oar-blade
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

if __name__ == "__main__":
    print(__doc__)
    raise SystemExit(0)

from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import fixkit_post  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from builders import T  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
import r12_corp as R  # noqa: E402

SLUG = "senior-oar-blade"
NAME = "ELENA ROSS"
SHAFT_TEXT = "VARSITY 8+ 3 SEAT 2024-2027"

UVW = "acrylic_white_3_uv"
model.MATERIALS.setdefault(UVW, dict(
    t=3.0, label='Cast acrylic, white 3 mm, UV colour printed (Pololu)', render="cream", laser=True))
costing.RATES.setdefault(UVW, ("Pololu",) + tuple(costing.RATES["acrylic_white_3"][1:]))

MW = "birch_3"
tB = tH = T(MW)
SC = SLOT_CLEARANCE
FONT = "clean_bold"                 # Outfit SemiBold (OFL)

NAVY = (10, 24, 118)
INK = (70, 36, 14)                  # walnut brown, like the concept's lettering
WHITE = (246, 245, 240)

# ------------------------------------------------------------------ dimensions (mm)
L_OAR = 450.0
DOW_R, DOW_L = 15.875 / 2, 304.8    # bought 5/8 x 12 in dowel
KNOB_R, KNOB_N = 13.0, 2            # handle knob: 2 stacked birch discs
X_DOW = KNOB_N * tB                 # dowel starts behind the knob discs
BL_X0 = 255.0                       # blade neck start (oar x); dowel overlaps it by ~56 mm
THETA = 18.0                        # board recline from vertical, degrees
BX0, BW, BH = 35.0, 380.0, 110.0    # board x-start (oar x), length, height
BR_L, BR_R, CHAMF = 14.0, 6.0, 40.0
V_C = 78.0                          # dowel centre, up the board face
U_C = DOW_R + 5.0                   # dowel centre in front of the board face (5 mm clear)
LIP = 6.0
CRADLE_X = (70.0, 230.0)            # cradle centre lines, oar x
CR_V0, CR_TOP = 20.0, V_C + 9.0     # cradle front part: bottom / top up the board
VS0, VS1 = 12.0, 55.0               # through-board tongue = board slot (v range)
CAP_SH, CAP_NAME = 7.0, 15.0
TEXT_V = 38.0                       # shaft-line baseline up the board

PRICE = 69
PACK10 = 65                         # per oar, team order of 10
HW_COST = 1.50      # ESTIMATE: 5/8 x 12 in birch dowel 0.60, wood-glue sachet 0.30, 5-min epoxy sachet 0.40, 2 felt dots 0.20
BOX = 2.25          # ESTIMATE: 470 x 150 x 50 mm kraft kit mailer + printed card
EXTRAS = (round(HW_COST + BOX, 2),
          "5/8 x 12 in birch dowel, glue + epoxy sachets, 2 felt dots, 470 mm kraft mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

_S, _C = math.sin(math.radians(THETA)), math.cos(math.radians(THETA))


def W(u, v):
    """Board frame (u in front of the face, v up the face) -> world (y, z)."""
    return (-u * _C + v * _S, u * _S + v * _C)


def lean_pose(x, u_back, v0):
    """Pose of a flat part lying on the board frame: local x -> world x, local y -> up the board,
    thickness toward the viewer from its back face at u_back."""
    y, z = W(u_back, v0)
    return Pose((x, y, z), (90.0 - THETA, 0, 0))


def _round(g, r_out, r_in):
    """Round convex corners by r_out and concave ones by r_in."""
    return g.buffer(r_in, join_style="round").buffer(-r_in, join_style="round") \
            .buffer(-r_out, join_style="round").buffer(r_out, join_style="round")


# ------------------------------------------------------------------ blade (oar-local: x along the oar, y = 0 dowel axis)
def blade_outline():
    """Hatchet blade: the shaft along the top edge, the bottom sweeping down to a 90 mm tip."""
    k = (450.0 - BL_X0) / 170.0                     # profile measured on the concept, 280..450 -> BL_X0..450
    X = lambda x: BL_X0 + (x - 280.0) * k          # noqa: E731
    r = DOW_R
    top = [(X(268.0), r), (X(330.0), 11.0), (X(390.0), 14.2), (446.0, 18.0)]
    tip = [(449.0, 9.0), (450.0, -30.0), (447.5, -60.0), (444.0, -72.0)]
    bot = [(X(410.0), -64.0), (X(372.0), -51.0), (X(338.0), -35.0), (X(312.0), -21.0), (X(294.0), -11.5),
           (X(286.0), -r), (X(268.0), -r)]
    g = _round(Polygon(top + tip + bot), 5.0, 10.0)
    return g.intersection(G.rect(400.0, 200.0, BL_X0, -100.0)).buffer(0)


def stripe_white(blade):
    k = (450.0 - BL_X0) / 170.0
    X = lambda x: BL_X0 + (x - 280.0) * k          # noqa: E731
    band = Polygon([(X(298.0), 5.0), (470.0, -1.6), (470.0, -47.5), (X(320.0), -16.0)])
    return blade.intersection(band)


def name_geom(name=NAME):
    cx, cy = 388.0, -16.0
    g = G.text(name.upper(), FONT, CAP_NAME, cx, cy - CAP_NAME / 2, "center", 0.6, max_w=108.0)
    return affinity.rotate(g, -2.5, origin=(cx, cy)).buffer(0.35)


# ------------------------------------------------------------------ board + cradles
def board_shape():
    b = G.rect(BW, BH, BX0, 0.0)
    b = b.difference(Polygon([(BX0 + BW - CHAMF, BH + 1), (BX0 + BW + 1, BH + 1), (BX0 + BW + 1, BH - CHAMF)]))
    left = _round(b, BR_L, 0.1).intersection(G.rect(BW / 2, BH, BX0, 0))
    right = _round(b, BR_R, 0.1).intersection(G.rect(BW / 2, BH, BX0 + BW / 2, 0))
    b = unary_union([left, right, G.rect(2.0, BH - CHAMF, BX0 + BW / 2 - 1.0, 0.0)]).buffer(0)
    slots = [G.rect(tH + SC, VS1 - VS0 + SC, cx - (tH + SC) / 2, VS0 - SC / 2) for cx in CRADLE_X]
    return b.difference(unary_union(slots))


def board_engrave(text=SHAFT_TEXT):
    cx = sum(CRADLE_X) / 2
    max_w = CRADLE_X[1] - CRADLE_X[0] - 30.0
    return G.text(text.upper(), FONT, CAP_SH, cx, TEXT_V, "center", 0.5, max_w=max_w).buffer(0.1)


def _bf(poly_uv):
    """Board-frame polygon -> cradle-local (X = -world y, Y = world z)."""
    out = []
    for u, v in poly_uv:
        y, z = W(u, v)
        out.append((-y, z))
    return Polygon(out)


def cradle_shape():
    """Front U-cradle + tongue through the board slot + rear kickstand leg, one piece in the y-z plane."""
    rn = DOW_R + 0.25
    d = U_C + rn + LIP
    front = G.rect(d, CR_TOP - CR_V0, 0.0, CR_V0)
    front = _round(front, 3.0, 0.1)
    notch = unary_union([G.circle(U_C, V_C, rn, 64), G.rect(2 * rn, CR_TOP, U_C - rn, V_C)])
    front = front.difference(notch)
    tongue = G.rect(tB + 0.02, VS1 - VS0, -tB - 0.01, VS0)
    zmin = W(-tB, 0.0)[1]                               # board's back-bottom edge = the desk
    yf0 = (VS0 + 1.0 - zmin * _C) / _S                  # foot y where the leg is still inside the slot range
    p_lo, p_hi = W(-tB - 0.01, VS0), W(-tB - 0.01, VS1)
    leg_world = Polygon([p_lo, p_hi, (yf0 + 12.0, zmin), (yf0, zmin)])
    # board frame of the leg (to union in one coordinate system)
    leg = Polygon([(-y * _C + z * _S, y * _S + z * _C) for y, z in leg_world.exterior.coords])
    leg = leg.difference(G.rect(30.0, 200.0, -tB, -50.0))  # nothing of the leg in front of the board back
    g = unary_union([front, tongue, leg]).buffer(0)
    # board frame -> cradle local
    loc = _bf(list(g.exterior.coords))
    return Polygon(loc.exterior.coords, [ _bf(list(i.coords)).exterior.coords for i in g.interiors]).buffer(0)


# ------------------------------------------------------------------ product
NOTES = """Niche list: high-school and college rowers' senior gifts (typical US$30-60; teams also buy in bulk). Built from the 2026-12 concept image. Price ${price} is an estimate.

**Design (revision 2).** A {loar:.0f} mm oar lies in two notched birch cradles on a long, low birch board ({bw:.0f} x {bh:.0f} mm, rounded left end, chamfered right end) that reclines {th:.0f} deg on a desk. The shaft is a bought 5/8 in (15.9 mm) x 12 in birch dowel, so it reads round as in the concept, with a two-disc laser-cut birch handle knob glued on its end. The blade is white cast acrylic 3 mm, UV-printed with navy top and bottom stripes and "{name}" in walnut brown across the white stripe; it is epoxied to the front of the dowel's last 56 mm and overhangs the board's right end. "{shaft}" ({cs:.1f} mm caps) is engraved dark on the board just under the oar (a dowel can't be flat-bed engraved). Each cradle is ONE piece: the U-cradle in front, a tongue through the board slot, and a kickstand leg behind that holds the recline. No club blade designs, crests or college marks.

**Name printed, not engraved (decision for Andrew).** The spec says engraved. Engraving white acrylic frosts it white-on-white (unreadable); engraving navy acrylic would make white letters on navy, the opposite of the concept. UV print gives the concept's look from ONE acrylic part.

**Wall option dropped.** The cradle legs that hold the recline stick out 50 mm behind the board, so this version is a desk piece. A flat-backed wall version would need different cradles.

**Profit choices.** A bought dowel instead of a cut shaft (saves ~$4 of cut length); one acrylic part instead of navy + white layers; every laser part is 3 mm birch; the cradles double as the kickstand; the only engraving is the one shaft line.

**Vendor split.** All laser work is Pololu (Las Vegas), one order: birch 3 parts cut and engraved; the white acrylic blade cut and UV-printed (Pololu UV colour printing, $50 setup per print layout: gang a batch of names on one layout). The dowel, glue, epoxy and felt dots drop-ship from the hardware supplier.

Test cut: the 3.15 mm slots must hold the cradle tongues square; check the recline sits steady on the two legs and the board's bottom edge.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> name + shaft line into the files (`python run_kits.py senior-oar-blade` with the order's text) | **Store automation (not built yet; Andrew today)** | Cradles and knob never change; the board engraving and the blade print change per order. Gang 10 names on one UV layout |
| Cut + engrave the board, cut 2 cradles + 2 knob discs (birch 3); cut the white acrylic blade and UV print it; pack flat | Fabricator (Pololu, one order) | Comes off the laser finished: no paint, stain or sanding; acrylic film left on the back |
| 5/8 x 12 in birch dowel, glue + epoxy sachets, felt dots | Hardware supplier, drop-shipped to Pololu | Stock items |
| Glue the knob discs on the dowel, epoxy the blade on, push the cradles into the board, set the oar in | Customer (~10 min + 1 h glue) | |
| First article | Andrew (once) | Check the dowel sits in the notches, the recline is steady, and the print colours match the navy proof |
"""


@product
def senior_oar_blade(name=NAME, shaft_text=SHAFT_TEXT):
    fixkit_post.reset(SLUG)
    blade = blade_outline()
    white = stripe_white(blade)
    navy = blade.difference(white)
    nm = name_geom(name)
    bx0, by0 = blade.bounds[0], blade.bounds[1]
    bl = affinity.translate(blade, -bx0, -by0)
    layers = [(affinity.translate(navy, -bx0, -by0), NAVY), (affinity.translate(nm, -bx0, -by0), INK)]
    fixkit_post.uv_print(SLUG, "blade", bl, layers, bg=WHITE)

    u_blade = U_C + DOW_R                       # blade back face rests on the dowel's front
    yc, zc = W(U_C, V_C)
    parts = [
        Part("board", MW, board_shape(), engrave=board_engrave(shaft_text), poses=[lean_pose(0.0, -tB, 0.0)],
             note=f"Baltic birch 3 mm board, rounded left end, chamfered right end, \"{shaft_text}\" engraved; "
                  "two 3.15 x 43.15 mm cradle slots."),
        Part("cradle", MW, cradle_shape(),
             poses=[Pose((cx + tH / 2, 0.0, 0.0), (90, 0, -90)) for cx in CRADLE_X],
             note="Baltic birch 3 mm: U-cradle for the dowel in front, tongue through the board, kickstand leg "
                  "behind. 2 per kit."),
        Part("knob", MW, G.circle(0.0, 0.0, KNOB_R, 64),
             poses=[Pose((i * tB, yc, zc), (0, 90, 0)) for i in range(KNOB_N)],
             note="Baltic birch 3 mm disc, 26 mm: two glued on the dowel's handle end = the knob. 2 per kit."),
        Part("blade", UVW, bl, photo=bl.buffer(-0.01), poses=[lean_pose(bx0, u_blade, V_C + by0)],
             note=f"White cast acrylic 3 mm, UV printed: navy stripes + \"{name}\" in walnut brown. Epoxied on the "
                  "dowel end."),
    ]
    zmin = W(-tB, 0.0)[1]
    yf0 = (VS0 + 1.0 - zmin * _C) / _S
    comps = [
        Component("dowel_5_8in", "cyl", (DOW_R, DOW_L), "birch", [Pose((X_DOW, yc, zc), (0, 90, 0))],
                  note="included: bought 5/8 x 12 in birch dowel (the shaft)"),
        Component("felt_dot", "cyl", (4.0, 0.01), "rubber",
                  [Pose((cx, yf0 + 6.0, zmin)) for cx in CRADLE_X], note="included"),
    ]
    depth = W(U_C + DOW_R + LIP, 0)[0]
    summary = (f"Senior rowing oar, {L_OAR:.0f} x 90 mm (17.7 x 3.5 in), resting in two birch cradles on a reclined "
               f"birch board {BW:.0f} x {BH:.0f} mm: a round birch dowel shaft with a handle knob, a white acrylic "
               f"hatchet blade UV-printed in navy stripes with \"{name}\", and \"{shaft_text}\" engraved under the "
               f"oar. Desk display, about {L_OAR:.0f} x {yf0 + 12 - depth:.0f} x {BH * _C + 10:.0f} mm.")
    prod = Product(
        SLUG, "Senior Rowing Oar", PRICE, "gift", summary, parts, components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=["1 x birch dowel 5/8 in x 12 in (15.9 x 305 mm) - the oar shaft",
                  "Wood-glue sachet (~3 ml)", "5-minute epoxy sachet (~2 ml), for the blade",
                  "2 x self-adhesive felt dots 8 mm (under the cradle legs)"],
        assembly=[
            "Knob: glue the two birch discs together, then onto one end of the dowel, centred. Let it set 15 min.",
            "Blade: peel the film off the acrylic blade. Mix the epoxy and spread it along the last 56 mm of the "
            "dowel's other end. Lay the blade's back on it, printed side up, its narrow neck flush with the dowel "
            "end's top and bottom. Prop it flat and let it cure 1 hour.",
            "Push each cradle's tongue through a slot in the board from the front, U-notch at the top and facing "
            "forward, until its shoulders touch the board. A drop of wood glue in each slot. Stick a felt dot under "
            "each leg's foot.",
            "Stand the board on its bottom edge and the two legs, engraving facing you, and lay the oar in the two "
            "notches, blade to the right.",
        ],
        sample_text=f"{name} / {shaft_text}",
        personalization="NAME on the blade (up to ~14 characters) and the SHAFT line engraved under the oar (boat, "
                        "seat, years; up to ~30 characters). Longer text is shrunk to fit.",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = BW
    # r12_corp's helper skips UV print; add it as costing.product_costs does (area x $/sq ft + $50 setup / 10)
    uv = sum(p.photo.area for p in parts if p.photo is not None) / 92903.04 * costing.UV_SQFT + costing.UV_SETUP / 10
    c1 = R.cost_per_unit(prod, 10, PRICE, box=BOX) + uv
    c10 = R.cost_per_unit(prod, 10, PACK10, box=BOX) + uv
    cost = (f"\n## Cost (costing.py method, batch of 10)\n\nUnit cost ${c1:.2f} (incl. UV print ${uv - 5:.2f} + the $50 "
            f"UV-print setup spread over 10 = $5.00, dowel + hardware + mailer ${HW_COST + BOX:.2f}, card fee), margin "
            f"**{(PRICE - c1) / PRICE * 100:.1f}%** at ${PRICE}. EXTRAS = {EXTRAS}.\n\nTeam 10-pack (one order, one UV "
            f"layout): ${PACK10} per oar (${PACK10 * 10} the pack), est. cost ${c10:.2f}, margin "
            f"{(PACK10 - c10) / PACK10 * 100:.1f}%"
            + (" (below the 50% rule; Andrew's call)." if (PACK10 - c10) / PACK10 < 0.5 else ".") + "\n")
    prod.process_notes = (NOTES.format(price=PRICE, loar=L_OAR, shaft=shaft_text, cs=CAP_SH, name=name, bw=BW, bh=BH,
                                       th=THETA) + cost + "\n" + TOUCH)
    return prod


def personalize(fields, outdir):
    """personalize.py hook (see PERSONALIZATION.md): the per-order engraved board and UV-printed blade.
    Unlike senior_oar_blade() it never touches the standard 06_Production_Files / 05_3D_Models files: the
    blade's 600 dpi UV-print artwork is written into the order folder `outdir`."""
    name = (fields.get("name") or NAME).upper()
    shaft = (fields.get("shaft_text") or SHAFT_TEXT).upper()
    blade = blade_outline()
    navy = blade.difference(stripe_white(blade))
    nm = name_geom(name)
    bx0, by0 = blade.bounds[0], blade.bounds[1]
    bl = affinity.translate(blade, -bx0, -by0)
    nm_l = affinity.translate(nm, -bx0, -by0)
    if not nm_l.within(bl.buffer(-2.0)):
        raise ValueError("the name runs off the blade")
    os.makedirs(outdir, exist_ok=True)
    png = os.path.join(outdir, "blade_uv_print_600dpi.png")
    fixkit_post._paint(bl, [(affinity.translate(navy, -bx0, -by0), NAVY), (nm_l, INK)], WHITE, 600 / 25.4, png)
    board = Part("board", MW, board_shape(), engrave=board_engrave(shaft),
                 note=f"Baltic birch 3 mm board, \"{shaft}\" engraved; two 3.15 x 43.15 mm cradle slots.")
    blade_p = Part("blade", UVW, bl, photo=bl.buffer(-0.01),
                   note=f"White cast acrylic 3 mm: cut, then UV print blade_uv_print_600dpi.png (navy stripes + "
                        f"\"{name}\") on the top face.")

    def cap(s, c, w, tr):
        tw = G.text_width(s, FONT, c) + tr * max(len(s) - 1, 0)
        return c * min(1.0, w / tw) if tw else c
    caps = {"name": cap(name, CAP_NAME, 108.0, 0.6),
            "shaft_text": cap(shaft, CAP_SH, CRADLE_X[1] - CRADLE_X[0] - 30.0, 0.5)}
    return dict(parts=[board, blade_p], files=[png], caps=caps, checks={"name_on_blade": True})
