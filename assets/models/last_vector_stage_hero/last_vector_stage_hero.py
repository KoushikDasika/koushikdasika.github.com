"""Stage for the hero ship: one placed ship, a sun and an authored camera (one frame)."""
import math
import bpy
from mathutils import Vector

SHIP = 'last_vector_hero'
SIZE = 180.0


def build():
    ship = load_asset(SHIP).place('stage_ship', (0, 0, 0), (0, 0, 0), (1, 1, 1))
    ship.animation_data_create()
    sun = bpy.data.lights.new('stage_sun', 'SUN')
    sun.energy = 4.5
    sun_obj = bpy.data.objects.new('stage_sun', sun)
    bpy.context.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = Vector((0.5, 0.7, -0.6)).to_track_quat('-Z', 'Y').to_euler()
    world = bpy.data.worlds.new('stage_world')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.01, 0.012, 0.02, 1)
    bpy.context.scene.world = world
    cam_data = bpy.data.cameras.new('stage_camera')
    cam_data.lens, cam_data.clip_end = 35, 100000
    cam = bpy.data.objects.new('stage_camera', cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = (SIZE * 0.9, -SIZE * 1.1, SIZE * 0.55)
    target = bpy.data.objects.new('stage_target', None)
    bpy.context.collection.objects.link(target)
    target.location = (0, 0, SIZE * 0.1)
    con = cam.constraints.new('TRACK_TO')
    con.target = target
    con.track_axis, con.up_axis = 'TRACK_NEGATIVE_Z', 'UP_Y'
    bpy.context.scene.camera = cam
    bpy.context.scene.frame_start = bpy.context.scene.frame_end = 1
    # a two-key action so the stage is a valid animated scene
    ship.keyframe_insert('location', frame=1)
    ship.location = (0, 0, 0.001)
    ship.keyframe_insert('location', frame=2)
    ship.animation_data.action.name = 'stage_hold_action'
