"""Il cactus a botte per Unreal. Nel Blender aperto, con cactus_botte_v001.blend: ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns); ns["esporta"]()
Scrive 02_modelli/props/cactus/SM_CactusBotte.fbx (fusto e braccio insieme), SM_Spina_A/B/C.fbx, 03_texture/asset/cactus/T_*, e SpineBotte.inl con le 378 spine per il gioco (centimetri, assi di Unreal).
La scena finisce in centimetri: NON salvare, riaprire il file."""
import bpy, os, json, shutil
from mathutils import Matrix
QUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); GIOCO = os.path.normpath(QUI + '/../../..').replace('\\', '/')
MOD, TEX, SRC = GIOCO + '/02_modelli/props/cactus', GIOCO + '/03_texture/asset/cactus', GIOCO + '/07_progetti/unreal/DamnCactus/Source/DamnCactus'

def esporta():
    O = bpy.data.objects; sc = bpy.context.scene; os.makedirs(MOD, exist_ok=True); os.makedirs(TEX, exist_ok=True); k = bpy.data.collections.new('Uscita'); sc.collection.children.link(k); nuovi = []
    def copia(n): o = O[n].copy(); o.data = o.data.copy(); o.matrix_world = Matrix(); k.objects.link(o); return o
    def solo(*obs):
        for o in sc.objects: o.select_set(False)
        for o in obs: o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
    a, b = copia('SM_CactusBotte'), copia('SM_CactusBotte_Ramo'); solo(a, b); bpy.ops.object.join(); nuovi.append(('SM_CactusBotte', a)); nuovi += [('SM_Spina_' + t, copia('SM_Spina_' + t)) for t in 'ABC']
    sc.unit_settings.scale_length = .01; out = {}
    for n, o in nuovi:
        o.data.transform(Matrix.Scale(100, 4)); o.data.materials[0] = bpy.data.materials.get('Corpo') or bpy.data.materials.new('Corpo'); o.hide_render = False; solo(o)
        bpy.ops.export_scene.fbx(filepath=f'{MOD}/{n}.fbx', use_selection=True, object_types={'MESH'}, axis_forward='-Y', axis_up='Z', apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', mesh_smooth_type='FACE', use_tspace=False, bake_anim=False); out[n] = [round(x, 2) for x in o.dimensions]
    for f in os.listdir(QUI + '/texture'):
        if f.startswith('T_') and f.endswith('.png'): shutil.copyfile(f'{QUI}/texture/{f}', f'{TEX}/{f}')
    L = json.load(open(QUI + '/posizioni_spine.json'))['spine']; q = sorted(x['lunga'] for x in L); s1, s2 = q[int(.60 * len(q))], q[int(.88 * len(q))]      # 60 su cento piccole, 28 medie, 12 grandi
    with open(SRC + '/SpineBotte.inl', 'w', newline='\n') as f:
        f.write('// Scritto da 07_progetti/blender/cactus/prepara_unreal.py: non si modifica a mano.\n// base (cm), direzione, lunghezza (cm), giro (rad), modello, taglia\n')
        for x in L: bx, by, bz = x['base']; dx, dy, dz = x['dir']; l = x['lunga']; f.write(f"{{ {bx*100:.3f}f, {-by*100:.3f}f, {bz*100:.3f}f, {dx:.4f}f, {-dy:.4f}f, {dz:.4f}f, {l*100:.2f}f, {x['giro']:.3f}f, {x['tipo']}, {0 if l < s1 else 1 if l < s2 else 2} }},\n")
    out['spine'] = len(L); return out
