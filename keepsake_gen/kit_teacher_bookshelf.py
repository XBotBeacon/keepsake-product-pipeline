"""Advanced flat-pack kit: teacher retirement apple bookshelf
("MRS. ALVAREZ — 32 YEARS OF INSPIRING MINDS").

Concept: 09_Ideabook/concepts/round7/55-teacher-apple.png (round7/PROMPT.md concept 55).

Build (world Z up, -Y toward the viewer, mm, base centred on the origin):
  base        open-bottom finger-jointed walnut 6 mm box (top plate + 4 walls). The top plate
              carries every locating slot. A birch 3 mm name plate is screwed to the front wall
              with 2 brass round-head screws.
  shelf       slotted walnut 6 mm left side and a shorter walnut divider, tied by 2 walnut back
              rails whose tusk tenons pass through both and are locked by 3 mm brass pins.
  books       4 layered birch books, tallest on the left: an engraved birch 3 mm spine (bands +
              title), 3 birch 6 mm page layers (inset 1.5 mm so the cover lip shows) and a birch
              3 mm back cover whose tab drops into the base. The customer glues each book.
  apple       red acrylic apple core (2 x 3 mm laminated, Ponoko red) between two walnut 3 mm rims
              (ring + stem + leaf frame) and a green leaf-and-stem core (2 x 3 mm Ponoko green). The core's
              2 bottom tabs drop into the base; its side tenon drops into a notched walnut post
              on the right and is pinned with a brass pin.

PARAMETERS: PLATE_TEXT and SPINE_TITLES below (or call make(plate_text=..., spine_titles=...)).
All engraving is on the top (front-facing) face of its part.
"""
import math

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import geom as G
import model
from builders import T, finger_box, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "teacher-bookshelf"

# ------------------------------------------------------------------ parameters
PLATE_TEXT = "MRS. ALVAREZ — 32 YEARS OF INSPIRING MINDS"
SPINE_TITLES = ("LESSONS", "PATIENCE", "KINDNESS", "CURIOSITY")   # left (tallest) to right

# ------------------------------------------------------------------ extra materials
# AUDIT FIX 2026-10-29: coloured acrylic is not stocked in 6 mm, so the apple and the leaf are each two
# laminated 3 mm layers of Ponoko stock red / green (2 colours); maple -> birch; 3 page layers per book.
import fixkit_post  # noqa: E402

model.MATERIALS.setdefault("acrylic_red_3", dict(
    t=3.0, label='Cast acrylic, red 3 mm (Ponoko stock colour)', render="burgundy_photo", laser=True))
model.MATERIALS.setdefault("acrylic_green_3", dict(
    t=3.0, label='Cast acrylic, green 3 mm (Ponoko stock colour)', render="forest_photo", laser=True))

tW6, tW3, tM6, tM3 = T("walnut_6"), T("walnut_3"), T("birch_6"), T("birch_3")
tR6 = 2 * T("acrylic_red_3")          # laminated apple core
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ key dimensions
BASE_L, BASE_W, BASE_H = 340.0, 80.0, 34.0     # base box outer size
Z0 = BASE_H                                     # top surface of the base
TAB_W = 14.0                                    # tab length along its edge
TAB_D = tW6                                     # tabs go through the 6.4 mm top plate

SIDE_X = -150.0                                 # outer (left) face of the left side
SIDE_Y0, SIDE_Y1 = -26.0, 32.0                  # depth range of the side and divider
SIDE_H = 158.0
DIV_H = 100.0
SIDE_TAB_Y = (-12.0, 16.0)

RAIL_Y_BACK = 29.0                              # rails: y in [RAIL_Y_BACK - tW6, RAIL_Y_BACK]
RAIL_Z = ((20.0, 40.0), (68.0, 88.0))           # (bottom, top) above Z0
TENON_H, TENON_OUT = 12.0, 10.0                 # tusk tenon height / protrusion
PIN_D, PIN_L, PIN_GAP = 3.0, 20.0, 1.5          # brass pin; hole centre PIN_GAP outside the face (draw-bore)

BOOK_W, BOOK_GAP = 37.0, 1.5
BOOK_H = (150.0, 140.0, 130.0, 120.0)
PAGE_LAYERS, PAGE_INSET = 3, 1.5
BOOK_X0 = SIDE_X + tW6 + 1.0
BOOK_Y_FRONT = RAIL_Y_BACK - tW6 - 0.4 - (2 * tM3 + PAGE_LAYERS * tM6)
DIV_X = BOOK_X0 + 4 * BOOK_W + 3 * BOOK_GAP + 1.0   # left face of the divider

