"""Porta nel gioco i suoni e le figurine della raccolta, e mette il venditore nel livello del prototipo.
Si lancia con lancia_editor.ps1 -Script importa_raccolta.py ; prima: suoni_segnaposto.py, figurine_raccolta.py, importa_animali.py (Venditore)"""
import unreal, json, traceback, os
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script"
exec((_p / "importa_animali.py").read_text(encoding="utf-8").split("\nPASSI = [")[0]); ESITO = ESITO.with_name("importa_raccolta.json")
DOVE, GIRO = (-60, -620), 65      # a sinistra di chi parte, lontano dai cactus, girato verso di lui
def suoni():
    for n in ("raccogli", "pieno"): esito[f"S_{n}"] = importa(RADICE / f"06_audio/segnaposto/S_{n}.wav", f"{G}/Audio")
def figurine():
    for n in ("tasche", "gilet", "marsupio", "zaino", "zaino_grande", "sacchetto", "setaccio", "rastrello", "borraccia"):
        esito[f"T_Icona_{n}"] = importa(RADICE / f"03_texture/interfaccia/T_Icona_{n}.png", f"{G}/Interfaccia"); t = EAL.load_asset(f"{G}/Interfaccia/T_Icona_{n}")
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON); t.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI); EAL.save_loaded_asset(t, False)
def posa_venditore():
    liv = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); att = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); liv.load_level(MAPPA)
    nome = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name(); assert nome == "L_ProvaSpina", nome
    esito["prima"] = sorted(x.get_actor_label() for x in att.get_all_level_actors())
    for a in att.get_all_level_actors():
        if a.get_actor_label().startswith("Animale_Venditore"): att.destroy_actor(a)
    J = json.loads((RADICE / "02_modelli/personaggi/venditore/venditore.json").read_text())["clip"]; metti_animale(att, "Venditore", TUTTI["Venditore"], J, 0, *DOVE, GIRO); vista((0, 0, 126), -5, -95)
    esito["attori"] = sorted(x.get_actor_label() for x in att.get_all_level_actors()); esito["salvato"] = liv.save_current_level()
PASSI = [("Arrivano i suoni della raccolta", suoni), ("Arrivano le figurine", figurine), ("Il venditore va al suo posto", posa_venditore)]
if os.environ.get("SOLO") == "figurine": PASSI = PASSI[1:2]      # -Solo figurine: senza toccare il livello
exec((_p / "passi_editor.py").read_text(encoding="utf-8"))
