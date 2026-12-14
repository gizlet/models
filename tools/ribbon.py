# SPDX-License-Identifier: MIT
"""Fit Ribbon to the library head, preserving its geometry and expression keys.

Blender 4.5: blender -b --factory-startup --python-exit-code 1 -P tools/ribbon.py
Uses the CC0 VRoid skin map in characters/ribbon/paint.png, the other images
are embedded in the source head. Accessories use a generated swatch texture.
"""

from itertools import pairwise
from math import cos, exp, pi, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1] / "characters"
FOLDER = ROOT / "ribbon"
HAIR = "02 Hair"
FRINGE = "03 Fringe"
BOWS = "04 Ribbons"
SPECS = "05 Glasses"
COAT = "06 Collar"
groups = {}
materials = {}
# Dark edge, midtone, highlight.
swatches = {
    "violet": ("2c2156", "7263bd", "c4b9ff"),
    "indigo": ("241944", "584b9d", "b9b7fc"),
    "lilac": ("443481", "9c80e8", "eddfff"),
    "shine": ("bcb6f6", "eedfff", "fff6ff"),
    "velvet": ("841a48", "f0444f", "ff9c67"),
    "taffeta": ("a23333", "ff7633", "ffdf7d"),
    "gold": ("a14824", "ffb131", "fff4b1"),
    "copper": ("4e1632", "922d31", "ea7a44"),
    "navy": ("15213d", "27467d", "5789cb"),
    "linen": ("947484", "fff2d9", "fffcf9"),
    "skin": ("c57b69", "ffdac6", "ffede0"),
}


def layer(name):
    if name not in groups:
        groups[name] = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(groups[name])
    return groups[name]


def linear(hex_rgb):
    return Vector(
        tuple(((c / 255 + 0.055) / 1.055) ** 2.4 if c > 10 else c / 3294.6 for c in bytes.fromhex(hex_rgb))
    )


def make_swatch():
    width, height = 128, len(swatches) * 8
    image = bpy.data.images.new("Silk", width=width, height=height, alpha=False)
    pixels = []
    for ramp in swatches.values():
        a, b, c = map(linear, ramp)
        line = []
        for i in range(width):
            value = i / (width - 1)
            color = a.lerp(b, value * 2) if value < 0.5 else b.lerp(c, 2 * value - 1)
            line.extend((*color, 1.0))
        pixels.extend(line * 8)
    image.pixels.foreach_set(pixels)
    image.update()
    image.pack()
    for name in ("Satin", "Brass"):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = image
        tex.location = (-540, 250)
        nodes.active = tex
        surface = nodes.get("Principled BSDF")
        surface.inputs["Metallic"].default_value = 0.42 if name == "Brass" else 0.0
        surface.inputs["Roughness"].default_value = 0.27 if name == "Brass" else 0.6
        links.new(tex.outputs["Color"], surface.inputs["Base Color"])
        materials[name] = mat


def foundation():
    bpy.ops.wm.open_mainfile(
        filepath=str(ROOT / "shared-head" / "model.blend"), load_ui=False, use_scripts=False
    )
    for name in ("Face", "Scalp"):
        obj = bpy.data.objects[name]
        for collection in list(obj.users_collection):
            collection.objects.unlink(obj)
        layer("01 Foundation").objects.link(obj)
    mat = bpy.data.materials["Skin"]
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(FOLDER / "paint.png"))
    tex.image.pack()
    tex.image.filepath = "//paint.png"
    tex.location = (-590, 270)
    mat.node_tree.nodes.active = tex
    surface = mat.node_tree.nodes["Principled BSDF"]
    surface.inputs["Specular IOR Level"].default_value = 0.14
    mat.node_tree.links.new(tex.outputs["Color"], surface.inputs["Base Color"])
    # Touch only the material. The blend and GLB keep the neutral pose.
    scalp = bpy.data.materials["Scalp"]
    scalp.diffuse_color = (*linear("392d71"), 1)
    scalp.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = scalp.diffuse_color


def grid(group, name, rows, color, flip=False):
    points = []
    ramp = []
    faces = []
    width = len(rows[0])
    for j, row in enumerate(rows):
        for i, ((x, d, z), value) in enumerate(row):
            points.append((0.001 * x, -0.001 * d, 0.001 * z))
            ramp.append(max(0.03, min(0.97, value)))
            if j:
                a = (j - 1) * width + i
                b = (j - 1) * width + (i + 1) % width
                face = (a, b, b + width, a + width)
                faces.append(face[::-1] if flip else face)
    data = bpy.data.meshes.new(name)
    data.from_pydata(points, [], faces, shade_flat=False)
    data.update()
    data.materials.append(materials["Brass" if color in {"gold", "copper"} else "Satin"])
    uv = data.uv_layers.new(name="UVMap")
    band = (list(swatches).index(color) + 0.5) / len(swatches)
    for loop in data.loops:
        uv.data[loop.index].uv = (ramp[loop.vertex_index], band)
    obj = bpy.data.objects.new(name, data)
    layer(group).objects.link(obj)


