"""Niche-list kit (2026-12): sourdough starter tag + feed-day tracker, December gift set.

Concept: 09_Ideabook/image_queue/out/concept/sourdough-starter-tag-tracker/main.png - a rounded birch jar tag on a
cotton cord round the neck of a clip-top starter jar, engraved "DOUGHBI" / "BORN 03.02.2026", with a raised birch
strip carrying the weekday letters "M T W T F S S" over a slot, and a small clear acrylic slider marking the feed day.
Demand deep-dive 34: sourdough gifts ~2.4k searches/month (8.1k in December); a bare tag competes with the free feed
band most jars come with, so this is a US$35 GIFT SET: the tag + slider plus ONE cheap second piece, a birch
jar-lid name disc.

Parts (one vendor, Pololu; two materials):
  tag      birch 3, 100 x 63 mm rounded tag: 7 mm cord hole, 5.5 mm feed slot; engraved name + BORN line.
  strip    birch 3, 88 x 22 mm weekday strip glued on the tag; same slot; engraved M T W T F S S (7 mm caps).
  slider   clear acrylic 3, 13 x 21 mm window with a 5.2 mm hole; rides the slot on a Chicago screw.
  lid_disc birch 3, 86 mm disc engraved with the name: drops into a wide-mouth mason-jar band in place of the metal
           lid insert, or sits on top of any jar lid as a name label.
Hardware: cotton macrame cord 3 mm x 80 cm, one 5 x 9.5 mm (3/8") Chicago screw, a wood-glue sachet.
The starter jar is the customer's own (shown in 3D, not included).

World: the jar standing on the counter centred on the origin, front toward -Y, mm, z up.
"""
import math

from shapely import affinity
from shapely.ops import unary_union

import geom as G
import r13_xmas_a as XA
import r14_xmas as X
from builders import T
from model import Component, Part, Pose
from model import Product
from products import product

SLUG = "sourdough-starter-tag-tracker"
NAME, BORN = "DOUGHBI", "BORN 03.02.2026"
DAYS = "MTWTFSS"
FEED_DAY = 2                 # index in DAYS where the slider sits in the render (W, as the concept)
PRICE = 35.0
FONT = "clean_bold"          # Outfit SemiBold: bold rounded geometric sans like the concept
WOOD, CLEAR = "birch_3", "acrylic_clear_3"
tw, tc = T(WOOD), T(CLEAR)

# tag geometry (tag-local mm: x centred, y = 0 at the bottom edge)
TAG_W, TAG_H, TAG_R = 100.0, 63.0, 12.0
HOLE_Y, HOLE_R = 55.5, 3.5                      # 7 mm hole: a doubled 3 mm cotton cord (lark's head)
STRIP = dict(x0=-44.0, x1=44.0, y0=3.0, y1=25.0, r=5.0)
SLOT = dict(x0=-38.5, x1=38.5, y0=6.5, y1=12.0)  # 5.5 mm wide: a 5 mm Chicago-screw post slides in it
SLOT_YC = (SLOT["y0"] + SLOT["y1"]) / 2
DAY_PITCH, DAY_CAP, DAY_BASE = 12.0, 7.0, 15.0
NAME_CAP, NAME_BASE, NAME_MAXW = 10.5, 39.0, 84.0
BORN_CAP, BORN_BASE, BORN_MAXW = 6.5, 28.5, 90.0
SLIDER = dict(w=13.0, h=21.0, r=2.5, y0=4.0, hole_r=2.6)
DISC_R, DISC_CAP = 43.0, 11.0                    # 86 mm: wide-mouth mason-jar lid insert size

# cost inputs (ESTIMATES)
CORD_COST = 0.12             # 80 cm of 3 mm cotton macrame cord from a 100 m spool
SCREW_COST = 0.18            # 5 mm post x 3/8" Chicago screw, nickel/brass, 100-pack
GLUE_COST = 0.15             # wood-glue sachet ~2 ml
PACK = 1.10                  # kraft gift box ~6 x 4 x 1 in + printed feeding-guide card
HW_COST = CORD_COST + SCREW_COST + GLUE_COST
EXTRAS = (round(HW_COST + PACK, 2), "cotton cord 80 cm, Chicago screw, wood-glue sachet, kraft gift box + feeding card")
TAG_ONLY_PACK = 0.60         # kraft sleeve + card for the tag-alone add-on SKU
TAG_ONLY_EXTRAS = (round(HW_COST + TAG_ONLY_PACK, 2), "cotton cord 80 cm, Chicago screw, glue sachet, kraft sleeve + card")


def day_x(i):
    return (i - 3) * DAY_PITCH


