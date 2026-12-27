"""Porta in Unreal il picchio (pelle, cinque clip, texture) e i pezzi del saguaro; crea i materiali; fa il livello di prova L_ProvaPicchio copiando L_ProvaSpina, che non cambia.
Si lancia con l'editor che resta aperto: UnrealEditor.exe DamnCactus.uproject -ExecCmds="py <questo file>"
Gli attrezzi (import, materiali, vista) sono quelli di importa_cactus_mano.py. Prima: picchio/prepara_unreal.py in Blender e saguaro_posti.py."""
import unreal, json, traceback
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script" / "importa_cactus_mano.py"
exec(_p.read_text(encoding="utf-8").split("PASSI = [")[0])
ESITO = ESITO.with_name("importa_picchio.json"); PI, SA = f"{G}/Picchio", f"{G}/Saguaro"; PROVA = f"{G}/Maps/L_ProvaPicchio"

def texture():
    TC = unreal.TextureCompressionSettings
    for f, dove in [(RADICE / f"03_texture/asset/picchio/T_Picchio_{s}.png", PI) for s in ("BC", "N", "ORM")] + [(RADICE / f"03_texture/asset/cactus/T_CactusSaguaro_{s}.png", SA) for s in ("BC", "N", "ORM")]:
        importa(f, dove); t = EAL.load_asset(f"{dove}/{f.stem}"); s = f.stem.rsplit("_", 1)[1]; t.set_editor_property("srgb", s == "BC"); t.set_editor_property("compression_settings", {"BC": TC.TC_DEFAULT, "N": TC.TC_NORMALMAP, "ORM": TC.TC_MASKS}[s])
        if s == "N": t.set_editor_property("flip_green_channel", False)
        EAL.save_loaded_asset(t, False)
def materiali():
    m = nuovo("M_Picchio", PI); m.set_editor_property("used_with_skeletal_mesh", True); b = base(m, *(f"{PI}/T_Picchio_{s}" for s in ("BC", "N", "ORM"))); MEL.connect_material_property(b, "RGB", MP.MP_BASE_COLOR); chiudi(m)
    m = nuovo("M_CactusSaguaro", SA); b = base(m, *(f"{SA}/T_CactusSaguaro_{s}" for s in ("BC", "N", "ORM"))); MEL.connect_material_property(b, "RGB", MP.MP_BASE_COLOR); chiudi(m)
    m = nuovo("M_SpinaCalda", SA); m.set_editor_property("used_with_instanced_static_meshes", True); b = base(m, f"{CA}/T_Spina_BC", ruv=.45); t = E(m, "Constant3Vector", -900, 200, constant=unreal.LinearColor(1, .86, .60, 1)); x = E(m, "Multiply", -400, 0); MEL.connect_material_expressions(b, "RGB", x, "A"); MEL.connect_material_expressions(t, "", x, "B"); MEL.connect_material_property(x, "", MP.MP_BASE_COLOR); chiudi(m)
def saguaro():
    me = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for n in ["SM_Saguaro_" + x for x in ("Ceppo", "Fusto", "Medio", "Grande", "Piccolo")] + ["SM_Ciuffo12_" + x for x in "ABC"]:
        importa(RADICE / f"02_modelli/props/cactus/{n}.fbx", SA, fbx("statica")); s = EAL.load_asset(f"{SA}/{n}"); c = "Ciuffo" in n; s.set_material(0, EAL.load_asset(f"{SA}/" + ("M_SpinaCalda" if c else "M_CactusSaguaro")))
        if not c: me.remove_collisions(s); me.add_simple_collisions(s, unreal.ScriptCollisionShapeType.NDOP18)
        EAL.save_loaded_asset(s, False); esito[n] = misura(f"{SA}/{n}")