def oval(group, name, center, axes, color, n=12, bands=6):
    rows = []
    for j in range(bands + 1):
        angle = (j / bands - 0.5) * (pi - 0.006)
        row = []
        for i in range(n):
            a = i * tau / n
            p = Vector(center) + Vector(
                (axes[0] * sin(a) * cos(angle), axes[1] * cos(a) * cos(angle), axes[2] * sin(angle))
            )
            row.append((p, 0.48 + 0.19 * sin(angle) + 0.1 * cos(a)))
        rows.append(row)
    grid(group, name, rows, color)


def curve(keys, div):
    knots = list(map(Vector, keys))
    for i, (a, b) in enumerate(pairwise(knots)):
        before = knots[max(i - 1, 0)]
        after = knots[min(i + 2, len(knots) - 1)]
        for j in range(div):
            t = j / div
            yield a + 0.5 * t * (
                (b - before) + t * ((2 * before - 5 * a + 4 * b - after) + t * (3 * (a - b) + after - before))
            )
    yield knots[-1]


def lock(group, name, keys, color="violet", n=8, div=2, depth=0.54, facing=(0, 1, 0)):
    path = list(curve(keys, div))
    rows = []
    last = None
    for i, key in enumerate(path):
        t = i / (len(path) - 1)
        tangent = (path[min(i + 1, len(path) - 1)].xyz - path[max(0, i - 1)].xyz).normalized()
        across = tangent.cross(Vector(facing))
        if across.length < 0.02:
            across = tangent.cross(Vector((1, 0, 0)))
        across.normalize()
        if last is not None and last.dot(across) < 0:
            across = -across
        last = across
        normal = across.cross(tangent).normalized()
        row = []
        for k in range(n):
            s, c = sin(tau * k / n), cos(tau * k / n)
            point = key.xyz + max(0.028, key.w) * (across * c + normal * (depth * s))
            if group in (HAIR, FRINGE):
                shine = exp(-(((point.z - 52 - 5 * sin(point.x * 0.118)) / 8.3) ** 2))
                value = (
                    0.29 + 0.16 * s + 0.002 * point.z + 0.22 * max(0, t - 0.79) + 0.36 * shine * max(0, s) ** 2
                )
                if name.startswith("Ponytail"):
                    value += 0.25 + 0.26 * t
            else:
                value = 0.44 + 0.21 * s + 0.05 * c + 0.22 * exp(-(((t - 0.52) / 0.17) ** 2))
            row.append((point, value))
        rows.append(row)
    grid(group, name, rows, color)


def mirror(sign, path):
    return [(x * sign, y, z, w) for x, y, z, w in path]


