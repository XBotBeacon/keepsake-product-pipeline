"""Round 15 kit (#206): family handprints, layered colour acrylic on a white birch panel in a walnut frame.

Concept (09_Ideabook/concepts/round15/PROMPT.md #206, written, no picture): "each family member's real handprint
(traced from their photo or scan) cut in a different coloured acrylic (dad blue, mom purple, kid green, baby
yellow). The handprints overlap from largest to smallest on a white birch panel with each name engraved in the
palm, in a walnut frame engraved "OUR FAMILY — 2026". On a wall."

Stack (front to back; every part drawn in ONE frame: x centred, y up from the frame's bottom edge, mm):
  hands      one per family member, 3 mm acrylic, overlapping in a row from the largest (back, left) to the
             smallest (front, right): each sits one 3 mm level above the previous one and its thumb rests on
             the bigger hand's little-finger side. Name frost-engraved in the palm.
             Colours: dad BLUE, mom PURPLE, kid GREEN = Ponoko 3 mm stock acrylic (3 colours, the rule's limit);
             baby YELLOW = white 3 mm acrylic flood-printed yellow at Pololu (UV, a fixed stock run), so the
             kit still has only 3 coloured acrylics. Engraving the name through the yellow ink shows the white
             acrylic underneath (white letters).
  spacers    1/8 in double-sided foam squares (bought), stacked 1-3 high under each raised hand where it floats.
  panel      white (Baltic) birch 3 mm, natural (default) or UV white-washed (option), tiny engraved locating
             dots hidden under the hands; glued on the walnut frame board.
  frame      walnut 6.4 mm frame board (Ponoko): a 24 mm walnut border round the raised panel, 38 mm at the
             bottom, engraved "OUR FAMILY — 2026"; 2 keyhole pockets (hidden under the panel).
  back       2 birch 3 mm keyhole plates + 2 bumpers.
Hands: family_handprints_hands.py (hand-drawn anatomical outlines: man / woman / child / baby), or the member's
own hand traced from a phone photo (art:<name>, see process_notes: photo on paper -> rembg -> trace_art).

    python run_kits.py family-handprints
    python kit_family_handprints.py --csv orders.csv [--name batch]     (per-order files + proofs)
    python kit_family_handprints.py --cost
    python kit_family_handprints.py --hands                             (hand library sheet)
    python kit_family_handprints.py --proof                             (assembly proof of the sample)
Blender:
    blender -b --factory-startup --python blender_build.py -- --no-render family-handprints
    blender -b --factory-startup --python fixkit_post.py -- --samples 64 family-handprints
    blender -b --factory-startup --python family_handprints_blender.py -- --samples 64      (wall preview)
"""
import math
import os
import sys

from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import costing
import family_handprints_hands as FH
import fixkit_post
import geom as G
import model
import r12_corp as R
import r13_home as HM
import r14_home2 as H
from builders import upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "family-handprints"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

# ---------------------------------------------------------------- materials
# Ponoko 3 mm stock colours (same keys / labels as kit_senior_athlete_silhouette): key, label, render, tint
PONOKO = {
    "blue":   ("acrylic_blue_3", "Cast acrylic, blue 3 mm (Ponoko stock colour)", "navy", (0.012, 0.075, 0.46)),
    "purple": ("acrylic_purple_3", "Cast acrylic, purple 3 mm (Ponoko stock colour)", "navy", (0.13, 0.025, 0.36)),
    "green":  ("acrylic_green_3", "Cast acrylic, green 3 mm (Ponoko stock colour)", "forest_photo",
               (0.015, 0.26, 0.06)),
    "red":    ("acrylic_red_3", "Cast acrylic, red 3 mm (Ponoko stock colour)", "burgundy_photo", (0.36, 0.004, 0.008)),
    "orange": ("acrylic_orange_3", "Cast acrylic, orange 3 mm (Ponoko stock colour)", "ochre_photo",
               (0.80, 0.17, 0.01)),
    "pink":   ("acrylic_pink_3", "Cast acrylic, pink 3 mm (Ponoko stock colour)", "pink_photo", (0.80, 0.12, 0.30)),
    "yellow": ("acrylic_yellow_3", "Cast acrylic, yellow 3 mm (Ponoko stock colour)", "ochre_photo",
               (0.85, 0.55, 0.01)),
    "black":  ("acrylic_black_3", "Cast acrylic, gloss black 3 mm (1/8\")", "black_metal", (0.006, 0.006, 0.007)),
}
# UV-printed white acrylic (Pololu): any colour without using up a Ponoko colour; printed as a flood
UVP = "acrylic_white_3_uvprint"
model.MATERIALS.setdefault(UVP, dict(t=3.0, label="Cast acrylic, white 3 mm, flood UV printed in colour, white "
                                                  "edges (Pololu)", render="cream", laser=True))
PRINT_COLOURS = {"yellow": (255, 208, 10), "sky": (90, 175, 235), "coral": (245, 120, 95), "mint": (120, 215, 170),
                 "lavender": (175, 150, 225), "pink": (245, 140, 180)}
PANEL_UV = "birch_3_uv_white"
model.MATERIALS.setdefault(PANEL_UV, dict(t=3.0, label="Baltic birch ply 3 mm, UV printed white wash (Pololu, "
                                                       "fixed layout)", render="birch", laser=True))
for _n, (_k, _lab, _r, _t) in PONOKO.items():
    model.MATERIALS.setdefault(_k, dict(t=3.0, label=_lab, render=_r, laser=True))
    R.RATE_ALIAS.setdefault(_k, "acrylic_white_3")       # Ponoko 3 mm acrylic at the 3 mm cast-acrylic rate
