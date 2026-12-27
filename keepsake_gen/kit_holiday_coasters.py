"""Advanced flat-pack kit: corporate holiday coaster set (4 walnut coasters, frosted snowflake inlays, holder).

Concept: 09_Ideabook/concepts/round8/74-holiday-coasters.png (round8/PROMPT.md concept 74).

A B2B bulk gift. Built CHEAP on purpose (the 2026-10-24 manufacturing plan found laser-built, stacked
coaster sets lose money):
  - each coaster is ONE 6.4 mm walnut layer with a through-cut snowflake; a 6 mm white-frost acrylic
    snowflake presses into it flush with the top, and a bought-in 3 in self-adhesive cork pad on the back
    closes the hole underneath (no stacked layers, no glue);
  - the holder is two parts: a base with 4 coaster slots and an engraved front panel with 2 tabs;
  - coasters, bases and snowflakes are nested tightly on full 305 x 508 mm sheets (nest/ folder), and only
    the front panel changes per company, so everything else is cut in volume ahead of orders.
Engraving is on the front panel's top face only: "HAPPY HOLIDAYS FROM / DESERT PEAK REALTY".

Coordinates: world X right, -Y toward the viewer (front), Z up, mm. Upright parts use Pose(rot=(90,0,0)):
local x -> world x, local y -> world z, the top face (local +z) faces the viewer.

Batch (many companies):
    python kit_holiday_coasters.py --csv companies.csv [--name dec-2026]
writes, into 06_Production_Files/holiday-coasters/batch/<name>/, one engraved front-panel file per company
(.svg + .dxf), ready-to-cut nested sheets of all front panels, and batch_manifest.csv with sheet counts,
hardware totals and a tier-priced quote per company. CSV columns: company (required), quantity (sets,
default 1), greeting (optional, default "HAPPY HOLIDAYS FROM"), order_id (optional, used in file names).
"""
import csv
import math
import os

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "holiday-coasters"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PDIR = os.path.join(ROOT, "06_Production_Files", SLUG)

# ------------------------------------------------------------------ material (added at import, existing render key)
MATERIALS.setdefault("acrylic_frost_white_6", dict(
    t=6.0, label='Cast acrylic, white frost 6 mm (1/4")',
    render="cream", laser=True))

# ------------------------------------------------------------------ personalisation
GREETING = "HAPPY HOLIDAYS FROM"
COMPANY = "DESERT PEAK REALTY"
FONT = "serif_book"            # geom.FONTS key; never a font file directly
SMALL_CAP = 0.82               # small-cap height relative to each word's initial (classic engraved caps)

# ------------------------------------------------------------------ dimensions (mm)
SHEET_W, SHEET_L, SHEET_MARGIN, NEST_GAP = 305.0, 508.0, 8.0, 3.0
tW = T("walnut_6")             # 6.4
tA = T("acrylic_frost_white_6")  # 6.0
C = SLOT_CLEARANCE
R = 47.0                       # coaster radius (94 mm = 3.7 in; 3 across a 305 mm sheet)
SNOW_R = 30.0                  # snowflake tip radius (60 mm across)
ARM_W, BRANCH_W = 5.0, 4.2     # acrylic widths; all >= 4 mm so the frost acrylic survives handling
BRANCH_AT, BRANCH_L, BRANCH_ANG = 0.60, 0.26, 50.0   # branch root / length (fractions of SNOW_R), angle off the arm
FILLET = 0.8                   # rounds the inner corners (walnut points) and the snowflake tips
INLAY_FIT = 0.0                # +mm per side on the acrylic (press-fit interference); tune after the test cut
CORK_D, CORK_T = 76.2, 1.6     # 3 in x 1/16 in self-adhesive cork circle (stays above the base slots)

HOLD_W = 104.0                 # holder width (coasters + 5 mm each side)
FRONT_H = 31.0                 # front panel height above the base (low, so the snowflakes show)
S = tW + C                     # slot width (coaster / front tab)
FRONT_M, WEB, BACK_M = 6.0, 6.0, 7.0
N_COASTERS = 4
N_SLOTS = N_COASTERS + 1        # 5 identical slots: the front panel stands in the first one
HOLD_D = FRONT_M + N_SLOTS * S + (N_SLOTS - 1) * WEB + BACK_M
CHORD = 2 * math.sqrt(R * R - (R - tW) ** 2)    # coaster width at the base top when it stands on the table
SLOT_L = CHORD + 0.6
TAB_W = SLOT_L - C              # the front panel's single tab fills a coaster slot

