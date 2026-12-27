"""Round 14 (concepts 180-184: wine cork holder, business card holder, phone stand, classroom door sign,
BOO sign) - shared helpers, drawn as our own geometry.

Not a kit module (no @product); imported by kit_wine_cork_holder.py, kit_business_card_holder.py,
kit_phone_stand_bulk.py, kit_classroom_door_sign.py and kit_boo_sign.py.

* side(): pose for a profile part standing in the YZ plane (local x -> world +Y, local y -> world Z).
* rib_profile / lip_panel: the cross-lap "lip panel + two ribs" desk stand (card holder, phone stand).
  The ribs carry a floor ledge and a sloped backrest; the panel is the front lip and carries the engraving.
* tooth_emblem, apple, pencil, ghost: silhouettes / icons (no font glyphs).
* islands(): pieces in a cut part (cut-out words must be 1).
* glb_check(): check_glb.check() on our own slugs only (does not rewrite GLB_VALIDATION.md).
Costing goes through r12_corp.cost_per_unit via r13_xmas_b.b2b_notes / r13_home.profit_notes.
"""
import math
import os

from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

import geom as G
import r10_art as A
import r13_xmas_b as XB
from model import SLOT_CLEARANCE, Component, Pose

FONT_HEAD = "sans_bold"


# ------------------------------------------------------------------ poses
def side(x, y, z):
    """Profile part standing in the YZ plane: local x -> world +Y (depth, away from the camera),
    local y -> world Z, thickness from world x toward +X."""
    return Pose((x, y, z), (90, 0, 90))


# ------------------------------------------------------------------ cross-lap desk stand
def rib_profile(t_panel, panel_h, floor_z, floor_d, angle, back_len, foot_x, nose=3.0, behind=3.0,
                top_w=9.0, arch=None):
    """Side rib, local x = depth from the front (0 = nose), y = height.
    - nose block (x 0 .. nose + slot + behind): full panel height behind the panel, but only half height in
      front of / through it (an open step), so it locks into the panel's bottom slots without hiding its face;
    - a floor ledge at floor_z, floor_d deep, behind the nose;
    - a backrest edge rising from the back of the floor at `angle` degrees from horizontal, back_len long;
    - a straight back edge from the top of the backrest down to the desk at x = foot_x;
    - optional arch (width, rise) cut up from the bottom edge under the floor (lighter look).
    Returns (shape, info dict with slot x, backrest start/top)."""
    slot = t_panel + SLOT_CLEARANCE
    x_slot = nose
    x_f0 = nose + slot + behind
    x_b = x_f0 + floor_d
    a = math.radians(angle)
    top = (x_b + back_len * math.cos(a), floor_z + back_len * math.sin(a))
    # upper half: the rib starts behind the panel (open step), so nothing covers the panel's face;
    # lower half: the rib runs through the panel's bottom slot and shows a short nose in front of it
    pts = [(0, 0), (foot_x, 0), (top[0] + top_w, top[1]), top, (x_b, floor_z), (x_f0, floor_z),
           (x_f0, panel_h), (x_slot + slot, panel_h), (x_slot + slot, panel_h / 2), (0, panel_h / 2)]
    s = Polygon(pts).buffer(0)
    # round the outside corners a little (inside corners stay crisp)
    s = s.buffer(-1.2, join_style="round", quad_segs=6).buffer(1.2, join_style="round", quad_segs=6)
    if arch:
        aw, ah = arch
        cx = (x_f0 + foot_x) / 2 + 4.0
        s = s.difference(G.ellipse(cx, 0.0, aw / 2, ah, 64))
    return s, dict(x_slot=x_slot, slot=slot, x_floor0=x_f0, x_back=x_b, top=top)


def lip_panel(w, h, rib_x, t_rib, corner=3.0, notch=None):
    """Front lip panel w x h (lower-left at 0, 0) with cross-lap slots up from the bottom edge (half height)
    at each rib centre in rib_x; optional centre notch (width, height) in the bottom edge."""
    slot = t_rib + SLOT_CLEARANCE
    s = G.rrect(w, h, corner)
    cuts = [G.rect(slot, h / 2 + 0.01, x - slot / 2, -0.01) for x in rib_x]
    if notch:
        nw, nh = notch
        cuts.append(G.rrect(nw, nh + 3, 3.0, w / 2 - nw / 2, -3))
    return s.difference(unary_union(cuts))


# ------------------------------------------------------------------ icons / silhouettes
def tooth_emblem(cx, cy, d, ring_w=2.2):
    """Round emblem: a 2.2 mm ring with a filled molar inside (overall diameter d)."""
    r = d / 2
    ring = Point(cx, cy).buffer(r, quad_segs=24).difference(Point(cx, cy).buffer(r - ring_w, quad_segs=24))
    tooth = XB.tooth(cx, cy - 0.2, (r - ring_w - 1.6) * 2 * 0.95)
    return unary_union([ring, tooth])


