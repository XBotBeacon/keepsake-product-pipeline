"""MODEL_QUEUE row 132: gaming centre station number plate ("STATION / 07").

Concept: 09_Ideabook/image_queue/out/concept/gaming-station-hex-number-plate/main.png (+ in-use.png).
Niche row: NICHE_MARKET_LIST.md, "Gaming and LAN centres - station number plates" ($39 single, $399 12-pack,
$749 24-pack, $1,099 36-pack, estimates).

A flat-top walnut hexagon 120 x 104 mm. The two-digit station number is cut through in a heavy condensed
stencil numeral (own geometry, not a font glyph) and a purple acrylic hexagon shows through it; STATION is
engraved above. Three layers, 9.2 mm (stack revised 2026-12-24 after the final review):
  face     walnut 3.2  stencil numerals cut through (a shallow 3.2 mm well onto the purple), STATION engraved.
  glow     purple acrylic 3, full hex flush with the face: the colour in the numerals and a continuous purple
                       band round the edge, as in the concept; two hidden pockets take the screw heads.
  back     birch 3, inset 5 mm all round with two keyhole slots: the plate floats off the wall on a shadow line,
                       fixings hidden (no screw heads on the face).
STATION is drawn as our own heavy-grotesk letterforms traced to the concept (no bundled font was close).
World: hex centred on x = 0, standing on its flat bottom edge at z = 0, back face at y = 0, front toward -Y.
"""
import math
import re

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import geom as G
import model
from builders import T, upright
from model import Part, Product
from products import product

SLUG = "gaming-station-hex-number-plate"

# ------------------------------------------------------------------ output-path guard (hard rule 2026-12-24)
# run_kits/export write this kit's files into these two folders; check they resolve inside the Keepsake root.
import os  # noqa: E402
_KEEPSAKE = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
_ROOT_NC = os.path.normcase(os.path.abspath(_KEEPSAKE))
_HERE_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
for _out_dir in (os.path.join(_HERE_ROOT, "06_Production_Files", SLUG), os.path.join(_HERE_ROOT, "05_3D_Models", SLUG)):
    assert os.path.normcase(os.path.abspath(_out_dir)).startswith(_ROOT_NC + os.sep), \
        f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_out_dir}"

# ------------------------------------------------------------------ materials / fonts (registered at import)
PURPLE = "acrylic_purple_3"
model.MATERIALS.setdefault(PURPLE, dict(t=3.0, label="Cast acrylic, purple 3 mm (opaque stock colour)",
                                        render="navy", laser=True))
try:                                    # costing rate at runtime (3 mm cast-acrylic rate); costing.py unchanged
    import costing as _costing
    _costing.RATES.setdefault(PURPLE, ("Pololu", 5.0, 0.15, "ESTIMATE (3 mm cast acrylic rate; purple stock "
                                                           "colour, Ponoko if Pololu lacks it)", _costing.POL))
except Exception:                       # pragma: no cover - costing needs openpyxl only for its xlsx writer
    pass

W3, B3 = "walnut_3", "birch_3"
tw, tb, ta = T(W3), T(B3), 3.0

# ------------------------------------------------------------------ sizes (mm)
HEX_W = 120.0                         # vertex to vertex (pointy left / right, flat top / bottom)
R = HEX_W / 2
AP = R * math.sqrt(3) / 2             # apothem = half height (51.96)
HEX_H = 2 * AP                        # 103.92
CX, CY = R, AP                        # hex centre in part coordinates (part bbox starts at 0, 0)
CORNER_R = 2.0                        # softened corners (laser-cut look, no sharp points)
BACK_INSET = 5.0                      # back plate inset (wall shadow line)

LABEL = "STATION"
LABEL_CAP, LABEL_MIN, LABEL_TRACK = 12.5, 10.5, 0.75     # own heavy-grotesk letters (ART_DIRECTOR rule 14)
LABEL_BASE = CY + 25.5                # baseline (part coords)
LABEL_MAXW = 67.0                     # the numerals span (0 left edge to 7 right edge)

