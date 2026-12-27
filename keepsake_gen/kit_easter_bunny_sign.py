"""Profit kit (round 10, #92): one-piece birch bunny silhouette door sign, "HOPPY EASTER — THE NGUYENS".

Concept: 09_Ideabook/concepts/round10/92-easter-bunny-sign.png (round10/PROMPT.md concept 92).

ONE laser part: a birch bunny silhouette (traced: wide rounded body, two tall ears) with two small holes in the ears for the
hanging twine. The top face is engraved with a fine-line floral wreath round the body, the greeting and the
family name under a short rule.

Parameters: GREETING (1-2 lines) and FAMILY.
World: sign hanging on a door (plane y = 0, front toward -Y), bottom of the body at z = 0, mm.
"""
import math
import os

from shapely import affinity
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

import geom as G
import r10_art as A
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "easter-bunny-sign"
GREETING = ["HOPPY", "EASTER"]
FAMILY = "THE NGUYENS"
FONT = "serif_book"
MAT = "birch_3"          # audit FIX: was maple_3 (Pololu stocks birch, not maple)
BODY_R, HEAD_R = 86.0, 60.0
BODY_C, HEAD_C = (0.0, BODY_R), (0.0, 2 * BODY_R + HEAD_R * 0.28)
HOLE_R = 2.6
LW = 0.4
HW_COST = 0.50   # ESTIMATE: 1 m natural jute twine $0.25, 2 felt bumper dots $0.10, tissue $0.15
tS = T(MAT)


# ------------------------------------------------------------------ audit FIX 2026-10-30 (AUDIT_3 #92)
# The procedural circle-stack read as a snowman and the two hang holes read as eyes. The outline is now a
# traced Codex silhouette (art/easter-bunny-sign/bunny.png: wide rounded body, tall ears), the hang holes sit
# high in the ears, and the sparse vine is replaced by a dense traced floral wreath (wreath.png).
SIGN_H = 375.0                    # overall height (mm)
WREATH_W = SIGN_H * 0.515                  # traced wreath width before it is trimmed to the body
WREATH_Y0 = SIGN_H * 0.03                  # bottom of the wreath above the sign's bottom edge
HOLE_R = 2.6
CHECK = True
HOLE_FROM_TOP = 26.0              # hole centre below each ear tip


def silhouette_raw():
    from trace_art import art
    g = art("easter-bunny-sign/bunny", height=SIGN_H, cx=0.0, cy=SIGN_H / 2)
    g = g.buffer(2.0, quad_segs=12).buffer(-4.0, quad_segs=12).buffer(2.0, quad_segs=12)   # smooth the trace
    from shapely import affinity as _af
    m = _af.scale(g, -1, 1, origin=(0, 0))                                                   # exact symmetry
    return g.intersection(m).buffer(0)


def hole_centres(s):
    out = []
    minx, miny, maxx, maxy = s.bounds
    for side in (-1, 1):
        half = s.intersection(G.rect(200, 400, 0 if side > 0 else -200, 0))
        top = half.intersection(G.rect(400, 60, -200, maxy - 60))
        tx = top.centroid.x
        y = maxy - HOLE_FROM_TOP
        # centre of the ear's width at that height
        band = half.intersection(G.rect(400, 1.0, -200, y - 0.5))
        bx0, _, bx1, _ = band.bounds
        out.append(((bx0 + bx1) / 2, y))
    return out


def body_centre(s):
    """Centre of the wide lower body: widest row of the silhouette in its bottom 45%."""
    minx, miny, maxx, maxy = s.bounds
    best = (0, 0)
    for k in range(10, 90):
        y = miny + (maxy - miny) * 0.45 * k / 90
        band = s.intersection(G.rect(400, 1.0, -200, y - 0.5))
        w = band.bounds[2] - band.bounds[0] if not band.is_empty else 0
        if w > best[0]:
            best = (w, y)
    return 0.0, best[1], best[0]


def silhouette():
    s = silhouette_raw()
    holes = [Point(x, y).buffer(HOLE_R, quad_segs=16) for x, y in hole_centres(s)]
    return s.difference(unary_union(holes))


def wreath(s):
    from trace_art import art
    g = art("easter-bunny-sign/wreath", width=WREATH_W, cx=0.0, cy=0.0)
    x0, y0, x1, y1 = g.bounds
    g = affinity.translate(g, 0.0, WREATH_Y0 - y0)
    g = G.drop_small_holes(g, 1.0)
    h = y1 - y0
    return g.intersection(s.buffer(-7.0)), (0.0, WREATH_Y0 + 0.66 * h)


def engrave(greeting=GREETING, family=FAMILY):
    s = silhouette_raw()
    wr, (cx, cy) = wreath(s)
    y = 0.0
    rows = []
    for t in greeting:
        rows.append(G.text(t, FONT, 13.0, 0, y, "center", 0.7, max_w=92.0))
        y -= 20.0
    rows.append(G.line_rect(-8.0, y + 8.0, 8.0, y + 8.0, 0.8))
    rows.append(G.text(family, FONT, 6.5, 0, y - 6.0, "center", 0.8, max_w=90.0))
    txt = G.fit_block_center(unary_union(rows), cx, cy + 3.5)
    if CHECK and txt.distance(wr) < 4.0:
        raise ValueError("greeting too long for the wreath")
    return wr, txt


INK = (74, 44, 24)              # dark walnut-brown UV ink: reads like a deep engraving on birch


