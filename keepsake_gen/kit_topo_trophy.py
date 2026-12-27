"""Kit: topographic race trophy (concept round1 #5, `05-topo-trophy.png`).
REBUILD 2026-10-28 (old module: _replaced/kit_topo_trophy_pre_rebuild.py).

What the concept shows, and how this kit makes it:
  * A stepped mountain of contour layers with pale terraces and dark cliffs.
    Every contour band = one walnut sheet (6.4 mm, dark cliff) under one birch
    sheet (6 mm, pale terrace) with the identical outline, so the stack reads as
    walnut/pale stripes with pale tops - from wood contrast alone, no stain, no
    coloured plastic.
  * Organic contours: cut from a smooth height field (domain-warped pyramid with
    radial spurs, ridged-noise crags, a front-right gully and a west valley) at
    14 evenly spaced heights with contourpy, then laser-cleaned (>= 2 mm webs).
    A real course can replace it with a DEM (SOURCE = dict(kind="dem", path=...)).
  * The hero: a clear 6 mm acrylic trail ribbon that winds up the front face in
    S-bends from a low front terrace to the summit. It is one flat part lying on
    the slope plane, resting on the terrace nosings, and held by vertical brass
    trail-marker posts that stand in holes in the terraces, pass through slots in
    the ribbon's pads and stand proud above it (the brass posts of the concept).
    The front face under the ribbon is shaped as an even ramp so the ribbon sits
    close to the terraces all the way up.
  * Plinth: finger-jointed walnut box engraved in one line
    "RED ROCK TRAIL 50K — 2026 FINISHER".

World axes: X right, -Y toward the viewer, Z up, mm. Plinth centred on the origin.
"""
import math

import contourpy
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import polylabel, unary_union

import geom as G
from builders import finger_box, flat
from model import MATERIALS, Component, Part, Pose, Product
from products import product

# ---------------------------------------------------------------- parameters
SLUG = "topo-trophy"
TXT = "RED ROCK TRAIL 50K — 2026 FINISHER"   # exact text from round1/PROMPT.md

DARK, PALE = "walnut_6", "birch_6"           # Ponoko solid walnut 6.4 / Pololu Baltic birch 6
T_DARK, T_PALE = MATERIALS[DARK]["t"], MATERIALS[PALE]["t"]
BAND_T = T_DARK + T_PALE                      # 12.4 mm per contour band
N_BANDS = 9                                  # mountain bands (the birch lid is the base terrace)
PLAN_S = 0.66                                 # plan scale of the design-space terrain (1.0 = 222 x 182)
RIB = "acrylic_clear_6"                       # Pololu clear cast acrylic 6 mm
RIB_T = MATERIALS[RIB]["t"]
PL_MAT = "walnut_3"                           # visible plinth walls (3.2 mm: lighter, cheaper base)
PL_T = MATERIALS[PL_MAT]["t"]
HID = "birch_3"                               # hidden plinth bottom / pale lid top

BX, BY = 111.0, 91.0                          # design-space half-sizes of the terrain
BASE_INSET = 4.0
WX, WY = BX * PLAN_S, BY * PLAN_S             # world half-sizes of the base terrace
PL_L, PL_W = 2 * (WX + BASE_INSET), 2 * (WY + BASE_INSET)
PL_H = 46.0                                   # plinth walls; the birch lid adds one sheet
Z_LID_TOP = PL_H + MATERIALS[HID]["t"]                     # the mountain starts here
Z_SUMMIT = Z_LID_TOP + N_BANDS * BAND_T
LEVEL = 161.2 / N_BANDS                       # height-field step between bands

XS, YS = 4.0, 34.0                            # summit (plan), behind centre like the concept
HPK = 190.0                                   # height-field peak (mm above the lid)

DOWEL_D, DOWEL_HOLE = 3.175, 3.3              # hidden 1/8 in brass alignment dowels
POST_D, POST_HOLE = 3.97, 4.15                # 5/32 in brass trail-marker posts (snug; glue)
POST_CAP = 7.0                                # post stands this far above the ribbon top
RIB_W = 9.0                                  # ribbon width
PAD = 2.2                                     # acrylic web around each post slot
N_POSTS = 8
WEB = 2.0
SMOOTH_R = 2.2
SNAP = 1.0
MIN_ISLAND = 150.0
SOURCE = dict(kind="procedural", seed=11)
WARP, CRAG, BENCH, CORR_W = 22.0, 22.0, 7.0, 22.0
RIB_AMP = 9.5
PRICE = 285


