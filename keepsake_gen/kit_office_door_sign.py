"""B2B kit (round 12, #134): walnut office door sign with an IN USE / AVAILABLE slider.

Concept: 09_Ideabook/concepts/round12/134-office-door-sign.png (round12/PROMPT.md concept 134):
"CONFERENCE ROOM B" with a slide-in "IN USE / AVAILABLE" maple slider.

229 x 89 mm (9 x 3.5 in), three glued layers + a captive slider:
  face     walnut 3.2: ROOM engraved on the top (front) face; one window along the bottom.
  spacer   walnut 3.2: a closed pocket behind the window for the shutter.
  back     maple 3.2: "IN USE  /" and "AVAILABLE" engraved on its top (front) face; it shows through the
           window (the concept's maple strip).
  shutter  walnut 3.2, rides in the pocket and covers one of the two words; a small walnut thumb tab glued
           on its left end sits in the window, flush with the face (the concept's centre tab).
Slide the tab to the middle: AVAILABLE is covered, the sign reads IN USE /. Slide it to the left end: IN USE
is covered and the sign reads AVAILABLE. The shutter is captive (closed pocket), so it cannot fall out.
Mounting: two strips of VHB tape (no holes in the door).

World: sign on the door plane y = 9.6, front toward -Y, bottom edge at z = 0, mm.
"""
from shapely.ops import unary_union

import geom as G
import r12_corp as R
from builders import T, upright
from model import Part, Product
from products import product

SLUG = "office-door-sign"
ROOM = "CONFERENCE ROOM B"
STATES = ("IN USE", "AVAILABLE")
MAT_FACE = MAT_SPACER = MAT_SHUTTER = "walnut_3"
MAT_BACK = "maple_3"
t = T(MAT_FACE)

W, H = 228.6, 88.9
WIN_X0, WIN_X1, WIN_Z0, WIN_H = 22.0, 206.6, 12.0, 26.0
SHUT_L, SHUT_H, HIDE = 100.0, 34.0, 8.0
KNOB_W, KNOB_H = 10.0, 22.0
POCKET = (20.0, 217.0)
ROOM_CAP, STATE_CAP = 10.0, 7.5
HW_COST = 0.50                        # ESTIMATE: 2 VHB strips
TIERS = [(1, 129), (10, 84), (25, 81), (50, 79), (100, 77)]

SHUT_RIGHT_X = WIN_X1 + HIDE - SHUT_L     # shutter left edge when it covers AVAILABLE (sign reads IN USE /)
SHUT_LEFT_X = WIN_X0                      # shutter left edge when it covers IN USE (sign reads AVAILABLE)


def face_shape():
    return G.rect(W, H).difference(G.rrect(WIN_X1 - WIN_X0, WIN_H, 1.5, WIN_X0, WIN_Z0))


def spacer_shape():
    zc = WIN_Z0 + WIN_H / 2
    return G.rect(W, H).difference(G.rect(POCKET[1] - POCKET[0], SHUT_H + 1.0, POCKET[0], zc - (SHUT_H + 1) / 2))


def face_engrave(room):
    return R.fit_text(room, R.FONT_HEAD, ROOM_CAP, W / 2, H - 30.0, W - 30, 0.6)


def back_engrave(states=STATES):
    zb = WIN_Z0 + WIN_H / 2 - STATE_CAP / 2
    left_c = (WIN_X0 + SHUT_RIGHT_X) / 2 - 6.0
    right_c = (SHUT_LEFT_X + SHUT_L + WIN_X1) / 2
    g1 = G.text(states[0], R.FONT_HEAD, STATE_CAP, left_c, zb, "center", 0.6, max_w=60)
    slash = G.text("/", R.FONT_HEAD, STATE_CAP, SHUT_RIGHT_X - 9.0, zb, "center")
    g2 = G.text(states[1], R.FONT_HEAD, STATE_CAP, right_c, zb, "center", 0.6, max_w=SHUT_L - 24)
    return unary_union([g1, slash, g2])