# cost inputs, copied from costing.py RATES (2026-10-24). All ESTIMATE except where costing.py says VERIFIED.
RATE = {"walnut_6": (10.0, 0.25), "acrylic_frost_white_6": (10.0, 0.25)}   # $/sq ft, $/linear in
ENGRAVE_PER_SQIN = 1.00
SHEET_SQFT = SHEET_W * SHEET_L / 92903.04
CORK_EACH = 0.15               # 3 in cork circles, about $15 per 100 (ESTIMATE)
BOX_EACH = 2.50                # kraft gift box + belly band (ESTIMATE)
PACK_LABOUR = 1.50             # fabricator packing a set (ESTIMATE)
TIERS = [  # (min sets, $ per set) - see README "Quantity pricing"
    (1, 69.0), (12, 64.0), (25, 60.0), (50, 56.0), (100, 53.0), (250, 50.0)]
WHATIF_RATES = (0.15, 0.12, 0.10)   # $/in what-ifs shown next to the costing.py estimate
PROOF_FEE, PROOF_FEE_WAIVED_AT = 25.0, 50


def usable():
    return SHEET_W - 2 * SHEET_MARGIN, SHEET_L - 2 * SHEET_MARGIN


def fits_sheet(g):
    minx, miny, maxx, maxy = g.bounds
    a, b = sorted((maxx - minx, maxy - miny))
    uw, ul = usable()
    return a <= uw and b <= ul


# ------------------------------------------------------------------ snowflake (own geometry, no glyphs)
def snowflake(r=SNOW_R, grow=0.0, branches=True):
    """Six-arm snowflake centred on the origin, one arm pointing up. Low cut length on purpose:
    one short branch pair per arm, near the tip."""
    L = r - ARM_W / 2
    arm = [LineString([(0, 0), (0, L)]).buffer(ARM_W / 2, quad_segs=6)]
    s, b = BRANCH_AT * r, BRANCH_L * r            # branch root, branch length
    for sx in ((-1, 1) if branches else ()):
        a = math.radians(BRANCH_ANG)
        arm.append(LineString([(0, s), (sx * b * math.sin(a), s + b * math.cos(a))])
                   .buffer(BRANCH_W / 2, quad_segs=6))
    arm = unary_union(arm)
    flake = unary_union([affinity.rotate(arm, 60 * k, origin=(0, 0)) for k in range(6)]
                        + [Polygon([(8.5 * math.cos(math.radians(30 + 60 * k)),
                                     8.5 * math.sin(math.radians(30 + 60 * k))) for k in range(6)])])
    flake = flake.buffer(FILLET, join_style="round").buffer(-FILLET, join_style="round")   # round inner corners
    flake = flake.buffer(-0.4).buffer(0.4)                                                  # soften tips
    if grow:
        flake = flake.buffer(grow, join_style="mitre")
    return flake.simplify(0.02)


# ------------------------------------------------------------------ text
def small_caps(s, font, cap, ratio=SMALL_CAP, tracking=0.5):
    """Each word's first letter at full cap height, the rest at cap*ratio; baseline 0, left at 0."""
    out, x, first = [], 0.0, True
    for ch in s:
        if ch == " ":
            x += G._glyph_geom(font, " ")[1] * cap / G._cap_height(font) * 0.95
            first = True
            continue
        c = cap if first else cap * ratio
        first = False
        g = G.text(ch, font, c, x, 0.0, "left")
        if not g.is_empty:
            out.append(g)
        x += G._glyph_geom(font, ch)[1] * c / G._cap_height(font) + tracking
    return unary_union(out)


def _fit(g, max_w):
    minx, _, maxx, _ = g.bounds
    k = min(1.0, max_w / (maxx - minx))
    return affinity.scale(g, k, k, origin=(0, 0)), k


def _split(words):
    best, cut = None, 1
    for i in range(1, len(words)):
        d = abs(len(" ".join(words[:i])) - len(" ".join(words[i:])))
        if best is None or d < best:
            best, cut = d, i
    return [" ".join(words[:cut]), " ".join(words[cut:])]


def engraving(greeting, company):
    """Greeting + company in small caps, centred on the front panel (front view: x centred, z up).
    A long company name goes onto two lines. Returns (geometry, smallest fit factor, line list)."""
    max_w = HOLD_W - 14.0
    greeting, company = greeting.upper().strip(), company.upper().strip()
    g_cap, c_cap = 5.4, 6.1
    lines = [(greeting, g_cap), (company, c_cap)]
    test, k = _fit(small_caps(company, FONT, c_cap), max_w)
    if k < 0.80 and len(company.split()) > 1:
        lines = [(greeting, 5.6)] + [(t, 6.2) for t in _split(company.split())]
    raw = [(small_caps(txt, FONT, cap), cap) for txt, cap in lines]
    ks = [_fit(g, max_w)[1] for g, _ in raw]
    k_co = min(ks[1:])                        # company lines share one scale so a wrapped name looks even
    fits = [ks[0]] + [k_co] * (len(ks) - 1)
    geoms = [(affinity.scale(g, k, k, origin=(0, 0)), cap * k) for (g, cap), k in zip(raw, fits)]
    gap = 4.2 if len(lines) == 2 else 3.2
    block_h = sum(c for _, c in geoms) + gap * (len(geoms) - 1)
    mid = tW + FRONT_H / 2
    top = mid + block_h / 2
    out, y = [], top
    for g, cap in geoms:
        y -= cap
        minx, _, maxx, _ = g.bounds
        out.append(affinity.translate(g, -(minx + maxx) / 2, y))
        y -= gap
    return unary_union(out), min(fits), [t for t, _ in lines]


