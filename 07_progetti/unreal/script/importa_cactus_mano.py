"""Porta in Unreal i cactus (tondo del primo livello e botte), le spine, la mano con le sue clip e le maglie della catena; crea i materiali; rimette i tre cactus nel livello.
Si lancia con l'editor che resta aperto: UnrealEditor.exe DamnCactus.uproject -ExecCmds="py <questo file>" (con -ExecutePythonScript si chiude prima di cominciare)
Va un passo ogni tanto, con la vista che si sposta: chi guarda vede arrivare i pezzi. Prima si prepara tutto con prepara_unreal.py di cactus e mano (Blender)."""
import unreal, json, traceback
from pathlib import Path

RADICE = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parents[2]
G = "/Game/DamnCactus"; CA, MA = f"{G}/Cactus", f"{G}/Mano"; MAPPA = f"{G}/Maps/L_ProvaSpina"
EAL, MEL = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
strumenti = unreal.AssetToolsHelpers.get_asset_tools()
ESITO = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())) / "importa_cactus_mano.json"; esito = {}
MP = unreal.MaterialProperty

def importa(f, dove, opz=None):
    t = unreal.AssetImportTask(); t.filename, t.destination_path, t.automated, t.replace_existing, t.save = str(f), dove, True, True, True
    if opz: t.options = opz
    strumenti.import_asset_tasks([t]); return [str(x) for x in t.imported_object_paths]

def fbx(tipo, scheletro=None):
    o = unreal.FbxImportUI(); o.import_materials = o.import_textures = False; o.automated_import_should_detect_type = False; o.create_physics_asset = False
    if tipo == "statica":
        o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH; o.import_mesh = True; o.import_as_skeletal = False; d = o.static_mesh_import_data; d.combine_meshes = True; d.auto_generate_collision = False; d.generate_lightmap_u_vs = False
        d.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    elif tipo == "pelle":
        o.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH; o.import_mesh = True; o.import_as_skeletal = True; o.import_animations = False; o.skeletal_mesh_import_data.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    else:
        o.mesh_type_to_import = unreal.FBXImportType.FBXIT_ANIMATION; o.import_mesh = False; o.import_as_skeletal = True; o.import_animations = True; o.skeleton = scheletro
    return o

def texture():
    for cart, dove in (("cactus", CA), ("mano", MA)):
        for f in sorted((RADICE / "03_texture" / "asset" / cart).glob("T_*.png")):
            importa(f, dove); t = EAL.load_asset(f"{dove}/{f.stem}"); s = f.stem.rsplit("_", 1)[1]
            t.set_editor_property("srgb", s == "BC")
            t.set_editor_property("compression_settings", {"BC": unreal.TextureCompressionSettings.TC_DEFAULT, "N": unreal.TextureCompressionSettings.TC_NORMALMAP, "ORM": unreal.TextureCompressionSettings.TC_MASKS, "M": unreal.TextureCompressionSettings.TC_MASKS}[s])
            if s == "N": t.set_editor_property("flip_green_channel", False)      # sono gia' DirectX
            EAL.save_loaded_asset(t, False)

def nuovo(nome, dove):
    p = f"{dove}/{nome}"
    if EAL.does_asset_exist(p): m = EAL.load_asset(p); MEL.delete_all_material_expressions(m)
    else: m = strumenti.create_asset(nome, dove, unreal.Material, unreal.MaterialFactoryNew())
    return m
def E(m, cl, x, y, **k):
    e = MEL.create_material_expression(m, getattr(unreal, "MaterialExpression" + cl), x, y)
    for a, b in k.items(): e.set_editor_property(a, b)
    return e
def camp(m, t, x, y):
    tx = EAL.load_asset(t); s = unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if t.endswith("_BC") else unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if t.endswith("_N") else unreal.MaterialSamplerType.SAMPLERTYPE_MASKS
    return E(m, "TextureSample", x, y, texture=tx, sampler_type=s)
def base(m, bc, n=None, orm=None, ruv=.4):
    b = camp(m, bc, -900, 0)
    if n: MEL.connect_material_property(camp(m, n, -900, 300), "RGB", MP.MP_NORMAL)
    if orm: o = camp(m, orm, -900, 600); [MEL.connect_material_property(o, k, p) for k, p in (("R", MP.MP_AMBIENT_OCCLUSION), ("G", MP.MP_ROUGHNESS), ("B", MP.MP_METALLIC))]
    else: MEL.connect_material_property(E(m, "Constant", -900, 600, r=ruv), "", MP.MP_ROUGHNESS)
    return b
