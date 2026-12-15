# SPDX-License-Identifier: MIT
"""Verify editable sources, packed resources and the full-resolution VRoid heads."""

import sys
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog
import head


def check_expression(source):
    """Verify that the active Blender pose survived the GLB export."""
    doc, _, _ = catalog.parse_glb(source.with_suffix(".glb"))
    node = next(item for item in doc["nodes"] if item.get("name") == "Face")
    mesh = doc["meshes"][node["mesh"]]
    keys = bpy.context.scene.objects["Face"].data.shape_keys.key_blocks[1:]
    if [key.name for key in keys] != mesh["extras"]["targetNames"]:
        raise ValueError(f"Exported shape key names differ from {source}")
    weights = node.get("weights", mesh.get("weights", [0] * len(keys)))
    if [key.value for key in keys] != weights:
        raise ValueError(f"Exported expression differs from {source}")


def check(source):
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    models = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if not models or bpy.data.libraries:
        raise ValueError(f"{source} must include its mesh data")
    for image in bpy.data.images:
        if image.source == "FILE" and image.users and image.type == "IMAGE" and not image.packed_file:
            raise ValueError(f"Unpacked image {image.name} in {source}")
    foundation = catalog.HEAD_SOURCES.get(source.parent.name)
    if foundation:
        head.validate(foundation)
        check_expression(source)
    print(source.relative_to(catalog.ROOT), len(models), "editable meshes")


if __name__ == "__main__":
    for category, slug, _, _ in catalog.ENTRIES:
        check(catalog.ROOT / category / slug / "model.blend")
