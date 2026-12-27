"""Round 15 kit (#186): a custom family trivia game, UV colour printed on birch.

Concept: 09_Ideabook/concepts/round15/PROMPT.md concept 186 (built from the written concept; no picture).

  board   280 mm (11 in) round Baltic birch 3 mm, UV printed with PARTIAL coverage (Pololu; the field and rim stay
          bare birch): a spiral track of 32 spaces (START + 5 question categories + "?" any-category spaces) in a
          4-colour house palette (ink navy, terracotta, sage, ochre + cream) winding in to a navy centre
          medallion "THE / Nguyens / FAMILY TRIVIA"; "HOW WELL DO YOU KNOW THE NGUYENS?" runs round the rim.
          Type: Fraunces (hero lines) + Outfit (everything else), both open licence (geom.FONTS).
  tiles   24 question tiles 48 x 34 mm, birch 3 mm, UV printed on bare birch (category band + icon, the family's own
          question, the answer upside down at the foot). They are ONE ganged 192 x 204 mm printed sheet
          cut on a shared grid (each tile edge is cut once), which halves the cut length of 24 loose tiles.
  box     sliding-lid card box 106 x 43 x 52 mm, plain birch 3 mm rectangles (base with 4 tabs, 2 long walls,
          2 end walls with a lid slot, lid with a pull tab); lid UV printed navy "HOW WELL DO YOU KNOW / The Nguyens?".
  pawns   4 cross-lap pawns (2 slotted halves each): black + gold mirror (Ponoko 3 mm stock), white acrylic and
          plain birch (Pololu).
Polish pass 2026-10-31: pre-polish module in _replaced/kit_family_trivia_game_pre_polish.py.
  bought  one 16 mm die, a printed rules card.

Personalisation (parameters, all per order): FAMILY (plural surname as the game says it: "NGUYENS"),
QUESTIONS (24 x (category, question, answer)). CSV batch:
    python kit_family_trivia_game.py --csv orders.csv [--name batch-name]
columns: family, q1..q24, a1..a24, c1..c24 (memories / food / places / who / firsts), order_id.

Blender (prints + acrylic colours, GLB), then the final table-top preview:
    blender -b --factory-startup --python blender_build.py -- --no-render family-trivia-game
    blender -b --factory-startup --python fixkit_post.py -- --samples 64 family-trivia-game
    blender -b --factory-startup --python family_trivia_game_blender.py -- --samples 64

World: table top z = 0, x right, y back, mm; the board's centre at (0, 0).
"""
import math
import os
import sys

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import fixkit_post
import geom as G
import model
import r12_corp as R
import r13_home as HM
import r14_home2 as H
from model import Component, Part, Pose, Product
from products import product

SLUG = "family-trivia-game"

# ------------------------------------------------------------------ materials
BOARD_MAT = "birch_3_uv"
# 2026-10-31 polish: the saturated red/blue/yellow pawns clashed with the muted print. Pawns are now
# black + gold-mirror acrylic (Ponoko stock, 2 colours), white acrylic (Pololu) and plain birch (Pololu).
BLACK, GOLD, WHITE, BIRCH = "acrylic_black_3", "acrylic_gold_3", "acrylic_white_3", "birch_3"
model.MATERIALS.setdefault(BOARD_MAT, dict(
    t=3.0, label="Baltic birch ply 3 mm, UV colour printed (Pololu)", render="birch", laser=True))
model.MATERIALS.setdefault(BLACK, dict(
    t=3.0, label='Cast acrylic, gloss black 3 mm (1/8")', render="black_metal", laser=True))
R.RATE_ALIAS.setdefault(BOARD_MAT, "birch_3")
R.RATE_ALIAS.setdefault(BLACK, "acrylic_white_3")   # same 3 mm cast-acrylic rate
TINTS = {BLACK: ((0.012, 0.012, 0.014), 0.08, 0.7), WHITE: ((0.86, 0.85, 0.82), 0.12, 0.6)}
t3 = 3.0

# ------------------------------------------------------------------ palette (sRGB)
# House palette (ART_DIRECTION round 15): ink navy + terracotta, sage, ochre, with cream; the board and tiles
# are NOT flooded: unprinted areas are bare birch (production PNGs are RGBA, alpha 0 = no ink).
C = dict(
    navy=(31, 42, 68), terracotta=(196, 106, 74), sage=(138, 154, 123), ochre=(201, 154, 59),
    cream=(242, 235, 221), birch=(226, 204, 166),     # birch = texture stand-in for bare wood (never printed)
    navy_soft=(98, 104, 118))
BIRCH_BG = C["birch"]
CATS = {   # key: (label, fill colour, icon, colour of the icon / label on that fill)
    "memories": ("MEMORIES", "terracotta", "photo", "cream"),
    "food": ("FOOD & HOLIDAYS", "ochre", "bowl", "navy"),
    "places": ("PLACES", "sage", "house", "cream"),
    "who": ("WHO SAID IT?", "navy", "bubble", "cream"),
    "firsts": ("FAMILY FIRSTS", "cream", "trophy", "navy"),
}
# two typefaces (geom.FONTS, open licence): Fraunces for the hero lines, Outfit for everything else
F_HERO, F_HERO_R, F_SANS, F_SANS_R = "display", "display_regular", "clean_bold", "clean"
CAT_ORDER = ["memories", "food", "places", "who", "firsts"]

# ------------------------------------------------------------------ personalisation (fictional family)
FAMILY = "NGUYENS"
QUESTIONS = [
    ("memories", "Where did Grandma Lan and Grandpa Minh first meet?", "At a dance in Saigon, 1968"),
    ("food", "What does Mom always cook on Tet morning?", "Banh chung"),
    ("places", "Which beach do we drive to every July?", "Huntington Beach"),
    ("who", "Who asked \"Are we there yet?\" 41 times on one trip?", "Cousin Danny"),
    ("firsts", "Who was the first Nguyen to graduate from college?", "Uncle Tuan, 1994"),
    ("memories", "What was the name of our first family dog?", "Mochi"),
    ("food", "Whose pho wins every family reunion?", "Auntie Mai"),
    ("places", "In which city was Dad born?", "Da Nang"),
    ("who", "Who says \"Eat more, you look skinny\" at every visit?", "Grandma Lan"),
    ("firsts", "Who was the first grandchild?", "Kevin"),
    ("memories", "What broke on the 2015 camping trip?", "The tent pole (and Dad's chair)"),
    ("food", "What dessert does Grandpa sneak at midnight?", "Che ba mau"),
    ("places", "Where did the family live before Houston?", "San Jose"),
    ("who", "Who sings karaoke ballads at every party?", "Uncle Hung"),
    ("firsts", "Who learned to drive first: Linh or Kevin?", "Linh, by 3 weeks"),
    ("memories", "Which cousin got lost at Disneyland?", "Baby Anna, 2009"),
    ("food", "How many egg rolls does Auntie Mai make for Tet?", "About 200"),
    ("places", "Which national park did we visit in 2019?", "Yosemite"),
    ("who", "Who always says \"Five more minutes\"?", "Linh"),
    ("firsts", "Who was the first to move out of state?", "Cousin Tri"),
    ("memories", "What colour was Grandpa's first car?", "Mint green"),
    ("food", "What is always on the table at Thanksgiving?", "Turkey AND spring rolls"),
    ("places", "Where was Mom and Dad's wedding?", "St. Anne's, Houston"),
    ("who", "Who falls asleep first on movie night?", "Dad, every time"),
]
N_TILES = 24

