"""Foto a colori di un oggetto finito, nelle viste del disegno: blender -b <nome>_v001.blend -P foto_tripo.py -- <nome> [campioni]. Collega anche le texture al materiale e salva il file."""
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; N = a[0]; CA = int(a[1]) if len(a) > 1 else 48; NOME = {"secchio": "Secchio", "tanica": "Tanica", "cisterna": "Cisterna", "scarpe_clown": "ScarpeClown"}[N]; D = os.path.dirname(os.path.abspath(__file__)) + f"/../{N}/"; os.makedirs(D + "render", exist_ok=True); sc = bpy.context.scene
m = bpy.data.materials["M_" + N] if "M_" + N in bpy.data.materials else bpy.data.materials["M_" + NOME]; m.name = "M_" + NOME; m.use_nodes = True; t = m.node_tree; t.nodes.clear(); L = t.links.new; n = t.nodes.new; out = n("ShaderNodeOutputMaterial"); b = n("ShaderNodeBsdfPrincipled"); L(b.outputs[0], out.inputs[0])
def tx(s, dati):
    i = n("ShaderNodeTexImage"); im = bpy.data.images.load(os.path.abspath(D + f"texture/T_{NOME}_{s}.png"), check_existing=True); im.reload(); im.colorspace_settings.name = "Non-Color" if dati else "sRGB"; i.image = im; return i.outputs[0]
L(tx("BC", 0), b.inputs["Base Color"]); s = n("ShaderNodeSeparateColor"); L(tx("ORM", 1), s.inputs[0]); L(s.outputs[1], b.inputs["Roughness"]); L(s.outputs[2], b.inputs["Metallic"]); k = n("ShaderNodeNormalMap"); L(tx("N_GL", 1), k.inputs["Color"]); L(k.outputs[0], b.inputs["Normal"]); m.use_backface_culling = True
if "Vetro" in bpy.data.objects:
    g = bpy.data.materials.get("M_Vetro") or bpy.data.materials.new("M_Vetro"); g.use_nodes = True; p = next(x for x in g.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = (.85, .92, .92, 1); p.inputs["Alpha"].default_value = .08; p.inputs["Roughness"].default_value = .08; o = bpy.data.objects["Vetro"]; o.data.materials.clear(); o.data.materials.append(g)
bpy.ops.file.make_paths_relative() if bpy.data.filepath else None; bpy.ops.wm.save_mainfile()
ms = [o for o in sc.objects if o.type == "MESH"]
if N == "scarpe_clown":
    for n_, x, r in (("ScarpaDx", -.155, -21.5), ("ScarpaSx", .155, 28.1)): bpy.data.objects[n_].location.x = x; bpy.data.objects[n_].rotation_mode = "XYZ"; bpy.data.objects[n_].rotation_euler.z = math.radians(r)
bpy.context.view_layer.update(); pt = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]; lo, hi = Vector(map(min, zip(*pt))), Vector(map(max, zip(*pt))); c0 = (lo + hi) / 2; R = (hi - lo).length / 2
bpy.ops.mesh.primitive_plane_add(size=R * 400, location=(0, 0, -.0005)); pv = bpy.context.object; pv.is_shadow_catcher = True; sc.render.film_transparent = True; w = bpy.data.materials.new("fondo"); w.use_nodes = True; q = next(x for x in w.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value = (.95, .95, .95, 1); q.inputs["Roughness"].default_value = .9; q.inputs["Specular IOR Level"].default_value = 0; pv.data.materials.append(w)
sc.world = bpy.data.worlds.new("studio"); sc.world.use_nodes = True; bg = next(x for x in sc.world.node_tree.nodes if x.type == "BACKGROUND"); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .55
def luce(az, el, forza, dim):
    l = bpy.data.lights.new("l", "AREA"); l.energy = forza * R * R; l.size = dim * R; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); az, el = math.radians(az), math.radians(el); o.location = c0 + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * R * 5; o.rotation_euler = (c0 - o.location).to_track_quat("-Z", "Y").to_euler()
luce(-60, 50, 190, 2.2); luce(70, 35, 80, 3); luce(170, 45, 150, 2.5)
sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", True) for d in pr.devices]; sc.cycles.device = "GPU"; sc.cycles.samples = CA; sc.cycles.use_denoising = True; sc.render.resolution_x = sc.render.resolution_y = 900; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = -.25
c = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", c); sc.collection.objects.link(cam); sc.camera = cam; c.angle = math.radians(24); c.clip_start = .01
V = {"secchio": (-38, 22, 142, 15, (-90, 6)), "tanica": (-32, 16, 145, 14, (-90, 6)), "cisterna": (-32, 14, 148, 14, (-90, 8)), "scarpe_clown": (0, 32, 180, 20, (-70, 10))}[N]
def scatta(nome, az, el, cc=c0, d=R * 4.5):
    az, el = math.radians(az), math.radians(el); cam.location = cc + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * d; cam.rotation_euler = (cc - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = D + f"render/{nome}.png"; bpy.ops.render.render(write_still=True)
scatta("disegno", V[0], V[1]); scatta("dietro", V[2], V[3]); scatta("lato", *V[4])
vic = {"secchio": ((-.10, -.10, .10), .5), "tanica": ((-.13, -.06, .45), .55), "cisterna": ((.08, -.25, .42), 1.0), "scarpe_clown": ((-.12, -.08, .10), .65)}[N]; scatta("vicino", V[0], V[1] + 4, Vector(vic[0]), vic[1])
print("FOTO", N, "ok")
if len(a) > 2:      # terza parola "mobili": le parti che si muovono, spostate
    from mathutils import Matrix
    O = bpy.data.objects
    if N == "secchio": O["Manico"].rotation_euler.x += math.radians(-128)
    if N == "tanica": k = Vector(O["Tappo"]["asse"]); O["Tappo"].location += k * .075 + Vector((-.05, 0, 0)); O["Tappo"].rotation_mode = "QUATERNION"; O["Tappo"].rotation_quaternion = Matrix.Rotation(math.radians(50), 4, k).to_quaternion()
    if N == "cisterna": O["Volantino"].rotation_euler.z += math.radians(40); O["Manopola"].rotation_euler.z += math.radians(90)
    if N != "scarpe_clown":
        bpy.context.view_layer.update(); scatta("mobili", V[0], V[1] + 8, c0 + Vector((0, 0, R * .15)), R * 4.8)
        if N == "tanica": scatta("mobili_vicino", -30, 48, Vector((-.14, -.05, .50)), .75)
        if N == "cisterna": scatta("mobili_vicino", -50, 18, Vector((-.48, 0, .28)), .9); scatta("oblo", -5, 6, Vector((.09, -.3, .42)), .6)
        if N == "secchio": scatta("mobili_vicino", 60, 25, Vector((.15, 0, .22)), .45)
    else: scatta("mobili_vicino", 20, 55, Vector((.12, 0, .2)), .8)
