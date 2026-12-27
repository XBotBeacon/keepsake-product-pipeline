"""Production pipeline for kit_kids_drawing_keepsake.py: customer's photo/scan of a child's drawing ->
transparent cut-out -> cut outline with a margin -> registered UV print file + laser cut file.

This is the real product: every order is a different drawing, so the steps must run without hand work.

    STEP 1  load        the upload (phone photo or flatbed scan, JPG/PNG/HEIC-converted), EXIF-rotated.
                        A PNG that already has transparency (e.g. a cut-out made elsewhere) skips to STEP 4.
    STEP 2  find paper  the sheet of paper in the photo. Uses rembg (u2net, the "rembg venv") when its model is
                        installed - rembg is a salient-object segmenter, so it is used for what it is good at
                        (the paper sheet vs the table), not for the drawing itself. Fallback (no model, no
                        network): the brightest low-saturation connected region. The paper's 4 corners are found
                        on its convex hull and the photo is perspective-corrected to a flat rectangle (fixes
                        rotation + keystone from a phone held at an angle).
    STEP 3  key paper   crayon/marker/pencil vs paper. Lighting is never even in a phone photo, so a smooth
                        polynomial "paper colour" surface is fitted to the paper pixels and divided out; then
                        ink strength = 1 - min(R, G, B) / paper. That keeps the crayon's grain (soft alpha where
                        the wax skipped the paper tooth), keeps pale yellow, drops shadows, paper fibre and
                        specks (connected bits < ~0.3 mm^2 at the final size are dust).
                        -> RGBA cut-out PNG, cropped to the drawing.
    STEP 4  outline     (trace_art.py idea, but on the ink mask instead of a Codex drawing) at 4 px/mm in the
                        FINAL size: exact Euclidean offset of the ink by MARGIN mm, morphological closing (radius
                        grows until the outline is ONE piece - a sun in a corner joins the rest with a soft web),
                        holes filled, then vectorised (run-length -> shapely), smoothed, simplified. A flat
                        stance is added at the bottom (convex hull of the lowest 10 mm, widened to >= 45% of the
                        height so it can't tip) - the foot slot grips it.
    STEP 5  print       print zone = outline inset by RIM mm (bare birch rim hides print-to-cut drift).
                        style "paper": white ink fills the print zone (looks like the paper, colours exactly as
                        drawn); style "wood": white underbase only under the crayon, birch shows between strokes.
                        -> <name>_print_600dpi.png (RGBA, registered to the cut file's origin),
                           <name>_white_600dpi.png (white-ink channel), <name>_cut.svg, <name>_placement.json,
                           <name>_proof.png (print over birch with the red cut line).

    python kids_drawing_pipeline.py PHOTO.jpg OUT_DIR [--width 200] [--style paper|wood]
Pure numpy / PIL / scipy / shapely: runs in the main python AND in the rembg venv (which adds the rembg step).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage
from shapely import affinity
from shapely.geometry import MultiPoint, Polygon, box
from shapely.ops import nearest_points, unary_union

GRID = 4.0                  # px per mm for the outline maths (0.25 mm)
MARGIN = 4.0                # mm of white/wood round the drawing
RIM = 2.0                   # mm of bare birch between the print zone and the cut line
CLOSE0, CLOSE_MAX = 6.0, 26.0
STANCE = 0.45               # min bottom width / height
NECK = 9.0                  # mm: narrowest allowed web in the cut outline (3 mm birch)
DPI = 600


# ================================================================== STEP 1-3: photo -> transparent cut-out
def load(path):
    im = ImageOps.exif_transpose(Image.open(path))
    if im.mode in ("RGBA", "LA", "P") and "A" in im.convert("RGBA").getbands():
        a = np.asarray(im.convert("RGBA"))
        if a[..., 3].min() < 250:
            return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255.0
    return np.asarray(im.convert("RGB")).copy(), None


def _rembg_paper_mask(rgb):
    """Paper-sheet mask from rembg, only if its model file is already on disk (never triggers a download)."""
    home = os.environ.get("U2NET_HOME") or os.path.join(os.path.expanduser("~"), ".u2net")
    if not os.path.exists(os.path.join(home, "u2net.onnx")):
        return None
    try:
        from rembg import new_session, remove
    except ImportError:
        return None
    m = remove(Image.fromarray(rgb), session=new_session("u2net"), only_mask=True)
    return np.asarray(m) > 127


def _fallback_paper_mask(rgb):
    f = rgb.astype(np.float32) / 255.0
    v = f.max(2)
    s = (f.max(2) - f.min(2)) / (v + 1e-6)
    hist, edges = np.histogram(v, 64, (0, 1))          # Otsu split: table vs paper brightness
    w0 = np.cumsum(hist)
    m0 = np.cumsum(hist * edges[:-1])
    tot, mt = w0[-1], m0[-1]
    w1 = tot - w0
    between = np.where((w0 > 0) & (w1 > 0), (mt * w0 / tot - m0) ** 2 / np.maximum(w0 * w1, 1), 0)
    thr = edges[int(np.argmax(between)) + 1]
    small = (v > thr) & (s < 0.28)
    small = ndimage.binary_opening(small, iterations=3)
    lab, n = ndimage.label(small)
    if n == 0:
        return np.ones(v.shape, bool)
    sizes = ndimage.sum(np.ones_like(v), lab, range(1, n + 1))
    m = lab == (1 + int(np.argmax(sizes)))
    return ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=25))


def find_paper(rgb):
    m = _rembg_paper_mask(rgb)
    method = "rembg"
    if m is None:
        m, method = _fallback_paper_mask(rgb), "brightness"
    frac = m.mean()
    if frac > 0.97 or frac < 0.15:          # a flatbed scan (paper fills the frame) or nothing found
        return np.ones(m.shape, bool), "full-frame"
    return m, method


def _corners(mask):
    """The paper's 4 corners (TL, TR, BR, BL in image px) from the convex hull of its mask, or None."""
    ys, xs = np.nonzero(mask[::4, ::4])
    hull = MultiPoint(np.stack([xs * 4, ys * 4], 1)).convex_hull
    if hull.geom_type != "Polygon":
        return None
    h = np.asarray(hull.exterior.coords)[:-1]
    # extreme hull points along the 4 diagonals = the corners of a (mildly rotated / keystoned) sheet
    tl, br = h[np.argmin(h.sum(1))], h[np.argmax(h.sum(1))]
    tr, bl = h[np.argmax(h[:, 0] - h[:, 1])], h[np.argmin(h[:, 0] - h[:, 1])]
    q = np.array([tl, tr, br, bl])
    if Polygon(q).area < 0.85 * hull.area:              # not a sheet-like quad: don't warp
        return None
    return q


