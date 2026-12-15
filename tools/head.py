# SPDX-License-Identifier: MIT
"""Validate and export a head with Blender 4.5. Pass -- head-2.8 for the child."""

import argparse
import hashlib
import struct
import sys
from pathlib import Path

import bpy

CHARACTERS = Path(__file__).resolve().parents[1] / "characters"
# Object-local geometry of the approved head. Exclude materials, transforms and
# active expression weights so variants can change their appearance and pose.
ORIGINAL = {
    "Face": "1972ed03ae229b6e18d0e721e0ab1e65b7f5adcd4bf3e8f0308915bfd32c47ad",
    "Scalp": "665da887e81c736630c425eafd44402c157ad6f4023da6e99dd547845ce20183",
}
CHILD = {
    "Face": "3f4f2656bf3867bf0a132c5ae1eddf3a81d1f55cb58ea88174707f1e321b41d4",
    "Scalp": "0461ff86c332b8cdf5fe61443979bf21d14da7da1f5390c77c43b9729436f751",
}
HEADS = {"shared-head": ORIGINAL, "head-2.8": CHILD}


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


def validate(slug="shared-head"):
    for name, expected in HEADS[slug].items():
        mesh = bpy.context.scene.objects[name].data
        if fingerprint(mesh) != expected:
            raise ValueError(f"{bpy.data.filepath}: {name} geometry, topology or shape keys changed")


def export(slug="shared-head"):
    folder = CHARACTERS / slug
    bpy.ops.wm.open_mainfile(filepath=str(folder / "model.blend"), load_ui=False, use_scripts=False)
    validate(slug)
    bpy.ops.export_scene.gltf(
        filepath=str(folder / "model.glb"),
        export_format="GLB",
        export_yup=True,
        export_morph=True,
        export_morph_normal=False,
        export_animations=False,
        export_extras=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slug", nargs="?", choices=HEADS, default="shared-head")
    options = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    export(options.slug)
