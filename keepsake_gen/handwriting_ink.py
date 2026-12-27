"""Helper for kit_handwriting_keepsake.py (round 16, #210): handwriting as engraving geometry.

Two inputs, one output (a shapely geometry in mm, ready to fill-engrave):

* draw_note(lines, ...)  - the SAMPLE handwriting when there is no customer photo. It is not a font:
      1. the words are laid out with the open-licence Sacramento script (geom.FONTS["script_fine"]), each word
         with its own size, tilt and baseline offset, each line with its own drift and indent;
      2. the layout is rasterised and thinned to a 1-px centre line (Zhang-Suen), i.e. the path a pen took;
      3. that centre line is bent by a smooth random warp field (no two letters alike) and re-inked with a round
         felt-pen nib whose width follows "pressure": heavier on the slanted downstrokes, lighter on the
         upstrokes, a slow random swell along the line and a small ink blot where the pen lands or lifts;
      4. the ink is vectorised with sub-pixel marching squares (contourpy) and smoothed.
* trace_note(png, ...)   - the CUSTOMER's photo/scan of a card, recipe or letter: paper-flattened, thresholded
      (Otsu), specks dropped, scaled to the note's true size, then contoured the same way. If the thinnest
      strokes are below the minimum engraved width they are thickened (dilated) until they pass.

Both run the same min-stroke check (morphological opening with a disc of the minimum width; the share of ink
lost must stay under 2 %). Pure numpy / scipy / PIL / contourpy / shapely: runs in the normal python.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy import ndimage as ndi
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G

PX_MM = 14.0            # working raster resolution (px per mm)


# ------------------------------------------------------------------ raster <-> vector
def rasterize(g, px_mm=PX_MM, pad=4.0):
    """Shapely geometry (mm) -> boolean mask, plus (x0, y_top) of the raster's top-left corner in mm."""
    x0, y0, x1, y1 = g.bounds
    x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
    W, H = int(math.ceil((x1 - x0) * px_mm)), int(math.ceil((y1 - y0) * px_mm))
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)

    def tr(cs):
        return [((x - x0) * px_mm, (y1 - y) * px_mm) for x, y in cs]
    for p in G.polys(g):
        d.polygon(tr(p.exterior.coords), fill=255)
        for r in p.interiors:
            d.polygon(tr(r.coords), fill=0)
    return np.asarray(im) > 127, (x0, y1)


def vectorize(mask, origin, px_mm=PX_MM, blur=0.9, simplify=0.03, min_area=0.4):
    """Boolean mask -> shapely polygons (mm), sub-pixel marching squares on a lightly blurred mask."""
    import contourpy
    z = ndi.gaussian_filter(mask.astype(np.float32), blur)
    z = np.pad(z, 2)
    gen = contourpy.contour_generator(z=z, fill_type=contourpy.FillType.OuterOffset)
    filled, offsets = gen.filled(0.5, 10.0)
    x0, ytop = origin
    polys = []
    for pts, offs in zip(filled, offsets):
        rings = []
        for a, b in zip(offs[:-1], offs[1:]):
            r = pts[a:b]
            rings.append([(x0 + (c - 2) / px_mm, ytop - (rr - 2) / px_mm) for c, rr in r])
        if not rings or len(rings[0]) < 4:
            continue
        p = Polygon(rings[0], [h for h in rings[1:] if len(h) >= 4]).buffer(0)
        polys.append(p)
    g = unary_union(polys)
    if simplify:
        g = g.simplify(simplify, preserve_topology=True)
    return unary_union([p for p in G.polys(g) if p.area >= min_area])


# ------------------------------------------------------------------ thinning
def thin(mask):
    """Zhang-Suen thinning (vectorised numpy): boolean mask -> 1-px skeleton."""
    img = np.pad(mask.astype(np.uint8), 1)
    changed = True
    while changed:
        changed = False
        for step in (0, 1):
            P = img
            p2 = P[:-2, 1:-1]; p3 = P[:-2, 2:]; p4 = P[1:-1, 2:]; p5 = P[2:, 2:]
            p6 = P[2:, 1:-1]; p7 = P[2:, :-2]; p8 = P[1:-1, :-2]; p9 = P[:-2, :-2]
            c = P[1:-1, 1:-1]
            nb = [p2, p3, p4, p5, p6, p7, p8, p9]
            B = sum(n.astype(np.int16) for n in nb)
            seq = nb + [p2]
            A = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.int16) for i in range(8))
            if step == 0:
                m1 = (p2 * p4 * p6) == 0
                m2 = (p4 * p6 * p8) == 0
            else:
                m1 = (p2 * p4 * p8) == 0
                m2 = (p2 * p6 * p8) == 0
            rm = (c == 1) & (B >= 2) & (B <= 6) & (A == 1) & m1 & m2
            if rm.any():
                changed = True
                img[1:-1, 1:-1][rm] = 0
    return img[1:-1, 1:-1].astype(bool)


