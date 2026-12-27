"""Round-10 niche kit 103: slot-together walnut headphone stand with a gamer tag ("VIPER_07").

Concept: 09_Ideabook/concepts/round10/103-headphone-stand.png (round10/PROMPT.md concept 103).

Flat walnut 6.4 parts, no glue (FIX 2026-10-30, audit 103: the cross-lap slot showed on the front of the
blade, and a 6.4 mm blade carrying ~400 g needed more stiffness):
  blade  the tall front upright with a round top the headband rests on. Engraved on the top (front)
         face with a sound wave (bold 2 mm bars, seeded from the tag) and the gamer tag. Its only slot is
         now inside its 12.8 mm tenon zone, i.e. hidden inside the base: nothing shows on the front.
  brace  a fin at right angles BEHIND the blade: above the base it bears on the blade's back face; its
         tenon runs forward under the blade, through the blade's hidden slot, inside the base mortise.
  base   oval foot + a smaller hidden plinth stacked under it (12.8 mm): the cross-shaped mortise through both
         layers grips the tenons twice as deep as before, which is what stops the blade rocking.

TAG is the parameter (gamer tag / name). World: base centred on the origin, blade facing -Y, mm.
"""
import math
import random

from shapely.geometry import LineString
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "headphone-stand"

# ------------------------------------------------------------------ personalisation
TAG = "VIPER_07"
FONT = "sans"

# ------------------------------------------------------------------ sizes (mm)
MAT = "walnut_6"
t = T(MAT)
s = t + SLOT_CLEARANCE
BW, BH = 64.0, 262.0               # blade width, height above the base
BR = BW / 2                        # round top
BRACE_D, BRACE_H, BRACE_TOP = 82.0, 84.0, 14.0    # brace depth (y, behind the blade), height, top width
NOSE = 0.0                         # FIX: no brace nub in front of the blade any more
LAP = 0.0                          # FIX: the lap happens entirely inside the (2-layer) base, hidden
BASE_RX, BASE_RY = 82.0, 62.0      # oval base half-axes
BASE_DY = 16.0                     # oval centre sits this far behind the blade (the fin runs back)
TEN_D = 2 * t                      # tenon length: through both stacked base layers, flush underneath
B_TEN_W = 18.0                     # each of the blade's two tenons (either side of its lap slot)
BR_TEN_W = 62.0                    # brace tenon (starts just in front of the blade; the blade's tenons sit either side)
WAVE_CY, WAVE_W, WAVE_AMP = 150.0, 44.0, 15.0
BAR_W, PITCH = 2.0, 3.4             # bold-engraving rule: 2 mm bars (were 0.9 mm)
TAG_CAP, TAG_Y = 6.2, 112.0
HW_COST = 0.30                     # ESTIMATE: 4 felt dots + bag


def blade_shape():
    """Local coords: x across, y up; y = 0 is the base top (tenons below)."""
    body = G.rect(BW, BH - BR).union(G.circle(BR, BH - BR, BR, 64))
    tens = [G.rect(B_TEN_W, TEN_D + 0.5, BW / 2 - s / 2 - B_TEN_W, -TEN_D),
            G.rect(B_TEN_W, TEN_D + 0.5, BW / 2 + s / 2, -TEN_D)]
    shape = unary_union([body] + tens)
    return shape.difference(G.rect(s, LAP + TEN_D, BW / 2 - s / 2, -TEN_D - 0.01))


def brace_shape():
    """Local coords: u = world y + NOSE + s / 2 (u = 0 at the front nub), v up; v = 0 base top.
    The fin runs BACK from the blade only, so the front view shows just the blade (as in the picture)."""
    from shapely.geometry import Polygon
    cx = NOSE + s / 2                          # slot centre = blade centre line
    prof = Polygon([(0, 0), (BRACE_D, 0), (NOSE + s + BRACE_TOP, BRACE_H), (0, BRACE_H)])
    prof = prof.buffer(-3.0, join_style="round").buffer(3.0, join_style="round")
    prof = prof.union(G.rect(BR_TEN_W, TEN_D + 0.5, cx - s / 2 - 4.0, -TEN_D))
    slot = G.rect(s, BRACE_H - LAP + 1, cx - s / 2, LAP)
    return prof.difference(slot)


def base_shape():
    from shapely import affinity
    oval = G.ellipse(0, 0, BASE_RX, BASE_RY, 96)
    blade_m = G.rect(2 * B_TEN_W + s + SLOT_CLEARANCE, s, -(2 * B_TEN_W + s + SLOT_CLEARANCE) / 2, -s / 2)
    brace_m = G.rect(s, BR_TEN_W + SLOT_CLEARANCE, -s / 2, -s / 2 - 4.0 - SLOT_CLEARANCE / 2)
    hole = affinity.translate(blade_m.union(brace_m), 0, -BASE_DY)
    return affinity.translate(oval.difference(hole), BASE_RX, BASE_RY)


