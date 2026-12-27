"""Profit kit (round 14, #169): baby milestone discs, a set of 12 maple rounds engraved "1 MONTH" ... "12 MONTHS".

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 169 (built from the text): a set of 12 maple discs, each
engraved with one bold number plus a word, one beside a sleeping baby's blanket (monthly photo props).

  disc  x12, BOUGHT unfinished maple rounds 3 in x 1/4 in (no laser cutting at all). Each is engraved on one face
        with its number in bold sans (16 mm cap) over the word MONTH / MONTHS (6 mm cap, 2 mm strokes).

Not personalised (the same 12 discs every order), so no CSV batch. The engraving is kept to two small blocks per
disc (the cost driver: $1/sq in of each block's box).
World: the 12 discs laid out on a blanket on the floor, mm, z up.
"""
from shapely.ops import unary_union

import geom as G
import r13_home as H
import r14_family as F
from model import Component, Part, Pose, Product
from products import product

SLUG = "baby-milestone-discs"
MAT = "maple_round_3in_blank"
D = 76.2                        # 3 in round
T_DISC = 6.4
NUM_CAP, WORD_CAP = 16.0, 6.0
PRICE = 46.0
BLANK_COST = 0.45               # ESTIMATE: 3 in x 1/4 in unfinished maple rounds, 50-100 packs (~$0.35-0.60 each)
HW_COST = 0.0
BOX = 3.0                       # ESTIMATE: 4 x 6 in kraft box + tissue + card (12 small discs)


def disc_engrave(n):
    word = "MONTH" if n == 1 else "MONTHS"
    c = D / 2
    num, _ = H.bold_text(str(n), "sans_bold", NUM_CAP, c, 0.0, tracking=1.0)
    num = G.fit_block_center(num, c, c + 6.0)
    w, _ = H.bold_text(word, "sans_bold", WORD_CAP, c, 0.0, tracking=1.2)
    w = G.fit_block_center(w, c, c - 13.0)
    return unary_union([num, w])


def disc_part(n, poses):
    return Part(f"disc_{n:02d}", MAT, G.circle(D / 2, D / 2, D / 2, 96), engrave=disc_engrave(n), cut=False,
                poses=poses,
                note=f"Bought 3 in maple round, engrave '{n} {'MONTH' if n == 1 else 'MONTHS'}' centred on the better "
                     "face (outline = jig reference only, not cut).")


NOTES_HEAD = """Profit-designed round 14 kit: no laser cutting. The 12 discs are BOUGHT 3 in x 1/4 in unfinished maple rounds; the laser only engraves them, so the job can go to a local trophy shop (or the fabricator) with a simple 12-up jig. Each disc has two small engraved blocks: the number in bold sans at 16 mm cap height and the word MONTH / MONTHS at 6 mm caps with 2 mm strokes (the bold-engraving rule). The gap between them is over 4 mm so they are billed as two small boxes, not one big one.

Wording exact: "1 MONTH", "2 MONTHS" ... "12 MONTHS" (one bold number plus a word).

**Margin: this kit does NOT reach 50% at a market price.** At $46 it makes ~42% at batch 10. Engraving is ~60% of the cost (16 sq in billed per set at the estimated $1/sq in), and the 12 bought rounds, box and fees are already minimal. I tried a 20 mm number (34% at $44) and 14 mm (42.5% at $44, but the number no longer looks "bold" on a 3 in disc). 50% needs about $53, above what most buyers pay for a disc set ($25-50), OR an engraving quote of about $0.78/sq in or less (a trophy shop that bills by machine time will likely beat $1/sq in on 12 tiny blocks), OR in-house engraving. Recommendation: get the trophy-shop quote for the 12-disc jig before listing; list at $46. Tried and rejected: cut-through stencil numbers (round 13 rule) on discs cut from 3.2 ply. That adds ~184 in of cut per set (12 circles + numerals) and gives -26% at $39 / -7% at $46 in maple 3.2 (+2% at $46 in birch 3.2; 2.5 in discs 8% at $46). Engraving on bought rounds stays far cheaper.

Decisions for Andrew:
- **Bought rounds instead of cut discs.** Cutting 12 discs from maple ply would add ~$22 of cut length per set; the bought rounds cost ~$5.40 per set.
- **3 in discs, not 4 in**: a 4 in disc invites a bigger number, and the engraving is the main cost. 3 in still reads clearly in a phone photo next to a baby.
- **Engraving recipe** (fabricator / trophy shop): raster at a depth that gives a dark brown, not black, fill on maple; mask with transfer tape if the rounds char at the edges of the strokes, no finish needed.
- Blank quality varies by supplier: ask for "sanded, kiln-dried hard maple, 1/4 in" and reject rounds with end-grain checks.

Related catalog item: none (the catalog has no milestone set).
"""

TOUCH = [
    ("Buy the maple rounds", "Blank supplier, drop-shipped to the engraver", "100-pack covers 8 sets"),
    ("Engrave the 12 discs in a jig, pack with tissue and a card", "Local trophy shop or the fabricator",
     "Same 12 files every order; no personalisation"),
    ("Nothing per order", "Andrew", "No CSV, no per-order files"),
    ("Use one disc per month in the baby's photo", "Customer", ""),
]


@product
def baby_milestone_discs():
    parts = []
    # 4 x 3 grid on a blanket, slightly scattered; disc 1 front left
    pitch = D + 22.0
    for n in range(1, 13):
        r, c = divmod(n - 1, 4)
        x = -1.5 * pitch + c * pitch - D / 2 + (6.0 if r % 2 else 0.0)
        y = (1 - r) * pitch - D / 2
        parts.append(disc_part(n, [Pose((x, y, 4.0), (0, 0, (n * 7) % 11 - 5))]))
    comps = [Component("blanket", "box", (560.0, 420.0, 4.0), "cream", [Pose((-280.0, -210.0, 0.0))]),
             Component("blanket_fold", "box", (560.0, 70.0, 16.0), "cream", [Pose((-280.0, 150.0, 4.0))])]
    summary = (f"Baby milestone discs, set of 12: bought maple rounds {D:.0f} mm (3 in) x {T_DISC} mm, engraved "
               "\"1 MONTH\" to \"12 MONTHS\" with a bold number and a word, for monthly photos.")
    prod = Product(
        SLUG, "Baby Milestone Discs (set of 12)", PRICE, "family", summary, parts, components=comps,
        camera="top_3q", stand="table", priority=1,
        hardware=["12 x unfinished hard maple wood rounds 3 in (76 mm) x 1/4 in (6.4 mm), sanded (bought blanks, "
                  "engraved by us)"],
        assembly=[
            "Nothing to assemble: each disc is ready to use.",
            "Each month, lay the matching disc beside (never on or in reach of the mouth of) your sleeping baby and "
            "take the photo; put the disc away afterwards.",
            "Optional: wipe the discs with a food-safe oil once; never soak them.",
        ],
        sample_text="1 MONTH / 2 MONTHS / ... / 12 MONTHS",
        personalization="None (the same 12 discs every set).",
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {MAT: BLANK_COST}
    prod._max_mm = D
    return F.finish(prod, PRICE, NOTES_HEAD, TOUCH, box=BOX,
                    market="wooden baby milestone disc sets of 12 sell for about $25-50 on Etsy; engraved hardwood "
                           "sets mostly $35-50",
                    hw_note="(none; the rounds are counted as blanks) ")
