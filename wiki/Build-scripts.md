Most assets here are Python scripts that Blender runs without a window. That keeps them easy to change: a different width or colour is one number, and all three levels of detail follow.

```mermaid
flowchart LR
    S["tools/category/name.py"] --> B["Blender, no window"]
    L["tools/lib helpers"] --> B
    T["tools/textures"] --> B
    B --> G["GLB and two LODs"]
    B --> P["preview pictures"]
    B --> I["info.json"]
    I --> W["gallery and wiki"]
    P --> W
    G --> W
```

## Commands

```sh
tools/build.sh wooden_crate             # rebuild one asset
FAST=1 tools/build.sh wooden_crate      # small pictures and no LODs, for quick tries
CPU=1 tools/build.sh monas              # render the pictures without the GPU
LABEL=/path/label.png tools/build.sh tea_bottle     # your own picture on a product
```

You need [Blender 5.3](https://www.blender.org/download/). If `blender` is not on your path, set `BLENDER=/path/to/blender`. Characters and heads also need the original Rocketbox and motion files, see [CREDITS.md]({{hub}}/blob/main/CREDITS.md).

## Helpers

Each asset script is short because the work sits in `tools/lib`. Start from the module that is closest to what you are making.

{{helpers}}

## Hero models and the render farm

`tools/hero` makes the [hero versions](Hero-models) with textures up to 8K:

```sh
python3 tools/hero/hero.py angkot --size 2048 --out dist/hero     # on your computer
gh workflow run hero.yml -f assets="angkot"                       # in 8K on GitHub Actions
gh workflow run hero.yml -f only_look=true -f assets="angkot"     # only two pictures, after a few minutes
```

The last one is for tuning: `tools/hero/recipes.py` holds the scratches, dust, and grain of every material, and the pictures show a change without the hour that a bake takes.

`tools/farm` renders large pictures on a few small servers at once, see its [README]({{hub}}/blob/main/tools/farm/README.md).

## How this wiki and the gallery are made

`tools/site/build.py` reads every `info.json` and the pages in [`wiki/`]({{hub}}/tree/main/wiki), and writes this wiki and the [gallery]({{gallery}}). GitHub Actions runs it after each merge. To see your change before that:

```sh
python3 tools/site/build.py /tmp/site
python3 -m http.server -d /tmp/site/gallery
```

The game at [{{gallery}}/play/]({{gallery}}/play/) lives in `site/play`. Its models are light copies that `tools/site/play.py` makes during the build. `site/play/models.json` names each model, its level of detail, its texture size, and the motions to keep; normal maps, facial expressions, and all other motions are left out. The people in the streets and the other motorcycles are lighter still: `tools/site/light.py` makes them in Blender, and the results are in `site/play/light`.

The black and white set comes from `tools/monochrome.py`. After a merge that changes a model, GitHub Actions runs it and uploads the new ZIPs to the [release]({{hub}}/releases/tag/monochrome).

`tools/site/build.py` needs `cwebp` (`brew install webp` or `apt install webp`) and lists only the asset folders you have. The packs of the gallery are in `site/packs.json`, the games under each model come from `site/made.json`, and the order **Newest** takes its days from the Git history, so it needs a full clone.