# ---------------------------------------------------------------- noise
def _value_noise(u, v, freq, rng):
    n = int(freq) + 2
    lat = rng.random((n + 1, n + 1))
    x, y = u * freq, v * freq
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - i, y - j
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    i, j = np.clip(i, 0, n - 1), np.clip(j, 0, n - 1)
    a, b, c, d = lat[i, j], lat[i + 1, j], lat[i, j + 1], lat[i + 1, j + 1]
    return (a + (b - a) * sx) + ((c + (d - c) * sx) - (a + (b - a) * sx)) * sy


def fbm(u, v, seed, octaves=4, base_freq=2.0):
    rng = np.random.default_rng(seed)
    out, amp, tot = np.zeros_like(u), 1.0, 0.0
    for _ in range(octaves):
        out += amp * (_value_noise(u, v, base_freq, rng) - 0.5)
        tot += amp
        amp *= 0.5
        base_freq *= 2.0
    return out / tot


def ridged(u, v, seed, octaves=5, base_freq=2.5):
    rng = np.random.default_rng(seed)
    out, amp, w, tot = np.zeros_like(u), 1.0, np.ones_like(u), 0.0
    for _ in range(octaves):
        n = 1.0 - np.abs(2.0 * _value_noise(u, v, base_freq, rng) - 1.0)
        n = n * n * w
        out += amp * n
        w = np.clip(n * 1.6, 0, 1)
        tot += amp
        amp *= 0.5
        base_freq *= 2.1
    return out / tot


def _seg_dist(X, Y, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - (ax + t * dx), Y - (ay + t * dy)), t


# ---------------------------------------------------------------- trail corridor
Y_TRAIL0 = -BY + 9.0                          # trail foot (front terrace), design space
YT0 = Y_TRAIL0 * PLAN_S                        # ... in world mm


def corridor_x(y):
    """Plan centreline of the trail corridor (front, slightly left, up to the summit)."""
    t = np.clip((y - Y_TRAIL0) / (YS - Y_TRAIL0), 0, 1)
    return -14.0 + (XS + 14.0) * t ** 1.4


def corridor_h(y):
    """Even ramp under the ribbon (height-field mm)."""
    return 9.0 + (y - Y_TRAIL0) * (HPK - 30.0 - 9.0) / (YS - 8.0 - Y_TRAIL0)


# ---------------------------------------------------------------- height field
# Ridge network (plan x, y, crest height in height-field mm). The mountain is the smooth
# maximum of "crest height - side slope x distance from the crest" over all ridges, so the
# contours make the V-shapes of real spurs and valleys instead of concentric rings.
RIDGES = [
    [(XS, YS, 182), (-3, 2, 128), (-11, -44, 62), (-18, -BY - 6, 4)],               # front spur (trail)
    [(XS, YS, 182), (-34, 22, 150), (-70, -18, 86), (-98, -66, 34), (-BX - 6, -BY - 4, 12)],  # SW ridge
    [(-34, 22, 150), (-78, 42, 92), (-BX - 8, 48, 40)],                               # W ridge
    [(XS, YS, 182), (36, 16, 142), (62, -30, 78), (84, -BY - 6, 14)],                 # SE ridge
    [(36, 16, 142), (84, 30, 84), (BX + 8, 18, 44)],                                  # E ridge
    [(XS, YS, 182), (12, 68, 120), (2, BY + 8, 70)],                                  # N ridge
    [(-34, 22, 150), (-32, 62, 112), (-72, BY + 8, 46)],                              # NW ridge
    [(36, 16, 142), (68, 66, 78), (100, BY + 8, 40)],                                 # NE ridge
]
SIDE = 2.0                                    # flank slope (height mm per plan mm)


def _ridge_field(X, Y):
    k = 5.0
    acc = np.zeros_like(X)
    m = np.full_like(X, -1e9)
    fields = []
    for ridge in RIDGES:
        for (x0, y0, h0), (x1, y1, h1) in zip(ridge, ridge[1:]):
            d, t = _seg_dist(X, Y, (x0, y0), (x1, y1))
            fields.append(h0 + (h1 - h0) * t - SIDE * d)
    for f in fields:
        m = np.maximum(m, f)
    for f in fields:
        acc += np.exp((f - m) / k)
    return m + k * np.log(acc)


