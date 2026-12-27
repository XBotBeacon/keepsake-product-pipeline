"""Profit kit (round 10, #94): slim walnut Hanukkah menorah, 2 slotted part designs + 9 bought brass cups.

Concept: 09_Ideabook/concepts/round10/94-hanukkah-menorah.png (round10/PROMPT.md concept 94).

Laser parts (walnut 6.4):
  front panel  the menorah body, engraved on the front face with two mirrored olive branches. Its top edge
               has 9 shallow round cradles for the cups; the middle one (the shamash) sits on a raised step.
               Two slots come up from the bottom edge.
  foot (x 2)   low arched feet with a slot down from the top; they cross-lap onto the panel slots (no glue),
               so the menorah stands on its panel edge plus two 100 mm deep feet.
Bought: 9 solid-brass candle cups (16 mm OD, for standard Chanukah candles; bought components, drop-shipped)
set into the cradles with high-temperature 2-part epoxy by the customer. REAL FLAMES ON WOOD: see FIRE SAFETY
below and the test burn required before sale.

FIRE SAFETY (also in the README and the customer sheet):
  - Cup centres 38 mm (1.5 in) apart: a 22 mm air gap between 16 mm cups, so neighbouring flames do not
    merge or melt each other; the shamash sits 22 mm higher, as tradition asks and so it is clear of the row.
  - Cups 15 mm deep in metal: the wood never touches a candle or a drip, and the flames are a candle's
    length (~100 mm) above the wood.
  - Feet 100 mm deep (base ratio ~1:1.2 to the cup height), so a bump does not tip it.
  - Use only standard Chanukah candles (10 mm base) or the matching size; never tapers jammed in.
  - Heat-rated epoxy (J-B Weld type, not 5-minute epoxy); cure 24 h before first lighting.
  - Never leave lit candles unattended; stand it on a heat-proof tray, 30 cm (12 in) from curtains, blinds
    and anything that burns, out of reach of children and pets.

Parameter: DEDICATION, an optional short line engraved small under the branches
("" = none, as in the concept).
World: menorah stood on a sill, panel front face toward -Y, bottom at z = 0, centred on x = 0, mm.
"""
from shapely.geometry import Point
from shapely.ops import unary_union

import geom as G
import r10_art as A
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "menorah"
DEDICATION = ""                 # e.g. "THE COHEN FAMILY" - optional, engraved small under the branches
FONT = "serif_book"
PITCH = 38.0                    # cup centre spacing (fire safety: 22 mm gap between cups)
CUP_R, CUP_H = 8.0, 15.0        # bought brass cup, 16 mm OD x 15 mm
CRADLE_R, CRADLE_D = 8.2, 6.0   # round seat in the top edge (cup sits 6 mm down into it)
PL, PH = 9 * PITCH - 4.0, 82.0  # panel 338 x 82 mm (+ shamash step)
STEP_W, STEP_H = 42.0, 22.0     # raised shamash step
FOOT_L, FOOT_H = 100.0, 30.0
CANDLE_R, CANDLE_H = 5.0, 100.0
BRANCH_W = 112.0                # each traced branch, mm (cost: engraving is billed by bounding box)
BRANCH_X0 = 12.0                # branch base this far from the centre line
BRANCH_CY = 48.0
HW_COST = 11.20  # ESTIMATE: 9 brass candle cups 16 mm OD ~$1.00 each = $9.00 (Judaica/candle-supply wholesale),
                 # 2-part high-temp epoxy 2 x 3 ml $0.90, 4 felt pads $0.20, fire-safety card $0.10, bag $1.00
t6 = T("walnut_6")
SLOT = t6 + SLOT_CLEARANCE


def cup_x(i):
    return (i - 4) * PITCH


def panel_shape():
    x0 = -PL / 2
    body = G.rrect(PL, PH, 6.0, x0, 0.0)
    step = G.rrect(STEP_W, PH + STEP_H, 6.0, -STEP_W / 2, 0.0)
    s = unary_union([body, step]).buffer(4.0, quad_segs=8).buffer(-4.0, quad_segs=8)
    cuts = []
    for i in range(9):
        top = PH + (STEP_H if i == 4 else 0.0)
        cuts.append(Point(cup_x(i), top + CRADLE_R - CRADLE_D).buffer(CRADLE_R, quad_segs=24))
    for sx in (-1, 1):
        x = sx * (PL / 2 - 70.0)
        cuts.append(G.rect(SLOT, FOOT_H / 2 + 1.0, x - SLOT / 2, -1.0))
    return s.difference(unary_union(cuts))


