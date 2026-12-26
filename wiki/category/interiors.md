Rooms you can walk through, floors, and office equipment.

The four mall floors fit inside `aeon_mall_bsd`. Put them at the same origin, raised by `floor_level_m` from their `info.json`.

<!-- below the models -->

## Notes

- `office_room` is a furnished 8 x 6 m room in one mesh. Its walls and ceiling only have an inside, so with backface culling on you can look in from outside. The ceiling lamps glow but are not light sources; add your own lights.
- The `floor_*` slabs repeat without a visible join. Each has a colour, normal, and roughness texture you can also use on your own floor.
- `glass_partition` and `glass_door` are both 1.2 m wide and line up side by side.
- `abandoned_corridor` is 24 m long and open at one end. The scribbles on its walls are drawn for this pack and hold no words.

## AEON Mall BSD City, inside and out

Six assets make up one place. They share the same origin and `location`, so load them at the same point.

| Asset | What it holds |
|---|---|
| `landmarks/aeon_mall_bsd` | facades, roofs, the round cafe building, the loading dock, and two parking buildings with cars and solar roofs |
| `landmarks/aeon_mall_bsd_grounds` | parking lot, Sakura Park, five parking gates, covered walk, motorcycle parking, ring road, trees, and hedges |
| `interiors/aeon_mall_bsd_gf` | supermarket, Food Culture, restaurants, active sports, and the event floor of the Main Atrium |
| `interiors/aeon_mall_bsd_1f` | department store, trendy fashion, and AEON Hall |
| `interiors/aeon_mall_bsd_2f` | Kids' World, casual fashion, books, and home goods |
| `interiors/aeon_mall_bsd_3f` | Food Carnival, Ramen Village, a ten-screen cinema, electronics, and a game centre |

- Raise each floor by `floor_level_m` in its `info.json`. Hide `landmarks/aeon_mall_bsd` while you show the floors, because its walls are solid.
- Each floor has a part named `ceiling`. Hide it for a view from above.
- **From published plans:** the shape of the floors, the atriums and escalators, and the places of the supermarket, department store, Food Culture, Food Carnival, Ramen Village, and the ten cinema halls follow the floor maps that AEON released in 2015.
- **From OpenStreetMap:** the outlines of the mall and parking buildings, roads, lanes of the parking lot, paths of Sakura Park, gates, and small roofs.
- **From aerial photos of 2015 to 2024:** facades, roofs, signs, car park trees, and hedges.
- **Estimates:** floor heights and roof heights, the position of each single tree, bay, and car, the split of the smaller shops, the layout of the solar roofs, the rear facades, and everything inside the shops. Tenants change, so apart from the areas named above the shops carry invented names.
- The floors and the two outside models store normals in 8 bits, and the floors store positions in 16 bits (`KHR_mesh_quantization`). Check that your loader supports it.