R.RATE_ALIAS.setdefault(UVP, "acrylic_white_3")
R.RATE_ALIAS.setdefault(PANEL_UV, "birch_3")

# ---------------------------------------------------------------- customer data (concept text; names fictional)
TITLE = "OUR FAMILY"
YEAR = "2026"
# (name, hand kind, hand length mm wrist crease -> middle fingertip, colour, art (traced photo) or None)
MEMBERS = [
    ("DANIEL", "man", 190.0, "blue", None),
    ("ELENA", "woman", 178.0, "purple", None),
    ("MATEO", "child", 130.0, "green", None),
    ("LUNA", "baby", 90.0, "uv:yellow", None),
]

# ---------------------------------------------------------------- sizes (mm)
T3, TW = 3.0, model.MATERIALS["walnut_6"]["t"]
RAIL, RAIL_BOT = 22.0, 36.0          # walnut border (sides + top, bottom with the engraving)
MARGIN = 11.0                        # panel margin round the hands
MAX_W, MAX_H = 508.0, 295.0          # Ponoko walnut: largest part 295 x 508
PAD = 12.7                           # 1/2 in foam square
PAD_R = 9.0                          # its clearance radius (half diagonal)
DOT_R = 1.6                          # locating dot (engraved, hidden under a hand)
Y_WALL = 3.0                         # back of the frame board; keyhole plates (3 mm) behind it touch the wall
Y_FRONT = Y_WALL - TW - T3           # panel front face (world y; -y = toward the viewer)
FINISH = "natural"                   # panel: natural white birch | whitewash (UV print)


# ---------------------------------------------------------------- hands
def member_shape(kind, length, art=None, mirror=False):
    """(outline, palm centre, palm width) in hand coords: wrist crease y = 0, fingers up."""
    if art:
        from trace_art import art as load_art
        h = length * (1 + FH.WRIST_BELOW)
        g = load_art(art, height=h, mirror=mirror)
        g = affinity.translate(g, -(g.bounds[0] + g.bounds[2]) / 2, -length * FH.WRIST_BELOW - g.bounds[1])
        rc = max(1.25, 0.012 * length)
        g = g.buffer(rc, 16).buffer(-rc, 16).buffer(-1.2, 16).buffer(1.2, 16)
        if g.geom_type != "Polygon":
            g = max(g.geoms, key=lambda q: q.area)
        g = Polygon(g.exterior)
        low = g.intersection(box(-1e3, 0.12 * length, 1e3, 0.52 * length))
        c = low.centroid
        return g, (c.x, 0.32 * length), (low.bounds[2] - low.bounds[0]) * 0.7
    g, pc, pb = FH.hand(kind, length, mirror=mirror)
    return g, pc, pb[0]


def layout(members):
    """Row of overlapping hands, largest at the back-left. Returns [(member, outline, palm centre, palm w,
    angle)] in window coords (wrists on y = 0, left edge x = 0) sorted back -> front."""
    ms = sorted(members, key=lambda m: -m[2])
    n = len(ms)
    out, x_prev = [], None
    for i, m in enumerate(ms):
        name, kind, L, col, art = m[:5]
        g, pc, pw = member_shape(kind, L, art, mirror=bool(m[5]) if len(m) > 5 else False)
        ang = 6.0 - 17.0 * (i / max(1, n - 1))          # fan: back hand leans left, front hand right
        g = affinity.rotate(g, ang, origin=(0, 0))
        pc = affinity.rotate(Point(pc), ang, origin=(0, 0))
        if x_prev is None:
            dx = -g.bounds[0]
        else:
            # slide the new hand left until its thumb covers ~31 % of its own width of the previous hand
            w = g.bounds[2] - g.bounds[0]
            dx = x_prev - g.bounds[0] - 0.31 * w
        g = affinity.translate(g, dx, -g.bounds[1])
        pc = (pc.x + dx, pc.y - 0)
        out.append((m, g, pc, pw, ang))
        x_prev = g.bounds[2]
    # wrist bottoms on one baseline (translate already put every bottom on y = 0); recompute palm centres
    res = []
    for m, g, pc, pw, ang in out:
        res.append((m, g, pc, pw, ang))
    return res


def name_geom(name, pc, pw, ang, covers, L, hand_g=None):
    """Name centred in the palm, rotated with the hand: the largest size (then the offset nearest the palm
    centre) that sits fully inside the hand (2.5 mm clear of its edge) and 2.5 mm clear of the hands in front."""
    cap = max(6.5, min(12.0, 0.062 * L))
    ok_in = hand_g.buffer(-2.5) if hand_g is not None else None
    block = covers.buffer(2.5) if covers is not None and not covers.is_empty else None
    offs = sorted(((dx, dy) for dx in range(-24, 13, 3) for dy in range(-18, 25, 3)),
                  key=lambda o: o[0] ** 2 + (o[1] * 1.3) ** 2)
    q = None
    for scale in (1.0, 0.9, 0.8, 0.72, 0.64):
        g, w = HM.bold_text(name, "serif_bold", cap * scale, 0, 0, max_w=pw * 0.98, tracking=0.8)
        g = affinity.translate(g, 0, -(g.bounds[1] + g.bounds[3]) / 2)
        g = affinity.translate(affinity.rotate(g, ang, origin=(0, 0)), pc[0], pc[1])
        for dx, dy in offs:
            q = affinity.translate(g, dx, dy)
            if (ok_in is None or q.within(ok_in)) and (block is None or q.disjoint(block)):
                return q
    raise ValueError(f"no room for the name {name} in its palm: shorten it or change the overlap")


