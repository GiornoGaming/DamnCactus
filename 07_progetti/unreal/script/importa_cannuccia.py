"""Porta nel gioco cio' che serve a bere: i due gesti della mano con la cannuccia, i quattro suoni, la goccia, la buccia che si asciuga. Il modello della cannuccia lo porta importa_oggetti.py.
Si lancia con lancia_editor.ps1 -Script importa_cannuccia.py ; prima: presa_cannuccia.py (Blender) e suoni_segnaposto.py"""
import unreal, json, traceback, os
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script"
exec((_p / "importa_cactus_mano.py").read_text(encoding="utf-8").split("PASSI = [")[0]); ESITO = ESITO.with_name("importa_cannuccia.json")
def gesti():
    s = EAL.load_asset(f"{MA}/SK_Mano")
    for n in ("A_Mano_Regge", "A_Mano_Infila"): importa(RADICE / f"05_animazioni/clip/mano/{n}.fbx", MA, fbx("clip", s.skeleton)); a = EAL.load_asset(f"{MA}/{n}"); esito[n] = a and round(a.get_play_length(), 3); EAL.save_loaded_asset(a, False)
def suoni():
    for n in ("buca", "sorso", "vuoto", "piega"): esito[f"S_{n}"] = importa(RADICE / f"06_audio/segnaposto/S_{n}.wav", f"{G}/Audio")
def goccia():
    m = nuovo("M_Goccia", f"{G}/Oggetti/cannuccia"); MEL.connect_material_property(E(m, "Constant3Vector", -400, 0, constant=unreal.LinearColor(.10, .42, .85, 1)), "", MP.MP_BASE_COLOR); MEL.connect_material_property(E(m, "Constant", -400, 200, r=.06), "", MP.MP_ROUGHNESS); MEL.connect_material_property(E(m, "Constant3Vector", -400, 300, constant=unreal.LinearColor(.02, .09, .20, 1)), "", MP.MP_EMISSIVE_COLOR); chiudi(m)
    esito["SM_Cannuccia"] = misura(f"{G}/Oggetti/cannuccia/SM_Cannuccia")
PASSI = [("Arrivano i gesti con la cannuccia", gesti), ("Arrivano i suoni", suoni), ("La goccia d'acqua", goccia), ("La buccia che si asciuga", buccia)]
exec((_p / "passi_editor.py").read_text(encoding="utf-8"))