def chiudi(m): MEL.recompile_material(m); EAL.save_loaded_asset(m, False); return m

def buccia():
    m = nuovo("M_CactusBotte", CA); b = base(m, f"{CA}/T_CactusBotte_BC", f"{CA}/T_CactusBotte_N", f"{CA}/T_CactusBotte_ORM"); # bevuto con la cannuccia il rametto si asciuga: verde piu' giallo e spento (Secco da 0 a 1, un materiale per rametto)
    q = E(m, "ScalarParameter", -900, 160, parameter_name="Secco", default_value=0.0); a = E(m, "Custom", -500, 0, code="float l = dot(C, float3(0.3, 0.6, 0.1)); return lerp(C, l * float3(1.25, 1.02, 0.52), saturate(S) * 0.72);", output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3); ii = []
    for n in ("C", "S"): i = unreal.CustomInput(); i.set_editor_property("input_name", n); ii.append(i)
    a.set_editor_property("inputs", ii); esito["secco"] = [MEL.connect_material_expressions(b, "RGB", a, "C"), MEL.connect_material_expressions(q, "", a, "S")]; MEL.connect_material_property(a, "", MP.MP_BASE_COLOR)
    # la buccia si tende attorno alla spina tirata: 1,7 cm di raggio, come nell'anteprima di Blender
    P = E(m, "WorldPosition", -900, 1000); d = E(m, "VectorParameter", -900, 1150, parameter_name="TiraDove"); v = E(m, "VectorParameter", -900, 1350, parameter_name="TiraVerso"); k = E(m, "ScalarParameter", -900, 1550, parameter_name="TiraCm", default_value=0.0)
    try: P.set_editor_property("world_position_shader_offset", unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    except Exception as ex: esito["wpo"] = str(ex)
    c = E(m, "Custom", -500, 1100, code="float3 r = P - Dove; return Verso * Cm * exp(-dot(r, r) / (1.7 * 1.7));", output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ing = []
    for n in ("P", "Dove", "Verso", "Cm"): i = unreal.CustomInput(); i.set_editor_property("input_name", n); ing.append(i)
    c.set_editor_property("inputs", ing)
    dd = E(m, "ComponentMask", -700, 1150, r=True, g=True, b=True, a=False); vv = E(m, "ComponentMask", -700, 1350, r=True, g=True, b=True, a=False); MEL.connect_material_expressions(d, "", dd, ""); MEL.connect_material_expressions(v, "", vv, "")
    ok = [MEL.connect_material_expressions(x, "", c, n) for x, n in ((P, "P"), (dd, "Dove"), (vv, "Verso"), (k, "Cm"))]; esito["buccia"] = ok; MEL.connect_material_property(c, "", MP.MP_WORLD_POSITION_OFFSET); chiudi(m)

def materiali():
    buccia()
    m = nuovo("M_Spina", CA); b = base(m, f"{CA}/T_Spina_BC", ruv=.35); col = E(m, "VectorParameter", -900, 200, parameter_name="Color", default_value=unreal.LinearColor(1, .42, .05, 1)); l = E(m, "ScalarParameter", -900, 420, parameter_name="Luce", default_value=0.0)
    s = E(m, "Saturate", -650, 420); mx = E(m, "LinearInterpolate", -400, 0); em = E(m, "Multiply", -400, 250); [MEL.connect_material_expressions(*x) for x in ((l, "", s, ""), (b, "RGB", mx, "A"), (col, "", mx, "B"), (s, "", mx, "Alpha"), (col, "", em, "A"), (l, "", em, "B"))]
    MEL.connect_material_property(mx, "", MP.MP_BASE_COLOR); MEL.connect_material_property(em, "", MP.MP_EMISSIVE_COLOR); chiudi(m)
    # chiara = si prende, scura = no: le spine del tronco e quelle finte usano la stessa texture, scurita (stesso colore di dura() in crea_tondo.py)
    m = nuovo("M_SpinaDura", CA); b = base(m, f"{CA}/T_Spina_BC", ruv=.5); t = E(m, "Constant3Vector", -900, 200, constant=unreal.LinearColor(.10, .035, .022, 1)); x = E(m, "Multiply", -400, 0); MEL.connect_material_expressions(b, "RGB", x, "A"); MEL.connect_material_expressions(t, "", x, "B"); MEL.connect_material_property(x, "", MP.MP_BASE_COLOR); chiudi(m)
    m = nuovo("M_ManoPelle", MA); m.set_editor_property("used_with_skeletal_mesh", True); b = base(m, f"{MA}/T_ManoPelle_BC", f"{MA}/T_ManoPelle_N", f"{MA}/T_ManoPelle_ORM"); graffi(m, b); chiudi(m)
    m = nuovo("M_ManoFerro", MA); m.set_editor_property("used_with_skeletal_mesh", True); b = base(m, f"{MA}/T_ManoFerro_BC", f"{MA}/T_ManoFerro_N", f"{MA}/T_ManoFerro_ORM"); MEL.connect_material_property(b, "RGB", MP.MP_BASE_COLOR); chiudi(m)

def graffi(m, colore):
    """La pelle che si graffia: T_ManoGraffi dice dove e a quale puntura appartiene ogni segno; GraffiA e GraffiB quanto e' fresco ognuno dei sei."""
    t = camp(m, f"{MA}/T_ManoGraffi_M", -900, 1000); a = E(m, "VectorParameter", -900, 1250, parameter_name="GraffiA", default_value=unreal.LinearColor(0, 0, 0, 0)); b = E(m, "VectorParameter", -900, 1450, parameter_name="GraffiB", default_value=unreal.LinearColor(0, 0, 0, 0)); ok = []
    def cu(x, y, code, ing, tipo):
        c = E(m, "Custom", x, y, code=code, output_type=tipo); L = []
        for n, _ in ing: i = unreal.CustomInput(); i.set_editor_property("input_name", n); L.append(i)
        c.set_editor_property("inputs", L); ok.extend(MEL.connect_material_expressions(o[0], o[1], c, n) for n, o in ing); return c
    # quanto e' fresco il gruppo di questo punto; ogni guarigione schiarisce prima il rossore, poi i segni
    fr = "int g = (int)floor(saturate(Id) * 6.0); float4 a = float4(A, Aw); float f = g < 4 ? a[clamp(g, 0, 3)] : (g == 4 ? B.x : B.y);"
    ing = [("Id", (t, "B")), ("A", (a, "RGB")), ("Aw", (a, "A")), ("B", (b, "RGB")), ("R", (t, "R")), ("G", (t, "G"))]
    c = cu(-400, 0, fr + " float3 c = lerp(Col, Col * float3(0.95, 0.42, 0.36), saturate(G * f)); return lerp(c, float3(0.20, 0.008, 0.006), saturate(R * sqrt(saturate(f)) * 0.95));", [("Col", (colore, "RGB"))] + ing, unreal.CustomMaterialOutputType.CMOT_FLOAT3); MEL.connect_material_property(c, "", MP.MP_BASE_COLOR)
    o = camp(m, f"{MA}/T_ManoPelle_ORM", -900, 750); c = cu(-400, 500, fr + " return lerp(Ru, 0.22, saturate(R * f));", [("Ru", (o, "G"))] + ing, unreal.CustomMaterialOutputType.CMOT_FLOAT1); MEL.connect_material_property(c, "", MP.MP_ROUGHNESS); esito["graffi"] = ok

def misura(p): b = EAL.load_asset(p).get_bounds(); return [[round(getattr(q, a), 2) for a in "xyz"] for q in (b.origin, b.box_extent)]
def modelli():
    f = RADICE / "02_modelli" / "props"; me = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for dove, mat, nomi in ((CA, "M_CactusBotte", ["SM_CactusBotte", "SM_CactusTondo", "SM_Rametto_A", "SM_Rametto_B", "SM_Rametto_C"]), (CA, "M_Spina", ["SM_Spina_A", "SM_Spina_B", "SM_Spina_C"]), (CA, "M_SpinaDura", ["SM_Spina_G"]), (MA, "M_ManoFerro", ["SM_Maglia_1", "SM_Maglia_2", "SM_Maglia_3"])):
        for n in nomi:
            importa(f / ("cactus" if dove == CA else "mano") / f"{n}.fbx", dove, fbx("statica")); s = EAL.load_asset(f"{dove}/{n}"); s.set_material(0, EAL.load_asset(f"{dove}/{mat}"))
            if mat == "M_CactusBotte": me.remove_collisions(s); me.add_simple_collisions(s, unreal.ScriptCollisionShapeType.NDOP18)
            EAL.save_loaded_asset(s, False); esito[n] = misura(f"{dove}/{n}")
def mano():
    importa(RADICE / "02_modelli/props/mano/SK_Mano.fbx", MA, fbx("pelle")); s = EAL.load_asset(f"{MA}/SK_Mano"); mm = s.get_editor_property("materials"); out = []
    for i, x in enumerate(mm):
        n = str(x.get_editor_property("material_slot_name")); x.set_editor_property("material_interface", EAL.load_asset(f"{MA}/M_ManoFerro" if "erro" in n else f"{MA}/M_ManoPelle")); mm[i] = x; out.append(n)      # mm[i] = x: il ciclo lavora su una copia
    s.set_editor_property("materials", mm); EAL.save_loaded_asset(s, False); esito["SK_Mano"] = dict(slot=out, materiali=[str(x.get_editor_property("material_interface").get_name()) for x in s.get_editor_property("materials")], misure=misura(f"{MA}/SK_Mano"), scheletro=s.skeleton.get_path_name())
def clip():
    s = EAL.load_asset(f"{MA}/SK_Mano"); esito["clip"] = {}
    for f in sorted((RADICE / "05_animazioni/clip/mano").glob("A_*.fbx")):
        importa(f, MA, fbx("clip", s.skeleton)); a = EAL.load_asset(f"{MA}/{f.stem}")
        esito["clip"][f.stem] = a and round(a.get_play_length(), 3)
        if a: EAL.save_loaded_asset(a, False)
def livello():
    liv = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); att = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); n = 0
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() != "L_ProvaSpina": liv.load_level(MAPPA)
    for a in att.get_all_level_actors():
        if a.get_actor_label().startswith("Cactus_"): 
            p, rami, gr, giro = {"Cactus_1": ((340, 0, 0), 3, 1.25, 180), "Cactus_2": ((800, 400, 0), 3, 1.5, 200), "Cactus_3": ((1130, -210, 0), 4, 1.75, 170)}[a.get_actor_label()]      # come in crea_prototipo.py
            a.modify(); a.set_actor_location_and_rotation(unreal.Vector(*p), unreal.Rotator(yaw=giro, pitch=0, roll=0), False, True); a.set_editor_property("rami", rami); a.set_editor_property("grandezza", gr); n += 1
    vista((95, -95, 95), -18, 32); esito["cactus_nel_livello"] = n; liv.save_current_level(); EAL.save_directory(G, False, True)
def vista(p, pitch, yaw):
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector(*p), unreal.Rotator(pitch=pitch, yaw=yaw, roll=0))
    try: unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_invalidate_viewports()
    except Exception: pass

PASSI = [("Porto le immagini di cactus e mano", texture), ("Preparo i materiali", materiali), ("Arrivano il cactus, le spine e la catena", modelli), ("Arriva la mano", mano), ("Arrivano i sei gesti della mano", clip), ("I cactus veri prendono il posto di quelli semplici", livello)]
stato = {"i": 0, "t": 3.0}
def scrivi(): ESITO.write_text(json.dumps(esito, indent=1, ensure_ascii=False), encoding="utf-8")
def giro(dt):
    stato["t"] -= dt
    if stato["t"] > 0: return
    if stato["i"] >= len(PASSI): unreal.unregister_slate_post_tick_callback(stato["c"]); esito["fine"] = True; scrivi(); unreal.log("CACTUS E MANO PRONTI"); return
    t, f = PASSI[stato["i"]]; stato["i"] += 1; unreal.log(f"=== {t}")
    try: f(); esito[f"ok {t}"] = True
    except Exception: esito[f"ERRORE {t}"] = traceback.format_exc(); unreal.log_error(traceback.format_exc())
    scrivi(); stato["t"] = 1.5
vista((95, -95, 95), -18, 32); scrivi(); stato["c"] = unreal.register_slate_post_tick_callback(giro)
