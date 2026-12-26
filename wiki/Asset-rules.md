These rules make sure that a bakso cart from one person fits next to a bus from another.

## Checked automatically

`tools/site/check.py` tests these on every pull request. An error has to be fixed before the merge, a note is only a hint.

| Rule | Result if not |
|---|---|
| The folder is `assets/<category>/<name>`, with a name in `lower_case` | error |
| `<name>.glb`, `info.json`, and `preview.png` are there | error |
| `name` and `category` in `info.json` match the folder, and there is a `title` | error |
| `triangles` in `info.json` match the GLB | error |
| All pictures are inside the GLB, with no links to other files | error |
| No file is larger than 50 MB | error |
| `_lod1` is not heavier than the full model, and `_lod2` not heavier than `_lod1` | error |
| `size_m` matches the GLB, to within 5% | note |
| The model stands on y = 0 | note |
| There are two lighter versions | note |

## Please keep to these as well

**Real size.** One unit is one metre. If you do not know a dimension, measure it against something in the photo and say in the pull request that it is an estimate.

**Facing +Z.** The side people look at faces +Z in the GLB, which is -Y in Blender. Vehicles drive towards +Z.

**Parts that move are separate.** Wheels, steering, and doors are objects of their own, with the origin on their axis.

**Your own work, or free to share.** Assets are published under CC BY 4.0 and scripts under MIT, so everything inside has to allow that. CC0 textures from [Poly Haven](https://polyhaven.com) are fine. Name any source in the pull request.

**No logos, no real faces.** Invent the brand on the packet and the text on the sign. Characters are nobody in particular.

**Statues and recent buildings.** A design can be protected even when it stands on a public square. Name the artist or architect in your pull request, so we can check before publishing.

## How heavy may it be?

There is no limit, but this is what the pack looks like today. The numbers are medians.

{{budget}}

<details>
<summary>All assets, from the lightest to the heaviest</summary>

{{every}}

</details>
