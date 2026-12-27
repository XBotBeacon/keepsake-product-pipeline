"""Niche kit (2026-12, remote workers' office door signs): WFH status door hanger with a rotating disc.

Concept: 09_Ideabook/image_queue/out/concept/wfh-status-flip-hanger/main.png - a tall walnut door hanger with
a handle slot at the top, "DANA'S OFFICE" engraved, and a round window in which a birch disc shows one
status word ("ON A CALL"); a black split pin sits at the top of the window.

Distinct from office-door-sign (B2B wall sign, 3 glued layers, IN USE / AVAILABLE slider, $84): this is a
2-part door-handle hanger for a home office, with a 4-way rotating word disc, at a $15-35 niche price.

Two laser parts + one bought split pin:
  face  walnut 3.2, 140 x 230 mm: handle slot, round window, pin hole above the window; the name is engraved.
  disc  birch 3, 137 mm: sits behind the face, pivots on the pin; four words engraved radially, 90 deg apart,
        so the word at the bottom reads upright in the window. Turn it by pushing the word sideways with a finger.

Why the window is 63 mm and not ~100 mm as in the concept: to show ONE word of four, the disc must pivot
outside the window and cover it, so disc radius >= pivot-to-window distance + window radius (about 2 x the
window radius). A disc hidden behind a 140 mm wide frame is at most ~137 mm, which caps the window at ~63 mm.
(The concept's pin-inside-the-window layout cannot turn: the disc would have to rotate in its own hole.)

World: hanger centred on x = 0, front toward -Y, bottom edge at z = 0, leaning back on a shelf, mm.
"""
import math

from shapely import affinity
from shapely.ops import unary_union

import costing
import geom as G
import r12_corp as R
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "wfh-status-flip-hanger"
NAME = "DANA'S OFFICE"
WORDS = ("ON A CALL", "FOCUS TIME", "COME IN", "BACK SOON")   # clockwise from the bottom
MAT_FACE, MAT_DISC = "walnut_3", "birch_3"
tf, td = T(MAT_FACE), T(MAT_DISC)

W, H, CR = 140.0, 225.0, 26.0            # frame size and corner radius
SLOT_W, SLOT_H, SLOT_TOP = 86.0, 30.0, 14.0   # handle slot (stadium), its top 14 mm below the frame top
DISC_R = 69.0                             # disc radius (1 mm reveal each side, hidden behind the face)
PIN_HOLE = 3.2                            # pin hole diameter (black split pin, shank ~2.5 x 0.8 mm)
PIN_WEB = 3.6                             # pin centre above the window edge (hole web = 2.0 mm)
LAP = 1.5                                 # disc overlap beyond the window's far edge
WIN_R = (DISC_R - PIN_WEB - LAP) / 2      # 31.95 mm -> 63.9 mm window
WIN_CZ = 68.0                             # window centre height (disc top 6 mm under the slot)
PIN_Z = WIN_CZ + WIN_R + PIN_WEB          # pivot height
NAME_CAP, NAME_MAXW = 10.0, 116.0
WORD_CAP, WORD_MIN, WORD_MAXW = 6.4, 6.0, 46.0   # word caps: 6.4 mm, shrunk toward 46 mm wide, never under 6 mm
FONT = "clean_bold"                       # Outfit SemiBold (OFL), bold sans like the concept
BOLD = 0.2                                 # outline offset (mm): faux-bold to match the concept's heavy type
HW_COST = 0.10                            # ESTIMATE: black split pin (paper fastener) bought in 100s
BOX_COST = 1.50                           # ESTIMATE: flat mailer + printed card
PRICE = 44.0


# ------------------------------------------------------------------ geometry (frame coords, lower-left 0,0)
def stadium(w, h, cx, cy):
    return G.rrect(w, h, h / 2 - 0.01, cx - w / 2, cy - h / 2, res=24)


def face_shape():
    body = G.rrect(W, H, CR, res=16)
    slot = stadium(SLOT_W, SLOT_H, W / 2, H - SLOT_TOP - SLOT_H / 2)
    win = G.circle(W / 2, WIN_CZ, WIN_R, res=64)
    hole = G.circle(W / 2, PIN_Z, PIN_HOLE / 2, res=16)
    return body.difference(unary_union([slot, win, hole]))


