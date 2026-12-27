"""B2B kit (round 12, #129): walnut desk nameplate on a slotted walnut base.

Concept: 09_Ideabook/concepts/round12/129-desk-nameplate.png (round12/PROMPT.md concept 129):
"DR. ANGELA REYES — CHIEF OF STAFF" (set as two lines, NAME / TITLE; the concept's dangling dash after
the name was an image-generation artefact and is dropped, FIX 2026-10-30).

Two laser parts, no glue:
  plate  walnut 3.2, 229 x 57 mm face, two tabs under its bottom edge; NAME and TITLE
         engraved on the top (front) face in bold sans.
  base   walnut 6.4, 229 x 38 mm (full plate length), two through-slots. The plate's tabs drop through the slots and stand on
         the desk, so the plate is held by 6.4 mm of walnut and its bottom edge sits on the base.
Profit choices: 3.2 mm plate (cut at $0.15/in), a short base (only the base is 6.4 mm), two short slots
instead of one long slot, two compact text blocks.

Batch (offices order a nameplate per person):
    python kit_desk_nameplate.py --csv staff.csv [--name hq-move]
writes one engraved plate file per row into 06_Production_Files/desk-nameplate/batch/<name>/ plus a
manifest. CSV columns: name, title [, order_id]. The base never changes.

World: plate centred on x = 0, front face toward -Y, standing on the desk (z = 0), mm.
"""
import os
import sys

from shapely.ops import unary_union

import geom as G
import r12_corp as R
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "desk-nameplate"
NAME = "DR. ANGELA REYES"
TITLE = "CHIEF OF STAFF"
MAT_PLATE, MAT_BASE = "walnut_3", "walnut_6"
tp, tb = T(MAT_PLATE), T(MAT_BASE)

PW, PH = 228.6, 57.0          # visible plate face (9 x 2.25 in)
TAB_W, TAB_X = 40.0, 52.0     # tab width, tab centre in from each end
BW, BD = PW, 38.0             # base: full plate length (FIX 2026-10-30, audit: base was shorter)
SLOT_Y = 5.0                  # slot centre line behind the base centre (ledge in front, like the concept)
NAME_CAP, TITLE_CAP = 9.5, 7.0
HW_COST = 0.20                # ESTIMATE: 4 felt dots
TIERS = [(1, 99), (10, 59), (25, 55), (50, 52), (100, 49)]


def plate_shape():
    body = G.rect(PW, PH, 0, tb)
    tabs = [G.rect(TAB_W, tb + 0.5, x - TAB_W / 2, 0.0) for x in (TAB_X, PW - TAB_X)]
    return unary_union([body] + tabs)


def base_shape():
    sw = tp + SLOT_CLEARANCE
    sl = TAB_W + SLOT_CLEARANCE
    yc = BD / 2 + SLOT_Y
    off = (PW - BW) / 2          # base is shorter than the plate: tab centres in base coordinates
    slots = [G.rect(sl, sw, x - off - sl / 2, yc - sw / 2) for x in (TAB_X, PW - TAB_X)]
    return G.rrect(BW, BD, 2.0).difference(unary_union(slots))


def engrave(name=NAME, title=TITLE):
    y1 = tb + PH * 0.56
    g1, f1 = R.fit_text(name, R.FONT_HEAD, NAME_CAP, PW / 2, y1, PW - 24, 0.4)
    g2, f2 = R.fit_text(title, R.FONT_HEAD, TITLE_CAP, PW / 2, y1 - TITLE_CAP - 9.0, PW - 60, 0.6)
    return unary_union([g1, g2]), min(f1, f2)


