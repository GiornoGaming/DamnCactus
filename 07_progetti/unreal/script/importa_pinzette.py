"""Porta nel gioco i due gesti della mano con le pinzette le figurine della barra, e controlla i tre pezzi del modello, gia' portati da importa_oggetti.py.
Si lancia con lancia_editor.ps1 -Script importa_pinzette.py ; prima: presa_pinzette.py (Blender)"""
import unreal, json, traceback, os
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script"
exec((_p / "importa_cactus_mano.py").read_text(encoding="utf-8").split("PASSI = [")[0]); ESITO = ESITO.with_name("importa_pinzette.json")
def gesti():
    s = EAL.load_asset(f"{MA}/SK_Mano")
    for n in ("A_Mano_PinzetteRegge", "A_Mano_PinzetteStringe"): importa(RADICE / f"05_animazioni/clip/mano/{n}.fbx", MA, fbx("clip", s.skeleton)); a = EAL.load_asset(f"{MA}/{n}"); esito[n] = a and round(a.get_play_length(), 3); EAL.save_loaded_asset(a, False)
def pezzi():
    for n in ("SM_Pinzette", "SM_Pinzette_BraccioDx", "SM_Pinzette_BraccioSx"): esito[n] = misura(f"{G}/Oggetti/pinzette/{n}")
def figurine():
    for n in ("cannuccia", "pinzette"):
        esito[f"T_Icona_{n}"] = importa(RADICE / f"03_texture/interfaccia/T_Icona_{n}.png", f"{G}/Interfaccia"); t = EAL.load_asset(f"{G}/Interfaccia/T_Icona_{n}")
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON); t.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI); EAL.save_loaded_asset(t, False)
PASSI = [("Arrivano i gesti con le pinzette", gesti), ("Si controllano i tre pezzi", pezzi), ("Arrivano le figurine della barra", figurine)]
exec((_p / "passi_editor.py").read_text(encoding="utf-8"))
