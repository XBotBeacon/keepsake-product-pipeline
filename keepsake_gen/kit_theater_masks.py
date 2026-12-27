"""Advanced flat-pack kit: layered comedy / tragedy theater-masks award on a slotted walnut base.

Concept: 09_Ideabook/concepts/round5/35-theater-masks.png (round5/PROMPT.md concept #35).

Each mask is 3 layers, glued by the customer, back to front:
  1. walnut 6.4 mm backer: the mask + ribbons, 2.5 mm larger all round (a dark rim shows
     around everything), with two legs whose tenons go through the base;
  2. maple 3.2 mm ribbon layer: the mask silhouette plus the side ribbon flourishes,
     with engraved ribbon lines and curls (only the ribbons show);
  3. face layer 3.2 mm (comedy maple, tragedy walnut): cut eye and mouth openings,
     engraved brows / cheeks / nose lines and an inset border groove.
The eye / mouth openings go through all three layers; the two rear layers' openings are
1.2 mm larger, so the face edge reads as a stepped bevel.

The base is a closed six-panel finger-jointed walnut box. Each mask's two leg tenons pass
through slots in the box top and are located again by matching slots in the box bottom,
so the masks stand rigid with no glue. A maple plate with the engraved title is glued on
the front of the box.

2D mask geometry is drawn directly in front-elevation coordinates (X = world x, Y = world
z), so every mask part is posed with upright(0, y_back, 0).
World: x right, -Y towards the camera, z up, base bottom at z = 0.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Part, Pose, Product
from products import product

PLATE_TEXT = "SPOTLIGHT THEATRE — BEST ACTOR 2026"

tW6, tW3, tM3 = T("walnut_6"), T("walnut_3"), T("maple_3")
MASK_T = tW6 + tM3 + tM3            # 12.8 mm per mask (walnut_3 face is also 3.2)

# ------------------------------------------------------------------ base box
BASE_L, BASE_D, BASE_H = 290.0, 80.0, 52.0
SLOT_W = tW6 + SLOT_CLEARANCE
TENON_W = 12.0                      # tenon width through the top / bottom slots
LEG_W = 18.0                        # leg width above the deck (shoulder rests on the top)

# ------------------------------------------------------------------ masks
FACE_HW, FACE_H = 62.0, 158.0       # face half-width and height (chin to horn tips)
MASK_Z = BASE_H + 18.0              # chin height above the table (legs show between)
COMEDY = dict(cx=-56.0, tilt=-8.0, ribbons=(-1,))
TRAGEDY = dict(cx=60.0, tilt=-4.0, ribbons=(-1, 1), dz=8.0)
Y_T = 12.0                          # tragedy back face (furthest from camera)
Y_C = Y_T - MASK_T - 1.0            # comedy back face: 1 mm clear of the tragedy face
LEG_DX = 26.0                       # legs at +-26 mm from each mask centre


# ------------------------------------------------------------------ helpers
def fillet(g, r):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def soften(g, r):
    """Round the sharp tips of an opening (no needle points that just char)."""
    return g.buffer(-r, quad_segs=6).buffer(r, quad_segs=6)


def stroke(pts, w):
    return LineString(pts).buffer(w / 2, quad_segs=6, cap_style="round")


def arc_pts(cx, cy, rx, ry, a0, a1, n=48):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def tapered_arc(cx, cy, rx, ry, a0, a1, w, n=40):
    """Engraved brush-stroke arc: thick in the middle, pointed at the ends."""
    left, right = [], []
    for i in range(n + 1):
        u = i / n
        a = math.radians(a0 + (a1 - a0) * u)
        half = max(0.15, w / 2 * math.sin(math.pi * u))
        nx, ny = math.cos(a), math.sin(a)
        x, y = cx + rx * nx, cy + ry * ny
        left.append((x + nx * half, y + ny * half))
        right.append((x - nx * half, y - ny * half))
    return Polygon(left + right[::-1]).buffer(0)


def spiral(cx, cy, r1, r0, a0, turns, w, d=1):
    pts = []
    n = int(60 * turns)
    for i in range(n + 1):
        u = i / n
        a = a0 + d * 2 * math.pi * turns * u
        r = r1 + (r0 - r1) * u
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


# ------------------------------------------------------------------ mask outline (local)
def face_outline():
    """Shield-like mask face, chin at (0, 0), horn tips at y = FACE_H."""
    right = []
    top = FACE_H - 2.0
    for i in range(41):
        y = top * i / 40
        x = FACE_HW * (1 - (1 - y / top) ** 2.2) ** 0.5
        x += 5.0 * max(0.0, (y - 118) / (top - 118)) ** 2           # horns flare out
        right.append((x, y))
    xr = right[-1][0]
    top_edge = []
    for i in range(1, 30):
        x = xr - 2 * xr * i / 30
        top_edge.append((x, FACE_H - 15.0 * math.cos(math.pi * x / (2 * xr)) ** 1.4))
    left = [(-x, y) for x, y in reversed(right)]
    pts = [(0, 0)] + right[1:] + top_edge + left[:-1]
    return fillet(Polygon(pts).buffer(0), 2.0)


def rib_x(y, u):
    """Outer edge of the ribbon at height y (u = 0..1 along the ribbon)."""
    w = FACE_HW * (1 - (1 - y / FACE_H) ** 2.2) ** 0.5
    amp = 10.0 * math.sin(math.pi * u) + 4.0
    return w + 18.0 + amp * (0.4 + math.sin(2 * math.pi * (u * 2.2 + 0.1)))


def ribbon_shape(side):
    """Wavy ribbon flowing down one side of the mask (outside edge waves)."""
    pts_out, pts_in = [], []
    for i in range(61):
        y = 22 + (FACE_H - 30 - 22) * i / 60
        u = i / 60
        xo = rib_x(y, u)
        pts_out.append((side * xo, y))
        w = FACE_HW * (1 - (1 - y / FACE_H) ** 2.2) ** 0.5
        pts_in.append((side * (w - 8), y))
    rib = Polygon(pts_out + pts_in[::-1]).buffer(0)
    # top curl and bottom curl pads
    rib = unary_union([rib, G.circle(side * (FACE_HW + 14), FACE_H - 30, 12),
                       G.circle(side * (FACE_HW - 22), 26, 11)])
    return fillet(rib, 3.0)


def ribbon_engrave(side, region):
    """Engraved ribbon lines (follow the wave) + spiral curls at the ends."""
    out = []
    for k, off in enumerate((5.0, 12.0, 19.0)):
        pts = []
        for i in range(61):
            y = 30 + (FACE_H - 44 - 30) * i / 60
            u = i / 60
            xo = rib_x(y, u) - off
            pts.append((side * xo, y))
        out.append(stroke(pts, 1.2 if k == 0 else 0.9))
    cx, cy = side * (FACE_HW + 14), FACE_H - 30
    out.append(stroke(spiral(cx, cy, 8.0, 2.0, math.pi / 2, 1.4, 1.1, d=side), 1.1))
    out.append(G.circle(*spiral(cx, cy, 8.0, 2.0, math.pi / 2, 1.4, 1.1, d=side)[-1], 1.5))
    cx, cy = side * (FACE_HW - 22), 26
    out.append(stroke(spiral(cx, cy, 8.0, 2.0, -math.pi / 2, 1.4, 1.1, d=-side), 1.1))
    out.append(G.circle(*spiral(cx, cy, 8.0, 2.0, -math.pi / 2, 1.4, 1.1, d=-side)[-1], 1.5))
    eng = unary_union(out).buffer(0)
    return eng.intersection(region)


def comedy_features():
    holes, eng = [], []
    for s in (-1, 1):
        ex, ey = s * 27.0, 104.0
        # smiling closed eye: upward-bowed crescent
        eye = G.ellipse(ex, ey, 17.5, 13.0).difference(G.ellipse(ex, ey - 8.5, 20.0, 13.0))
        holes.append(soften(eye, 1.2))
        eng.append(tapered_arc(ex, ey + 6, 19.0, 15.0, 25, 155, 3.4))           # brow
        eng.append(tapered_arc(ex + s * 6, ey - 20, 13.0, 8.0, 200 if s < 0 else -20,
                               260 if s < 0 else -80, 1.8))                     # cheek
    mouth = G.ellipse(0, 66, 39.0, 33.0).intersection(box(-50, 0, 50, 66))
    mouth = mouth.difference(G.ellipse(0, 74, 41.0, 13.0))
    holes.append(soften(mouth, 2.0))
    for s in (-1, 1):                                                             # dimples
        eng.append(tapered_arc(s * 44.0, 66, 6.0, 9.0, 90 + s * 90 - 40, 90 + s * 90 + 40, 1.8))
    eng.append(tapered_arc(0, 78, 5.0, 6.0, 200, 340, 1.4))                       # nose
    return unary_union(holes), unary_union(eng)


def tragedy_features():
    holes, eng = [], []
    for s in (-1, 1):
        ex, ey = s * 27.0, 102.0
        # sad eye: downward-bowed crescent, outer end drooping
        eye = G.ellipse(0, 0, 17.0, 11.0).difference(G.ellipse(0, 7.5, 19.0, 11.0))
        eye = affinity.rotate(eye, s * -18, origin=(0, 0))
        holes.append(soften(affinity.translate(eye, ex, ey), 1.2))
        # brows rising to the centre
        brow = tapered_arc(0, 0, 20.0, 9.0, 30, 150, 3.2)
        brow = affinity.rotate(brow, s * 22, origin=(0, 0))
        eng.append(affinity.translate(brow, ex, ey + 9))
        # tear-track lines under the eyes
        eng.append(tapered_arc(ex + s * 8, ey - 26, 10.0, 16.0, 120 if s < 0 else 60,
                               190 if s < 0 else -10, 1.6))
    mouth = G.ellipse(0, 40, 33.0, 26.0).intersection(box(-50, 40, 50, 80))
    mouth = mouth.difference(G.ellipse(0, 38, 24.0, 15.0))
    holes.append(soften(mouth, 2.0))
    eng.append(tapered_arc(0, 136, 18.0, 6.0, 200, 340, 1.6))                    # forehead
    eng.append(tapered_arc(0, 130, 12.0, 4.0, 200, 340, 1.2))
    eng.append(tapered_arc(0, 80, 5.0, 6.0, 200, 340, 1.4))                      # nose
    eng.append(tapered_arc(0, 22, 12.0, 5.0, 20, 160, 1.4))                      # chin
    return unary_union(holes), unary_union(eng)


def place(g, m):
    """Local mask coords -> front elevation: tilt about the face centre, lift, shift."""
    g = affinity.rotate(g, m["tilt"], origin=(0, FACE_H / 2))
    return affinity.translate(g, m["cx"], MASK_Z + m.get("dz", 0.0))


def mask_parts(name, m, face_mat, features, y_back, rib_note):
    face = face_outline()
    holes, feat_eng = features()
    ribbons = unary_union([ribbon_shape(s) for s in m["ribbons"]])
    rib_layer = unary_union([face, ribbons])
    back = rib_layer.buffer(2.5, quad_segs=8)
    big_holes = holes.buffer(1.2, quad_segs=8)

    # face layer
    border = G.ring(face.buffer(-3.5), face.buffer(-4.3))
    face_eng = unary_union([feat_eng, border]).difference(holes.buffer(1.0))
    face_eng = face_eng.intersection(face.buffer(-0.6))
    # ribbon layer: engrave only what shows beside the face
    show = rib_layer.difference(face.buffer(0.8))
    rib_eng = unary_union([ribbon_engrave(s, show.buffer(-0.8)) for s in m["ribbons"]])
    rib_eng = unary_union([rib_eng, G.ring(rib_layer.buffer(-1.6), rib_layer.buffer(-2.3)).intersection(show)])

    face_w = place(face.difference(holes), m)
    face_e = place(face_eng, m)
    rib_w = place(rib_layer.difference(big_holes), m)
    rib_e = place(rib_eng, m).intersection(rib_w.buffer(-0.5))
    back_w = place(back.difference(big_holes), m)

    # legs: vertical in the world, tenon through the base top + bottom, leg up into the backer
    legs = []
    zt = MASK_Z + m.get("dz", 0.0) + 40.0
    for s in (-1, 1):
        lx = m["cx"] + s * LEG_DX
        legs.append(G.rect(LEG_W, zt - BASE_H, lx - LEG_W / 2, BASE_H))
        legs.append(G.rect(TENON_W, BASE_H - 0.5, lx - TENON_W / 2, 0.5))
    back_w = unary_union([back_w] + legs).difference(place(big_holes, m)).buffer(0)

    parts = [
        Part(f"{name}_backer", "walnut_6", back_w,
             poses=[upright(0, y_back, 0)],
             note=f"Layer 1 of 3 (rear, walnut). Two legs: the shoulders sit on the base top and the "
                  f"tenons go through the top and bottom slots."),
        Part(f"{name}_ribbons", "maple_3", rib_w, engrave=rib_e,
             poses=[upright(0, y_back - tW6, 0)],
             note=f"Layer 2 of 3 (maple ribbon layer). {rib_note} Glue on the backer, openings aligned."),
        Part(f"{name}_face", face_mat, face_w, engrave=face_e,
             poses=[upright(0, y_back - tW6 - tM3, 0)],
             note="Layer 3 of 3 (face). Glue on the ribbon layer, openings aligned."),
    ]
    leg_x = [m["cx"] + s * LEG_DX for s in (-1, 1)]
    return parts, leg_x


# ------------------------------------------------------------------ base box
def base_parts(slots_top, plate_text):
    t = tW6
    L, W, H = BASE_L, BASE_D, BASE_H
    ox, oy = -L / 2, -W / 2
    rank = {"top": 0, "bottom": 1, "front": 2, "back": 3, "left": 4, "right": 5}
    spec = {
        "top":    (L, W, {"v0": "front", "v1": "back", "u0": "left", "u1": "right"}),
        "bottom": (L, W, {"v0": "front", "v1": "back", "u0": "left", "u1": "right"}),
        "front":  (L, H, {"v0": "bottom", "v1": "top", "u0": "left", "u1": "right"}),
        "back":   (L, H, {"v0": "bottom", "v1": "top", "u0": "left", "u1": "right"}),
        "left":   (W, H, {"v0": "bottom", "v1": "top", "u0": "front", "u1": "back"}),
        "right":  (W, H, {"v0": "bottom", "v1": "top", "u0": "front", "u1": "back"}),
    }
    poses = {
        "top":    Pose((ox, oy, H - t), (0, 0, 0)),
        "bottom": Pose((ox, oy, 0), (0, 0, 0)),
        "front":  Pose((ox, oy + t, 0), (90, 0, 0)),
        "back":   Pose((ox, oy + W, 0), (90, 0, 0)),
        "left":   Pose((ox, oy, 0), (90, 0, 90)),
        "right":  Pose((ox + L - t, oy, 0), (90, 0, 90)),
    }
    # slot rectangles in top/bottom panel coords (panel origin at world (ox, oy))
    slots = unary_union([G.rect(TENON_W + SLOT_CLEARANCE, SLOT_W, x - ox - (TENON_W + SLOT_CLEARANCE) / 2,
                                yc - oy - SLOT_W / 2) for x, yc in slots_top])
    shapes = {}
    for pname, (A, B, nb) in spec.items():
        edges = {e: (rank[pname] < rank[n]) for e, n in nb.items()}
        corners = {}
        for cu in ("u0", "u1"):
            for cv in ("v0", "v1"):
                names = [pname, nb[cu], nb[cv]]
                corners[(cu, cv)] = min(names, key=lambda n: rank[n]) == pname
        shapes[pname] = G.finger_panel(A, B, t, edges, corners)
    shapes["top"] = shapes["top"].difference(slots)
    shapes["bottom"] = shapes["bottom"].difference(slots)

    notes = {
        "top": "Box top with the 4 leg slots (2 per mask).",
        "bottom": "Box bottom: the same 4 slots locate the leg tenons a second time.",
        "front": "Front wall; the maple title plate is glued on it.",
        "back": "Back wall.",
        "left": "End wall.",
        "right": "End wall.",
    }
    parts = [Part(f"base_{n}", "walnut_6", shapes[n], poses=[poses[n]], note=notes[n])
             for n in ("top", "bottom", "front", "back")]
    parts.append(Part("base_end", "walnut_6", shapes["left"], poses=[poses["left"], poses["right"]],
                      note="End wall (2 identical ends)."))
    assert shapes["left"].equals(shapes["right"])

    pw, ph = 244.0, 30.0
    eng = unary_union([
        G.text(plate_text, "serif_bold", 7.0, pw / 2, ph / 2 - 3.5, "center", 0.6, pw - 26),
        G.border_line(pw, ph, 2.0, 0.6, r=1.5),
        G.ring(G.rrect(pw - 7.0, ph - 7.0, 1.0, 3.5, 3.5), G.rrect(pw - 7.8, ph - 7.8, 0.8, 3.9, 3.9)),
    ])
    parts.append(Part("title_plate", "maple_3", G.rrect(pw, ph, 2.0), engrave=eng,
                      poses=[upright(-pw / 2, oy, (H - ph) / 2)],
                      note="Glue centred on the front wall."))
    return parts


@product
def theater_masks(plate_text=PLATE_TEXT):
    yc_back, yt_back = Y_C, Y_T
    c_parts, c_legs = mask_parts("comedy", COMEDY, "maple_3", comedy_features, yc_back,
                                 "Ribbons on the left.")
    t_parts, t_legs = mask_parts("tragedy", TRAGEDY, "walnut_3", tragedy_features, yt_back,
                                 "Ribbons on both sides.")
    slots = [(x, yc_back - tW6 / 2) for x in c_legs] + [(x, yt_back - tW6 / 2) for x in t_legs]
    parts = t_parts + c_parts + base_parts(slots, plate_text)

    allg = unary_union([p.shape for p in c_parts + t_parts])
    minx, _, maxx, maxz = allg.bounds
    W = max(maxx, BASE_L / 2) - min(minx, -BASE_L / 2)
    pieces = sum(p.qty for p in parts)
    summary = (f"Comedy and tragedy theater-masks award, {W:.0f} mm wide x {maxz:.0f} mm tall x "
               f"{BASE_D:.0f} mm deep. Two overlapping 3-layer masks (comedy: maple face, tragedy: walnut "
               f"face, both on a walnut backer with an engraved maple ribbon layer) with cut eye and mouth "
               f"openings, standing on leg tenons in a finger-jointed walnut box base "
               f"{BASE_L:.0f} x {BASE_D:.0f} x {BASE_H:.0f} mm. Maple plate engraved "
               f"\"{plate_text}\". {len(parts)} distinct parts, {pieces} pieces.")
    return Product(
        "theater-masks", "Theater Masks Award (Best Actor)", 89, "award", summary, parts,
        camera="front_3q", priority=1,
        hardware=[
            "Wood glue (Titebond II), about 15 ml, for the mask layers, the base box and the title plate",
            "4 x 10 mm self-adhesive felt pads under the base",
        ],
        assembly=[
            "Pop all parts out of the sheets. Sort them into the comedy mask (light maple face), the tragedy "
            "mask (dark walnut face) and the base (the six finger-jointed walnut panels and the maple plate).",
            "Comedy mask: lay the walnut comedy_backer flat, face up (legs pointing towards you). Spread a thin "
            "coat of glue on it, keeping 3 mm away from the eye and mouth openings, and lay the maple ribbon "
            "layer on it with the openings and outline lined up (an even 2.5 mm walnut rim shows all round). "
            "Glue the maple comedy face on top the same way. Clamp or weight it flat (a stack of books) for "
            "30 minutes and wipe any glue out of the openings with a damp cotton bud.",
            "Tragedy mask: the same three steps with the tragedy parts (walnut backer, maple ribbon layer, "
            "walnut face).",
            "Base box: fit the four walls (front, back and the two ends) around the bottom panel so the "
            "fingers interlock, then press the top panel on. Check the 4 slots in the top line up with the "
            "4 slots in the bottom. Glue the joints (a little glue on each finger), square the box and let "
            "it set for 30 minutes.",
            "Glue the maple title plate centred on the front wall.",
            "Push the tragedy mask's two leg tenons down through the two rear slots in the top until they go "
            "into the matching slots in the bottom and the leg shoulders sit on the top. Then fit the comedy "
            "mask in the two front slots; it stands just in front of the tragedy mask. No glue is needed; "
            "add a drop in the top slots if you want the masks fixed for good.",
            "Stick the 4 felt pads under the base corners.",
        ],
        sample_text=plate_text,
        personalization=("Title plate: one line up to about 36 characters (theatre / award / year). Change "
                         "PLATE_TEXT in kit_theater_masks.py or call theater_masks(plate_text=...)."),
        process_notes=(
            "Price $89 is a guess at retail for a 12 x 9.5 in (304 x 242 mm) premium layered award kit; it needs a costing pass "
            "in costing.py / cost_model.xlsx. Every part fits the 305 x 508 mm sheet (largest: the base top and "
            "bottom, 290 x 80 mm, and the tragedy backer). Materials: walnut ply 6.4 mm (2 backers on one sheet + 6 base "
            "panels on a second sheet, so 2 sheets), maple ply 3.2 mm (2 ribbon layers + comedy face + plate, about 1 sheet), "
            "walnut ply 3.2 mm (tragedy face, part of 1 sheet). All engraving is on the top face, no mirrored "
            "files.\n\n"
            "Differences from the concept: the ribbons are one engraved maple layer (not separately stacked "
            "ribbon pieces), the masks are a little less tilted, the base corner brackets are not modelled "
            "(the finger joints give the box corners), and the box is closed (6 panels) so the leg tenons are "
            "located twice for a rigid stand. Test cut first: the 6.55 mm slots and the 12.15 mm tenon slots "
            "on real 6.4 mm walnut stock; the eye-opening tips should cut cleanly (they are rounded to "
            "1.2 mm).\n" + FULFILMENT),
    )


FULFILMENT = """
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave all sheets (walnut 6.4, walnut 3.2, maple 3.2) | Fabricator (Pololu) | Send the `.svg` files. Laser edges are the finish: no sanding, stain or paint. All engraving is on the top face. |
| Pack the sheets + glue/pad bag + QR assembly card | Fabricator | Leave the parts in the sheets on micro-tabs so the mask layers stay sorted by mask. |
| Hardware bag: 15 ml wood glue, 4 felt pads | Hardware supplier | Stock catalog items; the fabricator can stock them, or drop-ship. No screws, dowels or brass. |
| Personalised title plate | Andrew -> fabricator | Change PLATE_TEXT (or pass plate_text=) in `kit_theater_masks.py`, run `python run_kits.py theater-masks`, send the one changed plate SVG. Remove this touch with an order form that fills the text and runs the generator. |
| Gluing the mask layers and the base box | Customer | About 1 hour plus clamp time; the outlines and openings align the layers. |
| First article / test cut | Andrew (once) | Check the slot fit on real 6.4 mm walnut and that the eye tips cut clean. After that no hands-on step remains. |
"""
