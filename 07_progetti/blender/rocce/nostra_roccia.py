"""Da una roccia scansionata (Megascans) a una roccia di Damn Cactus. Prova del 2026-12-30.
Nel Blender aperto:  ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns); ns["forma"](...); ns["colore"](...)
PASSI
  1 copia della scansione, con il rilievo vero applicato alla forma: nel file FBX gli strati della roccia NON ci sono, stanno nella
    mappa Displacement (forza e zero nel .json: displacement_scale_tier1 in cm, displacement_bias_tier1). Poi chiusa sotto terra
  2 punto forte esagerato: tutto cio' che sta sopra `perno` si ingrandisce attorno al perno
  3 crepe piu' strette di 2*chiudi riempite (si gonfia, si unisce, si sgonfia)
  4 facce spianate tenendo gli spigoli (filtro sulle normali, non una lisciatura: lisciare e basta scioglie gli strati e sembra pongo),
    poi volumi medi accentuati (solchi grandi piu' fondi) e spigoli arrotondati di pochi centimetri
  5 colore nostro: strati larghi, spigoli chiari, solchi scuri, un poco di grana della scansione
La roccia guarda verso -Y. Misure in metri."""
import bpy, bmesh, numpy as np
from mathutils import Vector as V


def _attiva(o):
    bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o


def _mod(o, tipo, **k):
    m = o.modifiers.new(tipo, tipo)
    for a, b in k.items(): setattr(m, a, b)
    _attiva(o); bpy.ops.object.modifier_apply(modifier=m.name)


def _punti(o):
    a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)


def _metti(o, p):
    o.data.vertices.foreach_set('co', p.astype(np.float32).ravel()); o.data.update()


def _liscia(o, p, giri, peso=.5):
    e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); n = len(p)
    i, j = np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]]; g = np.bincount(i, minlength=n)[:, None].clip(1); p = p.copy()
    for _ in range(giri):
        m = np.stack([np.bincount(i, p[j, k], n) for k in range(3)], 1) / g; p += peso * (m - p)
    return p