def foot_shape():
    s = G.rrect(FOOT_L, FOOT_H, 2.0)
    s = unary_union([G.rect(FOOT_L, 6.0), s.intersection(G.ellipse(FOOT_L / 2, 0.0, FOOT_L / 2 + 2, FOOT_H * 1.05))])
    return s.difference(G.rect(SLOT, FOOT_H / 2 + 1.0, FOOT_L / 2 - SLOT / 2, FOOT_H / 2))


def engrave(dedication=DEDICATION):
    # FIX 2026-10-30 (audit 94: olive branches thin and sparse vs the concept's bold leaves and olives):
    # a traced Codex olive branch (art/menorah/branch.png), solid filled leaves and olives, webs >= 2 mm,
    # thick end at the centre, mirrored for the left side.
    from shapely import affinity
    from trace_art import art
    right = art("menorah/branch", width=BRANCH_W, cx=0.0, cy=0.0)
    right = affinity.translate(right, BRANCH_X0 - right.bounds[0], BRANCH_CY)
    left = affinity.scale(right, -1.0, 1.0, origin=(0, 0))
    g = unary_union([right, left])
    if dedication:
        g = unary_union([g, G.text(dedication, FONT, 5.5, 0.0, 20.0, "center", 1.0, max_w=150.0)])
    keep = panel_shape().buffer(-5.0).difference(unary_union([G.rect(SLOT + 10, FOOT_H / 2 + 6, sx * (PL / 2 - 70.0) - SLOT / 2 - 5, 0)
                                                              for sx in (-1, 1)]))
    return g.intersection(keep)


NOTES = "**FIRE SAFETY - READ FIRST. This product holds 9 REAL candle flames on a wooden body.** The flames never touch wood: each candle stands in a bought solid-brass cup (metal, 15 mm deep, a drop-shipped component, not a laser part), epoxied into a cradle with heat-rated epoxy; the flame is a candle length (~100 mm) above the walnut. **Do a test burn before the first sale** (see NEEDS A TEST BURN below) and again whenever the cup or candle supplier changes. The customer card and assembly steps repeat the rules: heat-proof tray, 30 cm from curtains and blinds, never unattended, standard Chanukah candles only, 24 h epoxy cure before lighting.\n\nFIX 2026-10-30 (audit 94, fidelity 3, make risk High): the thin, sparse 0.45 mm olive branches are replaced by a traced Codex olive branch (art/menorah/branch.png -> trace_art.py), bold solid leaves and four olives per side, 112 mm long, mirrored, as in the concept. The fire note above is new; the test burn is still required.\n\nPRICE (a guess; costing.py rates, batch of 10): **$112, was $89.** The bold traced branches are ~$15 more engraving than the old hairlines (engraving is billed by each block's bounding box), so at $89 the fixed kit was 38.7%. Cost: Ponoko walnut laser $36.46 (panel + 2 feet, 16.6 sq in engraving) + 9 brass cups, epoxy, pads, card $11.20 + box $4 + card fee $3.55 = $55.21, **50.7% margin at $112** (old kit: $43.75, 50.8% at $89). Walnut menorahs with brass cups retail ~$60-150.\n\n**Vendor split.** The panel and both feet are solid walnut 6.4 mm, so all laser work is at **Ponoko** (Pololu has no walnut): one vendor. The 9 brass cups, epoxy, pads and the printed fire-safety card come from a hardware/Judaica supplier, drop-shipped. No Pololu parts.\n\nFIRE-SAFETY SPACING: cup centres 38 mm (1.5 in) apart = a 22 mm gap between 16 mm cups, so neighbouring flames don't merge or melt each other; the shamash is raised 22 mm. Cups are 15 mm deep metal, so the wood never touches wax or flame and the flame is a candle length above the wood. Two 100 mm deep feet (the concept shows one) so a bump doesn't tip it. Heat-rated epoxy (J-B Weld type), 24 h cure. The customer card says: heat-proof tray, 30 cm from curtains/blinds, never unattended, standard Chanukah candles only.\n\nNEEDS A TEST BURN before sale: a full 8th-night burn to the end, to check the cup and wood-edge temperature and the epoxy bond as candles burn down into the cups. If the walnut edge scorches, switch to cups with a wider bobeche/drip plate. Confirm a cup supplier (16 mm OD, flat base, ~$1 at 100+).\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Cut + engrave panel and feet, pack flat with the hardware bag | Fabricator (Ponoko, solid walnut) | |\n| Brass cups, epoxy, pads, printed safety card | Hardware supplier | Pre-packed bags to the fabricator |\n| Fit feet, epoxy the cups (24 h cure) | Customer | ~10 min + cure |\n| Optional DEDICATION line | Andrew | Default has no text, so most orders need no touch at all |\n"


