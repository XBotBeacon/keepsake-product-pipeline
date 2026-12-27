# Keepsake Product Pipeline

Python scripts that design, cost and render laser-cut wood and acrylic keepsakes (trophies, sculptures, plaques) for my small gift business. Each product is code: one script defines every cut part, and the same file produces the cut files, the 3D model, the costing and the product photos.

| | |
|---|---|
| ![Key to the City](images/key-to-city-sculpture.jpg) | ![On-Air Mic](images/on-air-mic-sculpture.jpg) |
| ![Chess Victory](images/chess-victory.jpg) | ![Pet Hero](images/pet-hero-sculpture.jpg) |

_All four images are Blender renders from these scripts, not photos._

## What it does

1. **Kit scripts** (`keepsake_gen/kit_*.py`): each defines a product as flat parts: outlines, slots, engraving and material.
2. **Cut files**: every part is exported as DXF/SVG, ready for a laser cutter.
3. **3D model and renders** (`blender_build.py`, `blender/`): the parts are stacked into a GLB model and rendered in Blender with physical lighting.
4. **Costing** (`costing.py`): prices each part by material area and cut length, then sets a retail price for a target margin at batch sizes of 3 and 10.
5. **Personalization** (`personalize.py`): turns an order (name, date, text) into a fabricator-ready folder. Long names go to manual review instead of being squeezed.
6. **Phone look** (`phone_look.py`): post-processes renders so lifestyle shots read like real phone photos.

## Quality gates I built in

- **No part thinner than 2 mm:** an audit checks every finished cut outline, because thin slivers snap.
- **A minimum text height** (6 mm by default, 9.5 mm capitals on premium kits), so engraving stays readable.
- **Colour from real materials only.** No paint, and no helper lights that make a material look like a colour it isn't.
- **Honest renders.** A render check stops fake bounce cards and reflectors from flattering a product.

## Run it

```
cd keepsake_gen
python run_kits.py --help
```

Blender 4+ is needed for renders; DXF/SVG export and costing run in plain Python.

## Folder layout and fonts

These scripts come from my working Keepsake folder, so they expect its layout: `05_3D_Models/`, `06_Production_Files/` and `07_Manufacturing/` next to the tools, and per-order `personalization.json` files. Paths like `C:\Users\you\...` are placeholders. Point `ROOT` in `costing.py`, `personalize.py` and `run_kits.py` at your own copy. Fonts aren't included. A few older kits still name Windows system fonts and are being moved to open-licence fonts.

## Who wrote what

I run the business, chose the products, and set the design and quality rules. AI coding assistants wrote most of the scripts from my direction, and I reviewed the output against real cutting and assembly constraints.
