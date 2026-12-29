Houses, stalls, shops, a mosque, swimming pools, and city towers.

Shop names and brands are invented.

<!-- below the models -->

## Notes

- Every asset is one mesh with a few materials, plus `_lod1` and `_lod2`. Small parts are left out of the lighter versions.
- `shophouse` is exactly 4.5 m wide, so copies can stand side by side as a row.
- To repaint walls, change the base colour factor of the `wall`, `wall_b`, or `wall_white` material.
- Buildings are exteriors. Most windows are opaque with no rooms behind them; `minimarket`, `coffee_kiosk`, and the open stalls have a simple interior.
- There are no collision shapes. Generate them in your engine.
- The office tower facades follow the building styles of Buana, a 3D map by the same author.

## Old buildings

- `colonial_house`, `colonial_corner_building`, `colonial_long_block`, `old_trading_house`, `kerala_gatehouse`, and `ottoman_house` are modelled after photos of old buildings in Indonesia, India, and Turkey. They are types, not portraits of one address: sizes are estimates, and the backs and sides that no photo shows are invented.
- Their peeling plaster, stains, bricks, and roof tiles are drawn by [`tools/lib/heritage.py`]({{hub}}/blob/main/tools/lib/heritage.py), so you can change a colour or the amount of damage in one line and build again.
- The rooms behind doors and windows are dark and empty. `abandoned_corridor`, a corridor you can walk through, is in [Interiors]({{hub}}/wiki/Interiors).

## Swimming pools

- The pools are those of houses in Indonesia, all of them invented designs.
- `pool_deck` has light blue mosaic, a deck of dark hardwood, a long planter, and a frangipani tree.
- `pool_night` is made for the evening: dark blue mosaic, lamps under water, a steel ladder, and a curved balustrade above a line of light.
- `pool_garden` is long and narrow, of green Sukabumi stone, between a planted bed, white pebbles, and grass. Three bowls pour water at its far end, as thin still sheets that you can swap for moving water.
- `pool_patio` has a rim of basalt in black pebbles, two slate panels with a red line of light, sun beds, a parasol, and a glass fence.
- The ground around a pool lies at the height 0 and the basin goes below it, so your terrain needs a hole. The first lines of its script in [`tools/buildings`]({{hub}}/tree/main/tools/buildings) say how large.
- The water is a part of its own with small still waves. Swap it for the water of your engine, or hide it for an empty pool.
- Chairs, plants, walls, and other things around the pool are separate parts, so you can hide or move them.
- The lamps glow, but they are not light sources. The evening pictures use extra lights that are not in the files.

## Pecel lele tent

- `pecel_lele_tent` is the evening street stall for fried catfish: a tarpaulin on bamboo poles, painted banners, tables, stools, and a cooking corner. `pecel_lele_banner` is the long banner by itself, 4.8 x 1.35 m, for hanging on another stall.
- The banner side faces +Z. The lettering names dishes only, and the animals are painted for this pack.
- The bulbs and the tube are glowing materials, not light sources. The night picture uses extra lights that are not in the files, so add your own.
- Each GLB is one mesh. The `.blend` file of the tent has 33 separately named objects.

## Bakso stall

- `bakso_stall_carved` is a standing stall of dark teak with openwork carving, stocked like the [carts]({{hub}}/wiki/Vehicles). Its `.blend` file has named objects.
