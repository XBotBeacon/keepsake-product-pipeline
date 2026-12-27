"""Niche kit (2026-12, unity-ceremony alternatives / blended families): unity puzzle frame.

Concept: 09_Ideabook/image_queue/out/concept/unity-puzzle-frame/main.png
  A square walnut frame holding a big birch heart made of interlocking puzzle pieces, one family member's name
  engraved on each piece (ANA, LUIS, MIA, JONAH), and "THE REYES FAMILY" / "06.12.2027" engraved below the heart.

THREE laser parts, cost-designed first (Step 0 budget in 05_3D_Models/unity-puzzle-frame/BUILD_NOTES.md):
  back   Walnut 3.2 mm, 186 x 186 mm: the visible inner panel. Family name + date engraved below the heart.
  frame  Walnut 3.2 mm, 200 x 200 mm ring, 14 mm border: glued on the back by the customer. The 7 mm the back
         is inset hides under the frame (smaller back = less walnut and cut).
  heart  Birch 3 mm, ONE part: the heart outline plus open puzzle cut lines that split it into N interlocking
         pieces (2-8, default 4). Every shared edge is cut once, not twice. One name engraved on each piece.
At the ceremony each person sets their piece into the frame; afterwards the pieces are fixed with glue dots.

World: back of the back panel on the plane y = 0, front toward -Y, bottom edge at z = 0, mm; leans back on a shelf.
Frame coordinates (used for every part, and for personalization.json boxes): 0..200 x 0..200, origin bottom-left.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize, polylabel, unary_union
from shapely.prepared import prep

import geom as G
from builders import T, upright
from model import Part, Product
from products import product

SLUG = "unity-puzzle-frame"
NAMES = ["ANA", "LUIS", "MIA", "JONAH"]
FAMILY = "THE REYES FAMILY"
DATE = "06.12.2027"
BACK_MAT, FRAME_MAT, HEART_MAT = "walnut_3", "walnut_3", "birch_3"
S = 200.0                       # frame outer size (7.9 in square)
BORDER = 14.0                   # frame border width
INSET = 7.0                     # back panel inset under the frame
HEART_BOX = (30.0, 52.0, 170.0, 178.0)   # x0, y0, x1, y1 the heart is fitted into (frame coords)
FONT = "clean_bold"             # Outfit SemiBold (OFL): the concept's rounded bold sans
NAME_CAP, TEXT_CAP = 8.0, 8.5   # design cap heights (mm); names may shrink to 6.0 to fit small pieces
MIN_CAP, MIN_STROKE = 6.0, 2.0
FAMILY_Y, DATE_Y = 38.0, 22.0   # baselines
TEXT_MAX_W = 150.0
KNOB_R = 6.5                    # puzzle knob radius (largest), up to 4 pieces
KNOB_R_SMALL = 4.0              # 5-8 pieces
KNOB_OFF = (0.3, 0.7)
TOP_BIAS = 1.18                 # top row pieces a little bigger, so the cross seam sits near mid-heart (concept)
EDGE = 2.5                      # names stay this far from seams and edges
TILTS = (0, -25, 25, -40, 40)   # a name may tilt to fit a narrow piece (horizontal preferred)
TILT_PENALTY = 2.0              # mm of cap height a horizontal name is worth over a tilted one
ROWS = {2: [2], 3: [2, 1], 4: [2, 2], 5: [2, 2, 1], 6: [2, 2, 2], 7: [2, 2, 2, 1], 8: [2, 3, 2, 1]}
PRICE = 79
EXTRAS = (2.70, "wood-glue sachet, 8 glue dots, mini plate stand, 4 felt dots, organza bag for the pieces, "
                "flat kit mailer + card")
LEAN = 9.0


# ------------------------------------------------------------------ helpers
def chaikin(pts, n=2):
    for _ in range(n):
        new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        new.append(pts[-1])
        pts = new
    return pts


def min_stroke(geom, lo=0.3, hi=3.0):
    """Narrowest engraved stroke (mm): the largest 2r such that a morphological opening with radius r loses
    nothing but corner tips (< 0.6 mm^2 pieces)."""
    if geom is None or geom.is_empty:
        return 0.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    if not thin(hi):
        return 2 * hi
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


_STEM = {}


def bold(s, cap, tracking=0.6):
    """Text at `cap` (baseline at y = 0, centred on x = 0) thickened so every stroke is >= MIN_STROKE + 0.1."""
    if FONT not in _STEM:
        _STEM[FONT] = min_stroke(G.text("ANA LUIS MIA JONAH 0123456789.", FONT, 10.0)) / 10.0
    grow = max(0.0, (MIN_STROKE + 0.15 - _STEM[FONT] * cap) / 2)
    g = G.text(s, FONT, cap, 0.0, 0.0, "center", tracking + 2 * grow)
    if grow:
        g = g.buffer(grow, join_style="mitre", mitre_limit=2.0)
    return g


# ------------------------------------------------------------------ outlines
def frame_shape():
    return G.rrect(S, S, 2.5).difference(G.rrect(S - 2 * BORDER, S - 2 * BORDER, 1.0, BORDER, BORDER))


def back_shape():
    return G.rrect(S - 2 * INSET, S - 2 * INSET, 2.0, INSET, INSET)


def heart_shape():
    """Two round lobes, gently convex flanks, a softly rounded point (like the concept), exactly symmetric."""
    w, h_ratio, lobe = 100.0, 0.90, 0.27
    r = lobe * w
    a = w / 2 - r
    tip_y = -(w * h_ratio - r)
    cleft_y = math.sqrt(max(r * r - a * a, 0.0))
    a0 = math.radians(-32.0)
    tx, ty = a + r * math.cos(a0), r * math.sin(a0)
    tdx, tdy = math.sin(a0), -math.cos(a0)
    k = (ty - tip_y) * 0.50
    ctrl = (tx + tdx * k, ty + tdy * k)
    flank = [(2 * (1 - t) * t * ctrl[0] + t * t * tx, (1 - t) ** 2 * tip_y + 2 * (1 - t) * t * ctrl[1] + t * t * ty)
             for t in (i / 40 for i in range(41))]
    a1 = math.pi - math.asin(cleft_y / r)
    arc = [(a + r * math.cos(a0 + (a1 - a0) * i / 120), r * math.sin(a0 + (a1 - a0) * i / 120)) for i in range(1, 121)]
    right = flank + arc + [(0.0, cleft_y)]
    left = [(-x, y) for x, y in reversed(right[1:-1])]
    poly = Polygon(right + left).buffer(0)
    poly = poly.buffer(-1.5, quad_segs=16).buffer(1.5, quad_segs=16)
    poly = poly.buffer(1.5, quad_segs=16).buffer(-1.5, quad_segs=16)
    x0, y0, x1, y1 = HEART_BOX
    minx, miny, maxx, maxy = poly.bounds
    s = min((x1 - x0) / (maxx - minx), (y1 - y0) / (maxy - miny))
    poly = affinity.scale(poly, s, s, origin=(0, 0))
    minx, miny, maxx, maxy = poly.bounds
    return affinity.translate(poly, (x0 + x1) / 2 - (minx + maxx) / 2, y1 - maxy)


# ------------------------------------------------------------------ puzzle seams
def knob_edge(p0, p1, side, r=KNOB_R, at=0.5):
    """Straight seam p0 -> p1 with one classic puzzle knob in the middle on `side` (+1 left / -1 right)."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.dist(p0, p1)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    vx, vy = -uy * side, ux * side
    mx, my = x0 + (x1 - x0) * at, y0 + (y1 - y0) * at
    n = 0.60 * r                      # neck half-width (narrower than the knob, so it locks)
    dc = 1.12 * r                     # knob centre distance from the seam
    h = math.sqrt(r * r - n * n)
    cx, cy = mx + vx * dc, my + vy * dc
    A = (mx - ux * n, my - uy * n)
    B = (mx + ux * n, my + uy * n)
    Ap = (A[0] + vx * (dc - h), A[1] + vy * (dc - h))
    Bp = (B[0] + vx * (dc - h), B[1] + vy * (dc - h))
    ang = lambda p: math.atan2(p[1] - cy, p[0] - cx)
    a_s, a_e = ang(Ap), ang(Bp)
    # go round the far side of the circle (away from the seam)
    sweep = (a_e - a_s) % (2 * math.pi)
    far = math.atan2(vy, vx)
    mid_ok = ((far - a_s) % (2 * math.pi)) < sweep
    if not mid_ok:
        sweep -= 2 * math.pi
    arc = [(cx + r * math.cos(a_s + sweep * i / 36), cy + r * math.sin(a_s + sweep * i / 36)) for i in range(37)]
    pts = [p0, A, (A[0] + vx * (dc - h) * 0.35, A[1] + vy * (dc - h) * 0.35)] + arc + \
          [(B[0] + vx * (dc - h) * 0.35, B[1] + vy * (dc - h) * 0.35), B, p1]
    return chaikin(pts, 2)


