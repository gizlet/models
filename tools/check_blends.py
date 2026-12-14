"""Verify editable sources and packed resources with Blender in background mode."""

from pathlib import Path

import bpy

root = Path(__file__).resolve().parents[1]
base = None
for source in sorted(root.glob("*/*/model.blend")):
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    models = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if not models or bpy.data.libraries:
        raise ValueError(f"{source} must include its mesh data")
    for image in bpy.data.images:
        if image.source == "FILE" and image.users and image.type == "IMAGE" and not image.packed_file:
            raise ValueError(f"Unpacked image {image.name} in {source}")
    if source.parent.name in {"shared-head","ribbon"}:
        face = bpy.data.objects["Face"].data
        source_positions = face.attributes.get("StudioPosition")
        if len(face.vertices) != 3703 or not source_positions:
            raise ValueError(f"Missing CityCart source coordinates in {source}")
        if len(face.loop_triangles) != 7394:
            raise ValueError(f"Unexpected triangle count in {source}")
        snapshot = [tuple(vertex.co) for vertex in face.vertices], [tuple(poly.vertices) for poly in face.polygons]
        if base is not None and snapshot != base:
            raise ValueError("Shared head vertices or polygons differ")
        base = snapshot
    print(source.relative_to(root), len(models), "editable meshes")