def face_engrave(name=NAME):
    base = PIN_Z + 4.6 + 13.0                       # 13 mm above the pin head, as close as the concept
    g, fit = R.fit_text(name, FONT, NAME_CAP, W / 2, base, NAME_MAXW)
    return g.buffer(BOLD, quad_segs=4), fit


def word_cap(w):
    """Cap height for one word: WORD_CAP, or smaller to fit WORD_MAXW, but never under WORD_MIN (6 mm rule).
    At 6 mm the longest default word (FOCUS TIME) is ~50 mm, inside the 63.6 mm window chord."""
    return max(WORD_MIN, min(WORD_CAP, WORD_CAP * WORD_MAXW / G.text_width(w, FONT, WORD_CAP)))


def disc_engrave(words=WORDS):
    """Disc-local coords, pivot at (DISC_R, DISC_R). Word k is rotated k*90 deg about the pivot; the bottom
    word (k=0) is centred on the window centre and reads upright."""
    caps = [word_cap(w) for w in words]
    c = DISC_R
    out = []
    for k, (w, cap) in enumerate(zip(words, caps)):
        g = G.text(w, FONT, cap, c, c - (PIN_Z - WIN_CZ) - cap / 2, "center")
        out.append(affinity.rotate(g, k * 90.0, origin=(c, c)))
    return unary_union(out).buffer(BOLD, quad_segs=4), (min(caps), max(caps))


def disc_shape():
    return G.circle(DISC_R, DISC_R, DISC_R, res=96).difference(G.circle(DISC_R, DISC_R, PIN_HOLE / 2, res=16))


def build(name=NAME, words=WORDS, showing=0):
    eng, fit = face_engrave(name)
    deng, cap = disc_engrave(words)
    ang = -showing * 90.0                                  # turn the disc so word `showing` is at the bottom
    dshape = affinity.rotate(disc_shape(), ang, origin=(DISC_R, DISC_R))
    deng = affinity.rotate(deng, ang, origin=(DISC_R, DISC_R))
    xl = -W / 2
    parts = [
        Part("face", MAT_FACE, face_shape(), engrave=eng, poses=[upright(xl, tf, 0.0)],
             note=("Walnut 3.2 face: handle slot, 63.9 mm window, 3.2 mm pin hole; engrave the name on the top "
                   "(front) face.")),
        Part("disc", MAT_DISC, dshape, engrave=deng,
             poses=[upright(-DISC_R, tf + td, PIN_Z - DISC_R)],
             note=("Birch 3 disc: 3.2 mm centre hole; engrave the four words on the top (front) face. It sits "
                   "behind the face and turns on the split pin.")),
    ]
    head_r, head_h = 4.6, 2.2
    comps = [
        Component("split_pin_head", "cyl", (head_r, head_h), "black_metal",
                  [Pose((0.0, 0.0, PIN_Z), (90, 0, 0))],
                  note="Black split pin (paper fastener) 9 mm head, bought part"),
        Component("split_pin_shank", "cyl", (1.2, tf + td + 0.6), "black_metal",
                  [Pose((0.0, tf + td + 0.6, PIN_Z), (90, 0, 0))]),
        Component("split_pin_leg_L", "box", (9.0, 0.6, 2.4), "black_metal",
                  [Pose((-9.0, tf + td, PIN_Z - 1.2))]),
        Component("split_pin_leg_R", "box", (9.0, 0.6, 2.4), "black_metal",
                  [Pose((0.0, tf + td, PIN_Z - 1.2))]),
    ]
    return parts, comps, fit, cap


# ------------------------------------------------------------------ cost (costing.py method)
costing.EXTRAS.setdefault(SLUG, (HW_COST + BOX_COST, "black split pin, flat mailer + card"))


