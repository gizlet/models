"""Build or check catalog.json using only the Python standard library."""

import argparse
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[1]
ENTRIES = [
    ("characters", "shared-head", "Shared Head", "通用头部白模"),
    ("characters", "ribbon", "Ribbon", "缎带少女"),
    ("characters", "courier", "Wind Courier", "听风旅人"),
    ("characters", "minnow", "Minnow", "小满"),
    ("characters", "skipper", "Skipper", "船长妈妈"),
    ("props", "wing", "Whale Wing", "鲸尾翼"),
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse_glb(path):
    data = path.read_bytes()
    signature, version, size, length, kind = struct.unpack_from("<4sIII4s", data)
    require((signature, version, size, kind) == (b"glTF", 2, len(data), b"JSON"), path)
    doc = json.loads(data[20:20+length])
    for resource in doc["buffers"] + doc.get("images", []):
        require("uri" not in resource, f"{path} has external resources")
    triangles = 0
    for mesh in doc["meshes"]:
        for part in mesh["primitives"]:
            require(part.get("mode", 4) == 4, path)
            count = doc["accessors"][part.get("indices", part["attributes"]["POSITION"])]["count"]
            require(count % 3 == 0, path)
            triangles += count // 3
    require(triangles > 0, path)
    return doc, data[28+length:], triangles


def topology(doc, binary):
    mesh = next(item for item in doc["meshes"] if item["name"] == "Face")
    part, = mesh["primitives"]
    buffers = []
    for index in (part["attributes"]["POSITION"], part["indices"]):
        accessor = doc["accessors"][index]
        view = doc["bufferViews"][accessor["bufferView"]]
        start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        width = {"VEC3": 3, "SCALAR": 1}[accessor["type"]] * {5126: 4, 5125: 4, 5123: 2}[accessor["componentType"]]
        require(view.get("byteStride", width) == width, "Unexpected head buffer stride")
        buffers.append(binary[start:start+width*accessor["count"]])
    return buffers


def build():
    entries = []
    common = {}
    for category, slug, english, chinese in ENTRIES:
        folder = ROOT / category / slug
        files = dict(glb="model.glb", blend="model.blend", preview="preview.png")
        if (folder/"paint.png").is_file():
            files["paint"] = "paint.png"
        paths = {key: (folder/name).relative_to(ROOT).as_posix() for key, name in files.items()}
        hashes = {key: hashlib.sha256((folder/name).read_bytes()).hexdigest() for key, name in files.items()}
        doc, binary, count = parse_glb(folder/files["glb"])
        if slug in ("shared-head", "ribbon"):
            common[slug] = topology(doc, binary)
        entry = dict(id=slug, name=english, name_zh=chinese, category=category, **paths,
                     license="CC0-1.0", triangles=count,
                     animations=[clip["name"] for clip in doc.get("animations", [])], sha256=hashes)
        entries.append(entry)
        print(f"{slug:15} {count:6} triangles   {len(entry['animations'])} clips")
    require(common["shared-head"] == common["ribbon"], "The foundation mesh differs between variants")
    require(len({item["id"] for item in entries}) == len(entries), "Duplicate id")
    require(set(ROOT.glob("*/*/model.glb")) == {ROOT / entry["glb"] for entry in entries}, "Uncatalogued GLB")
    return json.dumps(dict(schema=1, models=entries), ensure_ascii=False, indent=2) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = ROOT / "catalog.json"
    manifest = build()
    if args.check:
        require(output.read_text(encoding="utf-8") == manifest, "Stale catalog. Run python3 tools/catalog.py")
    else:
        output.write_text(manifest, encoding="utf-8")
