## Download only what you need

The repository is over 1 GB. For one model, open it in the [gallery]({{gallery}}) and press **Download GLB**.

For several, press **Add** on each one and open the basket. It makes one ZIP file with a folder for each model, the lighter versions, and a `CREDITS.txt` to copy your credit from. The packs at the top of the gallery, such as [Kampung street]({{gallery}}/?pack=kampung-street), fill the list for you. The basket can also copy a link to your list, so that somebody else opens the same models. Hero versions are not in the ZIP, because they are too large for it.

For whole folders, let Git fetch only those:

```sh
git clone --depth 1 --filter=blob:none --sparse {{hub}}.git
cd {{folder}}
git sparse-checkout set assets/vehicles/bakso_cart assets/buildings/joglo
```

Run `git sparse-checkout add assets/<category>/<name>` later to get more.

## What is in a folder

| File | What it is |
|---|---|
| `bakso_cart.glb` | the full model |
| `bakso_cart_lod1.glb`, `bakso_cart_lod2.glb` | lighter versions for the distance; characters have none, and heads, hair, and jackets only the first |
| `bakso_cart.blend` | Blender file with named, separate objects ({{blends}} assets so far) |
| `info.json` | size, triangles, parts, materials, animations |
| `preview.png` and more | pictures |
| `hero.json`, `hero.webp`, `hero_closeup.webp` | only for assets with a [hero version](Hero-models): its sizes, a picture, and a comparison |

Units are metres, the front faces +Z, and the origin is on the ground in the middle. Heads and hair are the exception: their origin is the head bone, so hair attaches to a head at zero offset.

## Godot

This is the engine we test with (4.8). Copy the folder into your project. Godot makes its own simplified meshes on import, so one GLB is enough for most scenes. To switch to the modelled LODs instead:

```gdscript
extends Node3D

const PATH := "res://assets/vehicles/bakso_cart/bakso_cart"
# file ending, visible from (m), visible to (m)
const STEPS := [["", 0.0, 12.0], ["_lod1", 12.0, 35.0], ["_lod2", 35.0, 150.0]]

func _ready() -> void:
	for step in STEPS:
		var model: Node3D = load(PATH + step[0] + ".glb").instantiate()
		add_child(model)
		for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D"):
			mesh.visibility_range_begin = step[1]
			mesh.visibility_range_end = step[2]
```

Characters come with `idle`, `walk`, `run`, and `talk`, and faces with 18 expressions:

```gdscript
var rider: Node3D = load("res://assets/characters/ojol_rider/ojol_rider.glb").instantiate()
add_child(rider)

var player: AnimationPlayer = rider.find_children("*", "AnimationPlayer")[0]
player.get_animation("walk").loop_mode = Animation.LOOP_LINEAR
player.play("walk")

for mesh: MeshInstance3D in rider.find_children("*", "MeshInstance3D"):
	var smile := mesh.find_blend_shape_by_name("smile")
	if smile >= 0:
		mesh.set_blend_shape_value(smile, 1.0)
```

The walking speed that matches the feet is in `info.json` under `speed_m_per_s`.

## Blender

**File > Import > glTF 2.0**, or open the `.blend` where there is one. The front of the asset then faces -Y.

## three.js

The [gallery]({{gallery}}) is built with three.js and loads these files as they are. Its [viewer.js]({{hub}}/blob/main/site/viewer.js) is a short, complete example with shadows, animations, expressions, and cleaning up. For a whole game, read the source of [Keburu Dingin]({{hub}}/tree/main/site/play): it draws a town with instanced meshes, sits a character on a motorbike, and loads small copies of the models.

## Unity and Unreal

These should work through [glTFast](https://docs.unity3d.com/Packages/com.unity.cloud.gltfast@latest) and Unreal's own glTF importer, but nobody has reported a test yet.

> [!NOTE]
> Got one running in Unity or Unreal? [Tell us how it went]({{hub}}/discussions/new?category=show-and-tell), and we will put your steps here with your name.

## Change the colours

Open an asset in the [gallery]({{gallery}}) and look under **Colours**. Each swatch stands for one colour of the model. Press a part of the model to find the swatch for it. **Shuffle** turns all colours by the same amount, so that they still go together.

- The new colours are in the file that you download, at every level of detail.
- Lettering, dust, and scratches stay, because only the colour in the picture moves.
- The address in your browser keeps the colours. Whoever opens that link sees the same model.
- A hero version downloads with 2K textures. For 8K, 4K, or 1K, get the original file first, then press **Paint a downloaded 8K or 4K file** and choose it.

Your browser paints the file, so nothing is uploaded.

## Mix models into one scene

The [scene mixer]({{gallery}}/mix.html) puts several models into one file. Open it directly, or press **Mix with other models** next to an asset in the gallery.

- Press a picture to add that model. **Goes with** lists what has a place on the one you chose: people for the seats of an angkot, a becak, or a chair, a helmet and a jacket for a rider, a box for the motorcycle, hair for a head.
- Drag a model to move it. Pull the yellow dot on its ring to turn it. Small things stay on top of a table, and move with it.
- With the keyboard: arrows move, Q and E turn, Page Up and Page Down lift, Delete removes, and Ctrl or Cmd with Z goes back.
- **Take it apart** swaps a model for its [spare parts](Parts), and **Lay the parts out** spreads them on the floor.
- **Copy the link** keeps the whole scene in the address, with the places and the colours.
- **Download the scene** makes one GLB. Every model is an object with its own name, so you can still take the scene apart in Blender or Godot. People who stand keep their motions, and people who sit keep their pose. A hero comes with 2K textures.
- **Copy the credit line** gives you one line that names everything in the scene.

## For close-ups

Some assets also have a [hero version](Hero-models): the same thing with rounder shapes and its own textures in 8K, 4K, 2K, or 1K. The files are on two releases, [hero]({{hub}}/releases/tag/hero) and [hero-2]({{hub}}/releases/tag/hero-2), not in the folders, because they are large. The `hero.json` in the folder of an asset names its release.

## In black and white

Every asset also comes in shades of grey, with the same shapes, levels of detail, animations, glass, and lamps. Turn on **Black and white** in the [gallery]({{gallery}}/?mono) to see one and download it, or take a [whole category]({{hub}}/releases/tag/monochrome). The files have the same names as the ones in colour, so a grey set can take their place.

To make them yourself, for example from an asset you are working on, you need Python with Pillow and numpy, but no Blender. The copies land in `dist/monochrome/`.

```sh
python3 -m pip install pillow numpy
python3 tools/monochrome.py becak joglo
```

## Credit

CC BY 4.0 asks you to name the project. The gallery has a button that copies the line for each asset, the ZIP file from the basket brings the line for all its models, and [Licence and credit](Licence-and-credit) covers the exceptions.
