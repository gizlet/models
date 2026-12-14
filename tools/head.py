# SPDX-License-Identifier: MIT
"""Validate the original VRoid mesh data and export the library head with Blender 4.5."""

import hashlib
import struct
from pathlib import Path

import bpy

FOLDER = Path(__file__).resolve().parents[1] / "characters" / "shared-head"
# Object-local geometry of the approved head. Exclude materials, transforms and
# active expression weights so variants can change their appearance and pose.
ORIGINAL = {
    "Face": "1972ed03ae229b6e18d0e721e0ab1e65b7f5adcd4bf3e8f0308915bfd32c47ad",
    "Scalp": "665da887e81c736630c425eafd44402c157ad6f4023da6e99dd547845ce20183",
}


def fingerprint(mesh):
    digest = hashlib.sha256()

    def points(vertices):
        digest.update(struct.pack("<I", len(vertices)))
        for point in vertices:
            digest.update(struct.pack("<3f", *point.co))

    points(mesh.vertices)
    for face in mesh.polygons:
        digest.update(struct.pack("<3I", *face.vertices))
    if mesh.shape_keys:
        for key in mesh.shape_keys.key_blocks:
            digest.update(key.name.encode("utf-8") + b"\0")
            points(key.data)
    return digest.hexdigest()


def validate():
    for name, expected in ORIGINAL.items():
        mesh = bpy.context.scene.objects[name].data
        if fingerprint(mesh) != expected:
            raise ValueError(f"{bpy.data.filepath}: {name} geometry, topology or shape keys changed")


def export():
    bpy.ops.wm.open_mainfile(filepath=str(FOLDER / "model.blend"), load_ui=False, use_scripts=False)
    validate()
    bpy.ops.export_scene.gltf(
        filepath=str(FOLDER / "model.glb"),
        export_format="GLB",
        export_yup=True,
        export_morph=True,
        export_morph_normal=False,
        export_animations=False,
        export_extras=True,
    )


if __name__ == "__main__":
    export()