def _smooth_noise(shape, scale_px, rng):
    """Smooth random field in [-1, 1] with correlation length ~scale_px."""
    h, w = shape
    k = max(scale_px, 1.0)
    sh = (int(h / k) + 4, int(w / k) + 4)
    n = ndi.gaussian_filter(rng.standard_normal(sh), 1.0)
    n = ndi.zoom(n, (h / (sh[0] - 3), w / (sh[1] - 3)), order=3)[:h, :w]
    if n.shape != (h, w):
        n = np.pad(n, ((0, h - n.shape[0]), (0, w - n.shape[1])), mode="edge")
    return n / (np.abs(n).max() + 1e-9)


# ------------------------------------------------------------------ sample handwriting
def _word_geom(word, font, cap):
    """A word in `font` at cap height `cap` (mm), baseline y = 0, left x = 0; returns (geom, advance)."""
    g = G.text(word, font, cap, 0, 0, "left")
    f = G._font(font)
    sc = cap / G._cap_height(font)
    adv = sum(G._glyph_geom(font, ch)[1] for ch in word) * sc
    return g, adv


def layout(lines, cap=17.0, font="script_fine", lead=None, seed=7, indents=None, word_gap=0.36):
    """Hand-placed layout: per-word size / tilt / baseline jitter, per-line drift and indent.
    Returns the union in mm, top line baseline at y = 0 (lines go down)."""
    rng = np.random.default_rng(seed)
    lead = lead or cap * 1.32
    out = []
    for li, line in enumerate(lines):
        x = (indents[li] if indents and li < len(indents) else 0.0) * cap
        y = -li * lead + rng.normal(0, 0.05) * cap
        slope = math.radians(rng.normal(-0.6, 0.7))            # each line drifts a little
        for wi, word in enumerate(line.split(" ")):
            if not word:
                continue
            s = 1.0 + rng.normal(0, 0.035)
            g, adv = _word_geom(word, font, cap * s)
            g = affinity.rotate(g, rng.normal(0, 1.4), origin=(0, 0))
            g = affinity.skew(g, rng.normal(0, 3.0), 0, origin=(0, 0))
            by = y + math.tan(slope) * x + rng.normal(0, 0.035) * cap
            g = affinity.translate(g, x, by)
            out.append(g)
            # next word starts a pen-lift after this word's ink (exit swashes differ per letter)
            x = max(x + adv, g.bounds[2]) + cap * (word_gap + rng.normal(0, 0.04))
    return unary_union(out)


def pen_ink(base, px_mm=PX_MM, w_min=0.9, w_max=2.1, slant_deg=72.0, warp_mm=0.9, warp_scale_mm=5.5,
            seed=11, blot=1.08):
    """Re-ink the centre line of `base` (mm geometry) with a pressure-varying round nib.
    Returns (ink mask, origin)."""
    rng = np.random.default_rng(seed)
    mask, (x0, ytop) = rasterize(base, px_mm, pad=6.0)
    skel = thin(mask)
    H, W = mask.shape
    # stroke direction from the structure tensor of the glyph mask
    m = ndi.gaussian_filter(mask.astype(np.float32), 0.6 * px_mm * 0.5)
    gy, gx = np.gradient(m)
    sig = 0.9 * px_mm
    jxx = ndi.gaussian_filter(gx * gx, sig)
    jyy = ndi.gaussian_filter(gy * gy, sig)
    jxy = ndi.gaussian_filter(gx * gy, sig)
    # dominant eigenvector = across-stroke normal; stroke direction is perpendicular to it
    theta = 0.5 * np.arctan2(2 * jxy, jxx - jyy)          # normal angle (image coords, y down)
    tx, ty = -np.sin(theta), np.cos(theta)
    a = math.radians(slant_deg)                             # slanted downstroke axis (y down in image)
    sx, sy = math.cos(a), -math.sin(a)
    vert = np.abs(tx * sx + ty * sy) ** 2.0                 # 1 on the slanted downstrokes
    swell = _smooth_noise((H, W), 9.0 * px_mm, rng)         # slow pressure swell along the writing
    press = np.clip(0.78 * vert + 0.30 * (swell * 0.5 + 0.5) - 0.04, 0, 1)
    wmap = w_min + (w_max - w_min) * press
    # smooth warp field: every letter a little different
    dx = _smooth_noise((H, W), warp_scale_mm * px_mm, rng) * warp_mm * px_mm
    dy = _smooth_noise((H, W), warp_scale_mm * px_mm, rng) * warp_mm * px_mm
    # a faint hand tremor on top: long straight bars (t-crossings, the dash) are never ruler-straight
    dx += _smooth_noise((H, W), 1.8 * px_mm, rng) * 0.12 * px_mm
    dy += _smooth_noise((H, W), 1.8 * px_mm, rng) * 0.12 * px_mm
    ys, xs = np.nonzero(skel)
    # endpoints: where the pen lands or lifts (one skeleton neighbour)
    nbc = ndi.convolve(skel.astype(np.uint8), np.ones((3, 3), np.uint8), mode="constant") - 1
    ends = skel & (nbc == 1)
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    # smooth the width along the line so the nib does not flicker
    wsm = ndi.gaussian_filter(np.where(skel, wmap, 0.0), 1.2 * px_mm)
    wn = ndi.gaussian_filter(skel.astype(np.float32), 1.2 * px_mm)
    wline = np.where(wn > 1e-6, wsm / np.maximum(wn, 1e-6), wmap)
    for y, x in zip(ys, xs):
        r = 0.5 * max(wline[y, x], w_min) * px_mm
        if ends[y, x]:
            r *= blot
        cx, cy = x + dx[y, x], y + dy[y, x]
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    return np.asarray(im) > 127, (x0, ytop)


