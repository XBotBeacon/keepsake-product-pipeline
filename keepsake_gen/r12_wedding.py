"""Round 12 (concepts 121-128: weddings and events, BULK) - shared helpers for the 8 wedding kits.

Not a kit module (no @product); imported by kit_table_numbers.py ... kit_card_drop_box.py.

What lives here:
- bought-blank materials (added to model.MATERIALS at import, reusing existing render keys);
- bold-text helpers (FONTS keys only, strokes fattened to the 2 mm bold-engraving rule where needed);
- the sheet-fit check (305 x 508 mm, Pololu's sheet);
- common-line (shared-edge) gang nesting for rectangular parts, with a DXF/SVG sheet writer;
- the bulk cost model: COSTING.md rates (costing.py RATES, $1/sq in engraving on each block's box,
  x1.15 waste, Pololu $25 + $15/extra material, trophy-shop $20, card fee 2.9% + $0.30) turned into a
  quantity-tier price table with the margin at each tier;
- a CSV reader and a file-name tag helper for the --csv batch generators.
"""
import csv
import math
import os

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import geom as G
import model
from model import Component, Pose

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PROD = os.path.join(ROOT, "06_Production_Files")

SHEET_W, SHEET_L, SHEET_MARGIN = 305.0, 508.0, 5.0
MIN_STROKE = 2.0                 # bold-engraving rule: strokes >= 2 mm
MIN_CAP = 6.0                    # main text >= 6 mm caps

# ------------------------------------------------------------------ materials (bought blanks + frosted acrylic)
model.MATERIALS.setdefault("acrylic_frost_3", dict(
    t=3.0, label='Frosted (satin) cast acrylic 3 mm', render="acrylic_frost", laser=True))
model.MATERIALS.setdefault("walnut_slot_base_6", dict(
    t=19.0, label='Solid walnut slotted sign base 6 x 1.5 x 3/4 in, 1/8 in saw slot 3/8 in deep (bought, not cut)',
    render="walnut", laser=False))
model.MATERIALS.setdefault("hanger_blank", dict(
    t=12.0, label='Natural-wood suit/dress hanger 17.5 in, flat 12 mm face, chrome swivel hook (bought, engraved only)',
    render="maple", laser=False))

# rates for kit-only materials that costing.py has no row for (same mapping as COSTING.md)
EXTRA_RATES = {"acrylic_frost_3": ("Pololu", 5.0, 0.15)}
# bought blanks: $ each (ESTIMATES, wholesale packs of 25-100, no quotes yet)
BLANK_PRICES = {
    "walnut_slot_base_6": 3.00,     # walnut slotted card/sign base, 6 in (wholesale ~$2.20-3.50)
    "hanger_blank": 1.75,           # natural wood hanger with chrome hook, case of 100 (~$1.20-2.20)
}


# ------------------------------------------------------------------ text
def bold_text(s, font="sans_bold", cap=10.0, x=0.0, y=0.0, align="center", tracking=0.0, max_w=None,
              grow=None):
    """Text via geom.FONTS keys. `grow` (mm) fattens every stroke by 2 x grow so small text still
    engraves as a solid, readable mark (default: enough to bring a bold font near the 2 mm rule)."""
    g = G.text(s, font, cap, x, y, align, tracking, max_w)
    if grow is None:
        grow = max(0.0, (MIN_STROKE - 0.16 * cap) / 2.0) if cap < 12.5 else 0.0
        grow = min(grow, 0.06 * cap)
    if grow > 0:
        g = g.buffer(grow, join_style="round", quad_segs=4)
    return g


def centre(g, cx, cy):
    return G.fit_block_center(g, cx, cy)


def fit_w(g, max_w):
    minx, _, maxx, _ = g.bounds
    w = maxx - minx
    if w <= max_w:
        return g, 1.0
    k = max_w / w
    return affinity.scale(g, k, k, origin=((minx + maxx) / 2, g.bounds[1])), k


def rule(x0, x1, y, w=MIN_STROKE):
    return G.line_rect(x0, y, x1, y, w)


# ------------------------------------------------------------------ sheet fit
def fits_sheet(g, margin=SHEET_MARGIN):
    minx, miny, maxx, maxy = g.bounds
    a, b = sorted((maxx - minx, maxy - miny))
    return a <= SHEET_W - 2 * margin and b <= SHEET_L - 2 * margin


def check_parts(parts):
    for p in parts:
        if p.cut and not fits_sheet(p.shape):
            raise RuntimeError(f"{p.name} does not fit the {SHEET_W:.0f} x {SHEET_L:.0f} mm sheet")


