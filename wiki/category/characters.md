Rigged people in everyday, traditional, and work clothes.

All of them share one skeleton and come with `idle`, `walk`, `run`, and `talk`; the ojol rider can also `sit`. Expressions and mouth shapes are blend shapes. The [gallery]({{gallery}}/#ojol_rider) plays them all. To change jackets, load `ojol_rider_no_jacket.glb` and attach any [jacket]({{hub}}/wiki/Clothing) to its skeleton.

<!-- below the models -->

## Traditional clothing and uniforms

![Characters in traditional clothing from Riau, North Sumatra, West Sumatra, Java, and Bali]({{raw}}/docs/traditional.png)

| Region | Characters | What they wear |
|---|---|---|
| Riau and the Malay coast | `melayu_man` | teluk belanga shirt, songket samping around the hips, songkok |
| North Sumatra, Batak Toba | `batak_toba_man`, `batak_toba_woman` | ulos over the shoulder, pointed cap or gold headband |
| North Sumatra, Simalungun | `simalungun_man`, `simalungun_woman` | hiou cloth, gotong cap (men), bulang headcloth (women) |
| West Sumatra, Minangkabau | `minang_man`, `minang_woman` | embroidered jacket and saluak, suntiang bridal crown |
| Yogyakarta and Central Java | `javanese_man`, `javanese_woman` | blangkon, parang batik, keris, kebaya with hair bun |
| Bali | `balinese_man`, `balinese_woman` | udeng, poleng cloth, kebaya with gold flower crown |
| Javanese villages | `villager_man`, `villager_woman` | striped lurik shirt, checked sarong, plain kebaya, carrying cloth |

Work uniforms: `civil_servant_man`, `civil_servant_woman`, `soldier`, `police_officer`, `tax_officer`, `doctor`, and `pilot`.

![Villagers and work uniforms]({{raw}}/docs/work.png)

- These are simplified game versions. Real traditional dress has many local variants and rules about who wears what and when, so ask people from the region before using them for teaching or ceremony. Corrections are welcome.
- All motifs are drawn by [`tools/characters/fabrics.py`]({{hub}}/blob/main/tools/characters/fabrics.py); none is a copy of a particular cloth.
- The uniforms only suggest a profession. Badges, ranks, name tags, and the camouflage print are invented, and none belongs to a real institution.
- Cloths, hats, crowns, and jewellery are separate meshes on the character's skeleton, so you can hide or recolour them.
- The legs under a wrapped cloth are partly removed, so do not hide the cloth on those characters. The cloth follows the legs; on long steps its pattern stretches between them, so walking looks better than running.