# ------------------------------------------------------------------ parts
def coaster_shape():
    return G.circle(0.0, 0.0, R, 96).difference(snowflake())


def inlay_shape():
    return snowflake(grow=INLAY_FIT)


def base_shape():
    """Flat base, local x centred, local y = depth from the front edge (0) to the back (HOLD_D)."""
    b = G.rrect(HOLD_W, HOLD_D, 4.0, -HOLD_W / 2, 0.0)
    cuts = [G.rrect(SLOT_L, S, 1.0, -SLOT_L / 2, slot_y(k)) for k in range(N_SLOTS)]
    return b.difference(unary_union(cuts))


def slot_y(k):
    """Front edge (local y) of slot k (0 = front panel, 1-4 = coasters)."""
    return FRONT_M + k * (S + WEB)


def front_shape():
    body = G.rrect(HOLD_W, FRONT_H, 3.0, -HOLD_W / 2, tW)
    tab = G.rect(TAB_W, tW + 0.6, -TAB_W / 2, 0.0)
    return unary_union([body, tab]).buffer(0)


def build(greeting=GREETING, company=COMPANY, slug=SLUG):
    eng, fit, lines = engraving(greeting, company)
    front = front_shape()
    body = G.rrect(HOLD_W, FRONT_H, 3.0, -HOLD_W / 2, tW)
    if not eng.within(body.buffer(-3.0)):
        raise RuntimeError("engraving runs off the front panel; shorten the text")

    Yb = -HOLD_D / 2                                    # world y of the base front edge
    y_center = lambda ly: Yb + ly + S / 2               # slot centre in world y
    up = lambda x, yback, z: Pose((x, yback, z), (90, 0, 0))

    # coasters: 3 stand in the front three slots, the 4th lies on the table (like the concept)
    stand = [y_center(slot_y(k)) + tW / 2 for k in (1, 2, 3)]       # back face of each standing coaster
    FX, FY = 112.0, -78.0                                           # flat coaster on the table
    coaster_poses = [up(0.0, yb, R) for yb in stand] + [Pose((FX, FY, CORK_T), (0, 0, 15))]
    inlay_poses = [up(0.0, yb - (tW - tA), R) for yb in stand] + [Pose((FX, FY, CORK_T + tW - tA), (0, 0, 15))]
    front_back = y_center(slot_y(0)) + tW / 2

    parts = [
        Part("coaster", "walnut_6", coaster_shape(), poses=coaster_poses,
             note="Walnut coaster (4), one layer, snowflake cut through. Identical for every company."),
        Part("snowflake_inlay", "acrylic_frost_white_6", inlay_shape(), poses=inlay_poses,
             note="White-frost acrylic snowflake (4), press-fit into the coaster, flush with its top."),
        Part("holder_base", "walnut_6", base_shape(), poses=[Pose((0.0, Yb, 0.0))],
             note="Holder base: 4 coaster slots + 2 slots for the front panel tabs. Identical for every company."),
        Part("holder_front", "walnut_6", front, engrave=eng, poses=[up(0.0, front_back, 0.0)],
             note="Holder front, engraved on its top (front) face. The ONLY part that changes per company."),
    ]
    for p in parts:
        if not fits_sheet(p.shape):
            raise RuntimeError(f"{p.name} does not fit the {SHEET_W:.0f} x {SHEET_L:.0f} mm sheet")

    comps = [
        Component("cork_pad", "cyl", (CORK_D / 2, CORK_T), "hardboard",
                  [Pose((0.0, yb + CORK_T, R), (90, 0, 0)) for yb in stand] + [Pose((FX, FY, 0.0))]),
    ]

    cost = cost_estimate(eng)
    W, D, H = HOLD_W, HOLD_D, 2 * R
    summary = (f"Set of 4 round walnut coasters, {2 * R:.0f} mm ({2 * R / 25.4:.1f} in) across and {tW + CORK_T:.0f} mm "
               f"thick, each with a {2 * SNOW_R:.0f} mm white-frost acrylic snowflake inlaid flush and a cork back, "
               f"standing in a slotted walnut holder engraved \"{' / '.join(lines)}\". In the holder: "
               f"{W:.0f} W x {D:.0f} D x {H:.0f} H mm ({W / 25.4:.1f} x {D / 25.4:.1f} x {H / 25.4:.1f} in).")

    hardware = [
        f"4 x self-adhesive cork circles, 3 in (76 mm) x 1/16 in (1.6 mm) (catalog 'cork coaster backing circles "
        f"3 inch adhesive', about $15 per 100). Felt circles of the same size work too.",
        "1 x kraft gift box about 125 x 115 x 40 mm with a printed belly band (optional company logo sticker)",
        "1 x QR assembly card",
        "Laser stock (fabricator): walnut hardwood ply 1/4 in (6.4 mm); cast acrylic 1/4 in (6 mm) white translucent "
        "'frost' (Plexiglas 7328 / Acrylite WT020 type, a stock colour), cut with masking on.",
    ]
    asm = [
        "Unpack: 4 walnut coasters with a snowflake-shaped hole, 4 frosted snowflakes, the walnut holder base "
        "(with 5 slots), the engraved holder front, and 4 cork circles.",
        "Press a snowflake into each coaster from the top (the smooth, unscorched face): line up the arms, start "
        "in the centre and press with your thumbs, or tap gently with a wooden spoon handle on a towel, until it "
        "is flush with the wood. It is a snug press fit; no glue.",
        "Turn each coaster over, peel a cork circle and stick it in the centre of the back. It covers the snowflake "
        "and locks it in. Press firmly all over for 10 seconds.",
        "Push the tab of the engraved front panel down into the front slot of the base until the panel sits on the "
        "base (the tab comes through flush underneath). Text faces out.",
        "Stand the coasters in the other 4 slots, snowflakes facing the front; each one rests on the table through "
        "its slot. Done. Wipe with a "
        "damp cloth; no dishwasher. Optional: a coat of food-safe wipe-on oil on the walnut before step 2.",
    ]

    whatif = [(r, cost_estimate(eng, r)["per_set"]) for r in WHATIF_RATES]
    costs = [cost["per_set"]] + [c for _, c in whatif]
    tier_txt = "\n".join(f"| {lo}{'+' if i == len(TIERS) - 1 else '-' + str(TIERS[i + 1][0] - 1)} | ${p:.0f} | "
                         + " | ".join(f"{(p - c) / p:.0%}" for c in costs) + " |"
                         for i, (lo, p) in enumerate(TIERS))
    be_rate = RATE["walnut_6"][1] - (cost["per_set"] - TIERS[3][1] * 0.7) / cost["cut_in"]
    notes = (
        f"PRICE: ${TIERS[0][1]:.0f} single-set retail and the quantity tiers below are GUESSES for a personalised "
        "walnut + acrylic coaster set with holder (corporate gift sets like this sell for about $40-70).\n\n"
        f"**Read this first: at costing.py's ESTIMATED 6 mm cut rate ($0.25 per inch) this set costs about "
        f"${cost['per_set']:.0f} to make and loses money at every B2B tier.** Even this stripped-down build has "
        f"{cost['cut_in']:.0f} in of cutting per set (4 circles, 4 snowflake holes, 4 snowflakes, the holder), so "
        "the cut rate decides everything: the set reaches a 30% margin at the 50-set tier only if the real rate is "
        f"about ${be_rate:.2f}/in or less. Get the one calibration quote from PLAN section 6 (a nested sheet A and a "
        "snowflake sheet from `nest/`) before selling it. If the quote comes back high, the next steps are the "
        "hexagon coasters and the shared slot below, or cutting the un-engraved parts (coasters, bases, snowflakes) "
        "at a cut-only vendor with volume discounts.\n\n"
        "## Why it is built this way (cost)\n\n"
        "The 2026-10-24 plan (07_Manufacturing/PLAN.md section 3) found the laser-built coaster sets lose money "
        "(-35% and -63%): stacked layers and per-coaster cutting. This kit cuts every cost it can:\n"
        "- **One 6.4 mm layer per coaster.** The inlay is a through-cut snowflake with a 6 mm acrylic snowflake "
        "pressed in flush; the bought cork pad closes the back. No laminations, no glue.\n"
        f"- **Low-cut-length snowflake.** One branch pair per arm and rounded tips: {cost['snow_in']:.1f} in of "
        "cut per snowflake. It is cut twice (hole + inlay), so it is the biggest cost driver: the one branch "
        f"pair costs about ${2 * cost['branch_in'] * RATE['walnut_6'][1]:.2f} per coaster ({cost['branch_in']:.1f} in, cut twice), and the concept's fuller two-pair snowflake would "
        "add about $2 more per coaster.\n"
        "- **Two-part holder.** A base with 5 identical slots and a front panel whose one tab stands in the first "
        "slot. No ends, no back, no glue.\n"
        f"- **Tight nests on full 305 x 508 mm sheets** (`nest/`): walnut sheet A = {cost['sets_per_A']} sets "
        f"of coasters + bases, acrylic sheet = {cost['flakes_per_sheet']} snowflakes, walnut front-panel sheet = "
        f"{cost['fronts_per_sheet']} panels. Coasters, bases and snowflakes are identical for every company and "
        "can be cut in volume ahead of the season; only the front panel is per-company.\n"
        "- **Engraving on one face of one part** (front panel top face), about "
        f"{cost['eng_sqin']:.1f} sq in.\n\n"
        "## Cost per set (ESTIMATE, costing.py rates)\n\n"
        "| Item | $ per set |\n|---|---|\n"
        + "".join(f"| {k} | {v:.2f} |\n" for k, v in cost['lines'])
        + f"| **Total** | **{cost['per_set']:.2f}** |\n\n"
        "Material is charged as a share of nested full sheets (not part bounding boxes). Pololu's $25 minimum per "
        "order (+$15 per extra material) only matters below about 3 sets.\n\n"
        "## Quantity pricing (per set, B2B)\n\n"
        "Margin per set at the costing.py estimate and at lower 6 mm cut rates (the quote decides which column "
        "is real; payment fees of about 3% come off these):\n\n"
        "| Sets per company | Price per set | Margin at $0.25/in (estimate, "
        f"${costs[0]:.2f} cost) | " + " | ".join(f"at ${r:.2f}/in (${c:.2f})" for r, c in whatif) + " |\n"
        "|---|---|---|" + "---|" * len(whatif) + "\n"
        f"{tier_txt}\n\n"
        f"Plus a ${PROOF_FEE:.0f} setup/proof fee per company, waived at {PROOF_FEE_WAIVED_AT}+ sets. Price per set is for the full set with holder and gift box; shipping "
        "is extra (one carton to the company). Set a 12-set minimum for corporate orders and sell singles only at "
        "the retail price.\n\n"
        "## Bulk / CSV batch\n\n"
        "`python kit_holiday_coasters.py --csv companies.csv --name dec-2026`. Columns: company (required), "
        "quantity (sets), greeting (optional, default 'HAPPY HOLIDAYS FROM'), order_id (optional). It writes into "
        "`batch/<name>/`: one engraved front-panel file per company (`<id>_<company>__holder_front.svg/.dxf`, qty "
        "in the title), nested ready-to-cut sheets with all the companies' panels (`front_sheet_NN.svg/.dxf`, panel "
        "positions listed in the manifest), and `batch_manifest.csv` with each company's text, text scale, unit "
        "price tier and total, plus the shared-part sheet counts (walnut sheet A, acrylic sheets) and cork pads/boxes "
        "to order. A long company name is split onto two lines automatically; text squeezed below 85% is flagged CHECK. A worked example (4 rows, incl. a wrapped name and a skipped row) is in `batch/example/`.\n\n"
        "## Text\n\n"
        "Greeting and company in engraved small caps (big initials, as in the concept) from "
        "`geom.FONTS['serif_book']`, on the front panel's top face only. Names up to about 18 characters engrave at full "
        "size, up to about 22 shrink slightly, and longer ones wrap to two lines at one shared size.\n\n"
        "## Differences from the concept\n\n"
        "- The concept's coasters are layered (walnut / maple / walnut stripes) with brass pins; here they are a "
        "single 6.4 mm walnut layer with no pins, on purpose (cost).\n"
        "- The concept's holder has end posts, a back and brass pins; this one is a slotted base and an engraved "
        "front panel only. The coasters still stand in separate slots with gaps, as in the picture.\n"
        "- 94 mm coasters (the picture's look about 100 mm) so 3 fit across a 305 mm sheet.\n"
        "- The snowflake is simplified (one branch pair per arm) to keep its cut length down.\n"
        "- 3D model: 3 coasters in the holder and 1 on the table, like the picture; no mug or props.\n\n"
        "## Options for Andrew\n\n"
        "- **Hexagon coasters** (snowflake-themed) tessellate with shared cut lines: about 3 x 54 mm of cut per "
        "coaster instead of 295 mm for a circle, saving about $5 per set. Needs a common-line nest the fabricator "
        "accepts.\n"
        "- **One shared slot** in the base for all 4 coasters (stacked touching) saves about $3 per set of cutting "
        "but loses the separate-slot look.\n"
        "- **Walnut-veneer MDF** instead of walnut ply for the coasters: cheaper and faster to cut.\n"
        "- **Test cut first:** the press fit of the 6 mm frost acrylic in the 6.4 mm walnut (set INLAY_FIT, e.g. "
        "+0.05 for tighter, -0.05 for looser, and re-run) and the slot fit with the real stock thickness.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut walnut sheet A (coasters + bases) and acrylic snowflake sheets | Fabricator (Pololu) | Send "
        "`nest/` files. Same files for every company; cut in volume before the season. No engraving, no finish. "
        "Ask for masking on the walnut top face to avoid smoke marks. |\n"
        "| Cut + engrave the front panels | Fabricator | Send the batch's `front_sheet_NN.svg` (top face only, no "
        "flipping). |\n"
        "| Cork circles, gift boxes, belly bands | Hardware supplier, drop-shipped to the fabricator | All standard "
        "catalog items. |\n"
        "| Pack each set (4 coasters, 4 snowflakes, base, front, 4 cork circles, QR card) in a gift box; one carton per "
        "company | Fabricator | The manifest gives the per-company counts. Optional, the fabricator's call: press the "
        "snowflakes in and stick the cork pads before boxing (about 1 minute a set) so recipients only slot the "
        "holder together. |\n"
        "| Company names, quantities, proof approval | Andrew -> company -> fabricator | `--csv` makes every panel "
        "file, the nested sheets and the quote in one go; Andrew still checks spelling with each company. Idea to "
        "remove it: an order form where the company types its name and quantity, sees the auto-made proof and "
        "pays the tier price; the panel file goes straight to the fabricator. |\n"
        "| Assembly (press inlays, stick cork, slot the holder) | Customer (gift recipient) | About 5 minutes, no "
        "tools or glue. |\n"
        "| First article / test cut | Andrew (once) | Press fit, slot fit, engraving legibility on walnut. After "
        "that only the per-company proof needs him. |\n"
    )
    if fit < 0.97:
        notes += f"\nNOTE: the text was shrunk to {fit:.0%} to fit.\n"

    prod = Product(
        slug, "Corporate Holiday Coaster Set", TIERS[0][1], "home",
        summary, parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=hardware, assembly=asm,
        sample_text=" / ".join(lines),
        personalization="COMPANY (e.g. DESERT PEAK REALTY) and an optional GREETING line (default HAPPY HOLIDAYS "
                        "FROM). Bulk: one CSV row per company with its quantity.",
        process_notes=notes,
    )
    prod._text_fit = fit
    prod._lines = lines
    return prod


