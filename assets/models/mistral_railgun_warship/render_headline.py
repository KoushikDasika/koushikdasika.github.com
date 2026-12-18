"""Render the checked asset as a 1600 x 900 editorial image.

Run from repository root with Blender 4.0.2:
blender --background --factory-startup --python assets/models/mistral_railgun_warship/render_headline.py
The asset build remains separate from this publication-only camera/light setup.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil

import bpy
from mathutils import Vector


FOLDER = Path(__file__).resolve().parent
ROOT = FOLDER.parents[2]
NAME = 'mistral_railgun_warship'
SOURCE = FOLDER / f'{NAME}.py'
spec = importlib.util.spec_from_file_location(NAME, SOURCE)
asset = importlib.util.module_from_spec(spec)
spec.loader.exec_module(asset)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
asset.build()
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.use_gtao = True
scene.eevee.gtao_distance = 3
scene.eevee.use_soft_shadows = True
scene.eevee.taa_render_samples = 128
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.world.color = (.018, .025, .045)
scene.view_settings.view_transform = 'AgX'


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()


bpy.ops.object.camera_add(location=(100, -125, 100))
camera = bpy.context.object
camera.name = 'headline_camera'
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 120
camera.data.lens = 50
camera.data.clip_end = 1000
aim(camera, (0, 0, 9))
scene.camera = camera
for name, xyz, power, colour, size in (
    ('cool_key', (10, -35, 95), 1600000, (.72, .85, 1), 65),
    ('warm_rim', (-45, 45, 60), 2000000, (1, .58, .32), 50),
    ('bow_fill', (70, 35, 35), 800000, (.25, .7, 1), 40),
):
    bpy.ops.object.light_add(type='AREA', location=xyz)
    light = bpy.context.object
    light.name = name
    light.data.energy = power
    light.data.color = colour
    light.data.shape = 'DISK'
    light.data.size = size
    aim(light, (0, 0, 8))
scene.use_nodes = True
nodes = scene.node_tree.nodes
nodes.clear()
layers = nodes.new('CompositorNodeRLayers')
glow = nodes.new('CompositorNodeGlare')
glow.glare_type = 'FOG_GLOW'
glow.quality = 'HIGH'
glow.threshold = 2
glow.size = 8
output = nodes.new('CompositorNodeComposite')
scene.node_tree.links.new(layers.outputs['Image'], glow.inputs['Image'])
scene.node_tree.links.new(glow.outputs['Image'], output.inputs['Image'])
report_dir = ROOT / 'reports/blender' / NAME
report_dir.mkdir(parents=True, exist_ok=True)
image = report_dir / 'headline.png'
scene.render.filepath = str(image)
bpy.ops.render.render(write_still=True)
public = ROOT / 'public/assets/images/blog/trying-mistral-5/railgun-warship.png'
shutil.copyfile(image, public)
(report_dir / 'headline.json').write_text(json.dumps({
    'blender': bpy.app.version_string,
    'engine': scene.render.engine,
    'resolution': [1600, 900],
    'source': str(SOURCE.relative_to(ROOT)),
    'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    'renderer_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'image_sha256': hashlib.sha256(image.read_bytes()).hexdigest(),
    'image': str(image.relative_to(ROOT)),
    'published': str(public.relative_to(ROOT)),
}, indent=2) + '\n')
