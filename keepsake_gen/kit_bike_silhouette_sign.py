"""Profit kit (round 14, #178): a walnut wall sign with a realistic cut-out road-bike silhouette (classic steel
road-bike geometry, no brand) and engraved "RIDE ON".

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 178 (built from the text). Andrew asked for a REAL
vehicle silhouette: the bike is drawn from real frame geometry in r14_home2.road_bike / BIKE:
56 cm (c-t) lugged steel frame, 73 deg seat and head angles, 555 mm level top tube, 410 mm chainstays,
70 mm BB drop, 45 mm fork rake, 700c x 25 wheels (622 mm bead seat, ~672 mm tyre OD), which gives a
985 mm wheelbase; tubes at their real diameters (25.4 / 28.6 mm main tubes, 16-19 mm stays), quill stem,
drop bar with brake hoods, side-pull calipers, 52T chainring with a 5-arm spider, 170 mm crank, saddle on
its post. No logo, no decals, no brand-specific shapes.

  sign   ONE walnut 3.2 part: the bike silhouette (everything above is cut-through geometry - the wall shows
         through the frame triangles and wheels) standing on a 26 mm ground bar. RIDE ON is engraved on the
         bar; two 4.5 mm screw holes at the bar ends hang it.
  bought 2 x #6 brass pan-head screws + wall plugs.

World: wall y = 0, front toward -Y, bar bottom at z = 0, mm.
"""
from shapely.ops import unary_union

import geom as G
import r13_home as HM
import r14_home2 as H
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "bike-silhouette-sign"
TEXT = "RIDE ON"
MAT = "walnut_3"
t = T(MAT)
WIDTH = 345.0            # bike length tyre-to-tyre (mm); the bar adds BAR_EXT each side
BAR_H, BAR_EXT = 26.0, 22.0
CAP = 12.0
HOLE_D = 4.5
PRICE = 89
HW_COST = 0.30           # ESTIMATE: 2 brass screws + plugs
BOX = 4.0                # flat rigid mailer + card (the sign is under 450 mm)


def sign():
    g, info = H.road_bike(WIDTH, bar_h=BAR_H, bar_ext=BAR_EXT, min_w=2.6)
    W = g.bounds[2]
    holes = unary_union([G.circle(x, BAR_H / 2, HOLE_D / 2, 24) for x in (11.0, W - 11.0)])
    g = g.difference(holes).buffer(0)
    txt, _ = HM.bold_text(TEXT, "sans_bold", CAP, W / 2, 0.0, tracking=3.0)
    txt = G.fit_block_center(txt, W / 2, BAR_H / 2)
    info.update(pieces=H.pieces(g), web=H.web(g))
    return g, txt, info


@product
def bike_silhouette_sign():
    shape, eng, info = sign()
    assert info["pieces"] == 1 and info["web"] >= 2.0, (info["pieces"], info["web"])
    W, Ht = shape.bounds[2], shape.bounds[3]
    part = Part("sign", MAT, shape, engrave=eng, poses=[upright(0.0, 0.0, 0.0)],
                note="Walnut 3.2 bike silhouette sign: cut the outline and every window (frame triangles, wheels, "
                     "chainring, bar), the 2 screw holes; engrave RIDE ON on the ground bar. One piece.")
    comps = [Component("screw_head", "cyl", (4.2, 2.0), "brass",
                       [Pose((x, -t, BAR_H / 2), (90, 0, 0)) for x in (11.0, W - 11.0)])]
    s = info["scale"]
    prod = Product(
        SLUG, "Road Bike Silhouette Sign (RIDE ON)", PRICE, "home",
        f"Walnut wall sign {W:.0f} x {Ht:.0f} x {t} mm ({W / 25.4:.1f} x {Ht / 25.4:.1f} in): a classic steel road "
        f"bike cut as one silhouette at 1:{1 / s:.1f} scale, standing on a ground bar engraved '{TEXT}'.",
        [part], components=comps, camera="wall", stand="wall", priority=1,
        hardware=["2 x #6 x 1 in brass pan-head screws + 2 wall plugs"],
        assembly=[
            "Hold the sign on the wall, level the ground bar, and mark the two holes at the bar ends.",
            "Drill and fit the wall plugs (or screw into a stud), then screw the sign on - snug only, walnut ply "
            "cracks if the screws are forced.",
            "Optional: a coat of furniture wax brings up the walnut grain (wipe on, buff off after 10 minutes).",
        ],
        sample_text=TEXT,
        personalization="Stock design. Option: a name or a club in place of RIDE ON (same 12 mm caps, up to ~16 "
                        "characters).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = W
    P = info["points"]
    head = HEAD.format(s=s, inv=1 / s, wb=P["wheelbase"], W=W, H=Ht, web=info["web"],
                       cut=shape.boundary.length / 25.4)
    H.finish(prod, PRICE, head, TOUCH, box=BOX,
             market="Etsy / cycling-gift wooden or metal bike wall art 15-18 in sells for about $55-120",
             hw_note="(2 screws + plugs) ")
    return prod


HEAD = """Profit-designed round 14 kit. The price ($89) is my guess. Built from the written concept (no concept picture this round).

**Real geometry, not a drawn guess.** `r14_home2.BIKE` holds a classic 56 cm lugged steel road frame: seat tube 560 mm c-t at 73 deg, head tube 150 mm at 73 deg, level 555 mm top tube, 410 mm chainstays, 70 mm BB drop, 45 mm fork rake, 700c x 25 wheels. `bike_points()` solves the frame from those numbers (BB from chainstay + drop, seat-tube top from the seat angle, head tube from the top tube, front axle from the steering axis + rake), giving a {wb:.0f} mm wheelbase. Tube widths are the real diameters (25.4 / 28.6 mm main tubes, 16 / 19 mm stays, 26.8 mm seat post), scaled 1:{inv:.1f} and never under 2.6 mm. Parts drawn as cut-through geometry: tyre + rim band, hubs, all 8 frame tubes and stays, raked fork, quill stem, drop bar with hoods, side-pull brake calipers (front on the fork crown, rear on the seat-stay bridge - they also tie the rims to the frame, exactly where a real caliper meets the rim), 52T chainring with 5 spider arms and teeth, 170 mm crank + pedal, chain runs, saddle and post. No spokes (a rim-only wheel; 32 spokes at 1:{inv:.1f} would be hairlines and would double the cut length). No brand or logo.

Sign: {W:.0f} x {H:.0f} mm, ONE piece (checked in code), minimum web {web:.1f} mm (rule 2 mm); the tyres flatten onto the 26 mm ground bar like a real contact patch. Cut length {cut:.0f} in is the main cost; RIDE ON is the only engraving (~2 sq in).

**Test cut:** the thinnest members are the chain runs and the brake-caliper arms (~2.6 mm). Cut one sign and check they survive de-masking; if not, set `min_w=3.0` in `road_bike()` (slightly chunkier tubes, +~2% cut).
"""

TOUCH = [
    ("Cut + engrave the sign (walnut 3.2), add 2 screws + plugs, ship flat in a rigid mailer", "Fabricator (e.g. Pololu)",
     "Same file every order; no finish"),
    ("Screws + wall plugs", "Hardware supplier, drop-shipped to the fabricator", "Stock items"),
    ("Nothing", "Andrew", "Not personalised by default"),
    ("Hang it", "Customer", "Drill + 2 screws"),
]