def spacer_spots(g, k, lowers):
    """Hidden foam-square stacks under hand k (level k): spots where the square is fully clear of, or fully on, each
    lower hand. Returns [(x, y, stack height in squares)], a few spread-out spots per hand."""
    if k == 0:
        return []
    inner = g.buffer(-(PAD_R + 3.0))
    if inner.is_empty:
        return []
    x0, y0, x1, y1 = inner.bounds
    cands = []
    step = 6.0
    yy = y0
    while yy <= y1:
        xx = x0
        while xx <= x1:
            p = Point(xx, yy)
            if inner.contains(p):
                d = p.buffer(PAD_R, 24)
                cov, ok = 0, True
                for lo in lowers:
                    if d.within(lo):
                        cov += 1
                    elif d.intersects(lo.buffer(1.5)):
                        ok = False
                        break
                if ok and k - cov > 0:
                    cands.append((xx, yy, k - cov))
            xx += step
        yy += step
    if not cands:
        return []
    free = g.difference(unary_union(lowers)) if lowers else g
    n = 2 if free.area < 4000 else 3
    # farthest-point picks, starting from the spot nearest the free area's centroid
    c = free.centroid
    picks = [min(cands, key=lambda q: (q[0] - c.x) ** 2 + (q[1] - c.y) ** 2)]
    while len(picks) < n:
        best = max(cands, key=lambda q: min((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 for p in picks))
        if min((best[0] - p[0]) ** 2 + (best[1] - p[1]) ** 2 for p in picks) < 30.0 ** 2:
            break
        picks.append(best)
    return picks


def locating_dots(g, lowers, k=0):
    """3 engraved dots on the panel, hidden 5 mm inside a hand's edge where it is over the bare panel
    (fingertips / thumb / wrist corners): line the hand up so every dot is just covered."""
    inner = g.buffer(-5.0 - 3.0 * k)       # raised hands: deeper inside, so no dot shows under the gap
    lo = unary_union(lowers).buffer(2.0) if lowers else None
    pts = []
    ring = inner.exterior if inner.geom_type == "Polygon" else max(inner.geoms, key=lambda q: q.area).exterior
    n = 120
    cands = [ring.interpolate(i / n, normalized=True) for i in range(n)]
    cands = [p for p in cands if lo is None or not lo.contains(p)]
    if not cands:
        return []
    top = max(cands, key=lambda p: p.y)
    left = min(cands, key=lambda p: p.x)
    rightlow = max(cands, key=lambda p: p.x - p.y * 0.6)
    for p in (top, left, rightlow):
        if all(p.distance(q) > 25 for q in pts):
            pts.append(p)
    return pts


# ---------------------------------------------------------------- frame / panel / back
def keyhole_plate():
    """Hidden keyhole plate (local, keyhole circle at 0, 0), as kit_family_crest: glued on the panel's back over
    a pocket cut through the panel under the top rail."""
    plate = G.rrect(30, 48, 6.0, -15, -14)
    key = unary_union([G.circle(0, 0, 5.0, 40), G.rrect(4.6, 20, 2.3, -2.3, 0)])
    return plate.difference(key)


def white_wash(region):
    """UV print layers for the panel: a white wash that lets a faint birch grain through (texture stand-in
    for the render; the production file is one flat 88 % white)."""
    import random
    rnd = random.Random(11)
    x0, y0, x1, y1 = region.bounds
    from shapely.geometry import LineString
    lay = [(region, (238, 235, 228))]
    lines = []
    y = y0
    while y < y1:
        amp, ph, f = rnd.uniform(0.6, 2.4), rnd.uniform(0, 6.3), rnd.uniform(0.006, 0.016)
        pts = [(x, y + amp * math.sin(ph + f * (x - x0) * 6.28)) for x in range(int(x0) - 2, int(x1) + 3, 4)]
        lines.append(LineString(pts).buffer(rnd.uniform(0.2, 0.55)))
        y += rnd.uniform(2.5, 6.0)
    lay.append((unary_union(lines).intersection(region), (226, 219, 204)))
    return lay


def colour_of(c):
    """'blue' -> Ponoko stock; 'uv:yellow' -> printed white acrylic. Returns (material, rgb_print or None,
    tint, label)."""
    if c.startswith("uv:"):
        k = c[3:]
        if k not in PRINT_COLOURS:
            raise ValueError(f"printed colour '{k}' unknown ({', '.join(PRINT_COLOURS)})")
        return UVP, PRINT_COLOURS[k], None, f"white acrylic UV printed {k}"
    if c not in PONOKO:
        raise ValueError(f"colour '{c}' is not a Ponoko 3 mm stock colour ({', '.join(PONOKO)}) or uv:<colour>")
    return PONOKO[c][0], None, PONOKO[c][3], f"{c} acrylic (Ponoko)"


# ---------------------------------------------------------------- build
def build(members=None, title=TITLE, year=YEAR, finish=FINISH, post=True):
    members = members or MEMBERS
    if not 2 <= len(members) <= 6:
        raise ValueError("2 to 6 hands")
    ponoko_cols = {m[3] for m in members if not m[3].startswith("uv:")}
    if len(ponoko_cols) > 3:
        raise ValueError(f"more than 3 Ponoko acrylic colours ({', '.join(sorted(ponoko_cols))}): print the extra "
                         "ones (uv:<colour>)")
    lay = layout(members)
    allh = unary_union([g for _, g, *_r in lay])
    hx0, hy0, hx1, hy1 = allh.bounds
    pan_w, pan_h = hx1 - hx0 + 2 * MARGIN, hy1 - hy0 + 2 * MARGIN
    W, Hh = pan_w + 2 * RAIL, pan_h + RAIL + RAIL_BOT
    if Hh > MAX_H:
        raise ValueError(f"frame {Hh:.0f} mm tall > {MAX_H:.0f} (the walnut sheet): the largest hand is too long")
    if W > MAX_W:
        raise ValueError(f"frame {W:.0f} mm wide > {MAX_W:.0f}: too many hands for one frame")
    # hand-row coords -> frame coords (x centred, y up from the frame's bottom edge)
    ox, oy = -W / 2 + RAIL + MARGIN - hx0, RAIL_BOT + MARGIN - hy0
    px0, py0 = -W / 2 + RAIL, RAIL_BOT
    panel_out = G.rrect(pan_w, pan_h, 4.0, px0, py0)
    outer = G.rrect(W, Hh, 5.0, -W / 2, 0)

    parts, hands, tints, guides, stacks = [], [], {}, [], []
    for m, g, pc, pw, ang in lay:
        hands.append((m, affinity.translate(g, ox, oy), (pc[0] + ox, pc[1] + oy), pw, ang))
    for k, (m, g, pc, pw, ang) in enumerate(hands):
        name, kind, L, col, art = m[:5]
        mat, rgb, tint, clab = colour_of(col)
        covers = unary_union([q[1] for q in hands[k + 1:]]) if k + 1 < len(hands) else None
        eng = name_geom(name, pc, pw, ang, covers, L, g)
        nm = hand_name(k, name)
        bx0, by0 = g.bounds[0], g.bounds[1]
        parts.append(Part(nm, mat, affinity.translate(g, -bx0, -by0), engrave=affinity.translate(eng, -bx0, -by0),
                          engrave_render="eng_frost", poses=[upright(bx0, Y_FRONT - k * T3, by0)],
                          note=f"{name}: {kind} hand {L:.0f} mm ({'traced from the photo' if art else 'library'}), "
                               f"{clab}, level {k + 1} ({k * 3:.0f} mm above the panel); name frost-engraved in "
                               "the palm" + (" (through the ink: white letters)" if rgb else "")))
        if tint is not None:
            tints[mat] = (list(tint), 0.10, 0.5)
        lowers = [q[1] for q in hands[:k]]
        for (x, y, h) in spacer_spots(g, k, lowers):
            stacks.append((x, y, h, k))
        guides += locating_dots(g, lowers, k)

    # foam squares (bought) stacked from the panel / lower hand
    comps = []
    for x, y, h, k in stacks:
        base_level = k - h          # on the panel (h = k) or on a lower hand (h < k)
        comps.append(Component(f"foam_{len(comps) + 1}", "box", (PAD, T3 * h - 0.05, PAD), "cream",
                               [Pose((x - PAD / 2, Y_FRONT - (base_level + h) * T3 + 0.05, y - PAD / 2))]))
    n_foam = sum(h for *_xy, h, _k in stacks)
    # panel: locating dots (all hidden under a hand) + a dot at each foam stack on the bare panel
    dots = unary_union([G.circle(p.x, p.y, DOT_R, 16) for p in guides]
                       + [G.circle(x, y, DOT_R, 16) for x, y, h, k in stacks if h == k])
    pmat = PANEL_UV if finish == "whitewash" else "birch_3"
    parts.insert(0, Part(
        "panel", pmat, affinity.translate(panel_out, -px0, -py0), engrave=affinity.translate(dots, -px0, -py0),
        poses=[upright(px0, Y_FRONT + T3, py0)],
        note=f"White birch panel {pan_w:.0f} x {pan_h:.0f} mm, "
             + ("UV white wash (fixed layout, printed in runs) then cut; " if finish == "whitewash" else
                "natural Baltic (white) birch, A-face up; ")
             + "engrave the tiny locating dots (all hidden under the hands). Glue on the walnut board inside the "
               "border; it closes the 2 keyhole pockets."))
    # frame board: border + engraved line, keyhole pockets under the panel's top
    text = f"{title} — {year}" if year else title
    tg, tw = HM.bold_text(text, "serif_bold", 11.0, 0, 0, max_w=W - 2 * RAIL - 20, tracking=2.2)
    tg = affinity.translate(tg, 0, RAIL_BOT / 2 - (tg.bounds[1] + tg.bounds[3]) / 2 + 0.5)
    key_x = min(W / 2 - RAIL - 40.0, 110.0)
    key_y = Hh - RAIL - 30.0
    pockets = unary_union([G.rrect(11, 26, 5.5, sx * key_x - 5.5, key_y - 6) for sx in (-1, 1)])
    parts.insert(1, Part(
        "frame", "walnut_6", outer.difference(pockets), engrave=tg, poses=[upright(0, Y_WALL, 0)],
        note=f"Walnut frame board {W:.0f} x {Hh:.0f} mm: {RAIL:.0f} mm border ({RAIL_BOT:.0f} mm at the bottom) "
             f"round the raised birch panel, engraved \"{text}\"; 2 keyhole pockets hidden under the panel."))
    plate = keyhole_plate()
    parts.append(Part("keyhole_plate", "birch_3", plate,
                      poses=[upright(sx * key_x, Y_WALL + T3, key_y) for sx in (-1, 1)],
                      note="Hidden keyhole plate (2): glue on the back of the walnut board over each pocket, round "
                           "end DOWN."))
    if post:
        fixkit_post.reset(SLUG)
        if finish == "whitewash":
            pp = parts[0]
            fixkit_post.uv_print(SLUG, "panel", pp.shape, white_wash(pp.shape), bg=(238, 235, 228), tex_px_mm=3.0)
        for k, (m, g, pc, pw, ang) in enumerate(hands):
            mat, rgb, tint, clab = colour_of(m[3])
            if rgb is not None:
                local = affinity.translate(g, -g.bounds[0], -g.bounds[1])
                fixkit_post.uv_print(SLUG, hand_name(k, m[0]), local, [(local, rgb)], bg=rgb, tex_px_mm=4.0)
        fixkit_post.tints(SLUG, tints)
    info = dict(W=W, H=Hh, panel=(pan_w, pan_h), text=text, hands=hands, stacks=stacks, n_foam=n_foam,
                depth=TW + T3 + T3 * len(hands), comps=comps, finish=finish, key_x=key_x)
    return parts, info


def hand_name(k, name):
    return f"hand_{k + 1}_{R.tag(name)[:12] or 'x'}"


# ---------------------------------------------------------------- product
PRICE = 119
BOX = 4.5             # flat mailer ~19 x 13 x 2 in + printed card + foam sheet (the acrylic scratches), bulk
PANEL_RUN = 50        # white-wash panels (option): fixed print layout, printed in runs of 50
FLOOD_RUN = 20        # printed-colour white acrylic: whole sheets flood printed in runs, hands cut per order
HW_BASE = dict(foam=0.40, dots=0.25, screws_anchors=0.60, bumpers=0.15, glue=0.25)       # ESTIMATES


def print_cost(parts):
    """UV print $15/sq ft: the white-wash panel (option, whole face) + each printed hand's bounding box x waste
    (cut from a flood-printed sheet); setup spread over the stock runs."""
    sq, setup = 0.0, 0.0
    if any(p.material == UVP for p in parts):
        setup += costing.UV_SETUP / FLOOD_RUN
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        if p.material == PANEL_UV:
            sq += (x1 - x0) * (y1 - y0) / 92903.04
            setup += costing.UV_SETUP / PANEL_RUN
        elif p.material == UVP:
            sq += (x1 - x0) * (y1 - y0) * costing.WASTE / 92903.04
    return sq, sq * costing.UV_SQFT + setup, setup


@product
def family_handprints(members=None, title=TITLE, year=YEAR, finish=FINISH, post=True):
    parts, info = build(members, title, year, finish, post)
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        a, b = sorted((x1 - x0, y1 - y0))
        if a > 295.0 or b > 508.0:
            raise ValueError(f"{p.name} exceeds the walnut / 12 x 20 in sheet")
    sq, uv, setup = print_cost(parts)
    W, Hh = info["W"], info["H"]
    hands = info["hands"]
    who = ", ".join(f"{m[0].title()} ({m[1]}, {m[2]:.0f} mm, {colour_of(m[3])[3]})" for m, *_r in hands)
    summary = (f"Family handprint wall art, {W:.0f} x {Hh:.0f} x {info['depth']:.0f} mm "
               f"({W / 25.4:.1f} x {Hh / 25.4:.1f} in): each family member's own handprint, at true size, cut from "
               f"3 mm colour acrylic and layered from the largest to the smallest across a white birch panel, "
               f"each name engraved in the palm, in a walnut frame engraved \"{info['text']}\". Hands: {who}. "
               "Hangs on 2 hidden keyholes.")
    hardware = [
        f"{info['n_foam']} x double-sided foam mounting squares 1/2 in, 1/8 in (3.2 mm) thick: the raised hands' "
        "spacer stacks",
        "16 x clear permanent adhesive dots 12 mm (Glue Dots High Tack type): where a hand rests on the one below",
        "Wood glue (Titebond II), 5 ml sachet: panel to frame board, keyhole plates",
        "2 x #6 x 1-1/4 in pan-head screws + 2 drywall anchors (keyholes)",
        "2 x clear self-adhesive bumpers 10 mm x 3 mm (bottom corners, keep it parallel to the wall)",
    ]
    names = [m[0] for m, *_r in hands]
    assembly = [
        "Peel the paper masking off the birch and walnut parts and the protective film off both faces of every "
        "acrylic hand.",
        f"Panel: spread a thin layer of wood glue on the back of the birch panel (stay 6 mm from its edges) and lay "
        f"it on the walnut board with an even {RAIL:.0f} mm walnut border on the sides and top (the engraved line "
        "at the bottom). Press under books for 30 minutes.",
        "Back: turn it over. Glue the 2 keyhole plates over the 2 pockets near the top (round end of each keyhole "
        "DOWN) and stick a bumper in each bottom corner.",
        f"Hands, biggest first: stick {names[0].title()}'s hand flat on the panel with 4 adhesive dots so the little "
        "engraved dots near its edge are all just covered.",
        "Then each smaller hand in turn (" + ", then ".join(n.title() for n in names[1:]) + "): build its foam "
        "stacks first, on the engraved dots or on the hand below, as many squares high as the proof sheet shows "
        "(1 under the 2nd hand, 2 under the 3rd, 3 under the 4th where it is over the bare panel). Put 2 adhesive "
        "dots where it rests on the bigger hand, peel the foam liners and press it down: its thumb sits on the "
        "bigger hand's little-finger side and the dots near its edge are just hidden. Press 30 seconds.",
        "Hang: drive the 2 screws (with anchors in drywall) level and "
        f"{2 * info['key_x']:.0f} mm apart, 3 mm proud; hook both keyholes over them and slide down.",
    ]
    prod = Product(
        SLUG, f"Family Handprints Wall Art ({len(hands)} hands)", PRICE, "sign", summary, parts,
        components=info["comps"], camera="wall", stand="wall", priority=1, hardware=hardware, assembly=assembly,
        sample_text=f"{info['text']} / " + " / ".join(names),
        personalization=(
            "Per hand (2-6): first name (up to ~8 letters at full size, longer names shrink), the hand itself (the "
            "customer's photo of the hand on paper, traced at true size; or a library hand: man / woman / child / "
            "baby at a length), colour: up to 3 Ponoko 3 mm stock colours (" + ", ".join(PONOKO) + ") plus any "
            "number of UV-printed white acrylic hands (uv:" + ", uv:".join(PRINT_COLOURS) + "). Frame line: title "
            "(default OUR FAMILY) and year. Panel: natural white birch or white-washed (+$29). Customer uploads: "
            "ONE phone photo per family member of the right hand (or left, mirrored) flat on a sheet of white "
            "Letter / A4 paper, fingers spread, wrist crease on the paper's bottom edge, shot from straight above "
            "with the whole sheet in frame; plus each name. CSV batch: python kit_family_handprints.py --csv "
            "orders.csv (columns title, year, finish, name1, kind1, length1, colour1, art1, mirror1 ... name6 ...; "
            "order_id)."),
    )
    prod._hw_cost = sum(HW_BASE.values()) + uv
    head = HEAD.format(
        w=W, h=Hh, d=info["depth"], n=len(parts), pieces=sum(p.qty for p in parts), nfoam=info["n_foam"],
        sq=sq, uv=uv, setup=setup, prun=PANEL_RUN, frun=FLOOD_RUN, text=info["text"], finish=info["finish"],
        hands="; ".join(f"{m[0]} {m[1]} {m[2]:.0f} mm {m[3]}" for m, *_r in hands))
    H.finish(prod, PRICE, head, TOUCH, box=BOX,
             market="custom family handprint signs on Etsy: painted/printed wood $35-69, layered acrylic or "
                    "wood-and-acrylic framed pieces with the family's real handprints $79-149",
             hw_note="(UV print of the yellow hand with its setup share, foam squares, adhesive dots, glue, screws + "
                     "anchors, bumpers) ")
    return prod


HEAD = """Round 15 kit #206, built 2026-10-30 from the written concept (no concept picture; no Codex, no API: the
four library hands are drawn by hand in family_handprints_hands.py from a 2-D skeleton with real proportions).

Size {w:.0f} x {h:.0f} x {d:.0f} mm; {n} laser part files / {pieces} laser pieces + {nfoam} foam squares. Sample:
{hands}; frame "{text}"; panel {finish}.

**Colour rule (4 colours asked, 3 allowed): solved with print.** Dad blue, mom purple and kid green are Ponoko
3 mm stock acrylic (exactly 3 colours). The baby's yellow hand is WHITE 3 mm acrylic flood-printed yellow at
Pololu: whole sheets are printed in a stock run of {frun} (one fixed layout, so the $50 setup is shared) and each
order's hand is cut from that sheet; the name is engraved through the ink, so it reads white. Its cut edge is
white, not yellow (the only visible difference from Ponoko yellow; on the wall it reads as a fine white rim).
A 5th / 6th member is printed the same way in any colour, so the kit never needs a 4th Ponoko colour.
Alternative if Andrew prefers: baby in Ponoko yellow and the kid's green printed instead.

**"White birch panel":** Baltic birch IS white birch (Betula pendula / pubescens), the palest ply Pololu stocks,
so the default panel is natural birch (no print). Option "whitewash" UV-prints the panel white (a fixed layout,
runs of {prun}) for a truly white ground: about +$17 cost (1.1 sq ft of print), sell at +$29.

**Frame:** a walnut 6.4 mm frame BOARD (one outline cut) with the birch panel glued on it inside a 22 mm border
(36 mm at the bottom for the engraved line), rather than a separate walnut ring on top of a full panel: the ring
costs another ~2.5 m of 6.4 mm cut (~$25 at the costing.py rate). Solid walnut edge 6.4 mm + 3 mm raised panel.

**Hand library (hand-drawn, anatomical):** man / woman / child (~6 y) / baby (~1 y), right hand palm down (as
photographed on paper), at the TRUE lengths of the concept: adult 190 / 178, child 130, baby 90 mm (wrist crease
to middle fingertip; +6 % wrist below the crease). Real ratios: finger length / hand length (index < ring, the
little finger reaching the ring's last joint), palm breadth / length (0.47 man ... 0.57 baby: baby hands are
broad with short, thick fingers), thumb from the carpal joint at ~40 deg with a thenar pad, U-shaped webs from a
morphological closing (every gap between fingers >= 2.3 mm on the baby, every finger >= 9 mm wide).
Proof: 06_Production_Files/family-handprints/hand_library.png.

**PRODUCTION: the customer's REAL hands (the selling point; the library is the fallback and the render):**
1. Customer photographs each hand flat on a white Letter / A4 sheet, fingers spread, wrist crease on the
   sheet's bottom edge, phone straight above, whole sheet in frame (the upload form shows an example).
2. Straighten the photo to the sheet's 4 corners (perspective warp to 216 x 279 or 210 x 297 mm at 10 px/mm):
   the paper is the SCALE, so the hand is cut at its true size; read the length wrist crease -> middle tip.
3. Cut the hand out with rembg in its venv: `C:\\Users\\you\\.venvs\\rembg\\Scripts\\rembg.exe i <warped.jpg>
   <cutout.png>`; save the alpha as a pure black-on-white mask (alpha > 128 = black), cropped at the sheet's
   bottom edge (the wrist), as `art/family-handprints/orders/<order>_<name>.png` (paint out rings / a sleeve).
4. Trace: `C:\\Users\\you\\.venvs\\rembg\\Scripts\\python.exe trace_art.py art/family-handprints/orders/
   <order>_<name>.png`; check `<order>_<name>_trace.png`.
5. CSV: art1 = family-handprints/orders/<order>_<name>, length1 = the measured mm, mirror1 = yes for a left
   hand. member_shape() scales it to that length and applies the same closing / opening as the library (webs
   and finger gaps >= 2 mm, largest piece only); the row layout, names, foam stacks and locating dots follow.
6. Send the customer the batch proof.png to approve before cutting. About 10 minutes of Andrew per family
   until an upload form runs steps 2-4.

**Structure.** Hands overlap in a row, the largest at the back left, each smaller one a 3 mm level higher with
its thumb resting on the bigger hand's little-finger side (~31 % of its width overlaps). Bought 1/8 in foam
squares, stacked 1-3 high, carry each raised hand where it floats; every stack stands fully on the panel or fully
on a lower hand (spacer_spots()). Tiny engraved dots on the panel (3.2 mm, 5 mm inside the first hand's edge, 8-14 mm
inside the raised ones, all hidden) locate the hands and the stacks: no paper template. 2 keyhole pockets through the walnut board are
closed by the panel in front and 2 birch keyhole plates behind.

**Vendor split.** Ponoko: walnut frame board (engraved; Pololu has no walnut) and the blue / purple / green hands
(Pololu cuts only clear acrylic). Pololu: birch panel + dots (whitewash option: UV), the yellow-printed white
acrylic baby hand (flood-printed stock sheet), keyhole plates. Two vendors are unavoidable (walnut + colour
acrylic vs birch + UV print); Ponoko ships its parts to Pololu, who packs.

**UV print:** {sq:.2f} sq ft per kit x $15 + setup share ${setup:.2f} = ${uv:.2f} (in hardware below).
"""

TOUCH = [
    ("Collect the hand photos + names; straighten, rembg, trace, CSV row (steps 2-5)", "Andrew",
     "About 10 min per family; an upload form that warps to the paper and traces automatically removes it"),
    ("`python kit_family_handprints.py --csv orders.csv`: per-order cut files + proof PNG; send the proof",
     "Andrew", "Proof approval by e-mail; could be automatic from the form"),
    ("Cut + engrave the walnut frame board; cut + engrave the blue / purple / green hands", "Ponoko",
     "Nest several orders' hands on one sheet per colour; ship to Pololu"),
    ("Flood-print yellow white-acrylic sheets (runs of 20); cut + engrave the printed hand, cut + dot the panel, "
     "cut keyhole plates", "Pololu", "Plates and printed sheets are stock; hands + dots are per order"),
    ("Foam squares, adhesive dots, glue sachet, screws + anchors, bumpers", "Hardware supplier (drop-ship to "
     "Pololu)", "Stock items, pre-counted bag"),
    ("Pack flat (foam sheet between the acrylic hands) and ship", "Pololu (or a packer)",
     "Needs Ponoko's parts to arrive first"),
    ("Glue panel + plates; foam stacks; stick the hands; hang", "Customer", "About 25 minutes + 30 min glue"),
]


# ---------------------------------------------------------------- CSV batch
def parse_row(r):
    members = []
    for i in range(1, 7):
        nm = r.get(f"name{i}", "").strip()
        if not nm:
            continue
        kind = (r.get(f"kind{i}") or "man").strip().lower()
        L = float(r.get(f"length{i}") or {"man": 190, "woman": 178, "child": 130, "baby": 90}.get(kind, 150))
        col = (r.get(f"colour{i}") or r.get(f"color{i}") or "blue").strip().lower()
        art = (r.get(f"art{i}") or "").strip() or None
        mirror = (r.get(f"mirror{i}") or "").lower() in ("1", "y", "yes", "true", "left")
        members.append((nm.upper(), kind, L, col, art, mirror))
    return members


def run_csv(path, name=None):
    import csv
    rows = R.read_csv(path)
    bname = name or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(ROOT, "06_Production_Files", SLUG, "batch", bname)
    os.makedirs(out, exist_ok=True)
    man = []
    for i, r in enumerate(rows, 1):
        rec = {"row": i, "family": "", "hands": "", "files": "", "status": ""}
        try:
            members = parse_row(r)
            title = (r.get("title") or TITLE).upper()
            year = r.get("year", YEAR) if "year" in r else YEAR
            oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
            d = os.path.join(out, f"{oid}_{R.tag(members[0][0])[:20]}")
            os.makedirs(d, exist_ok=True)
            fin = (r.get("finish") or FINISH).lower()
            parts, info = build(members, title, year, fin, post=False)
            for p in parts:
                R.write_part_files(p, d, p.name, f"{SLUG} - {p.name} - {model.MATERIALS[p.material]['label']} "
                                                 f"- qty {p.qty}")
            proof(parts, info, os.path.join(d, "proof.png"))
            long_name = any(len(m[0]) > 8 for m in members)
            rec.update(family=info["text"], hands=" / ".join(m[0] for m in members), files=os.path.basename(d),
                       status="CHECK: long name (shrunk)" if long_name else "OK")
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:5]:6} {rec['files'] or '-':40} {rec['hands']}")
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    print("->", out)
    return man


