"""Bulk wedding kit 126: bridal-party hangers - BOUGHT natural-wood dress hangers, engraved with a role and a
name ("MAID OF HONOR - CHLOE"). Engrave-only: nothing is laser cut.

Concept: 09_Ideabook/concepts/round12/126-bridal-party-hangers.png (round12/PROMPT.md concept 126).

FIX 2026-10-30 (AUDIT_4 #126): KEEP the bought-hanger product (it is the only sensible way to make it and it is
in line with the market), but source it from ONE hanger supplier that engraves in house; the 3D hanger now has a
real dress-hanger profile (raised neck, curved shoulders, strap notches, concave underside) instead of a flat
wedge. Previous version: _replaced/kit_bridal_hangers_pre_fix.py.

Part:
  hanger  bought natural-wood suit/dress hanger 17.5 in (445 mm), flat 12 mm face, chrome swivel hook. The outline
          in the files is a REFERENCE (green, do not cut) so the engraver can square the text on the blank.
          Engraved on its front face (the part's top face) in two lines: ROLE, then a drawn dash and NAME.

Batch (one bridal party = one list):
    python kit_bridal_hangers.py --csv party.csv [--name smith-wedding]
CSV columns: role, name (optional order_id). Writes one engrave file per hanger into
06_Production_Files/bridal-hangers/batch/<name>/ plus a manifest.
"""
import math
import os

from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r12_wedding as R
from model import Component, Part, Pose, Product
from products import product

SLUG = "bridal-hangers"
ROLE = "MAID OF HONOR"
NAME = "CHLOE"
FONT = "sans_bold"               # geom.FONTS key; the concept's plain bold sans

HALF = 222.0                     # half width of the hanger (445 mm)
T_HANGER = 12.0
ROLE_CAP, NAME_CAP = 7.0, 9.0
TEXT_MAX_W = 100.0

PRICE_TIERS = [(1, 55.0), (10, 16.0), (25, 15.0), (50, 14.0), (100, 13.0)]


def hanger_outline():
    """Front silhouette of a flat wooden dress hanger: a raised neck under the hook, shoulders that fall away in a
    convex curve, round tips, a strap notch near each tip on the top edge and a gently concave underside."""
    n = 60
    top, bot = [], []
    for i in range(n + 1):
        u = i / n                                            # 0 at the centre, 1 at the tip
        x = HALF * u
        # top: 58 mm at the neck, a short flat crown, then a convex shoulder curve down to 20 mm at the tip
        t = max(0.0, (u - 0.06) / 0.94)
        top.append((x, 60.0 - 38.0 * (t ** 1.5)))
        # bottom: arched up in the middle (26 mm) down to 0 at the tips: the bent-band look of a real hanger
        bot.append((x, 24.0 - 24.0 * u ** 1.3))
    pts = ([(-x, y) for x, y in reversed(top)] + top[1:]
           + list(reversed(bot)) + [(-x, y) for x, y in bot[1:]])
    poly = Polygon(pts).buffer(0)
    poly = poly.buffer(-5.0, join_style="round").buffer(5.0, join_style="round")      # round the tips
    # strap notches: small rounded V cuts in the top edge, 40 mm in from each tip
    notches = []
    for sx in (-1, 1):
        xn = sx * (HALF - 40.0)
        u = (HALF - 40.0) / HALF
        t = (u - 0.06) / 0.94
        yt = 60.0 - 38.0 * (t ** 1.5)
        notches.append(Polygon([(xn - 4.0, yt + 3.0), (xn, yt - 6.0), (xn + 4.0, yt + 3.0)]).buffer(0.8))
    return poly.difference(unary_union(notches))


def engraving(role, name):
    r = R.bold_text(role.upper(), FONT, ROLE_CAP, 0, 0, "center", tracking=0.4)
    r, f1 = R.fit_w(r, TEXT_MAX_W)
    nm = R.bold_text(name.upper(), FONT, NAME_CAP, 0, 0, "center", tracking=0.5)
    nm, f2 = R.fit_w(nm, TEXT_MAX_W - 16.0)
    nminx, _, nmaxx, _ = nm.bounds
    dash_w = 9.0
    total = dash_w + 3.0 + (nmaxx - nminx)
    # line 2: drawn dash (2 mm rule, not a font glyph) + name, centred together
    x0 = -total / 2
    from shapely import affinity
    nm = affinity.translate(nm, x0 + dash_w + 3.0 - nminx, 0)
    dash = R.rule(x0, x0 + dash_w, NAME_CAP / 2, 2.0)
    line2 = unary_union([nm, dash])
    # centre the block on the hanger face: line 1 baseline above line 2 with a >4 mm gap (separate billed boxes)
    line1 = affinity.translate(r, 0, NAME_CAP + 5.5)
    g = unary_union([line1, line2])
    return R.centre(g, 0.0, 41.0), min(f1, f2)


