"""B2B kit (round 12, #135): bulk award plaques - gold/black engraved plates on bought walnut plaques.

Concept: 09_Ideabook/concepts/round12/135-award-plaque-bulk.png (round12/PROMPT.md concept 135):
a row of 6 identical walnut award plaques with gold mirror acrylic plates engraved "TEACHER OF THE YEAR 2026"
with different names (a school bulk order).

Per plaque:
  plaque  BOUGHT walnut-finish award plaque 6 x 8 x 1/2 in with a keyhole hanger. No processing.
  plate   two-tone gold/black engraving plastic 1.6 mm (Rowmark LaserMax type), 114 x 152 mm: TITLE (3 lines)
          and the recipient NAME engraved on the top (front) face, so the black core shows as black lettering
          on gold, as in the concept image. Fixed with 4 VHB pads (supplied).
The default product is the concept's order of six (6 plaques, 6 names); prices and margins are per plaque.

Batch (the usual way to order):
    python kit_award_plaque_bulk.py --csv recipients.csv [--name teacher-awards-2026]
writes one engraved plate file per recipient (+ manifest) and nested 12 x 20 in sheets of all the plates.
CSV columns: name [, title, order_id]; title defaults to TITLE ("|" splits lines).

World: plaques in a row along x, front toward -Y, standing on the desk on small easels, mm.
"""
import sys

from shapely.ops import unary_union

import geom as G
import r12_corp as R
from builders import upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "award-plaque-bulk"
TITLE = "TEACHER|OF THE YEAR|2026"
NAMES = ["EMMA WILSON", "LIAM PARKER", "NOAH BENNETT", "AVA MORGAN", "OLIVIA REED", "ETHAN CLARKE"]
FONT = "serif_bold"
PW, PH, PT = 152.4, 203.2, 12.7          # bought plaque 6 x 8 x 1/2 in
AW, AH = 88.9, 127.0                     # plate 3.5 x 5 in (FIX 2026-10-30: was 4.5 x 6 in; smaller plate, less stock)
BLANK_COST = 6.50                        # ESTIMATE: walnut-finish 6 x 8 plaque with keyhole, trophy-supply case price
HW_EACH = 0.30                           # ESTIMATE: 4 VHB pads (the easel is dropped: plaques hang by the keyhole)
GAP = 14.0


def pack(n):
    """ESTIMATE: 1-9 plaques in kit boxes $4 each; 10+ in a shared carton with a sleeve each, $1.50."""
    return 4.0 if n < 10 else 1.5


TIERS = [(1, 69), (6, 45), (10, 39), (25, 37), (50, 36), (100, 35)]   # FIX 2026-10-30: was 89/59/52/50/48/47


def plate_engrave(name, title=TITLE):
    lines = [s.strip() for s in title.split("|") if s.strip()]
    caps = [7.5] * len(lines)                 # FIX: 7.5 mm title caps (were 9), year 8.5 (was 10.5), name 6.5 (was 7)
    if lines and lines[-1].isdigit():
        caps[-1] = 8.5
    out, fits = [], []
    y = AH - 22.0
    for ln, cap in zip(lines, caps):
        g, f = R.fit_text(ln, FONT, cap, AW / 2, y - cap, AW - 14, 0.3)
        out.append(g)
        fits.append(f)
        y -= cap + 5.0
    g, f = R.fit_text(name, FONT, 6.5, AW / 2, 24.0, AW - 14, 0.4)
    return unary_union(out + [g]), min(fits + [f])


def plate_part(name, title=TITLE, poses=None):
    eng, fit = plate_engrave(name, title)
    return Part("plate", "rowmark_gold_black", G.rrect(AW, AH, 3.0), engrave=eng, poses=poses or [Pose()],
                note=f"Two-tone gold/black 1.6 mm plate for {name}: engraved (black shows) on the top (front) face."), fit


def build(names=NAMES, title=TITLE):
    n = len(names)
    x0 = -(n * PW + (n - 1) * GAP) / 2
    xs = [x0 + i * (PW + GAP) for i in range(n)]
    plaque = Part("plaque", "walnut_plaque_6x8_blank", G.rrect(PW, PH, 2.0), cut=False,
                  poses=[upright(x, PT, 0.0) for x in xs],
                  note="BOUGHT walnut-finish award plaque 6 x 8 x 1/2 in with keyhole hanger (Abbott Trophies stock). No processing; "
                       "outline for reference only.")
    parts = [plaque]
    for i, (nm, x) in enumerate(zip(names, xs)):
        p, _ = plate_part(nm, title, [upright(x + (PW - AW) / 2, 0.0, (PH - AH) / 2)])
        p.name = f"plate_{i + 1:02d}"
        parts.append(p)
    comps = []                                   # FIX: no easel (fewer parts); plaques hang by their keyhole
    return parts, comps


