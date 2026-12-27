"""Bulk wedding kit 121: table numbers - a clear acrylic panel with a big script numeral scored as a thin
outline (like the concept), a thin walnut top cap, standing in a bought slotted walnut base.

FIX 2026-10-30 (AUDIT_4 #121): $27 each was 2-3x the market ($8-15). Redesigned for low cost: the solid filled
numeral (~5.2 sq in of raster) becomes a 75 mm swash-italic numeral drawn as a 0.6 mm vector-scored OUTLINE
(the concept's own look, ~1.7 sq in billed), and the concept's thin walnut top cap is back as a bought slotted
strip. Repriced $27 -> $18.75 at 25. Previous version: _replaced/kit_table_numbers_pre_fix.py.

Concept: 09_Ideabook/concepts/round12/121-table-numbers.png (round12/PROMPT.md concept 121).

Parts per table number:
  panel   clear cast acrylic 3 mm, 90 x 140 mm, numeral outline vector-scored on the front (top) face.
  cap     bought solid-walnut strip 4 x 3/8 x 3/8 in with a 1/8 in saw kerf, pushed onto the top edge.
          Panels are gang-cut 9 per 305 x 508 sheet with common-line (shared-edge) cutting.
  base    bought solid-walnut slotted sign base 6 x 1.5 x 3/4 in (1/8 in saw slot), NOT laser work.

Batch (one wedding = one list of tables):
    python kit_table_numbers.py --csv tables.csv [--name smith-wedding]
CSV columns: number (any short label: 7, 12, HEAD TABLE...), optional qty (copies, default 1).
Writes one panel file per row plus nested common-line gang sheets (9 panels per sheet) into
06_Production_Files/table-numbers/batch/<name>/ with a manifest.
"""
import os

from shapely import affinity
from shapely.ops import unary_union

import geom as G
import r12_wedding as R
from builders import T
from model import SLOT_CLEARANCE, Part, Pose, Product
from products import product

SLUG = "table-numbers"
NUMBER = "7"
FONT = "serif_italic"           # geom.FONTS key (Georgia italic: old-style figure with a swash tail)
FONT_WORD = "serif_book"        # for word labels such as HEAD TABLE

PANEL_W, PANEL_H = 90.0, 140.0          # FIX: was 95 x 150
SLOT_DEPTH = 9.5                # 3/8 in saw slot in the base
BASE_L, BASE_D, BASE_T = 152.4, 38.1, 19.0
NUM_H = 75.0                    # overall numeral height (mm), top of the 7 to the end of its tail
SCORE_W = 0.6                   # FIX: the numeral is a vector-scored outline of this width
CAP_L, CAP_S, CAP_KERF = 101.6, 9.5, 6.0   # bought walnut top-cap strip: 4 in long, 3/8 in square, kerf depth
NUM_MAX_W = 74.0
NUM_MAX_W_MULTI = 74.0          # 10-999: same billed engraving box as one digit, a little shorter
tA = T("acrylic_clear_3")

PRICE_TIERS = [(1, 72.0), (10, 19.50), (25, 18.75), (50, 18.50), (100, 18.50)]   # FIX: was $72 / $28-26
CAP_COST = 1.00                 # ESTIMATE: kerfed walnut cap strip, same wholesale supplier as the base
import model as _M
_M.MATERIALS.setdefault("walnut_cap_strip", dict(
    t=CAP_S, label="Solid walnut cap strip 4 x 3/8 x 3/8 in, 1/8 in saw kerf 1/4 in deep (bought, not cut)",
    render="walnut", laser=False))