# ------------------------------------------------------------------ nesting
def _norm(g):
    minx, miny, _, _ = g.bounds
    return affinity.translate(g, -minx, -miny)


def _min_pitch(g, offsets_fn, hi, gap):
    lo = 0.0
    for _ in range(30):
        mid = (lo + hi) / 2
        ok = all(g.distance(affinity.translate(g, dx, dy)) >= gap - 1e-6 for dx, dy in offsets_fn(mid))
        lo, hi = (lo, mid) if ok else (mid, hi)
    return hi


def grid_pack(shape, W=None, L=None, gap=NEST_GAP, rotations=(0, 90)):
    """Pack copies of one shape on a W x L area: straight or half-offset rows, each rotation tried.
    Returns the list of placed geometries (lower-left of the area at 0, 0)."""
    uw, ul = usable()
    W, L = W or uw, L or ul
    best = []
    for rot in rotations:
        g = _norm(affinity.rotate(shape, rot, origin="centroid"))
        _, _, w, h = g.bounds
        px = _min_pitch(g, lambda p: [(p, 0)], w + gap, gap)
        for offset in (False, True):
            if offset:
                py = _min_pitch(g, lambda p: [(px / 2, p), (-px / 2, p), (0, 2 * p), (px, 2 * p), (-px, 2 * p),
                                              (1.5 * px, p), (-1.5 * px, p)], h + gap, gap)
            else:
                py = _min_pitch(g, lambda p: [(0, p), (px, p), (-px, p)], h + gap, gap)
            placed, j = [], 0
            while j * py + h <= L + 1e-6:
                x0 = (j % 2) * px / 2 if offset else 0.0
                i = 0
                while x0 + i * px + w <= W + 1e-6:
                    placed.append(affinity.translate(g, x0 + i * px, j * py))
                    i += 1
                j += 1
            if len(placed) > len(best):
                best = placed
    return best