# ------------------------------------------------------------------ common-line gang nesting
def grid_fit(w, h, area_w=SHEET_W - 2 * SHEET_MARGIN, area_h=SHEET_L - 2 * SHEET_MARGIN):
    """Best grid of w x h rectangles on the sheet, either orientation. Returns (cols, rows, rotated)."""
    a = (int(area_w // w), int(area_h // h), False)
    b = (int(area_w // h), int(area_h // w), True)
    return max(a, b, key=lambda r: r[0] * r[1])


def common_line_cut_mm(w, h, cols, rows):
    """Total cut length of a cols x rows grid of w x h rectangles that share their edges."""
    return (cols + 1) * rows * h + (rows + 1) * cols * w


def common_line_per_part_in(w, h):
    cols, rows, rot = grid_fit(w, h)
    if rot:
        w, h = h, w
    return common_line_cut_mm(w, h, cols, rows) / (cols * rows) / 25.4, cols * rows


def write_gang_sheet(path_base, cells, title, extra_cut=None, extra_engrave=None):
    """Write one nested sheet: `cells` = list of (x, y, w, h, inner_cut_geom, engrave_geom) already placed
    in sheet coordinates. Rectangle outlines are written as shared (de-duplicated) single lines, so a
    common edge is cut once. DXF (CUT / ENGRAVE layers, mm) + SVG (blue hairline / black fill)."""
    import ezdxf
    from ezdxf import units
    segs = set()

    def add(a, b):
        a, b = (round(a[0], 3), round(a[1], 3)), (round(b[0], 3), round(b[1], 3))
        segs.add((a, b) if a <= b else (b, a))

    for (x, y, w, h, _, _) in cells:
        add((x, y), (x + w, y)), add((x, y + h), (x + w, y + h))
        add((x, y), (x, y + h)), add((x + w, y), (x + w, y + h))
    # merge collinear touching segments into long lines (one pass per axis)
    lines = []
    for axis in (0, 1):
        groups = {}
        for a, b in segs:
            if a[1 - axis] == b[1 - axis] and a[axis] != b[axis]:
                groups.setdefault(a[1 - axis], []).append(sorted((a[axis], b[axis])))
        for k, spans in groups.items():
            spans.sort()
            cur = spans[0][:]
            for s0, s1 in spans[1:]:
                if s0 <= cur[1] + 1e-6:
                    cur[1] = max(cur[1], s1)
                else:
                    lines.append((axis, k, cur))
                    cur = [s0, s1]
            lines.append((axis, k, cur))
    seg_lines = [((s0, k), (s1, k)) if axis == 0 else ((k, s0), (k, s1)) for axis, k, (s0, s1) in lines]
    inner = unary_union([c[4] for c in cells if c[4] is not None] + ([extra_cut] if extra_cut is not None else []))
    eng = unary_union([c[5] for c in cells if c[5] is not None] + ([extra_engrave] if extra_engrave is not None else []))
    W = max(x + w for x, y, w, h, _, _ in cells) + SHEET_MARGIN
    H = max(y + h for x, y, w, h, _, _ in cells) + SHEET_MARGIN

    doc = ezdxf.new("R2010", setup=False)
    doc.units = units.MM
    doc.header["$INSUNITS"] = 4
    doc.layers.add("CUT", color=5)
    doc.layers.add("ENGRAVE", color=7)
    msp = doc.modelspace()
    for a, b in seg_lines:
        msp.add_lwpolyline([a, b], close=False, dxfattribs={"layer": "CUT"})
    for p in G.polys(inner):
        for r in [p.exterior] + list(p.interiors):
            msp.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in list(r.coords)[:-1]], close=True,
                               dxfattribs={"layer": "CUT"})
    for p in G.polys(eng):
        for r in [p.exterior] + list(p.interiors):
            msp.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in list(r.coords)[:-1]], close=True,
                               dxfattribs={"layer": "ENGRAVE"})
    doc.saveas(path_base + ".dxf")

    def d_of(g):
        out = []
        for p in G.polys(g):
            for r in [p.exterior] + list(p.interiors):
                out.append("M" + " L".join(f"{x:.3f},{H - y:.3f}" for x, y in list(r.coords)[:-1]) + " Z")
        return " ".join(out)
    cut_d = " ".join(f"M{a[0]:.3f},{H - a[1]:.3f} L{b[0]:.3f},{H - b[1]:.3f}" for a, b in seg_lines)
    cut_d += " " + d_of(inner)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.3f}mm" height="{H:.3f}mm" viewBox="0 0 {W:.3f} {H:.3f}">',
           f"<title>{title}</title>",
           "<!-- 1 unit = 1 mm. Blue hairline = CUT (shared edges drawn once: common-line cutting); "
           "black fill = ENGRAVE (top face). -->",
           f'<g id="ENGRAVE"><path d="{d_of(eng)}" fill="#000000" fill-rule="evenodd" stroke="none"/></g>',
           f'<g id="CUT"><path d="{cut_d}" fill="none" stroke="#0000FF" stroke-width="0.01"/></g>', "</svg>"]
    with open(path_base + ".svg", "w", encoding="utf-8") as f:
        f.write("\n".join(svg))
    total = sum(math.dist(a, b) for a, b in seg_lines) + sum(
        r.length for p in G.polys(inner) for r in [p.exterior] + list(p.interiors))
    return total, (W, H)