def proof(parts, info, path, S=2.0):
    """Customer / assembly proof: the panel, the hands in their colours, the names, spacer stacks numbered."""
    from PIL import Image, ImageDraw
    from geom import polys
    W, Hh = info["W"], info["H"]
    im = Image.new("RGB", (int(W * S) + 40, int(Hh * S) + 40), "white")
    d = ImageDraw.Draw(im)

    def f(c):
        return [(x * S + W / 2 * S + 20, (Hh - y) * S + 20) for x, y in c]

    def fill(g, col, hole=None):
        if g is None or g.is_empty:
            return
        mk = Image.new("L", im.size, 0)
        md = ImageDraw.Draw(mk)
        for p in polys(g):
            md.polygon(f(p.exterior.coords), fill=255)
            for r in p.interiors:
                md.polygon(f(r.coords), fill=0)
        im.paste(Image.new("RGB", im.size, col), (0, 0), mk)
    pmap = {p.name: p for p in parts}
    fill(pmap["frame"].shape, (92, 60, 40))
    fill(pmap["frame"].engrave, (40, 26, 18))
    pp = pmap["panel"]
    off = (-W / 2 + RAIL, RAIL_BOT)
    fill(affinity.translate(pp.shape, *off), (236, 222, 196))
    fill(affinity.translate(pp.engrave, *off), (150, 110, 70))
    rgb = {"blue": (30, 70, 190), "purple": (105, 45, 160), "green": (35, 145, 65), "red": (200, 30, 40),
           "orange": (240, 120, 20), "pink": (240, 100, 160), "yellow": (250, 205, 30), "black": (20, 20, 20)}
    for k, (m, g, pc, pw, ang) in enumerate(info["hands"]):
        col = m[3]
        c = PRINT_COLOURS[col[3:]] if col.startswith("uv:") else rgb[col]
        fill(g, c)
        p = [q for q in parts if q.name.startswith(f"hand_{k + 1}_")][0]
        e = affinity.translate(p.engrave, g.bounds[0], g.bounds[1])
        fill(e, (235, 235, 240) if not col.startswith("uv:") else (255, 255, 255))
    for x, y, h, k in info["stacks"]:
        cx, cy = f([(x, y)])[0]
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], outline=(0, 0, 0))
        d.text((cx + 6, cy - 6), str(h), fill=(0, 0, 0))
    d.text((24, 4), f"{SLUG}: {W:.0f} x {Hh:.0f} mm  (circles = hidden spacer stacks, number = foam squares high)",
           fill=(0, 0, 0))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    return path