# ------------------------------------------------------------------ dimensions (mm)
RB = 140.0                      # board radius (280 mm)
RIM_IN = 125.0                  # rim band RIM_IN .. RB (bare birch between two navy rules) carries the arc title
BAND, PITCH = 24.0, 28.0        # track width, spiral pitch per turn
R0 = RIM_IN - 3.0 - BAND / 2    # track centreline radius at START
MED_R = 44.0                    # centre medallion radius
TH0 = 205.0                     # START polar angle (deg); the track runs clockwise inward
SPACE_LEN = 31.0
TW, TH = 48.0, 34.0             # question tile
GCOLS, GROWS = 4, 6             # ganged tile sheet 192 x 204
# box
CL, CW, CH = 2 * TW + 4.0, TH + 3.0, 38.0       # cavity: 2 stacks of 12 tiles
BL, BW = CL + 2 * t3, CW + 2 * t3               # 106 x 43
C0 = 2 * t3 + CH                                 # lid channel bottom (base is raised 3 mm)
SLOT_H, BRIDGE = 3.4, 5.0
BH = C0 + SLOT_H + BRIDGE                        # 52.4
TABS = (18.0, 70.0)
TAB_W = 12.0
LID_W = CW - 0.4
PULL = 7.0


# ------------------------------------------------------------------ text (nonzero winding)
# geom._glyph_geom fills glyph contours even-odd. The static Fraunces / Outfit instances keep the variable
# font's OVERLAPPING contours, so even-odd cuts wedge-shaped slivers out of g, y, n, N, K, ?. These local
# versions of geom.text / text_width / r12_corp.fit_text fill by the nonzero rule instead (shared geom.py left
# untouched; see the report).
from functools import lru_cache as _lru
from shapely.geometry import LinearRing as _LR
from shapely.ops import polygonize as _polygonize


@_lru(maxsize=None)
def _glyph_nz(key, ch):
    f = G._font(key)
    cmap = f.getBestCmap()
    gname = cmap.get(ord(ch)) or cmap.get(ord("?"))
    gs = f.getGlyphSet()
    adv = f["hmtx"][gname][0]
    pen = G._FlattenPen(gs, 0.05)
    gs[gname].draw(pen)
    rings = []
    for c in pen.contours:
        if len(c) < 3:
            continue
        lr = _LR(c)
        poly = Polygon(c).buffer(0)
        if not poly.is_empty:
            rings.append((lr, poly, 1 if lr.is_ccw else -1))
    if not rings:
        return Polygon(), adv
    faces = list(_polygonize(unary_union([r for r, _, _ in rings])))
    keep = []
    for fc in faces:
        pt = fc.representative_point()
        if sum(sg for _, poly, sg in rings if poly.contains(pt)) != 0:
            keep.append(fc)
    return (unary_union(keep).buffer(0) if keep else Polygon()), adv


def txt(s, font, cap=10.0, x=0.0, y=0.0, align="center", tracking=0.0, max_w=None):
    """geom.text with nonzero glyph fill (same arguments and metrics)."""
    sc = cap / G._cap_height(font)
    pieces, pen_x = [], 0.0
    for ch in s:
        g, adv = _glyph_nz(font, ch)
        if not g.is_empty:
            pieces.append(affinity.translate(g, pen_x, 0))
        pen_x += adv + tracking / sc
    geom = unary_union(pieces) if pieces else Polygon()
    geom = affinity.scale(geom, sc, sc, origin=(0, 0))
    width = pen_x * sc
    if max_w and width > max_w:
        k = max_w / width
        geom = affinity.scale(geom, k, k, origin=(0, 0))
        width *= k
    dx = {"left": 0, "center": -width / 2, "right": -width}[align]
    return affinity.translate(geom, x + dx, y).buffer(0)


def txt_width(s, font, cap=10.0):
    g = txt(s, font, cap, 0, 0, "left")
    return 0 if g.is_empty else g.bounds[2] - g.bounds[0]


def fit_txt(s, font, cap, cx, y, max_w, tracking=0.0):
    """r12_corp.fit_text with nonzero glyphs. Returns (geometry, scale)."""
    w = txt_width(s, font, cap) + tracking * max(len(s) - 1, 0)
    return txt(s, font, cap, cx, y, "center", tracking, max_w=max_w), (min(1.0, max_w / w) if w else 1.0)


# ------------------------------------------------------------------ painter (as kit_family_property_game)
class Ink:
    def __init__(self):
        self.items = []

    def add(self, p, rgb, g):
        if g is not None and not g.is_empty:
            self.items.append((p, tuple(rgb), g))

    def extend(self, items):
        for it in items:
            self.add(*it)

    def layers(self):
        out = []
        for p, rgb, g in sorted(self.items, key=lambda it: it[0]):
            if out and out[-1][0] == (p, rgb):
                out[-1][1].append(g)
            else:
                out.append([(p, rgb), [g]])
        res = []
        for (p, rgb), gs in out:
            # closing pass: overlapping glyph contours leave hairline holes inside Fraunces / Outfit letters
            u = unary_union(gs).buffer(0.05, join_style="mitre").buffer(-0.05, join_style="mitre")
            for g in unnest(u):
                res.append((g, rgb))
        return res


def unnest(g):
    """fixkit_post paints holes with 0: split by nesting depth so islands inside holes survive."""
    ps = G.polys(g)
    if len(ps) < 2:
        return [g]
    shells = [Polygon(q.exterior) for q in ps]
    depth = []
    for i, q in enumerate(ps):
        pt = q.representative_point()
        depth.append(sum(1 for j, sh in enumerate(shells) if j != i and sh.area > q.area and sh.contains(pt)))
    return [unary_union([q for q, d in zip(ps, depth) if d == k]) for k in sorted(set(depth))]