# ------------------------------------------------------------------ bulk cost model (COSTING.md rates)
def _rates():
    import costing          # lazy: costing imports products2, keep it out of module import time
    return costing


def part_costs(prod, cut_in_override=None, blank_prices=None):
    """Per-model costs by route. cut_in_override: {part name: cut inches per piece} for gang-cut parts."""
    C = _rates()
    cut_in_override = cut_in_override or {}
    blank_prices = dict(BLANK_PRICES, **(blank_prices or {}))
    by_route, mats, lines = {}, {}, []
    for p in prod.parts:
        minx, miny, maxx, maxy = p.shape.bounds
        w_in, h_in = (maxx - minx) / 25.4, (maxy - miny) / 25.4
        eng_sqin = C.engrave_sqin(p.engrave)
        if p.cut:
            route, sqft, rate = (C.RATES[p.material][:3] if p.material in C.RATES else EXTRA_RATES[p.material])
            cut_in = cut_in_override.get(p.name)
            if cut_in is None:
                cut_in = (p.shape.boundary.length + sum(l.length for l in p.open_cuts)) / 25.4
            mat = w_in * h_in / 144 * C.WASTE * sqft
            cut = cut_in * rate
            blank = 0.0
        else:
            # engraved blanks go to the trophy shop ($20 minimum); plain blanks are drop-shipped stock
            route = "Local trophy shop" if (p.engrave is not None and not p.engrave.is_empty) else "Blank supplier"
            cut_in, mat, cut = 0.0, 0.0, 0.0
            blank = blank_prices[p.material]
        eng = eng_sqin * C.ENGRAVE_PER_SQIN
        each = mat + cut + blank + eng
        by_route[route] = by_route.get(route, 0.0) + each * p.qty
        mats.setdefault(route, set()).add(p.material)
        lines.append(dict(part=p.name, qty=p.qty, material=p.material, cut_in=cut_in, eng_sqin=eng_sqin,
                          mat=mat, cut=cut, blank=blank, eng=eng, each=each))
    return by_route, mats, lines


def tier_table(prod, tiers, units_in_model=1, hardware=0.0, pack_unit=0.0, pack_order=0.0,
               cut_in_override=None, blank_prices=None, unit_word="unit", min_margin=0.50):
    """tiers: [(qty, unit price)]. Returns (markdown, rows, min margin). Raises if a tier is under min_margin."""
    C = _rates()
    by_route, mats, lines = part_costs(prod, cut_in_override, blank_prices)
    rows = []
    for n, price in tiers:
        laser = 0.0
        for route, v in by_route.items():
            mn = C.ROUTE_MIN.get(route, 0.0) + C.ROUTE_MIN_EXTRA_MAT.get(route, 0.0) * (len(mats[route]) - 1)
            laser += max(v / units_in_model * n, mn)
        fee = price * n * C.PAYMENT_FEE[0] + C.PAYMENT_FEE[1]
        order = laser + (hardware + pack_unit) * n + pack_order + fee
        unit = order / n
        rows.append(dict(qty=n, price=price, order_price=price * n, unit_cost=unit, laser_unit=laser / n,
                         margin=(price - unit) / price))
    worst = min(r["margin"] for r in rows)
    var_unit = sum(by_route.values()) / units_in_model
    L = [f"Costs use the COSTING.md method and rates (all ESTIMATES): laser cut at costing.py's $/in, engraving "
         f"$1/sq in on each text block's box, material = box x 1.15 waste, Pololu minimum $25 + $15 per extra "
         f"material (trophy shop $20 for engraving bought blanks), card fee 2.9% + $0.30 per order. Per {unit_word}: "
         f"laser/blank work ${var_unit:.2f}, hardware ${hardware:.2f}, packaging ${pack_unit:.2f}"
         + (f" plus ${pack_order:.2f} per order (one shipping carton)" if pack_order else "") + ".", "",
         f"| Qty ({unit_word}{'es' if unit_word.endswith(('x', 's')) else 's'}) | Price per {unit_word} | Order total | Cost per {unit_word} | Margin |",
         "|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['qty']} | ${r['price']:.2f} | ${r['order_price']:,.2f} | ${r['unit_cost']:.2f} | "
                 f"{r['margin'] * 100:.0f}% |")
    L += ["", "Where the money goes (one model as built; per piece):", "",
          "| Part | Qty | Cut in | Engrave sq in | Material $ | Cut $ | Blank $ | Engrave $ |",
          "|---|---|---|---|---|---|---|---|"]
    for ln in lines:
        L.append(f"| {ln['part']} | {ln['qty']} | {ln['cut_in']:.1f} | {ln['eng_sqin']:.2f} | {ln['mat']:.2f} | "
                 f"{ln['cut']:.2f} | {ln['blank']:.2f} | {ln['eng']:.2f} |")
    if worst < min_margin:
        raise RuntimeError(f"{prod.slug}: margin {worst:.0%} at some tier is under {min_margin:.0%}: "
                           + ", ".join(f"{r['qty']}: {r['margin']:.0%}" for r in rows))
    return "\n".join(L), rows, worst


