"""Niche-list kit (2026-12): first-home house ornament, "The Carters" / "Est. 2026" / "14 Maple Lane".

Concept: 09_Ideabook/image_queue/out/concept/first-home-house-ornament/main.png - a house-shaped Christmas
ornament: birch facade with four-pane windows cut through and an arched door with a knob hole, a walnut roof
overlay with a chimney and a hanging tab, engraved family name / "Est. 2026" / street address, on a jute loop.
Niche: first-home / new-homeowner and realtor closing ornaments, typically US$15-30 (realtors buy in bulk).

TWO laser parts (2 layers), glued by the customer:
  facade  Baltic birch 3 mm (Ponoko), 76 x 89.5 mm: walls + gable; its gable edges hide under the walnut roof.
          Two 2 x 2-pane windows CUT through; the arched door is an OPEN cut with two 2.5 mm hinge tabs on its
          left edge, so it stays in place and reads as a separate panel; 3 mm knob hole cut through.
          Engraved (top face): "The Carters" / "Est. 2026" / "14 Maple Lane", bold geometric sans,
          strokes >= 2 mm, each line its own billed engraving box.
  roof    Walnut 3.2 mm (Ponoko), 90 x 95 mm: 11.5 mm roof band with 7 mm eaves, chimney, round hanging tab at
          the apex with a 4.5 mm cord hole. Cut only (walnut is the colour; nothing to engrave).
  cord    bought jute twine, 30 cm, pre-cut.

Vendor: Ponoko only (2026-12-15, recost_47 (b)): both parts on ONE Ponoko order, so the $50 order floor is spread
over the whole kit (Pololu is closed to new laser projects through the end of 2026).

Overall 90 x 95 x 6.2 mm. World: the ornament standing on a table, front toward -Y, mm (the concept's pose).
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import geom as G
import r13_xmas_a as XA
import r14_xmas as X
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "first-home-house-ornament"
FAMILY, YEAR, ADDRESS = "The Carters", "Est. 2026", "14 Maple Lane"
PRICE = 26.0
FONT = "clean_bold"          # Outfit SemiBold: rounded geometric sans like the concept
FACADE, ROOF = "birch_3", "walnut_3"
tf, tr = T(FACADE), T(ROOF)

# house geometry (mm), x centred, y = 0 at the bottom of the walls
WALL_HW, WALL_H = 38.0, 50.0           # walls 76 wide
K = (80.0 - WALL_H) / WALL_HW          # roof slope (rise per mm), inner apex at y = 80
APEX_IN, BAND = 80.0, 11.5             # roof band: vertical thickness 11.5 (9 mm square to the slope)
EAVE_HW = 45.0                         # eaves 7 mm past the walls -> 90 wide
CHIM = (11.0, 26.0, 90.0)              # chimney x0, x1, top
TAB_R, TAB_Y, HOLE_R = 6.0, 89.0, 2.25
WIN = dict(cx=23.5, cy=26.0, s=17.0, mull=2.4)
DOOR = dict(w=15.0, y0=12.0, y1=36.0, tab=2.5, knob=(3.6, 22.5, 1.5))
CORD_COST = 0.04                       # ESTIMATE: 30 cm jute twine from a 1 lb spool
GLUE_COST = 0.15                       # ESTIMATE: wood-glue sachet (2 ml)
PACK = 0.95                            # ESTIMATE: kraft ornament box 4 x 4 x 1.5 in + printed card
EXTRAS = (round(CORD_COST + GLUE_COST + PACK, 2), "jute cord 30 cm, wood-glue sachet, kraft ornament box + card")


def roof_y(x, off=0.0):
    """Inner roof edge (+off) at x."""
    return APEX_IN + off - abs(x) * K


def facade_shape():
    top_off = BAND - 2.0                       # facade gable 2 mm inside the walnut's outer edge (hidden)
    yc = roof_y(WALL_HW, top_off)
    g = Polygon([(-WALL_HW, 0), (WALL_HW, 0), (WALL_HW, yc), (0, APEX_IN + top_off), (-WALL_HW, yc)])
    g = g.buffer(0.8, join_style="round").buffer(-0.8, join_style="round")
    s, m = WIN["s"], WIN["mull"]
    p = (s - m) / 2
    panes = []
    for sx in (-1, 1):
        x0, y0 = sx * WIN["cx"] - s / 2, WIN["cy"] - s / 2
        for i in range(2):
            for j in range(2):
                panes.append(G.rrect(p, p, 0.6, x0 + i * (p + m), y0 + j * (p + m)))
    kx, ky, kr = DOOR["knob"]
    return g.difference(unary_union(panes + [G.circle(kx, ky, kr, 32)]))


def door_cuts():
    """Arched door outline as open cut lines: everything but two 2.5 mm hinge tabs on the left edge."""
    w, y0, y1, tab = DOOR["w"], DOOR["y0"], DOOR["y1"], DOOR["tab"]
    r = w / 2
    ys = y1 - r
    ytab = ys - 3.0                                     # upper tab spans ytab - tab .. ytab
    arch = [(r * math.cos(math.radians(a)), ys + r * math.sin(math.radians(a))) for a in range(180, -1, -6)]
    a = LineString([(-r, ytab)] + arch + [(r, y0), (-r, y0), (-r, y0 + 3.0)])
    b = LineString([(-r, y0 + 3.0 + tab), (-r, ytab - tab)])
    return [a, b]


def roof_shape():
    o = roof_y(EAVE_HW, BAND)
    i = roof_y(EAVE_HW)
    band = Polygon([(-EAVE_HW, i), (-EAVE_HW, o), (0, APEX_IN + BAND), (EAVE_HW, o), (EAVE_HW, i), (0, APEX_IN)])
    x0, x1, top = CHIM
    chim = Polygon([(x0, roof_y(x0, 2.0)), (x1, roof_y(x1, 2.0)), (x1, top), (x0, top)])
    tab = G.circle(0, TAB_Y, TAB_R, 64)
    g = unary_union([band, chim, tab])
    g = g.buffer(1.0, join_style="round").buffer(-2.0, join_style="round").buffer(1.0, join_style="round")
    return g.difference(G.circle(0, TAB_Y, HOLE_R, 40))


def engraving(family=FAMILY, year=YEAR, address=ADDRESS):
    def line(s, cap, base, max_w):
        g = XA.bold_text(s, FONT, cap, 0.0, base, "center", 0.0, max_w=max_w)
        w = G.text_width(s, FONT, cap) + 0.6 * max(len(s) - 1, 0)
        return g, min(1.0, max_w / w) if w else 1.0
    a, fa = line(family, 7.5, 50.0, 56.0)
    b, fb = line(year, 6.0, 38.4, 46.0)
    c, fc = line(address, 6.5, 4.6, 66.0)
    return unary_union([a, b, c]), min(fa, fb, fc)


def parts(family=FAMILY, year=YEAR, address=ADDRESS):
    eng, fit = engraving(family, year, address)
    up = (90, 0, 0)
    facade = Part("facade", FACADE, facade_shape(), engrave=eng, open_cuts=door_cuts(),
                  poses=[Pose((0.0, tf, 0.0), up)],
                  note="Birch 3 mm house facade: cut outline, 8 window panes and the knob hole; the arched door is an "
                       "open cut with two 2.5 mm hinge tabs (it stays in place); family / year / address engraved.")
    roof = Part("roof", ROOF, roof_shape(), poses=[Pose((0.0, 0.0, 0.0), up)],
                note="Walnut 3.2 mm roof overlay with chimney and hanging tab (4.5 mm cord hole). Cut only.")
    return [facade, roof], fit


def _cyl(name, p0, p1, r, mat):
    dx, dy, dz = (p1[i] - p0[i] for i in range(3))
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    return Component(name, "cyl", (r, L + 0.3), mat, [Pose(tuple(p0), X._dir_rot(dx, dy, dz))])


def _smooth(pts, n):
    """Catmull-Rom through pts, n samples per span."""
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t
                                    + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in range(2)))
    out.append(pts[-1])
    return out


def jute_loop():
    """Jute loop as in the concept: both legs rise from the hole, arc over to the right and hang down, ending
    in an overhand knot. World coordinates (front = -Y)."""
    hz = TAB_Y
    ctrl = [(0.0, hz + HOLE_R - 1.0), (1.0, hz + 10), (4, hz + 20), (10, hz + 27), (18, hz + 29), (26, hz + 25),
            (32, hz + 16), (36, hz + 4), (39, hz - 8), (41, hz - 20), (42, hz - 24)]
    path = _smooth(ctrl, 6)
    comps = []
    for leg, (yoff, dx) in enumerate(((-tr - 1.0, 0.0), (tf + 1.0, 1.8))):
        pts = []
        n = len(path)
        for k, (x, z) in enumerate(path):
            f = min(1.0, k / (n * 0.25))
            y = yoff * (1 - f) + (-0.6 if leg == 0 else 0.9) * f      # legs come together above the tab
            pts.append((x + dx * f, y, z))
        for k in range(len(pts) - 1):
            comps.append(_cyl(f"jute_{leg}_{k}", pts[k], pts[k + 1], 1.1, "pale_photo"))
    # the piece through the hole and the knot at the end
    comps.append(Component("jute_thru", "cyl", (1.1, tf + tr + 2.2), "pale_photo",
                           [Pose((0.0, -tr - 1.1, hz + HOLE_R - 1.1), (-90, 0, 0))]))
    comps.append(Component("jute_knot", "cyl", (2.3, 5.0), "pale_photo", [Pose((42.9, 0.2, hz - 28.0))]))
    comps.append(_cyl("jute_tail_a", (42.6, -0.4, hz - 27), (41.2, -0.8, hz - 37), 1.0, "pale_photo"))
    comps.append(_cyl("jute_tail_b", (43.4, 1.0, hz - 27), (45.6, 1.2, hz - 36), 1.0, "pale_photo"))
    return comps


HEAD = """Niche-list kit (2026-12): first-home / new-homeowner ornament, also sold to realtors as a closing or Christmas client gift. Concept: `09_Ideabook/image_queue/out/concept/first-home-house-ornament/main.png`.

