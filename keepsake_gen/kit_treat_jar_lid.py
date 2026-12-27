"""Profit kit (round 13, #154): bought glass treat jar with a wood lid engraved "BISCUIT'S TREATS" and a bone.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 154 (no concept picture yet; built from the text).

NO laser-cut parts. The product is a BOUGHT glass storage canister (about 1.2 L, 110 mm outside diameter, 140 mm
glass + 18 mm wood lid with a silicone seal). The engraver lifts the lid off and engraves its top only: the dog's
name with "'S", "TREATS" and a solid bone, in bold sans, inside an 84 mm circle.

Parameters: NAME ("BISCUIT"), WORD ("TREATS").
World: jar standing on the counter, centred on the origin, mm, z up.
"""
import math
import random

from shapely import affinity
from shapely.ops import unary_union

import geom as G
import model
import r13_home as H
from model import Component, Part, Pose, Product
from products import product

SLUG = "treat-jar-lid"
NAME = "BISCUIT"
WORD = "TREATS"

JAR_R, GLASS_T, JAR_H = 55.0, 3.5, 140.0     # glass body
LID_R, LID_T = 54.0, 18.0                    # wood lid (sits in the neck on a silicone seal)
ENG_R = 43.0                                 # engraving stays inside this circle (flat top, eased rim)
PRICE = 38
BLANK_COST = 7.50     # ESTIMATE: 1.2 L glass canister with acacia/walnut-tone wood lid + seal, wholesale case of 12-24
HW_COST = 0.30        # ESTIMATE: care card + tissue
BOX_COST = 4.75       # ESTIMATE: kit box + card ($4) + a moulded-pulp / bubble insert for the glass ($0.75)
model.MATERIALS.setdefault("wood_jar_lid_blank", dict(
    t=LID_T, label="Glass canister ~1.2 L (110 mm dia x 158 mm) with solid acacia (walnut-tone) wood lid and silicone "
                   "seal (bought blank; lid top engraved only)", render="walnut", laser=False))
model.MATERIALS.setdefault("glass_jar_body_blank", dict(
    t=JAR_H, label="Glass body of the bought canister (no processing; outline for reference)", render="glass",
    laser=False))


def engrave(name=NAME, word=WORD):
    w1 = 2 * math.sqrt(ENG_R ** 2 - 18.0 ** 2) - 4      # widest line that fits the circle at the line's top
    g1, _ = H.bold_text(f"{name}'S", "sans_bold", 10.5, 0.0, 6.0, max_w=w1)
    g2, _ = H.bold_text(word, "sans_bold", 10.5, 0.0, -10.0, max_w=2 * math.sqrt(ENG_R ** 2 - 10.0 ** 2) - 6)
    bone = H.bone(0.0, -25.0, 38.0, 13.0)
    g = unary_union([g1, g2, bone])
    assert g.within(G.circle(0, 0, ENG_R, 96)), "engraving runs past the lid's flat top"
    return g


def treats(seed=13, fill=88.0):
    """Biscuits packed in jittered hex layers up to `fill` mm (render props)."""
    rnd = random.Random(seed)
    out = []
    rmax, pitch, lh = JAR_R - GLASS_T - 7.5, 14.0, 6.5
    for li in range(int(fill / lh)):
        z = 5.0 + li * lh
        off = (li % 2) * pitch / 2
        for row in range(-4, 5):
            for col in range(-4, 5):
                x = (col + 0.5 * (row % 2)) * pitch + off + rnd.uniform(-2.5, 2.5)
                y = row * pitch * 0.866 + rnd.uniform(-2.5, 2.5)
                if math.hypot(x, y) > rmax:
                    continue
                out.append(Pose((x, y, z + rnd.uniform(-1.5, 1.5)),
                                (rnd.uniform(-35, 35), rnd.uniform(-35, 35), rnd.uniform(0, 180))))
    return [Component("treat_biscuit", "cyl", (7.0, 5.0), "pine", out[0::2]),
            Component("treat_biscuit_dark", "cyl", (6.5, 5.5), "oak_photo", out[1::2])]