def sheet_a_layout():
    """Walnut sheet A: 3 sets = 12 coasters (3 x 4) + 3 bases (turned 90 degrees) along the bottom.
    Returns list of (kind, geometry) in sheet coordinates (sheet lower-left at 0, 0)."""
    m = SHEET_MARGIN
    out = []
    base = _norm(affinity.rotate(base_shape(), 90, origin=(0, 0)))
    bw, bh = base.bounds[2], base.bounds[3]
    for i in range(3):
        out.append(("holder_base", affinity.translate(base, m + i * (bw + NEST_GAP), m)))
    y0 = m + bh + NEST_GAP
    pitch = 2 * R + NEST_GAP
    c = _norm(coaster_shape())
    for j in range(4):
        for i in range(3):
            out.append(("coaster", affinity.translate(c, m + i * pitch, y0 + j * pitch)))
    return out


def _check_sheet(geoms):
    sheet_in = box(SHEET_MARGIN - 1e-6, SHEET_MARGIN - 1e-6, SHEET_W - SHEET_MARGIN + 1e-6, SHEET_L - SHEET_MARGIN + 1e-6)
    for i, a in enumerate(geoms):
        if not a.within(sheet_in):
            raise RuntimeError("nest: a part runs off the sheet margin")
        for b in geoms[i + 1:]:
            if a.distance(b) < NEST_GAP - 0.01:
                raise RuntimeError("nest: parts closer than the gap")