Design: two layers only. The birch facade carries everything that costs (window panes, door, engraving); the walnut roof is a plain cut outline (band + chimney + hanging tab), so the dark wood is the roof colour with no engraving or stain. The facade's gable edges stop 2 mm inside the walnut's outer edge, so from the front only walnut shows above the eaves and the glue strip is ~7 mm wide. The cord hangs from the walnut tab (solid 3.2 mm walnut, 3.75 mm of wood round the hole).

The door: the concept shows a recessed door panel with a knob. A third layer would cost ~$2.50 more, so the door is an open cut round the arch, right edge and sill with two 2.5 mm hinge tabs left on its left edge: the panel stays flush in its opening, the kerf line draws it, and the 3 mm knob hole is cut through. The windows are cut through (2 x 2 panes, 2.4 mm mullions), so tree lights show through them.

House shape is geometric (straight walls, 37 deg roof, rectangular chimney) and is drawn as exact geometry, not traced art.

**Vendor split: Ponoko only, one order.** Both parts at **Ponoko** (Baltic birch 3 mm facade, cut + engrave; walnut 3.2 mm roof, cut only) on a single order, so there is one $50 order floor for the whole kit and no second vendor or cross-shipping. Pololu is closed to new laser projects through the end of 2026. `costing.py` has no Ponoko route, so its figures use the Pololu-route rates as the Ponoko proxy (walnut at the hardwood ESTIMATE rate); ESTIMATE until a real Ponoko quote. Laser cost is $9.26 a unit, so a batch of 10 is $92.60 and the floor does not bind (it binds below 6 units per order). At batch 10: unit cost $11.46, **55.9%** margin at $26 (recost_47 scenario (b)). The cost table below still applies costing.py's Pololu minimums ($25 + $15 per extra material) at batch 1; on the Ponoko route a qty-1 order pays the whole $50 floor instead. Jute cord and glue sachets drop-shipped to Ponoko or the packer.

