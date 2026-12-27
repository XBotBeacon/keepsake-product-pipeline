"""Advanced flat-pack kit: swim waves trophy.

Concept: 09_Ideabook/concepts/round6/45-swim-waves.png (round6/PROMPT.md concept #45).

Five overlapping wave-shaped acrylic layers (clear at the front, then light, medium,
medium and dark transparent blue towards the back), each a breaking wave whose lip curls
over a hollow barrel, stand in slots in a laminated walnut base with a maple stripe.
The front clear wave carries a frosted engraving of a swimmer mid-stroke cresting the
water, with spray drops and a swirling water band. Two small walnut keeper posts stand
in front of the clear wave. A gold/black two-tone name plate goes on the base front:
AQUA SHARKS — 100M FREESTYLE CHAMPION (parameter PLATE_TEXT).

Other strokes: the swimmer is drawn by ONE function per stroke (`freestyle_swimmer`,
`butterfly_swimmer`). Write another function returning the same dict and add it to
STROKES; set STROKE to its key. Placement, water gap and spray follow automatically.

All engraving is on the top (front-facing) face of each part; nothing is mirrored.

World: X right, Y back (front faces -Y), Z up, mm. Base bottom at z = 0. Upright parts
are drawn in world (x, z) and posed with upright(0, y_back, 0).

AUDIT FIX 2026-10-29: the four blue waves are clear acrylic UV-printed with translucent blue
gradients (one fixed layout, Pololu) instead of three blue acrylic stocks; the swimmer is
traced Codex line art (art/swim-waves/swimmer.png); maple -> birch; the plate is gold mirror
acrylic instead of two-tone plastic. Blender post-step (UV textures, re-render, GLB):
  blender -b --factory-startup --python fixkit_post.py -- --samples 64 swim-waves
"""
import math
import os
import sys

SLUG = "swim-waves"

# UV print colours (sRGB 0-255), bottom -> top of each wave: translucent blue ink printed on
# clear acrylic with no white underbase, so the waves stay see-through like tinted acrylic.
WAVE_INK = {
    "wave_2": ((150, 205, 245), (95, 170, 235)),       # light sky blue
    "wave_3": ((70, 145, 225), (30, 105, 210)),        # medium blue
    "wave_4": ((45, 115, 215), (15, 80, 195)),         # medium-deep blue
    "wave_5_back": ((20, 75, 190), (5, 40, 150)),      # dark cobalt
}

if __name__ == "__main__":
    print("Blender post-step: blender -b --factory-startup --python fixkit_post.py -- --samples 64 swim-waves")
    raise SystemExit(0)

# ------------------------------------------------------------------ generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
from builders import T, flat, upright  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

import fixkit_post  # noqa: E402

MATERIALS.setdefault("acrylic_clear_3_uv", dict(
    t=3.0, label='Cast acrylic, clear 3 mm, UV colour printed (translucent blue, no white underbase) (Pololu)',
    render="acrylic_clear", laser=True))

PLATE_TEXT = "AQUA SHARKS — 100M FREESTYLE CHAMPION"
STROKE = "freestyle"

SHEET = (305.0, 508.0)     # Pololu sheet; every part must fit
tW6, tM6, tA3, tRM = T("walnut_6"), T("birch_6"), T("acrylic_clear_3"), T("acrylic_gold_3")
SC = SLOT_CLEARANCE

# ---- base: 8 laminated layers, bottom -> top  (name, material, w, d)
BASE_LAYERS = [
    ("base_bottom", "walnut_6", 276.0, 116.0),
    ("base_stripe", "birch_6", 273.0, 113.0),
    ("base_body", "walnut_6", 270.0, 110.0),     # x4 (the plate sits on these)
    ("base_body", "walnut_6", 270.0, 110.0),
    ("base_body", "walnut_6", 270.0, 110.0),
    ("base_body", "walnut_6", 270.0, 110.0),     # top one is the slot floor
    ("base_slot", "walnut_6", 267.0, 107.0),
    ("base_deck", "walnut_6", 264.0, 104.0),
]
BASE_R = 4.0
ZD = len(BASE_LAYERS) * tW6          # deck top, 51.2
TAB_D = 2 * tW6 - 0.2                # tabs go through deck + slot layer, rest on the floor
TAB_W = 18.0
ALIGN_PIN_X = 112.0                  # hidden 4 mm brass alignment pins (layers 2-6)

