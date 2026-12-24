"""La mano per Unreal: versione leggera con UV, texture cotte dalla scultura, scheletro, sei clip, tre maglie staccate.
Nel Blender aperto, con mano_raccolta_v001.blend:  ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns); ns["uno"]() poi ns["cuoci"]() poi ns["esporta"]()
ORIGINE: il punto in cui pollice e indice pinzano. Assi in Blender: X verso il moncone, Y lontano da chi guarda, Z in alto. In Unreal arriva (x, -y, z): il gioco la gira di 90 gradi.
SCRIVE: 02_modelli/props/mano/SK_Mano.fbx, SM_Maglia_1..3.fbx, mano.json; 05_animazioni/clip/mano/A_Mano_*.fbx; 03_texture/asset/mano/T_ManoPelle_*, T_ManoFerro_*
La scena finisce in centimetri: si salva a parte (mano_unreal_v001.blend), mai sopra mano_raccolta."""
import bpy, os, json, numpy as np
from mathutils import Vector as V, Matrix
QUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); GIOCO = os.path.normpath(QUI + '/../../..').replace('\\', '/'); O = bpy.data.objects
MOD, TEX, ANI = GIOCO + '/02_modelli/props/mano', GIOCO + '/03_texture/asset/mano', GIOCO + '/05_animazioni/clip/mano'
_m = {'__file__': QUI + '/crea_mano.py', '__name__': 'mano'}; exec(open(QUI + '/crea_mano.py', encoding='utf-8').read(), _m); mondo = _m['mondo']; PINZA = (mondo((102, 415, 120)) + mondo((122, 483, 120))) / 2
CLIP = {'Mano_Attesa': 61, 'Mano_Prendi': 13, 'Mano_Tira': 31, 'Mano_Strappa': 16, 'Mano_Getta': 19, 'Mano_Puntura': 28}
MAGLIE = ('Maglia_1', 'Maglia_2', 'Maglia_3'); FERRI = ('Manetta', 'Cerniera', 'Occhiello')

def solo(*obs):
    if bpy.context.object and bpy.context.object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    for o in bpy.context.scene.objects: o.select_set(False)
    for o in obs: o.hide_set(False); o.hide_viewport = False; o.hide_render = False; o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
def unisci(nome, obs):
    solo(*obs); bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = nome; return o

def uno():
    """Toglie il set, rimette la mano a riposo nell'origine, unisce i pezzi, fa le UV."""
    sc = bpy.context.scene; os_ = O['Ossa']; os_.animation_data_clear(); sc.frame_set(1)
    os_.data.pose_position = 'REST'; os_.parent = None; os_.matrix_world = Matrix(); bpy.context.view_layer.update(); pin = {}
    for n in MAGLIE:
        x = O[n]; bb = [V(c) for c in x.bound_box]; c = sum(bb, V()) / 8; c.z = max(q.z for q in bb) - .006; pin[n] = c
    for n in FERRI + MAGLIE:
        x = O[n]; x.animation_data_clear(); x.parent = None; x.matrix_world = Matrix(); solo(x)
        if x.type == 'CURVE': bpy.ops.object.convert(target='MESH')
        x.modifiers.clear()
    for n in ('Mano', 'Unghie', 'Mano_leggera', 'Unghie_leggera'): O[n].parent = os_; O[n].matrix_parent_inverse = Matrix(); O[n].matrix_basis = Matrix()
    tieni = {'Ossa', 'Mano', 'Unghie', 'Mano_leggera', 'Unghie_leggera', *FERRI, *MAGLIE}
    for o in list(O):
        if o.name not in tieni: bpy.data.objects.remove(o)
    for n in MAGLIE: O[n]['perno'] = list(pin[n] - PINZA)
    # colore e ruvido della scultura restano come materiali di partenza; qui i materiali del gioco
    for n in ('Mano_leggera', 'Unghie_leggera'): O[n].data.materials.clear()
    p = unisci('Pelle_gioco', [O['Mano_leggera'], O['Unghie_leggera']]); f = unisci('Ferro_gioco', [O[n].copy() if False else O[n] for n in FERRI]); out = {}
    # le maglie dividono l'immagine del ferro: UV insieme, poi ognuna per conto suo
    for gruppo, nome, ang, marg in (([p], 'pelle', 66, .003), ([f] + [O[n] for n in MAGLIE], 'ferro', 60, .004)):
        solo(*gruppo)
        for o in gruppo:
            while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
            o.data.uv_layers.new(name='UVMap')
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(ang), island_margin=marg, margin_method='FRACTION', area_weight=0, correct_aspect=True); bpy.ops.object.mode_set(mode='OBJECT'); out[nome] = [sum(len(q.vertices) - 2 for q in o.data.polygons) for o in gruppo]
    return out

