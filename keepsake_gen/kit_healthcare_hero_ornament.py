"""Niche-list kit (2026-12): healthcare hero ornament, "Nurse Jenna" / "2026".

Concept: 09_Ideabook/image_queue/out/concept/healthcare-hero-ornament/main.png - a round layered ornament about
90 mm across: a walnut ring with a heartbeat line (with a heart outline in the middle) over a birch disc engraved
with the name and year, hung on a red ribbon. Niche: profession ornaments for nurses and healthcare workers,
typically US$13-25 single, also bought as unit / department sets (Nurses Week 6-12 May, Christmas).

Step 0 (cost) decided the layer stack. Drawn as in the concept (walnut ring + heartbeat in ONE walnut overlay on a
birch disc), the ring's inner circle and the birch disc's edge are two cuts of the same ~240 mm circle, and the kit
needs ~$25.5-27 for 50% (ceiling $23.75). So the same look is built from three plain pieces with no doubled cut:

  back   Walnut 3.2 mm, 86 mm disc + round hanging tab with a 6 mm ribbon hole. Its outer 5 mm shows round the
         birch as the walnut ring. Cut only.
  face   Baltic birch 3 mm, 76 mm disc, glued centred on the back. Engraved: name line, year, and (optional) a
         plain nurse's cap inside the heart. No red cross / Star of Life: the cap has a solid band, no symbol.
  beat   Walnut 3.2 mm heartbeat appliqué: two ECG strokes (2.6 mm) and a heart outline in one piece, its two ends
         trimmed to the face's 76 mm circle, so it self-locates flush with the birch edge. Cut only.
  ribbon bought red satin ribbon 3/8 in, 30 cm, pre-cut.

Overall 86 x 95 x 9.4 mm (concept ~90 mm; 4 % smaller to fit the cost budget). All three parts at Ponoko (one order, one vendor).
World: the ornament standing on a shelf, front toward -Y, mm (the concept's pose).
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
import r13_xmas_a as XA
import r14_xmas as X
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "healthcare-hero-ornament"
TITLE, NAME, CREDENTIAL, ROLE, YEAR, EMBLEM = "Nurse", "Jenna", "", "", "2026", "cap"
PRICE = 23.0
FONT = "clean_bold"            # Outfit SemiBold (OFL): the concept's bold rounded sans
BACK, FACE, BEAT = "walnut_3", "birch_3", "walnut_3"
tb, tf, tw = T(BACK), T(FACE), T(BEAT)

R_OUT = 43.0                   # 86 mm across (concept ~90; -4% to fit the cost budget)
RIM = 5.0                      # walnut ring showing round the birch
R_F = R_OUT - RIM              # birch face radius (76 mm disc)
CY = R_OUT                     # disc centre height (bottom of the ornament on the shelf, z = 0)
TAB_R, TAB_DY, HOLE_R = 6.5, 2.5, 3.0
STROKE_W = 2.6                 # heartbeat + heart outline width (walnut)
STROKE = 2.0                   # engraving rule
YB = 6.0                       # heartbeat baseline (above the disc centre)
HEART_W, HEART_CY = 35.0, YB + 8.0
NAME_KMIN = 0.8                # name line: narrowest horizontal scale (long names)
ROLE_KMIN = 0.75               # role line: narrowest horizontal scale
CLEAR = 2.5                    # text clearance to the heartbeat, the heart and the birch edge

RIBBON_COST = 0.12             # ESTIMATE: 30 cm of 3/8 in red satin ribbon from a 50 yd roll (~$6)
GLUE_COST = 0.15               # ESTIMATE: wood-glue sachet (2 ml)
PACK = 0.95                    # ESTIMATE: kraft ornament box 4 x 4.5 x 1 in + printed card
EXTRAS = (round(RIBBON_COST + GLUE_COST + PACK, 2), "red satin ribbon 30 cm, wood-glue sachet, kraft ornament box + card")


# ------------------------------------------------------------------ measuring
def min_stroke(g, lo=0.5, hi=4.0):
    """Thinnest engraved stroke (mm): widest morphological opening that wipes out no stroke (same method and
    calibration as the dealer-keytag / coin-plaque kits: a 2.0 mm bar reads 2.0)."""
    for _ in range(25):
        w = (lo + hi) / 2
        o = g.buffer(-w / 2, quad_segs=16).buffer(w / 2, quad_segs=16)
        if g.difference(o).buffer(-0.35).area < 0.3:
            lo = w
        else:
            hi = w
    return lo


# ------------------------------------------------------------------ shapes (disc centre at (0, CY))
def back_shape():
    disc = G.circle(0, CY, R_OUT, 180)
    ty = CY + R_OUT + TAB_DY
    tab = unary_union([G.circle(0, ty, TAB_R, 72), G.rect(TAB_R * 1.6, 8.0, -TAB_R * 0.8, CY + R_OUT - 6.0)])
    g = unary_union([disc, tab]).buffer(1.5, quad_segs=8).buffer(-1.5, quad_segs=8)   # fillet the tab's neck
    return g.difference(G.circle(0, ty, HOLE_R, 40)), (0.0, ty)


def face_shape():
    return G.circle(0, CY, R_F, 180)


def _heart():
    return G.heart(0, CY + HEART_CY, HEART_W)


def beat_shape():
    """ECG line in two halves either side of the heart outline, one piece. Each half: flat run from the rim,
    a small dip, the tall R spike, the deep S dip, back to the baseline, then into the heart's side."""
    y = CY + YB
    left = [(-R_F - 3, y), (-30.0, y), (-28.0, y - 3.0), (-24.5, y + 16.0), (-21.0, y - 5.5), (-17.5, y), (-4.0, y)]
    right = [(-x, yy) for x, yy in left][::-1]
    lines = [XA.stroke(left, STROKE_W), XA.stroke(right, STROKE_W)]
    H = _heart()
    hole = H.buffer(-STROKE_W, quad_segs=8)
    g = unary_union(lines + [H]).difference(hole).intersection(G.circle(0, CY, R_F, 180))
    g = g.buffer(0.5, quad_segs=6).buffer(-0.5, quad_segs=6)          # soften the inside corners
    g = G.drop_small_holes(g, 4.0)
    return g.simplify(0.02).buffer(0)


