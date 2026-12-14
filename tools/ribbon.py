"""Build the Ribbon bust from the neutral CityCart face with Blender 4.5."""

from math import cos, pi, sin, tau
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
PALETTE = {
    "porcelain": "f5ebe1",
    "skin": "ffd4b6",
    "sclera": "fff7ec",
    "clay": "b4aea6",
    "clay-light": "e3dcd5",
    "clay-dark": "79726e",
    "amber": "f9a632",
    "gold": "ffc345",
    "lash": "422435",
    "brown": "753b3b",
    "ink": "35243d",
    "glint": "ffffff",
    "hair": "4b4487",
    "lilac": "7d74bb",
    "shadow": "353569",
    "dawn": "ab9de7",
    "petal": "ded0ff",
    "neck": "ffcdac",
    "peach": "f79580",
    "lip": "ad484d",
    "frame": "b0562a",
    "satin": "ef5636",
    "silk": "ff9832",
    "collar": "284674",
    "cloth": "fff2dc",
}
parts = {}
materials = {}


def color(key):
    def linear(byte):
        value = byte / 255.0
        return ((value + 0.055) / 1.055) ** 2.4 if value > 0.04045 else value / 12.92

    return (*map(linear, bytes.fromhex(PALETTE[key])), 1.0)


def material(key):
    if key not in materials:
        item = bpy.data.materials.new(key)
        item.use_nodes = True
        item.diffuse_color = color(key)
        shader = item.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = item.diffuse_color
        shader.inputs["Roughness"].default_value = 0.3 if key in ("amber", "glint", "gold") else 0.7
        item.use_backface_culling = False
        materials[key] = item
    return materials[key]


def surface(group, name, points, faces, tone):
    if group not in parts:
        layer = bpy.data.collections.new(group)
        bpy.context.scene.collection.children.link(layer)
        parts[group] = layer
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(
        [(east * 0.36, -front * 0.437, 0.697 + up * 0.36) for east, front, up in points],
        [],
        faces,
        shade_flat=False,
    )
    mesh.update()
    if mesh.validate():
        raise ValueError(name)
    mesh.materials.append(material(tone))
    obj = bpy.data.objects.new(name, mesh)
    parts[group].objects.link(obj)
    return obj


def grid(group, name, rows, tone, wrap=True, reverse=False):
    width = len(rows[0])
    faces = []
    for line in range(len(rows) - 1):
        for column in range(width if wrap else width - 1):
            first = line * width + column
            other = line * width + (column + 1) % width
            face = (first, other, other + width, first + width)
            faces.append(face[::-1] if reverse else face)
    return surface(group, name, [point for level in rows for point in level], faces, tone)


def ball(group, name, at, size, tone, steps=12, bands=7):
    rows = []
    for index in range(bands + 1):
        angle = (index / bands - 0.5) * (pi - 0.002)
        rows.append(
            [
                (
                    at[0] + size[0] * cos(angle) * sin(turn * tau / steps),
                    at[1] + size[1] * cos(angle) * cos(turn * tau / steps),
                    at[2] + size[2] * sin(angle),
                )
                for turn in range(steps)
            ]
        )
    return grid(group, name, rows, tone)


def strand(group, name, track, tone, sides=7, depth=1.0):
    if len(track) > 3 and name != "Rim":
        controls = [Vector(point) for point in track]
        smooth = []
        for index in range(len(controls) - 1):
            before = controls[max(0, index - 1)]
            after = controls[min(len(controls) - 1, index + 2)]
            start, end = controls[index : index + 2]
            midpoint = (start + end) * 0.5625 - (before + after) * 0.0625
            midpoint[3] = max(0.001, midpoint[3])
            smooth.extend([tuple(start), tuple(midpoint)])
        track = smooth + [tuple(controls[-1])]
    rings = []
    for index, (*center, size) in enumerate(track):
        direction = Vector(track[min(index + 1, len(track) - 1)][:3]) - Vector(track[max(index - 1, 0)][:3])
        direction.normalize()
        across = direction.cross(Vector((0, 1, 0))).normalized()
        if across.length < 0.1:
            across = Vector((1, 0, 0))
        normal = direction.cross(across).normalized()
        rings.append(
            [
                Vector(center)
                + across * (size * cos(tau * step / sides))
                + normal * (size * sin(tau * step / sides) * depth)
                for step in range(sides)
            ]
        )
    grid(group, name, rings, tone)