def _spiana(o, p, giri=14, soglia=.38, passi=18):
    """Come lo scalpello largo: ogni faccia prende la direzione delle vicine che le somigliano, gli spigoli veri restano."""
    bpy.context.view_layer.update(); m = o.data; m.calc_loop_triangles(); f = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', f); f = f.reshape(-1, 3); n = len(p); nf = len(f)
    e = np.sort(np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1); k = e[:, 0] * n + e[:, 1]; di = np.tile(np.arange(nf), 3); od = np.argsort(k, kind='stable'); k, di = k[od], di[od]
    u = np.flatnonzero(k[1:] == k[:-1]); i, j = np.r_[di[u], di[u + 1]], np.r_[di[u + 1], di[u]]
    c = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); area = np.linalg.norm(c, axis=1) + 1e-12; N = c / area[:, None]; N0 = N.copy()
    for _ in range(giri * 4):
        w = area[j] * np.exp(-((N[i] - N[j]) ** 2).sum(1) / (2 * soglia ** 2)); N = N * area[:, None] + np.stack([np.bincount(i, w * N[j, q], nf) for q in range(3)], 1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    p = p.copy(); v = f.ravel(); fi = np.repeat(np.arange(nf), 3); g = np.bincount(v, minlength=n)[:, None].clip(1)
    for _ in range(passi):
        d = ((p[f].mean(1)[fi] - p[v]) * N[fi]).sum(1)[:, None] * N[fi]; p += np.stack([np.bincount(v, d[:, q], n) for q in range(3)], 1) / g
    return p


def _solo_grandi(o, minimo=.02):
    """Toglie le briciole staccate: resta cio' che pesa almeno il 2% dei vertici."""
    bm = bmesh.new(); bm.from_mesh(o.data); visti, via = set(), []
    for v in bm.verts:
        if v in visti: continue
        g, coda = [], [v]; visti.add(v)
        while coda:
            a = coda.pop(); g.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in visti: visti.add(b); coda.append(b)
        if len(g) < minimo * len(bm.verts): via += g
    bmesh.ops.delete(bm, geom=via, context='VERTS'); bm.to_mesh(o.data); bm.free(); return len(via)


def forma(sorgente, nome, rilievo=None, scala=.2587, zero=.7684, esagera=1.9, perno=None, grande=1.0, passo=.022, chiudi=.012, soglia=.32, largo=150, forza=.5, tetto=.08, tondo=2, triangoli=9000):
    s = bpy.data.objects[sorgente]
    for x in [x for x in bpy.data.objects if x.name.startswith(nome)]: bpy.data.objects.remove(x)
    o = s.copy(); o.data = s.data.copy(); o.name = o.data.name = nome; bpy.context.scene.collection.objects.link(o); o.data.materials.clear()
    if rilievo:
        im = bpy.data.images.load(rilievo, check_existing=True); im.colorspace_settings.name = 'Non-Color'; t = bpy.data.textures.get('rilievo') or bpy.data.textures.new('rilievo', 'IMAGE'); t.image = im
        _mod(o, 'SUBSURF', subdivision_type='SIMPLE', levels=2); _mod(o, 'DISPLACE', texture=t, texture_coords='UV', strength=scala * esagera, mid_level=zero)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002)
    b = [e for e in bm.edges if e.is_boundary]; r = bmesh.ops.extrude_edge_only(bm, edges=b)['geom']
    for v in [v for v in r if isinstance(v, bmesh.types.BMVert)]: v.co.z = -.6
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if perno:
        p, c = _punti(o), np.array(perno); t = ((p[:, 2] - c[2]) / .30).clip(0, 1); t = (t * t * (3 - 2 * t))[:, None]; _metti(o, p + (p - c) * (grande - 1) * t)
    R = lambda: _mod(o, 'REMESH', mode='VOXEL', voxel_size=passo)
    R(); _mod(o, 'DISPLACE', strength=chiudi, mid_level=0); R(); _mod(o, 'DISPLACE', strength=-chiudi, mid_level=0); R(); briciole = _solo_grandi(o)
    p = _punti(o); a = _spiana(o, _liscia(o, p, 1), soglia=soglia); d = a - _liscia(o, a, largo); l = np.linalg.norm(d, axis=1)[:, None] + 1e-9
    d *= np.minimum(1, tetto / (forza * l)); _metti(o, a + forza * d); R(); _metti(o, _liscia(o, _punti(o), tondo))
    alta = o.copy(); alta.data = o.data.copy(); alta.name = alta.data.name = nome + '_alta'; bpy.context.scene.collection.objects.link(alta)
    n = sum(len(f.vertices) - 2 for f in o.data.polygons); _mod(o, 'DECIMATE', ratio=min(1, triangoli / n), use_collapse_triangulate=True)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.z < -.35 for v in f.verts)], context='FACES'); bm.to_mesh(o.data); bm.free()
    for x in (o, alta): x.data.shade_smooth()
    return dict(triangoli=len(o.data.polygons), alta=len(alta.data.polygons), briciole=briciole, misure=[round(v, 2) for v in o.dimensions])


# colori lineari. Gli strati vanno dal mattone al rosa sabbia: piu' rosati della sabbia, cosi' la roccia si stacca da terra. Mai l'arancio pieno, che e' la pena
STRATI = [(0, (.150, .026, .016)), (.16, (.300, .058, .026)), (.30, (.430, .110, .045)), (.42, (.190, .034, .020)), (.54, (.460, .130, .055)), (.70, (.270, .050, .025)), (1, (.480, .150, .066))]
SABBIA = (.56, .205, .058)