def draw_note(lines, cap=17.0, seed=7, indents=None, w_min=0.9, w_max=2.1, px_mm=PX_MM):
    """The sample note as engraving geometry (mm), top-left of its bounds at (0, 0) for the caller to place."""
    lines = [ln.replace("—", "–") for ln in lines]   # a hand-drawn dash is short
    base = layout(lines, cap=cap, seed=seed, indents=indents)
    ink, org = pen_ink(base, px_mm, w_min=w_min, w_max=w_max, seed=seed + 4)
    g = vectorize(ink, org, px_mm)
    return g, ink


# ------------------------------------------------------------------ customer photo / scan
def _otsu(v):
    hist, edges = np.histogram(v, 256, (0, 1))
    p = hist / max(hist.sum(), 1)
    w = np.cumsum(p)
    mu = np.cumsum(p * (edges[:-1] + edges[1:]) / 2)
    mt = mu[-1]
    sb = (mt * w - mu) ** 2 / np.maximum(w * (1 - w), 1e-12)
    return edges[int(np.nanargmax(sb))]


def trace_note(png, width_mm=150.0, min_w=0.8, px_mm=PX_MM, threshold=None, speck_mm2=0.6):
    """Customer photo/scan of handwriting -> (geometry in mm, report). Dark ink on light paper.
    The paper's uneven light is divided out first (large blur = paper colour), then Otsu thresholding,
    cropping to the ink, scaling to `width_mm`, dropping specks, and thickening until the min-stroke check
    passes."""
    im = ImageOps.exif_transpose(Image.open(png)).convert("L")
    a = np.asarray(im, np.float32) / 255.0
    paper = ndi.maximum_filter(ndi.gaussian_filter(a, 3), size=max(15, a.shape[1] // 40))
    paper = ndi.gaussian_filter(paper, max(a.shape) / 60)
    flat = np.clip(a / np.maximum(paper, 1e-3), 0, 1)
    t = threshold if threshold is not None else min(_otsu(flat), 0.82)
    ink = flat < t
    # keep the writing, not the table: drop dark regions that touch the photo's edge or are huge
    lab, n = ndi.label(ink)
    if n:
        edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        sizes = ndi.sum(ink, lab, range(1, n + 1))
        bad = set(int(e) for e in edge if e) | set(int(i + 1) for i in np.nonzero(sizes > 0.04 * ink.size)[0])
        if bad:
            ink &= ~np.isin(lab, list(bad))
    ys, xs = np.nonzero(ink)
    if not len(xs):
        raise ValueError("no ink found in " + png)
    lo_x, hi_x = np.percentile(xs, [0.2, 99.8]).astype(int)
    lo_y, hi_y = np.percentile(ys, [0.2, 99.8]).astype(int)
    ink = ink[max(lo_y - 4, 0):hi_y + 5, max(lo_x - 4, 0):hi_x + 5]
    src_px_mm = ink.shape[1] / width_mm
    # resample to the working resolution at true size
    z = ndi.zoom(ink.astype(np.float32), px_mm / src_px_mm, order=1) > 0.5
    lab, n = ndi.label(z)
    if n:
        sizes = ndi.sum(z, lab, range(1, n + 1))
        keep = np.isin(lab, 1 + np.nonzero(sizes >= speck_mm2 * px_mm * px_mm)[0])
        z = keep
    grow = 0
    for _ in range(12):
        if stroke_loss(z, min_w, px_mm) <= 0.02:
            break
        z = ndi.binary_dilation(z, iterations=1)
        grow += 1
    z = np.pad(z, 8)
    g = vectorize(z, (0.0, 0.0), px_mm)
    rep = {"source": os.path.basename(png), "threshold": round(float(t), 3),
           "source_dpi_at_size": round(src_px_mm * 25.4), "thickened_mm": round(2 * grow / px_mm, 2),
           "stroke_loss": round(stroke_loss(z, min_w, px_mm), 4)}
    return g, rep


# ------------------------------------------------------------------ the min-stroke check
def _disc(r_px):
    r = int(math.ceil(r_px))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return (xx * xx + yy * yy) <= r_px * r_px


def stroke_loss(mask, min_w, px_mm=PX_MM):
    """Share of ink that a disc of diameter min_w cannot reach (morphological opening): ~0 when every stroke
    is at least min_w wide."""
    if not mask.any():
        return 1.0
    op = ndi.binary_opening(mask, structure=_disc(min_w * px_mm / 2))
    return float((mask & ~op).sum()) / float(mask.sum())


def geom_stroke_loss(g, min_w, px_mm=PX_MM):
    m, _ = rasterize(g, px_mm, pad=2.0)
    return stroke_loss(m, min_w, px_mm)
