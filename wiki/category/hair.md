Hairstyles that fit the heads.

Attach them to a [head]({{hub}}/wiki/Heads) at zero offset. To recolour, change the base colour factor of the `hair` material.

<!-- below the models -->

## Notes

- Eleven hairstyles. The six men's styles fit every `head_man_*` and the five women's styles fit every `head_woman_*`.
- Heads and hair share one origin (the head bone), so parent the hair to the head at zero offset. On a rigged head, use the `head` bone.
- Long styles hang straight down. On a full body, expect to adjust them around the shoulders.
- The hero versions are grown again hair by hair: they leave the scalp the way they are combed, fall, lie on the head and the shoulders, and are cut along a line. Locks are narrow strips with a picture of single hairs, and thousands of hairs have a shape of their own. Origin, heads, and the way to recolour them are the same. [`tools/lib/hairstyles.py`]({{hub}}/blob/main/tools/lib/hairstyles.py) holds the cuts.
- Each style has a `_lod1`.
