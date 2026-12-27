"""Bulk wedding kit 124: place cards - small birch cards with an engraved guest name, each standing on a
cross-lap birch foot.

FIX 2026-10-30 (AUDIT_4 #124): walnut -> Baltic birch 3 mm, smaller card/foot/name, repriced $8.25 -> $5.50.
Previous version: _replaced/kit_place_cards_pre_fix.py.

Concept: 09_Ideabook/concepts/round12/124-place-cards.png (round12/PROMPT.md concept 124: EMMA, LIAM, NOAH, AVA).

Parts per guest (both Baltic birch ply 3 mm, so one material and one Pololu minimum):
  card   80 x 42 mm, guest name fill-engraved on the front (top) face, a 5 mm notch up from the
         bottom centre.
  foot   36 x 10 mm strip with a 5 mm notch down from the top centre; it cross-laps the card notch so the
         card stands on its own (no glue).

Batch (the real product - one card per guest, names from the couple's list):
    python kit_place_cards.py --csv guests.csv [--name smith-wedding]
CSV column: name (first name or "FIRST LAST"); optional table (ignored here, used by the seating chart).
Cards and feet are NESTED TIGHTLY with common-line cutting: cards in a 3 x 9 grid (27 per 305 x 508 sheet)
that shares every edge, feet packed into the strips left over on the same sheet. Writes
06_Production_Files/place-cards/batch/<name>/sheet_NN.svg/.dxf + manifest.
"""
import os

from shapely import affinity
from shapely.ops import unary_union

import geom as G
import r12_wedding as R
from builders import T
from model import SLOT_CLEARANCE, Part, Pose, Product
from products import product

SLUG = "place-cards"
NAMES = ["EMMA", "LIAM", "NOAH", "AVA"]
FONT = "sans_bold"               # geom.FONTS key; the concept's bold geometric sans

CARD_W, CARD_H = 80.0, 42.0           # FIX: 3.15 x 1.65 in (was 89 x 51)
FOOT_L, FOOT_H = 36.0, 10.0
NOTCH = 5.0                      # card notch height = foot notch depth = FOOT_H / 2
NAME_CAP, NAME_MAX_W = 8.0, 66.0
t3 = T("birch_3")
SW = t3 + SLOT_CLEARANCE

# per card; sold in sets of 10+
LONG_SQIN, LONG_ADD = 0.95, 1.25   # 7+ letter first names
FULL_SQIN, FULL_ADD = 1.50, 2.25   # full names on two lines
# # surcharge for names whose engraving bills over LONG_SQIN (full / long names)
PRICE_TIERS = [(10, 6.50), (25, 5.50), (50, 5.25), (100, 5.25), (200, 5.25)]   # FIX: was $8.75-7.75


def card_shape():
    return G.rect(CARD_W, CARD_H).difference(G.rect(SW, NOTCH, CARD_W / 2 - SW / 2, -0.01))


def foot_shape():
    return G.rect(FOOT_L, FOOT_H).difference(G.rect(SW, NOTCH + 0.01, FOOT_L / 2 - SW / 2, FOOT_H - NOTCH))


def name_engraving(name):
    """Name centred in the card area above the foot. A full name that would shrink below 85% goes on two lines:
    first name at NAME_CAP, the rest at 7 mm caps (lines > 4 mm apart, so they bill as two boxes)."""
    g = R.bold_text(name.upper(), FONT, NAME_CAP, 0, 0, "center", tracking=0.6)
    g2, fit = R.fit_w(g, NAME_MAX_W)
    words = name.upper().split()
    if fit < 0.85 and len(words) > 1:
        a = R.bold_text(words[0], FONT, NAME_CAP, 0, 0, "center", tracking=0.6)
        b = R.bold_text(" ".join(words[1:]), FONT, 6.0, 0, -(6.0 + 6.0), "center", tracking=0.5)
        a, f1 = R.fit_w(a, NAME_MAX_W)
        b, f2 = R.fit_w(b, NAME_MAX_W)
        g2, fit = unary_union([a, b]), min(f1, f2)
    return R.centre(g2, CARD_W / 2, FOOT_H + (CARD_H - FOOT_H) / 2 + 1.0), fit


