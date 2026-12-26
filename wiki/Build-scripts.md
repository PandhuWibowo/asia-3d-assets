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

## How this wiki and the gallery are made

`tools/site/build.py` reads every `info.json` and the pages in [`wiki/`]({{hub}}/tree/main/wiki), and writes this wiki and the [gallery]({{gallery}}). GitHub Actions runs it after each merge. To see your change before that:

```sh
python3 tools/site/build.py /tmp/site
python3 -m http.server -d /tmp/site/gallery
```

The game at [{{gallery}}/play/]({{gallery}}/play/) lives in `site/play`. Its models are light copies that `tools/site/play.py` makes during the build. `site/play/models.json` names each model, its level of detail, its texture size, and the motions to keep; normal maps, facial expressions, and all other motions are left out. The people in the streets and the other motorcycles are lighter still: `tools/site/light.py` makes them in Blender, and the results are in `site/play/light`.

The black and white set comes from `tools/monochrome.py`. After a merge that changes a model, GitHub Actions runs it and uploads the new ZIPs to the [release]({{hub}}/releases/tag/monochrome).

`tools/site/build.py` needs `cwebp` (`brew install webp` or `apt install webp`) and lists only the asset folders you have.