def picchio():
    importa(RADICE / "02_modelli/personaggi/picchio/SK_Picchio.fbx", PI, fbx("pelle")); s = EAL.load_asset(f"{PI}/SK_Picchio"); mm = s.get_editor_property("materials")
    for i, x in enumerate(mm): x.set_editor_property("material_interface", EAL.load_asset(f"{PI}/M_Picchio")); mm[i] = x
    s.set_editor_property("materials", mm); EAL.save_loaded_asset(s, False); EAL.save_loaded_asset(s.skeleton, False)
    r = unreal.AnimPose() if False else None; esito["SK_Picchio"] = dict(misure=misura(f"{PI}/SK_Picchio"), materiali=[str(x.get_editor_property("material_interface").get_name()) for x in s.get_editor_property("materials")], scheletro=s.skeleton.get_path_name())
def clip():
    s = EAL.load_asset(f"{PI}/SK_Picchio"); esito["clip"] = {}; A = unreal.AnimationLibrary
    for f in sorted((RADICE / "05_animazioni/clip/picchio").glob("A_*.fbx")):
        importa(f, PI, fbx("clip", s.skeleton)); a = EAL.load_asset(f"{PI}/{f.stem}")
        if a: esito["clip"][f.stem] = [round(a.get_play_length(), 4), A.get_num_frames(a), sorted(str(n) for n in A.get_animation_track_names(a))[:3], len(A.get_animation_track_names(a))]; EAL.save_loaded_asset(a, False)
        else: esito["clip"][f.stem] = None
def livello():
    liv = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); att = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if not EAL.does_asset_exist(PROVA): esito["copia"] = bool(EAL.duplicate_asset(MAPPA, PROVA)); EAL.save_asset(PROVA, False)      # senza salvarla non si apre
    esito["aperto"] = liv.load_level(PROVA); nome = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name(); assert nome == "L_ProvaPicchio", nome      # mai toccare il livello del gioco
    for a in att.get_all_level_actors():
        if a.get_actor_label().startswith(("Cactus_", "Scatola", "Partenza", "Saguaro", "Picchio")): att.destroy_actor(a)
    def metti(cl, n, p, yaw=0): a = att.spawn_actor_from_class(cl, unreal.Vector(*p), unreal.Rotator(roll=0, pitch=0, yaw=yaw)); a.set_actor_label(n); return a
    s = metti(unreal.load_class(None, "/Script/DamnCactus.Saguaro"), "Saguaro", (0, 0, 0), 148)      # girato perche' il picchio lavori al sole
    p = metti(unreal.load_class(None, "/Script/DamnCactus.Picchio"), "Picchio", (0, 300, 150)); p.set_editor_property("cactus", s); p.set_editor_property("lato", 240.0); p.set_editor_property("curva", -1.0)
    metti(unreal.PlayerStart, "Partenza", (-241, -65, 100), 15); vista((-262, -70, 126), -4, 15); liv.save_current_level()      # non save_directory: riscriverebbe anche gli asset del gioco gia' a posto

PASSI = [("Porto le immagini di picchio e saguaro", texture), ("Preparo i materiali", materiali), ("Arriva il saguaro con i suoi ciuffi di spine", saguaro), ("Arriva il picchio", picchio), ("Arrivano i suoi cinque movimenti", clip), ("Preparo il livello di prova del picchio", livello)]
import os; PASSI = [p for p in PASSI if os.environ.get("SOLO", p[1].__name__) == p[1].__name__]      # SOLO=livello rifa' un passo solo
stato = {"i": 0, "t": 3.0}
def scrivi(): ESITO.write_text(json.dumps(esito, indent=1, ensure_ascii=False), encoding="utf-8")
def giro(dt):
    stato["t"] -= dt
    if stato["t"] > 0: return
    if stato["i"] >= len(PASSI): unreal.unregister_slate_post_tick_callback(stato["c"]); esito["fine"] = True; scrivi(); unreal.log("PICCHIO PRONTO"); return
    t, f = PASSI[stato["i"]]; stato["i"] += 1; unreal.log(f"=== {t}")
    try: f(); esito[f"ok {t}"] = True
    except Exception: esito[f"ERRORE {t}"] = traceback.format_exc(); unreal.log_error(traceback.format_exc())
    scrivi(); stato["t"] = 1.0
scrivi(); stato["c"] = unreal.register_slate_post_tick_callback(giro)
