"""Renders the frames of one animation clip at a fixed time step, for the animation critic.

    blender -b -P blender_clip_frames.py -- model.glb outdir/ --clip walk
    blender -b -P blender_clip_frames.py -- model.glb outdir/ --clip slash --step 0.03 --view three-quarter --close
    blender -b -P blender_clip_frames.py -- model.glb --list

Then join them:  python contact_sheet.py outdir/ --step 0.05 --out walk-side.jpg

--clip    name of the clip (see --list). Default: the first one in the file.
--step    seconds between frames. Default 0.05; use 0.02 to 0.03 for fast attacks.
--view    side (default), front, back or three-quarter.
--close   frame the upper half only, to judge the face, hands and torso.
--follow  keep the character in the middle. Without it the camera stays still, which is what shows a sliding foot.
          A clip that travels needs --follow together with --close, or the character walks out of the frame.
--front   the direction the character faces in Blender: -y (default), +y, -x or +x.
--size    pixels on the side of each frame. Default 480.

A floor grid is drawn at the height of the lowest point of the first frame: feet that sink or float show against it.
Use this for clips that live in the model file. Clips driven by engine code are captured in the engine instead.
Reads .glb, .gltf, .fbx or .blend. Needs Blender 4.3 or later (run on 4.3 and 5.3).
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

FRONTS = {"-y": 0.0, "+x": math.pi / 2, "+y": math.pi, "-x": -math.pi / 2}
VIEWS = {"front": (0, 0), "side": (90, 0), "back": (180, 0), "three-quarter": (40, 12)}


def load(path):
    kind = path.suffix.lower()
    if kind == ".blend":
        bpy.ops.wm.open_mainfile(filepath=str(path))
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if kind in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=str(path))
    elif kind == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(path))
    else:
        sys.exit(f"Cannot read {kind} files")


def character_meshes(scene):
    """The meshes of the model itself. Importers add helper meshes that only draw the bones; those are left out."""
    helpers = {
        bone.custom_shape
        for obj in scene.objects
        if obj.type == "ARMATURE"
        for bone in obj.pose.bones
        if bone.custom_shape
    }
    return [obj for obj in scene.objects if obj.type == "MESH" and obj not in helpers]


def bounds(objects):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    low = Vector((float("inf"),) * 3)
    high = Vector((float("-inf"),) * 3)
    for obj in objects:
        shown = obj.evaluated_get(depsgraph)
        for corner in shown.bound_box:
            at = shown.matrix_world @ Vector(corner)
            low = Vector(map(min, low, at))
            high = Vector(map(max, high, at))
    return low, high


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(prog="blender_clip_frames.py")
    parser.add_argument("model", type=Path)
    parser.add_argument("outdir", type=Path, nargs="?")
    parser.add_argument("--clip")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--step", type=float, default=0.05)
    parser.add_argument("--view", choices=sorted(VIEWS), default="side")
    parser.add_argument("--close", action="store_true")
    parser.add_argument("--follow", action="store_true")
    parser.add_argument("--front", choices=sorted(FRONTS), default="-y")
    parser.add_argument("--size", type=int, default=480)
    args = parser.parse_args(argv)
    load(args.model.resolve())

    scene = bpy.context.scene
    rigs = [o for o in scene.objects if o.type == "ARMATURE"]
    fps = scene.render.fps / scene.render.fps_base
    # The glTF importer names a clip "walk_Armature"; the game sees "walk".
    endings = tuple("_" + rig.name for rig in rigs)
    clips = {}
    for action in bpy.data.actions:
        short = next((action.name[: -len(e)] for e in endings if action.name.endswith(e)), action.name)
        clips[short] = action
    if args.list or not clips:
        for name, action in clips.items():
            print(f"{name}: {(action.frame_range[1] - action.frame_range[0]) / fps:.2f} s")
        if not clips:
            sys.exit("The file has no animation clip")
        return
    if not rigs:
        sys.exit("The file has no skeleton")
    if not args.outdir:
        sys.exit("Give a folder for the frames")
    name = args.clip or next(iter(clips))
    if name not in clips:
        sys.exit(f"No clip named {name}. The file has: {', '.join(clips)}")
    action = clips[name]
    for rig in rigs:
        rig.animation_data_create()
        rig.animation_data.action = action
        for track in rig.animation_data.nla_tracks:  # the importer parks every clip on a track; only one may play
            track.mute = True

    meshes = character_meshes(scene)
    start, end = action.frame_range
    count = int((end - start) / fps / args.step) + 1
    times = [index * args.step for index in range(count)]

    def go(seconds):
        frame = start + seconds * fps
        scene.frame_set(int(frame), subframe=frame - int(frame))

    # Where the character is in each frame, and the box that holds the whole clip.
    boxes = []
    for seconds in times:
        go(seconds)
        boxes.append(bounds(meshes))
    low = Vector(min(box[0][axis] for box in boxes) for axis in range(3))
    high = Vector(max(box[1][axis] for box in boxes) for axis in range(3))
    first_low, first_high = boxes[0]
    body = first_high - first_low
    floor = first_low.z

    scene.render.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "TEXTURE"
    shading.show_shadows = False
    shading.show_cavity = False
    shading.show_specular_highlight = False
    scene.display.render_aa = "5"
    scene.world = bpy.data.worlds.new("review")
    scene.world.color = (0.16, 0.17, 0.19)
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x = scene.render.resolution_y = args.size
    scene.render.resolution_percentage = 100

    # The floor grid: one square is a fifth of the character's height.
    square = max(body.z / 5, 1e-4)
    reach_all = max(high.x - low.x, high.y - low.y, body.z) * 3
    cells = min(160, max(8, math.ceil(reach_all / square)))
    bpy.ops.mesh.primitive_grid_add(
        x_subdivisions=cells, y_subdivisions=cells, size=cells * square,
        location=((low.x + high.x) / 2, (low.y + high.y) / 2, floor),
    )
    grid = bpy.context.object
    lines = grid.modifiers.new("lines", "WIREFRAME")
    lines.thickness = body.z * 0.006
    ink = bpy.data.materials.new("floor")
    ink.diffuse_color = (0.03, 0.03, 0.035, 1)
    grid.data.materials.append(ink)

    camera = bpy.data.objects.new("review", bpy.data.cameras.new("review"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.type = "ORTHO"
    around, down = VIEWS[args.view]
    yaw = math.radians(around) + FRONTS[args.front]
    pitch = math.radians(down)
    away = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))

    def frame_on(box_low, box_high):
        size = box_high - box_low
        target = (box_low + box_high) / 2
        scale = max(size) * 1.15
        if args.close:
            target = Vector((target.x, target.y, box_high.z - body.z * 0.25))
            scale = max(body.z * 0.62, min(body.x, body.y))
        camera.location = target + away * max(size) * 8
        camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
        camera.data.ortho_scale = scale
        camera.data.clip_end = max(1000.0, max(size) * 30)

    out = args.outdir.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if not args.follow:
        # A still camera: the whole clip in frame, or for --close the upper half as it is in the first frame.
        frame_on(*(boxes[0] if args.close else (low, high)))
    for index, seconds in enumerate(times):
        go(seconds)
        if args.follow:
            frame_on(*boxes[index])
        scene.render.filepath = str(out / f"{name}-{args.view}-{index:04d}.png")
        bpy.ops.render.render(write_still=True)

    print(f"{name}: {count} frames, {args.step} s apart, in {out}")


if __name__ == "__main__":
    main()
