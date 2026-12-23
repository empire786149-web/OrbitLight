# SPDX-License-Identifier: GPL-3.0-or-later
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbitlight

orbitlight.register()
scene = bpy.context.scene
old = scene.camera
cube = bpy.context.object
cube.location = (4, -2, 3)
cube.scale = (.2, .6, 1.5)
bpy.ops.mesh.primitive_cube_add(location=(6, -3, 2))
cube.select_set(True)
for look, w, h in [('STUDIO', 1920, 1080), ('DUSK', 1080, 1920), ('NEON', 800, 800)]:
    scene.render.resolution_x, scene.render.resolution_y = w, h
    assert bpy.ops.object.orbitlight_build(look=look, sweep=180, activate=False) == {'FINISHED'}
    assert scene.camera == old
    rig = scene.collection.children[-1]
    assert sum(o.type == 'LIGHT' for o in rig.objects) == 3
    cam = next(o for o in rig.objects if o.type == 'CAMERA')
    scene.frame_set(scene.frame_start)
    start = cam.matrix_world.translation.copy()
    for f in (scene.frame_start, 125, scene.frame_end):
        scene.frame_set(f)
        for obj in bpy.context.selected_objects:
            for corner in obj.bound_box:
                x, y, z = world_to_camera_view(scene, cam, obj.matrix_world @ Vector(corner))
                assert 0 < x < 1 and 0 < y < 1 and cam.data.clip_start < z < cam.data.clip_end
    assert (cam.matrix_world.translation - start).length > 1
assert bpy.ops.object.orbitlight_build(sweep=0) == {'FINISHED'}
assert scene.camera.parent.animation_data is None
bpy.ops.object.select_all(action='DESELECT')
try:
    orbitlight.bounds(bpy.context)
except ValueError:
    pass
else:
    raise AssertionError("Empty selection should fail")
orbitlight.unregister()
print("OrbitLight tests passed", bpy.app.version_string)
