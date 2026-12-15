# SPDX-License-Identifier: MIT
"""Build or check catalog.json using only the Python standard library."""

import argparse
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PORTRAITS = [
    ("characters", "shared-head", "Adult Head · 4.4 Heads Tall", "4.4 头身 · 成人头部白模"),
    ("characters", "ribbon", "Ribbon", "缎带少女"),
    ("characters", "city-blaze", "Blaze", "焰"),
    ("characters", "city-sprout", "Sprout", "小芽"),
    ("characters", "city-aya", "Aya", "绫"),
    ("characters", "city-rin", "Rin", "凛"),
]
HEAD_SOURCES = {slug: "shared-head" for _, slug, _, _ in PORTRAITS}
HEAD_SOURCES["head-2.8"] = "head-2.8"
REFERENCE_HEADS_TALL = {"head-2.8": 2.8, "shared-head": 4.4}
ENTRIES = [
    *PORTRAITS,
    ("characters", "head-2.8", "Child Head · 2.8 Heads Tall", "2.8 头身 · 儿童头部白模"),
    ("characters", "courier", "Wind Courier", "听风旅人"),
    ("characters", "minnow", "Minnow", "小满"),
    ("characters", "skipper", "Skipper", "船长妈妈"),
    ("vehicles", "kart-base", "Kart Base", "卡丁车白模"),
    ("vehicles", "kart-aurora", "Aurora 02", "极光 02"),
    ("vehicles", "kart-gale", "Gale", "疾风"),
    ("vehicles", "kart-blaze", "Blaze GT", "赤焰"),
    ("vehicles", "city-bike", "City Bike 199", "城市单车 199"),
    ("vehicles", "tofu-86", "Coupe 86", "竞速轿跑 86"),
    ("props", "wing", "Whale Wing", "鲸尾翼"),
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse_glb(path):
    data = path.read_bytes()
    signature, version, size, length, kind = struct.unpack_from("<4sIII4s", data)
    require((signature, version, size, kind) == (b"glTF", 2, len(data), b"JSON"), path)
    doc = json.loads(data[20 : 20 + length])
    payload, kind = struct.unpack_from("<I4s", data, 20 + length)
    require(kind == b"BIN\0" and payload + 28 + length == size, f"{path} has an invalid BIN chunk")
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
    return doc, data[28 + length :], triangles


def accessor(doc, binary, index):
    """Unpack indices, positions and sparse morph displacements independent of GLB offsets."""
    info = doc["accessors"][index]
    codes = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}
    dimensions = {"VEC3": 3, "SCALAR": 1}[info["type"]]
    width = struct.calcsize("<" + codes[info["componentType"]]) * dimensions
    count = info["count"]

    def rows(data, size, n):
        view = doc["bufferViews"][data["bufferView"]]
        start = view.get("byteOffset", 0) + data.get("byteOffset", 0)
        stride = view.get("byteStride", size)
        require(
            stride >= size and data.get("byteOffset", 0) + (n - 1) * stride + size <= view["byteLength"],
            f"Invalid accessor {index}",
        )
        if stride == size:
            return binary[start : start + n * size]
        return b"".join(binary[i : i + size] for i in range(start, start + n * stride, stride))

    values = bytearray(rows(info, width, count)) if "bufferView" in info else bytearray(count * width)
    if "sparse" in info:
        sparse = info["sparse"]
        indices = sparse["indices"]
        fmt = "<" + codes[indices["componentType"]]
        entries = rows(indices, struct.calcsize(fmt), sparse["count"])
        deltas = rows(sparse["values"], width, sparse["count"])
        for i, (target,) in enumerate(struct.iter_unpack(fmt, entries)):
            require(target < count, f"Invalid sparse index in accessor {index}")
            values[target * width : (target + 1) * width] = deltas[i * width : (i + 1) * width]
    return info["componentType"], dimensions, count, hashlib.sha256(values).digest()


def topology(doc, binary):
    """Compare all material sections and shape keys. Default poses may vary."""
    result = {}
    for name in ("Face", "Scalp"):
        (mesh,) = (item for item in doc["meshes"] if item["name"] == name)
        names = mesh.get("extras", {}).get("targetNames", [])
        if name == "Face":
            require(len(set(names)) == len(names) == 42 and "Smile_Closed" in names, "Expected 42 face keys")
        result[name] = names
        for i, part in enumerate(mesh["primitives"]):
            prefix = f"{name}[{i}]"
            result[prefix + ".vertices"] = accessor(doc, binary, part["attributes"]["POSITION"])
            result[prefix + ".indices"] = accessor(doc, binary, part["indices"])
            targets = part.get("targets", [])
            require(len(targets) == len(names), f"Missing morphs in {prefix}")
            for key, target in zip(names, targets):
                result[prefix + "." + key] = accessor(doc, binary, target["POSITION"])
    return result


def build():
    entries = []
    portraits = {}
    for category, slug, english, chinese in ENTRIES:
        folder = ROOT / category / slug
        files = {"glb": "model.glb", "blend": "model.blend", "preview": "preview.png"}
        if (folder / "paint.png").is_file():
            files["paint"] = "paint.png"
        paths = {key: (folder / name).relative_to(ROOT).as_posix() for key, name in files.items()}
        hashes = {key: hashlib.sha256((folder / name).read_bytes()).hexdigest() for key, name in files.items()}
        doc, binary, count = parse_glb(folder / files["glb"])
        if slug in HEAD_SOURCES:
            portraits[slug] = topology(doc, binary)
        entry = dict(
            id=slug,
            name=english,
            name_zh=chinese,
            category=category,
            **paths,
            license="CC0-1.0",
            triangles=count,
            animations=[clip["name"] for clip in doc.get("animations", [])],
            sha256=hashes,
        )
        if slug in REFERENCE_HEADS_TALL:
            ratio = REFERENCE_HEADS_TALL[slug]
            require(str(ratio) in english and str(ratio) in chinese, f"{slug} has inconsistent labels")
            entry["reference_heads_tall"] = ratio
        entries.append(entry)
        print(f"{slug:15} {count:6} triangles   {len(entry['animations'])} clips")
    common = portraits.pop("shared-head")
    child = portraits.pop("head-2.8")
    # Child and adult use the same face layout, with different coordinates
    # and pose deltas. Check the actual indices as well as the key order.
    require(child.keys() == common.keys(), "Child head has different material sections or keys")
    for key, value in common.items():
        if key in ("Face", "Scalp") or key.endswith(".indices"):
            require(child[key] == value, f"Child topology differs at {key}")
        else:
            require(child[key][:3] == value[:3], f"Child accessor layout differs at {key}")
    require(any(child[k] != common[k] for k in common if k.endswith(".vertices")), "Duplicate adult head")
    for slug, snapshot in portraits.items():
        for key in common.keys() | snapshot.keys():
            require(common.get(key) == snapshot.get(key), f"{slug} differs from shared-head at {key}")
    require(len({item["id"] for item in entries}) == len(entries), "Duplicate id")
    for ext in ("glb", "blend"):
        paths = {ROOT / entry[ext] for entry in entries}
        require(set(ROOT.glob(f"*/*/model.{ext}")) == paths, f"Uncatalogued {ext} file")
    return json.dumps({"schema": 1, "models": entries}, ensure_ascii=False, indent=2) + "\n"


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
