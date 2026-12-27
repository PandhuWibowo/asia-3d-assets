Water that stands still for a moment: a drop, a jet, a crown splash, a poured glass, and bubbles.

<!-- below the models -->

## Notes

![Six of the water assets: a crown splash, a poured glass, a drop above its rings, a jet, a teardrop, and a swarm of bubbles]({{raw}}/docs/water.webp)

- Everything has its real size. A pool is 16 cm wide and its drop is as large as a real one. Scale the model up for a film shot or a splash screen.
- The surface of a pool lies at height 0 and is calm at its rim, so you can lay it into flat water. Below the surface it is half a ball of clear water: light that comes in near the middle leaves it straight, so nothing from below shows up between the rings.
- The rings are computed, not drawn. [`tools/lib/water.py`]({{hub}}/blob/main/tools/lib/water.py) lets a dip in the water go and follows the waves for a tenth of a second. Gravity moves the long ones and surface tension the short ones, which is why the fine rings run ahead.
- The normal map holds the same rings once more. The lightest version keeps them, although it has hardly any triangles left.
- `air_bubbles` needs no water around it. Every bubble brings its own thin skin of water, and that bends the light the way a bubble does under water.

## The material

Water and glass use three glTF extensions: `KHR_materials_transmission` lets the light through, `KHR_materials_ior` bends it (1.333 for water, 1.5 for glass), and `KHR_materials_volume` gives deep water its colour. Blender reads all three.

- A game engine draws clear things after everything else, so clear water does not show other clear things behind it. The bubbles inside `water_pour` are such a case. They look best in a path tracer.
- Does your engine leave the extensions out? Then you see a pale, shiny body. Put your own water material on it: the shape and the normal map fit any material.
- Clear water shows what is around it and nothing else. Give it a sky with a bright horizon, and the rings appear.