def hair():
    group = "03 Hair"
    ball(group, "Bob", (0, -0.179, 0.146), (0.93, 0.786, 0.932), "hair", 22, 14)
    ball(group, "Crown", (0.0, 0.078, 0.561), (0.715, 0.561, 0.489), "hair", 15, 8)
    for sign in [-1, 1]:

        def tuft(name, points, tone="lilac", depth=0.72, sign=sign):
            strand(
                group,
                name,
                [(east * sign, front, up, size) for east, front, up, size in points],
                tone,
                7,
                depth,
            )

        tuft(
            "Temple",
            [
                (0.147, 0.346, 0.936, 0.057),
                (0.461, 0.516, 0.721, 0.232),
                (0.623, 0.464, 0.417, 0.231),
                (0.723, 0.389, 0.093, 0.155),
                (0.677, 0.404, -0.174, 0.084),
                (0.559, 0.449, -0.274, 0.003),
            ],
        )
        tuft(
            "Fringe",
            [
                (0.081, 0.286, 0.962, 0.044),
                (0.225, 0.564, 0.789, 0.197),
                (0.323, 0.655, 0.619, 0.201),
                (0.443, 0.649, 0.432, 0.158),
                (0.627, 0.552, 0.316, 0.051),
                (0.713, 0.503, 0.325, 0.002),
            ],
            "hair",
        )
        for index in range(4):
            depth = 0.27 - 0.22 * index
            tuft(
                "Locks",
                [
                    (0.29, depth, 0.928, 0.022),
                    (0.679, depth, 0.656, 0.151),
                    (0.811, depth, 0.325, 0.138),
                    (0.836, depth, -0.076, 0.147),
                    (0.89, depth, -0.23, 0.092),
                    (0.943 - index * 0.054, depth, -0.345 - index * 0.08, 0.002),
                ],
                ["hair", "lilac", "hair", "shadow"][index],
            )
        tuft(
            "Side curl",
            [
                (0.77, 0.13, 0.17, 0.092),
                (0.8, 0.2, -0.217, 0.129),
                (0.76, 0.238, -0.35, 0.106),
                (0.631, 0.277, -0.431, 0.057),
                (0.542, 0.287, -0.392, 0.005),
            ],
            "dawn",
        )
        for index in range(3):
            depth = -0.37 + index * 0.142
            tuft(
                "Twin tails",
                [
                    (0.754, depth, -0.452, 0.065),
                    (0.829, depth, -0.619, 0.165),
                    (0.946, depth, -0.79, 0.202),
                    (0.948, depth, -0.966, 0.141),
                    (0.852, depth, -1.104, 0.08),
                    (0.695, depth, -1.113 + index * 0.072, 0.002),
                ],
                ["hair", "lilac", "dawn"][index],
            )
        ball("04 Ribbons", "Knot", (0.81 * sign, 0.089, -0.533), (0.09, 0.077, 0.09), "satin", 10, 6)
        for angle in [-1, 1]:
            strand(
                "04 Ribbons",
                "Bow",
                [
                    (0.813 * sign, 0.065, -0.527, 0.024),
                    ((0.81 + angle * 0.114) * sign, 0.088, -0.505 + angle * 0.09, 0.092),
                    ((0.815 + angle * 0.211) * sign, 0.08, -0.49 + angle * 0.13, 0.065),
                    ((0.822 + angle * 0.22) * sign, 0.08, -0.485 + angle * 0.165, 0.002),
                ],
                "silk",
                7,
                0.62,
            )
    strand(
        group,
        "Forelock",
        [
            (-0.16, 0.32, 0.96, 0.072),
            (-0.157, 0.597, 0.769, 0.224),
            (-0.117, 0.72, 0.513, 0.238),
            (-0.047, 0.75, 0.293, 0.164),
            (0.055, 0.723, 0.134, 0.08),
            (0.174, 0.688, 0.073, 0.003),
        ],
        "lilac",
        10,
        0.53,
    )
    strand(
        group,
        "Curl",
        [
            (0, 0.31, 0.934, 0.075),
            (-0.128, 0.23, 1.131, 0.051),
            (-0.34, 0.18, 1.19, 0.031),
            (-0.48, 0.174, 1.108, 0.015),
            (-0.518, 0.181, 1.009, 0.001),
        ],
        "dawn",
        6,
    )
    for index in range(3):
        ball(
            "04 Ribbons",
            "Gold pin",
            (0.522 + index * 0.052, 0.71 - index * 0.023, 0.435 + index * 0.053),
            (0.062, 0.037, 0.065),
            "gold",
            10,
            5,
        )
    grid(
        "06 Collar",
        "Shoulder wrap",
        [
            [(width * sin(tau * step / 20), depth * cos(tau * step / 20), up) for step in range(20)]
            for up, width, depth in [
                (-1.514, 0.54, 0.293),
                (-1.376, 0.73, 0.385),
                (-1.231, 0.69, 0.397),
                (-1.015, 0.361, 0.26),
                (-0.882, 0.28, 0.268),
            ]
        ],
        "collar",
    )
    ball("06 Collar", "Scarf", (0, 0, -0.962), (0.389, 0.321, 0.136), "satin", 18, 9)
    ball("06 Collar", "Clasp", (0, 0.348, -1.109), (0.079, 0.05, 0.079), "gold")


