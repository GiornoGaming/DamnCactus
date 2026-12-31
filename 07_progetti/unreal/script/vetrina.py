"""L_Vetrina: tutti i modelli insieme, da girare a piedi (copia di L_ProvaSpina, che non cambia). lancia_editor.ps1 -Script vetrina.py
Si guarda verso +X. Fila davanti: attrezzi, macchinetta, ritrovamenti di Konver. Dietro: i cactus. A sinistra (Y negative): gli animali. In fondo a destra: il venditore."""
import unreal, os
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script"
exec((_p / "importa_animali.py").read_text(encoding="utf-8").split("\nPASSI = [")[0]); exec((_p / "oggetti_dati.py").read_text(encoding="utf-8")); ESITO = ESITO.with_name("vetrina.json"); VT = f"{G}/Maps/L_Vetrina"; RT = f"{G}/Ritrovamenti"; K = unreal.MathLibrary; CL = lambda n: unreal.load_class(None, f"/Script/DamnCactus.{n}")
NOMI = {"cannuccia": "Cannuccia", "borraccia": "Borraccia", "pinzette": "Pinzette", "coltellino": "Coltellino", "sega": "Sega", "pettine": "Pettine", "nastro": "Nastro", "pinza": "Pinza", "rullo": "Rullo", "rasoio": "Rasoio", "epilatore": "Epilatore", "aspiraspine": "Aspiraspine", "aspiraspine_bocca": "Bocca aspiraspine", "decespugliatore": "Decespugliatore", "motosega": "Motosega", "sacchetto": "Sacchetto", "setaccio": "Setaccio", "rastrello": "Rastrello"}; RACCOLTA = ("sacchetto", "setaccio", "rastrello")
att = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V = lambda *p: unreal.Vector(*map(float, p)); dentro = {}
def apri():
    liv = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not EAL.does_asset_exist(VT): esito["copia"] = bool(EAL.duplicate_asset(MAPPA, VT)); EAL.save_asset(VT, False)
    esito["aperto"] = liv.load_level(VT); nome = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name(); assert nome == "L_Vetrina", nome      # mai toccare il livello del gioco
    for a in att.get_all_level_actors():
        if a.get_actor_label().startswith(("Cactus_", "Scatola", "Macchinetta", "Partenza", "V_")): att.destroy_actor(a)
    m = nuovo("M_Espositore", f"{G}/Materiali"); MEL.connect_material_property(E(m, "Constant3Vector", -400, 0, constant=unreal.LinearColor(.42, .27, .15, 1)), "", MP.MP_BASE_COLOR); MEL.connect_material_property(E(m, "Constant", -400, 200, r=.85), "", MP.MP_ROUGHNESS); chiudi(m)
def metti(cl, n, p, yaw=0, rot=None): a = att.spawn_actor_from_class(cl, V(*p), rot or unreal.Rotator(roll=0, pitch=0, yaw=yaw)); a.set_actor_label("V_" + n); a.set_folder_path("Vetrina"); return a
def cubo(n, p, s, rot=None): a = metti(unreal.StaticMeshActor, n, p, 0, rot); c = a.static_mesh_component; c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Cube")); c.set_material(0, EAL.load_asset(f"{G}/Materiali/M_Espositore")); a.set_actor_scale3d(V(*[x / 100 for x in s])); return a
def scritta(t, p, alto=7, yaw=180, rot=None): a = metti(unreal.TextRenderActor, "Nome_" + t, p, yaw, rot); c = a.text_render; c.set_text(t); c.set_world_size(alto); c.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER); c.set_vertical_alignment(unreal.VerticalTextAligment.EVRTA_TEXT_CENTER); c.set_text_render_color(unreal.Color(r=250, g=226, b=180, a=255)); return a
def montato(n, pezzi, gruppi=(), p=(0, 0, 0), yaw=0, urta=True, lontano=None, periodo=5., cat=False):
    a = metti(CL("Montato"), n, p, yaw); a.set_editor_property("pezzi", pezzi); a.set_editor_property("gruppi", list(gruppi)); a.set_editor_property("urta", urta); a.set_editor_property("periodo", periodo)
    if lontano: a.set_editor_property("lontano", lontano)
    if cat: catena(a)
    a.set_actor_location(V(*p), False, False); return a      # lo spostamento lo fa rimontare con i pezzi