def plinth_shape():
    """Hidden lower base layer: a rounded block 9 mm round the same mortise (same coordinates as base_shape),
    stacked under the oval so the tenons are gripped 12.8 mm deep. Set back under the oval, it reads as a
    shadow gap, and it costs far less than a second full oval."""
    from shapely.geometry import Polygon
    holes = unary_union([Polygon(r) for r in base_shape().interiors])
    blk = holes.envelope.buffer(9.0, join_style="round")
    return blk.difference(holes)


def wave(tag):
    rnd = random.Random(sum(ord(c) * (i + 3) for i, c in enumerate(tag)))
    n = int(WAVE_W / PITCH) + 1
    bars = []
    for j in range(n):
        u = j / (n - 1)
        env = math.sin(math.pi * u) ** 1.6
        h = max(0.8, WAVE_AMP * env * rnd.uniform(0.35, 1.0))
        x = BW / 2 - WAVE_W / 2 + j * PITCH
        bars.append(LineString([(x, WAVE_CY - h), (x, WAVE_CY + h)]).buffer(BAR_W / 2, quad_segs=4))
    return unary_union(bars)


def blade_engrave(tag=TAG):
    txt = G.text(tag, FONT, TAG_CAP, BW / 2, TAG_Y, "center", 0.6, max_w=BW - 12)
    return unary_union([wave(tag), txt])


def headband_poses(cz, r, a0=-28.0, a1=208.0, n=25, seg=(16.0, 34.0, 8.0)):
    """Poses for short slabs along an arc (the headband) centred at (0, 0, cz) in the XZ plane: each
    slab's long side runs along the arc and its inner face lies on radius r."""
    lx, ly, lz = seg
    out = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1))
        b = -(a + math.pi / 2)                       # Blender Y rotation (radians)
        px, pz = (r + lz / 2) * math.cos(a), cz + (r + lz / 2) * math.sin(a)
        cx, cy, cz_ = lx / 2, ly / 2, lz / 2         # box centre in its own coords
        rx = cx * math.cos(b) + cz_ * math.sin(b)
        rz = -cx * math.sin(b) + cz_ * math.cos(b)
        out.append(Pose((px - rx, -cy, pz - rz), (0, math.degrees(b), 0)))
    return out


PROCESS_NOTES = (
    'FIX 2026-10-30 (audit 103: "the cross-lap slot shows on the front of the blade"; "a 6.4 mm ply blade carrying ~400 g on a cross-lap needs a stiffness test"). The lap is now hidden: the blade’s only slot sits inside its tenon, i.e. inside the base, and the fin stands entirely behind the blade (no nub in front). The base is the walnut oval plus a smaller walnut plinth stacked under it (set back, it reads as a shadow gap), so the tenons are gripped 12.8 mm deep (was 6.4 mm), and the fin bears on the blade’s back face. Wave bars are now 2 mm (were 0.9 mm hairlines).\n\nSTIFFNESS TEST (still required, first article): hang 400 g headphones on the blade for 48 h and push the top 20 mm fore and aft; the blade must not lean or work loose in the mortise. If it does, a drop of glue in the base mortise is the fix (customer step, already offered in the assembly).\n\nPRICE (a guess; costing.py rates, batch of 10): **$75, was $69.** The plinth adds ~$5 of walnut and cutting (at $69 the fixed kit is 46.3%). Cost: Ponoko walnut laser $30.42 (blade, fin, oval base, plinth; 3.1 sq in engraving) + felt $0.30 + box $4 + card fee $2.48 = $37.20, **50.4% margin at $75** (old kit: $32.31, 53.2% at $69). Personalised headphone stands retail ~$35-80.\n\n**Vendor split.** Every part is solid walnut 6.4 mm, so the whole kit is cut and engraved at **Ponoko** (Pololu has no walnut; largest part 262 mm, well inside Ponoko’s 295 x 508 mm walnut limit): one vendor. Felt dots from a hardware supplier.\n\nOriginal notes: Round-10 profit kit. Price $69 is a guess (personalised wooden headphone stands retail about $35-80; gamer-tag engraving sells at the top). Cost ESTIMATE (COSTING.md method, batch of 10): laser $25.71 (blade 29 in + fin 15 in + base 26 in of 6.4 walnut; engraving 2.7 sq in) + felt $0.30 + kit box $4 + card fee $2.30 = $32.31 per kit, **53% margin** (qty 1: 53%). Profit levers: three flat parts from one sheet type, fine-bar wave, short tag.\n\nDIFFERS FROM THE CONCEPT: the picture shows a single blade in a base; a lone 6.4 mm blade would rock, so a rear fin braces it (hidden behind the blade from the front). Headphones are not included. Test cut: the cross mortise fit (snug, no glue) and stiffness with heavy (400 g) headphones.\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Cut and engrave the 4 parts (walnut 6.4), pack flat | Fabricator (Ponoko, solid walnut) | No finishing: raw walnut |\n| Felt dots | Hardware supplier, drop-shipped to the fabricator | |\n| Per-order tag: edit TAG, run `python run_kits.py headphone-stand`, send the blade SVG | Andrew (about 2 min) | A web form that writes TAG and runs the script removes it (the wave is generated from the tag) |\n| Stack the base, slot the fin through the blade foot, push into the base, felt dots | Customer (3 minutes) | |\n')


