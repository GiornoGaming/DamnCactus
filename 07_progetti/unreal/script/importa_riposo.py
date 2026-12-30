"""Porta nel gioco la mano che non lavora: riposo, passo, i due giochetti da fermo e la moneta.
Si lancia con lancia_editor.ps1 -Script importa_riposo.py ; prima: riposo.py in Blender (tutto() e poi esporta())"""
import unreal, json, traceback, os
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script"
exec((_p / "importa_cactus_mano.py").read_text(encoding="utf-8").split("PASSI = [")[0]); ESITO = ESITO.with_name("importa_riposo.json")
MO = f"{G}/Oggetti/moneta"
def clip_riposo():
    s = EAL.load_asset(f"{MA}/SK_Mano")
    for n in ("Riposo", "Passo", "Moneta", "Tamburella"):
        importa(RADICE / f"05_animazioni/clip/mano/A_Mano_{n}.fbx", MA, fbx("clip", s.skeleton)); a = EAL.load_asset(f"{MA}/A_Mano_{n}"); esito[n] = a and [round(a.get_play_length(), 3), unreal.AnimationLibrary.get_num_frames(a)]
        if a: EAL.save_loaded_asset(a, False)
def moneta():
    o = fbx("statica"); o.static_mesh_import_data.vertex_color_import_option = unreal.VertexColorImportOption.REPLACE; importa(RADICE / "02_modelli/props/moneta/SM_Moneta.fbx", MO, o)
    m = nuovo("M_Moneta", MO); c = E(m, "VertexColor", -700, 0); q = E(m, "Power", -500, 0, const_exponent=2.2); esito["colore"] = MEL.connect_material_expressions(c, "", q, "Base"); MEL.connect_material_property(q, "", MP.MP_BASE_COLOR);      # i colori arrivano come numeri da schermo: senza la potenza la moneta e' slavata
    MEL.connect_material_property(E(m, "Constant", -500, 200, r=.55), "", MP.MP_METALLIC); MEL.connect_material_property(E(m, "Constant", -500, 300, r=.42), "", MP.MP_ROUGHNESS); chiudi(m)
    s = EAL.load_asset(f"{MO}/SM_Moneta"); s.set_material(0, m); EAL.save_loaded_asset(s, False); esito["SM_Moneta"] = misura(f"{MO}/SM_Moneta")
PASSI = [p for p in (("Arrivano i gesti della mano a riposo", clip_riposo), ("Arriva la moneta", moneta)) if not os.environ.get("SOLO") or p[1].__name__ == os.environ["SOLO"]]
exec((_p / "passi_editor.py").read_text(encoding="utf-8"))