def materiale(nome, sabbia_dir, alto=3.6, velo=.35):
    """Materiale da cuocere: si mette sulla roccia alta, dove gli spigoli e i solchi sono geometria vera."""
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    def A(t, **k):
        n = nt.nodes.new('ShaderNode' + t)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def mate(op, a, b=None, c=None):
        n = A('Math', operation=op)
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    def fascia(x, a, b, c=0., d=1.):
        n = A('MapRange', interpolation_type='SMOOTHSTEP'); L(x, n.inputs[0])
        for i, y in enumerate((a, b, c, d), 1): n.inputs[i].default_value = y
        return n.outputs[0]
    def mesc(f, a, b, tipo='MIX'):
        n = A('Mix', data_type='RGBA', blend_type=tipo)
        for i, x in ((0, f), (6, a), (7, b)):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            elif isinstance(x, tuple): n.inputs[i].default_value = (*x, 1)
            else: L(x, n.inputs[i])
        return n.outputs[2]
    def rum(scala, det=3.):
        n = A('TexNoise'); L(co, n.inputs['Vector']); n.inputs['Scale'].default_value = scala; n.inputs['Detail'].default_value = det; return n.outputs[0]
    def foto(quale, scala):
        import glob
        t = A('TexImage', projection='BOX', projection_blend=.35); t.image = bpy.data.images.load(glob.glob(sabbia_dir + '/*_2K_' + quale + '.jpg')[0], check_existing=True); t.image.colorspace_settings.name = 'Non-Color'
        q = A('Mapping'); L(co, q.inputs[0]); q.inputs['Scale'].default_value = (scala,) * 3; L(q.outputs[0], t.inputs[0]); return t.outputs[0]
    co = A('TexCoord').outputs['Object']; x = A('SeparateXYZ'); L(co, x.inputs[0]); g = A('NewGeometry'); punta = g.outputs['Pointiness']; nz = A('SeparateXYZ'); L(g.outputs['Normal'], nz.inputs[0])
    onda = mate('MULTIPLY', mate('SUBTRACT', rum(.55, 2), .5), .34); r = A('ValToRGB'); L(mate('ADD', mate('DIVIDE', x.outputs[2], alto), onda), r.inputs[0]); r.color_ramp.interpolation = 'EASE'
    while len(r.color_ramp.elements) < len(STRATI): r.color_ramp.elements.new(.5)
    for e, (p, c) in zip(r.color_ramp.elements, STRATI): e.position = p; e.color = (*c, 1)
    macchie = mesc(fascia(rum(2.2), .35, .7), (.80, .80, .84), (1.14, 1.10, 1.04)); c = mesc(1., r.outputs[0], macchie, 'MULTIPLY')
    c = mesc(mate('MULTIPLY', fascia(punta, .496, .462), .80), c, (.040, .008, .010))                       # solchi
    c = mesc(mate('MULTIPLY', fascia(punta, .515, .56), .55), c, (.700, .300, .140))                            # spigoli consumati
    sopra = mate('MULTIPLY', fascia(mate('ADD', nz.outputs[2], mate('MULTIPLY', mate('SUBTRACT', rum(3.5), .5), .5)), .72, .95), velo); c = mesc(sopra, c, SABBIA)
    grana = foto('BaseColor', .8); gb = A('RGBToBW'); L(grana, gb.inputs[0]); c = mesc(1., c, mesc(fascia(gb.outputs[0], .25, .65), (.82, .82, .82), (1.12, 1.12, 1.12)), 'MULTIPLY')
    b = A('BsdfPrincipled'); L(c, b.inputs['Base Color']); L(mate('SUBTRACT', mate('ADD', .84, mate('MULTIPLY', sopra, .1)), mate('MULTIPLY', fascia(punta, .51, .56), .14)), b.inputs['Roughness'])
    h = A('Bump'); h.inputs['Strength'].default_value = .5; h.inputs['Distance'].default_value = .012; L(mate('ADD', foto('Displacement', .8), mate('MULTIPLY', rum(16, 4), .9)), h.inputs['Height']); L(h.outputs[0], b.inputs['Normal'])
    L(b.outputs[0], A('OutputMaterial').inputs[0]); return m


