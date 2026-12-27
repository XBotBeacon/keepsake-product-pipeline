"""Profit kit (round 9, #83): pet collar-tag memorial frame.

Concept: 09_Ideabook/concepts/round9/83-pet-tag-frame.png (round9/PROMPT.md concept 83).

Two flat walnut layers, glued by the customer:
  front  walnut 6.4, 5 x 7 in, with a rounded window that becomes a 6.4 mm deep pocket. Engraved
         (top face) with a paw print and FOREVER LOVED — MAX.
  back   walnut 3.2, the same outline, with one 1.6 mm hole at the top of the pocket for a brass pin.
The customer's own collar tag hangs on the brass pin inside the pocket. A bought clear acrylic
plate stand holds it on a shelf (or it leans, as in the picture).

Built for margin: 2 laser parts, ~51 in of cut, all detail engraved.
World: frame upright facing -Y, back face at y = 0, bottom at z = 0, mm.
"""
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "pet-tag-frame"
NAME_TEXT = "FOREVER LOVED — MAX"      # engraved line (parameter)

W, H, R = 127.0, 178.0, 3.0            # 5 x 7 in
WIN_W, WIN_H, WIN_R = 54.0, 60.0, 3.0  # pocket window
WIN_X, WIN_Y = (W - WIN_W) / 2, 94.0   # lower-left of the window
PIN_D = 1.6                            # brass pin hole (press fit for a 1.6 mm pin)
PIN_Y = WIN_Y + WIN_H - 9.0            # pin centre, 9 mm below the window top
PAW_Y, PAW_SIZE = 62.0, 40.0
TEXT_Y, TEXT_CAP = 20.0, 6.0
HW_COST = 1.30   # ESTIMATE: 1.6 mm brass pin $0.05, clear acrylic 3 in plate stand $0.55, 4 felt dots $0.10,
                 # 5 ml wood glue $0.20, small bag $0.10, sawtooth hanger + 2 nails $0.30
tW6, tW3 = T("walnut_6"), T("walnut_3")


def front_engrave(text=NAME_TEXT):
    paw = G.paw(W / 2, PAW_Y, PAW_SIZE)
    words = G.text(text, "serif", TEXT_CAP, W / 2, TEXT_Y, "center", 0.4, max_w=W - 22)
    return unary_union([paw, words])


