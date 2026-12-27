"""B2B kit (round 14, #181): walnut desk business-card holder, "SUMMIT LAW", sold in bulk.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 181: a walnut desk business-card holder (2 slotted
parts) with a small engraved company name "SUMMIT LAW", in bulk.

Two distinct laser parts (3 pieces), all walnut 3.2, slot-locked, no glue:
  lip    100 x 24 mm front lip panel; "SUMMIT LAW" engraved on its front face (bold sans, 7 mm caps);
         two cross-lap slots up from its bottom edge.
  rib    x2 side ribs (a stepped nose that drops into the lip slots). Each rib carries a 20 mm deep card floor 6 mm above
         the desk and a backrest at 70 deg from horizontal, so standard 3.5 x 2 in (89 x 51 mm) cards lean
         back 20 deg. Ribs are 60 mm apart, so an 89 mm card rests on both.
Holds about 50 cards. Footprint 100 x 58 mm, 46 mm tall (plus the cards).

Batch (one company per order, or one file set per client):
    python kit_business_card_holder.py --csv companies.csv [--name law-2026]   # columns company [, order_id]
    python kit_business_card_holder.py --nest 50                              # 50 identical holders

World: lip panel front face at y = 3 mm (nose of the ribs at y = 0), desk at z = 0, mm.
"""
import os
import sys

from shapely import affinity

import r12_corp as R
import r13_xmas_b as XB
import r14_office as O
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "business-card-holder"
COMPANY = "SUMMIT LAW"
MAT = "walnut_3"
t = T(MAT)

PW, PH = 100.0, 24.0             # lip panel
RIB_X = (-30.0, 30.0)            # rib centres from the middle
FLOOR_Z, FLOOR_D = 6.0, 20.0     # card floor height and depth
ANGLE, BACK_LEN, FOOT_X = 70.0, 40.0, 58.0
NOSE = 3.0
CAP = 7.0
CARD = (88.9, 50.8)              # 3.5 x 2 in
HW_COST = 0.15                   # ESTIMATE: 3 felt dots (bulk sheet)
PACK = 0.60                      # ESTIMATE: kraft sleeve + carton share (bulk, no gift box)
TIERS = [(1, 59), (10, 19), (25, 18), (50, 17.5), (100, 17)]


def rib():
    s, info = O.rib_profile(t, PH, FLOOR_Z, FLOOR_D, ANGLE, BACK_LEN, FOOT_X, nose=NOSE)
    return s, info


def lip_engrave(company=COMPANY):
    # text sits above the slot tops (PH / 2) with >= 2 mm clear
    g, fit = R.fit_text(company, O.FONT_HEAD, CAP, PW / 2, PH / 2 + 2.6, PW - 14, 0.3)
    return g, fit


def lip(company=COMPANY, poses=None):
    eng, fit = lip_engrave(company)
    shape = O.lip_panel(PW, PH, [PW / 2 + x for x in RIB_X], t)
    return Part("lip", MAT, shape, engrave=eng, poses=poses or [upright(-PW / 2, NOSE + t, 0.0)],
                note=f"Walnut 3.2 front lip, company name engraved on the top (front) face; two {t + 0.15:.2f} mm "
                     "cross-lap slots up from the bottom edge."), fit


