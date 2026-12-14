# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Gizlet contributors
"""Publish editable, independent CityCart vehicles for Gizlet Models.

Blender 4.5: blender -b --factory-startup --python-exit-code 1 -P tools/city_vehicles.py -- /path/to/citycart

Source models and Blender builders: CityCart, copyright (c) 2026 Yan, MIT.
https://github.com/idy/citycart/tree/25bac0a84891b8e9970b8129ddbd136fc11c1afc
The creator provides these library editions under CC0-1.0. This converter
uses the original build_kart.py, build_tofu86.py and cclib.py from the given
source checkout. It imports the bicycle authored with build_ofo199.py,
including its original number plate. The two pedal transforms reproduce the
showroom pose from src/render3d/riders.rs. No game code is packed in a model.
"""

import argparse
import math
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://github.com/idy/citycart/tree/25bac0a84891b8e9970b8129ddbd136fc11c1afc"
KARTS = {"kart-base": "Base", "kart-aurora": "Aurora", "kart-gale": "Gale", "kart-blaze": "Blaze"}


def coupe_livery(lib):
    """Racing number and lamp strip for the original 256 × 128 UV layout."""
    pixels = np.ones((128, 256, 4), np.float32)
    white, ink, gold = "#F8FAFC", "#161A23", "#F7BB32"

    def rect(x, y, w, h, color):
        pixels[y : y + h, x : x + w, :3] = lib.hex_srgb(color)

    rect(0, 0, 256, 128, white)
    # A checker flash flanks two hand-drawn, slanted counters.
    for col in range(3):
        for row in range(3):
            for x in (6, 187):
                if (row + col) % 2 == 0:
                    rect(x + 21 * col, 13 + 21 * row, 21, 21, ink)
    for x in (74, 177):
        rect(x, 13, 5, 63, gold)

    def number(left, top, unit):
        for y, line in enumerate(("111 111", "101 100", "111 111", "101 101", "111 111")):
            for x, cell in enumerate(line):
                if cell == "1":
                    for j in range(unit):
                        shear = (5 * unit - y * unit - j) // 7
                        rect(left + x * unit + shear, top + y * unit + j, unit, 1, ink)

    number(82, 14, 12)
    rect(0, 92, 256, 32, "#15171B")
    for mirror in (False, True):
        def lens(a, b, top, h, paint, reverse=mirror):
            rect(256 - b if reverse else a, top, b - a, h, paint)

        lens(3, 92, 95, 26, "#54616C")
        lens(5, 24, 99, 18, "#E88524")
        lens(25, 78, 97, 22, "#7F2732")
        lens(79, 90, 101, 14, "#D8E6E8")
        for x in range(28, 75):
            step = (x - 28) // 10
            lens(x, x + 1, 100 + step, 5, "#FF7060")
            lens(x, x + 1, 109 + step, 4, "#EC4643")
    rect(90, 94, 76, 28, "#2E7D4F")
    rect(91, 95, 74, 26, "#F2F1E6")
    number(113, 98, 4)
    return lib.image_from_array("Race numbers", pixels)


def bicycle(lib, source):
    bpy.ops.import_scene.gltf(filepath=str(source / "assets/vehicles/ofo199/body.glb"), import_shading="NORMALS")
    root = next(obj for obj in bpy.context.scene.objects if obj.parent is None)
    root.name = "CityBike199"
    # The shipped bike draws pedals together with the rider. Provide them
    # separately, parented to the crank mount with the original pivot.
    crank = bpy.data.objects["socket_crank"]
    steel = lib.mat("Crank steel", lib.hexc("#76889A"), metallic=0.6)
    for side, label in ((-1, "L"), (1, "R")):
        pivot = Vector((0.115 * side, 0, 0))
        offset = Vector((0, -0.145 * side * math.sin(0.70), 0.145 * side * math.cos(0.70)))
        arm = lib.tube("Arm_" + label, [pivot, pivot + offset], 0.019, steel, sides=5, caps=False)
        arm.parent = crank
        pedal = lib.box("Pedal_" + label, (0, 0, 0), (0.154, 0.094, 0.032), steel)
        pedal.parent = crank
        pedal.location = offset + Vector((0.185 * side, 0, 0))
    return root


