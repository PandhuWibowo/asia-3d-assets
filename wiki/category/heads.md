Faces with a neck, expressions, and a buzz-cut scalp.

The origin is the head bone. None of them is a real person; the faces are blends.

<!-- below the models -->

## Notes

![Eight heads with different hairstyles]({{raw}}/docs/heads.png)

- Nine heads: five men and four women with Southeast Asian, East Asian, and South Asian features, from their 20s to their 70s. The labels describe the look of one character, not a whole population.
- The people are fictional. Each face is a blend of several Microsoft Rocketbox faces, reshaped afterwards. No photo of a real person was copied.
- The hero versions have a face shape of their own with real lids, ears, teeth, and tongue ([ICT-FaceKit](https://github.com/USC-ICT/ICT-FaceKit), MIT), and each belongs to a new invented person of the same sex, age, and region as the normal head of that name. Skin, wrinkles, and irises are painted by a script, and lashes, brows, stubble, and the fine down on the cheeks are single hairs. Bones, origin, and the 18 expressions are the same, so a hero can replace the normal head.
- Heads and hair share one origin (the head bone), so parent the hair to the head at zero offset. On a rigged head, use the `head` bone.
- Heads have 18 expressions and visemes as morph targets; `_lod1` keeps four of them.

### The head in parts

- `head_man_05_parts` is the old man's head cut into 22 parts: nose, mouth, teeth, forehead, jaw, neck, scalp, hair, moustache, and beard, and a left and a right cheek, ear, eyelid, eyeball, eyebrow, and set of lashes. The clip `take_apart` moves them away from each other and back.
- Every part is also a file of its own in `parts/`. The skin parts have a back side and an edge, so they are solid pieces. Each file remembers where its part belongs: load all of them at the same spot and you have the head again.
- `head_man_05` is the same head as one figure for a game, with the 18 expressions of the other heads. Hair, moustache, beard, eyebrows, and eyes are separate objects, so you can hide the beard or swap the hair for any male hairstyle.
- He is an invented person. [`tools/heads/head_parts.py`]({{hub}}/blob/main/tools/heads/head_parts.py) holds the outlines of the cuts.
