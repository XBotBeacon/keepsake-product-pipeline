"""Bulk wedding kit 122: seating chart - ONE landscape clear acrylic sheet engraved "FIND YOUR SEAT" with the
guest names grouped by table, shown on a floor easel.

Concept: 09_Ideabook/concepts/round12/122-seating-chart.png (round12/PROMPT.md concept 122).
Rebuilt 2026-10-29 (audit 4, #122): the old chart was portrait, split into two lapped sections with screws
running through the guest list, with thin text. Now:
  sign    clear cast acrylic 3 mm, 610 x 457 mm (24 x 18 in, landscape), ONE piece, no holes, no seams.
          That is over our 305 x 508 mm nesting limit ON PURPOSE: Pololu's acrylic bed is 24 x 48 in, so this
          single clear-acrylic part is allowed to exceed it (see process_notes). Engraved on the front face only.
Names: from a CSV (`--csv guests.csv`, columns name [, table]); grouped under "TABLE n" headings when a table
column is present, otherwise alphabetical. The name size is chosen automatically: the largest that fits.
"""
import math
import os

from shapely.ops import unary_union

import geom as G
import r12_wedding as R
from model import Part, Pose, Product
from products import product

SLUG = "seating-chart"
TITLE = "FIND YOUR SEAT"
FONT_TITLE = "sans"              # geom.FONTS key (Bahnschrift: the concept's clean geometric sans)
FONT_HEAD = "sans_bold"
FONT_NAME = "sans"

W, H = 610.0, 457.0              # 24 x 18 in landscape, one piece
MARGIN = 32.0
COL_GAP = 24.0
TITLE_CAP = 28.0
CAPS = (7.0, 6.5, 6.0)   # name cap heights tried, largest first
LEAN = 12.0
LEDGE_Z = 420.0                  # easel ledge height (render; a 5 ft display easel)

SAMPLE = [  # fictional guests, 8 tables of 6 (the concept's eight names first)
    ("EMMA WILSON", 1), ("LIAM PARKER", 1), ("NOAH BENNETT", 1), ("AVA MORGAN", 1), ("OLIVIA REED", 1),
    ("ETHAN CLARKE", 1), ("MIA TURNER", 2), ("LUCAS HAYES", 2), ("SOPHIA DIAZ", 2), ("JACKSON LEE", 2),
    ("ISABELLA ROSS", 2), ("AIDEN BROOKS", 2), ("CHARLOTTE KIM", 3), ("MATEO CRUZ", 3), ("AMELIA PRICE", 3),
    ("ELIJAH WARD", 3), ("HARPER COLE", 3), ("JAMES FOSTER", 3), ("EVELYN GRAY", 4), ("BENJAMIN SHAW", 4),
    ("ABIGAIL STONE", 4), ("HENRY WELLS", 4), ("EMILY HUNT", 4), ("SEBASTIAN FOX", 4), ("ELLA MARSH", 5),
    ("JACK PIERCE", 5), ("GRACE BELL", 5), ("OWEN HART", 5), ("CHLOE WEBB", 5), ("DANIEL KNOX", 5),
    ("ZOE LANE", 6), ("LEO GRANT", 6), ("NORA BLAKE", 6), ("CALEB YORK", 6), ("LILY QUINN", 6),
    ("ISAAC NOLAN", 6), ("HANNAH VANCE", 7), ("RYAN DOYLE", 7), ("AUBREY CHASE", 7), ("JULIAN WEST", 7),
    ("STELLA FINCH", 7), ("GABRIEL SNOW", 7), ("VIOLET HAYES", 8), ("ADRIAN FORD", 8), ("PAISLEY DEAN", 8),
    ("MILES CARTER", 8), ("NAOMI PARKS", 8), ("ELI MORENO", 8),
]

# per sign at the sample size (48 guests); each guest over 48 adds PER_GUEST
PRICE_TIERS = [(1, 265.0), (10, 265.0), (25, 265.0)]
PER_GUEST = 2.75


def load_guests(csv_path):
    rows = R.read_csv(csv_path)
    return [(r["name"].upper(), r.get("table", "")) for r in rows if r.get("name")]