def hand_sheet(path=None):
    from PIL import Image, ImageDraw
    from geom import polys
    path = path or os.path.join(ROOT, "06_Production_Files", SLUG, "hand_library.png")
    S = 3.0
    specs = [("man", 190), ("woman", 178), ("child", 130), ("baby", 90)]
    cells = []
    for kind, L in specs:
        g, pc, pb = FH.hand(kind, L)
        x0, y0, x1, y1 = g.bounds
        im = Image.new("RGB", (int((x1 - x0) * S) + 30, int(215 * S) + 40), "white")
        dr = ImageDraw.Draw(im)
        for p in polys(g):
            dr.polygon([((x - x0) * S + 15, (210 - y) * S + 30) for x, y in p.exterior.coords], fill=(50, 70, 150))
        dr.line([(0, 210 * S + 30), (im.size[0], 210 * S + 30)], fill=(220, 40, 40))
        dr.text((10, 8), f"{kind}: {L} mm crease->tip, {x1 - x0:.0f} mm wide", fill="black")
        cells.append(im)
    sheet = Image.new("RGB", (sum(c.size[0] for c in cells), max(c.size[1] for c in cells)), "white")
    x = 0
    for c in cells:
        sheet.paste(c, (x, 0))
        x += c.size[0]
    sheet.save(path)
    print("->", path)