def build(role=ROLE, name=NAME, slug=SLUG, check_margin=True):
    shape = hanger_outline()
    eng, fit = engraving(role, name)
    if not eng.within(shape.buffer(-4.0)):
        raise RuntimeError("text runs off the hanger face; shorten it")
    parts = [Part("hanger", "hanger_blank", shape, engrave=eng, cut=False,
                  poses=[Pose((0.0, T_HANGER / 2, 0.0), (90, 0, 0))],
                  note="BOUGHT wood hanger. Engrave only, front face; outline is a reference for squaring the blank.")]
    # chrome hook (render): shank up from the top centre, then the hook loop; a black rail through it
    top_z = 60.0
    comps = [
        Component("hook_shank", "cyl", (2.4, 26.0), "brushed_alu", [Pose((0.0, 0.0, top_z - 4.0))]),
        Component("hook_loop", "torus", (17.0, 2.4), "brushed_alu", [Pose((0.0, 0.0, top_z + 22.0 + 17.0), (90, 0, 0))]),
        Component("garment_rail", "cyl", (8.0, 260.0), "black_metal",
                  [Pose((-130.0, 0.0, top_z + 22.0 + 17.0 + (17.0 - 2.4) - 8.0), (0, 90, 0))]),
    ]

    table, rows, worst = R.tier_table(
        Product(slug, "", 0, "", "", parts), PRICE_TIERS, units_in_model=1, hardware=0.0, pack_unit=0.25,
        pack_order=4.0, unit_word="hanger", min_margin=0.50 if check_margin else -9.0)
    summary = (f"Personalised bridal-party hanger: a bought natural-wood dress hanger {2 * HALF:.0f} mm (17.5 in) wide "
               f"with a chrome hook, engraved on the front \"{role.upper()} - {name.upper()}\" (role {ROLE_CAP:.0f} mm "
               f"caps, name {NAME_CAP:.0f} mm caps). Engrave-only: no laser cutting, no assembly.")
    hardware = ["1 x natural-wood (lotus/beech) suit or dress hanger, 17.5 in, flat 12 mm front face, chrome swivel "
                "hook, no bar or with bar (wholesale cases of 100; ESTIMATE $1.75 each)",
                "Optional: tissue + kraft hanger bag per hanger (in the packaging line)"]
    asm = ["Nothing to assemble: hang the dress and photograph it.",
           "Care: wipe with a dry cloth; keep out of the rain (unfinished wood)."]
    notes = (
        "PRICE: a guess per hanger (tier table below). Personalised bridal hangers sell for about $10-25 each; this "
        "is the most profitable kit of the round because the blank is cheap and only ~1.7 sq in is engraved. The "
        "single-hanger price carries the $20 trophy-shop minimum: sell in bridal-party sets.\n\n"
        f"QUANTITY TIERS (per hanger):\n\n{table}\n\n"
        "FIX 2026-10-30 (AUDIT_4 #126, make risk High: 'get the blank-hanger supplier and the jig engraver "
        "confirmed; re-render with a real hanger profile'). DECISION: KEEP the kit as an engraved bought hanger. A "
        "laser-cut flat-pack hanger would be a worse product (no swivel hook, a 3-6 mm ply hanger is flimsy for a "
        "gown) and personalised bridal hangers are a known $10-25 Etsy item. What changes is the supplier route and "
        "the render:\n\n"
        "SUPPLIER NOTE (for Andrew, before listing): buy from ONE wholesale hanger supplier that laser-engraves "
        "hangers in house (personalised wedding hangers are a standard wholesale service: natural lotus or beech "
        "wood, flat 12 mm face, chrome swivel hook, cases of 50-100). Send them this SVG per bridal party; they "
        "engrave, bag and ship to the customer. Ask for: (a) a sample engraved hanger, (b) the price per engraved "
        "hanger at 5 / 10 / 25 (the model assumes $1.75 blank + ~$3 engraving; above ~$6 all-in, raise the price), "
        "(c) the flat-face height of their blank so the two lines fit. Fallback if no such supplier: a local trophy "
        "shop with a hanger jig (made once from 3 mm hardboard), hangers drop-shipped to it. Pololu is not a route "
        "(flat sheet only, will not take finished objects).\n\n"
        "BOUGHT BLANK, ENGRAVE ONLY: the hanger is not cut. The SVG/DXF shows the hanger outline on the green "
        "REFERENCE layer and the text on ENGRAVE. Measure the real blank: the face height and shape vary by "
        "supplier, so check the text sits inside the flat area before the first run.\n\n"
        "RENDER: the hanger now has a real profile: a raised neck under the hook, convex shoulders falling to round "
        "tips, a strap notch near each tip and a concave underside (the old model was a flat wedge).\n\n"
        "Vendor split: neither Pololu nor Ponoko. One hanger supplier supplies and engraves (or, as a fallback, a "
        "trophy shop engraves supplier hangers). No laser-cut sheet parts, no colour acrylic, no paint or stain.\n\n"
        "ENGRAVING: front (top) face only. Two lines in `geom.FONTS['sans_bold']`, strokes fattened toward 2 mm; the "
        "dash is drawn as a 2 mm rule, not a font glyph. The two lines are spaced > 4 mm apart so they bill as two "
        "small boxes instead of one big one. Long roles (e.g. MOTHER OF THE BRIDE) shrink to fit 120 mm; the "
        "manifest flags anything under 75%.\n\n"
        "CONCEPT DIFFERENCES: our text is centred under the hook rather than on one shoulder (the face is tallest "
        "there, so two lines fit at full size). The garment rail and the hook in the 3D model are display / bought "
        "parts.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Party list -> engrave files | Andrew (runs `--csv`) | Idea to remove it: an order form that collects ROLE + "
        "NAME rows and runs the script. |\n"
        "| Hanger blanks + engraving + bag + ship | ONE hanger supplier with in-house engraving | Fallback: trophy "
        "shop with a one-time jig, blanks drop-shipped to it. |\n"
        "| First article | Andrew (once) | Confirm the blank's face shape and the text position on a real hanger. |\n"
    )
    if fit < 0.999:
        notes += f"\nNOTE: text shrunk to {fit:.0%} to fit.\n"
    prod = Product(slug, "Bridal Party Hanger (engraved)", PRICE_TIERS[2][1], "wedding", summary, parts,
                   components=comps, camera="front_3q", stand="table", priority=1, hardware=hardware, assembly=asm,
                   sample_text=f"{role.upper()} - {name.upper()}",
                   personalization="ROLE (e.g. MAID OF HONOR) and NAME per hanger; bulk = one CSV row per hanger.",
                   process_notes=notes)
    prod._margin = worst
    prod._tiers = rows
    prod._fit = fit
    return prod