NUMBER = "07"
DIG_W, DIG_H = 31.0, 48.5             # numeral box
SX, SY = 11.5, 8.0                    # vertical stem / horizontal bar weights
DIG_GAP = 5.0
DIG_TOP = CY + 16.6
BRIDGE = 3.2                          # stencil bridge (walnut web holding each counter)
KEY_X, KEY_Y = 24.0, CY + 30.5        # keyhole head-hole centres (behind STATION)
KEY_HEAD, KEY_SLOT, KEY_RISE = 9.0, 4.5, 8.0

BRAND_DENY = re.compile(
    r"(XBOX|PLAYSTATION|\bPS[1-5]\b|NINTENDO|\bWII\b|STEAM|VALVE|ALIENWARE|RAZER|LOGITECH|CORSAIR|NVIDIA|GEFORCE|"
    r"RADEON|\bAMD\b|INTEL|\bASUS\b|\bROG\b|\bMSI\b|FORTNITE|VALORANT|MINECRAFT|ROBLOX|LEAGUE|OVERWATCH|HALO|"
    r"CALL OF DUTY|\bCOD\b|APEX|POKEMON|MARIO|ZELDA|SEGA|ATARI|TWITCH|DISCORD|ESL|UNIVERSITY|COLLEGE|STATE U|"
    r"INSTITUTE|ACADEMY|\bU OF\b)")


# ------------------------------------------------------------------ shapes
def hexagon(r=R, cx=CX, cy=CY, corner=CORNER_R):
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    p = Polygon(pts)
    return p.buffer(-corner, join_style="mitre").buffer(corner, quad_segs=6) if corner else p


def hex_inset(d):
    """Hex offset inward by d (straight edges move d; circumradius shrinks by d / cos 30)."""
    return hexagon(R - d / math.cos(math.radians(30)))


def _rr(x0, y0, x1, y1, r):
    r = max(0.0, min(r, (x1 - x0) / 2 - 1e-3, (y1 - y0) / 2 - 1e-3))
    return G.rrect(x1 - x0, y1 - y0, r, x0, y0, res=16) if r > 0.05 else box(x0, y0, x1, y1)


def _ring(x0, y0, x1, y1, ro=None):
    """Rounded-rect bowl: stems SX thick, bars SY thick, a stadium counter."""
    ro = (x1 - x0) * 0.40 if ro is None else ro
    outer = _rr(x0, y0, x1, y1, ro)
    ix0, ix1, iy0, iy1 = x0 + SX, x1 - SX, y0 + SY, y1 - SY
    inner = _rr(ix0, iy0, ix1, iy1, (ix1 - ix0) / 2)
    return outer.difference(inner)


def _poly(*pts):
    return Polygon(pts)


