"""Porta in Unreal gli animali di script/animali.json e li mette nel livello L_ProvaAnimali (copia di L_ProvaSpina, che non cambia).
UnrealEditor.exe DamnCactus.uproject -ExecCmds="py <questo file>" ; variabile ANIMALI=Armadillo,Cinghiale per farne solo alcuni (il livello si rifa' sempre con quelli gia' importati). Prima: _comuni/animale_unreal.py in Blender."""
import unreal, json, traceback, os
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script"
exec((_p / "importa_cactus_mano.py").read_text(encoding="utf-8").split("PASSI = [")[0])
ESITO = ESITO.with_name("importa_animali.json"); PROVA = f"{G}/Maps/L_ProvaAnimali"; TUTTI = json.loads((_p / "animali.json").read_text(encoding="utf-8")); CHI = [n for n in os.environ.get("ANIMALI", ",".join(TUTTI)).split(",") if n]

def vetro(dove, colore=(.75, .88, .9), opaco=.22):
    m = nuovo("M_Vetro", dove); m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); m.set_editor_property("used_with_skeletal_mesh", True)
    MEL.connect_material_property(E(m, "Constant3Vector", -900, 0, constant=unreal.LinearColor(*colore, 1)), "", MP.MP_BASE_COLOR); MEL.connect_material_property(E(m, "Constant", -900, 200, r=opaco), "", MP.MP_OPACITY); MEL.connect_material_property(E(m, "Constant", -900, 300, r=.08), "", MP.MP_ROUGHNESS); return chiudi(m)
def tex(f, dove):
    TC = unreal.TextureCompressionSettings; importa(f, dove); t = EAL.load_asset(f"{dove}/{f.stem}"); s = f.stem.rsplit("_", 1)[1]; t.set_editor_property("srgb", s == "BC"); t.set_editor_property("compression_settings", {"BC": TC.TC_DEFAULT, "N": TC.TC_NORMALMAP, "ORM": TC.TC_MASKS}[s])
    if s == "N": t.set_editor_property("flip_green_channel", False)
    EAL.save_loaded_asset(t, False); return f"{dove}/{f.stem}"
def pelo(m, N, c, D, b):
    """Stoffe: dove T_<Nome>_Pelo e' chiara la materia prende la luce di taglio come tela e lana (modello Cloth), dove e' scura resta liscia. Senza quella texture il materiale non cambia."""
    f = RADICE / f"03_texture/asset/{c}/T_{N}_Pelo.png"; m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_CLOTH if f.exists() else unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    if not f.exists(): return
    importa(f, D); t = EAL.load_asset(f"{D}/{f.stem}"); t.set_editor_property("srgb", False); t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS); EAL.save_loaded_asset(t, False)
    d = E(m, "Desaturation", -560, 0); MEL.connect_material_expressions(b, "RGB", d, ""); MEL.connect_material_expressions(E(m, "Constant", -760, 120, r=.55), "", d, "Fraction"); MEL.connect_material_property(d, "", MP.MP_BASE_COLOR)  # il sole caldo del deserto faceva virare il nero al marrone
    k = E(m, "Multiply", -560, 900, const_b=.6); MEL.connect_material_expressions(camp(m, f"{D}/{f.stem}", -900, 900), "R", k, "A"); MEL.connect_material_property(k, "", MP.MP_CUSTOM_DATA0)
    MEL.connect_material_property(E(m, "Constant3Vector", -900, 1150, constant=unreal.LinearColor(.050, .045, .040, 1)), "", MP.MP_SUBSURFACE_COLOR); MEL.connect_material_property(E(m, "Constant", -900, 1300, r=.3), "", MP.MP_SPECULAR)