@product
def business_card_holder():
    lp, fit = lip()
    rs, info = rib()
    ribs = Part("rib", MAT, rs, poses=[O.side(x - t / 2, 0.0, 0.0) for x in RIB_X],
                note="Walnut 3.2 side rib x2: card floor + 70 deg backrest; stepped nose drops into the lip slots.")
    # a stack of ~35 cards leaning on the backrests (render only)
    d = 12.0
    import math
    s20, c20 = math.sin(math.radians(90 - ANGLE)), math.cos(math.radians(90 - ANGLE))
    yb = info["x_back"]
    cards = Component("business_cards", "box", (CARD[0], d, CARD[1]), "paper",
                      [Pose((-CARD[0] / 2, yb - d * c20, FLOOR_Z + d * s20 + 0.3), (-(90 - ANGLE), 0, 0))])
    felt = Component("felt_dot", "cyl", (4.0, 0.01), "rubber",
                     [Pose((x, FOOT_X - 8.0, 0.0)) for x in RIB_X] + [Pose((0.0, NOSE + t / 2, 0.0))])
    prod = Product(
        SLUG, "Walnut Business Card Holder", TIERS[1][1], "corporate",
        f"Desk business-card holder, {PW:.0f} x {FOOT_X:.0f} x {info['top'][1]:.0f} mm "
        f"({PW / 25.4:.1f} x {FOOT_X / 25.4:.1f} x {info['top'][1] / 25.4:.1f} in): a walnut lip panel engraved "
        f"\"{COMPANY}\" cross-lapped onto two walnut ribs; holds ~50 standard 3.5 x 2 in cards at a 20 deg lean.",
        [lp, ribs], components=[cards, felt], camera="front_3q", stand="table", priority=1,
        hardware=["3 x self-adhesive felt dots 8 mm (under the rib feet and the lip)"],
        assembly=[
            "Hold the lip panel with the engraving toward you and the slots pointing down.",
            "Hold a rib upright with its stepped end at the front. Lower the lip's left slot over the rib's low "
            "nose, just behind the little front tab, and press down until the bottom edges are level and the lip "
            "sits against the tall part of the rib. Repeat with the second rib in the right slot.",
            "Stand it on the desk: the ribs run front to back, the low floor and the sloped backrest sit behind "
            "the lip. Stick a felt dot under each rib foot and one under the lip.",
            "Drop a stack of business cards (3.5 x 2 in) behind the lip so they rest on both floors and lean "
            "back on the sloped edges. No glue needed; a drop of wood glue in each slot makes it permanent.",
        ],
        sample_text=COMPANY,
        personalization="COMPANY (up to ~14 characters at full size; longer names shrink to fit, and the CSV "
                        "batch flags any name shrunk below 85%).",
    )
    prod._hw_cost = HW_COST
    prod._text_fit = fit
    notes, m10, res = XB.b2b_notes(prod, TIERS, box=PACK, unit="holder", hw_note="(felt dots) ",
                                   box_note=f"packaging ${PACK:.2f} (kraft sleeve + carton share; bulk only)")
    prod.process_notes = (NOTES_HEAD + "\n" + notes + f"\n**Margin at 10 holders: {m10 * 100:.1f}%.**\n\n" + TOUCH)
    return prod


NOTES_HEAD = """B2B kit for law firms, realtors, clinics and small offices (sold by quantity; a single holder is a $59 sample, which carries the $25 Pololu minimum). Prices are guesses: engraved wooden business-card holders sell for about $15-30 one-off on Etsy and $12-20 each in 25-100 lots with a logo. Every tier is held at 50% or more; the unit cost barely falls with quantity (cutting dominates), so the discount is small.

Design: concept "2 slotted parts" = one lip panel + one rib design (cut twice), cross-lapped. All walnut 3.2 so one Pololu material (one minimum) and the cheap 3 mm cut rate. The lip is the only engraved face (one small text block, ~1 sq in billed). Cards: standard US 3.5 x 2 in (89 x 51 mm), 20 deg lean (backrest at 70 deg); the ribs sit 60 mm apart, so the card bridges them; the lip hides the bottom 18 mm of the front card, so ~2/3 of the card shows.

Test cut for Andrew: one holder, to confirm the 3.35 mm cross-lap slots are snug in walnut ply (tighten SLOT_CLEARANCE locally if loose) and that a 50-card stack stands without sliding.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave (walnut 3.2), pack each holder flat (3 pieces + felt dots) in a kraft sleeve | Fabricator (e.g. Pololu) | Comes off the laser finished; no sanding or oil |
| Felt dots | Hardware supplier, drop-shipped to the fabricator | Standard 8 mm bumpers |
| Company name -> files (or one per client from a CSV) | Andrew (once per order) | `python kit_business_card_holder.py --csv companies.csv`; an order form that writes the CSV removes this step |
| Logo instead of text | Andrew | Not in this version: convert a client logo to filled outlines (strokes >= 2 mm) and swap it for the text |
| Slot together (30 seconds) | Customer | |
"""


def _make(r):
    p, fit = lip(r.get("company") or COMPANY)
    return p, r.get("company") or COMPANY, fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Business card holder: engraved lip files from a CSV, or a nest")
    ap.add_argument("--csv", help="columns company [, order_id]")
    ap.add_argument("--nest", type=int, help="number of identical holders to nest (lip + 2 ribs each)")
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
        rp = Part("rib", MAT, rs)
        n1, s1 = R.write_nest([p] * a.nest, out, "lips", "Card holder lips (walnut 3.2)")
        n2, s2 = R.write_nest([rp] * (2 * a.nest), out, "ribs", "Card holder ribs (walnut 3.2)")
        print(f"nested {n1} lips on {s1} sheet(s), {n2} ribs on {s2} sheet(s) -> {out}")
    else:
        ap.error("give --csv or --nest")
    sys.exit(0)
