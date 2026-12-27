"""Niche kit (2026-12, niche list #36 runners / marathon finishers): "MAYA - CHASING 26.2" race-medal hanger.

Concept: 09_Ideabook/image_queue/out/concept/race-medal-bib-pr-hanger/main.png (+ in-use.png).

A long birch board with a raised walnut running-woman silhouette standing on a walnut "road" swoosh, the
runner's name in raised walnut capitals, "CHASING 26.2" engraved into the birch, and five slot-in birch
hooks along the bottom edge for the customer's own finisher medals.

Parts (board-local coordinates: x 0..400 left to right, y 0..160 bottom to top, mm):
  board         birch 6, 400 x 160 mm, 5 hook slots; CHASING 26.2 engraved + hidden locator dots.
  runner_road   walnut 3.2, ONE piece: traced runner (art/race-medal-bib-pr-hanger/runner) fused to the swoosh.
  name          walnut 3.2, the 4 raised capitals M A Y A (one file, 4 pieces).
  hook          birch 6 x 5: side-profile hook, tenon glued into a board slot, shoulder in front, upturned lip.
Medals and ribbons in the 3D model are the customer's own (display props, NOT in the kit or the BOM).

World: wall plane y = 0, front toward -Y, board bottom at z = 0, x = 0 on the centre line, mm.
"""
from shapely import affinity
from shapely.geometry import Point
from shapely.ops import unary_union

import costing
import geom as G
import r13_home as HM
import r13_xmas_a as XA
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product
from trace_art import art

SLUG = "race-medal-bib-pr-hanger"
NAME = "MAYA"
LINE2 = "CHASING 26.2"
FONT = "clean_bold"            # Outfit SemiBold (OFL): the concept's rounded geometric sans
W, H, R = 400.0, 160.0, 10.0
tB = T("birch_6")
tW = T("walnut_3")
HOOK_XS = [50.0, 125.0, 200.0, 275.0, 350.0]
SLOT_Y, SLOT_H = 14.0, 14.0    # slot centre height, tenon height
NAME_CAP, NAME_BASE, NAME_CX, NAME_MAXW = 54.0, 88.0, 266.0, 232.0
L2_CAP, L2_BASE = 15.0, 61.0
RUNNER_H = 122.0
PRICE = 125
HW_COST = 1.10                 # ESTIMATE: 2 sawtooth hangers + nails, 1 small tube of wood glue
BOX = 5.0                      # rigid flat mailer for a 400 mm board + printed card

costing.EXTRAS.setdefault(SLUG, (HW_COST + BOX, "2 sawtooth hangers, glue tube, flat mailer"))


# ------------------------------------------------------------------ geometry
def swoosh():
    """Tapered walnut 'road' from the bottom-left corner, rising under the runner and on to the right edge."""
    pts = HM.open_spline([(7, 18), (32, 26.5), (65, 33), (115, 38), (170, 40), (225, 39.5), (280, 42),
                          (330, 46.5), (370, 50.5), (393, 53)], 10)
    n = len(pts)
    segs = []
    for i in range(n - 1):
        u = i / (n - 2)
        # thick under the runner (u ~0.12-0.3), thinning to both tips, never under 2.6 mm
        w = 2.6 + 5.4 * max(0.0, 1 - abs(u - 0.2) / 0.2) if u < 0.2 else 2.6 + 5.4 * max(0.0, 1 - (u - 0.2) / 0.8)
        a, b = pts[i], pts[i + 1]
        segs.append(G.line_rect(a[0], a[1], b[0], b[1], w) if hasattr(G, "line_rect") else None)
        segs.append(Point(b).buffer(w / 2, 8))
    return unary_union([s for s in segs if s is not None]).buffer(0.3).buffer(-0.3)


def runner():
    g = art(f"{SLUG}/runner", height=RUNNER_H, simplify=0.25)
    g = affinity.rotate(g, 4.0, origin="centroid")        # a touch of climb, like the concept
    x0, y0, x1, y1 = g.bounds
    return affinity.translate(g, 12.0 - x0, 22.0 - y0)