def digit(ch, w=DIG_W, h=DIG_H):
    """Heavy condensed numeral (DIN-like) in a w x h box, lower-left at 0, 0. Own geometry, no font."""
    mid = h / 2
    bx = box(0, 0, w, h)
    if ch == "0":
        g = _ring(0, 0, w, h)
    elif ch == "1":
        x0 = w - SX - 3.0
        g = unary_union([box(x0, 0, x0 + SX, h), _poly((x0 + 0.5, h), (x0 + 0.5, h - SY - 3), (2.0, h - SY - 10),
                                                       (2.0, h - 9.0))])
    elif ch == "2":
        bowl = _ring(0, h * 0.40, w, h)
        top = bowl.intersection(box(0, h * 0.70, w, h)).union(bowl.intersection(box(w / 2, h * 0.55, w, h)))
        diag = _poly((w - SX, h * 0.62), (w, h * 0.62), (w, h * 0.55), (SX * 1.05, SY), (0, SY), (0, SY + 4.0))
        g = unary_union([top, diag, box(0, 0, w, SY)])
    elif ch == "3":
        up = _ring(w * 0.06, mid - SY / 2, w, h)
        lo = _ring(0, 0, w, mid + SY / 2)
        g = unary_union([up, lo]).difference(box(-1, SY * 1.1, w * 0.06 + SX + 0.5, h - SY * 1.1))
        g = g.difference(box(-1, mid - SY, w * 0.30, mid + SY))
    elif ch == "4":
        xs = w - SX
        g = unary_union([box(xs, 0, xs + SX, h), box(0, h * 0.20, w, h * 0.20 + SY),
                         _poly((0, h * 0.20), (SX, h * 0.20), (3.0 + SX * 0.9, h), (3.0, h))])
    elif ch == "5":
        bowl = _ring(0, 0, w, h * 0.60)
        bowl = bowl.difference(box(-1, SY * 1.1, SX + 0.5, h * 0.30))
        g = unary_union([bowl, box(0, h * 0.30, SX, h), box(0, h - SY, w, h)])
    elif ch in "69":
        bowl = _ring(0, 0, w, h * 0.60)
        hook = _ring(0, h * 0.30, w, h).difference(box(SX + 0.01, h * 0.30 - 1, w + 1, h - SY))
        hook = hook.difference(box(w - 5.0, h - SY - 1, w + 1, h + 1))      # hook terminal stops short
        g = unary_union([bowl, hook])
        if ch == "9":
            g = affinity.rotate(g, 180, origin=(w / 2, h / 2))
    elif ch == "7":
        g = unary_union([box(0, h - SY, w, h),
                         _poly((w - SX * 1.25, h - SY + 0.01), (w, h - SY + 0.01), (w, h - SY - 3.0),
                               (4.0 + SX * 1.25, 0), (4.0, 0))])
    elif ch == "8":
        g = unary_union([_ring(w * 0.05, mid - SY / 2, w * 0.95, h), _ring(0, 0, w, mid + SY / 2)])
    else:
        raise ValueError(f"no numeral for {ch!r}")
    return g.intersection(bx).buffer(0)


def stencil(g):
    """Cut a vertical BRIDGE-wide web above and below every closed counter so the walnut island stays attached."""
    cuts = []
    for p in G.polys(g):
        for ring in p.interiors:
            hole = Polygon(ring)
            cx = hole.centroid.x
            minx, miny, maxx, maxy = g.bounds
            strip = box(cx - BRIDGE / 2, miny - 1, cx + BRIDGE / 2, maxy + 1)
            near = hole.buffer(0.05)
            for piece in G.polys(strip.intersection(p)):
                if piece.intersects(near):
                    cuts.append(piece.buffer(0.01))
    return g.difference(unary_union(cuts)).buffer(0) if cuts else g


def numerals(number=NUMBER):
    s = str(number).strip()
    if not re.fullmatch(r"\d{1,2}", s):
        raise ValueError(f"station number must be 1-2 digits, got {number!r}")
    n = len(s)
    total = n * DIG_W + (n - 1) * DIG_GAP
    x0 = CX - total / 2
    out = []
    for k, ch in enumerate(s):
        d = stencil(digit(ch))
        out.append(affinity.translate(d, x0 + k * (DIG_W + DIG_GAP), DIG_TOP - DIG_H))
    return unary_union(out)


# ------------------------------------------------------------------ label letterforms (own geometry)
LETTER_W = {"S": 0.74, "T": 0.71, "A": 0.86, "I": 0.21, "O": 0.86, "N": 0.80}   # traced from in-use.png
LABELS = ("STATION",)                 # fixed label; other words need more drawn letters (see BUILD_NOTES)


def _wedge(cx, cy, a0, a1, r=100.0):
    pts = [(cx, cy)] + [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
                        for a in [a0 + (a1 - a0) * k / 24 for k in range(25)]]
    return Polygon(pts)


def _ering(cx, cy, rx, ry, sx, sy):
    return G.ellipse(cx, cy, rx, ry, 96).difference(G.ellipse(cx, cy, rx - sx, ry - sy, 96))