def stroke(pts, w, smooth=False):
    if smooth:
        pts = HM.open_spline(pts, 8)
    return LineString(pts).buffer(w / 2, cap_style="round", join_style="round", quad_segs=6)


def P(*pts):
    return Polygon(pts)


def wrap(name, font, cap, max_w):
    lines = []
    for wd in name.split():
        if lines and txt_width(lines[-1] + " " + wd, font, cap) <= max_w:
            lines[-1] += " " + wd
        else:
            lines.append(wd)
    return lines


def name_block(name, cx, cy, max_w, max_lines=3, cap0=4.6, capmin=3.0, font=F_SANS, lead=1.45, align="center"):
    """Multi-line text block, vertically centred on cy; cx is the anchor for `align`.
    Returns (geometry, fit = cap / cap0)."""
    cap = cap0
    while True:
        lines = wrap(name, font, cap, max_w)
        if (len(lines) <= max_lines and all(txt_width(ln, font, cap) <= max_w for ln in lines)) or cap <= capmin:
            break
        cap -= 0.1
    n = len(lines)
    top = cy + ((n - 1) * cap * lead + cap) / 2
    gs = [txt(ln, font, cap, cx, top - cap - i * cap * lead, align, 0.0, max_w) for i, ln in enumerate(lines)]
    return unary_union(gs), cap / cap0


def display_name(family):
    """FAMILY is given in caps (NGUYENS); the hero serif reads warmer in title case (Nguyens)."""
    return " ".join(w[:1].upper() + w[1:].lower() for w in family.split())


# ------------------------------------------------------------------ partial-coverage UV print
def paint_rgba(outline, layers, px_mm, path, mask_path=None):
    """Production print with no flood: RGBA PNG, alpha 0 = no ink (bare birch). Optional L mask (255 = ink)
    for the render, which shows wood grain wherever the mask is 0."""
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = outline.bounds
    W, H = max(2, int(round((x1 - x0) * px_mm))), max(2, int(round((y1 - y0) * px_mm)))
    im = Image.new("RGBA", (W, H), (*BIRCH_BG, 0))
    ink = Image.new("L", (W, H), 0)

    def xy(c):
        return [((x - x0) * px_mm, (y1 - y) * px_mm) for x, y in c]

    for g, rgb in layers:
        if g is None or g.is_empty:
            continue
        mk = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mk)
        for p in G.polys(g):
            md.polygon(xy(p.exterior.coords), fill=255)
            for r in p.interiors:
                md.polygon(xy(r.coords), fill=0)
        im.paste(Image.new("RGBA", (W, H), (*[int(v) for v in rgb], 255)), (0, 0), mk)
        ink.paste(255, (0, 0), mk)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, dpi=(px_mm * 25.4, px_mm * 25.4))
    if mask_path:
        ink.save(mask_path)


def uv_print_partial(part_name, outline, layers, tex_px_mm):
    """fixkit_post.uv_print (opaque texture with a birch-tone ground, for the GLB) + an RGBA 600 dpi production
    PNG over the opaque one + a render-only ink mask `<part>_ink.png` next to the texture."""
    fixkit_post.uv_print(SLUG, part_name, outline, layers, bg=BIRCH_BG, tex_px_mm=tex_px_mm)
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    prod = os.path.join(root, "06_Production_Files", SLUG, "uv_print", f"{part_name}_600dpi.png")
    paint_rgba(outline, layers, 600 / 25.4, prod)
    paint_rgba(outline, layers, tex_px_mm, os.path.join(root, "05_3D_Models", SLUG, "uv", f"_rgba_{part_name}.png"),
               mask_path=os.path.join(root, "05_3D_Models", SLUG, "uv", f"{part_name}_ink.png"))
    tmp = os.path.join(root, "05_3D_Models", SLUG, "uv", f"_rgba_{part_name}.png")
    if os.path.exists(tmp):
        os.remove(tmp)


# ------------------------------------------------------------------ icons (own geometry, unit size ~1)
def ic_photo():
    """MEMORIES: an instant photo (white frame, deeper chin) with a hill and a sun in the window, tilted."""
    frame = G.rrect(0.84, 0.98, 0.05, -0.42, -0.5)
    win = box(-0.33, -0.2, 0.33, 0.4)
    hill = Polygon(HM.open_spline([(-0.33, -0.2), (-0.33, 0.0), (-0.12, 0.13), (0.1, 0.02), (0.33, 0.12),
                                   (0.33, -0.2)], 6)).buffer(0).intersection(win)
    sun = G.circle(0.14, 0.25, 0.08, 24)
    return affinity.rotate(unary_union([frame.difference(win), hill, sun]), -8, origin=(0, 0))


def ic_house():
    body = box(-0.34, -0.46, 0.34, 0.04)
    roof = P((-0.52, 0.0), (0.52, 0.0), (0, 0.48))
    chim = box(0.18, 0.15, 0.3, 0.42)
    door = box(-0.09, -0.46, 0.09, -0.16)
    win = box(0.14, -0.22, 0.26, -0.1)
    return unary_union([body, roof, chim]).difference(unary_union([door, win]))


def ic_bowl():
    bowl = G.circle(0, -0.02, 0.5, 48).intersection(box(-1, -1, 1, -0.02))
    foot = box(-0.18, -0.6, 0.18, -0.46)
    rim = box(-0.56, -0.06, 0.56, 0.02)
    sticks = unary_union([stroke([(-0.05, 0.08), (0.5, 0.56)], 0.07), stroke([(0.08, 0.06), (0.6, 0.44)], 0.07)])
    steam = unary_union([stroke([(x - 0.04, 0.12), (x + 0.04, 0.24), (x - 0.04, 0.36), (x + 0.03, 0.48)], 0.065, True)
                         for x in (-0.36, -0.16)])
    return unary_union([bowl, foot, rim, sticks, steam])


def ic_bubble():
    b = G.ellipse(0, 0.06, 0.52, 0.38, 48)
    tail = P((-0.3, -0.18), (-0.1, -0.24), (-0.42, -0.5))
    dots = unary_union([G.circle(x, 0.06, 0.075, 16) for x in (-0.22, 0.0, 0.22)])
    return unary_union([b, tail]).difference(dots)


