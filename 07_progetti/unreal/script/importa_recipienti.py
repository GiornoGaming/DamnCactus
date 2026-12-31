"""Porta in Unreal secchio, tanica e cisterna (da Tripo, puliti in Blender; file da pubblica_tripo.py). lancia_editor.ps1 -Script importa_recipienti.py
Urta solo il corpo: manico, tappo, catenella, volantino, manopola e vetro si muovono senza spingere chi gioca."""
import unreal
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script"
exec((_p / "importa_oggetti.py").read_text(encoding="utf-8").split("SOLO = os.environ")[0].replace("__file__", "None")); ESITO = ESITO.with_name("importa_recipienti.json")
def vetro_liscio(d):      # niente texture: come M_Vetro in cisterna_v001.blend
    m = nuovo("M_VetroCisterna", d); m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    MEL.connect_material_property(E(m, "Constant3Vector", -500, 0, constant=unreal.LinearColor(.85, .92, .92, 1)), "", MP.MP_BASE_COLOR)
    for v, p, y in ((.12, MP.MP_OPACITY, 200), (.08, MP.MP_ROUGHNESS, 350)): MEL.connect_material_property(E(m, "Constant", -500, y, r=v), "", p)
    return chiudi(m)
# Col sole del deserto il metallo pieno diventa quasi nero: qui si schiarisce il colore dove c'e' metallo e si abbassa il riflesso (chiaro, metallo). Le texture non cambiano.
RESA = {"secchio": (1.5, .55), "tanica": (1.4, .55), "cisterna": (1.35, .65)}
def resa(c, d, T):
    m = EAL.load_asset(f"{d}/M_{c.capitalize()}"); o = camp(m, T["ORM"], -900, 1000); b = camp(m, T["BC"], -900, 1300); ch, me = (E(m, "ScalarParameter", -900, y, parameter_name=n, default_value=v) for n, v, y in (("Chiaro", RESA[c][0], 1550), ("Metallo", RESA[c][1], 1650)))
    x = E(m, "Multiply", -500, 1000); u = E(m, "Constant", -700, 1500, r=1.0); l = E(m, "LinearInterpolate", -500, 1450); k = E(m, "Multiply", -300, 1300); q = E(m, "Saturate", -150, 1300)
    ok = [MEL.connect_material_expressions(*z) for z in ((o, "B", x, "A"), (me, "", x, "B"), (u, "", l, "A"), (ch, "", l, "B"), (o, "B", l, "Alpha"), (b, "RGB", k, "A"), (l, "", k, "B"), (k, "", q, ""))]; MEL.connect_material_property(x, "", MP.MP_METALLIC); MEL.connect_material_property(q, "", MP.MP_BASE_COLOR); chiudi(m); esito[f"{c} resa"] = [all(ok), RESA[c]]
def solo_resa(c): d = f"{OG}/{c}"; n = c.capitalize(); T = {s: f"{d}/T_{n}_{s}" for s in ("BC", "N", "ORM")}; materiale(f"M_{n}", d, T); resa(c, d, T); esito[f"{c} urti"] = {a.split(".")[-1]: ME.get_convex_collision_count(EAL.load_asset(a)) for a in EAL.list_assets(d, False) if "/SM_" in a}
def recipiente(c):
    d = f"{OG}/{c}"; n = c.capitalize(); T = {s: tex(RADICE / f"03_texture/asset/{c}/T_{n}_{s}.png", d) for s in ("BC", "N", "ORM")}; m = {"Corpo": materiale(f"M_{n}", d, T)}; resa(c, d, T); L = {}
    if c == "cisterna": m["Vetro"] = vetro_liscio(d)
    for f in sorted((PROPS / c).glob("SM_*.fbx")): s = modello(f, d, m, f.stem == f"SM_{n}"); L[f.stem] = [s.get_num_triangles(0), misura(f"{d}/{f.stem}"), [str(x.get_editor_property("material_interface").get_name()) for x in s.get_editor_property("static_materials")]]
    esito[c] = L; esito[f"{c} montato"] = len(oggetto(c)); esito[f"{c} texture"] = [EAL.load_asset(x).blueprint_get_size_x() for x in T.values()]
PASSI = [(f"Arriva {c}", (lambda c=c: recipiente(c))) for c in RECIPIENTI]
if os.environ.get("SOLO") == "resa": PASSI = [(f"Resa di {c}", (lambda c=c: solo_resa(c))) for c in RECIPIENTI]      # -Solo resa
exec((_p / "passi_editor.py").read_text(encoding="utf-8"))