def safe_knob(p0, p1, side, r, pref, h):
    """knob_edge at the preferred position, moved along the edge (or flipped) until the knob keeps >= 3 mm of
    birch to the heart's outer edge; a plain straight seam if nothing fits."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.dist(p0, p1)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    for sd in (side, -side):
        for at in (pref, 0.5, 0.42, 0.58, 0.35, 0.65):
            mx, my = x0 + (x1 - x0) * at, y0 + (y1 - y0) * at
            cx, cy = mx - uy * sd * 1.12 * r, my + ux * sd * 1.12 * r
            if Point(cx, cy).buffer(r + 3.0).within(h):
                return knob_edge(p0, p1, sd, r, at)
    return [p0, p1]


def knob_at(n, k):
    """Where the knob sits along its edge: mid-edge for up to 4 pieces (concept); for more pieces alternately at
    30% / 70%, so knobs don't bite into the middle of a small piece where its name goes."""
    return 0.5 if n <= 4 else KNOB_OFF[k % 2]


def knob_r(length, n=4):
    """Knob radius for a seam segment: KNOB_R on long edges, smaller on short ones, none below 4.4 x 4 mm."""
    r = min(KNOB_R if n <= 4 else KNOB_R_SMALL, 0.15 * length)
    return r if r >= 4.0 and length > 4.4 * r else 0.0


