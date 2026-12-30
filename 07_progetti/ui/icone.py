"""Fotografa gli oggetti veri su fondo trasparente, per la schermata della macchinetta.
blender -b -P icone.py            (scrive in icone/<oggetto>.png, 512 x 512)"""
import bpy, math, sys
from mathutils import Vector
from pathlib import Path
QUI = Path(__file__).resolve().parent; BL = QUI.parent / "blender"; FUORI = QUI / "icone"; FUORI.mkdir(exist_ok=True)
# oggetto: da che parte lo si guarda (gradi attorno, in alto) e quanto si gira sullo schermo
CHI = {"cannuccia": (25, 12, 30), "pinzette": (20, 15, 35), "coltellino": (15, 12, 35), "pettine": (0, 12, 25), "nastro": (35, 20, 0), "pinza": (20, 15, 35), "sega": (0, 8, 25), "rullo": (30, 15, 25), "rasoio": (25, 15, 30), "epilatore": (25, 12, 15), "decespugliatore": (35, 15, 0), "motosega": (30, 15, 0), "aspiraspine": (30, 15, 0), "borraccia": (15, 12, 0), "sacchetto": (15, 12, 0), "setaccio": (10, 12, 35), "rastrello": (20, 15, 35)}
def foto(n, giro, alto, storto):
    f = sorted((BL / n).glob("*_gioco.blend")) or sorted((BL / n).glob("*.blend")); bpy.ops.wm.open_mainfile(filepath=str(f[-1])); s = bpy.context.scene
    pezzi = [o for o in s.objects if o.type == "MESH" and o.name.startswith("SM_")] or [o for o in s.objects if o.type == "MESH" and not o.hide_render]
    for o in s.objects: o.hide_render = o not in pezzi
    for o in pezzi: o.hide_viewport = False
    bpy.context.view_layer.update(); P = [o.matrix_world @ Vector(c) for o in pezzi for c in o.bound_box]; mn = Vector(map(min, zip(*P))); mx = Vector(map(max, zip(*P))); c = (mn + mx) / 2; r = (mx - mn).length / 2; d = mx - mn
    # si guarda la faccia piu' larga: di fronte se e' largo in X, di fianco se e' largo in Y
    base = -90 if d.x >= d.y else 0; a, b = math.radians(base + giro), math.radians(alto); v = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
    cam = bpy.data.objects.new("Foto", bpy.data.cameras.new("Foto")); s.collection.objects.link(cam); cam.data.type = "ORTHO"; cam.location = c + v * r * 6; q = (-v).to_track_quat("-Z", "Y"); cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = q @ Vector((0, 0, 1)).rotation_difference(Vector((0, 0, 1))); cam.rotation_quaternion = q; cam.rotation_mode = "XYZ"; cam.rotation_euler.rotate_axis("Z", math.radians(storto)); cam.data.clip_end = r * 20; cam.data.clip_start = r * .01
    bpy.context.view_layer.update(); I = cam.matrix_world.inverted(); L = [I @ p for p in P]; x0, x1 = min(p.x for p in L), max(p.x for p in L); y0, y1 = min(p.y for p in L), max(p.y for p in L); cam.location += cam.matrix_world.to_3x3() @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0)); cam.data.ortho_scale = max(x1 - x0, y1 - y0) * 1.04; s.camera = cam
    for nome, forza, colore, giu in (("Sole", 4.2, (1, .93, .82), (.5, .7, -.9)), ("Cielo", 1.3, (.62, .78, 1), (-.8, .4, -.2)), ("Bordo", 2.0, (1, .8, .6), (.3, -1, -.3))):
        l = bpy.data.objects.new(nome, bpy.data.lights.new(nome, "SUN")); l.data.energy = forza; l.data.color = colore; l.data.angle = .15; s.collection.objects.link(l); w = cam.matrix_world.to_3x3() @ Vector((giu[0], -giu[1], giu[2])); l.rotation_mode = "QUATERNION"; l.rotation_quaternion = w.to_track_quat("-Z", "Y")
    w = bpy.data.worlds.new("Foto"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .8, .9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55; s.world = w
    s.render.engine = "BLENDER_EEVEE"; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = 512; s.render.resolution_percentage = 100; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"; s.view_settings.view_transform = "AgX"; s.use_nodes = False if hasattr(s, "use_nodes") else None; s.render.use_compositing = False; s.eevee.taa_render_samples = 32
    s.render.filepath = str(FUORI / f"{n}.png"); bpy.ops.render.render(write_still=True); print("FOTO", n, len(pezzi), [round(x * 100, 1) for x in d])
solo = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else CHI
for n in solo:
    try: foto(n, *CHI[n])
    except Exception as e: print("ERRORE", n, repr(e))