@product
def menorah(dedication=DEDICATION):
    y_back = t6 / 2
    panel = Part("front_panel", "walnut_6", panel_shape(), engrave=engrave(dedication),
                 poses=[upright(0.0, y_back, 0.0)],
                 note="Walnut 6.4 menorah body, olive branches engraved on the top (front) face. 9 round cradles "
                      "along the top edge take the brass cups; 2 slots from the bottom take the feet.")
    feet = []
    for sx in (-1, 1):
        x = sx * (PL / 2 - 70.0)
        feet.append(Pose((x - t6 / 2, -FOOT_L / 2, 0.0), (90, 0, 90)))
    foot = Part("foot", "walnut_6", foot_shape(), poses=feet,
                note="Walnut 6.4 foot, cut 2. Slides down over the panel slot (cross-lap), slot facing up.")
    cups, candles = [], []
    for i in range(9):
        top = PH + (STEP_H if i == 4 else 0.0)
        zb = top - CRADLE_D
        cups.append(Pose((cup_x(i), 0.0, zb)))
        candles.append(Pose((cup_x(i), 0.0, zb + 3.0)))
    comps = [Component("brass_candle_cup", "cyl", (CUP_R, CUP_H), "brass", cups),
             Component("chanukah_candle", "cyl", (CANDLE_R, CANDLE_H), "cream", candles)]
    summary = (f"Hanukkah menorah, {PL:.0f} x {FOOT_L:.0f} x {PH + STEP_H:.0f} mm without candles ({PL / 25.4:.1f} x "
               f"{FOOT_L / 25.4:.1f} x {(PH + STEP_H) / 25.4:.1f} in): a walnut 6.4 mm panel engraved with bold olive "
               "branches on two cross-lapped feet, with 9 brass candle cups 38 mm apart and a raised shamash.")
    prod = Product(
        SLUG, "Olive Branch Hanukkah Menorah", 112, "seasonal", summary, [panel, foot], components=comps,
        camera="front_3q", priority=1,
        hardware=[
            "9 x solid-brass candle cups, 16 mm OD x 15 mm, for standard Chanukah candles (10 mm base), flat base",
            "High-temperature 2-part epoxy (J-B Weld type), 2 x 3 ml with a mixing stick - NOT 5-minute epoxy",
            "4 x felt pads 8 mm",
            "Printed fire-safety card",
        ],
        assembly=[
            "Slide each foot down over a slot at the bottom of the panel, slot to slot, until the bottoms are flush. "
            "Stand the menorah up: it rests on the panel edge and both feet.",
            "Stick two felt pads under each foot.",
            "Mix the epoxy. Put a small dab in each of the 9 round cradles on the top edge and press a brass cup "
            "into each, upright and centred (the middle, raised one is the shamash). Wipe off any squeeze-out.",
            "Leave it to cure for 24 hours before the first lighting.",
            "Use standard Chanukah candles only. Stand the menorah on a heat-proof tray, at least 30 cm (12 in) "
            "from curtains, blinds and anything that can burn, and never leave lit candles unattended.",
        ],
        sample_text=dedication or "(no text - olive branches only, as in the concept)",
        personalization="DEDICATION: optional short line (up to ~24 characters, e.g. a family name) engraved small "
                        "under the branches. Default: none.",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = PL
    return prod
