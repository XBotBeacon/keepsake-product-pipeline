"""Round 12 (concepts 129-136: corporate and bulk B2B) - shared helpers.

Not a kit module (no @product); imported by kit_desk_nameplate.py ... kit_bulk_keychains.py.

* cost_per_unit / tier_table: the COSTING.md method and rates (costing.py RATES, engrave_sqin, vendor
  minimums, kit box, card fee) evaluated at any order quantity, so each README carries a B2B
  quantity-tier price table with the margin at every tier.
* run_csv_batch: the `--csv` batch generator pattern from kit_closing_key_holder.py, generalised.
* write_nest: writes a tightly nested sheet (one DXF + SVG) of many small parts.
* qr_geometry: a QR code as engraving geometry if a QR library (segno or qrcode) is installed,
  otherwise a clearly marked placeholder area.
"""
import csv
import os

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import costing
import geom as G
import model
from model import Part

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PROD_DIR = os.path.join(ROOT, "06_Production_Files")

model.MATERIALS.setdefault("walnut_plaque_12x9_blank", dict(
    t=19.0, label="Solid walnut plaque 12 x 9 x 3/4 in, eased edges (bought blank; front face engraved only)",
    render="walnut", laser=False))
model.MATERIALS.setdefault("walnut_plaque_6x8_blank", dict(
    t=12.7, label="Walnut-finish award plaque blank 6 x 8 x 1/2 in, bevelled edge, with keyhole hanger (bought)",
    render="walnut", laser=False))

model.MATERIALS.setdefault("rowmark_gold_black", dict(
    t=1.6, label='Two-tone engraving plastic, brushed gold / black core 1/16" (Rowmark LaserMax type)',
    render="brushed_gold", laser=True))
# kit materials without a costing.py rate -> the rate COSTING.md maps them to
RATE_ALIAS = {"rowmark_gold_black": "rowmark_navy_gold"}

FONT_HEAD = "sans_bold"      # bold sans for signage (geom.FONTS key)
FONT_BODY = "sans"


# ------------------------------------------------------------------ costing (COSTING.md method)
def _part_rows(prod):
    """Per part: route, variable $ per kit (qty included), material key."""
    rows = []
    blanks = getattr(prod, "_blank_cost", {})
    for p in prod.parts:
        eng = costing.engrave_sqin(p.engrave) * costing.ENGRAVE_PER_SQIN
        if p.cut:
            route, sqft, cut_rate = costing.RATES[RATE_ALIAS.get(p.material, p.material)][:3]
            minx, miny, maxx, maxy = p.shape.bounds
            mat = (maxx - minx) / 25.4 * (maxy - miny) / 25.4 / 144 * costing.WASTE * sqft
            cut_in = (p.shape.boundary.length + sum(l.length for l in p.open_cuts)) / 25.4
            v = mat + cut_in * cut_rate + eng
        else:
            route = "Local trophy shop" if eng > 0 else "Blank supplier (no processing)"
            v = blanks[p.material] + eng
        rows.append((route, p.qty * v, p.material, p))
    return rows


def cost_per_unit(prod, n, price, box=4.0):
    """Unit cost for an order of n kits: laser + blanks with vendor minimums spread over n,
    hardware (prod._hw_cost), kit box / packaging, card fee on the unit price."""
    k = getattr(prod, "_units", 1)            # units (plaques, keychains) in one product's file set
    by_route, mats = {}, {}
    for route, v, mat, _ in _part_rows(prod):
        by_route[route] = by_route.get(route, 0.0) + v / k
        mats.setdefault(route, set()).add(mat)
    tot = 0.0
    for route, v in by_route.items():
        mn = costing.ROUTE_MIN.get(route, 0.0) + costing.ROUTE_MIN_EXTRA_MAT.get(route, 0.0) * (len(mats[route]) - 1)
        tot += max(v * n, mn)
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    bx = box(n) if callable(box) else box
    return tot / n + getattr(prod, "_hw_cost", 0.0) / k + bx + fee


def breakdown(prod):
    """Per-route variable $ per kit (no minimums), for the notes."""
    out, k = {}, getattr(prod, "_units", 1)
    for route, v, _, _ in _part_rows(prod):
        out[route] = out.get(route, 0.0) + v / k
    return out


def tier_table(prod, tiers, box=4.0, unit="unit"):
    """tiers: [(qty, unit price)]. Returns (markdown table, list of (qty, price, cost, margin))."""
    res = []
    for q, price in tiers:
        c = cost_per_unit(prod, q, price, box)
        res.append((q, price, c, (price - c) / price))
    L = [f"| Order qty ({unit}s) | Price per {unit} | Est. cost per {unit} | Margin |", "|---|---|---|---|"]
    for q, price, c, m in res:
        L.append(f"| {q} | ${price:,.2f} | ${c:,.2f} | **{m * 100:.1f}%** |")
    return "\n".join(L), res