def letter(ch, h):
    """Heavy grotesk capital traced from the concept (in-use.png), cap height h, lower-left at 0, 0."""
    S, Sb = 0.205 * h, 0.18 * h       # stems 2.6 mm, bars 2.3 mm at 12.5 mm caps (floor 1.7 mm)
    w = LETTER_W[ch] * h
    if ch == "I":
        g = box(0, 0, S, h)
    elif ch == "T":
        g = unary_union([box(0, h - Sb, w, h), box(w / 2 - S / 2, 0, w / 2 + S / 2, h)])
    elif ch == "N":
        d = S * 1.12
        g = unary_union([box(0, 0, S, h), box(w - S, 0, w, h), Polygon([(0, h), (d, h), (w, 0), (w - d, 0)])])
    elif ch == "A":
        ap, L = S * 0.80, S * 1.04
        outer = Polygon([(0, 0), (w, 0), (w / 2 + ap / 2, h), (w / 2 - ap / 2, h)])
        x1a, x1b = L, w / 2 - ap / 2 + L
        x2a, x2b = w - L, w / 2 + ap / 2 - L
        t = (x2a - x1a) / ((x1b - x1a) - (x2b - x2a))
        inner = Polygon([(x1a, 0), (x2a, 0), (x1a + (x1b - x1a) * t, h * t)]).intersection(box(0, -1, w, 0.85 * h))
        inner = inner.difference(box(0, 0.20 * h, w, 0.20 * h + Sb))
        g = outer.difference(inner)
    elif ch == "O":
        o = 0.012 * h
        g = _ering(w / 2, h / 2, w / 2, h / 2 + o, S * 1.08, Sb + o)
    elif ch == "S":
        # two stacked elliptical bowls sharing one horizontal spine; flat horizontal terminals
        hl, hu = (h + Sb) * 0.525, (h + Sb) * 0.475
        cl, cu = hl / 2, h - hu / 2
        up = _ering(w * 0.51, cu, w * 0.47, hu / 2, S * 1.02, Sb)
        lo = _ering(w / 2, cl, w / 2, hl / 2, S * 1.06, Sb)
        up = up.difference(box(w * 0.5, cu - hu / 2 - 1, w + 1, cu + 0.03 * h))       # opens lower right
        lo = lo.difference(box(-1, cl - 0.06 * h, w * 0.5, cl + hl / 2 + 1))         # opens upper left
        g = unary_union([up, lo])
    else:
        raise ValueError(f"no drawn letter for {ch!r}")
    return g.buffer(0), w


def word(s, h, track):
    out, x = [], 0.0
    for ch in s:
        g, w = letter(ch, h)
        out.append(affinity.translate(g, x, 0))
        x += w + track
    return unary_union(out), x - track


def label_engrave(label=LABEL, cap=LABEL_CAP):
    lab = str(label).strip().upper()
    if BRAND_DENY.search(lab):
        raise ValueError(f"label {lab!r} looks like a brand / institution name: needs review")
    if lab not in LABELS:
        raise ValueError(f"label must be one of {LABELS}, got {label!r}")
    c = cap
    while True:
        g, wd = word(lab, c, LABEL_TRACK)
        if wd <= LABEL_MAXW or c <= LABEL_MIN:
            break
        c -= 0.25
    if wd > LABEL_MAXW + 0.5:
        raise ValueError(f"label too long: {wd:.0f} mm > {LABEL_MAXW:.0f} mm at {c} mm caps")
    return affinity.translate(g, CX - wd / 2, LABEL_BASE), c


def front_shape(number=NUMBER):
    return hexagon().difference(numerals(number))


def keyholes(head=KEY_HEAD, slot=KEY_SLOT, rise=KEY_RISE):
    ks = []
    for sx in (-1, 1):
        x = CX + sx * KEY_X
        ks.append(unary_union([G.circle(x, KEY_Y, head / 2, 40),
                               G.rrect(slot, rise + slot, slot / 2, x - slot / 2, KEY_Y - slot / 2 + 0.01, res=10)]))
    return unary_union(ks)


