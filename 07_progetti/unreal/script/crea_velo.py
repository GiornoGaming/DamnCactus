"""M_TargaAccesa: la targhetta dell'oggetto scelto, gialla come un tasto retroilluminato (Accesa da 0 a 1; Lunga e Alta in cm per gli angoli tondi).
M_Velo: il velo scuro che la macchinetta stende sugli oggetti non scelti (overlay material, Velo da 0 a 1). Le targhette non lo hanno.
Si lancia con lancia_editor.ps1 -Script crea_velo.py"""
import unreal, json, traceback, os
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script"
exec((_p / "importa_cactus_mano.py").read_text(encoding="utf-8").split("\ndef buccia():")[0]); ESITO = ESITO.with_name("crea_velo.json")
def velo():
    m = nuovo("M_Velo", f"{G}/Materiali"); m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    MEL.connect_material_property(E(m, "Constant3Vector", -400, 0, constant=unreal.LinearColor(.002, .008, .008, 1)), "", MP.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(E(m, "ScalarParameter", -400, 200, parameter_name="Velo", default_value=0.0), "", MP.MP_OPACITY); chiudi(m); esito["velo"] = m.get_path_name()
def targa():
    m = nuovo("M_TargaAccesa", f"{G}/Materiali"); m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property("two_sided", True)
    uv = E(m, "TextureCoordinate", -900, 0); ing = [("UV", uv)] + [(n, E(m, "ScalarParameter", -900, 100 + 90 * i, parameter_name=n, default_value=v)) for i, (n, v) in enumerate((("Lunga", 16.6), ("Alta", 4.9), ("Accesa", 0.0)))]
    def codice(testo, tipo, y, nomi):
        c = E(m, "Custom", -500, y, code=testo, output_type=tipo); ii = []
        for n in nomi: i = unreal.CustomInput(); i.set_editor_property("input_name", n); ii.append(i)
        c.set_editor_property("inputs", ii); [MEL.connect_material_expressions(e, "", c, n) for n, e in ing if n in nomi]; return c
    F = unreal.CustomMaterialOutputType
    # il giallo tinge cio' che c'e' sotto (spina del prezzo, viti, ruggine restano) e vi aggiunge un po' di luce, piu' forte al centro
    sotto = E(m, "SceneColor", -900, -200); ing.append(("Sotto", sotto)); luce = codice("return saturate(1.0 - 1.6 * length(UV - 0.5)) * float3(0.30, 0.19, 0.02);", F.CMOT_FLOAT3, 0, ("UV",))
    esp = E(m, "EyeAdaptationInverse", -300, 0); esito["luce"] = MEL.connect_material_expressions(luce, "", esp, "LightValueInput")
    tinto = codice("return Sotto.rgb * float3(1.55, 1.18, 0.22);", F.CMOT_FLOAT3, -200, ("Sotto",)); somma = E(m, "Add", -100, 0)
    esito["somma"] = [MEL.connect_material_expressions(tinto, "", somma, "A"), MEL.connect_material_expressions(esp, "", somma, "B")]; MEL.connect_material_property(somma, "", MP.MP_EMISSIVE_COLOR)
    bordo = codice("float2 h = 0.5 * float2(Lunga, Alta); float r = 0.6; float2 q = abs((UV - 0.5) * 2.0 * h) - h + r; float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; return saturate(-d / 0.08) * Accesa;", F.CMOT_FLOAT1, 300, ("UV", "Lunga", "Alta", "Accesa"))
    MEL.connect_material_property(bordo, "", MP.MP_OPACITY); chiudi(m); esito["targa"] = m.get_path_name()
PASSI = [("Si accende la targhetta", targa), ("Nasce il velo scuro della vetrina", velo)]
exec((_p / "passi_editor.py").read_text(encoding="utf-8"))
