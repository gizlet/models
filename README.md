# Gizlet Models

Open 3D models for games. Download a **GLB** for a self-contained glTF 2.0 asset, or open the **Blender** file to change the geometry, materials and rig. All models, original textures and previews here use [CC0 1.0](LICENSE). Credit is welcome and optional. The scripts in [tools](tools/) use [MIT](tools/LICENSE).

## One head, different characters

| Shared Head · 通用头部白模 | Ribbon · 缎带少女 |
| --- | --- |
| ![Clay bust](characters/shared-head/preview.png) | ![Ribbon, with glasses](characters/ribbon/preview.png) |
| [Blender](characters/shared-head/model.blend) · [GLB](characters/shared-head/model.glb) | [Blender](characters/ribbon/model.blend) · [GLB](characters/ribbon/model.glb) |

Start with **Ribbon** in Blender 4.5. In the Outliner, keep `01 Foundation` and switch off `05 Glasses` to remove the frames. The `02 Eyes` collection separates the whites, irises, pupils, highlights, brows and lashes. The hair, bows and collar each have their own collection. Replace individual objects or change their materials. The two examples share the same `Face` vertices and polygons, including the bridge of the nose, sockets, cheeks, lips and chin.

These two busts are static customization examples. The three full-body models below have their own rigs and proportions.

## Windbell Isle · 风铃屿

| Wind Courier · 听风旅人 | Minnow · 小满 | Skipper · 船长妈妈 |
| --- | --- | --- |
| ![Courier](characters/courier/preview.png) | ![Minnow](characters/minnow/preview.png) | ![Skipper](characters/skipper/preview.png) |
| [Blender](characters/courier/model.blend) · [GLB](characters/courier/model.glb) · [Paint](characters/courier/paint.png) | [Blender](characters/minnow/model.blend) · [GLB](characters/minnow/model.glb) · [Paint](characters/minnow/paint.png) | [Blender](characters/skipper/model.blend) · [GLB](characters/skipper/model.glb) · [Paint](characters/skipper/paint.png) |
| Eight clips including Run, Glide and Listen | One gesture loop | Rigged, no clips |

### Whale Wing · 鲸尾翼

<img src="props/wing/preview.png" alt="Whale-tail glider" width="300">

[Blender](props/wing/model.blend) · [GLB](props/wing/model.glb) · 316 triangles, one banking clip. The origin is at the center of the hand grip. The paint is stored as vertex colors.

## Sources and use

The busts were built for this library. The Windbell assets are the editable models from [Windbell Isle v1.0.0](https://github.com/idy/windbell-isle-gizlet/tree/v1.0.0/art), shared here under CC0 by their creator. That dedication applies to the assets provided here. Game code, music and unrelated files remain under their own terms.

The three full-body characters use geometry or facial controls adapted from the CC0 VRoid Studio base おんなのこ１ロング by VRoid Project / pixiv. [Source and transformation details](https://github.com/idy/windbell-isle-gizlet/blob/v1.0.0/assets/ASSETS.md) · [VRoid base-model conditions](https://vroid.pixiv.help/hc/en-us/articles/4402614652569). The character paint uses original Codex-generated artwork. Keep the source notes with contributions so the next artist can find the originals.

## Catalog and tools

[catalog.json](catalog.json) records stable IDs, bilingual names, relative paths, triangle counts, clip names, licenses and SHA-256 digests. Pin a Git revision when consuming the catalog. Each asset folder contains `model.blend`, `model.glb`, `preview.png` and an optional `paint.png`. Use the same structure for new characters, props and scenes.

Run from the repository root with Blender 4.5, ImageMagick 7 and Python 3.10 or newer. The first command regenerates both example heads from one profile. It replaces their source and export files.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/head.py
blender -b --factory-startup --python-exit-code 1 -P tools/preview.py
blender -b --factory-startup --python-exit-code 1 -P tools/check_blends.py
python3 tools/catalog.py
python3 tools/catalog.py --check
```

The preview tool renders the GLBs after reimport. The source check opens each Blender file, verifies packed images and compares the base meshes. The catalog check also compares the exported face positions and indices. To contribute a model, add an entry in `tools/catalog.py`, describe its provenance and confirm you can dedicate its contents to CC0.