def glow_shape():
    """Purple hex with two stadium pockets over the keyholes for the screw heads (hidden behind STATION)."""
    pk = []
    for sx in (-1, 1):
        x = CX + sx * KEY_X
        pk.append(G.rrect(11.0, KEY_RISE + 11.0, 5.5, x - 5.5, KEY_Y - 5.5, res=12))
    return hexagon().difference(unary_union(pk))


def back_shape():
    return hex_inset(BACK_INSET).difference(keyholes())


# ------------------------------------------------------------------ product
PROCESS_NOTES = (
    "**Tier and price (Step 0, 2026-12-24).** Price-band source: NICHE_MARKET_LIST.md, row 'Gaming and LAN centres "
    "- station number plates' ($39 single, $399 12-pack, $749 24-pack, $1,099 36-pack, estimates; the real "
    "alternatives are printed stickers and vinyl numbers). Built as the concept draws it: a 3.2 mm "
    "walnut face (shallow numeral wells), the purple acrylic flush behind it (walnut and purple 1:1 at the edge), and an inset birch keyhole back "
    "(hidden fixings). $46 single, 1.18x the band top (under the 1.5x gate); $46 is the lowest price with 52% margin at batch 3 (the Pololu 3-material minimum of $55 sets it; $39 would give 55.8% at batch 10 but 43.9% at batch 3). Retail price is an estimate.\n\n"
    "**PROPOSED tiers for Andrew (computed, not decided).** Fab $13.72 per plate at costing.py rates; packs add "
    "$0.80 per plate hardware (screws, anchors, glue share, card) and a pack box ($5 / $8 / $10); card fee 2.9% + $0.30. "
    "Each pack is costed as its own batch (the $55 minimum does not bind at 12+).\n\n"
    "| Offer | Price | Cost | Per plate | Margin | Price for 52% |\n|---|---|---|---|---|---|\n"
    "| 12-pack (batch 12) | $399 | $191.11 | $15.93 | 52.1% | $398 |\n"
    "| 24-pack (batch 24) | $749 | $378.50 | $15.77 | 49.5% | $791 |\n"
    "| 36-pack (batch 36) | $1,099 | $564.89 | $15.69 | 48.6% | $1,182 |\n"
    "| Single via Ponoko (no minimum) | $39 | $17.25 | $17.25 | 55.8% | - |\n"
    "| Single via Ponoko (no minimum) | $42 | $17.34 | $17.34 | 58.7% | - |\n"
    "| Single via Pololu (batch 3, listed) | $46 | $22.07 | $22.07 | 52.0% | $46 |\n\n"
    "The Ponoko single uses the costing.py rates as a stand-in (Ponoko quote not taken; its shipping is not "
    "included). It clears 52% on paper, so a $39-42 single is possible once a real Ponoko quote confirms it; the "
    "listed price stays $46 until Andrew decides.\n\n"
    "**Purple stock:** Ponoko 3 mm cast acrylic, Purple (opaque stock colour). The render uses an estimated "
    "swatch (albedo 0.20 / 0.042 / 0.32, reading about sRGB 108/24/119 under the studio light), not a measured "
    "one: confirm against a physical sample before launch.\n\n"
    "**Vendor split:** walnut face, purple acrylic and birch back from one laser vendor (Ponoko stocks all three; "
    "Pololu if it can source walnut and purple). Screws, anchors, glue and mailer drop-ship from a hardware "
    "supplier.\n\n"
    "**DIFFERS FROM THE CONCEPT:** an inset birch back with two keyholes is added (hidden fixings; the plate "
    "floats off the wall). "
    "Numerals and the STATION letters are our own drawn geometry (heavy condensed stencil numerals with 3.2 mm "
    "bridges on closed counters 0, 6, 8, 9; heavy grotesk capitals). No game, console or brand names or logos.\n\n"
    "## Fulfilment / touch points\n\n"
    "| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut the walnut face (numerals, STATION engraved) | Fabricator | Number from the order file |\n"
    "| Cut the purple acrylic hex and the birch keyhole back | Fabricator | Fixed files |\n"
    "| Per-order number: `python personalize.py --csv orders.csv` writes the face DXF/SVG | Automated | Bad "
    "numbers and brand words go to NEEDS_REVIEW.csv |\n"
    "| 2 screws + anchors, CA gel sachet, mailer + card | Hardware supplier, drop-shipped | |\n"
    "| Glue the three layers, hang on two screws | Customer (10 minutes + glue set) | |\n"
    "| Anything by Andrew | none | |\n")


