"""The copy of a hero model that the gallery and the game show: the same look with fewer triangles (lighter.py) in Draco, and textures up to 2K in WebP.
    blender -b --factory-startup -P tools/hero/web.py -- angkot_hero_2k.glb angkot_hero_web.glb"""
import bpy, os, sys, tempfile; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thin
from lighter import lighten
source, target = sys.argv[sys.argv.index("--") + 1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True)
with tempfile.TemporaryDirectory() as t: lean = os.path.join(t, "lean.glb"); print("HERO triangles", *lighten(source, lean, 20000, say=None), flush=True); bpy.ops.import_scene.gltf(filepath=lean)
bpy.ops.export_scene.gltf(filepath=target, export_format="GLB", export_yup=True, export_animations=False, export_vertex_color="ACTIVE" if any(m.color_attributes for m in bpy.data.meshes) else "NONE", export_image_format="WEBP", export_image_quality=84, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=15, export_draco_normal_quantization=10, export_draco_texcoord_quantization=14)
thin.through(target); print("HERO web copy", f"{os.path.getsize(target) / 1e6:.1f} MB", flush=True)
