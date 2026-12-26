Every landmark stores where it stands and which way its front faces, so you can put it on a map at the right spot. Click a point to see its name and height.

{{map}}

{{places}}

The bearing is the compass direction that the front (+Z) of the model looks towards: 0° is north, 90° is east. In a scene where -Z is north and +X is east, turn the model like this:

```gdscript
model.rotation.y = PI - deg_to_rad(heading_deg)
```

Outlines and positions come from [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors. Heights come from published figures or are measured from photos; the [Landmarks]({{hub}}/wiki/Landmarks) page says which are estimates.
