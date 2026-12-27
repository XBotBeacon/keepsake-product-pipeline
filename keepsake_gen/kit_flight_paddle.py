"""B2B + home-bar kit (round 13, #160): bought beer-flight paddle engraved "HOPS & HOLLOW BREWING" on the handle.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 160 (no concept picture yet; built from the text):
a bought wooden beer-flight paddle with 4 glasses, engraved "HOPS & HOLLOW BREWING" on the handle, on a bar.

NO laser-cut parts. The paddle is a BOUGHT solid walnut flight paddle (17 x 4 x 3/4 in, four 2-1/4 in
through-holes for 5 oz taster glasses, a 38 mm handle with a hanging hole); the engraver marks the top
face of the handle only: NAME as two short lines (round 13: one small text block, nothing else).
Two ways to sell it (one file set):
  * Breweries / taprooms (B2B): paddle only, in quantity (they own glasses) - tier table.
  * Home bar (retail gift): paddle + 4 taster glasses, one at a time - the catalog price.
The 3D shows the home-bar set: paddle on the bar with four different beers.

Parameters: NAME (two lines, "|" splits them).
World: paddle lying on the bar top (z = 0), long axis along X, handle to the right, mm.
"""
import copy

from shapely.ops import unary_union

import geom as G
import model
import r12_corp as R
import r13_hobby as H
from model import Component, Part, Pose, Product
from products import product

SLUG = "flight-paddle"
NAME = "HOPS & HOLLOW|BREWING"

L_, W_, T_ = 431.8, 101.6, 19.0          # 17 x 4 x 3/4 in bought paddle
HANDLE_L, HANDLE_W = 112.0, 40.0
HOLE_D, PITCH = 57.2, 78.0               # 2-1/4 in holes for 5 oz taster glasses
CAP1, CAP2 = 8.0, 6.5
BLANK_COST = 9.50     # ESTIMATE: solid walnut 4-glass flight paddle blank, wholesale case price
GLASSES = 4 * 1.25    # ESTIMATE: 5 oz taster glasses by the case
FELT = 0.30           # ESTIMATE: 4 felt dots + care card
PRICE = 49            # home-bar set with 4 glasses
B2B_TIERS = [(10, 34), (25, 32), (50, 31), (100, 31)]
B2B_PACK = 1.50       # ESTIMATE: paddle sleeve + carton share
model.MATERIALS.setdefault("walnut_flight_paddle_blank", dict(
    t=T_, label="Solid walnut beer-flight paddle 17 x 4 x 3/4 in, four 2-1/4 in holes (bought blank; handle "
               "engraved only)", render="walnut", laser=False))


def hole_xs():
    board = L_ - HANDLE_L
    return [board / 2 + (k - 1.5) * PITCH for k in range(4)]


def outline():
    board = G.rrect(L_ - HANDLE_L + 20, W_, 10.0)
    handle = G.rrect(HANDLE_L + 10, HANDLE_W, HANDLE_W / 2 - 0.5, L_ - HANDLE_L - 10, (W_ - HANDLE_W) / 2)
    neck = G.rect(30, HANDLE_W + 24, L_ - HANDLE_L - 15, (W_ - HANDLE_W) / 2 - 12).difference(unary_union([
        G.circle(L_ - HANDLE_L + 15, (W_ - HANDLE_W) / 2 - 12, 12, 48),
        G.circle(L_ - HANDLE_L + 15, (W_ + HANDLE_W) / 2 + 12, 12, 48)]))
    s = unary_union([board, handle, neck])
    holes = [G.circle(x, W_ / 2, HOLE_D / 2, 96) for x in hole_xs()]
    holes.append(G.circle(L_ - 12.0, W_ / 2, 3.5, 24))                        # hanging hole
    return s.difference(unary_union(holes))


def engrave(name=NAME):
    l1, l2 = (name.split("|") + [""])[:2]
    cx = L_ - HANDLE_L / 2 - 4.0
    maxw = HANDLE_L - 30
    g1 = G.text(l1, H.FONT_SANS, CAP1, cx, W_ / 2 + 1.5, "center", 0.4, max_w=maxw)
    out = [g1]
    if l2:
        out.append(G.text(l2, H.FONT_SANS, CAP2, cx, W_ / 2 - 1.5 - CAP2, "center", 1.6, max_w=maxw))
    return unary_union(out)


def glasses():
    beers = ["ochre_photo", "rust_photo", "burgundy_photo", "navy_photo"]   # IPA, amber, red ale, stout
    out = []
    for x, beer in zip(hole_xs(), beers):
        X = x - L_ / 2
        out.append(Component(f"glass_{beer}", "cyl", (27.0, 90.0), "glass", [Pose((X, 0.0, 0.4))]))
        out.append(Component(f"beer_{beer}", "cyl", (25.2, 78.0), beer, [Pose((X, 0.0, 2.0))]))
        out.append(Component(f"foam_{beer}", "cyl", (25.2, 8.0), "cream", [Pose((X, 0.0, 80.0))]))
    return out


TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paddle blanks | Blank supplier (wholesale), shipped to the engraver in cases | |
| Engrave the handle, sleeve (B2B) or box with glasses (home bar), ship | Fabricator or trophy shop (must accept customer-supplied blanks) | |
| Taster glasses (home bar), felt dots | Hardware supplier, drop-shipped to the engraver | Glasses ship in the supplier's divided carton |
| Brewery name / logo -> file | Andrew (once per client, ~3 min) | Edit NAME and run `python run_kits.py flight-paddle`; a brewery logo must be converted to filled outlines with strokes >= 2 mm and kept inside the handle box (cost is billed on the box) |
| Felt dots on, pour | Customer | |
"""


@product
def flight_paddle(name=NAME):
    paddle = Part("flight_paddle", "walnut_flight_paddle_blank", outline(), engrave=engrave(name), cut=False,
                  poses=[Pose((-L_ / 2, -W_ / 2, 0.0))],
                  note="BOUGHT walnut flight paddle: engrave the top face of the handle only (green outline = the "
                       "paddle, for alignment; jig it on the handle).")
    lines = name.replace("|", " ")
    prod = Product(
        SLUG, "Beer Flight Paddle", PRICE, "bar",
        f"Beer-flight paddle, {L_:.0f} x {W_:.0f} x {T_:.0f} mm (17 x 4 x 3/4 in): a bought solid walnut paddle with "
        f"four 2-1/4 in holes, the handle engraved \"{lines}\"; with 4 x 5 oz taster glasses (home bar) or paddle "
        f"only (breweries, in quantity).",
        [paddle], components=glasses(), camera="top_3q", stand="table", priority=1,
        hardware=["1 x solid walnut 4-glass flight paddle 17 x 4 x 3/4 in (bought blank), handle engraved",
                  "4 x 5 oz taster glasses (home-bar set only; breweries use their own)",
                  "4 x self-adhesive felt dots 10 mm"],
        assembly=["Stick a felt dot under each corner of the paddle.",
                  "Set a glass in each hole and pour, lightest beer on the left. Hand-wash the paddle and wipe it "
                  "dry; a little food-safe board oil now and then keeps it dark."],
        sample_text=lines,
        personalization="NAME: two short lines ('|' between them), each up to ~14 characters, e.g. "
                        "HOPS & HOLLOW|BREWING or THE MILLER|TAPROOM.",
    )
    prod._hw_cost = GLASSES + FELT
    prod._blank_cost = {"walnut_flight_paddle_blank": BLANK_COST}
    prod._max_mm = L_
    retail, m10, _ = H.retail_notes(prod, PRICE, box=5.0, hw_note="(4 glasses + felt) ",
                                    box_note="padded gift box for paddle + glasses $5.00")
    b2b = copy.copy(prod)
    b2b._hw_cost = FELT
    b2b._blank_cost = prod._blank_cost
    btxt, bres = R.cost_notes(b2b, B2B_TIERS, box=B2B_PACK, unit="paddle", hw_note="(felt dots, no glasses) ",
                              box_note=f"sleeve + carton share ${B2B_PACK:.2f}")
    btxt = btxt.replace("## B2B quantity-tier pricing (ESTIMATE)",
                        "## Breweries: paddle only, quantity tiers (ESTIMATE)")
    prod.process_notes = (
        f"Profit-designed round 13 kit, two markets from one file. Prices are guesses: engraved flight paddles "
        f"with 4 glasses sell for ~$35-65 on Etsy (home-bar gifts); breweries buy branded hardwood paddles at ~$25-45 each "
        f"in quantity. Built from the written concept (no concept picture this round).\n\n"
        f"No laser cutting: a bought paddle, engraved on the handle only (one compact two-line block, "
        f"{H.eng_lines(prod)} billed). Home-bar set: {H.headline(prod, PRICE, box=5.0)}. Breweries at 10 paddles: "
        f"**{bres[0][3] * 100:.1f}% at ${bres[0][1]}**.\n\n"
        f"Check with the engraver: the paddle is 17 in long; it must fit their bed (Pololu's 12 x 20 in bed is "
        f"fine) and be jigged so the handle sits square.\n\n"
        f"{retail.replace('## Cost and margin (ESTIMATE)', '## Home bar: paddle + 4 glasses (ESTIMATE)')}\n{btxt}\n{TOUCH}")
    return prod
