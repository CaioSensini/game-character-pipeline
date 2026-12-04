"""Renders a character from every side for review: front, side, back, three-quarter, top, face, game camera, game size.

    blender -b -P blender_turnaround.py -- model.glb outdir/
    blender -b -P blender_turnaround.py -- model.glb outdir/ --pitch 50 --game-px 70 --front -y --wire

Then join them:  python contact_sheet.py outdir/ --names --out turnaround.jpg

--pitch    how far down the game camera looks, in degrees (0 = level, 90 = straight down). Default 45.
--game-px  how tall the character is on screen in the game, in pixels. Default 70.
--front    the direction the character faces in Blender: -y (default, the usual result of a glTF import), +y, -x or +x.
--wire     also render a wireframe view, for the technical critic.
--size     pixels on the side of each view. Default 800.

Reads .glb, .gltf, .fbx, .obj or .blend. Needs Blender 4.3 or later (run on 4.3 and 5.3). Flat studio light and no shadows on purpose: the
point is to see the model and its paint, not a mood.
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

FRONTS = {"-y": 0.0, "+x": math.pi / 2, "+y": math.pi, "-x": -math.pi / 2}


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
    elif kind == ".obj":
        bpy.ops.wm.obj_import(filepath=str(path))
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
    parser = argparse.ArgumentParser(prog="blender_turnaround.py")
    parser.add_argument("model", type=Path)
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--pitch", type=float, default=45.0)
    parser.add_argument("--game-px", type=int, default=70)
    parser.add_argument("--front", choices=sorted(FRONTS), default="-y")
    parser.add_argument("--size", type=int, default=800)
    parser.add_argument("--wire", action="store_true")
    args = parser.parse_args(argv)
    load(args.model.resolve())
    out = args.outdir.resolve()
    out.mkdir(parents=True, exist_ok=True)

    scene = bpy.context.scene
    meshes = character_meshes(scene)
    if not meshes:
        sys.exit("The file has no mesh")
    low, high = bounds(meshes)
    middle = (low + high) / 2
    size = high - low
    tall = size.z
    reach = max(size) * 1.12

    scene.render.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "TEXTURE"
    shading.show_shadows = False
    shading.show_cavity = False
    shading.show_specular_highlight = False
    scene.display.render_aa = "8"
    scene.render.film_transparent = False
    scene.world = bpy.data.worlds.new("review")
    scene.world.color = (0.16, 0.17, 0.19)
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"

    camera = bpy.data.objects.new("review", bpy.data.cameras.new("review"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.type = "ORTHO"
    camera.data.clip_end = max(1000.0, reach * 20)
    turn = FRONTS[args.front]

    def shot(name, around, down, target, scale, pixels):
        """around: degrees round the character from its front. down: degrees the camera looks down."""
        yaw = math.radians(around) + turn
        pitch = math.radians(down)
        away = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
        camera.location = target + away * reach * 6
        camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
        camera.data.ortho_scale = scale
        scene.render.resolution_x = scene.render.resolution_y = pixels
        scene.render.resolution_percentage = 100
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)

    shot("1-front", 0, 0, middle, reach, args.size)
    shot("2-three-quarter", 40, 12, middle, reach, args.size)
    shot("3-side", 90, 0, middle, reach, args.size)
    shot("4-back", 180, 0, middle, reach, args.size)
    shot("5-top", 0, 89.9, middle, reach, args.size)
    # The face is taken to be in the top third. If it is not, crop this one by hand.
    head = Vector((middle.x, middle.y, high.z - tall * 0.17))
    shot("6-face", 12, 4, head, max(tall * 0.42, min(size.x, size.y) * 0.9), args.size)
    shot("7-game-camera", 0, args.pitch, middle, reach, args.size)
    # At game size the frame is three characters tall, so the character itself is about --game-px pixels.
    shot("8-game-size", 0, args.pitch, middle, tall * 3, args.game_px * 3)

    if args.wire:
        shading.color_type = "OBJECT"
        for obj in meshes:
            obj.color = (0.78, 0.78, 0.8, 1)
            copy = obj.copy()
            copy.data = obj.data.copy()
            scene.collection.objects.link(copy)
            lines = copy.modifiers.new("lines", "WIREFRAME")
            lines.thickness = reach * 0.0016
            lines.use_replace = True
            copy.color = (0.05, 0.05, 0.06, 1)
        shot("9-wire-front", 0, 0, middle, reach, args.size * 2)
        shot("9-wire-three-quarter", 40, 12, middle, reach, args.size * 2)

    print(f"Views saved in {out}")


if __name__ == "__main__":
    main()
