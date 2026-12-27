"""Band colour schemes for the topo-trophy kit (pure data, no imports).

WOOD_SCHEME picks the scheme used by BOTH kit_topo_trophy.py and topo_trophy_blender.py:
  "natural" (default): every band is cut from a natural wood (cherry / walnut / maple ply,
            see NATURAL) - no stain, no finishing step by anyone; the dark walnut bands
            play the "desert varnish" stripes.
  "stain"   (optional premium): all maple, each band stained per STAINS (customer or a
            finishing partner does it; ~12 stain mixes).

Red Rock stain schedule (premium option):

Shared by kit_topo_trophy.py (README / parts notes) and topo_trophy_blender.py
(per-band render colours). Band 1 = bottom. Colours are linear-RGB (light, dark)
grain tones for Blender; names are off-the-shelf suggestions (Minwax / Varathane
oil stains on maple ply - always test on an offcut, maple blotches without a
pre-stain conditioner).
"""
STAINS = [
    # band, stain recipe, (light, dark) render colour
    (1, "Minwax Red Mahogany 225 (deep rust red-brown)", (0.149, 0.034, 0.015), (0.081, 0.019, 0.009)),
    (2, "Minwax Red Chestnut 232 (rust red)", (0.223, 0.053, 0.02), (0.136, 0.031, 0.012)),
    (3, "Desert-varnish band: Minwax Dark Walnut 2716 over Red Mahogany 225", (0.053, 0.022, 0.012), (0.028, 0.011, 0.006)),
    (4, "Varathane Sedona Red (brick red)", (0.298, 0.074, 0.025), (0.192, 0.046, 0.015)),
    (5, "Varathane Sedona Red 1:1 with Minwax Gunstock 231 (red-orange)", (0.36, 0.118, 0.034), (0.248, 0.074, 0.022)),
    (6, "Minwax Gunstock 231 (burnt orange)", (0.409, 0.174, 0.05), (0.291, 0.112, 0.031)),
    (7, "Desert-varnish band: Minwax Early American 230 (brown)", (0.136, 0.062, 0.031), (0.081, 0.037, 0.019)),
    (8, "Minwax Golden Oak 210B (orange sandstone)", (0.56, 0.29, 0.10), (0.43, 0.20, 0.06)),
    (9, "Minwax Golden Pecan 245 (sandstone)", (0.66, 0.41, 0.18), (0.52, 0.30, 0.12)),
    (10, "Minwax Natural 209 + a little Golden Oak (light tan)", (0.80, 0.60, 0.36), (0.65, 0.46, 0.25)),
    (11, "Varathane Weathered White wash, thinned (pale cream-tan)", (0.84, 0.70, 0.50), (0.70, 0.56, 0.38)),
    (12, "Minwax White Wash Pickling 260 or clear (pale cream summit)", (0.88, 0.79, 0.62), (0.76, 0.66, 0.50)),
]

WOOD_SCHEME = "natural"          # "natural" (default, no staining) | "stain" (premium)

NATURAL = [
    # band, material key, wood, (light, dark) linear-RGB render colour; band 1 = bottom.
    # Red Rock read: rust-red cherry below, two dark walnut "desert varnish" stripes, pale maple
    # sandstone caps alternating with cherry toward the summit.
    (1, "cherry_6", "cherry", (0.36, 0.15, 0.075), (0.22, 0.085, 0.042)),
    (2, "cherry_6", "cherry", (0.36, 0.15, 0.075), (0.22, 0.085, 0.042)),
    (3, "walnut_6", "walnut (dark varnish band)", (0.20, 0.11, 0.06), (0.07, 0.035, 0.02)),
    (4, "cherry_6", "cherry", (0.36, 0.15, 0.075), (0.22, 0.085, 0.042)),
    (5, "cherry_6", "cherry", (0.36, 0.15, 0.075), (0.22, 0.085, 0.042)),
    (6, "cherry_6", "cherry", (0.36, 0.15, 0.075), (0.22, 0.085, 0.042)),
    (7, "walnut_6", "walnut (dark varnish band)", (0.20, 0.11, 0.06), (0.07, 0.035, 0.02)),
    (8, "cherry_6", "cherry", (0.36, 0.15, 0.075), (0.22, 0.085, 0.042)),
    (9, "maple_6", "maple", (0.86, 0.72, 0.52), (0.70, 0.54, 0.35)),
    (10, "cherry_6", "cherry", (0.36, 0.15, 0.075), (0.22, 0.085, 0.042)),
    (11, "maple_6", "maple", (0.86, 0.72, 0.52), (0.70, 0.54, 0.35)),
    (12, "maple_6", "maple", (0.86, 0.72, 0.52), (0.70, 0.54, 0.35)),
]