def _slot():
    s = SLOT
    w = s["y1"] - s["y0"]
    return G.rrect(s["x1"] - s["x0"], w, w / 2 - 0.01, s["x0"], s["y0"], res=16)


def tag_shape():
    g = G.rrect(TAG_W, TAG_H, TAG_R, -TAG_W / 2, 0.0, res=16)
    return g.difference(unary_union([G.circle(0.0, HOLE_Y, HOLE_R, 48), _slot()]))


def strip_shape():
    s = STRIP
    g = G.rrect(s["x1"] - s["x0"], s["y1"] - s["y0"], s["r"], s["x0"], s["y0"], res=12)
    return g.difference(_slot())


def slider_shape():
    s = SLIDER
    g = G.rrect(s["w"], s["h"], s["r"], -s["w"] / 2, s["y0"], res=12)
    return g.difference(G.circle(0.0, SLOT_YC, s["hole_r"], 40))


def _line(s, cap, base, max_w):
    g = XA.bold_text(s, FONT, cap, 0.0, base, "center", 0.0, max_w=max_w)
    w = G.text_width(s, FONT, cap) + 0.6 * max(len(s) - 1, 0)
    return g, (min(1.0, max_w / w) if w else 1.0)


def tag_engraving(name=NAME, born=BORN):
    a, fa = _line(name, NAME_CAP, NAME_BASE, NAME_MAXW)
    b, fb = _line(born, BORN_CAP, BORN_BASE, BORN_MAXW)
    return unary_union([a, b]), min(fa, fb), (NAME_CAP * fa, BORN_CAP * fb)


def strip_engraving():
    return unary_union([XA.bold_text(ch, FONT, DAY_CAP, day_x(i), DAY_BASE) for i, ch in enumerate(DAYS)])


def disc_shape():
    return G.circle(0.0, 0.0, DISC_R, 128)


def disc_engraving(name=NAME):
    g, f = _line(name, DISC_CAP, -DISC_CAP / 2, 2 * DISC_R - 16.0)
    return g, f


def min_stroke(g, lo=0.5, hi=4.0):
    """Thinnest stroke (mm): the widest w for which a morphological opening of width w wipes out no stroke.
    What the opening removes is eroded by 0.35 mm so corner slivers drop out and only whole thin strokes count.
    Calibrated: a 2.0 mm bar reads 2.0, a 1.8 mm bar 1.8."""
    for _ in range(25):
        w = (lo + hi) / 2
        o = g.buffer(-w / 2, quad_segs=16).buffer(w / 2, quad_segs=16)
        if g.difference(o).buffer(-0.35).area < 0.3:
            lo = w
        else:
            hi = w
    return lo


# ------------------------------------------------------------------ 3D scene (jar = customer's own)
JAR_R, JAR_H, NECK_R, NECK_H = 62.0, 92.0, 54.0, 9.0
LID_R, LID_H = 57.0, 13.0
TAG_Z0 = 6.0                                   # tag bottom above the counter
Y_TAG = -(JAR_R + 0.4)                         # back face of the tag (rests against the glass)
Y_STRIP = Y_TAG - tw
Y_SLIDER = Y_STRIP - tw
Y_FRONT = Y_SLIDER - tc


def _cyl(name, p0, p1, r, mat):
    dx, dy, dz = (p1[i] - p0[i] for i in range(3))
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    return Component(name, "cyl", (r, L + 0.3), mat, [Pose(tuple(p0), X._dir_rot(dx, dy, dz))])


def jar():
    n = "customer's own starter jar (not included)"
    c = [Component("jar_glass", "cyl", (JAR_R, JAR_H), "glass", [Pose((0, 0, 0))], note=n),
         Component("jar_starter", "cyl", (JAR_R - 3.5, 60.0), "cream", [Pose((0, 0, 3.0))], note=n),
         Component("jar_neck", "cyl", (NECK_R, NECK_H), "glass", [Pose((0, 0, JAR_H))], note=n),
         Component("jar_seal", "torus", (NECK_R + 1.5, 2.2), "ochre_photo",
                   [Pose((0, 0, JAR_H + NECK_H + 0.8))], note=n),
         Component("jar_lid", "cyl", (LID_R, LID_H), "glass", [Pose((0, 0, JAR_H + NECK_H + 1.5))], note=n)]
    # wire clip on the right side
    zt = JAR_H + NECK_H + LID_H
    c.append(_cyl("jar_bail_a", (JAR_R - 2, -9, JAR_H - 14), (LID_R + 6, -9, zt - 2), 1.6, "brushed_alu"))
    c.append(_cyl("jar_bail_b", (JAR_R - 2, 9, JAR_H - 14), (LID_R + 6, 9, zt - 2), 1.6, "brushed_alu"))
    c.append(_cyl("jar_lever", (LID_R + 6, -11, zt - 2), (LID_R + 6, 11, zt - 2), 1.6, "brushed_alu"))
    return c