def assemble(slug, source, lib, kart_builder, coupe_builder):
    lib.reset()
    if slug == "city-bike":
        return bicycle(lib, source)
    if slug == "tofu-86":
        # Retain the original quad topology, lamp shape and UVs. Replace
        # the painted shop lettering before creating any texture data.
        coupe_builder.decal_image = lambda: coupe_livery(lib)
        root = coupe_builder.build(coupe_builder.HI)
        root.name = "TrackCoupe86"
        bpy.data.materials["Tofu86_Decals"].name = "Numbers and tail lights"
        return root
    kart = kart_builder.Kart(KARTS[slug], 0)
    kart.assemble()
    if slug == "kart-base":
        clay = lib.mat("White prototype", lib.hexc("#FFFFFF"), roughness=0.52)
        for obj in kart.root.children_recursive:
            if obj.type == "MESH":
                obj.data.materials.clear()
                obj.data.materials.append(clay)
                for face in obj.data.polygons:
                    face.material_index = 0
    return kart.root


def arrange(root, slug):
    """Keep vehicle coordinates untouched and group the replaceable parts."""
    scene = bpy.context.scene
    scene.name = slug
    root["Source"] = ORIGIN
    root["Creator"] = "CityCart / Yan"
    root["License"] = "CC0-1.0"
    root["Coordinates"] = "Metres. Blender forward -Y, up +Z. glTF forward +Z, up +Y."
    groups = {}
    for obj in [root, *root.children_recursive]:
        if obj.name.startswith("Wheel_") or obj.parent and obj.parent.name.startswith("Wheel_"):
            section = "03 Wheels"
        elif obj.name.startswith("socket_"):
            section = "04 Mounts"
        elif obj.name in {"Frame", "Cockpit", "StepThroughFrame", "Body_Shell"} or obj == root:
            section = "01 Chassis"
        else:
            section = "02 Components"
        if section not in groups:
            groups[section] = bpy.data.collections.new(section)
            scene.collection.children.link(groups[section])
        for group in list(obj.users_collection):
            group.objects.unlink(obj)
        groups[section].objects.link(obj)
        if obj.type == "EMPTY":
            obj.empty_display_size = 0.045
            obj.show_in_front = True
        if obj.type == "MESH":
            obj.data.name = obj.name + "_Mesh"

    for group in list(bpy.data.collections):
        if not group.objects and not group.children:
            bpy.data.collections.remove(group)
    for material in bpy.data.materials:
        if not material.use_nodes:
            continue
        nodes = material.node_tree.nodes
        shader = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
        material.diffuse_color = shader.inputs["Base Color"].default_value
        for node in nodes:
            if node.type == "TEX_IMAGE" and node.image:
                nodes.active = node
                if not node.image.packed_file:
                    node.image.pack()
                node.image.filepath_raw = "//" + node.image.name + ".png"

    # Opening the .blend shows the full body with its material colours.
    bike = slug == "city-bike"
    angle = Vector((1.0, -0.43, 0.19) if bike else (-0.82, -1.0, 0.54))
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.overlay.show_overlays = False
            view.region_3d.view_rotation = angle.to_track_quat("Z", "Y")
            view.region_3d.view_location = (0, 0, 0.69 if bike else 0.46)
            view.region_3d.view_distance = 3.12
            view.region_3d.view_perspective = "ORTHO"
            view.shading.color_type = "TEXTURE"
            view.shading.show_cavity = True
            view.shading.cavity_type = "WORLD"
    scene.unit_settings.system = "METRIC"
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = root
    bpy.context.view_layer.update()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("citycart", type=Path, help="CityCart checkout containing scripts/blender and assets")
    parser.add_argument("--output", type=Path, default=ROOT / "vehicles")
    opts = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    source = opts.citycart.resolve()
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(source / "scripts/blender"))
    import build_kart
    import cclib

    # Earlier editions of the coupe builder export all three LODs on import,
    # using the first argument after -- as the destination. Never let that
    # argument point to the source checkout.
    opts.output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=opts.output.resolve()) as scratch:
        previous = sys.argv
        try:
            sys.argv = [previous[0], "--", scratch]
            import build_tofu86
        finally:
            sys.argv = previous

    for slug in [*KARTS, "city-bike", "tofu-86"]:
        folder = opts.output.resolve() / slug
        folder.mkdir(parents=True, exist_ok=True)
        root = assemble(slug, source, cclib, build_kart, build_tofu86)
        arrange(root, slug)
        cclib.export_glb(str(folder / "model.glb"))
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(folder / "model.blend"), compress=True)
        print(f"Vehicle {slug} {cclib.tri_count()} tris", flush=True)


if __name__ == "__main__":
    main()