def cost_notes(prod, tiers, box=4.0, unit="unit", hw_note="", box_note=None):
    table, res = tier_table(prod, tiers, box, unit)
    br = breakdown(prod)
    parts = ", ".join(f"{r} ${v:,.2f}" for r, v in br.items())
    worst = min(m for *_, m in res)
    box_note = box_note or f"kit box + printed card ${box:.2f}"
    txt = (f"## B2B quantity-tier pricing (ESTIMATE)\n\n"
           f"Cost per {unit} uses the COSTING.md method and rates: laser parts by bounding box x 1.15 + cut length "
           f"($0.15/in 3 mm, $0.25/in 6 mm) + engraving ($1/sq in of each text block's box), bought blanks at the "
           f"estimates below, vendor minimums ($25 + $15 per extra Pololu material; $20 trophy shop) spread over the "
           f"order, hardware {hw_note}${getattr(prod, '_hw_cost', 0.0) / getattr(prod, '_units', 1):.2f}, {box_note}, card fee 2.9% + $0.30.\n\n"
           f"Variable cost per {unit} before minimums: {parts}.\n\n{table}\n\n"
           f"Lowest tier margin: **{worst * 100:.1f}%** (target 50%). Prices are guesses for B2B buyers; "
           f"shipping is charged separately.\n")
    return txt, res


# ------------------------------------------------------------------ CSV batch (closing-key-holder pattern)
def tag(s):
    return "-".join("".join(c if c.isalnum() else " " for c in str(s).lower()).split())


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def write_part_files(part, out_dir, base, title):
    from export import _place, write_dxf, write_svg
    shape, eng, photo, opens, size = _place(part)
    write_dxf(os.path.join(out_dir, base + ".dxf"), shape, eng, photo, opens, cut=part.cut)
    write_svg(os.path.join(out_dir, base + ".svg"), shape, eng, photo, opens, size, cut=part.cut, title=title)


def run_csv_batch(slug, csv_path, name, required, make, fields, shared_note=""):
    """make(row) -> (Part, label, fit) where fit is the text scale (1.0 = no shrink).
    Writes one file per row into 06_Production_Files/<slug>/batch/<name>/ + batch_manifest.csv."""
    name = name or tag(os.path.splitext(os.path.basename(csv_path))[0])
    out = os.path.join(PROD_DIR, slug, "batch", name)
    os.makedirs(out, exist_ok=True)
    manifest = []
    for i, r in enumerate(read_csv(csv_path), 1):
        rec = {"row": i, "file": "", **{k: r.get(k, "") for k in fields}, "text_scale": "", "status": ""}
        if not all(r.get(k) for k in required):
            rec["status"] = "SKIPPED: " + ", ".join(required) + " required"
            manifest.append(rec)
            continue
        try:
            part, label, fit = make(r)
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
            manifest.append(rec)
            continue
        oid = tag(r.get("order_id", "")) or f"{i:03d}"
        base = f"{oid}_{tag(label)[:40]}__{part.name}"
        write_part_files(part, out, base, f"{slug} - {part.name} - {label} - {model.MATERIALS[part.material]['label']}")
        rec.update(file=base + ".svg", text_scale=f"{fit:.2f}",
                   status="OK" if fit >= 0.85 else "CHECK: long text shrunk, review the proof")
        manifest.append(rec)
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["row", "file", *fields, "text_scale", "status"])
        w.writeheader()
        w.writerows(manifest)
        n = sum(1 for m in manifest if m["file"])
        if shared_note:
            f.write(f"\n# {n} personalised files. {shared_note.format(n=n)}\n")
    return out, manifest


def print_manifest(out, man, key):
    for m in man:
        print(f"{m['status'][:5]:6} {m['file'] or '-':64} {m.get(key, '')}")
    print("->", out)


def fit_text(s, font, cap, cx, y, max_w, tracking=0.0):
    """Text centred at cx, shrunk to max_w if needed. Returns (geometry, scale)."""
    w = G.text_width(s, font, cap) + tracking * max(len(s) - 1, 0)
    g = G.text(s, font, cap, cx, y, "center", tracking, max_w=max_w)
    return g, (min(1.0, max_w / w) if w else 1.0)


