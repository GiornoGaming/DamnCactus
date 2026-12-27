"""Importa le basi scaricate di cannuccia, pinzette e sega, ne stampa misure e peso e le fotografa. blender -b --factory-startup -P guarda_basi.py"""
import bpy, os, math
from mathutils import Vector
Q = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(Q, "..", "..", "..", "_inbox", "scaricati")
BASI = {"cannuccia": "cannuccia_drinking_straw/source/DrinkingStraw.fbx", "pinzette": "pinzette_realistic_tweezers/source/Tweezers/Tweezers_med.obj", "sega": "sega_handsaw_wood/handsaw_wood_2k.gltf"}
for nome, f in BASI.items():
    bpy.ops.wm.read_homefile(use_empty=True); f = os.path.normpath(os.path.join(S, f))
    {"fbx": bpy.ops.import_scene.fbx, "obj": bpy.ops.wm.obj_import, "gltf": bpy.ops.import_scene.gltf}[f.rsplit(".", 1)[1]](filepath=f)
    ms = [o for o in bpy.data.objects if o.type == "MESH"]; pts = []
    for o in ms: o.data.calc_loop_triangles(); pts += [o.matrix_world @ v.co for v in o.data.vertices]
    if nome != "sega":      # l'FBX cerca le texture altrove e l'OBJ arriva trasparente: materiale rifatto solo per l'anteprima
        m = bpy.data.materials.new("Anteprima"); m.use_nodes = True; nt = m.node_tree; pr = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        if nome == "cannuccia":
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.normpath(os.path.join(S, "cannuccia_drinking_straw/textures/DrinkingStrawAlbedo.png"))); nt.links.new(t.outputs[0], pr.inputs["Base Color"])
        else: pr.inputs["Base Color"].default_value = (.45, .45, .47, 1); pr.inputs["Metallic"].default_value = .7; pr.inputs["Roughness"].default_value = .35
        for o in ms: o.data.materials.clear(); o.data.materials.append(m)
    a, b = [Vector([g(p[i] for p in pts) for i in range(3)]) for g in (min, max)]; d = b - a; c = (a + b) / 2
    print("BASE", nome, {"tri": sum(len(o.data.loop_triangles) for o in ms), "misure": [round(x, 4) for x in d], "pezzi": [(o.name, len(o.data.loop_triangles), [m.name for m in o.data.materials if m], len(o.data.uv_layers)) for o in ms][:8]})
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 900, 900; sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.4, .4, .42, 1); bg.inputs[1].default_value = .8
    l = bpy.data.objects.new("S", bpy.data.lights.new("S", "SUN")); l.data.energy = 3; l.rotation_euler = (math.radians(40), math.radians(20), 0); sc.collection.objects.link(l)
    asse = min(range(3), key=lambda i: d[i]); dr = Vector([.35, .35, .35]); dr[asse] = 1.0; dr.normalize()      # di faccia al lato piu' largo, un po' di tre quarti
    cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = d.length * 1.02; cam.data.clip_end = 1e5; cam.data.clip_start = 1e-4
    cam.location = c + dr * d.length * 3; cam.rotation_euler = (-dr).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = os.path.join(Q, "controlli", f"base_{nome}.png"); bpy.ops.render.render(write_still=True)
