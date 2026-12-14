"""Refit CityCart’s studio sculpt without changing vertex order or texture registration."""

import sys
from math import exp
from pathlib import Path

import bpy
from mathutils import Vector

SCALE = 0.00208
PIVOT = 0.697


def ramp(start, end, value):
    weight = min(1.0, max(0.0, (value - start) / (end - start)))
    return weight * weight * (3 - 2 * weight)


def reshape(position, ear=False):
    east, back, up = position
    lateral = east / SCALE
    width = abs(lateral)
    depth = -back / SCALE
    down = (PIVOT - up) / SCALE
    if ear:
        return Vector((east * 0.893, back * 0.96, PIVOT - (down * 0.945 + 3.5) * SCALE))
    cheek = exp(-(((down - 100.0) / 64.0) ** 2))
    temple = ramp(40.0, 118.0, width)
    mandible = ramp(69.0, 130.0, down) * (1.0 - ramp(137.0, 162.0, down))
    width_gain = 1.0 - 0.057 - cheek * (0.014 + 0.031 * temple) - mandible * 0.045
    lower = ramp(45.0, 158.0, down)
    chin = ramp(115.0, 157.0, down)
    front = ramp(37.0, 115.0, depth)
    side = ramp(22.0, 85.0, width)
    depth -= (1.0 - front) * 0.068 * depth
    depth -= (1.5 + 3.3 * side) * cheek * front
    depth += 2.2 * chin * front
    down += 7.8 * lower + 0.95 * chin
    down -= 10.0 * ramp(52.0, 153.0, down) * (1.0 - ramp(0.0, 105.0, depth))
    down += 3.6 * (1.0 - ramp(-150.0, -55.0, down))
    down -= 1.0 * exp(-(((width - 23.0) / 13.0) ** 2) - ((down - 111.0) / 12.0) ** 2) * front
    return Vector((east * width_gain, -depth * SCALE, PIVOT - down * SCALE))


def refine(mesh):
    if len(mesh.vertices) != 3703:
        raise ValueError("Expected the 3,703-vertex neutral CityCart sculpt")
    source = mesh.attributes.get("StudioPosition")
    if source is None:
        source = mesh.attributes.new("StudioPosition", "FLOAT_VECTOR", "POINT")
        for vertex, item in zip(mesh.vertices, source.data):
            item.vector = vertex.co
    neighbours = [set() for vertex in mesh.vertices]
    for edge in mesh.edges:
        first, second = edge.vertices
        neighbours[first].add(second)
        neighbours[second].add(first)
    skull = set()
    stack = [max(range(len(source.data)), key=lambda index: source.data[index].vector.z)]
    while stack:
        index = stack.pop()
        if index not in skull:
            skull.add(index)
            stack.extend(neighbours[index] - skull)
    if len(skull) != 3339:
        raise ValueError("Unexpected connectivity in CityCart sculpt")
    for vertex, item in zip(mesh.vertices, source.data):
        vertex.co = reshape(item.vector, vertex.index not in skull)
    mesh.update()
    if mesh.validate():
        raise ValueError("Unexpected mesh correction")
    return mesh


def export(studio, folder):
    folder.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(studio), link=False) as (library, selection):
        selection.meshes = [next(name for name in library.meshes if name in {"Face · shared", "Face"})]
    mesh = selection.meshes[0]
    if mesh.library:
        raise ValueError("Expected a local copy of the neutral mesh")
    bpy.data.batch_remove(ids=list(bpy.data.libraries))
    mesh.name = "Face"
    while len(mesh.uv_layers) > 1:
        mesh.uv_layers.remove(mesh.uv_layers[-1])
    refine(mesh)
    for attribute in mesh.color_attributes:
        for slot in attribute.data:
            slot.color = (1.0, 1.0, 1.0, 1.0)
    mesh.materials.clear()
    clay = bpy.data.materials.get("Warm porcelain") or bpy.data.materials.new("Warm porcelain")
    clay.use_nodes = True
    clay.diffuse_color = (0.51, 0.495, 0.475, 1.0)
    shader = clay.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = clay.diffuse_color
    shader.inputs["Roughness"].default_value = 0.74
    mesh.materials.append(clay)
    head = bpy.data.objects.new("Face", mesh)
    bpy.context.scene.collection.objects.link(head)
    bpy.context.view_layer.objects.active = head
    head.select_set(True)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.shading.light = "STUDIO"
            space.shading.show_cavity = True
            space.shading.cavity_type = "BOTH"
            space.region_3d.view_perspective = "ORTHO"
            space.region_3d.view_rotation = (0.7071068, 0.7071068, 0.0, 0.0)
            space.region_3d.view_location = (0.0, 0.0, 0.685)
            space.region_3d.view_distance = 1.05
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "model.blend"), compress=True)
    bpy.ops.export_scene.gltf(filepath=str(folder / "model.glb"), export_format="GLB", export_yup=True)


if __name__ == "__main__":
    base = Path(__file__).resolve().parents[1]
    folder = base / "characters/shared-head"
    studio = (
        Path(sys.argv[sys.argv.index("--") + 1]).resolve() if "--" in sys.argv else folder / "model.blend"
    )
    export(studio, folder)
