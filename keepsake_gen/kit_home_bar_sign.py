"""Profit kit (round 11, #118): walnut home-bar sign, crossed bar tools and "THE SALAZAR SPEAKEASY — EST. 2019".

FIX 2026-10-30 (AUDIT_4 #118): the 0.5 mm line tools (the spoon read as a lollipop, the strainer as a doily)
are replaced by a traced Codex drawing (art/home-bar-sign/bar_tools.png): a FILLED spoon bowl with a highlight,
a twisted handle, and a Hawthorne strainer with a bold spring coil. bar_spoon()/strainer()/crossed_tools() below
are the old procedural drawing, kept for reference. Previous version: _replaced/kit_home_bar_sign_pre_fix.py.

Concept: 09_Ideabook/concepts/round11/118-home-bar-sign.png (round11/PROMPT.md concept 118).

NO laser-cut parts. The sign is a BOUGHT solid walnut plaque 12 x 9 x 3/4 in; the fabricator engraves
the top (front) face only: a fine-line crossed bar spoon (twisted handle) and Hawthorne strainer (spring
coil) drawn as our own geometry, then NAME, KIND and the EST line.
A sawtooth hanger (customer nails it on) hangs it.

Parameters: NAME ("THE SALAZAR"), KIND ("SPEAKEASY"), YEAR ("2019"; empty string drops the EST line).
World: sign hanging on the wall plane y = PT, front face toward -Y, bottom edge at z = 0, mm.
"""
import math

from shapely import affinity
from shapely.geometry import Point
from shapely.ops import unary_union

import geom as G
import model
import r10_art as A
from builders import upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "home-bar-sign"
NAME = "THE SALAZAR"
KIND = "SPEAKEASY"
YEAR = "2019"
FONT = "serif_bold"
FONT_2 = "serif"

PW, PH, PT = 304.8, 228.6, 19.0          # 12 x 9 x 3/4 in bought plaque
LW = 0.5
ART_H, ART_CY = 95.0, 160.0           # FIX: traced crossed tools, height / centre on the plaque (mm)
BLANK_COST = 12.00   # ESTIMATE: solid walnut plaque 12 x 9 x 3/4 in, eased edges (LITE_VARIANTS: 12x12 = $14)
HW_COST = 0.50       # ESTIMATE: sawtooth hanger + nails + care card
model.MATERIALS.setdefault("walnut_plaque_12x9_blank", dict(
    t=PT, label="Solid walnut plaque 12 x 9 x 3/4 in, eased edges (bought blank; front face engraved only)",
    render="walnut", laser=False))


def bar_spoon(w=LW):
    """Bar spoon along the x axis: oval bowl at -x, twisted handle, small knob at +x (about 150 mm long)."""
    out = [A.outline(G.ellipse(-64.0, 0.0, 12.0, 7.5), w),
           A.outline(G.ellipse(-64.0, 0.0, 8.0, 4.5), w * 0.8),                      # bowl hollow highlight
           A.ln([(-52.5, 0.0), (-46.0, 0.0)], w * 1.6)]
    out += [A.ln([(-46.0, s * 1.5), (66.0, s * 1.3)], w) for s in (1, -1)]            # handle
    out += [A.ln([(x, -1.4), (x + 2.2, 1.4)], w * 0.8) for x in range(-44, 64, 4)]     # the twist
    out.append(A.outline(Point(71.0, 0.0).buffer(4.2, quad_segs=12), w))              # end knob
    return unary_union(out)


def strainer(w=LW):
    """Hawthorne strainer along the x axis: round head with a spring coil at +x, flat handle to -x."""
    cx, R = 50.0, 21.0
    out = [A.outline(Point(cx, 0).buffer(R, quad_segs=24), w),
           A.outline(Point(cx, 0).buffer(R - 6.0, quad_segs=24), w * 0.8)]
    for k in range(10):                                                                  # perforations
        a = 2 * math.pi * k / 10
        out.append(A.outline(Point(cx + 10.5 * math.cos(a), 10.5 * math.sin(a)).buffer(1.4, quad_segs=6), w * 0.7))
    coil = []
    for i in range(1441):                                                                # spring coil: small loops
        a = 2 * math.pi * i / 1440
        coil.append((cx + (R + 4.2) * math.cos(a) + 2.6 * math.cos(32 * a),
                     (R + 4.2) * math.sin(a) + 2.6 * math.sin(32 * a)))
    out.append(A.ln(coil, w * 0.8))
    out += [A.ln([(cx - R, s * 3.2), (-70.0, s * 2.6)], w) for s in (1, -1)]             # handle
    out.append(A.outline(G.rrect(14.0, 8.0, 3.5, -82.0, -4.0), w))                       # handle end
    return unary_union(out)


def crossed_tools(cx, cy, ang=38.0):
    sp = affinity.rotate(bar_spoon(), -ang, origin=(0, 0))
    st = affinity.rotate(strainer(), ang, origin=(0, 0))
    # the spoon passes in front of the strainer: break the strainer's lines where the spoon crosses
    g = st.difference(sp.buffer(1.4)).union(sp)
    return affinity.translate(g, cx, cy)