def sabbia(oggetto, sabbia_dir, nome='M_SabbiaNuova'):
    """Desert Sand (Megascans) a terra, portata alla nostra sabbia arancio: la foto da' solo il chiaro e scuro."""
    import glob
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); A = lambda t: nt.nodes.new('ShaderNode' + t); L = nt.links.new
    co = A('TexCoord').outputs['Object']; q = A('Mapping'); L(co, q.inputs[0]); q.inputs['Scale'].default_value = (.7,) * 3
    def foto(k):
        t = A('TexImage'); t.image = bpy.data.images.load(glob.glob(sabbia_dir + '/*_2K_' + k + '.jpg')[0], check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; L(q.outputs[0], t.inputs[0]); return t.outputs[0]
    g = A('RGBToBW'); L(foto('BaseColor'), g.inputs[0]); r = A('ValToRGB'); L(g.outputs[0], r.inputs[0]); e = r.color_ramp.elements
    e[0].position = .30; e[0].color = (.46, .115, .014, 1); e[1].position = .70; e[1].color = (.82, .290, .045, 1)
    w = A('TexWave'); w.bands_direction = 'Y'; w.inputs['Scale'].default_value = 1.1; w.inputs['Distortion'].default_value = 5; w.inputs['Detail Scale'].default_value = .6; L(co, w.inputs['Vector'])
    b1 = A('Bump'); b1.inputs['Distance'].default_value = .03; b1.inputs['Strength'].default_value = .35; L(w.outputs[1], b1.inputs['Height'])
    b2 = A('Bump'); b2.inputs['Distance'].default_value = .012; b2.inputs['Strength'].default_value = .6; L(foto('Displacement'), b2.inputs['Height']); L(b1.outputs[0], b2.inputs['Normal'])
    b = A('BsdfPrincipled'); b.inputs['Roughness'].default_value = .93; L(r.outputs[0], b.inputs['Base Color']); L(b2.outputs[0], b.inputs['Normal']); L(b.outputs[0], A('OutputMaterial').inputs[0])
    oggetto.data.materials.clear(); oggetto.data.materials.append(m); return m


# ---- VIA DI MEZZO (2026-12-30): "nostra" aveva perso il dettaglio fine e sembrava a bassa risoluzione. Qui restano mesh, UV e mappe 4K della scansione.
def dettaglio(cartella, uscita, raggio=90):
    """Dalla foto: solo il dettaglio fine (foto / foto sfocata), grigio 0,5 = neutro. Cosi' la tinta la decidiamo noi e la grana resta nitida."""
    import glob, os
    os.makedirs(uscita, exist_ok=True); f = uscita + '/T_Roccia_dettaglio.png'
    im = bpy.data.images.load(glob.glob(cartella + '/*_BaseColor.jpg')[0], check_existing=True); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a)
    g = a.reshape(h, w, 4)[:, :, :3] @ np.array([.3, .59, .11], np.float32)
    def sfoca(x):
        for asse in (0, 1):
            for _ in range(3):
                p = [(0, 0), (0, 0)]; p[asse] = (raggio + 1, raggio); c = np.cumsum(np.pad(x, p, mode='edge').astype(np.float64), asse); n = 2 * raggio + 1
                x = ((np.take(c, range(n, c.shape[asse]), asse) - np.take(c, range(0, c.shape[asse] - n), asse)) / n).astype(np.float32)
        return x
    d = (g / (sfoca(g) + 1e-4) * .5).clip(0, 1); o = np.ones((h, w, 4), np.float32); o[:, :, :3] = d[:, :, None]
    n = bpy.data.images.get('T_Roccia_dettaglio') or bpy.data.images.new('T_Roccia_dettaglio', w, h, is_data=True); n.pixels.foreach_set(o.ravel()); n.filepath_raw = f; n.file_format = 'PNG'; n.save(); return f