def procedural_height(X, Y, seed=11):
    un, vn = (X + BX) / (2 * BX), (Y + BY) / (2 * BY)
    wx = X + WARP * fbm(un, vn, seed + 1, 4, 2.5)
    wy = Y + WARP * fbm(un, vn, seed + 2, 4, 2.5)
    H = _ridge_field(wx, wy)
    bell = np.clip(H / HPK * (1 - H / HPK) * 4, 0, 1)
    H += CRAG * (ridged(un, vn, seed + 3, 5, 3.0) - 0.35) * bell
    H += BENCH * np.sin(H / 21.0 + 4.0 * fbm(un, vn, seed + 7, 3, 2.0))   # benches and cliffs
    H += 2.5 * fbm(un, vn, seed + 4, 3, 7.0)
    g, t = _seg_dist(wx, wy, (40, -BY - 6), (22, -8))             # front-right gully
    H -= 16.0 * np.exp(-(g / 8.0) ** 2) * (1 - 0.5 * t)
    # trail corridor: an even ramp, blended in smoothly (fades out just below the summit)
    cx = corridor_x(Y)
    wc = np.exp(-((X - cx) / CORR_W) ** 4) * np.clip((YS - 10.0 - Y) / 14.0, 0, 1)
    Hc = corridor_h(Y) + 1.0 * fbm(un, vn, seed + 5, 3, 5.0)
    return H + wc * (Hc - H)


def load_dem_ascii(path):
    hdr, rows = {}, []
    with open(path) as f:
        for line in f:
            parts = line.split()
            if len(parts) == 2 and parts[0].isalpha():
                hdr[parts[0].lower()] = float(parts[1])
            elif parts:
                rows.append([float(x) for x in parts])
    a = np.array(rows)
    nod = hdr.get("nodata_value")
    if nod is not None:
        a[a == nod] = np.nan
    return np.nan_to_num(a, nan=np.nanmin(a))


def dem_height(X, Y, path):
    a = load_dem_ascii(path)[::-1]
    ny, nx = a.shape
    fx = (X + BX) / (2 * BX) * (nx - 1)
    fy = (Y + BY) / (2 * BY) * (ny - 1)
    i0 = np.clip(np.floor(fx).astype(int), 0, nx - 2)
    j0 = np.clip(np.floor(fy).astype(int), 0, ny - 2)
    tx, ty = fx - i0, fy - j0
    z = (a[j0, i0] * (1 - tx) * (1 - ty) + a[j0, i0 + 1] * tx * (1 - ty)
         + a[j0 + 1, i0] * (1 - tx) * ty + a[j0 + 1, i0 + 1] * tx * ty)
    return HPK * (z - z.min()) / max(z.max() - z.min(), 1e-9)


def terrain_grid(src=SOURCE, step=1.0):
    xs = np.arange(-BX, BX + 1e-6, step)
    ys = np.arange(-BY, BY + 1e-6, step)
    X, Y = np.meshgrid(xs, ys)
    Z = dem_height(X, Y, src["path"]) if src["kind"] == "dem" else procedural_height(X, Y, src.get("seed", 11))
    return X, Y, Z


# ---------------------------------------------------------------- contours
def _largest(g):
    ps = [p for p in G.polys(g) if p.area > 0]
    return max(ps, key=lambda p: p.area) if ps else Polygon()


def _filled_region(gen, level):
    pts_list, offs_list = gen.filled(level, np.inf)
    out = []
    for pts, offs in zip(pts_list, offs_list):
        rings = [pts[offs[i]:offs[i + 1]] for i in range(len(offs) - 1)]
        if len(rings[0]) < 4:
            continue
        out.append(Polygon(rings[0], [r for r in rings[1:] if len(r) >= 4]).buffer(0))
    return unary_union(out)