def uv_texture(outline, wr):
    """Production print file (wreath only) via fixkit_post, then a render texture with a birch-grain ground
    (fixkit_post paints a flat ground, which would make the sign look like plastic)."""
    import random
    import fixkit_post
    from PIL import Image, ImageDraw, ImageFilter
    from geom import polys
    fixkit_post.reset(SLUG)
    fixkit_post.uv_print(SLUG, "bunny_sign", outline, [(wr, INK)], bg=(255, 255, 255))
    x0, y0, x1, y1 = outline.bounds
    k = 6.0
    W, H = int(round((x1 - x0) * k)), int(round((y1 - y0) * k))
    im = Image.new("RGB", (W, H), (246, 233, 211))
    d = ImageDraw.Draw(im)
    rnd = random.Random(92)
    for _ in range(260):                                   # soft birch grain streaks
        y = rnd.uniform(0, H)
        c = rnd.randint(10, 26)
        col = (246 - c, 233 - c - 4, 211 - c - 10)
        pts = [(x, y + 6 * math.sin(x / rnd.uniform(90, 260) + rnd.uniform(0, 6))) for x in range(0, W + 40, 40)]
        d.line(pts, fill=col, width=rnd.randint(2, 6))
    im = im.filter(ImageFilter.GaussianBlur(2.2))
    d = ImageDraw.Draw(im)
    f = lambda c: [((x - x0) * k, (y1 - y) * k) for x, y in c]
    mk = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mk)
    for q in polys(wr):
        md.polygon(f(q.exterior.coords), fill=255)
        for r in q.interiors:
            md.polygon(f(r.coords), fill=0)
    im.paste(Image.new("RGB", (W, H), INK), (0, 0), mk)
    im.save(os.path.join(fixkit_post.ROOT, "05_3D_Models", SLUG, "uv", "bunny_sign.png"))


NOTES = "Profit-designed round 10 kit. Price $65 is a guess (personalised wooden Easter door signs retail ~$35-65).\n\nCost (ESTIMATE, COSTING.md method and rates, batch of 10): birch 3.2 cut + material + text engraving $16.12 + UV print of the wreath $3.85 + UV setup $5.00 ($50 per layout over 10) + twine, pads, tissue $0.50 + box $4 + card fee $2.19 = $31.65 per kit, **51.3% margin at $65** (was $59 / 50.2%).\n\nAUDIT FIX 2026-10-30 (AUDIT_3 #92): the outline is a traced Codex bunny (wide rounded body, tall ears; art/easter-bunny-sign/bunny.png), not a circle stack; the hang holes moved up into the ears so they no longer read as eyes; the wreath is the concept's dense floral ring (traced wreath.png); maple -> birch. As a raster engraving the dense wreath would cost ~$43, so it is UV PRINTED in dark brown (one fixed layout for every order) and only the personalised text is engraved. Price $59 -> $65; the sign is 375 mm tall (was 357).\n\nVendor split: everything at Pololu in one order: birch 3.2 mm (stock), cut, engrave and UV print. No Ponoko part. Twine and pads from the hardware supplier.\n\n\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Cut + engrave, pack with the twine/pads bag | Fabricator (e.g. Pololu) | |\n| Twine, pads | Hardware supplier | Pre-counted bags to the fabricator |\n| Thread twine, hang | Customer | 2 minutes |\n| Per-order personalisation into the SVG | Andrew | A web order form that fills the parameters and re-runs `python run_kits.py easter-bunny-sign` removes it |\n"


@product
def easter_bunny_sign(greeting=None, family=FAMILY):
    greeting = greeting or GREETING
    s = silhouette()
    minx, miny, maxx, maxy = s.bounds
    wr, txt = engrave(greeting, family)
    wx0, wy0, wx1, wy1 = wr.bounds
    part = Part("bunny_sign", MAT, s, engrave=txt, photo=G.rect(wx1 - wx0, wy1 - wy0, wx0, wy0).intersection(s),
                poses=[upright(0.0, -1.0, 0.0)],
                note="One birch 3.2 bunny. Greeting and family name ENGRAVED on the top (front) face; the floral "
                     "wreath is UV PRINTED in dark brown on the same face (one fixed layout for every order: "
                     "uv_print/bunny_sign_600dpi.png, white = no ink). The two 5 mm holes high in the ears take "
                     "the jute hanging twine.")
    uv_texture(s, wr)
    (hx0, hy), (hx1, _) = hole_centres(silhouette_raw())
    ang = math.degrees(math.atan2(abs(hx1), 120.0))
    comps = [Component("jute_twine", "cyl", (1.2, math.hypot(hx1, 120.0)), "pine",
                       [Pose((hx0, 0.8, hy), (0, ang, 0)), Pose((hx1, 0.8, hy), (0, -ang, 0))]),
             Component("door_hook", "box", (12.0, 14.0, 10.0), "black_metal", [Pose((-6.0, 2.0, hy + 120.0))])]
    W, H = maxx - minx, maxy - miny
    summary = (f"Easter bunny door sign, {W:.0f} x {H:.0f} x {tS} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): one birch "
               f"3.2 mm bunny silhouette with a dense floral wreath (UV printed) round the engraved "
               f"\"{' '.join(greeting)}\" and \"{family}\", hung on jute twine through holes in the ears.")
    prod = Product(
        SLUG, "Hoppy Easter Bunny Door Sign", 65, "seasonal", summary, [part], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["1 m natural jute twine (3 mm)", "2 clear felt bumper dots for the back (stop door scuffs)"],
        assembly=[
            "Thread the twine through the two holes from the back and knot each end at the back.",
            "Stick the two bumper dots on the back at the bottom of the body.",
            "Hang it on a door hook or wreath hanger. Indoors or a covered porch; it is not weatherproof.",
        ],
        sample_text=" / ".join(greeting) + f" / {family}",
        personalization="GREETING (1-2 short lines, up to ~8 characters each, e.g. HOPPY / EASTER) and FAMILY "
                        "(up to ~16 characters, e.g. THE NGUYENS).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = max(W, H)
    return prod
