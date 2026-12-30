"""Porta in Unreal le rocce dell'ambiente (per ora quella in bilico) e la posa in L_Vetrina senza rifare il resto. lancia_editor.ps1 -Script importa_rocce.py
Forma e texture nascono da una scansione Megascans con 07_progetti/blender/rocce/nostra_roccia.py: non sono nel repository, vedi 00_design/TERZI.md."""
import unreal, os
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script"
exec((_p / "importa_oggetti.py").read_text(encoding="utf-8").split("\nSOLO = ")[0]); exec((_p / "vetrina.py").read_text(encoding="utf-8").split("\nPASSI = [")[0]); ESITO = ESITO.with_name("importa_rocce.json"); esito = {}
def arriva():
    d = f"{G}/Rocce"; T = {s: tex(RADICE / f"03_texture/asset/roccia_bilico/T_RocciaBilico_{s}.png", d) for s in ("BC", "N", "ORM")}; m = materiale("M_RocciaBilico", d, T); m.set_editor_property("used_with_nanite", True); chiudi(m)
    s = modello(RADICE / "02_modelli/ambienti/roccia_bilico/SM_RocciaBilico.fbx", d, m, False); n = s.get_editor_property("nanite_settings"); n.set_editor_property("enabled", True); ME.set_nanite_settings(s, n, True)
    ME.set_convex_decomposition_collisions(s, 16, 24, 200000); EAL.save_loaded_asset(s, False); b = s.get_bounding_box(); esito["roccia"] = dict(triangoli=s.get_num_triangles(0), nanite=s.get_editor_property("nanite_settings").get_editor_property("enabled"), urti=ME.get_convex_collision_count(s), cm=[round(x, 1) for x in (b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z)])
def posa():
    esito["aperto"] = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(VT); nome = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name(); assert nome == "L_Vetrina", nome; prima = len(att.get_all_level_actors())
    for a in att.get_all_level_actors():
        if a.get_actor_label() in ("V_RocciaBilico", "V_Uovo_roccia", "V_Nome_Roccia in bilico", "V_Giro", "V_Partenza"): att.destroy_actor(a)
    rocce(); giro_camera(); esito["attori"] = [prima, len(att.get_all_level_actors())]
PASSI = [("Arriva la roccia", arriva), ("La poso nella vetrina", posa), ("Salvo la vetrina", salva)]
exec((_p / "passi_editor.py").read_text(encoding="utf-8"))
