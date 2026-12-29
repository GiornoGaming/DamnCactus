"""Mette la macchinetta vera nel livello del prototipo, al posto della scatola, con dentro gli oggetti in vendita e i suoi suoni. lancia_editor.ps1 -Script porta_macchinetta.py
Prima: suoni_segnaposto.py e importa_oggetti.py (macchinetta e cannuccia)."""
import unreal, json, traceback, os
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script"
exec((_p / "importa_cactus_mano.py").read_text(encoding="utf-8").split("PASSI = [")[0]); exec((_p / "oggetti_dati.py").read_text(encoding="utf-8")); ESITO = ESITO.with_name("porta_macchinetta.json")
DOVE, GIRO = (560, -380, 0), 56      # a sinistra di chi parte, col davanti verso di lui
def suoni():
    for n in ("versa", "macchina", "rotta", "scegli"): esito[f"S_{n}"] = importa(RADICE / f"06_audio/segnaposto/S_{n}.wav", f"{G}/Audio")
def posa():
    liv = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); att = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); liv.load_level(MAPPA)
    nome = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name(); assert nome == "L_ProvaSpina", nome
    for a in att.get_all_level_actors():
        if a.get_actor_label().startswith(("Scatola", "Macchinetta")): att.destroy_actor(a)
    a = att.spawn_actor_from_class(unreal.load_class(None, "/Script/DamnCactus.Macchinetta"), unreal.Vector(*DOVE), unreal.Rotator(roll=0, pitch=0, yaw=GIRO)); a.set_actor_label("Macchinetta")
    a.set_editor_property("pezzi", oggetto("macchinetta")); a.set_editor_property("merci", merci()); a.set_actor_location(unreal.Vector(*DOVE), False, False)      # lo spostamento la fa rimontare con i pezzi
    esito["pezzi"] = len(a.get_editor_property("pezzi")); o, b = a.get_actor_bounds(True); esito["ingombro_cm"] = [round(2 * v) for v in (b.x, b.y, b.z)]
    esito["attori"] = sorted(x.get_actor_label() for x in att.get_all_level_actors()); esito["salvato"] = liv.save_current_level()
PASSI = [("Arrivano i suoni della macchinetta", suoni), ("La macchinetta va al suo posto", posa)]
exec((_p / "passi_editor.py").read_text(encoding="utf-8"))
