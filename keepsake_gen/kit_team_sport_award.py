"""B2B / team kit (round 13, #159): flat-pack team award - cut ball silhouette on a slotted birch foot, "MVP 2026".

2026-10-29 AUDIT FIX (AUDIT_5 #157): (1) team tier repriced from $24 to $20 per award ($19 from 25; audit: flat team
awards sell for ~$8-15, wooden team sets ~$15-25); (2) the product and its render now show all three
sports side by side (basketball, volleyball, soccer), costed per award (`_units = 3`); (3) maple -> Baltic birch and
the walnut foot -> birch, so the whole award is one Pololu order (and cheaper, which pays for the lower price).
Backup: _replaced/kit_team_sport_award_pre_fix.py.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 159 (no concept picture yet; built from the text):
a set of small flat-pack team awards (cut basketball, volleyball and soccer ball silhouettes on a slotted
walnut foot) with a small engraved plate "MVP 2026", in a gym.

Two laser parts per award, no glue, no hardware:
  award  birch 3: the ball silhouette (80 mm) standing on a small plate (64 x 28 mm) in one piece.
         The ball's seams are CUT-THROUGH channels (2.4 mm, bridged so the piece stays whole) and, for
         soccer, the pentagons are cut-out windows: round 13 says cut instead of engrave. The only
         engraving is TITLE on the plate. A slot up from the bottom takes the foot.
  foot   birch 3 arched foot, slotted from the top: it cross-laps the award (a + footprint, 64 x 64 mm).
SPORT parameter: "basketball", "volleyball" or "soccer". The registered product is the three-sport sample set
(one award of each, side by side in the 3D); single-sport files come from the CLI:
    python kit_team_sport_award.py --sport soccer             # files -> variants/team-sport-award-soccer/
    python kit_team_sport_award.py --csv team.csv [--name eagles-2026]   # one award per player, nested
CSV columns: title [, sport, order_id] (title "|" splits two lines, e.g. "MVP|2026" or "BEST DEFENDER 2026").

World: award standing on the table, front toward -Y, centred on the origin, mm.
"""
import math
import os
import sys

from shapely import affinity
from shapely.geometry import LineString
from shapely.ops import unary_union

import geom as G
import r10_art as A
import r11_life as L
import r12_corp as R
import r13_hobby as H
from builders import T, upright
from model import Part, Product
from products import product

SLUG = "team-sport-award"
SPORT = "basketball"
SPORTS = ("basketball", "volleyball", "soccer")
TITLE = "MVP 2026"

MAT_A, MAT_F = "birch_3", "birch_3"      # was maple_3 / walnut_3 (neither is Pololu stock)
BR = 40.0                                # ball radius
RIM = 3.2                                # solid rim round the ball (keeps it one piece)
CH = 2.4                                 # seam channel width (cut through)
BRIDGE = 4.0
PW_, PH_ = 64.0, 28.0                    # plate under the ball
BALL_Y = PH_ + BR - 6.0                  # ball centre (plate overlaps the ball by 6 mm)
FOOT_L, FOOT_H = 64.0, 12.0
CAP = 8.0
PACK = 1.50                              # ESTIMATE: poly bag + share of a team carton (orders of 5+)
TIERS = [(1, 39), (10, 20), (15, 20), (25, 19), (50, 19)]   # was 59 / 24 / 23 / 22 / 21 (AUDIT_5: reprice the team tier)
SET_X = (-100.0, 0.0, 100.0)               # the three sample awards side by side


def pack(n):
    return 4.0 if n < 5 else PACK


