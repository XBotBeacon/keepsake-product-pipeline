"""B2B kit (round 12, #130): clear engraved acrylic on a bought walnut plaque, service anniversary.

Concept: 09_Ideabook/concepts/round12/130-employee-anniversary.png (round12/PROMPT.md concept 130):
"10 YEARS OF SERVICE — MARCUS LEE — DESERT PEAK REALTY".

  plaque   BOUGHT solid walnut plaque 12 x 9 x 3/4 in. No processing at all: it goes from the blank
           supplier into the kit box.
  panel    clear cast acrylic 3 mm, 254 x 178 mm, 4 standoff holes; the three lines and two dashes are
           engraved (frosted) on its top (front) face in bold sans.
  hardware 4 bought stainless standoffs 1/2 x 1/2 in with screws, 2 black plaque feet + a sawtooth hanger.
The customer marks the plaque through the panel's holes (the panel is the drilling template), starts each
screw with the included awl, screws the standoff barrels on and caps the panel.

Batch (HR orders a plaque per milestone):
    python kit_service_anniversary_plaque.py --csv milestones.csv [--name q3-anniversaries]
CSV columns: years, name [, company, order_id] (company defaults to DESERT PEAK REALTY's place: COMPANY).

World: plaque centred on x = 0, front toward -Y, standing on the desk and leaning back on its feet, mm.
"""
import sys

from shapely.ops import unary_union

import geom as G
import r12_corp as R
from builders import upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "service-anniversary-plaque"
YEARS = "10"
NAME = "MARCUS LEE"
COMPANY = "DESERT PEAK REALTY"

BW, BH, BT = 304.8, 228.6, 19.0           # bought plaque 12 x 9 x 3/4 in
AW, AH, AT = 254.0, 177.8, 3.0             # acrylic panel 10 x 7 in
HOLE_D, HOLE_IN = 6.6, 14.0                # standoff cap thread hole, centre in from the panel edges
SO_R, SO_L = 6.35, 12.7                    # standoff barrel 1/2 x 1/2 in
BLANK_COST = 12.00                         # ESTIMATE (as home-bar-sign: walnut plaque 12 x 9 x 3/4)
HW_COST = 4 * 0.90 + 0.50 + 1.50 + 0.30    # ESTIMATE: 4 standoffs, awl, 2 plaque feet, sawtooth hanger
TIERS = [(1, 149), (10, 99), (25, 96), (50, 94), (100, 92)]


def panel_shape():
    holes = [G.circle(x, y, HOLE_D / 2, 32) for x in (HOLE_IN, AW - HOLE_IN) for y in (HOLE_IN, AH - HOLE_IN)]
    return G.rrect(AW, AH, 4.0).difference(unary_union(holes))


def dash(cy, w=26.0, h=2.6):
    return G.rect(w, h, AW / 2 - w / 2, cy - h / 2)


def engrave(years=YEARS, name=NAME, company=COMPANY):
    l1 = f"{years} YEARS OF SERVICE" if years.strip().isdigit() else years
    g1, f1 = R.fit_text(l1, R.FONT_HEAD, 10.0, AW / 2, 134.0, AW - 60, 0.6)
    g2, f2 = R.fit_text(name, R.FONT_HEAD, 15.0, AW / 2, 82.0, AW - 56, 0.8)
    g3, f3 = R.fit_text(company, R.FONT_HEAD, 8.5, AW / 2, 36.0, AW - 70, 0.8)
    return unary_union([g1, dash(116.0), g2, dash(62.0), g3]), min(f1, f2, f3)


