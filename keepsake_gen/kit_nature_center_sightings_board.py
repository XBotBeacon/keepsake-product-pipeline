"""Niche-list kit (2026-12): nature centre "SEEN THIS WEEK" wildlife sightings wall board with swap strips.

Concept: 09_Ideabook/image_queue/out/concept/nature-center-sightings-board/main.png - a landscape birch board, a
deep teal acrylic header engraved SEEN THIS WEEK across the top (a round dot near each end), and twelve walnut
species strips in two columns of six, each hung on two small birch pegs at its top corners, so staff swap strips
as sightings change. MODEL_QUEUE row 118 (build_priority_70 row 36, cluster lead group-practice-clinician-directory).

Laser parts, ONE Ponoko order (vendors {"*": "Ponoko"}):
  back     birch 3     400 x 302 board, R12 corners; 24 peg slots (3.2 x 4.2) + 2 screw holes (header ends)
  header   teal cast acrylic 3, 372 x 56 R13; header line engraved (frosted); 2 screw holes = the concept's dots
  strip_01..strip_12   walnut 3.2, 172 x 26 R3; species name engraved (dark burn); a 3.6 x 10 peg hole near
           each end. The strip hangs from the pegs: lift 5 mm and pull forward to swap it.
  peg      birch 3, 26 (24 + 2 spares): an L-shaped pin cut flat (stem 3 mm into the back slot, shank under the
           strip, head 3 x 12 mm in front of the strip that rises 1.5 mm above the strip top - the concept's peg
           ends). Glued into the back slots by the customer. Cut parts, not bought dowels: zero hand touches.
Bought (EXTRAS): 2 #8 x 1-1/4 in pan-head screws + anchors, 4 felt dots, wood-glue sachet, flat mailer + card.

Lettering: award_plaque_common.py engine (Outfit SemiBold capitals, per-glyph bold to >= 2 mm strokes, glyphs
>= 1.7 mm apart), read-only. Costs: costing.py Pololu-route rates as the Ponoko proxy, $50 Ponoko order floor;
teal acrylic has no rate, so it is added at run time with setdefault at the coloured cast acrylic 3 mm rate
($6 / sq ft, $0.15 / in); costing.py is not edited.
World / shape coordinates: mm, x across, y up (board bottom at 0); parts stand upright, wall at world y >= 0,
front toward -Y.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely.geometry import Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as AP  # noqa: E402  (read-only: lettering engine + measuring)
import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "nature-center-sightings-board"
HEADER = "SEEN THIS WEEK"
HEADERS = ["SEEN THIS WEEK", "SEEN TODAY", "RECENT SIGHTINGS", "WILDLIFE SIGHTINGS", "WHAT WE SAW",
           "ON THE TRAIL", "SEEN THIS MONTH", "SPOTTED THIS WEEK"]
SPECIES = ["BALD EAGLE", "RIVER OTTER", "BLUE HERON", "BARRED OWL", "RED FOX", "WOOD DUCK",
           "BOBCAT", "OSPREY", "BEAVER", "WILD TURKEY", "GREEN FROG", "MONARCH"]
NAME_MAX = 13
# long text: the longest header + 12 realistic 13-character names (the cap)
LONG = dict(header="WILDLIFE SIGHTINGS",
            species=["WHITETAIL DOE", "MOURNING DOVE", "WOOD THRUSHES", "COMMON MERLIN", "GOLDEN EAGLES",
                     "GRAY TREEFROG", "TREE SWALLOWS", "BLACK VULTURE", "GARTER SNAKES", "SPRING PEEPER",
                     "RED TAIL HAWK", "NORTHERN PIKE"])
PRICE = 234.0

# ------------------------------------------------------------------ materials (teal acrylic added at run time)
MB, MW = "birch_3", "walnut_3"
MT = "ncs_acrylic_teal_3"
TEAL_RATE = ("Ponoko", 6.0, 0.15, "ESTIMATE (no teal in costing.py: nearest = coloured cast acrylic 3 mm, as "
             "acrylic_green_3 / acrylic_blue_3; Pololu-route cut rate as proxy)",
             "https://www.ponoko.com/laser-cutting/acrylic")
model.MATERIALS.setdefault(MT, dict(t=3.0, label="Cast acrylic, deep teal 3 mm (Ponoko stock colour, gloss)",
                                    render="teal_photo", laser=True))
costing.RATES.setdefault(MT, TEAL_RATE)
TB, TT, TW = model.MATERIALS[MB]["t"], model.MATERIALS[MT]["t"], model.MATERIALS[MW]["t"]

# ------------------------------------------------------------------ extras (ESTIMATES)
HW_COST = 1.10          # 2 #8 x 1-1/4 in pan-head screws + 2 wall anchors 0.50, 4 felt dots 0.10, glue sachet 0.30,
                        # small zip bag for spare pegs 0.20
BOX = 3.40              # 500 x 400 rigid flat mailer + stiffener + printed assembly / placement card
EXTRAS = (round(HW_COST + BOX, 2), "2 brass #8 x 1-1/4 in pan-head screws + 2 wall anchors, 4 felt dots, wood-glue sachet, "
          "spare-peg bag, 500 x 400 rigid flat mailer + stiffener + assembly card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
FEE = PRICE * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
FAB_MAX = 0.5 * PRICE - FEE - EXTRAS[0]          # largest laser $ / unit (batch 10) that keeps 50% at $234
PONOKO_MIN = 50.0

# ------------------------------------------------------------------ layout (mm)
BW, BH, BR = 400.0, 302.0, 12.0
HW, HH, HR = 372.0, 56.0, 13.0
H_TOP = 14.0                       # header top margin
HY0 = BH - H_TOP - HH              # header bottom (264)
SCREW_DX, SCREW_D = HW / 2 - 15.0, 4.6       # screw holes through header + back (the concept's two dots)
SW, SH, SR = 172.0, 26.0, 3.0      # species strip
COL_X = (-(SW / 2 + 7.0), SW / 2 + 7.0)       # column centres (14 mm between columns)
ROW_PITCH = 36.0
ROW0_TOP = HY0 - 14.0              # top of the first strip row (218)
PEG_DX = SW / 2 - 9.0              # peg / hole centre from the strip centre
HOLE_W, HOLE_H, HOLE_TOP = 3.6, 10.0, 3.0     # strip hole; its top edge rests on the peg shank
SLOT_W, SLOT_H = 3.2, 4.2          # back slot for the peg stem (peg 3.0 x 4.0)
TXT_MARGIN = 4.0                   # engraving to the peg holes
HDR_EDGE = 8.0                     # header text to the screw-hole dots / ends
HDR_STEPS = AP.candidates(24.0, 16.0, ("wide", "cond"))    # header caps: 24 wide -> cond -> 16
STRIP_STEPS = AP.candidates(10.5, 10.0, ("cond",))  # strip caps: 10.5 cond -> 10 (floor 10 mm)
CX = BW / 2


def strip_slots():
    """[(column x, strip top y)] for the 12 strips: left column top to bottom, then right column."""
    return [(cx, ROW0_TOP - r * ROW_PITCH) for cx in COL_X for r in range(6)]


# ------------------------------------------------------------------ shapes
def back_shape():
    g = G.rrect(BW, BH, BR, 0.0, 0.0, res=16)
    cuts = []
    for cx, top in strip_slots():
        for s in (-1, 1):
            x = CX + cx + s * PEG_DX
            zt = top - HOLE_TOP                      # peg shank top = strip hole top
            cuts.append(G.rect(SLOT_W, SLOT_H, x - SLOT_W / 2, zt - SLOT_H + 0.1))
    for s in (-1, 1):
        cuts.append(G.circle(CX + s * SCREW_DX, HY0 + HH / 2, SCREW_D / 2, 24))
    return g.difference(unary_union(cuts))


def header_shape():
    g = G.rrect(HW, HH, HR, CX - HW / 2, HY0, res=16)
    holes = [G.circle(CX + s * SCREW_DX, HY0 + HH / 2, SCREW_D / 2, 24) for s in (-1, 1)]
    return g.difference(unary_union(holes))


def strip_shape(cx=0.0, top=SH):
    """Strip in board coordinates (centre x = CX + cx, top edge at `top`)."""
    x0 = CX + cx - SW / 2
    g = G.rrect(SW, SH, SR, x0, top - SH, res=8)
    holes = [G.rect(HOLE_W, HOLE_H, CX + cx + s * PEG_DX - HOLE_W / 2, top - HOLE_TOP - HOLE_H) for s in (-1, 1)]
    return g.difference(unary_union(holes))


PEG_PTS = [(0.0, -4.0), (3.0, -4.0), (3.0, -5.0), (9.8, -5.0), (9.8, 4.5), (6.8, 4.5), (6.8, 0.0), (0.0, 0.0)]


def peg_shape():
    """Peg profile (u out from the wall, v up; v = 0 is the shank top the strip hangs on). Stem u 0..3 in the
    back slot, shank u 3..6.8 under the strip (3.2 + 0.6 clearance), 1 mm shoulder on the back's front face,
    head u 6.8..9.8 rising 4.5 mm above the shank top (1.5 mm above the strip top). Head top rounded R1.45 (reads as a dowel end), other corners softened 0.4 mm."""
    head = G.rrect(3.0, 12.5, 1.45, 6.8, -8.0, res=8).intersection(G.rect(3.0, 9.5, 6.8, -5.0))   # round top only
    g = Polygon(PEG_PTS).difference(G.rect(3.2, 9.7, 6.8, -5.1)).union(head.buffer(0.01)).buffer(0)
    return g.buffer(-0.4, join_style=1).buffer(0.4, join_style=1).simplify(0.01)


# ------------------------------------------------------------------ text checks
TEXT_CHARS = re.compile(r"^[A-Z .'\-]+$")
DENY = [  # agency / organisation / brand words -> NEEDS_REVIEW (generic species names and headers only)
    r"NATIONAL", r"\bSTATE\b", r"\bCOUNTY\b", r"\bCITY\b", r"\bPARKS?\b", r"\bNPS\b", r"\bUSFWS\b", r"FISH AND WILDLIFE",
    r"FISH ?& ?WILDLIFE", r"\bDNR\b", r"\bDEC\b", r"CONSERVANCY", r"AUDUBON", r"SIERRA", r"\bWWF\b", r"\bNWF\b",
    r"SOCIETY", r"ASSOCIATION", r"\bASSOC\b", r"FOUNDATION", r"\bCLUB\b", r"COUNCIL", r"DEPARTMENT", r"\bDEPT\b",
    r"SERVICE", r"AGENCY", r"\bREFUGE\b", r"\bPRESERVE\b", r"\bFOREST\b", r"\bMUSEUM\b", r"\bZOO\b", r"AQUARIUM",
    r"UNIVERSITY", r"COLLEGE", r"SCHOOL", r"ACADEMY", r"INSTITUTE", r"\bCENTER\b", r"\bCENTRE\b",
    r"\bINC\b", r"\bLLC\b", r"\bLTD\b", r"\bCO\b", r"COMPANY", r"\bTM\b", r"SCOUTS?", r"\bYMCA\b", r"\b4 ?- ?H\b",
    r"DISNEY", r"PIXAR", r"POKEMON", r"BAMBI", r"SMOKEY", r"EAGLES\b(?=.*\b(TEAM|FC)\b)", r"\bFC\b", r"\bTEAM\b"]


def check_text(header, species):
    h = AP.norm(header)
    if h not in HEADERS:
        raise ValueError(f"header '{h}' is not one of {', '.join(HEADERS)} -> NEEDS_REVIEW")
    sp = [AP.norm(s) for s in species]
    if len(sp) != 12:
        raise ValueError(f"{len(sp)} species given, the board holds 12 -> NEEDS_REVIEW")
    for s in sp:
        if not s:
            raise ValueError("an empty species strip -> NEEDS_REVIEW")
        if len(s) > NAME_MAX or not TEXT_CHARS.match(s):
            raise ValueError(f"species '{s}' is over {NAME_MAX} characters or has an unsupported character "
                             f"(A-Z space . ' -) -> NEEDS_REVIEW")
        for pat in DENY:
            if re.search(pat, s):
                raise ValueError(f"'{s}' looks like an agency, organisation or brand name ({pat}): generic species "
                                 f"names only -> NEEDS_REVIEW")
    return h, sp


# ------------------------------------------------------------------ text layout
def header_text(h, start=0):
    room_w = 2 * (SCREW_DX - SCREW_D / 2 - HDR_EDGE)
    for c, mode in HDR_STEPS[start:]:
        w = AP.line_width(h, c, mode)
        if w <= room_w:
            g = AP.flat_line(h, c, mode, CX, HY0 + HH / 2 - c / 2)
            return g, (c, mode)
    raise ValueError(f"header '{h}' does not fit at >= {HDR_STEPS[-1][0]} mm caps -> NEEDS_REVIEW")


def strip_room():
    return 2 * (PEG_DX - HOLE_W / 2 - TXT_MARGIN)


def strip_text(s, cx, top, start=0):
    room_w = strip_room()
    for c, mode in STRIP_STEPS[start:]:
        if AP.line_width(s, c, mode) <= room_w:
            return AP.flat_line(s, c, mode, CX + cx, top - SH / 2 - c / 2), (c, mode)
    raise ValueError(f"species '{s}' does not fit the strip at >= {STRIP_STEPS[-1][0]} mm caps -> NEEDS_REVIEW")


# ------------------------------------------------------------------ parts
def _pose(y_back, x=0.0, z=0.0):
    return Pose((x, y_back, z), (90, 0, 0))     # shape (x, y) -> world (x, z); thickness toward -Y


def peg_poses():
    out = []
    for cx, top in strip_slots():
        for s in (-1, 1):
            x = CX + cx + s * PEG_DX
            zt = top - HOLE_TOP
            # shape u -> world -y (u = 0 at the wall face y = 0), v -> world z, thickness 3 mm along -x
            out.append(Pose((x + 1.5, 0.0, zt), (90, 0, -90)))
    return out


def parts_for(header=HEADER, species=SPECIES, hstart=0, sstart=0):
    h, sp = check_text(header, species)
    htxt, hcap = header_text(h, hstart)
    ps = [Part("back", MB, back_shape(), poses=[_pose(0.0)],
               note=f"Baltic birch 3 mm, {BW:.0f} x {BH:.0f} mm, R{BR:.0f}; 24 peg slots + 2 screw holes."),
          Part("header", MT, header_shape(), engrave=htxt, poses=[_pose(-TB)], engrave_render="eng_frost",
               note=f"Deep teal cast acrylic 3 mm, {HW:.0f} x {HH:.0f} R{HR:.0f}; header engraved (frosted), per order; "
                    f"2 screw holes line up with the back's.")]
    caps = dict(header=hcap, strips=[])
    for i, ((cx, top), s) in enumerate(zip(strip_slots(), sp), 1):
        t, c = strip_text(s, cx, top, sstart)
        caps["strips"].append(c)
        ps.append(Part(f"strip_{i:02d}", MW, strip_shape(cx, top), engrave=t, poses=[_pose(-TB)],
                       note=f"Walnut 3.2 species strip {SW:.0f} x {SH:.0f} R{SR:.0f}, '{s}' engraved; 2 peg holes."))
    ps.append(Part("peg", MB, peg_shape(), poses=peg_poses(), count=26,
                   note="Baltic birch 3 mm peg (24 + 2 spares): stem glued into the back slot, the strip hangs on the "
                        "shank, the head keeps it from falling forward."))
    return ps, caps


def cost_rows(parts):
    """AP.cost_rows (costing.py method) x production quantity (the 26 pegs)."""
    rows = AP.cost_rows(parts)
    for r, p in zip(rows, parts):
        q = p.qty
        r["qty"] = q
        for k in ("mat", "cut", "eng", "cut_in", "eng_sqin", "sqin"):
            r[k] *= q
    return rows


def fab(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def unit_cost(parts, n=10, price=PRICE):
    v = fab(parts)
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return max(v * n, PONOKO_MIN) / n + EXTRAS[0] + fee, v


def min_stroke(g):
    return AP.min_stroke(g)


def min_gap(g):
    return AP.min_gap(g)


def min_web(shape):
    return AP.min_web(shape)


def _steps():
    """Budget step-down order: the strips first (10.5 -> 10 mm), then the header (24 mm -> 16 mm)."""
    for ss in range(len(STRIP_STEPS)):
        yield 0, ss
    for hs in range(1, len(HDR_STEPS)):
        yield hs, len(STRIP_STEPS) - 1


def build(header=HEADER, species=SPECIES):
    """Personalised parts (personalize.py builder). Raises ValueError -> NEEDS_REVIEW: header not on the list,
    not 12 species, a name over 13 characters / bad character / agency, organisation or brand word, text that
    does not fit (header >= 16 mm, strips >= 10 mm caps), stroke / gap under 2 / 1.5 mm, or fab over the
    50%-margin budget at $234."""
    if isinstance(species, str):
        species = [s for s in re.split(r"\s*[,/;|]\s*", species) if s.strip()]
    check_text(header, species)
    for hs, ss in _steps():
        ps, caps = parts_for(header, species, hs, ss)
        v = fab(ps)
        if v <= FAB_MAX + 1e-9:
            break
    else:
        raise ValueError(f"parts cost ${v:.2f} > ${FAB_MAX:.2f} budget (50% margin at ${PRICE:.0f}) -> NEEDS_REVIEW")
    ms = min(min_stroke(p.engrave) for p in ps if p.engrave is not None)
    mg = min(min_gap(p.engrave) for p in ps if p.engrave is not None)
    if ms < AP.MIN_STROKE - 1e-6 or mg < AP.MIN_GAP - 1e-6:
        raise ValueError(f"engraving stroke {ms:.2f} mm / gap {mg:.2f} mm under 2 / 1.5 mm -> NEEDS_REVIEW")
    return ps, [], dict(caps=caps, fab=v, stroke=ms, gap=mg)


def cost_table(parts, label):
    rows = cost_rows(parts)
    c10, v = unit_cost(parts, 10)
    lo = next(p for p in range(50, 400) if (p - unit_cost(parts, 10, p)[0]) / p >= 0.5)
    return dict(label=label, fab=v, cut_in=sum(r["cut_in"] for r in rows), eng=sum(r["eng_sqin"] for r in rows),
                c10=c10, margin=(PRICE - c10) / PRICE * 100, lowest=lo, floor=v * 10 < PONOKO_MIN, rows=rows)


def strip_pack_cost(n=6, price=82.0, names=("GRAY TREEFROG",) * 6):
    """Add-on pack of n blank-to-order species strips (+ 4 spare pegs), shipped alone in a flat mailer."""
    ps = []
    for i, s in enumerate(names[:n]):
        t, _ = strip_text(AP.norm(s), 0.0, SH)
        ps.append(Part(f"strip_{i:02d}", MW, strip_shape(0.0, SH), engrave=t))
    ps.append(Part("peg", MB, peg_shape(), count=4))
    v = fab(ps)
    extras = 1.60                    # 230 x 130 rigid flat mailer + card
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    c1 = max(v, PONOKO_MIN) + extras + fee
    c10 = max(v * 10, PONOKO_MIN) / 10 + extras + fee
    return dict(fab=v, c10=c10, m10=(price - c10) / price * 100, c1=c1, m1=(price - c1) / price * 100)


def components():
    """Render-only: the 2 mounting screw heads (through the header dots) and 4 felt dots on the back."""
    zs = HY0 + HH / 2
    return [Component("wall_screws", "cyl", (4.0, 2.4), "brass",
                      [Pose((CX + s * SCREW_DX, -TB - TT - 1.2, zs), (90, 0, 0)) for s in (-1, 1)],
                      note="included: 2 #8 pan-head screws + anchors (through the header dots)"),
            Component("felt_dots", "cyl", (5.0, 1.0), "rubber",
                      [Pose((x, 0.5, z), (90, 0, 0)) for x in (30.0, BW - 30.0) for z in (30.0, BH - 30.0)],
                      note="4 felt dots on the back corners")]


@product
def nature_center_sightings_board():
    ps, comps, info = build()
    m = dict(stroke=info["stroke"], gap=info["gap"], web=min(min_web(p.shape) for p in ps))
    assert m["stroke"] >= AP.MIN_STROKE, f"stroke {m['stroke']:.2f} < 2"
    assert m["gap"] >= AP.MIN_GAP, f"gap {m['gap']:.2f} < 1.5"
    assert m["web"] >= AP.MIN_WEB, f"web {m['web']:.2f} < 2"
    d = cost_table(ps, "default")
    lp, _, linfo = build(**LONG)
    dl = cost_table(lp, "long")
    pk = strip_pack_cost()
    caps = info["caps"]
    sc = sorted(set(caps["strips"]))
    prod = Product(
        SLUG, "Nature Center Sightings Board", PRICE, "home",
        f"Wildlife sightings wall board, {BW:.0f} x {BH:.0f} mm ({BW / 25.4:.1f} x {BH / 25.4:.1f} in): a birch "
        f"back, a deep teal acrylic header engraved \"{HEADER}\" and twelve walnut species strips in two columns "
        f"of six, each hung on two birch pegs so staff swap strips as sightings change. Screws to the wall "
        f"through the two header dots.",
        ps, components=comps + components(), camera="front_3q", stand="wall", priority=2,
        hardware=["2 x brass #8 x 1-1/4 in pan-head screws + 2 wall anchors (through the header dots)",
                  "4 self-adhesive felt dots (back corners)",
                  "Wood glue sachet (~3 ml) for the 24 pegs",
                  "Small zip bag with 2 spare pegs",
                  "Printed assembly card"],
        assembly=[
            "Lay the back face up. Push a birch peg into each of the 24 slots from the front, stem first, with the "
            "head pointing up and the 1 mm shoulder against the board; a drop of glue in each slot. Let it dry 1 "
            "hour.",
            "Stick the felt dots on the back corners.",
            "Hold the header on the top of the board with its two holes over the back's two holes. Mark the wall "
            "through the holes (level), drill and fit the anchors, then screw the board and header to the wall "
            "together (the screw heads are the header's two dots). The header needs no glue.",
            "Hang each species strip: hold it level, slip its two holes over the peg heads, push it to the board "
            "and let it drop onto the pegs. To swap a strip lift it 5 mm and pull it forward.",
            "Indoor use only.",
        ],
        sample_text=f"{HEADER} / " + " / ".join(SPECIES),
        personalization=f"Header from the list ({', '.join(HEADERS)}); 12 species names, up to {NAME_MAX} characters "
                        f"each (A-Z, space . ' -). Agency, park, organisation and brand names are not engraved: "
                        f"such orders go to review. Extra 6-strip packs on request.",
    )
    prod._hw_cost = HW_COST
    prod.process_notes = (
        f"Niche list: nature centres / interpretive centres (build_priority_70 row 36; cluster lead "
        f"group-practice-clinician-directory). Price ${PRICE:.0f} (hard).\n\n"
        f"Birch 3 back {BW:.0f} x {BH:.0f}; teal cast acrylic 3 header {HW:.0f} x {HH:.0f} (header {caps['header']}); "
        f"12 walnut 3.2 strips {SW:.0f} x {SH:.0f} (caps {sc}); 26 birch 3 pegs. Engraving Outfit SemiBold capitals "
        f"(OFL); strokes {m['stroke']:.2f} mm, inner gap {m['gap']:.2f} mm, cut web {m['web']:.2f} mm.\n\n"
        f"## Vendor\nEverything on ONE Ponoko order (vendors {{\"*\": \"Ponoko\"}}).\n\n"
        f"## Cost (costing.py Pololu-route rates as the Ponoko proxy, $50 order floor)\n\n"
        f"Default: fab ${d['fab']:.2f} (cut {d['cut_in']:.1f} in, engraving {d['eng']:.2f} sq in), batch 10 "
        f"${d['c10']:.2f}, margin **{d['margin']:.1f}%**; lowest price at 50%: ${d['lowest']}. Long "
        f"({LONG['header']} + 12 x 13-character names): fab ${dl['fab']:.2f}, engraving {dl['eng']:.2f} sq in, batch "
        f"10 ${dl['c10']:.2f}, {dl['margin']:.1f}%, lowest ${dl['lowest']}. build() steps the header (24 -> 16 mm) "
        f"the strips (10.5 -> 10 mm) then the header (24 -> 16 mm) down and refuses orders over ${FAB_MAX:.2f} fab. EXTRAS = {EXTRAS}. "
        f"6-strip add-on pack $82: fab ${pk['fab']:.2f}, {pk['m10']:.1f}% in a batch of 10 packs, {pk['m1']:.1f}% "
        f"ordered alone (pays the $50 floor; ship it with a board batch). Estimates.\n\n"
        f"## Fulfilment / touch points\n"
        f"- personalize.py --csv writes the per-order header + 12 strip DXF/SVG + packing slip (agency / brand text "
        f"goes to NEEDS_REVIEW.csv). Andrew uploads the order folder to Ponoko.\n"
        f"- Ponoko: cuts the birch back + pegs, cuts + engraves the teal header and the 12 walnut strips.\n"
        f"- Packer: screws, anchors, felt dots, glue sachet, spare-peg bag, card, mailer (EXTRAS).\n"
        f"- Customer: glues 24 pegs, screws the board to the wall, hangs the strips.\n")
    return prod


if __name__ == "__main__":
    print("FAB_MAX", round(FAB_MAX, 2), "fee", round(FEE, 2))
    for lab, kw in (("default", {}), ("long", LONG)):
        pp, _, inf = build(**kw)
        d = cost_table(pp, lab)
        print(lab, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in d.items() if k != "rows"},
              inf["caps"]["header"], sorted(set(inf["caps"]["strips"])), "stroke %.2f gap %.2f" % (inf["stroke"], inf["gap"]))
        agg = {}
        for r in d["rows"]:
            k = r["part"] if not r["part"].startswith("strip") else "strips x12"
            a = agg.setdefault(k, dict(mat=0, cut_in=0, cut=0, eng_sqin=0))
            for kk in a:
                a[kk] += r[kk]
        for k, a in agg.items():
            print("   %-10s mat %.2f cut %.1fin $%.2f eng %.2f sqin" % (k, a["mat"], a["cut_in"], a["cut"], a["eng_sqin"]))
    print("webs", [(p.name, round(min_web(p.shape), 2)) for p in pp if p.name in ("back", "header", "strip_01", "peg")])
    print("pack", {k: round(v, 2) for k, v in strip_pack_cost().items()})