def cord():
    """Cotton cord: a wrap round the neck, two legs down the front to the tag hole, lark's head through it."""
    zc = JAR_H + 4.0
    c = [Component("cord_wrap", "torus", (JAR_R - 4.0 + 1.5, 1.5), "paper", [Pose((0, 0, zc))])]
    hz = TAG_Z0 + HOLE_Y
    top = TAG_Z0 + TAG_H
    yb, yf = Y_TAG + 1.6, Y_STRIP - 1.6            # cord behind / in front of the tag (no strip up here)
    # loop through the hole: front strand over the top edge to the back strand
    c.append(_cyl("cord_thru", (0.0, yb + 0.2, hz + HOLE_R - 1.5), (0.0, yf - 0.2, hz + HOLE_R - 1.5), 1.5, "paper"))
    for k, x in enumerate((-2.4, 2.4)):
        c.append(_cyl(f"cord_front_{k}", (x * 0.5, yf, hz + HOLE_R - 1.5), (x, yf - 0.5, top + 4), 1.5, "paper"))
        c.append(_cyl(f"cord_back_{k}", (x * 0.5, yb, hz + HOLE_R - 1.5), (x, yb + 0.5, top + 4), 1.5, "paper"))
        c.append(_cyl(f"cord_over_{k}", (x, yb + 0.5, top + 4), (x, yf - 0.5, top + 4), 1.6, "paper"))
        c.append(_cyl(f"cord_leg_{k}", (x, (yb + yf) / 2, top + 4), (x * 2.5, -(JAR_R - 3.0), zc), 1.5, "paper"))
    c.append(Component("cord_knot", "cyl", (3.4, 6.0), "paper",
                       [Pose((0.0, (yb + yf) / 2 - 3.2, top + 1.5), (90, 0, 0))]))
    return c


def screw():
    x = day_x(FEED_DAY)
    z = TAG_Z0 + SLOT_YC
    n = "Chicago screw 5 mm post x 3/8 in (included)"
    return [Component("screw_post_head", "cyl", (4.0, 1.4), "brushed_alu", [Pose((x, Y_TAG + 1.4, z), (90, 0, 0))], note=n),
            Component("screw_post", "cyl", (2.5, tw * 2 + tc), "brushed_alu", [Pose((x, Y_TAG, z), (90, 0, 0))], note=n),
            Component("screw_head", "cyl", (4.0, 1.2), "brushed_alu", [Pose((x, Y_FRONT, z), (90, 0, 0))], note=n)]


def parts(name=NAME, born=BORN):
    eng, fit, caps = tag_engraving(name, born)
    up = (90, 0, 0)
    tag = Part("tag", WOOD, tag_shape(), engrave=eng, poses=[Pose((0.0, Y_TAG, TAG_Z0), up)],
               note="Birch 3 mm tag 100 x 63 mm: 7 mm cord hole and 5.5 mm feed slot cut; name + BORN line engraved.")
    strip = Part("strip", WOOD, strip_shape(), engrave=strip_engraving(), poses=[Pose((0.0, Y_STRIP, TAG_Z0), up)],
                 note="Birch 3 mm weekday strip 88 x 22 mm, glued on the tag with its slot over the tag's slot; "
                      "M T W T F S S engraved (7 mm caps).")
    slider = Part("slider", CLEAR, slider_shape(),
                  poses=[Pose((day_x(FEED_DAY), Y_SLIDER, TAG_Z0), up)],
                  note="Clear acrylic 3 mm feed-day window 13 x 21 mm with a 5.2 mm hole for the Chicago-screw post.")
    deng, dfit = disc_engraving(name)
    disc = Part("lid_disc", WOOD, disc_shape(), engrave=deng, poses=[Pose((97.0, -44.0, 0.0), (0, 0, 8))],
                note="Birch 3 mm jar-lid name disc, 86 mm (wide-mouth mason-jar lid insert size); name engraved.")
    return [tag, strip, slider, disc], min(fit, dfit), caps