# ------------------------------------------------------------------ ball seams (in ball coords, centre 0,0)
def seams(sport):
    """(seam lines, bridge points, window polygons) for a ball of radius BR centred on the origin."""
    r = BR
    if sport == "basketball":
        lines = [LineString([(0, -r), (0, r)]), LineString([(-r, 0), (r, 0)]),
                 H.arc(-1.42 * r, 0, 1.06 * r, -60, 60), H.arc(1.42 * r, 0, 1.06 * r, 120, 240)]
        return lines, H.crossings(lines), []
    if sport == "volleyball":
        # three main seams: arcs of radius r about centres C_k at distance r (they all pass through the
        # ball's centre, giving the curved "Y"); each panel gets one arc concentric with a main seam
        lines, ball = [], G.circle(0, 0, r * 1.02, 96)
        for k in range(3):
            ph = 90 + 120 * k
            c = (r * math.cos(math.radians(ph)), r * math.sin(math.radians(ph)))
            lines.append(H.arc(c[0], c[1], r, ph + 180, ph + 240, 64))            # centre -> rim
            for f in (0.6,):
                a_ = H.arc(c[0], c[1], r * f, ph + 90, ph + 330, 96).intersection(ball)
                a_ = max(getattr(a_, "geoms", [a_]), key=lambda g: g.length)
                lines.append(a_)
        return lines, H.crossings(lines) + [(0.0, 0.0)], []
    if sport == "soccer":
        rp = 0.34 * r
        centre = G.star(0, 0, rp, rp * math.cos(math.radians(36)) * 1.0001, n=5, rot=90)
        centre = centre.convex_hull
        wins, lines = [centre], []
        for k in range(5):
            th = math.radians(90 + 72 * k)
            cx, cy = 0.98 * r * math.cos(th), 0.98 * r * math.sin(th)
            p = affinity.rotate(G.star(0, 0, rp * 0.95, rp * 0.6, n=5, rot=90).convex_hull, 72 * k + 180,
                                origin=(0, 0))
            wins.append(affinity.translate(p, cx, cy))
            vx, vy = rp * math.cos(th), rp * math.sin(th)
            lines.append(LineString([(vx, vy), (cx - 0.95 * rp * math.cos(th), cy - 0.95 * rp * math.sin(th))]))
        return lines, [], wins
    raise ValueError(f"SPORT must be one of {SPORTS}")


def ball_windows(sport):
    lines, bridges, wins = seams(sport)
    inner = G.circle(0, 0, BR - RIM, 96)
    w = H.channel_windows(lines, CH, inner, bridges, BRIDGE)
    if wins:
        w = unary_union([w] + [p.intersection(inner) for p in wins])
    return affinity.translate(w, 0, BALL_Y)


def award_shape(sport):
    ball = G.circle(0, BALL_Y, BR, 128)
    plate = G.rrect(PW_, PH_, 4.0, -PW_ / 2, 0.0)
    s = unary_union([ball, plate]).buffer(1.5).buffer(-1.5)
    s = s.difference(ball_windows(sport))
    s = s.difference(L.panel_slot(0.0, FOOT_H, T(MAT_F)))
    return affinity.translate(s, PW_ / 2, 0.0)          # lower-left at the origin


def plate_engrave(title=TITLE):
    ls = title.split("|")
    out, fits = [], []
    if len(ls) == 1:
        g, f = R.fit_text(ls[0], H.FONT_HEAD, CAP, PW_ / 2, 15.5, PW_ - 8, 0.6)
        out.append(g)
        fits.append(f)
    else:
        for i, ln in enumerate(ls[:2]):
            g, f = R.fit_text(ln, H.FONT_SANS, 6.0, PW_ / 2, 20.0 - i * 8.0, PW_ - 8, 0.4)
            out.append(g)
            fits.append(f)
    return unary_union(out), min(fits)


def award_part(sport=SPORT, title=TITLE, poses=None, name="award"):
    eng, fit = plate_engrave(title)
    return Part(name, MAT_A, award_shape(sport), engrave=eng, poses=poses or [upright(-PW_ / 2, T(MAT_A) / 2, 0.0)],
                note=f"Birch 3 {sport} award: seams/windows cut through; title engraved on the plate (top face); "
                     f"slot up from the bottom for the foot."), fit


def foot_part(xs=(0.0,)):
    return Part("foot", MAT_F, L.foot_shape(FOOT_L, FOOT_H, T(MAT_A)), poses=[L.foot_pose(x, FOOT_L, T(MAT_F)) for x in xs],
                note="Birch 3 arched foot: slot down from the top cross-laps the award's slot.")