def mezza(sorgente, nome, cartella, det, perno, grande=1.35, esagera=1.3, scala=.2587, zero=.7684, piano=0, tondo=1, normale=.8, strati=.5, fine=1.0, alto=4.0):
    """`strati` = quanto la tinta e' nostra (0 = foto, 1 = tutta nostra); `fine` = forza del dettaglio della foto; `normale` = forza delle crepe."""
    import glob
    for x in [x for x in bpy.data.objects if x.name.startswith(nome)]: bpy.data.objects.remove(x)
    s = bpy.data.objects[sorgente]; o = s.copy(); o.data = s.data.copy(); o.name = o.data.name = nome; bpy.context.scene.collection.objects.link(o); o.hide_render = False
    im = lambda k: bpy.data.images.load(glob.glob(cartella + '/*_' + k + '.jpg')[0], check_existing=True)
    r = im('Displacement'); r.colorspace_settings.name = 'Non-Color'; t = bpy.data.textures.get('rilievo') or bpy.data.textures.new('rilievo', 'IMAGE'); t.image = r
    _mod(o, 'SUBSURF', subdivision_type='SIMPLE', levels=1); _mod(o, 'DISPLACE', texture=t, texture_coords='UV', strength=scala * esagera, mid_level=zero)
    p, c = _punti(o), np.array(perno); q = ((p[:, 2] - c[2]) / .30).clip(0, 1); q = (q * q * (3 - 2 * q))[:, None]; p = p + (p - c) * (grande - 1) * q
    if piano: p = _spiana(o, p, giri=piano, soglia=.30, passi=10)
    _metti(o, _liscia(o, p, tondo)); o.data.shade_smooth()
    m = bpy.data.materials.get('M_' + nome) or bpy.data.materials.new('M_' + nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    A = lambda k: nt.nodes.new('ShaderNode' + k)
    def tex(i, dati=True):
        n = A('TexImage'); n.image = i
        if dati: i.colorspace_settings.name = 'Non-Color'
        return n.outputs[0]
    def mesc(f, a, b, tipo='MIX'):
        n = A('Mix'); n.data_type = 'RGBA'; n.blend_type = tipo
        for i, x in ((0, f), (6, a), (7, b)):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            elif isinstance(x, tuple): n.inputs[i].default_value = (*x, 1)
            else: L(x, n.inputs[i])
        return n.outputs[2]
    def mate(op, a, b):
        n = A('Math'); n.operation = op
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    co = A('TexCoord').outputs['Object']; x = A('SeparateXYZ'); L(co, x.inputs[0]); u = A('TexNoise'); L(co, u.inputs['Vector']); u.inputs['Scale'].default_value = .55
    v = A('ValToRGB'); L(mate('ADD', mate('DIVIDE', x.outputs[2], alto), mate('MULTIPLY', mate('SUBTRACT', u.outputs[0], .5), .34)), v.inputs[0]); v.color_ramp.interpolation = 'EASE'
    while len(v.color_ramp.elements) < len(STRATI): v.color_ramp.elements.new(.5)
    for e, (a, b) in zip(v.color_ramp.elements, STRATI): e.position = a; e.color = (*b, 1)
    d = tex(bpy.data.images.load(det, check_existing=True)); k = A('Gamma'); L(d, k.inputs[0]); k.inputs[1].default_value = 1.0
    doppio = mesc(1., d, (2., 2., 2.), 'MULTIPLY'); doppio = mesc(fine, (1., 1., 1.), doppio)
    nostra = mesc(1., v.outputs[0], doppio, 'MULTIPLY')
    h = A('HueSaturation'); L(tex(im('BaseColor'), False), h.inputs['Color']); h.inputs['Hue'].default_value = .497; h.inputs['Saturation'].default_value = 1.35; h.inputs['Value'].default_value = 1.0
    c = mesc(strati, h.outputs[0], nostra); c = mesc(.75, c, tex(im('AO')), 'MULTIPLY')
    b = A('BsdfPrincipled'); L(c, b.inputs['Base Color']); L(tex(im('Roughness')), b.inputs['Roughness']); n = A('NormalMap'); n.inputs[0].default_value = normale; L(tex(im('Normal')), n.inputs[1]); L(n.outputs[0], b.inputs['Normal'])
    nt.nodes.remove(k); L(b.outputs[0], A('OutputMaterial').inputs[0]); o.data.materials.clear(); o.data.materials.append(m)
    return dict(triangoli=sum(len(f.vertices) - 2 for f in o.data.polygons), misure=[round(z, 2) for z in o.dimensions])


# ---- PRONTA PER IL GIOCO: la 3, "a meta'", scelta dall'utente il 2026-12-30
SCELTA = dict(perno=(.17, -.66, 2.45), grande=1.45, esagera=1.7, normale=.6, strati=.75, fine=.8, piano=3, tondo=3)


def pronta(sorgente, cartella, det, gioco, asset='roccia_bilico', nome='SM_RocciaBilico', lato=4096):
    """Rifa' la roccia scelta, salva BC (tinta gia' mescolata), N (attenuata, DirectX) e ORM sulle UV della scansione, mette una gonna sotto la sabbia ed esporta in cm."""
    import glob, os
    r = mezza(sorgente, nome, cartella, det, **SCELTA); o = bpy.data.objects[nome]; T = f'{gioco}/03_texture/asset/{asset}'; M = f'{gioco}/02_modelli/ambienti/{asset}'; [os.makedirs(x, exist_ok=True) for x in (T, M)]; base = T + '/T_' + nome[3:] + '_'
    def leggi(k):
        i = bpy.data.images.load(glob.glob(cartella + '/*_' + k + '.jpg')[0], check_existing=True); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(h, w, 4)
    def scrivi(k, a):
        n = 'T_' + nome[3:] + '_' + k; i = bpy.data.images.get(n)
        if i: bpy.data.images.remove(i)
        h, w = a.shape[:2]; i = bpy.data.images.new(n, w, h, is_data=True); i.pixels.foreach_set(a.astype(np.float32).ravel()); i.filepath_raw = base + k + '.png'; i.file_format = 'PNG'; i.save()
    # verso del verde: in OpenGL la superficie che sale verso l'alto della texture ha il verde sotto 0,5
    n, d = leggi('Normal'), leggi('Displacement')[:, :, 0]; g = np.gradient(d, axis=0); f = np.abs(g) < .02; segno = float(np.corrcoef(g[f][::7], n[:, :, 1][f][::7])[0, 1])
    v = n[:, :, :3] * 2 - 1; v[:, :, :2] *= SCELTA['normale']; v /= np.linalg.norm(v, axis=2, keepdims=True) + 1e-9
    if segno < 0: v[:, :, 1] *= -1
    n[:, :, :3] = v * .5 + .5; scrivi('N', n)
    q = np.ones_like(n); q[:, :, 0] = leggi('AO')[:, :, 0]; q[:, :, 1] = leggi('Roughness')[:, :, 0]; q[:, :, 2] = 0; scrivi('ORM', q)
    # tinta: si cuoce solo il colore, senza luce
    nt = o.data.materials[0].node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); u = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(b.inputs['Base Color'].links[0].from_socket, e.inputs[0]); nt.links.new(e.outputs[0], u.inputs[0])
    k = 'T_' + nome[3:] + '_BC'; i = bpy.data.images.get(k)
    if i: bpy.data.images.remove(i)
    i = bpy.data.images.new(k, lato, lato); t = nt.nodes.new('ShaderNodeTexImage'); t.image = i; nt.nodes.active = t; sc = bpy.context.scene; s = sc.cycles.samples; sc.cycles.samples = 4; _attiva(o); bpy.ops.object.bake(type='EMIT', margin=24, use_clear=True); sc.cycles.samples = s
    i.filepath_raw = base + 'BC.png'; i.file_format = 'PNG'; i.save(); nt.links.new(b.outputs[0], u.inputs[0]); nt.nodes.remove(e); nt.nodes.remove(t)
    # gonna: il bordo aperto scende sotto la sabbia
    bm = bmesh.new(); bm.from_mesh(o.data); x = bmesh.ops.extrude_edge_only(bm, edges=[y for y in bm.edges if y.is_boundary])['geom']
    for y in x:
        if isinstance(y, bmesh.types.BMVert): y.co.z = -.8
    bm.to_mesh(o.data); bm.free(); o.data.shade_smooth()
    # materiale finale: solo le tre texture, come in Unreal
    m = bpy.data.materials.get('M_' + nome[3:]) or bpy.data.materials.new('M_' + nome[3:]); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); A = lambda z: nt.nodes.new('ShaderNode' + z); L = nt.links.new
    def tx(z):
        a = A('TexImage'); a.image = bpy.data.images['T_' + nome[3:] + '_' + z]; a.image.colorspace_settings.name = 'sRGB' if z == 'BC' else 'Non-Color'; return a.outputs[0]
    b = A('BsdfPrincipled'); L(tx('BC'), b.inputs['Base Color']); a = A('SeparateColor'); L(tx('ORM'), a.inputs[0]); L(a.outputs[1], b.inputs['Roughness'])
    a = A('SeparateColor'); L(tx('N'), a.inputs[0]); w = A('Math'); w.operation = 'SUBTRACT'; w.inputs[0].default_value = 1; L(a.outputs[1], w.inputs[1]); c = A('CombineColor'); L(a.outputs[0], c.inputs[0]); L(w.outputs[0], c.inputs[1]); L(a.outputs[2], c.inputs[2]); z = A('NormalMap'); L(c.outputs[0], z.inputs[1]); L(z.outputs[0], b.inputs['Normal']); L(b.outputs[0], A('OutputMaterial').inputs[0])
    o.data.materials.clear(); o.data.materials.append(m)
    # in centimetri, come gli altri pezzi del gioco
    from mathutils import Matrix
    c = o.copy(); c.data = o.data.copy(); c.matrix_world = Matrix(); sc.collection.objects.link(c); o.name = nome + '_'; c.name = nome; c.data.transform(Matrix.Scale(100, 4)); U = sc.unit_settings.scale_length; sc.unit_settings.scale_length = .01; _attiva(c)
    bpy.ops.export_scene.fbx(filepath=f'{M}/{nome}.fbx', use_selection=True, object_types={'MESH'}, axis_forward='-Y', axis_up='Z', apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', mesh_smooth_type='FACE', use_tspace=False, bake_anim=False)
    r['cm'] = [round(z, 1) for z in c.dimensions]; bpy.data.objects.remove(c); o.name = nome; sc.unit_settings.scale_length = U; r['verso_verde'] = segno; return r