def card_cut_in():
    """Cut per card when nested common-line (shared grid edges) + its notch."""
    grid, _ = R.common_line_per_part_in(CARD_W, CARD_H)
    return grid + (2 * NOTCH + SW) / 25.4


def foot_cut_in():
    return (FOOT_L + FOOT_H + 2 * NOTCH + SW) / 25.4 + 0.2      # shared strip edges + notch (+ strip ends)


def build(names=NAMES, slug=SLUG, check_margin=True):
    parts, fits = [], []
    pitch = CARD_W + 22.0
    x0 = -pitch * (len(names) - 1) / 2
    for i, nm in enumerate(names):
        eng, fit = name_engraving(nm)
        fits.append(fit)
        if not eng.within(card_shape().buffer(-3.0)):
            raise RuntimeError(f"name {nm} runs off the card")
        x = x0 + i * pitch
        parts.append(Part(f"card_{R.tag(nm)}", "birch_3", card_shape(), engrave=eng,
                          poses=[Pose((x - CARD_W / 2, t3 / 2, 0.0), (90, 0, 0))],
                          note="Birch place card, guest name engraved on the front (top) face."))
    # feet: run front-back under each card's centre, notch up, crossing the card notch
    parts.append(Part("foot", "birch_3", foot_shape(),
                      poses=[Pose((x0 + i * pitch - t3 / 2, -FOOT_L / 2, 0.0), (90, 0, 90)) for i in range(len(names))],
                      note="Cross-lap foot, one per card (plain, never personalised: cut in bulk ahead of orders)."))
    R.check_parts(parts)

    n = len(names)
    over = {p.name: card_cut_in() for p in parts if p.name.startswith("card_")}
    over["foot"] = foot_cut_in()
    table, rows, worst = R.tier_table(
        Product(slug, "", 0, "", "", parts), PRICE_TIERS, units_in_model=n, hardware=0.0, pack_unit=0.05,
        pack_order=4.0, cut_in_override=over, unit_word="place card", min_margin=0.50 if check_margin else -9.0)
    # names up to OLIVIA-class (<= LONG_SQIN of engraving, most first names of up to 6 letters) at the base price;
    # longer first names pay LONG_ADD, full names on two lines (> FULL_SQIN) pay FULL_ADD; each must hold 50%
    def check(nm, add):
        lp = [Part("card_x", "birch_3", card_shape(), engrave=name_engraving(nm)[0]),
              Part("foot", "birch_3", foot_shape())]
        return R.tier_table(Product(slug, "", 0, "", "", lp), [(q, p + add) for q, p in PRICE_TIERS], units_in_model=1,
                            pack_unit=0.05, pack_order=4.0, cut_in_override={"card_x": card_cut_in(), "foot": foot_cut_in()},
                            min_margin=0.50 if check_margin else -9.0)[1]

    def mg(rows_):
        return ", ".join(f"{r['qty']}: {r['margin'] * 100:.0f}%" for r in rows_)
    wide_rows = check("OLIVIA", 0.0)
    jack_rows = check("JACKSON", LONG_ADD)
    long_rows = check("ALEXANDRA SMITH", FULL_ADD)
    long_line = (f"NAME LENGTH: the table uses the concept's short names. A 6-letter name (OLIVIA, about 0.9 "
                 f"sq in billed) at the base prices makes {mg(wide_rows)}. Names billing over {LONG_SQIN:.2f} sq in (7+ "
                 f"letters, e.g. JACKSON) add ${LONG_ADD:.2f} per card: {mg(jack_rows)}. Full names set on two lines "
                 f"(first name {NAME_CAP:.0f} mm, surname 6 mm), billing over {FULL_SQIN:.2f} sq in, add ${FULL_ADD:.2f}; "
                 f"worst case ALEXANDRA / SMITH: {mg(long_rows)}. The batch manifest flags both.")
    per_sheet = R.grid_fit(CARD_W, CARD_H)
    summary = (f"Wedding place cards: Baltic birch ply card {CARD_W:.0f} x {CARD_H:.0f} mm ({CARD_W / 25.4:.2f} x "
               f"{CARD_H / 25.4:.2f} in) with the guest's name engraved, standing on a {FOOT_L:.0f} mm cross-lap birch "
               f"foot. Sold per card in sets of 10+, names from a CSV list; nested {per_sheet[0] * per_sheet[1]} cards + "
               "feet per 305 x 508 mm sheet with common-line cutting.")
    hardware = ["None. One kraft box (or the couple's favour box) per order; cards stacked with their feet."]
    asm = ["Slide each card's bottom notch down over the notch in a foot, so the foot runs front to back under the "
           "card. Push until the bottoms are level; the card now stands on its own.",
           "Set each card at its guest's place. They come apart for flat storage."]
    notes = (
        "FIX 2026-10-30 (AUDIT_4 #124, action 'cut in birch and reprice; at $8 they will not sell for 100+ guests'). "
        "Redesigned for low cost: walnut ply 3.2 (special order, $8/sq ft) -> Baltic birch 3 mm (Pololu stock, "
        "$3/sq ft); the card shrinks from 89 x 51 to 80 x 42 mm and the foot from 44 x 12 to 36 x 10 mm (less cut, "
        "same common-line nest); names drop from 9 to 8 mm caps on a 66 mm line (a smaller engraved box). Still two "
        "parts per guest (card + foot): a one-part card cannot stand. Text stays raster-filled: at 8 mm a vector-scored "
        "outline name would be harder to read and, billed by its box, no cheaper. Old price $8.25 per card at 25 "
        "(59% margin); new $5.50 at 25, $5.25 from 50 (50%+), near the $2-5 Etsy range.\n\n"
        "PRICE: a guess per card (tier table below). Below 10 cards the $25 Pololu minimum dominates, so the minimum "
        "order is 10.\n\n"
        f"QUANTITY TIERS (per place card, first names like the concept):\n\n{table}\n\n{long_line}\n\n"
        "TIGHT NESTING + COMMON-LINE CUTTING: `--csv` lays the cards out in a "
        f"{per_sheet[0]} x {per_sheet[1]} grid with no gaps, so neighbouring cards share one cut line, and packs the "
        "feet into the strips left over on the same sheet. Each card costs about "
        f"{card_cut_in():.1f} in of cut instead of {(2 * (CARD_W + CARD_H) + 2 * NOTCH) / 25.4:.1f} in. Each sheet "
        "file is a single job: shared lines are drawn once (no duplicate cuts). Ask Pololu to confirm common-line "
        "cutting on 3 mm birch ply; kerf takes about 0.1 mm off each edge, which the 0.15 mm notch clearance "
        "absorbs.\n\n"
        f"ENGRAVING: names in `geom.FONTS['sans_bold']`, {NAME_CAP:.0f} mm caps, strokes fattened to about 2 mm; long "
        f"names shrink to fit {NAME_MAX_W:.0f} mm (the manifest flags anything under 75%). Front (top) face only.\n\n"
        "CONCEPT DIFFERENCES: the concept shows each card behind a short bar foot; ours is a cross-lap foot running "
        "front to back (the bar version needs a 6 mm second material or glue). The concept card is walnut; birch is "
        "the low-cost version (walnut would mean a Ponoko order at ~2.5x the sheet price).\n\n"
        "Vendor split: ONE vendor, Pololu: Baltic birch 3 mm cut + engraved in one order (stock material, one Pololu "
        "minimum). No Ponoko part, no colour acrylic, no paint or stain.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Guest list -> nested sheet files | Andrew (runs `--csv`) | Idea to remove it: a form where the couple "
        "pastes names, sees the proof PNG and approves; the script then mails the sheets to the fabricator. |\n"
        "| Cut + engrave the sheets | Fabricator (Pololu) | Birch ply 3 mm, engrave front face, mask with transfer "
        "tape so the names come off clean (no sanding). |\n"
        "| Pack: cards + feet in one box, in list order | Fabricator | Cards come off the sheet in list order "
        "(row by row), so they stay alphabetical for the couple. |\n"
        "| Assembly (slip each card onto its foot) | Customer / venue | Seconds each. |\n"
        f"| First article | Andrew (once) | Check the notch fit and that {NAME_CAP:.0f} mm names read in photos. |\n"
    )
    if min(fits) < 0.999:
        notes += f"\nNOTE: a name was shrunk to {min(fits):.0%} to fit.\n"
    prod = Product(slug, "Wedding Place Cards (birch)", PRICE_TIERS[1][1], "wedding", summary, parts,
                   camera="front_3q", stand="table", priority=1, hardware=hardware, assembly=asm,
                   sample_text=" / ".join(names), personalization="Guest NAME per card; bulk = one CSV row per guest.",
                   process_notes=notes)
    prod._margin = worst
    prod._tiers = rows
    return prod