Personalisation: FAMILY (line 1, up to ~12 characters at full size), YEAR line, ADDRESS (up to ~16 characters). Longer text shrinks to fit (min fit is checked).

Realtor bulk: sold as a 10-pack (see the margin notes). Engraving is per piece, so the unit cost hardly falls with quantity; the 10-pack saves on packaging (one carton, a kraft sleeve each) and card fees."""

TOUCH = [
    ("Cut + engrave the birch facades (nested sheet) and cut the walnut roofs", "Fabricator (Ponoko, one order)",
     "Both parts on one order (one $50 floor; batch 6+ kits per order); off the laser finished, no sanding or finish"),
    ("Pack: facade + roof + cord + glue sachet + card in a kraft box", "Ponoko (or a pack-out service)",
     "One kit per box; the 10-pack goes in one carton with kraft sleeves"),
    ("Jute cord (pre-cut 30 cm) and glue sachets", "Hardware supplier, drop-shipped to the packer", "Stock items"),
    ("Per-order names / address -> facade file", "Andrew", "Edit FAMILY/YEAR/ADDRESS and run `run_kits.py`; an order form that writes the text removes this"),
    ("Glue the roof on, tie the cord, hang", "Customer", "5 minutes + 30 minutes clamp/weight time"),
]


@product
def first_home_house_ornament():
    ps, fit = parts()
    prod = Product(
        SLUG, "First Home House Ornament", PRICE, "christmas",
        f"Ornament, 90 x 95 x {tf + tr:.1f} mm (3.5 x 3.7 in): a birch house facade with four-pane windows cut "
        f"through and an arched door, a walnut roof with chimney laid over it, engraved \"{FAMILY}\" / \"{YEAR}\" / "
        f"\"{ADDRESS}\", on a jute loop. 2 laser parts, glued by the customer.",
        ps, components=jute_loop(), camera="front_3q", stand="table", priority=1,
        hardware=["1 x 30 cm natural jute twine, 2-ply ~2 mm, pre-cut (bought by the spool), per ornament",
                  "1 x wood-glue sachet, ~2 ml (Titebond II or similar)"],
        assembly=[
            "Check the door: it is held by two small tabs on its left edge. Leave it in place (a dab of glue on the "
            "back of the tabs makes it permanent).",
            "Lay the birch facade face up. Spread a thin line of glue along the back of the walnut roof, just inside "
            "its lower (inner) edge and across the hanging tab's base, keeping glue 3 mm away from the cord hole.",
            "Place the roof on the facade so the roof's inner edge sits on the facade's gable and the eaves stick out "
            "evenly on both sides (the facade's top edges are hidden under the walnut). Press for a minute, wipe any "
            "squeeze-out with a damp cloth, and leave it flat under a book for 30 minutes.",
            "Fold the jute in half, push the fold through the hole in the walnut tab from the front, pass the ends "
            "through the fold and pull snug. Tie the ends together in an overhand knot about 8 cm up.",
            "Hang it on the tree, or tie it to a gift or a set of house keys.",
        ],
        sample_text=f"{FAMILY} / {YEAR} / {ADDRESS}",
        personalization="FAMILY name (line 1), YEAR line (Est. YYYY), ADDRESS (line 3). Realtor 10-packs can carry "
                        "a different family/address per piece (one facade file each, nested on one sheet).",
    )
    prod._hw_cost = CORD_COST + GLUE_COST
    prod._text_fit = fit
    return XA.finish(prod, PRICE, HEAD, TOUCH, box=PACK,
                     market="the niche list gives US$15-30 for first-home / housewarming ornaments; "
                            "Etsy address ornaments ~$25-30, Personalization Mall wood house ornament ~$20",
                     hw_note="(jute cord + glue sachet) ")
