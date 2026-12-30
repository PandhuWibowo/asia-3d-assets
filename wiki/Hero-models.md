A hero model is for the moment when the camera comes close: the car the player gets into, or the cart in a cutscene. It is the same thing as the normal asset, at the same size and with the same part names, but with rounder shapes, worn and dusty surfaces, and textures of its own. So far there is one for {{herocount}} of {{count}} assets, and more follow one at a time.

The normal assets stay. Use them for everything further away: a hero model has up to ten times as many triangles.

## Which size?

The shape is the same in every file. Only the textures differ, so start small and go up if you see blur.

| Textures | Good for | Memory on the graphics card, for each set of three textures |
|---|---|--:|
| **8K** | film, still pictures, and a camera that almost touches the model | 268 MB |
| **4K** | a close look on a computer or a console | 67 MB |
| **2K** | most games | 17 MB |
| **1K** | phones and the web | 4 MB |

The memory is for compressed textures (BC7 or ASTC 4x4) with their smaller copies. Without compression it is four times as much. A model has one to four sets. The size is that of the main surface, and small parts such as wheels and windows use half of it.

## The models

The left half of each picture is the normal model, the right half is the hero.

{{heroes}}

## In your engine

- The files are plain GLB, without compression that Godot cannot open. Colour, normal, and one picture with occlusion, roughness, and metal are inside.
- The wheels, doors, and other parts have the same names and origins as in the normal model, so scripts work with both.
- People have the same bones and expressions as the normal characters, so your own movements fit both. They bring seven clips: `idle`, `wait`, `talk`, `talk_2`, `walk`, `stroll`, and `run`.
- In Godot, keep the import setting for textures on **VRAM Compressed**, above all with 4K and 8K.
- Show the hero only up close and the normal model with its LODs further away. The code for that is on [Use an asset](Use-an-asset).

## How they are made

The scripts in [`tools/hero`]({{hub}}/tree/main/tools/hero) build them in Blender without a window. They round the shape, lay the surface out flat, and paint it: grain and pores for wood, scratches and chips for paint, dust on top, and dirt where the road splashes. The marks follow the shape. Paint chips at edges, and dirt stays in corners.

GitHub Actions runs this for textures in 8K. To make one yourself, see [Build scripts](Build-scripts).
