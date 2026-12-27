"""Advanced flat-pack kit: Santa's magic key (layered walnut + birch key, big gold mirror gift bow, engraved tag).

FIX 2026-10-30 (09_Ideabook/audit/AUDIT_2.md #66: "the concept's big gold mirror gift bow and maple scroll layer
replaced by a flat scroll + star; render's gold shows olive"). Old module: _replaced/kit_santas_key_pre_fix.py.
  * the scroll filigree is now a BIRCH 3 mm layer (light scrolls on dark walnut, the concept's maple scroll
    layer; birch replaces maple, which Pololu does not stock);
  * a big SOLID gold mirror gift bow (two broad loops, knot, two tails) sits on top of the key head, raised on
    a hidden birch spacer, as in the concept;
  * the gold renders through a kit material that uses the brighter "brushed_gold" render key (the shared
    gold_mirror shader reflects the grey studio and reads olive); the part is still gold mirror acrylic;
  * maple tag -> birch tag.

Concept: 09_Ideabook/concepts/round8/70-santas-key.png (round8/PROMPT.md concept 70).

A big ornate key to hang on the front door on Christmas Eve: a walnut 3.2 mm key body (filigree bow,
shaft with collar bulges, ward-cut bit), a gold mirror acrylic overlay for the bow (scrolls, a star in the
centre ring and a gift bow with its knot on top) plus 3 gold collar bands on the shaft, and a small birch
tag engraved "SANTA'S MAGIC KEY - FOR THE RIVERA HOUSE" (family name = FAMILY parameter). A bought-in
satin ribbon goes through the knot hole as the hanging loop; a gold cord ties the tag through a filigree window.

Cheap / high volume: 2 layers on the key (walnut + gold), every walnut window is simply the space between
the gold strokes plus a 2.5 mm walnut reveal, so the gold always sits on wood and registers by eye.
Engraving is on top faces only (tag text; two fine inlay lines on the walnut shaft).

Front view coordinates: x = 0 on the key's centre line, z up from the tip of the key, mm. World axes: X
right, -Y toward the viewer, Z up. The render shows the key hanging on a simple brass display peg on a wall.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

import geom as G
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "santas-key"

# ------------------------------------------------------------------ personalisation
FAMILY = "RIVERA"
FONT = "serif_book"            # geom.FONTS key (Palatino-style); never a font file directly

# ------------------------------------------------------------------ dimensions (mm)
SHEET_W, SHEET_L, SHEET_MARGIN = 305.0, 508.0, 8.0
import model  # noqa: E402

# gold mirror acrylic (Ponoko stock colour). Same stock as acrylic_gold_3; own key only so the render uses the
# brighter brushed_gold shader (the shared gold_mirror shader reads olive in this studio).
GOLD = "acrylic_goldmirror_bright_3"
model.MATERIALS.setdefault(GOLD, dict(
    t=3.0, label="Mirror acrylic, gold 3 mm (Ponoko stock colour)", render="brushed_gold", laser=True))
LIGHT = "birch_3"               # scroll layer, bow spacer, tag (was maple)
tW, tG, tM = T("walnut_3"), T(GOLD), T(LIGHT)
REVEAL = 2.5                   # walnut border visible around every gold stroke
STROKE = 4.0                   # gold filigree stroke width (web >= 2 mm with margin)

BOW_C = (0.0, 262.0)           # centre ring of the bow
LOBE_X, LOBE_Z, LOBE_R = 52.0, 258.0, 30.0
CORE_R = 46.0
SHAFT_HW = 13.0
SHAFT_TOP = 222.0
COLLARS_Z = (8.0, 94.0, 198.0)  # centre heights of the collar bands
COLLAR_HW, COLLAR_H = 20.0, 13.0   # walnut collar bulge (half width, height)
KNOT = (0.0, 304.0)            # gift-bow knot = ribbon hole centre
HOLE_R = 4.5                   # ribbon hole (6 mm / 1/4 in satin ribbon)

TAG_W, TAG_H = 62.0, 92.0
TAG_HOLE_R = 3.0


def fits_sheet(g):
    minx, miny, maxx, maxy = g.bounds
    a, b = sorted((maxx - minx, maxy - miny))
    return a <= SHEET_W - 2 * SHEET_MARGIN and b <= SHEET_L - 2 * SHEET_MARGIN


def stroke(pts, w=STROKE):
    return LineString(pts).buffer(w / 2, quad_segs=8)


def spiral(cx, cz, r0, r1, a0, turns, direction, n=160):
    """Archimedean spiral from radius r0 at angle a0 (deg) inward to r1."""
    pts = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(a0) + direction * 2 * math.pi * turns * t
        r = r0 + (r1 - r0) * t
        pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


# ------------------------------------------------------------------ gold filigree (one connected piece)
def bow_outline():
    """Walnut bow outline (without the gift bow): centre disc + two side lobes, filleted."""
    b = unary_union([G.circle(*BOW_C, CORE_R, 96), G.circle(-LOBE_X, LOBE_Z, LOBE_R, 96),
                     G.circle(LOBE_X, LOBE_Z, LOBE_R, 96)])
    return b.buffer(-6, quad_segs=16).buffer(12, quad_segs=16).buffer(-6, quad_segs=16)


def gift_bow():
    """Gift bow on top: two looped ribbons (rings), two tails and the knot. Solid knot; the hole is added later."""
    kx, kz = KNOT
    loops = []
    for s in (-1, 1):
        e_out = G.ellipse(kx + s * 21.0, kz + 9.0, 21.0, 12.0, 96, angle=s * 22)
        e_in = G.ellipse(kx + s * 21.0, kz + 9.0, 21.0 - STROKE, 12.0 - STROKE, 96, angle=s * 22)
        loops.append(e_out.difference(e_in))
    tails = []
    for s in (-1, 1):
        tails.append(Polygon([(kx + s * 4, kz - 4), (kx + s * 9, kz - 2), (kx + s * 26, kz - 24),
                              (kx + s * 20, kz - 22), (kx + s * 17, kz - 27)]))
    knot = G.rrect(19.0, 17.0, 4.0, kx - 9.5, kz - 8.5)
    return unary_union(loops + tails + [knot])


def big_bow():
    """FIX 2026-10-30: the concept's big solid gold gift bow on top of the key head: two broad loops (each with
    a loop opening), a knot with the ribbon hole and two notched tails draping over the bow head."""
    kx, kz = KNOT
    parts = []
    for s in (-1, 1):
        wing = G.ellipse(kx + s * 31.0, kz + 10.0, 31.0, 17.0, 96, angle=s * 16)
        eye = G.ellipse(kx + s * 36.0, kz + 12.0, 13.0, 6.0, 64, angle=s * 16)
        parts.append(wing.difference(eye))
        tail = Polygon([(kx + s * 5, kz - 2), (kx + s * 14, kz - 4), (kx + s * 40, kz - 40),
                        (kx + s * 33, kz - 37), (kx + s * 30, kz - 46), (kx + s * 22, kz - 40)])
        parts.append(tail)
    parts.append(G.rrect(22.0, 20.0, 5.0, kx - 11.0, kz - 9.0))
    g = unary_union(parts).buffer(1.0, quad_segs=8).buffer(-1.0, quad_segs=8)
    return g.difference(G.circle(kx, kz, HOLE_R, 48))


def gold_bow_overlay():
    """The scroll filigree layer (now birch 3 mm): border ring, centre ring + star, side scrolls, spine.
    Cut away under the big bow (the bow's spacer fills that gap)."""
    outline = bow_outline()
    ring = outline.buffer(-REVEAL).difference(outline.buffer(-REVEAL - STROKE))
    cx, cz = BOW_C
    # centre ring with a five-point star whose tips fuse into it
    c_ring = G.circle(cx, cz, 25.0, 96).difference(G.circle(cx, cz, 25.0 - STROKE, 96))
    st = G.star(cx, cz, 23.0, 9.0, 5, 90).buffer(0.6)
    # side scrolls: spiral in each lobe, starting from the outer ring
    scrolls = []
    for s in (-1, 1):
        pts = spiral(s * LOBE_X, LOBE_Z, 22.0, 7.0, 90 if s > 0 else 90, 1.25, -s)
        scrolls.append(stroke(pts))
        scrolls.append(G.circle(*pts[-1], 4.2, 32))
    # C-scrolls between the centre ring and the lower border (the concept's swirls)
    spine = [stroke([(cx, cz - 25), (cx, 219.0)])]
    g = unary_union([ring, c_ring, st] + scrolls + spine)
    g = g.difference(big_bow().buffer(1.0))
    g = G.drop_small_holes(g, 6.0)
    g = g.buffer(0.3, quad_segs=6).buffer(-0.3, quad_segs=6)
    keep = [q for q in G.polys(g) if q.area > 40.0]
    return unary_union(keep)


def collar_bands():
    return [G.rrect(2 * COLLAR_HW - 2 * REVEAL, COLLAR_H - 2 * REVEAL, 1.5,
                    -COLLAR_HW + REVEAL, z - COLLAR_H / 2 + REVEAL) for z in COLLARS_Z]


# ------------------------------------------------------------------ walnut key body
def bit():
    """Ward-cut bit on the right of the shaft: block with two notches and a round ward."""
    x0, x1, z0, z1 = SHAFT_HW - 1.0, 58.0, 20.0, 80.0
    b = G.rrect(x1 - x0, z1 - z0, 3.0, x0, z0)
    cuts = [G.rrect(22.0, 8.0, 3.9, 38.0, 33.0), G.rrect(22.0, 8.0, 3.9, 38.0, 55.0),
            G.circle(27.0, 50.0, 5.0, 48)]
    return b.difference(unary_union(cuts))


def walnut_key(gold):
    shaft = G.rrect(2 * SHAFT_HW, SHAFT_TOP, 4.0, -SHAFT_HW, 0.0)
    collars = [G.rrect(2 * COLLAR_HW, COLLAR_H, 2.5, -COLLAR_HW, z - COLLAR_H / 2) for z in COLLARS_Z]
    tip = G.rrect(2 * COLLAR_HW, 10.0, 3.0, -COLLAR_HW, 0.0)
    body = unary_union([gold.buffer(REVEAL, quad_segs=12), shaft, tip, bit()] + collars)
    body = body.difference(G.circle(*KNOT, HOLE_R, 48))
    body = G.drop_small_holes(body, 25.0)
    return body.buffer(0.5, quad_segs=6).buffer(-0.5, quad_segs=6)


def shaft_inlay_lines():
    """Two fine engraved lines along the shaft between the collars (the concept's inlay strips)."""
    out = []
    spans = [(COLLARS_Z[0] + COLLAR_H / 2 + 3, 20.0 - 3), (80.0 + 3, COLLARS_Z[1] - COLLAR_H / 2 - 3),
             (COLLARS_Z[1] + COLLAR_H / 2 + 3, COLLARS_Z[2] - COLLAR_H / 2 - 3)]
    for z0, z1 in spans:
        if z1 - z0 < 6:
            continue
        for x in (-7.5, 7.5):
            out.append(G.rrect(1.0, z1 - z0, 0.5, x - 0.5, z0))
    return unary_union(out)


# ------------------------------------------------------------------ tag
def tag_outline():
    w, h, c = TAG_W, TAG_H, 14.0
    p = Polygon([(0, 0), (w, 0), (w, h - c), (w - c, h), (c, h), (0, h - c)])
    p = p.buffer(-2.0, join_style="round").buffer(2.0, join_style="round")
    return p.difference(G.circle(w / 2, h - 11.0, TAG_HOLE_R, 32))


def tag_text(family):
    cx = TAG_W / 2
    mw = TAG_W - 12.0
    lines = [
        G.text("SANTA’S", FONT, 6.6, cx, 62.0, "center", 0.4, mw),
        G.text("MAGIC KEY", FONT, 6.6, cx, 51.0, "center", 0.4, mw),
        G.line_rect(cx - 7.0, 44.5, cx + 7.0, 44.5, 0.8),          # the em dash, as an engraved rule
        G.text("FOR THE", FONT, 5.0, cx, 33.0, "center", 0.4, mw),
    ]
    fam = G.text(f"{family.upper()} HOUSE", FONT, 5.0, cx, 24.0, "center", 0.4, None)
    w = fam.bounds[2] - fam.bounds[0]
    fit = min(1.0, mw / w)
    if fit < 1.0:
        fam = affinity.scale(fam, fit, fit, origin=(cx, 24.0))
    return unary_union(lines + [fam]), fit


COST_NOTE = ("PRICE (a guess; cost_kit.py at costing.py rates, batch of 10, 2026-10-30): $34 kept. Pre-fix about "
             "$54 per unit (-59% margin); the fix adds the birch scroll layer, spacer and big bow but the key body "
             "drops from walnut 6.4 to 3.2 mm (the birch and gold layers give the depth), so now about $48 (-40%): "
             "~$21 walnut key, ~$18 birch, ~$6 gold, ~$3 ribbon/cord/glue/sleeve + card fee. 50% at these "
             "unverified per-inch rates needs ~$95, which a door key cannot carry (Etsy $12-25): the cut line of the "
             "filigree windows is the cost. Get a real Ponoko quote; if it confirms, sell santas-key-lite or raise "
             "the price to $49 as the premium version.")


# ------------------------------------------------------------------ the build
def build(family=FAMILY, slug=SLUG):
    gold = gold_bow_overlay()          # birch scroll layer (name kept for the helpers below)
    if len(G.polys(gold)) != 1:
        raise RuntimeError(f"scroll layer is not one piece ({len(G.polys(gold))} islands)")
    bow = big_bow()
    if len(G.polys(bow)) != 1:
        raise RuntimeError("gold bow is not one piece")
    spacer = bow.buffer(-1.5, quad_segs=8)
    spacer = unary_union([q for q in G.polys(spacer) if q.area > 30.0])
    key = walnut_key(unary_union([gold, bow]))
    if len(G.polys(key)) != 1:
        raise RuntimeError("walnut key is not one piece")
    bands = collar_bands()
    inlay = shaft_inlay_lines()
    tag = tag_outline()
    tag_eng, fit = tag_text(family)
    if not tag_eng.within(tag.buffer(-3.0)):
        raise RuntimeError("tag text runs off the tag")

    # depth stack: key back 1 mm off the wall (room for the ribbon behind it)
    Y_KEY = -1.0
    Y_GOLD = Y_KEY - tW
    Y_FRONT = Y_GOLD - tM
    Y_BOW = Y_FRONT - 0.0              # gold bow front plane sits on the spacer (spacer at Y_GOLD)
    up = lambda y_back, x=0.0, z=0.0: Pose((x, y_back, z), (90, 0, 0))

    # tag hangs in front of the key, right of the shaft, tied through the lower window of the right lobe
    tag_x0, tag_z0, tag_rot = 22.0, 122.0, -4.0
    Y_TAG = Y_FRONT - tG - 0.6
    tag_pose = Pose((tag_x0, Y_TAG, tag_z0), (90, tag_rot, 0))

    parts = [
        Part("key_body", "walnut_3", key, engrave=inlay, poses=[up(Y_KEY)],
             note="Walnut key body: filigree bow, shaft, bit. Top face has 2 fine engraved inlay lines."),
        Part("scroll_layer", LIGHT, gold, poses=[up(Y_GOLD)],
             note="Birch scroll layer (border, centre ring + star, side scrolls). Glue on the walnut bow with an "
                  "even 2.5 mm walnut border round every stroke."),
        Part("bow_spacer", LIGHT, spacer, poses=[up(Y_GOLD)],
             note="Hidden birch spacer under the gold bow (1.5 mm inside its outline), same level as the scrolls."),
        Part("gold_gift_bow", GOLD, bow, poses=[up(Y_FRONT)],
             note="Big gold mirror gift bow, glued on the spacer, ribbon holes lined up. Peel the film; mirror UP."),
        Part("gold_collar", GOLD, bands[0], poses=[up(Y_GOLD, 0.0, z - COLLARS_Z[0]) for z in COLLARS_Z],
             note="Gold collar band (3), glued on the walnut collar bulges of the shaft."),
        Part("tag", LIGHT, tag, engrave=tag_eng, poses=[tag_pose],
             note=f"Birch gift tag, engraved on the front (top) face: SANTA'S MAGIC KEY - FOR THE {family.upper()} HOUSE."),
    ]
    for p in parts:
        if not fits_sheet(p.shape):
            raise RuntimeError(f"{p.name} does not fit the {SHEET_W:.0f} x {SHEET_L:.0f} mm sheet")

    # ---- 3D-only items: ribbon loop + tag cord (in the kit), brass display peg (render prop)
    kx, kz = KNOT
    PEG_Z = kz + 58.0
    comps = [
        Component("display_peg_rosette", "cyl", (10.0, 3.0), "brass", [Pose((0.0, 0.0, PEG_Z), (90, 0, 0))]),
        Component("display_peg_shank", "cyl", (3.5, 30.0), "brass", [Pose((0.0, -3.0, PEG_Z), (90, 0, 0))]),
        Component("display_peg_cap", "cyl", (5.5, 3.0), "brass", [Pose((0.0, -33.0, PEG_Z), (90, 0, 0))]),
    ]

    def strand(name, p0, p1, w=6.0, th=0.5, mat="velvet"):
        (x0, y0, z0), (x1, y1, z1) = p0, p1
        dy, dz = y1 - y0, z1 - z0
        L = math.hypot(dy, dz)
        ang = math.degrees(math.atan2(-dy, dz))
        return Component(name, "box", (w, th, L), mat, [Pose((x0 - w / 2, y0, z0), (ang, 0, 0))])

    top_z = PEG_Z + 3.5
    hz = kz + HOLE_R - 1.2            # ribbon rides on the top of the hole
    comps += [
        strand("ribbon_front", (0, Y_FRONT - tG - 0.6, hz), (0, -18.0, top_z)),
        strand("ribbon_back", (0, -0.6, hz), (0, -7.0, top_z)),
        Component("ribbon_through_hole", "box", (6.0, tW + tM + tG + 1.2, 0.5), "velvet",
                  [Pose((-3.0, Y_FRONT - tG - 0.6, hz - 0.5))]),
        Component("ribbon_over_peg", "box", (6.0, 11.5, 0.5), "velvet", [Pose((-3.0, -18.0, top_z - 0.3))]),
    ]
    # tag cord: tag hole -> lower window of the right lobe (two strands, gold cord)
    a = math.radians(tag_rot)
    hx_l, hz_l = TAG_W / 2, TAG_H - 11.0
    hole_w = (tag_x0 + hx_l * math.cos(a) + hz_l * math.sin(a), tag_z0 - hx_l * math.sin(a) + hz_l * math.cos(a))
    window = _cord_window(key, gold)
    for i, dx in enumerate((-1.2, 1.2)):
        comps.append(_cord(f"tag_cord_{i + 1}", (hole_w[0] + dx, Y_TAG - tM / 2, hole_w[1] + TAG_HOLE_R - 1.0),
                           (window[0] + dx, Y_FRONT - 0.8, window[1])))
    comps.append(_cord("tag_cord_into_window", (window[0], Y_FRONT - 0.8, window[1]), (window[0], Y_KEY - 3.0, window[1] + 1.0)))

    W = key.bounds[2] - key.bounds[0]
    H = key.bounds[3] - key.bounds[1]
    D = tW + tM + tG
    summary = (f"Santa's magic key to hang on the door on Christmas Eve: {W:.0f} W x {H:.0f} H x {D:.1f} mm "
               f"({W / 25.4:.1f} x {H / 25.4:.1f} x {D / 25.4:.2f} in), plus a {TAG_W:.0f} x {TAG_H:.0f} mm tag. "
               "Walnut key with a light birch scroll layer, a big gold mirror gift bow on top and gold collar bands, "
               f"hung on a red satin ribbon loop. Birch tag engraved \"SANTA'S MAGIC KEY - FOR THE {family.upper()} HOUSE\".")

    hardware = [
        "1 x 6 mm (1/4 in) red double-face satin ribbon, 45 cm (hanging loop; tie the ends in a knot or bow)",
        "1 x gold metallic elastic or tinsel cord, 25 cm (ties the tag to the key)",
        "1 x 3 g tube clear gel super glue (cyanoacrylate gel), for the gold bow and collars",
        "Wood glue, 5 ml (birch scroll layer and bow spacer)",
        "Display peg / door handle: NOT in the kit (the brass peg in the render is a display prop)",
    ]
    asm = [
        "Unpack: the walnut key, the birch scroll layer and bow spacer, the gold mirror gift bow, 3 small gold "
        "collar bands, the engraved birch tag, the red ribbon, the gold cord and the glue.",
        "Peel the protective film off BOTH sides of the gold pieces (the mirror side has a clear or printed film, "
        "the back a paper one). Handle them by the edges.",
        "Dry-fit the birch scroll layer on the walnut head: every birch stroke sits on walnut with an even 2.5 mm "
        "walnut border around it. Glue it with thin lines of wood glue and press flat. Glue the birch bow spacer "
        "in the bow-shaped space at the top (ribbon holes lined up).",
        "Put small dots of gel glue on the spacer (not the gold), lay the gold gift bow on it with the ribbon holes "
        "lined up and press for 30 seconds. Glue the 3 gold collar bands on the 3 walnut bulges of the shaft the "
        "same way. Leave it flat for 15 minutes.",
        "Thread the ribbon through the knot hole, from the front to the back, and tie the two ends together in a "
        "knot or a bow so the loop is about 12 cm long.",
        "Push the gold cord through the tag hole, loop it through the lowest window in the right side of the bow "
        "and tie it so the tag hangs about 3 cm below the bow.",
        "Hang the key on the outside door handle on Christmas Eve, so Santa can let himself in.",
    ]

    notes = (
        "FIX 2026-10-30 (audit 2 #66): the concept's hero is back: a big solid gold mirror gift bow (two "
        "broad loops with loop openings, a knot with the ribbon hole and two notched tails) raised on a hidden "
        "birch spacer over the key head, and the scroll filigree is a light birch layer on the walnut (the "
        "concept's maple scroll layer; birch replaces maple, which Pololu does not stock). The old flat gold filigree overlay is gone. "
        "Gold renders with the brushed_gold shader (the mirror shader read olive).\n\n"
        "Vendor split: one Ponoko order: solid walnut 3.2 mm (key body; Pololu has no walnut), gold mirror "
        "acrylic 3 mm (bow + collars; a Ponoko stock colour, the only acrylic colour) and birch ply 3 mm "
        "(scroll layer, spacer, tag; Ponoko stocks birch, so it rides in the same order instead of a second "
        "Pololu minimum). No paint, stain or solvent by anyone.\n\n"
        + COST_NOTE + "\n\n"
        "MATERIALS / SHEETS (305 x 508 mm, 8 mm margin): walnut 3.2 mm, 2 keys per sheet nested head-to-tail "
        "(each key " f"{W:.0f} x {H:.0f} mm); gold mirror acrylic 3 mm, about 6 kits per sheet (gift bow "
        f"{bow.bounds[2] - bow.bounds[0]:.0f} x {bow.bounds[3] - bow.bounds[1]:.0f} mm + 3 collars); birch 3 mm, "
        f"scroll layer {gold.bounds[2] - gold.bounds[0]:.0f} x {gold.bounds[3] - gold.bounds[1]:.0f} mm + spacer + "
        f"tag ({TAG_W:.0f} x {TAG_H:.0f} mm). Only the tag changes per order, so keys, scrolls and gold parts can "
        "be cut in bulk ahead of the season.\n\n"
        "DESIGN: 3 levels on the key. The walnut body is generated from the birch scrolls and the bow (strokes + a "
        "2.5 mm walnut reveal), so the walnut windows always sit exactly between the scroll strokes and the layer "
        f"registers by eye. Scroll strokes are {STROKE:.0f} mm wide (min web >= 2 mm "
        "checked by the validator); the walnut webs are 9 mm. Small closed gaps are filled so nothing chars. "
        "The ribbon hole goes through the gift-bow knot, the spacer and the walnut.\n\n"
        "TEXT: tag only, `geom.FONTS['serif_book']`: SANTA'S / MAGIC KEY / an engraved rule (the em dash) / "
        "FOR THE / <FAMILY> HOUSE. The family line shrinks to fit for long names (about 9 letters at full size). "
        "Engraving is on top faces only (tag front; 2 fine inlay lines on the walnut shaft front), no flipping.\n\n"
        "CONCEPT DIFFERENCES: the bow is flat gold mirror (the concept's bow has folded, curved loops); the concept's brass rivet dots and the stacked gold strips on the shaft edges are "
        "reduced to 3 gold collar bands and 2 engraved inlay lines (cheaper, fewer tiny parts). The concept hangs "
        "the key from twine; this kit uses a red satin ribbon loop through the gift-bow knot. The render shows it on "
        "a simple brass display peg; the peg is a prop, not in the kit. The concept's bit is a stylised 'KE' scroll; "
        "here it is a classic ward-cut bit (two notches + a round ward). Test cut first: gold mirror acrylic "
        "scratches easily, keep its film on for cutting.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut the walnut 3.2 key (engrave the 2 shaft lines), the birch scroll layer + spacer, the gold mirror "
        "acrylic bow + 3 collars, cut and engrave the birch tag | Fabricator (Ponoko, one order) | Send the `.svg` files. All engraving is on the top face. "
        "Leave the protective film ON the gold acrylic (customer peels it). No stain, paint or glue by anyone: the walnut / "
        "gold / birch contrast is the stock. Mask the birch tag with transfer tape for a clean engrave. Keys and gold "
        "parts can be cut in bulk ahead of the season; only the tag is per order. |\n"
        "| Hardware bag: 45 cm red satin ribbon, 25 cm gold cord, 3 g gel super glue, 5 ml wood glue | Hardware supplier / "
        "fabricator stock | Standard craft-catalog items; pre-packed bags. |\n"
        "| Pack: key, gold parts (film on), tag, hardware bag, QR assembly card in a flat box or poly sleeve about "
        "200 x 370 x 25 mm | Fabricator | A rigid card backer keeps the bow filigree from snapping in the post. |\n"
        "| Family name, proof approval | Andrew -> customer | Only one word changes (the family name); the proof PNG "
        "is generated by `run_kits.py`. Idea to remove it: an order form that renders the tag proof live and sends "
        "the tag file straight to the fabricator. |\n"
        "| Assembly (glue scroll layer + spacer, peel film, glue gold bow + collars, thread ribbon, tie tag) | Customer | About 20 minutes plus "
        "15 minutes glue time. Optional: the fabricator could apply adhesive transfer tape (3M 468MP) to the back "
        "of the gold sheet before cutting, so the customer just peels and sticks and the glue tube goes away. |\n"
        "| First article / test cut | Andrew (once) | Check the gold filigree survives cutting and packing, the "
        "reveal looks even, and the 5 mm tag text reads well on birch. |\n"
    )
    if fit < 0.999:
        notes += f"\nNOTE: the family line on the tag was shrunk to {fit:.0%} to fit.\n"

    prod = Product(
        slug, "Santa's Magic Key", 34, "seasonal",
        summary, parts, components=comps, camera="wall", stand="wall", priority=1,
        hardware=hardware, assembly=asm,
        sample_text=f"SANTA'S MAGIC KEY - FOR THE {family.upper()} HOUSE",
        personalization="FAMILY (e.g. RIVERA): engraved as 'FOR THE <FAMILY> HOUSE' on the tag.",
        process_notes=notes,
    )
    prod._text_fit = fit
    return prod


def _cord_window(key, gold):
    """A point near the bottom of the big right-hand bow window (the tag cord loops round the web below it)."""
    holes = [Polygon(r) for p in G.polys(key) for r in p.interiors]
    holes = [h for h in holes if h.centroid.x > 0 and h.centroid.y > 200]
    if not holes:
        return (LOBE_X, LOBE_Z - 18)
    h = max(holes, key=lambda h: h.area)
    x = LOBE_X - 10.0
    seg = h.intersection(LineString([(x, 0), (x, 400)]))
    return (x, seg.bounds[1] + 3.0)


def _cord(name, p0, p1, r=0.8):
    """Thin cylinder from p0 to p1 (gold cord)."""
    v = [b - a for a, b in zip(p0, p1)]
    L = math.sqrt(sum(c * c for c in v))
    # cylinder axis is +Z; rotate X then Z (XYZ euler): tilt = angle from +Z, heading about Z
    tilt = math.degrees(math.acos(max(-1, min(1, v[2] / L))))
    heading = math.degrees(math.atan2(v[0], -v[1])) if (v[0] or v[1]) else 0.0
    # Rx(tilt) sends +Z to (0, -sin, cos); Rz(heading) then rotates that toward +X
    return Component(name, "cyl", (r, L), "brass", [Pose(tuple(p0), (tilt, 0.0, heading))])


@product
def santas_key():
    return build()


# ================================================================== LITE variant
# santas-key-lite: the same big walnut key silhouette (three-lobe bow, gift-bow top with the ribbon
# hole, collared shaft, ward-cut bit) with gold collar bands, a gold star on the bow and the engraved
# maple tag, re-engineered for outsourced cutting: 3.2 mm walnut instead of 6.4 mm, 85% size, a solid bow
# (the cut-through filigree and the 80 in gold filigree overlay are replaced by one gold star), smaller tag.
LITE_SCALE = 0.85
LITE_TAG_SCALE = 0.8
LITE_HW_COST = 1.8    # ESTIMATE: ribbon, cord, gel glue (as the full kit)


def _lite_key_shapes(family=FAMILY):
    from shapely.geometry import Polygon as _P
    fill = lambda g: unary_union([_P(p.exterior) for p in G.polys(g)])
    shaft = G.rrect(2 * SHAFT_HW, SHAFT_TOP, 4.0, -SHAFT_HW, 0.0)
    collars = [G.rrect(2 * COLLAR_HW, COLLAR_H, 2.5, -COLLAR_HW, z - COLLAR_H / 2) for z in COLLARS_Z]
    tip = G.rrect(2 * COLLAR_HW, 10.0, 3.0, -COLLAR_HW, 0.0)
    bow = fill(gift_bow().buffer(REVEAL, quad_segs=12))
    body = unary_union([bow_outline(), shaft, tip, bit(), bow] + collars)
    kx, kz = KNOT
    loops = [G.ellipse(kx + s * 21.0, kz + 9.0, 21.0 - STROKE - REVEAL, 12.0 - STROKE - REVEAL, 64, angle=s * 22)
             for s in (-1, 1)]                       # the gift-bow loops stay open (the tag cord ties here)
    body = body.difference(unary_union(loops + [G.circle(kx, kz, HOLE_R, 48)]))
    body = body.buffer(0.5, quad_segs=6).buffer(-0.5, quad_segs=6)
    star = G.star(BOW_C[0], BOW_C[1], 23.0, 9.5, 5, 90).buffer(0.8).buffer(-0.8)
    sc = lambda g: affinity.scale(g, LITE_SCALE, LITE_SCALE, origin=(0, 0))
    tag = tag_outline()
    teng, fit = tag_text(family)
    tsc = lambda g: affinity.scale(g, LITE_TAG_SCALE, LITE_TAG_SCALE, origin=(0, 0))
    return sc(body), sc(star), sc(collar_bands()[0]), tsc(tag), tsc(teng), fit


@product
def santas_key_lite(family=FAMILY):
    key, star, band, tag, teng, fit = _lite_key_shapes(family)
    tW3 = T("walnut_3")
    Y_KEY = -1.0
    Y_GOLD = Y_KEY - tW3
    up = lambda y_back, x=0.0, z=0.0: Pose((x, y_back, z), (90, 0, 0))
    sx0, sz0 = star.bounds[0], star.bounds[1]
    s = LITE_SCALE
    parts = [
        Part("key_body", "walnut_3", key, poses=[up(Y_KEY)],
             note="Walnut 3.2 mm key: three-lobe bow, gift-bow top (ribbon hole + 2 open loops), collared shaft, "
                  "ward-cut bit."),
        Part("gold_star", "acrylic_gold_3", affinity.translate(star, -sx0, -sz0), poses=[up(Y_GOLD, sx0, sz0)],
             note="Gold mirror star, glued in the middle of the bow. Peel the film."),
        Part("gold_collar", "acrylic_gold_3", band,
             poses=[up(Y_GOLD, 0.0, (z - COLLARS_Z[0]) * s) for z in COLLARS_Z],
             note="Gold collar band (3), glued on the shaft bulges."),
        Part("tag", "birch_3", tag, engrave=teng, poses=[Pose((20.0 * s, Y_GOLD - tG - 0.6, 118.0 * s), (90, -4.0, 0))],
             note=f"Birch gift tag engraved SANTA'S MAGIC KEY - FOR THE {family.upper()} HOUSE (top face)."),
    ]
    for p in parts:
        if not fits_sheet(p.shape):
            raise RuntimeError(f"{p.name} does not fit the sheet")
    kx, kz = KNOT[0] * s, KNOT[1] * s
    PEG_Z = kz + 50.0
    comps = [
        Component("display_peg_rosette", "cyl", (10.0, 3.0), "brass", [Pose((0.0, 0.0, PEG_Z), (90, 0, 0))]),
        Component("display_peg_shank", "cyl", (3.5, 30.0), "brass", [Pose((0.0, -3.0, PEG_Z), (90, 0, 0))]),
        Component("display_peg_cap", "cyl", (5.5, 3.0), "brass", [Pose((0.0, -33.0, PEG_Z), (90, 0, 0))]),
        Component("ribbon_front", "box", (6.0, 0.5, PEG_Z + 3.5 - kz), "velvet", [Pose((-3.0, Y_GOLD - 6.0, kz), (0, 0, 0))]),
        Component("ribbon_back", "box", (6.0, 0.5, PEG_Z + 3.5 - kz), "velvet", [Pose((-3.0, -0.6, kz), (0, 0, 0))]),
    ]
    W, H = key.bounds[2] - key.bounds[0], key.bounds[3] - key.bounds[1]
    summary = (f"LITE Santa's magic key to hang on the door on Christmas Eve: {W:.0f} W x {H:.0f} H x {tW3:.1f} mm "
               f"({W / 25.4:.1f} x {H / 25.4:.1f} in) walnut key with a gold mirror star and 3 gold collar bands, "
               "hung on a red satin ribbon, with a birch tag engraved "
               f"\"SANTA'S MAGIC KEY - FOR THE {family.upper()} HOUSE\".")
    prod = Product(
        "santas-key-lite", "Santa's Magic Key LITE", 49, "seasonal", summary, parts, components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=[
            "1 x 6 mm red double-face satin ribbon, 45 cm (hanging loop)",
            "1 x gold metallic cord, 25 cm (ties the tag through a gift-bow loop)",
            "1 x 3 g clear gel super glue (star and collars)",
        ],
        assembly=[
            "Peel the film off both sides of the gold star and the 3 gold collar bands.",
            "Glue the star in the middle of the bow and a collar band on each of the 3 shaft bulges (small dots "
            "of gel glue on the walnut). Leave flat for 15 minutes.",
            "Thread the ribbon through the hole in the gift-bow knot and tie a 12 cm loop.",
            "Tie the tag to one of the gift-bow loops with the gold cord, and hang the key on the door handle.",
        ],
        sample_text=f"SANTA'S MAGIC KEY - FOR THE {family.upper()} HOUSE",
        personalization="FAMILY: engraved as 'FOR THE <FAMILY> HOUSE' on the tag.",
        process_notes=(
            "LITE variant of santas-key for outsourced production (see 09_Ideabook/LITE_VARIANTS.md). Price $49 "
            "(the price COSTING.md suggests; the full key's $34 cannot reach 50% at outsourced rates because "
            "the kit box, card fee and ribbon alone are ~$7). Changes: walnut 3.2 mm instead of 6.4 mm (cut rate "
            "$0.15 vs $0.25/in), 85% size, the cut-through bow filigree and the 80 in gold filigree overlay are "
            "replaced by a solid bow with one gold star; the gift-bow loops stay open; tag at 80% size. Sheets: "
            "walnut 3.2 mm (about 3 keys per 12 x 20 in sheet), gold mirror acrylic offcut, birch 3 mm offcut.\n\n"
            "## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
            "| Cut the keys, gold star and collars in bulk ahead of the season; cut + engrave the tag per order | "
            "Fabricator (e.g. Pololu) |\n| Ribbon, cord, glue | Hardware supplier |\n"
            "| Gluing, tying | Customer |\n| Family name on the tag | Andrew, until a web order form sends it |\n"),
    )
    prod._hw_cost = LITE_HW_COST
    prod._text_fit = fit
    return prod
