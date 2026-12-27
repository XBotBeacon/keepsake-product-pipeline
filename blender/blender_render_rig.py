"""
Product Mockup Render Rig — reusable Blender scene for keepsake product shots
================================================================================
HOW TO RUN
  Option A (interactive): Open Blender, go to the Scripting tab, open this
  file, click Run Script. Edit the PRODUCTS list near the bottom first.

  Option B (headless / CLI, faster for batch runs):
      blender -b --factory-startup -P blender_render_rig.py

WHAT THIS DOES
  - Sets up one consistent studio lighting + camera + world rig, so every
    product you render looks like it belongs to the same catalog instead of
    having to relight from scratch each time.
  - Gives you two import paths matching how your goods are actually made:
      import_flat_cutfile()  -> for anything that starts as a laser-cut
                                 vector file (signs, wall art, cake toppers,
                                 ornaments, photo stands, guest book covers).
                                 Imports the SAME .svg you send the laser
                                 cutter, extrudes it to real thickness, and
                                 textures it — the render matches what
                                 actually gets fabricated.
      import_mesh_product()  -> for solid-body items modeled in SolidWorks
                                 (trophies, bases, anything revolved/lofted).
                                 Export from SolidWorks as .obj or .stl —
                                 Blender does NOT read .step natively.
  - A small material library (wood, brass, brushed acrylic, matte engraved
    fill) you can extend.
  - add_engraved_text() to stamp personalization onto any product.
  - A batch renderer that loops a PRODUCTS list and writes numbered angle
    shots to an output folder per product, ready to drop into product pages.

REQUIREMENTS
  - Blender 4.0+ (uses the newer wm.obj_import operator; if you're on an
    older Blender, swap that call for bpy.ops.import_scene.obj).
  - For DXF cut files: convert to SVG first (Inkscape: File > Save As >
    Plain SVG) — Blender's built-in SVG importer is reliable, its DXF
    support is not.
  - GPU rendering: script attempts to auto-enable CUDA/OPTIX/HIP if your
    Blender preferences have a compatible device; if none is detected it
    silently falls back to CPU (slower, but still works).
"""

import bpy
import os
import math
from math import radians

# --------------------------------------------------------------------------
# CONFIG — edit these paths for your machine
# --------------------------------------------------------------------------
def _default_output_dir():
    """
    Auto-detects a writable output folder instead of hardcoding a username
    (that's what caused the PermissionError under a different account name).
    If this .blend file has been saved, renders go to a 'keepsake-renders'
    folder right next to it. If it's never been saved, falls back to your
    actual Desktop (via os.path.expanduser, which resolves to whichever
    account is really running Blender).
    """
    if bpy.data.filepath:
        return os.path.join(os.path.dirname(bpy.data.filepath), "keepsake-renders")
    return os.path.join(os.path.expanduser("~"), "Desktop", "keepsake-renders")


OUTPUT_DIR = _default_output_dir()  # override with a literal path string if you want a specific folder instead
RENDER_SAMPLES = 128          # bump to 256+ for final hero shots, lower for drafts
RESOLUTION = (2000, 2000)     # square, good default for product-page + social crop
BACKGROUND_COLOR = (0.96, 0.94, 0.90)  # warm ivory seamless backdrop (RGB 0-1)

MATERIAL_COLORS = {
    "walnut":      (0.16, 0.09, 0.05),
    "oak":         (0.55, 0.40, 0.24),
    "birch_ply":   (0.72, 0.58, 0.38),
    "brass":       (0.71, 0.55, 0.20),
    "acrylic_clear": (0.9, 0.9, 0.9),
}

CAMERA_ANGLES = {
    "hero_3q":   {"loc": (2.2, -2.2, 1.6), "rot_deg": (65, 0, 45)},
    "front":     {"loc": (0.0, -3.0, 0.9), "rot_deg": (80, 0, 0)},
    "top_flat":  {"loc": (0.0, 0.0, 3.2), "rot_deg": (0, 0, 0)},
    "detail":    {"loc": (0.6, -0.9, 0.5), "rot_deg": (75, 0, 30)},
}

# --------------------------------------------------------------------------
# SCENE SETUP
# --------------------------------------------------------------------------
def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block_list in (bpy.data.meshes, bpy.data.curves, bpy.data.materials):
        for block in list(block_list):
            if block.users == 0:
                block_list.remove(block)