def write_sheet(path_base, shapes, engs, title):
    from export import validate_dxf, write_dxf, write_svg
    _check_sheet(shapes)
    shape = unary_union(shapes)
    eng = unary_union(engs) if engs else None
    write_dxf(path_base + ".dxf", shape, eng, None, [])
    write_svg(path_base + ".svg", shape, eng, None, [], (SHEET_W, SHEET_L), title=title)
    issues, _ = validate_dxf(path_base + ".dxf")
    if issues:
        raise RuntimeError(f"{os.path.basename(path_base)}: {issues}")


def write_standard_nests():
    """Sheets that never change: walnut sheet A (3 sets of coasters + bases) and the acrylic snowflake sheet."""
    out = os.path.join(PDIR, "nest")
    os.makedirs(out, exist_ok=True)
    a = sheet_a_layout()
    write_sheet(os.path.join(out, f"{SLUG}__NEST_sheet-A_walnut-6.4_3-sets"), [g for _, g in a], [],
                f"Holiday coasters - SHEET A - walnut ply 6.4 mm 305 x 508 - 12 coasters + 3 holder bases (3 sets)")
    flakes = [affinity.translate(g, SHEET_MARGIN, SHEET_MARGIN) for g in grid_pack(inlay_shape(), rotations=(0, 30, 90))]
    write_sheet(os.path.join(out, f"{SLUG}__NEST_snowflakes_acrylic-frost-6"), flakes, [],
                f"Holiday coasters - acrylic white frost 6 mm 305 x 508 - {len(flakes)} snowflake inlays "
                f"({len(flakes) // 4} sets)")
    return len(flakes)


