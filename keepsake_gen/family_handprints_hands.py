"""Hand-drawn handprint outlines for kit_family_handprints.py (round 15 #206).

A right hand seen from above, palm down on paper (exactly what the customer photographs): thumb on the
LEFT, fingers up, wrist at the bottom. Drawn from a 2-D skeleton with real proportions:
  * palm: Catmull-Rom outline (wrist, thenar and hypothenar pads, knuckle line);
  * fingers: centre lines in 3 phalanges (bend at PIP and DIP), a width profile with joint bulges and a
    rounded, slightly flattened fingertip, splayed like a pressed-down print;
  * thumb: metacarpal + 2 phalanges from the carpal (CMC) joint, abducted ~40 deg, tip curving back up;
  * the web between fingers comes from a morphological closing (radius ~3.5 % of the hand), so every
    crotch is a smooth U and every finger gap is wider than the laser kerf.
Proportions per type (adult man / woman, child ~6 y, baby ~1 y) follow the anthropometric ratios:
finger / hand length, palm breadth / hand length, chubbier, shorter fingers for small children.

    hand(kind, length_mm, spread=1.0, seed=0) -> shapely Polygon, wrist crease on y = 0, middle fingertip at
    y = length_mm, centred on the middle finger axis. Also returns the palm centre (for the name).
"""
import math

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import r13_home as HM

# Ratios to hand length H (wrist crease -> middle fingertip).
#   palm: half breadth at the knuckles, wrist half width
#   fingers (index, middle, ring, little): length from the web line, base width, splay angle (deg, + = lean
#   toward the thumb), base height of the web line
#   thumb: length beyond the web, width, abduction angle
KINDS = {
    "man": dict(P=0.245, Wr=0.170, L=(0.375, 0.430, 0.405, 0.335), w=(0.098, 0.102, 0.096, 0.082),
                yb=(0.565, 0.570, 0.555, 0.500), ang=(12, 2, -9, -21), tip=0.80,
                T=(0.250, 0.132, 40), pad=0.030, curl=(2.5, 0.0, -2.0, -5.0)),
    "woman": dict(P=0.232, Wr=0.155, L=(0.380, 0.435, 0.410, 0.335), w=(0.090, 0.094, 0.088, 0.075),
                  yb=(0.560, 0.565, 0.550, 0.495), ang=(13, 2, -9, -22), tip=0.79,
                  T=(0.250, 0.122, 41), pad=0.026, curl=(2.0, 0.0, -2.0, -6.0)),
    "child": dict(P=0.262, Wr=0.190, L=(0.360, 0.415, 0.390, 0.310), w=(0.108, 0.112, 0.106, 0.094),
                  yb=(0.585, 0.590, 0.575, 0.525), ang=(13, 2, -9, -22), tip=0.86,
                  T=(0.245, 0.142, 40), pad=0.036, curl=(2.0, 0.0, -2.0, -4.0)),
    "baby": dict(P=0.285, Wr=0.215, L=(0.325, 0.375, 0.350, 0.285), w=(0.138, 0.142, 0.136, 0.120),
                 yb=(0.610, 0.615, 0.600, 0.555), ang=(15, 2, -10, -24), tip=0.92,
                 T=(0.235, 0.160, 38), pad=0.045, curl=(1.0, 0.0, -1.0, -3.0)),
}
WRIST_BELOW = 0.06      # how much forearm/wrist is kept below the crease (fraction of H)


def _dir(a):
    a = math.radians(a)
    return (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))   # up (+ = toward thumb), right normal


