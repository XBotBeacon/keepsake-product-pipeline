"""Per-unit cost and margin model -> 07_Manufacturing/cost_model.xlsx (+ .csv).

Costs are built bottom-up from the real part geometry (sheet area, cut length,
engraving area) using the vendor rates in RATES below. Every rate carries a
status: VERIFIED (read on the vendor's own page 2026-10-24, see
07_Manufacturing/research/vendor_research_2026-10-24.md) or ESTIMATE.
Edit the Rates sheet in the workbook; the Parts and Products sheets are formulas.
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

from shapely.ops import unary_union  # noqa: E402

import products  # noqa: E402
import products2  # noqa: E402,F401
from geom import polys  # noqa: E402
from model import MATERIALS  # noqa: E402

OUT = os.path.join(ROOT, "07_Manufacturing")
POL = "https://www.pololu.com/docs/0J24/2"
SCS = "https://sendcutsend.com/materials/woods"

# material key -> (route, $/sq ft, cut $/linear in, status, source/comment)
RATES = {
    "birch_3":         ("Pololu", 3.0, 0.15, "VERIFIED $/sqft; cut rate = Pololu 3 mm acrylic rate used as proxy", POL),
    "birch_6":         ("Pololu", 5.0, 0.25, "ESTIMATE (Pololu publishes only 3 mm birch)", POL),
    "birch_6_sage":    ("Pololu", 5.0, 0.25, "ESTIMATE", POL),
    "birch_12":        ("SendCutSend", 8.0, 0.30, "ESTIMATE (SendCutSend prices only in its instant quote)", SCS),
    "walnut_3":        ("Pololu", 8.0, 0.15, "ESTIMATE (hardwood: Pololu special-orders, no price)", POL),
    "walnut_6":        ("Pololu", 10.0, 0.25, "ESTIMATE (hardwood: Pololu special-orders, no price)", POL),
    "maple_3":         ("Pololu", 8.0, 0.15, "ESTIMATE", POL),
    "maple_6":         ("Pololu", 10.0, 0.25, "ESTIMATE", POL),
    "acrylic_clear_3": ("Pololu", 5.0, 0.15, "VERIFIED (both rates)", POL),
    "acrylic_clear_6": ("Pololu", 10.0, 0.25, "VERIFIED $/sqft; cut rate ESTIMATE", POL),
    "acrylic_gold_3":  ("Pololu", 9.0, 0.15, "ESTIMATE (mirror acrylic)", POL),
    "acrylic_white_3": ("Pololu", 5.0, 0.15, "VERIFIED as 3 mm acrylic", POL),
    "hardboard_3":     ("Pololu", 2.0, 0.15, "VERIFIED as 1/8 in MDF; cut ESTIMATE", POL),
    "rowmark_navy_gold": ("Local trophy shop", 13.0, 0.15, "ESTIMATE (two-tone sheet ~$25 per 12x24)", "local quote"),
    "alu_black_1_6":   ("SendCutSend", 15.0, 0.20, "ESTIMATE incl. powder coat", "https://sendcutsend.com/pricing/"),
    "alu_brushed_1_6": ("SendCutSend", 12.0, 0.20, "ESTIMATE", "https://sendcutsend.com/pricing/"),
    "alu_brushed_0_8": ("SendCutSend", 9.0, 0.15, "ESTIMATE", "https://sendcutsend.com/pricing/"),
    "anod_gold_0_5":   ("Local trophy shop", 10.0, 0.10, "ESTIMATE (AlumaMark-type sheet, sheared)", "local quote"),
}
# bought blanks (engrave only): $ each
BLANKS = {
    "anod_tag_blank":  (1.60, "UNVERIFIED (JPPlus 25-pack $36.94-43.40)", "https://www.jpplus.com/blanks/pets"),
    "brass_plate":     (3.00, "ESTIMATE", "trophy-shop stock"),
    "walnut_board_19": (19.96, "VERIFIED (MakerFlo, case of 10)", "https://makerflo.com/products/walnut-wood-cutting-board-14-x-10"),
    "maple_block_44":  (2.50, "ESTIMATE", "craft/wholesale blocks"),
    "leather_cover":   (18.00, "ESTIMATE (blank leatherette guest book)", "wholesale"),
    "pine_board_19":   (12.00, "ESTIMATE (cedar/poplar 1x8, 18 in)", "home centre"),
}
ENGRAVE_PER_SQIN = 1.00          # Pololu "from $1 per square inch" - VERIFIED rate, area basis unclear
UV_SETUP, UV_SQFT = 50.0, 15.0   # Pololu UV print - VERIFIED
ROUTE_MIN = {"Pololu": 25.0, "SendCutSend": 39.0, "Local trophy shop": 20.0}
ROUTE_MIN_EXTRA_MAT = {"Pololu": 15.0}   # each additional material in the same order
WASTE = 1.15                     # nesting / sheet waste factor on part bounding-box area
PAYMENT_FEE = (0.029, 0.30)      # card processing (Stripe/Shopify-type)

# hardware, finishing, packaging per unit (ESTIMATES) - see each product README
EXTRAS = {
    "engraved-award": (3.0, "glue, epoxy, oil, box"), "sport-plaque": (5.5, "tape, easel, box"),
    "couples-plaque": (5.5, "tape, easel, box"), "baby-stats-plaque": (5.5, "paint, glue, easel, box"),
    "baby-blessing-plaque": (4.5, "finish, easel, box"), "milestone-plaque": (6.0, "2 photo prints, glue, hanger, box"),
    "dorm-nameplate": (3.0, "strips, oil, mailer"), "pet-memorial": (6.0, "photo print, easel, box"),
    "family-sign": (4.0, "hanger, oil, box"), "house-sign-wood": (8.0, "spar urethane, paint, screws, box"),
    "house-sign-metal": (7.0, "VHB, screws, box"), "nursery-sign": (5.0, "paint, mailer box"),
    "signed-wedding-board": (12.0, "paint pens, lacquer, hanger, large box"),
    "table-designators": (1.5, "packaging share"), "save-the-date-magnet": (0.8, "magnet, sleeve"),
    "save-the-date-ornament": (0.6, "ribbon, sleeve"), "class-ornament": (1.2, "ribbon, box"),
    "family-ornaments": (2.0, "ribbons, box"), "metal-ornament": (1.2, "ribbon, box"),
    "class-keychain": (1.0, "ring, bag"), "grad-cap-topper": (2.0, "epoxy, tape, mailer"),
    "graduation-cards": (0.6, "envelope"), "custom-collar-tag": (0.8, "ring, bag"),
    "pet-silhouette-wall-art": (5.0, "glue, hanger, box"), "dog-bowl-holder": (19.0, "2 stainless bowls, poly, box"),
    "hospital-bracelet-box": (4.0, "glue, oil, felt, box"), "in-loving-memory-box": (5.0, "glue, oil, liner, box"),
    "recipe-box": (5.0, "glue, oil, cards, box"), "wine-anniversary-box": (7.0, "glue, oil, ribbon, box"),
    "keepsake-ring-box": (5.0, "velvet insert, magnets, box"), "playing-card-holder": (3.0, "glue, oil, box"),
    "tassel-shadow-box": (7.0, "photo print, hanger, pins, box"), "wedding-shadow-box": (7.0, "hanger, pins, box"),
    "family-shadow-box": (8.0, "3 prints, hanger, pins, box"), "memorial-shadow-box": (7.0, "print, hanger, box"),
    "anniversary-shadow-box": (7.0, "2 prints, hanger, box"), "graduation-portrait": (5.0, "hanger, box"),
    "family-tree-wall-art": (5.0, "glue, hanger, box"), "height-chart-ruler": (6.0, "hangers, glue, long box"),
    "engraved-cutting-board": (3.0, "board oil, box"), "custom-toy-blocks": (2.0, "finish, box"),
    "game-night-coasters": (2.5, "cork dots, oil, box"), "genealogy-coasters": (2.5, "cork, oil, box"),
    "photo-puzzle": (2.0, "bag, box"), "wedding-cake-topper": (2.0, "sleeve, box"),
    "acrylic-cake-topper": (2.0, "sleeve, box"), "engraved-guest-book": (3.0, "box"),
}
# niche-list kits (2026-12, coordinator adds one line per finished build)
EXTRAS.update({
    "dog-memorial-collar-frame": (5.45, "peg, hanging strips, glue, box + card"),
    "race-medal-bib-pr-hanger": (6.10, "2 sawtooth hangers, glue tube, flat mailer + card"),
    "coach-homeplate-signature-plaque": (4.35, "glue, felt dots, card, mailer"),
    "baby-birth-stat-plaque": (4.35, "glue sachet, felt dots, card, mailer"),
    "teacher-layered-apple-name-sign": (2.75, "glue sachet, flat mailer + card"),
    "first-home-house-ornament": (1.14, "jute cord 30 cm, wood-glue sachet, kraft ornament box + card"),
    "str-host-wifi-sign": (2.0, "glue sachet, 4 felt dots, flat mailer + card"),
    "baby-first-christmas-bauble": (1.22, "red cotton ribbon 30 cm, wood-glue sachet, kraft ornament box + card"),
    "chess-rating-ladder": (3.41, "glue sachet, 12 removable glue dots, sawtooth hanger, plate stand, flat mailer + card"),
    "chess-rating-ladder-tab": (0.9, "2 removable glue dots, stiff card envelope + card"),
    "callsign-desk-sign": (2.25, "glue sachet, 4 felt dots, flat mailer + card"),
    "senior-oar-blade": (3.75, "5/8 x 12 in birch dowel, glue + epoxy sachets, 2 felt dots, 470 mm kraft mailer + card"),
    "signing-day-commit-board": (2.25, "glue sachet, 4 felt dots, printed card + placement guide, flat mailer"),
    "no-nail-door-plaque": (1.9, "wood-glue sachet, 2 felt dots, flat mailer + card"),
    "first-salute-coin-plaque": (3.0, "3 screws, plate stand, sawtooth hanger, glue sachet, foam dot, flat mailer + card"),
    "sourdough-starter-tag-tracker": (1.55, "cotton cord 80 cm, Chicago screw, wood-glue sachet, kraft gift box + feeding card"),
    "thousand-point-ball-plaque": (2.4, "glue sachet, 2 felt dots, flat mailer + card"),
    "dog-of-honor-sign": (1.6, "60 cm white satin ribbon 5/8 in, wood-glue sachet, placement card, flat mailer"),
    "married-years-memorial": (2.25, "wood-glue sachet, 4 felt dots, kraft gift box + card"),
    "dealer-delivery-keytag": (0.95, "steel split ring 25 mm, wood-glue sachet, kraft gift box"),
    "dealer-delivery-keytag-pack": (0.1, "steel split ring 25 mm, share of 25-pack kraft box"),
    "academy-class-plaque": (2.65, "glue sachet, 4 felt dots, sawtooth hanger, flat mailer + card"),
    "tail-hair-memorial": (3.0, "wood-glue sachet, 2 pairs removable hanging strips, 4 felt dots, flat mailer + hair-prep card"),
    "unity-puzzle-frame": (2.70, "wood-glue sachet, 8 glue dots, mini plate stand, 4 felt dots, organza bag for the pieces, flat kit mailer + card"),
    "dispatcher-headset-desk-sign": (2.25, "glue sachet, 4 felt dots, flat mailer + card"),
    "collar-pinning-rank-plaque": (3.15, "8 split rings 15 mm, glue sachet, 4 bumper dots, sawtooth hanger, flat mailer + card"),
    "communion-keepsake-cross": (2.25, "wood-glue sachet, 4 felt dots, rigid flat mailer + card"),
    "reasons-love-box": (2.9, "52 printed note strips (perforated card set), 11 m red cotton twine, wood-glue sachet, 4 felt dots, flat kraft mailer + card"),
    "k9-retirement-plaque": (2.95, "glue sachet, 4 felt dots, sawtooth hanger, 340 x 280 flat mailer + card"),
    "wrestler-season-plaque": (2.65, "glue sachet, 4 felt dots, sawtooth hanger, 300 x 240 flat mailer + card"),
    "healthcare-hero-ornament": (1.22, "red satin ribbon 30 cm, wood-glue sachet, kraft ornament box + card"),
    "gymnast-level-hanger": (3.3, "2 screws + anchors, glue sachet, 2 bumper dots, 430 x 200 rigid flat mailer + card"),
    "dedication-sunday-ornament": (1.2, "white satin ribbon 3/8 in x 30 cm, wood-glue sachet, kraft ornament box + card with placement guide"),
    "class-autograph-apple": (2.95, "glue sachet, self-adhesive sawtooth hanger, 4 felt dots, 330 x 300 flat mailer + marker-tips card"),
    "mezuzah-layered-kit": (1.75, "wood-glue sachet, 2 double-sided foam mounting strips, kraft gift box 150 x 50 x 30 + card (scroll not included)"),
    "family-recipe-plaque": (2.5, "glue sachet, 4 felt dots, 320 x 240 flat mailer + card"),
    "dog-sport-title-board": (3.27, "glue sachet, 4 felt dots, sawtooth hanger, 4 birch axle pegs, felt strip, 280 x 200 mailer + card"),
    "dol-name-banner": (2.45, "2.5 m satin ribbon 3/8 in (blush pink / mint / sky / ivory), wood-glue sachet, kraft kit box 140 x 130 x 75 + placement card"),
    "look-what-i-made-sign": (3.85, "3 x 72 mm wooden spring clothes-pegs, glue sachet, 2 pairs picture-hanging strips, 640 x 200 x 30 kraft mailer + card"),
    "shubh-griha-nameplate": (2.7, "glue sachet, self-adhesive sawtooth hanger, 4 felt dots, 330 x 240 flat mailer + card"),
    "ranch-brand-plaque": (2.85, "glue sachet, 4 felt dots, sawtooth hanger, 350 x 230 flat mailer + placement card"),
    "pastor-appreciation-plaque": (3.1, "glue sachet, self-adhesive sawtooth hanger, 4 felt dots, clear plate stand, 280 x 230 flat mailer + card"),
    "drive-safe-keychain": (0.55, "steel split ring 25 mm, wood-glue sachet, kraft backer card + cello bag"),
    "first-fish-record-plaque": (2.45, "glue sachet, 4 felt dots, sawtooth hanger, 260 x 160 flat mailer + card"),
    "family-key-mail-station": (5.5, "4 black J-hooks + 8 M3x8 screws/nuts, 2 wall screws + anchors, 4 bumper dots, glue sachet, 320 x 240 rigid flat mailer + card"),
    "inn-keyfob-set": (1.8, "10 brass-plated 25 mm split rings, kraft 10-fob box + care card"),
    "swim-best-times-board": (2.65, "glue sachet, 4 felt dots, sawtooth hanger, 290 x 200 flat mailer + card"),
    "elopement-landscape-plaque": (2.45, "glue sachet, 4 felt dots, sawtooth hanger, 250 x 180 flat mailer + card"),
    "on-air-gamertag-sign": (2.25, "3 g super-glue gel tube, 4 felt dots, flat mailer + card"),
    "century-farm-heritage-plaque": (2.55, "glue sachet, 4 felt dots, sawtooth hanger, 240 x 210 flat mailer + placement card"),
    "cosplay-masquerade-medallion": (1.68, "7/8 in burgundy satin V-neck medal ribbon (sewn loop), 6 foam adhesive dots, kraft medal box + card"),
    "field-day-perpetual-plaque": (3.50, "glue sachet, 4 VHB squares, 2 brass escutcheon pins, 4 felt dots, sawtooth hanger, 340 x 340 flat mailer + placement card"),
    "field-day-year-plate": (1.10, "2 brass escutcheon pins per plate + rigid card mailer and slip per pack"),
    "truck-championship-class-plaque": (2.55, "glue sachet, 4 felt dots, sawtooth hanger, 230 x 200 flat mailer + placement card"),
    "orchestra-senior-plaque": (3.3, "glue sachet, sawtooth hanger, 4 felt dots, clear acrylic plate stand, 250 x 300 flat mailer + card"),
    "salon-licence-station-frame": (2.80, "glue sachet, 2 pairs picture-hanging strips, 4x6 white backer card, flat mailer + card"),
    "grandchildren-memorial-plaque": (2.4, "glue sachet, 4 felt dots, 230 x 230 flat mailer + stiffener + card"),
    "truck-show-best-of-show-plaque": (2.55, "glue sachet, 4 felt dots, sawtooth hanger, 230 x 200 flat mailer + placement card"),
    "tractor-show-award-plaque": (2.55, "glue sachet, 4 felt dots, sawtooth hanger, 230 x 210 flat mailer + placement card"),
    "homebrew-judge-coaster": (0.42, "4 self-adhesive cork dots per coaster + share of a kraft 10-pack box and printed thank-you / care card"),
    "school-bus-roadeo-plaque": (2.55, "glue sachet, 4 felt dots, sawtooth hanger, 230 x 200 flat mailer + placement card"),
    "accident-free-years-plaque": (2.55, "glue sachet, 4 felt dots, sawtooth hanger, 230 x 190 flat mailer + placement card"),
    "walker-name-plate": (0.4, "2 white nylon zip ties 4.8 x 200 mm per plate + share of a kraft 10-pack box and printed fitting / care card"),
    "climbing-hold-comp-trophy": (2.4, "wood-glue sachet, 4 felt dots, 180 x 140 x 40 kraft kit box + stiffener + placement card"),
    "forklift-rodeo-champion-plaque": (2.55, "glue sachet, 4 felt dots, sawtooth hanger, 220 x 200 flat mailer + placement card"),
    "art-league-palette-award": (2.75, "glue sachet, 4 felt dots, sawtooth hanger, 300 x 240 flat mailer + stiffener + placement card"),
    "fencing-rating-letter-plaque": (2.7, "glue sachet, 4 felt dots, sawtooth hanger, 260 x 200 flat mailer + placement card"),
    "snowplow-roadeo-plaque": (2.55, "glue sachet, 4 felt dots, sawtooth hanger, 220 x 200 flat mailer + placement card"),
    "adoption-bell-board": (7.67, "brass hand bell 57 mm + 25 mm split ring, 2 brass #8 screws + drywall anchors, hanging strips, glue sachet, placement card, 330 x 250 x 60 kit box + bell pouch"),
    "plein-air-quick-draw-easel": (3.0, "wood-glue sachet, 3 g super-glue gel tube, 3 felt dots, 270 x 200 flat mailer + stiffener + placement card"),
    "camera-club-image-plaque": (2.55, "glue sachet, 4 felt dots, sawtooth hanger, 220 x 190 flat mailer + placement card"),
    "key-to-city-display-plaque": (3.35, "glue sachet, 4 felt dots, sawtooth hanger, 340 x 240 flat mailer + placement card"),
    "yield-contest-plaque": (2.55, "glue sachet, 4 felt dots, sawtooth hanger, 210 x 200 flat mailer + placement card"),
    "diamond-anniversary-plaque": (2.7, "4 ultra-clear glue dots, 4 felt dots, self-adhesive sawtooth hanger, printed placement card, 280 x 220 flat mailer + stiffener"),
    "move-in-giant-key-prop": (3.4, "gel glue sachet, 530 x 230 rigid flat mailer + stiffener, placement card"),
    "pizza-peel-champion-plaque": (3.15, "glue sachet, 4 felt dots, brass picture nail, 360 x 220 flat mailer"),
    "golden-spike-layout-plaque": (2.85, "glue sachet, 6 glue dots, 4 felt dots, sawtooth hanger, 320 x 200 flat mailer + placement card"),
    "mentor-match-two-piece-keepsake": (2.45, "glue sachet, 8 felt dots, 230 x 200 flat mailer + keystone placement card"),
    "century-decade-timeline-plaque": (3.45, "glue sachet, 4 felt dots, sawtooth hanger, 380 x 230 flat mailer + placement card"),
    "pcs-duty-station-signpost": (3.65, "screw + anchor, 6 felt dots, assembly card, 480 x 300 flat mailer"),
    "distillery-cask-owner-plate": (0.5, "2 brass #6 x 5/8 in round-head wood screws per plate + share of a kraft 10-pack box and printed fitting / care card"),
    "ski-patrol-seasons-plaque": (2.95, "glue sachet, 4 glue dots, 2 felt dots, sawtooth hanger, 280 x 330 flat mailer + placement card"),
    "dialysis-tech-clipboard": (3.45, "100 mm steel lever clip (est $0.85), 2 M4x8 stainless screws + 2 domed cap nuts (est $0.20), 400 x 260 rigid flat mailer + stiffener + fitting card"),
    "heart-warrior-heartiversary-stand": (2.4, "wood-glue sachet, 4 felt dots, 200 x 120 x 60 kraft kit box + stiffener + placement card"),
    "hearing-birthday-soundwave-block": (2.70, "wood-glue sachet, 4 felt dots, 230 x 80 x 160 kraft kit box + stiffener + printed placement card"),
    "tradeswoman-hex-nut-award": (2.4, "wood-glue sachet, 4 felt dots, 200 x 180 x 50 kraft kit box + stiffener + placement card"),
    "airline-captain-final-flight-plaque": (2.87, "glue sachet, 8 glue dots, 4 felt dots, sawtooth hanger, 280 x 210 flat mailer + placement card"),
    "cocktail-competition-coupe-trophy": (2.70, "wood-glue sachet, 4 felt dots, 240 x 80 x 230 kraft kit box + stiffener + printed placement card"),
    "tattoo-convention-award-trophy": (2.6, "wood-glue sachet, 4 felt dots, 210 x 150 x 40 kraft kit box + stiffener + placement card"),
    "lineworker-rodeo-event-trophy": (2.6, "wood-glue sachet, 4 felt dots, 240 x 180 x 50 kraft kit box + stiffener + printed placement card"),
    "pet-of-the-month-frame": (2.2, "wood-glue sachet, 4 felt dots, 9x12 rigid flat mailer + stiffener + card"),
    "rabbit-show-wood-rosette": (2.75, "self-adhesive sawtooth hanger, 2 felt bumpers, wood-glue sachet, 240 x 320 flat kraft mailer + stiffener + placement card"),
    "park-ranger-retirement-plaque": (2.85, "glue sachet, 4 felt dots, sawtooth hanger, 260 x 220 flat mailer + placement card"),
    "food-truck-festival-award-plaque": (2.55, "glue sachet, 4 felt dots, sawtooth hanger, 230 x 180 flat mailer + placement card"),
    "nature-center-sightings-board": (4.5, "2 brass #8 x 1-1/4 in pan-head screws + 2 wall anchors, 4 felt dots, wood-glue sachet, spare-peg bag, 500 x 400 rigid flat mailer + stiffener + assembly card"),
    "k9-paw-relief-ornament": (0.68, "2 mm leather cord 30 cm, 4 x 3 mm foam spacer pads, glue dots, kraft hang card with assembly steps, cello sleeve (ships in the parent's box)"),
    "drop-top-heart-guestbook": (12.8, "60 bought blank birch hearts, 4 Chicago screws, large flat kit box + padding"),
})
# products whose files contain a whole set but whose catalog price is assumed per piece
PRICE_UNITS = {"table-designators": 10, "family-ornaments": 4}

# verified dropship alternatives worth comparing
DROPSHIP = {
    "engraved-cutting-board": ("teelaunch engraved maple board 9.75 x 13.75 in", 28.50 + 6.00,
                               "VERIFIED price range $15.75-28.50 + $6 ship", "https://teelaunch.com/products/maple-cutting-board/"),
    "custom-collar-tag": ("Printify engraved anodized pet tag", 14.04,
                          "UNVERIFIED (~$8.55 + shipping)", "https://printify.com/custom-pet-tags/"),
}


def engrave_sqin(geom):
    """Raster engraving is billed by area; use each text block's bounding box,
    capped at 6x its inked area so thin borders are not over-counted."""
    if geom is None or geom.is_empty:
        return 0.0
    total = 0.0
    for cl in polys(geom.buffer(2.0)):
        inked = geom.intersection(cl).area
        minx, miny, maxx, maxy = cl.bounds
        total += min((maxx - minx) * (maxy - miny), inked * 6)
    return total / 645.16


def build_rows():
    prows, prods = [], []
    for fn in products.REGISTRY:
        pr = fn()
        prods.append(pr)
        for p in pr.parts:
            minx, miny, maxx, maxy = p.shape.bounds
            w_in, h_in = (maxx - minx) / 25.4, (maxy - miny) / 25.4
            rings = sum(1 + len(q.interiors) for q in polys(p.shape))
            cut_in = (sum(q.length for q in [p.shape.boundary]) + sum(l.length for l in p.open_cuts)) / 25.4
            photo_sqft = (p.photo.area / 92903.04) if p.photo is not None and not p.photo.is_empty else 0.0
            if p.cut:
                route = RATES[p.material][0]
            else:
                route = "Local trophy shop"
            prows.append(dict(
                slug=pr.slug, part=p.name, material=p.material, label=MATERIALS[p.material]["label"],
                route=route, qty=p.qty, w_in=round(w_in, 2), h_in=round(h_in, 2),
                cut="yes" if p.cut else "no", cut_in=round(cut_in, 1) if p.cut else 0, pierces=rings,
                engrave_sqin=round(engrave_sqin(p.engrave), 2), photo_sqft=round(photo_sqft, 3),
                photo_kind=("print" if "tile" in p.name or "photo" in p.name else
                            "engrave" if "portrait" in p.name else "uv") if photo_sqft else ""))
    return prows, prods


def part_cost(r):
    if r["cut"] == "yes":
        _, sqft_rate, cut_rate, *_ = RATES[r["material"]]
        mat = r["w_in"] * r["h_in"] / 144 * WASTE * sqft_rate
        cut = r["cut_in"] * cut_rate
        blank = 0.0
    else:
        mat = cut = 0.0
        blank = BLANKS[r["material"]][0]
    eng = r["engrave_sqin"] * ENGRAVE_PER_SQIN
    photo = 0.0
    if r["photo_kind"] == "engrave":
        photo = r["photo_sqft"] * 144 * ENGRAVE_PER_SQIN
    elif r["photo_kind"] == "uv":
        photo = r["photo_sqft"] * UV_SQFT
    return r["qty"] * (mat + cut + blank + eng + photo), dict(mat=mat, cut=cut, blank=blank, eng=eng, photo=photo)


def product_costs(prows, prods):
    out = []
    for pr in prods:
        rows = [r for r in prows if r["slug"] == pr.slug]
        by_route, mats = {}, {}
        uv_setup = 0.0
        for r in rows:
            c, _ = part_cost(r)
            by_route[r["route"]] = by_route.get(r["route"], 0.0) + c
            mats.setdefault(r["route"], set()).add(r["material"])
            if r["photo_kind"] == "uv":
                uv_setup = UV_SETUP
        variable = sum(by_route.values())

        def order_cost(n):
            tot = 0.0
            for route, v in by_route.items():
                mn = ROUTE_MIN.get(route, 0.0) + ROUTE_MIN_EXTRA_MAT.get(route, 0.0) * (len(mats[route]) - 1)
                tot += max(v * n, mn)
            return (tot + uv_setup) / n
        extras = EXTRAS[pr.slug][0]
        fee = pr.price * PAYMENT_FEE[0] + PAYMENT_FEE[1]
        k = PRICE_UNITS.get(pr.slug, 1)        # cost per piece when the file set holds k pieces
        u1 = order_cost(1) / k + extras + fee
        u10 = order_cost(10) / k + extras + fee
        d = DROPSHIP.get(pr.slug)
        out.append(dict(
            slug=pr.slug, name=pr.name, category=pr.category, price=pr.price,
            routes=" + ".join(sorted(by_route)), fab_variable=round(variable, 2),
            extras=extras, extras_note=EXTRAS[pr.slug][1], payment_fee=round(fee, 2),
            unit_cost_qty1=round(u1, 2), unit_cost_batch10=round(u10, 2),
            margin_qty1=round(pr.price - u1, 2), margin_pct_qty1=round((pr.price - u1) / pr.price * 100, 1),
            margin_batch10=round(pr.price - u10, 2), margin_pct_batch10=round((pr.price - u10) / pr.price * 100, 1),
            uv_setup=uv_setup, pieces_per_file_set=k, dropship=(d[0] if d else ""), dropship_cost=(d[1] if d else ""),
            dropship_margin=(round(pr.price - d[1] - fee, 2) if d else ""),
            dims=pr.summary))
    return out


def write_xlsx(prows, pcost, path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    wb = Workbook()
    hdr = Font(bold=True, color="FFFFFF")
    fill = PatternFill("solid", fgColor="3B2F2A")

    def head(ws, cols, widths=None):
        ws.append(cols)
        for c in ws[1]:
            c.font, c.fill = hdr, fill
            c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "A2"
        for i, w in enumerate(widths or [], 1):
            ws.column_dimensions[get_column_letter(i)].width = w

    # ---- README
    ws = wb.active
    ws.title = "README"
    for line in [
        "[BRAND] keepsakes - outsourced production cost model (built 2026-10-24)",
        "",
        "Products: price, unit cost and margin per product. Formulas - edit Rates and everything updates.",
        "Parts: every laser part / blank with its real size, cut length and engraving area from the DXFs.",
        "Rates: vendor rates. Status column says VERIFIED (on vendor page 2026-10-24) or ESTIMATE.",
        "Vendors: who to use for what (summary of 07_Manufacturing/research/vendor_research_2026-10-24.md).",
        "",
        "Unit cost (qty 1) = vendor minimum order charges if a single piece is ordered alone.",
        "Unit cost (batch 10) = the same order for 10 units, minimums spread across them.",
        "Both include hardware/finishing/packaging (Extras) and card fees (2.9% + $0.30). Shipping to the customer is NOT included",
        "(charge it separately). Your own labour (assembly, finishing, QC) is NOT costed - it is what the margin pays for.",
        "",
        "IMPORTANT: Pololu's engraving price is 'from $1 per square inch' and the area basis is unclear; engraving is a large",
        "share of most costs here, so get one real Pololu quote on 3-4 products and update the Rates sheet before launch.",
    ]:
        ws.append([line])
    ws.column_dimensions["A"].width = 130

    # ---- Rates
    rs = wb.create_sheet("Rates")
    head(rs, ["key", "material", "route", "$ per sq ft", "cut $ per inch", "blank $ each", "status", "source"],
         [18, 52, 18, 11, 11, 11, 60, 60])
    rate_row = {}
    for k, (route, sq, cut, st, src) in RATES.items():
        rs.append([k, MATERIALS[k]["label"], route, sq, cut, 0, st, src])
        rate_row[k] = rs.max_row
    for k, (each, st, src) in BLANKS.items():
        rs.append([k, MATERIALS[k]["label"], "Local trophy shop", 0, 0, each, st, src])
        rate_row[k] = rs.max_row
    rs.append([])
    consts = [("ENGRAVE_PER_SQIN", ENGRAVE_PER_SQIN, "VERIFIED 'from' rate (Pololu); area basis unclear", POL),
              ("UV_SQFT", UV_SQFT, "VERIFIED Pololu UV print 600 DPI", POL),
              ("UV_SETUP", UV_SETUP, "VERIFIED Pololu UV setup per unique layout", POL),
              ("WASTE", WASTE, "ESTIMATE nesting waste factor", ""),
              ("MIN_POLOLU", 25.0, "VERIFIED first material", POL),
              ("MIN_POLOLU_EXTRA", 15.0, "VERIFIED each additional material", POL),
              ("MIN_SENDCUTSEND", 39.0, "VERIFIED order minimum", "https://sendcutsend.com/faq-tag/sample/"),
              ("MIN_LOCAL", 20.0, "UNVERIFIED (Lomax 'starts at $20')", "https://www.yelp.com/biz/lomax-laser-service-las-vegas"),
              ("FEE_PCT", PAYMENT_FEE[0], "card processing", ""), ("FEE_FIXED", PAYMENT_FEE[1], "card processing", "")]
    const = {}
    for name, v, st, src in consts:
        rs.append([name, "", "", v, "", "", st, src])
        const[name] = f"Rates!$D${rs.max_row}"

    # ---- Parts (formulas)
    ps = wb.create_sheet("Parts")
    cols = ["slug", "part", "material key", "material", "route", "qty / product", "width in", "height in",
            "laser cut?", "cut length in", "pierces", "engrave sq in", "photo sq ft", "photo kind",
            "material $", "cut $", "blank $", "engrave $", "photo $", "part cost $ (x qty)"]
    head(ps, cols, [22, 26, 16, 40, 16, 8, 8, 8, 7, 9, 7, 9, 8, 8, 9, 9, 9, 9, 9, 11])
    for r in prows:
        ps.append([r["slug"], r["part"], r["material"], r["label"], r["route"], r["qty"], r["w_in"], r["h_in"],
                   r["cut"], r["cut_in"], r["pierces"], r["engrave_sqin"], r["photo_sqft"], r["photo_kind"]])
        i = ps.max_row
        rr = rate_row[r["material"]]
        ps[f"O{i}"] = f'=IF(I{i}="yes",G{i}*H{i}/144*{const["WASTE"]}*Rates!$D${rr},0)'
        ps[f"P{i}"] = f'=IF(I{i}="yes",J{i}*Rates!$E${rr},0)'
        ps[f"Q{i}"] = f'=IF(I{i}="yes",0,Rates!$F${rr})'
        ps[f"R{i}"] = f'=L{i}*{const["ENGRAVE_PER_SQIN"]}'
        ps[f"S{i}"] = (f'=IF(N{i}="engrave",M{i}*144*{const["ENGRAVE_PER_SQIN"]},'
                       f'IF(N{i}="uv",M{i}*{const["UV_SQFT"]},0))')
        ps[f"T{i}"] = f"=F{i}*SUM(O{i}:S{i})"
    n_parts = ps.max_row

    # ---- Products (formulas)
    pd = wb.create_sheet("Products", 1)
    pcols = ["slug", "product", "category", "price $", "routes", "Pololu parts $", "SendCutSend parts $",
             "Local shop parts $", "Pololu materials", "UV setup $", "extras $", "extras = ", "card fee $",
             "unit cost qty 1 $", "margin qty 1 $", "margin qty 1 %", "unit cost batch 10 $",
             "margin batch 10 $", "margin batch 10 %", "dropship option", "dropship cost $", "dropship margin $",
             "size / description"]
    head(pd, pcols, [24, 24, 10, 8, 30, 10, 10, 10, 8, 8, 8, 30, 8, 10, 10, 9, 10, 10, 9, 34, 9, 9, 70])
    P = f"Parts!$A$2:$A${n_parts}"
    for c in pcost:
        mats_pol = len({r["material"] for r in prows if r["slug"] == c["slug"] and r["route"] == "Pololu"})
        pd.append([c["slug"], c["name"], c["category"], c["price"], c["routes"]])
        i = pd.max_row
        for col, route in (("F", "Pololu"), ("G", "SendCutSend"), ("H", "Local trophy shop")):
            pd[f"{col}{i}"] = f'=SUMIFS(Parts!$T$2:$T${n_parts},{P},A{i},Parts!$E$2:$E${n_parts},"{route}")'
        pd[f"I{i}"] = mats_pol
        pd[f"J{i}"] = c["uv_setup"]
        pd[f"K{i}"] = c["extras"]
        pd[f"L{i}"] = c["extras_note"]
        pd[f"M{i}"] = f'=D{i}*{const["FEE_PCT"]}+{const["FEE_FIXED"]}'
        mins = (f'IF(F{{i}}>0,MAX(F{{i}}*{{n}},{const["MIN_POLOLU"]}+{const["MIN_POLOLU_EXTRA"]}*(I{{i}}-1)),0)'
                f'+IF(G{{i}}>0,MAX(G{{i}}*{{n}},{const["MIN_SENDCUTSEND"]}),0)'
                f'+IF(H{{i}}>0,MAX(H{{i}}*{{n}},{const["MIN_LOCAL"]}),0)')
        k = c["pieces_per_file_set"]
        pd[f"N{i}"] = "=(" + mins.format(i=i, n=1) + f"+J{i})/1/{k}+K{i}+M{i}"
        pd[f"O{i}"] = f"=D{i}-N{i}"
        pd[f"P{i}"] = f"=O{i}/D{i}"
        pd[f"Q{i}"] = "=(" + mins.format(i=i, n=10) + f"+J{i})/10/{k}+K{i}+M{i}"
        pd[f"R{i}"] = f"=D{i}-Q{i}"
        pd[f"S{i}"] = f"=R{i}/D{i}"
        pd[f"T{i}"] = c["dropship"]
        if c["dropship"]:
            pd[f"U{i}"] = c["dropship_cost"]
            pd[f"V{i}"] = f"=D{i}-U{i}-M{i}"
        pd[f"W{i}"] = c["dims"] + (f" | files hold a set of {k}; cost shown per piece" if k > 1 else "")
        for col in "PS":
            pd[f"{col}{i}"].number_format = "0%"
        for col in "DFGHJKMNOQRUV":
            pd[f"{col}{i}"].number_format = "$#,##0.00"

    # ---- Vendors
    vs = wb.create_sheet("Vendors")
    head(vs, ["vendor", "use for", "engraves?", "minimum", "turnaround", "shipping", "files / colours", "URL", "status"],
         [26, 40, 10, 22, 22, 26, 44, 60, 14])
    for row in [
        ["Pololu (Las Vegas, 920 Pilot Rd)", "Default: all wood + acrylic cut/engrave; UV print", "yes",
         "$25 first material, $15 each extra", "most ship in 3 business days; same-day possible", "local pickup ($0)",
         "SVG/DXF; blue hairline = cut, black fill = engrave, green = notes; 1 in reference square",
         "https://www.pololu.com/docs/0J24/all", "VERIFIED"],
        ["Ponoko (Oakland CA)", "Backup for hardwood/veneer parts with instant pricing", "yes", "none",
         "next-day to mainland US", "standard free (unverified)", "DXF/SVG; colours mapped in uploader; wood max 6.7 mm, "
         "birch sheet max 795 x 395 mm", "https://www.ponoko.com/laser-engraving", "VERIFIED"],
        ["SendCutSend (Reno NV)", "12 mm birch (dog bowl stand), aluminium cut + powder coat", "NO",
         "$39 per order", "ships in 2-4 business days", "free over $39, 2-4 days", "DXF (CUT-ONLY files)",
         "https://sendcutsend.com/faq/do-you-offer-laser-etching-or-laser-engraving/", "VERIFIED"],
        ["Abbott Trophies (953 E Sahara)", "Two-tone plates, brass/anodized plates, engraving bought blanks, rush",
         "yes", "ask", "same day on most items", "pickup", "send SVG/PDF + proof", "https://702trophies.com/", "VERIFIED"],
        ["LV Laser Engraving (6985 W Sahara)", "Fiber laser: metal tags, aluminium, powder-coat ablation", "yes",
         "ask", "most jobs 5 business days", "pickup", "", "https://lvlaserengraving.com/", "UNVERIFIED"],
        ["Welch Plastics (4080 W Desert Inn)", "Acrylic awards / fabrication", "yes", "ask", "a few working days",
         "pickup", "", "https://www.welchplastics.com/", "VERIFIED"],
        ["teelaunch (dropship)", "Engraved maple cutting boards shipped direct to customer", "yes", "none",
         "3-5 days + ship", "$5-6 first item", "art via app", "https://teelaunch.com/products/maple-cutting-board/",
         "VERIFIED"],
        ["Printify (dropship)", "Engraved pet tags, boards; per-order personalization via Shopify/API", "yes",
         "none", "2-5 days + ship", "varies", "PNG/SVG black on transparent, 300 DPI",
         "https://printify.com/custom-engraving/", "partly VERIFIED"],
        ["MakerFlo (blanks)", "Walnut cutting-board blanks $19.96 ea / case of 10", "-", "case of 10 for that price",
         "-", "free over $99", "-", "https://makerflo.com/products/walnut-wood-cutting-board-14-x-10", "VERIFIED"],
        ["SYN Shop makerspace", "DIY fallback: 150 W 48x36 in laser", "you", "$50/month", "-", "-", "LightBurn",
         "https://synshop.org/membership", "VERIFIED"],
    ]:
        vs.append(row)
    wb.save(path)


def main():
    prows, prods = build_rows()
    pcost = product_costs(prows, prods)
    os.makedirs(OUT, exist_ok=True)
    write_xlsx(prows, pcost, os.path.join(OUT, "cost_model.xlsx"))
    with open(os.path.join(OUT, "cost_model.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(pcost[0].keys()))
        w.writeheader()
        w.writerows(pcost)
    for c in sorted(pcost, key=lambda c: -c["margin_pct_batch10"]):
        print(f"{c['slug']:26} ${c['price']:>4}  q1 ${c['unit_cost_qty1']:7.2f} ({c['margin_pct_qty1']:6.1f}%)  "
              f"b10 ${c['unit_cost_batch10']:6.2f} ({c['margin_pct_batch10']:5.1f}%)  {c['routes']}")


if __name__ == "__main__":
    main()