def blocks_of(guests):
    """[(heading or None, [names])] in table order (numeric tables sorted numerically)."""
    if guests and all(str(t).strip() for _, t in guests):
        order, groups = [], {}
        for nm, t in guests:
            t = str(t).strip().upper()
            if t not in groups:
                groups[t] = []
                order.append(t)
            groups[t].append(nm)
        key = lambda t: (0, int(t)) if t.isdigit() else (1, t)
        return [(f"TABLE {t}" if t.isdigit() else t, groups[t]) for t in sorted(order, key=key)]
    names = sorted(nm for nm, _ in guests)
    return [(None, names[i:i + 10]) for i in range(0, len(names), 10)]


def _flow(blocks, ncol, pitch, top, bottom):
    """Column flow, balanced by height; a block is never split. Returns [(col, baseline, text, is_head)] or None."""
    gap = 0.7 * pitch
    total = sum((len(n) + (1 if h else 0)) * pitch + gap for h, n in blocks)
    target = total / ncol
    col, z, items = 0, top, []
    for head, names in blocks:
        lines = ([(head, True)] if head else []) + [(n, False) for n in names]
        need = len(lines) * pitch
        if top - z >= target - 1.0 and col < ncol - 1:
            col, z = col + 1, top
        if z - need < bottom:
            col, z = col + 1, top
        if col >= ncol or z - need < bottom:
            return None
        for k, (txt, is_head) in enumerate(lines):
            items.append((col, z - (k + 1) * pitch + 0.3 * pitch, txt, is_head))
        z -= need + gap
    return items


def layout(guests):
    """Title + name columns in sign coordinates (x 0..W, z 0..H). Picks the biggest name size that fits
    (2-6 columns). Returns (engraving, smallest name fit, columns, name cap)."""
    blocks = blocks_of(guests)
    title_base = H - MARGIN - TITLE_CAP - 6.0
    top = title_base - 24.0
    bottom = MARGIN
    best = None
    for cap in CAPS:
        pitch = cap * 1.15 + 6.0             # >= 4.5 mm clear between lines after the stroke growth
        longest = max(G.text_width(n, FONT_NAME, cap) + 0.4 * len(n) for _, ns in blocks for n in ns)
        for ncol in (2, 3, 4, 5, 6):
            col_w = (W - 2 * MARGIN - (ncol - 1) * COL_GAP) / ncol
            if longest > col_w * 1.02:
                break                              # more columns only get narrower
            items = _flow(blocks, ncol, pitch, top, bottom)
            if items:
                best = (cap, ncol, col_w, items)
                break
        if best:
            break
    if not best:
        raise RuntimeError("too many guests for one 24 x 18 in sign; split into two signs")
    cap, ncol, col_w, items = best
    geo, fits_ = [], []
    for col, base, txt, is_head in items:
        cx = MARGIN + col * (col_w + COL_GAP) + col_w / 2
        if is_head:
            g = R.bold_text(txt, FONT_HEAD, max(6.0, cap * 0.8), cx, base, "center", tracking=1.4)
        else:
            g = R.bold_text(txt, FONT_NAME, cap, cx, base, "center", tracking=0.4)
        g, k = R.fit_w(g, col_w)
        fits_.append(k)
        geo.append(g)
    title = R.bold_text(TITLE, FONT_TITLE, TITLE_CAP, W / 2, title_base, "center", tracking=6.0, grow=0.5)
    return unary_union(geo + [title]), min(fits_ or [1.0]), ncol, cap