def immagine(nome, lato, dati):
    i = bpy.data.images.get(nome)
    if i: bpy.data.images.remove(i)
    i = bpy.data.images.new(nome, lato, lato, alpha=False, float_buffer=False); i.colorspace_settings.name = 'Non-Color' if dati else 'sRGB'; return i
def emetti(m, canale):
    """Manda un canale del materiale nell'emissione, cosi' si cuoce il valore puro. Restituisce come rimettere a posto."""
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); u = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); e = nt.nodes.new('ShaderNodeEmission'); s = b.inputs[canale]
    if s.is_linked: nt.links.new(s.links[0].from_socket, e.inputs[0])
    else: v = s.default_value; e.inputs[0].default_value = tuple(v) if hasattr(v, '__len__') else (v, v, v, 1)
    nt.links.new(e.outputs[0], u.inputs[0]); return lambda: (nt.links.new(b.outputs[0], u.inputs[0]), nt.nodes.remove(e))
def salva(nome, px):
    os.makedirs(TEX, exist_ok=True); l = px.shape[0]; i = immagine('_out', l, True); i.pixels.foreach_set(px.astype('f4').ravel()); i.filepath_raw = f'{TEX}/{nome}.png'; i.file_format = 'PNG'; i.save(); bpy.data.images.remove(i)
def pix(i): a = np.empty(i.size[0] * i.size[1] * 4, 'f4'); i.pixels.foreach_get(a); return a.reshape(i.size[1], i.size[0], 4)

def cuoci():
    sc = bpy.context.scene; mot = sc.render.engine; sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.samples = 16; bk = sc.render.bake; bk.margin = 12; bk.margin_type = 'EXTEND'; sc.world = None; fatti = []
    for nome, lato, meta, alti in (('ManoPelle', 4096, [O['Pelle_gioco']], [O['Mano'], O['Unghie']]), ('ManoFerro', 2048, [O['Ferro_gioco']] + [O[n] for n in MAGLIE], None)):
        ris = {}
        for tipo in ('Base Color', 'Roughness', 'Metallic', 'NORMAL', 'AO'):
            dati = tipo != 'Base Color'; im = immagine('cotta', lato, dati); vuoto = im.pixels[:4]; mats = {}
            nodi = []
            if alti:      # la pelle riceve dalla scultura intera
                m = bpy.data.materials.get('M_cotta') or bpy.data.materials.new('M_cotta'); m.use_nodes = True; meta[0].data.materials.clear(); meta[0].data.materials.append(m); bersagli = [m]; sorg = [s.material for o in alti for s in o.material_slots]
            else: bersagli = sorg = list({s.material for o in meta for s in o.material_slots})
            for m in bersagli: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; nodi.append((m, t))
            rimetti = [emetti(m, tipo) for m in sorg] if tipo in ('Base Color', 'Roughness', 'Metallic') else []; sc.cycles.samples = 64 if tipo == 'AO' else 8
            for k, o in enumerate(meta):
                solo(o)
                for a in alti or []: a.hide_set(False); a.hide_render = False; a.select_set(True)
                bk.use_clear = k == 0
                bpy.ops.object.bake(type={'NORMAL': 'NORMAL', 'AO': 'AO'}.get(tipo, 'EMIT'), use_selected_to_active=bool(alti), cage_extrusion=.0015, max_ray_distance=.004, normal_g='NEG_Y', use_clear=k == 0, margin=12)
            for r in rimetti: r()
            for m, t in nodi: m.node_tree.nodes.remove(t)
            ris[tipo] = pix(im)
        orm = np.ones_like(ris['AO']); orm[..., 0], orm[..., 1], orm[..., 2] = ris['AO'][..., 0], ris['Roughness'][..., 0], ris['Metallic'][..., 0]
        # il colore e' cotto in sRGB: si salva cosi' com'e'
        salva(f'T_{nome}_ORM', orm); salva(f'T_{nome}_N', ris['NORMAL']); salva(f'T_{nome}_BC', ris['Base Color']); fatti.append({k: [round(float(x), 3) for x in v[..., :3].reshape(-1, 3).mean(0)] for k, v in ris.items()})
    for a in ('Mano', 'Unghie'): O[a].hide_set(True); O[a].hide_render = True
    sc.render.engine = mot; return fatti

