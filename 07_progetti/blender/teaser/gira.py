"""Gira un pezzo del film dalla scena salvata: blender [-b] teaser_v001.blend -P gira.py -- inizio fine"""
import bpy, sys
a, z = map(int, sys.argv[-2:]); s = bpy.context.scene; s.frame_start, s.frame_end = a, z
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type == 'OPTIX'
if bpy.app.background: bpy.ops.render.render(animation=True)
else: bpy.context.preferences.view.show_splash = False; bpy.app.timers.register(lambda: (bpy.ops.render.render('INVOKE_DEFAULT', animation=True), None)[1], first_interval=2)