def attrezzi(solo=()):      # quelli per raccogliere stanno a sinistra della fila: a destra c'e' la macchinetta
    for i, c in enumerate(ATTREZZI):
        if solo and c not in solo: continue
        y = -780 + i * 120 if c not in RACCOLTA else -900 - 120 * RACCOLTA.index(c); a = montato(c, oggetto(c), p=(500, y, 0), yaw=0 if c == "sega" else 90, cat=c == "motosega"); o, b = a.get_actor_bounds(False); alto = b.z * 2; base = 92 if alto < 45 else 70 if alto < 90 else 30; cubo("Base_" + c, (500, y, base / 2), (62, 78, base)); a.set_actor_location(V(500 - (o.x - 500), y - (o.y - y), base - (o.z - b.z) + .1), False, False); dentro[c] = [round(v * 2, 1) for v in (b.x, b.y, b.z)]; scritta(NOMI[c], (468, y, base - 9), 6.5)
    a = metti(CL("Macchinetta"), "macchinetta", (520, 1010, 0), 90); a.set_editor_property("pezzi", oggetto("macchinetta")); a.set_editor_property("merci", merci()); a.set_actor_location(V(520, 1010, 0), False, False)
def cactus():
    for f, x, nomi in (("fico", 1500, "Fico d'India"), ("cholla", 2150, "Cholla"), ("saguaro", 3000, "Saguaro")):
        for i, q in enumerate("ABC"):
            pz, gr, n = pianta(f, q); s = EAL.load_asset(f"{G}/Saguaro/SM_Saguaro_{q}_Lontano") if f == "saguaro" else None; y = (i - 1) * (520 if f != "saguaro" else 780); a = montato(f"{f}_{q}", pz, gr, (x, y, 0), 40 * i, lontano=s); o, b = a.get_actor_bounds(False); dentro[f"{f}_{q}"] = [n] + [round(v * 2) for v in (b.x, b.y, b.z)]
        scritta(nomi, (x - 170, -260 if f != "saguaro" else -390, 26), 24)
    s = metti(CL("Saguaro"), "SaguaroDelPicchio", (1900, -1500, 0), 148); p = metti(CL("Picchio"), "Picchio", (1900, -1200, 150)); p.set_editor_property("cactus", s); p.set_editor_property("lato", 240.0); p.set_editor_property("curva", -1.0)
    for i, (x, y, r, g) in enumerate(((1050, -1000, 3, 1.25), (1050, 760, 4, 1.6))): c = metti(CL("CactusProva"), f"Uovo_{i}", (x, y, 0), 180); c.set_editor_property("rami", r); c.set_editor_property("grandezza", g); c.set_editor_property("seme", 11 + i)
# I fogli contengono la storia e non sono nel repository: senza, la vetrina si fa lo stesso
FOGLI = EAL.does_asset_exist(f"{G}/Ritrovamenti/MI_Foglietto_02")
def ritrovamenti():
    def carta(forma, foglio, c, su, dx, inc, piano=.4):      # sul piano inclinato: c = centro del piano, su e dx lungo il piano, inc = gradi da terra
        r = math.radians(inc); al = (math.cos(r), 0, math.sin(r)); no = (-math.sin(r), 0, math.cos(r)); p = [c[k] + al[k] * su + (dx if k == 1 else 0) + no[k] * piano for k in range(3)]; a = metti(unreal.StaticMeshActor, "Foglio_" + foglio, p, 0, K.make_rot_from_xy(V(0, 1, 0), V(-al[0], 0, -al[2]))); m = a.static_mesh_component; m.set_static_mesh(EAL.load_asset(f"{RT}/SM_{forma}")); i = EAL.load_asset(f"{RT}/MI_{foglio}"); assert i, foglio; m.set_material(0, i); m.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    def piano(n, c, alto, largo, inc): r = math.radians(inc); cubo("Piano_" + n, (c[0] + math.sin(r) * 3, c[1], c[2] - math.cos(r) * 3), (alto, largo, 6), unreal.Rotator(roll=0, pitch=inc, yaw=0))
    if FOGLI: fogli(carta, piano)
    cubo("Base_mangianastri", (500, 1930, 46), (62, 78, 92)); montato("mangianastri", oggetto("mangianastri"), p=(500, 1930, 92.1), yaw=90, periodo=8.); scritta("Mangianastri", (468, 1930, 83), 6.5)
def fogli(carta, piano):
    c = (520, 1310, 100); piano("Foglietti", c, 70, 170, 38); f = [(2, ""), (4, ""), (6, "B"), (10, ""), (12, ""), (15, ""), (18, ""), (21, ""), (24, ""), (25, "P")]
    for i, (n, t) in enumerate(f): carta({"": "Foglietto", "B": "Biglietto", "P": "Foglietto_Piegato"}[t], f"Foglietto_{n:02d}", c, 15 if i < 5 else -14, -64 + (i % 5) * 32, 38)
    c = (540, 1530, 130); piano("Documenti", c, 118, 200, 78)
    for i, n in enumerate((3, 7, 11, 14, 16, 20)): carta("Documento", f"Documento_{n:02d}", c, 48, -80 + i * 32, 78, 8.6); carta("Documento", f"Documento_{n:02d}_Strappato", c, 4, -80 + i * 32, 78, 8.6)
    c = (520, 1780, 100); piano("Giornali", c, 112, 170, 42)
    for i, n in enumerate((1, 8, 13, 17, 22)): carta("Giornale", f"Giornale_{n:02d}", c, 27 if i < 3 else -26, -54 + (i % 3) * 54 + (0 if i < 3 else 27), 42)
def recipienti():
    """Le riserve d'acqua, in fondo a destra: secchio e tanica sul piedistallo, la cisterna su una base bassa."""
    for c, nome, y, largo, base in (("secchio", "Secchio", 2090, 78, 80), ("tanica", "Tanica", 2215, 78, 62), ("cisterna", "Cisterna", 2400, 150, 30)): cubo("Base_" + c, (500, y, base / 2), (62 if largo < 100 else 84, largo, base)); a = montato(c, oggetto(c), p=(500, y, base + .1), yaw=90, periodo=6.); o, b = a.get_actor_bounds(False); dentro[c] = [round(v * 2, 1) for v in (b.x, b.y, b.z)]; scritta(nome, (467 if largo < 100 else 456, y, base - 9), 6.5)
def solo_recipienti():
    """Solo le riserve d'acqua e il giro di camera, il resto del livello non si tocca."""
    liv = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); liv.load_level(VT); nome = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name(); assert nome == "L_Vetrina", nome
    via = {"V_Giro", "V_Partenza"} | {f"V_{p}{n}" for c in RECIPIENTI for p, n in (("", c), ("Base_", c), ("Nome_", c.capitalize()))}
    for a in att.get_all_level_actors():
        if a.get_actor_label() in via: att.destroy_actor(a)
    recipienti(); giro_camera(); vista((250, 2230, 150), -12, 0)
# La roccia nasce da una scansione di Fab e non e' nel repository: senza, la vetrina si fa lo stesso
def rocce():
    if not EAL.does_asset_exist(f"{G}/Rocce/SM_RocciaBilico"): return
    a = metti(unreal.StaticMeshActor, "RocciaBilico", (2000, 2300, -12), 90); a.static_mesh_component.set_static_mesh(EAL.load_asset(f"{G}/Rocce/SM_RocciaBilico"))
    c = metti(CL("CactusProva"), "Uovo_roccia", (1500, 2120, 0), 180); c.set_editor_property("rami", 3); c.set_editor_property("grandezza", 1.25); c.set_editor_property("seme", 23); scritta("Roccia in bilico", (1640, 2420, 26), 24)
def vivi():
    for N, posti, yaw in (("Armadillo", [(600, -1500)], 90), ("Cinghiale", [(700, -2500)], 90), ("Serpente", [(-300, -1500)], 90), ("Scorpione", [(200, -1010)], 90), ("Formica", [(140, -1180)] * 9, 90), ("Venditore", [(1000, 1150)], 195)):
        d = TUTTI[N]; J = json.loads((RADICE / f"02_modelli/personaggi/{N.lower()}/{N.lower()}.json").read_text())["clip"]
        for k, (x, y) in enumerate(posti): a = metti_animale(att, N, d, J, k, x, y, yaw); a.set_actor_label(f"V_{N}_{k}"); a.set_folder_path("Vetrina")
def giro_camera():
    g = metti(CL("Giro"), "Giro", (0, 0, 0)); L = []; CHI_E = {x.get_actor_label(): x for x in att.get_all_level_actors()}
    for n, da, a, gd, ga, s, c, *segui in (
        ("Insieme", (-900, -900, 330), (-650, 500, 260), (900, -300, 60), (1100, 400, 80), 6, 60),
        ("Attrezzi_1", (345, -800, 122), (345, -300, 122), (500, -770, 99), (500, -290, 99), 10, 42), ("Attrezzi_2", (345, -300, 122), (345, 180, 122), (500, -290, 100), (500, 200, 100), 10, 42), ("Attrezzi_3", (255, 260, 140), (255, 770, 135), (500, 290, 108), (500, 770, 100), 11, 46),
        ("Macchinetta", (180, 900, 150), (230, 1090, 140), (520, 1010, 105), (520, 1010, 100), 9, 46),
        ("Foglietti", (400, 1270, 172), (400, 1350, 172), (520, 1270, 100), (520, 1350, 100), 5, 50), ("Documenti", (390, 1480, 165), (390, 1580, 150), (540, 1480, 150), (540, 1580, 140), 5, 50), ("Giornali", (380, 1740, 200), (380, 1820, 190), (520, 1750, 100), (520, 1810, 100), 5, 52), ("Mangianastri", (440, 1890, 128), (445, 1955, 126), (500, 1930, 95), (500, 1930, 95), 5, 42),
        ("Fico", (1060, -620, 150), (1060, 540, 165), (1500, -560, 65), (1500, 540, 65), 8, 52), ("Cholla", (1700, -620, 170), (1700, 560, 185), (2150, -560, 85), (2150, 540, 85), 8, 54), ("Saguaro", (2330, -900, 190), (2330, 820, 215), (3000, -800, 165), (3000, 790, 165), 9, 50),
        ("Picchio", (-190, -150, 45), (-170, -190, 30), (0, 0, 0), (0, 0, 0), 14, 42, "Picchio"), ("Armadillo", (-230, -120, 75), (-240, 20, 80), (0, 0, 18), (0, 0, 18), 24, 40, "Armadillo_0"), ("Cinghiale", (-290, -150, 100), (-300, 30, 105), (0, 0, 33), (0, 0, 33), 30, 42, "Cinghiale_0"),
        ("Serpente", (-150, -95, 62), (-160, 0, 66), (0, 0, 7), (0, 0, 7), 24, 46, "Serpente_0"), ("Scorpione", (-40, -20, 18), (-42, 4, 17), (0, 0, 4), (0, 0, 4), 18, 40, "Scorpione_0"), ("Formiche", (-22, -10, 11), (-24, 2, 10), (0, 0, 1), (0, 0, 1), 10, 44, "Formica_4"), ("Venditore", (-340, -180, 150), (-370, 50, 140), (0, 0, 90), (0, 0, 90), 20, 56, "Venditore_0"),
        ("Lontano", (2300, 700, 260), (-1500, 1200, 420), (3000, 100, 200), (2600, 0, 120), 9, 55), ("Roccia", (900, 1900, 170), (1150, 2650, 170), (2000, 2280, 190), (2000, 2300, 200), 8, 60),
        ("Recipienti", (330, 2060, 150), (330, 2240, 130), (500, 2090, 92), (500, 2220, 88), 9, 46), ("Cisterna", (330, 2300, 110), (330, 2500, 75), (500, 2385, 70), (500, 2410, 66), 9, 50)):
        if not FOGLI and n in ("Foglietti", "Documenti", "Giornali") or n == "Roccia" and not EAL.does_asset_exist(f"{G}/Rocce/SM_RocciaBilico"): continue
        t = unreal.Tappa(); [t.set_editor_property(k, v) for k, v in (("nome", n), ("da", V(*da)), ("a", V(*a)), ("guarda_da", V(*gd)), ("guarda_a", V(*ga)), ("secondi", float(s)), ("campo", float(c)))]; segui and t.set_editor_property("segui", CHI_E["V_" + segui[0]]); L.append(t)
    g.set_editor_property("tappe", L); metti(unreal.PlayerStart, "Partenza", (-250, 0, 100), 0); vista((-600, -300, 260), -10, 10)
def macchinetta():
    """Solo la macchinetta e gli attrezzi per raccogliere, il resto del livello non si tocca."""
    liv = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); liv.load_level(VT); nome = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name(); assert nome == "L_Vetrina", nome
    via = {"V_macchinetta"} | {f"V_{p}{n}" for c in RACCOLTA for p, n in (("", c), ("Base_", c), ("Nome_", NOMI[c]))}
    for a in att.get_all_level_actors():
        if a.get_actor_label() in via: att.destroy_actor(a)
    attrezzi(RACCOLTA)
def salva(): esito["dentro"] = dentro; esito["attori"] = len(att.get_all_level_actors()); esito["salvato"] = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
PASSI = [("Apro la vetrina", apri), ("Gli attrezzi e la macchinetta", attrezzi), ("I cactus e il picchio", cactus), ("I ritrovamenti di Konver", ritrovamenti), ("Le riserve d'acqua", recipienti), ("Animali e venditore", vivi), ("Le rocce", rocce), ("Il giro di camera", giro_camera), ("Salvo la vetrina", salva)]
if os.environ.get("SOLO") == "macchinetta": PASSI = [("La macchinetta e gli attrezzi per raccogliere", macchinetta), ("Salvo la vetrina", salva)]      # -Solo macchinetta
if os.environ.get("SOLO") == "recipienti": PASSI = [("Le riserve d'acqua", solo_recipienti), ("Salvo la vetrina", salva)]      # -Solo recipienti
exec((_p / "passi_editor.py").read_text(encoding="utf-8"))