def build(guests=None, slug=SLUG, check_margin=True):
    guests = guests or SAMPLE
    eng, fit, ncol, cap = layout(guests)
    eng = eng.simplify(0.08, preserve_topology=True)
    sign = G.rrect(W, H, 3.0)
    if not eng.within(sign.buffer(-20.0)):
        raise RuntimeError("engraving runs off the sign")

    y0 = 60.0
    a = math.radians(LEAN)
    parts = [
        Part("sign", "acrylic_clear_3", sign, engrave=eng,
             poses=[Pose((-W / 2, y0 + LEDGE_Z * math.tan(a), LEDGE_Z), (90 - LEAN, 0, 0))],
             note="ONE-PIECE clear sign 610 x 457 mm (24 x 18 in): over our 305 x 508 nest limit on purpose "
                  "(Pololu acrylic bed 24 x 48 in). Engraved on the front (top) face; back paper left on."),
    ]
    comps = R.easel(0.0, y0, LEDGE_Z, W, leg_h=1150.0, lean=LEAN, spread_k=0.39)

    n = len(guests)
    table, rows, worst = R.tier_table(Product(slug, "", 0, "", "", parts), PRICE_TIERS, units_in_model=1,
                                      hardware=0.0, pack_unit=9.0, unit_word="sign",
                                      min_margin=0.50 if check_margin else -9.0)
    per_guest_cost = guest_cost(cap)
    summary = (f"Wedding seating chart: ONE clear acrylic sheet {W:.0f} x {H:.0f} mm ({W / 25.4:.0f} x "
               f"{H / 25.4:.0f} in, landscape), engraved \"{TITLE}\" and {n} guest names grouped by table "
               f"({ncol} columns, {cap:.0f} mm caps). Names come from a CSV. Stands on a standard floor easel "
               "(easel not included).")
    hardware = ["None in the kit. Shown in the render only: a floor display easel (venues and planners have one; "
                "Andrew could stock one as a ~$35 add-on)."]
    asm = ["Peel the protective paper off both faces of the acrylic sign; hold it by the edges.",
           "Stand the chart on a floor easel's ledge, engraved face toward the guests, and lean it against the "
           "easel legs. If the easel has a top clamp, close it gently on the top edge.",
           "Wipe fingerprints with a microfibre cloth; no glass cleaner with ammonia."]
    notes = (
        f"PRICE: a guess, ${PRICE_TIERS[0][1]:.0f} for the {n}-guest sample; add ${PER_GUEST:.2f} per guest above "
        f"{n} (each name engraves about ${per_guest_cost:.2f} at $1/sq in). Old lapped version: $291-309 at 50-53%. "
        "MARKET: Etsy clear acrylic seating charts sell for about $90-200, so $265 is ABOVE the market even after "
        "the rebuild. There is no material left to cut (one plain sheet, $17 acrylic + $13 cut); engraving is "
        "~$90 of the ~$130 cost at costing.py's $1/sq in. Levers, in order: (1) get a real Pololu engraving quote "
        "(their rate is published as 'from' $1/sq in; at $0.50/sq in the chart reaches 50% at about $179); "
        "(2) for lists over ~50 guests, a Pololu UV white print instead of engraving costs about the same at 48 "
        "guests ($50 setup + ~$34 for a 2.3 sq ft print area) but stays flat up to ~170 guests and allows bigger "
        "names; (3) 6 mm names (the minimum) save ~$10.\n\n"
        f"QUANTITY TIERS (per sign, {n} guests, easel not included):\n\n{table}\n\n"
        "OVERSIZE PART (deliberate): the sign is 610 x 457 mm, which exceeds our generator's 305 x 508 mm nesting "
        "limit. That limit is ours, not Pololu's: their acrylic bed is 24 x 48 in (47.5 in max layout) and clear "
        "3 mm cast acrylic is stocked. This exception applies ONLY to this one clear acrylic part; the kit has no "
        "other parts. It removes the old lap seam, the clear band and the screws through the names.\n\n"
        "VENDOR SPLIT: Pololu only (clear 3 mm acrylic, cut + engraved). No Ponoko part: the concept's wooden top "
        "bar was dropped because a 610 mm bar is over the nest limit in birch and over Ponoko's 508 mm walnut "
        "limit, and it added ~$15 of cut and screws. No bought hardware.\n\n"
        "CSV: `python kit_seating_chart.py --csv guests.csv --name smith-wedding` reads columns name [, table], "
        "picks the biggest name size that fits (11 down to 6 mm caps, 2-6 columns, table blocks never split) and "
        "writes the engraved sign file + a proof PNG + manifest into `batch/<name>/`.\n\n"
        f"ENGRAVING: title in `geom.FONTS['sans']` {TITLE_CAP:.0f} mm caps, wide-tracked like the concept; table "
        "headings `sans_bold`; names `sans` with strokes fattened toward 2 mm. Clear acrylic engraves frosted white "
        "(the concept's white type). Front face only. Cut = one plain rectangle, 84 in (no cut detail).\n\n"
        "CONCEPT DIFFERENCES: names grouped under TABLE headings (the concept shows two loose columns of 8 names, "
        "which no real wedding has); no wooden top bar (see vendor split; a venue easel's top clamp gives the same "
        "line); the easel in the render is a prop, not in the kit.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Guest list -> sign file + proof | Andrew (runs `--csv`) | Couple approves the proof PNG. Idea to "
        "remove it: the couple uploads the CSV on an order form that runs the script and shows the proof. |\n"
        "| Cut + engrave the sign | Fabricator (Pololu) | Clear cast 3 mm on the 24 x 48 bed (paper left on "
        "the back during engraving). |\n"
        "| Pack | Fabricator | Flat 26 x 20 in box, card both sides, paper left on. |\n"
        "| Set-up | Customer / venue | No tools, on the venue's easel. |\n"
        "| First article | Andrew (once) | Check the names read from 2 m. |\n"
    )
    if fit < 0.999:
        notes += f"\nNOTE: the longest name was shrunk to {fit:.0%} to fit its column.\n"
    prod = Product(slug, "Wedding Seating Chart (clear acrylic)", PRICE_TIERS[0][1], "wedding", summary, parts,
                   components=comps, camera="front_3q", stand="table", priority=1, hardware=hardware, assembly=asm,
                   sample_text=f"{TITLE} + {n} sample guests", personalization="Guest list CSV: name [, table].",
                   process_notes=notes)
    prod._margin = worst
    prod._tiers = rows
    prod._fit = fit
    prod._ncol = ncol
    prod._cap = cap
    return prod


