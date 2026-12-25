# Asia 3D Assets

Game-ready 3D assets of everyday life in Asia, starting with Indonesia: ojol (motorbike taxi) riders, motorbikes, a luxury van, a farmer, a shopkeeper, people in Indonesian traditional clothing and work uniforms, a set of Asian faces with swappable hairstyles, buildings from food stalls to office towers, tropical nature, and shops and groceries of invented Southeast Asian brands. See everything in the [catalogue](CATALOG.md).

![Village scene](docs/village.png)

![Traditional clothing](docs/traditional.png)

![Village clothes and work uniforms](docs/work.png)

![Shops and groceries of invented brands](docs/brands.png)

![Heads and hairstyles](docs/heads.png)

![Ojol rider](assets/characters/ojol_rider/preview.png)

- GLB files with PBR materials. Loading is tested in Godot 4.8; other tools that read glTF, such as Blender, Unity (with glTFast), and Unreal, should work but are untested.
- Units are metres, assets face +Z, and the origin sits on the ground at the centre. The helmet's origin is at the chin line, so it is easy to place on a head.
- Vehicles have separate wheels, and the motorbikes have separate steering.
- Characters are rigged, with walk, run, idle, and talk animations plus facial expressions. The rider also has a seated riding pose.
- Vehicles, gear, buildings, nature, and products include lighter `_lod1` and `_lod2` versions. Jackets, heads, and hair include `_lod1`.

## Layout

```
assets/
  vehicles/       motorbikes and a van
  characters/     rigged people
  clothing/       jackets, on the same skeleton as the ojol rider
  heads/          faces with neck, expressions, and a buzz-cut scalp
  hair/           hairstyles that fit the heads
  buildings/      houses, stalls, a mosque, a gate, a shophouse, and city towers
  nature/         trees, plants, rice fields, boulders, and a volcano
  products/       groceries of invented brands, and a stocked shelf
  gear/           helmet and delivery bag
  catalog.json    machine-readable list of every asset
docs/             pictures for this page
tools/            Blender scripts that build the assets, and the textures they use
```

Each asset folder holds the `.glb` files, preview images, and an `info.json`. "Ojol" is the Indonesian word for app-based motorbike taxis.

## Traditional clothing and uniforms

| Region | Characters | What they wear |
|---|---|---|
| Riau and the Malay coast | `melayu_man` | teluk belanga shirt, songket samping around the hips, songkok |
| North Sumatra, Batak Toba | `batak_toba_man`, `batak_toba_woman` | ulos over the shoulder, pointed cap or gold headband |
| North Sumatra, Simalungun | `simalungun_man`, `simalungun_woman` | hiou cloth, gotong cap (men), bulang headcloth (women) |
| West Sumatra, Minangkabau | `minang_man`, `minang_woman` | embroidered jacket and saluak, suntiang bridal crown |
| Yogyakarta and Central Java | `javanese_man`, `javanese_woman` | blangkon, parang batik, keris, kebaya with hair bun |
| Bali | `balinese_man`, `balinese_woman` | udeng, poleng cloth, kebaya with gold flower crown |
| Javanese villages | `villager_man`, `villager_woman` | striped lurik shirt, checked sarong, plain kebaya, carrying cloth |

Work uniforms: `civil_servant_man`, `civil_servant_woman`, `soldier`, `police_officer`, `tax_officer`, `doctor`, and `pilot`.

- These are simplified game versions. Real traditional dress has many local variants and rules about who wears what and when, so ask people from the region before using them for teaching or ceremony. Corrections are welcome.
- All motifs are drawn by `tools/characters/fabrics.py`; none is a copy of a particular cloth.
- The uniforms only suggest a profession. Badges, ranks, name tags, and the camouflage print are invented, and none belongs to a real institution.
- Cloths, hats, crowns, and jewellery are separate meshes on the character's skeleton, so you can hide or recolour them.
- The legs under a wrapped cloth are partly removed, so do not hide the cloth on those characters. The cloth follows the legs; on long steps its pattern stretches between them, so walking looks better than running.

## Heads and hair

