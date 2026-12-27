"""Profit kit (round 13, #151): modern house-number plaque, black cast acrylic with CUT-OUT "1427" over a white
acrylic backer strip, small engraved "MAPLE AVE".

2026-10-29 AUDIT FIX (AUDIT_5 #150): numerals grown from 3.3 in to 4 in (most US codes ask for >= 4 in), plaque
13 -> 14.6 in; the walnut-ply backer (delaminates outdoors, off-Pololu) is now white cast acrylic 3 mm, so both parts
are Ponoko stock colours from ONE vendor and nothing needs sealing. Backup: _replaced/kit_address_plaque_pre_fix.py.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 151 (no concept picture yet; built from the text).

  face    black cast acrylic 3 mm: the house number is CUT THROUGH (stencil bridge in the 4's counter so nothing
          falls out), the street name engraved (frosted grey) under it, 4 standoff holes.
  backer  white cast acrylic 3 mm strip behind the numbers only (8 mm past them all round), stuck to the back of
          the face with 4 pads of exterior VHB tape by the customer, so white shows through every digit.
  hardware 4 stainless standoffs 1/2 x 3/4 in with screws and wall plugs: the barrels hold the plaque off the wall,
          the caps clamp the face.

Parameters: NUMBER ("1427"), STREET ("MAPLE AVE").
World: plaque on the wall plane y = 0 (house wall), front toward -Y, bottom of the backer at z = 0, mm.
"""
from shapely.ops import unary_union

import geom as G
import r13_home as H
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "address-plaque"
NUMBER = "1427"
STREET = "MAPLE AVE"

FW, FH = 370.0, 162.0           # acrylic face 14.6 x 6.4 in
STRIP_M = 8.0                   # backer strip margin past the numbers
DIGIT_CAP = 102.0               # 4 in numbers (US code minimum in most places)
STREET_CAP = 10.0
HOLE_D, HOLE_IN = 6.6, 14.0
SO_R, SO_L = 6.35, 19.0         # standoff barrel 1/2 x 3/4 in
FACE, BACK = "acrylic_black_3", "acrylic_white_3"
PRICE = 82                      # was $79 before the 4 in fix (cutting the bigger digits costs ~$3 more)
HW_COST = 4 * 1.10 + 0.30 + 0.40   # ESTIMATE: 4 stainless standoffs 1/2 x 3/4 in with screws + 4 wall plugs; 4 VHB pads; card


def numbers(number=NUMBER):
    g = G.text(number, "sans_bold", DIGIT_CAP, FW / 2, 0.0, "center", 4.0, max_w=FW - 50)
    g = G.fit_block_center(g, FW / 2, FH / 2 + 16.0)
    return H.stencil(g, bridge=3.0)


def holes(w, h, inset, dx=0.0, dy=0.0):
    return unary_union([G.circle(dx + x, dy + y, HOLE_D / 2, 32) for x in (inset, w - inset) for y in (inset, h - inset)])


def face_shape(number=NUMBER):
    return G.rrect(FW, FH, 6.0).difference(unary_union([numbers(number), holes(FW, FH, HOLE_IN)]))


def street(street_name=STREET):
    g, _ = H.bold_text(street_name, "sans_bold", STREET_CAP, FW / 2, 0.0, max_w=FW - 120, tracking=2.0)
    return G.fit_block_center(g, FW / 2, 24.0)


def strip_box(number=NUMBER):
    """(x0, y0, w, h) of the backer strip in face coordinates."""
    minx, miny, maxx, maxy = numbers(number).bounds
    return minx - STRIP_M, miny - STRIP_M, maxx - minx + 2 * STRIP_M, maxy - miny + 2 * STRIP_M


def backer_shape(number=NUMBER):
    _, _, w, h = strip_box(number)
    return G.rrect(w, h, 4.0)