def build(number=NUMBER, label=LABEL, slug=SLUG, price=46):
    eng, cap = label_engrave(label)
    yb = 0.0                                   # back face on the wall
    y_glow = yb - tb
    y_face = y_glow - ta
    loc = lambda y: upright(-CX, y, 0.0)
    face = Part("face", W3, front_shape(number), engrave=eng, poses=[loc(y_face)],
                note=f"Face, walnut 3.2: station number \"{number}\" cut through as stencil numerals, "
                     f"\"{label.upper()}\" engraved ({cap:.1f} mm caps, own letterforms).")
    glow = Part("purple_back", PURPLE, glow_shape(), poses=[loc(y_glow)],
                note="Purple acrylic 3 mm hex, flush with the face: shows through the numerals and as a band round "
                     "the edge; two hidden pockets take the screw heads.")
    back = Part("wall_back", B3, back_shape(), poses=[loc(yb)],
                note=f"Back, birch 3, inset {BACK_INSET:.0f} mm, two keyhole slots {2 * KEY_X:.0f} mm apart.")
    depth = tw + ta + tb
    summary = (f"Gaming station number plate, {HEX_W:.0f} x {HEX_H:.0f} x {depth:.1f} mm "
               f"({HEX_W / 25.4:.1f} x {HEX_H / 25.4:.1f} in): a walnut hexagon with the station number "
               f"\"{number}\" cut through in stencil numerals over purple acrylic, \"{label.upper()}\" engraved "
               "above, on an inset birch keyhole back. Hangs flat on two screws or stands on a shelf.")
    prod = Product(
        slug, "Gaming Station Hex Number Plate", price, "business", summary, [face, glow, back],
        components=[], camera="front_3q", stand="table", priority=1,
        hardware=[
            "2 x 4 x 25 mm pan-head screws + 2 wall anchors (keyholes)",
            "1 x CA gel sachet 3 g (face to acrylic, back to acrylic)",
            "1 x flat mailer about 150 x 130 x 25 mm + install card with a 48 mm screw-spacing template",
        ],
        assembly=[
            "Peel the protective film off both faces of the purple acrylic.",
            "Put small dots of CA gel on the back of the walnut face, on solid wood at least 3 mm from every "
            "numeral and the outer edge. Press it onto the purple hex with the edges flush all round; hold 30 s.",
            "Dot CA gel on the birch back (away from the keyholes) and centre it on the back of the purple hex "
            "with the keyhole slots pointing UP; an even 5 mm margin shows all round.",
            "Use the card template: drill two holes 48 mm apart, level, and fit the anchors. Drive the screws so "
            "the heads stand 4 mm off the wall.",
            "Hang the plate: the screw heads go through the round holes and drop into the slots; the purple "
            "pockets hide them. Or stand it on its flat edge on a shelf.",
        ],
        sample_text=f"{label} {number}",
        personalization=("Station number: 1-2 digits (0-99, e.g. 07), cut through as stencil numerals. Label: "
                         "STATION (fixed). No brand, game, console or school names."),
        process_notes=PROCESS_NOTES,
    )
    prod._cap = cap
    return prod


@product
def gaming_station_hex_number_plate():
    return build()