@product
def place_cards():
    return build()


# ------------------------------------------------------------------ CSV batch: tight nest, common-line
def nest_sheets(names):
    """Cards in a gap-free grid; feet in the leftover bottom and right strips. Returns a list of sheets,
    each a list of cells (x, y, w, h, inner_cut, engrave) and the card names on it."""
    m = R.SHEET_MARGIN
    aw, ah = R.SHEET_W - 2 * m, R.SHEET_L - 2 * m
    cols, rows, _ = R.grid_fit(CARD_W, CARD_H)
    per = cols * rows
    sheets = []
    for s in range(0, len(names), per):
        chunk = names[s:s + per]
        cells, manifest = [], []
        for k, nm in enumerate(chunk):
            cx, cy = k % cols, rows - 1 - k // cols                 # first name at the top-left
            x, y = m + cx * CARD_W, m + cy * CARD_H
            eng, fit = name_engraving(nm)
            notch = G.rect(SW, NOTCH, x + CARD_W / 2 - SW / 2, y)
            cells.append((x, y, CARD_W, CARD_H, notch, affinity.translate(eng, x, y)))
            manifest.append((nm, fit))
        # feet: right strip (vertical feet) then top strip (horizontal feet)
        need = len(chunk)
        right_x0, right_w = m + cols * CARD_W, aw - cols * CARD_W
        top_y0, top_h = m + rows * CARD_H, ah - rows * CARD_H
        feet = []
        for fx in range(int(right_w // FOOT_H)):
            for fy in range(int((rows * CARD_H) // FOOT_L)):
                feet.append((right_x0 + fx * FOOT_H, m + fy * FOOT_L, FOOT_H, FOOT_L, "v"))
        for fy in range(int(top_h // FOOT_H)):
            for fx in range(int(aw // FOOT_L)):
                feet.append((m + fx * FOOT_L, top_y0 + fy * FOOT_H, FOOT_L, FOOT_H, "h"))
        if len(feet) < need:
            raise RuntimeError("not enough room for the feet on the sheet")
        for (x, y, w, h, o) in feet[:need]:
            if o == "h":
                notch = G.rect(SW, NOTCH, x + w / 2 - SW / 2, y + h - NOTCH)
            else:
                notch = G.rect(NOTCH, SW, x + w - NOTCH, y + h / 2 - SW / 2)
            cells.append((x, y, w, h, notch, None))
        sheets.append((cells, manifest))
    return sheets


def run_batch(csv_path, name=None):
    import csv
    name = name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out = R.batch_dir(SLUG, name)
    rows = R.read_csv(csv_path)
    names = [r.get("name", "") for r in rows if r.get("name", "")]
    man = []
    for k, (cells, mf) in enumerate(nest_sheets(names), 1):
        total, size = R.write_gang_sheet(os.path.join(out, f"sheet_{k:02d}"), cells,
                                         f"Place cards sheet {k} - birch ply 3 mm - {len(mf)} cards + feet, "
                                         "common-line cut, engrave front face")
        for nm, fit in mf:
            g = name_engraving(nm)[0]
            import costing
            sq = costing.engrave_sqin(g)
            add = FULL_ADD if sq > FULL_SQIN else LONG_ADD if sq > LONG_SQIN else 0.0
            man.append(dict(sheet=k, name=nm.upper(), text_scale=f"{fit:.2f}",
                            status=("OK" if fit >= 0.75 else "CHECK: long name shrunk, review")
                            + (f" | long name: +${add:.2f}" if add else "")))
        man.append(dict(sheet=k, name=f"# sheet {k}: {len(mf)} cards, {total / 25.4:.0f} in of cut "
                                       f"({total / 25.4 / len(mf):.1f} in per card incl. foot)", text_scale="", status=""))
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["sheet", "name", "text_scale", "status"])
        w.writeheader()
        w.writerows(man)
    return out, man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Place cards: nested common-line sheets from a guest CSV")
    ap.add_argument("--csv", required=True, help="column: name")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    out, man = run_batch(a.csv, a.name)
    for m in man:
        print(m["sheet"], m["name"], m["status"])
    print("->", out)