APPLE_W = 124.0                                 # apple body width (without tenon)
APPLE_RAW_H = 124.0                             # apple height before the flat foot is shaved
APPLE_XMAX = 150.0                              # right extreme of the apple body
POST_X = APPLE_XMAX + 2.0                       # left face of the right post
POST_Y = (-20.0, 20.0)
POST_TAB_Y = (-11.0, 11.0)
RIM_W = 5.0                                     # visible walnut rim width
APPLE_Y0 = -tR6 / 2                             # apple core: y in [-3, 3]

PLATE_W, PLATE_H = 286.0, 22.0
SCREW_X = 134.0                                 # +/- from centre


# ------------------------------------------------------------------ apple geometry
def _apple_raw():
    """Apple outline (no stem) in a local frame, bottom flat at y=0, centred on x=0."""
    circles = unary_union([G.circle(-24, 66, 44, 96), G.circle(24, 66, 44, 96)])
    lower = unary_union([circles.intersection(box(-200, -10, 200, 66)),
                         G.ellipse(-16, 34, 36, 34, 96), G.ellipse(16, 34, 36, 34, 96)]).convex_hull
    lobes = unary_union([circles, lower])
    top_dimple = G.ellipse(0, 116, 14, 10, 48)
    body = lobes.difference(top_dimple)
    body = body.buffer(6, quad_segs=12).buffer(-6, quad_segs=12)       # smooth the inner corners
    minx, miny, maxx, maxy = body.bounds
    body = affinity.scale(body, APPLE_W / (maxx - minx), APPLE_RAW_H / (maxy - miny), origin=(0, 0))
    minx, miny, maxx, maxy = body.bounds
    body = affinity.translate(body, -(minx + maxx) / 2, -miny)
    # flat foot: shave the bottom so ~56 mm sits flat on the base
    cut = 0.0
    for _ in range(40):
        foot = body.intersection(box(-200, cut, 200, cut + 0.01))
        if foot.length / 2 >= 46:
            break
        cut += 0.5
    body = body.intersection(box(-200, cut, 200, 400))
    return affinity.translate(body, 0, -cut)


APPLE_LOCAL = _apple_raw()
APPLE_HT = APPLE_LOCAL.bounds[3]
APPLE_CX = APPLE_XMAX - APPLE_LOCAL.bounds[2]           # world x of the apple's centre line


def _widest_z():
    best, bz = -1, 0
    for i in range(10, int(APPLE_HT) - 10):
        seg = APPLE_LOCAL.intersection(box(0, i, 200, i + 0.01))
        if not seg.is_empty and seg.bounds[2] > best:
            best, bz = seg.bounds[2], i
    return bz


TENON_ZC = _widest_z()                                  # tenon centre height (above Z0)
POST_H = TENON_ZC + TENON_H / 2 + 18.0


def apple_stem_leaf():
    """Stem and leaf outlines in the apple's local frame."""
    top = APPLE_LOCAL.intersection(box(-3, 0, 3, 400)).bounds[3]   # dimple bottom on the centre line
    stem = Polygon([(-3.6, top - 6), (3.6, top - 6), (1.6, top + 24), (-5.4, top + 23)])
    stem = stem.buffer(1.0, quad_segs=6).buffer(-1.0, quad_segs=6)
    leaf_len, leaf_w = 46.0, 24.0
    pts = []
    for i in range(41):
        u = i / 40
        pts.append((u * leaf_len, (leaf_w / 2) * math.sin(math.pi * u) ** 0.85))
    for i in range(39, 0, -1):
        u = i / 40
        pts.append((u * leaf_len, -(leaf_w / 2) * math.sin(math.pi * u) ** 0.85))
    leaf = Polygon(pts)
    leaf = affinity.rotate(leaf, 28, origin=(0, 0))
    leaf = affinity.translate(leaf, 1.0, top + 11)
    return stem, leaf


STEM, LEAF = apple_stem_leaf()