def numeral(label):
    """Engraved label, centred in the visible part of the panel (above the base)."""
    label = label.strip().upper() if not label.strip().isdigit() else label.strip()
    vis_mid = SLOT_DEPTH + (PANEL_H - SLOT_DEPTH - CAP_KERF) / 2
    if label.isdigit() and len(label) <= 3:
        g = G.text(label, FONT, 80.0, 0, 0, "left")
        minx, miny, maxx, maxy = g.bounds
        k = NUM_H / (maxy - miny)
        g = affinity.scale(g, k, k, origin=(0, 0))
        # two/three digits: cap the width so the engraved box (the billed area) stays near a single digit's
        g, fit = R.fit_w(g, NUM_MAX_W if len(label) == 1 else NUM_MAX_W_MULTI)
        g = g.difference(g.buffer(-SCORE_W))          # FIX: thin outline (vector score), not a filled numeral
    else:
        # word labels (HEAD TABLE, FAMILY...): up to 2 lines of bold serif, 14 mm caps
        words = label.split()
        lines = [" ".join(words[: (len(words) + 1) // 2]), " ".join(words[(len(words) + 1) // 2:])] if len(words) > 1 \
            else [label]
        gs = []
        for i, ln in enumerate(lines):
            w = R.bold_text(ln, "serif_bold", 14.0, 0, -i * 24.0, "center")
            gs.append(w.difference(w.buffer(-SCORE_W)))   # outline words too
        g, fit = R.fit_w(unary_union(gs), NUM_MAX_W)
    return R.centre(g, PANEL_W / 2, vis_mid), fit


def build(label=NUMBER, slug=SLUG, check_margin=True):
    eng, fit = numeral(label)
    panel_shape = G.rect(PANEL_W, PANEL_H)
    if not eng.within(panel_shape.buffer(-6.0)):
        raise RuntimeError("numeral runs off the panel")

    # base (bought blank, reference outline with the saw slot), lying flat
    slot_w = tA + SLOT_CLEARANCE
    base_shape = G.rect(BASE_L, BASE_D).difference(G.rect(PANEL_W + 6.0, slot_w, (BASE_L - PANEL_W - 6.0) / 2,
                                                            BASE_D / 2 - slot_w / 2))
    y_panel_back = BASE_D / 2 - BASE_D / 2 + tA / 2        # world y of the panel's back face (base centred on y=0)
    parts = [
        Part("panel", "acrylic_clear_3", panel_shape, engrave=eng,
             poses=[Pose((-PANEL_W / 2, y_panel_back, BASE_T - SLOT_DEPTH), (90, 0, 0))],
             note="Clear acrylic panel, numeral fill-engraved on the front (top) face; leave the paper on the back. "
                  "Gang-cut 9 per sheet (see batch gang sheets)."),
        Part("base", "walnut_slot_base_6", base_shape, cut=False,
             poses=[Pose((-BASE_L / 2, -BASE_D / 2, 0.0))],
             note="BOUGHT slotted walnut base 6 x 1.5 x 3/4 in, 1/8 in slot 3/8 in deep. Not laser work; outline is "
                  "a reference only."),
        Part("cap", "walnut_cap_strip", G.rect(CAP_L, CAP_S), cut=False,
             poses=[Pose((-CAP_L / 2, y_panel_back - tA / 2 - CAP_S / 2, BASE_T - SLOT_DEPTH + PANEL_H - CAP_KERF), (0, 0, 0))],
             note="BOUGHT walnut cap strip 4 x 3/8 x 3/8 in with a 1/8 in kerf; pushes onto the panel's top edge."),
    ]
    R.check_parts(parts)

    cut_in, per_sheet = R.common_line_per_part_in(PANEL_W, PANEL_H)
    table, rows, worst = R.tier_table(
        Product(slug, "", 0, "", "", parts), PRICE_TIERS, units_in_model=1, hardware=0.0, pack_unit=0.35,
        pack_order=4.0, cut_in_override={"panel": cut_in}, blank_prices={"walnut_cap_strip": CAP_COST},
        unit_word="table number",
        min_margin=0.50 if check_margin else -9.0)

    summary = (f"Wedding table number, {BASE_L:.0f} W x {BASE_D:.0f} D x {BASE_T - SLOT_DEPTH + PANEL_H:.0f} mm H "
               f"({BASE_L / 25.4:.0f} x {BASE_D / 25.4:.1f} x {(BASE_T - SLOT_DEPTH + PANEL_H) / 25.4:.1f} in). "
               f"Clear 3 mm acrylic panel {PANEL_W:.0f} x {PANEL_H:.0f} mm with a {NUM_H:.0f} mm swash-italic numeral "
               f"\"{label}\" scored as a fine outline, a thin walnut top cap and a bought slotted walnut base. One part "
               "per table changes.")
    hardware = ["1 x solid-walnut slotted sign base, 6 x 1.5 x 3/4 in, 1/8 in (3.2 mm) saw slot 3/8 in deep "
                "(wholesale 'wood place card / sign holder' stock; ESTIMATE $3.00 each in 50s)",
                "1 x solid-walnut cap strip 4 x 3/8 x 3/8 in with a 1/8 in saw kerf 1/4 in deep (same supplier; "
                "ESTIMATE $1.00 each)",
                "Poly bag per number; one shipping carton per order"]
    asm = ["Peel the protective paper off both sides of the acrylic panel.",
           "Push the panel straight down into the slot of the walnut base, engraved side facing the guests. "
           "It is a snug friction fit; no glue.",
           "Push the walnut cap strip down onto the top edge of the panel, kerf first, centred.",
           "Set one number on each table. To store, lift the panels out and keep them flat in their bags."]
    notes = (
        "FIX 2026-10-30 (AUDIT_4 #121, action 'script numeral and a thin top cap; reprice toward $15-18'). "
        "Redesigned for low cost: (1) the numeral is a 75 mm swash italic (`serif_italic`, the concept's tall 7 with "
        "its curved stem) drawn as a 0.6 mm OUTLINE that the laser vector-scores in one pass, exactly the concept's "
        "outlined numeral; billed ~1.7 sq in instead of 5.2 sq in for the old filled 60 mm numeral (-$3.55); (2) the "
        "concept's walnut top cap is back as a bought kerfed walnut strip ($1.00 ESTIMATE, from the base supplier, "
        "no laser work); (3) the panel shrinks from 95 x 150 to 90 x 140 mm; still one laser part per table. Old price $27 at 25 (54%); new $18.75 at 25, $18.50 from 50 "
        "(50%+); without the cap strip it would be about $16.75. Etsy acrylic table numbers with a wood base sell for about $10-18.\n\n"
        "PRICE: a guess (tier table below). The bought base ($3) and cap ($1) are now ~40% of the cost: a quote "
        "from the base supplier is the next lever.\n\n"
        f"QUANTITY TIERS (per table number):\n\n{table}\n\n"
        f"COMMON-LINE CUTTING: panels are gang-cut {per_sheet} per 305 x 508 mm sheet in a grid that shares edges, "
        f"so each panel costs {cut_in:.1f} in of cut instead of {2 * (PANEL_W + PANEL_H) / 25.4:.1f} in. "
        "`--csv` writes the nested gang sheets (`batch/<name>/gang_sheet_NN.svg/.dxf`). Ask Pololu to confirm "
        "they will cut shared lines on acrylic (a 0.2 mm kerf only shaves 0.1 mm off each panel edge).\n\n"
        "ENGRAVING: front (top) face only, so nothing is mirrored. Numerals use `geom.FONTS['serif_italic']` (Georgia "
        "italic, old-style figures, so 3/4/5/7/9 drop below the line like the concept's swash 7); word labels use "
        "serif_bold at 14 mm caps. Both are 0.6 mm outlines: run them as a vector score (one pass on the line), not a "
        "raster. Scored lines on clear acrylic read as fine frosted lines, as in the concept.\n\n"
        "Vendor split: ONE laser vendor, Pololu: clear cast acrylic 3 mm (stock) cut + scored. The walnut base and cap "
        "strip are bought wood blanks (no engraving) drop-shipped from one wholesale supplier to Pololu for packing. "
        "No Ponoko part, no colour acrylic, no paint or stain.\n\n"
        "CONCEPT DIFFERENCES: none of substance: outline swash numeral, walnut cap, walnut base as in the concept. The "
        "cap is a bought kerfed strip rather than a routed one.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Make the panel files from the couple's table list | Andrew (runs `--csv`) | One command per wedding; "
        "writes gang sheets + manifest. Idea to remove it: a web form that writes the CSV and runs the command. |\n"
        "| Cut + engrave panels (9 per sheet, common-line) | Fabricator (Pololu) | Clear cast acrylic 3 mm, paper "
        "left on the back, engrave the front. Comes off the laser finished. |\n"
        "| Slotted walnut bases + kerfed cap strips | Blank supplier (drop-ship to the fabricator) | Standard catalog item; keep 50-100 in "
        "stock at the fabricator. |\n"
        "| Pack: panel in a poly bag + base + cap, one carton per order | Fabricator | No assembly by us. |\n"
        "| Assembly (drop the panel in the base, push the cap on) | Customer | 10 seconds each. |\n"
        "| First article | Andrew (once) | Check the slot fit of 3 mm acrylic in the bought base (stock slots vary "
        "3.0-3.4 mm), the cap fit, and that the scored outline reads in photos. |\n"
    )
    if fit < 0.999:
        notes += f"\nNOTE: the label was shrunk to {fit:.0%} to fit the panel.\n"
    prod = Product(slug, "Wedding Table Number (acrylic + walnut)", PRICE_TIERS[2][1], "wedding", summary, parts,
                   camera="front_3q", stand="table", priority=1, hardware=hardware, assembly=asm,
                   sample_text=f"table number {label}",
                   personalization="NUMBER or short label per table; bulk = one CSV row per table.",
                   process_notes=notes)
    prod._margin = worst
    prod._tiers = rows
    return prod


@product
def table_numbers():
    return build()


# ------------------------------------------------------------------ CSV batch
def run_batch(csv_path, name=None):
    name = name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out = R.batch_dir(SLUG, name)
    rows = R.read_csv(csv_path)
    manifest, cells = [], []
    for i, r in enumerate(rows, 1):
        label = r.get("number") or r.get("label") or r.get("table") or ""
        qty = int(r.get("qty") or 1)
        if not label:
            manifest.append(dict(row=i, file="", label="", qty=0, status="SKIPPED: no number"))
            continue
        prod = build(label, check_margin=False)
        panel = prod.parts[0]
        base = f"{i:03d}_table-{R.tag(label)}__panel"
        issues = R.write_part_file(out, base, panel, f"Table number {label} - panel - clear acrylic 3 mm - qty {qty}")
        eng, fit = numeral(label)
        manifest.append(dict(row=i, file=base + ".svg", label=label, qty=qty,
                             status="OK" if not issues and fit > 0.6 else "CHECK: " + "; ".join(issues or ["shrunk"])))
        cells += [eng] * qty
    # gang sheets: 3 x 3 grid with shared edges
    cols, rows_n, _ = R.grid_fit(PANEL_W, PANEL_H)
    per = cols * rows_n
    sheets = []
    for s in range(0, len(cells), per):
        chunk = cells[s:s + per]
        placed = []
        for k, eng in enumerate(chunk):
            cx, cy = k % cols, k // cols
            x, y = R.SHEET_MARGIN + cx * PANEL_W, R.SHEET_MARGIN + cy * PANEL_H
            placed.append((x, y, PANEL_W, PANEL_H, None, affinity.translate(eng, x, y)))
        n = s // per + 1
        total, size = R.write_gang_sheet(os.path.join(out, f"gang_sheet_{n:02d}"), placed,
                                         f"Table numbers gang sheet {n} - clear acrylic 3 mm - common-line cut")
        sheets.append((n, len(chunk), total / 25.4))
    import csv
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["row", "file", "label", "qty", "status"])
        w.writeheader()
        w.writerows(manifest)
        n = sum(m["qty"] for m in manifest)
        f.write(f"\n# {n} panels on {len(sheets)} gang sheet(s): "
                + "; ".join(f"sheet {k}: {c} panels, {L:.0f} in of cut" for k, c, L in sheets)
                + f"\n# plus {n} bought slotted walnut bases and {n} kerfed walnut cap strips\n")
    return out, manifest


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Table numbers: one engraved panel per row + gang sheets from a CSV")
    ap.add_argument("--csv", required=True, help="columns: number [, qty]")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    out, man = run_batch(a.csv, a.name)
    for m in man:
        print(f"{m['status'][:5]:6} {m['file'] or '-':40} {m['label']} x{m['qty']}")
    print("->", out)
