# Asia 3D Assets

Game-ready 3D assets of everyday life in Asia, starting with Indonesia: ojol (motorbike taxi) riders, motorbikes, a luxury van, a farmer, and a shopkeeper. See everything in the [catalogue](CATALOG.md).

![Ojol rider](assets/characters/ojol_rider/preview.png)

- GLB files with PBR materials. Loading is tested in Godot 4.8; other tools that read glTF, such as Blender, Unity (with glTFast), and Unreal, should work but are untested.
- Units are metres, assets face +Z, and the origin sits on the ground at the centre. The helmet's origin is at the chin line, so it is easy to place on a head.
- Vehicles have separate wheels, and the motorbikes have separate steering.
- Characters are rigged, with walk, run, idle, and talk animations plus facial expressions. The rider also has a seated riding pose.
- Vehicles and gear include lighter `_lod1` and `_lod2` versions. Jackets include `_lod1`.

## Layout

```
assets/
  vehicles/       motorbikes and a van
  characters/     rigged people
  clothing/       jackets, on the same skeleton as the ojol rider
  gear/           helmet and delivery bag
  catalog.json    machine-readable list of every asset
tools/            Blender scripts that build the assets
```

Each asset folder holds the `.glb` files, preview images, and an `info.json`. "Ojol" is the Indonesian word for app-based motorbike taxis.

## Swapping jackets

Use `ojol_rider_no_jacket.glb` (rider without a jacket) and attach any `ojol_jacket_*` mesh to its skeleton. The bone names match. In Godot, move the jacket's `MeshInstance3D` under the rider's `Skeleton3D`.

## Rebuilding

Requires Blender 5.3.

```
tools/build.sh underbone_motorcycle                       # one asset
LOGO=/path/logo.png tools/build.sh ojol_jacket_chevron    # jacket with your own logo
```

Characters also need the raw Rocketbox and BVH files, passed as `SOURCES=/path`. Only use a logo you have the right to use.

## Brands

Shapes and colours follow styles that are common on Indonesian streets. The assets carry no company logos or brand names, the number plates are made up, and the project is not affiliated with any company.

## License

A license for the original work in this repository has not been chosen yet. Parts derived from Microsoft Rocketbox are under the MIT license. See [CREDITS.md](CREDITS.md) for sources.
