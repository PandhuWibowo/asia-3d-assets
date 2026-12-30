Jackets for the ojol rider, and single things that the people of this pack wear.

## Jackets

They use the same skeleton as the ojol rider. Load `ojol_rider_no_jacket.glb` and move the jacket under its skeleton. The bone names match. In Godot, move the jacket's `MeshInstance3D` under the rider's `Skeleton3D`.

To print your own logo on one, build it with `LOGO=/path/logo.png tools/build.sh ojol_jacket_chevron`. Only use a logo you have the right to use.

## Shoes

Every pair is two objects, `left` and `right`, with a lining and an insole, so they can stand empty in a hallway or a shop. `rubber_sandals` are two objects as well, for the step in front of a house. They have no skeleton.

## Hats

`peaked_cap`, `beret`, and `songkok` lie on the ground the way a hat lies on a table, and they are lined, so they can lie upside down too. They fit a head of the people in this pack. The badges are invented and belong to no real service.

## Belts and staff cards

The belts are buckled and stand on their edge, 32 cm wide and 24 cm deep. That is the waist of the average man of this pack. The staff cards lie on a table with their ribbon. Every name, office, and badge on them is invented.

## Badges and shoulder straps

`uniform_badges` is a set of what is pinned or sewn on a uniform: a name plate, a pin, a sleeve badge, two shoulder straps with two bars, and four spare buttons. Each is an object of its own. Lay them on a table, or fix single ones to a jacket.