def hair():
    # The dome follows the scalp in millimetres, stopping above the brows.
    rows = []
    for j in range(12):
        row = []
        for k in range(32):
            a = tau * k / 32
            edge = 2.66 - 1.58 * max(0, min(1, (cos(a) - 0.23) * 2.1))
            arc = 0.007 + edge * j / 11
            p = (83 * sin(a) * sin(arc), -5 + 104 * cos(a) * sin(arc), 12 + 98 * cos(arc))
            row.append((p, 0.24 + 0.18 * cos(arc)))
        rows.append(row)
    grid(HAIR, "Bob", rows, "indigo", flip=True)
    for sign in (-1, 1):
        for k in range(7):
            a = 0.98 + k * 0.34
            path = []
            for j, r in enumerate((4, 11, 15, 18, 17, 16, 11, 0.2)):
                t = j / 7
                angle = a + 0.18 * sin(t * pi * 1.5 + k * 0.13)
                arc = 0.08 + (2.51 + 0.12 * cos(k * 2.1)) * t
                x = (88 + 2 * (k % 2)) * sin(angle) * sin(arc)
                d = -6 + 109 * cos(angle) * sin(arc)
                path.append((x * sign, d, 12 + 100 * cos(arc), r))
            lock(
                HAIR,
                "Bob locks",
                path,
                ("indigo", "violet", "violet")[k % 3],
                div=2,
                depth=0.44,
                facing=(sign * sin(a), cos(a), 0.13),
            )
        for k in range(3):
            d = -41 + 17 * k
            tail = [
                (62, d, -41, 3),
                (73, d, -57, 13),
                (87, d + 3, -79, 18),
                (94, d + 9, -102, 16),
                (84, d + 17, -118, 10),
                (65, d + 23, -118 + 5 * k, 0.15),
            ]
            lock(HAIR, "Ponytail", mirror(sign, tail), ["indigo", "violet", "lilac"][k], depth=0.83)
        curls = [
            [
                (24, 22, 102, 4),
                (51, 49, 86, 14),
                (70, 51, 55, 17),
                (78, 53, 19, 13),
                (76, 43, -18, 8),
                (65, 45, -37, 0.15),
            ],
            [
                (35, 13, 104, 2),
                (61, 36, 78, 11),
                (80, 33, 42, 15),
                (86, 24, 7, 12),
                (84, 21, -29, 10),
                (70, 25, -49, 0.12),
            ],
            [(62, 41, 62, 1), (77, 42, 21, 7), (85, 33, -6, 8), (91, 39, -22, 5), (99, 38, -21, 0.1)],
            [(70, 29, 19, 3), (84, 22, -17, 10), (80, 27, -40, 10), (65, 34, -53, 6), (55, 42, -47, 0.2)],
        ]
        for i, path in enumerate(curls):
            lock(FRINGE, "Side curl", mirror(sign, path), ["violet", "indigo", "lilac", "violet"][i], div=2)
    paths = [
        [
            (-10, 15, 108, 4),
            (-37, 53, 94, 16),
            (-56, 76, 69, 15),
            (-67, 71, 34, 14),
            (-71, 68, 13, 8),
            (-81, 57, 6, 0.12),
        ],
        [
            (0, 10, 111, 4),
            (30, 54, 93, 17),
            (48, 79, 67, 18),
            (54, 84, 41, 14),
            (63, 72, 14, 10),
            (75, 61, 8, 0.1),
        ],
        [
            (-8, 12, 113, 3),
            (6, 55, 102, 16),
            (25, 83, 77, 17),
            (33, 94, 51, 19),
            (43, 91, 31, 11),
            (60, 81, 20, 0.1),
        ],
        [
            (-6, 11, 112, 3),
            (-25, 53, 103, 15),
            (-35, 89, 75, 17),
            (-37, 92, 45, 15),
            (-48, 83, 20, 9),
            (-62, 76, 14, 0.1),
        ],
        [
            (-9, 12, 114, 4),
            (-11, 51, 106, 18),
            (-15, 89, 80, 19),
            (-13, 102, 51, 18),
            (-5, 102, 25, 14),
            (6, 91, 7, 7),
            (22, 83, 2, 0.1),
        ],
        [(0, 56, 108, 1), (12, 88, 90, 5), (22, 102, 62, 6), (37, 102, 37, 4), (55, 86, 26, 0.15)],
    ]
    for index, path in enumerate(paths):
        lock(
            FRINGE,
            "Forelock",
            path,
            ("violet", "violet", "indigo", "violet", "violet", "lilac")[index],
            n=10,
            div=3,
        )
    lock(
        FRINGE,
        "Curl",
        [(1, 24, 103, 6), (-9, 22, 123, 4), (-27, 17, 130, 3), (-43, 14, 123, 2), (-51, 11, 111, 0.1)],
        "lilac",
        div=3,
    )


def bows():
    for side in (-1, 1):
        for skirt in (-1, 1):
            loop = [
                (76, 1, -64, 3),
                (76 + 11 * skirt, 4, -61 + 6 * skirt, 7),
                (76 + 20 * skirt, 5, -59 + 10 * skirt, 9),
                (76 + 23 * skirt, 4, -58 + 12 * skirt, 4),
                (76 + 17 * skirt, -4, -58 + 9 * skirt, 6),
                (76, -8, -63, 1),
            ]
            lock(
                BOWS,
                "Satin loop",
                mirror(side, [(x, d + 10, z, w) for x, d, z, w in loop]),
                "taffeta",
                depth=0.56,
            )
            end = [
                (76, 3, -63, 1),
                (76 + 8 * skirt, 5, -74, 6),
                (76 + 14 * skirt, 9, -83, 6),
                (76 + 15 * skirt, 11, -92, 0.13),
            ]
            lock(
                BOWS,
                "Ribbon end",
                mirror(side, [(x, d + 16, z, w) for x, d, z, w in end]),
                "velvet",
                depth=0.43,
            )
        oval(BOWS, "Knot", (76 * side, 20, -64), (7, 6, 7), "velvet")
        oval(BOWS, "Gold stud", (76 * side, 26, -64), (3, 2, 3), "gold", 8, 4)
    lock(
        BOWS, "Barrette", [(31, 103, 37, 1), (39, 104, 44, 2), (48, 101, 51, 2), (57, 95, 59, 1)], "copper", n=6
    )
    for i in range(3):
        oval(BOWS, "Gold pin", (36 + i * 7, 106 - i * 2, 42 + i * 6), (4, 4.5, 4), "gold", 10, 5)