def nurse_cap(cx, cy, w=14.6, h=9.0):
    """Plain nurse's cap (no cross), as in the concept: a crown that flares out to a wide curved top, outlined
    with a 2.1 mm stroke, over a solid 2.8 mm band at its narrower foot."""
    hw = w / 2
    top = [(hw * math.cos(math.radians(a)), h - 1.8 + 1.8 * math.sin(math.radians(a))) for a in range(0, 181, 10)]
    bot = [(x, 0.9 * (x / (hw * 0.74)) ** 2) for x in (-hw * 0.74 + i * hw * 0.74 / 6 for i in range(13))]
    P = Polygon(bot + top).buffer(0)
    P = P.buffer(0.8, quad_segs=6).buffer(-0.8, quad_segs=6)
    crown = P.difference(P.buffer(-2.1, quad_segs=8))
    band = P.intersection(box(-hw - 1, -1, hw + 1, 2.8))
    g = unary_union([crown, band])
    minx, miny, maxx, maxy = g.bounds
    return affinity.translate(g, cx - (minx + maxx) / 2, cy - (miny + maxy) / 2)


# ------------------------------------------------------------------ text
def name_line(title=TITLE, name=NAME, credential=CREDENTIAL):
    """'Nurse Jenna', 'Dr. Patel', 'Jenna, RN', 'Nurse Jenna, LPN'."""
    s = " ".join(x.strip() for x in (title or "", name or "") if x and x.strip())
    if credential and credential.strip():
        s += ", " + credential.strip()
    return s


def _chord(y_lo, y_hi):
    """Usable width of the birch disc between heights y_lo..y_hi (relative to the centre), CLEAR from the edge."""
    yy = max(abs(y_lo), abs(y_hi))
    r = R_F - CLEAR - 0.5
    return 2 * math.sqrt(max(r * r - yy * yy, 0.0))


