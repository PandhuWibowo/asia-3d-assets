## Without installing anything

Open a model in the [gallery]({{gallery}}) and press **Copy for your AI**. Paste the text into your assistant and say what you want to do with the model. The text has the address and weight of every version, the size in metres, the separate objects, the animations, and the credit line. For several models, put them into the basket and press the same button there.

## With tools of its own

An AI assistant can also search the pack, look at the pictures, and put models into your project by itself, if it speaks MCP. That is the common way to give such a program new tools, and many code editors and chat apps have it built in.

### Connect it

You need [Node.js](https://nodejs.org) 20 or newer. Most apps keep their servers in a JSON file or show it in their settings. Add this one:

```json
{
  "mcpServers": {
    "asia-3d-assets": {
      "command": "npx",
      "args": ["-y", "{{gallery}}/mcp.tgz"],
      "env": { "ASIA_3D_FOLDER": "/full/path/to/your/project" }
    }
  }
}
```

Models are only saved inside the folder in `ASIA_3D_FOLDER`. If your app starts its servers in the folder of your project, you can leave that line out.

There is nothing to sign up for. The server reads the catalog from this repository, so new models show up without an update.

### Then ask for what you need

- "Find a food cart for a night market with fewer than 5,000 triangles."
- "Show me the joglo and the kampung house. Which one is lighter?"
- "Put the angkot, two trees, and the plastic stool into my project, in the light versions."
- "Cari gerobak buat pasar malam." The search knows common Indonesian words too.

### The tools

| Tool | What it does |
|---|---|
| `search_assets` | finds models by words, category, weight, or whether they have a [hero version](Hero-models) |
| `list_categories` | counts the models in each category |
| `get_asset` | gives the size in metres, the parts, every version with its weight and address, and the credit line |
| `show_asset` | returns a picture |
| `download_asset` | saves one version as a GLB file in your project |

A download comes with the line for your credits, the same one that the button in the [gallery]({{gallery}}) copies.

### What it can and cannot do

- It reads only this repository, its releases, and the gallery. It sends nothing about you or your project.
- It writes only inside the folder above. A file of yours with the same name stays, unless the assistant is told to replace it.
- It is one file without dependencies: [server.mjs]({{hub}}/blob/main/tools/mcp/server.mjs). You can also save that file and start it with `node server.mjs` in place of `npx`.

> [!NOTE]
> Something does not work in your app? [Tell us which one]({{hub}}/issues/new).