def _area_below(h, y):
    x0, y0, x1, y1 = h.bounds
    return h.intersection(box(x0 - 1, y0 - 1, x1 + 1, y)).area


def _bisect(f, lo, hi, target, it=40):
    for _ in range(it):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) < target else (lo, m)
    return (lo + hi) / 2


def _span(h, y=None, x=None):
    """In-heart extent of a horizontal (y) or vertical (x) line: (min, max)."""
    x0, y0, x1, y1 = h.bounds
    ln = LineString([(x0 - 5, y), (x1 + 5, y)]) if y is not None else LineString([(x, y0 - 5), (x, y1 + 5)])
    seg = ln.intersection(h)
    b = seg.bounds
    return (b[0], b[2]) if y is not None else (b[1], b[3])


def seams(n):
    """Open cut lines splitting the heart into n pieces (rows from ROWS, equal-area pieces)."""
    if n not in ROWS:
        raise ValueError(f"{n} pieces: the heart takes 2 to 8 names")
    h = heart_shape()
    hx0, hy0, hx1, hy1 = h.bounds
    total = h.area
    rows = ROWS[n]
    # horizontal seam levels, bottom up
    wts = [c * (TOP_BIAS if i == 0 and len(rows) > 1 else 1.0) for i, c in enumerate(rows)]
    ys, acc = [], 0.0
    for wv in reversed(wts[1:]):
        acc += wv
        ys.append(_bisect(lambda y: _area_below(h, y), hy0, hy1, total * acc / sum(wts)))
    bands = list(zip([hy0] + ys, ys + [hy1]))[::-1]          # top band first, matches rows
    lines, side = [], 1
    vx_by_band = []
    for (ya, yb), c in zip(bands, rows):
        band = h.intersection(box(hx0 - 1, ya, hx1 + 1, yb))
        xs = []
        for k in range(1, c):
            xs.append(_bisect(lambda x: band.intersection(box(hx0 - 1, ya - 1, x, yb + 1)).area,
                              hx0, hx1, band.area * k / c))
        vx_by_band.append(xs)
        for x in xs:
            lo, hi = _span(h, x=x)
            lo, hi = max(lo, ya), min(hi, yb)
            ext_lo = lo - (0.4 if lo > hy0 + 1 and abs(lo - ya) < 1e-6 else 0.4)
            ext_hi = hi + 0.4
            r = knob_r(hi - lo, n)
            if r:
                pts = safe_knob((x, ext_lo), (x, ext_hi), side, r, knob_at(n, len(lines)), h)
            else:
                pts = [(x, ext_lo), (x, ext_hi)]
            side = -side
            lines.append(LineString(pts))
    for i, y in enumerate(sorted(ys, reverse=True)):
        lo, hi = _span(h, y=y)
        brk = sorted([lo, hi] + vx_by_band[i] + vx_by_band[i + 1])
        pts = [(lo - 0.4, y)]
        for a, b in zip(brk, brk[1:]):
            r = knob_r(b - a, n)
            if r:
                seg = safe_knob((a, y), (b, y), side, r, knob_at(n, len(lines) + len(pts)), h)
                side = -side
                pts += seg[1:]
            else:
                pts.append((b, y))
        pts[-1] = (hi + 0.4, y)
        lines.append(LineString(pts))
    hb = h.buffer(0.3)
    out = []
    for ln in lines:
        cl = ln.intersection(hb)
        if cl.geom_type != "LineString":
            cl = max(getattr(cl, "geoms", [cl]), key=lambda g: g.length)
        out.append(cl)
    return out