def finish_hair():
    for side in [-1, 1]:

        def lock(label, track, tint, flatten=0.5, side=side):
            strand(
                "03 Hair",
                label,
                [(side * east, depth, height, radius) for east, depth, height, radius in track],
                tint,
                6,
                flatten,
            )

        for number in range(4):
            angle = 0.16 + number * 0.36
            track = []
            for height, radius, turn, thickness in [
                (0.998, 0.36, -0.17, 0.045),
                (0.68, 0.81, -0.12, 0.137),
                (0.21, 1.0, 0.0, 0.175),
                (-0.26, 0.94, 0.10, 0.145),
                (-0.55, 0.73, 0.16, 0.092),
                (-0.695 + 0.053 * number, 0.58, 0.27, 0.003),
            ]:
                track.append(
                    (
                        0.927 * radius * sin(angle + turn),
                        -0.247 - 0.789 * radius * cos(angle + turn),
                        height,
                        thickness,
                    )
                )
            lock("Nape", track, ["hair", "lilac", "hair", "shadow"][number])
        lock(
            "Feather",
            [
                (0.16, 0.37, 0.962, 0.009),
                (0.48, 0.59, 0.691, 0.115),
                (0.655, 0.521, 0.369, 0.115),
                (0.672, 0.521, 0.13, 0.06),
                (0.543, 0.49, 0.001, 0.002),
            ],
            "lilac",
        )
        lock(
            "Wisp",
            [
                (0.62, 0.486, 0.593, 0.01),
                (0.753, 0.442, 0.275, 0.052),
                (0.771, 0.399, 0.015, 0.041),
                (0.856, 0.342, -0.108, 0.03),
                (0.937, 0.247, -0.074, 0.001),
            ],
            "dawn",
        )
        lock(
            "Taper",
            [
                (0.58, 0.41, -0.041, 0.021),
                (0.62, 0.489, -0.16, 0.044),
                (0.701, 0.411, -0.309, 0.055),
                (0.69, 0.388, -0.448, 0.031),
                (0.595, 0.422, -0.518, 0.002),
            ],
            "lilac",
        )
        lock(
            "Thread",
            [
                (0.778, 0.072, -0.582, 0.002),
                (0.891, 0.07, -0.704, 0.017),
                (0.945, 0.069, -0.835, 0.015),
                (0.903, 0.032, -1.026, 0.001),
            ],
            "petal",
        )
        lock(
            "Reflected light",
            [(0.545, 0.633, 0.589, 0.002), (0.58, 0.622, 0.551, 0.019), (0.598, 0.61, 0.497, 0.001)],
            "petal",
        )
        strand(
            "06 Collar",
            "Piping",
            [
                (0.001, -0.014, -1.506, 0.005),
                (side * 0.217, 0.372, -1.4, 0.013),
                (side * 0.423, 0.323, -1.198, 0.026),
                (side * 0.357, 0.174, -1.025, 0.02),
            ],
            "cloth",
            6,
        )
        strand(
            "06 Collar",
            "Sailor lapel",
            [
                (side * 0.017, 0.395, -1.14, 0.022),
                (side * 0.183, 0.374, -1.171, 0.057),
                (side * 0.379, 0.299, -1.212, 0.037),
                (side * 0.466, 0.277, -1.285, 0.001),
            ],
            "silk",
            6,
        )
    strand(
        "03 Hair",
        "Moonlight",
        [
            (-0.224, 0.765, 0.749, 0.003),
            (-0.175, 0.825, 0.615, 0.028),
            (-0.155, 0.851, 0.493, 0.013),
            (-0.125, 0.851, 0.409, 0.001),
        ],
        "dawn",
        6,
    )