def digit(base, ang, L, w, tip=0.85, bends=(0.0, 0.0), segs=(0.45, 0.30), knuckle=0.035, flare=0.10):
    """One finger: base centre (x, y), angle (deg), length L from the web, base width w. Centre line in three
    phalanges (proximal segs[0], middle segs[1], distal rest), bending by bends at PIP / DIP.
    Returns a smooth closed outline that also reaches flare*L below the base (buried in the palm)."""
    bx, by = base
    s_pip, s_dip = segs[0] * L, (segs[0] + segs[1]) * L

    def centre(s):
        a = ang + (bends[0] if s > s_pip else 0) + (bends[1] if s > s_dip else 0)
        x, y = bx, by
        # walk the polyline
        pieces = [(min(s, s_pip), ang)]
        if s > s_pip:
            pieces.append((min(s, s_dip) - s_pip, ang + bends[0]))
        if s > s_dip:
            pieces.append((s - s_dip, ang + bends[0] + bends[1]))
        if s < 0:
            pieces = [(s, ang)]
        for ln, aa in pieces:
            u, _ = _dir(aa)
            x, y = x + u[0] * ln, y + u[1] * ln
        return (x, y), a

    hw0 = w / 2
    # half-width profile (s / L, factor): base, knuckle bulge at PIP, waist, DIP bulge, pad
    prof = [(-flare, 1.06), (0.0, 1.0), (0.22, 0.95), (segs[0] - 0.02, 0.93 + knuckle),
            (segs[0] + 0.08, 0.90), (segs[0] + segs[1] - 0.02, 0.86 + knuckle * 0.8),
            (segs[0] + segs[1] + 0.06, 0.84), (0.86, tip * 0.98)]
    r_tip = hw0 * tip
    s_cap = L - r_tip * 1.05
    prof = [(f, k) for f, k in prof if f * L < s_cap] + [(s_cap / L, tip)]
    right, left = [], []
    for f, k in prof:
        (x, y), a = centre(f * L)
        _, n = _dir(a)
        right.append((x + n[0] * hw0 * k, y + n[1] * hw0 * k))
        left.append((x - n[0] * hw0 * k, y - n[1] * hw0 * k))
    (cx, cy), a = centre(s_cap)
    u, n = _dir(a)
    cap = []
    for i in range(1, 12):
        t = math.pi * i / 12
        # flattened elliptical pad: across = r_tip, along = 1.05 r_tip
        px = math.cos(t) * r_tip
        py = math.sin(t) * r_tip * 1.22
        cap.append((cx + n[0] * px + u[0] * py, cy + n[1] * px + u[1] * py))
    pts = right + cap + left[::-1]
    return Polygon(HM.catmull_rom(pts, 6)).buffer(0)