def _post_export():
    parts, info = build(post=False)
    proof(parts, info, os.path.join(ROOT, "06_Production_Files", SLUG, "assembly_proof.png"))
    # production print files: the fixed white-wash panel layout is one flat colour (the grain is render-only)
    pan = [p for p in parts if p.name == "panel"][0]
    fixkit_post._paint(pan.shape, [(pan.shape, (238, 235, 228))], (255, 255, 255), 600 / 25.4,
                       os.path.join(ROOT, "06_Production_Files", SLUG, "uv_print",
                                    "panel_WHITEWASH-OPTION_600dpi.png"))


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Family handprints: personalised files per CSV row")
    ap.add_argument("--csv", help="columns title, year, name1..6, kind1..6, length1..6, colour1..6, art1..6, order_id")
    ap.add_argument("--name", default=None)
    ap.add_argument("--cost", action="store_true")
    ap.add_argument("--hands", action="store_true", help="hand library proof sheet")
    ap.add_argument("--proof", action="store_true", help="assembly proof of the sample")
    a = ap.parse_args()
    if a.cost:
        p = family_handprints(post=False)
        print(p.process_notes[p.process_notes.index("## Price"):][:1800])
        for q in p.parts:
            print(f"  {q.name:22} {q.material:24} x{q.qty:2}  cut {q.shape.boundary.length:6.0f} mm  "
                  f"eng {costing.engrave_sqin(q.engrave):5.2f} sqin  {q.shape.bounds[2]-q.shape.bounds[0]:.0f} x "
                  f"{q.shape.bounds[3]-q.shape.bounds[1]:.0f}")
    elif a.hands:
        hand_sheet()
    elif a.proof:
        _post_export()
    elif a.csv:
        man = run_csv(a.csv, a.name)
        sys.exit(0 if all(m["status"].startswith(("OK", "CHECK")) for m in man) else 1)
    else:
        ap.print_help()