def apple_parts():
    body = APPLE_LOCAL
    # core: body + 2 bottom tabs + right tenon
    tabs = [G.rect(TAB_W, TAB_D, x - TAB_W / 2, -TAB_D) for x in (-18.0, 18.0)]
    xr = body.bounds[2]
    tenon_end = (POST_X + tW6 + TENON_OUT) - APPLE_CX
    tenon = G.rect(tenon_end - (xr - 10), TENON_H, xr - 10, TENON_ZC - TENON_H / 2)
    pin = G.circle(POST_X + tW6 + PIN_GAP - APPLE_CX, TENON_ZC, PIN_D / 2 + 0.1, 24)
    core = unary_union([body] + tabs + [tenon]).difference(pin)
    # rim ring + stem + leaf frame (front and back, same part)
    ring = body.difference(body.buffer(-RIM_W, quad_segs=12))
    leaf_frame = LEAF.difference(LEAF.buffer(-2.6, quad_segs=8))
    rim = unary_union([ring, STEM, leaf_frame])
    rim = rim.buffer(0.3, quad_segs=6).buffer(-0.3, quad_segs=6)
    # green core = leaf + stem (in the core plane, clear of the red apple); the walnut rims
    # overlap it by 1 mm all round for glue
    leaf_core = unary_union([LEAF, STEM]).buffer(-1.0, quad_segs=8)
    leaf_core = leaf_core.difference(body.buffer(0.4, quad_segs=12))
    leaf_core = max(G.polys(leaf_core), key=lambda g: g.area)
    # engraved side veins on the leaf (front face)
    a0, a1 = LEAF.exterior.coords[0], LEAF.exterior.coords[40]
    veins = [G.line_rect(a0[0], a0[1], a1[0], a1[1], 0.8)]
    for k in (0.3, 0.5, 0.7):
        px, py = a0[0] + (a1[0] - a0[0]) * k, a0[1] + (a1[1] - a0[1]) * k
        ang = math.atan2(a1[1] - a0[1], a1[0] - a0[0])
        for s in (1, -1):
            dx = math.cos(ang + s * 0.75) * 8.0
            dy = math.sin(ang + s * 0.75) * 8.0
            veins.append(G.line_rect(px, py, px + dx, py + dy, 0.6))
    leaf_eng = unary_union(veins).intersection(LEAF.buffer(-3.2))

    xl = APPLE_CX
    return [
        Part("apple_core", "acrylic_red_3", core,
             poses=[upright(xl, APPLE_Y0 + tR6 / 2, Z0), upright(xl, APPLE_Y0 + tR6, Z0)],
             note="Red acrylic apple, 2 identical 3 mm layers glued face to face (clear epoxy) into a 6 mm "
                  "core. 2 bottom tabs drop into the base; the right tenon drops into the notched post and "
                  "takes a brass pin. Peel the film first."),
        Part("apple_rim", "walnut_3", rim,
             poses=[upright(xl, APPLE_Y0, Z0), upright(xl, APPLE_Y0 + tR6 + tW3, Z0)],
             note="2 identical rims (front + back): ring, stem and leaf frame in one piece. "
                  "Glue one to each face of the apple core, sandwiching the green leaf."),
        Part("apple_leaf", "acrylic_green_3", leaf_core, engrave=leaf_eng,
             poses=[upright(xl, APPLE_Y0 + tR6 / 2, Z0), upright(xl, APPLE_Y0 + tR6, Z0)],
             note="Green acrylic leaf + stem core, 2 layers of 3 mm, engraved veins facing front. Sits between the rims' "
                  "leaf frames and stems, above the red apple."),
    ], core


# ------------------------------------------------------------------ shelf
def tusk_rail():
    """Back rail in its own frame: x from the left tenon tip, y from the rail bottom."""
    body_l = DIV_X - (SIDE_X + tW6)
    rh = RAIL_Z[0][1] - RAIL_Z[0][0]
    lt = TENON_OUT + tW6
    body = G.rect(body_l, rh, lt, 0)
    ty = (rh - TENON_H) / 2
    tenons = [G.rect(lt, TENON_H, 0, ty), G.rect(lt, TENON_H, lt + body_l, ty)]
    pins = [G.circle(TENON_OUT - PIN_GAP, rh / 2, PIN_D / 2 + 0.1, 24),
            G.circle(lt + body_l + tW6 + PIN_GAP, rh / 2, PIN_D / 2 + 0.1, 24)]
    return unary_union([body] + tenons).difference(unary_union(pins)), lt + body_l + lt


