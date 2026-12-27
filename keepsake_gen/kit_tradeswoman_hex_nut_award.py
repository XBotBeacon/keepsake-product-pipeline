"""Niche kit (batch_58, women in the trades): Tradeswoman Hex Nut Award.

Concept: 09_Ideabook/image_queue/out/concept/tradeswoman-hex-nut-award/main.png (+ in-use.png): a walnut hex-nut
upright (flat-top regular hexagon) with a round centre opening backed by a purple acrylic ring, engraved
"TRADESWOMAN" / "OF THE YEAR" on arcs above the opening and "DANA REYES" / "2027" under it, standing in a slotted
laminated birch base.

C6 upright-trophy cluster (lead climbing-hold-comp-trophy). upright_trophy_common.py is imported READ-ONLY: the
TrophySpec carries the sizes, and its outline() (own hex points), tab(), base_layer_shape(), the lettering engine
(via its award_plaque_common reuse), the stroke / gap / web measures, the Ponoko cost method (cost_rows / fab /
unit_cost with the $50 order floor) and stability() are reused. Its build() is NOT used: that layout has no through
opening, no backing ring, sets text flat only and glues a raised icon on the FRONT; this concept has a hole in the
upright, a ring glued BEHIND it and the two title lines on arcs concentric with the opening.

Parts (all 3 mm sheet, ONE Ponoko order, vendors {"*": "Ponoko"}):
  hex_nut     walnut 3.2, 164 x 142 mm flat-top hexagon (above the base) + 44 mm tab, 68 mm round opening;
              4 text lines engraved (per order).
  ring        purple cast acrylic 3, OD 76 / ID 54 mm, glued to the back of the hex (7 mm of purple shows inside
              the opening, 4 mm glue lap behind the walnut).
  base_bottom birch 3, 132 x 48 mm R6, tab slot.
  base_top    birch 3, same, tab slot (the glued pair makes a 6 mm deep through-slot; the 5.7 mm tab
              stops 0.3 mm short of the table, the shoulders bear on the base top).
Bought: wood-glue sachet, 4 felt dots, box (EXTRAS). Customer glues the base stack, the ring and the tab.

World: base centred on the origin, bottom at z = 0, front toward -Y. Upright coords: x right (0 = hex left vertex),
y up (0 = base top / the shoulders).
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Point  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import model  # noqa: E402
import upright_trophy_common as U  # noqa: E402  (read-only reuse)
from builders import T, flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Product  # noqa: E402
from products import product  # noqa: E402
from upright_trophy_common import min_gap, min_stroke, min_web  # noqa: E402,F401

AP = U.AP
SLUG = "tradeswoman-hex-nut-award"
LINE1, LINE2, NAME, YEAR = "TRADESWOMAN", "OF THE YEAR", "DANA REYES", "2027"      # concept text (placeholder name)
LONG = dict(line1="TRADESWOMAN", line2="LIFETIME AWARD", name="DANA REYES", year="2027")   # widest lines that fit
PRICE = 65                  # hard price (coordinator 2026-12-17): default and widest text both clear 50%

# own material key (other kits' purple keys may carry a different render colour); the render key's material
# ("paint_blue_acrylic", glossy acrylic) is used only by the ring in this kit's .blend and is re-coloured purple by
# tradeswoman_hex_nut_award_blender.py (saved into the .blend, so the GLB carries the purple).
MP, MH, MB = "acrylic_purple_hx_3", "walnut_3", "birch_3"
model.MATERIALS.setdefault(MP, dict(t=3.0, label="Cast acrylic, purple 3 mm (Ponoko stock colour)",
                                    render="paint_blue_photo", laser=True))
costing.RATES.setdefault(MP, ("Ponoko", 6.0, 0.15, "ESTIMATE (as acrylic_orange_3: COSTING.md coloured cast acrylic "
                                                   "3 mm; Pololu-route cut rate as proxy)",
                              "https://www.ponoko.com/laser-cutting/acrylic"))

# ------------------------------------------------------------------ dimensions (mm)
W = 164.0                               # hex width, vertex to vertex
H = W * math.sqrt(3) / 2                # 142.0, flat to flat (above the base top)
HOLE_D = 68.0
HOLE_C = (W / 2, 68.0)                  # opening centre (3 mm under the hex centre: room for name + year)
RING_OD, RING_ID = 76.0, 54.0           # 4 mm glue lap, 7 mm of purple visible inside the opening
HEX = [(0.25, 0.0), (0.75, 0.0), (1.0, 0.5), (0.75, 1.0), (0.25, 1.0), (0.0, 0.5)]

SPEC = U.TrophySpec(SLUG, W=W, H=H, points=HEX, corner_r=2.0, MU=MH, tab_w=44.0,
                    base_L=132.0, base_D=48.0, base_R=6.0,
                    base_layers=((MB, True), (MB, True)), slot_y=0.0, dots=False,
                    price=PRICE, hw_cost=0.50, box_cost=1.90)
EXTRAS = (round(SPEC.hw_cost + SPEC.box_cost, 2),
          "wood-glue sachet, 4 felt dots, 200 x 180 x 50 kraft kit box + stiffener + placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

# text (upright coords). Title lines on arcs about one centre under the opening's top; name and year flat.
EDGE, HOLE_CLEAR, LINE_CLEAR = 4.0, 3.5, 3.0
CAP1, CAP2, CAPN, CAPY, CMIN = 10.0, 10.0, 10.0, 10.0, 10.0
R2 = 55.0                               # line-2 baseline radius
B2 = HOLE_C[1] + HOLE_D / 2 + 4.0       # line-2 baseline at the top of its arc
ARC_C = (W / 2, B2 - R2)
YEAR_BASE, NAME_BASE = 4.5, 19.4
MAX1, MAX2, MAXN = 13, 14, 16
DENY = [r"\bUNION\b", r"\bLOCAL\b", r"\bIBEW\b", r"\bIUOE\b", r"\bIUPAT\b", r"\bUBC\b", r"\bUA\b", 
        r"\bLIUNA\b", r"\bNAWIC\b", r"\bAGC\b", r"\bABC\b", r"\bNECA\b", r"\bIRONWORKERS\b", r"\bTEAMSTERS\b",
        r"BROTHERHOOD", r"SISTERHOOD", r"\bGUILD\b", r"COUNCIL", r"CHAPTER", r"ASSOCIATION", r"\bASSOC\b",
        r"FEDERATION", r"SOCIETY", r"\bINC\b", r"\bLLC\b", r"\bLTD\b", r"\bCORP", r"\bCO\b", r"COMPANY",
        r"\bCONSTRUCTION\b", r"CONTRACTING", r"CONTRACTORS", r"\bBUILDERS\b", r"\bELECTRIC\b", r"\bMECHANICAL\b",
        r"\bPLUMBING\b", r"\bSERVICES\b", r"\bGROUP\b", r"\bINDUSTRIES\b", r"\bENTERPRISES\b",
        r"UNIVERSITY", r"COLLEGE", r"INSTITUTE", r"ACADEMY", r"SCHOOL", r"\bSTATE\b", r"\bU OF\b", r"POLYTECH",
        r"\bTECH\b", r"JATC", r"\bJAC\b", r"HOME DEPOT", r"LOWES", r"SNAP.?ON", r"DEWALT", r"MILWAUKEE", r"MAKITA",
        r"CATERPILLAR", r"BECHTEL", r"SKANSKA", r"WOMEN BUILD", r"TRADESWOMEN INC"]
LINE_CHARS = re.compile(r"^[A-Z0-9 .&\-/!']+$")
NAME_CHARS = re.compile(r"^[A-Z][A-Z .'\-]*$")


# ------------------------------------------------------------------ shapes
def hole():
    return Point(*HOLE_C).buffer(HOLE_D / 2, quad_segs=48)


def ring_shape():
    c = Point(*HOLE_C)
    return c.buffer(RING_OD / 2, quad_segs=48).difference(c.buffer(RING_ID / 2, quad_segs=48)).simplify(0.02)


def hex_shape():
    """Hex outline + tab (upright coords, y = 0 at the shoulders), opening cut through."""
    return U.upright_shape(SPEC).difference(hole()).simplify(0.02)


def text_room():
    return U.outline(SPEC).buffer(-EDGE).difference(hole().buffer(HOLE_CLEAR))


def check_text(line1, line2, name, year):
    line1, line2, name, year = (AP.norm(s) for s in (line1, line2, name, year))
    if not line1:
        raise ValueError("line1 is required")
    if not name:
        raise ValueError("name is required")
    if not re.fullmatch(r"(19|20)\d\d", year or ""):
        raise ValueError(f"year '{year}' must be 4 digits (e.g. 2027) -> NEEDS_REVIEW")
    for key, s, mx, rx in (("line1", line1, MAX1, LINE_CHARS), ("line2", line2, MAX2, LINE_CHARS),
                           ("name", name, MAXN, NAME_CHARS)):
        if not s:
            continue
        if len(s) > mx or not rx.match(s):
            raise ValueError(f"{key} '{s}' is over {mx} characters or has an unsupported character -> NEEDS_REVIEW")
        for pat in DENY:
            if re.search(pat, s):
                raise ValueError(f"'{s}' looks like a union / employer / school / trade-association or brand name "
                                 f"({pat}): name and generic lines only -> NEEDS_REVIEW")
    return line1, line2, name, year


def layout_text(line1, line2, name, year, k=1.0):
    """Engraving (upright coords, y = 0 at the shoulders) and the caps used. Raises ValueError -> NEEDS_REVIEW."""
    room = text_room()
    placed, caps = [], {}

    def fit(key, s, cap, make, modes=("wide", "cond")):
        c0 = max(CMIN, round(cap * k / AP.CAP_STEP) * AP.CAP_STEP)
        for c, mode in AP.candidates(c0, CMIN, modes):
            g = make(s, c, mode)
            if room.contains(g) and all(g.distance(p) >= LINE_CLEAR for p in placed):
                placed.append(g)
                caps[key] = (c, mode)
                return c
        raise ValueError(f"{key} '{s}' does not fit the hex at >= {CMIN:.0f} mm caps -> NEEDS_REVIEW")

    if line2:
        c2 = fit("line2", line2, CAP2, lambda s, c, m: AP.arc_line(s, c, m, ARC_C[0], ARC_C[1], R2, AP.GAP),
                 ("cond",))
    else:
        c2 = -LINE_CLEAR - 0.5      # line 1 takes line 2's place when line 2 is blank
    r1 = R2 + c2 + LINE_CLEAR + 1.0
    fit("line1", line1, CAP1, lambda s, c, m: AP.arc_line(s, c, m, ARC_C[0], ARC_C[1], r1, AP.GAP), ("cond",))
    fit("year", year, CAPY, lambda s, c, m: AP.flat_line(s, c, m, W / 2, YEAR_BASE))
    fit("name", name, CAPN, lambda s, c, m: AP.flat_line(s, c, m, W / 2, NAME_BASE))
    return unary_union(placed), caps


# ------------------------------------------------------------------ build
def fab_max(price):
    return 0.5 * price - (price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - EXTRAS[0]


def build(line1=LINE1, line2=LINE2, name=NAME, year=YEAR, price=PRICE):
    """Posed parts for one order. Raises ValueError (-> NEEDS_REVIEW)."""
    line1, line2, name, year = check_text(line1, line2, name, year)
    hz = hex_shape()
    for k in (1.0, 0.95, 0.91):
        text, caps = layout_text(line1, line2, name, year, k)
        parts = _assemble(hz, text)
        v = U.fab(parts)
        if v <= fab_max(price) + 1e-9:
            break
    else:
        raise ValueError(f"parts cost ${v:.2f} > ${fab_max(price):.2f} budget (50% margin at ${price}) "
                         "-> NEEDS_REVIEW")
    ms, mg = min_stroke(text), min_gap(text)
    if ms < U.MIN_STROKE - 1e-6 or mg < U.MIN_GAP - 1e-6:
        raise ValueError(f"engraving stroke {ms:.2f} / gap {mg:.2f} mm under 2 / 1.5 mm -> NEEDS_REVIEW")
    info = dict(stroke=ms, gap=mg, caps=caps, fab=v, k=k, stability=U.stability(SPEC, parts))
    return parts, [], info


def _assemble(hz, text):
    tu, tr = T(MH), T(MP)
    d = SPEC.tab_d
    bh = SPEC.base_h
    parts = [Part("hex_nut", MH, affinity.translate(hz, 0.0, d), engrave=affinity.translate(text, 0.0, d),
                  poses=[upright(-W / 2, SPEC.slot_y + tu / 2, bh - d)],
                  note=f"Walnut 3.2 hex nut {W:.0f} x {H:.0f} mm above the base, {SPEC.tab_w:.0f} x {d:.1f} mm "
                       f"tab, {HOLE_D:.0f} mm opening. Four text lines engraved (per order).")]
    rg = ring_shape()
    x0, y0 = rg.bounds[:2]
    parts.append(Part("ring", MP, affinity.translate(rg, -x0, -y0),
                      poses=[upright(-W / 2 + x0, SPEC.slot_y + tu / 2 + tr, bh + y0)],
                      note=f"Purple cast acrylic 3 ring, OD {RING_OD:.0f} / ID {RING_ID:.0f} mm. Glue to the BACK of "
                           f"the hex, centred on the opening ({(HOLE_D - RING_ID) / 2:.0f} mm of purple shows)."))
    z = 0.0
    n = len(SPEC.base_layers)
    for j, (mat, slotted) in enumerate(SPEC.base_layers):
        g = U.base_layer_shape(SPEC, slotted)
        nm = "base_top" if j == n - 1 else ("base_bottom" if j == 0 else f"base_mid{j}")
        parts.append(Part(nm, mat, affinity.translate(g, SPEC.base_L / 2, SPEC.base_D / 2),
                          poses=[flat(-SPEC.base_L / 2, -SPEC.base_D / 2, z)],
                          note=f"Birch 3 base layer {SPEC.base_L:.0f} x {SPEC.base_D:.0f} mm"
                               + (f", {SPEC.tab_w + 0.6:.1f} x {tu + SLOT_CLEARANCE:.2f} mm tab slot" if slotted
                                  else " (solid, closes the slot)")))
        z += T(mat)
    return parts


def unit_cost(parts, n, price=PRICE):
    sp = U.TrophySpec(SLUG, price=price, hw_cost=SPEC.hw_cost, box_cost=SPEC.box_cost)
    return U.unit_cost(sp, parts, n, price)


def lowest_price(parts, ceiling=81):
    for p in range(40, ceiling + 1):
        c10, _, _ = unit_cost(parts, 10, p)
        if (p - c10) / p >= 0.5:
            return p
    return None


def measures(parts):
    up = next(p for p in parts if p.name == "hex_nut")
    return dict(stroke=min_stroke(up.engrave), gap=min_gap(up.engrave),
                web=min(min_web(p.shape) for p in parts))


# ------------------------------------------------------------------ product
@product
def tradeswoman_hex_nut_award():
    parts, comps, info = build()
    m = measures(parts)
    assert m["stroke"] >= U.MIN_STROKE, f"engraved stroke {m['stroke']:.2f} mm < 2 mm"
    assert m["gap"] >= U.MIN_GAP, f"inner gap {m['gap']:.2f} mm < 1.5 mm"
    assert m["web"] >= U.MIN_WEB, f"web {m['web']:.2f} mm < 2 mm"
    st, caps = info["stability"], info["caps"]
    tall = SPEC.base_h + H
    prod = Product(
        SLUG, "Tradeswoman Hex Nut Award", PRICE, "award",
        f"Women-in-the-trades desk award, {W:.0f} x {SPEC.base_D:.0f} x {tall:.0f} mm tall ({W / 25.4:.1f} x "
        f"{SPEC.base_D / 25.4:.1f} x {tall / 25.4:.1f} in): a walnut hex nut with a round opening backed by a purple "
        f"acrylic ring, engraved \"{LINE1}\" / \"{LINE2}\" on arcs over the opening and \"{NAME}\" / \"{YEAR}\" "
        f"under it, standing in a slotted laminated birch base.",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt dots (under the base)",
                  "Printed placement card (generic): the ring circle on the back of the hex, full size"],
        assembly=[
            "Base: stack the two slotted birch layers with the slots lined up. Dry-fit first, then glue them with a "
            "thin film kept 3 mm in from the edges and the slot. Press them together with the edges flush; push the "
            "hex tab into the slot once to line the slots up, then take it out. Wipe off any squeeze-out with a damp "
            "cloth. Leave 30 minutes under a book.",
            "Ring: lay the hex face-down on a clean cloth. Put a thin film of glue on the ring's outer 4 mm band (the "
            "part that sits behind the walnut, not the inner band that shows) and centre the ring on the opening so "
            "an even band of purple shows all round (the placement card shows the circle). Leave flat 1 hour.",
            "Push the hex tab down into the base slot (engraved side to the front) until the shoulders sit on the "
            "base. A drop of glue in the slot makes it permanent.",
            "Stick the 4 felt dots under the base corners. Indoor use only.",
        ],
        sample_text=f"{LINE1} / {LINE2} / {NAME} / {YEAR}",
        personalization=f"Two title lines on arcs (default {LINE1} / {LINE2}; line 1 max {MAX1}, line 2 max {MAX2} "
                        f"characters, e.g. APPRENTICE / OF THE YEAR, WELDER / OF THE YEAR), the recipient's name "
                        f"(max {MAXN} characters, must fit about 94 mm at 10 mm condensed caps) and the year, all in "
                        f"bold capitals ({CAP1:.0f} / {CAP2:.0f} mm caps, condensed / shrinking to {CMIN:.0f} mm). "
                        "Name and generic lines only: union, local, employer, school, trade-association or brand "
                        "names go to review, never to production.",
    )
    prod._hw_cost = SPEC.hw_cost
    c10, v, fl = unit_cost(parts, 10)
    c1, _, _ = unit_cost(parts, 1)
    rows = U.cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    cut = sum(r["cut_in"] for r in rows)
    lp, _, linfo = build(**LONG)
    cl10, vl, _ = unit_cost(lp, 10)
    leng = sum(r["eng_sqin"] for r in U.cost_rows(lp))
    lo, lol = lowest_price(parts), lowest_price(lp)
    capt = ", ".join(f"{k} {c[0]:g} mm {c[1]}" for k, c in caps.items())
    prod.process_notes = (
        f"Niche list batch_58: women-in-the-trades award. Plan price $65 = kit price (hard; ceiling $81). Tab narrowed 64 -> 44 mm and base 140 x 52 -> 132 x 48 mm so the widest text (line 2 LIFETIME AWARD) also clears 50% at $65. Price is an estimate.\n\n"
        f"Walnut 3.2 flat-top hex nut {W:.0f} x {H:.0f} mm above the base with a {HOLE_D:.0f} mm opening (centre "
        f"{HOLE_C[1]:.1f} mm up); purple cast acrylic ring OD {RING_OD:.0f} / ID {RING_ID:.0f} mm glued behind it; "
        f"3-layer birch 3 base {SPEC.base_L:.0f} x {SPEC.base_D:.0f} x {SPEC.base_h:.1f} mm with a "
        f"{SPEC.slot_depth:.1f} mm deep tab slot. Engraving Outfit SemiBold capitals (OFL): {capt}. Narrowest stroke "
        f"{m['stroke']:.2f} mm, narrowest inner gap {m['gap']:.2f} mm, narrowest cut web {m['web']:.2f} mm. Billed "
        f"engraving {eng:.2f} sq in; total cut {cut:.0f} in.\n\n"
        f"Vendor split: everything on ONE Ponoko order (walnut and purple acrylic are Ponoko-only; the birch goes "
        f"on the same order to avoid a second vendor minimum).\n\n"
        f"Stability: {st['mass_g']:.0f} g, centre of mass {st['cog_z']} mm up; tips only past {st['tip_front']} deg "
        f"forward / {st['tip_back']} deg back.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%** (floor "
        f"{'binding' if fl else 'not binding'}); single unit ${c1:.2f}. Long ({' / '.join(LONG.values())}): "
        f"fab ${vl:.2f}, engraving {leng:.2f} sq in, batch 10 ${cl10:.2f}, {(PRICE - cl10) / PRICE * 100:.1f}%. "
        f"Lowest whole-dollar price clearing 50% at batch 10: ${lo} (default), ${lol} (long). EXTRAS = {EXTRAS}.\n\n"
        f"## Fulfilment / touch points\n\n"
        f"- Fabricator (Ponoko, one order): cuts all 5 pieces (walnut hex, purple ring, 3 birch base layers), "
        f"engraves the per-order hex from personalize.py's DXF, packs flat.\n"
        f"- Hardware / box supplier: glue sachet, felt dots, kraft kit box and the generic printed placement card "
        f"(same card for every order), shipped to the fabricator or a pack-out service.\n"
        f"- Customer: glues the base stack, glues the ring behind the opening, pushes the hex into the slot.\n"
        f"- Andrew: none per order. Orders run through personalize.py --csv; union / local / employer / school / "
        f"trade-association / brand names and text that does not fit go to NEEDS_REVIEW.csv (Andrew answers the "
        f"customer). Remaining touch: getting the box + card to Ponoko's pack-out (or a kitting service) - ask "
        f"Ponoko to stock them.\n")
    return prod