def name_letters():
    g = G.text(NAME, FONT, NAME_CAP, 0, 0, "left", 3.0)
    k = min(1.0, NAME_MAXW / (g.bounds[2] - g.bounds[0]))
    g = affinity.scale(g, k, k, origin=(0, 0)).buffer(1.3, join_style="mitre", mitre_limit=2.0)   # heavier, like the concept
    x0, _, x1, _ = g.bounds
    return affinity.translate(g, NAME_CX - (x0 + x1) / 2, NAME_BASE), NAME_CAP * k


def line2(width):
    g = G.text(LINE2, FONT, L2_CAP, 0, 0, "left", 1.6).buffer(0.35, join_style="mitre", mitre_limit=2.0)
    x0, _, x1, _ = g.bounds
    k = min(1.0, width / (x1 - x0))
    g = affinity.scale(g, k, k, origin=(0, 0))
    x0, _, x1, _ = g.bounds
    return affinity.translate(g, NAME_CX - (x0 + x1) / 2, L2_BASE), L2_CAP * k


def locator_dots(piece, inset=1.5, d=1.6):
    """Hidden engraved dots just inside a raised piece's outline: lower the piece until it covers them."""
    dots = []
    for p in G.polys(piece):
        inner = p.buffer(-inset)
        if inner.is_empty:
            continue
        ring = max(G.polys(inner), key=lambda q: q.area).exterior
        cs = list(ring.coords)
        for pick in (min(cs, key=lambda c: c[0]), max(cs, key=lambda c: c[0]), min(cs, key=lambda c: c[1])):
            dots.append(Point(pick).buffer(d / 2, 8))
    return unary_union(dots)


def hook_profile():
    """Side profile: local x = distance forward of the board's back face, local y = height (z)."""
    y0 = SLOT_Y - SLOT_H / 2
    tenon = G.rect(tB + 0.01, SLOT_H, 0.0, y0)
    shoulder = G.rrect(4.5, SLOT_H + 8.0, 1.5, tB, y0 - 4.0)
    arm = G.rrect(17.0, 6.0, 2.0, tB + 2.0, y0 - 4.0)
    lip = G.rrect(5.5, 15.0, 2.5, tB + 15.0, y0 - 4.0)
    return unary_union([tenon, shoulder, arm, lip]).buffer(0.6).buffer(-0.6)