@product
def bridal_hangers():
    return build()


# ------------------------------------------------------------------ CSV batch
def run_batch(csv_path, name=None):
    import csv
    name = name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out = R.batch_dir(SLUG, name)
    man = []
    for i, r in enumerate(R.read_csv(csv_path), 1):
        role, nm = r.get("role", ""), r.get("name", "")
        if not (role and nm):
            man.append(dict(row=i, file="", role=role, name=nm, text_scale="", status="SKIPPED: role and name required"))
            continue
        try:
            prod = build(role, nm, check_margin=False)
        except RuntimeError as e:
            man.append(dict(row=i, file="", role=role, name=nm, text_scale="", status=f"ERROR: {e}"))
            continue
        oid = R.tag(r.get("order_id", "")) if r.get("order_id") else f"{i:03d}"
        base = f"{oid}_{R.tag(role)}-{R.tag(nm)}__hanger"
        issues = R.write_part_file(out, base, prod.parts[0],
                                   f"Bridal hanger - {role.upper()} - {nm.upper()} - engrave only (bought blank)")
        man.append(dict(row=i, file=base + ".svg", role=role.upper(), name=nm.upper(), text_scale=f"{prod._fit:.2f}",
                        status="OK" if not issues and prod._fit >= 0.75 else "CHECK: " + "; ".join(issues or ["shrunk"])))
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["row", "file", "role", "name", "text_scale", "status"])
        w.writeheader()
        w.writerows(man)
        f.write(f"\n# {sum(1 for m in man if m['file'])} hanger blanks to engrave\n")
    return out, man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Bridal hangers: one engrave file per hanger from a CSV")
    ap.add_argument("--csv", required=True, help="columns: role, name [, order_id]")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    out, man = run_batch(a.csv, a.name)
    for m in man:
        print(f"{m['status'][:5]:6} {m['file'] or '-':50} {m['role']} / {m['name']}")
    print("->", out)
