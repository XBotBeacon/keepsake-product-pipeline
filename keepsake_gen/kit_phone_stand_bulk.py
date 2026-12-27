"""B2B kit (round 14, #182): walnut phone stand with a small engraved emblem and "NORTHWIND DENTAL", in bulk.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 182: a 2-part walnut phone stand with a small engraved
company emblem and "NORTHWIND DENTAL", on a desk with a phone. (Not the round-10 headphone stand: this one
holds a phone.)

Two distinct laser parts (3 pieces), all walnut 3.2, slot-locked, no glue:
  lip    106 x 46 mm front panel. Engraved on its front face: the emblem (a ring round a tooth, 15 mm, own
         geometry) between the two slots and "NORTHWIND DENTAL" (bold sans, 6 mm caps) above them. Its top
         edge stands 10 mm above the phone floor, so it is the lip that stops the phone sliding.
  rib    x2 side ribs, 48 mm apart: a 16 mm deep phone floor 36 mm above the desk and a backrest at 68 deg
         from horizontal, 84 mm long; a stepped nose drops into the lip's two bottom slots.
The phone leans back on both backrests at 68 deg (usable for video calls and reading). Any width fits: there are
no side walls, and the 106 mm lip covers phones up to ~80 mm wide in a case (and wider). Phones up to 14 mm
thick with a case sit on the floor. The floor is 36 mm up and open between the ribs, so a straight USB-C plug
(up to ~32 mm) clears the desk: the cable runs out the back between the ribs.

Batch:
    python kit_phone_stand_bulk.py --csv companies.csv [--name dental-2026]   # columns company [, order_id]
    python kit_phone_stand_bulk.py --nest 50

World: lip front face at y = 3 mm (rib noses at y = 0), desk at z = 0, mm.
"""
import math
import os
import sys

from shapely.ops import unary_union

import r12_corp as R
import r13_xmas_b as XB
import r14_office as O
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "phone-stand-bulk"
COMPANY = "NORTHWIND DENTAL"
MAT = "walnut_3"
t = T(MAT)

PW, PH = 106.0, 46.0
RIB_X = (-24.0, 24.0)
FLOOR_Z, FLOOR_D = 36.0, 16.0
ANGLE, BACK_LEN, FOOT_X = 68.0, 84.0, 82.0
NOSE = 3.0
CAP = 6.0
EMBLEM_D = 15.0
PHONE = (76.0, 10.0, 158.0)       # render: a phone in a case (w, thickness, h)
HW_COST = 0.15                    # ESTIMATE: 3 felt dots
PACK = 0.60                       # ESTIMATE: kraft sleeve + carton share (bulk)
TIERS = [(1, 65), (10, 27), (25, 26.5), (50, 26), (100, 26)]


def rib():
    return O.rib_profile(t, PH, FLOOR_Z, FLOOR_D, ANGLE, BACK_LEN, FOOT_X, nose=NOSE)


def lip_engrave(company=COMPANY, emblem=True):
    out = []
    g, fit = R.fit_text(company, O.FONT_HEAD, CAP, PW / 2, PH / 2 + 6.5, PW - 12, 0.3)
    out.append(g)
    if emblem:
        out.append(O.tooth_emblem(PW / 2, PH / 2 - EMBLEM_D / 2 - 2.0, EMBLEM_D))
    return unary_union(out), fit


def lip(company=COMPANY, poses=None):
    eng, fit = lip_engrave(company)
    shape = O.lip_panel(PW, PH, [PW / 2 + x for x in RIB_X], t)
    return Part("lip", MAT, shape, engrave=eng, poses=poses or [upright(-PW / 2, NOSE + t, 0.0)],
                note="Walnut 3.2 front lip: emblem + company engraved on the top (front) face; two "
                     f"{t + 0.15:.2f} mm slots up from the bottom edge."), fit