def build():
    board_o = G.rrect(W, H, R)
    slots = unary_union([G.rect(tB + SLOT_CLEARANCE, SLOT_H + SLOT_CLEARANCE, x - (tB + SLOT_CLEARANCE) / 2,
                                SLOT_Y - (SLOT_H + SLOT_CLEARANCE) / 2) for x in HOOK_XS])
    board = board_o.difference(slots)
    rr = unary_union([runner(), swoosh()]).buffer(0)
    letters, cap = name_letters()
    l2, cap2 = line2(letters.bounds[2] - letters.bounds[0] - 6.0)
    dots = unary_union([locator_dots(rr), locator_dots(letters)])
    eng = unary_union([l2, dots])
    for g, what in ((rr, "runner_road"), (letters, "name"), (l2, "line 2")):
        if not g.within(board_o.buffer(-4.0)):
            raise RuntimeError(f"{what} runs off the board")
    if rr.intersects(letters.buffer(3.0)) or l2.intersects(rr.buffer(2.0)) or l2.intersects(letters.buffer(3)):
        raise RuntimeError("art overlaps text")
    X0 = -W / 2
    parts = [
        Part("board", "birch_6", board, engrave=eng, poses=[upright(X0, 0.0, 0.0)],
             note="Birch 6 mm board: cut outline + 5 hook slots; engrave CHASING 26.2 and the small locator dots "
                  "(they end up hidden under the walnut pieces)."),
        Part("runner_road", "walnut_3", rr, poses=[upright(X0, -tB, 0.0)],
             note="Walnut 3.2: the running woman fused to the road swoosh, one piece. Glued on the board."),
        Part("name", "walnut_3", letters, poses=[upright(X0, -tB, 0.0)],
             note=f"Walnut 3.2: raised capitals {NAME} (one file, {len(G.polys(letters))} pieces). Glued on the board."),
        Part("hook", "birch_6", hook_profile(), poses=[Pose((X0 + x + tB / 2, 0.0, 0.0), (90, 0, -90)) for x in HOOK_XS],
             note="Birch 6 mm slot-in medal hook: tenon glued into a board slot from the front, lip up."),
    ]
    # ---- display props: the customer's own finisher medals (NOT included, NOT in the BOM)
    comps = []
    ribbons = ["ribbon_blue", "ribbon_red", "ribbon_yellow", "ribbon_green", "ribbon_purple"]
    medals = ["medal_bronze", "medal_silver", "medal_gold", "medal_silver", "medal_bronze"]
    rib_len = [46.0, 52.0, 48.0, 50.0, 44.0]
    y_rib = -(tB + 9.0)                 # ribbon hangs over the hook arm, between shoulder and lip
    arm_top = SLOT_Y - SLOT_H / 2 + 2.0
    for i, x in enumerate(HOOK_XS):
        L = rib_len[i]
        X = X0 + x
        zc = arm_top - L - 24.0
        comps += [
            Component(f"customers_own_ribbon_{i + 1}", "box", (22.0, 0.8, L), ribbons[i],
                      [Pose((X - 11.0, y_rib, arm_top - L))], note="customer's own (not included)"),
            Component(f"customers_own_medal_loop_{i + 1}", "torus", (4.0, 1.2), medals[i],
                      [Pose((X, y_rib - 1.2, arm_top - L - 1.5), (90, 0, 0))], note="customer's own"),
            Component(f"customers_own_medal_{i + 1}", "cyl", (23.0, 3.0), medals[i],
                      [Pose((X, y_rib + 1.0, zc), (90, 0, 0))], note="customer's own (not included)"),
            Component(f"customers_own_medal_rim_{i + 1}", "torus", (22.0, 1.5), medals[i],
                      [Pose((X, y_rib - 2.0, zc), (90, 0, 0))], note="customer's own"),
        ]
    info = dict(cap=cap, cap2=cap2, n_letters=len(G.polys(letters)), rr_pieces=len(G.polys(rr)))
    return parts, comps, info


@product
def race_medal_bib_pr_hanger():
    parts, comps, info = build()
    assert info["rr_pieces"] == 1, info
    summary = (f"Runner's medal hanger, {W:.0f} W x {H:.0f} H mm ({W / 25.4:.1f} x {H / 25.4:.1f} in), "
               f"{tB + tW:.1f} mm thick plus 26 mm hooks. Birch board with a raised walnut running-woman silhouette "
               f"on a walnut road swoosh, raised walnut name \"{NAME}\" ({info['cap']:.0f} mm caps), "
               f"\"{LINE2}\" engraved ({info['cap2']:.0f} mm caps) and 5 slot-in birch medal hooks. "
               f"Medals not included.")
    prod = Product(
        SLUG, "Runner's Medal Hanger (Name + Chasing 26.2)", PRICE, "award", summary, parts,
        components=comps, camera="wall", stand="wall", priority=1,
        hardware=["2 x sawtooth picture hangers with nails (stock 1 in hangers)",
                  "1 x small tube of wood glue (about 10 ml)"],
        assembly=[
            "Lay the birch board face up on a flat table. Find the small engraved dots: they show where the walnut "
            "pieces go.",
            "Dry-fit the walnut runner-and-road piece so it just covers its dots. Lift it, put thin beads of glue "
            "on its back (stay 3 mm from the edges), lower it back onto the dots and press for a minute.",
            f"Glue the four walnut letters {' '.join(NAME)} the same way, each one covering its own dots. Wipe off "
            "any squeeze-out with a damp cloth. Leave the board flat for 1 hour.",
            "Push a hook into each of the 5 slots along the bottom from the front, lip pointing up and out, with "
            "a drop of glue on the tenon. Its back must be flush with the back of the board. Let it set 1 hour.",
            "Nail the two sawtooth hangers to the back, about 60 mm in from each end and 15 mm below the top edge.",
            "Hang it on two nails or screws, level. Loop each medal ribbon over a hook arm, behind the lip.",
        ],
        sample_text=f"{NAME} / {LINE2}",
        personalization=f"Name in raised walnut (1-7 letters; longer names shrink to fit {NAME_MAXW:.0f} mm), "
                        "line 2 engraved (e.g. CHASING 26.2, BOSTON BOUND, 13.1 CLUB, up to ~16 characters).",
    )
    prod._hw_cost = HW_COST
    XA.finish(prod, PRICE, HEAD, TOUCH, box=BOX,
              market="niche list #36: wooden medal / bib displays sell for US$45-135; personalised layered "
                     "walnut-on-birch ones sit at the top of that range",
              hw_note="(2 sawtooth hangers + glue) ")
    return prod


