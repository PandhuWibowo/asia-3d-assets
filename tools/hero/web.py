"""The copy of a hero model that the gallery shows: the same shape in Draco, textures up to 2K in WebP. It is for looking, not for games.
    blender -b --factory-startup -P tools/hero/web.py -- angkot_hero_2k.glb angkot_hero_web.glb"""
import bpy, os, sys
source, target = sys.argv[sys.argv.index("--") + 1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=source)
bpy.ops.export_scene.gltf(filepath=target, export_format="GLB", export_yup=True, export_animations=False, export_vertex_color="ACTIVE" if any(m.color_attributes for m in bpy.data.meshes) else "NONE", export_image_format="WEBP", export_image_quality=84, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=15, export_draco_normal_quantization=10, export_draco_texcoord_quantization=14)
print("HERO web copy", f"{os.path.getsize(target) / 1e6:.1f} MB", flush=True)
