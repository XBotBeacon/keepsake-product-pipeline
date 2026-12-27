"""
Family Category Mockup Set — portfolio placeholders, no external files needed
================================================================================
WHAT THIS IS
  A self-contained Blender script (no SVG/OBJ files required) that builds six
  procedural "Family" category product mockups and renders each one, so you
  have real catalog/portfolio images before you've fabricated anything.

  Four are pure engraving (no photo needed at all — matches your instinct to
  lean away from UV-printed/photo content and toward laser-cut/etched work).
  Two include a clearly labeled placeholder panel where a real photo would
  go later — a light checkered rectangle with "YOUR PHOTO HERE" text, so you
  can swap in a real photo (yours, or AI-generated) after the fact without
  re-modeling anything.

HOW TO RUN
  Blender 4.0+, Scripting tab, open this file, click Run Script. Nothing to
  edit before the first run — it's fully self-contained on purpose, since
  file-path issues have been the main friction so far.

  Output lands in a "family-renders" folder next to wherever this .blend is
  saved (or your Desktop if unsaved) — same auto-detect logic as the main
  render rig script, so no hardcoded usernames to break on your machine.

SWAPPING IN A REAL PHOTO LATER
  Once you have an actual photo to use, call:
      swap_placeholder_for_image(placeholder_obj, r"C:\path\to\photo.jpg")
  on the object returned by whichever builder made that product. This just
  replaces the checker material with an actual image texture — the geometry
  doesn't change.
"""

import bpy
import os
from math import radians

# --------------------------------------------------------------------------
# CONFIG
# --------------------------------------------------------------------------
def _default_output_dir():
    if bpy.data.filepath:
        return os.path.join(os.path.dirname(bpy.data.filepath), "family-renders")
    return os.path.join(os.path.expanduser("~"), "Desktop", "family-renders")


OUTPUT_DIR = _default_output_dir()
RENDER_SAMPLES = 128
RESOLUTION = (1800, 1800)
BACKGROUND_COLOR = (0.96, 0.94, 0.90)
FAMILY_NAME = "DEMOPOULOS"  # <- change to your actual surname/brand test name
EST_YEAR = "2026"

WOOD_COLOR = (0.30, 0.19, 0.11)       # warm walnut
ENGRAVE_COLOR = (0.06, 0.06, 0.06)    # dark engraved-fill look
PLACEHOLDER_LABEL = "YOUR PHOTO HERE"

CAMERA_ANGLES = {
    "hero_3q": {"loc": (1.1, -1.1, 0.85), "rot_deg": (65, 0, 45)},
    "front":   {"loc": (0.0, -1.5, 0.45), "rot_deg": (80, 0, 0)},
}


# --------------------------------------------------------------------------
# SCENE / RIG (same approach as blender_render_rig.py, kept self-contained
# here on purpose so this file has zero dependency on the other one)
# --------------------------------------------------------------------------
def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def setup_render_engine():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = RENDER_SAMPLES
    scene.render.resolution_x, scene.render.resolution_y = RESOLUTION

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
                    break
            except Exception:
                continue
        else:
            scene.cycles.device = "CPU"


def setup_backdrop():
    world = bpy.data.worlds.new("FamilyWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (*BACKGROUND_COLOR, 1.0)

    bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, 0))
    backdrop = bpy.context.active_object
    backdrop.name = "Backdrop"
    mat = bpy.data.materials.new("BackdropMat")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*BACKGROUND_COLOR, 1.0)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
    backdrop.data.materials.append(mat)


def setup_lighting():
    def add_area(name, loc, rot_deg, power, size, color=(1, 0.96, 0.9)):
        bpy.ops.object.light_add(type="AREA", location=loc)
        light = bpy.context.active_object
        light.name = name
        light.data.energy = power
        light.data.size = size
        light.data.color = color
        light.rotation_euler = tuple(radians(a) for a in rot_deg)

    add_area("Key_Light", (1.2, -1.2, 1.4), (55, 0, 45), power=250, size=1.0)
    add_area("Fill_Light", (-1.3, -0.6, 0.9), (60, 0, -60), power=90, size=1.2, color=(0.9, 0.93, 1.0))
    add_area("Rim_Light", (0.0, 1.2, 1.2), (-50, 0, 180), power=150, size=0.8)


def setup_camera(angle_name):
    angle = CAMERA_ANGLES[angle_name]
    cam_data = bpy.data.cameras.new(f"Cam_{angle_name}")
    cam_obj = bpy.data.objects.new(f"Cam_{angle_name}", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = angle["loc"]
    cam_obj.rotation_euler = tuple(radians(a) for a in angle["rot_deg"])
    cam_data.lens = 85
    bpy.context.scene.camera = cam_obj


def wood_material():
    mat = bpy.data.materials.new("Walnut")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*WOOD_COLOR, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.4
    return mat


def engrave_material():
    mat = bpy.data.materials.new("EngraveFill")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*ENGRAVE_COLOR, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.6
    return mat


def placeholder_material():
    mat = bpy.data.materials.new("PlaceholderPanel")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    checker = nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 10.0
    checker.inputs["Color1"].default_value = (0.88, 0.88, 0.88, 1)
    checker.inputs["Color2"].default_value = (0.78, 0.78, 0.78, 1)
    links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    return mat


# --------------------------------------------------------------------------
# TEXT / ENGRAVING HELPERS
# --------------------------------------------------------------------------
def add_flat_text(text, location, size=0.04, extrude=0.001, material=None, align="CENTER"):
    bpy.ops.object.text_add(location=location)
    obj = bpy.context.active_object
    obj.data.body = text
    obj.data.size = size
    obj.data.extrude = extrude
    obj.data.align_x = align
    bpy.ops.object.convert(target="MESH")
    if material:
        obj.data.materials.append(material)
    return obj


def add_engraved_text(target_obj, text, location, size=0.035, depth=0.0015, material=None):
    """Boolean-cuts text into target_obj's surface (a real engraved look)."""
    bpy.ops.object.text_add(location=location)
    text_obj = bpy.context.active_object
    text_obj.data.body = text
    text_obj.data.size = size
    text_obj.data.extrude = depth
    text_obj.data.align_x = "CENTER"
    bpy.ops.object.convert(target="MESH")

    bool_mod = target_obj.modifiers.new("Engrave", "BOOLEAN")
    bool_mod.object = text_obj
    bool_mod.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = target_obj
    bpy.ops.object.modifier_apply(modifier="Engrave")

    if material:
        target_obj.data.materials.append(material)

    bpy.data.objects.remove(text_obj, do_unlink=True)


def add_photo_placeholder(location, width, height, label=PLACEHOLDER_LABEL):
    """Creates a checkered panel + centered label text marking a future photo spot."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=location)
    panel = bpy.context.active_object
    panel.name = "PhotoPlaceholder"
    panel.scale = (width / 2, height / 2, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    panel.data.materials.append(placeholder_material())

    label_loc = (location[0], location[1] - 0.001, location[2])
    add_flat_text(label, label_loc, size=min(width, height) * 0.12, extrude=0.0003,
                  material=engrave_material())
    return panel


def swap_placeholder_for_image(panel_obj, image_path):
    """Call this later once you have a real photo — replaces the checker
    material with an actual image texture on the same panel geometry."""
    mat = bpy.data.materials.new("RealPhoto")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    img_node = nodes.new("ShaderNodeTexImage")
    img_node.image = bpy.data.images.load(image_path)
    links.new(img_node.outputs["Color"], bsdf.inputs["Base Color"])
    panel_obj.data.materials.clear()
    panel_obj.data.materials.append(mat)


# --------------------------------------------------------------------------
# PRODUCT BUILDERS — each is self-contained, procedural, no external files
# --------------------------------------------------------------------------
def build_family_crest_sign():
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.15))
    sign = bpy.context.active_object
    sign.name = "FamilyCrestSign"
    sign.scale = (0.22, 0.006, 0.30)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = sign.modifiers.new("Round", "BEVEL")
    mod.width = 0.01
    mod.segments = 6
    bpy.context.view_layer.objects.active = sign
    bpy.ops.object.modifier_apply(modifier="Round")

    add_engraved_text(sign, "THE", (0, -0.01, 0.24), size=0.022)
    add_engraved_text(sign, FAMILY_NAME, (0, -0.01, 0.19), size=0.028)
    add_engraved_text(sign, "FAMILY", (0, -0.01, 0.14), size=0.022)
    add_engraved_text(sign, f"EST. {EST_YEAR}", (0, -0.01, 0.05), size=0.016)
    sign.data.materials.append(wood_material())
    return sign


def build_family_tree():
    bpy.ops.mesh.primitive_circle_add(radius=0.20, fill_type="NGON", location=(0, 0, 0.20))
    backing = bpy.context.active_object
    backing.name = "FamilyTreeBacking"
    solid = backing.modifiers.new("Solid", "SOLIDIFY")
    solid.thickness = 0.008
    bpy.context.view_layer.objects.active = backing
    bpy.ops.object.modifier_apply(modifier="Solid")
    backing.data.materials.append(wood_material())

    # simple branching tree: trunk + 4 angled branches, all thin extruded strips
    def branch(loc, rot_z_deg, length):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        b = bpy.context.active_object
        b.scale = (0.006, 0.006, length / 2)
        b.rotation_euler = (radians(90), 0, radians(rot_z_deg))
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        b.data.materials.append(engrave_material())
        return b

    branch((0, -0.005, 0.06), 0, 0.16)
    branch((0, -0.005, 0.16), 30, 0.12)
    branch((0, -0.005, 0.16), -30, 0.12)
    branch((0, -0.005, 0.22), 60, 0.10)
    branch((0, -0.005, 0.22), -60, 0.10)

    for i, name in enumerate(["MOM", "DAD", "SIS"]):
        add_engraved_text(backing, name, (-0.06 + i * 0.06, -0.01, 0.28), size=0.014)

    return backing


def build_recipe_box():
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.06))
    box = bpy.context.active_object
    box.name = "RecipeBox"
    box.scale = (0.14, 0.10, 0.06)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = box.modifiers.new("Round", "BEVEL")
    mod.width = 0.006
    mod.segments = 4
    bpy.context.view_layer.objects.active = box
    bpy.ops.object.modifier_apply(modifier="Round")
    box.data.materials.append(wood_material())

    add_engraved_text(box, f"{FAMILY_NAME} KITCHEN", (0, -0.101, 0.06), size=0.014)
    return box


def build_established_sign():
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.10))
    sign = bpy.context.active_object
    sign.name = "EstablishedSign"
    sign.scale = (0.32, 0.006, 0.06)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    sign.data.materials.append(wood_material())
    add_engraved_text(sign, f"THE {FAMILY_NAME} FAMILY  \u00b7  EST. {EST_YEAR}",
                       (0, -0.01, 0.10), size=0.018)
    return sign


def build_milestone_plaque():
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.14))
    plaque = bpy.context.active_object
    plaque.name = "MilestonePlaque"
    plaque.scale = (0.16, 0.006, 0.22)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    plaque.data.materials.append(wood_material())

    add_engraved_text(plaque, "OUR FAMILY MILESTONE", (0, -0.01, 0.245), size=0.013)
    panel = add_photo_placeholder((0, -0.007, 0.14), width=0.11, height=0.11)
    add_engraved_text(plaque, "[ DATE ]", (0, -0.01, 0.045), size=0.014)
    return plaque, panel


def build_photo_frame():
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.15))
    outer = bpy.context.active_object
    outer.scale = (0.18, 0.01, 0.22)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.15))
    inner = bpy.context.active_object
    inner.scale = (0.13, 0.02, 0.17)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    bool_mod = outer.modifiers.new("Hole", "BOOLEAN")
    bool_mod.object = inner
    bool_mod.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = outer
    bpy.ops.object.modifier_apply(modifier="Hole")
    bpy.data.objects.remove(inner, do_unlink=True)

    outer.name = "PhotoFrame"
    outer.data.materials.append(wood_material())
    add_engraved_text(outer, f"THE {FAMILY_NAME}S", (0, -0.011, 0.34), size=0.014)

    panel = add_photo_placeholder((0, -0.005, 0.15), width=0.12, height=0.16)
    return outer, panel


# --------------------------------------------------------------------------
# RENDER LOOP
# --------------------------------------------------------------------------
PRODUCTS = [
    ("family-crest-sign", build_family_crest_sign),
    ("family-tree-wall-art", build_family_tree),
    ("family-recipe-box", build_recipe_box),
    ("family-established-sign", build_established_sign),
    ("family-milestone-plaque", build_milestone_plaque),
    ("family-photo-frame", build_photo_frame),
]


def render_all():
    for name, builder in PRODUCTS:
        clear_scene()
        setup_render_engine()
        setup_backdrop()
        setup_lighting()
        builder()

        out_dir = os.path.join(OUTPUT_DIR, name)
        os.makedirs(out_dir, exist_ok=True)
        for angle in ("hero_3q", "front"):
            setup_camera(angle)
            bpy.context.scene.render.filepath = os.path.join(out_dir, f"{angle}.png")
            bpy.ops.render.render(write_still=True)
            print(f"[family_mockups] wrote {bpy.context.scene.render.filepath}")


if __name__ == "__main__":
    render_all()
    print(f"[family_mockups] done — check {OUTPUT_DIR}")