# ------------------------------------------------------------------ cost
def cost_estimate(eng, cut_rate=None):
    """Per-set cost from nested sheets (see README). Rates copied from costing.py; cut_rate ($/in)
    overrides the 6 mm cut rate for a what-if."""
    a = sheet_a_layout()
    sets_A = sum(1 for k, _ in a if k == "holder_base")
    flakes_per_sheet = len(grid_pack(inlay_shape(), rotations=(0, 30, 90)))
    front_g = _norm(front_shape())
    fronts_per_sheet = len(grid_pack(front_g))
    perim_in = lambda g: g.boundary.length / 25.4
    snow_in = perim_in(snowflake())
    wal_sq, wal_cut = RATE["walnut_6"]
    acr_sq, acr_cut = RATE["acrylic_frost_white_6"]
    if cut_rate is not None:
        wal_cut = acr_cut = cut_rate
    eng_sqin = 0.0
    for cl in G.polys(eng.buffer(2.0)):
        minx, miny, maxx, maxy = cl.bounds
        eng_sqin += min((maxx - minx) * (maxy - miny), eng.intersection(cl).area * 6) / 645.16
    lines = [
        ("Walnut sheet A share (coasters + base)", SHEET_SQFT * wal_sq / sets_A),
        ("Cut 4 coasters (circle + snowflake hole)", 4 * perim_in(coaster_shape()) * wal_cut),
        ("Cut holder base (outline + 5 slots)", perim_in(base_shape()) * wal_cut),
        ("Walnut front-panel sheet share", SHEET_SQFT * wal_sq / fronts_per_sheet),
        ("Cut holder front", perim_in(front_shape()) * wal_cut),
        (f"Engrave front ({eng_sqin:.1f} sq in at $1)", eng_sqin * ENGRAVE_PER_SQIN),
        ("Acrylic sheet share (4 snowflakes)", SHEET_SQFT * acr_sq * 4 / flakes_per_sheet),
        ("Cut 4 acrylic snowflakes", 4 * snow_in * acr_cut),
        ("4 cork circles", 4 * CORK_EACH),
        ("Gift box + belly band", BOX_EACH),
        ("Fabricator packing", PACK_LABOUR),
    ]
    branch_in = snow_in - perim_in(snowflake(branches=False))
    cut_in = (4 * perim_in(coaster_shape()) + perim_in(base_shape()) + perim_in(front_shape()) + 4 * snow_in)
    return dict(lines=lines, per_set=sum(v for _, v in lines), snow_in=snow_in, sets_per_A=sets_A, cut_in=cut_in, branch_in=branch_in,
                flakes_per_sheet=flakes_per_sheet, fronts_per_sheet=fronts_per_sheet, eng_sqin=eng_sqin)


def tier_price(n):
    p = TIERS[0][1]
    for lo, price in TIERS:
        if n >= lo:
            p = price
    return p


@product
def holiday_coasters():
    prod = build()
    write_standard_nests()
    return prod


# ------------------------------------------------------------------ CSV batch
def _tag(s):
    return "-".join("".join(c if c.isalnum() else " " for c in s.lower()).split())


