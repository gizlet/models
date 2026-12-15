# Gizlet Models

Download a **GLB** to load a self-contained glTF 2.0 model, or choose **Blender** for editable meshes, materials and controls. The models, textures and previews in this collection use [CC0 1.0](LICENSE). Credit is welcome and optional. The [build tools](tools/) use [MIT](tools/LICENSE). See [sources and license records](SOURCES.md) for the original assets and changes.

## Head templates by proportion

| Child Head · 2.8 头身 · 儿童头部白模 | Adult Head · 4.4 头身 · 成人头部白模 |
| --- | --- |
| ![Child head](characters/head-2.8/preview.png) | ![Adult head](characters/shared-head/preview.png) |
| [Blender](characters/head-2.8/model.blend) · [GLB](characters/head-2.8/model.glb) | [Blender](characters/shared-head/model.blend) · [GLB](characters/shared-head/model.glb) |
| Wind Courier and Minnow · 听风旅人、小满 | Skipper · 船长妈妈 |

The numbers describe the bodies these heads fit in the [Windbell Isle character update](https://github.com/idy/windbell-isle-gizlet/tree/6f52ac0bd25b413eb64fca4d7bcaf3a1565434d6/art). Divide standing height from sole to crown by head height from chin to crown. Exclude hair, hats and ornaments. For a new character, divide its height by the desired ratio to find the head height. The catalog exposes these reference values as `reference_heads_tall`.

Both templates have 3,384 triangles, a separate scalp and 42 matching expression controls. The child has fuller cheeks and a shorter jaw. The adult retains the original `shared-head` ID and file paths for existing projects.

## One head, six portraits

| Shared Head · 通用头部白模 | Ribbon · 缎带少女 |
| --- | --- |
| ![Shared Head](characters/shared-head/preview.png) | ![Ribbon](characters/ribbon/preview.png) |
| [Blender](characters/shared-head/model.blend) · [GLB](characters/shared-head/model.glb) | [Blender](characters/ribbon/model.blend) · [GLB](characters/ribbon/model.glb) · [Paint](characters/ribbon/paint.png) |

The **Shared Head** has 2,361 face vertices and a separate scalp. Ribbon and the four racers keep the same vertices, triangles and 42 expression targets. To try the closed-eye smile in Blender 4.5, select `Face`, open **Object Data Properties → Shape Keys**, clear the current weights and set `Smile_Closed` to 1. To return to neutral, set it to 0. Preserve transparency on the iris and eyelash materials when importing a GLB.

In **Ribbon**, keep `01 Foundation` visible and toggle `05 Glasses` to remove the frames. Hair, fringe, bows and collar have their own collections. The [skin map](characters/ribbon/paint.png) is also packed into the model.

## CityCart

### Drivers

| Blaze · 焰 | Sprout · 小芽 | Aya · 绫 | Rin · 凛 |
| --- | --- | --- | --- |
| ![Blaze](characters/city-blaze/preview.png) | ![Sprout](characters/city-sprout/preview.png) | ![Aya](characters/city-aya/preview.png) | ![Rin](characters/city-rin/preview.png) |
| [Blender](characters/city-blaze/model.blend) · [GLB](characters/city-blaze/model.glb) | [Blender](characters/city-sprout/model.blend) · [GLB](characters/city-sprout/model.glb) | [Blender](characters/city-aya/model.blend) · [GLB](characters/city-aya/model.glb) | [Blender](characters/city-rin/model.blend) · [GLB](characters/city-rin/model.glb) |

Each racer opens with a different expression. In Blender, switch off `02 Hair` or `03 Racing suit` to inspect the face or replace the clothing. The GLBs keep hair and suit separate from the face and scalp.

### Vehicles

| Kart Base · 卡丁车白模 | Aurora 02 · 极光 02 | Gale · 疾风 | Blaze GT · 赤焰 |
| --- | --- | --- | --- |
| ![Kart Base](vehicles/kart-base/preview.png) | ![Aurora 02](vehicles/kart-aurora/preview.png) | ![Gale](vehicles/kart-gale/preview.png) | ![Blaze GT](vehicles/kart-blaze/preview.png) |
| [Blender](vehicles/kart-base/model.blend) · [GLB](vehicles/kart-base/model.glb) | [Blender](vehicles/kart-aurora/model.blend) · [GLB](vehicles/kart-aurora/model.glb) | [Blender](vehicles/kart-gale/model.blend) · [GLB](vehicles/kart-gale/model.glb) | [Blender](vehicles/kart-blaze/model.blend) · [GLB](vehicles/kart-blaze/model.glb) |

The four karts share one chassis. Start with the white prototype and swap components while keeping the wheel centers and attachment points aligned. In Blender, look for `01 Chassis`, `02 Components`, `03 Wheels` and `04 Mounts`. The vehicle files use meters. Forward is −Y in Blender and +Z in glTF.

| City Bike 199 · 城市单车 199 | Coupe 86 · 竞速轿跑 86 |
| --- | --- |
| ![City Bike 199](vehicles/city-bike/preview.png) | ![Coupe 86](vehicles/tofu-86/preview.png) |
| [Blender](vehicles/city-bike/model.blend) · [GLB](vehicles/city-bike/model.glb) | [Blender](vehicles/tofu-86/model.blend) · [GLB](vehicles/tofu-86/model.glb) |

The bicycle has two wheels and separate pedals parented to `socket_crank`. The coupe has a closed cabin and a racing number on the doors. Vehicles are supplied without riders.

## Windbell Isle · 风铃屿

| Wind Courier · 听风旅人 | Minnow · 小满 | Skipper · 船长妈妈 |
| --- | --- | --- |
| ![Wind Courier](characters/courier/preview.png) | ![Minnow](characters/minnow/preview.png) | ![Skipper](characters/skipper/preview.png) |
| [Blender](characters/courier/model.blend) · [GLB](characters/courier/model.glb) · [Paint](characters/courier/paint.png) | [Blender](characters/minnow/model.blend) · [GLB](characters/minnow/model.glb) · [Paint](characters/minnow/paint.png) | [Blender](characters/skipper/model.blend) · [GLB](characters/skipper/model.glb) · [Paint](characters/skipper/paint.png) |
| Eight clips including Run, Glide and Listen | One gesture loop | Rigged, no clips |

These three rigged characters use lower-detail faces derived from the same VRoid source. They have their own proportions and controls.

### Whale Wing · 鲸尾翼

<img src="props/wing/preview.png" alt="Whale-tail glider" width="300">

[Blender](props/wing/model.blend) · [GLB](props/wing/model.glb) · 316 triangles, one banking clip. The origin is at the center of the hand grip. The paint is stored as vertex colors.

## Catalog and tools

[catalog.json](catalog.json) records stable IDs, bilingual names, relative paths, triangle counts, animation clips, licenses and SHA-256 digests. Pin a Git revision when consuming the catalog. Each asset folder contains `model.blend`, `model.glb`, `preview.png` and an optional `paint.png`.

### Check a checkout

Run these commands from the repository root with Python 3.10+ and Blender 4.5 LTS. They read the published files without rebuilding them.

```sh
python3 tools/catalog.py --check
blender -b --factory-startup --python-exit-code 1 -P tools/check_blends.py
```

The Blender check verifies packed resources, the geometry of each head and the saved expression weights against the GLB. The catalog check compares the six original portraits vertex by vertex, including sparse morph targets. It also checks that the child retains matching indices, vertex counts and expression names while allowing its shape and expression displacements to differ.

### Rebuild assets

These commands overwrite the corresponding outputs. Each head uses its included Blender file as its source. Ribbon uses the adult head and its skin map.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/head.py
blender -b --factory-startup --python-exit-code 1 -P tools/head.py -- head-2.8
blender -b --factory-startup --python-exit-code 1 -P tools/ribbon.py
```

For CityCart, point each command at the local game checkout for the [corresponding revision](SOURCES.md#citycart). Only rebuilding CityCart assets requires the game source.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/city_drivers.py -- /path/to/citycart
blender -b --factory-startup --python-exit-code 1 -P tools/city_vehicles.py -- /path/to/citycart
```

The preview tool reimports the exported GLBs. Pass model IDs after `--` to update only those images, or omit the argument list to render the entire library. Regenerate the catalog after the previews and rerun both checks above.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/preview.py -- head-2.8 shared-head ribbon
python3 tools/catalog.py
```

To contribute a model, add it to [tools/catalog.py](tools/catalog.py), document the source and confirm you can dedicate the asset to CC0.