def guest_cost(cap):
    """Average engraving cost per name at the chosen cap, $1/sq in on each name's box."""
    import costing
    names = [R.bold_text(nm, FONT_NAME, cap, 0, -i * (cap * 1.15 + 6.0), "center", tracking=0.4) for i, (nm, _) in
             enumerate(SAMPLE[:12])]
    return costing.engrave_sqin(unary_union(names)) / 12


@product
def seating_chart():
    return build()


# ------------------------------------------------------------------ CSV batch
def run_batch(csv_path, name=None):
    import csv
    from export import proof_sheet
    name = name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out = R.batch_dir(SLUG, name)
    guests = load_guests(csv_path)
    prod = build(guests, check_margin=False)
    man = []
    for p in prod.parts:
        base = f"{R.tag(name)}__{p.name}"
        issues = R.write_part_file(out, base, p, f"Seating chart {name} - {p.name}")
        man.append(dict(file=base + ".svg", part=p.name, status="OK" if not issues else "CHECK: " + "; ".join(issues)))
    proof_sheet(prod, os.path.join(out, f"{R.tag(name)}__proof.png"))
    extra = max(0, len(guests) - len(SAMPLE))
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["file", "part", "status"])
        w.writeheader()
        w.writerows(man)
        f.write(f"\n# {len(guests)} guests, {prod._ncol} columns, {prod._cap:.1f} mm caps, smallest name scale "
                f"{prod._fit:.2f}" + (" (CHECK: long names shrunk)" if prod._fit < 0.8 else "")
                + f"\n# price: sample price + ${PER_GUEST:.2f} x {extra} extra guests = +${PER_GUEST * extra:.2f}\n")
    return out, man, prod


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Seating chart: sign file from a guest CSV (name [, table])")
    ap.add_argument("--csv", required=True)
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    out, man, prod = run_batch(a.csv, a.name)
    for m in man:
        print(m["status"][:5], m["file"])
    print(f"{prod._ncol} columns, {prod._cap:.1f} mm caps, name scale {prod._fit:.2f} ->", out)