def laser_clean(g, prev):
    """No overhang beyond the band below, near-flush cliffs made flush, no necks or
    slivers under 2 x SMOOTH_R, no holes, no small islands, one piece."""
    g = g.intersection(prev)
    g = g.buffer(SMOOTH_R, quad_segs=8).buffer(-SMOOTH_R, quad_segs=8)
    g = g.buffer(SNAP, quad_segs=8).intersection(prev)
    g = g.buffer(-SMOOTH_R, quad_segs=8).buffer(SMOOTH_R, quad_segs=8)
    g = g.intersection(prev)
    g = g.buffer(-SMOOTH_R * 0.6, quad_segs=8).buffer(SMOOTH_R * 0.6, quad_segs=8)
    g = unary_union([Polygon(p.exterior) for p in G.polys(g) if p.area >= MIN_ISLAND])
    g = _largest(g).simplify(0.12, preserve_topology=True)
    g = _largest(g.intersection(prev).buffer(0))
    # drop knobs hanging on a pinched neck (min_web check): keep only what survives a 1.1 mm erosion
    return _largest(_largest(g.buffer(-1.1, quad_segs=8)).buffer(1.1, quad_segs=8).intersection(g))


def contour_bands(src=SOURCE):
    """bands[0] is the base terrace (the birch lid top, inset outline); band k (1..N) is
    the terrain above k x LEVEL, scaled from design space to world and laser-cleaned."""
    X, Y, Z = terrain_grid(src)
    gen = contourpy.contour_generator(X, Y, Z, fill_type="OuterOffset")
    bands = [G.rrect(2 * WX, 2 * WY, 3.0, -WX, -WY)]
    for k in range(1, N_BANDS + 1):
        raw = affinity.scale(_filled_region(gen, k * LEVEL), PLAN_S, PLAN_S, origin=(0, 0))
        bands.append(laser_clean(raw, bands[-1]))
    return bands


def band_top(k):
    return Z_LID_TOP + k * BAND_T


def wcorridor_x(y):
    return PLAN_S * float(corridor_x(y / PLAN_S))


def band_at(bands, p):
    k = 0
    for i, b in enumerate(bands):
        if b.contains(p):
            k = i
    return k