@product
def phone_stand_bulk():
    lp, fit = lip()
    rs, info = rib()
    ribs = Part("rib", MAT, rs, poses=[O.side(x - t / 2, 0.0, 0.0) for x in RIB_X],
                note="Walnut 3.2 side rib x2: phone floor 36 mm up, 68 deg backrest; stepped nose drops into the "
                     "lip slots.")
    lean = 90 - ANGLE
    s, c = math.sin(math.radians(lean)), math.cos(math.radians(lean))
    yb = info["x_back"]
    d = PHONE[1]
    loc = (-PHONE[0] / 2, yb - d * c, FLOOR_Z + d * s + 0.3)
    phone = [Component("phone_case", "box", PHONE, "black_metal", [Pose(loc, (-lean, 0, 0))]),
             # screen: a thin glossy panel on the front face, inset 4 mm
             Component("phone_screen", "box", (PHONE[0] - 8, 0.6, PHONE[2] - 10), "navy_photo",
                       [Pose((loc[0] + 4, loc[1] - 0.5 * c + 5 * s, loc[2] + 0.5 * s + 5 * c), (-lean, 0, 0))])]
    felt = Component("felt_dot", "cyl", (4.0, 0.01), "rubber",
                     [Pose((x, FOOT_X - 8.0, 0.0)) for x in RIB_X] + [Pose((0.0, NOSE + t / 2, 0.0))])
    H = info["top"][1]
    prod = Product(
        SLUG, "Walnut Phone Stand (Bulk)", TIERS[1][1], "corporate",
        f"Desk phone stand, {PW:.0f} x {FOOT_X:.0f} x {H:.0f} mm ({PW / 25.4:.1f} x {FOOT_X / 25.4:.1f} x "
        f"{H / 25.4:.1f} in): a walnut lip engraved with an emblem and \"{COMPANY}\" slotted onto two walnut "
        f"ribs; holds a phone (up to ~80 mm wide and 14 mm thick in its case) at {ANGLE:.0f} deg.",
        [lp, ribs], components=phone + [felt], camera="front_3q", stand="table", priority=1,
        hardware=["3 x self-adhesive felt dots 8 mm (under the rib feet and the lip)"],
        assembly=[
            "Hold the lip panel with the engraving toward you and the two slots pointing down.",
            "Hold a rib upright with its stepped end at the front and the sloped back edge behind. Lower the lip's "
            "left slot over the rib's low nose, just behind the little front tab, and press down until the bottom "
            "edges are level. Repeat with the second rib in the right slot.",
            "Stick a felt dot under each rib foot and one under the lip.",
            "Stand the phone on the two small floors behind the lip and lean it back on the sloped edges. To "
            "charge it while it stands, plug the cable in first and run it out the back between the ribs.",
        ],
        sample_text=f"[tooth emblem] {COMPANY}",
        personalization="COMPANY (up to ~16 characters at full size; longer names shrink to fit, the CSV batch "
                        "flags any name shrunk below 85%). The emblem is a stock tooth-in-a-ring for dental "
                        "offices; a client logo can replace it (see touch points).",
    )
    prod._hw_cost = HW_COST
    prod._text_fit = fit
    notes, m10, res = XB.b2b_notes(prod, TIERS, box=PACK, unit="stand", hw_note="(felt dots) ",
                                   box_note=f"packaging ${PACK:.2f} (kraft sleeve + carton share; bulk only)")
    prod.process_notes = NOTES_HEAD + "\n" + notes + f"\n**Margin at 10 stands: {m10 * 100:.1f}%.**\n\n" + TOUCH
    return prod


NOTES_HEAD = """B2B kit for dental and medical offices, realtors and firms that give branded desk gifts (sold by quantity; a single stand is a $65 sample, which carries the $25 Pololu minimum). Prices are guesses: engraved walnut phone stands sell for about $20-35 one-off on Etsy and $15-28 each in 25-100 lots with a logo (bamboo promo stands are $8-15). At $26-27 this sits at the top of the walnut bulk range: every tier is held at 50% or more, and cutting dominates, so there is almost no volume discount. A lower price needs a lower confirmed Pololu cut rate.

Function (the concept's "must actually stand"): backrest 68 deg from horizontal, 84 mm long (supports the phone to ~80 mm up its back), floor 16 mm deep at 36 mm above the desk, lip 10 mm above the floor. The ribs run 82 mm back, well behind the phone's centre of mass, so tapping the screen does not tip it. Ribs 48 mm apart: any phone wider than ~55 mm rests on both; the 106 mm lip covers phones up to ~80 mm wide in a case. The open space under the floor lets a straight USB-C plug clear the desk.

Design: concept "2-part" = one lip + one rib design (cut twice). All walnut 3.2 (one Pololu material, cheap 3 mm cut rate). Engraving is one compact text line + the 15 mm emblem (about 1.6 sq in billed). The emblem is our own geometry (ring + molar), not a font glyph or a real company logo.

Test cut for Andrew: one stand with a large phone (e.g. a 6.7 in phone in a case, ~240 g) to confirm the 3.2 mm walnut ribs are stiff enough and the slots are snug. If the ribs flex, cut the ribs from walnut 6.4 (adds about $3.50 a stand and a second Pololu material).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave (walnut 3.2), pack each stand flat (3 pieces + felt dots) in a kraft sleeve | Fabricator (e.g. Pololu) | Comes off the laser finished |
| Felt dots | Hardware supplier, drop-shipped to the fabricator | Standard 8 mm bumpers |
| Company name -> lip files | Andrew (once per order) | `python kit_phone_stand_bulk.py --csv companies.csv`; an order form that writes the CSV removes this step |
| Client logo instead of the tooth emblem | Andrew | Convert the logo to filled outlines (strokes >= 2 mm), max 15 mm, and swap it in `lip_engrave` |
| Slot together (30 seconds) | Customer | |
"""


def _make(r):
    p, fit = lip(r.get("company") or COMPANY)
    return p, r.get("company") or COMPANY, fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Phone stand: engraved lip files from a CSV, or a nest")
    ap.add_argument("--csv", help="columns company [, order_id]")
    ap.add_argument("--nest", type=int, help="number of identical stands to nest (lip + 2 ribs each)")
    ap.add_argument("--name", default=None, help="batch folder name")
    a = ap.parse_args()
    if a.csv:
        out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["company"], _make, ["company"],
                                   shared_note="Plus {n} x 2 ribs (standard file) and {n} x 3 felt dots.")
        R.print_manifest(out, man, "company")
    elif a.nest:
        out = os.path.join(R.PROD_DIR, SLUG, "batch", a.name or f"standard-{a.nest}")
        p, _ = lip()
        rs, _ = rib()
        n1, s1 = R.write_nest([p] * a.nest, out, "lips", "Phone stand lips (walnut 3.2)")
        n2, s2 = R.write_nest([Part("rib", MAT, rs)] * (2 * a.nest), out, "ribs", "Phone stand ribs (walnut 3.2)")
        print(f"nested {n1} lips on {s1} sheet(s), {n2} ribs on {s2} sheet(s) -> {out}")
    else:
        ap.error("give --csv or --nest")
    sys.exit(0)