def tools_art(height=None):
    from trace_art import art
    g = art("home-bar-sign/bar_tools_clean", height=height or ART_H, cx=PW / 2, cy=ART_CY)
    return G.drop_small_holes(g, 2.0).buffer(-0.5).buffer(0.5)


def engrave(name=NAME, kind=KIND, year=YEAR):
    out = [tools_art()]
    out.append(G.text(name, FONT, 17.0, PW / 2, 78.0, "center", 1.0, max_w=PW - 50))
    out.append(G.text(kind, FONT_2, 10.0, PW / 2, 55.0, "center", 1.6, max_w=PW - 90))
    if year:
        est = G.text(f"EST. {year}", FONT_2, 6.5, PW / 2 + 9.0, 33.0, "center", 1.0)
        x0 = est.bounds[0]
        out += [est, G.rect(12.0, 0.8, x0 - 17.0, 33.0 + 3.0)]                           # the dash before EST.
    return unary_union(out)


NOTES = """Profit-designed round 11 kit. Price $89 (was $79) is a guess (personalised walnut home-bar signs retail ~$55-110).

No laser cutting: a bought walnut plaque 12 x 9 in engraved on the front face only.

FIX 2026-10-30 (AUDIT_4 #118, fidelity 3, action "redraw both tools with filled shapes and a spring coil; thicker strokes"): the tools are now a traced Codex drawing of the concept's crossed bar spoon and Hawthorne strainer, all filled engraving with >= 2 mm knock-outs: the spoon bowl is solid with a white highlight (no longer an empty "lollipop" ring), the handle shows its twist, and the strainer head carries a bold spring coil of separate loops (no longer a doily). 95 mm tall, centred over the name. (Traced from bar_tools_clean.png, a 1-px resampled copy of bar_tools.png: potrace failed on the original.)

Cost (ESTIMATE, COSTING.md method and rates, batch of 10): plaque $12.00 (ESTIMATE) + engraving (tools $15.42, text ~$9.6 at $1/sq in on each block's box) + hanger/card $0.50 + box $4 + card fee = $44.39 per kit, **50.1% margin at $89** (qty 1 the same). Old: $34.85, 55.9% at $79 with line tools; the filled tools are billed at their whole box (+$9), so $79 would make 44%.

Vendor split: neither Pololu nor Ponoko cuts anything: the bought walnut plaque goes from the blank supplier to an engraver that accepts customer blanks (trophy shop; ask Pololu first). No colour acrylic, no paint or stain.

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Plaques | Blank supplier (wholesale), shipped to the engraver in cases | |
| Engrave the front face, pack with the hanger bag, ship | Fabricator or trophy shop (must accept customer-supplied blanks) | |
| Sawtooth hanger | Hardware supplier, drop-shipped to the fabricator | |
| Per-order NAME / KIND / YEAR into the SVG | Andrew | A web order form that fills them and re-runs `python run_kits.py home-bar-sign` removes it |
| Nail the hanger on, hang | Customer (2 minutes) | |
"""


@product
def home_bar_sign(name=NAME, kind=KIND, year=YEAR):
    plaque = Part("walnut_plaque", "walnut_plaque_12x9_blank", G.rrect(PW, PH, 4.0), engrave=engrave(name, kind, year),
                  cut=False, poses=[upright(-PW / 2, PT, 0.0)],
                  note="BOUGHT walnut plaque 12 x 9 x 3/4 in: engrave the front face only (green outline = the "
                       "plaque, for alignment). Grain runs across (horizontal).")
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brass", [Pose((-20.0, PT, PH - 25.0))])]
    est = f" — EST. {year}" if year else ""
    summary = (f"Home-bar sign, {PW:.0f} x {PH:.0f} x {PT:.0f} mm (12 x 9 x 3/4 in): a bought solid walnut plaque "
               f"engraved with a bold crossed bar spoon and Hawthorne strainer and \"{name} {kind}{est}\".")
    prod = Product(
        SLUG, "Home Bar Sign", 89, "decor", summary, [plaque], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["1 x solid walnut plaque 12 x 9 x 3/4 in (bought blank), engraved",
                  "1 x sawtooth picture hanger 40 mm with 2 nails"],
        assembly=[
            "Lay the sign face down on a towel. Centre the sawtooth hanger on the back, 25 mm below the top edge, "
            "and tap in its two nails.",
            "Hang it on a nail or picture hook. Wipe with a dry cloth only.",
        ],
        sample_text=f"{name} / {kind} / — EST. {year}",
        personalization="NAME (up to ~14 characters), KIND (up to ~14, e.g. SPEAKEASY, PUB, TIKI BAR) and YEAR "
                        "(4 digits, or empty to drop the EST line).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"walnut_plaque_12x9_blank": BLANK_COST}
    prod._max_mm = PW
    return prod