def ic_trophy():
    cup = unary_union([G.circle(0, 0.2, 0.34, 48).intersection(box(-1, -1, 1, 0.2)), box(-0.34, 0.2, 0.34, 0.44)])
    handles = unary_union([G.circle(sx * 0.36, 0.24, 0.16, 32).exterior.buffer(0.05) for sx in (-1, 1)])
    stem = box(-0.07, -0.3, 0.07, -0.1)
    base = G.rrect(0.5, 0.12, 0.03, -0.25, -0.44)
    plinth = box(-0.16, -0.32, 0.16, -0.26)
    return unary_union([cup, handles, stem, base, plinth])


ICONS = {"photo": ic_photo, "house": ic_house, "bowl": ic_bowl, "bubble": ic_bubble, "trophy": ic_trophy}


def icon(name, cx, cy, s, rot=0.0):
    g = affinity.translate(affinity.scale(ICONS[name](), s, s, origin=(0, 0)), cx, cy)
    return affinity.rotate(g, rot, origin=(cx, cy)) if rot else g


# ------------------------------------------------------------------ board: spiral track
def spiral_point(phi, r_off=0.0, cx=RB, cy=RB):
    r = R0 - PITCH * phi / (2 * math.pi) + r_off
    a = math.radians(TH0) - phi
    return cx + r * math.cos(a), cy + r * math.sin(a)