def _line(s, cap, base, kmin=1.0):
    """Bold line centred at height `base` (relative to the centre), fitted to the chord at its height: first
    condensed (horizontal scale down to `kmin`, role line only), then shrunk, never below 6 mm caps; strokes
    thickened to >= 2 mm after any condensing. Returns (geometry, cap mm, horizontal scale)."""
    max_w = _chord(base - 2.0, base + cap)
    w = G.text_width(s, FONT, cap) + 0.6 * max(len(s) - 1, 0)
    k = max(kmin, min(1.0, max_w / w)) if w else 1.0
    f = min(1.0, max_w / (w * k)) if w else 1.0
    capm = cap * f
    if capm < 6.0 - 1e-6:
        raise ValueError(f"'{s}' would be {capm:.1f} mm caps (< 6 mm) in its {max_w:.0f} mm line")
    g = XA.bold_text(s, FONT, capm, 0.0, CY + base, "center", 0.0, stroke=STROKE)
    if k < 1.0:
        g = affinity.scale(g, k, 1.0, origin=(0.0, CY + base))
    ms = min_stroke(g)
    if ms < STROKE - 0.02:
        g = g.buffer((STROKE - ms) / 2 + 0.02, quad_segs=4)
    return g, capm, k


def _fits(s, cap, base, kmin):
    max_w = _chord(base - 2.0, base + cap)
    w = G.text_width(s, FONT, cap) + 0.6 * max(len(s) - 1, 0)
    return w * kmin * 6.0 / cap <= max_w + 1e-6


def engraving(title=TITLE, name=NAME, credential=CREDENTIAL, role=ROLE, year=YEAR, emblem=EMBLEM):
    """Name line, optional role line, year; optional cap inside the heart. Each line is its own billed box when
    the gaps allow (> 4 mm). Raises if any line would be < 6 mm caps or touches the walnut heartbeat."""
    s1 = name_line(title, name, credential)
    if not s1:
        raise ValueError("empty name line")
    role = (role or "").strip()
    year = (year or "").strip()
    cred = (credential or "").strip()
    if cred and not role and not _fits(s1, 7.0, -13.0, NAME_KMIN):
        # too long for one line: the credential drops to a line of its own ("Nurse Christopher" / "LPN")
        s1, role = name_line(title, name, ""), cred
    if role:          # three lines; name and role lines may be condensed (75-80 %) before they shrink
        specs = [(s1, 6.5, -11.5, NAME_KMIN), (role, 6.0, -20.5, ROLE_KMIN), (year, 6.5, -30.0, 1.0)]
    else:
        specs = [(s1, 7.0, -13.0, NAME_KMIN), (year, 8.0, -26.5, 1.0)]
    geoms, caps = [], {}
    for s, cap, base, kmin in specs:
        if not s:
            continue
        g, c, _ = _line(s, cap, base, kmin)
        geoms.append(g)
        caps[s] = c
    if (emblem or "cap").lower() == "cap":
        geoms.append(nurse_cap(0.0, CY + HEART_CY))
    eng = unary_union(geoms)
    # layout checks: inside the birch with CLEAR, clear of the walnut heartbeat appliqué
    if not G.circle(0, CY, R_F - CLEAR, 180).contains(eng):
        raise ValueError("engraving comes within 2.5 mm of the birch edge")
    beat = beat_shape()
    text_only = unary_union(geoms[:-1] if (emblem or "cap").lower() == "cap" else geoms)
    if text_only.distance(beat) < CLEAR - 1e-6:
        raise ValueError("text comes within 2.5 mm of the walnut heartbeat")
    if (emblem or "cap").lower() == "cap":
        hole = _heart().buffer(-STROKE_W, quad_segs=8).buffer(-1.0, quad_segs=8)
        if geoms[-1].difference(hole).area > 0.05:
            raise ValueError("cap does not sit inside the heart opening")
    return eng, caps