NOTES_HEAD = """FIX 2026-10-30 (audit 135: Rowmark gold/black is not Pololu stock; $52 per plaque vs trophy-shop $20-35 for a 6 x 8; wedding/bulk kits were priced 2-3x the market). To approach the market price the engraving area and the parts were cut: the plate is 3.5 x 5 in (was 4.5 x 6 in), title caps 7.5 mm (year 8.5, name 6.5; were 9 / 10.5 / 7), billed engraving ~4 sq in (was 6.2), and the black easel is dropped (the plaques hang by their keyhole). Per-plaque price at 10 is now **$39 (was $52)**; tiers $69 / 45 / 39 / 37 / 36 / 35 for 1 / 6 / 10 / 25 / 50 / 100. Still above the cheapest trophy-shop plaques ($20-35) but in reach.

**Vendor split.** No Pololu or Ponoko parts. **Abbott Trophies (Las Vegas)** stocks two-tone gold/black engraving plastic (Rowmark type) and bought plaque blanks, cuts and engraves the plates, and can stick each plate on its plaque and pack it: one vendor, nothing for Andrew to handle. (Backup: buy Rowmark sheet direct from a sign-supply distributor and have it cut by the same shop.) Pololu stocks no Rowmark, and Ponoko's gold mirror acrylic engraves to faint frosted letters, so neither is used.

B2B kit for schools, leagues and companies ordering the same award for many people. Prices are guesses per plaque.

The plaque is a bought blank with no processing, so the only laser work is one small plate per person (the plates nest on 12 x 20 in sheets). Engraving, top face only: title 9 mm caps (year 10.5 mm) and name 7 mm caps in bold serif (geom FONTS `serif_bold`), as in the concept.

MATERIAL CHANGE from the concept prompt: the prompt says gold mirror acrylic, but engraving the top face of mirror acrylic gives pale frosted letters that barely read (first render). The concept IMAGE shows black lettering on gold, which is two-tone gold/black engraving plastic, the standard trophy-plate stock. It is costed at the COSTING.md Rowmark rate (local trophy shop, $20 minimum). Gold mirror acrylic 3 mm (Pololu) is a drop-in swap at about the same cost if Andrew prefers it.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Plaques | Blank supplier (trophy-supply wholesale), shipped in cases to the packer | No processing |
| Cut + engrave the plates (nested sheets) | Abbott Trophies (stocks two-tone gold/black) | Gold/black engraving plastic, one material |
| VHB pads | Hardware supplier, drop-shipped to the packer | |
| Stick the plate on (or pack plate + pads with the plaque) per recipient | Abbott Trophies | Trophy shops do this every day; no Andrew step |
| Recipient list -> plate files + nested sheets | Andrew | `python kit_award_plaque_bulk.py --csv recipients.csv`; an upload form would remove it |
| Peel, stick plate (4 VHB pads), stand on the easel | Customer (2 min per plaque) | |
"""


@product
def award_plaque_bulk():
    parts, comps = build()
    prod = Product(
        SLUG, "Bulk Award Plaques (set of 6 shown)", TIERS[2][1], "corporate",
        f"Award plaques, each {PW:.0f} x {PT:.0f} x {PH:.0f} mm (6 x 8 in): a bought walnut plaque with a gold/black "
        f"engraved plate \"{TITLE.replace('|', ' ')}\" and the recipient's name. Shown as the concept's "
        f"order of {len(NAMES)}.",
        parts, components=comps, camera="front_3q", stand="table", lean=6.0, priority=1,
        hardware=["Per plaque: 1 x walnut-finish award plaque 6 x 8 x 1/2 in with keyhole (bought blank, no processing)",
                  "Per plaque: 4 x VHB double-sided pads 12 mm"],
        assembly=["Peel the protective film off the back of the plate (keep the front film on).",
                  "Stick a VHB pad near each corner on the back of the plate.",
                  "Centre the plate on the plaque (32 mm border at the sides, 38 mm top and bottom) and press "
                  "firmly for 30 seconds. Peel the front film.",
                  "Hang the plaque from its keyhole (or lean it on a shelf)."],
        sample_text=f"{TITLE.replace('|', ' / ')} / {', '.join(NAMES)}",
        personalization="TITLE (up to 3 lines of ~14 characters, '|' splits lines) and one NAME per plaque (up "
                        "to ~20 characters) - via the CSV batch.",
    )
    prod._units = len(NAMES)
    prod._hw_cost = HW_EACH * len(NAMES)
    prod._blank_cost = {"walnut_plaque_6x8_blank": BLANK_COST}
    prod._max_mm = PH
    notes, _ = R.cost_notes(prod, TIERS, box=pack, unit="plaque", hw_note="(VHB pads) ",
                            box_note="packaging $4 per plaque for 1-9, $1.50 per plaque in a shared carton for 10+ "
                                     "(ESTIMATE)")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod


def _make(r):
    p, fit = plate_part(r["name"], r.get("title") or TITLE)
    return p, r["name"], fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Award plaques: one engraved plate file per recipient from a CSV")
    ap.add_argument("--csv", required=True, help="columns name [, title, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["name"], _make, ["name", "title"],
                               shared_note="Plus {n} walnut plaques (bought) and {n} x (4 VHB pads + easel).")
    rows = [r for r in R.read_csv(a.csv) if r.get("name")]
    n, s = R.write_nest([_make(r)[0] for r in rows], out, "plates", "Award plates (two-tone gold/black 1.6 mm)")
    print(f"nested {n} plates on {s} sheet(s)")
    R.print_manifest(out, man, "name")
    sys.exit(0 if all(m["file"] for m in man) else 1)