NOTES = """Retail kit for remote workers (home-office door). Niche typical price $18-35; our price ${price:.0f} (an estimate; ~25% above the niche's top price, the most the brief allows). Size 140 x 225 mm (spec 140 x 230: 5 mm off the height keeps the margin at 50% and matches the concept's proportions).

How it works: the birch disc sits behind the walnut face and pivots on a black split pin through the face just above the window. Four words are engraved 90 deg apart around the pivot, each centred {wd:.1f} mm below it, so whichever word is at the bottom fills the window and reads upright; the other three are hidden behind the walnut. Push the visible word sideways with a fingertip to turn the disc a quarter turn.

How it differs from the concept: (1) the window is {win:.0f} mm across, not ~100 mm. Showing one word of four needs a disc about twice the window's radius that pivots outside the window; a disc hidden behind the 140 mm frame caps the window at ~63 mm. (2) The pin head sits on the walnut just above the window (overlapping its edge), not on the disc inside the window: a disc pinned inside its own window could not turn. (3) Two layers, not the concept's three-ply look; the disc shows as a second layer at the edge.

Engraving (top faces only): name {ncap:.0f} mm caps Outfit SemiBold (OFL); disc words {wcap[0]:.1f}-{wcap[1]:.1f} mm caps (6 mm minimum; shorter words a little larger). All type is offset 0.2 mm (faux-bold) so it reads like the concept's heavy lettering; letter strokes are ~1.2-1.6 mm, as on every 6-10 mm cap kit.

**Vendor split.** The walnut face comes from **Ponoko** (Pololu has no walnut); the birch disc from Pololu (Baltic birch 3 mm). To make it one order, Ponoko can cut and engrave the disc in its birch ply 3 mm (same cost band); that is the recommended route (one vendor, one box). costing.py prices both at its Pololu-route rates (walnut rate is an ESTIMATE). No paint, no stain, no finishing. All-birch option: about $2 cheaper, but loses the walnut/birch contrast that sells it.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Customer name -> files | Andrew | Set NAME (and WORDS if the customer changes them) and re-run `python run_kits.py wfh-status-flip-hanger`; an order form + script would remove this |
| Cut and engrave face + disc, pack flat | Fabricator (Ponoko for both, or Ponoko walnut + Pololu birch) | No finishing |
| Black split pins | Hardware supplier, drop-shipped to the fabricator (bulk paper fasteners) | |
| Assemble (push pin through, spread legs), hang on the door handle | Customer (1 minute, no glue, no tools) | |
"""


@product
def wfh_status_flip_hanger():
    parts, comps, fit, cap = build()
    prod = Product(
        SLUG, "WFH Status Door Hanger", PRICE, "home",
        f"Work-from-home door hanger, {W:.0f} x {H:.0f} x {tf + td:.1f} mm: walnut hanger with a handle slot, "
        f"engraved \"{NAME}\", and a birch disc that turns behind a round window to show one status: "
        + ", ".join(WORDS) + ".",
        parts, components=comps, camera="front_3q", stand="table", lean=12.0, priority=1,
        hardware=["1 x black split pin (paper fastener), 9 mm head, 13-19 mm legs"],
        assembly=[
            "Lay the walnut face engraved side down. Lay the birch disc on it, engraved side down, so the hole in "
            "the disc lines up with the small hole above the window.",
            "Push the split pin through both holes from the engraved side of the walnut, then spread its two legs "
            "flat against the back of the disc. Don't squeeze it tight: the disc must turn freely.",
            "Turn the hanger over. Push the word in the window sideways with a fingertip until the status you want "
            "is upright in the window (a quarter turn per word).",
            "Hang it on the door handle through the slot at the top.",
        ],
        sample_text=f"{NAME} / " + " / ".join(WORDS),
        personalization="NAME (up to ~16 characters, shrinks to fit); four status words (up to ~10 characters each).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = H
    c10 = R.cost_per_unit(prod, 10, PRICE, box=BOX_COST)
    prod.process_notes = (NOTES.format(price=PRICE, wd=PIN_Z - WIN_CZ, win=2 * WIN_R, ncap=NAME_CAP * fit,
                                       wcap=cap)
                          + f"\n## Cost (costing.py method, batch of 10)\n\nUnit cost ${c10:.2f}, margin "
                            f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE:.0f}.\n\n" + TOUCH)
    return prod