def pieces(n):
    h = heart_shape()
    cuts = seams(n)
    polys = [p for p in polygonize(unary_union([h.exterior] + cuts)) if h.buffer(0.01).contains(p) and p.area > 50]
    if len(polys) != n:
        raise ValueError(f"heart split into {len(polys)} pieces, expected {n}")
    # reading order: top row first, then left to right
    rows, y = [], None
    for p in sorted(polys, key=lambda p: -p.centroid.y):
        if y is None or abs(p.centroid.y - y) > 12:
            rows.append([])
            y = p.centroid.y
        rows[-1].append(p)
    return [p for r in rows for p in sorted(r, key=lambda q: q.centroid.x)]


# ------------------------------------------------------------------ engraving
def place_name(piece, name, cap=NAME_CAP):
    """Largest cap (<= cap, >= MIN_CAP) at which the name fits inside the piece, kept EDGE mm off every cut."""
    region = piece.buffer(-EDGE)
    if region.is_empty:
        raise ValueError(f"piece for {name} is too small")
    pr = prep(region)
    c0 = polylabel(max(G.polys(region), key=lambda p: p.area), tolerance=0.3)
    minx, miny, maxx, maxy = region.bounds
    cands = [(x, y) for x in [minx + i * 1.5 for i in range(int((maxx - minx) / 1.5) + 1)]
             for y in [miny + j * 1.5 for j in range(int((maxy - miny) / 1.5) + 1)]]
    cands.sort(key=lambda p: (p[0] - c0.x) ** 2 + (p[1] - c0.y) ** 2)
    best = None                         # (score, geometry, cap): a tilted name costs TILT_PENALTY mm of cap
    c = cap
    while c >= MIN_CAP - 1e-6:
        if best and c + 1e-6 < best[0]:
            break
        g0 = bold(name, c)
        b = g0.bounds
        g0 = affinity.translate(g0, -(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)
        for ang in TILTS:
            score = c - (TILT_PENALTY if ang else 0.0)
            if best and score <= best[0]:
                continue
            g = affinity.rotate(g0, ang, origin=(0, 0)) if ang else g0
            for (x, y) in cands[:1200]:
                t = affinity.translate(g, x, y)
                if pr.contains(t):
                    best = (score, t, c)
                    break
        c -= 0.25
    if best:
        return best[1], best[2]
    raise ValueError(f"name {name!r} does not fit its puzzle piece at {MIN_CAP} mm letters - shorten it")


def heart_engraving(names):
    ps = pieces(len(names))
    out, caps = [], []
    for p, nm in zip(ps, names):
        g, c = place_name(p, nm)
        out.append(g)
        caps.append(c)
    return unary_union(out), caps


def back_engraving(family=FAMILY, date=DATE):
    out = []
    for s, y in ((family, FAMILY_Y), (date, DATE_Y)):
        cap = TEXT_CAP
        g = bold(s, cap, tracking=0.5)
        w = g.bounds[2] - g.bounds[0]
        if w > TEXT_MAX_W:
            cap = TEXT_CAP * TEXT_MAX_W / w
            if cap < MIN_CAP:
                raise ValueError(f"{s!r} is too long for the frame at {MIN_CAP} mm letters")
            g = bold(s, cap, tracking=0.5)
        b = g.bounds
        out.append(affinity.translate(g, S / 2 - (b[0] + b[2]) / 2, y))
    return unary_union(out)


# ------------------------------------------------------------------ product
NOTES_HEAD = """Niche kit (2026-12): unity-ceremony puzzle for blended families. Concept: image_queue/out/concept/unity-puzzle-frame/main.png.

Cost-designed BEFORE modelling (Step 0 budget in BUILD_NOTES.md): at the $65 niche median no 4/5 design fits (fabrication budget $27.6 vs ~$32 for the leanest walnut frame + back + heart). The kit is therefore 200 mm square (the spec said ~300; 250 mm costs ~$49 and would need ~$111) and priced at $79, 22% above the median and inside the +25% ceiling.

Simplifications for cost: one birch heart part whose puzzle seams are OPEN cut lines (each shared edge cut once, not twice), a back panel inset 7 mm under the frame (less walnut, shorter cut), engraving only for the names, family name and date (no engraved border or moulding lines), 3 parts in total, one vendor.

Vendor split: ONE Ponoko order (solid walnut 3.2 mm back + frame; birch ply 3 mm heart cut + engrave in the same order, so there is a single vendor and a single minimum). Pololu has no walnut, so splitting the birch heart to Pololu would add a second vendor minimum for no saving.

Order option: 2-8 names (default 4). More pieces = more seam cut length and more engraved names. Batch-10 margin at $79: 2 names 55.2%, 3 53.6%, 4 51.8%, 5 50.1%, 6 47.8%, 7 46.5%, 8 44.2%. 50% needs $83 / $85 / $89 for 6 / 7 / 8 names: suggested +$10 option for 6-8 names. Name length limits per piece count are in personalization.json.

Test cut: one heart, to check the knobs hold with the kerf (0.18-0.25 mm). If loose, raise KNOB_R by 0.3 mm.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Order files (names, family, date) | `personalize.py --csv` | Automatic; any name that doesn't fit its piece at 6 mm letters goes to NEEDS_REVIEW.csv |
| Cut + engrave the 3 parts, pack them flat with the glue sachet, glue dots, felt dots, plate stand and card | Fabricator (Ponoko) | Parts come off the laser finished; the heart pieces drop free of the birch sheet, bag them together |
| Ship | Fabricator | Flat kit mailer |
| Glue the frame on the back; place the pieces at the ceremony; fix them with the glue dots | Customer | 10 minutes, no tools |
| Andrew | none | Hardware is a fixed pack the fabricator keeps in stock (or drop-shipped to them in bulk) |
"""


@product
def unity_puzzle_frame(names=None, family=FAMILY, date=DATE):
    names = [s.strip().upper() for s in (names or NAMES) if s and s.strip()]
    tb, tf, th = T(BACK_MAT), T(FRAME_MAT), T(HEART_MAT)
    heart_eng, caps = heart_engraving(names)
    back = Part("back", BACK_MAT, back_shape(), engrave=back_engraving(family, date),
                poses=[upright(-S / 2, 0.0, 0.0)],
                note=f"Walnut 3.2 mm, {S - 2 * INSET:.0f} mm square: \"{family}\" / \"{date}\" engraved below the heart.")
    frame = Part("frame", FRAME_MAT, frame_shape(), poses=[upright(-S / 2, -tb, 0.0)],
                 note=f"Walnut 3.2 mm frame ring, {S:.0f} mm square, {BORDER:.0f} mm border. Cut only.")
    heart = Part("heart", HEART_MAT, heart_shape(), engrave=heart_eng, open_cuts=seams(len(names)),
                 poses=[upright(-S / 2, -tb, 0.0)],
                 note=f"Birch 3 mm heart; the open blue lines are single cuts that split it into {len(names)} "
                      f"interlocking pieces. One name engraved on each piece ({', '.join(names)}).")
    hb = heart_shape().bounds
    summary = (f"Unity puzzle frame, {S:.0f} x {S:.0f} x {tb + tf:.1f} mm ({S / 25.4:.1f} in square): a walnut frame and "
               f"panel holding a {hb[2] - hb[0]:.0f} mm birch heart cut into {len(names)} interlocking puzzle pieces, one "
               f"name on each ({', '.join(names)}), with \"{family}\" / \"{date}\" engraved below.")
    prod = Product(
        SLUG, "Unity Ceremony Puzzle Frame", PRICE, "wedding", summary, [back, frame, heart],
        camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["1 x wood glue sachet (5 ml)",
                  "8 x clear removable glue dots (to fix the pieces after the ceremony)",
                  "1 x mini plate stand (for table display; the frame also leans on a shelf)",
                  "4 x clear felt / bumper dots for the back corners",
                  "1 x small organza bag for the heart pieces"],
        assembly=[
            "Lay the walnut back panel face up. Spread a thin line of wood glue around the back of the walnut frame, "
            "about 5 mm in from the outer edge, and lay it on the panel so the panel shows evenly through the window. "
            "Press, wipe any squeeze-out and leave it under a book for an hour.",
            "Stick a felt dot on each back corner.",
            "Before the ceremony, give each family member the piece with their name.",
            "At the ceremony, the couple places the first two pieces in the frame, then each child adds theirs until "
            "the heart is complete.",
            "Afterwards, lift each piece, put one or two glue dots on its back and press it back in place. "
            "Display it on the plate stand or lean it on a shelf.",
        ],
        sample_text=" / ".join(names) + f" / {family} / {date}",
        personalization="NAMES: 2-8 names, one per puzzle piece (up to 10 letters; long names shrink to 6 mm letters "
                        "and are flagged if they still don't fit). FAMILY (up to 22 characters) and DATE.",
    )
    prod._hw_cost = EXTRAS[0]
    prod._max_mm = S
    prod._name_caps = caps
    prod.process_notes = NOTES_HEAD + "\n" + TOUCH
    return prod