def rectify(rgb, mask):
    """Perspective-correct the paper to a flat rectangle (crop + deskew + keystone)."""
    q = _corners(mask)
    if q is None or mask.all():
        return rgb, mask, None
    tl, tr, br, bl = q
    W = int(round((np.hypot(*(tr - tl)) + np.hypot(*(br - bl))) / 2))
    H = int(round((np.hypot(*(bl - tl)) + np.hypot(*(br - tr))) / 2))
    src = [tuple(tl), tuple(tr), tuple(br), tuple(bl)]
    dst = [(0, 0), (W, 0), (W, H), (0, H)]
    A = []
    b = []
    for (x, y), (u, v) in zip(src, dst):      # PIL wants the map output (u,v) -> input (x,y)
        A += [[u, v, 1, 0, 0, 0, -x * u, -x * v], [0, 0, 0, u, v, 1, -y * u, -y * v]]
        b += [x, y]
    coef = np.linalg.solve(np.array(A, float), np.array(b, float))
    out = Image.fromarray(rgb).transform((W, H), Image.PERSPECTIVE, tuple(coef), Image.BICUBIC)
    inset = max(4, int(0.012 * min(W, H)))   # paper edge + its shadow
    pm = np.zeros((H, W), bool)
    pm[inset:H - inset, inset:W - inset] = True
    return np.asarray(out).copy(), pm, q.tolist()


