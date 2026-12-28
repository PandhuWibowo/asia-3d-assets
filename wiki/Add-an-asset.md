You can model by hand in any program or write a build script. Both end in the same folder, and both are welcome.

```mermaid
flowchart LR
    A[Pick an idea] --> B[Get a light copy]
    B --> C[Model by hand]
    B --> D[Write a script]
    C --> E[Run the check]
    D --> E
    E --> F[Open a pull request]
    F --> G[Gallery and wiki<br>update themselves]
    G ~~~ H["room for the buttons"]
    style H fill:none,stroke:none,color:transparent
```

## 1. Pick an idea

Take one from the [wanted list](Wanted) or bring your own. Real buildings and statues from the last hundred years or so are often protected, so read [Building rights](Building-rights) before you start on one. If it is a big one, [open an asset issue]({{hub}}/issues/new?template=asset.yml) first, so nobody else starts on the same thing.

## 2. Get a light copy

Fork the repository, then clone your fork without the 1 GB of finished models:

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/YOUR-NAME/{{folder}}.git
cd {{folder}}
git sparse-checkout set tools wiki site assets/furniture/bamboo_bench
git switch -c bamboo-bench
```

The last folder on the third line is the one you are going to make. It does not have to exist yet, and `bamboo_bench` is only the example of this page.

## 3. Make it

### By hand

Put your files in `assets/<category>/<name>/`, all lowercase with underscores:

```
assets/furniture/bamboo_bench/
  bamboo_bench.glb          required
  bamboo_bench_lod1.glb     about a third of the triangles
  bamboo_bench_lod2.glb     about a tenth
  bamboo_bench.blend        welcome, so others can change it
  info.json                 required
  preview.png               required, 1200 x 800
```

`info.json` needs these fields. `author` is your GitHub name: it puts you on the card in the gallery, on the wiki, and in the credit line that people copy.

```json
{
  "name": "bamboo_bench",
  "title": "Bamboo bench",
  "category": "furniture",
  "author": "YOUR-NAME",
  "size_m": { "length": 0.6, "width": 1.6, "height": 0.45 },
  "triangles": 5000,
  "triangles_lod1": 1700,
  "triangles_lod2": 500
}
```

In Blender, export with **+Y Up** on and the front of the model facing -Y. That gives a GLB that faces +Z.

### With a script

Blender 5.3 runs the script without opening a window and writes the GLB, both LODs, the pictures, and `info.json`. Save this as `tools/furniture/bamboo_bench.py`. It is a whole asset:

```python
{{example}}
```

Build it, quickly first and then in full:

```sh
FAST=1 blender -b --factory-startup -P tools/furniture/bamboo_bench.py -- assets
blender -b --factory-startup -P tools/furniture/bamboo_bench.py -- assets
```

Coordinates are x right, y back, z up, in metres. `m.level` is 0, 1, or 2, so the same function can leave out detail for the LODs. `m.box`, `m.tube`, and `m.lathe` do most of the work, and [Build scripts](Build-scripts) lists the helpers for walls, trees, wheels, signs, and more.

## 4. Run the check

```sh
python3 tools/site/check.py bamboo_bench
```

It needs only Python and reads your files the way the check on GitHub does. [Asset rules](Asset-rules) explains each line it prints.

If you changed scripts too, run `python3 tools/ci.py`. It checks everything that is different from `main`, code and assets. To run it before every push by itself, turn it on once:

```sh
git config core.hooksPath .githooks
```

## 5. Open a pull request

Push your branch and open the pull request. The check runs again there, and its page shows the result as a table. On your first pull request it waits until a maintainer starts it. Leave `catalog.json` and `CATALOG.md` alone; they are updated after the merge.

Once it is merged, your asset appears in the gallery and on its wiki page within a few minutes, with your name on it.

> [!TIP]
> Not a modeller? Better photos of a landmark, a test in Unity or Unreal, a wrong size, or a clumsy sentence on this wiki are all useful. Every page has an **Improve this page** link that opens the file and prepares the pull request for you.