def glasses():
    for sign in (-1, 1):
        ring = []
        for i in range(33):
            a = i * tau / 32
            ring.append((sign * (33 + 26 * cos(a)), 88 - 7 * cos(a), -25 + 23 * sin(a), 1.36))
        lock(SPECS, "Rim", ring, "copper", n=6, div=1, depth=0.83)
        arm = [
            (58, 81, -20, 1.5),
            (62, 73, -19, 1.5),
            (67, 44, -15, 1.25),
            (70, 12, -12, 1.4),
            (70, -7, -17, 1.2),
        ]
        lock(SPECS, "Temple", mirror(sign, arm), "gold", n=6, depth=0.87, facing=(sign, 0, 0))
        oval(SPECS, "Hinge", (59 * sign, 81, -20), (2.5, 2.5, 2.5), "gold", 8, 4)
    lock(
        SPECS, "Bridge", [(-7.6, 94, -23, 1.3), (0, 95, -20, 1.4), (7.6, 94, -23, 1.3)], "gold", n=7, depth=0.97
    )


def outfit():
    def loft(name, profile, color):
        rows = []
        for z, w, d in profile:
            row = []
            for i in range(24):
                a = i * tau / 24
                row.append(((w * sin(a), d * cos(a) + 5, z), 0.34 + 0.16 * cos(a) + 0.12 * sin(a * 6) ** 2))
            rows.append(row)
        grid(COAT, name, rows, color)

    loft("Neck", [(-120, 28, 27), (-87, 25, 24), (-55, 25, 25)], "skin")
    loft(
        "Shoulder wrap",
        [(-162, 61, 30), (-157, 72, 34), (-146, 78, 35), (-132, 70, 34), (-120, 49, 31), (-111, 36, 27)],
        "navy",
    )
    loft("Silk scarf", [(-119, 34, 27), (-114, 44, 31), (-106, 43, 33), (-99, 37, 32), (-97, 27, 23)], "velvet")
    for side in (-1, 1):
        lock(
            COAT,
            "Lapels",
            mirror(side, [(0, 45, -138, 1), (21, 43, -132, 7), (42, 33, -125, 7), (58, 15, -126, 0.1)]),
            "linen",
            depth=0.5,
        )
        lock(
            COAT,
            "Piping",
            mirror(side, [(5, 37, -154, 1), (37, 38, -147, 2), (53, 36, -140, 2), (70, 24, -134, 0.1)]),
            "gold",
            n=6,
        )
    oval(COAT, "Clasp", (0, 42, -123), (9, 5, 11), "gold")
    oval(COAT, "Gem", (0, 46, -123), (5, 3, 6), "velvet")


def build():
    foundation()
    make_swatch()
    hair()
    bows()
    glasses()
    outfit()
    scene = bpy.context.scene
    for space in (area.spaces.active for area in bpy.context.screen.areas if area.type == "VIEW_3D"):
        space.overlay.show_overlays = False
        space.shading.type = "MATERIAL"
        space.region_3d.view_location = (0, 0, -0.015)
        space.region_3d.view_distance = 0.43
        space.region_3d.view_rotation = (0.7071068, 0.7071068, 0, 0)
        space.region_3d.view_perspective = "ORTHO"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(FOLDER / "model.blend"), compress=True)
    # Pack each editable collection into one batch in the game-ready copy.
    # Keep Face and Scalp separate so every morph and primitive survives.
    for name, collection in groups.items():
        if name == "01 Foundation":
            continue
        bpy.ops.object.select_all(action="DESELECT")
        for obj in collection.objects:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = collection.objects[0]
        bpy.ops.object.join()
        obj = bpy.context.view_layer.objects.active
        obj.name = obj.data.name = name[3:]
    bpy.ops.export_scene.gltf(
        filepath=str(FOLDER / "model.glb"),
        export_format="GLB",
        export_yup=True,
        export_morph=True,
        export_morph_normal=False,
        export_animations=False,
        export_extras=True,
    )
    print(
        "Ribbon", sum(len(obj.data.loop_triangles) for obj in scene.objects if obj.type == "MESH"), "triangles"
    )


if __name__ == "__main__":
    build()