# ------------------------------------------------------------------ nesting
def write_nest(items, out_dir, base, title, sheet=(304.8, 508.0), gap=1.5, margin=5.0):
    """items: list of Part (single pose each). Packs identical-size rectangles row by row with a
    `gap` mm web (kerf + 1 mm) inside `sheet` (w, h). Returns (n placed, sheets used)."""
    from export import _place, write_dxf, write_svg
    os.makedirs(out_dir, exist_ok=True)
    placed, sheets, k = [], [], 0
    while k < len(items):
        shapes, engs = [], []
        x, y, row_h = margin, margin, 0.0
        while k < len(items):
            shp, eng, _, _, (w, h) = _place(items[k])
            if x + w > sheet[0] - margin:
                x, y = margin, y + row_h + gap
                row_h = 0.0
            if y + h > sheet[1] - margin:
                break
            shapes.append(affinity.translate(shp, x, y))
            if eng is not None:
                engs.append(affinity.translate(eng, x, y))
            x += w + gap
            row_h = max(row_h, h)
            k += 1
        sheets.append((unary_union(shapes), unary_union(engs) if engs else None, len(shapes)))
    for si, (shp, eng, n) in enumerate(sheets, 1):
        b = f"{base}__sheet{si:02d}_{n}up"
        size = (sheet[0], sheet[1])
        frame = G.rect(*sheet)          # sheet outline = reference only (not cut)
        write_dxf(os.path.join(out_dir, b + ".dxf"), shp, eng, None, [])
        write_svg(os.path.join(out_dir, b + ".svg"), shp, eng, None, [], size,
                  title=f"{title} - sheet {si} of {len(sheets)} - {n} pieces on {sheet[0]:.0f} x {sheet[1]:.0f} mm")
        placed.append(n)
        del frame
    return sum(placed), len(sheets)


# ------------------------------------------------------------------ QR code
def qr_matrix(url):
    """Module matrix (list of rows of bools) from an installed QR library, or None."""
    try:
        import segno  # type: ignore
        q = segno.make(url, error="m", micro=False)
        return [[bool(v) for v in row] for row in q.matrix], "segno"
    except ImportError:
        pass
    try:
        import qrcode  # type: ignore
        q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
        q.add_data(url)
        q.make(fit=True)
        return [[bool(v) for v in row] for row in q.get_matrix()], "qrcode"
    except ImportError:
        return None, None


def finder(x, y, m):
    """QR finder pattern (7 x 7 modules) with its lower-left at (x, y)."""
    return unary_union([G.rect(7 * m, 7 * m, x, y).difference(G.rect(5 * m, 5 * m, x + m, y + m)),
                        G.rect(3 * m, 3 * m, x + 2 * m, y + 2 * m)])


def qr_geometry(url, cx, cy, size):
    """Engraving for a QR code of overall `size` mm centred at (cx, cy) (dark modules filled).
    Returns (geometry, info dict). Without a QR library: a placeholder (3 finder patterns, a dashed
    frame and the words QR CODE HERE) of the same size, flagged in info['placeholder']."""
    mat, lib = qr_matrix(url)
    x0, y0 = cx - size / 2, cy - size / 2
    if mat:
        n = len(mat)
        m = size / n
        cells = [G.rect(m + 0.02, m + 0.02, x0 + c * m, y0 + (n - 1 - r) * m)
                 for r, row in enumerate(mat) for c, v in enumerate(row) if v]
        return unary_union(cells).buffer(0), dict(placeholder=False, lib=lib, modules=n, module_mm=m, url=url)
    n = 25                                    # version 2 size, for a realistic placeholder
    m = size / n
    out = [finder(x0, y0 + (n - 7) * m, m), finder(x0 + (n - 7) * m, y0 + (n - 7) * m, m), finder(x0, y0, m)]
    # alignment-pattern look-alike + dashed frame (2 mm strokes) mark the area as a placeholder
    ax, ay = x0 + 16 * m, y0 + 4 * m
    out.append(G.rect(5 * m, 5 * m, ax, ay).difference(G.rect(3 * m, 3 * m, ax + m, ay + m)))
    out.append(G.rect(m, m, ax + 2 * m, ay + 2 * m))
    dash = 2.0
    for k in range(9, n - 9, 2):              # timing-pattern dashes
        out.append(G.rect(m, m, x0 + k * m, y0 + (n - 7) * m + 6 * m - m))
        out.append(G.rect(m, m, x0 + 6 * m, y0 + (n - 1 - k) * m))
    txt = G.text("QR", FONT_HEAD, 7.0, cx + 2 * m, cy - 1.0, "center")
    out.append(txt)
    del dash
    return unary_union(out).buffer(0), dict(placeholder=True, lib=None, modules=n, module_mm=m, url=url)


def polygon_ok(g):
    return isinstance(g, Polygon) and g.is_valid