# ---------------------------------------------------------------- trail ribbon
def _catmull(pts, n=24):
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (np.array(P[j], float) for j in (i - 1, i, i + 1, i + 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                    + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    out.append(tuple(pts[-1]))
    return out


def post_ok(bands, p, k):
    """A post at plan point p standing on band k's exposed terrace."""
    r = POST_HOLE / 2
    if not bands[k].buffer(-(r + WEB + 0.5)).contains(p):
        return False
    return k + 1 >= len(bands) or bands[k + 1].distance(p) >= r + 1.0


def place_posts(bands, summit):
    """N_POSTS marker posts alternating left/right of the corridor; the last one stands
    on the summit band, just behind its front edge."""
    top = bands[-1]
    cx = wcorridor_x(summit.y)
    ray = LineString([(cx, -WY), (cx, WY)]).intersection(top)
    y_top = (ray.bounds[1] if not ray.is_empty else summit.y) + POST_HOLE / 2 + WEB + 3.0
    posts = []
    ys = np.linspace(YT0 + 4.0, y_top, N_POSTS)
    for i, y in enumerate(ys):
        last = i == N_POSTS - 1
        amp = 0.0 if last else RIB_AMP * (1 - 0.35 * i / (N_POSTS - 2))
        x = wcorridor_x(y) + (amp if i % 2 else -amp)
        best = None
        for dy in sorted(np.arange(-7, 9.01, 0.5), key=abs):
            for dx in sorted(np.arange(-6, 6.01, 1.0), key=abs):
                q = Point(x + dx, y + dy)
                k = band_at(bands, q)
                if (last and k != len(bands) - 1) or k == 0:
                    continue
                if post_ok(bands, q, k) and all(q.distance(Point(*pp)) > 14 for pp, _ in posts):
                    best = ((q.x, q.y), k)
                    break
            if best:
                break
        if best:
            posts.append(best)
    return posts


def plane_fit(bands, footprint):
    """Lowest plane z = z0 + (y - Y0) tan(a) whose underside clears every band top under
    the ribbon footprint; a minimises the total gap. Returns (a_deg, z0)."""
    cons = []
    for k, b in enumerate(bands):
        g = footprint.intersection(b)
        if not g.is_empty:
            cons.append((g.bounds[1], band_top(k) + 0.3))
    best = None
    for a in np.arange(35.0, 68.0, 0.1):
        ta = math.tan(math.radians(a))
        z0 = max(z - ta * (y - YT0) for y, z in cons)
        gap = sum(z0 + ta * (y - YT0) - z for y, z in cons)
        if best is None or gap < best[0]:
            best = (gap, a, z0)
    return best[1], best[2]


def ribbon(bands, posts, a_deg, z0):
    """Ribbon outline in its own plane coords (u = world x, w = up-slope distance from
    y = Y_TRAIL0), plus the post slots and the world height of the ribbon top at each post."""
    ca, ta = math.cos(math.radians(a_deg)), math.tan(math.radians(a_deg))
    loc = [(x, (y - YT0) / ca) for (x, y), _ in posts]
    centre = LineString(_catmull(loc))
    slots, pads, tops = [], [], []
    W = POST_HOLE
    L = W / ca + RIB_T * ta
    for (x, y), _ in posts:
        wc = (y - YT0) / ca + RIB_T * ta / 2
        seg = LineString([(x, wc - (L - W) / 2), (x, wc + (L - W) / 2)])
        slots.append(seg.buffer(W / 2, quad_segs=10))
        pads.append(seg.buffer(W / 2 + PAD, quad_segs=12))
        tops.append(z0 + (y - YT0) * ta + RIB_T / ca)
    body = unary_union([centre.buffer(RIB_W / 2, quad_segs=10)] + pads)
    body = body.buffer(1.5, quad_segs=8).buffer(-1.5, quad_segs=8)
    shape = _largest(body).difference(unary_union(slots))
    return shape, tops, centre


def footprint_of(shape_local, a_deg):
    ca = math.cos(math.radians(a_deg))
    return affinity.affine_transform(shape_local, [1, 0, 0, ca, 0, YT0])


def trail(bands):
    summit = polylabel(bands[-1], tolerance=0.2)
    posts = place_posts(bands, summit)
    a, z0 = 52.0, 0.0
    shape = None
    for _ in range(3):                       # footprint depends on the slope: iterate
        if shape is None:
            plan = LineString(_catmull([p for p, _ in posts])).buffer(RIB_W / 2 + 4)
        else:
            plan = footprint_of(Polygon(shape.exterior), a)
        a, z0 = plane_fit(bands, plan)
        shape, tops, centre = ribbon(bands, posts, a, z0)
    return dict(posts=posts, a=a, z0=z0, shape=shape, tops=tops, summit=summit)


# ---------------------------------------------------------------- dowels
def _far_pair(zone, step=3.0):
    pts = [Point(x, y) for x in np.arange(-WX, WX, step) for y in np.arange(-WY, WY, step)]
    pts = [q for q in pts if zone.contains(q)]
    best = None
    for i, a in enumerate(pts):
        for b in pts[i + 1::3]:
            d = a.distance(b)
            if best is None or d > best[0]:
                best = (d, a, b)
    return best


# ---------------------------------------------------------------- build
def build():
    bands = contour_bands()
    tr = trail(bands)
    posts = tr["posts"]
    post_keep = unary_union([Point(*p).buffer(POST_HOLE / 2 + DOWEL_HOLE / 2 + 5) for p, _ in posts])

    dowels = []                                         # (top band t, (x, y))
    for t in (N_BANDS // 4, N_BANDS // 2, (3 * N_BANDS) // 4):
        zone = bands[t + 1].buffer(-(DOWEL_HOLE / 2 + WEB + 2.5)).difference(post_keep)
        zone = zone.difference(unary_union([Point(*xy).buffer(14) for _, xy in dowels] or [Polygon()]))
        best = _far_pair(zone)
        if best:
            dowels += [(t, (best[1].x, best[1].y)), (t, (best[2].x, best[2].y))]

    def holes_for(k):
        return unary_union([G.circle(x, y, DOWEL_HOLE / 2, 24) for t, (x, y) in dowels if t >= k]
                           + [G.circle(x, y, POST_HOLE / 2, 28) for (x, y), kk in posts if kk == k]
                           or [Polygon()])

    parts = []
    for k in range(1, len(bands)):
        cut = holes_for(k)
        shape = _largest(bands[k].difference(cut))
        nxt = bands[k + 1] if k + 1 < len(bands) else None
        eng = None
        if nxt is not None:                             # band number, hidden under the next band
            free = _largest(nxt.buffer(-4.0).difference(cut.buffer(3.0)))
            for cap in (7.0, 6.0):
                if free.is_empty:
                    break
                c = polylabel(free, tolerance=0.3)
                lab = G.text(f"{k:02d}", "sans_bold", cap, c.x, c.y - cap / 2, "center")
                if lab.within(free):
                    eng = lab
                    break
        z0 = band_top(k - 1)
        top_note = ("Summit band" if nxt is None else f"Contour band {k} of {N_BANDS}")
        parts.append(Part(
            f"band_{k:02d}_walnut", DARK, shape, engrave=eng, poses=[flat(0, 0, z0)],
            note=f"{top_note}, lower sheet (dark cliff). Glue the birch sheet with the same number on top."))
        parts.append(Part(
            f"band_{k:02d}_birch", PALE, shape, engrave=eng, poses=[flat(0, 0, z0 + T_DARK)],
            note=f"{top_note}, upper sheet (pale terrace). Same outline as the walnut sheet below it."))

    # clear acrylic trail ribbon on the slope plane
    a = tr["a"]
    parts.append(Part(
        "trail_ribbon", RIB, tr["shape"], poses=[Pose((0.0, YT0, tr["z0"]), (a, 0, 0))],
        note=(f"Clear cast acrylic 6 mm, cut only. Lies on the front slope at {a:.0f} deg, resting on the "
              f"terrace edges; the {len(posts)} brass posts pass through its slots.")))

    # plinth: finger-jointed walnut box + lid that the mountain is glued to
    l1, l2 = TXT.split(" 2026")                       # one line won't fit at >= 6 mm caps
    mw = PL_L - 2 * PL_T - 12
    front_eng = unary_union([
        G.text(l1, "serif_bold", 7.0, PL_L / 2, PL_H / 2 + 2.5, "center", 0.2, max_w=mw),
        G.text("2026" + l2, "serif_bold", 7.0, PL_L / 2, PL_H / 2 - 10.5, "center", 0.2, max_w=mw)])
    box_parts = finger_box(PL_L, PL_W, PL_H, PL_MAT, name="plinth", lid=False, engrave_front=front_eng)
    box_parts = [p for p in box_parts if p.name != "plinth_bottom"] + [
        Part("plinth_bottom", HID, p.shape, poses=p.poses,
             note="Hidden underside: Baltic birch 3 mm (the finger joints take the 0.2 mm thinner sheet).")
        for p in box_parts if p.name == "plinth_bottom"]
    lid_shape = G.rrect(PL_L, PL_W, 2.0).difference(
        affinity.translate(holes_for(0), PL_L / 2, PL_W / 2))
    lid = Part("plinth_lid_top", HID, lid_shape, poses=[flat(-PL_L / 2, -PL_W / 2, PL_H)],
               note="Birch: the pale base terrace around the mountain. Glued onto the box walls; "
                    "its dowel holes register band 01.")
    parts += box_parts + [lid]

    comps, dlen = [], []
    for t, (x, y) in dowels:
        h = band_top(t) - PL_H
        dlen.append(h)
        comps.append(Component(f"brass_dowel_{len(comps) + 1:02d}", "cyl", (DOWEL_D / 2, h), "brass",
                               [Pose((x, y, PL_H))]))
    plen = []
    for i, (((x, y), k), top) in enumerate(zip(posts, tr["tops"])):
        z_bot = band_top(k - 1)
        h = top + POST_CAP - z_bot
        plen.append(h)
        comps.append(Component(f"brass_post_{i + 1:02d}", "cyl", (POST_D / 2, h), "brass",
                               [Pose((x, y, z_bot))]))
    comps.append(Component("felt_pads", "cyl", (6.0, 1.5), "rubber",
                           [Pose((sx * (PL_L / 2 - 14), sy * (PL_W / 2 - 14), -1.5))
                            for sx in (-1, 1) for sy in (-1, 1)]))
    return parts, comps, dict(bands=bands, trail=tr, dowels=dowels, dlen=dlen, plen=plen)


@product
def topo_trophy():
    parts, comps, info = build()
    tr, plen, dlen = info["trail"], info["plen"], info["dlen"]
    top_h = max(tr["tops"]) + POST_CAP
    n_posts = len(plen)
    post_txt = ", ".join(f"{h:.0f}" for h in plen)
    n_wal = sum(1 for p in parts if p.material.startswith("walnut"))
    n_bir = sum(1 for p in parts if p.material.startswith("birch"))
    fulfil = (
        "\n\n## Vendor split\n\n"
        f"- **Ponoko**: the {N_BANDS} walnut 6.4 mm band sheets (dark cliffs) and the 4 walnut 3.2 mm "
        f"plinth walls ({n_wal} parts), all well inside Ponoko's 295 x 508 mm walnut limit. Pololu has no "
        "walnut.\n"
        f"- **Pololu**: the {N_BANDS} Baltic birch 6 mm band sheets (pale terraces), the birch 3 mm plinth "
        f"bottom and lid top ({n_bir} birch parts) and the clear 6 mm acrylic trail ribbon, all Pololu "
        "stock.\n"
        "- Walnut is used only where it shows (cliff faces, plinth walls); hidden or pale parts are birch. "
        "Single-vendor option: Ponoko also lists birch ply and clear acrylic (confirm in the quote).\n"
        "- No paint, stain or coloured plastic: the colour is the walnut/birch contrast and clear acrylic.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut the walnut band sheets and walls; engrave the plinth front with the event lines | Ponoko | "
        "Natural walnut, no finish |\n"
        "| Cut the birch band sheets (band numbers engraved), plinth bottom and lid, and the clear ribbon | "
        "Pololu | Ribbon cut only; keep its masking film on |\n"
        f"| Brass: {n_posts} x 5/32 in rod posts ({post_txt} mm), {len(dlen)} x 1/8 in dowels, felt pads, "
        "glue | Hardware supplier (cut-to-length brass rod) | Drop-shipped bag |\n"
        "| Pair the two board shipments + hardware into one box | Andrew, until one vendor packs everything | "
        "Remove it by moving the birch and acrylic to Ponoko, or by having Ponoko ship to Pololu for packing |\n"
        "| Per-order plinth text | Andrew | Order form writes TXT, runs `python run_kits.py topo-trophy`, "
        "sends only the plinth-front file |\n"
        "| Assemble (about 1 h plus glue time) | Customer | |\n"
        "| First article: post fit in the ribbon slots and the ribbon's seat on the terraces | Andrew (once) "
        "| Batch it with the next test-cut order |\n")
    return Product(
        SLUG, "Topographic Race Trophy", PRICE, "award",
        f"Topographic race trophy, {PL_L:.0f} x {PL_W:.0f} mm footprint x {top_h:.0f} mm tall: "
        f"{N_BANDS} organic contour bands, each a walnut sheet under a birch sheet so the mountain shows "
        f"dark cliffs and pale terraces, with a clear acrylic trail ribbon winding up the front face to "
        f"the summit on {n_posts} brass trail-marker posts, on a {PL_H + MATERIALS[HID]['t']:.0f} mm "
        f"finger-jointed walnut plinth engraved \"{TXT}\".",
        parts, components=comps, priority=1, camera="front_3q",
        hardware=[
            f"Brass trail-marker posts: {n_posts} x 5/32 in (3.97 mm) brass rod, cut to {post_txt} mm "
            f"(P1 = lowest to P{n_posts} = summit; ends filed smooth or domed)",
            f"Hidden alignment dowels: {len(dlen)} x 1/8 in (3.18 mm) brass rod, "
            + ", ".join(f"{h:.0f}" for h in sorted(dlen)) + " mm",
            "Wood glue (Titebond II), about 30 ml, and a card spreader",
            "Clear epoxy or gel CA, a few drops (posts to ribbon)",
            "4 self-adhesive felt pads, 12 mm"],
        assembly=[
            "Lay out the parts. Every contour band is a walnut sheet and a birch sheet with the same outline "
            f"and the same number (01 = largest, {N_BANDS:02d} = the summit, unnumbered). The walnut sheet "
            "always goes underneath.",
            "Plinth box: dry-fit the finger joints of the birch bottom, the engraved walnut front, the back "
            "and the two sides, then glue them, engraving facing out. Check it is square; let it set 30 min.",
            "Glue the birch lid top onto the box walls, flush all round. Its pale rim is the base terrace.",
            "Push the 1/8 in alignment dowels into the lid-top holes until each is flush with the underside "
            "of the lid. Match lengths by dry-fitting: each pair stops flush under the band above it.",
            f"Dry-fit the whole mountain over the dowels, walnut then birch, 01 to {N_BANDS:02d}, and check "
            "that the post holes step up the front face. Lift it off again.",
            "Glue up: rebuild the stack one sheet at a time, a thin film of glue on the covered part of each "
            "sheet (stay 5 mm clear of the holes and the visible terrace), pressing each sheet down over the "
            "dowels. Wipe squeeze-out with a damp cloth, weight the summit with a book and let it cure 1 h.",
            f"Trail ribbon: peel the film off the clear ribbon. Push the {n_posts} brass posts (P1 lowest, "
            f"P{n_posts} at the summit) through the ribbon's slots, then lower the ribbon onto the front face "
            "so each post drops into its hole in the terraces and bottoms out. The ribbon rests on the "
            "terrace edges with the posts standing about 7 mm proud above it.",
            "Put a small drop of clear epoxy or gel CA where each post passes through the ribbon and in each "
            "post hole; let it set 15 min. Stick the felt pads under the corners."],
        sample_text=TXT,
        personalization="Event, distance, year and finisher line on the plinth front; a real course can be "
                        "made from its DEM (kit_topo_trophy.SOURCE).",
        process_notes=(
            "REBUILT 2026-10-28 to match concept round1 #5 (audit: trail ribbon missing, salmon layer-cake "
            f"bands, cherry not sourceable). Price ${PRICE} (was $149) is set for a >= 50 % margin at the "
            "costing.py estimate. Cost was cut first: walnut only on visible cliffs and walls, birch for the "
            "bottom, lid and terraces, 3 mm plinth walls, no lid lip, and the piece scaled from 10 in to about "
            f"{top_h / 25.4:.1f} in. Cost driver: about $11 of laser cutting per 12.4 mm band at the 6 mm "
            "cut-rate estimate, so a full 10 in, 14-band version would need about $430 retail at 50 % margin. "
            "Contours: smooth procedural height field (a ridge network of spurs and valleys, domain-warped, "
            "ridged-noise crags, a front-right gully) cut with contourpy and cleaned (2.2 mm opening/closing, "
            "no islands < 150 mm2) so every web is >= 2 mm. The front face under the trail is an even ramp so "
            f"the flat ribbon (slope {tr['a']:.1f} deg) sits on the terrace nosings. Ribbon post slots are "
            f"elongated along the slope ({POST_HOLE:.2f} mm wide) because a vertical post crosses a tilted "
            "plate on a slant. The plinth line is split over 2 lines to keep 7 mm caps. Test-cut the ribbon "
            "and the two lowest bands first to check post fit. 3D model: run_kits, blender_build.py, then "
            "topo_trophy_blender.py (true walnut/birch tones)."
            + fulfil))


if __name__ == "__main__":       # quick plan / elevation debug plot
    import sys
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    parts, comps, info = build()
    bands, tr = info["bands"], info["trail"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    for k, b in enumerate(bands):
        xs, ys = b.exterior.xy
        ax1.fill(xs, ys, color=("#5a3a24" if k % 2 else "#e8d2a8"), ec="k", lw=0.4)
    fp = footprint_of(tr["shape"], tr["a"])
    for p in G.polys(fp):
        ax1.fill(*p.exterior.xy, color="#88ccff", alpha=0.7)
    for (x, y), k in tr["posts"]:
        ax1.plot(x, y, "o", color="gold", mec="k")
    ax1.set_aspect("equal")
    xs, ys = tr["shape"].exterior.xy
    ax2.fill(xs, ys, color="#88ccff")
    for h in tr["shape"].interiors:
        ax2.fill(*h.xy, color="w")
    ax2.set_aspect("equal")
    plt.savefig(sys.argv[1] if len(sys.argv) > 1 else "topo_dbg.png", dpi=80)
    print("slope", tr["a"], "z0", tr["z0"], "posts", [(round(x), round(y), k) for (x, y), k in tr["posts"]],
          "post len", [round(h) for h in info["plen"]], "areas", [round(b.area) for b in bands])
