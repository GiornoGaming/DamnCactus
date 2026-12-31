"""Le figurine per la barra dei cinque posti: il modello del gioco, messo in diagonale, su fondo trasparente. 256 px in 03_texture/interfaccia/T_Icona_<nome>.png
blender -b <oggetto>_gioco.blend --python icone.py -- <nome> <gradi di lato> [quanto si inclina, 38]"""
import bpy, sys, os
from mathutils import Vector as V, Matrix
from math import radians
_a = sys.argv[sys.argv.index('--') + 1:]; nome, lato, giu = _a[0], float(_a[1]), float(_a[2]) if len(_a) > 2 else 38; QUI = os.path.dirname(os.path.abspath(__file__)); FUORI = os.path.abspath(f'{QUI}/../../../03_texture/interfaccia'); os.makedirs(FUORI, exist_ok=True)
sc = bpy.context.scene; M = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]; print('OGGETTI', [o.name for o in M])
for o in bpy.data.objects:
    if o.type in ('LIGHT', 'CAMERA'): o.hide_render = True
bpy.context.view_layer.update(); P = [o.matrix_world @ V(c) for o in M for c in o.bound_box]; cen = sum(P, V()) / len(P)
R = Matrix.Rotation(radians(giu), 4, 'Y') @ Matrix.Rotation(radians(lato), 4, 'Z'); W = {o: o.matrix_world.copy() for o in M}
for o in M:
    if o.parent not in M: o.matrix_world = R @ Matrix.Translation(-cen) @ W[o]
bpy.context.view_layer.update(); P = [o.matrix_world @ V(c) for o in M for c in o.bound_box]; g = max(max(p[i] for p in P) - min(p[i] for p in P) for i in (0, 2)); c0 = V([(max(p[i] for p in P) + min(p[i] for p in P)) / 2 for i in range(3)])
c = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = g * 1.06; c.data.clip_start = .001; c.location = c0 + V((0, -2, 0)); c.rotation_euler = (radians(90), 0, 0)
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes.get('Background'); b.inputs[0].default_value = (1, .93, .84, 1); b.inputs[1].default_value = .9
for d, e in (((-1, -1, 1.2), 3.5), ((1.2, -.6, .4), 1.6)):
    l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'SUN')); l.data.energy = e; l.data.angle = .3; sc.collection.objects.link(l); l.rotation_euler = V(d).to_track_quat('Z', 'Y').to_euler()
sc.render.engine = [x.identifier for x in sc.render.bl_rna.properties['engine'].enum_items if 'EEVEE' in x.identifier][0]; sc.render.film_transparent = True; sc.render.use_stamp_filename = False; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 256; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = f'{FUORI}/T_Icona_{nome}.png'; bpy.ops.render.render(write_still=True)
