"""Porta nel gioco i quattro suoni della sete: respiro, cuore, svenimento, risveglio.
Si lancia con lancia_editor.ps1 -Script importa_sete.py ; prima: suoni_segnaposto.py"""
import unreal, json, traceback, os
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script"
exec((_p / "importa_cactus_mano.py").read_text(encoding="utf-8").split("PASSI = [")[0]); ESITO = ESITO.with_name("importa_sete.json")
def suoni():
    for n in ("respiro", "cuore", "svieni", "risveglio"): esito[f"S_{n}"] = importa(RADICE / f"06_audio/segnaposto/S_{n}.wav", f"{G}/Audio")
PASSI = [("Arrivano i suoni della sete", suoni)]
exec((_p / "passi_editor.py").read_text(encoding="utf-8"))