def animale(N):
    c, D = N.lower(), f"{G}/{N}"; TC = unreal.TextureCompressionSettings
    for s in ("BC", "N", "ORM"):
        importa(RADICE / f"03_texture/asset/{c}/T_{N}_{s}.png", D); t = EAL.load_asset(f"{D}/T_{N}_{s}"); t.set_editor_property("srgb", s == "BC"); t.set_editor_property("compression_settings", {"BC": TC.TC_DEFAULT, "N": TC.TC_NORMALMAP, "ORM": TC.TC_MASKS}[s])
        if s == "N": t.set_editor_property("flip_green_channel", False)
        EAL.save_loaded_asset(t, False)
    m = nuovo(f"M_{N}", D); m.set_editor_property("used_with_skeletal_mesh", True); m.set_editor_property("two_sided", bool(TUTTI.get(N, {}).get("due_facce"))); b = base(m, *(f"{D}/T_{N}_{s}" for s in ("BC", "N", "ORM"))); MEL.connect_material_property(b, "RGB", MP.MP_BASE_COLOR); pelo(m, N, c, D, b); chiudi(m)
    importa(RADICE / f"02_modelli/personaggi/{c}/SK_{N}.fbx", D, fbx("pelle")); s = EAL.load_asset(f"{D}/SK_{N}"); mm = s.get_editor_property("materials")
    altri = {}
    if (RADICE / f"03_texture/asset/{c}/T_{N}_Pezzi_BC.png").exists():
        P = {s_: tex(RADICE / f"03_texture/asset/{c}/T_{N}_Pezzi_{s_}.png", D) for s_ in ("BC", "ORM")}; p = nuovo(f"M_{N}_Pezzi", D); p.set_editor_property("used_with_skeletal_mesh", True); MEL.connect_material_property(base(p, P["BC"], None, P["ORM"], .5), "RGB", MP.MP_BASE_COLOR); altri = {"Corpo1": chiudi(p), "Corpo2": vetro(D, opaco=.08)}
    for i, x in enumerate(mm): x.set_editor_property("material_interface", altri.get(str(x.get_editor_property("material_slot_name"))) or EAL.load_asset(f"{D}/M_{N}")); mm[i] = x
    s.set_editor_property("materials", mm); EAL.save_loaded_asset(s, False); EAL.save_loaded_asset(s.skeleton, False); e = esito[N] = dict(misure=misura(f"{D}/SK_{N}"), clip={}); A = unreal.AnimationLibrary
    for f in sorted((RADICE / f"05_animazioni/clip/{c}").glob("A_*.fbx")):
        importa(f, D, fbx("clip", s.skeleton)); a = EAL.load_asset(f"{D}/{f.stem}"); e["clip"][f.stem] = a and [round(a.get_play_length(), 4), len(A.get_animation_track_names(a))]
        if a: EAL.save_loaded_asset(a, False)
def ingombro(N):
    """Il motore aggiorna l'ombra solo dentro l'ingombro: chi si piega (il serpente) o si alza (l'armadillo) deve averlo largo quanto e' lungo."""
    s = EAL.load_asset(f"{G}/{N}/SK_{N}"); zero = unreal.Vector(0, 0, 0)
    for k in ("positive_bounds_extension", "negative_bounds_extension"): s.set_editor_property(k, zero)
    b = s.get_bounds().box_extent; m = max(b.x, b.y, b.z); v = unreal.Vector(m - b.x, m - b.y, m - b.z)
    for k in ("positive_bounds_extension", "negative_bounds_extension"): s.set_editor_property(k, v)
    EAL.save_loaded_asset(s, False); b = s.get_bounds().box_extent; esito[f"ingombro {N}"] = [round(q, 1) for q in (b.x, b.y, b.z)]
def vecchie(N):
    """Clip che non servono piu' (il venditore non cammina e non porge: aspetta e vende)."""
    for c in {"Venditore": ("camminata", "porge")}.get(N, ()):
        p = f"{G}/{N}/A_{N}_{c}"
        if EAL.does_asset_exist(p) and not EAL.find_package_referencers_for_asset(p, False): esito[f"via {c}"] = EAL.delete_asset(p)
def presa(a, p):
    """L'oggetto in bocca: z e x dicono come sta il modello negli assi dell'animale (avanti, destra, su), punto e' dove lo stringono i denti, nel modello."""
    K = unreal.MathLibrary; V = lambda v: unreal.Vector(*map(float, v)); M = lambda v, s: unreal.Vector(v.x * s, v.y * s, v.z * s); s = p["scala"]; gira = lambda x, z: K.make_rot_from_zx(V(z), V(x)); m = EAL.load_asset(p["mesh"]); assert m, p["mesh"]
    al = unreal.Rotator(roll=0, pitch=float(p.get("alza", 0)), yaw=0); g = K.compose_rotators(gira(p["x"], p["z"]), al); a.set_editor_property("preso", m); a.set_editor_property("osso_presa", p["osso"]); a.set_editor_property("clip_presa", p["clip"] or "None"); a.set_editor_property("scala_preso", s); a.set_editor_property("giro_preso", g); a.set_editor_property("posto_preso", M(K.greater_greater_vector_rotator(V(p["punto"]), g), -s))
    a.set_editor_property("punto_presa", V(p.get("sposta", (0, 0, 0)))); a.set_editor_property("luce", float(p.get("luce", 0))); a.set_editor_property("posto_luce", V(p.get("posto_luce", (0, 0, 0))))
    if p["clip"]: t = gira(p["terra_x"], p["terra_z"]); f = K.greater_greater_vector_rotator(V(p["punto"]), t); a.set_editor_property("giro_terra", t); a.set_editor_property("terra_preso", unreal.Vector(p["terra"][0] - f.x * s, p["terra"][1] - f.y * s, p["terra"][2])); a.set_editor_property("quando_prende", p["prende"]); a.set_editor_property("morsi", p["morsi"]); a.set_editor_property("quando_finisce", p["finisce"])
def metti_animale(att, N, d, J, k, x, y, yaw):
    fuori = d.get("sparsi", 0) * ((k * 0.618) % 1 * 2 - 1) if k else 0      # le formiche non vanno sulla stessa riga perfetta
    a = att.spawn_actor_from_class(unreal.load_class(None, "/Script/DamnCactus.Animale"), unreal.Vector(x + fuori, y, 0), unreal.Rotator(roll=0, pitch=0, yaw=yaw)); a.set_actor_label(f"Animale_{N}_{k}"); atti = []
    for t in d["atti"]:
        u = unreal.Atto(); u.set_editor_property("clip", t[0]); u.set_editor_property("volte", t[1]); u.set_editor_property("velocita", J[t[0]].get("velocita_cm_s", 0.0) * t[2]); u.set_editor_property("passi", [float(q) * t[2] for q in J[t[0]].get("passi_cm_s", [])] if len(t) > 2 else []); u.set_editor_property("giro", float(t[3]) if len(t) > 3 else 0.0); atti.append(u)
    a.set_editor_property("nome", N); a.set_editor_property("atti", atti); a.set_editor_property("piedi", d["piedi"]); a.set_editor_property("osso_carico", d.get("osso_carico", "None")); a.set_editor_property("ritardo", k * d.get("ritardo", 0.0)); a.set_editor_property("sfuma", d.get("sfuma", 0.15)); presa(a, d["presa"]) if "presa" in d else None; a.set_editor_property("clip_incontro", d.get("incontro", "None")); a.set_editor_property("sguardo", {k_: float(v_) for k_, v_ in d.get("sguardo", {}).items()}); a.rerun_construction_scripts() if hasattr(a, "rerun_construction_scripts") else None
    return a
def livello():
    liv = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); att = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if not EAL.does_asset_exist(PROVA): esito["copia"] = bool(EAL.duplicate_asset(MAPPA, PROVA)); EAL.save_asset(PROVA, False)
    esito["aperto"] = liv.load_level(PROVA); nome = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name(); assert nome == "L_ProvaAnimali", nome      # mai toccare il livello del gioco
    for a in att.get_all_level_actors():
        if a.get_actor_label().startswith(("Cactus_", "Scatola", "Partenza", "Animale_")): att.destroy_actor(a)
    messi = []
    for N, d in TUTTI.items():
        if not EAL.does_asset_exist(f"{G}/{N}/SK_{N}"): continue
        ingombro(N); J = json.loads((RADICE / f"02_modelli/personaggi/{N.lower()}/{N.lower()}.json").read_text())["clip"]
        for k in range(d.get("quanti", 1)):
            x, y = d["posto"]; a = metti_animale(att, N, d, J, k, x + k * d.get("passo", [0, 0])[0], y + k * d.get("passo", [0, 0])[1], d.get("yaw", 0)); messi.append(a.get_actor_label())
    p = att.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-60, 60, 100), unreal.Rotator(roll=0, pitch=0, yaw=0)); p.set_actor_label("Partenza"); esito["messi"] = messi; vista((-60, 60, 110), -12, 0); liv.save_current_level()

PASSI = [(f"Arriva {n}", (lambda n=n: animale(n))) for n in CHI] + [("Preparo il livello degli animali", livello)] + [(f"Via le clip vecchie di {n}", (lambda n=n: vecchie(n))) for n in CHI if n == "Venditore"]
stato = {"i": 0, "t": 3.0}
def scrivi(): ESITO.write_text(json.dumps(esito, indent=1, ensure_ascii=False), encoding="utf-8")
def giro(dt):
    stato["t"] -= dt
    if stato["t"] > 0: return
    if stato["i"] >= len(PASSI):
        unreal.unregister_slate_post_tick_callback(stato["c"]); esito["fine"] = True; scrivi(); unreal.log("ANIMALI PRONTI")
        if os.environ.get("CHIUDI"): unreal.SystemLibrary.quit_editor()
        return
    t, f = PASSI[stato["i"]]; stato["i"] += 1; unreal.log(f"=== {t}")
    try: f(); esito[f"ok {t}"] = True
    except Exception: esito[f"ERRORE {t}"] = traceback.format_exc(); unreal.log_error(traceback.format_exc())
    scrivi(); stato["t"] = 1.0
scrivi(); stato["c"] = unreal.register_slate_post_tick_callback(giro)