def track_spaces():
    """[(polygon, cx, cy, polar angle deg)] along the spiral from START, in board coordinates (0..2RB)."""
    end_r = MED_R + 3.5 + BAND / 2
    phi_end = (R0 - end_r) / PITCH * 2 * math.pi
    n = 4000
    phis = [phi_end * i / n for i in range(n + 1)]
    pts = [spiral_point(p) for p in phis]
    s = [0.0]
    for a, b in zip(pts, pts[1:]):
        s.append(s[-1] + math.dist(a, b))
    total = s[-1]
    k = max(8, round(total / SPACE_LEN))
    out = []
    j = 0
    for i in range(k):
        s0, s1 = total * i / k, total * (i + 1) / k
        seg = [p for p, sv in zip(phis, s) if s0 <= sv <= s1]
        outer = [spiral_point(p, BAND / 2) for p in seg]
        inner = [spiral_point(p, -BAND / 2) for p in reversed(seg)]
        poly = Polygon(outer + inner).buffer(-2.6).buffer(1.8)
        pm = seg[len(seg) // 2]
        cx, cy = spiral_point(pm)
        ang = math.degrees(math.radians(TH0) - pm)
        out.append((poly, cx, cy, ang))
        j += 1
    return out


def space_kinds(n):
    kinds, c = ["START"], 0
    for i in range(1, n):
        if i == n - 1 or i % 7 == 0:
            kinds.append("BONUS")
        else:
            kinds.append(CAT_ORDER[c % 5])
            c += 1
    return kinds


def arc_text(s, font, cap, r, centre_deg, top=True, cx=RB, cy=RB, tracking=0.6):
    """Text on a circle (r = mid-height of the caps). top: reads clockwise over the top, letters upright
    outward; bottom: reads left to right under the bottom, letters upright inward."""
    widths = []
    for ch in s:
        widths.append(txt_width(ch, font, cap) if ch != " " else cap * 0.32)
    gaps = [w + tracking for w in widths]
    total = sum(gaps) - tracking
    out, acc = [], 0.0
    for ch, w, gp in zip(s, widths, gaps):
        mid = acc + w / 2
        acc += gp
        if ch == " ":
            continue
        g = txt(ch, font, cap, 0, 0, "center")
        if top:
            a = math.radians(centre_deg) + (total / 2 - mid) / r
            g = affinity.translate(g, 0, r - cap / 2)
            g = affinity.rotate(g, math.degrees(a) - 90, origin=(0, 0))
        else:
            a = math.radians(centre_deg) - (total / 2 - mid) / r
            g = affinity.translate(g, 0, -r - cap / 2)
            g = affinity.rotate(g, math.degrees(a) - 270, origin=(0, 0))
        out.append(affinity.translate(g, cx, cy))
    return unary_union(out)


def keyline(poly, w=0.9):
    """A printed outline just inside a shape (cream / bare spaces need an edge on birch)."""
    return poly.difference(poly.buffer(-w))


def board_print(family=FAMILY):
    """Partial-coverage print: the field and the rim stay bare birch. Navy medallion = the one focal point."""
    ink = Ink()
    c = (RB, RB)
    # rim: two fine navy rules, the title printed navy on the bare wood between them
    ink.add(2, C["navy"], G.ring(G.circle(*c, RB - 3.2, 256), G.circle(*c, RB - 4.2, 256)))
    ink.add(2, C["navy"], G.ring(G.circle(*c, RIM_IN + 0.5, 256), G.circle(*c, RIM_IN - 0.5, 256)))
    r_t = (RB - 4.2 + RIM_IN + 0.5) / 2
    ink.add(7, C["navy"], arc_text(f"HOW WELL DO YOU KNOW THE {family}?", F_SANS, 5.0, r_t, 90, tracking=1.5))
    ink.add(7, C["terracotta"], arc_text("A GAME OF FAMILY TRIVIA", F_SANS, 3.8, r_t, 270, top=False, tracking=2.2))
    # track: rounded spaces sitting on bare birch (no dark path underlay)
    spaces = track_spaces()
    kinds = space_kinds(len(spaces))
    for (poly, x, y, ang), kd in zip(spaces, kinds):
        rot = ang + 90                 # each space reads upright for the player sitting nearest it
        if kd == "START":
            ink.add(5, C["navy"], poly)
            ink.add(6, C["cream"], affinity.rotate(txt("START", F_SANS, 3.9, x, y - 1.95, "center", 0.7),
                                                     rot, origin=(x, y)))
        elif kd == "BONUS":            # any category: bare birch, navy keyline and a serif question mark
            ink.add(5, C["navy"], keyline(poly))
            ink.add(6, C["navy"], affinity.rotate(txt("?", F_HERO, 10.0, x, y - 5.0, "center"), rot, origin=(x, y)))
        else:
            _, col, ic, fg = CATS[kd]
            ink.add(5, C[col], poly)
            if col == "cream":
                ink.add(6, C["navy"], keyline(poly))
            ink.add(6, C[fg], icon(ic, x, y, 10.5, rot))
    # centre medallion
    ink.add(5, C["navy"], G.circle(*c, MED_R, 160))
    ink.add(6, C["ochre"], G.ring(G.circle(*c, MED_R - 3.0, 160), G.circle(*c, MED_R - 3.8, 160)))
    ink.add(7, C["ochre"], txt("THE", F_SANS, 3.4, RB, RB + 13.0, "center", 1.6))
    name, fit = fit_txt(display_name(family), F_HERO, 12.5, RB, RB - 4.0, 2 * MED_R - 20, tracking=0.2)
    ink.add(7, C["cream"], name)
    ink.add(7, C["ochre"], G.rect(12, 0.8, RB - 6, RB - 12.4))
    ink.add(7, C["cream"], txt("FAMILY TRIVIA", F_SANS, 2.9, RB, RB - 20.0, "center", 1.4))
    return ink.layers(), spaces, fit


# ------------------------------------------------------------------ question tiles
def tile_items(cat, q, a):
    """Tile art in local 0..TW x 0..TH: list of (pass, rgb, geometry). Returns (items, text fit)."""
    label, col, ic, fg = CATS[cat]
    M = 3.6                                           # left margin: everything hangs off one edge
    band = G.rect(TW, 7.6, 0, TH - 7.6)
    it = [(1, C[col], band)]
    if col == "cream":
        it.append((2, C["navy"], G.rect(TW, 0.6, 0, TH - 7.6)))
    it.append((2, C[fg], icon(ic, M + 2.4, TH - 3.8, 5.0)))
    lab, _ = fit_txt(label, F_SANS, 2.3, 0, 0, TW - M - 11, tracking=0.55)
    lx0 = lab.bounds[0]
    it.append((2, C[fg], affinity.translate(lab, M + 6.6 - lx0, TH - 5.0)))
    qb, fit = name_block(q, M, 16.4, TW - 2 * M, max_lines=3, cap0=2.75, capmin=1.9, font=F_HERO_R, lead=1.5,
                         align="left")
    it.append((2, C["navy"], qb))
    it.append((2, C[col] if col != "cream" else C["navy"], G.rect(10.0, 0.5, M, 8.0)))
    ans = txt(f"ANSWER  {a}".upper(), F_SANS, 1.65, TW / 2, 3.6, "center", 0.35, TW - 2 * M)
    it.append((2, C["navy_soft"], affinity.rotate(ans, 180, origin=(TW / 2, 4.43))))
    return it, fit


def tile_sheet(questions):
    """Ganged sheet: outline, shared grid cut lines and print layers (tile i at column i % 4, row i // 4
    from the top)."""
    W, Hh = GCOLS * TW, GROWS * TH
    outline = G.rect(W, Hh)
    cuts = [LineString([(c * TW, 0), (c * TW, Hh)]) for c in range(1, GCOLS)]
    cuts += [LineString([(0, r * TH), (W, r * TH)]) for r in range(1, GROWS)]
    ink, fits = Ink(), []
    for i, (cat, q, a) in enumerate(questions):
        items, fit = tile_items(cat, q, a)
        fits.append(fit)
        dx, dy = (i % GCOLS) * TW, (GROWS - 1 - i // GCOLS) * TH
        ink.extend([(p, rgb, affinity.translate(g, dx, dy)) for p, rgb, g in items])
    return outline, cuts, ink.layers(), min(fits)


# ------------------------------------------------------------------ box
def box_parts(family):
    sc = t3 + model.SLOT_CLEARANCE
    base = G.rect(CL, CW)
    tabs = [G.rect(TAB_W, t3, x, -t3) for x in TABS] + [G.rect(TAB_W, t3, x, CW) for x in TABS]
    base = unary_union([base] + tabs)
    long_wall = G.rect(CL, BH).difference(unary_union(
        [G.rect(TAB_W + 0.2, sc, x - 0.1, t3) for x in TABS]))
    end_wall = G.rect(BW, BH).difference(G.rect(CW, SLOT_H, t3, C0))
    pull = G.rrect(PULL + 4.0, 18.0, 3.0, BL - 4.0, LID_W / 2 - 9.0)
    lid = unary_union([G.rect(BL, LID_W), pull]).buffer(0)
    return base, long_wall, end_wall, lid, lid_print(family, lid)


def lid_print(family, lid):
    """UV print, full navy (the box's one bold surface): a left-aligned lockup on the visible field
    x t3 .. BL - t3. Small tracked Outfit caps over a big Fraunces family name, then the 5 category colours."""
    ink = Ink()
    ink.add(0, C["navy"], lid)
    x = t3 + 6.0
    w = BL - 2 * t3 - 12.0
    ink.add(1, C["ochre"], txt("HOW WELL DO YOU KNOW", F_SANS, 2.9, x, LID_W - 8.4, "left", 1.05, w))
    nm, _ = fit_txt(f"The {display_name(family)}?", F_HERO, 10.0, 0, 0, w)
    ink.add(1, C["cream"], affinity.translate(nm, x - nm.bounds[0], 14.6))
    for k, key in enumerate(CAT_ORDER):
        col = CATS[key][1]
        sq = G.rect(3.0, 3.0, x + k * 4.6, 6.0)
        ink.add(1, C[col] if col != "navy" else C["cream"], sq if col != "navy" else keyline(sq, 0.6))
    ink.add(1, C["cream"], txt("FAMILY TRIVIA", F_SANS, 2.1, BL - t3 - 6.0, 6.45, "right", 0.9))
    return ink.layers()


def gpose(loc, rot, phi, org):
    """Pose in the box frame -> world: turn phi deg about Z, then move to org."""
    a = math.radians(phi)
    x, y, z = loc
    return Pose((org[0] + x * math.cos(a) - y * math.sin(a), org[1] + x * math.sin(a) + y * math.cos(a),
                 org[2] + z), (rot[0], rot[1], rot[2] + phi))


# ------------------------------------------------------------------ pawns
def pawn_profile():
    base = G.rrect(17.0, 3.0, 1.2, -8.5, 0.0)
    flare = Polygon(HM.open_spline([(-7.6, 2.0), (-5.6, 4.6), (-4.4, 8.0), (-4.0, 10.6)], 6) +
                    HM.open_spline([(4.0, 10.6), (4.4, 8.0), (5.6, 4.6), (7.6, 2.0)], 6))
    collar = G.rrect(12.0, 2.4, 1.0, -6.0, 10.4)
    neck = box(-3.9, 12.0, 3.9, 16.0)
    head = G.circle(0, 20.2, 5.6, 64)
    return unary_union([base, flare.buffer(0), collar, neck, head]).buffer(0.4).buffer(-0.4)


def pawn_halves():
    p = pawn_profile()
    sw = t3 + model.SLOT_CLEARANCE
    mid = 12.6
    a = p.difference(box(-sw / 2, -1, sw / 2, mid))          # slot up from the foot
    b = p.difference(box(-sw / 2, mid, sw / 2, 40))          # slot down from the head
    return a, b


def upright_rz(cx, cy, z, rz, t):
    a = math.radians(rz)
    return Pose((cx - t / 2 * math.sin(a), cy + t / 2 * math.cos(a), z), (90, 0, rz))


def die_face(n, s=16.0):
    pts = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)],
           4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)],
           6: [(-1, -1), (1, 1), (-1, 1), (1, -1), (-1, 0), (1, 0)]}[n]
    pips = unary_union([G.circle(s / 2 + a * s * 0.27, s / 2 + b * s * 0.27, s * 0.09, 20) for a, b in pts])
    return [(G.rect(s, s), (250, 248, 242)), (pips, C["navy"])]


