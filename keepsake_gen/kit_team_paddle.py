"""Round-9 profit kit 82: oversized team signing paddle ("2026 STATE CHAMPIONS").

Concept: 09_Ideabook/concepts/round9/82-team-roster-paddle.png (round9/PROMPT.md concept 82).

ONE laser part: a 450 mm walnut 6.4 mm paddle (one smooth outline, about 47 in of cut) engraved on its
front face with a logo-free emblem (shield, soccer ball, laurel branches, ribbon banner with the title)
and a large plain area below for the players' signatures (bought paint pens included).

Emblem is drawn as our own geometry (no font glyphs for symbols); the banner text uses geom.FONTS.
Audit FIX 2026-10-30: the emblem is now a bold FILLED traced crest (art/team-paddle/crest.png), as in the concept.

Personalisation: TITLE; SPORT picks the ball ("soccer" or "none" for a plain star).
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import Part, Product
from products import product

SLUG = "team-paddle"

# ------------------------------------------------------------------ personalisation
TITLE = "2026 STATE CHAMPIONS"
SPORT = "soccer"
FONT = "sans"

# ------------------------------------------------------------------ sizes (mm)
MAT = "walnut_6"
# audit FIX 2026-10-30: whole paddle scaled to 0.9 (was 250 x 500 mm) so the filled crest's engraving and the
# solid walnut stay inside a 50% margin at $149, and it ships in the standard kit box (<= 450 mm)
BW, BL, BR = 225.0, 295.0, 27.0           # paddle body width, length, corner radius
HW_, HL, HR = 72.0, 155.0, 31.0           # handle width, length (incl. overlap), end radius
TOTAL_L = 450.0
EM_CX, EM_CY = BW / 2, 220.0              # emblem centre (shield centre)
HW_COST = 3.50                            # ESTIMATE: 2 oil paint markers (black + silver) + 4 bumper pads


def paddle_outline():
    body = G.rrect(BW, BL, BR).intersection(G.rrect(BW, 2 * BL, 58.0, 0, -BL))   # rounder shoulders
    hx = (BW - HW_) / 2
    handle = G.rrect(HW_, TOTAL_L - (BL - 20), HR, hx, BL - 20)
    f = 31.0                                       # shoulder fillets into the handle
    shoulder = G.rect(HW_ + 2 * f, f, hx - f, BL - 1).difference(
        unary_union([G.circle(hx - f, BL - 1 + f, f, 48), G.circle(hx + HW_ + f, BL - 1 + f, f, 48)]))
    return unary_union([body, handle, shoulder]).buffer(6.0).buffer(-6.0)


def ring(geom, w):
    return geom.exterior.buffer(w / 2, join_style="round")


def shield(cx, cy, w=120.0, h=138.0):
    """Heater shield: gently arched top, straight sides, curved to a bottom point."""
    hw, top, side_end, tip = w / 2, cy + h * 0.42, cy - h * 0.05, cy - h * 0.58
    pts = [(cx - hw + w * i / 30, top + 5 * math.cos(math.pi * (i / 30 - 0.5))) for i in range(31)]
    pts.append((cx + hw, side_end))
    for i in range(1, 25):                       # quadratic curve to the tip, then back up
        t = i / 24
        x = (1 - t) ** 2 * (cx + hw) + 2 * (1 - t) * t * (cx + hw) + t * t * cx
        y = (1 - t) ** 2 * side_end + 2 * (1 - t) * t * (tip + h * 0.18) + t * t * tip
        pts.append((x, y))
    right = pts[31:]
    pts += [(2 * cx - x, y) for x, y in reversed(right[:-1])]
    return Polygon(pts).buffer(0)


def soccer_ball(cx, cy, r):
    out = [G.circle(cx, cy, r + 0.6, 96).difference(G.circle(cx, cy, r - 0.6, 96))]
    pr = r * 0.33
    pent = Polygon([(cx + pr * math.cos(math.radians(90 + 72 * k)), cy + pr * math.sin(math.radians(90 + 72 * k)))
                    for k in range(5)])
    out.append(pent)
    disc = G.circle(cx, cy, r, 96)
    # classic panel pattern: centre pentagon (filled), 5 seams to a ring of junctions, each junction joined to
    # the two nearest corners of the outlined rim pentagons -> 5 hexagons round the centre
    patches, corners = [], []
    for k in range(5):
        b = math.radians(90 + 72 * k + 36)
        qc = (cx + r * 1.02 * math.cos(b), cy + r * 1.02 * math.sin(b))
        vs = [(qc[0] + r * 0.36 * math.cos(b + math.radians(180 + 72 * m)),
               qc[1] + r * 0.36 * math.sin(b + math.radians(180 + 72 * m))) for m in range(5)]
        patches.append(Polygon(vs))
        corners += [v for v in vs if math.dist(v, (cx, cy)) < r * 0.97]
    for pt in patches:
        out.append(pt.intersection(disc).boundary.buffer(0.45).intersection(disc))
    for k in range(5):
        a = math.radians(90 + 72 * k)
        p0 = (cx + pr * math.cos(a), cy + pr * math.sin(a))
        w = (cx + r * 0.6 * math.cos(a), cy + r * 0.6 * math.sin(a))
        out.append(LineString([p0, w]).buffer(0.45))
        for c in sorted(corners, key=lambda c: math.dist(c, w))[:2]:
            out.append(LineString([w, c]).buffer(0.45))
    return unary_union(out)


def laurel_branch(x0, y0, x1, y1, bulge, leaves=5, side=1):
    """Curved stem from (x0, y0) to (x1, y1) with outlined leaves on both sides."""
    pts = []
    for i in range(25):
        t = i / 24
        x = x0 + (x1 - x0) * t + side * bulge * math.sin(math.pi * t)
        y = y0 + (y1 - y0) * t
        pts.append((x, y))
    stem = LineString(pts)
    out = [stem.buffer(0.6)]
    for i in range(1, leaves + 1):
        p = stem.interpolate(i / (leaves + 0.6), normalized=True)
        q = stem.interpolate(min(i / (leaves + 0.6) + 0.02, 1), normalized=True)
        ang = math.degrees(math.atan2(q.y - p.y, q.x - p.x))
        for k in (1, -1):
            leaf = affinity.translate(G.ellipse(0, 0, 7.5, 3.0, 24), 7.0, 0)
            leaf = affinity.rotate(leaf, ang + k * 42, origin=(0, 0))
            leaf = affinity.translate(leaf, p.x, p.y)
            out.append(leaf.exterior.buffer(0.3))
    return unary_union(out)


def banner(cx, cy, w, h, title):
    band = G.rect(w, h, cx - w / 2, cy - h / 2)
    tails = []
    for s in (-1, 1):
        xe = cx + s * w / 2
        tail = Polygon([(xe - s * 10, cy - h / 2 - 6), (xe + s * 14, cy - h / 2 - 6), (xe + s * 8, cy - 3),
                        (xe + s * 14, cy + h / 2 - 6), (xe - s * 2, cy + h / 2 - 6)])
        tails.append(tail.difference(band.buffer(0.01)))
    lines = [ring(band, 0.8)] + [t.boundary.buffer(0.35) for t in tails]
    txt = G.fit_block_center(G.text(title, FONT, h * 0.42, 0, 0, "center", 0.8, max_w=w - 16), cx, cy)
    # keep the shield/laurel lines out of the band (the ribbon sits in front)
    return unary_union(lines + [txt]), band.buffer(1.5)


# ------------------------------------------------------------------ audit FIX 2026-10-30: bold filled crest
# AUDIT_3 #82: the concept sells a bold, FILLED crest (solid shield, solid-panel ball, solid laurels, ribbon
# banner). The old procedural line art (thin outlines, wireframe ball) is replaced by a traced Codex drawing
# (art/team-paddle/crest.png -> crest.json): solid black = engraved. The banner band is left plain and the
# title is set on its arc with geom.FONTS.
CREST_W = 178.0                           # crest width on the paddle (mm); art aspect 4:3
CREST_CY = 216.0                          # crest centre above the paddle's bottom edge
BAND_DY, BAND_R, BAND_H = -27.0, 316.5, 20.6   # banner centre-line (from crest centre), arc radius, inner height (at 200 mm)
TITLE_CAP = 8.4


def arc_text_top(s, font, cap, cx, cy_mid, r, tracking=0.8, max_w=None):
    """Text centred on (cx, cy_mid) following an arc of radius r whose centre lies below (convex up),
    reading left to right, glyph tops pointing away from the arc centre."""
    if max_w:
        while G.text_width(s, font, cap) + tracking * len(s) > max_w and cap > 4:
            cap *= 0.96
    widths, glyphs = [], []
    for ch in s:
        g = G.text(ch, font, cap, 0, 0, "left")
        adv = G.text_width("|" + ch + "|", font, cap) - G.text_width("||", font, cap)
        widths.append(adv + tracking)
        glyphs.append(g)
    total = sum(widths)
    oy = cy_mid - r                                  # arc centre
    rb = r - cap / 2                                 # baseline radius (cap centred on the band line)
    th = -(total / rb) / 2                           # start angle from vertical (left end, negative)
    out = []
    for g, w in zip(glyphs, widths):
        tc = th + (w / 2) / rb
        if not g.is_empty:
            gg = affinity.translate(g, -w / 2 + tracking / 2, 0)
            gg = affinity.rotate(gg, -math.degrees(tc), origin=(0, 0))
            out.append(affinity.translate(gg, cx + rb * math.sin(tc), oy + rb * math.cos(tc)))
        th += w / rb
    return unary_union(out)


def build(title=TITLE, sport=SPORT):
    from trace_art import art
    k = CREST_W / 200.0
    crest = art("team-paddle/crest", width=CREST_W, cx=EM_CX, cy=CREST_CY).buffer(0)
    if sport != "soccer":                    # plain star in place of the ball (white disc + solid star)
        disc = G.circle(EM_CX, CREST_CY + 13.0 * k, 33.0 * k, 96)
        crest = crest.difference(disc).union(disc.exterior.buffer(1.5)).union(
            G.star(EM_CX, CREST_CY + 13.0 * k, 26.0 * k, 11.0 * k))
    txt = arc_text_top(title, FONT, TITLE_CAP, EM_CX, CREST_CY + BAND_DY * k, BAND_R * k, max_w=134.0 * k)
    return dict(paddle=paddle_outline(), eng=unary_union([crest, txt]).buffer(0))


@product
def team_paddle():
    g = build()
    t = T(MAT)
    parts = [
        Part("signing_paddle", MAT, g["paddle"], engrave=g["eng"], poses=[upright(-BW / 2, 0.0, 0.0)],
             note="The whole product: walnut paddle, emblem and title engraved on the top (front) face; the plain "
                  "area below is for signatures."),
    ]
    summary = (f"Team signing paddle, {BW:.0f} x {TOTAL_L:.0f} x {t:.1f} mm (about 8-7/8 x 17-3/4 in): one walnut "
               f"paddle engraved with a bold, filled, logo-free shield, ball and laurel crest and \"{TITLE}\", with a plain "
               "area for the team's signatures.")
    prod = Product(
        SLUG, "Team Signing Paddle", 149, "sports", summary, parts,
        camera="front_3q", stand="table", lean=10.0, priority=1,
        hardware=[
            "2 x oil-based paint markers, fine tip (1 black, 1 silver), for signing",
            "4 x clear self-adhesive bumper pads 8 mm (back, keep it from sliding when leaned)",
        ],
        assembly=[
            "Wipe the paddle with a dry cloth. Stick the bumper pads on the back: two near the bottom corners, two "
            "under the shoulders.",
            "Shake the paint marker, press the tip on scrap paper until the paint flows, then let each player sign "
            "in the plain area below the emblem. Black reads best; silver on the darker grain.",
            "Let the signatures dry for 24 hours before handling. Display it leaning on a shelf or hang it from a "
            "plate hanger.",
        ],
        sample_text=TITLE,
        personalization="Title line on the banner (up to about 22 characters); sport ball (soccer, or a plain star).",
        process_notes=(
            "Price $149 is a guess (team signing paddles / boards are a team or booster-club purchase, about "
            "$99-179). One 6.4 mm walnut part, about 47 in of cut, 450 mm long (standard kit box). Test that the oil markers do not bleed on bare walnut ply "
            "(they should not on a laser-finished face); if they do, the customer seals the face with one coat "
            "of spray lacquer first.\n\n"
            "Cost ESTIMATE (COSTING.md method, batch of 10): walnut cut + material $24.55 + engraving $37.10 (filled crest + title) + markers/pads $3.50 + kit box $4 + card fee $4.62 = $73.77 per unit; at $149 that is a 50.5% margin (was 52.7% with outline art).\n\nAUDIT FIX 2026-10-30 (AUDIT_3 #82): the crest is now bold and FILLED like the concept (solid shield, ball with solid panels, solid laurel leaves, ribbon banner; traced Codex art art/team-paddle/crest.png), with the title set on the banner's arc. To pay for the filled engraving at the same $149, the paddle is scaled to 0.9 (225 x 450 mm, was 250 x 500) and now fits the standard $4 box. It is solid walnut 6.4 mm (Ponoko solid hardwood), which answers the audit's solid-walnut point; a thicker bought paddle blank was not needed.\n\nVendor split: one Ponoko order (solid walnut 6.4 mm, cut + raster engrave; Pololu has no walnut; 225 x 450 mm is inside Ponoko's 295 x 508 mm walnut limit). Markers and pads drop-ship from the hardware supplier.\n\n## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
            "| Cut and engrave the paddle (1 walnut 6.4 mm sheet type), pack flat with the marker bag | "
            "Fabricator (e.g. Pololu) |\n"
            "| Paint markers + bumper pads (pre-counted bag) | Hardware supplier, drop-shipped to the fabricator |\n"
            "| Per-order title (and sport): edit TITLE, run the generator, send the SVG | Andrew (about 3 min "
            "per order) |\n"
            "| Signatures, pads, display | Customer (the team) |\n\n"
            "Still needs Andrew's hands: the title edit. Remove it with a web order form that writes TITLE/SPORT "
            "and runs `python run_kits.py team-paddle`. No finishing by us."),
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {}
    return prod