def mortises():
    """Rail mortises in a side/divider frame (x = world y - SIDE_Y0, y = height above Z0)."""
    yc = RAIL_Y_BACK - tW6 / 2 - SIDE_Y0
    out = []
    for zb, zt in RAIL_Z:
        zc = (zb + zt) / 2
        out.append(G.rect(tW6 + SC, TENON_H + SC, yc - (tW6 + SC) / 2, zc - (TENON_H + SC) / 2))
    return unary_union(out)


def side_shape(h, r_front, r_back):
    d = SIDE_Y1 - SIDE_Y0
    body = G.rect(d, h)
    # round the two top corners (front is at local x=0)
    for (cx, r) in ((r_front, r_front), (d - r_back, r_back)):
        if r > 0:
            corner = G.rect(r, r, cx - r if cx < d / 2 else cx, h - r)
            body = body.difference(corner).union(G.circle(cx, h - r, r, 48).intersection(G.rect(d, h)))
    tabs = [G.rect(TAB_W, TAB_D, y - SIDE_Y0 - TAB_W / 2, -TAB_D) for y in SIDE_TAB_Y]
    return unary_union([body] + tabs).difference(mortises())


def shelf_parts():
    side = side_shape(SIDE_H, 16.0, 6.0)
    div = side_shape(DIV_H, 10.0, 4.0)
    rail, rail_l = tusk_rail()
    rh = RAIL_Z[0][1] - RAIL_Z[0][0]
    parts = [
        Part("left_side", "walnut_6", side,
             poses=[Pose((SIDE_X, SIDE_Y0, Z0), (90, 0, 90))],
             note="Tall slotted side. 2 tabs drop into the base; the 2 back rails pass through its slots."),
        Part("divider", "walnut_6", div,
             poses=[Pose((DIV_X, SIDE_Y0, Z0), (90, 0, 90))],
             note="Short slotted divider between the books and the apple."),
        Part("back_rail", "walnut_6", rail,
             poses=[upright(SIDE_X - TENON_OUT, RAIL_Y_BACK, Z0 + zb) for zb, _ in RAIL_Z],
             note="2 identical tusk-tenon rails, locked with 4 brass pins (no glue)."),
    ]
    # right post: arched top, notch from the top for the apple tenon
    pd = POST_Y[1] - POST_Y[0]
    post = G.arch_top(pd, POST_H, rise=7.0)
    notch_y = APPLE_Y0 - POST_Y[0] - SC / 2
    notch_bot = TENON_ZC - TENON_H / 2 - 0.3
    post = post.difference(G.rect(tR6 + SC, POST_H, notch_y, notch_bot))
    post = post.union(unary_union([G.rect(TAB_W, TAB_D, y - POST_Y[0] - TAB_W / 2, -TAB_D)
                                   for y in POST_TAB_Y]))
    parts.append(Part("apple_post", "walnut_6", post,
                      poses=[Pose((POST_X, POST_Y[0], Z0), (90, 0, 90))],
                      note="Right post. The apple tenon drops into its top notch; a brass pin goes "
                           "through the tenon outside the post."))
    return parts, rail_l, rh


# ------------------------------------------------------------------ books
def spine_art(w, h, title):
    rules = []
    for y in (12.0, 15.0, h - 15.0, h - 12.0, 26.0, h - 26.0):
        rules.append(G.line_rect(4.0, y, w - 4.0, y, 0.8))
    t = G.text(title, "serif_book", 6.2, 0, 0, "left", 0.9, max_w=h - 64)
    t = affinity.rotate(t, -90, origin=(0, 0))                 # reads top to bottom (US spines)
    t = G.fit_block_center(t, w / 2, h / 2)
    return unary_union(rules + [t])