@product
def pet_tag_frame(text=NAME_TEXT):
    outline = G.rrect(W, H, R)
    window = G.rrect(WIN_W, WIN_H, WIN_R, WIN_X, WIN_Y)
    front = Part("front_frame", "walnut_6", outline.difference(window), engrave=front_engrave(text),
                 poses=[upright(0, -tW3, 0)],
                 note="Front layer: the window becomes the tag pocket. Paw and name are engraved on the top "
                      "(front) face.")
    back = Part("back_panel", "walnut_3", outline.difference(G.circle(W / 2, PIN_Y, PIN_D / 2, 24)),
                poses=[upright(0, 0, 0)],
                note="Back layer: plain walnut; the 1.6 mm hole takes the brass pin the tag hangs on.")
    y_pocket = -tW3                       # pocket floor (front face of the back layer)
    tag_r = 14.0
    comps = [
        Component("brass_pin", "cyl", (0.8, 9.0), "brass",
                  [Pose((W / 2, 0.0, PIN_Y), (90, 0, 0))]),
        Component("tag_ring_customer", "torus", (5.0, 0.7), "brushed_alu",
                  [Pose((W / 2, y_pocket - 2.0, PIN_Y - 4.2), (90, 0, 0))]),
        Component("collar_tag_customer", "cyl", (tag_r, 1.2), "brass",
                  [Pose((W / 2, y_pocket - 0.4, PIN_Y - 9.0 - tag_r), (90, 0, 0))]),
        # bought clear acrylic plate stand behind the frame (render stand-in)
        Component("plate_stand_clear_acrylic", "box", (50.0, 3.0, 70.0), "acrylic_clear",
                  [Pose((W / 2 - 25.0, 4.0, 0.0), (-18, 0, 0))]),
        Component("felt_dots", "cyl", (4.0, 1.0), "rubber",
                  [Pose((x, -1.0, 0.0), (90, 0, 0)) for x in (12.0, W - 12.0)]),
    ]
    summary = (f"Pet collar-tag memorial frame, {W:.0f} x {H:.0f} x {tW6 + tW3:.1f} mm "
               f"({W / 25.4:.0f} x {H / 25.4:.0f} in): a walnut 6.4 mm front with a {WIN_W:.0f} x {WIN_H:.0f} mm "
               f"pocket that holds the customer's real collar tag on a brass pin, engraved with a paw print and "
               f"\"{text}\", glued to a walnut 3.2 mm back. Stands on a clear plate stand or hangs.")
    prod = Product(
        SLUG, "Pet Collar-Tag Memorial Frame", 59, "memorial", summary, [back, front], components=comps,
        camera="front_3q", priority=1,
        hardware=[
            "1 x brass escutcheon pin 1.6 mm (#18) x 10 mm, or 1.6 mm brass rod cut to 10 mm (tag peg)",
            "1 x clear acrylic plate stand / easel, 3 in (catalog item)",
            "1 x small sawtooth hanger with 2 nails (optional wall hanging)",
            "4 x 8 mm clear felt / bumper dots",
            "Wood glue, 5 ml sachet",
            "Customer supplies: the pet's collar tag (up to ~45 mm wide, on its split ring)",
        ],
        assembly=[
            "Push the brass pin through the small hole in the back panel from the back, so about 6 mm stands out "
            "of the front. Leave the head flush with the back (a drop of glue holds it).",
            "Spread a thin layer of glue on the back of the front frame, keeping 5 mm away from the window. Lay "
            "it on the back panel with the edges flush and press for 30 minutes under a few books.",
            "Hang the tag's split ring on the brass pin so the tag sits in the pocket.",
            "Stick 2 felt dots on the bottom edge, then stand the frame on the plate stand (or fit the sawtooth "
            "hanger to the back, centred 15 mm below the top, and hang it).",
        ],
        sample_text=text,
        personalization="One engraved line (pet's name / message, up to ~24 characters at full size; longer "
                        "lines shrink to fit). Customer supplies the tag.",
        process_notes=(
            "Profit-designed round 9 kit. Price $59 is a guess (pet memorial frames retail ~$45-69).\n\n"
            "Cost (ESTIMATE, COSTING.md method, batch of 10): laser $19.89 + hardware $1.30 + box $4 + card fee $2.01 = $27.21 per kit, 54% margin at $59 (qty 1 alone: $47.31, 20%, because of the $25 + $15 two-material minimum). "
            " 2 laser parts, about 57 in of cut, 2 sheet types (walnut 6.4 and 3.2). The pocket is a cut "
            "window in the front layer over the solid back layer, not a deep engrave, because area engraving is "
            "billed by the square inch. The paw and text are engraved on the top face only.\n\n"
            "Pocket depth is 6.4 mm, enough for a tag up to ~3 mm thick plus its ring; tags over ~45 mm wide do "
            "not fit the 54 mm window.\n\n"
            "## Fulfilment / touch points\n\n"
            "| Step | Who | Notes |\n|---|---|---|\n"
            "| Cut and engrave the front (walnut 6.4) and back (walnut 3.2), pack flat with the hardware bag | "
            "Fabricator (e.g. Pololu) | No sanding or finish needed; the walnut is left raw (customer may oil it) |\n"
            "| Brass pins, plate stands, felt dots, glue sachets, hangers | Hardware supplier | Catalog items; "
            "pre-counted bags drop-shipped to the fabricator |\n"
            "| Glue the layers, fit the pin, hang the tag | Customer | About 10 minutes plus 30 min glue time |\n"
            "| Per-order name line into the SVG | Andrew | Remove it with a web form that writes `text` and "
            "re-runs `python run_kits.py pet-tag-frame` |\n"),
    )
    prod._hw_cost = HW_COST
    prod._max_mm = H
    return prod