def specs():
    group = "05 Glasses"
    for sign in [-1, 1]:
        ring = []
        for index in range(33):
            angle = tau * index / 32.0
            ring.append(
                (
                    (0.33 + 0.27 * cos(angle)) * sign,
                    0.739 - 0.042 * cos(angle),
                    -0.256 + 0.228 * sin(angle),
                    0.009,
                )
            )
        strand(group, "Rim", ring, "frame", 6)
        strand(
            group,
            "Arm",
            [
                (0.59 * sign, 0.70, -0.214, 0.013),
                (0.76 * sign, 0.316, -0.205, 0.013),
                (0.806 * sign, 0.037, -0.235, 0.016),
                (0.826 * sign, -0.087, -0.267, 0.014),
            ],
            "gold",
            6,
        )
    strand(
        group,
        "Bridge",
        [(-0.066, 0.781, -0.271, 0.012), (0.0, 0.765, -0.235, 0.014), (0.066, 0.781, -0.271, 0.012)],
        "gold",
        6,
    )


def paint_face(folder):
    size = 1024
    vertical, horizontal = np.mgrid[0:size, 0:size].astype(np.float32)
    east = (horizontal + 0.5) * 312 / size - 156
    down = 168 - (vertical + 0.5) * 312 / size
    across = np.abs(east)
    rgb = np.empty((size, size, 3), np.float32)
    rgb[:] = (255, 218, 193)

    def coat(mask, shade):
        opacity = np.clip(mask, 0, 1)[..., None]
        rgb[:] = rgb + (np.asarray(shade) - rgb) * opacity

    def spot(center, height, width, radius):
        return np.exp(-(((across - center) / width) ** 2) - ((down - height) / radius) ** 2)

    coat(spot(0, 74, 107, 90), (255, 237, 209))
    coat(spot(75, 82, 30, 14) * 0.53, (252, 123, 141))
    coat(spot(0, 76, 12, 10) * 0.34, (249, 146, 120))
    coat(spot(0, 72, 3, 2), (255, 250, 226))
    for shift in [-10, -3, 4, 11]:
        coat(spot(76 + shift, 82, 1.7, 4.4) * 0.74, (255, 222, 182))
    coat(spot(0, 113, 24, 6) * 0.38, (249, 137, 139))
    smile = 112 - 5.45 * (across / 29) ** 2
    coat((1.9 - np.abs(down - smile)) * np.clip(26 - across, 0, 1), (135, 44, 58))
    coat(spot(0, 117, 5, 1.4), (255, 253, 230))
    brow = 5.7 + 0.009 * (across - 50) ** 2
    coat(
        np.minimum(1, 2.7 - np.abs(down - brow)) * np.clip(1 - ((across - 57) / 32) ** 4, 0, 1), (73, 51, 78)
    )
    offset = (across - 58) / 34.7
    arch = np.sqrt(np.maximum(0, 1 - offset**2)) * (1 - 0.22 * offset**2)
    middle = 46.4 - 2.55 * offset - 3.3 * np.clip(offset, 0, 1) ** 4
    upper = middle - 25.3 * arch
    lower = middle + 21.6 * arch
    coat(spot(60, 24, 35, 13) * 0.55, (234, 119, 104))
    coat(
        np.clip(1.7 - np.abs(down - upper + 5), 0, 1) * np.clip(0.84 - abs(offset), 0, 1) * 0.7, (137, 55, 76)
    )
    aperture = np.clip(np.minimum(down - upper + 0.6, lower - down + 0.6), 0, 1)
    coat(aperture, (255, 252, 235))
    coat(aperture * np.clip(1 - (down - upper) / 19, 0, 1), (171, 163, 194))
    iris_east = (across - 56.75) / 22.4
    iris_down = (down - 43) / 27
    iris = np.hypot(iris_east, iris_down)
    coat(aperture * (1 - iris) * 18, (68, 35, 59))
    disc = np.clip((0.896 - iris) * 21, 0, 1) * aperture
    coat(disc, (106, 49, 49))
    coat(disc * np.clip((down - 27) / 29, 0, 1), (247, 133, 35))
    coat(disc * np.clip((down - 47) / 16, 0, 1), (255, 226, 83))
    rays = np.sin(31 * np.arctan2(iris_east, iris_down)) ** 6
    coat(disc * np.clip((iris - 0.48) * 5, 0, 1) * rays * 0.23, (255, 214, 126))
    pupil = np.hypot(iris_east * 2.47, (iris_down + 0.03) * 1.76)
    coat(disc * np.clip((1 - pupil) * 9, 0, 1), (63, 31, 47))
    coat(disc * spot(56, 53, 6, 4) * 0.65, (196, 72, 39))
    for side in [-1, 1]:
        for east_pos, level, width, height in [(-8, 31, 5.7, 6.7), (9.3, 46, 2.6, 2.7), (-3, 60, 2.0, 1.7)]:
            radius = np.hypot((east - side * 56.75 - east_pos) / width, (down - level) / height)
            coat((1.08 - radius) * 6, (255, 255, 244))
    lashes = 3.4 + offset * 1.5
    coat((lashes - np.abs(down - upper + 1.1)) * np.clip((1.01 - np.abs(offset)) * 15, 0, 1), (46, 29, 57))
    coat(
        (1.45 - np.abs(down - lower)) * np.clip((offset - 0.35) * 2, 0, 1) * np.clip((1 - offset) * 22, 0, 1),
        (77, 36, 60),
    )
    for distance, level, slope in [(93, 32, 0.75), (92, 37, 0.4)]:
        coat(
            np.clip(7 - np.abs(across - distance), 0, 1)
            * (2.2 - abs(down - level + (across - distance) * slope)),
            (50, 30, 53),
        )
    image = bpy.data.images.new("Honey • eyes and expression", width=size, height=size, alpha=False)
    channel = rgb / 255.0
    pixels = np.ones((size, size, 4), np.float32)
    pixels[..., :3] = np.where(channel > 0.04045, ((channel + 0.055) / 1.055) ** 2.4, channel / 12.92)
    image.pixels.foreach_set(pixels.ravel())
    image.filepath_raw = str(folder / "paint.png")
    image.file_format = "PNG"
    image.save()
    image.pack()
    return image


