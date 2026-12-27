"""UV-print artwork + colour-tint post-step for the audit-FIX kits (2026-10-29).

Generator side (import from a kit module, called while the product is built):
    from fixkit_post import uv_print, tints
    uv_print(SLUG, "part_name", outline, [(geom, (r, g, b)), ...], bg=(255, 255, 255))
        -> paints the layers (in order, clipped to the outline) into
           06_Production_Files/<slug>/uv_print/<part>_600dpi.png   (the file Pololu prints)
           05_3D_Models/<slug>/uv/<part>.png                        (texture for the 3D model)
           and records the part's outline bounds in 05_3D_Models/<slug>/uv/post.json.
    tints(SLUG, {material_key: ((r, g, b) linear, roughness, coat), ...})
        -> gloss colours for Ponoko colour acrylic (blender_build has no coloured acrylics).

Blender side (after blender_build.py --no-render <slug>):
    blender -b --factory-startup --python fixkit_post.py -- --samples 64 <slug>
  maps each UV texture planar onto its part (part-local XY = the outline's mm coordinates),
  recolours tinted materials, renders <slug>_preview.png, saves the .blend, re-exports the GLB.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def _meta_path(slug):
    return os.path.join(ROOT, "05_3D_Models", slug, "uv", "post.json")


def _load(slug):
    p = _meta_path(slug)
    if os.path.exists(p):
        try:
            return json.load(open(p, encoding="utf-8"))
        except Exception:
            pass
    return {"uv": {}, "tints": {}}


def _save(slug, meta):
    p = _meta_path(slug)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(meta, open(p, "w", encoding="utf-8"), indent=1)


def _paint(outline, layers, bg, px_mm, path):
    import numpy as np
    from PIL import Image, ImageDraw
    from geom import polys
    x0, y0, x1, y1 = outline.bounds
    W, H = max(2, int(round((x1 - x0) * px_mm))), max(2, int(round((y1 - y0) * px_mm)))
    im = Image.new("RGB", (W, H), tuple(bg))
    dr = ImageDraw.Draw(im)

    def xy(c):
        return [((x - x0) * px_mm, (y1 - y) * px_mm) for x, y in c]

    for g, rgb in layers:
        if g is None or g.is_empty:
            continue
        mk = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mk)
        for p in polys(g):
            md.polygon(xy(p.exterior.coords), fill=255)
            for r in p.interiors:
                md.polygon(xy(r.coords), fill=0)
        im.paste(Image.new("RGB", (W, H), tuple(int(v) for v in rgb)), (0, 0), mk)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, dpi=(px_mm * 25.4, px_mm * 25.4))
    del dr, np


def uv_print(slug, part_name, outline, layers, bg=(255, 255, 255), tex_px_mm=6.0, prod_dpi=600, trans=0.0):
    """layers: [(shapely geometry, (R, G, B) 0-255), ...] in part-local mm, painted in order.
    trans > 0: print on clear acrylic without white underbase (render as tinted transparent)."""
    tex = os.path.join(ROOT, "05_3D_Models", slug, "uv", f"{part_name}.png")
    _paint(outline, layers, bg, tex_px_mm, tex)
    prod = os.path.join(ROOT, "06_Production_Files", slug, "uv_print", f"{part_name}_{prod_dpi}dpi.png")
    _paint(outline, layers, bg, prod_dpi / 25.4, prod)
    meta = _load(slug)
    meta["uv"][part_name] = {"file": f"{part_name}.png", "bounds": list(outline.bounds), "trans": trans}
    _save(slug, meta)


def reset(slug):
    """Call once at the top of the product function so stale entries don't survive a redesign."""
    _save(slug, {"uv": {}, "tints": {}})


def tints(slug, mapping):
    meta = _load(slug)
    meta["tints"].update({k: list(v) for k, v in mapping.items()})
    _save(slug, meta)


# ------------------------------------------------------------------ Blender side
def _blender_main():
    import bpy
    sys.path.insert(0, HERE)
    import blender_build as BB   # parses --samples / --res after "--"
    for slug in BB.slugs:
        out = os.path.join(BB.MODELS, slug)
        meta = json.load(open(_meta_path(slug), encoding="utf-8"))
        bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
        BB.setup_render()
        root = bpy.data.objects[slug]
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        tint_mats = {}
        for key, (rgb, rough, coat) in meta.get("tints", {}).items():
            tint_mats[key] = BB.plain(f"tint_{key}", tuple(rgb), rough=rough, coat=coat)
        uvm, prints, done_mesh = {}, [], set()
        n_uv = n_t = 0
        for o in objs:
            base = o.name.split(".")[0]
            info = meta.get("uv", {}).get(base)
            if info is not None:
                me = o.data
                if me.name not in done_mesh:
                    done_mesh.add(me.name)
                    x0, y0, x1, y1 = [v * 0.001 for v in info["bounds"]]
                    while me.uv_layers:
                        me.uv_layers.remove(me.uv_layers[0])
                    uv = me.uv_layers.new(name="UVMap")
                    for li, loop in enumerate(me.loops):
                        co = me.vertices[loop.vertex_index].co
                        uv.data[li].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
                if base not in uvm:
                    m = bpy.data.materials.new(f"uvprint_{base}")
                    m.use_nodes = True
                    nt = m.node_tree
                    b = nt.nodes.get("Principled BSDF")
                    tex = nt.nodes.new("ShaderNodeTexImage")
                    tex.image = bpy.data.images.load(os.path.join(out, "uv", info["file"]), check_existing=True)
                    gam = nt.nodes.new("ShaderNodeGamma")   # render only: studio light washes prints out
                    gam.inputs["Gamma"].default_value = 1.5
                    nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
                    nt.links.new(gam.outputs["Color"], b.inputs["Base Color"])
                    b.inputs["Roughness"].default_value = 0.25
                    b.inputs["Coat Weight"].default_value = 0.3
                    if info.get("trans"):
                        b.inputs["Transmission Weight"].default_value = info["trans"]
                        b.inputs["Roughness"].default_value = 0.05
                    m.diffuse_color = (0.7, 0.7, 0.7, 1)
                    uvm[base] = m
                    prints.append((nt, tex, b))
                for i, slot in enumerate(o.material_slots):
                    if i == 0 or (slot.material and slot.material.name.startswith("photo")):
                        slot.material = uvm[base]
                n_uv += 1
                continue
            m = tint_mats.get(o.get("material"))
            if m is not None and o.material_slots:
                o.material_slots[0].material = m
                n_t += 1
        sc = bpy.context.scene
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
        for nt, tex, b in prints:      # GLB: true print colours straight from the texture
            nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
        BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
        print(f"POST {slug}: {n_uv} UV-printed objects, {n_t} tinted, GLB "
              f"{os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
    except ImportError:
        print(__doc__)
        raise SystemExit(0)
    _blender_main()