def setup_render_engine():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = RENDER_SAMPLES
    scene.render.resolution_x, scene.render.resolution_y = RESOLUTION
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX" if "AgX" in [t.name for t in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items] else "Standard"

    # Try GPU
    prefs = bpy.context.preferences.addons.get("cycles")
    if prefs:
        cprefs = prefs.preferences
        for compute_type in ("OPTIX", "CUDA", "HIP", "METAL"):
            try:
                cprefs.compute_device_type = compute_type
                cprefs.get_devices()
                if any(d.type == compute_type for d in cprefs.devices):
                    for d in cprefs.devices:
                        d.use = True
                    scene.cycles.device = "GPU"
                    print(f"[render_rig] GPU device enabled: {compute_type}")
                    break
            except Exception:
                continue
        else:
            scene.cycles.device = "CPU"
            print("[render_rig] No GPU device found, using CPU")


def setup_world_backdrop():
    world = bpy.data.worlds.new("StudioWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*BACKGROUND_COLOR, 1.0)
    bg.inputs[1].default_value = 1.0

    # Seamless sweep backdrop: a curved plane behind/under the product
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
    backdrop = bpy.context.active_object
    backdrop.name = "Backdrop"
    mod = backdrop.modifiers.new("Bevel", "BEVEL")
    mod.width = 1.2
    mod.segments = 24
    mat = bpy.data.materials.new("BackdropMat")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*BACKGROUND_COLOR, 1.0)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
    backdrop.data.materials.append(mat)


def setup_lighting():
    # Three-point rig using area lights — soft, warm, boutique-catalog look
    def add_area(name, loc, rot_deg, power, size, color=(1, 0.96, 0.9)):
        bpy.ops.object.light_add(type="AREA", location=loc)
        light = bpy.context.active_object
        light.name = name
        light.data.energy = power
        light.data.size = size
        light.data.color = color
        light.rotation_euler = tuple(radians(a) for a in rot_deg)
        return light

    add_area("Key_Light",  (2.0, -2.0, 2.5), (55, 0, 45), power=600, size=1.5)
    add_area("Fill_Light", (-2.2, -1.0, 1.5), (60, 0, -60), power=200, size=2.0, color=(0.9, 0.93, 1.0))
    add_area("Rim_Light",  (0.0, 2.2, 2.2), (-50, 0, 180), power=350, size=1.2)


def setup_camera(angle_name="hero_3q"):
    angle = CAMERA_ANGLES[angle_name]
    cam_data = bpy.data.cameras.new(f"Cam_{angle_name}")
    cam_obj = bpy.data.objects.new(f"Cam_{angle_name}", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = angle["loc"]
    cam_obj.rotation_euler = tuple(radians(a) for a in angle["rot_deg"])
    cam_data.lens = 85  # slight telephoto — flattering for product shots, less distortion
    bpy.context.scene.camera = cam_obj
    return cam_obj


# --------------------------------------------------------------------------
# MATERIALS
# --------------------------------------------------------------------------
def make_material(name, base_color, roughness=0.4, metallic=0.0, transmission=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    return mat


def material_library():
    return {
        "walnut": make_material("Walnut", MATERIAL_COLORS["walnut"], roughness=0.35),
        "oak": make_material("Oak", MATERIAL_COLORS["oak"], roughness=0.4),
        "birch_ply": make_material("BirchPly", MATERIAL_COLORS["birch_ply"], roughness=0.5),
        "brass": make_material("Brass", MATERIAL_COLORS["brass"], roughness=0.2, metallic=1.0),
        "acrylic_clear": make_material("AcrylicClear", MATERIAL_COLORS["acrylic_clear"], roughness=0.05, transmission=0.95),
        "engraved_fill": make_material("EngravedFill", (0.05, 0.05, 0.05), roughness=0.6),
    }


# --------------------------------------------------------------------------
# IMPORT: FLAT LASER-CUT GOODS  (signs, wall art, ornaments, cake toppers...)
# --------------------------------------------------------------------------
def import_flat_cutfile(svg_path, thickness_m=0.006, material=None, name="FlatProduct"):
    """
    Imports the exact vector file used for laser cutting, extrudes it to the
    real material thickness, and applies a material. thickness_m is in
    meters (0.006 = 6mm plywood, a common thickness — adjust per material).
    """
    bpy.ops.import_curve.svg(filepath=svg_path)
    imported = [o for o in bpy.context.selected_objects]
    if not imported:
        raise RuntimeError(f"No objects imported from {svg_path}")

    bpy.ops.object.select_all(action="DESELECT")
    for obj in imported:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = imported[0]
    bpy.ops.object.join()
    curve_obj = bpy.context.active_object
    curve_obj.name = name

    # Convert curve to mesh with extrusion (solidify the cut profile)
    curve_obj.data.extrude = thickness_m / 2
    curve_obj.data.dimensions = "2D"
    curve_obj.data.fill_mode = "BOTH"
    bpy.ops.object.convert(target="MESH")

    if material:
        curve_obj.data.materials.append(material)

    # SVG import defaults to a tiny scale (SVG units); normalize to a
    # sensible real-world size — tweak the scale factor per your file.
    curve_obj.scale = (0.01, 0.01, 0.01)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    return curve_obj


# --------------------------------------------------------------------------
# IMPORT: SOLID-BODY GOODS (trophies, bases — from SolidWorks export)
# --------------------------------------------------------------------------
def import_mesh_product(filepath, material=None, name="MeshProduct"):
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".obj":
        bpy.ops.wm.obj_import(filepath=filepath)
    elif ext == ".stl":
        bpy.ops.wm.stl_import(filepath=filepath)
    else:
        raise ValueError(f"Export from SolidWorks as .obj or .stl, got {ext}")

    obj = bpy.context.selected_objects[0]
    obj.name = name
    if material:
        obj.data.materials.append(material)
    return obj


# --------------------------------------------------------------------------
# IMPORT: GLB/GLTF — for BlenderKit downloads, Poly Haven models, or a
# Higgsfield generate_3d output you've saved locally. Use this for fast
# concept iteration; it's not a substitute for SolidWorks accuracy on
# anything you're actually sending to a vendor to fabricate.
# --------------------------------------------------------------------------
def import_glb(filepath, material=None, name="GLBProduct", scale=1.0):
    bpy.ops.import_scene.gltf(filepath=filepath)
    imported = list(bpy.context.selected_objects)
    if not imported:
        raise RuntimeError(f"No objects imported from {filepath}")

    bpy.ops.object.select_all(action="DESELECT")
    for obj in imported:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = imported[0]
    if len(imported) > 1:
        bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (scale, scale, scale)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    if material:
        # Only overrides material if the GLB has none of its own — many
        # BlenderKit/generate_3d assets already come textured, so check
        # obj.data.materials before assuming you need to add one.
        if not obj.data.materials:
            obj.data.materials.append(material)

    return obj


# --------------------------------------------------------------------------
# PERSONALIZATION: engraved / raised text
# --------------------------------------------------------------------------
def add_engraved_text(target_obj, text, location=(0, 0, 0), size=0.03,
                       depth=0.001, raised=False, material=None):
    bpy.ops.object.text_add(location=location)
    text_obj = bpy.context.active_object
    text_obj.data.body = text
    text_obj.data.size = size
    text_obj.data.extrude = depth
    text_obj.data.align_x = "CENTER"
    bpy.ops.object.convert(target="MESH")

    if material:
        text_obj.data.materials.append(material)

    bool_mod = target_obj.modifiers.new("Engrave", "BOOLEAN")
    bool_mod.object = text_obj
    bool_mod.operation = "UNION" if raised else "DIFFERENCE"
    bpy.context.view_layer.objects.active = target_obj
    bpy.ops.object.modifier_apply(modifier="Engrave")

    bpy.data.objects.remove(text_obj, do_unlink=True)
    return target_obj


# --------------------------------------------------------------------------
# BATCH RENDER
# --------------------------------------------------------------------------
def render_product(product_cfg, materials):
    """
    product_cfg example:
      {
        "name": "grad-photo-stand",
        "type": "flat",                 # "flat" or "mesh"
        "file": r"C:\\...\\photo_stand.svg",
        "material": "walnut",
        "thickness_m": 0.009,           # only used for "flat"
        "engrave_text": "CLASS OF 2026",
        "angles": ["hero_3q", "front", "detail"],
      }
    """
    clear_scene()
    setup_render_engine()
    setup_world_backdrop()
    setup_lighting()

    # Camera is created here, BEFORE the file import — so even if the import
    # below fails (missing/renamed file, bad path), the scene still has a
    # valid camera and "no camera found in scene" can't happen. Worst case
    # you get a render of an empty backdrop + a clear FAILED message telling
    # you why, instead of a confusing camera error.
    first_angle = product_cfg.get("angles", ["hero_3q"])[0]
    setup_camera(first_angle)

    if not os.path.isfile(product_cfg["file"]):
        raise FileNotFoundError(
            f"Can't find {product_cfg['file']} — check the path in PRODUCTS "
            f"for '{product_cfg['name']}'. This is almost always the cause "
            f"of a broken render, not the lighting/camera rig."
        )

    mat = materials.get(product_cfg["material"])

    if product_cfg["type"] == "flat":
        obj = import_flat_cutfile(
            product_cfg["file"],
            thickness_m=product_cfg.get("thickness_m", 0.006),
            material=mat,
            name=product_cfg["name"],
        )
    else:
        obj = import_mesh_product(product_cfg["file"], material=mat, name=product_cfg["name"])

    if product_cfg.get("engrave_text"):
        add_engraved_text(obj, product_cfg["engrave_text"], material=materials.get("engraved_fill"))

    out_dir = os.path.join(OUTPUT_DIR, product_cfg["name"])
    os.makedirs(out_dir, exist_ok=True)

    for angle in product_cfg.get("angles", ["hero_3q"]):
        setup_camera(angle)
        bpy.context.scene.render.filepath = os.path.join(out_dir, f"{angle}.png")
        bpy.ops.render.render(write_still=True)
        print(f"[render_rig] wrote {bpy.context.scene.render.filepath}")


# --------------------------------------------------------------------------
# SMOKE TEST — verifies lighting/camera/render work with ZERO external files
# --------------------------------------------------------------------------
def run_smoke_test():
    """
    Run this first, before you have any real SVG/OBJ exports ready. It
    builds a plain cube with the walnut material instead of importing
    anything, so it isolates whether the rig itself (lighting, camera,
    render engine, materials) works — separate from whether your file
    paths are correct. From the Scripting tab's Python console:
        import blender_render_rig as r   # if saved/run as a module, OR
        run_smoke_test()                 # if you just ran this whole file
    Output lands in OUTPUT_DIR/smoke_test/hero_3q.png
    """
    clear_scene()
    setup_render_engine()
    setup_world_backdrop()
    setup_lighting()
    setup_camera("hero_3q")

    mats = material_library()
    bpy.ops.mesh.primitive_cube_add(size=0.3, location=(0, 0, 0.15))
    cube = bpy.context.active_object
    cube.name = "SmokeTestCube"
    cube.data.materials.append(mats["walnut"])

    out_dir = os.path.join(OUTPUT_DIR, "smoke_test")
    os.makedirs(out_dir, exist_ok=True)
    bpy.context.scene.render.filepath = os.path.join(out_dir, "hero_3q.png")
    bpy.ops.render.render(write_still=True)
    print(f"[render_rig] smoke test wrote {bpy.context.scene.render.filepath}")
    print("[render_rig] if that image shows a lit walnut cube on a cream "
          "backdrop, the rig is good — the only work left is pointing "
          "PRODUCTS at real files.")


# --------------------------------------------------------------------------
# EDIT ME: your product list
# --------------------------------------------------------------------------
# These "file" paths are placeholders — replace them with real paths to
# your own SVG (laser-cut) or OBJ/STL (SolidWorks export) files before
# uncommenting the product loop in __main__ below. A relative path also
# works if you keep your design files in a folder next to this .blend.
PRODUCTS = [
    {
        "name": "grad-photo-stand",
        "type": "flat",
        "file": r"REPLACE_WITH_REAL_PATH\photo_stand.svg",
        "material": "walnut",
        "thickness_m": 0.009,
        "engrave_text": "CLASS OF 2026",
        "angles": ["hero_3q", "front", "detail"],
    },
    {
        "name": "acrylic-trophy",
        "type": "mesh",
        "file": r"REPLACE_WITH_REAL_PATH\trophy_base.obj",
        "material": "acrylic_clear",
        "engrave_text": "CHAMPION",
        "angles": ["hero_3q", "front"],
    },
    # Add more product dicts here — flat cut files and solid meshes can mix
    # freely in the same batch run.
]


if __name__ == "__main__":
    # Start here: confirms the rig itself works with no external files needed.
    run_smoke_test()

    # Once the smoke test image looks right, point PRODUCTS (below) at real
    # files and comment this loop back in.
    # mats = material_library()
    # for product in PRODUCTS:
    #     try:
    #         render_product(product, mats)
    #     except Exception as e:
    #         print(f"[render_rig] FAILED on {product['name']}: {e}")