# ------------------------------------------------------------------ parts
def parts(title=TITLE, name=NAME, credential=CREDENTIAL, role=ROLE, year=YEAR, emblem=EMBLEM):
    eng, caps = engraving(title, name, credential, role, year, emblem)
    up = (90, 0, 0)
    bshape, _ = back_shape()
    back = Part("back", BACK, bshape, poses=[Pose((0.0, tb, 0.0), up)],
                note="Walnut 3.2 mm back disc, 86 mm, with the hanging tab and 6 mm ribbon hole. Its outer 5 mm "
                     "is the walnut ring round the birch face. Cut only.")
    face = Part("face", FACE, face_shape(), engrave=eng, poses=[Pose((0.0, 0.0, 0.0), up)],
                note="Birch 3 mm face disc, 76 mm: name line, year and the cap (inside the heart) engraved.")
    beat = Part("beat", BEAT, beat_shape(), poses=[Pose((0.0, -tf, 0.0), up)],
                note="Walnut 3.2 mm heartbeat appliqué: ECG line + heart outline in one piece, ends flush with "
                     "the face's edge. Cut only.")
    return [back, face, beat], caps


def build(title=TITLE, name=NAME, credential=CREDENTIAL, role=ROLE, year=YEAR, emblem=EMBLEM):
    """Per-order builder (personalize.py): returns the three parts; only the face changes per order."""
    ps, _ = parts(title, name, credential, role, year, emblem)
    return ps


def ribbon():
    """3/8 in ribbon: both legs rise from the hole (one in front of the tab, one behind) and lean together."""
    _, (hx, hy) = back_shape()
    top = hy + HOLE_R - 0.6
    zt = top + 30.0
    mat = "velvet"
    return [
        X.stick("ribbon_front", (hx, -0.5, top), (hx - 1.0, tb / 2 - 0.4, zt), 9.5, 0.6, mat),
        X.stick("ribbon_back", (hx, tb + 0.5, top), (hx - 1.0, tb / 2 + 0.4, zt), 9.5, 0.6, mat),
        Component("ribbon_thru", "box", (9.5, tb + 1.6, 0.8), mat, [Pose((hx - 4.75, -0.8, top - 0.4))]),
    ]


HEAD = """Niche-list kit (2026-12): healthcare hero ornament for nurses and other healthcare workers (niche list: profession ornaments, US$13-25 single; unit and department sets). Concept: `09_Ideabook/image_queue/out/concept/healthcare-hero-ornament/main.png`.

Design: three plain pieces. An 86 mm walnut back disc with the hanging tab; a 76 mm birch face disc glued centred on it, so a 5 mm walnut ring shows all round; and a walnut heartbeat appliqué (ECG line + heart outline, one piece) glued on the birch with its two ends flush with the birch edge. The concept draws the ring and the heartbeat as one walnut overlay on a birch disc; that version cuts the same ~240 mm circle twice (the ring's inner edge and the birch disc's edge) and needs ~$25.5 (86 mm) to ~$27 (90 mm) for 50%, over the $23.75 ceiling (niche median $19 + 25%). The disc is 86 mm (concept ~90) for the same reason. This stack has no doubled cut, keeps the look (walnut ring, walnut heartbeat and heart over birch), and the appliqué locates itself on the disc. Engraving: the name line and the year in a bold rounded sans (Outfit SemiBold, strokes >= 2 mm, caps >= 6 mm) and a plain nurse's cap inside the heart. No medical insignia: no red cross, no Star of Life, no caduceus; the cap has a solid band and no symbol, and it can be left off (emblem = none) for doctors, therapists and other roles.

All shapes are exact geometry drawn here (ECG polyline, parametric heart, cap); no traced art.

**Vendor split.** All three parts at **Ponoko** (walnut 3.2 mm and Baltic birch 3 mm, cut + engrave; one order, one vendor). Pololu is closed to new laser projects through the end of 2026; `costing.py` has no Ponoko route, so its figures use the Pololu-route rates as the Ponoko proxy (walnut at the hardwood ESTIMATE rate). Ponoko's $50 per-order floor: the kit's laser cost is $9.22 a unit, so a batch of 10 is $92 and the floor does not bind at 10 (it binds at 5 units or fewer). Ribbon and glue sachets drop-shipped to Ponoko or the packer.

Personalisation: TITLE (optional: Nurse, Dr., ...), NAME, CREDENTIAL (optional: RN, LPN, CNA, MD, RRT, ...) make the name line ("Nurse Jenna", "Dr. Patel", "Jenna, RN"); optional ROLE line ("Respiratory Therapist", "ICU Nurse"; it adds ~1 sq in of engraving); YEAR; EMBLEM cap / none. The builder raises (order -> NEEDS_REVIEW) if any line would fall below 6 mm caps or touch the walnut.

Bulk: unit / department 10-pack at $219 ($21.90 each; one carton, a kraft sleeve per ornament, one card fee: ~50.7% at the costing.py rates) and 25-pack at $539 (~50.5%), each ornament with its own name. The role line and long names (3 lines) add $0.5-1.4 of engraving per piece: price the role line as a +$2 option."""

