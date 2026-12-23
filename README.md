# OrbitLight

Frame a Blender product shot and build an editable three-point lighting setup from a mesh selection. The camera orbits while the lights stay fixed, so reflections travel across the subject.

## First shot

1. Download this repository with **Code > Download ZIP** and extract it.
2. Open a scene in Blender. In the Scripting workspace, open **orbitlight.py** in the Text Editor and choose **Run Script** once per session.
3. In Object Mode select your subject meshes. Leave out the floor and backdrop.
4. Hover over the 3D Viewport, press **F3**, search **OrbitLight**, and choose **Frame Selection**.
5. Choose a look, focal length and orbit angle. Press **OK**, then **Numpad 0** for camera view. Use Rendered shading with scene lights enabled. Scrub the timeline to preview motion.

| Look | Lighting | Try it with |
| --- | --- | --- |
| Studio | Soft neutral key, cool fill, white rim | Product mockups |
| Dusk | Amber key, blue fill, orange rim | Vehicle paint |
| Neon | Cyan key, violet fill, pink rim | Glossy props |

Try Dusk at 70 mm with a 35 degree orbit for a slow reveal. Use negative angles to reverse direction or zero for a still. Animation spans the current scene frame range and uses Blender's default keyframe interpolation.

## How it works

The tool measures evaluated mesh bounding boxes in world space at the current frame. A sphere around their combined bounds sets the camera distance using the narrower field of view and 12% extra distance. Area light widths scale with radius and power scales with radius squared.

Every run adds a new collection containing a pivot, camera and three area lights. Clear **Use as scene camera** to preserve the existing active camera. Existing lights still contribute. Undo before trying a different look to avoid stacking rigs.

Only mesh geometry is measured. Moving subjects, unconverted instances, walls and other obstructions may require manual adjustment. Rebuild after changing the output aspect ratio. The tool leaves render engine, world, exposure and output paths alone.

## Run the tests

From this folder with Blender on your PATH:

    blender --background --factory-startup --python-exit-code 1 --python test_orbitlight.py

Tested in Blender 3.6.0, 5.0.1 and 5.2.1 LTS. Tests check projected corners at three frames for landscape, portrait and square renders, camera selection, light count, motion, still mode and empty selection handling. They do not score rendered image quality.

Issues and pull requests are welcome. For framing reports include Blender version, output dimensions, pixel aspect and a minimal reproduction.

## License

GNU GPL version 3 or later. See [LICENSE](LICENSE).