- Eight heads: four men and four women with Southeast Asian, East Asian, and South Asian features, from their 20s to their 60s. The labels describe the look of one character, not a whole population.
- The people are fictional. Each face is a blend of several Microsoft Rocketbox faces, reshaped afterwards. No photo of a real person was copied.
- Eleven hairstyles. The six men's styles fit every `head_man_*` and the five women's styles fit every `head_woman_*`.
- Heads and hair share one origin (the head bone), so parent the hair to the head at zero offset. On a rigged head, use the `head` bone.
- To recolour hair, change the base colour factor of the `hair` material.
- Heads have 18 expressions and visemes as morph targets; `_lod1` keeps four of them.
- Long styles hang straight down. On a full body, expect to adjust them around the shoulders.

## Buildings and nature

- Every asset is one mesh with a few materials, plus `_lod1` and `_lod2`. Small parts are left out of the lighter versions.
- `shophouse` is exactly 4.5 m wide, so copies can stand side by side as a row.
- To repaint walls, change the base colour factor of the `wall`, `wall_b`, or `wall_white` material.
- Buildings are exteriors. Most windows are opaque with no rooms behind them; `minimarket`, `coffee_kiosk`, and the open stalls have a simple interior.
- `rice_plants` is a tuft field of about 1 m, meant to be repeated. `volcano` is 2 km wide and made for the horizon.
- Leaves use alpha cutout. Turn on MSAA with alpha to coverage, or TAA, for smoother edges.
- There are no collision shapes. Generate them in your engine.
- The office tower facades follow the building styles of Buana, a 3D map by the same author.

## Swapping jackets

Use `ojol_rider_no_jacket.glb` (rider without a jacket) and attach any `ojol_jacket_*` mesh to its skeleton. The bone names match. In Godot, move the jacket's `MeshInstance3D` under the rider's `Skeleton3D`.

## Rebuilding

Requires Blender 5.3.

```
tools/build.sh underbone_motorcycle                       # one asset
LOGO=/path/logo.png tools/build.sh ojol_jacket_chevron    # jacket with your own logo
LABEL=/path/label.png tools/build.sh tea_bottle           # product or shop sign with your own picture
```

Characters and heads also need the raw Rocketbox and BVH files, passed as `SOURCES=/path`. Only use a logo you have the right to use.

## Brands

The shops and groceries use brands invented for this project. They look at home in Southeast Asia, but none of them is a real company:

| Brand | What it is | Where to see it |
|---|---|---|
| Kilato 24 | convenience store | `minimarket` |
| Baranaga | fuel and cooking gas | `fuel_station`, `gas_cylinder` |
| Kopi Larung | coffee | `coffee_kiosk`, `coffee_sachets` |
| Boboru | bubble tea | `bubble_tea_stand` |
| Gorimba | instant noodles | `instant_noodle_pack`, `instant_noodle_cup` |
| Seluna | jasmine tea | `tea_bottle` |
| Toraxa | energy drink | `energy_drink` |
| Garunga | chilli sauce | `chili_sauce` |
| Vịnh Ngà | fish sauce | `fish_sauce` |
| Lembaya | condensed milk | `condensed_milk` |
| Tirtala | bottled water | `water_gallon` |

The names were checked with a web search, not with a trademark search, so check them yourself before using one as a real brand. The barcodes are only decoration.

Shapes and colours follow styles that are common on Indonesian streets. The jackets, vehicles, and characters carry no company logos or brand names, the number plates are made up, and the project is not affiliated with any company.

## License

- **Assets** made in this project: [CC BY 4.0](LICENSE). Use, change, and sell them freely, as long as you give credit and say if you changed them.
- **Scripts** in `tools/`: [MIT](tools/LICENSE).
- **Third-party parts** keep their own terms: Microsoft Rocketbox (MIT), Poly Haven textures (CC0), and CMU motion capture. See [CREDITS.md](CREDITS.md).

Example credit:

> "Asia 3D Assets" by PandhuWibowo, https://github.com/PandhuWibowo/asia-3d-assets, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)

If you use the characters, heads, or jackets, also include the notice in [LICENSE-Rocketbox.txt](LICENSE-Rocketbox.txt).