def build(name=NAME, title=TITLE):
    eng, fit = engrave(name, title)
    ys = SLOT_Y                                   # slot centre, world y
    plate = Part("plate", MAT_PLATE, plate_shape(), engrave=eng, poses=[upright(-PW / 2, ys + tp / 2, 0.0)],
                 note="Walnut 3.2 nameplate: NAME and TITLE engraved on the top (front) face; two tabs drop "
                      "through the base slots.")
    base = Part("base", MAT_BASE, base_shape(), poses=[flat(-BW / 2, -BD / 2, 0.0)],
                note="Walnut 6.4 base (full plate length), two through-slots 40.15 x 3.35 mm for the plate tabs. No engraving.")
    comps = [Component("felt_dot", "cyl", (4.0, 0.01), "rubber",
                       [Pose((sx * (BW / 2 - 14), sy * (BD / 2 - 8), 0.0)) for sx in (-1, 1) for sy in (-1, 1)])]
    summary = (f"Desk nameplate, {PW:.0f} x {BD:.0f} x {PH + tb:.0f} mm ({PW / 25.4:.0f} x {BD / 25.4:.1f} x "
               f"{(PH + tb) / 25.4:.1f} in): a walnut plate engraved \"{name} {title}\" standing in a slotted "
               "walnut base.")
    prod = Product(
        SLUG, "Walnut Desk Nameplate", TIERS[1][1], "corporate", summary, [plate, base], components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=["4 x self-adhesive felt dots 8 mm (under the base)"],
        assembly=[
            "Stick a felt dot under each corner of the base.",
            "Hold the nameplate with the engraving toward you and push its two tabs down through the two slots in "
            "the base until the plate's bottom edge sits on the base. The wider ledge of the base goes in front.",
            "No glue is needed. For a permanent fit, put a drop of wood glue in each slot first.",
        ],
        sample_text=f"{name} / {title}",
        personalization="NAME (up to ~22 characters; no trailing dash) and TITLE (up to ~24). Longer text is shrunk "
                        "to fit; the CSV batch flags any line shrunk below 85%.",
    )
    prod._text_fit = fit
    prod._hw_cost = HW_COST
    prod._max_mm = PW
    return prod


NOTES_HEAD = """B2B kit for offices, hospitals and schools (sold in quantity). Prices are guesses: walnut desk nameplates retail ~$35-80; the tiers below are what an office manager would pay per plate.

FIX 2026-10-30 (audit 129): the default NAME no longer ends in the concept's stray "REYES —" dash (an image-generation artefact that read as a typo on the product). Line 1 is the name, line 2 the title. The base now runs the full plate length (229 mm), as in the concept; it was 200 mm and looked short.

Design: bold sans (geom FONTS `sans_bold`), name 9.5 mm caps, title 7 mm caps.

**Vendor split.** Both parts are solid walnut (plate 3.2 mm, base 6.4 mm), so the whole kit is cut and engraved at **Ponoko** (Pololu stocks no walnut): one vendor, one order, flat-packed. Felt dots come from a hardware supplier. A birch version (Pololu) would be cheaper but loses the concept's dark walnut look.

Test cut: the 3.35 mm slots must hold the 3.2 mm plate upright without glue. If it leans, tighten SLOT_CLEARANCE locally to 0.05 mm.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut plate (walnut 3.2) + base (walnut 6.4), engrave the plate's front face, pack flat with felt dots | Fabricator (Ponoko, solid walnut) | Comes off the laser finished: no sanding or oil |
| Felt dots | Hardware supplier, drop-shipped to the fabricator | Standard 8 mm self-adhesive bumpers |
| Names list -> plate files | Andrew | `python kit_desk_nameplate.py --csv staff.csv` writes every plate in one go plus a manifest that flags long names. A web order form that uploads the CSV and runs it would remove this step |
| Proof approval for bulk orders | Andrew -> customer | Send the batch SVGs (or the proof sheet) for sign-off before cutting |
| Push the plate into the base | Customer (30 seconds) | |
"""


@product
def desk_nameplate():
    prod = build()
    notes, _ = R.cost_notes(prod, TIERS, box=4.0, unit="nameplate", hw_note="(felt dots) ")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod


def _make(r):
    p = build(r["name"], r["title"])
    return p.parts[0], f"{r['name']}", p._text_fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Desk nameplate: one engraved plate file per person from a CSV")
    ap.add_argument("--csv", required=True, help="columns name, title [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["name", "title"], _make, ["name", "title"],
                               shared_note="Plus {n} x base (walnut 6.4, standard file) and {n} x 4 felt dots.")
    R.print_manifest(out, man, "name")
    sys.exit(0 if all(m["file"] for m in man) else 1)
