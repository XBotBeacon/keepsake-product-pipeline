"""Write laser production files (DXF + SVG), a proof sheet and a parts table,
and validate every file the way a vendor upload checker would."""
import csv
import json
import math
import os

import ezdxf
import geom as G
from ezdxf import units
from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

from geom import polys
from model import MATERIALS

# Colours follow Pololu's published convention (blue hairline = cut, black fill =
# engrave, green = notes / do not cut); Ponoko lets you map any colour in its uploader.
LAYERS = {  # name: (ACI colour, description)
    "CUT": (5, "Cut through - blue hairline"),
    "ENGRAVE": (7, "Fill-engrave the closed shapes - black"),
    "REFERENCE": (3, "NOTES - do NOT cut - blank outline for alignment only (green)"),
    "PHOTO_AREA": (3, "NOTES - do NOT cut - where the UV print / photo engraving goes (green)"),
}
KERF_NOTE = ("Geometry is drawn at finished size (nominal). The vendor applies kerf "
             "compensation (Pololu quotes 0.18-0.25 mm, Ponoko 0.20 mm).")


def _rings(geom):
    for p in polys(geom):
        yield list(p.exterior.coords)
        for r in p.interiors:
            yield list(r.coords)


def _clean(coords, tol=0.005):
    out = []
    for c in coords:
        c = (round(c[0], 4), round(c[1], 4))
        if not out or math.dist(out[-1], c) > tol:
            out.append(c)
    if len(out) > 2 and math.dist(out[0], out[-1]) <= tol:
        out = out[:-1]
    return out


def _place(part):
    """Translate a part's geometry so its outline's lower-left is at (0, 0).
    Bottom-face parts are drawn as seen from the bottom: outline, engraving,
    photo area and open cuts are all mirrored together, so the part is cut and
    engraved face-up and is flipped over at assembly."""
    minx, miny, maxx, maxy = part.shape.bounds
    tf = lambda g: None if g is None or g.is_empty else affinity.translate(g, -minx, -miny)
    shape, eng, photo = tf(part.shape), tf(part.engrave), tf(part.photo)
    opens = [affinity.translate(l, -minx, -miny) for l in part.open_cuts]
    if part.engrave_face == "bottom":
        w = maxx - minx
        mir = lambda g: None if g is None else affinity.scale(g, -1, 1, origin=(w / 2, 0))
        shape, eng, photo = mir(shape), mir(eng), mir(photo)
        opens = [mir(l) for l in opens]
    return shape, eng, photo, opens, (maxx - minx, maxy - miny)


def write_dxf(path, shape, eng, photo, opens, cut=True, cut_only=False):
    doc = ezdxf.new("R2010", setup=False)
    doc.units = units.MM
    doc.header["$INSUNITS"] = 4
    doc.header["$MEASUREMENT"] = 1
    doc.header["$LUNITS"] = 2
    for name, (col, desc) in LAYERS.items():
        doc.layers.add(name, color=col).description = desc
    msp = doc.modelspace()
    outline_layer = "CUT" if cut else "REFERENCE"
    for ring in _rings(shape):
        msp.add_lwpolyline(_clean(ring), close=True, dxfattribs={"layer": outline_layer})
    for ln in opens:
        msp.add_lwpolyline(_clean(list(ln.coords)), close=False, dxfattribs={"layer": "CUT"})
    if not cut_only:
        for ring in _rings(eng):
            msp.add_lwpolyline(_clean(ring), close=True, dxfattribs={"layer": "ENGRAVE"})
        for ring in _rings(photo):
            msp.add_lwpolyline(_clean(ring), close=True, dxfattribs={"layer": "PHOTO_AREA"})
    doc.saveas(path)


def _svg_path(geom, H):
    d = []
    for ring in _rings(geom):
        pts = _clean(ring)
        d.append("M" + " L".join(f"{x:.3f},{H - y:.3f}" for x, y in pts) + " Z")
    return " ".join(d)