HEAD = """Niche-list kit (2026-12): sourdough starter tag + feed-day tracker, sold as a December gift set (demand deep-dive 34, BUILD NOW). Concept: `09_Ideabook/image_queue/out/concept/sourdough-starter-tag-tracker/main.png`.

Design: a rounded birch tag carries the starter's name and birth date; a separate birch strip glued on it carries the weekday letters over a slot; a clear acrylic window slides along the slot on a Chicago screw to mark the feed day (it rests on the slot's lower edge, so it stays put when the jar moves). The second piece of the gift set is an 86 mm birch jar-lid name disc: it drops into a wide-mouth mason-jar band in place of the metal lid insert (a loose wood lid lets the starter breathe), or sits on top of any jar lid as a name label. It was picked over a feeding-ratio board because it fits the Step 0 budget (about $3.50 against $7-8 for a 100 x 150 mm engraved board).

To keep every stroke at least 2 mm with caps of 6.5 mm or more, the tag is 100 x 63 mm instead of the spec's 90 x 55: the "BORN 03.02.2026" line is 86 mm wide at 6.5 mm caps, and the weekday row needs 12 mm pitch for 7 mm caps. The layout stays one weekday row, like the concept.

**Vendor split.** All four laser parts at **Pololu** (birch 3 mm cut + engrave; clear acrylic 3 mm cut): one vendor, two materials. Cord, Chicago screws and glue sachets are drop-shipped stock items to the packer (Pololu or a pack-out partner)."""

TOUCH = [
    ("Cut + engrave tag, strip and lid disc (birch); cut the slider (clear acrylic)", "Fabricator (Pololu)",
     "Comes off the laser finished; no sanding or finish"),
    ("Pack: 4 parts + cord + Chicago screw + glue sachet + feeding card in a kraft gift box", "Pololu (or a pack-out service)",
     "One kit per box"),
    ("Cotton cord (pre-cut 80 cm), Chicago screws, glue sachets", "Hardware supplier, drop-shipped to the packer",
     "Stock items"),
    ("Per-order name / birth date -> tag and disc files", "Andrew",
     "Edit NAME/BORN and run `run_kits.py`; an order form that writes the text removes this"),
    ("Glue the strip on, fit the slider, tie the cord on the jar", "Customer", "10 minutes + 30 minutes under a book"),
]


@product
def sourdough_starter_tag_tracker():
    ps, fit, caps = parts()
    prod = Product(
        SLUG, "Sourdough Starter Tag & Feed Tracker Gift Set", PRICE, "home",
        f"Gift set: a birch jar tag 100 x 63 x {2 * tw + tc:.0f} mm on a cotton cord, engraved \"{NAME}\" / "
        f"\"{BORN}\", with a weekday strip (M T W T F S S) and a clear acrylic slider that marks the feed day; plus "
        f"an 86 mm birch jar-lid name disc. 4 laser parts; the customer glues the strip on.",
        ps, components=jar() + cord() + screw(), camera="front_3q", stand="table", priority=1,
        hardware=["1 x 80 cm natural cotton macrame cord, 3 mm, pre-cut",
                  "1 x Chicago screw (binding post), 5 mm post x 3/8 in (9.5 mm), nickel or brass",
                  "1 x wood-glue sachet, ~2 ml (Titebond II or similar)",
                  "Starter jar: customer's own (not included)"],
        assembly=[
            "Push the Chicago-screw post from the back through the tag's slot. Spread a thin layer of glue on the back "
            "of the weekday strip, keeping it 2 mm clear of the strip's slot.",
            "Lay the strip on the front of the tag, letters up, threading its slot over the post. Slide the post from "
            "end to end so the two slots line up exactly, then press the strip down. Leave it flat under a book for "
            "30 minutes (leave the post in the slot while it dries).",
            "Put the clear slider on the post, over the day you last fed the starter, and screw the screw into the "
            "post from the front until it is snug but the slider still slides.",
            "Fold the cord in half, push the fold through the hole from the front, pass the ends through the fold and "
            "pull snug (lark's head). Tie the ends round the jar's neck with a bow or a reef knot.",
            "After each feed, slide the window to that day.",
            "Lid disc: drop it into a wide-mouth mason-jar band instead of the metal lid and screw the band on loosely "
            "so the starter can breathe, or simply lay it on top of your jar's lid. Wipe clean with a damp cloth; "
            "do not soak or put it in the dishwasher.",
        ],
        sample_text=f"{NAME} / {BORN}",
        personalization="NAME (tag line 1 and the lid disc), BORN line (birth date of the starter).",
    )
    prod._hw_cost = HW_COST
    prod._text_fit = fit
    prod._caps = caps
    return XA.finish(prod, PRICE, HEAD, TOUCH, box=PACK,
                     market="deep-dive 34: sourdough gifts ~29.9k Etsy listings, median $22.41; the gift-set target "
                            "is $30-45 (median ~$35)",
                     hw_note="(cord + Chicago screw + glue sachet) ")
