# SPDX-License-Identifier: GPL-3.0-or-later
"""OrbitLight: create an editable lighting rig and turntable camera."""
import math

import bpy
from mathutils import Vector

bl_info = {
    "name": "OrbitLight",
    "author": "OrbitLight contributors",
    "version": (1, 0, 0),
    "blender": (3, 6, 0),
    "location": "3D Viewport > F3 > OrbitLight",
    "category": "Camera",
}

# Linear RGB and power per squared unit of subject radius.
LOOKS = {
    "STUDIO": [((1, .94, .85), 380), ((.72, .84, 1), 145), ((1, 1, 1), 490)],
    "DUSK": [((1, .42, .14), 470), ((.22, .45, 1), 165), ((1, .18, .045), 720)],
    "NEON": [((.06, .65, 1), 390), ((.58, .09, 1), 120), ((1, .025, .31), 820)],
}


def bounds(context):
    graph = context.evaluated_depsgraph_get()
    points = [
        obj.matrix_world @ Vector(corner)
        for source in context.selected_objects if source.type == "MESH"
        for obj in [source.evaluated_get(graph)] if len(obj.data.vertices)
        for corner in obj.bound_box
    ]
    if not points:
        raise ValueError("Select at least one nonempty mesh in Object Mode")
    center = Vector((min(axis) + max(axis)) / 2 for axis in zip(*points))
    radius = max((p - center).length for p in points)
    if radius < 1e-5:
        raise ValueError("Selection is too small to frame")
    return center, radius


def build(context, look, lens, sweep, activate):
    scene = context.scene
    center, r = bounds(context)
    collection = bpy.data.collections.new("OrbitLight " + look.title())
    scene.collection.children.link(collection)

    def add(name, data, position, parent=None):
        obj = bpy.data.objects.new("OL " + name, data)
        collection.objects.link(obj)
        obj.parent = parent
        obj.location = position
        return obj

    pivot = add("Pivot", None, center)
    pivot.empty_display_size = .15 * r
    camera = bpy.data.cameras.new("OL Lens")
    camera.lens = lens
    camera.sensor_fit = "HORIZONTAL"
    render = scene.render
    aspect = (render.resolution_x * render.pixel_aspect_x /
              (render.resolution_y * render.pixel_aspect_y))
    half_angle = math.atan(camera.sensor_width / (2 * lens * max(1, aspect)))
    distance = 1.12 * r / math.sin(half_angle)
    camera.clip_start = max(.00001, .01 * r)
    camera.clip_end = max(1000, distance + 100 * r)
    offset = Vector((.48, -1, .32)).normalized() * distance
    shot = add("Camera", camera, offset, pivot)
    shot.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()

    layout = [("Key", (-2, -2, 2.6), 2.4), ("Fill", (2, -1, 1), 3),
              ("Rim", (.6, 2.2, 1.8), 1.5)]
    for (name, direction, size), (rgb, power) in zip(layout, LOOKS[look]):
        light = bpy.data.lights.new("OL " + name, "AREA")
        light.color = rgb
        light.energy = power * r * r
        light.shape = "DISK"
        light.size = size * r
        delta = Vector(direction) * r
        lamp = add(name, light, center + delta)
        lamp.rotation_euler = (-delta).to_track_quat("-Z", "Y").to_euler()

    if sweep and scene.frame_end > scene.frame_start:
        for frame, degrees in [(scene.frame_start, 0), (scene.frame_end, sweep)]:
            pivot.rotation_euler.z = math.radians(degrees)
            pivot.keyframe_insert(data_path="rotation_euler", index=2, frame=frame)
        scene.frame_set(scene.frame_current, subframe=scene.frame_subframe)
    if activate:
        scene.camera = shot
    return shot


class ORBITLIGHT_OT_build(bpy.types.Operator):
    bl_idname = "object.orbitlight_build"
    bl_label = "OrbitLight: Frame Selection"
    bl_description = "Create a camera and three lights around selected meshes"
    bl_options = {"REGISTER", "UNDO"}

    look: bpy.props.EnumProperty(name="Lighting", items=[
        (k, k.title(), "Create " + k.lower() + " lights") for k in LOOKS])
    lens: bpy.props.FloatProperty(name="Lens (mm)", default=50, min=18, max=200)
    sweep: bpy.props.FloatProperty(name="Orbit (degrees)", default=60, min=-360, max=360)
    activate: bpy.props.BoolProperty(name="Use as scene camera", default=True)

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT"

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def execute(self, context):
        try:
            build(context, self.look, self.lens, self.sweep, self.activate)
        except ValueError as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        return {"FINISHED"}


def register():
    bpy.utils.register_class(ORBITLIGHT_OT_build)


def unregister():
    bpy.utils.unregister_class(ORBITLIGHT_OT_build)


if __name__ == "__main__":
    register()
