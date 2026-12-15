# SPDX-License-Identifier: MIT
"""Render transparent 768 px catalog thumbnails directly from the published GLBs.

Blender 4.5: blender -b --factory-startup --python-exit-code 1 -P tools/preview.py -- shared-head kart-gale
Omit the list of model IDs to refresh the whole catalog.
"""

import argparse
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
PAINTED = {"courier", "minnow", "skipper", "wing"}


def painted(scene, slug, meshes):
    """The Windbell paint already includes the lighting."""
    scene.render.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.light = "FLAT"
    shading.show_backface_culling = shading.show_specular_highlight = shading.show_object_outline = False
    shading.color_type = "VERTEX" if slug == "wing" else "TEXTURE"
    for mesh in meshes:
        for slot in mesh.material_slots:
            material = slot.material
            if material and material.use_nodes:
                for node in material.node_tree.nodes:
                    if node.type == "TEX_IMAGE" and node.image:
                        material.node_tree.nodes.active = node
                        break


def frame(scene, folder, meshes):
    """Fit the projected, evaluated mesh, excluding mounts and armatures."""
    if folder.name == "wing":
        angle = (0.21, -0.84, 1.05)
    elif folder.name == "city-bike":
        angle = (1.0, -0.39, 0.19)
    elif folder.parent.name == "vehicles":
        angle = (0.94, -1.0, 0.69) if folder.name != "tofu-86" else (1.1, -1.0, 0.54)
    else:
        angle = (0.30, -1.0, 0.1)

    rotation = Vector(angle).to_track_quat("Z", "Y")
    graph = bpy.context.evaluated_depsgraph_get()
    points = []
    for obj in meshes:
        model = obj.evaluated_get(graph)
        projection = rotation.inverted().to_matrix().to_4x4() @ model.matrix_world
        points.extend(projection @ vertex.co for vertex in model.data.vertices)
    low = Vector(tuple(min(point[i] for point in points) for i in range(3)))
    high = Vector(tuple(max(point[i] for point in points) for i in range(3)))
    center = rotation @ ((low + high) * 0.5)
    span = max((high - low).xy)

    camera = bpy.data.cameras.new("Preview")
    camera.type = "ORTHO"
    camera.ortho_scale = span * 768 / 642
    camera.clip_start = span * 0.01
    camera.clip_end = span * 20
    scene.camera = bpy.data.objects.new("Preview", camera)
    scene.collection.objects.link(scene.camera)
    scene.camera.location = center + rotation @ Vector((0, 0, span * 4))
    scene.camera.rotation_mode = "QUATERNION"
    scene.camera.rotation_quaternion = rotation
    return center, rotation, span


def studio(scene, folder, center, rotation, span):
    """Use real material nodes, including the transparent iris and lash layers."""
    portrait = folder.parent.name == "characters"
    scene.render.engine = "CYCLES"
    scene.view_settings.view_transform = "Khronos PBR Neutral"
    scene.view_settings.exposure = -0.25 if folder.name in {"shared-head", "head-2.8", "kart-base"} else 0.0
    scene.cycles.samples = 56 if portrait else 24
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.transparent_max_bounces = 16
    scene.cycles.sample_clamp_indirect = 4
    scene.world = bpy.data.worlds.new("Bounce")
    scene.world.color = (0.55, 0.54, 0.53) if portrait else (0.24, 0.28, 0.35)

    def softbox(label, offset, size, watts, tint):
        light = bpy.data.lights.new(label, "AREA")
        light.shape = "RECTANGLE"
        light.size, light.size_y = size[0] * span, size[1] * span
        light.energy = watts * span ** 2 * (0.8 if portrait else 1.0)
        light.color = tint
        fixture = bpy.data.objects.new(label, light)
        scene.collection.objects.link(fixture)
        direction = rotation @ Vector(offset)
        fixture.location = center + direction * span
        fixture.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()

    softbox("Key", (-1.05, 1.35, 1.35), (1.5, 1.1), 47, (1.0, 0.90, 0.80))
    softbox("Fill", (1.25, 0.1, 1.4), (0.85, 1.65), 19, (0.77, 0.88, 1.0))
    softbox("Rim", (0.65, 1.10, -1.25), (1.8, 0.42), 55, (0.75, 0.87, 1.0))


def render(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(folder / "model.glb"), import_shading="NORMALS")
    scene = bpy.context.scene
    for item in scene.objects:
        if item.type == "ARMATURE":
            item.data.pose_position = "REST"
    scene.frame_set(1)
    scene.render.resolution_x = scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    meshes = [obj for obj in scene.objects if obj.type == "MESH" and not obj.hide_render]
    framing = frame(scene, folder, meshes)
    if folder.name in PAINTED:
        painted(scene, folder.name, meshes)
    else:
        studio(scene, folder, *framing)
    scene.render.filepath = str(folder / "preview.png")
    bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slugs", nargs="*", help="Model IDs to render")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    folders = {p.parent.name: p.parent for p in sorted(ROOT.glob("*/*/model.glb"))}
    missing = set(args.slugs) - folders.keys()
    if missing:
        parser.error("Unknown models: " + ", ".join(sorted(missing)))
    for slug in args.slugs or folders:
        render(folders[slug])


if __name__ == "__main__":
    main()
