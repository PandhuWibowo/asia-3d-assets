"""Leaves let a part of the light through: seen against the sun they glow yellow and green. So does cropped grey hair. A GLB file says so with the extension KHR_materials_diffuse_transmission.
Programs that do not know it show the leaf as before. Blender is one of them, so it loses the note on the way through (web.py writes it again), and photo.py asks this file for a leaf that does the same.
    python3 tools/hero/thin.py rice_growing_hero_4k.glb ...      notes it in finished files"""
import json, os, re, struct, sys
NAME = "KHR_materials_diffuse_transmission"
SOFT = "subsurface_mm"
KINDS = (r"^scalp_hair_pale", .5, (1., 1., 1.)), (r"^dry_leaf", .25, (1., .86, .55)), (r"^(leaf_|green_leaf|weed_leaf|hedge_leaf|grass_blade|panicle|rice_(blade|green|ripe|growing|seedling))", .4, (1., 1., .42))  # name of the material, share of the light that goes through, and what the leaf takes out of it on the way
def share(material):
    """(share, colour) for a leaf that has a picture and one face for both sides, None for everything else. The leaves of the trees have two faces that are lit alike: they look right without this, and wrong with it."""
    if material.get("doubleSided") and "baseColorTexture" in material.get("pbrMetallicRoughness", {}): return next(((f, c) for k, f, c in KINDS if re.match(k, material.get("name", ""))), None)
def note(j):
    """Writes it into the JSON part of a GLB file. Gives the names of the leaves."""
    names = []
    for m in j.get("materials", []):
        if not (k := share(m)): continue
        m.setdefault("extensions", {})[NAME] = dict(diffuseTransmissionFactor=k[0], diffuseTransmissionColorFactor=list(k[1]), diffuseTransmissionColorTexture=dict(m["pbrMetallicRoughness"]["baseColorTexture"])); names.append(m["name"])
    if names: j["extensionsUsed"] = sorted({*j.get("extensionsUsed", []), NAME})
    return names
def read(path):
    with open(path, "rb") as f: return json.loads(f.read(4 + struct.unpack("<I", f.read(16)[12:])[0])[4:])
def through(path):
    """Notes it in a finished file. Shapes and pictures stay as they are."""
    with open(path, "rb") as f: head = f.read(20); long = struct.unpack("<I", head[12:16])[0]; j = json.loads(f.read(long)); names = note(j); rest = f.read() if names else b""
    if names:
        t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); new = f"{path}.new"
        with open(new, "wb") as f: f.write(struct.pack("<4sIIII", b"glTF", 2, 20 + len(t) + len(rest), len(t), 0x4E4F534A) + t + rest)
        os.replace(new, path)
    return names
def glow(path, materials):
    """Lets the leaves and the skin of a file that Blender has just opened do what the file says. materials = those that came with it."""
    soft(path, materials); asked = {m["name"]: m["extensions"][NAME] for m in read(path).get("materials", []) if NAME in m.get("extensions", {})}
    for m in materials:
        x = asked.get(re.sub(r"\.\d{3}$", "", m.name))
        if not x: continue
        N, link = m.node_tree.nodes, m.node_tree.links.new; b, o = (next(n for n in N if n.type == t) for t in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL")); tint, back, mix, hole, cut = (N.new(f"ShaderNode{t}") for t in ("Mix", "BsdfTranslucent", "MixShader", "BsdfTransparent", "MixShader"))
        tint.data_type, tint.blend_type, tint.inputs[0].default_value, tint.inputs[7].default_value = "RGBA", "MULTIPLY", 1., (*x["diffuseTransmissionColorFactor"], 1.); link(b.inputs["Base Color"].links[0].from_socket, tint.inputs[6]); link(tint.outputs[2], back.inputs[0])
        if b.inputs["Normal"].links: link(b.inputs["Normal"].links[0].from_socket, back.inputs["Normal"])
        behind = back.outputs[0]
        if b.inputs["Alpha"].links: link(b.inputs["Alpha"].links[0].from_socket, cut.inputs[0]); link(hole.outputs[0], cut.inputs[1]); link(behind, cut.inputs[2]); behind = cut.outputs[0]
        mix.inputs[0].default_value = x["diffuseTransmissionFactor"]; link(b.outputs[0], mix.inputs[1]); link(behind, mix.inputs[2]); link(mix.outputs[0], o.inputs[0])
def soft(path, materials):
    """Skin lets light in and gives it back a few millimetres further on. There is no standard note for it in GLB files, so tools/lib/person.py writes the distances for red, green, and blue into the extras of the material."""
    asked = {m["name"]: m["extras"][SOFT] for m in read(path).get("materials", []) if SOFT in (m.get("extras") or {})}
    for m in materials:
        x = asked.get(re.sub(r"\.\d{3}$", "", m.name))
        if x: b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Subsurface Weight"].default_value, b.inputs["Subsurface Radius"].default_value, b.inputs["Subsurface Scale"].default_value = 1., [v / max(x) for v in x], max(x) / 1000
if __name__ == "__main__":
    for p in sys.argv[1:]: print(p, *through(p) or ["has no leaves"])
