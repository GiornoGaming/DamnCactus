"""Porta nel gioco i pezzi dell'interfaccia "lo scaffale" e le figurine degli attrezzi. Non tocca il livello.
Si lancia con lancia_editor.ps1 -Script importa_interfaccia.py ; prima: 07_progetti/ui/gioco/pezzi_gioco.py"""
import unreal, json, traceback, os
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script"
exec((_p / "importa_animali.py").read_text(encoding="utf-8").split("\nPASSI = [")[0]); ESITO = ESITO.with_name("importa_interfaccia.json")
D = RADICE / "03_texture/interfaccia"
SOLI = [x for x in os.environ.get("SOLO", "").split(",") if x]      # -Solo NeroMerce,secchio: soltanto queste immagini
def porta(file):
    n = 0; file = [f for f in file if not SOLI or f.stem.split("_", 2)[-1] in SOLI]
    for f in file:
        importa(f, f"{G}/Interfaccia"); t = EAL.load_asset(f"{G}/Interfaccia/{f.stem}"); assert t, f.stem
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON); t.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
        t.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS); EAL.save_loaded_asset(t, False); n += 1
    return n
def pezzi(): esito["pezzi"] = porta(sorted((D / "pezzi").glob("T_Ui_*.png")))
def figurine(): esito["figurine"] = porta(sorted(D.glob("T_Icona_*.png")))
PASSI = [("Arrivano i pezzi dell'interfaccia", pezzi), ("Arrivano le figurine degli attrezzi", figurine)]
exec((_p / "passi_editor.py").read_text(encoding="utf-8"))
