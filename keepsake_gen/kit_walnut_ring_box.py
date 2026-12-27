"""Profit kit (round 13, #149): bought walnut ring box, lid engraved "S & J — 09.20.2026".

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 149 (no concept picture yet; built from the text).

NO laser-cut parts. The product is a BOUGHT solid walnut ring box 2.4 x 2.4 x 1.8 in (61 x 61 x 46 mm) with a
lift-off magnetic lid and a slotted ring cushion. The engraver (trophy shop or fabricator) engraves the top of
the lid only: the initials, a short bar for the concept's dash and the date.

Parameters: INITIALS ("S & J"), DATE ("09.20.2026").
World: box base standing on a linen cloth, lid lying beside it face up, mm, z up.
"""
import math

from shapely import affinity
from shapely.ops import unary_union

import geom as G
import model
import r13_home as H
from model import Component, Part, Pose, Product
from products import product

SLUG = "walnut-ring-box"
INITIALS = "S & J"
DATE = "09.20.2026"

BW = 61.0                 # box 2.4 x 2.4 in footprint
BASE_H, LID_T = 30.0, 16.0
WALL = 6.0
EDGE = 6.0                # keep the engraving this far inside the lid edge (eased edges)
PRICE = 36
BLANK_COST = 9.50         # ESTIMATE: solid walnut ring box with magnetic lid + cushion, wholesale case of 12-24
HW_COST = 0.30            # ESTIMATE: tissue + care card
model.MATERIALS.setdefault("walnut_ring_box_lid", dict(
    t=LID_T, label="Solid walnut ring box 2.4 x 2.4 x 1.8 in, lift-off magnetic lid, slotted cushion (bought "
                   "blank; lid top engraved only)", render="walnut", laser=False))


def engrave(initials=INITIALS, date=DATE):
    w = BW - 2 * EDGE
    cx = BW / 2
    g1, _ = H.bold_text(initials, "serif_bold", 13.0, cx, 0.0, max_w=w)
    g3, _ = H.bold_text(date, "sans_bold", 6.5, cx, 0.0, max_w=w)
    # stack: initials / bar / date, centred on the lid
    h1 = g1.bounds[3] - g1.bounds[1]
    h3 = g3.bounds[3] - g3.bounds[1]
    gap = 4.5
    bar_h = 2.4
    total = h1 + gap + bar_h + gap + h3
    top = BW / 2 + total / 2
    g1 = affinity.translate(g1, 0, top - g1.bounds[3])
    bar = H.rule(cx, top - h1 - gap - bar_h / 2, 16.0, bar_h)
    g3 = affinity.translate(g3, 0, top - h1 - 2 * gap - bar_h - g3.bounds[3])
    return unary_union([g1, bar, g3])


def base_components(x0, y0):
    """Open base: 4 walls + floor, velvet slot cushion, a ring standing in the slot (render only)."""
    inner = BW - 2 * WALL
    c = [Component("box_floor", "box", (BW, BW, 6.0), "walnut", [Pose((x0, y0, 0.0))]),
         Component("box_wall_fb", "box", (BW, WALL, BASE_H), "walnut",
                   [Pose((x0, y0, 0.0)), Pose((x0, y0 + BW - WALL, 0.0))]),
         Component("box_wall_lr", "box", (WALL, inner, BASE_H), "walnut",
                   [Pose((x0, y0 + WALL, 0.0)), Pose((x0 + BW - WALL, y0 + WALL, 0.0))]),
         Component("magnet_disc", "cyl", (3.0, 0.6), "brushed_alu",
                   [Pose((x0 + WALL / 2, y0 + WALL / 2 + 1, BASE_H)),
                    Pose((x0 + BW - WALL / 2, y0 + BW - WALL / 2 - 1, BASE_H))])]
    # slotted cushion: two velvet rolls with a gap between them
    cz = BASE_H - 6.0
    half = (inner - 2.0) / 2
    c.append(Component("cushion_roll", "box", (inner, half, cz - 6.0), "velvet",
                       [Pose((x0 + WALL, y0 + WALL, 6.0)), Pose((x0 + WALL, y0 + WALL + half + 2.0, 6.0))]))
    rx, ry, rz = x0 + BW / 2, y0 + BW / 2, cz + 8.5
    c.append(Component("ring_band", "torus", (9.0, 1.3), "brass", [Pose((rx, ry, rz), (90, 0, 0))]))
    c.append(Component("ring_setting", "cyl", (2.4, 2.2), "brass", [Pose((rx, ry, rz + 9.6))]))
    c.append(Component("ring_stone", "cyl", (2.9, 2.6), "acrylic_clear", [Pose((rx, ry, rz + 11.4))]))
    return c


