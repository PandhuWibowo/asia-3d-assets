Main roads, broken roads, poles, lights, a bridge, and a painted banner.

<!-- below the models -->

## Notes

- `traffic_light` stands on the left kerb with its arm over the lanes, for traffic that keeps left. Drivers see the front (+Z).
- `pedestrian_bridge` spans 30 m along X between its piers. The stairs run down along both kerbs.
- `utility_pole` carries 15 m of cable to each side. The cables run along X, and copies placed 30 m apart join up into one line. The road is on the +Z side. The poles, cables, coils, posters, and street lamp are separate parts, and a `.blend` file is in the same folder.
- The broken roads are pieces of road that run along Z. `potholed_road`, `muddy_road`, `cracked_road`, and `broken_concrete_road` are 8 m long, `washed_out_road` and `collapsed_road` 10 m. Both ends of a piece have the same edge, so copies placed one length apart join up.
- The main roads are pieces, too: `double_yellow_highway`, `open_highway`, `grooved_highway`, `country_road`, `three_lane_road`, and `waterfront_road` are 8 m long and run along Z, `city_avenue` is 24 m long, and copies placed one length apart make a road without a seam. `yellow_box_junction` is a crossing of 30 × 30 m whose four arms fit `city_avenue` and `three_lane_road`: the kerbs are 11 m apart in all three. `road_layers` is a piece of road cut open, 5.3 m wide: rolled asphalt, black gravel, river stones, packed soil, laterite, and rubble, with the larger stones of the front face as real shapes. The lines are thin layers of paint with a rim of their own, not a picture. The wheel tracks and the dirt lie in the colours of the corners (`COLOR_0`), so the asphalt itself can repeat every few metres and stay sharp close up.
- Holes, cracks, and loose slabs are real shapes, not only a picture, so wheels and feet can react to them. For collisions, the `_lod2` file is light enough. The water in the holes is a flat surface with the material `puddle`.
- `washed_out_road` drops down to the river on one side, and `collapsed_road` has its pit on one side of the lane. The other lane stays open in both, so a car can still squeeze past.
