"""Estrae in FBX le clip Motifect (Fab, gratuite) che servono al venditore; solo in locale: non si ridistribuiscono. Si lancia nel progetto Faro, che le ha gia' (sola lettura):
UnrealEditor-Cmd.exe Faro.uproject -run=pythonscript -script=esporta_motifect.py"""
import unreal
O=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"05_animazioni/mocap/motifect/")
NOMI={"Locomotion":["idle_alert","idle_looking_around","idle_neutral","idle_relaxed_weight_shift","back_to_wall"],
 "Daily_Life":["check_phone_standing","take_photo_with_phone","put_on_jacket","shake_hands","present_to_audience","put_down_object_table","pick_up_object_table","pull_open_drawer","drink_from_cup","nod_yes","bow_greeting","wash_hands"]}
NOMI["*"]=["/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Equip","/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Reload","/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle"]   # Epic: la mano che va al fianco e ne torna
for k,L in NOMI.items():
    for n in L:
        a=unreal.load_asset(n if k=="*" else f"/Game/Fab/Motifect_{k}_Motion_Pack/{n}_Anim"); n=n.split("/")[-1]
        if not a: unreal.log_warning("MANCA "+n); continue
        t=unreal.AssetExportTask(); t.object=a; t.filename=O+n+".fbx"; t.automated=True; t.prompt=False; t.replace_identical=True
        o=unreal.FbxExportOption(); o.set_editor_property("export_preview_mesh",False); t.options=o; t.exporter=unreal.AnimSequenceExporterFBX()
        unreal.log(f"ESPORTATO {n} {unreal.Exporter.run_asset_export_task(t)} {a.get_play_length():.2f}s")
