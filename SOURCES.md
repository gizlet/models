# Asset sources and licenses

The models, embedded textures, paint files and previews published in this collection are dedicated under [CC0 1.0](LICENSE). The tools retain the [MIT license](tools/LICENSE). The asset dedication covers the library editions only. The original game repositories retain their own licenses for game code, music and other files.

## VRoid foundation

The source is **おんなのこ１ロング**, a VRoid Studio base model by **VRoid Project / pixiv**. The [publisher's model conditions](https://vroid.pixiv.help/hc/en-us/articles/4402614652569) distinguish CC0 bases from samples with individual terms. The [exact archived VRM](https://github.com/GY19A/jev-stage/blob/14168affb0c187441c0fe5fe3e67fbaaa4b6d2cb/static/vrm/anime_girl.vrm) has SHA-256 `6f7bd88c229e5eb5b4a789fb79bc8072d701cbe7a113f8cdc64c28e8032d7868`. Its `extensions.VRM.meta` includes the following fields, with the original spelling.

```json
{
  "title": "おんなのこ１ロング",
  "allowedUserName": "Everyone",
  "commercialUssageName": "Allow",
  "licenseName": "CC0",
  "otherLicenseUrl": ""
}
```

[Shared Head](characters/shared-head/model.blend) uses the face sections from mesh 0 and the scalp from mesh 1, primitive 3, of that file. The conversion kept the referenced vertices and UVs, converted each point `(x, y, z)` to Blender coordinates `(-x, z, y - 1.15)` and removed the body, clothing and hair. The face has 3,158 triangles and the scalp has 226. The white model uses neutral materials on the skin and scalp and retains the original iris, catchlight, lash, liner, brow, mouth and expression textures.

The 41 original facial shape keys use the same axis conversion for their displacements. The additional `Smile_Closed` key mixes 68% `ALL_Joy` and 32% `EYE_Close`. Each portrait stores the source description and VRM digest on the `Face` object. [tools/head.py](tools/head.py) checks the original coordinates, triangle indices and shape keys before re-exporting the shared head.

[Ribbon](characters/ribbon/model.blend) adds original hair, bows, glasses and clothing made for Gizlet Models. The [skin map](characters/ribbon/paint.png) comes directly from the VRM face skin material and has SHA-256 `21b1299a2a5ec21d3543a090417aa13b3e1f33cc2d5be466b9f72f9eafc4575b`. The CityCart portraits use this same map.

## CityCart

The creator of [CityCart](https://github.com/idy/citycart) provides these four driver portraits and six vehicle models under CC0 1.0. The upstream Blender scripts and game code are [MIT licensed](https://github.com/idy/citycart/blob/25bac0a84891b8e9970b8129ddbd136fc11c1afc/LICENSE), copyright © 2026 Yan.

- **Blaze, Sprout, Aya and Rin** use the CityCart revision recorded in [tools/city_drivers.py](tools/city_drivers.py). The source builder is `scripts/blender/collect_drivers.py`. Each portrait adds hair and a racing suit to the shared head. The drivers use individual iris palettes, cheek colors and default expressions. The hair and clothing use portions of the original CityCart character sheet made with OpenAI ImageGen. The editable portraits keep all 42 facial targets.
- **Kart Base, Aurora 02, Gale, Blaze GT, City Bike 199 and Coupe 86** use [CityCart revision 25bac0a](https://github.com/idy/citycart/tree/25bac0a84891b8e9970b8129ddbd136fc11c1afc). [tools/city_vehicles.py](tools/city_vehicles.py) builds the four karts from the same chassis and adds pedals to the two-wheel bicycle from `assets/vehicles/ofo199/body.glb`. The coupe uses the original body and a new racing number and lamp texture in place of the shop livery. The kart and bicycle concept art was made with OpenAI ImageGen.

## Windbell Isle

The creator of Windbell Isle provides the following game assets under CC0 1.0.

- [Child Head](characters/head-2.8/model.blend) comes from [Windbell Isle revision 6f52ac0](https://github.com/idy/windbell-isle-gizlet/tree/6f52ac0bd25b413eb64fca4d7bcaf3a1565434d6/art). The sculpt adapts the VRoid foundation above to 23 cross-sections of Mint's [Chibi Anime Base Mesh](https://mint.gg/free-3d-models/chibi-anime-base-mesh), published under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The Mint source GLB has SHA-256 `e6b44997ac1ed146cdd280cec034e003430b20bd7aff0a38ac35615c1cae26cf`. The adaptation rounds the cheeks, shortens the chin, sculpts a small nose and tints the irises amber. The library copy packs the textures with relative paths. [Fit script](https://github.com/idy/windbell-isle-gizlet/blob/6f52ac0bd25b413eb64fca4d7bcaf3a1565434d6/art/fit_chibi.py) · [Source notes](https://github.com/idy/windbell-isle-gizlet/blob/6f52ac0bd25b413eb64fca4d7bcaf3a1565434d6/assets/ASSETS.md).
- The [adult head](characters/shared-head/model.blend) matches the original VRoid portrait used to sample Skipper's profile. The reference ratios use the [character update](https://github.com/idy/windbell-isle-gizlet/blob/6f52ac0bd25b413eb64fca4d7bcaf3a1565434d6/art/shared_head.py) in the rest pose. Wind Courier measures 1.460 m from sole to crown with a 0.522 m head, Minnow 1.166 m with a 0.417 m head, and Skipper 1.838 m with a 0.417 m head. Rounded to one decimal place, these are 2.8, 2.8 and 4.4 heads tall. The earlier full-body files below predate the child sculpt.
- [Wind Courier, Minnow and Skipper from v1.0.2](https://github.com/idy/windbell-isle-gizlet/tree/ebbabab44e4117eb084ead1fd0d586869a5a90c2/art) use lower-detail facial profiles sampled from the same VRoid foundation. Minnow and Skipper also use adapted VRoid body geometry. The full-body models have their own rigs, hair, clothes and proportions. Their paint combines original character art with the game's model renders. The [source notes](https://github.com/idy/windbell-isle-gizlet/blob/ebbabab44e4117eb084ead1fd0d586869a5a90c2/assets/ASSETS.md) describe the compact facial controls and rebuild steps.
- [Whale Wing from v1.0.0](https://github.com/idy/windbell-isle-gizlet/tree/v1.0.0/art) retains the original vertex colors and banking animation.