# ---- waves, front -> back. x0 left edge, h0 left height, cx crest/barrel centre x,
#      hp crest height (above deck), r barrel radius (None = rounded shoulder), lip thickness
WAVES = [
    dict(name="wave_1_front", mat="acrylic_clear_3", x0=-120, h0=88, cx=68, hp=132, r=None,
         lip=0, dip=10, tabs=(-80, 50)),
    dict(name="wave_2", mat="acrylic_clear_3_uv", x0=-110, h0=96, cx=72, hp=136, r=24,
         lip=12, dip=12, tabs=(-70, 40)),
    dict(name="wave_3", mat="acrylic_clear_3_uv", x0=-100, h0=106, cx=77, hp=150, r=27,
         lip=13, dip=13, tabs=(-62, 44)),
    dict(name="wave_4", mat="acrylic_clear_3_uv", x0=-90, h0=116, cx=81, hp=164, r=30,
         lip=13, dip=14, tabs=(-54, 48)),
    dict(name="wave_5_back", mat="acrylic_clear_3_uv", x0=-80, h0=126, cx=84, hp=178, r=32,
         lip=14, dip=15, tabs=(-46, 50)),
]
Y0, DY = -26.0, 13.0                 # y_back of the front wave, spacing between waves
POST = (6.4, 20.0)                   # keeper post: square side, height above deck
POST_X = (-110.0, 100.0)

# ---- swimmer placement on the front wave (world x, height above deck, scale)
SWIM_HEAD = (22.0, 40.0)
SWIM_SCALE = 1.25
WATER_Z = 33.0                       # mean water line above deck


# ------------------------------------------------------------------ helpers
def chaikin(pts, n=3, closed=True):
    for _ in range(n):
        new = [] if closed else [pts[0]]
        rng = range(len(pts)) if closed else range(len(pts) - 1)
        for i in rng:
            a, b = pts[i], pts[(i + 1) % len(pts)]
            new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        if not closed:
            new.append(pts[-1])
        pts = new
    return Polygon(pts).buffer(0) if closed else LineString(pts)


def opening(g, r):
    return g.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)


def closing(g, r):
    return g.buffer(r, quad_segs=8).buffer(-r, quad_segs=8)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def limb(a, b, ra, rb):
    """Tapered capsule from point a (radius ra) to b (radius rb)."""
    return unary_union([Point(*a).buffer(ra, quad_segs=12),
                        Point(*b).buffer(rb, quad_segs=12)]).convex_hull


def drop(x, y, size, ang):
    """Teardrop of length `size` whose round end is at (x, y) and tip points at `ang` deg."""
    r = size * 0.32
    a = math.radians(ang)
    tip = (x + size * math.cos(a), y + size * math.sin(a))
    return unary_union([Point(x, y).buffer(r, quad_segs=10), Point(*tip).buffer(0.25, quad_segs=4)]).convex_hull


def gap_line(pts, w=0.9):
    return LineString(pts).buffer(w / 2, cap_style="round")


