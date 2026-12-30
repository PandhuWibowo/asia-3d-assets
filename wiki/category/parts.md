Spare parts, each one an asset of its own.

They come from the same builders as the whole model, so they fit it to the millimetre. Lay them out on a workbench, hang them in a repair shop, or let the player take a bike apart.

<!-- below the models -->

## Where a part belongs

A part lies on the ground the way it would if somebody put it down. `mounts` in its `info.json` says where it sits on the whole model:

```json
"mounts": [{ "on": "downhill_bike", "position": [0.0001, 0.8858, -0.2698], "rotation": [-0.1455, 0.0004, -0.0024, 0.9894] }]
```

- `position` is in metres, `rotation` is a quaternion (x, y, z, w). Both use the axes of the GLB, with Y up. three.js and Godot use the same axes. Unity and Unreal turn them on import, so convert the values there.
- Load the whole model and the part, give the part these two values, and it sits exactly where it was.
- A part that is there twice, such as a tyre, has two mounts. `spot` tells them apart: `front` and `rear`, or `left` and `right`.
- `inside` names the parts that already contain this one. `bike_wheel_front` comes with its tyre, rim, and brake disc.

The gallery does the same for you: open the [scene mixer]({{gallery}}/mix.html), add the bike, and press **Take it apart**.

## Angkot and buses

- `angkot_wheel` has the size of the wheels of the [angkot]({{hub}}/wiki/Vehicles), so it can replace any of them. `bus_wheel_front` and `bus_wheel_rear` do the same for both buses.
- Tyre, rim, and nuts are separate objects. Take the nuts off, then the tyre with its rim, and you have a flat tyre scene.
- `angkot_tyre` and `bus_tyre` are the tyres alone, hollow inside. Stack them in front of a tyre repair shop.
- The outside of a wheel looks to +Z. A mount on the right side of the vehicle turns it around.
- The tyre makes are invented.

## Downhill bike

- The bike itself is under [Vehicles]({{hub}}/wiki/Vehicles). Its hero version has the same parts with 8K textures.
- What moves is a separate object: `lowers` slides in `bike_fork`, `swingarm` and `link` turn in `bike_frame`, `tyre` and `rim` come off the wheels.
- Hoses and cables keep the shape that they have on the bike.
- All brand names are invented.