def apple(cx, cy, w, leaf=True):
    """Apple silhouette, body width w, centred on (cx, cy) (body centre). Stem and one leaf on top,
    a dimple at the top, slightly narrower bottom."""
    s = w / 100.0
    body = [(0, 40), (12, 46), (27, 47), (40, 40), (48, 26), (50, 8), (46, -14), (38, -32), (26, -44),
            (13, -47), (0, -42), (-13, -47), (-26, -44), (-38, -32), (-46, -14), (-50, 8), (-48, 26),
            (-40, 40), (-27, 47), (-12, 46)]
    p = Polygon(A.chaikin(body, 3, closed=True)).buffer(0)
    parts = [p]
    stem = A.ln([(0, 36), (2, 50), (6, 60)], 7.0)
    parts.append(stem)
    if leaf:
        lf = A.place(A.lens(34, 0.48), 6, 54, 28)
        parts.append(lf)
    g = unary_union(parts)
    g = g.buffer(1.0, quad_segs=6).buffer(-1.0, quad_segs=6)
    return A.place(g, cx, cy, 0, s)


def apple_shine(cx, cy, w, sw=2.6):
    """Engraved highlight arc for the apple() above (same cx, cy, w)."""
    s = w / 100.0
    pts = [(-36, 6), (-34, 20), (-26, 31)]
    return A.place(A.ln(A.chaikin(pts, 3), sw / s), cx, cy, 0, s)


def pencil(x0, y0, length, h, eraser=26.0, ferrule=18.0, cone=52.0, lead=16.0):
    """Horizontal pencil silhouette, eraser end at x0, tip pointing +x, body from y0 to y0 + h.
    Returns (outline, info) - info carries the x positions of the parts for engraving."""
    yc = y0 + h / 2
    xe1 = x0 + eraser
    xf1 = xe1 + ferrule
    xb1 = x0 + length - cone
    tip = x0 + length
    er = G.rrect(eraser + 6, h - 8, 7.0, x0, y0 + 4)                         # eraser (slightly slimmer)
    fe = G.rrect(ferrule, h + 6, 2.0, xe1, y0 - 3)                             # ferrule (slightly taller)
    body = G.rect(xb1 - xf1 + 0.02, h, xf1 - 0.01, y0)
    cone_p = Polygon([(xb1, y0), (tip, yc), (xb1, y0 + h)])
    g = unary_union([er, fe, body, cone_p])
    # little notches top and bottom of the ferrule read as its crimped bands (cut, not engraved)
    notches = [G.circle(xe1 + ferrule * f, y, 2.2, 16) for f in (0.33, 0.67) for y in (y0 - 3, y0 + h + 3)]
    g = g.difference(unary_union(notches))
    # blunt the very tip to a 2.4 mm flat so the web rule holds
    g = g.difference(G.rect(10, h, tip - 1.6, y0))
    lead_x0 = tip - lead
    return g, dict(xf1=xf1, xb1=xb1, tip=tip - 1.6, lead_x0=lead_x0, yc=yc)


def pencil_lead(info, h, cone):
    """Filled graphite tip (engraved) for pencil(): the last part of the cone."""
    tip, yc, lx = info["tip"], info["yc"], info["lead_x0"]
    k = (tip + 1.6 - lx) / cone                      # half-height of the cone at the lead start, as a share
    hy = h / 2 * k
    return Polygon([(lx, yc - hy), (tip, yc - 1.0), (tip, yc + 1.0), (lx, yc + hy)])


def pencil_shavings_line(info, h, cone, w=2.2):
    """Scalloped engraved line where the paint meets the sharpened wood (cone start)."""
    xb1, yc = info["xb1"], info["yc"]
    pts = []
    n = 4
    for i in range(n * 8 + 1):
        u = i / (n * 8)
        y = yc - h / 2 + 2 + (h - 4) * u
        x = xb1 + 4 + 5 * abs(math.sin(math.pi * n * u))
        pts.append((x, y))
    return A.ln(pts, w)


def ghost(cx, base_y, h, wave=4, eye_r=None, arms=True):
    """Ghost silhouette h tall from base_y (bottom of the hem), centred on cx: domed head, body widening
    toward a wavy hem of `wave` lobes, small waving arms (True = both, or "left" / "right"). Eyes and an 'O'
    mouth are holes (cut through)."""
    w = h * 0.72
    r = w / 2
    head_cy = base_y + h - r
    pts = []
    # dome (left to right over the top)
    for i in range(41):
        a = math.pi - math.pi * i / 40
        pts.append((cx + r * math.cos(a), head_cy + r * math.sin(a)))
    # right side flares slightly down to the hem
    pts += [(cx + r * 1.04, head_cy - h * 0.20), (cx + r * 1.12, base_y + h * 0.16)]
    # wavy hem, right to left: `wave` round lobes
    lob = 2 * r * 1.12 / wave
    x_r = cx + r * 1.12
    for k in range(wave):
        xa = x_r - k * lob
        for j in range(1, 13):
            u = j / 12
            x = xa - lob * u
            y = base_y + (h * 0.10) * (1 - math.sin(math.pi * u))
            pts.append((x, y))
    pts += [(cx - r * 1.12, base_y + h * 0.16), (cx - r * 1.04, head_cy - h * 0.20)]
    g = Polygon(pts).buffer(0)
    if arms:
        sides = ("left", "right") if arms is True else (arms,)
        a = []
        if "left" in sides:
            a.append(A.place(G.ellipse(0, 0, h * 0.16, h * 0.075, 32), cx - r * 1.02, head_cy - h * 0.14, 35))
        if "right" in sides:
            a.append(A.place(G.ellipse(0, 0, h * 0.16, h * 0.075, 32), cx + r * 1.02, head_cy - h * 0.05, -40))
        g = unary_union([g] + a)
    g = g.buffer(1.5, quad_segs=6).buffer(-1.5, quad_segs=6)
    er = eye_r or h * 0.065
    eyes = [G.ellipse(cx + dx, head_cy + h * 0.02, er, er * 1.45, 32) for dx in (-r * 0.38, r * 0.38)]
    mouth = G.ellipse(cx, head_cy - h * 0.22, er * 1.05, er * 1.5, 32)
    return g.difference(unary_union(eyes + [mouth]))