def _plinth_dots():
    x0, y0, x1, y1 = plinth_shape().bounds
    return [(x0 + 6, y0 + 6), (x1 - 6, y0 + 6), (x0 + 6, y1 - 6), (x1 - 6, y1 - 6)]


@product
def headphone_stand(tag=TAG):
    parts = [
        Part("blade", MAT, blade_shape(), engrave=blade_engrave(tag),
             poses=[upright(-BW / 2, t / 2, TEN_D)],
             note=f"Front upright: sound wave and \"{tag}\" engraved on the top (front) face. Slot from the "
                  "bottom edge, two tenons into the base."),
        Part("brace", MAT, brace_shape(), poses=[Pose((-t / 2, -(NOSE + s / 2), TEN_D), (90, 0, 90))],
             note="Rear fin at right angles to the blade; slot from the top edge, one tenon into the base."),
        Part("base", MAT, base_shape(), poses=[Pose((-BASE_RX, -BASE_RY + BASE_DY, t))],
             note="Oval foot (top layer) with the cross-shaped mortise. Not engraved."),
        Part("plinth", MAT, plinth_shape(), poses=[Pose((-BASE_RX, -BASE_RY + BASE_DY, 0.0))],
             note="Hidden lower layer: same mortise, stacked under the oval (mortises aligned) so the tenons are "
                  "gripped 12.8 mm deep. Set back from the edge: it reads as a shadow gap."),
    ]
    # blade and brace shapes have local y = 0 at the base top with tenons below it, so their pose z is the
    # base top (TEN_D) and the tenons fill the mortise from z = 0 to TEN_D.
    band_r = 86.0                                 # headband inner radius; it rests on the blade top
    band_cz = TEN_D + BH - band_r
    end = math.radians(-28.0)
    cup_x, cup_z = band_r * math.cos(end) + 2.0, band_cz + band_r * math.sin(end) - 26.0
    CUP_R, CUP_T, PAD_T = 42.0, 30.0, 14.0
    comps = [
        Component("headphones_band", "box", (16.0, 34.0, 8.0), "rubber", headband_poses(band_cz, band_r)),
        Component("headphones_cup", "cyl", (CUP_R, CUP_T), "rubber",
                  [Pose((-cup_x - CUP_T / 2, 0.0, cup_z), (0, 90, 0)), Pose((cup_x - CUP_T / 2, 0.0, cup_z), (0, 90, 0))]),
        Component("headphones_pad", "cyl", (CUP_R - 5.0, PAD_T), "leather",
                  [Pose((-cup_x + CUP_T / 2 - 1.0, 0.0, cup_z), (0, 90, 0)),
                   Pose((cup_x - CUP_T / 2 - PAD_T + 1.0, 0.0, cup_z), (0, 90, 0))]),
        Component("felt_dots", "cyl", (4.0, 1.0), "rubber",
                  [Pose((x - BASE_RX, y - BASE_RY + BASE_DY, -1.0)) for x, y in _plinth_dots()]),
    ]
    total_h = TEN_D + BH
    summary = (f"Headphone stand, {2 * BASE_RX:.0f} x {2 * BASE_RY:.0f} x {total_h:.0f} mm "
               f"({2 * BASE_RX / 25.4:.1f} x {2 * BASE_RY / 25.4:.1f} x {total_h / 25.4:.1f} in): a walnut "
               f"upright engraved with a sound wave and \"{tag}\", braced by a hidden rear fin and standing in "
               "a two-layer oval walnut base. Slots together, no glue.")
    prod = Product(
        SLUG, "Gamer Tag Headphone Stand", 75, "decor", summary, parts, components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=["4 x self-adhesive felt dots 10 mm (under the plinth)"],
        assembly=[
            "Lay out the four parts: the tall engraved upright, the fin, the oval base and the small plinth.",
            "Set the oval base on the small plinth so the cross-shaped holes line up (a thin line of wood glue "
            "between them makes it one solid block; optional).",
            "Hold the upright engraved side toward you. Slide the fin's long bottom tenon forward through the short "
            "slot at the foot of the upright, so the fin stands behind the upright and touches its back.",
            "Push the three bottom tenons down into the cross-shaped hole through both base layers until they are "
            "flush underneath. It is a snug fit; tap it home with your palm. No glue is needed.",
            "Stick the four felt dots under the base and hang your headphones over the round top.",
        ],
        sample_text=tag,
        personalization="TAG = gamer tag or name (up to ~10 characters at full size; longer tags shrink). "
                        "The sound wave pattern is seeded from the tag, so every tag gets its own wave.",
        process_notes=PROCESS_NOTES,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = BH + TEN_D
    return prod