def build(room=ROOM, states=STATES, showing="IN USE"):
    eng, fit = face_engrave(room)
    xl = -W / 2
    zc = WIN_Z0 + WIN_H / 2
    sx = SHUT_RIGHT_X if showing == states[0] else SHUT_LEFT_X
    parts = [
        Part("face", MAT_FACE, face_shape(), engrave=eng, poses=[upright(xl, t, 0.0)],
             note="Walnut 3.2 face: room name engraved on the top (front) face; slider window."),
        Part("spacer", MAT_SPACER, spacer_shape(), poses=[upright(xl, 2 * t, 0.0)],
             note="Walnut 3.2 spacer: closed pocket for the shutter (not visible)."),
        Part("back", MAT_BACK, G.rect(W, H), engrave=back_engrave(states), poses=[upright(xl, 3 * t, 0.0)],
             note="Maple 3.2 back: IN USE / AVAILABLE engraved on the top (front) face, seen through the window."),
        Part("shutter", MAT_SHUTTER, G.rrect(SHUT_L, SHUT_H, 1.0),
             poses=[upright(xl + sx, 2 * t, zc - SHUT_H / 2)],
             note="Walnut 3.2 shutter: slides in the pocket and covers one word."),
        Part("thumb_tab", MAT_SHUTTER, G.rrect(KNOB_W, KNOB_H, 1.5),
             poses=[upright(xl + sx, t, zc - KNOB_H / 2)],
             note="Walnut 3.2 thumb tab, glued to the shutter's left end; it sits in the window."),
    ]
    return parts, fit


NOTES_HEAD = """B2B kit for offices, clinics and co-working spaces (ordered per floor). Prices are guesses (wood room signs with occupancy sliders ~$45-95).

How it differs from the concept: in the concept both words show with a small walnut tab between them. Here the slider actually works: a walnut shutter behind the face covers the word that does not apply, and its thumb tab (the concept's tab) sits in the window. The maple strip is the sign's maple back layer, engraved, so no separate insert is needed.

Engraving (top faces only): room name 10 mm caps bold sans on the face; IN USE / AVAILABLE 7.5 mm caps on the maple back.

Test fit: the walnut 3.2 shutter rides in a walnut 3.2 pocket (same nominal stock, the pocket is closed by the face and back). Cut the shutter from the thinnest walnut 3.2 sheet in the batch; it must slide with a fingertip. A rub of candle wax on the shutter helps.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut and engrave 5 parts, pack flat | Fabricator (e.g. Pololu) | Walnut 3.2 + maple 3.2. No finishing |
| VHB strips | Hardware supplier, drop-shipped to the fabricator | |
| Room names -> files | Andrew | Set ROOM and re-run `python run_kits.py office-door-sign`; a room-list form would remove it |
| Glue the layers with the shutter inside, stick on the door | Customer (15 min + glue time) | |
"""


@product
def office_door_sign():
    parts, fit = build()
    prod = Product(
        SLUG, "Office Door Sign with Slider", TIERS[1][1], "corporate",
        f"Office door sign, {W:.0f} x {H:.0f} x {4 * t - t:.1f} mm (9 x 3.5 in): walnut sign engraved \"{ROOM}\" with a "
        "working IN USE / AVAILABLE slider over a maple strip.",
        parts, camera="wall", stand="wall", priority=1,
        hardware=["2 x VHB double-sided mounting strips 19 x 75 mm"],
        assembly=[
            "Glue the thumb tab onto the left end of the shutter (either face), edges flush. Let it set 10 minutes.",
            "Lay the face engraved side down. Spread wood glue thinly on its back, keeping 5 mm clear of the window, "
            "and lay the spacer on it, edges flush.",
            "Drop the shutter into the pocket, tab down so it pokes into the window.",
            "Spread glue on the spacer (not in the pocket) and lay the maple back on it, engraved side down. Press "
            "under books for 1 hour. Check the shutter slides.",
            "Stick the two VHB strips on the back and press the sign onto the clean, dry door for 30 seconds.",
            "Slide the tab to the middle for IN USE, to the left end for AVAILABLE.",
        ],
        sample_text=f"{ROOM} / {STATES[0]} / {STATES[1]}",
        personalization="ROOM (up to ~20 characters); STATES can be changed (e.g. OCCUPIED / VACANT).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = W
    notes, _ = R.cost_notes(prod, TIERS, box=4.0, unit="sign", hw_note="(VHB strips) ")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod
