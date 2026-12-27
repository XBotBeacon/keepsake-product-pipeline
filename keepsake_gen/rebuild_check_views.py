"""Render front and three-quarter photo comparison views from a rebuilt blend."""
import sys
import math
import shutil
from pathlib import Path
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[2]
slugs = sys.argv[sys.argv.index('--') + 1:]
for slug in slugs:
    folder = root / '05_3D_Models' / slug
    bpy.ops.wm.open_mainfile(filepath=str(folder / (slug + '.blend')))
    scene = bpy.context.scene
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.cycles.device = 'CPU'
    check = folder / '_check'
    check.mkdir(exist_ok=True)
    shutil.copy2(folder / (slug + '_preview.png'), check / 'three-quarter.png')
    # Keep the studio sweep from obscuring low edges in the orthographic check.
    if bpy.data.objects.get('_backdrop'):
        bpy.data.objects['_backdrop'].hide_render = True
    product = bpy.data.objects[slug]
    bpy.context.view_layer.update()
    points = [o.matrix_world @ Vector(v) for o in product.children_recursive
              if o.type == 'MESH' for v in o.bound_box]
    lo = Vector(tuple(min(p[i] for p in points) for i in range(3)))
    hi = Vector(tuple(max(p[i] for p in points) for i in range(3)))
    center = (lo + hi) / 2
    camera = scene.camera
    camera.data.type = 'ORTHO'
    # Face-on means top for predominantly horizontal products.
    geometry = __import__('json').loads((folder / (slug + '.geometry.json')).read_text())
    top = geometry['camera'] == 'top_3q'
    direction = Vector((0, 0, 1)) if top else Vector((0, -1, 0))
    camera.location = center + direction * max((hi-lo).length * 3, 0.3)
    camera.rotation_euler = (center-camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.ortho_scale = max(hi.x-lo.x, (hi.y-lo.y if top else hi.z-lo.z) * 4/3) * 1.18
    scene.render.filepath = str(check / 'front.png')
    bpy.ops.render.render(write_still=True)