NOTES_HEAD = """Profit-designed round 13 kit. No laser cutting and nothing to assemble: a bought glass canister whose wood
lid is engraved on top.

**Bought blank (spec for the supplier search):** glass storage canister about 1.2 L / 40 oz, 110 mm (4.3 in)
outside diameter, 140 mm glass + 18 mm wood lid (158 mm / 6.2 in overall), solid wood lid with a silicone seal ring,
flat lid top at least 90 mm across. This is the common "glass jar with acacia lid" kitchen canister sold wholesale
in cases. **Walnut-lidded versions exist but are scarcer; acacia is the realistic catalog lid** (mid-to-dark brown,
engraves dark like walnut). The render shows a walnut-tone lid.

**Engraving (bold, compact):** NAME'S and TREATS at 10.5 mm caps bold sans (2 mm+ strokes), a solid 38 x 13 mm bone,
all inside an 86 mm circle. Three small blocks, about 4 sq in billed.

**Food contact:** only the outside of the lid is engraved; the seal and the inside are untouched.

**Differences from the concept:** none in wording. The lid wood is acacia unless a walnut-lid supplier is found.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Canisters (cases) | Blank supplier, drop-shipped to the engraver | Glass: keep the supplier's divided cartons |
| Lift the lid off, engrave its top (lid in a 108 mm round pocket jig), refit, pack in the supplier carton + kit box | Trophy shop or fabricator that accepts customer-supplied blanks | No finish (lids come oiled; test the engraving contrast on one) |
| Per-order dog name into the SVG | Andrew | A web form that writes NAME and re-runs `python run_kits.py treat-jar-lid` removes it |
| Fill with treats | Customer | |

**Test before launch:** engrave one acacia lid to check contrast and the bone's fill; check that the lid's top is flat
(some lids are domed, which shifts focus at the rim).
"""


@product
def treat_jar_lid(name=NAME, word=WORD):
    yaw = -28.0                                      # turn the lid so the words face the camera
    lid_shape = G.circle(0, 0, LID_R, 96)
    lid = Part("jar_lid", "wood_jar_lid_blank", lid_shape, engrave=engrave(name, word),
               cut=False, poses=[Pose((0.0, 0.0, JAR_H + 1.0), (0, 0, yaw))],
               note="BOUGHT canister: engrave the WOOD LID TOP only (green circle = the 108 mm lid, for alignment). "
                    "Lift the lid off the jar first.")
    glass = Part("glass_body", "glass_jar_body_blank",
                 G.circle(0, 0, JAR_R, 96).difference(G.circle(0, 0, JAR_R - GLASS_T, 96)), cut=False,
                 poses=[Pose((0.0, 0.0, 4.0))],
                 note="Glass body of the bought canister: NO processing (outline for reference only).")
    comps = [Component("glass_bottom", "cyl", (JAR_R, 4.0), "glass", [Pose((0.0, 0.0, 0.0))]),
             Component("glass_neck_rim", "torus", (JAR_R - 1.8, 2.0), "glass", [Pose((0.0, 0.0, JAR_H + 2.0))]),
             Component("silicone_seal", "cyl", (LID_R - 0.5, 1.2), "cream", [Pose((0.0, 0.0, JAR_H - 0.2))])]
    comps += treats()
    summary = (f"Personalised treat jar, {2 * JAR_R:.0f} mm dia x {JAR_H + LID_T + 1:.0f} mm (4.3 x 6.2 in), about "
               f"1.2 L: a bought glass canister whose wood lid is engraved \"{name}'S {word}\" with a bone.")
    prod = Product(
        SLUG, "Dog Treat Jar", PRICE, "pet", summary, [lid, glass], components=comps,
        camera="top_3q", priority=1,
        hardware=["1 x glass canister ~1.2 L, 110 mm dia x 158 mm, with solid acacia (walnut-tone) wood lid and "
                  "silicone seal (bought blank), lid top engraved"],
        assembly=["Nothing to assemble: wash the glass, fill it with treats and press the lid on. Wipe the lid with a "
                  "damp cloth; do not soak it or put it in the dishwasher."],
        sample_text=f"{name}'S {word}",
        personalization="NAME (the pet's name, up to ~8 characters at full size; longer names shrink to fit the "
                        "lid) and WORD (TREATS by default; e.g. COOKIES, CHEWS).",
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"wood_jar_lid_blank": BLANK_COST, "glass_jar_body_blank": 0.0}
    prod._max_mm = JAR_H + LID_T
    notes, _, _ = H.profit_notes(prod, PRICE, "personalised dog-treat jars with engraved wood lids sell for about $25-45 "
                                 "on Etsy", box=BOX_COST, hw_note="(tissue, card) ")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod
