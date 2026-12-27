"""Profit kit (round 10, #96): round birch Lunar New Year plaque, zodiac animal + "PROSPERITY", red crescent.
REBUILD 2026-10-29 (audit 96: crude cartoonish filled horse with deformed legs, doodle clouds; red 3 mm
acrylic not Pololu stock). Old module: _replaced/kit_lunar_new_year_plaque_pre_rebuild.py.

Concept: 09_Ideabook/concepts/round10/96-lunar-new-year.png (round10/PROMPT.md concept 96).

Laser parts (all Ponoko, one vendor):
  disc      birch ply 6, 220 mm round, engraved on the front with the zodiac animal and the scene
            (full moon, auspicious scroll clouds, a small pine, rolling cloud-waves) and the WORD.
  crescent  red cast acrylic 3 mm crescent that follows the bottom edge of the disc; the customer sticks
            it on with the supplied pre-cut VHB tape.
Bought: sawtooth hanger (or lean it on a shelf).

ART: all 12 animals and the scene are traced Codex line drawings (art/lunar-new-year-plaque/<name>.png ->
trace_art.py), bold ~2 mm outline art in the concept's brush/woodcut spirit. The scene is drawn at
10 px = 1 mm in disc coordinates, so it is placed 1:1.

Parameters: ANIMAL (rat, ox, tiger, rabbit, dragon, snake, horse, goat, monkey, rooster, dog, pig),
WORD (default "PROSPERITY") and YEAR (optional small line, "" = none as in the concept).
World: plaque standing on a shelf / hanging, front toward -Y, bottom at z = 0, mm.
Build: run_kits, blender_build, then the red-crescent post-step:
  blender -b --factory-startup --python kit_lunar_new_year_plaque.py -- --samples 64
"""
import os
import sys

SLUG = "lunar-new-year-plaque"
HERE = os.path.dirname(os.path.abspath(__file__))


def _blender_red():
    """Blender post-step: the shared 'burgundy_photo' finish renders the crescent dusty pink. Give it a glossy
    cast-red-acrylic look, re-render the preview, save, re-export the GLB.
        blender -b --factory-startup --python kit_lunar_new_year_plaque.py -- --samples 64"""
    import bpy
    sys.path.insert(0, HERE)
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    m = bpy.data.materials.new("red_cast_acrylic")
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.42, 0.006, 0.012, 1)
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Coat Weight"].default_value = 0.6
    m.diffuse_color = (0.42, 0.006, 0.012, 1)
    n = 0
    for o in objs:
        if o.name.split(".")[0] == "red_crescent":
            for i in range(len(o.data.materials)):
                o.data.materials[i] = m
            n += 1
    bpy.context.scene.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"REDPOST {SLUG}: {n} crescent(s)", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _blender_red()
        raise SystemExit(0)
    except ImportError:
        pass

from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

import geom as G
import model
from builders import T, upright
from geom import polys
from model import Component, Part, Pose, Product
from products import product
from trace_art import _load, art

ANIMAL = "horse"
WORD = "PROSPERITY"
YEAR = ""                         # e.g. "2026" - optional small line under the word
PRICE = 109
ANIMAL_W, ANIMAL_H = 114.0, 89.0  # animal fits this box (engraving is billed by its bounding box)
ANIMAL_C = (112.0, 128.0)         # animal centre on the disc
FONT = "serif_book"
D = 220.0                         # disc diameter
CRESCENT = 20.0                   # crescent depth at the bottom centre
WAVES_X = (80.0, 172.0)           # cloud-wave band kept only under the animal (y < 87.5): keeps the
                                  # pine and the waves separate engraving clusters (billed by bbox)
PINE_X1 = 71.0                    # pine kept whole left of this x
SCENE = "scene_v2" if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "art",
                                                  SLUG, "scene_v2.json")) else "scene"
HW_COST = 0.80   # ESTIMATE: sawtooth hanger + 2 nails $0.30, pre-cut VHB tape strip $0.30, bag $0.20
model.MATERIALS.setdefault("acrylic_red_3", dict(
    t=3.0, label='Cast acrylic, red 3 mm (1/8"), Ponoko stock colour', render="burgundy_photo", laser=True))
tD, tR = T("birch_6"), T("acrylic_red_3")
ANIMALS = ("rat", "ox", "tiger", "rabbit", "dragon", "snake", "horse", "goat", "monkey", "rooster", "dog", "pig")


# ------------------------------------------------------------------ traced art
def _filled(g):
    """Silhouette of line art: every outer ring filled (used to keep the scene clear of the animal)."""
    return unary_union([Polygon(p.exterior) for p in polys(g)])


def animal_art(name, cx=ANIMAL_C[0], cy=ANIMAL_C[1]):
    """Traced zodiac animal (facing right), scaled to fit ANIMAL_W x ANIMAL_H and centred on (cx, cy)."""
    if name not in ANIMALS:
        raise ValueError(f"ANIMAL must be one of {', '.join(ANIMALS)}")
    g = art(f"{SLUG}/{name}", width=100.0)
    x0, y0, x1, y1 = g.bounds
    k = min(ANIMAL_W / (x1 - x0), ANIMAL_H / (y1 - y0))
    g = art(f"{SLUG}/{name}", width=100.0 * k, cx=cx, cy=cy)
    return G.drop_small_holes(g, 0.8)


def scene_art():
    """Moon, clouds, pine and waves, traced at 10 px = 1 mm in disc coordinates (y up)."""
    data = _load(f"{SLUG}/{SCENE}")
    g = unary_union([Polygon(s["outer"], s.get("holes", [])).buffer(0) for s in data["shapes"]])
    g = affinity.scale(g, 0.1, 0.1, origin=(0, 0)).simplify(0.08, preserve_topology=True)
    return unary_union([p for p in polys(g) if p.area >= 8.0])          # drop stray specks


# ------------------------------------------------------------------ plaque
def crescent_shape():
    R = D / 2
    disc = Point(R, R).buffer(R, quad_segs=64)
    inner = Point(R, R + CRESCENT).buffer(R - 0.5, quad_segs=64)
    c = disc.difference(inner).intersection(G.rect(D, 62.0))
    return c.buffer(-1.2, quad_segs=8).buffer(1.2, quad_segs=8).intersection(disc)


def engrave(animal=ANIMAL, word=WORD, year=YEAR):
    R = D / 2
    beast = animal_art(animal)
    keep_out = _filled(beast).buffer(5.0)     # >4 mm gap: the animal is billed as its own cluster
    sc = scene_art()
    band = G.rect(D, 25.5, 0.0, 62.0).difference(G.rect(WAVES_X[1] - WAVES_X[0], 25.5, WAVES_X[0], 62.0))
    pine = sc.intersection(G.rect(PINE_X1, 60.0, 0.0, 74.0))      # the pine with its rooted base
    scene = unary_union([sc.difference(band), pine]).difference(keep_out)
    txt = [G.text(word, FONT, 9.0, R, CRESCENT + 21.0, "center", 2.4, max_w=140.0)]
    if year:
        txt.append(G.text(year, FONT, 5.5, R, CRESCENT + 11.0, "center", 1.5))
    g = unary_union([beast, scene] + txt)
    g = g.intersection(Point(R, R).buffer(R - 7.0, quad_segs=64)).difference(crescent_shape().buffer(2.0))
    parts = [p for p in polys(g) if p.area >= 8.0]          # drop slivers left by the clipping
    return unary_union(parts)


NOTES = (
    "Profit-designed round 10 kit. REBUILT 2026-10-29 (audit 96: crude cartoon horse, doodle clouds, red acrylic "
    "not Pololu stock). The animal and the scene are traced Codex line drawings (art/lunar-new-year-plaque/*.png "
    "-> trace_art.py): a galloping horse with a streaming mane and tail like the concept, a full moon, scroll "
    "clouds, a small pine and cloud-waves; all 12 zodiac animals were drawn in the same style. Bold ~2 mm "
    "outline art, no hatching (the concept's shaded engraving would double the engraving cost).\n\n"
    "Price $109 (was $79) is a guess; engraved zodiac plaques sell ~$40-90 on Etsy, large detailed ones "
    "up to ~$120. Material was cut first: maple 6.4 -> birch 6. The animal is "
    "~118 mm wide (was 95 mm) and sits 5 mm clear of the moon/clouds so each is billed as its own cluster.\n\n"
    "**Vendor split.** Everything at Ponoko: birch ply 6 mm disc (cut + engrave) and the red cast acrylic 3 mm "
    "crescent (a Ponoko stock colour; Pololu has no coloured acrylic). One vendor instead of the old Pololu + "
    "'larger supplier' split. Alternative if Pololu is preferred: cut the crescent from clear 3 mm and UV-print "
    "it red on the back ($50 setup per layout), with the disc in Pololu birch.\n\n"
)
COST_NOTE = 'Cost (ESTIMATE, COSTING.md method, batch of 10): birch 6 disc $3.00 + cut $6.80 + red acrylic crescent $3.51 + engraving 32.8 sq in $32.80 (horse 114 x 89 mm ~16 sq in; scene clusters billed separately) + VHB/hanger $0.80 + box $4 + card fee $3.46 = $54.39, **50.1% margin at $109** (old: $79 at 51% with the crude filled animal; the new art at $79 would be ~33%). All 12 animals cost 29.6-33.7 sq in (rabbit lowest margin, ~49%). Cut first: maple 6.4 -> birch 6, the cloud-wave band kept only under the animal and the pine separated from it (each cluster is billed by its own bounding box); then the price. A cheaper $89 version would need a ~90 mm animal and no scene.\n\n'
FULFIL = (
    "## Fulfilment / touch points\n\n"
    "| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut + engrave disc and crescent, pack with tape + hanger | Fabricator (Ponoko) | 2 sheet types |\n"
    "| VHB strip, hanger | Hardware supplier | |\n"
    "| Stick the crescent on | Customer | 1 minute |\n"
    "| Per-order personalisation into the SVG | Andrew | A web order form that fills the parameters and "
    "re-runs `python run_kits.py lunar-new-year-plaque` removes it |\n"
)


@product
def lunar_new_year_plaque(animal=ANIMAL, word=WORD, year=YEAR):
    R = D / 2
    y0 = tD / 2
    disc = Part("disc", "birch_6", Point(R, R).buffer(R, quad_segs=96), engrave=engrave(animal, word, year),
                poses=[upright(-R, y0, 0.0)],
                note="Birch ply 6 mm disc, engraved on the top (front) face. A sawtooth hanger goes on the back, "
                     "or it leans on a shelf.")
    cres = Part("red_crescent", "acrylic_red_3", crescent_shape(), poses=[upright(-R, y0 - tD, 0.0)],
                note="Red acrylic crescent; stuck on the front of the disc along its bottom edge (outer edges flush) "
                     "with the pre-cut VHB tape.")
    comps = [Component("sawtooth_hanger", "box", (30.0, 1.0, 8.0), "brass", [Pose((-15.0, y0, D - 22.0))])]
    summary = (f"Lunar New Year plaque, {D:.0f} mm round x {tD + tR:.1f} mm ({D / 25.4:.1f} in): a birch 6 mm disc "
               f"engraved with a line-art {animal} in front of a full moon, scroll clouds, a pine and cloud-waves, "
               f"and \"{word}\"" + (f" / \"{year}\"" if year else "")
               + ", with a red acrylic crescent along the bottom edge.")
    prod = Product(
        SLUG, "Lunar New Year Zodiac Plaque", PRICE, "seasonal", summary, [disc, cres], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["1 x pre-cut clear VHB tape strip (for the crescent)", "1 x sawtooth hanger with 2 nails"],
        assembly=[
            "Peel the protective film from the red crescent.",
            "Stick the VHB strip along the back of the crescent, then lay it on the front of the disc so its curved "
            "outer edge sits exactly on the bottom edge of the disc. Press firmly for 30 seconds.",
            "Hang it on the sawtooth hanger (tap it into the back of the disc at the top, centred) or lean it on a "
            "shelf.",
        ],
        sample_text=f"{animal} / {word}" + (f" / {year}" if year else ""),
        personalization="ANIMAL: rat, ox, tiger, rabbit, dragon, snake, horse, goat, monkey, rooster, dog or pig "
                        "(2026 = horse, 2027 = goat). WORD (up to ~12 characters, e.g. PROSPERITY, a family name). "
                        "YEAR: optional small line (e.g. 2026). Default: none.",
        process_notes=NOTES + COST_NOTE + FULFIL,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = D
    return prod