# ------------------------------------------------------------------ THE SWIMMER (swap this)
def freestyle_swimmer():
    """Freestyle (front crawl) swimmer, swimming to the right (+x), head centre at (0, 0),
    nominal scale (head radius 9 mm). Returns the dict every stroke must provide:
      body     filled silhouette (frosted)
      gaps     thin lines left clear inside the silhouette (cap edge, goggles, limb edges)
      spray    list of (x, y, size, angle) teardrops around hand entry and kick
      waterline local y of the water surface at the swimmer (the head sits just above)
    To add a stroke, write a function returning the same keys and add it to STROKES."""
    head = Point(0, 0).buffer(9.0, quad_segs=16)
    shoulder = Point(-13, 4).buffer(7.5, quad_segs=12)
    torso = chaikin([(-8, 9), (-20, 13), (-34, 11), (-46, 6), (-56, 1), (-60, -4),
                     (-40, -8), (-8, -8)], 2)
    upper_arm = limb((-14, 6), (-6, 31), 4.4, 3.6)
    forearm = limb((-6, 31), (22, 17), 3.6, 2.9)
    hand = unary_union([limb((22, 17), (33, 6), 2.9, 1.5), limb((23, 16), (27, 10), 1.6, 1.1)])
    body = unary_union([head, shoulder, torso, upper_arm, forearm, hand])
    # clear detail lines inside the frosting
    cap_edge = gap_line([(-8.4, 3.2), (-2, 5.4), (5.5, 4.6), (8.6, 2.6)])
    strap = gap_line([(-8.8, -0.4), (-2, 0.2), (3.2, -0.6)])
    lens = G.ring(G.ellipse(5.6, -1.2, 2.9, 2.0, 24), G.ellipse(5.6, -1.2, 1.9, 1.1, 24))
    head_ring = G.ring(head.buffer(1.0), head)           # separates the head from the shoulder
    gaps = unary_union([cap_edge, strap, lens, head_ring.intersection(shoulder.union(torso))])
    spray = [(36, 3, 4.5, 60), (40, 9, 3.8, 40), (31, 12, 3.2, 95), (44, 1, 3.0, 15), (45, 13, 2.6, 30),
             (37, 18, 2.6, 70), (16, 4, 2.6, 120),
             (-66, 5, 4.0, 120), (-72, 9, 3.4, 140), (-78, 3, 3.6, 160), (-62, 11, 2.8, 100),
             (-82, 9, 2.8, 150), (-69, 14, 2.6, 125), (-86, 2, 2.6, 175), (-56, 7, 2.4, 80),
             (-88, 12, 2.2, 160)]
    return dict(body=body, gaps=gaps, spray=spray, waterline=-4.0)


def butterfly_swimmer():
    """Butterfly: both arms swinging forward low over the water, head down between them."""
    head = Point(0, 0).buffer(9.0, quad_segs=16)
    torso = chaikin([(-6, 9), (-22, 11), (-40, 8), (-58, 3), (-66, -2), (-60, -7), (-8, -8)], 2)
    arm = unary_union([limb((-10, 8), (8, 22), 4.2, 3.4), limb((8, 22), (30, 12), 3.4, 2.6),
                       limb((30, 12), (38, 4), 2.6, 1.4)])
    body = unary_union([head, torso, arm])
    gaps = unary_union([gap_line([(-8.4, 3.2), (-2, 5.4), (5.5, 4.6), (8.6, 2.6)]),
                        gap_line([(-8.8, -0.4), (-2, 0.2), (3.2, -0.6)]),
                        G.ring(head.buffer(1.0), head).intersection(torso)])
    spray = [(40, 6, 5.0, 50), (44, 12, 4.0, 30), (34, 16, 3.4, 80), (48, 3, 3.2, 10),
             (-66, 8, 4.0, 120), (-72, 4, 3.6, 150), (-60, 12, 3.0, 100), (-78, 10, 3.0, 140)]
    return dict(body=body, gaps=gaps, spray=spray, waterline=-4.0)


STROKES = {"freestyle": freestyle_swimmer, "butterfly": butterfly_swimmer}


# ------------------------------------------------------------------ waves
def top_curve(w, n=70):
    """Top edge from the left edge (x0, h0) to the crest (cx, hp): a gentle trough, then a
    steepening rise that arrives horizontal at the crest."""
    x0, cx, h0, hp, dip = w["x0"], w["cx"], w["h0"], w["hp"], w["dip"]
    pts = []
    for i in range(n + 1):
        u = i / n
        rise = u ** 2 * (3 - 2 * u)
        rise = rise ** 1.5
        trough = -dip * math.sin(math.pi * min(u / 0.75, 1.0))
        pts.append((x0 + (cx - x0) * u, ZD + h0 + (hp - h0) * rise + trough))
    return pts