def book_parts(titles):
    parts = []
    for i, h in enumerate(BOOK_H):
        x0 = BOOK_X0 + i * (BOOK_W + BOOK_GAP)
        title = titles[i] if i < len(titles) else ""
        spine = G.rrect(BOOK_W, h, 1.5)
        y_back = BOOK_Y_FRONT + tM3
        parts.append(Part(f"book{i + 1}_spine", "birch_3", spine, engrave=spine_art(BOOK_W, h, title),
                          poses=[upright(x0, y_back, Z0)],
                          note=f"Book {i + 1} spine, engraved \"{title}\" with bands; faces front."))
        page = G.rrect(BOOK_W - 2 * PAGE_INSET, h - 2 * PAGE_INSET, 1.0)
        poses = []
        for k in range(PAGE_LAYERS):
            y_back += tM6
            poses.append(upright(x0 + PAGE_INSET, y_back, Z0))
        parts.append(Part(f"book{i + 1}_pages", "birch_6", page, poses=poses,
                          note=f"Book {i + 1} page block: {PAGE_LAYERS} identical layers, glued in a stack."))
        y_back += tM3
        cover = unary_union([G.rrect(BOOK_W, h, 1.5), G.rect(TAB_W, TAB_D, (BOOK_W - TAB_W) / 2, -TAB_D)])
        parts.append(Part(f"book{i + 1}_back_cover", "birch_3", cover,
                          poses=[upright(x0, y_back, Z0)],
                          note=f"Book {i + 1} back cover; its tab locates the book in the base."))
    return parts


# ------------------------------------------------------------------ base
def base_slots(apple_core):
    """Slots in world XY (cut out of the base top plate)."""
    s = []
    for x_face in (SIDE_X, DIV_X):
        for y in SIDE_TAB_Y:
            s.append(G.rect(tW6 + SC, TAB_W + SC, x_face - SC / 2, y - (TAB_W + SC) / 2))
    for y in POST_TAB_Y:
        s.append(G.rect(tW6 + SC, TAB_W + SC, POST_X - SC / 2, y - (TAB_W + SC) / 2))
    yb = BOOK_Y_FRONT + 2 * tM3 + PAGE_LAYERS * tM6           # back face of the back covers
    for i in range(len(BOOK_H)):
        xc = BOOK_X0 + i * (BOOK_W + BOOK_GAP) + BOOK_W / 2
        s.append(G.rect(TAB_W + SC, tM3 + SC, xc - (TAB_W + SC) / 2, yb - tM3 - SC / 2))
    for x in (-18.0, 18.0):
        xc = APPLE_CX + x
        s.append(G.rect(TAB_W + SC, tR6 + SC, xc - (TAB_W + SC) / 2, APPLE_Y0 - SC / 2))
    return unary_union(s)


def base_parts(apple_core, plate_text):
    raw = finger_box(BASE_L, BASE_W, BASE_H, "walnut_6", name="base", lid=False, finger=22.0)
    out = []
    t = tW6
    for p in raw:
        kind = p.name.split("_", 1)[1]
        if kind == "bottom":
            # flipped box: the "bottom" becomes the top plate
            shape = p.shape.difference(affinity.translate(base_slots(apple_core), BASE_L / 2, BASE_W / 2))
            out.append(Part("base_top", "walnut_6", shape, poses=[flat(-BASE_L / 2, -BASE_W / 2, BASE_H - t)],
                            note="Top plate with all the locating slots. Finger-jointed to the 4 walls."))
        else:
            # mirror the wall about its mid-height so the finger edge is at the top
            shape = affinity.scale(p.shape, 1, -1, origin=(0, BASE_H / 2))
            if kind in ("front", "back"):
                if kind == "front":
                    pil = unary_union([G.circle(BASE_L / 2 + sx, BASE_H / 2, 1.0, 16)
                                       for sx in (-SCREW_X, SCREW_X)])
                    shape = shape.difference(pil)
                    out.append(Part("base_front", "walnut_6", shape, poses=p.poses,
                                    note="Front wall; 2 pilot holes for the plate screws."))
                else:
                    out.append(Part("base_back", "walnut_6", shape, poses=p.poses, note="Back wall."))
            else:
                if out and out[-1].name == "base_end":
                    out[-1].poses += p.poses
                else:
                    out.append(Part("base_end", "walnut_6", shape, poses=list(p.poses),
                                    note="2 identical end walls."))
    # name plate (birch 3), screwed to the front wall
    eng_txt = G.text(plate_text, "serif_book", 6.8, PLATE_W / 2, PLATE_H / 2 - 3.4, "center", 0.5,
                     max_w=PLATE_W - 34)
    holes = unary_union([G.circle(PLATE_W / 2 + sx, PLATE_H / 2, 1.6, 24) for sx in (-SCREW_X, SCREW_X)])
    plate = G.rrect(PLATE_W, PLATE_H, 1.5).difference(holes)
    out.append(Part("name_plate", "birch_3", plate, engrave=eng_txt,
                    poses=[upright(-PLATE_W / 2, -BASE_W / 2, (BASE_H - PLATE_H) / 2)],
                    note="Engraved name plate; 2 brass screws into the front wall."))
    return out