def mat_gioco(nome, t):
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); A, L = nt.nodes.new, nt.links.new; b = A('ShaderNodeBsdfPrincipled'); L(b.outputs[0], A('ShaderNodeOutputMaterial').inputs[0])
    def im(s, d): i = A('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{TEX}/{t}_{s}.png', check_existing=True); i.image.reload(); i.image.colorspace_settings.name = 'Non-Color' if d else 'sRGB'; return i.outputs[0]
    L(im('BC', 0), b.inputs['Base Color']); s = A('ShaderNodeSeparateColor'); L(im('ORM', 1), s.inputs[0]); L(s.outputs[1], b.inputs['Roughness']); L(s.outputs[2], b.inputs['Metallic'])
    q = A('ShaderNodeSeparateColor'); c = A('ShaderNodeCombineColor'); v = A('ShaderNodeMath'); v.operation = 'SUBTRACT'; v.inputs[0].default_value = 1; L(im('N', 1), q.inputs[0]); L(q.outputs[0], c.inputs[0]); L(q.outputs[1], v.inputs[1]); L(v.outputs[0], c.inputs[1]); L(q.outputs[2], c.inputs[2]); k = A('ShaderNodeNormalMap'); L(c.outputs[0], k.inputs[1]); L(k.outputs[0], b.inputs['Normal']); return m

def esporta():
    """Centimetri veri (unita' 0,01 e tutto x100), come _tools/forme_dure/passi.py: in Unreal arriva a scala 1."""
    sc = bpy.context.scene; os_ = O['Ossa']; [os.makedirs(d, exist_ok=True) for d in (MOD, ANI)]; T = Matrix.Scale(100, 4) @ Matrix.Translation(-PINZA)
    pelle, ferro = mat_gioco('Pelle_slot', 'T_ManoPelle'), mat_gioco('Ferro_slot', 'T_ManoFerro'); p, f = O['Pelle_gioco'], O['Ferro_gioco']
    # dove restano infilate le spine: punti veri sul palmo visto da chi gioca
    posti = []; bpy.context.view_layer.update()
    for x, z in ((-.030, .050), (-.012, .078), (-.018, .022), (-.044, .070), (.004, .050), (-.030, .092)):
        ok, pt, n, _ = p.ray_cast(V((x, -1, z)), V((0, 1, 0))); posti.append(dict(p=list((pt - PINZA) * 100), n=list(n)) if ok else None)
    for o, m in ((p, pelle), (f, ferro), *((O[n], ferro) for n in MAGLIE)): o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
    g = f.vertex_groups.get('hand_r') or f.vertex_groups.new(name='hand_r'); g.add(list(range(len(f.data.vertices))), 1, 'REPLACE')
    p.modifiers.clear(); sk = unisci('SK_Mano', [p, f]); sk.parent = None; sk.matrix_world = Matrix()
    sk.data.transform(T); os_.data.transform(T); sk.parent = os_; sk.modifiers.new('Ossa', 'ARMATURE').object = os_; perni = {}
    for n in MAGLIE: x = O[n]; c = V(x['perno']) + PINZA; perni[n] = list(V(x['perno']) * 100); x.data.transform(Matrix.Scale(100, 4) @ Matrix.Translation(-c)); x.name = x.data.name = 'SM_' + n
    basso = min((v.co for v in O['SM_Maglia_3'].data.vertices), key=lambda c: c.z).z
    for a in bpy.data.actions:
        if a.name in CLIP:
            for la in a.layers:
                for st in la.strips:
                    for cb in st.channelbags:
                        for fc in cb.fcurves:
                            if fc.data_path.endswith('location') and not a.get('cm'):
                                for k in fc.keyframe_points: k.co.y *= 100; k.handle_left.y *= 100; k.handle_right.y *= 100
            a['cm'] = 1
    sc.unit_settings.scale_length = .01; sc.render.fps = 30; os_.data.pose_position = 'POSE'
    base = dict(use_selection=True, axis_forward='-Y', axis_up='Z', apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='FACE', use_tspace=False, primary_bone_axis='Y', secondary_bone_axis='X')
    for b in os_.pose.bones: b.matrix_basis = Matrix()
    solo(os_, sk); bpy.ops.export_scene.fbx(filepath=f'{MOD}/SK_Mano.fbx', object_types={'ARMATURE', 'MESH'}, bake_anim=False, **base)
    for n in MAGLIE: solo(O['SM_' + n]); bpy.ops.export_scene.fbx(filepath=f'{MOD}/SM_{n}.fbx', object_types={'MESH'}, bake_anim=False, **base)
    os_.animation_data_create()
    for n, fine in CLIP.items():
        a = bpy.data.actions[n]; os_.animation_data.action = a
        if a.slots: os_.animation_data.action_slot = a.slots[0]
        sc.frame_start, sc.frame_end = 1, fine; sc.frame_set(1); solo(os_)
        bpy.ops.export_scene.fbx(filepath=f'{ANI}/A_{n}.fbx', object_types={'ARMATURE'}, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0, **base)
    d = dict(unita='centimetri, assi di Blender rispetto alla pinza', perni=perni, coda=basso, posti=posti, triangoli=sum(len(q.vertices) - 2 for q in sk.data.polygons)); json.dump(d, open(MOD + '/mano.json', 'w'), indent=1); return d