def build(years=YEARS, name=NAME, company=COMPANY):
    eng, fit = engrave(years, name, company)
    y_plaque_front = 0.0
    y_panel_back = y_plaque_front - SO_L
    ax0, az0 = -AW / 2, (BH - AH) / 2
    plaque = Part("walnut_plaque", "walnut_plaque_12x9_blank", G.rrect(BW, BH, 3.0), cut=False,
                  poses=[upright(-BW / 2, BT, 0.0)],
                  note="BOUGHT walnut plaque 12 x 9 x 3/4 in. No cutting or engraving: packed as supplied. "
                       "The outline file is for reference only.")
    panel = Part("acrylic_panel", "acrylic_clear_3", panel_shape(), engrave=eng,
                 poses=[upright(ax0, y_panel_back, az0)],
                 note="Clear cast acrylic 3 mm: text and dashes engraved (frosted) on the top (front) face; four "
                      "6.6 mm standoff holes. Leave the protective film on the back until assembly.")
    hole_xz = [(ax0 + x, az0 + z) for x in (HOLE_IN, AW - HOLE_IN) for z in (HOLE_IN, AH - HOLE_IN)]
    comps = [
        Component("standoff_barrel", "cyl", (SO_R, SO_L), "brushed_alu",
                  [Pose((x, y_plaque_front, z), (90, 0, 0)) for x, z in hole_xz]),
        Component("standoff_cap", "cyl", (SO_R, 6.0), "brushed_alu",
                  [Pose((x, y_panel_back - AT, z), (90, 0, 0)) for x, z in hole_xz]),
        Component("plaque_foot", "box", (22.0, 46.0, 30.0), "black_metal",
                  [Pose((x - 11.0, BT - 30.0, 0.0)) for x in (-BW * 0.22, BW * 0.22)]),
    ]
    summary = (f"Service-anniversary plaque, {BW:.0f} x {BT + SO_L + AT + 6:.0f} x {BH:.0f} mm (12 x 9 in): clear "
               f"engraved acrylic on four standoffs over a bought walnut plaque, \"{years} YEARS OF SERVICE — "
               f"{name} — {company}\".")
    prod = Product(
        SLUG, "Service Anniversary Plaque", TIERS[1][1], "corporate", summary, [plaque, panel], components=comps,
        camera="front_3q", stand="table", lean=10.0, priority=1,
        hardware=["1 x solid walnut plaque 12 x 9 x 3/4 in (bought blank, no processing)",
                  "4 x stainless wall standoffs 1/2 x 1/2 in (12.7 mm) with #6 wood screws",
                  "1 x small bradawl (to start the screws)",
                  "2 x black plaque display feet (slide-on desk stand) + 1 x sawtooth hanger with nails"],
        assembly=[
            "Peel the protective film off the back of the acrylic panel (leave the front film on for now).",
            "Lay the plaque face up. Centre the panel on it (25 mm border all round) and mark the plaque through "
            "the four holes with a pencil.",
            "Press the awl into each mark to start a hole. Unscrew the caps from the standoffs and screw each "
            "barrel to the plaque with its wood screw.",
            "Peel the front film, lay the panel on the barrels and screw the four caps on finger-tight.",
            "For the desk: slide the two black feet onto the bottom edge. For the wall: tap the sawtooth hanger "
            "onto the back, 25 mm below the top edge.",
        ],
        sample_text=f"{years} YEARS OF SERVICE — {name} — {company}",
        personalization="YEARS (a number, or a full first line), NAME (up to ~16 characters) and COMPANY "
                        "(up to ~24). Longer text is shrunk to fit; the CSV batch flags shrinking below 85%.",
    )
    prod._text_fit = fit
    prod._hw_cost = HW_COST
    prod._blank_cost = {"walnut_plaque_12x9_blank": BLANK_COST}
    prod._max_mm = BW
    return prod


NOTES_HEAD = """B2B kit: HR teams and brokerages order these in batches for service milestones. Prices are guesses (acrylic-on-wood service plaques retail ~$75-150).

The plaque is a bought blank that needs NO processing, so it can go straight from the blank supplier to whoever packs the kit; only the acrylic panel is laser work. Engraved on the panel's front (top) face in bold sans: line 1 10 mm caps, name 15 mm, company 8.5 mm, two 26 x 2.6 mm dashes for the concept's "—" separators.

Test: confirm the standoff cap thread fits the 6.6 mm holes (most 1/2 in standoffs use an M6 or 1/4 in cap screw). Black plaque feet: any slide-on "plaque easel foot" pair for 3/4 in plaques.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Walnut plaques | Blank supplier (wholesale), shipped in cases to the packer | No processing |
| Cut + engrave the acrylic panel (front face), leave film on | Fabricator (e.g. Pololu) | Clear 3 mm cast acrylic, one material |
| Standoffs, awl, plaque feet, hanger | Hardware supplier, drop-shipped to the packer | All standard catalog items |
| Pack plaque + panel + hardware bag + card | Fabricator (if it will stock plaques) or Andrew | **Still needs Andrew** unless the fabricator packs: ask Pololu to receive plaque cases and hardware and pack kits, or have the blank supplier drop-ship the plaque and Pololu ship the panel + hardware (two parcels per order) |
| Names list -> panel files | Andrew | `python kit_service_anniversary_plaque.py --csv milestones.csv`; an order form that uploads the CSV removes it |
| Mark, screw, cap, add feet | Customer (10 minutes) | The panel is the drilling template |
"""


@product
def service_anniversary_plaque():
    prod = build()
    notes, _ = R.cost_notes(prod, TIERS, box=4.0, unit="plaque", hw_note="(standoffs, awl, feet, hanger) ")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod


def _make(r):
    p = build(r["years"], r["name"], r.get("company") or COMPANY)
    return p.parts[1], f"{r['years']}y-{r['name']}", p._text_fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Service plaque: one engraved acrylic panel file per person from a CSV")
    ap.add_argument("--csv", required=True, help="columns years, name [, company, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["years", "name"], _make, ["years", "name", "company"],
                               shared_note="Plus {n} walnut plaques and {n} hardware bags (4 standoffs, awl, feet, "
                                           "hanger).")
    R.print_manifest(out, man, "name")
    sys.exit(0 if all(m["file"] for m in man) else 1)