# ------------------------------------------------------------------ build
PAWNS = (("black", BLACK), ("gold", GOLD), ("white", WHITE), ("birch", BIRCH))
BOX_ORG, BOX_PHI = (152.0, 46.0, 0.0), -14.0


def build(family=FAMILY, questions=QUESTIONS, render=True):
    assert len(questions) == N_TILES, f"{N_TILES} questions needed"
    for cat, *_ in questions:
        assert cat in CATS, f"unknown category {cat}"
    layers, spaces, fit_b = board_print(family)
    disc = G.circle(RB, RB, RB, 256)
    parts = []
    if render:
        uv_print_partial("board", disc, layers, tex_px_mm=5.0)
    parts.append(Part("board", BOARD_MAT, disc, photo=disc.buffer(-0.01), poses=[Pose((-RB, -RB, 0.0))],
                      note="Game board, 280 mm round, birch 3 mm, UV colour printed on the top face, PARTIAL "
                           "coverage (uv_print/board_600dpi.png is RGBA: transparent = no ink, the birch shows; white "
                           "underbase under the cream areas only). Pololu prints first, then cuts the circle on the "
                           "same registration."))
    # ganged tile sheet: production part only (the 3D tiles are the components below)
    outline, cuts, tlayers, fit_t = tile_sheet(questions)
    if render:
        uv_print_partial("question_tile_sheet", outline, tlayers, tex_px_mm=4.0)
    parts.append(Part("question_tile_sheet", BOARD_MAT, outline, photo=outline.buffer(-0.01), open_cuts=cuts,
                      poses=[], count=1,
                      note=f"24 question tiles {TW:.0f} x {TH:.0f} mm on ONE printed sheet "
                           f"{GCOLS * TW:.0f} x {GROWS * TH:.0f} mm: UV print first "
                           "(uv_print/question_tile_sheet_600dpi.png), then cut the outline and the blue grid "
                           "lines (each shared edge is cut once). Tiles drop out loose; no tabs."))
    # box
    base, lwall, ewall, lid, lid_layers = box_parts(family)
    if render:
        fixkit_post.uv_print(SLUG, "box_lid", lid, lid_layers, bg=C["navy"], tex_px_mm=12.0)
    org, phi = BOX_ORG, BOX_PHI
    parts.append(Part("box_base", "birch_3", base, poses=[gpose((t3, t3, t3), (0, 0, 0), phi, org)],
                      note="Card box floor; its 4 tabs push into the long walls' slots (3 mm above the table)."))
    parts.append(Part("box_long_wall", "birch_3", lwall,
                      poses=[gpose((t3, t3, 0.0), (90, 0, 0), phi, org), gpose((t3, BW, 0.0), (90, 0, 0), phi, org)],
                      note="Card box long wall (2), plain; 2 slots take the floor tabs."))
    parts.append(Part("box_end_wall", "birch_3", ewall,
                      poses=[gpose((0.0, 0.0, 0.0), (90, 0, 90), phi, org), gpose((BL - t3, 0.0, 0.0), (90, 0, 90), phi, org)],
                      note=f"Card box end wall (2) with the {CW:.0f} x {SLOT_H} mm lid slot near the top; the lid slides "
                           "through the front one and stops in the back one."))
    parts.append(Part("box_lid", BOARD_MAT, lid, photo=lid.buffer(-0.01),
                      poses=[gpose((0.0, t3 + 0.2, C0 + 0.2), (0, 0, 0), phi, org)],
                      note=f"Sliding lid, UV printed full navy with \"HOW WELL DO YOU KNOW / The "
                           f"{display_name(family)}?\" (uv_print/box_lid_600dpi.png; rides on the board's UV layout, "
                           "no extra setup); the pull tab sticks out of the front end."))
    # pawns on the track
    a_sh, b_sh = pawn_halves()
    spots = [spaces[k] for k in (3, 9, 16, 23)]
    for (nm, mat), (_, x, y, ang) in zip(PAWNS, spots):
        wx, wy = x - RB, y - RB
        rz = ang + 15
        parts.append(Part(f"pawn_{nm}_a", mat, a_sh, poses=[upright_rz(wx, wy, t3, rz, t3)],
                          note=f"Pawn ({nm}) half A, slot up from the foot. {model.MATERIALS[mat]['label']}."))
        parts.append(Part(f"pawn_{nm}_b", mat, b_sh, poses=[upright_rz(wx, wy, t3, rz + 90, t3)],
                          note=f"Pawn ({nm}) half B, slot down from the head; slides down over half A."))
    comps = scene_components(family, questions, render)
    return parts, comps, min(fit_b, fit_t), fit_t


SHOW = [0, 1, 2, 3, 4, 5]            # sample tiles face up in the render


def scene_components(family, questions, render=True):
    comps = []
    lay = [(-96.0, -192.0, 7), (-41.0, -198.0, -4), (13.0, -190.0, 3), (68.0, -196.0, -6),
           (124.0, -176.0, 6), (172.0, -134.0, -12)]
    for k, (x, y, rz) in zip(SHOW, lay):
        nm = f"tile_q{k + 1}"
        if render:
            cat, q, a = questions[k]
            items, _ = tile_items(cat, q, a)
            ink = Ink()
            ink.extend(items)
            uv_print_partial(nm, G.rect(TW, TH), ink.layers(), tex_px_mm=14.0)
        comps.append(Component(nm, "box", (TW, TH, t3), "paper", [Pose((x, y, 0.0), (0, 0, rz))]))
    # draw pile (face down: plain birch backs)
    pile = []
    for i in range(10):
        pile.append(Pose((176.0 + 0.4 * (i % 3), -46.0 + 0.3 * ((i * 7) % 4), i * (t3 + 0.03)), (0, 0, 6 + (i % 4) * 0.8)))
    comps.append(Component("tile_pile", "box", (TW, TH, t3), "birch", pile))
    if render:
        fixkit_post.uv_print(SLUG, "die", G.rect(16, 16), die_face(5), bg=(250, 248, 242), tex_px_mm=16.0)
    comps.append(Component("die", "box", (16.0, 16.0, 16.0), "paper", [Pose((150.0, -96.0, 0.0), (0, 0, 22))]))
    return comps


