"""La pelle della mano per il gioco: meno arancione, con grana, pori e macchie; e i graffi che compaiono quando ti pungi.
Nel Blender aperto, con mano_unreal_v002.blend:  ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns); ns["cuoci"]() poi ns["graffi"]()
Parte dalle texture cotte dalla scultura (texture/cotta_BC, _N, _ORM, scritte da prepara_unreal.py) e riscrive 03_texture/asset/mano/T_ManoPelle_*.
T_ManoGraffi: R = segni (rosso scuro, umidi), G = pelle arrossata, B = a quale delle sei punture appartengono, (n + 0,5) / 6."""
import bpy, os, json, numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); GIOCO = os.path.normpath(QUI + '/../../..').replace('\\', '/'); TEX = GIOCO + '/03_texture/asset/mano'; LATO = 4096; O = bpy.data.objects
lin = lambda *c: tuple(((x / 255) / 12.92 if x <= 10 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c) + (1,)
PRIMA = lin(229, 115, 53); PELLE = lin(196, 137, 106)      # il tono di fondo: prima e adesso (richiesta dell'utente, 2026-12-24)

def materiale(posizione=False):
    m = bpy.data.materials.get('Pelle_fine') or bpy.data.materials.new('Pelle_fine'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); A, L = nt.nodes.new, nt.links.new
    def N(t, ing=(), **k):
        n = A('ShaderNode' + t)
        for a, v in k.items(): setattr(n, a, v)
        for i, v in (ing.items() if isinstance(ing, dict) else enumerate(ing)):
            if v is None: continue
            if hasattr(v, 'is_output'): L(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n
    im = lambda s, d: (lambda n: (setattr(n, 'image', bpy.data.images.load(f'{QUI}/texture/cotta_{s}.png', check_existing=True)), setattr(n.image.colorspace_settings, 'name', 'Non-Color' if d else 'sRGB'), n.outputs[0])[-1])(A('ShaderNodeTexImage'))
    mat = lambda op, a, b=None, c=None: N('Math', (a, b, c), operation=op).outputs[0]
    co = N('TexCoord').outputs['Object']; rumore = lambda sc, det=2, rug=.5: N('TexNoise', {'Vector': co, 'Scale': sc, 'Detail': det, 'Roughness': rug}).outputs[0]
    def rampa(x, a, b, c=0., d=1.): return N('MapRange', (x, a, b, c, d), clamp=True).outputs[0]
    def mix(f, a, b, tipo='MIX'):
        n = A('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = tipo; n.clamp_factor = True
        for i, v in ((0, f), (6, a), (7, b)):
            if hasattr(v, 'is_output'): L(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n.outputs[2]
    bc = im('BC', 0); s = N('SeparateColor', (bc,)); unghia = rampa(mat('DIVIDE', s.outputs[2], mat('ADD', s.outputs[0], .001)), .09, .17)      # le unghie hanno piu' blu
    # quello che la scultura ha dipinto resta (nocche rosse, pieghe scure), ma attorno al tono nuovo
    rapp = mix(1., bc, PRIMA, 'DIVIDE'); g = N('Gamma', (rapp, .72)).outputs[0]; col = mix(1., g, PELLE, 'MULTIPLY')
    macchie = rampa(rumore(.42, 3), .36, .66); col = mix(mat('MULTIPLY', macchie, .55), col, mix(1., col, (1.04, .80, .76, 1), 'MULTIPLY'))      # sangue sotto pelle
    gialle = rampa(rumore(.75, 2, .4), .52, .70); col = mix(mat('MULTIPLY', gialle, .45), col, mix(1., col, (.98, 1.05, .92, 1), 'MULTIPLY'))
    # lentiggini del sole, poche e morbide
    v = N('TexVoronoi', {'Vector': co, 'Scale': 1.5, 'Randomness': 1}); lent = mat('MULTIPLY', rampa(v.outputs['Distance'], .20, .09), rampa(N('SeparateColor', (v.outputs['Color'],)).outputs[0], .62, .72)); col = mix(mat('MULTIPLY', lent, .34), col, mix(1., col, (.66, .52, .44, 1), 'MULTIPLY'))
    # grana: pori e linee sottili incrociate, a misura di una mano da pupazzo (circa 1 mm)
    dis = N('VectorMath', (co, N('VectorMath', (N('TexNoise', {'Vector': co, 'Scale': 3.}).outputs[1], (.10, .10, .10)), operation='MULTIPLY').outputs[0]), operation='ADD').outputs[0]
    linee = rampa(N('TexVoronoi', {'Vector': dis, 'Scale': 6.5}, feature='DISTANCE_TO_EDGE').outputs['Distance'], 0, .11)
    pori = rampa(N('TexVoronoi', {'Vector': co, 'Scale': 8.5}).outputs['Distance'], .10, .30); fine = rumore(16, 2)
    dove = rampa(rumore(.9, 2), .30, .62, .35, 1.)      # la grana non e' uguale dappertutto
    alt = mat('ADD', mat('ADD', mat('MULTIPLY', linee, .55), mat('MULTIPLY', pori, .55)), mat('MULTIPLY', fine, .25)); solo = mat('MULTIPLY', dove, mat('SUBTRACT', 1., unghia))
    scuro = mat('MULTIPLY', mat('SUBTRACT', 1., mat('MULTIPLY', linee, pori)), mat('MULTIPLY', solo, .30)); col = mix(scuro, col, mix(1., col, (.62, .50, .46, 1), 'MULTIPLY'))
    strie = rampa(N('TexNoise', {'Vector': N('VectorMath', (co, (9., 9., 1.2)), operation='MULTIPLY').outputs[0], 'Scale': 1.}).outputs[0], .35, .7); un = mix(1., bc, (.88, .92, 1.02, 1), 'MULTIPLY'); un = mix(mat('MULTIPLY', strie, .22), un, mix(1., un, (.86, .80, .76, 1), 'MULTIPLY')); col = mix(unghia, col, un)
    ru = N('SeparateColor', (im('ORM', 1),)).outputs[1]; unta = rampa(rumore(.6, 3), .38, .66); rp = mat('ADD', mat('ADD', mat('MULTIPLY', ru, .75), mat('MULTIPLY', unta, -.13)), mat('ADD', .19, mat('MULTIPLY', mat('SUBTRACT', 1., pori), .16))); rug = N('Mix', (unghia, None, rp, .30)) ; ruv = rug.outputs[0]
    q = N('SeparateColor', (im('N', 1),)); c = N('CombineColor', (q.outputs[0], mat('SUBTRACT', 1., q.outputs[1]), q.outputs[2])); nm = N('NormalMap', (1., c.outputs[0])); bu = N('Bump', {'Strength': .55, 'Distance': .030, 'Height': mat('MULTIPLY', alt, solo), 'Normal': nm.outputs[0]})
    b = N('BsdfPrincipled', {'Base Color': col, 'Roughness': ruv, 'Normal': bu.outputs[0]}); u = A('ShaderNodeOutputMaterial'); L(b.outputs[0], u.inputs[0]); return m, dict(BC=col, R=ruv, P=co), u, b

def _px(i): a = np.empty(i.size[0] * i.size[1] * 4, 'f4'); i.pixels.foreach_get(a); return a.reshape(i.size[1], i.size[0], 4)
def _salva(nome, px):
    px = px.astype('f4'); px[..., 3] = 1; i = bpy.data.images.new('_out', px.shape[1], px.shape[0], alpha=False); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(px.ravel()); i.filepath_raw = f'{TEX}/{nome}.png'; i.file_format = 'PNG'; i.save(); bpy.data.images.remove(i)
def _copia():
    o = O.get('Pelle_cottura')
    if o: bpy.data.objects.remove(o)
    v = O['SK_Mano']; o = bpy.data.objects.new('Pelle_cottura', v.data.copy()); bpy.context.scene.collection.objects.link(o); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); k = next(i for i, s in enumerate(v.material_slots) if 'elle' in s.name); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != k], context='FACES'); bm.to_mesh(o.data); bm.free()
    for x in bpy.context.scene.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; return o
def _bake(o, m, u, sorg, dati, fl=False):
    nt = m.node_tree; i = bpy.data.images.new('_cot', LATO, LATO, alpha=False, float_buffer=fl); i.colorspace_settings.name = 'Non-Color' if dati else 'sRGB'; t = nt.nodes.new('ShaderNodeTexImage'); t.image = i; nt.nodes.active = t; o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.samples = 4
    if sorg is None: bpy.ops.object.bake(type='NORMAL', normal_g='NEG_Y', margin=12, margin_type='EXTEND', use_clear=True)
    else:
        e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(sorg, e.inputs[0]); prima = u.inputs[0].links[0].from_socket; nt.links.new(e.outputs[0], u.inputs[0]); bpy.ops.object.bake(type='EMIT', margin=12, margin_type='EXTEND', use_clear=True); nt.links.new(prima, u.inputs[0]); nt.nodes.remove(e)
    p = _px(i); nt.nodes.remove(t); bpy.data.images.remove(i); return p
def cuoci():
    o = _copia(); m, s, u, _ = materiale(); bc = _bake(o, m, u, s['BC'], False); r = _bake(o, m, u, s['R'], True); n = _bake(o, m, u, None, True)
    orm = _px(bpy.data.images.load(f'{QUI}/texture/cotta_ORM.png', check_existing=True)).copy(); orm[..., 1] = r[..., 0]; _salva('T_ManoPelle_BC', bc); _salva('T_ManoPelle_ORM', orm); _salva('T_ManoPelle_N', n); k = bc[..., 0] > .02; return dict(colore=[round(float(x) * 255) for x in np.median(bc[k][:, :3], 0)], ruvido=[round(float(x), 2) for x in np.percentile(r[k][:, 0], (5, 50, 95))])

def graffi():
    """Sei gruppi, uno per ogni punto in cui resta infilata una spina: graffi quasi paralleli, pelle arrossata, il forellino."""
    o = _copia(); m, s, u, _ = materiale(); P = _bake(o, m, u, s['P'], True, True)[..., :3]; bpy.data.objects.remove(o); out = np.zeros((LATO, LATO, 4), 'f4'); rng = np.random.default_rng(31); posti = json.load(open(GIOCO + '/02_modelli/props/mano/mano.json'))['posti']; forte = np.zeros((LATO, LATO), 'f4'); vivo = np.abs(P).sum(-1) > 1e-4; conta = []
    sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    for g, x in enumerate(posti):
        c, n = np.array(x['p']), np.array(x['n']); d = P - c; k = vivo & ((d ** 2).sum(-1) < 4.2 ** 2); q = d[k]; a = np.cross(n, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(n, a); ang = rng.uniform(-.5, .5) + (.9 if g % 2 else -.6); ax = a * np.cos(ang) + b * np.sin(ang); ay = np.cross(n, ax); X, Y, W = q @ ax, q @ ay, q @ n; piano = sm((2.1 - np.abs(W)) / .5)
        rum = lambda f, h: np.sin(X * f + h + 1.7 * np.sin(Y * f * .7 + h)) * np.sin(Y * f * 1.3 + 2 * h + 1.3 * np.sin(X * f * .6)); R = np.zeros(len(X)); G = np.zeros(len(X))
        for i in range(4):      # i graffi partono vicino al foro, ognuno con la sua lunghezza e la sua curva
            y0 = (i - 1.5) * .40 + rng.normal(0, .13); l = (3.6, 2.4, 1.3, 2.0)[(i + g) % 4] * rng.uniform(.85, 1.15); x0 = rng.uniform(-1.3, .2) - .25 * l; t = (X - x0) / l; cur = y0 + rng.uniform(-.55, .55) * (t - .4) + rng.uniform(-.35, .35) * t * t + .035 * np.sin(9 * t + i); larg = (.075, .042, .028, .055)[(i + g) % 4] * np.clip(np.sin(np.pi * np.clip(t, 0, 1)), 0, 1) ** .6 * (1 + .35 * rum(9, i)); dist = np.abs(Y - cur); inr = (t > 0) & (t < 1); taglio = np.where(rum(5, 3 * i + g) > -.72, 1, .25)
            R = np.maximum(R, inr * taglio * sm(1.25 - dist / np.maximum(larg, 1e-4))); G = np.maximum(G, .85 * np.exp(-(dist / .27) ** 2) * sm(t / .15 + .3) * sm((1 - t) / .15 + .3) * ((t > -.1) & (t < 1.1)))
        r = np.hypot(X, Y); G = np.maximum(G, .95 * np.exp(-(r / 1.45) ** 2) * (.72 + .28 * rum(2.6, g))); punt = sm((rum(22, g) * rum(17, 2 * g + 1) - .36) * 5) * np.exp(-(np.hypot(X - .3, Y) / 1.2) ** 2); R = np.maximum(R, .60 * punt); R = np.maximum(R, sm((.13 - r) / .05)); G = np.maximum(G, np.exp(-((r - .22) / .10) ** 2))
        R, G = R * piano, G * piano; f = R + G; v = f > forte[k]; ii = np.where(k); a_, b_ = ii[0][v], ii[1][v]; out[a_, b_, 0] = R[v]; out[a_, b_, 1] = G[v]; out[a_, b_, 2] = (g + .5) / 6; forte[a_, b_] = f[v]; conta.append(int((R > .5).sum()))
    _salva('T_ManoGraffi_M', out[::1]); return dict(texel_per_gruppo=conta)