def islands(g):
    return len(G.polys(g))


# ------------------------------------------------------------------ render props (components)
def shadow_box(name, W, H, D, rail, x0, y0, z0=0.0, mat="black_metal", glass=True, back="hardboard", slot=None):
    """Bought deep shadow box standing upright, outside W (x) x D (y) x H (z), front at y0 (toward -Y),
    frame rails `rail` wide. slot=(w, d): a closed top with a centred drop slot w x d."""
    out = [
        Component(f"{name}_back", "box", (W, 3.0, H), back, [Pose((x0, y0 + D - 3.0, z0))]),
        Component(f"{name}_side", "box", (rail, D, H), mat, [Pose((x0, y0, z0)), Pose((x0 + W - rail, y0, z0))]),
        Component(f"{name}_bottom", "box", (W - 2 * rail, D, rail), mat, [Pose((x0 + rail, y0, z0))]),
    ]
    if slot:
        sw, sd = slot
        top_t = rail * 0.45
        zt = z0 + H - top_t
        out.append(Component(f"{name}_top", "box", ((W - sw) / 2, D, top_t), mat,
                             [Pose((x0, y0, zt)), Pose((x0 + (W + sw) / 2, y0, zt))]))
        out.append(Component(f"{name}_top_strip", "box", (sw, (D - sd) / 2, top_t), mat,
                             [Pose((x0 + (W - sw) / 2, y0, zt)), Pose((x0 + (W - sw) / 2, y0 + (D + sd) / 2, zt))]))
    if glass:
        out.append(Component(f"{name}_glass", "box", (W - 2 * rail, 2.0, H - 2 * rail), "glass",
                             [Pose((x0 + rail, y0 + 6.0, z0 + rail))]))
        out.append(Component(f"{name}_front_rail", "box", (W, 6.0, rail), mat,
                             [Pose((x0, y0, z0)), Pose((x0, y0, z0 + H - rail))]))
    return out


def corks(name, x0, x1, y0, y1, z0, fill_h, r=11.5, L=44.0, seed=3):
    """Wine corks lying in a heap inside a box (render only): rows of cylinders lying along x / y."""
    import random
    rnd = random.Random(seed)
    poses = []
    z = z0 + r
    row = 0
    while z < z0 + fill_h:
        x = x0 + 2 + (r if row % 2 else 0)
        while x + L < x1:
            ang = rnd.uniform(-18, 18)
            y = rnd.uniform(y0 + r + 1, max(y0 + r + 1.5, y1 - r - 1))
            poses.append(Pose((x, y, z), (0, 90, ang)))
            x += L + rnd.uniform(1.0, 5.0)
        z += 2 * r * 0.88
        row += 1
    return [Component(name, "cyl", (r, L), "pale_photo", poses)], len(poses)


def pumpkin(name, x, y, r, h=None):
    """Squat pumpkin (torus body + stem), resting on z = 0 (render only)."""
    tube = (h or r * 1.2) / 2
    return [Component(f"{name}_body", "torus", (max(r - tube, 1.0), tube), "ochre_photo", [Pose((x, y, tube))]),
            Component(f"{name}_stem", "cyl", (tube * 0.18, tube * 0.7), "forest_photo",
                      [Pose((x, y, tube * 1.75))])]


# ------------------------------------------------------------------ GLB check (own slugs only)
def glb_check(slugs):
    import check_glb
    ok = True
    for s in slugs:
        p = os.path.join(check_glb.MODELS, s, f"{s}.glb")
        if not os.path.exists(p):
            print(f"MISSING {s}")
            ok = False
            continue
        problems, mats, mb, draco, nimg = check_glb.check(p)
        ok &= not problems
        print(("OK   " if not problems else "FAIL ") + f"{s:24} {mb:5.2f} MB draco={draco} textures={nimg} "
              f"materials={len(mats)} " + "; ".join(problems))
    return ok


if __name__ == "__main__":
    import sys
    sys.exit(0 if glb_check(sys.argv[1:]) else 1)