# ------------------------------------------------------------------ product
PRICE = 129
BOX = 4.5                        # kit mailer box ~12 x 12 x 2.5 in + printed card
ORDERS_PER_LAYOUT = 4            # Pololu UV bed 24 x 48 in: 4 x (board 280 + tile sheet 192 x 204)
HW_COST_BASE = dict(die=0.4, rules_card=0.4, bag=0.2, glue=0.3)   # ESTIMATES


@product
def family_trivia_game(family=FAMILY, questions=QUESTIONS):
    fixkit_post.reset(SLUG)
    fixkit_post.tints(SLUG, TINTS)
    parts, comps, fit, fit_t = build(family, questions)
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        a, b = sorted((x1 - x0, y1 - y0))
        if a > 305.0 or b > 508.0:
            raise ValueError(f"{p.name} exceeds the 12 x 20 in sheet")
    import costing
    board_sqft = math.pi * RB ** 2 / 92903.04
    tiles_sqft = GCOLS * TW * GROWS * TH / 92903.04
    lid_sqft = BL * LID_W / 92903.04
    uv = (board_sqft + tiles_sqft + lid_sqft) * costing.UV_SQFT
    setup = costing.UV_SETUP * math.ceil(10 / ORDERS_PER_LAYOUT) / 10
    hw = sum(HW_COST_BASE.values()) + uv + setup
    cut_mm = sum(p.qty * (p.shape.boundary.length + sum(l.length for l in p.open_cuts)) for p in parts)
    loose_mm = N_TILES * 2 * (TW + TH)
    grid_mm = parts[1].shape.boundary.length + sum(l.length for l in parts[1].open_cuts)
    n_pieces = sum(p.qty for p in parts) + N_TILES - 1
    summary = (f"Custom family trivia game: a 280 mm (11 in) round birch board, UV printed in ink navy, terracotta, "
               f"sage and ochre with the bare wood showing, a 32-space spiral track and \"HOW WELL DO YOU KNOW THE "
               f"{family}?\" round the rim; 24 UV-printed birch question tiles {TW:.0f} x {TH:.0f} mm with the "
               f"family's own questions; a {BL:.0f} x {BW:.0f} x {BH:.0f} mm sliding-lid birch card box with a navy "
               f"printed lid \"The {display_name(family)}?\"; 4 cross-lap pawns (black, gold mirror, white, birch) "
               "and a die.")
    prod = Product(
        SLUG, f"Custom Family Trivia Game ({family.title()} edition)", PRICE, "game", summary, parts, components=comps,
        camera="top_3q", priority=1,
        hardware=[
            "1 x 16 mm white die (stock)",
            "Rules card, 4 x 6 in, printed (fixed text: roll, move, answer a tile of the space's colour, keep it "
            "if right; ? space = any category; first to the centre with one tile of each colour wins)",
            "1 small zip bag (pawn halves, die)",
            "Wood glue (Titebond II), about 3 ml, for the card box",
            "Kit mailer box ~12 x 12 x 2.5 in (board, tile sheet, box parts lie flat)",
        ],
        assembly=[
            "Peel the masking off the board, the tiles and the box parts (and the backing film off the 8 pawn halves).",
            "Pawns: hold half A (slot at the foot) above half B (slot at the head) at right angles and slide A down "
            "until the feet line up. Push fit, no glue.",
            "Card box: push the floor's 4 tabs into the slots of the two long walls ("
            "slots at the bottom). Run a thin bead of glue along both ends of the floor and walls and press the two "
            "end walls on, lid slots at the top. Slide the lid in through one end slot to square the box while the "
            "glue sets (30 minutes), then slide it out and wipe any squeeze-out.",
            "Stack the 24 question tiles in the box in two piles and slide the lid shut, pull tab out.",
            "To play: each player puts a pawn on START. Roll the die, move along the spiral and draw a tile of the "
            "space's colour; answer right and keep it. \"?\" spaces: any colour. First to reach the centre holding "
            "one tile of every colour wins.",
        ],
        sample_text=f"HOW WELL DO YOU KNOW THE {family}?",
        personalization="FAMILY (plural surname as said in the title, e.g. NGUYENS; ~10 letters at full size in the "
                        "centre, longer names shrink), QUESTIONS (24 x category + question + answer; question up to "
                        "~70 characters, answer up to ~32). Categories: " +
                        ", ".join(f"{k} = {v[0]}" for k, v in CATS.items()) +
                        ". CSV batch: `python kit_family_trivia_game.py --csv orders.csv`.",
    )
    prod._hw_cost = hw
    prod._max_mm = 2 * RB
    prod._text_fit = fit
    head = HEAD.format(board_sqft=board_sqft, tiles_sqft=tiles_sqft, lid_sqft=lid_sqft, uv=uv, setup=setup, hw=hw, n=n_pieces,
                       fit=fit_t, cut_m=cut_mm / 1000, loose_m=loose_mm / 1000,
                       grid_m=grid_mm / 1000, saved=(loose_mm - grid_mm) / 25.4 * 0.15)
    H.finish(prod, PRICE, head, TOUCH, box=BOX,
             market="personalised family trivia / game-night sets on Etsy run about $45-90 as card decks and "
                    "$90-150 with a wooden board and box",
             hw_note="(board + tile + lid UV print, the $50 setup shared by 4 orders per bed, die, rules card, bag, glue) ")
    return prod