TOUCH = [
    ("Cut the walnut backs + heartbeat appliqués; cut + engrave the birch faces", "Fabricator (Ponoko)",
     "Comes off the laser finished; no sanding or finish"),
    ("Pack: back + face + appliqué + ribbon + glue sachet + card in a kraft box (10-pack: sleeves in one carton)",
     "Ponoko (or a pack-out service)", "One kit per box"),
    ("Ribbon (pre-cut 30 cm) and glue sachets", "Hardware supplier, drop-shipped to the packer", "Stock items"),
    ("Per-order text -> face file", "personalize.py (automatic)",
     "`python personalize.py --csv orders.csv`; failed or risky orders go to NEEDS_REVIEW.csv"),
    ("Glue face on back, appliqué on face, thread the ribbon", "Customer", "5 minutes + 30 minutes under a book"),
]


@product
def healthcare_hero_ornament():
    ps, caps = parts()
    b = ps[0].shape.bounds
    H = b[3] - b[1]
    prod = Product(
        SLUG, "Healthcare Hero Ornament", PRICE, "christmas",
        f"Ornament, 86 x {H:.0f} x {tb + tf + tw:.1f} mm (3.4 x {H / 25.4:.1f} in): a walnut disc with a birch face "
        f"(5 mm walnut ring showing), a walnut heartbeat line and heart outline on the birch, a nurse's cap in the "
        f"heart, and \"{name_line()}\" / \"{YEAR}\" engraved, on a red ribbon. 3 laser parts, glued by the customer.",
        ps, components=ribbon(), camera="front_3q", stand="table", priority=1,
        hardware=["1 x 30 cm red satin ribbon 3/8 in (10 mm), pre-cut (bought by the roll), per ornament",
                  "1 x wood-glue sachet, ~2 ml (Titebond II or similar)"],
        assembly=[
            "Lay the walnut back disc flat, tab at the top. Spread a thin layer of glue on the back of the birch face "
            "disc, keeping 5 mm clear of its edge.",
            "Place the birch disc on the walnut disc so an even walnut ring (about 5 mm) shows all round, with the "
            "engraved name upright and the tab at 12 o'clock. Press for a minute.",
            "Put small dots of glue on the back of the walnut heartbeat piece. Lay it on the birch so the heart sits "
            "round the engraved cap and both ends of the line meet the edge of the birch disc. Press, wipe any "
            "squeeze-out with a damp cloth, and leave it flat under a book for 30 minutes.",
            "Fold the ribbon in half, push the fold through the hole in the tab from the front, pass the ends "
            "through the fold and pull snug. Tie the ends in a knot or a bow about 8 cm up.",
            "Hang it on the tree, a badge-reel hook or a locker, or stand it on a shelf.",
        ],
        sample_text=f"{name_line()} / {YEAR}",
        personalization="TITLE (optional), NAME, CREDENTIAL (optional) -> name line; optional ROLE line; YEAR; "
                        "EMBLEM cap or none. 10-packs carry a different name per ornament.",
    )
    prod._hw_cost = RIBBON_COST + GLUE_COST
    prod._text_fit = min(caps.values()) / 7.5
    return XA.finish(prod, PRICE, HEAD, TOUCH, box=PACK,
                     market="the niche list gives US$13-25 for nurse / healthcare ornaments (median $19); "
                            "build_priority_43 estimated $20",
                     hw_note="(ribbon + glue sachet) ")
