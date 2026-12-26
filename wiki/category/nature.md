Trees, rice from seedling to sheaf, water, rocks, and a volcano.

<!-- below the models -->

## Notes

![A village made from the assets: houses, a warung, palms, rain trees, grass, and a volcano behind them]({{raw}}/docs/village.png)

- `rice_plants` is a tuft field of about 1 m, meant to be repeated. `volcano` is 2 km wide and made for the horizon.
- Leaves use alpha cutout. Turn on MSAA with alpha to coverage, or TAA, for smoother edges.
- `rice_seedlings`, `rice_growing`, and `rice_plants` (ripe) are three stages of a 1 m patch. `paddy_field` is a complete 6 x 6 m plot with water and earth bunds.
- The water has a still ripple texture. To make it flow, scroll the texture coordinates of the material. `water_surface` repeats every 5 m.
- `paddy_field` and `pond` reach below ground level, so they need a hole in the terrain or slightly raised ground around them.