def personalize(fields, outdir=None):
    """personalize.py hook (see PERSONALIZATION.md): the per-order walnut name and the birch board (line 2 and the
    locator dots both depend on the name). Runs build() with the order's text in place of NAME / LINE2 and puts the
    module defaults back afterwards, so run_kits output is unchanged. Writes no files itself."""
    global NAME, LINE2
    keep = NAME, LINE2
    NAME = (fields.get("name") or keep[0]).upper()
    LINE2 = (fields.get("line2") or keep[1]).upper()
    try:
        parts, _, info = build()
    finally:
        NAME, LINE2 = keep
    if info["rr_pieces"] != 1:
        raise ValueError("runner/road piece split")
    return dict(parts=[p for p in parts if p.name in ("board", "name")],
                caps={"name": info["cap"], "line2": info["cap2"]},
                checks={"layout": True}, info=dict(name_pieces=info["n_letters"]))


HEAD = """Niche-list kit (2026-12, #36 runners and marathon finishers). The price ($125) is my guess; at $119 the batch-of-10 margin was only 50.4%, so it went up $6 after trimming engraving and outline detail.

**Build.** Three cut files plus 5 hooks, two materials. Birch 6 mm board (400 x 160 mm) with 5 hook slots and the engraved CHASING 26.2; ONE walnut 3.2 piece for the runner fused to the road swoosh (the runner art is traced: `art/race-medal-bib-pr-hanger/runner.png`, drawn by Codex from the concept and traced with potrace); the four walnut capitals MAYA (Outfit SemiBold, OFL); 5 birch 6 mm side-profile hooks. Medals and ribbons are the customer's own: they are 3D display props only and are not in the BOM.

**Placement.** Hidden engraved locator dots (1.6 mm, 1.5 mm inside each walnut outline) show where the walnut goes; they are covered once the piece sits right. No jig, no paper template.

**Vendor split.** Board + hooks (birch 6 mm, cut + engrave) go to Pololu. The walnut pieces go to Ponoko (solid walnut 3.2 mm; the runner_road piece is 388 x 132 mm, under the 295 x 508 mm limit). The costing below uses the COSTING.md walnut rate (routed as Pololu); Ponoko's walnut price may differ, so check the first quote. To use one vendor, cut the walnut in Pololu birch 3 mm and keep the board in birch: that loses the two-tone look, so it is not the default.

**Concept differences.** The hooks are 6 mm wide side-profile tabs (the concept shows wider rounded pegs, which a flat laser part cannot make while pointing out of the wall). The concept's medals carry relief art; the props are plain discs. The concept board looks slightly taller (about 2.2:1); this one keeps the brief's ~400 x 150 (160 mm).

**Test cut:** check the hook tenon fit in the real 6 mm birch (sheets run thin): the slot is 6.15 x 14.15 mm.
"""

TOUCH = [
    ("Cut + engrave the birch board and 5 hooks, pack with the walnut pieces and hardware bag, ship flat",
     "Fabricator (Pololu)", "Same files every order except the name and line 2"),
    ("Cut the walnut runner_road + name pieces", "Ponoko, shipped to Pololu (or direct to the customer)",
     "Name file changes per order"),
    ("Sawtooth hangers + glue tube", "Hardware supplier, drop-shipped to the fabricator", "Stock items"),
    ("Type the name / line 2 and run `python run_kits.py race-medal-bib-pr-hanger`", "Andrew (or a web-order script)",
     "About 1 minute per order; remove by generating the files from the web order automatically"),
    ("Glue the walnut on, glue in the hooks, hang it", "Customer", "About 15 minutes + 1 hour drying"),
]