def write_svg(path, shape, eng, photo, opens, size, cut=True, title=""):
    W, H0 = size
    pad = 40.0      # room under the part for the 1-inch reference square Pololu asks for
    H = H0 + pad
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.3f}mm" height="{H:.3f}mm" '
           f'viewBox="0 0 {W:.3f} {H:.3f}">',
           f"<title>{title}</title>",
           "<!-- units: 1 user unit = 1 mm. Blue hairline = CUT; black fill = ENGRAVE; "
           "green = NOTES, do not cut (reference square = 1 inch) -->"]
    if eng is not None:
        out.append(f'<g id="ENGRAVE"><path d="{_svg_path(eng, H)}" fill="#000000" '
                   f'fill-rule="evenodd" stroke="none"/></g>')
    if photo is not None:
        out.append(f'<g id="NOTES_photo_area_do_not_cut"><path d="{_svg_path(photo, H)}" fill="none" '
                   f'stroke="#00A000" stroke-width="0.01"/></g>')
    paths = _svg_path(shape, H)
    for ln in opens:
        paths += " M" + " L".join(f"{x:.3f},{H - y:.3f}" for x, y in _clean(list(ln.coords)))
    if cut:
        out.append(f'<g id="CUT"><path d="{paths}" fill="none" stroke="#0000FF" stroke-width="0.01"/></g>')
    else:
        out.append(f'<g id="NOTES_blank_outline_do_not_cut"><path d="{paths}" fill="none" '
                   f'stroke="#00A000" stroke-width="0.01"/></g>')
    out.append(f'<g id="NOTES_reference_1in_square"><rect x="0" y="{H - 30:.3f}" width="25.4" height="25.4" '
               f'fill="none" stroke="#00A000" stroke-width="0.01"/>'
               f'<text x="28" y="{H - 16:.3f}" font-size="4" fill="#00A000">1 in reference - do not cut</text></g>')
    out.append("</svg>")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))


# ---------------------------------------------------------------- validation
def validate_dxf(path, expect_open=False):
    """Re-read a DXF and apply typical upload-checker rules."""
    issues = []
    doc = ezdxf.readfile(path)
    if doc.header.get("$INSUNITS") != 4:
        issues.append("units not mm")
    segs = {}
    n_cut = 0
    for e in doc.modelspace():
        if e.dxftype() != "LWPOLYLINE":
            issues.append(f"unexpected entity {e.dxftype()}")
            continue
        layer = e.dxf.layer
        pts = [(round(p[0], 3), round(p[1], 3)) for p in e.get_points("xy")]
        if layer == "CUT":
            n_cut += 1
            if not e.closed and not expect_open:
                issues.append("open CUT path")
            if e.closed:
                ring = Polygon(pts)
                if not ring.is_valid:
                    issues.append("self-intersecting CUT path")
                if ring.area < 0.5:
                    issues.append(f"tiny CUT feature ({ring.area:.2f} mm2)")
            loop = pts + ([pts[0]] if e.closed else [])
            for a, b in zip(loop, loop[1:]):
                k = (a, b) if a <= b else (b, a)
                segs[k] = segs.get(k, 0) + 1
        elif e.dxf.layer in ("ENGRAVE", "PHOTO_AREA", "REFERENCE") and not e.closed:
            issues.append(f"open {layer} path")
    dups = sum(1 for v in segs.values() if v > 1)
    if dups:
        issues.append(f"{dups} duplicate CUT segments")
    return issues, n_cut


def min_web(shape):
    """Rough minimum material width: largest negative buffer that keeps the part whole."""
    lo, hi = 0.0, 5.0
    for _ in range(14):
        mid = (lo + hi) / 2
        g = shape.buffer(-mid / 2)
        ok = not g.is_empty and len(polys(g)) <= len(polys(shape))
        lo, hi = (mid, hi) if ok else (lo, mid)
    return lo