def load_face(folder):
    source = ROOT / "characters/shared-head/model.blend"
    with bpy.data.libraries.load(str(source), link=False) as (library, selection):
        name = next(name for name in library.meshes if name in {"Face", "Face · shared"})
        selection.meshes = [name]
    mesh = selection.meshes[0]
    assert len(mesh.vertices) == 3703
    mesh.name = "Face"
    obj = bpy.data.objects.new("Face", mesh)
    parts["01 Foundation"].objects.link(obj)
    obj["shared_id"] = "citycart.face"
    mesh.materials.clear()
    shader = material("skin")
    nodes = shader.node_tree.nodes
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = paint_face(folder)
    texture.location = (-550, 250)
    shader.node_tree.links.new(texture.outputs["Color"], nodes.get("Principled BSDF").inputs["Base Color"])
    nodes.active = texture
    mesh.materials.append(shader)
    original = [(layer.name, [tuple(point.uv) for point in layer.data]) for layer in mesh.uv_layers]
    for name, _ in original:
        mesh.uv_layers.remove(mesh.uv_layers[name])
    layer = mesh.uv_layers.new(name="Ribbon")
    neutral = mesh.attributes.get("StudioPosition")
    for corner in mesh.loops:
        east, back, up = (
            neutral.data[corner.vertex_index].vector if neutral else mesh.vertices[corner.vertex_index].co
        )
        lateral, depth, height = east / 0.00208, -back / 0.00208, (0.697 - up) / 0.00208
        layer.data[corner.index].uv = ((lateral + 156) / 312, (168 - height) / 312 if depth > 0 else 0.006)
    for name, mapping in original:
        backup = mesh.uv_layers.new(name=name)
        for slot, value in zip(backup.data, mapping):
            slot.uv = value
    mesh.uv_layers.active_index = 0
    mesh.uv_layers[0].active_render = True


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    folder = ROOT / "characters/ribbon"
    folder.mkdir(exist_ok=True, parents=True)
    grid(
        "01 Foundation",
        "Neck",
        [
            [(width * sin(tau * step / 20), depth * cos(tau * step / 20), up) for step in range(20)]
            for up, width, depth in [
                (-1.28, 0.316, 0.247),
                (-1.06, 0.236, 0.219),
                (-0.85, 0.21, 0.18),
                (-0.51, 0.23, 0.19),
            ]
        ],
        "neck",
    )
    load_face(folder)
    hair()
    finish_hair()
    specs()
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.view_settings.view_transform = "Standard"
    for space in (area.spaces.active for area in bpy.context.screen.areas if area.type == "VIEW_3D"):
        space.overlay.show_overlays = False
        space.shading.type = "MATERIAL"
        space.region_3d.view_location = (0, 0, 0.61)
        space.region_3d.view_distance = 1.4
        space.region_3d.view_rotation = (0.7071068, 0.7071068, 0, 0)
        space.region_3d.view_perspective = "ORTHO"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "model.blend"), compress=True)
    bpy.ops.export_scene.gltf(
        filepath=str(folder / "model.glb"), export_format="GLB", export_yup=True, export_extras=True
    )


build()