def build(sport=SPORT, title=TITLE):
    award, fit = award_part(sport, title)
    return Product(
        SLUG, "Team Sport Award", TIERS[1][1], "award",
        f"Team award, {PW_:.0f} x {FOOT_L:.0f} x {BALL_Y + BR:.0f} mm tall: a birch {sport} silhouette ({2 * BR:.0f} mm) "
        f"with cut-through seams on a small plate engraved \"{title.replace('|', ' ')}\", cross-lapped into a birch "
        f"foot. Two parts, no glue; sold in team quantities.",
        [award, foot_part()], camera="front_3q", stand="table", priority=1,
        hardware=["None (two laser parts, press-fit). Team orders ship in one carton with a poly bag per award."],
        assembly=["Hold the award upright and the foot crosswise under it, slot up.",
                  "Slide the foot's slot into the award's slot until both bottoms are flush. Done - it stands on "
                  "its own. (A drop of wood glue in the joint makes it permanent; optional.)"],
        sample_text=title,
        personalization="TITLE (one line up to ~10 characters at 8 mm caps, e.g. MVP 2026; or two lines with '|', "
                        "e.g. BEST DEFENDER|2026); SPORT per award (basketball, volleyball, soccer).",
    ), fit


def build_set(title=TITLE):
    """The registered product: one award of each sport side by side (sample set; costed per award)."""
    awards, fits = [], []
    for sp, x in zip(SPORTS, SET_X):
        a, f = award_part(sp, title, poses=[upright(x - PW_ / 2, T(MAT_A) / 2, 0.0)], name=f"award_{sp}")
        awards.append(a)
        fits.append(f)
    return Product(
        SLUG, "Team Sport Award", TIERS[1][1], "award",
        f"Team award, each {PW_:.0f} x {FOOT_L:.0f} x {BALL_Y + BR:.0f} mm tall: a birch ball silhouette "
        f"({2 * BR:.0f} mm; basketball, volleyball or soccer) with cut-through seams on a small plate engraved "
        f"\"{title.replace('|', ' ')}\", cross-lapped into a birch foot. Two parts per award, no glue; sold in team "
        f"quantities. Shown: one award of each sport.",
        awards + [foot_part(SET_X)], camera="front_3q", stand="table", priority=1,
        hardware=["None (two laser parts per award, press-fit). Team orders ship in one carton with a poly bag per award."],
        assembly=["Hold the award upright and the foot crosswise under it, slot up.",
                  "Slide the foot's slot into the award's slot until both bottoms are flush. Done - it stands on "
                  "its own. (A drop of wood glue in the joint makes it permanent; optional.)"],
        sample_text=title,
        personalization="TITLE (one line up to ~10 characters at 8 mm caps, e.g. MVP 2026; or two lines with '|', "
                        "e.g. BEST DEFENDER|2026); SPORT per award (basketball, volleyball, soccer).",
    ), min(fits)


def sport_costs():
    out = []
    for sp in SPORTS:
        p, _ = build(sp)
        out.append((sp, p.parts[0].shape.boundary.length / 25.4, H.unit_cost(p, TIERS[1][1], 10, pack)))
    return out


NOTES_HEAD = """B2B / team kit for coaches, leagues, schools and booster clubs (end-of-season awards). Prices are per award and are guesses: flat wooden sports awards on Etsy run ~$15-35 each, team sets ~$15-25 each; plastic trophies are cheaper (~$8-15) but this is a personalised hardwood piece. A single award is a $39 sample (the $25 one-material Pololu minimum makes qty 1 cost ~$31).

**AUDIT FIX 2026-10-29 (AUDIT_5 #157).** Team tier repriced **$24 -> $20** per award at 10 ($19 from 25): the audit put flat team awards at ~$8-15 (plastic) and wooden team sets sell at ~$15-25. $16 was tried and gave only ~40% at costing.py rates (the cut seams are the cost), so $20 is the lowest price that holds ~50%. To hold the margin both parts moved to Baltic birch 3 mm (maple and walnut are not Pololu stock and cost more), which also makes it a one-material order. The 3D/preview now shows all three sports (volleyball and soccer were never rendered); the registered file set is one award of each sport, costed per award.

**Vendor split:** everything at **Pololu** (birch 3 mm only, plus engraving). No Ponoko parts, no hardware.

Round 13 choices: the ball's seams are CUT-THROUGH channels (bridged every crossing and kept 3.2 mm inside the rim so the ball is one piece) and the soccer pentagons are cut windows, so the only engraving is the plate title ({eng}). Both parts are 3 mm birch (the cheaper cut rate, one material); the cross-lap foot replaces a slotted base block.

All three sports (cost per award at an order of 10, at the $20 tier):
{sports}

Test cut: one award of each sport - check the 3 mm bridges and rim feel sturdy (they are at the validator's 2 mm web limit or above) and the cross-lap is snug.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave the awards and cut the feet (both birch 3), bag each pair, carton | Fabricator (Pololu) | No finishing |
| Titles and sports -> files | Andrew (2-5 minutes per order) | `python kit_team_sport_award.py --csv team.csv`; an order form that writes the CSV removes it |
| Push the foot on | Customer / coach (10 seconds each) | |
"""


@product
def team_sport_award(sport=SPORT, title=TITLE):
    prod, fit = build_set(title)
    prod._units = len(SPORTS)                 # the file set holds 3 awards; cost per award
    prod._max_mm = BALL_Y + BR
    notes, res = R.cost_notes(prod, TIERS, box=pack, unit="award", hw_note="",
                              box_note=f"packaging $4.00 for 1-4 awards, ${PACK:.2f} each from 5 (poly bag + carton share)")
    sp = "\n".join(f"- {s}: {cut:.1f} in of cut on the award, est. ${c:,.2f} per award, "
                   f"{(TIERS[1][1] - c) / TIERS[1][1] * 100:.1f}% margin at ${TIERS[1][1]}" for s, cut, c in sport_costs())
    prod.process_notes = NOTES_HEAD.format(eng=H.eng_lines(prod), sports=sp) + "\n" + notes + "\n" + TOUCH
    return prod


# ------------------------------------------------------------------ CLI: other sports, team CSV
def _make(r):
    sport = (r.get("sport") or SPORT).lower()
    p, fit = award_part(sport, r["title"])
    return p, f"{sport}-{r['title'].replace('|', ' ')}", fit


if __name__ == "__main__":
    import argparse
    from export import export_product
    ap = argparse.ArgumentParser(description="Team sport award: other sports, or one award per player from a CSV")
    ap.add_argument("--sport", choices=SPORTS, help="write the full file set for this sport to variants/")
    ap.add_argument("--title", default=TITLE)
    ap.add_argument("--csv", help="columns title [, sport, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name")
    a = ap.parse_args()
    if a.sport:
        prod, _ = build(a.sport, a.title)
        prod.slug = f"{SLUG}-{a.sport}"
        out = os.path.join(R.PROD_DIR, SLUG, "variants")
        rows, problems = export_product(prod, out, os.path.join(out, "_geometry"))
        print(("OK    " if not problems else "CHECK ") + prod.slug, " | ".join(problems))
    elif a.csv:
        out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["title"], _make, ["title", "sport"],
                                   shared_note="Plus {n} birch feet (same file for every award).")
        rows = [r for r in R.read_csv(a.csv) if r.get("title")]
        n, s = R.write_nest([_make(r)[0] for r in rows], out, "awards", "Awards (birch 3)")
        nf, sf = R.write_nest([foot_part()] * len(rows), out, "feet", "Feet (birch 3)")
        print(f"nested {n} awards on {s} sheet(s), {nf} feet on {sf} sheet(s)")
        R.print_manifest(out, man, "title")
    else:
        ap.error("give --sport or --csv")
    sys.exit(0)
