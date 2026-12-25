"""Furnished office, 8 x 6 m."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from rooms import *
clear_scene()
export_scenery("office_room", office_room, dict(category="interiors", title="Office room"), ((32, 34), (-32, 40)), 1.25, True, exposure=1.1, one_sided=("wall_paint", "ceiling_white", "lamp_panel", "sky_glow", "skirting", "door_oak"))
cam = bpy.context.scene.camera; cam.data.lens = 21; bpy.context.scene.view_settings.exposure = .9  # photos from the inside
for i, (at, to) in enumerate((((3.7, -2.75, 1.75), (-1.6, 1.0, .85)), ((-3.75, 2.2, 1.9), (2.4, -.8, .7))), 2):
    cam.location = at; cam.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.render.filepath = f"{sys_assets()}/interiors/office_room/preview_{i}.png"; bpy.ops.render.render(write_still=True)