def _paper_surface(f, paper, deg=3):
    """Fit a smooth polynomial colour surface to the paper pixels (per channel), robustly (2 passes)."""
    H, W = paper.shape
    step = max(1, int(math.sqrt(H * W / 60000)))
    ys, xs = np.mgrid[0:H:step, 0:W:step]
    sub = f[::step, ::step]
    pm = paper[::step, ::step]
    v = sub.min(2)
    cand = pm & (v > np.percentile(v[pm], 40))
    xn, yn = xs / W * 2 - 1, ys / H * 2 - 1

    def basis(x, y):
        return np.stack([x ** i * y ** j for i in range(deg + 1) for j in range(deg + 1 - i)], -1)
    surf = None
    for _ in range(2):
        B = basis(xn[cand], yn[cand])
        coef = np.linalg.lstsq(B, sub[cand], rcond=None)[0]
        fit = basis(xn, yn) @ coef
        r = (sub - fit).min(2)
        cand = pm & (r > -0.04)
        surf = coef
    yy, xx = np.mgrid[0:H, 0:W]
    full = basis(xx / W * 2 - 1, yy / H * 2 - 1) @ surf
    return np.clip(full, 0.2, 1.2).astype(np.float32)


def key_paper(rgb, paper, t0=0.10, t1=0.42):
    f = rgb.astype(np.float32) / 255.0
    bg = _paper_surface(f, paper)
    norm = np.clip(f / bg, 0, 1)
    d = 1.0 - norm.min(2)
    d = ndimage.gaussian_filter(d, 0.6)
    a = np.clip((d - t0) / (t1 - t0), 0, 1).astype(np.float32)
    a[~paper] = 0
    return norm, a


def drop_specks(a, min_px):
    lab, n = ndimage.label(a > 0.25)
    if n == 0:
        return a, 0
    sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
    peak = ndimage.maximum(a, lab, range(1, n + 1))
    # a little bit of wax next to a stroke is real crayon grain; a lone fleck far from the drawing is dust
    big = np.isin(lab, 1 + np.nonzero(sizes >= min_px * 8)[0])
    near = ndimage.binary_dilation(big, iterations=int(math.sqrt(min_px) * 3) + 2)
    kill = np.zeros(n + 1, bool)
    kill[1:] = (sizes < min_px) | ((sizes < min_px * 8) & (peak < 0.6))
    bad = kill[lab]
    keep_grain = bad & near & (lab > 0) & np.isin(lab, 1 + np.nonzero(sizes >= 2)[0])
    out = a.copy()
    out[bad & ~keep_grain] = 0
    out[(a <= 0.25) & ~near] = 0
    return out, int(kill.sum())