HEAD = """Round 15 kit, built from the written concept (no concept picture). The price is my guess.

**Cut length (the lesson from the other round 15 games).** Every laser part is a plain shape: the board is one
circle, the box is 6 rectangles (no finger joints; 4 floor tabs for alignment, glued corners), and the 24 tiles
are ONE printed sheet cut on a shared grid, so each tile edge is cut once ({loose_m:.2f} m of cut as loose tiles
vs. {grid_m:.2f} m on the shared grid: saves about ${saved:.2f} a kit). Total cut length {cut_m:.2f} m a kit. Pawns are 2 slotted
halves (the only small parts). 3 mm birch everywhere (6 mm would cost $0.25/in instead of $0.15).

**Print cost.** Board {board_sqft:.2f} sq ft + tile sheet {tiles_sqft:.2f} sq ft + lid {lid_sqft:.2f} sq ft at $15
= ${uv:.2f}; one order's board, tile sheet and lid take a quarter of Pololu's 24 x 48 in UV bed, so a batch of 10 orders is 3 layouts =
${setup:.2f} setup per kit (a lone rush order carries the full $50). Hardware/print line: ${hw:.2f}.

**Vendor split.** Pololu: the printed board, tile sheet and box lid, the 5 plain birch box parts, the white
acrylic pawn and the plain birch pawn. Ponoko: the black and gold-mirror pawns in 3 mm stock acrylic (2 Ponoko
colours). The 4 Ponoko pawn halves are tiny: batch 10-20 kits per Ponoko sheet. Costed at the Pololu 3 mm acrylic
and mirror-acrylic rates (no Ponoko rate table yet). Every icon is my own drawn geometry (no Codex, no font symbols).

**Polish pass (2026-10-31, Andrew: "looks AI").** Removed the rainbow track, confetti, stars, heart, gold rim and
Arial/Georgia. Now: a 4-colour house palette (ink navy, terracotta, sage, ochre, with cream), Fraunces + Outfit
only, a bare-birch field (partial-coverage print: the 600 dpi PNGs are RGBA, transparent = no ink, white underbase
only under cream), one focal point (the navy medallion), left-aligned tile typography, and a bold navy printed lid
instead of the engraved one (the engraving was ~4 sq in at $1/sq in; the lid print is ~$0.75 on the same layout).
Muted pawns: black, gold mirror, white, birch (the saturated red/blue/yellow fought the palette).

**Glow / finish honesty.** No lights. The board and tiles are matte UV print straight onto birch, so the grain
shows in every unprinted area; the box is plain birch with a printed navy lid.

**Trade dress.** No real trivia game's name, wedge pieces, pie tokens or wheel board: a spiral race track to a
centre medallion, 5 own categories (MEMORIES, FOOD & HOLIDAYS, PLACES, WHO SAID IT?, FAMILY FIRSTS) + "?" any-category spaces.

**Test cut:** pawn halves (3.15 mm slot in 3 mm acrylic: should press together and hold); floor tabs in the wall
slots; the lid in the 3.4 mm end-wall slots (slides, does not rattle); tile grid registration (print vs. cut, a
0.1 mm kerf off each tile edge). Smallest question text scale: {fit:.2f} (1.00 = 2.75 mm caps, Fraunces). {n} laser pieces
(24 tiles counted loose).
"""

TOUCH = [
    ("Collect the family name and 24 questions/answers/categories (order form) into the CSV", "Andrew",
     "`python kit_family_trivia_game.py --csv orders.csv` writes the board print, the tile sheet print + cut and the "
     "printed lid per order; an order form that writes the CSV removes this step"),
    ("UV print + cut board, tile sheet and lid; cut box parts; cut the white and birch pawns", "Pololu",
     "4 orders per UV layout"),
    ("Cut the black and gold-mirror pawns", "Ponoko", "Batch 10-20 kits per sheet"),
    ("Pack board, tiles, box parts, pawns, die, rules card; ship", "Pololu (or a packer)",
     "Ponoko pawns + dice meet the Pololu parts: still a packer step. Idea: Ponoko ships pawns to Pololu in bulk"),
    ("Assemble pawns, glue the card box", "Customer", "About 10 minutes + 30 min glue"),
]


# ------------------------------------------------------------------ CSV batch
def _batch(csv_path, name=None):
    name = name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out_root = os.path.join(R.PROD_DIR, SLUG, "batch", name)
    os.makedirs(out_root, exist_ok=True)
    man = []
    for i, r in enumerate(R.read_csv(csv_path), 1):
        fam = (r.get("family") or "").strip().upper()
        rec = {"row": i, "order": "", "family": fam, "text_scale": "", "status": ""}
        if not fam:
            rec["status"] = "SKIPPED: family required"
            man.append(rec)
            continue
        try:
            qs = []
            for k in range(N_TILES):
                q = (r.get(f"q{k + 1}") or "").strip()
                a = (r.get(f"a{k + 1}") or "").strip()
                c = (r.get(f"c{k + 1}") or "").strip().lower() or QUESTIONS[k][0]
                if c not in CATS:
                    raise ValueError(f"c{k + 1}: category must be one of {', '.join(CATS)}")
                if not q:
                    raise ValueError(f"q{k + 1} is empty")
                qs.append((c, q, a))
            parts, _, fit, fit_t = build(fam, qs, render=False)
            layers, _, _ = board_print(fam)
            outline, cuts, tlayers, _ = tile_sheet(qs)
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
            man.append(rec)
            continue
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        od = os.path.join(out_root, f"{oid}_{R.tag(fam)}")
        os.makedirs(od, exist_ok=True)
        for p in parts:
            if p.name in ("board", "question_tile_sheet", "box_lid"):
                R.write_part_files(p, od, f"{SLUG}__{p.name}",
                                   f"{SLUG} - {p.name} - {fam} - {model.MATERIALS[p.material]['label']} - qty {p.qty}")
        disc = G.circle(RB, RB, RB, 256)
        paint_rgba(disc, layers, 600 / 25.4, os.path.join(od, "board_UVPRINT_600dpi.png"))
        paint_rgba(outline, tlayers, 600 / 25.4, os.path.join(od, "question_tile_sheet_UVPRINT_600dpi.png"))
        lid = next(p for p in parts if p.name == "box_lid")
        fixkit_post._paint(lid.shape, lid_print(fam, lid.shape), C["navy"], 600 / 25.4,
                           os.path.join(od, "box_lid_UVPRINT_600dpi.png"))
        rec.update(order=os.path.basename(od), text_scale=f"{fit:.2f}",
                   status="OK" if fit_t >= 0.69 else "CHECK: long question shrunk, review the tile print PNG")
        man.append(rec)
    import csv
    with open(os.path.join(out_root, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["row", "order", "family", "text_scale", "status"])
        w.writeheader()
        w.writerows(man)
        f.write("\n# Each order folder: board (cut + 600 dpi UV PNG), question tile sheet (cut grid + 600 dpi UV "
                "PNG, RGBA: transparent = no ink), printed box lid (cut + 600 dpi UV PNG). Shared every kit: box base/walls, pawn halves (main production folder).\n")
    for m in man:
        print(f"{m['status'][:5]:6} {m['order'] or '-':40} {m['family']}")
    print("->", out_root)
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Family trivia game: per-order print + cut files")
    ap.add_argument("--csv", required=True, help="columns family, q1..q24, a1..a24, c1..c24 [, order_id]")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    m = _batch(a.csv, a.name)
    sys.exit(0 if all(x["order"] for x in m) else 1)