NOTES_HEAD = """Profit-designed round 13 kit. No laser cutting: a bought walnut ring box, engraved on the lid top only.

**Bought blank (spec for the supplier search):** solid walnut (or walnut-veneer hardwood) square ring box about
2.4 x 2.4 x 1.8 in (61 x 61 x 46 mm), lift-off lid held by two small magnets, slotted velvet or suede ring cushion,
flat lid top with eased edges. This is a stock engraving blank / wedding-favour item (sold in cases of 12-24).
A hinged-lid version of the same box works with the same file. Measure the supplier's lid and set `BW`/`EDGE` if it
differs: the engraving needs a flat 49 x 49 mm area.

**Engraving (bold, compact):** initials 13 mm caps in bold serif, a 16 x 2.4 mm bar for the concept's dash, date
6.5 mm caps in bold sans thickened to 2 mm strokes. One compact block about 47 x 31 mm (~2.3 sq in billed).

**Not the catalog `keepsake-ring-box`:** that is a laser-built honey-oak ring tray at $54; this kit is a bought walnut
box with an engraved lid only, at $36.

**Differences from the concept:** the concept text has the dash inline ("S & J — 09.20.2026"); on a 2.4 in lid it is
stacked (initials / bar / date) so the text stays bold. The render shows the lid lying beside the open box so the
engraving can be read; the ring is a prop, not included.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Ring boxes (cases) | Blank supplier, drop-shipped to the engraver | No processing other than the lid |
| Engrave the lid top (lid off the box, in a simple 61 mm pocket jig), close, wrap, ship | Trophy shop or fabricator that accepts customer-supplied blanks | Raw walnut: no finish needed (the box comes finished) |
| Per-order initials and date into the SVG | Andrew | A web form that writes INITIALS/DATE and re-runs `python run_kits.py walnut-ring-box` removes it |
| Nothing to assemble | Customer | |

**Test before launch:** engrave one lid to check the finish (lacquered blanks engrave lighter; mask with transfer
tape or ask for unfinished lids).
"""


@product
def walnut_ring_box(initials=INITIALS, date=DATE):
    x0, y0 = -BW - 4.0, -BW / 2 + 12.0                 # base, left/back
    lid_cx, lid_cy, yaw = 34.0, -14.0, -24.0            # lid lying face up, front/right, turned to the camera
    lid_shape = G.rrect(BW, BW, 4.0)
    # lid pose: rotate about its own centre, then move so the centre lands at (lid_cx, lid_cy)
    a = math.radians(yaw)
    ox = lid_cx - (BW / 2 * math.cos(a) - BW / 2 * math.sin(a))
    oy = lid_cy - (BW / 2 * math.sin(a) + BW / 2 * math.cos(a))
    lid = Part("ring_box_lid", "walnut_ring_box_lid", lid_shape, engrave=engrave(initials, date), cut=False,
               poses=[Pose((ox, oy, 0.0), (0, 0, yaw))],
               note="BOUGHT walnut ring box: engrave the LID TOP only (green outline = the 61 mm lid, for alignment). "
                    "Text reads with its top toward the hinge/back edge.")
    comps = base_components(x0, y0)
    comps.append(Component("linen_cloth", "box", (200.0, 140.0, 1.0), "cream", [Pose((-110.0, -70.0, -1.0))]))
    summary = (f"Engraved ring box, {BW:.0f} x {BW:.0f} x {BASE_H + LID_T:.0f} mm (2.4 x 2.4 x 1.8 in): a bought solid "
               f"walnut ring box with a magnetic lift-off lid and slotted cushion, the lid engraved "
               f"\"{initials} — {date}\".")
    prod = Product(
        SLUG, "Engraved Walnut Ring Box", PRICE, "wedding", summary, [lid], components=comps,
        camera="top_3q", priority=1,
        hardware=["1 x solid walnut ring box 2.4 x 2.4 x 1.8 in with magnetic lift-off lid and slotted ring cushion "
                  "(bought blank), lid engraved"],
        assembly=["Nothing to assemble: lift the lid off (it is held by magnets), set the ring in the cushion slot "
                  "and close. Wipe with a dry cloth only."],
        sample_text=f"{initials} — {date}",
        personalization="INITIALS (up to ~7 characters, e.g. S & J) and DATE (up to 10 characters, e.g. 09.20.2026). "
                        "Longer text shrinks to the 49 mm engraving width.",
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"walnut_ring_box_lid": BLANK_COST}
    prod._max_mm = BW
    notes, m10, _ = H.profit_notes(prod, PRICE, "engraved wooden ring boxes on Etsy sell for about $25-45; "
                                   "walnut proposal boxes $35-60", hw_note="(tissue, card) ")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod
