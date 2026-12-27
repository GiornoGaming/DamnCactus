"""Basi scaricate di nastro e pinza: misure, peso e foto. blender -b --factory-startup -P guarda_basi2.py"""
import bpy, os, math
from mathutils import Vector
Q = os.path.dirname(os.path.abspath(__file__)); S = os.path.normpath(os.path.join(Q, "../../../_inbox/scaricati")); H = "pinza_tong_metal_rusty_01/Historic_Miscellaneous_Tong_Metal_Rusty_01_xkuibby_Low"
BASI = {"nastro": ("nastro_duct_tape/source/Tape/Tape.fbx", "nastro_duct_tape/textures/tape_Tape_BaseColor.png", "nastro_duct_tape/textures/tape_Tape_Normal.png"), "pinza": (H + ".fbx", H + "_1K_BaseColor.jpg", H + "_1K_Normal.jpg")}
for nome, (f, bc, nr) in BASI.items():
    bpy.ops.wm.read_homefile(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(S, f)); ms = [o for o in bpy.data.objects if o.type == "MESH"]; pts = []
    m = bpy.data.materials.new("Anteprima"); m.use_nodes = True; nt = m.node_tree; pr = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); pr.inputs["Roughness"].default_value = .6
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(S, bc)); nt.links.new(t.outputs[0], pr.inputs["Base Color"])
    print("BASE", nome, [(o.name, [x.name for x in o.data.materials if x], len(o.data.uv_layers)) for o in ms])
    for o in ms: o.data.materials.clear(); o.data.materials.append(m); o.data.calc_loop_triangles(); pts += [o.matrix_world @ v.co for v in o.data.vertices]
    a, b = [Vector([g(p[i] for p in pts) for i in range(3)]) for g in (min, max)]; d = b - a; c = (a + b) / 2; print("  tri", sum(len(o.data.loop_triangles) for o in ms), "misure", [round(x, 4) for x in d])
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x = sc.render.resolution_y = 800; sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.4, .4, .42, 1); bg.inputs[1].default_value = .9
    l = bpy.data.objects.new("S", bpy.data.lights.new("S", "SUN")); l.data.energy = 3; l.rotation_euler = (math.radians(40), math.radians(20), 0); sc.collection.objects.link(l)
    asse = min(range(3), key=lambda i: d[i]); cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = d.length * .95; cam.data.clip_end = 1e5; cam.data.clip_start = 1e-4
    for k, v in (("a", .3), ("b", 1.1)):
        dr = Vector([v] * 3); dr[asse] = 1.0; dr.normalize(); cam.location = c + dr * d.length * 3; cam.rotation_euler = (-dr).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = os.path.join(Q, "controlli", f"base_{nome}_{k}.png"); bpy.ops.render.render(write_still=True)