# ------------------------------------------------------------------ CSV + files
def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def tag(s):
    return "-".join("".join(c if c.isalnum() else " " for c in s.lower()).split()) or "x"


def batch_dir(slug, name):
    out = os.path.join(PROD, slug, "batch", name)
    os.makedirs(out, exist_ok=True)
    return out


def write_part_file(out_dir, base, part, title):
    """One part's DXF + SVG through export.py's own writers (same layers / validation as run_kits)."""
    from export import _place, validate_dxf, write_dxf, write_svg
    shape, eng, photo, opens, size = _place(part)
    write_dxf(os.path.join(out_dir, base + ".dxf"), shape, eng, photo, opens, cut=part.cut)
    write_svg(os.path.join(out_dir, base + ".svg"), shape, eng, photo, opens, size, cut=part.cut, title=title)
    issues, _ = validate_dxf(os.path.join(out_dir, base + ".dxf"), expect_open=bool(opens))
    if eng is not None and not eng.within(shape.buffer(0.05)):
        issues.append("engraving extends outside the part")
    return issues


# ------------------------------------------------------------------ render props
def box_c(name, mat, x0, y0, z0, dx, dy, dz, rot=(0, 0, 0)):
    return Component(name, "box", (dx, dy, dz), mat, [Pose((x0, y0, z0), rot)])


def easel(cx, y0, ledge_z, sign_w, leg_h=600.0, lean=12.0, name="easel", mat="walnut", spread_k=0.30):
    """Bought wooden A-frame display easel (render only), built from boxes.
    Front legs lean back by `lean` degrees; their FRONT faces lie in the plane y = y0 + z * tan(lean), which is
    where a sign leaning at the same angle rests its back face. The ledge's top is at `ledge_z`, in front of the legs.
    A back leg runs from the floor behind up to the front legs' tops."""
    a = math.radians(lean)
    leg_w, leg_t = 28.0, 18.0
    spread = min(sign_w * spread_k, 240.0)
    comps = []
    for i, sx in enumerate((-1, 1)):
        comps.append(Component(f"{name}_leg_{i + 1}", "box", (leg_w, leg_t, leg_h), mat,
                               [Pose((cx + sx * spread - leg_w / 2, y0, 0.0), (-lean, 0, 0))]))
    top_y, top_z = y0 + leg_h * math.sin(a) + leg_t * math.cos(a), leg_h * math.cos(a) - 30.0
    yb = top_y + leg_h * 0.45
    phi = math.degrees(math.atan2(yb - top_y, top_z))
    comps.append(Component(f"{name}_back_leg", "box", (leg_w, leg_t, math.hypot(yb - top_y, top_z)), mat,
                           [Pose((cx - leg_w / 2, yb, 0.0), (phi, 0, 0))]))
    y_face = y0 + ledge_z * math.tan(a)
    comps.append(Component(f"{name}_ledge", "box", (2 * spread + 70.0, 34.0, 16.0), mat,
                           [Pose((cx - spread - 35.0, y_face - 34.0 + 6.0, ledge_z - 16.0))]))
    comps.append(Component(f"{name}_ledge_lip", "box", (2 * spread + 70.0, 5.0, 26.0), mat,
                           [Pose((cx - spread - 35.0, y_face - 34.0 + 6.0, ledge_z - 16.0))]))
    return comps


def lean_pose(x_left, y0, z_bottom, lean):
    """Pose for a flat panel leaning back by `lean` degrees whose BACK face sits on the plane
    y = y0 + z * tan(lean) (the easel's front-leg plane), bottom edge at z_bottom."""
    a = math.radians(lean)
    return Pose((x_left, y0 + z_bottom * math.tan(a), z_bottom), (90 - lean, 0, 0))