def run_batch(csv_path, name=None):
    from export import _place, write_dxf, write_svg
    name = name or _tag(os.path.splitext(os.path.basename(csv_path))[0])
    out = os.path.join(PDIR, "batch", name)
    os.makedirs(out, exist_ok=True)
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]
    manifest, panels = [], []           # panels: (label, geometry, engraving) one per set
    for i, r in enumerate(rows, 1):
        comp = r.get("company", "")
        greet = r.get("greeting", "") or GREETING
        try:
            qty = int(float(r.get("quantity", "") or 1))
        except ValueError:
            qty = 0
        rec = {"row": i, "order_id": r.get("order_id", ""), "company": comp.upper(), "greeting": greet.upper(),
               "quantity": qty, "file": "", "text_lines": "", "text_scale": "", "price_per_set": "",
               "proof_fee": "", "total": "", "status": ""}
        if not comp or qty < 1:
            rec["status"] = "SKIPPED: company and a quantity of 1 or more are required"
            manifest.append(rec)
            continue
        try:
            prod = build(greet, comp)
        except RuntimeError as e:
            rec["status"] = f"ERROR: {e}"
            manifest.append(rec)
            continue
        front = prod.parts[3]
        oid = _tag(r.get("order_id", "")) or f"{i:03d}"
        base = f"{oid}_{_tag(comp)[:40]}__holder_front"
        shape, eng, photo, opens, size = _place(front)
        write_dxf(os.path.join(out, base + ".dxf"), shape, eng, photo, opens)
        write_svg(os.path.join(out, base + ".svg"), shape, eng, photo, opens, size,
                  title=f"Holiday coasters - holder_front - {' / '.join(prod._lines)} - walnut 6.4 - qty {qty}")
        for _ in range(qty):
            panels.append((base, shape, eng))
        price = tier_price(qty)
        fee = 0.0 if qty >= PROOF_FEE_WAIVED_AT else PROOF_FEE
        fit = prod._text_fit
        rec.update(file=base + ".svg", text_lines=" / ".join(prod._lines), text_scale=f"{fit:.2f}",
                   price_per_set=f"{price:.2f}", proof_fee=f"{fee:.2f}", total=f"{price * qty + fee:.2f}",
                   status="OK" if fit >= 0.85 else "CHECK: long text shrunk, review the proof")
        manifest.append(rec)

    # nested front-panel sheets, companies in CSV order
    slots = grid_pack(_norm(front_shape()))
    sheets, positions = 0, []
    for s0 in range(0, len(panels), len(slots)):
        chunk = panels[s0:s0 + len(slots)]
        sheets += 1
        shapes, engs = [], []
        for (label, shp, eng), slot in zip(chunk, slots):
            # map the panel onto the slot (slot may be rotated 90 degrees)
            sw = slot.bounds[2] - slot.bounds[0]
            g, e = shp, eng
            if abs(sw - (shp.bounds[2] - shp.bounds[0])) > 0.5:
                g, e = affinity.rotate(shp, 90, origin=(0, 0)), affinity.rotate(eng, 90, origin=(0, 0))
            dx, dy = slot.bounds[0] - g.bounds[0] + SHEET_MARGIN, slot.bounds[1] - g.bounds[1] + SHEET_MARGIN
            shapes.append(affinity.translate(g, dx, dy))
            engs.append(affinity.translate(e, dx, dy))
            positions.append((sheets, label, round(dx), round(dy)))
        write_sheet(os.path.join(out, f"front_sheet_{sheets:02d}"), shapes, engs,
                    f"Holiday coasters - front panels sheet {sheets} - walnut ply 6.4 mm 305 x 508 - {len(chunk)} panels")

    n = len(panels)
    sets_A = sum(1 for k, _ in sheet_a_layout() if k == "holder_base")
    flakes = len(grid_pack(inlay_shape(), rotations=(0, 30, 90)))
    fields = list(manifest[0].keys()) if manifest else ["row"]
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(manifest)
        f.write(f"\n# {n} sets in total. Front panels: {sheets} nested sheet(s) front_sheet_NN (walnut 6.4).\n"
                f"# Shared parts from nest/ in 06_Production_Files/{SLUG}/: {math.ceil(n / sets_A)} x walnut sheet A "
                f"({sets_A} sets each), {math.ceil(4 * n / flakes)} x acrylic snowflake sheet ({flakes} each).\n"
                f"# Bought-in: {4 * n} cork circles 3 in, {n} gift boxes + belly bands, {n} QR cards.\n")
        f.write("# Panel positions (sheet, file, x mm, y mm from the sheet's lower-left):\n")
        for s, label, x, y in positions:
            f.write(f"# {s},{label},{x},{y}\n")
    return out, manifest, sheets


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Holiday coasters: engraved holder fronts for many companies from a CSV")
    ap.add_argument("--csv", required=True, help="company list: company, quantity [, greeting, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man, sheets = run_batch(a.csv, a.name)
    for m in man:
        print(f"{m['status'][:5]:6} {m['quantity']!s:>4} x {m['company'][:34]:34} {m['text_lines'][:50]:50} ${m['total']}")
    print(f"{sheets} front-panel sheet(s) ->", out)
