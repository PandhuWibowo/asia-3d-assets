Jackets for the ojol rider, and single things that the people of this pack wear.

## Jackets

They use the same skeleton as the ojol rider. Load `ojol_rider_no_jacket.glb` and move the jacket under its skeleton. The bone names match. In Godot, move the jacket's `MeshInstance3D` under the rider's `Skeleton3D`.

To print your own logo on one, build it with `LOGO=/path/logo.png tools/build.sh ojol_jacket_chevron`. Only use a logo you have the right to use.

## Shoes

Every pair is two objects, `left` and `right`, with a lining and an insole, so they can stand empty in a hallway or a shop. They have no skeleton.