def wave_shape(w):
    x0, cx, hp = w["x0"], w["cx"], w["hp"]
    top = top_curve(w)
    if w["r"] is None:
        # rounded shoulder: quarter ellipse from the crest down to the deck
        rx = 46.0
        arc = [(cx + rx * math.sin(t * math.pi / 2), ZD + hp * math.cos(t * math.pi / 2))
               for t in [k / 40 for k in range(1, 41)]]
        g = Polygon([(x0, ZD)] + top + arc).buffer(0)
    else:
        r, lip = w["r"], w["lip"]
        R2 = r + lip
        czz = ZD + hp - R2                        # barrel centre height
        top[-1] = (cx, czz + R2)
        body = Polygon([(x0, ZD)] + top + [(cx, czz), (cx - r, czz), (cx - r, ZD)])
        # lip: outer circle sector from 90 deg (crest) clockwise to -18 deg (tip)
        sec = [(cx, czz)] + [(cx + R2 * math.cos(math.radians(a)), czz + R2 * math.sin(math.radians(a)))
                             for a in [90 - k * 125 / 40 for k in range(41)]]
        sector = Polygon(sec)
        # wave face: a concave sweep from under the barrel out to the deck on the right
        xr = cx + 0.95 * R2
        p0, p2 = (xr, ZD), (cx - 0.1 * r, czz - r + 1.0)
        p1 = (cx + 0.10 * r, ZD + 0.30 * (p2[1] - ZD))
        face = [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                 (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
                for t in [k / 30 for k in range(31)]]
        foot = Polygon([(cx - r, ZD)] + face + [(cx - 0.1 * r, czz), (cx - r, czz)]).buffer(0)
        g = unary_union([body, sector, foot]).difference(Point(cx, czz).buffer(r, quad_segs=24))
        g = largest(g)
    g = closing(g, 3.0)
    g = opening(g, 2.0)
    # round the upper-left corner a little more
    g = g.difference(box(x0 - 50, ZD - 1, x0, 600))
    g = g.intersection(box(x0 - 50, ZD, 600, 600))
    tabs = unary_union([G.rect(TAB_W, TAB_D, x - TAB_W / 2, ZD - TAB_D) for x in w["tabs"]])
    return largest(unary_union([g, tabs]))


def wave_y(i):
    return Y0 + DY * i


# ------------------------------------------------------------------ front-wave engraving
SWIM_ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art", "swim-waves", "swimmer.json")


def traced_engraving(shape):
    """Traced Codex swimmer + splash + curling water band (art/swim-waves/swimmer.png)."""
    from trace_art import art
    x0, _, x1, _ = shape.bounds
    w = x1 - x0 - 4.0
    g = art("swim-waves/swimmer", width=w, cx=(x0 + x1) / 2, cy=0)
    gb = g.bounds
    g = affinity.translate(g, 0, ZD + 1.5 - gb[1])
    g = G.drop_small_holes(g, 1.5)
    g = g.intersection(shape.buffer(-2.5)).intersection(box(-400, ZD + 1.0, 400, 600))
    return unary_union([p for p in G.polys(g) if p.area > 1.0])


def front_engraving(shape):
    if STROKE == "freestyle" and os.path.exists(SWIM_ART):
        return traced_engraving(shape)
    prof = STROKES[STROKE]()
    hx, hz = SWIM_HEAD
    s = SWIM_SCALE

    def place(g):
        return affinity.translate(affinity.scale(g, s, s, origin=(0, 0)), hx, ZD + hz)

    body = place(prof["body"])
    gaps = place(prof["gaps"])
    spray = unary_union([place(drop(*d)) for d in prof["spray"]])

    # water band: wavy surface, a bow wave building up in front of the head
    x0, _, x1, _ = shape.bounds
    pts = []
    for i in range(121):
        x = x0 - 2 + (x1 - x0 + 4) * i / 120
        z = WATER_Z + 3.2 * math.sin((x + 20) / 15.0) + 1.6 * math.sin((x - 7) / 6.3)
        z += 7.0 * math.exp(-((x - hx - 14) / 16.0) ** 2)            # bow wave at the head
        pts.append((x, ZD + z))
    water = Polygon([(x0 - 2, ZD)] + pts + [(x1 + 2, ZD)])
    # curling crest lines left clear inside the water
    swirls = []
    for k, (dz, ph, xa, xb_) in enumerate([(-7, 0.0, -110, 100), (-14, 1.6, -95, 70),
                                           (-21, 3.1, -60, 105), (-27, 0.7, -115, 20)]):
        line = [(x, ZD + WATER_Z + dz + 2.6 * math.sin((x + 20) / 15.0 + ph))
                for x in [xa + (xb_ - xa) * j / 60 for j in range(61)]]
        swirls.append(gap_line(line, 1.3))
        # small curl at the right end of each line
        ex, ez = line[-1]
        swirls.append(G.ring(Point(ex, ez + 3.0).buffer(3.6, quad_segs=12),
                             Point(ex, ez + 3.0).buffer(2.3, quad_segs=12))
                      .intersection(box(ex - 10, ez - 5, ex + 10, ez + 3.6)))
    swirls = unary_union(swirls)

    eng = unary_union([body, water.difference(body.buffer(1.3)).difference(swirls)])
    eng = eng.union(spray.difference(body.buffer(1.0)))
    eng = eng.difference(gaps)
    eng = eng.intersection(shape.buffer(-2.5)).intersection(box(-400, ZD + 1.0, 400, 600))
    eng = unary_union([p for p in G.polys(eng) if p.area > 0.6])
    return eng


# ------------------------------------------------------------------ base
def slot_rect(x, y_back, w, t):
    return G.rect(w + SC, t + SC, x - (w + SC) / 2, y_back - t - SC / 2)


def base_parts(wave_slots, post_slots):
    parts = []
    pins = unary_union([G.circle(sx, 0, 2.05, 24) for sx in (-ALIGN_PIN_X, ALIGN_PIN_X)])
    seen = {}
    for k, (name, mat, w, d) in enumerate(BASE_LAYERS):
        z = k * tW6
        if name in seen:
            seen[name].poses.append(flat(0, 0, z))
            continue
        shp = G.rrect(w, d, BASE_R, -w / 2, -d / 2)
        if name in ("base_stripe", "base_body"):
            shp = shp.difference(pins)
        if name in ("base_slot", "base_deck"):
            shp = shp.difference(unary_union(wave_slots + post_slots))
        note = {
            "base_bottom": "Bottom layer (largest). Solid; stick the felt bumpers under it.",
            "base_stripe": "Birch stripe layer, 2nd from the bottom. Has the 2 alignment-pin holes.",
            "base_body": "4 identical walnut layers (3rd to 6th). The name plate sits on these; the top "
                         "one is the floor the wave tabs rest on.",
            "base_slot": "7th layer: same slots as the deck, so the waves sit 12.6 mm deep.",
            "base_deck": "Top layer with the 5 wave slots and 2 post slots.",
        }[name]
        p = Part(name, mat, shp, poses=[flat(0, 0, z)], note=note)
        seen[name] = p
        parts.append(p)
    return parts


def name_plate():
    W, H = 214.0, 21.0
    plate = G.rrect(W, H, 2.0)
    holes = unary_union([G.circle(7.0, H / 2, 1.0, 20), G.circle(W - 7.0, H / 2, 1.0, 20)])
    txt = G.text(PLATE_TEXT, "sans", 6.6, W / 2, H / 2 - 3.3, "center", 0.4, W - 34)
    eng = unary_union([txt, G.border_line(W, H, 1.4, 0.4, r=1.2)])
    body_d = BASE_LAYERS[2][3]
    y_front = -body_d / 2
    z0 = 2 * tW6 + (4 * tW6 - H) / 2
    p = Part("name_plate", "acrylic_gold_3", plate.difference(holes), engrave=eng,
             poses=[upright(-W / 2, y_front, z0)],
             engrave_render="eng_dark",
             note="Gold mirror acrylic plate (Ponoko), REVERSE-engraved: engrave the mirror backing on the "
                  "BACK face (mirror the engraving layer), so the letters show the dark walnut through clear "
                  "acrylic, dark text on gold. "
                  "Stick on the base front (on the 4 body layers) with the VHB strip; tap the 2 "
                  "brass escutcheon pins through the end holes.")
    heads = Component("plate_pin_head", "cyl", (1.8, 1.2), "brass",
                      [Pose((x, y_front - tRM, z0 + H / 2), (90, 0, 0)) for x in (-W / 2 + 7, W / 2 - 7)])
    return p, heads


# ------------------------------------------------------------------ product
@product
def swim_waves():
    parts, wave_slots = [], []
    shapes = {}
    for i, w in enumerate(WAVES):
        shapes[w["name"]] = wave_shape(w)
        for x in w["tabs"]:
            wave_slots.append(slot_rect(x, wave_y(i), TAB_W, tA3))
    # waves (front first)
    fixkit_post.reset(SLUG)
    for i, w in enumerate(WAVES):
        shp = shapes[w["name"]]
        eng = front_engraving(shp) if i == 0 else None
        shade = ["clear", "light blue", "medium blue", "medium-deep blue", "dark blue"][i]
        photo = None
        if w["name"] in WAVE_INK:
            lo, hi = WAVE_INK[w["name"]]
            x0, z0, x1, z1 = shp.bounds
            n = 16
            bands = []
            for k in range(n):
                f = k / (n - 1)
                col = tuple(int(lo[c] + (hi[c] - lo[c]) * f) for c in range(3))
                bands.append((box(x0 - 1, z0 + (z1 - z0) * k / n - 0.5, x1 + 1, z0 + (z1 - z0) * (k + 1) / n + 0.5)
                              .intersection(shp), col))
            fixkit_post.uv_print(SLUG, w["name"], shp, bands, bg=lo, trans=0.85)
            photo = shp.buffer(-0.01)
        note = (f"Wave {i + 1} of 5 ({shade}), {'front' if i == 0 else 'back' if i == 4 else 'middle'}. "
                + ("Clear acrylic; frosted swimmer, spray and water engraved on the front face." if eng is not None
                   else f"Clear acrylic UV-printed with uv_print/{w['name']}_600dpi.png (translucent {shade} "
                        "gradient, no white underbase), printed on the back face, then cut."))
        parts.append(Part(w["name"], w["mat"], shp, engrave=eng, photo=photo, poses=[upright(0, wave_y(i), 0)],
                          note=note))
    # keeper posts in front of the clear wave
    ps, ph = POST
    yb_post = wave_y(0) - tA3
    parts.append(Part("keeper_post", "walnut_6", G.rect(ps, ph + TAB_D),
                      poses=[upright(x - ps / 2, yb_post, ZD - TAB_D) for x in POST_X],
                      note="2 identical square posts; push into the small square slots in front of "
                           "the clear wave."))
    post_slots = [G.rect(ps + SC, ps + SC, x - ps / 2 - SC / 2, yb_post - ps - SC / 2) for x in POST_X]
    parts += base_parts(wave_slots, post_slots)
    plate, heads = name_plate()
    parts.append(plate)

    comps = [heads,
             Component("align_pin", "cyl", (2.0, 30.0), "brass",
                       [Pose((sx, 0, tW6 + 0.5), (0, 0, 0)) for sx in (-ALIGN_PIN_X, ALIGN_PIN_X)])]

    # every part must fit Pololu's 305 x 508 mm sheet
    for p in parts:
        bx0, by0, bx1, by1 = p.shape.bounds
        a, b = sorted((bx1 - bx0, by1 - by0))
        assert a <= SHEET[0] and b <= SHEET[1], f"{p.name} {a:.0f} x {b:.0f} mm exceeds the sheet"

    bw, bd = BASE_LAYERS[0][2], BASE_LAYERS[0][3]
    top_z = max(s.bounds[3] for s in shapes.values())
    span = (min(s.bounds[0] for s in shapes.values()), max(s.bounds[2] for s in shapes.values()))
    summary = (f"Swim waves trophy, {bw:.0f} x {bd:.0f} mm footprint, {top_z:.0f} mm tall "
               f"({bw / 25.4:.1f} x {bd / 25.4:.1f} x {top_z / 25.4:.1f} in). Five breaking-wave acrylic "
               f"layers ({span[1] - span[0]:.0f} mm across; a clear front wave and four clear waves UV-printed in "
               f"translucent light-to-dark blue gradients) stand in slots in a laminated walnut base with a "
               f"birch stripe. The front clear wave has a frosted {STROKE} swimmer cresting the water with "
               f"spray. Gold mirror name plate: {PLATE_TEXT}.")
    fulfil = """

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| UV-print the 4 blue waves (one fixed layout, `uv_print/*.png`), cut all 5 clear acrylic waves, engrave the front wave | Pololu | One $50 UV setup ever (the layout never changes). Leave the masking film on the front wave. |
| Cut the walnut base layers, posts, birch stripe and the gold mirror plate; engrave the plate | Ponoko | Everything comes off the laser finished: no stain, paint, sanding or gluing by us. |
| Pack the sheets / loose parts in a kit box with the printed assembly card | Fabricator (Ponoko ships to Pololu, or both to Andrew) | Plate and keeper posts in a small bag. Waves interleaved with their film on. |
| Hardware bag: 2 brass dowel pins 4 x 30 mm, 2 brass escutcheon pins, 1 VHB strip 15 x 180 mm, 4 felt bumpers, 15 ml wood glue | Hardware supplier (McMaster-Carr / Amazon) drop-ships, or the fabricator stocks pre-made bags | All standard catalogue sizes. |
| Glue the 8-layer base, stand the waves and posts, fit the plate | Customer | About 1 h plus clamp/weight time; no tools beyond a clamp or heavy books and a small hammer or spoon. |
| Personalise the plate text, re-run the generator, send files | Andrew | ~5 min per order (edit PLATE_TEXT / STROKE, `python run_kits.py swim-waves`, upload SVGs). |

**Still needs Andrew's hands:** (1) the per-order text edit + file upload, and (2) pairing the hardware bag with the laser box if the supplier and fabricator ship separately.
Ideas to remove them: (1) a website form that writes the plate text (and stroke choice) straight into the generator and emails the SVGs to the fabricator; (2) have the fabricator stock pre-packed hardware bags (one supplier order a quarter) so a single box ships.
"""
    return Product(
        SLUG, "Swim Waves Trophy", 109, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=[
            "2 x brass dowel pin, 4 mm dia x 30 mm (ISO 2338 / McMaster 'brass dowel pin'), hidden "
            "alignment pins in the base stack (layers 2-6)",
            "2 x brass escutcheon pin #18 x 1/2 in (round head) for the name plate",
            "1 x 3M VHB double-sided tape strip, 15 x 180 mm, for the name plate",
            "Wood glue (Titebond II), about 15 ml, for the 8 base layers",
            "4 x 10 mm self-adhesive felt bumpers under the base",
        ],
        assembly=[
            "Peel the masking film off both sides of all 5 acrylic waves. Handle the engraved clear wave "
            "by its edges.",
            "Base: lay the large walnut bottom layer flat. Spread a thin coat of wood glue and lay the "
            "birch stripe layer on it, centred (it is 1.5 mm smaller all round).",
            "Push the 2 brass alignment pins into the holes in the birch layer. Glue the 4 walnut body "
            "layers on top one at a time, threading each over the pins so the edges line up flush.",
            "Glue the slotted layer and then the deck (the smallest layer) on top, each centred, so the "
            "base steps in slightly at the bottom and top. Before the glue sets, push one wave tab through "
            "each deck slot into the layer below to line up the slots, then take it out. Weigh the base "
            "down flat for 1 hour.",
            "Stand the waves in the base from the back: darkest blue wave in the back slot pair, then the "
            "two medium blue waves, the light blue wave, and the engraved clear wave in the front slots, "
            "engraved side facing you. Each wave's curling crest goes to the right. Press each down until "
            "its bottom edge sits on the deck.",
            "Push the 2 walnut keeper posts into the small square slots just in front of the clear wave.",
            "Stick the VHB strip on the back of the name plate, press it centred on the base front (on the "
            "4 body layers), and tap the 2 brass escutcheon pins through its end holes. Stick the felt "
            "bumpers under the base.",
        ],
        sample_text=PLATE_TEXT,
        personalization="Name plate: team, event and title (one line, up to ~40 characters). Stroke: "
                        "set STROKE (freestyle, butterfly; add more in STROKES).",
        process_notes=(
            "AUDIT FIX 2026-10-29 (audit 2 #42): the 3 blue acrylic stocks became UV print: waves 2-5 are "
            "clear acrylic 3 mm UV-printed on the back face with translucent blue gradients (no white "
            "underbase, so they stay see-through), light at the front to cobalt at the back, one fixed "
            "layout for every order. The swimmer is redrawn as traced Codex line art "
            "(art/swim-waves/swimmer.png): a frosted splash figure with cap, goggles, reaching arm, droplets "
            "and curling water, instead of the clip-art outline. Maple stripe -> birch; the gold/black "
            "plastic plate -> gold mirror acrylic. The base stays a stepped laminated stack (no tapered "
            "finger box: that needs bevel cuts). Vendor split: Pololu cuts the 5 clear acrylic waves, "
            "UV-prints waves 2-5 ($50 setup once) and engraves the front wave: clear acrylic and UV print "
            "are Pololu stock. Ponoko cuts the walnut 6.4 base layers and posts (Pololu has no walnut), the "
            "birch 6 stripe (kept on the walnut order so the base is one shipment) and the gold mirror "
            "plate (the only Ponoko acrylic colour). No paint, stain or solvent work by anyone. "
            "Price $109 is a retail guess; costing.py (batch 10) puts the cost well above it because of "
            "the 8-layer walnut base cut length: see the audit cost note. Test-fit one 12.6 mm wave slot." + fulfil),
    )