# ---------------------------------------------------------------- proof sheet
def proof_sheet(product, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as MPath

    def patch(geom, **kw):
        verts, codes = [], []
        for ring in _rings(geom):
            pts = _clean(ring)
            verts += pts + [pts[0]]
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 1) + [MPath.CLOSEPOLY]
        return PathPatch(MPath(verts, codes), **kw) if verts else None

    items = [(p,) + _place(p) for p in product.parts]
    # simple shelf packing for the sheet
    x = y = row_h = 0.0
    maxw = max(600.0, max(s[5][0] for s in items) + 20)
    placed = []
    for it in items:
        w, h = it[5]
        if x + w > maxw:
            x, y, row_h = 0.0, y + row_h + 30, 0.0
        placed.append((it, x, y))
        x += w + 25
        row_h = max(row_h, h)
    total_h = y + row_h + 10
    fig_w = 11
    fig_h = max(4.0, fig_w * (total_h + 60) / (maxw + 20))
    fig, ax = plt.subplots(figsize=(fig_w, min(fig_h, 30)))
    for (p, shape, eng, photo, opens, (w, h)), ox, oy in placed:
        tr = lambda g: None if g is None else affinity.translate(g, ox, oy)
        pc = patch(tr(shape), facecolor="#f4ead9" if p.cut else "#e0e0e0",
                   edgecolor="#0000ff" if p.cut else "#00a000", lw=0.6)
        if pc:
            ax.add_patch(pc)
        if eng is not None:
            pe = patch(tr(eng), facecolor="#111111", edgecolor="none")
            if pe:
                ax.add_patch(pe)
        if photo is not None:
            pp = patch(tr(photo), facecolor="#d8f0d8", edgecolor="#00a000", lw=0.6, ls="--")
            if pp:
                ax.add_patch(pp)
        for ln in opens:
            xs, ys = zip(*[(a + ox, b + oy) for a, b in ln.coords])
            ax.plot(xs, ys, color="#0000ff", lw=0.5)
        ax.text(ox, oy - 6, f"{p.name}  x{p.qty}\n{w:.1f} x {h:.1f} mm · {MATERIALS[p.material]['label']}",
                fontsize=6, va="top")
    ax.set_xlim(-10, maxw + 10)
    ax.set_ylim(-30, total_h + 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"{product.name} - production proof (mm). Blue line = cut, black = engrave, "
                 f"green = photo area / bought-blank outline (do not cut)", fontsize=8)
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- per product
def export_product(product, prod_root, model_root):
    pdir = os.path.join(prod_root, product.slug)
    mdir = os.path.join(model_root, product.slug)
    os.makedirs(pdir, exist_ok=True)
    os.makedirs(mdir, exist_ok=True)
    rows, problems = [], []
    for p in product.parts:
        shape, eng, photo, opens, size = _place(p)
        base = f"{product.slug}__{p.name}"
        if p.engrave_face == "bottom" and eng is not None:
            base += "__engrave-back-MIRRORED"
        mat = MATERIALS[p.material]
        fdxf = os.path.join(pdir, base + ".dxf")
        write_dxf(fdxf, shape, eng, photo, opens, cut=p.cut)
        write_svg(os.path.join(pdir, base + ".svg"), shape, eng, photo, opens, size, cut=p.cut,
                  title=f"{product.name} - {p.name} - {mat['label']} - qty {p.qty}")
        if p.engrave_left is not None:
            # Additional jig for another face of the same bought block, not another piece.
            left_shape=G.rect(p.t,p.shape.bounds[3]-p.shape.bounds[1])
            write_dxf(os.path.join(pdir,base+'__LEFT.dxf'),left_shape,p.engrave_left,None,[],cut=False)
            write_svg(os.path.join(pdir,base+'__LEFT.svg'),left_shape,p.engrave_left,None,[],(p.t,left_shape.bounds[3]),cut=False,
                      title=product.name+' - '+p.name+' - LEFT FACE engraving jig (same blank)')
        for face,art,fw,fh in [('RIGHT',p.engrave_right,p.t,p.shape.bounds[3]-p.shape.bounds[1]),
                               ('UPPER',p.engrave_upper,p.shape.bounds[2]-p.shape.bounds[0],p.t)]:
            if art is not None:
                guide=G.rect(fw,fh)
                write_dxf(os.path.join(pdir,base+'__'+face+'.dxf'),guide,art,None,[],cut=False)
                write_svg(os.path.join(pdir,base+'__'+face+'.svg'),guide,art,None,[],(fw,fh),cut=False,
                          title=product.name+' - '+p.name+' - '+face+' FACE engraving jig (same blank)')
        if p.cut and (eng is not None or photo is not None):
            write_dxf(os.path.join(pdir, base + "__CUT-ONLY.dxf"), shape, None, None, opens,
                      cut=True, cut_only=True)
        issues, n_cut = validate_dxf(fdxf, expect_open=bool(opens))
        if eng is not None and not eng.within(shape.buffer(0.05)):
            issues.append("engraving extends outside the part")
        web = min_web(shape) if p.cut else None
        if web is not None and web < 2.0:
            issues.append(f"thin web ~{web:.1f} mm")
        for i in issues:
            problems.append(f"{p.name}: {i}")
        cut_len = sum(LineString(r).length for r in _rings(shape)) + sum(l.length for l in opens)
        rows.append({
            "slug": product.slug, "part": p.name, "material_key": p.material,
            "material": mat["label"], "thickness_mm": p.t, "qty_per_product": p.qty,
            "width_mm": round(size[0], 1), "height_mm": round(size[1], 1),
            "width_in": round(size[0] / 25.4, 2), "height_in": round(size[1] / 25.4, 2),
            "cut": "yes" if p.cut else "no (bought blank)",
            "cut_length_mm": round(cut_len, 0) if p.cut else 0,
            "pierces": sum(1 for _ in _rings(shape)) + len(opens) if p.cut else 0,
            "engrave_area_cm2": round(eng.area / 100, 1) if eng is not None else 0,
            "engrave_face": p.engrave_face if eng is not None else "",
            "photo": "yes" if photo is not None else "",
            "file": base + ".dxf", "issues": "; ".join(issues), "note": p.note,
        })
    with open(os.path.join(pdir, "parts.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    proof_sheet(product, os.path.join(pdir, f"{product.slug}__proof.png"))
    with open(os.path.join(mdir, f"{product.slug}.geometry.json"), "w", encoding="utf-8") as f:
        json.dump(product.to_json(), f)
    write_cut_readme(product, rows, pdir)
    return rows, problems


def write_cut_readme(product, rows, pdir):
    L = [f"# {product.name} - production files", "",
         f"Catalog price: ${product.price}. {product.summary}", "",
         "## Parts", "",
         "| Part | Material | Qty | Size (mm) | Size (in) | Process | File |",
         "|---|---|---|---|---|---|---|"]
    for r in rows:
        proc = "cut" if r["cut"] == "yes" else "engrave only (bought blank)"
        if r["engrave_area_cm2"]:
            proc += " + engrave" if r["cut"] == "yes" else ""
            if r["engrave_face"] == "bottom":
                proc += " (back face, mirrored)"
        if r["photo"]:
            proc += " + photo/UV print"
        L.append(f"| {r['part']} | {r['material']} | {r['qty_per_product']} | {r['width_mm']} x {r['height_mm']} "
                 f"| {r['width_in']} x {r['height_in']} | {proc} | `{r['file']}` |")
    L += ["", "## File conventions", "",
          "- Units: millimetres (DXF `$INSUNITS = 4`; SVG sized in mm, 1 unit = 1 mm).",
          "- Layers: `CUT` (red) cut through, `ENGRAVE` (blue) fill-engrave the closed shapes, "
          "`REFERENCE` (grey) blank outline - do not cut, `PHOTO_AREA` (green) where the photo goes - do not cut.",
          "- `__CUT-ONLY.dxf` = cut layer only, for services that reject extra layers (e.g. SendCutSend).",
          "- All text is converted to outlines. All cut paths are closed, with no duplicate lines"
          + (" (except the jigsaw lines, which are deliberately open single lines)" if any(
              r['part'].startswith('puzzle') for r in rows) else "") + ".",
          f"- {KERF_NOTE}",
          "- Slots are drawn at material thickness + 0.15 mm. Measure the actual sheet; adjust in "
          "`08_Tools/keepsake_gen` and re-run if a vendor's stock runs thick.", ""]
    if product.hardware:
        L += ["## Hardware / extra materials", ""] + [f"- {h}" for h in product.hardware] + [""]
    if product.assembly:
        L += ["## Assembly", ""] + [f"{i + 1}. {s}" for i, s in enumerate(product.assembly)] + [""]
    if product.process_notes:
        L += ["## Process notes", "", product.process_notes, ""]
    L += [f"Sample personalization in these files: {product.sample_text}", "",
          f"Personalization fields: {product.personalization}", ""]
    with open(os.path.join(pdir, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
