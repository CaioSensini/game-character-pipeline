"""Measures a character model and writes the numbers the technical critic reads.

    blender -b -P blender_measure.py -- model.glb [--out measure.json]

Reads .glb, .gltf, .fbx, .obj or .blend. Needs Blender 4.3 or later (run on 4.3 and 5.3). Prints the JSON, and saves it next to the model
(or to --out). Lengths are in the file's units, with Z up as Blender sees it after import.
"""
import argparse
import json
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector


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


def islands(mesh):
    """How many separate pieces the mesh is made of. Vertices split along texture seams count as joined."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    seen = set()
    count = 0
    for vert in bm.verts:
        if vert.index in seen:
            continue
        count += 1
        seen.add(vert.index)
        stack = [vert]
        while stack:
            for edge in stack.pop().link_edges:
                for other in edge.verts:
                    if other.index not in seen:
                        seen.add(other.index)
                        stack.append(other)
    bm.free()
    return count


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(prog="blender_measure.py")
    parser.add_argument("model", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    model = args.model.resolve()
    load(model)

    scene = bpy.context.scene
    depsgraph = bpy.context.evaluated_depsgraph_get()
    meshes = character_meshes(scene)
    armatures = [o for o in scene.objects if o.type == "ARMATURE"]
    low = Vector((float("inf"),) * 3)
    high = Vector((float("-inf"),) * 3)
    report = {"file": model.name, "bytes": model.stat().st_size, "meshes": [], "unapplied_transforms": []}
    materials, images = set(), {}
    most_bones, no_weight, skinned = 0, 0, 0

    for obj in meshes:
        mesh = obj.evaluated_get(depsgraph).to_mesh()
        mesh.calc_loop_triangles()
        for vertex in mesh.vertices:
            at = obj.matrix_world @ vertex.co
            low = Vector(map(min, low, at))
            high = Vector(map(max, high, at))
        used = [slot.material.name for slot in obj.material_slots if slot.material]
        materials.update(used)
        for slot in obj.material_slots:
            if slot.material and slot.material.use_nodes:
                for node in slot.material.node_tree.nodes:
                    if node.type == "TEX_IMAGE" and node.image:
                        images[node.image.name] = list(node.image.size)
        report["meshes"].append(
            {
                "name": obj.name,
                "triangles": len(mesh.loop_triangles),
                "vertices": len(mesh.vertices),
                "materials": used,
                "pieces": islands(mesh),
                "uv_maps": len(mesh.uv_layers),
            }
        )
        # Skin: the bones that pull each vertex. Only groups named after a bone count.
        rig = next((m.object for m in obj.modifiers if m.type == "ARMATURE" and m.object), None)
        if rig:
            skinned += 1
            bones = {bone.name for bone in rig.data.bones}
            of_bone = {group.index for group in obj.vertex_groups if group.name in bones}
            for vertex in obj.data.vertices:
                pulling = sum(1 for g in vertex.groups if g.group in of_bone and g.weight > 0.0001)
                most_bones = max(most_bones, pulling)
                no_weight += pulling == 0
        obj.evaluated_get(depsgraph).to_mesh_clear()
        if any(abs(s - 1) > 1e-4 for s in obj.scale) or any(abs(r) > 1e-4 for r in obj.rotation_euler):
            report["unapplied_transforms"].append(obj.name)

    has_mesh = bool(meshes)
    report["totals"] = {
        "triangles": sum(m["triangles"] for m in report["meshes"]),
        "vertices": sum(m["vertices"] for m in report["meshes"]),
        "mesh_objects": len(meshes),
        "materials": len(materials),
        "textures": len(images),
        "largest_texture": max((max(size) for size in images.values()), default=0),
    }
    report["textures"] = [{"name": name, "width": size[0], "height": size[1]} for name, size in sorted(images.items())]
    report["bounds"] = {
        "min": [round(v, 4) for v in low] if has_mesh else None,
        "max": [round(v, 4) for v in high] if has_mesh else None,
        "height": round(high.z - low.z, 4) if has_mesh else None,
        "lowest_point": round(low.z, 4) if has_mesh else None,
    }
    report["armatures"] = [{"name": a.name, "bones": len(a.data.bones)} for a in armatures]
    report["skin"] = {"skinned_meshes": skinned, "most_bones_on_one_vertex": most_bones, "vertices_without_weight": no_weight}
    fps = scene.render.fps / scene.render.fps_base
    # The glTF importer names a clip "walk_Armature"; the game sees "walk".
    endings = tuple("_" + a.name for a in armatures)
    report["clips"] = [
        {
            "name": next((action.name[: -len(e)] for e in endings if action.name.endswith(e)), action.name),
            "frames": round(action.frame_range[1] - action.frame_range[0]),
            "seconds": round((action.frame_range[1] - action.frame_range[0]) / fps, 3),
        }
        for action in bpy.data.actions
    ]
    report["fps"] = fps
    report["leftovers"] = {
        "cameras": sum(o.type == "CAMERA" for o in scene.objects),
        "lights": sum(o.type == "LIGHT" for o in scene.objects),
        "empties": sum(o.type == "EMPTY" for o in scene.objects),
    }

    text = json.dumps(report, indent=2)
    out = args.out or model.with_suffix(".measure.json")
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