NOTES_HEAD = """Profit-designed round 13 kit: two flat laser parts and four standoffs. The house number is CUT, not engraved
(round 13 rule): only the street name is engraved, a small block.

**AUDIT FIX 2026-10-29 (AUDIT_5 #150).** (1) Numerals 84 -> 102 mm (3.3 -> 4 in): most US address codes ask for
numbers of at least 4 in. The plaque grew from 13 x 5.9 in to 14.6 x 6.4 in (kept tight round the digits to limit
material); price $79 -> $82 because the longer digit outlines are the main cost.
(2) The walnut-ply backer strip is gone: 3.2 mm walnut ply delaminates outdoors even when the customer seals it, and
it was off-Pololu. The strip is now **white cast acrylic 3 mm**, so the number reads white-on-black (higher contrast
from the street than walnut) and the whole plaque is weatherproof with no finish step.

**Vendor split:** both laser parts go to **Ponoko** in one order: black and white cast acrylic 3 mm are Ponoko
stock colours (2 colours, within the 3-colour rule), and Pololu in practice has no coloured acrylic. Nothing goes to
Pololu. Standoffs, plugs and VHB pads are drop-shipped from a hardware supplier to Ponoko's packer or straight to the
customer.

**Outdoor use.** Both parts are cast acrylic (UV-stable, waterproof); stainless standoffs. Nothing to seal or paint.

**Digits:** 102 mm (4 in) bold sans with 4 mm tracking, cut through. The closed counter of the 4 is held by a 3 mm
stencil bridge (`r13_home.stencil`), so the face is ONE piece and nothing has to be glued. Numbers with 6, 8, 9, 0
get the same bridges automatically.

**Differences from the concept / decisions:** the concept's plaque size is not stated; now 14.6 x 6.4 in. The backer is
a strip hidden behind the numbers (it shows through every digit) instead of a full bordered backer, to keep the
cut length down. Customer sticks the strip on with the 4 VHB pads supplied (the face is the alignment guide: the
strip's corners sit 8 mm outside the numbers). Wording exact.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut the acrylic face (keep the film on) and the white backer strip, engrave the street name, pack flat | Fabricator (Ponoko) | Two Ponoko stock colours: black and white cast acrylic 3 mm |
| Standoffs, screws, wall plugs, VHB pads | Hardware supplier, drop-shipped to the fabricator | Standard 1/2 x 3/4 in sign standoffs |
| Per-order number and street into the SVG | Andrew | A web form that writes NUMBER/STREET and re-runs `python run_kits.py address-plaque` removes it |
| Stick the strip on, mount | Customer | No finishing. Andrew touches nothing if the fabricator packs the hardware |
"""


@product
def address_plaque(number=NUMBER, street_name=STREET):
    tF, tB = T(FACE), T(BACK)
    y_face_back = -SO_L                      # face's back sits on the standoff barrels
    face = Part("acrylic_face", FACE, face_shape(number), engrave=street(street_name),
                poses=[upright(-FW / 2, y_face_back, 0.0)],
                note="Black cast acrylic 3 mm: house number CUT THROUGH (one piece, 3 mm stencil bridge in the 4), "
                     "street name engraved on the top (front) face, 4 x 6.6 mm standoff holes. Keep the film on.")
    sx, sz, sw, sh = strip_box(number)
    backer = Part("white_number_strip", BACK, backer_shape(number), poses=[upright(-FW / 2 + sx, y_face_back + tB, sz)],
                  note="White cast acrylic 3 mm strip (Ponoko); the customer sticks it behind the numbers (VHB pads). "
                       "Weatherproof, no finish.")
    hole_xz = [(-FW / 2 + x, z) for x in (HOLE_IN, FW - HOLE_IN) for z in (HOLE_IN, FH - HOLE_IN)]
    comps = [
        Component("standoff_barrel", "cyl", (SO_R, SO_L), "brushed_alu",
                  [Pose((x, 0.0, z), (90, 0, 0)) for x, z in hole_xz]),
        Component("standoff_cap", "cyl", (SO_R, 5.0), "brushed_alu",
                  [Pose((x, y_face_back - tF, z), (90, 0, 0)) for x, z in hole_xz]),
    ]
    summary = (f"House-number plaque, {FW:.0f} x {FH:.0f} mm ({FW / 25.4:.1f} x {FH / 25.4:.1f} in), standing "
               f"{SO_L + tF + 5:.0f} mm off the wall: a black cast-acrylic face with the number \"{number}\" cut "
               f"through over a white acrylic backer strip, \"{street_name}\" engraved, on four stainless standoffs. "
               f"All cast acrylic and stainless: weatherproof, nothing to seal.")
    prod = Product(
        SLUG, "Modern Address Plaque", PRICE, "sign", summary, [face, backer], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["4 x stainless steel sign standoffs 1/2 in dia x 3/4 in (12.7 x 19 mm) with #8 screws",
                  "4 x wall plugs for #8 screws (masonry/siding)",
                  "4 x exterior VHB double-sided tape pads 25 x 25 mm"],
        assembly=[
            "Peel the film off the back of the acrylic face and both sides of the white strip. Lay the face down, "
            "stick the 4 VHB pads on one face of the white strip (one near each corner) and press it over the numbers "
            "so it overlaps them by 8 mm all round.",
            "Hold the face level on the wall where the plaque goes and mark the 4 holes with a pencil.",
            "Drill the marks for the wall plugs (6 mm for most plugs), tap the plugs in and screw the 4 standoff "
            "barrels to the wall.",
            "Peel the front film, hang the face on the barrels and screw the 4 caps on finger-tight.",
        ],
        sample_text=f"{number} / {street_name}",
        personalization="NUMBER (1-5 digits; 4 digits at 102 mm caps, longer numbers shrink to the 331 mm width) and "
                        "STREET (up to ~16 characters).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = FW
    notes, _, _ = H.profit_notes(prod, PRICE, "modern acrylic/wood house-number plaques on Etsy sell for about $45-95; "
                                 "14 in two-layer plaques with standoffs mostly $65-90",
                                 hw_note="(4 standoffs, plugs, card) ")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod
