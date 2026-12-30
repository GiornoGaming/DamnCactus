"""Porta in Unreal attrezzi, macchinetta, fico d'India, cholla e le versioni leggere dei cactus, con i materiali. Si lancia con lancia_editor.ps1 -Script importa_oggetti.py ; SOLO=cactus o SOLO=attrezzi per meta' lavoro."""
import unreal, json, traceback, os
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script"
exec((_p / "importa_cactus_mano.py").read_text(encoding="utf-8").split("PASSI = [")[0]); exec((_p / "oggetti_dati.py").read_text(encoding="utf-8"))
ESITO = ESITO.with_name("importa_oggetti.json"); TC = unreal.TextureCompressionSettings; ME = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
def tex(f, dove):
    importa(f, dove); t = EAL.load_asset(f"{dove}/{f.stem}"); s = f.stem.rsplit("_", 1)[1]; t.set_editor_property("srgb", s in "BCVE"); t.set_editor_property("compression_settings", {"BC": TC.TC_DEFAULT, "V": TC.TC_DEFAULT, "N": TC.TC_NORMALMAP, "ORM": TC.TC_MASKS, "E": TC.TC_DEFAULT}[s])
    if s == "N": t.set_editor_property("flip_green_channel", False)
    EAL.save_loaded_asset(t, False); return f"{dove}/{f.stem}"
def materiale(nome, dove, T, istanze=False, tinta=None):
    m = nuovo(nome, dove); m.set_editor_property("used_with_instanced_static_meshes", istanze); b = base(m, T["BC"], T.get("N"), T.get("ORM"), .45)
    if tinta: t = E(m, "Constant3Vector", -900, 200, constant=unreal.LinearColor(*tinta, 1)); x = E(m, "Multiply", -400, 0); MEL.connect_material_expressions(b, "RGB", x, "A"); MEL.connect_material_expressions(t, "", x, "B"); MEL.connect_material_property(x, "", MP.MP_BASE_COLOR)
    else: MEL.connect_material_property(b, "RGB", MP.MP_BASE_COLOR)
    if "E" in T: t = camp(m, T["E"], -900, 900); t.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR); x = E(m, "Multiply", -400, 900); MEL.connect_material_expressions(t, "RGB", x, "A"); MEL.connect_material_expressions(E(m, "Constant", -900, 1150, r=6.0), "", x, "B"); MEL.connect_material_property(x, "", MP.MP_EMISSIVE_COLOR)
    return chiudi(m)
def vetro(dove, V):
    m = nuovo("M_Vetro", dove); m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); t = camp(m, V, -900, 0); t.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    MEL.connect_material_property(t, "RGB", MP.MP_BASE_COLOR); MEL.connect_material_property(t, "A", MP.MP_OPACITY); MEL.connect_material_property(E(m, "Constant", -900, 300, r=.12), "", MP.MP_ROUGHNESS); return chiudi(m)
def modello(f, dove, mat, urta=True, nome=None):
    importa(f, dove, fbx("statica")); s = EAL.load_asset(f"{dove}/{f.stem}")
    for i, x in enumerate(s.get_editor_property("static_materials")): s.set_material(i, mat[str(x.get_editor_property("material_slot_name"))] if isinstance(mat, dict) else mat)
    ME.remove_collisions(s)
    if urta: ME.add_simple_collisions(s, unreal.ScriptCollisionShapeType.NDOP18)
    EAL.save_loaded_asset(s, False); return s
LUMINOSI = ("macchinetta",)      # chi ha una luce accesa nel modello
def attrezzo(c):
    d = f"{OG}/{c}"; n = {"aspiraspine_bocca": "AspiraspineBocca"}.get(c, c.capitalize()); T = {}
    for s in ("BC", "N", "ORM", "V") + (("E",) if c in LUMINOSI else ()):
        f = RADICE / f"03_texture/asset/{c}/T_{n}_{s}.png"
        if f.exists(): T[s] = tex(f, d)
    m = materiale(f"M_{n}", d, T); mm = {"Corpo": m, "Vetro": vetro(d, T["V"])} if "V" in T else m; L = {}
    for f in sorted((PROPS / c).glob("SM_*.fbx")): s = modello(f, d, mm); L[f.stem] = [len(s.get_editor_property("static_materials")), s.get_num_triangles(0)]
    esito[c] = L
def leggera(D, nome, mat):
    """Aggiunge _LOD1 e _LOD2 al modello e dice da quanti metri si vedono."""
    s = EAL.load_asset(f"{G}/{D}/{nome}"); r = [ME.import_lod(s, k, str(PROPS / f"cactus/leggeri/{nome}_LOD{k}.fbx")) for k in (1, 2)]; n = len(s.get_editor_property("static_materials"))
    for i in range(n): s.set_material(i, mat)
    unreal.Montato.distanze(s, [0.0, 6.0, 12.0]); EAL.save_loaded_asset(s, False); esito.setdefault("leggere", {})[nome] = [r, n, [s.get_num_triangles(k) for k in range(s.get_num_lods())], [round(x, 3) for x in ME.get_lod_screen_sizes(s)]]
def famiglia(fam):
    D, pre, _, _, sp = FAMIGLIE[fam]; d = f"{G}/{D}"; T = {s: tex(RADICE / f"03_texture/asset/cactus/T_Cactus{D}_{s}.png", d) for s in ("BC", "N", "ORM")} if fam != "saguaro" else {}
    corpo = materiale(f"M_Cactus{D}", d, T) if T else EAL.load_asset(f"{d}/M_CactusSaguaro"); caldo = EAL.load_asset(f"{G}/Saguaro/M_SpinaCalda")
    if fam == "fico":
        ms = materiale("M_SpinaFico", d, {"BC": f"{CA}/T_Spina_BC"}, True)
        for x in "ABC":
            if not EAL.does_asset_exist(f"{d}/{sp}{x}"): EAL.duplicate_asset(f"{CA}/SM_Spina_{x}", f"{d}/{sp}{x}")
            s = EAL.load_asset(f"{d}/{sp}{x}"); s.set_material(0, ms); EAL.save_loaded_asset(s, False)
        for f in sorted((PROPS / "cactus").glob("SM_Fico_*.fbx")): modello(f, d, corpo)
        return
    if fam == "cholla":
        for f in sorted((PROPS / "cactus").glob("SM_Cholla_*.fbx")): modello(f, d, corpo)
        for x in "ABC": modello(PROPS / f"cactus/{sp}{x}.fbx", d, caldo, False)
    elif not EAL.does_asset_exist(f"{d}/SM_Saguaro_Ferita"): modello(PROPS / "cactus/SM_Saguaro_Ferita.fbx", d, corpo)
    for f in sorted((PROPS / "cactus/leggeri").glob("*_LOD1.fbx")):
        n = f.stem[:-5]
        if n.startswith(pre): leggera(D, n, corpo)
        elif n[:-1] == sp: leggera(D, n, caldo)
    for f in sorted((PROPS / "cactus/leggeri").glob(f"{pre}*_Lontano.fbx")): modello(f, d, {"Corpo": corpo, "Spine": caldo}, False)
def controllo():
    """Quante spine e quanti pezzi per pianta, e che ogni attrezzo si monti."""
    esito["piante"] = {f"{f}_{q}": [len(p := pianta(f, q)) and len(p[0]), p[2], all(z.get_editor_property("mesh") for z in p[0] + p[1])] for f in FAMIGLIE for q in "ABC"}; esito["montati"] = {c: len(oggetto(c)) for c in ATTREZZI + ["macchinetta"]}
def togli_vecchi():
    """Pezzi che non sono piu' nella cartella dei modelli: via anche da Unreal."""
    d = f"{OG}/macchinetta"; ci = {f.stem for f in (PROPS / "macchinetta").glob("SM_*.fbx")}; esito["tolti"] = [a for a in (x.split("/")[-1].split(".")[0] for x in EAL.list_assets(d, False)) if a.startswith("SM_") and a not in ci]
    for a in esito["tolti"]: EAL.delete_asset(f"{d}/{a}")
SOLO = os.environ.get("SOLO", ""); PASSI = ([(f"Arriva {c}", (lambda c=c: attrezzo(c))) for c in ATTREZZI + ["macchinetta"]] if SOLO != "cactus" else []) + ([(f"Arriva il cactus {f}", (lambda f=f: famiglia(f))) for f in FAMIGLIE] if SOLO != "attrezzi" else []) + [("Controllo che tutto si monti", controllo)]
if SOLO.startswith("pezzi:"): PASSI = [(f"Arriva {c}", (lambda c=c: attrezzo(c))) for c in SOLO[6:].split("+")] + [("Via i pezzi vecchi", togli_vecchi)]      # -Solo pezzi:macchinetta+borraccia
exec((_p / "passi_editor.py").read_text(encoding="utf-8"))