def hand(kind="man", length=190.0, spread=1.0, mirror=False):
    """Handprint outline in mm. Wrist crease on y = 0, middle fingertip near y = length, x = 0 on the
    middle finger axis. Returns (outline, palm_centre (x, y), palm_box (w, h) for the name)."""
    k = KINDS[kind]
    P, Wr = k["P"], k["Wr"]
    pad = k["pad"]
    # finger base centres along the knuckle line, left (index) to right (little)
    ws = k["w"]
    gap = 0.010
    total = sum(ws) + 3 * gap
    x = -total / 2 - 0.012
    bases = []
    for i in range(4):
        bases.append((x + ws[i] / 2, k["yb"][i]))
        x += ws[i] + gap
    fingers = []
    for i in range(4):
        a = k["ang"][i] * spread
        c = k["curl"][i]
        fingers.append(digit(bases[i], a, k["L"][i], ws[i], k["tip"], bends=(c, c * 0.8)))
    # palm
    xl, xr = bases[0][0] - ws[0] / 2, bases[3][0] + ws[3] / 2
    palm_pts = [
        (-Wr * 0.92, -WRIST_BELOW), (-Wr * 0.97, -0.03), (-Wr - 0.01, 0.03),
        (-Wr - 0.04, 0.10), (xl - 0.03, 0.22), (xl - 0.012, 0.36), (xl - 0.002, 0.46), (xl + 0.005, bases[0][1] - 0.02),
        (bases[0][0], bases[0][1] + 0.01), (bases[1][0], bases[1][1] + 0.01), (bases[2][0], bases[2][1] + 0.005),
        (bases[3][0], bases[3][1] + 0.0), (xr + 0.004, bases[3][1] - 0.03),
        (xr + 0.012, 0.40), (xr + 0.020, 0.27) if kind != "baby" else (xr + 0.03, 0.27),
        (xr + 0.004, 0.14), (Wr + 0.012, 0.05), (Wr, -0.02), (Wr * 0.94, -WRIST_BELOW),
        (0.0, -WRIST_BELOW - 0.012),
    ]
    palm = Polygon(HM.catmull_rom(palm_pts, 8)).buffer(0)
    # thumb: carpal joint low on the radial side, metacarpal inside the thenar pad
    TL, Tw, Ta = k["T"]
    cmc = (-Wr + 0.05, 0.13)
    u, _ = _dir(Ta)
    meta = 0.20
    mcp = (cmc[0] + u[0] * meta, cmc[1] + u[1] * meta)
    thumb = digit(mcp, Ta, TL, Tw, min(1.0, k["tip"] + 0.04), bends=(-10, -8), segs=(0.52, 0.48), knuckle=0.02,
                  flare=0.2)
    # thenar eminence: the fleshy pad between the carpal joint and the thumb: the hull of the thumb's
    # proximal phalanx and a pad circle above the wrist, so the radial edge runs smoothly into the thumb
    from shapely.geometry import Point
    prox = thumb.intersection(Point(mcp).buffer(TL * 0.42))
    pad_c = Point(cmc[0] - 0.005, cmc[1] - 0.02).buffer(Tw * 0.55 + pad * 0.5)
    mid = ((cmc[0] + mcp[0]) / 2 - 0.035, (cmc[1] + mcp[1]) / 2 - 0.035)
    bulge = Point(mid).buffer(Tw * 0.62)
    thenar = unary_union([prox, pad_c, bulge, Point(xl + 0.03, 0.30).buffer(0.05)]).convex_hull
    g = unary_union([palm, thenar, thumb] + fingers)
    if g.geom_type != "Polygon":
        g = max(g.geoms, key=lambda q: q.area)
    # normalise: middle fingertip at y = length (the crease stays at 0)
    s = length / g.bounds[3]
    g = affinity.scale(g, s, s, origin=(0, 0))
    # webs: closing (in mm) makes each crotch a smooth U and leaves every finger gap >= 2 rc;
    # a light opening rounds any spike
    rc = max(1.25, 0.012 * length)
    g = g.buffer(rc, 24).buffer(-rc, 24)
    # soft wrist / thenar: a big closing below the thumb web only (fills the notch where the pad meets the
    # wrist), then an opening that rounds every convex corner (fingers are far wider than 2 x ro)
    from shapely.geometry import box as _box
    R = 0.06 * length
    low = g.buffer(R, 32).buffer(-R, 32).intersection(_box(-1e3, -1e3, 1e3, 0.30 * length))
    g = unary_union([g, low])
    ro = 0.022 * length
    g = g.buffer(-ro, 24).buffer(ro, 24)
    if g.geom_type != "Polygon":
        g = max(g.geoms, key=lambda q: q.area)
    g = Polygon(g.exterior)
    pc = (0.0 * s - 0.01 * s, 0.30 * s)
    pbox = ((xr - xl) * 0.80 * s, 0.24 * s)
    if mirror:
        g = affinity.scale(g, -1, 1, origin=(0, 0))
        pc = (-pc[0], pc[1])
    return g, pc, pbox


if __name__ == "__main__":
    import os
    import sys
    from PIL import Image, ImageDraw
    from geom import polys
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "_hands_test.png")
    S = 3.0
    specs = [("man", 190), ("woman", 178), ("child", 130), ("baby", 90)]
    im = Image.new("RGB", (int(sum(L * 0.9 for _, L in specs) * S + 200), int(240 * S)), "white")
    d = ImageDraw.Draw(im)
    x0 = 30
    for kind, L in specs:
        g, pc, pb = hand(kind, L)
        bx0, by0, bx1, by1 = g.bounds
        for p in polys(g):
            d.polygon([((x - bx0) * S + x0, (220 - y) * S) for x, y in p.exterior.coords], fill=(60, 90, 170),
                      outline="black")
        d.line([(x0, 220 * S), (x0 + (bx1 - bx0) * S, 220 * S)], fill="red")
        d.text((x0, 5), f"{kind} {L} mm: {bx1 - bx0:.0f} x {by1 - by0:.0f} incl wrist", fill="black")
        x0 += (bx1 - bx0) * S + 40
    im.save(out)
    print(out)