def extract(path, out_png=None, pad_frac=0.01):
    """STEP 1-3. Returns dict(rgba (uint8 HxWx4, cropped to the drawing), report)."""
    rgb, alpha = load(path)
    rep = {"input": os.path.basename(path), "input_px": [int(rgb.shape[1]), int(rgb.shape[0])]}
    if alpha is not None:
        rep["steps"] = ["input already transparent: kept its alpha"]
        norm, a = rgb.astype(np.float32) / 255.0, alpha
    else:
        pm, method = find_paper(rgb)
        rgb2, paper, quad = rectify(rgb, pm)
        rep["paper_method"], rep["paper_corners_px"] = method, quad
        rep["rectified_px"] = [int(rgb2.shape[1]), int(rgb2.shape[0])]
        norm, a = key_paper(rgb2, paper)
        min_px = max(4, int(paper.sum() * 5e-6))
        a, n_drop = drop_specks(a, min_px)
        rep["specks_dropped"] = n_drop
    ys, xs = np.nonzero(a > 0.25)
    if len(xs) == 0:
        raise ValueError("no drawing found on the paper")
    pad = int(pad_frac * max(a.shape))
    y0, y1 = max(0, ys.min() - pad), min(a.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(a.shape[1], xs.max() + pad + 1)
    norm, a = norm[y0:y1, x0:x1], a[y0:y1, x0:x1]
    # unpremultiply: the colour the ink must be so that ink-over-white reproduces the photo
    col = 1.0 - (1.0 - norm) / np.maximum(a, 0.05)[..., None]
    col = np.where(a[..., None] > 0.02, np.clip(col, 0, 1), 1.0)
    rgba = np.dstack([(col * 255).astype(np.uint8), (a * 255).astype(np.uint8)])
    rep["cutout_px"] = [int(rgba.shape[1]), int(rgba.shape[0])]
    if out_png:
        os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
        Image.fromarray(rgba, "RGBA").save(out_png)
    return {"rgba": rgba, "report": rep}


# ================================================================== STEP 4: outline
def _dilate(m, r_px):
    return ndimage.distance_transform_edt(~m) <= r_px


def _erode(m, r_px):
    return ndimage.distance_transform_edt(m) > r_px


def _vectorise(m, px, H):
    """Binary mask (row 0 = top) -> shapely geometry in mm, y up. Run-length rows unioned."""
    boxes = []
    for r in range(m.shape[0]):
        row = m[r]
        if not row.any():
            continue
        d = np.diff(np.concatenate([[0], row.astype(np.int8), [0]]))
        st, en = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
        y1 = (H - r) / px
        y0 = (H - r - 1) / px
        boxes += [box(s / px, y0, e / px, y1) for s, e in zip(st, en)]
    return unary_union(boxes)


def plan_outline(alpha, width_mm=None, height_mm=None, margin=MARGIN, rim=RIM, stance=STANCE, thr=0.3):
    """STEP 4. alpha: the cut-out's alpha (0..1, row 0 = top). The drawing is scaled to width_mm (or height_mm).
    Returns dict(outline, print_zone, image_box (x0, y0, x1, y1 mm where the cut-out image sits), base (x0, x1, y),
    close_mm, bridges, pieces, scale (mm per source px), min_width_ok)."""
    Hs, Ws = alpha.shape
    mm_px = (width_mm / Ws) if width_mm else (height_mm / Hs)
    Wmm, Hmm = Ws * mm_px, Hs * mm_px
    pad = margin + CLOSE_MAX + 6
    gw, gh = int(math.ceil((Wmm + 2 * pad) * GRID)), int(math.ceil((Hmm + 2 * pad) * GRID))
    small = Image.fromarray((alpha * 255).astype(np.uint8)).resize(
        (max(1, int(round(Wmm * GRID))), max(1, int(round(Hmm * GRID)))), Image.BOX)
    ink = np.zeros((gh, gw), bool)
    o = int(round(pad * GRID))
    sm = np.asarray(small) > thr * 255
    lab, n = ndimage.label(sm)                  # ignore ink dust < 0.8 mm^2 for the outline (still printed)
    if n:
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        sm = np.isin(lab, 1 + np.nonzero(sizes >= 0.8 * GRID * GRID)[0])
    ink[o:o + sm.shape[0], o:o + sm.shape[1]] = sm
    # crayon grain would make a lumpy margin: offset a slightly smoothed ink mask instead
    ink_s = ndimage.gaussian_filter(ink.astype(np.float32), 0.8 * GRID) > 0.22
    off = _dilate(ink_s | ink, margin * GRID)
    close = CLOSE0
    while True:
        m = _erode(_dilate(off, close * GRID), close * GRID) | off
        m = ndimage.binary_fill_holes(m)
        _, pieces = ndimage.label(m)
        # one piece, and no neck thinner than NECK mm (an opening at NECK/2 must not split it)
        necks_ok = ndimage.label(_dilate(_erode(m, NECK / 2 * GRID), NECK / 2 * GRID))[1] <= 1
        if (pieces == 1 and necks_ok) or close >= CLOSE_MAX:
            break
        close += 2.0
    m = ndimage.binary_fill_holes(ndimage.gaussian_filter(m.astype(np.float32), 1.0 * GRID) > 0.5)
    g = _vectorise(m, GRID, gh)
    g = affinity.translate(g, -pad, -pad)                           # image box lower-left = (0, 0)
    polys = sorted(getattr(g, "geoms", [g]), key=lambda p: -p.area)
    main, bridges = polys[0], 0
    for p in polys[1:]:                                             # still apart: join with a soft 8 mm web
        a, b = nearest_points(main, p)
        web = MultiPoint([a, b]).buffer(0).union(a.buffer(4.0)).union(b.buffer(4.0)).convex_hull
        main = unary_union([main, p, web])
        bridges += 1
    out = main.buffer(1.0, quad_segs=16).buffer(-1.0, quad_segs=16).simplify(0.08)
    out = Polygon(out.exterior)
    # ---- flat stance at the bottom
    x0, y0, x1, y1 = out.bounds
    low = out.intersection(box(x0 - 1, y0 - 1, x1 + 1, y0 + 10.0))
    foot = low.convex_hull
    out = unary_union([out, foot])
    need = stance * (y1 - y0)
    bx0, _, bx1, _ = out.intersection(box(x0 - 1, y0 - 1, x1 + 1, y0 + 2.0)).bounds
    if bx1 - bx0 < need:
        cxm = out.centroid.x
        bx0, bx1 = cxm - need / 2, cxm + need / 2
        out = unary_union([out, box(bx0, y0, bx1, y0 + 8.0).buffer(3.0, quad_segs=8).intersection(
            box(bx0 - 4, y0, bx1 + 4, y0 + 20))])
    yb = y0 + 1.5
    out = out.intersection(box(x0 - 50, yb, x1 + 50, y1 + 50))
    out = Polygon(max(getattr(out, "geoms", [out]), key=lambda p: p.area).exterior).buffer(0)
    bx0, _, bx1, _ = out.intersection(box(x0 - 50, yb - 0.01, x1 + 50, yb + 0.5)).bounds
    zone = out.buffer(-rim, quad_segs=16)
    return dict(outline=out, print_zone=zone, image_box=(0.0, 0.0, Wmm, Hmm), base=(bx0, bx1, yb),
                close_mm=close, bridges=bridges, pieces=int(pieces), scale=mm_px, necks_ok=bool(necks_ok),
                min_width_ok=out.buffer(-1.0).geom_type == "Polygon")


# ================================================================== STEP 5: print + cut files
def render_print(rgba, plan, style="paper", dpi=DPI, bounds=None, birch=None):
    """The registered print as (RGBA PIL image covering `bounds` (default: the outline's bounds), white-ink
    mask PIL L). style 'paper': white fills the print zone; 'wood': white only under the ink.
    birch=(r,g,b): composite onto that colour instead (proofs / 3D textures); the result is then RGB."""
    from PIL import ImageDraw
    k = dpi / 25.4
    bx0, by0, bx1, by1 = bounds or plan["outline"].bounds
    W, H = int(round((bx1 - bx0) * k)), int(round((by1 - by0) * k))
    ix0, iy0, ix1, iy1 = plan["image_box"]
    iw, ih = max(1, int(round((ix1 - ix0) * k))), max(1, int(round((iy1 - iy0) * k)))
    art = Image.fromarray(rgba, "RGBA").resize((iw, ih), Image.LANCZOS)
    layer = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    layer.paste(art, (int(round((ix0 - bx0) * k)), int(round((by1 - iy1) * k))))
    zone = Image.new("L", (W, H), 0)
    zd = ImageDraw.Draw(zone)
    for p in getattr(plan["print_zone"], "geoms", [plan["print_zone"]]):
        zd.polygon([((x - bx0) * k, (by1 - y) * k) for x, y in p.exterior.coords], fill=255)
    la = np.asarray(layer).astype(np.float32) / 255.0
    z = np.asarray(zone).astype(np.float32) / 255.0
    a = la[..., 3] * z
    if style == "paper":
        rgb = 1.0 - a[..., None] * (1.0 - la[..., :3])            # ink over white paper
        white, alpha = z, z
    else:
        rgb = la[..., :3]
        white = (a > 0.35).astype(np.float32)
        alpha = a
    if birch is not None:
        b = np.array(birch, np.float32) / 255.0
        out = b * (1 - alpha[..., None]) + rgb * alpha[..., None]
        return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGB"), None
    out = np.dstack([np.clip(rgb, 0, 1), alpha])
    return (Image.fromarray((out * 255).astype(np.uint8), "RGBA"),
            Image.fromarray((white * 255).astype(np.uint8), "L"))


def cut_svg(geoms, bounds, path, colour="red"):
    bx0, by0, bx1, by1 = bounds
    W, H = bx1 - bx0, by1 - by0
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.3f}mm" height="{H:.3f}mm" '
                 f'viewBox="0 0 {W:.3f} {H:.3f}">\n')
        for g in geoms:
            for p in getattr(g, "geoms", [g]):
                for ring in [p.exterior] + list(p.interiors):
                    d = "M" + " L".join(f"{x - bx0:.3f},{by1 - y:.3f}" for x, y in ring.coords) + " Z"
                    fh.write(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="0.1"/>\n')
        fh.write("</svg>\n")


def write_files(rgba, plan, out_dir, name="drawing", style="paper", cut_shape=None, report=None):
    """Writes the registered print (RGBA + white channel), the cut SVG (cut_shape, default the outline: pass the
    outline + tab from the kit), a proof and placement.json. All share the origin = cut_shape bounds top-left."""
    os.makedirs(out_dir, exist_ok=True)
    cut = cut_shape if cut_shape is not None else plan["outline"]
    b = cut.bounds
    im, white = render_print(rgba, plan, style, DPI, bounds=b)
    im.save(os.path.join(out_dir, f"{name}_print_{DPI}dpi.png"), dpi=(DPI, DPI))
    white.save(os.path.join(out_dir, f"{name}_white_{DPI}dpi.png"), dpi=(DPI, DPI))
    cut_svg([cut], b, os.path.join(out_dir, f"{name}_cut.svg"))
    proof, _ = render_print(rgba, plan, style, 100, bounds=b, birch=(222, 196, 156))
    from PIL import ImageDraw
    d = ImageDraw.Draw(proof)
    k = 100 / 25.4
    d.line([((x - b[0]) * k, (b[3] - y) * k) for x, y in cut.exterior.coords], fill=(220, 0, 0), width=2)
    proof.save(os.path.join(out_dir, f"{name}_proof.png"))
    src_dpi = 25.4 / plan["scale"]
    meta = dict(report or {}, style=style, cut_bounds_mm=[round(v, 3) for v in b],
                image_box_mm=[round(v, 3) for v in plan["image_box"]], margin_mm=MARGIN, rim_mm=RIM,
                closing_radius_mm=plan["close_mm"], bridges=plan["bridges"], source_dpi_at_size=round(src_dpi),
                low_res_warning=src_dpi < 150, outline_one_piece=True, min_web_ok=plan["min_width_ok"],
                print_area_sqin=round(plan["print_zone"].area / 645.16, 2),
                files=[f"{name}_print_{DPI}dpi.png", f"{name}_white_{DPI}dpi.png", f"{name}_cut.svg"])
    with open(os.path.join(out_dir, f"{name}_placement.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=1)
    return meta


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("photo")
    ap.add_argument("out_dir")
    ap.add_argument("--width", type=float, default=200.0, help="drawing width in mm")
    ap.add_argument("--style", default="paper", choices=("paper", "wood"))
    a = ap.parse_args(argv)
    ex = extract(a.photo, os.path.join(a.out_dir, "cutout.png"))
    plan = plan_outline(ex["rgba"][..., 3].astype(np.float32) / 255.0, width_mm=a.width)
    meta = write_files(ex["rgba"], plan, a.out_dir, "drawing", a.style, report=ex["report"])
    print(json.dumps(meta, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
