# Asia 3D Assets

[![A street of models at one scale: a coconut palm, a bakso cart, an ojol rider, a delman, a pecel lele tent, and an angkot on a black and white kerb](docs/street-wiki.webp)](https://pandhuwibowo.github.io/asia-3d-assets/)

**[Open the 3D gallery](https://pandhuwibowo.github.io/asia-3d-assets/)** to turn every model around in your browser, read the **[wiki](https://github.com/PandhuWibowo/asia-3d-assets/wiki)** to use one in your engine, or **[add an asset](https://github.com/PandhuWibowo/asia-3d-assets/wiki/Add-an-asset)** of your own.

Game-ready 3D assets of everyday life in Asia, starting with Indonesia: ojol (motorbike taxi) riders, motorbikes, a luxury van, buses, an angkot, a becak, a delman, bakso carts, a farmer, a shopkeeper, people in Indonesian traditional clothing and work uniforms, a set of Asian faces with swappable hairstyles, buildings from food stalls to office towers, fourteen Indonesian landmarks, Borobudur and Lawang Sewu among them, a full shopping mall you can walk through, street furniture, a Javanese gamelan, tropical nature, and shops and groceries of invented Southeast Asian brands. See everything in the [catalogue](CATALOG.md).

![Village scene](docs/village.png)

![Traditional clothing](docs/traditional.png)

![Village clothes and work uniforms](docs/work.png)

![Shops and groceries of invented brands](docs/brands.png)

![Heads and hairstyles](docs/heads.png)

![Ojol rider](assets/characters/ojol_rider/preview.png)

- GLB files with PBR materials. Loading is tested in Godot 4.8; other tools that read glTF, such as Blender, Unity (with glTFast), and Unreal, should work but are untested.
- Units are metres, assets face +Z, and the origin sits on the ground at the centre. The helmet's origin is at the chin line, so it is easy to place on a head.
- Vehicles have separate wheels, except that each rear pair on the two large buses is one part, and the motorbikes have separate steering.
- Characters are rigged, with walk, run, idle, and talk animations plus facial expressions. The rider also has a seated riding pose.
- Vehicles, gear, buildings, nature, products, market goods, furniture, and interiors include lighter `_lod1` and `_lod2` versions. Jackets, heads, and hair include `_lod1`.
- Landmarks are full size. Their lighter versions are modelled separately, so walls stay straight.

## Layout

```
assets/
  vehicles/       motorbikes, a van, two buses, an angkot, a pickup truck, a becak, a delman, and bakso carts
  characters/     rigged people
  clothing/       jackets, on the same skeleton as the ojol rider
  heads/          faces with neck, expressions, and a buzz-cut scalp
  hair/           hairstyles that fit the heads
  buildings/      houses, stalls, a mosque, a gate, a shophouse, and city towers
  nature/         trees, plants, rice from seedling to sheaf, water, boulders, and a volcano
  landmarks/      Borobudur and two of its stupas for close views, Lawang Sewu, Monas, Gedung Sate, Istiqlal Mosque, Ampera Bridge, GBK stadium, three Greater Jakarta malls, the grounds of one of them, and three sites in BSD City
  interiors/      four floors of AEON Mall BSD City, a furnished office room, floors, glass walls, and office equipment
  street/         a traffic light, a pedestrian bridge, a utility pole, and a pecel lele banner
  market/         sacks, a crate, and a parasol
  instruments/    Javanese gamelan: seven instruments and a full set
  products/       groceries and phones, most of invented brands, and a stocked shelf
  furniture/      tables, chairs, a filing cabinet, and a mirror
  gear/           helmet and delivery bag
  catalog.json    machine-readable list of every asset
docs/             pictures for this page, the wiki, and the gallery
site/             the 3D gallery
wiki/             the pages of the wiki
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
- `foresta_loft_*` are office units from Foresta Business Loft in BSD City, one facade design per phase. `foresta_loft_1` stands for phases 1 and 2. Widths and depths come from OpenStreetMap and floor counts from sale listings. Facades 1, 6, and `signature` follow photos, 5 and 7 follow the developer's drawings, and 3 follows an unlabelled listing photo.
- To repaint walls, change the base colour factor of the `wall`, `wall_b`, or `wall_white` material.
- Buildings are exteriors. Most windows are opaque with no rooms behind them; `minimarket`, `coffee_kiosk`, and the open stalls have a simple interior.
- `rice_plants` is a tuft field of about 1 m, meant to be repeated. `volcano` is 2 km wide and made for the horizon.
- Leaves use alpha cutout. Turn on MSAA with alpha to coverage, or TAA, for smoother edges.
- There are no collision shapes. Generate them in your engine.
- The office tower facades follow the building styles of Buana, a 3D map by the same author.

## Furniture, interiors, and water

![Office room](assets/interiors/office_room/preview_2.png)

- `office_room` is a furnished 8 x 6 m room in one mesh. Its walls and ceiling only have an inside, so with backface culling on you can look in from outside. The ceiling lamps glow but are not light sources; add your own lights.
- The `floor_*` slabs repeat without a visible join. Each has a colour, normal, and roughness texture you can also use on your own floor.
- `glass_partition` and `glass_door` are both 1.2 m wide and line up side by side.
- `standing_mirror` is a polished metal surface. It needs a reflection probe or screen-space reflections in your engine to show the room.
- `rice_seedlings`, `rice_growing`, and `rice_plants` (ripe) are three stages of a 1 m patch. `paddy_field` is a complete 6 x 6 m plot with water and earth bunds.
- The water has a still ripple texture. To make it flow, scroll the texture coordinates of the material. `water_surface` repeats every 5 m.
- `paddy_field` and `pond` reach below ground level, so they need a hole in the terrain or slightly raised ground around them.
- The buses have doors on the left, for traffic that keeps left, and a simple cabin with seats. The doors do not open.
- `angkot` is the shared minivan taxi of Indonesian towns. Its side door stands open and two benches face each other inside. `pickup_truck` is a small cab-over truck with an empty wooden bed. `becak` is the Javanese cycle rickshaw, with passengers in front of the driver.
- `delman` is the Javanese horse cart, with a pony in full harness. The pony, its harness, and the reins are one part named `horse`; hide it to use the cart alone. The pony has no rig. The folder also has a `.blend` file with separately named objects.

## Bakso carts

![Bakso cart](assets/vehicles/bakso_cart/preview.png)

- `bakso_cart` is varnished wood, `bakso_cart_printed` is black and orange with printed panels, and `bakso_cart_aluminium` stands on four casters. `bakso_stall_carved` is a standing stall of dark teak with openwork carving; it is in `assets/buildings`.
- All four come stocked with noodles, fried wontons, meatballs, a pot of broth, bowls, and condiments.
- The serving side faces +Z. The two pushcarts roll along X, and their handles are on the +X side. Every wheel is a separate part.
- Each folder also has a `.blend` file with the full model split into named objects, such as `roof`, `cabinet`, `pot`, and `bowls`, for editing by hand in Blender.
- The signs only name dishes. No real stall or brand is shown.

## Landmarks

![Gelora Bung Karno main stadium](assets/landmarks/gbk_stadium/preview.png)

| Asset | Size in metres (width x length x height) | Triangles, full / `_lod1` / `_lod2` |
|---|---|---|
| `borobudur` | 127 x 127 x 39 | 472,912 / 68,044 / 18,658 |
| `borobudur_stupa` | 3.6 x 3.6 x 3.5 | 12,204 / 4,164 / 812 |
| `borobudur_stupa_open` | 3.6 x 3.6 x 2.0 | 11,112 / 3,376 / 728 |
| `lawang_sewu` | 88 x 68 x 26 | 45,966 / 27,066 / 8,802 |
| `monas` | 91 x 91 x 132 | 10,422 / 2,130 / 656 |
| `gedung_sate` | 116 x 88 x 46 | 38,734 / 9,222 / 3,574 |
| `istiqlal_mosque` | 208 x 194 x 97 | 36,266 / 14,604 / 1,643 |
| `ampera_bridge` | 27 x 768 x 63 | 35,924 / 14,548 / 2,220 |
| `gbk_stadium` | 268 x 320 x 33 | 36,592 / 11,368 / 2,670 |
| `pondok_indah_mall` | 441 x 674 x 121 | 29,249 / 18,633 / 8,279 |
| `aeon_mall_bsd` | 322 x 303 x 39 | 130,481 / 31,413 / 5,420 |
| `aeon_mall_bsd_grounds` | 378 x 364 x 10 | 197,265 / 53,575 / 10,999 |
| `the_breeze_bsd` | 432 x 359 x 32 | 39,337 / 8,837 / 3,337 |
| `epicon_bsd` | 52 x 43 x 68 | 13,243 / 7,747 / 3,565 |
| `green_office_park_bsd` | 268 x 243 x 29 | 24,765 / 9,276 / 4,244 |
| `ice_bsd` | 281 x 703 x 21 | 17,286 / 7,181 / 1,668 |

- To put one on a map, use `location` in its `info.json`: latitude, longitude, and the compass bearing that the front (+Z) faces.
- These are models made from published dimensions, OpenStreetMap outlines, and photos, not surveys or scans. Small details and dimensions that are not published are estimates.
- `borobudur` has the published numbers of niches (104, 104, 88, 72, and 64) and stupas (32, 24, and 16), with 504 Buddha figures. The stone top is 35.4 m high; the rest of the height is `lightning_rod`, a part of its own. The front is the east side. The hill, the gardens, and the outer stairs are not included.
- The outline and the positions of the terraces and stupas of `borobudur` come from OpenStreetMap, made symmetrical. Terrace heights, mouldings, gates, and statues are estimates from photos. The relief panels are invented scenes that repeat, not copies of the real ones. Every statue is shown whole, although many real ones are damaged.
- `borobudur` and its stupas store shading in vertex colours (`COLOR_0`) and use `KHR_mesh_quantization`. In `borobudur.blend` every niche, statue, and stupa is a separate object.
- `lawang_sewu` is building A, the one with the twin towers, without the other buildings on the site. Its plan follows the outline in OpenStreetMap; heights, windows, and roofs are measured from photos. The arcades and galleries are open and have floors, but there are no rooms behind the doors, and it does not have the thousand doors of its name. The stained glass has patterns drawn for this project, not a copy of the real panels, and the dark ornament on the gable is only a rough shape.
- `pondok_indah_mall` holds malls 1, 2, and 3, the street gallery, the skywalks, and four office towers, each as its own part. Few open photos of the outside exist, so much of the facade is an estimate.
- For `the_breeze_bsd` only the ground plans and the office floor counts come from map data. The facades are an approximation.
- `epicon_bsd` is the white castle that opened as Froggy Edutography. Its outline comes from OpenStreetMap and its shape from photos. The 68 m height is an estimate; no published figure was found.
- `green_office_park_bsd` has a detailed Sinarmas Land Plaza, plus Green Office Park 1 and Grha Unilever with plain facades. The other buildings in the park belong to `the_breeze_bsd`, and the two line up on a map.
- `ice_bsd` follows the mapped outline of the ten halls. The roof heights are an estimate.
- The Ampera Bridge origin is at water level. Its piers continue 4 m below that.

## AEON Mall BSD City, inside and out

![Main Atrium](assets/interiors/aeon_mall_bsd_gf/preview_2.png)

Six assets make up one place. They share the same origin and `location`, so load them at the same point.

| Asset | What it holds | Triangles, full / `_lod1` / `_lod2` |
|---|---|---|
| `landmarks/aeon_mall_bsd` | facades, roofs, the round cafe building, the loading dock, and two parking buildings with cars and solar roofs | in the table above |
| `landmarks/aeon_mall_bsd_grounds` | parking lot, Sakura Park, five parking gates, covered walk, motorcycle parking, ring road, trees, and hedges | in the table above |
| `interiors/aeon_mall_bsd_gf` | supermarket, Food Culture, restaurants, active sports, and the event floor of the Main Atrium | 577,067 / 248,718 / 48,919 |
| `interiors/aeon_mall_bsd_1f` | department store, trendy fashion, and AEON Hall | 591,724 / 238,664 / 43,372 |
| `interiors/aeon_mall_bsd_2f` | Kids' World, casual fashion, books, and home goods | 566,687 / 252,275 / 44,102 |
| `interiors/aeon_mall_bsd_3f` | Food Carnival, Ramen Village, a ten-screen cinema, electronics, and a game centre | 444,917 / 197,494 / 42,941 |

- Raise each floor by `floor_level_m` in its `info.json`. Hide `landmarks/aeon_mall_bsd` while you show the floors, because its walls are solid.
- Each floor has a part named `ceiling`. Hide it for a view from above.
- **From published plans:** the shape of the floors, the atriums and escalators, and the places of the supermarket, department store, Food Culture, Food Carnival, Ramen Village, and the ten cinema halls follow the floor maps that AEON released in 2015.
- **From OpenStreetMap:** the outlines of the mall and parking buildings, roads, lanes of the parking lot, paths of Sakura Park, gates, and small roofs.
- **From aerial photos of 2015 to 2024:** facades, roofs, signs, car park trees, and hedges.
- **Estimates:** floor heights and roof heights, the position of each single tree, bay, and car, the split of the smaller shops, the layout of the solar roofs, the rear facades, and everything inside the shops. Tenants change, so apart from the areas named above the shops carry invented names.
- The floors and the two outside models store normals in 8 bits, and the floors store positions in 16 bits (`KHR_mesh_quantization`). Check that your loader supports it.

## Pecel lele tent

![Pecel lele tent at night](assets/buildings/pecel_lele_tent/preview_3.png)

- `pecel_lele_tent` is the evening street stall for fried catfish: a tarpaulin on bamboo poles, painted banners, tables, stools, and a cooking corner. `pecel_lele_banner` is the long banner by itself, 4.8 x 1.35 m, for hanging on another stall.
- The banner side faces +Z. The lettering names dishes only, and the animals are painted for this pack.
- The bulbs and the tube are glowing materials, not light sources. The night picture uses extra lights that are not in the files, so add your own.
- Each GLB is one mesh. The `.blend` file of the tent has 33 separately named objects.

## Gamelan

![Gamelan set](assets/instruments/gamelan_set/preview.png)

- Seven instruments of a Javanese gamelan in `assets/instruments`: `saron`, `bonang`, `kenong`, `gong` (with the kempul), `gambang`, `gender`, and `kendang`. The mallets are included. `gamelan_set` holds eleven instruments arranged on a floor of about 6 x 4.5 m.
- The number of bars and kettles follows the slendro tuning. Several sizes come from museum pieces; the gong rack, gambang, gender, and drum stands are estimates. Gamelan differ from place to place, so corrections are welcome.
- The player's side of each instrument faces +Z. In `gamelan_set` the players look towards +Z instead, with the gongs behind them.
- Each GLB is one mesh. The `.blend` file in each folder has separately named objects.
- The carving is drawn for this pack and is not a copy of a particular gamelan.

## Street furniture

- `traffic_light` stands on the left kerb with its arm over the lanes, for traffic that keeps left. Drivers see the front (+Z).
- `pedestrian_bridge` spans 30 m along X between its piers. The stairs run down along both kerbs.
- `utility_pole` carries 15 m of cable to each side. The cables run along X, and copies placed 30 m apart join up into one line. The road is on the +Z side. The poles, cables, coils, posters, and street lamp are separate parts, and a `.blend` file is in the same folder.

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
| Velara | smartphone | `smartphone` |
| Kelanara | intercity coaches | `intercity_bus` |
| Lintaraya | city buses | `city_bus` |

The names were checked with a web search, not with a trademark search, so check them yourself before using one as a real brand. The barcodes are only decoration.

Some assets do show the names of real businesses, because they represent real places: `kopi_tuku`, `fore_coffee`, `pondok_indah_mall`, and everything that starts with `aeon_mall_bsd`, which also carries the XXI sign of its cinema. They use plain lettering, not the companies' logos. The names and trademarks belong to their owners, CC BY 4.0 gives no right to use them, and these models are unofficial. Remove or replace the lettering if you need a neutral version. The same applies to the BSD City buildings, which are named after real places but carry no signs.

Shapes and colours follow styles that are common on Indonesian streets. The jackets, vehicles, and characters carry no company logos or brand names, the number plates are made up, and the project is not affiliated with any company.

## Contributing

New assets are welcome, modelled by hand or written as a script. [CONTRIBUTING.md](CONTRIBUTING.md) points to the guide, the list of wanted assets, and the rules. You do not need to download the whole repository for it.

## License

- **Assets** made in this project: [CC BY 4.0](LICENSE). Use, change, and sell them freely, as long as you give credit and say if you changed them.
- **Scripts** in `tools/`: [MIT](tools/LICENSE).
- **Third-party parts** keep their own terms: Microsoft Rocketbox (MIT), Poly Haven textures (CC0), and CMU motion capture. See [CREDITS.md](CREDITS.md).

Example credit:

> "Asia 3D Assets" by PandhuWibowo, https://github.com/PandhuWibowo/asia-3d-assets, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)

If you use the characters, heads, or jackets, also include the notice in [LICENSE-Rocketbox.txt](LICENSE-Rocketbox.txt).