# ------------------------------------------------------------------ hardware (3D)
def components(rail_l, rh):
    pins = []
    for zb, _ in RAIL_Z:
        for xp in (SIDE_X - PIN_GAP, DIV_X + tW6 + PIN_GAP):
            pins.append(Pose((xp, RAIL_Y_BACK - tW6 / 2 + PIN_L / 2, Z0 + zb + rh / 2), (90, 0, 0)))
    pins.append(Pose((POST_X + tW6 + PIN_GAP, PIN_L / 2, Z0 + TENON_ZC), (90, 0, 0)))
    yf = -BASE_W / 2 - tM3
    screws = [Pose((sx, yf, BASE_H / 2), (90, 0, 0)) for sx in (-SCREW_X, SCREW_X)]
    return [Component("brass_pin", "cyl", (PIN_D / 2, PIN_L), "brass", pins),
            Component("brass_screw_head", "cyl", (3.6, 1.6), "brass", screws)]


# ------------------------------------------------------------------ product
def make(plate_text=PLATE_TEXT, spine_titles=SPINE_TITLES):
    fixkit_post.reset(SLUG)
    fixkit_post.tints(SLUG, {"acrylic_red_3": ((0.50, 0.012, 0.015), 0.08, 0.6),
                             "acrylic_green_3": ((0.03, 0.22, 0.05), 0.08, 0.6)})
    apple, core = apple_parts()
    shelf, rail_l, rh = shelf_parts()
    parts = base_parts(core, plate_text) + shelf + book_parts(spine_titles) + apple
    top = max(Z0 + SIDE_H, max(Z0 + p.shape.bounds[3] for p in apple))
    W = BASE_L
    D = BASE_W + tM3
    summary = (f"Desk mini-bookshelf, about {W:.0f} mm wide x {D:.0f} mm deep x {top:.0f} mm tall "
               f"({W / 25.4:.1f} x {D / 25.4:.1f} x {top / 25.4:.1f} in). A finger-jointed walnut base with an "
               f"engraved birch name plate ({plate_text}) carries a slotted walnut side and divider tied by "
               f"brass-pinned tusk-tenon rails, 4 layered birch books with engraved spines "
               f"({', '.join(spine_titles)}), and a red acrylic apple bookend in a walnut rim with a green "
               f"leaf, held by a notched walnut post.")
    pages = len(BOOK_H) * PAGE_LAYERS
    return Product(
        SLUG, "Teacher Retirement Apple Bookshelf", 119, "gift", summary, parts,
        components=components(rail_l, rh), camera="front_3q", priority=1,
        hardware=[
            "5 x brass pin 3 mm dia x 20 mm (brass rod cut to length, or ISO 2338 3 x 20 mm dowel pins) - "
            "4 lock the rail tenons, 1 locks the apple tenon",
            "2 x #4 x 3/8 in brass round-head wood screws (name plate)",
            "Wood glue (Titebond II), 1 small bottle - books and apple sandwich",
            "Clear 5-minute epoxy, 1 x 4 ml syringe - laminating the 2 apple layers and the 2 leaf layers",
            "4 x clear self-adhesive bumper feet 10 mm (under the base walls, optional)",
        ],
        assembly=[
            "Peel the masking film from the 2 red apple layers and the 2 green leaf layers. Glue each pair face "
            "to face with a thin coat of clear 5-minute epoxy, edges flush (the tabs and tenon line up), and "
            "leave 15 minutes.",
            "Base: push the 2 end walls and the front and back walls onto the finger joints of the top "
            "plate (slotted plate on top, plain finger edges up, the wall with 2 small holes at the front). "
            "Glue the joints and clamp or tape for 30 minutes. Stick the bumper feet under the walls.",
            "Name plate: hold the engraved birch plate on the front wall with its holes over the 2 pilot "
            "holes and drive the 2 brass screws (do not overtighten).",
            f"Books: for each of the 4 books, glue the {PAGE_LAYERS} page layers in a stack, then glue the "
            "engraved spine on the front and the back cover (tab at the bottom) on the back, edges flush "
            "at the bottom. Clamp 30 minutes. Books are numbered 1 (tallest) to 4.",
            "Stand the left side (rounded corner to the front, slots at the back) and the divider in their "
            "base slots. Slide the 2 back rails through the slots in both, from the left, and push a brass pin "
            "front-to-back through the hole in each tenon end, outside the side and the divider (4 pins).",
            "Drop the books into their slots, 1 to 4 from the left, spines facing front.",
            "Apple: glue a walnut rim to the front of the red apple (rims flush with the outline), lay the "
            "green leaf-and-stem piece (engraved veins forward) into the rim's leaf frame and stem, then glue the second rim on the back. Clamp lightly 30 minutes.",
            "Stand the apple post in its slots, then lower the apple so its 2 bottom tabs drop into the base "
            "and its side tenon drops into the post's notch. Push the last brass pin through the tenon hole "
            "outside the post.",
        ],
        sample_text=plate_text + " | spines: " + " / ".join(spine_titles),
        personalization="Name plate: one line up to ~45 characters (name — years / message). Book spines: "
                        "4 short titles, up to ~12 characters each (e.g. subjects taught, values, years).",
        process_notes=(
            "AUDIT FIX 2026-10-29 (audit 2 #53): red and green 6 mm acrylic are not stocked, so the apple core "
            "and the leaf are each 2 laminated 3 mm layers of Ponoko stock red and green (2 acrylic colours); "
            "the apple renders glossy red, not pink. Books: 3 birch 6 page layers each instead of 6 maple (12 "
            "layers instead of 24; the books are 18 mm shallower, front view unchanged). Maple -> birch "
            "everywhere. The optional customer oil step is dropped. Vendor split: Ponoko cuts the walnut 6.4 / "
            "3.2 base, shelf and rims (Pololu has no walnut) and the red and green acrylic (Pololu has no colour "
            "acrylic); the birch books and name plate go on the same Ponoko order so the kit ships once (Pololu "
            "could cut them but it would add a shipment for no saving). No paint, stain or solvent work: the "
            "acrylic layers are epoxied by the customer. "
            "Price $119 is a guess at retail for a ~340 mm multi-material desk piece. PARAMETERS: PLATE_TEXT and SPINE_TITLES at the top of kit_teacher_bookshelf.py "
            "(or make(plate_text=..., spine_titles=...)). Spine titles are not in the concept picture (its "
            "spines only show bands); they are the requested personalisation. Fonts: Palatino (FONTS "
            "'serif_book'). The red and green acrylic get glossy colours in the fixkit_post.py Blender "
            "post-step. Differences from the concept: the left side's brass fittings are tusk-tenon "
            "lock pins (functional) rather than hinges; the right post holds the apple with a notch + pin; "
            "the base finger joints show on the top plate edge as in the concept; the apple's bottom is "
            "flattened to stand on the base. "
            f"NEEDS A TEST CUT: slot fits (tabs in 6.4 mm walnut ply and 3 mm birch; the 2 x 3 mm laminated "
            f"acrylic tabs vary +/-0.3 mm), tusk-tenon pin fit. {pages} birch page layers make the books.\n\n"
            "## Fulfilment / touch points\n\n"
            "| Step | Who |\n|---|---|\n"
            "| Cut + engrave all sheets (walnut 6, walnut 3, birch 6, birch 3, red acrylic 3, green acrylic 3 "
            "offcut), leave masking on acrylic, bag parts per kit with a printed parts sheet | Ponoko |\n"
            "| Brass pins 3 x 20 mm, brass screws, glue, bumper feet | Hardware supplier (e.g. McMaster-Carr "
            "/ Amazon), drop-shipped in bulk to the fabricator, who adds a small bag per kit |\n"
            "| Personalisation: edit the plate and spine text, re-run `python run_kits.py teacher-bookshelf`, "
            "send the name_plate and 4 spine SVGs | Andrew (2-3 minutes per order) |\n"
            "| All gluing (base, books, apple sandwich), pinning, screws | Customer |\n\n"
            "Still needs Andrew's hands: (1) the per-order text edit - remove it with a web order form that "
            "fills PLATE_TEXT / SPINE_TITLES and runs the generator; (2) the hardware bag - remove it by "
            "having the fabricator stock the pins and screws (all standard catalog sizes). No staining, "
            "sanding or painting: walnut and birch ship raw-finished off the laser."),
    )


@product
def teacher_bookshelf():
    return make()
